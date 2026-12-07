"""European School maths S6-S7: the registry of question kinds (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 1).

A kind is written for a row of the map (`maths67_kinds_map.KINDS`): its K-number names the lesson it joins, its
syllabus lines, the tiers it may serve and its answer format. The decorators below take the K-number and check the
function against that row when it registers, so a kind cannot join another lesson, a tier its row does not give, or
the wrong mode:

* ``@practice_kind('K3')``: ``fn(tier)`` returns ``maths_kinds_common.practice(...)`` (a typed answer, its
  ``answer_type`` the checker the map's format names) or ``choice(...)`` (a pick from fixed options). A row whose
  format is ``concept`` registers with ``concept=True``: a definition or method question no solver can work out again
  (at most one per band, as S4/S5).
* ``@mcq_kind('K13')``: ``fn(tier)`` returns the 6-tuple ``(q, s, hint, marks, options, letter)``, its wrong options
  computed slips with notes (``maths_kinds_common.opts`` / ``sopts``, note ids ``k67.*`` from ``maths67_notes``).

``tiers`` defaults to the row's tiers; a K-number may have several functions (one per tier, say), and the coverage
smoke checks that together they serve every tier of the row. Each kind records its inputs with ``record('m67_...')``
for ``scripts/gcse_verify/solvers_eursc_maths67.py``, which works the answer out again from them.

The domain modules are imported on first use; the lessons with no kind yet keep serving their banks unchanged.
"""
from __future__ import annotations

import functools
import re
from typing import NamedTuple

from generators.eursc import maths67_kinds_map as KM

TIER_LETTERS = KM.TIERS
MODES = ('practice', 'mcq')
# Domain modules, phase by phase (2a: S7 5P, 3a: S7 3P, 2b/3b: the S7 second wave, 4: S6 5P, 5: S6 3P).
MODULES = ('maths67_kinds_s7_5p_algebra', 'maths67_kinds_s7_5p_analysis', 'maths67_kinds_s7_5p_geometry',
           'maths67_kinds_s7_5p_stats', 'maths67_kinds_s7_3p_analysis', 'maths67_kinds_s7_3p_stats',
           'maths67_kinds_s7_5p_analysis2', 'maths67_kinds_s7_3p_analysis2', 'maths67_kinds_s6_5p_algebra',
           'maths67_kinds_s6_5p_functions', 'maths67_kinds_s6_5p_calculus',
           'maths67_kinds_s6_5p_geometry', 'maths67_kinds_s6_5p_probability', 'maths67_kinds_s6_3p_stats',
           'maths67_kinds_s6_3p_analysis')

# The checker each typed answer format is marked with; the map's own list (ANSWERS) says the same in words.
CHECKER = {
    'num': ('number', 'fraction'), 'approx': ('rounded',), 'gdc': ('rounded',), 'exact': ('exact_value',),
    'pi': ('pi_multiple',), 'expr': ('expression',), 'pt': ('point',), 'vec': ('vector', 'vector3'),
    'list': ('exact_list',), 'cplx': ('complex',), 'intv': ('interval',), 'lim': ('limit',), 'dir': ('direction',),
    'plane': ('plane',),
}

_ROWS = {row[0]: (slug,) + row for slug, rows in KM.KINDS.items() for row in rows}


class Kind(NamedTuple):
    k: str                  # 'K3'
    lesson: str             # the lesson slug of the map row
    tiers: tuple            # full tier names
    mode: str               # one of MODES
    fn: object
    answer: str             # the map row's answer format
    concept: bool = False

    @property
    def name(self):
        return self.fn.__name__

    @property
    def key(self):
        return f'{self.k}/{self.name}'


_REGISTRY: list = []


def row(k):
    """The map row of a K-number: (lesson, K, name, sections, lines, tiers, answer, what)."""
    if k not in _ROWS:
        raise ValueError(f'{k} is not a kind of maths67_kinds_map.KINDS')
    return _ROWS[k]


