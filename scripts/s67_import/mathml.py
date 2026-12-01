"""The sheets' maths back to TeX (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, section 4, step 2).

The sheets as downloaded from Claude hold MathJax's output: an SVG drawing and, inside `mjx-assistive-mml`, the MathML
MathJax made from the TeX. `to_tex` turns that MathML back into TeX. `round_trip` typesets every TeX again with
MathJax 3.2.2, the version the site uses (`tex2mml.js`, run by Node), and compares the MathML with the sheet's: a
formula that does not come back identical is reported, never kept silently.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

from . import dom

MO = {'−': '-', '×': '\\times ', '⋅': '\\cdot ', '·': '\\cdot ', '⇒': '\\Rightarrow ', '→': '\\to ', '≈': '\\approx ',
      '≤': '\\le ', '≥': '\\ge ', '⩽': '\\leqslant ', '⩾': '\\geqslant ', '∑': '\\sum ', '∏': '\\prod ', '∫': '\\int ',
      '⋯': '\\cdots ', '…': '\\ldots ', '∞': '\\infty ', '±': '\\pm ', '∓': '\\mp ', '÷': '\\div ', '≠': '\\ne ',
      '∈': '\\in ', '∉': '\\notin ', '⟹': '\\Longrightarrow ', '⇔': '\\Leftrightarrow ', '⟺': '\\Longleftrightarrow ', '∣': '\\mid ',
      '{': '\\{', '}': '\\}', '%': '\\%', '∠': '\\angle ', '∘': '\\circ ', '∪': '\\cup ', '∩': '\\cap ',
      '⊂': '\\subset ', '⊆': '\\subseteq ', '∖': '\\setminus ', '∅': '\\emptyset ', '∀': '\\forall ', '∃': '\\exists ', '⟸': '\\Longleftarrow ',
      '¬': '\\neg ', '∧': '\\land ', '∨': '\\lor ', '⊥': '\\perp ', '∥': '\\parallel ', '∼': '\\sim ', '≅': '\\cong ',
      '≡': '\\equiv ', '∝': '\\propto ', '∂': '\\partial ', '∇': '\\nabla ', '↦': '\\mapsto ', '←': '\\leftarrow ',
      '↔': '\\leftrightarrow ', '⟶': '\\longrightarrow ', '⋮': '\\vdots ', '⋱': '\\ddots ', '#': '\\#', '&': '\\&',
      '$': '\\$', '_': '\\_', '✓': '\\checkmark ', '⟨': '\\langle ', '⟩': '\\rangle ', '‖': '\\|',
      '⁡': '', '⁢': '', '⁣': '', '⁤': ''}
MI = {'π': '\\pi ', 'α': '\\alpha ', 'β': '\\beta ', 'γ': '\\gamma ', 'δ': '\\delta ', 'ϵ': '\\epsilon ',
      'ε': '\\varepsilon ', 'ζ': '\\zeta ', 'η': '\\eta ', 'θ': '\\theta ', 'ϑ': '\\vartheta ', 'ι': '\\iota ',
      'κ': '\\kappa ', 'λ': '\\lambda ', 'μ': '\\mu ', 'ν': '\\nu ', 'ξ': '\\xi ', 'ρ': '\\rho ', 'σ': '\\sigma ',
      'τ': '\\tau ', 'υ': '\\upsilon ', 'ϕ': '\\phi ', 'φ': '\\varphi ', 'χ': '\\chi ', 'ψ': '\\psi ', 'ω': '\\omega ',
      'Γ': '\\Gamma ', 'Δ': '\\Delta ', 'Θ': '\\Theta ', 'Λ': '\\Lambda ', 'Ξ': '\\Xi ', 'Π': '\\Pi ', 'Σ': '\\Sigma ',
      'Φ': '\\Phi ', 'Ψ': '\\Psi ', 'Ω': '\\Omega ', 'ℓ': '\\ell ', '∞': '\\infty ', '∅': '\\emptyset ',
      '✓': '\\checkmark ', '…': '\\ldots ', '⋯': '\\cdots ', '∂': '\\partial ', '△': '\\triangle ', '◻': '\\square ', '□': '\\Box ', '◊': '\\lozenge '}
BLACKBOARD = {'ℝ': 'R', 'ℕ': 'N', 'ℤ': 'Z', 'ℚ': 'Q', 'ℂ': 'C'}
PRIMES = {'′': "'", '″': "''", '‴': "'''"}
FUNCTIONS = {'sin', 'cos', 'tan', 'cot', 'sec', 'csc', 'arcsin', 'arccos', 'arctan', 'sinh', 'cosh', 'tanh', 'ln',
             'log', 'lg', 'exp', 'lim', 'max', 'min', 'sup', 'inf', 'det', 'dim', 'arg', 'deg', 'gcd', 'Pr', 'liminf',
             'limsup'}
SPACES = {'0.167em': '\\,', '0.222em': '\\:', '0.278em': '\\;', '1em': '\\quad ', '2em': '\\qquad ',
          '-0.167em': '\\!', 'negativethinmathspace': '\\!', '0.333em': '\\ ', '.5em': '\\enspace '}
BIG = {'1.2em': '\\big', '1.623em': '\\Big', '2.047em': '\\bigg', '2.470em': '\\Bigg'}
FENCES = {'(': '(', ')': ')', '[': '[', ']': ']', '{': '\\{', '}': '\\}', '|': '|', '‖': '\\|', '∣': '|',
          '⟨': '\\langle ', '⟩': '\\rangle ', '⌊': '\\lfloor ', '⌋': '\\rfloor ', '⌈': '\\lceil ', '⌉': '\\rceil ',
          '': '.'}
ACCENTS = {'¯': '\\bar{%s}', '‾': '\\overline{%s}', '―': '\\overline{%s}', '→': '\\vec{%s}', '⃗': '\\vec{%s}',
           '^': '\\hat{%s}', 'ˆ': '\\hat{%s}', '˙': '\\dot{%s}', '¨': '\\ddot{%s}', '~': '\\tilde{%s}', '˜': '\\tilde{%s}'}
UNDER = {'_': '\\underline{%s}', '―': '\\underline{%s}', '‾': '\\underline{%s}'}
BRACES = {'⏟': '\\underbrace{%s}', '⏞': '\\overbrace{%s}'}
SPECIAL = {'%': '\\%', '#': '\\#', '&': '\\&', '$': '\\$', '_': '\\_', '{': '\\{', '}': '\\}',
           '\\': '\\backslash ', '~': '\\sim ', '^': '\\hat{}'}


class Unsupported(ValueError):
    """A MathML construct the converter does not know: the formula is reported for a hand check."""


def kids(t):
    return t.kids()


def core(t):
    """The element inside rows that hold only it (a TeX group around one thing)."""
    while t.tag == 'mrow' and len(t.kids()) == 1 and t.get('data-mjx-texclass') != 'INNER':
        t = t.kids()[0]
    return t


def is_mo(t, text):
    t = core(t)
    return t.tag == 'mo' and t.text() == text


def script(s):
    """A sub- or superscript: braces unless it is one letter or digit."""
    s = s.strip()
    return s if len(s) == 1 and s.isalnum() else '{%s}' % s


def grp(s):
    """A base for a script: braces unless TeX (as MathJax reads it) already takes it as one piece."""
    s = s.strip()
    if len(s) == 1 or re.fullmatch(r'\\[a-zA-Z]+|\d+(?:\.\d+)?|\\[bB]igg?[lr]?(?:[^\\\sa-zA-Z]|\\[a-zA-Z]+|\\[{}|])', s) \
            or (s.startswith('{') and s.endswith('}') and _balanced(s[1:-1])):
        return s
    return '{' + s + '}'


def _balanced(s):
    depth = 0
    for i, ch in enumerate(s):
        escaped = i > 0 and s[i - 1] == '\\'
        if ch == '{' and not escaped:
            depth += 1
        elif ch == '}' and not escaped:
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def fence(text):
    return FENCES.get(text, text)


def _is_binom_frac(t):
    t = core(t)
    return t.tag == 'mfrac' and t.get('linethickness') in ('0', '0px', '0em')


# \iff, \implies and \impliedby: MathJax's macros put the arrow between two thick spaces, each in its own mstyle
SPACED_ARROWS = {'⟺': '\\iff ', '⟹': '\\implies ', '⟸': '\\impliedby '}


def _thick(t):
    t = core(t)
    return t.tag == 'mstyle' and t.attrs == {'scriptlevel': '0'} and len(t.kids()) == 1 \
        and t.kids()[0].tag == 'mspace' and t.kids()[0].get('width') == '0.278em'


def _row(children):
    out, i = [], 0
    while i < len(children):
        c = children[i]
        if i + 2 < len(children) and _thick(c) and _thick(children[i + 2]) and core(children[i + 1]).tag == 'mo' \
                and core(children[i + 1]).text() in SPACED_ARROWS:
            out.append(SPACED_ARROWS[core(children[i + 1]).text()])
            i += 3
            continue
        # \binom: a ( , an mfrac without a bar, a )
        if i + 2 < len(children) and is_mo(c, '(') and _is_binom_frac(children[i + 1]) and is_mo(children[i + 2], ')'):
            a, b = kids(core(children[i + 1]))
            out.append('\\binom{%s}{%s}' % (conv(a), conv(b)))
            i += 3
            continue
        out.append(conv(c))
        i += 1
    return _join(out)


def _join(parts):
    """Concatenate TeX pieces, with a space where a command name would run into a letter."""
    out = ''
    for p in parts:
        if out and re.search(r'\\[a-zA-Z]+$', out) and p[:1].isalpha():
            out += ' '
        elif out and re.search(r'[_^][A-Za-z0-9]$', out) and p[:1].isalnum():
            out += ' '              # x_1 y, not x_1y; log_2 8, not log_28
        out += p
    return out


def _mi(t):
    s = t.text()
    variant = t.get('mathvariant')
    if s in FUNCTIONS and variant in (None, 'normal'):
        return '\\' + s + ' '
    if variant == 'double-struck' or s in BLACKBOARD:
        return '\\mathbb{%s}' % BLACKBOARD.get(s, s)
    if s in SPECIAL:
        return SPECIAL[s]
    if variant == 'bold':
        return '\\mathbf{%s}' % MI.get(s, s).strip()
    if variant == 'bold-italic':
        return '\\boldsymbol{%s}' % MI.get(s, s).strip()
    if variant == 'script':
        return '\\mathcal{%s}' % s
    if s in PRIMES:
        return PRIMES[s]
    if s in MI:
        return MI[s]
    if variant == 'normal' and s.isalpha():
        return '\\mathrm{%s}' % s
    if len(s) > 1:
        return '\\mathrm{%s}' % s
    return s


def _mo(t):
    s = t.text()
    big = BIG.get(t.get('minsize', ''))
    if big:
        return big + fence(s)
    if s in PRIMES:
        return PRIMES[s]
    if s in FUNCTIONS:
        return '\\' + s + ' '
    if len(s) > 1 and s.isalpha():
        return '\\operatorname{%s}' % s
    if s in ('=', '⇒', '⟺', '⟹', '⇔'):
        return ' %s ' % MO.get(s, s).strip()        # spaces only for the reader: TeX ignores them
    return MO.get(s, s)


def _mtext(t):
    s = t.text()
    if s and not s.strip('\xa0 '):
        return '~' * s.count('\xa0') + '\\ ' * s.count(' ')
    special = {'\\': '\\backslash ', '{': '\\{', '}': '\\}', '%': '\\%', '$': '\\$', '&': '\\&', '#': '\\#',
               '_': '\\_', '\xa0': ' '}
    body = ''.join(special.get(ch, ch) for ch in s)
    if t.get('mathvariant') == 'bold':
        return '\\textbf{%s}' % body
    return '\\text{%s}' % body


def _scripts(t, name):
    ch = kids(t)
    if len(ch) < (3 if name in ('msubsup', 'munderover') else 2):
        raise Unsupported(name + ' with missing parts')
    base = conv(ch[0]).strip()
    whole = core(ch[0])
    # the piece a script attaches to: \left...\right and a brace are one piece already, anything else may need {}
    if (whole.tag == 'mrow' and whole.get('data-mjx-texclass') == 'INNER') or _is_brace(ch[0]):
        piece = base
    else:
        piece = grp(base)
    first = core(ch[1])
    first_mo = first.text() if first.tag == 'mo' else None
    # \lim\limits, \sum\limits: the limits stay under the operator in a line of text. MathJax writes it as
    # movablelimits="false" on a symbol (whose default is movable) and as no movablelimits on a word such as lim
    if not _STATE['display'] and name in ('munder', 'munderover') and whole.tag == 'mo' \
            and whole.get('data-mjx-texclass') == 'OP' \
            and (whole.get('movablelimits') == 'false'
                 or (whole.get('movablelimits') is None and whole.text().isalpha())):
        piece = piece.rstrip() + '\\limits'
    if name in ('munder', 'mover') and first_mo in BRACES:
        return BRACES[first_mo] % base
    if name == 'msup':
        sup = conv(ch[1]).strip()
        if sup and set(sup) == {"'"}:
            return base + sup
        return '%s^%s' % (piece, script(sup))
    if name == 'msub':
        return '%s_%s' % (piece, script(conv(ch[1])))
    if name in ('msubsup', 'munderover'):
        return '%s_%s^%s' % (piece, script(conv(ch[1])), script(conv(ch[2])))
    if name == 'munder':
        if first_mo in UNDER and (t.get('accentunder') == 'true' or first.get('accent') == 'true' or first_mo == '_'):
            return UNDER[first_mo] % base
        return '%s_%s' % (piece, script(conv(ch[1])))
    if first_mo in ACCENTS:
        return ACCENTS[first_mo] % base
    if _is_brace(ch[0]):
        return '%s^%s' % (piece, script(conv(ch[1])))
    return '\\overset{%s}{%s}' % (conv(ch[1]).strip(), base)


def _is_brace(t):
    t = core(t)
    return t.tag in ('munder', 'mover') and len(t.kids()) == 2 and core(t.kids()[1]).tag == 'mo' \
        and core(t.kids()[1]).text() in BRACES


def _display_only(ks):
    """\\boxed and similar put their content in a display-style mstyle: the TeX does not write it."""
    only = core(ks[0]) if len(ks) == 1 else None
    if only is not None and only.tag == 'mstyle' and only.get('displaystyle') == 'true' and len(only.attrs) == 2 \
            and only.get('scriptlevel') == '0':
        return only.kids()
    return ks


def conv(t):
    name = t.tag
    if name in ('math', 'semantics'):
        return _row(kids(t))
    if name == 'annotation' or name == 'annotation-xml':
        return ''
    if name == 'mrow':
        ch = kids(t)
        if t.get('data-mjx-texclass') == 'INNER' and len(ch) >= 2 and ch[0].tag == 'mo' and ch[-1].tag == 'mo':
            if len(ch) == 3 and ch[0].text() == '{' and ch[-1].text() == '' and ch[1].tag == 'mtable' \
                    and ch[1].get('columnalign') == 'left left' and ch[1].get('rowspacing') == '.2em':
                rows = [' & '.join(_row(kids(td)).strip() for td in kids(tr)) for tr in kids(ch[1])]
                return '\\begin{cases}%s\\end{cases}' % ' \\\\ '.join(rows)
            return '\\left%s %s\\right%s ' % (fence(ch[0].text()), _row(ch[1:-1]), fence(ch[-1].text()))
        return _row(ch)
    if name == 'mi':
        return _mi(t)
    if name == 'mn':
        return t.text()
    if name == 'mo':
        return _mo(t)
    if name == 'mtext':
        return _mtext(t)
    if name == 'mspace':
        if t.get('linebreak') == 'newline':
            return '\\\\ '
        return SPACES.get(t.get('width', ''), '\\ ')
    if name in ('msup', 'msub', 'msubsup', 'munderover', 'munder', 'mover'):
        return _scripts(t, name)
    if name == 'mfrac':
        ch = kids(t)
        if len(ch) != 2:
            raise Unsupported('mfrac with %d parts' % len(ch))
        a, b = ch
        if _is_binom_frac(t):
            return '\\genfrac{}{}{0pt}{}{%s}{%s}' % (conv(a), conv(b))
        return '\\frac{%s}{%s}' % (conv(a), conv(b))
    if name == 'msqrt':
        return '\\sqrt{%s}' % _row(kids(t))
    if name == 'mroot':
        a, b = kids(t)
        return '\\sqrt[%s]{%s}' % (conv(b), conv(a))
    if name == 'mstyle':
        return _mstyle(t)
    if name == 'mpadded':
        return _row(kids(t))
    if name == 'mphantom':
        return '\\phantom{%s}' % _row(kids(t))
    if name == 'menclose':
        if t.get('notation', 'box') in ('box', 'roundedbox'):
            return '\\boxed{%s}' % _row(_display_only(kids(t)))
        if t.get('notation') == 'updiagonalstrike':
            return '\\cancel{%s}' % _row(kids(t))
        raise Unsupported('menclose ' + t.get('notation', ''))
    if name == 'mtable':
        return _mtable(t)
    raise Unsupported(name)


def _mstyle(t):
    ks = kids(t)
    only = core(ks[0]) if len(ks) == 1 else None
    style = t.get('displaystyle')
    if only is not None and only.tag == 'mfrac' and not _is_binom_frac(only) and style in ('true', 'false') \
            and len(t.attrs) <= 2:
        a, b = kids(only)
        return '\\%s{%s}{%s}' % ('dfrac' if style == 'true' else 'tfrac', conv(a), conv(b))
    if t.get('mathcolor'):
        return '\\color{%s}{%s}' % (t.get('mathcolor'), _row(ks))
    inner = _row(ks)
    if style == 'true':
        return '{\\displaystyle %s}' % inner
    if style == 'false':
        return '{\\textstyle %s}' % inner
    if t.get('scriptlevel') in ('1', '2') and style is None:
        return '{\\%s %s}' % ('scriptstyle' if t.get('scriptlevel') == '1' else 'scriptscriptstyle', inner)
    return inner


def _mtable(t):
    rows = []
    for tr in kids(t):
        if tr.tag not in ('mtr', 'mlabeledtr'):
            raise Unsupported('mtable row ' + tr.tag)
        rows.append(' & '.join(_row(kids(td)).strip() for td in kids(tr)))
    align = (t.get('columnalign') or '').split()
    if align[:2] == ['right', 'left'] and not t.get('columnlines') and not t.get('rowlines'):
        return '\\begin{aligned}%s\\end{aligned}' % ' \\\\ '.join(rows)
    cols = max((len(kids(tr)) for tr in kids(t)), default=1)
    letters = [{'left': 'l', 'right': 'r'}.get(a, 'c') for a in ((align or ['center']) * cols)[:cols]]
    clines = _repeat((t.get('columnlines') or 'none').split(), cols - 1)
    rlines = _repeat((t.get('rowlines') or 'none').split(), len(rows) - 1)
    edge = '|' if t.get('frame') == 'solid' else ''
    spec = edge + ''.join(c + ('|' if i < cols - 1 and clines[i] == 'solid' else '') for i, c in enumerate(letters)) + edge
    body = ''
    for i, row in enumerate(rows):
        body += row
        if i < len(rows) - 1:
            body += ' \\\\ ' + ('\\hline ' if rlines[i] == 'solid' else '')
    if edge:
        body = '\\hline ' + body + ' \\\\ \\hline'
    return '\\begin{array}{%s}%s\\end{array}' % (spec, body)


def _repeat(values, n):
    """MathML repeats the last value of a list over the remaining rows or columns."""
    values = values or ['none']
    return (values + [values[-1]] * n)[:n]


def jinja_safe(tex):
    """TeX that a Jinja template keeps as text: `{{`, `{%` and `{#` never appear (a space between is the same TeX)."""
    while True:
        new = tex.replace('{{', '{ {').replace('{%', '{ %').replace('{#', '{ #')
        if new == tex:
            return tex
        tex = new


def tidy(tex):
    """Spaces TeX ignores taken out: after a command name before anything but a letter, around operators. Text in
    \\text{...} is left as it is."""
    out, i = [], 0
    for m in re.finditer(r'\\text(?:bf)?\{', tex):
        if m.start() < i:
            continue
        depth, j = 1, m.end()
        while j < len(tex) and depth:
            depth += {'{': 1, '}': -1}.get(tex[j], 0) if tex[j - 1] != '\\' else 0
            j += 1
        out.append(_tidy_math(tex[i:m.start()]))
        out.append(tex[m.start():j])
        i = j
    out.append(_tidy_math(tex[i:]))
    return ''.join(out)


def _tidy_math(s):
    s = re.sub(r'\s+', ' ', s)
    s = re.sub(r'(\\[a-zA-Z]+) (?=[^a-zA-Z0-9])', r'\1', s)
    return s


_STATE = {'display': False}     # the formula being converted: in display mode MathJax marks no movable limits


def to_tex(math):
    """TeX for a `<math>` element; raises Unsupported for a construct the converter does not know."""
    _STATE['display'] = math.get('display') == 'block'
    return jinja_safe(tidy(conv(math)).strip())


def formulas(root):
    """Every MathJax container under `root`, in order: (container, math element, display?)."""
    out = []
    for container in root.find_all('mjx-container'):
        if container.closest('mjx-container') is not None:
            continue
        mml = container.find('mjx-assistive-mml')
        math = mml.find('math') if mml else None
        if math is None:
            raise Unsupported('a MathJax formula without its assistive MathML')
        display = container.get('display') == 'true' or math.get('display') == 'block'
        out.append((container, math, display))
    return out


# --- the round trip -------------------------------------------------------------------------------------------------
_DROP = re.compile(r'^(data-.*|xmlns.*|display|accent|accentunder|stretchy|fence|separator|symmetric|class|id)$')


def normalize(mml):
    """MathML reduced to what changes the drawing: MathJax's bookkeeping attributes dropped, rows around one thing
    unwrapped, primes and blank text written one way. Takes a `<math>` Node or MathML text."""
    if isinstance(mml, str):
        mml = dom.parse(mml).find('math')

    def walk(t):
        if not isinstance(t, dom.Node):
            s = t.replace('\xa0', ' ').strip()
            return s or None
        attrs = tuple(sorted((k, v) for k, v in t.attrs.items() if not _DROP.match(k)))
        children = tuple(w for w in (walk(c) for c in t.children) if w is not None)
        if t.tag == 'mrow' and len(children) == 1 and not attrs:
            return children[0]
        if t.tag in ('mi', 'mo') and len(children) == 1 and children[0] in PRIMES:
            return ('prime', PRIMES[children[0]])
        if t.tag == 'mtext' and not children:
            return ('space',)
        if t.tag in ('math', 'mrow', 'mstyle') and not attrs:
            flat = []
            for c in children:
                flat.extend(c[2] if isinstance(c, tuple) and len(c) == 3 and c[0] == 'mrow' and not c[1] else (c,))
            children = tuple(flat)
        return (t.tag, attrs, children)

    return walk(mml)


def _mathjax_dir():
    candidates = [os.environ.get('S67_MATHJAX'), str(Path.home() / 'mjnode' / 'node_modules'),
                  str(Path(__file__).parent / 'node_modules')]
    for c in candidates:
        if c and (Path(c) / 'mathjax-full').is_dir():
            return c
    return None


def mathjax_available():
    return _mathjax_dir() is not None


def tex_to_mml(items):
    """[(tex, display)] -> [MathML text, or 'ERROR …'], through MathJax 3.2.2 in Node (`tex2mml.js`)."""
    node_path = _mathjax_dir()
    if node_path is None:
        raise RuntimeError('MathJax for Node is not installed: run `npm install mathjax-full@3.2.2` in ~/mjnode, '
                           'or set S67_MATHJAX to the node_modules folder that holds it')
    script = Path(__file__).with_name('tex2mml.js')
    payload = json.dumps([{'tex': tex, 'display': display} for tex, display in items])
    env = dict(os.environ, NODE_PATH=node_path)
    result = subprocess.run(['node', str(script)], input=payload, capture_output=True, text=True, env=env,
                            timeout=600, encoding='utf-8')
    if result.returncode != 0:
        raise RuntimeError('tex2mml.js failed: ' + result.stderr[-2000:])
    return json.loads(result.stdout)


def round_trip(entries):
    """entries: [(tex, display, the sheet's <math> Node)] -> per entry None when MathJax gives the same MathML back,
    else what it gave (or its error)."""
    outs = tex_to_mml([(tex, display) for tex, display, _ in entries])
    report = []
    for (_tex, _display, original), out in zip(entries, outs):
        if out.startswith('ERROR'):
            report.append(out)
        elif normalize(out) != normalize(original):
            report.append(out)
        else:
            report.append(None)
    return report
