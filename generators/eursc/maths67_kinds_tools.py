"""Helpers shared by the S6-S7 kinds (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md).

Keys are written in the small syntax the S6-S7 checkers and the verification reader both read: 3-4i, 2*sqrt(5),
ln(3)/2, e^(2*x), 2*e^(i*pi/3), pi/6 (see ``answer_checkers_s67`` and ``gcse_verify/solvers_eursc67_read``). Angles in
units of π are Fractions: 2/3 is 2π/3.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction as F

import sympy as sp

F_, I_, D_ = 'foundational', 'intermediate', 'difficult'
NONUNIT = tuple(v for v in range(-6, 7) if abs(v) >= 2)
# the special angles in ]−π, π], in units of π
SPECIAL = tuple(F(k, d) for d, ks in ((6, (-5, -1, 1, 5)), (4, (-3, -1, 1, 3)), (3, (-2, -1, 1, 2)), (2, (-1, 1)), (1, (0, 1)))
                for k in ks)
ORDINAL = {2: 'square', 3: 'cube', 4: 'fourth', 5: 'fifth', 6: 'sixth', 8: 'eighth'}


def cx(re_, im):
    """a + bi with whole a and b, as the lessons write it: 3-4i, -2+i, 5i, 3 (TeX and key alike)."""
    out = str(re_) if re_ else ''
    if im:
        coef = '' if abs(im) == 1 else str(abs(im))
        out += ('-' if im < 0 else ('+' if out else '')) + f'{coef}i'
    return out or '0'


def key(v):
    """A SymPy value in the key syntax: sqrt(3)/2, ln(3), e^(2*x), 1 + sqrt(3)*i, 2^(1/3)."""
    s = sp.sstr(v)
    s = s.replace('**', '^').replace('log(', 'ln(').replace('exp(', 'e^(')
    s = re.sub(r'\bI\b', 'i', s)
    s = re.sub(r'\bE\b', 'e', s)
    return s.replace(' ', '')


def tex(v):
    """A SymPy value in TeX, the lessons' way: \\ln 3 (not log), i, e^{2x}."""
    return sp.latex(v, ln_notation=True, imaginary_unit='i')


def chain(*parts):
    """Equal expressions as separate inline formulas, so that a phone can wrap the line: \\(a\\) \\(= b\\) \\(= c\\)."""
    return r'\(' + parts[0] + r'\)' + ''.join(r' \(= ' + q + r'\)' for q in parts[1:])


def frac_tex(x, sign=True):
    """A Fraction in TeX with the minus in front: -\\frac{2}{3}, 3."""
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    return ('-' if x < 0 and sign else '') + rf'\frac{{{abs(x.numerator)}}}{{{x.denominator}}}'


def par(v):
    """A number as a term after a sign: 4, (−4) in brackets only when negative (TeX minus)."""
    return str(v) if v >= 0 else f'({v})'


def frac_key(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f'{x.numerator}/{x.denominator}'


def angle_tex(t):
    """An angle t·π in TeX: 0, \\pi, -\\frac{\\pi}{4}, \\frac{2\\pi}{3}."""
    t = F(t)
    if t == 0:
        return '0'
    sign = '-' if t < 0 else ''
    n, d = abs(t.numerator), t.denominator
    top = r'\pi' if n == 1 else rf'{n}\pi'
    return sign + (top if d == 1 else rf'\frac{{{top}}}{{{d}}}')


def angle_key(t):
    """An angle t·π in the key syntax: 0, pi, -pi/4, 2*pi/3."""
    t = F(t)
    if t == 0:
        return '0'
    sign = '-' if t < 0 else ''
    n, d = abs(t.numerator), t.denominator
    top = 'pi' if n == 1 else f'{n}*pi'
    return sign + (top if d == 1 else f'{top}/{d}')


def reduce_angle(t):
    """t (units of π) brought into ]−1, 1]."""
    t = F(t)
    while t <= -1:
        t += 2
    while t > 1:
        t -= 2
    return t


def exp_tex(r, t):
    """r·e^{iθ} in TeX: 3e^{i\\frac{\\pi}{4}}, e^{-i\\pi}, \\sqrt{2}e^{i\\frac{3\\pi}{4}}."""
    t = F(t)
    r_tex = '' if r == 1 else tex(r)
    a = angle_tex(abs(t))
    inner = r'i\pi' if abs(t) == 1 else ((r'i\,' if a[0].isdigit() else 'i') + a if t else '0')
    return rf'{r_tex}e^{{{"-" if t < 0 else ""}{inner}}}'


def exp_key(r, t):
    """r·e^{iθ} as a key: 3*e^(i*pi/4), e^(-i*pi), sqrt(2)*e^(i*3*pi/4)."""
    t = F(t)
    body = '0' if t == 0 else ('-' if t < 0 else '') + 'i*' + angle_key(abs(t))
    return ('' if r == 1 else key(r) + '*') + f'e^({body})'


def rounded(value, places):
    """``value`` (a Fraction, float or SymPy number) rounded half up to ``places`` decimal places, as text."""
    from generators.shared.rounding import fmt_dp
    from decimal import Decimal
    if isinstance(value, F):
        value = Decimal(value.numerator) / Decimal(value.denominator)
    elif not isinstance(value, Decimal):
        value = Decimal(repr(float(sp.N(value, 30))))
    return fmt_dp(value, places)


def exact_note(value, text=' Give the exact value.'):
    """``text`` when the 3 s.f. rounding of ``value`` is not ``value`` itself: 3P answers are 3 s.f. unless the question
    asks for the exact value (Phase 6 review), so a question with an exact key longer than that says so."""
    from fractions import Fraction
    return '' if Fraction(sig3(value)) == Fraction(value) else text


def sig3(value):
    """``value`` to 3 significant figures, as text (GDC answers): 4.62, 0.0347, 1230."""
    v = float(sp.N(value, 30))
    if v == 0:
        return '0'
    places = 2 - int(math.floor(math.log10(abs(v))))
    from decimal import Decimal, ROUND_HALF_UP
    q = Decimal(repr(v)).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP) if places > 0 else \
        Decimal(repr(v)).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    text = format(q, 'f')
    return text


