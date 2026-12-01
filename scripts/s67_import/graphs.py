"""The interactive sheets' graphs, ported to the site (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, section 16).

Each v2 sheet carries one inline script: its own copy of the graph engine (the helpers, `Frame`, `Explorer`), its
graphs (`var EXPLORERS={...}` and `var FIGS={...}`), and the page code (`function init()`: build the graphs, the
solutions' open/close and print buttons, and the "Edit text / Save a copy" mode).

The site's Content Security Policy runs no inline script, so `port` writes the script to a static file,
`static/js/s67/<sheet>.js`, unchanged up to `function init(` and with a new page part:

* it builds only the graphs that carry this sheet's mark, `data-s67="<sheet>"`, so two sheets' graphs can share a page
  and a name without clashing;
* the solutions' buttons, printing and the edit mode go: the lesson format has its own reveals, and pupils do not
  edit the page.

The engine differs a little from sheet to sheet (each sheet extends it), so every sheet keeps its own copy rather
than sharing one: the graphs then run exactly as they did on the sheet.
"""
from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import dataclass, field

HEAD = re.compile(r'^\s*(/\*.*?\*/)?\s*\(function\s*\(\)\s*\{\s*"use strict";', re.S)
TAIL = re.compile(r'\}\)\(\);\s*$')
# the page code every v2 sheet ends with: what it may hold, so that a sheet with other page code stops the port
PAGE_CODE = ('function init(', 'EXPLORERS[d.getAttribute("data-x")]', 'FIGS[d.getAttribute("data-fig")]')
NEW_PAGE_CODE = '''function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="%(src)s" */
  var mark='[data-s67="%(src)s"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
'''


@dataclass
class Port:
    src: str
    js: str = ''
    explorers: list = field(default_factory=list)   # names the script defines
    figs: list = field(default_factory=list)
    issues: list = field(default_factory=list)
    bytes_before: int = 0
    checked: str = ''                               # how the result was checked


def source_id(filename):
    """S6_M3_F5_Derivative_Function_v2.html -> s6_m3_f5."""
    m = re.match(r'(S[67]_M[35]_[A-Z]+\d+)', filename, re.I)
    return m.group(1).lower() if m else re.sub(r'\W+', '_', filename.rsplit('.', 1)[0]).lower()


def _scan(s):
    """Tokens of JavaScript source that matter for finding object keys: ('punct', ch, depth) and ('word', text, depth),
    with strings, template strings, comments and regular expression literals skipped."""
    i, n, depth, prev = 0, len(s), 0, ''
    ident = re.compile(r'[A-Za-z_$][\w$]*')
    while i < n:
        ch = s[i]
        if ch in ' \t\r\n':
            i += 1
            continue
        if s.startswith('/*', i):
            j = s.find('*/', i + 2)
            i = j + 2 if j >= 0 else n
            continue
        if s.startswith('//', i):
            j = s.find('\n', i)
            i = j if j >= 0 else n
            continue
        if ch in '"\'`':
            j = i + 1
            while j < n and s[j] != ch:
                j += 2 if s[j] == '\\' else 1
            yield ('string', s[i + 1:j], depth)
            prev, i = 'a', j + 1
            continue
        if ch == '/' and (prev == '' or prev in '(,=:[!&|?{};+-*%<>~^' or prev == 'return'):
            j, in_class = i + 1, False                  # a regular expression literal
            while j < n and (s[j] != '/' or in_class):
                if s[j] == '\\':
                    j += 1
                elif s[j] == '[':
                    in_class = True
                elif s[j] == ']':
                    in_class = False
                j += 1
            i = j + 1
            while i < n and s[i].isalpha():
                i += 1
            prev = 'a'
            continue
        m = ident.match(s, i)
        if m:
            word = m.group()
            yield ('word', word, depth)
            prev = 'return' if word in ('return', 'typeof', 'case', 'in', 'of') else 'a'
            i += len(word)
            continue
        if ch in '{[(':
            yield ('punct', ch, depth)
            depth += 1
        elif ch in '}])':
            depth -= 1
            yield ('punct', ch, depth)
        else:
            yield ('punct', ch, depth)
        prev = ch if ch not in ')]}' else 'a'
        i += 1