def _register(k, tiers, mode, concept=False):
    lesson, _k, _name, _secs, _lines, map_tiers, answer, _what = row(k)
    tiers = tiers or map_tiers
    if any(t not in map_tiers for t in tiers):
        raise ValueError(f'{k}: tiers {tiers!r} are not all among the map\'s {map_tiers!r}')
    if answer in ('mcq', 'svg') and mode != 'mcq':
        raise ValueError(f'{k}: the map gives it multiple choice ({answer}); register it with @mcq_kind')
    if answer == 'concept' and not (mode == 'practice' and concept):
        raise ValueError(f'{k}: the map marks it concept; register it with @practice_kind(..., concept=True)')
    if answer in KM.TYPED and mode != 'practice':
        raise ValueError(f'{k}: the map gives it a typed answer ({answer}); register it with @practice_kind')
    full = tuple(TIER_LETTERS[c] for c in tiers)

    def deco(fn):
        @functools.wraps(fn)
        def served(tier):
            out = tidy_output(fn(tier))
            return exact_for_3p(out) if lesson.startswith('3p_') else out
        _REGISTRY.append(Kind(k, lesson, full, mode, served, answer, concept))
        return fn                    # kinds that reuse another call it directly; the outer kind tidies once
    return deco


# ---------------------------------------------------------------------------------------------------------------------
# Tidying the TeX of questions and solutions (Phase 6 review): the templates print a coefficient 1, a +0, a double
# sign, (x) in brackets or a number in brackets now and then. These rules rewrite only the inside of \( ... \), never
# the key or the options (option notes and solvers read the options as written).
# ---------------------------------------------------------------------------------------------------------------------

_MATH = re.compile(r'\\\((.*?)\\\)', re.S)
_ONE = re.compile(r"(?<![\w.\\}\]'^_])1(?=[a-zA-Z](?![a-zA-Z])|\\pi\b|\\ln\b|\\sin\b|\\cos\b|\\vec\b|e\^)")
_ONE_BRACKET = re.compile(r'(?<=[+\-−(=])1(?=\()')
_PLUS_ZERO = re.compile(r'\+0(?![\d.])(?=\s*(?:[)}=]|\\right|$))')
_POWER_ONE = re.compile(r'\^\{1\}')
_SUBSCRIPT_END = re.compile(r'_(\{[^{}]*\}|\w)\s*$')


def _drop_power_one(t):
    # x^{1} -> x, but never an upper bound: \int_{0}^{1}, \sum_{k=0}^{1}, [F(x)]_0^{1}
    out, last = [], 0
    for m in _POWER_ONE.finditer(t):
        if not _SUBSCRIPT_END.search(t[:m.start()]):
            out.append(t[last:m.start()])
            last = m.end()
    out.append(t[last:])
    return ''.join(out)
_X_AFTER = re.compile(r'(?<=\d\))\(x\)')
_X_BEFORE = re.compile(r"(?<![A-Za-z'\\}])\(x\)(?=\^|\()")
_TIMES_NUM = re.compile(r'(\\times|\\cdot)\s*\((\d+(?:\.\d+)?)\)')
_TIMES_NEG = re.compile(r'(\\times|\\cdot)\s*([-−])(\d+(?:\.\d+)?)')          # 2 × −3 -> 2 × (−3)
_NUM_BRACKET = re.compile(r"(?<![A-Za-z0-9'\])}_^\\])\((\d+(?:\.\d+)?)\)")
_ZERO_PLUS = re.compile(r'(^|[=(]\s*)0\s*\+\s*(?=\d*[a-zA-Z])')            # 0+2n -> 2n, never 0+2\times(...)
_ZERO_MINUS = re.compile(r'(^|[=(]\s*)0\s*([-−])(?=\d*[a-zA-Z])')
_DOUBLE_LEAD = re.compile(r'(^|[(={])\s*[-−]\s*[-−]')
_DOUBLE = re.compile(r'[-−]\s*[-−]')
_PLUS_MINUS = re.compile(r'\+\s*([-−])')


def _num_bracket(m):
    # (5) -> 5 unless a factor or a function name stands just before it: 4 (3), f(3), x (2) keep their brackets
    before = m.string[:m.start()].rstrip()
    if before and (before[-1].isalnum() or before[-1] in ")}]'_^"):
        return m.group(0)
    return m.group(1)


def _dedupe_equal_sides(t):
    parts = t.split('=')
    if len(parts) < 3:               # a = a on its own is a check (a point put into an equation): keep it
        return t
    out = [parts[0]]
    for p in parts[1:]:
        if p.strip() and p.strip() == out[-1].strip():
            continue
        out.append(p)
    return '='.join(out) if len(out) > 1 else out[0]