def unit_of(text):
    """The unit of the last place of a rounded value: 4.62 -> 0.01, 1230 -> 10, 7 -> 1."""
    if '.' in text:
        return '0.' + '0' * (len(text.split('.')[1]) - 1) + '1'
    digits = text.lstrip('-')
    zeros = len(digits) - len(digits.rstrip('0')) if digits != '0' else 0
    return str(10 ** max(zeros, 0)) if len(digits) > 3 else '1'


def rounded_key(text):
    """A rounded value as the key of the ``rounded`` checker: '4.62|0.01'."""
    return f'{text}|{unit_of(text)}'


# ---------------------------------------------------------------------------------------------------------------------
# Intervals in the lessons' notation: ]a, b], [c, +∞[ (key text and TeX)
# ---------------------------------------------------------------------------------------------------------------------

def _end_key(v):
    if v == sp.oo:
        return '+oo'
    if v == -sp.oo:
        return '-oo'
    return key(v if isinstance(v, sp.Basic) else sp.nsimplify(v))


def _end_tex(v):
    if v == sp.oo:
        return r'+\infty'
    if v == -sp.oo:
        return r'-\infty'
    return tex(v if isinstance(v, sp.Basic) else sp.nsimplify(v))


def ivl(lo, hi, lo_closed=False, hi_closed=False):
    """An interval as a key: ]-oo, 4], [ln(2), +oo[ (∞ is never closed)."""
    left = '[' if lo_closed and lo != -sp.oo else ']'
    right = ']' if hi_closed and hi != sp.oo else '['
    return f'{left}{_end_key(lo)}, {_end_key(hi)}{right}'


def ivl_tex(lo, hi, lo_closed=False, hi_closed=False):
    left = '[' if lo_closed and lo != -sp.oo else ']'
    right = ']' if hi_closed and hi != sp.oo else '['
    return rf'\left{left}{_end_tex(lo)},\,{_end_tex(hi)}\right{right}'


def union(*parts):
    return ' U '.join(parts)


def union_tex(*parts):
    return r'\cup '.join(parts)


def set_key(s):
    """A SymPy set (an interval, a union, the reals, the reals without points) as a key."""
    if s == sp.S.Reals:
        return 'R'
    if isinstance(s, sp.Complement) and s.args[0] == sp.S.Reals:
        return 'R\\{' + ', '.join(key(p) for p in sorted(s.args[1], key=lambda v: float(v))) + '}'
    if isinstance(s, sp.Union):
        return union(*(set_key(a) for a in sorted(s.args, key=lambda a: float(a.inf))))
    if isinstance(s, sp.Interval):
        return ivl(s.start, s.end, not s.left_open, not s.right_open)
    raise ValueError(f'no key for the set {s}')


def set_tex(s):
    if s == sp.S.Reals:
        return r'\mathbb{R}'
    if isinstance(s, sp.Complement) and s.args[0] == sp.S.Reals:
        return r'\mathbb{R}\setminus\{' + ',\\,'.join(tex(p) for p in sorted(s.args[1], key=lambda v: float(v))) + r'\}'
    if isinstance(s, sp.Union):
        return union_tex(*(set_tex(a) for a in sorted(s.args, key=lambda a: float(a.inf))))
    if isinstance(s, sp.Interval):
        return ivl_tex(s.start, s.end, not s.left_open, not s.right_open)
    raise ValueError(f'no TeX for the set {s}')


X = sp.Symbol('x', real=True)


def fx(expr_key):
    """A function of x from its key text, through the same safe parser as the checkers (generator side)."""
    from generators.shared.answer_checkers_s67 import parse_math
    return parse_math(expr_key, ('x',)).subs(sp.Symbol('x', real=True), X)


def solve_set(rel):
    """The real solutions of an inequality or condition in x, as a SymPy set."""
    return sp.solveset(rel, X, sp.S.Reals)