def _keys(literal):
    """The top-level keys of a JavaScript object literal, `{name:{...}, "other":function(){...}}`, or of the object an
    immediately run function returns, `(function(){ helpers; return {name:{...}}; })()`."""
    tokens = list(_scan(literal))
    if tokens and tokens[0][:2] == ('punct', '('):
        # the object after the last `return` in the function's own body (depth 2: inside "(" and "{")
        starts = [k for k, t in enumerate(tokens) if t[:2] == ('word', 'return') and t[2] == 2]
        if not starts or tokens[starts[-1] + 1][1] != '{':
            return []
        tokens, base = tokens[starts[-1] + 1:], 2
    else:
        base = 0
    keys, expect = [], False
    for k, (kind, text, depth) in enumerate(tokens):
        if kind == 'punct':
            if text == '{' and depth == base:
                expect = True
            elif text == ',' and depth == base + 1:
                expect = True
            elif text == '}' and depth == base:
                break
            else:
                expect = False
            continue
        if expect and depth == base + 1 and k + 1 < len(tokens) and tokens[k + 1][:2] == ('punct', ':'):
            keys.append(text)
        expect = False
    return keys


def port(script, src, used_explorers=(), used_figs=()):
    """The sheet's script as a static file for the site, or the reasons it cannot be."""
    p = Port(src, bytes_before=len(script.encode('utf-8')))
    head = HEAD.match(script)
    if not head:
        p.issues.append('the script does not open as the sheets\' engine does ((function(){"use strict"; ...)')
    if not TAIL.search(script):
        p.issues.append('the script does not close with })();')
    ex = script.find('var EXPLORERS=')
    figs = script.find('var FIGS=')
    init = script.find('function init(')
    if min(ex, figs, init) < 0 or not ex < figs < init:
        p.issues.append('no EXPLORERS, FIGS and init() in that order')
        return p
    page = script[init:]
    for needle in PAGE_CODE:
        if needle not in page:
            p.issues.append(f'the page code has no {needle}: not the sheets\' standard page code')
    # the page code must hold nothing a lesson would need: any other EXPLORERS or FIGS use, or a new function
    names = re.findall(r'\bfunction\s+([A-Za-z_$][\w$]*)', page)
    unknown = [n for n in names if n not in ('init', 'sols', 'editMode', 'done')]
    if unknown:
        p.issues.append(f'the page code defines {unknown}, which the port would drop')
    p.explorers = _keys(script[ex + len('var EXPLORERS='):figs])
    p.figs = _keys(script[figs + len('var FIGS='):init])
    for name in used_explorers:
        if name not in p.explorers:
            p.issues.append(f'the page uses explorer {name!r}, which the script does not define')
    for name in used_figs:
        if name not in p.figs:
            p.issues.append(f'the page uses figure {name!r}, which the script does not define')
    if re.search(r'\beval\s*\(|new\s+Function\b|document\.write', script[:init]):
        p.issues.append('the graphs use eval, new Function or document.write')
    banner = ('/* %s: the graphs of %s, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by\n'
              '   scripts/eursc_maths67_import.py; the page code is the site\'s (scripts/s67_import/graphs.py). */\n')
    p.js = banner % (src, src.upper()) + script[:init].strip() + '\n' + NEW_PAGE_CODE % {'src': src}
    return p


def check_syntax(path):
    """`node --check` on a written file: '' when it parses, else the error (or why it was not checked)."""
    node = shutil.which('node')
    if node is None:
        return 'not checked (no Node)'
    result = subprocess.run([node, '--check', str(path)], capture_output=True, text=True, timeout=60)
    return '' if result.returncode == 0 else result.stderr.strip()[-400:]