_SQRT_INT = re.compile(r'\\sqrt\{(\d+)\}(?!\s*=)')          # not when the solution writes √64 = 8 itself
_CHAIN_REPEAT = re.compile(r'(=\s*((?:(?!\\\)).)+?)\s*\\\))\s*\\\(\s*=\s*\2\s*\\\)')


def _sqrt_square(m):
    n = int(m.group(1))
    r = int(round(n ** 0.5))
    return str(r) if r * r == n else m.group(0)


def tidy_tex(text, solution=False):
    def fix(m):
        t = m.group(1)
        if solution:                                     # √49 -> 7 in a solution (never in a question)
            t = _SQRT_INT.sub(_sqrt_square, t)
        t = _PLUS_ZERO.sub('', t)
        t = _ZERO_PLUS.sub(r'\1', t)
        t = _ZERO_MINUS.sub(r'\1\2', t)
        t = _drop_power_one(t)
        t = _ONE.sub('', t)
        t = _ONE_BRACKET.sub('', t)
        t = _X_AFTER.sub('x', t)
        t = _X_BEFORE.sub('x', t)
        t = _TIMES_NUM.sub(r'\1 \2', t)
        t = _TIMES_NEG.sub(r'\1(\2\3)', t)
        t = _NUM_BRACKET.sub(_num_bracket, t)
        t = _DOUBLE_LEAD.sub(r'\1', t)
        t = _DOUBLE.sub('+', t)
        t = _PLUS_MINUS.sub(r'\1', t)
        t = t.replace(r'\sqrt[2]{', r'\sqrt{')
        t = _dedupe_equal_sides(t)
        return r'\(' + t + r'\)'
    if not (isinstance(text, str) and '\\(' in text):
        return text
    text = _MATH.sub(fix, text)
    # a chain split over segments that now repeats itself: \(= 15\) \(= 15\) -> \(= 15\)
    return _CHAIN_REPEAT.sub(r'\1', text)


def exact_for_3p(out):
    """3P answers are 3 significant figures unless the question says otherwise (Phase 6 review): a typed number or
    fraction whose exact key has more than 3 significant figures gets 'Give the exact value.' (before any table or
    drawing), unless the question already says how to give it."""
    from fractions import Fraction
    from generators.eursc.maths67_kinds_tools import sig3
    if not isinstance(out, dict):
        return out
    extra = out.get('extra') or {}
    if extra.get('answer_type') not in ('number', 'fraction'):
        return out
    q = out.get('q') or ''
    if re.search(r'exact|rounding|significant|decimal place', q, re.I):
        return out
    try:
        v = Fraction(str(extra.get('correct_answer_raw', '')).split('|')[0])
    except (ValueError, ZeroDivisionError):
        return out
    if Fraction(sig3(v)) == v:
        return out
    cut = min([i for i in (q.find('<table'), q.find('<div'), q.find('<svg'), q.find('<p>')) if i >= 0] or [len(q)])
    return dict(out, q=q[:cut].rstrip() + ' Give the exact value.' + q[cut:])


def tidy_output(out):
    if isinstance(out, dict):
        out = dict(out, q=tidy_tex(out.get('q')), s=tidy_tex(out.get('s'), solution=True))
    elif isinstance(out, tuple) and len(out) == 6:
        out = (tidy_tex(out[0]), tidy_tex(out[1], solution=True)) + tuple(out[2:])
    return out


def practice_kind(k, tiers=None, *, concept=False):
    return _register(k, tiers, 'practice', concept)


def mcq_kind(k, tiers=None):
    return _register(k, tiers, 'mcq')


@functools.lru_cache(maxsize=None)
def all_kinds():
    """Every registered kind (the domain modules are imported on first use)."""
    import importlib
    for mod in MODULES:
        importlib.import_module(f'generators.eursc.{mod}')
    return tuple(_REGISTRY)


@functools.lru_cache(maxsize=None)
def kinds_for(lesson, tier, mode=None):
    """The kinds of one lesson and tier, in registry order (``mode`` None: both modes)."""
    return tuple(k for k in all_kinds() if k.lesson == lesson and tier in k.tiers and (mode is None or k.mode == mode))


def lessons_with_kinds():
    return {k.lesson for k in all_kinds()}
