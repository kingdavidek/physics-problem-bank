"""Solvers for the S7 5P analysis kinds (functions, limits, derivatives, integrals), from the recorded inputs only.

See ``solvers_eursc_maths67`` for the rules and the atoms. Every function here is written from the maths and imports
nothing from the generators.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction

import sympy

from . import core
from .registry import fr, solver
from .solvers_eursc_maths67 import (
    PI, approx, approx_sf, exact, infinite_pick, q_frac, read_value, typed_slip, value_pick,
)

F = Fraction
I = sympy.I


def _rat(x):
    x = F(x)
    return sympy.Rational(x.numerator, x.denominator)


# ---------------------------------------------------------------------------------------------------------------------
# 5p_trig_functions
# ---------------------------------------------------------------------------------------------------------------------

def _sum_periods(i):
    T1, T2 = F(2) / abs(fr(i['p'])), F(2) / abs(fr(i['q']))
    k = 1
    while (k * T1 / T2).denominator != 1:
        k += 1
        if k > 100:
            raise core.Cannot('no common period')
    return T1, T2, k * T1


@solver('m67_trig_period')
def _trig_period(a=None, form=None, p=None, q=None):
    if form == 'sum':
        return [_sum_periods({'p': p, 'q': q})[2]]
    return [F(2) / abs(fr(a))]


@typed_slip('k67.period_sum_one_wave', 'm67_trig_period')
def _slip_period_one(i):
    T1, T2, _ = _sum_periods(i)
    return [_rat(max(T1, T2))]


@typed_slip('k67.period_sum_product', 'm67_trig_period')
def _slip_period_product(i):
    T1, T2, _ = _sum_periods(i)
    return [_rat(T1 * T2)]


@typed_slip('k67.period_times', 'm67_trig_period')
def _slip_period_times(i):
    return [_rat(F(2) * abs(fr(i['a'])))]


@typed_slip('k67.period_half_turn', 'm67_trig_period')
def _slip_period_half(i):
    return [_rat(F(1) / abs(fr(i['a'])))]


# ---------------------------------------------------------------------------------------------------------------------
# Sets, functions and helpers
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc_maths67 import X, function_pick, same, same_function, set_pick, tuple_pick  # noqa: E402

OO = sympy.oo
R = sympy.Reals
Iv = sympy.Interval


def _n(v):
    return sympy.Integer(int(v))


def _sign(v):
    return int(bool(v > 0)) - int(bool(v < 0))


# ---------------------------------------------------------------------------------------------------------------------
# 5p_functions_review
# ---------------------------------------------------------------------------------------------------------------------

def _linear_condition(a, b, strict):
    """The x with ax + b > 0 (strict) or >= 0."""
    edge = sympy.Rational(-int(b), int(a))
    if int(a) > 0:
        return Iv(edge, OO, strict, True)
    return Iv(-OO, edge, True, strict)


@solver('m67_domain')
def _domain(form, a=None, b=None, c=None, k=None, p=None, q=None):
    if form == 'root':
        dom = _linear_condition(a, b, False)
    elif form == 'ln':
        dom = _linear_condition(a, b, True)
    elif form == 'frac':
        dom = sympy.Complement(R, sympy.FiniteSet(_n(c)))
    elif form == 'root_frac':          # b - x >= 0 and x != c, with c < b
        dom = sympy.Union(Iv(-OO, _n(c), True, True), Iv(_n(c), _n(b), True, False))
    elif form == 'ln_frac':            # x > p and x != c, with c > p
        dom = sympy.Union(Iv(_n(p), _n(c), True, True), Iv(_n(c), OO, True, True))
    elif form == 'ln_square':          # x^2 > k^2
        dom = sympy.Union(Iv(-OO, -_n(k), True, True), Iv(_n(k), OO, True, True))
    elif form == 'root_product':       # (x - p)(x - q) >= 0, p < q: outside the roots
        dom = sympy.Union(Iv(-OO, _n(p), True, False), Iv(_n(q), OO, False, True))
    else:
        raise core.Cannot(f'unknown form {form!r}')
    return [set_pick(dom, 'domain')]


@typed_slip('k67.domain_root_closed', 'm67_domain')
def _slip_domain_root(i):
    return [set_pick(_linear_condition(i['a'], i['b'], True), 'root condition taken as > 0')]


@typed_slip('k67.domain_closed', 'm67_domain')
def _slip_domain_closed(i):
    return [set_pick(_linear_condition(i['a'], i['b'], False), 'ln condition taken as >= 0')]


@typed_slip('k67.domain_one_condition', 'm67_domain')
def _slip_domain_one(i):
    if i['form'] == 'root_frac':
        return [set_pick(Iv(-OO, _n(i['b']), True, False), 'the root condition only')]
    return [set_pick(Iv(_n(i['p']), OO, True, True), 'the ln condition only')]


@typed_slip('k67.domain_one_side', 'm67_domain')
def _slip_domain_side(i):
    return [set_pick(Iv(_n(i['k']), OO, True, True), 'x > k only')]


@typed_slip('k67.domain_inside', 'm67_domain')
def _slip_domain_inside(i):
    return [set_pick(Iv(_n(i['p']), _n(i['q'])), 'between the roots')]


def _parab_on(a, h, k, p, q):
    f = lambda x: _n(a) * (x - _n(h)) ** 2 + _n(k)               # noqa: E731
    return f(_n(p)), f(_n(q)), f(_n(h))


@typed_slip('k67.range_endpoints_only', 'm67_range')
def _slip_range_ends(i):
    fp, fq, _ = _parab_on(i['a'], i['h'], i['k'], i['p'], i['q'])
    return [set_pick(Iv(min(fp, fq), max(fp, fq)), 'the values at the ends only')]


@solver('m67_range')
def _range(form, fn=None, lam=None, c=None, a=None, h=None, k=None, p=None, q=None):
    if form == 'parab_on':
        if not _n(p) <= _n(h) <= _n(q):
            raise core.Cannot('the vertex is outside the interval')
        fp, fq, fh = _parab_on(a, h, k, p, q)
        values = (fp, fq, fh)
        return [set_pick(Iv(min(values), max(values)), 'range')]
    if form in ('trig', 'trig_neg'):
        ends = sorted((_n(lam) * s + _n(c) for s in (-1, 1)))     # sin and cos take every value of [-1, 1]
        rng = Iv(ends[0], ends[1])
    elif form == 'parab':                                          # a(x - h)^2 + k: k is reached at x = h
        rng = Iv(_n(k), OO, False, True) if int(a) > 0 else Iv(-OO, _n(k), True, False)
    elif form == 'exp':                                            # lam e^x + c: e^x takes every value > 0
        rng = Iv(_n(c), OO, True, True) if int(lam) > 0 else Iv(-OO, _n(c), True, True)
    else:
        raise core.Cannot(f'unknown form {form!r}')
    return [set_pick(rng, 'range')]


@typed_slip('k67.range_forgot_shift', 'm67_range')
def _slip_range_shift(i):
    return [set_pick(Iv(-abs(_n(i['lam'])), abs(_n(i['lam']))), 'the range without the added number')]


@typed_slip('k67.range_parabola_direction', 'm67_range')
def _slip_range_parab(i):
    k = _n(i['k'])
    return [set_pick(Iv(-OO, k, True, False) if int(i['a']) > 0 else Iv(k, OO, False, True), 'the other direction')]


@typed_slip('k67.range_exp_closed', 'm67_range')
def _slip_range_exp(i):
    c = _n(i['c'])
    return [set_pick(Iv(c, OO, False, True) if int(i['lam']) > 0 else Iv(-OO, c, True, False), 'the end included')]


def parity_of(f):
    """'Even', 'Odd' or 'Neither', from f(-x) compared with f(x) and -f(x) at sample points."""
    g = f.subs(X, -X)
    if same_function(g, f):
        return 'Even'
    if same_function(g, -f):
        return 'Odd'
    return 'Neither'


@solver('m67_parity')
def _parity(fn):
    want = parity_of(read_value(fn))
    return [core.Pick(lambda t, w=want: core.norm_text(t) == core.norm_text(w), want)]


_STRICT = {'>': True, '<': True, '>=': False, '<=': False}
_WANTS = {'>': 1, '>=': 1, '<': -1, '<=': -1}


def sign_table(tops, bottoms, rel):
    """The solution set of prod(x - t) / prod(x - b) rel 0, from a sign table (simple roots and poles)."""
    points = sorted(set(tops) | set(bottoms))
    edges = [-OO] + points + [OO]
    out = sympy.EmptySet
    for lo, hi in zip(edges, edges[1:]):
        if lo == -OO:
            probe = hi - 1
        elif hi == OO:
            probe = lo + 1
        else:
            probe = (lo + hi) / 2
        sign = 1
        for r in list(tops) + list(bottoms):
            sign *= _sign(probe - r)
        if sign == _WANTS[rel]:
            out = sympy.Union(out, Iv(lo, hi, True, True))
    if not _STRICT[rel]:
        out = sympy.Union(out, sympy.FiniteSet(*tops))
    return out


def _sign_parts(i):
    p, q = _n(i['p']), _n(i['q'])
    if i['form'] == 'product':
        return [p, q], []
    if i['form'] == 'quotient':
        return [p], [q]
    return [p, q], [_n(i['r'])]


@solver('m67_sign_solve')
def _sign_solve(form, rel, p, q, r=None):
    tops, bottoms = _sign_parts({'form': form, 'p': p, 'q': q, 'r': r})
    return [set_pick(sign_table(tops, bottoms, rel), 'solution')]


@typed_slip('k67.sign_reversed', 'm67_sign_solve')
def _slip_sign_reversed(i):
    tops, bottoms = _sign_parts(i)
    flipped = {'>': '<', '<': '>', '>=': '<=', '<=': '>='}[i['rel']]
    return [set_pick(sign_table(tops, bottoms, flipped), 'the other sign')]


@typed_slip('k67.sign_pole_included', 'm67_sign_solve')
def _slip_sign_pole(i):
    tops, bottoms = _sign_parts(i)
    return [set_pick(sympy.Union(sign_table(tops, bottoms, i['rel']), sympy.FiniteSet(*bottoms)), 'the pole included')]


def _bisect(p, q, a, steps):
    f = lambda v: v ** 3 + F(p) * v + F(q)      # noqa: E731
    lo, hi, other = F(a), F(a) + 1, None
    for _ in range(int(steps)):
        m = (lo + hi) / 2
        if _sign(f(lo)) != _sign(f(m)):
            lo, hi, other = lo, m, (m, hi)
        else:
            lo, hi, other = m, hi, (lo, m)
    return (lo, hi), other


@solver('m67_bisection')
def _bisection(p, q, a, steps):
    (lo, hi), _ = _bisect(p, q, a, steps)
    return [set_pick(Iv(_rat(lo), _rat(hi)), 'the interval kept')]


@typed_slip('k67.bisection_wrong_half', 'm67_bisection')
def _slip_bisection(i):
    _, (lo, hi) = _bisect(i['p'], i['q'], i['a'], i['steps'])
    return [set_pick(Iv(_rat(lo), _rat(hi)), 'the other half')]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_composite_inverse
# ---------------------------------------------------------------------------------------------------------------------

def _compose(i):
    f, g = read_value(i['f']), read_value(i['g'])
    fg, gf = f.subs(X, g), g.subs(X, f)
    return (fg, gf) if i['order'] == 'fg' else (gf, fg)


@solver('m67_compose')
def _compose_solver(f, g, order):
    want, _ = _compose({'f': f, 'g': g, 'order': order})
    return [function_pick(want, f'({order[0]}∘{order[1]})(x)')]


@typed_slip('k67.compose_order', 'm67_compose')
def _slip_compose_order(i):
    return [function_pick(_compose(i)[1], 'the other order')]


@typed_slip('k67.compose_product', 'm67_compose')
def _slip_compose_product(i):
    return [function_pick(read_value(i['f']) * read_value(i['g']), 'f(x) g(x)')]


@solver('m67_comp_domain')
def _comp_domain(form, k=None):
    k = _n(k) if k is not None else None
    dom = {
        'ln_k2_minus_x2': lambda: Iv(-k, k, True, True),
        'ln_x2_minus_k2': lambda: sympy.Union(Iv(-OO, -k, True, True), Iv(k, OO, True, True)),
        'sqrt_ln': lambda: Iv(1, OO, False, True),                     # x > 0 and ln x >= 0
        'sqrt_ln_shift': lambda: Iv(k + 1, OO, False, True),           # x - k > 0 and x - k >= 1
        'recip_exp': lambda: sympy.Complement(R, sympy.FiniteSet(sympy.log(k))),
        'ln_exp': lambda: Iv(sympy.log(k), OO, True, True),
    }[form]()
    return [set_pick(dom, 'domain')]


@typed_slip('k67.domain_one_side', 'm67_comp_domain')
def _slip_comp_side(i):
    k = _n(i['k'])
    return [set_pick(Iv(-OO, k, True, True) if i['form'] == 'ln_k2_minus_x2' else Iv(k, OO, True, True), 'one side')]


@typed_slip('k67.domain_one_condition', 'm67_comp_domain')
def _slip_comp_one(i):
    edge = 0 if i['form'] == 'sqrt_ln' else _n(i['k'])
    return [set_pick(Iv(edge, OO, True, True), 'the ln condition only')]


@typed_slip('k67.domain_closed', 'm67_comp_domain')
def _slip_comp_closed(i):
    return [set_pick(Iv(sympy.log(_n(i['k'])), OO, False, True), 'the end included')]


def inner_of(f):
    """The inner function of e^u, ln u, sqrt(u) or u^n (as the reader builds them)."""
    if isinstance(f, (sympy.exp, sympy.log)):
        return f.args[0]
    if isinstance(f, sympy.Pow) and f.args[0] != sympy.E:
        return f.args[0]
    raise core.Cannot(f'no inner function in {f}')


@solver('m67_chain')
def _chain(fn):
    return [function_pick(sympy.diff(read_value(fn), X), "h'(x)")]


@typed_slip('k67.chain_forgot_inner', 'm67_chain')
def _slip_chain(i):
    f = read_value(i['fn'])
    return [function_pick(sympy.diff(f, X) / sympy.diff(inner_of(f), X), "h'(x) without u'")]


@solver('m67_inverse_point')
def _inverse_point(a, b):
    return [tuple_pick((b, a), 'the swapped point')]


@typed_slip('k67.inverse_point_same', 'm67_inverse_point')
def _slip_inverse_point(i):
    return [tuple_pick((i['a'], i['b']), 'the same point')]


def inverse_pick(f, what):
    """The key g is f's inverse: g(f(x)) = x and f(g(x)) = x wherever both sides are real (at least four checks)."""
    def test(text):
        try:
            g = read_value(text)
        except (core.Cannot, TypeError, ValueError, ZeroDivisionError):
            return False
        checks = 0
        for outer, inner in ((g, f), (f, g)):
            for x0 in (0.37, 0.81, 1.23, 2.29, 3.41, 5.37, 8.13, 12.7, -0.43, -1.27, -3.05, -6.23):
                try:
                    mid = complex(sympy.N(inner.subs(X, x0), 30))
                    if abs(mid.imag) > 1e-9 or not math.isfinite(mid.real):
                        continue
                    back = complex(sympy.N(outer.subs(X, mid.real), 30))
                except (TypeError, ValueError, ZeroDivisionError):
                    continue
                if abs(back.imag) > 1e-9 or not math.isfinite(back.real):
                    continue
                if not abs(back.real - x0) <= 1e-9 * max(1.0, abs(x0)):
                    return False
                checks += 1
        return checks >= 4
    return core.Pick(test, what)


@solver('m67_inverse_formula')
def _inverse_formula(fn):
    return [inverse_pick(read_value(fn), 'the inverse of f')]


@typed_slip('k67.inverse_reciprocal', 'm67_inverse_formula')
def _slip_inverse_recip(i):
    return [function_pick(1 / read_value(i['fn']), '1/f(x)')]


def _meet_roots(form, c):
    """The solutions of f(x) = x before and after the check: (kept, rejected)."""
    c = _n(c)
    if form in ('square', 'root'):           # x^2 - x - c = 0 (squared for the root), x >= 0
        b0, c0, keep = -1, -c, lambda v: v >= 0
    elif form == 'shifted':                  # x^2 - 3x + c = 0, x >= 1
        b0, c0, keep = -3, c, lambda v: v >= 1
    else:
        raise core.Cannot(form)
    disc = b0 * b0 - 4 * c0
    roots = [(-b0 + s * sympy.sqrt(disc)) / 2 for s in (1, -1)]
    return [r for r in roots if keep(r)], [r for r in roots if not keep(r)]


@solver('m67_meet')
def _meet(form, c):
    kept, _ = _meet_roots(form, c)
    if len(kept) != 1:
        raise core.Cannot(f'{len(kept)} meeting points')
    return [exact(kept[0], 'x')]


@typed_slip('k67.meet_check', 'm67_meet')
def _slip_meet(i):
    return _meet_roots(i['form'], i['c'])[1]


_COMPOSITE_METHODS = {'value': 'inside out', 'domain': 'condition for the inner', 'derivative': 'chain rule',
                      'inverse': 'swap', 'exists': 'horizontal line'}


@solver('m67_method_composite')
def _method_composite(task):
    words = _COMPOSITE_METHODS[task]
    return [core.Pick(lambda t, w=words: w in core.norm_text(t), words)]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_trig_functions (exact values from the reference angle and the quadrant)
# ---------------------------------------------------------------------------------------------------------------------

_FIRST = {F(0): (0, 1), F(1, 6): (sympy.Rational(1, 2), sympy.sqrt(3) / 2), F(1, 4): (sympy.sqrt(2) / 2, sympy.sqrt(2) / 2),
          F(1, 3): (sympy.sqrt(3) / 2, sympy.Rational(1, 2)), F(1, 2): (1, 0)}


def sin_cos(t):
    """(sin tπ, cos tπ) exactly, for t a multiple of 1/6 or 1/4."""
    t = F(t) % 2
    if t <= F(1, 2):
        ref, ss, cs = t, 1, 1
    elif t <= 1:
        ref, ss, cs = 1 - t, 1, -1
    elif t <= F(3, 2):
        ref, ss, cs = t - 1, -1, -1
    else:
        ref, ss, cs = 2 - t, -1, 1
    s0, c0 = _FIRST[ref]
    return ss * sympy.nsimplify(s0), cs * sympy.nsimplify(c0)


def _trig_value(fn, t):
    s_, c_ = sin_cos(q_frac(t))
    if fn == 'sin':
        return s_
    if fn == 'cos':
        return c_
    if c_ == 0:
        raise core.Cannot('tan undefined')
    return sympy.radsimp(s_ / c_)


@solver('m67_trig_exact')
def _trig_exact(fn, t):
    return [exact(_trig_value(fn, t), f'{fn}({t}π)')]


@typed_slip('k67.exact_sign', 'm67_trig_exact')
def _slip_exact_sign(i):
    return [-_trig_value(i['fn'], i['t'])]


@typed_slip('k67.exact_sin_cos', 'm67_trig_exact')
def _slip_exact_swap(i):
    return [_trig_value({'sin': 'cos', 'cos': 'sin'}[i['fn']], i['t'])]


@solver('m67_tan_asymptote')
def _tan_asymptote(lo, hi, b=1):
    # tan(bx) has its asymptotes where bx = π/2 + kπ
    lo, hi, b = q_frac(lo), q_frac(hi), int(b)
    found = [(F(1, 2) + k) / b for k in range(math.floor(lo * b) - 2, math.ceil(hi * b) + 2) if lo < (F(1, 2) + k) / b < hi]
    if len(found) != 1:
        raise core.Cannot(f'{len(found)} asymptotes')
    return found


@typed_slip('k67.tan_asymptote_not_halved', 'm67_tan_asymptote')
def _slip_tan_not_halved(i):
    # the asymptotes of tan x, not of tan(bx): bx's value taken as x
    b = int(i.get('b', 1))
    return [_rat(_tan_asymptote(i['lo'], i['hi'], b)[0] * b)] if b != 1 else []


@typed_slip('k67.tan_zero_not_asymptote', 'm67_tan_asymptote')
def _slip_tan_zero(i):
    lo, hi = q_frac(i['lo']), q_frac(i['hi'])
    return [_rat(k) for k in range(math.floor(lo), math.ceil(hi) + 1) if lo < k < hi]


def count_trig(fn, a, m):
    """How many x in [0, 2π] solve fn(ax) = m: list u = ax in [0, 2aπ] from the principal angle, both families."""
    m = read_value(m) if isinstance(m, str) else sympy.nsimplify(m)
    a = int(a)
    if fn == 'sin':
        base = sympy.asin(m)
        families = (base, PI - base)
    else:
        base = sympy.acos(m)
        families = (base, -base)
    found = set()
    for start in families:
        for k in range(-2, a + 2):
            u = sympy.nsimplify(start + 2 * k * PI)
            if 0 <= float(u) <= float(2 * a * PI) + 1e-12:
                found.add(round(float(u), 9))
    return len(found)


@solver('m67_trig_count')
def _trig_count(fn, a, m):
    return [F(count_trig(fn, a, m))]


@typed_slip('k67.count_forgot_a', 'm67_trig_count')
def _slip_count_a(i):
    return [sympy.Integer(count_trig(i['fn'], 1, i['m']))]


def _trig_derivative_of(i):
    lam, a, b = _n(i['lam']), _n(i['a']), _n(i.get('b') or 0)
    u = a * X + b
    return {'sin': lam * a * sympy.cos(u), 'cos': -lam * a * sympy.sin(u), 'tan': lam * a / sympy.cos(u) ** 2}[i['fn']]


_T = {'sin': sympy.sin, 'cos': sympy.cos, 'tan': sympy.tan}


def _trig_f(i):
    lam, a = _n(i['lam']), _n(i['a'])
    if i.get('form') == 'power':
        return lam * _T[i['fn']](a * X) ** int(i['n'])
    if i.get('form') == 'product':
        return lam * X * _T[i['fn']](a * X)
    return None


@solver('m67_trig_derivative')
def _trig_derivative(fn, lam, a, b=0, form=None, n=None):
    i = {'fn': fn, 'lam': lam, 'a': a, 'b': b, 'form': form, 'n': n}
    if form in ('power', 'product'):
        return [function_pick(sympy.diff(_trig_f(i), X), "f'(x)")]
    return [function_pick(_trig_derivative_of(i), "f'(x)")]


@typed_slip('k67.chain_forgot_inner', 'm67_trig_derivative')
def _slip_trig_chain(i):
    if i.get('form') == 'power':
        return [function_pick(sympy.diff(_trig_f(i), X) / _n(i['a']), "f'(x) without the factor a")]
    return [function_pick(_trig_derivative_of(i) / _n(i['a']), "f'(x) without the factor a")]


@typed_slip('k67.chain_power_only', 'm67_trig_derivative')
def _slip_trig_power_only(i):
    # n u^(n−1) without u′
    if i.get('form') != 'power':
        return []
    return [function_pick(_n(i['lam']) * int(i['n']) * _T[i['fn']](_n(i['a']) * X) ** (int(i['n']) - 1), 'n u^(n−1)')]


@typed_slip('k67.product_rule_missing', 'm67_trig_derivative')
def _slip_trig_product(i):
    if i.get('form') != 'product':
        return []
    return [function_pick(_n(i['lam']) * sympy.diff(_T[i['fn']](_n(i['a']) * X), X), "u′ v′")]


@typed_slip('k67.cos_derivative_sign', 'm67_trig_derivative')
def _slip_trig_cos(i):
    return [function_pick(-_trig_derivative_of(i), "f'(x) with the sign changed")]


def _trig_limit_value(form, a, b):
    return F(int(b), int(a)) if form == 'flip' else F(int(a), int(b))      # 'two': sin(ax)/sin(bx) tends to a/b too


@solver('m67_trig_limit')
def _trig_limit(form, a, b):
    return [_trig_limit_value(form, a, b)]


@typed_slip('k67.limit_ratio_flipped', 'm67_trig_limit')
def _slip_limit_flip(i):
    return [_rat(1 / _trig_limit_value(i['form'], i['a'], i['b']))]


@typed_slip('k67.limit_sinx_x_1', 'm67_trig_limit')
def _slip_limit_1(i):
    return [sympy.Integer(1)]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_exp_log_functions
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_exp_simplify')
def _exp_simplify(form, a, b, c):
    a, b, c = int(a), int(b), int(c)
    k = a * b + c if form == 'power' else a + b - c      # (e^{ax})^b e^{cx}, or e^{ax} e^{bx} / e^{cx}
    return [function_pick(sympy.exp(k * X), f'e^({k}x)')]


@typed_slip('k67.power_of_power_add', 'm67_exp_simplify')
def _slip_exp_power(i):
    return [function_pick(sympy.exp((int(i['a']) + int(i['b']) + int(i['c'])) * X), 'the exponents added')]


def _ln_n(i):
    form, a, b = i['form'], F(i['a']), F(i['b'])
    if form == 'sum':
        return a * b
    if form == 'power_diff':
        return a ** int(i['k']) / b
    root = F(math.isqrt(int(a)))
    if root * root != a:
        raise core.Cannot('a is not a square')
    return root * b / F(i['c']) ** 2


@solver('m67_ln_single')
def _ln_single(form, a, b, c=None, k=None):
    return [exact(sympy.log(_rat(_ln_n({'form': form, 'a': a, 'b': b, 'c': c, 'k': k}))), 'ln N')]


@typed_slip('k67.ln_sum_not_product', 'm67_ln_single')
def _slip_ln_sum(i):
    return [sympy.log(_n(i['a']) + _n(i['b']))]


@typed_slip('k67.ln_power_as_factor', 'm67_ln_single')
def _slip_ln_power(i):
    a, b = F(i['a']), F(i['b'])
    if i['form'] == 'power_diff':
        return [sympy.log(_rat(int(i['k']) * a / b))]
    return [sympy.log(_rat(a / 2 * b / (2 * F(i['c']))))]


def _exp_root(i):
    a, b, c, d, e = (_n(i[k]) for k in 'abcde')
    inside = sympy.Rational(d - e, a)
    if inside <= 0:
        raise core.Cannot('no solution')
    return sympy.log(inside), b, c


@solver('m67_exp_equation')
def _exp_equation(a, b, c, d, e):
    ln_part, b, c = _exp_root({'a': a, 'b': b, 'c': c, 'd': d, 'e': e})
    return [exact((ln_part - c) / b, 'x')]


@typed_slip('k67.exp_eq_forgot_b', 'm67_exp_equation')
def _slip_exp_b(i):
    ln_part, _, c = _exp_root(i)
    return [ln_part - c]


def _exp_ln_set(i, slip=False):
    form = i['form']
    k = _n(i['k']) if 'k' in i else None
    c = _n(i['c']) if 'c' in i else None
    a = _n(i['a']) if 'a' in i else None
    if form == 'ln_x':            # ln x > k
        return Iv(sympy.exp(k), OO, True, True)
    if form == 'exp_x':           # e^x < k
        return Iv(-OO, sympy.log(k), True, True)
    if form == 'ln_shift':        # ln(x - c) < k: 0 < x - c < e^k
        return Iv(-OO if slip else c, c + sympy.exp(k), True, True)
    if form == 'exp_lin':         # e^{ax + c} > k: ax + c > ln k
        return Iv((sympy.log(k) - c) / a, OO, True, True)
    if form == 'ln_reflect':      # ln(c - x) > 0: c - x > 1
        return Iv(c - 1, OO, True, True) if slip else Iv(-OO, c - 1, True, True)
    if form == 'ln_le':           # ln(ax - c) <= k: 0 < ax - c <= e^k
        return Iv(-OO if slip else c / a, (sympy.exp(k) + c) / a, True, False)
    raise core.Cannot(f'unknown form {form!r}')


@solver('m67_exp_ln_inequality')
def _exp_ln_inequality(form, k=None, c=None, a=None):
    i = {n: v for n, v in (('form', form), ('k', k), ('c', c), ('a', a)) if v is not None}
    return [set_pick(_exp_ln_set(i), 'solution')]


@typed_slip('k67.ln_ineq_domain', 'm67_exp_ln_inequality')
def _slip_ineq_domain(i):
    return [set_pick(_exp_ln_set(i, slip=True), 'the domain left out')]


@typed_slip('k67.ln_ineq_direction', 'm67_exp_ln_inequality')
def _slip_ineq_direction(i):
    return [set_pick(_exp_ln_set(i, slip=True), 'the direction turned round')]


@solver('m67_exp_ln_derivative')
def _exp_ln_derivative(fn):
    return [function_pick(sympy.diff(read_value(fn), X), "f'(x)")]


@typed_slip('k67.product_rule_one_term', 'm67_exp_ln_derivative')
@typed_slip('k67.product_rule_one_term', 'm67_fs_derivative')
def _slip_product_rule(i):
    f = read_value(i['fn'])
    if not isinstance(f, sympy.Mul):
        raise core.Cannot('not a product')
    v = [t for t in f.args if isinstance(t, (sympy.exp, sympy.log))]
    if len(v) != 1:
        raise core.Cannot('no single e or ln factor')
    u = f / v[0]
    return [function_pick(sympy.diff(u, X) * sympy.diff(v[0], X), "u'v'")]


def _unequal_min(p, r, a, c):
    # p e^{ax} + r e^{-ax} + c: f′ = 0 where e^{2ax} = r/p
    f = int(p) * sympy.exp(int(a) * X) + int(r) * sympy.exp(-int(a) * X) + int(c)
    crit = sympy.solve(sympy.diff(f, X), X)
    if len(crit) != 1:
        raise core.Cannot('no single turning point')
    return sympy.nsimplify(sympy.simplify(f.subs(X, crit[0])))


@solver('m67_cosh_min')
def _cosh_min(a, c, lam=None, form=None, p=None, r=None):
    if form == 'unequal':
        return [F(str(_unequal_min(p, r, a, c)))]
    # e^{ax} + e^{-ax} >= 2 (AM-GM, equality at x = 0), so the least value is 2 lam + c (lam > 0)
    if int(lam) <= 0:
        raise core.Cannot('lam must be positive')
    return [F(2 * int(lam) + int(c))]


@typed_slip('k67.cosh_min_lambda', 'm67_cosh_min')
def _slip_cosh(i):
    return [sympy.Integer(int(i['lam']) + int(i['c']))]


@typed_slip('k67.cosh_min_at_zero', 'm67_cosh_min')
def _slip_cosh_zero(i):
    return [sympy.Integer(int(i['p']) + int(i['r']) + int(i['c']))] if i.get('form') == 'unequal' else []


_EXP_LN_METHODS = {'exp_alone': 'on its own', 'substitute': 'x = e', 'domain': 'domain first', 'factorise': 'common factor'}


@solver('m67_method_exp_ln')
def _method_exp_ln(form):
    words = _EXP_LN_METHODS[form]
    return [core.Pick(lambda t, w=words: w in core.norm_text(t), words)]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_limits_growth and 5p_asymptotes (each limit worked out again by SymPy's limit on the rebuilt function)
# ---------------------------------------------------------------------------------------------------------------------

def _limit(expr, point, side=0):
    """The limit of expr as x tends to point (a number, '+oo', '-oo'); side +1 from the right, -1 from the left."""
    target = {'+oo': OO, 'oo': OO, '-oo': -OO}.get(str(point))
    if target is None:
        target = sympy.Rational(str(point))
    if target in (OO, -OO) or not side:
        if target in (OO, -OO):
            return sympy.limit(expr, X, target)
        left, right = sympy.limit(expr, X, target, '-'), sympy.limit(expr, X, target, '+')
        if left != right:
            raise core.Cannot('the two one-sided limits differ')
        return right
    return sympy.limit(expr, X, target, '+' if int(side) > 0 else '-')


def lim_atom(v, what='limit'):
    if v == OO:
        return infinite_pick(1)
    if v == -OO:
        return infinite_pick(-1)
    if not v.is_finite:
        raise core.Cannot(f'{what}: {v}')
    return exact(v, what)


def _known_expr(i):
    form, n = i['form'], lambda k: _n(i[k])
    if form == 'pole':
        return (X + n('a')) / (X - n('c')), n('c'), int(i['side'])
    if form == 'sub':
        return (X ** 2 + n('a')) / (X + n('b')), n('c'), 0
    if form == 'exp_pole':
        return (sympy.exp(X) + n('a')) / X, 0, int(i['side'])
    if form == 'ln_over_x':
        return sympy.log(X) / (n('a') * X), 0, 1
    if form == 'exp_left':
        return n('a') + n('b') * sympy.exp(X), '-oo', 0
    raise core.Cannot(f'unknown form {form!r}')


@solver('m67_lim_known')
def _lim_known(form, a=None, b=None, c=None, side=None):
    expr, point, sd = _known_expr({'form': form, 'a': a, 'b': b, 'c': c, 'side': side})
    return [lim_atom(_limit(expr, point, sd))]


@typed_slip('k67.limit_side', 'm67_lim_known')
def _slip_known_side(i):
    expr, point, sd = _known_expr(i)
    return [lim_atom(_limit(expr, point, -sd))]


@typed_slip('k67.limit_ln_zero', 'm67_lim_known')
def _slip_known_ln(i):
    return [sympy.Integer(0)]


@typed_slip('k67.limit_exp_left', 'm67_lim_known')
def _slip_known_exp_left(i):
    # e^x taken to tend to -oo: a + b(-oo)
    return [infinite_pick(-1 if int(i['b']) > 0 else 1)]


def _infinity_expr(i):
    n = lambda k: _n(i[k])        # noqa: E731
    form = i['form']
    if form == 'lin':
        return (n('a') * X + n('b')) / (n('c') * X + n('d'))
    if form == 'lower':
        return (n('a') * X + n('b')) / (n('c') * X ** 2 + n('d'))
    if form == 'quad':
        return (n('a') * X ** 2 + n('b') * X + n('e')) / (n('c') * X ** 2 + n('d'))
    if form == 'higher':
        return (n('a') * X ** 2 + n('b')) / (n('c') * X + n('d'))
    if form == 'poly':
        return n('b') * X ** (int(i['n']) - 1) - n('a') * X ** int(i['n'])
    raise core.Cannot(f'unknown form {form!r}')


@solver('m67_lim_infinity')
def _lim_infinity(form, end, a, b, c=None, d=None, e=None, n=None):
    i = {'form': form, 'a': a, 'b': b, 'c': c, 'd': d, 'e': e, 'n': n}
    return [lim_atom(_limit(_infinity_expr(i), end))]


@typed_slip('k67.limit_sign_leading', 'm67_lim_infinity')
def _slip_inf_leading(i):
    return [-sympy.Rational(int(i['a']), int(i['c']))]


@typed_slip('k67.limit_degree_ratio', 'm67_lim_infinity')
def _slip_inf_degree(i):
    return [sympy.Rational(int(i['a']), int(i['c']))]


@typed_slip('k67.limit_constant_ratio', 'm67_lim_infinity')
def _slip_inf_constant(i):
    return [sympy.Rational(int(i['e']), int(i['d']))]


@typed_slip('k67.limit_sign_minus_inf', 'm67_lim_infinity')
def _slip_inf_sign(i):
    v = _limit(_infinity_expr(i), i['end'])
    return [lim_atom(-v)]


def _zero_expr(i):
    form = i['form']
    if form == 'one':
        r, s_ = _n(i['r']), _n(i['s'])
        return sympy.expand((X - r) * (X - s_)) / (X - r), r
    if form == 'two':
        r, s_, t = _n(i['r']), _n(i['s']), _n(i['t'])
        return sympy.expand((X - r) * (X - s_)) / sympy.expand((X - r) * (X - t)), r
    if form == 'conj':
        m, a, c = _n(i['m']), _n(i['a']), _n(i['c'])
        return (sympy.sqrt(X + c) - m) / (X - a), a
    if form == 'slope':
        return (sympy.exp(_n(i['k']) * X) - 1) / X, 0
    raise core.Cannot(f'unknown form {form!r}')


@solver('m67_zero_over_zero')
def _zero_over_zero(form, r=None, s=None, t=None, m=None, a=None, c=None, k=None):
    expr, point = _zero_expr({'form': form, 'r': r, 's': s, 't': t, 'm': m, 'a': a, 'c': c, 'k': k})
    return [lim_atom(_limit(expr, point))]


@typed_slip('k67.zero_over_zero_one', 'm67_zero_over_zero')
def _slip_zero_one(i):
    return [sympy.Integer(1)]


@typed_slip('k67.conjugate_forgot_2', 'm67_zero_over_zero')
def _slip_zero_conj(i):
    return [1 / sympy.sqrt(_n(i['a']) + _n(i['c']))]      # the bottom sqrt(a + c) + m read as m only


@typed_slip('k67.chain_forgot_inner', 'm67_zero_over_zero')
def _slip_zero_slope(i):
    return [sympy.Integer(1)]                              # the derivative of e^(kx) at 0 taken as e^0


def _growth_expr(i):
    a, n = _n(i['a']), int(i.get('n') or 1)
    return {
        'xn_exp_neg': (a * X ** n * sympy.exp(-X), '+oo', 0),
        'exp_over_xn': (a * sympy.exp(X) / X ** n, '+oo', 0),
        'ln_over_xn': (a * sympy.log(X) / X ** n, '+oo', 0),
        'xn_ln': (a * X ** n * sympy.log(X), 0, 1),
        'x_minus_ln': (X - a * sympy.log(X), '+oo', 0),
        'exp_minus_xn': (sympy.exp(X) - a * X ** n, '+oo', 0),
        'xn_exp_left': (a * X ** n * sympy.exp(X), '-oo', 0),
    }[i['form']]


@solver('m67_lim_growth')
def _lim_growth(form, a, n=None):
    expr, point, side = _growth_expr({'form': form, 'a': a, 'n': n})
    return [lim_atom(_limit(expr, point, side))]


@typed_slip('k67.growth_power_wins', 'm67_lim_growth')
def _slip_growth(i):
    # the slower function taken to win: only the power of x (or ln x) is followed
    a, n, form = int(i['a']), int(i['n']), i['form']
    sgn = 1 if a > 0 else -1
    wins = {
        'xn_exp_neg': ('inf', sgn), 'exp_over_xn': 0, 'ln_over_xn': ('inf', sgn), 'xn_ln': ('inf', -sgn),
        'exp_minus_xn': ('inf', -1), 'xn_exp_left': ('inf', sgn * (-1) ** n),
    }[form]
    return [infinite_pick(wins[1]) if isinstance(wins, tuple) else sympy.Integer(wins)]


@typed_slip('k67.inf_minus_inf_zero', 'm67_lim_growth')
def _slip_growth_zero(i):
    return [sympy.Integer(0)]


def _conj_expr(i):
    a, b, c = _n(i['a']), _n(i['b']), _n(i['c'])
    return sympy.sqrt(X ** 2 + a * X + b) - (X + c)


@solver('m67_lim_conjugate')
def _lim_conjugate(a, b, c):
    return [lim_atom(_limit(_conj_expr({'a': a, 'b': b, 'c': c}), '+oo'))]


@typed_slip('k67.inf_minus_inf_zero', 'm67_lim_conjugate')
def _slip_conj_zero(i):
    return [sympy.Integer(0)]


@typed_slip('k67.conjugate_forgot_2', 'm67_lim_conjugate')
def _slip_conj_2(i):
    # the bottom sqrt(x^2 + ax + b) + x read as x: the limit of (top)/x
    a, b, c = _n(i['a']), _n(i['b']), _n(i['c'])
    top = sympy.expand(X ** 2 + a * X + b - (X + c) ** 2)
    return [_limit(top / X, '+oo')]


def _vertical_expr(i):
    a, b, c = _n(i['a']), _n(i['b']), _n(i['c'])
    bottom = {'over_lin': X - c, 'over_rev': c - X, 'over_square': (X - c) ** 2}[i['form']]
    return (a * X + b) / bottom, c


@solver('m67_vertical_limit')
def _vertical_limit(form, a, b, c, side):
    expr, c_ = _vertical_expr({'form': form, 'a': a, 'b': b, 'c': c})
    return [lim_atom(_limit(expr, c_, side))]


@typed_slip('k67.limit_side', 'm67_vertical_limit')
def _slip_vertical_side(i):
    expr, c_ = _vertical_expr(i)
    return [lim_atom(_limit(expr, c_, -int(i['side'])))]


@typed_slip('k67.limit_square_sign', 'm67_vertical_limit')
def _slip_vertical_square(i):
    expr, c_ = _vertical_expr(i)
    return [lim_atom(-_limit(expr, c_, int(i['side'])))]


def _horizontal_expr(i):
    n = lambda k: _n(i[k])        # noqa: E731
    form = i['form']
    if form == 'lin':
        return (n('a') * X + n('b')) / (n('c') * X + n('d')), '+oo'
    if form == 'quad':
        return (n('a') * X ** 2 + n('b') * X + n('e')) / (n('c') * X ** 2 + n('d')), '+oo'
    if form == 'lower':
        return (n('a') * X + n('b')) / (n('c') * X ** 2 + n('d')), '+oo'
    if form == 'exp':
        return (n('a') * sympy.exp(X) + n('b')) / (sympy.exp(X) + n('c')), i['end']
    raise core.Cannot(f'unknown form {form!r}')


@solver('m67_horizontal')
def _horizontal(form, a, b, c, d=None, e=None, end=None):
    expr, point = _horizontal_expr({'form': form, 'a': a, 'b': b, 'c': c, 'd': d, 'e': e, 'end': end})
    v = _limit(expr, point)
    if form != 'exp' and _limit(expr, '-oo') != v:
        raise core.Cannot('different limits at the two ends')
    return [lim_atom(v, 'L')]


@typed_slip('k67.asymptote_constant_ratio', 'm67_horizontal')
def _slip_horizontal_constant(i):
    top = _n(i['b']) if i['form'] == 'lin' else _n(i['e'])
    return [top / _n(i['d'])]


@typed_slip('k67.limit_degree_ratio', 'm67_horizontal')
def _slip_horizontal_degree(i):
    return [sympy.Rational(int(i['a']), int(i['c']))]


@typed_slip('k67.asymptote_wrong_end', 'm67_horizontal')
def _slip_horizontal_end(i):
    expr, point = _horizontal_expr(i)
    return [_limit(expr, '-oo' if point == '+oo' else '+oo')]


def _division_parts(i):
    a, b, c, d, e = (_n(i[k]) for k in 'abcde')
    return a * X ** 2 + b * X + c, e * X + d


@solver('m67_oblique_division')
def _oblique_division(a, b, c, d, e):
    top, bottom = _division_parts({'a': a, 'b': b, 'c': c, 'd': d, 'e': e})
    line = _limit(top / bottom / X, '+oo') * X
    line = line + _limit(top / bottom - line, '+oo')
    return [function_pick(line, 'the oblique asymptote')]


@typed_slip('k67.oblique_no_division', 'm67_oblique_division')
def _slip_oblique_division(i):
    a, b, e = _n(i['a']), _n(i['b']), _n(i['e'])
    return [function_pick((a * X ** 2 + b * X) / (e * X), 'each term divided by the first term of the bottom')]


def _oblique_expr(i):
    form = i['form']
    if form == 'sqrt':
        return sympy.sqrt(X ** 2 + 2 * _n(i['k']) * X + _n(i['r'])), '+oo'
    a, b, c = _n(i['a']), _n(i['b']), _n(i['c'])
    return {
        'frac_x': ((a * X ** 2 + b * X + c) / X, '+oo'),
        'exp_decay': (a * X + b + c * sympy.exp(-X), '+oo'),
        'ln_over_x': (a * X + b + c * sympy.log(X) / X, '+oo'),
        'exp_left': (a * X + b + c * sympy.exp(X), '-oo'),
    }[form]


def _slope_intercept(i):
    f, end = _oblique_expr(i)
    m = _limit(f / X, end)
    p = _limit(f - m * X, end)
    if not (m.is_finite and p.is_finite) or m == 0:
        raise core.Cannot('no oblique asymptote')
    return m, p


@solver('m67_oblique_limits')
def _oblique_limits(form, a=None, b=None, c=None, k=None, r=None):
    m, p = _slope_intercept({'form': form, 'a': a, 'b': b, 'c': c, 'k': k, 'r': r})
    return [function_pick(m * X + p, 'the oblique asymptote')]


@typed_slip('k67.oblique_m_only', 'm67_oblique_limits')
def _slip_oblique_m(i):
    m, _ = _slope_intercept(i)
    return [function_pick(m * X, 'y = ax only')]


def asym_parts(i):
    """The top and the bottom of the K86 function, rebuilt from the inputs."""
    form = i['form']
    if form == 'hole':
        h, u, v = _n(i['h']), _n(i['u']), _n(i['v'])
        return sympy.expand((X - h) * (X + u)), sympy.expand((X - h) * (X - v))
    if form == 'oblique':
        return X ** 2 + _n(i['b']) * X + _n(i['e']), X - _n(i['c'])
    if form == 'two_va':
        return _n(i['a']) * X + _n(i['b']), sympy.expand((X - _n(i['p'])) * (X - _n(i['q'])))
    raise core.Cannot(f'unknown form {form!r}')


def _line(expr):
    expr = sympy.expand(expr)
    return ('y', F(str(sympy.nsimplify(expr.coeff(X, 1)))), F(str(sympy.nsimplify(expr.coeff(X, 0)))))


def asymptotes_of(top, bottom):
    """{('x', c)} for the vertical asymptotes (after cancelling) and ('y', slope, intercept) for the line at ±∞."""
    f = sympy.cancel(top / bottom)
    num, den = sympy.fraction(f)
    out = {('x', F(str(r))) for r in sympy.roots(sympy.Poly(den, X)) if r.is_real}
    pn, pd = sympy.Poly(num, X), sympy.Poly(den, X)
    if pn.degree() < pd.degree():
        out.add(('y', F(0), F(0)))
    elif pn.degree() == pd.degree():
        out.add(('y', F(0), F(str(pn.LC() / pd.LC()))))
    elif pn.degree() == pd.degree() + 1:
        out.add(_line(sympy.div(pn, pd)[0].as_expr()))
    return frozenset(out)


_ASYM = re.compile(r'([xy])\s*=\s*([^,]+)')


def read_asymptotes(text):
    """The set of asymptotes an option lists: \\(x = 2\\), \\(y = x + 3\\)."""
    out = set()
    for letter, rhs in _ASYM.findall(str(text).replace('\\(', ' ').replace('\\)', ' ')):
        v = read_value(rhs.replace(' ', ''))
        if letter == 'x':
            out.add(('x', F(str(sympy.nsimplify(v)))))
        else:
            out.add(_line(v))
    return frozenset(out)


@solver('m67_asymptotes_all')
def _asymptotes_all(form, a=None, b=None, c=None, e=None, h=None, u=None, v=None, p=None, q=None):
    i = {'form': form, 'a': a, 'b': b, 'c': c, 'e': e, 'h': h, 'u': u, 'v': v, 'p': p, 'q': q}
    want = asymptotes_of(*asym_parts(i))

    def test(text, w=want):
        try:
            return read_asymptotes(text) == w
        except (core.Cannot, TypeError, ValueError):
            return False
    return [core.Pick(test, f'asymptotes {sorted(map(str, want))}')]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_function_study and 5p_optimisation
# ---------------------------------------------------------------------------------------------------------------------

def _poly(i):
    """The polynomial recorded as p3 p2 p1 p0 (the coefficients shown, from x³ down)."""
    return sum(_n(i[k]) * X ** p for k, p in (('p3', 3), ('p2', 2), ('p1', 1), ('p0', 0)) if i.get(k) is not None)


def _real_roots(expr, lo=-OO):
    sols = sympy.solve(sympy.Eq(expr, 0), X)
    return sorted({s for s in sols if s.is_real and (lo == -OO or s > lo)}, key=lambda v: float(v))


def _num(f, x0):
    return float(sympy.N(f.subs(X, x0), 30))


def sign_set(f, lo, want_positive, zeros=None):
    """The open set where f > 0 (or < 0) on ]lo, +oo[, from the zeros of f and a probe in each gap."""
    zeros = _real_roots(f, lo) if zeros is None else zeros
    edges = [lo] + zeros + [OO]
    out = sympy.EmptySet
    for a, b in zip(edges, edges[1:]):
        if a == -OO:
            probe = b - 1
        elif b == OO:
            probe = a + 1
        else:
            probe = (a + b) / 2
        v = _num(f, probe)
        if (v > 0) == want_positive and v != 0:
            out = sympy.Union(out, Iv(a, b, True, True))
    return out


@solver('m67_fs_derivative')
def _fs_derivative(fn):
    return [function_pick(sympy.diff(read_value(fn), X), "f'(x)")]


@typed_slip('k67.quotient_rule_sign', 'm67_fs_derivative')
def _slip_quotient_sign(i):
    u, v = sympy.fraction(sympy.together(read_value(i['fn'])))
    return [function_pick((sympy.diff(u, X) * v + u * sympy.diff(v, X)) / v ** 2, "(u'v + uv')/v^2")]


def _monotone_parts(i):
    form = i['form']
    lo = -OO
    if form == 'cubic':
        f = _poly(i)
    elif form == 'lin_exp':
        f = (X + _n(i['b'])) * sympy.exp(_n(i['sgn']) * X)
    elif form == 'x_minus_kln':
        f, lo = X - _n(i['k']) * sympy.log(X), 0
    elif form == 'x2_exp':
        f = X ** 2 * sympy.exp(X)
    elif form == 'x_ln':
        f, lo = X * sympy.log(X), 0
    elif form == 'ln_over_x':
        f, lo = sympy.log(X) / X, 0
    else:
        raise core.Cannot(f'unknown form {form!r}')
    d = sympy.diff(f, X)
    zeros = _real_roots(d, lo)
    return d, lo, zeros


def _monotone_set(i, want):
    d, lo, zeros = _monotone_parts(i)
    open_set = sign_set(d, lo, want == 'increases', zeros)
    # close the brackets at the zeros of f' that end a part
    ends = [z for z in zeros if any(open_set.contains(z + e) == sympy.true for e in (sympy.Rational(1, 10 ** 6),
                                                                                    -sympy.Rational(1, 10 ** 6)))]
    return sympy.Union(open_set, sympy.FiniteSet(*ends))


@solver('m67_fs_monotone')
def _fs_monotone(form, want, **rest):
    return [set_pick(_monotone_set(dict(rest, form=form), want), f'where f {want}')]


@typed_slip('k67.sign_reversed', 'm67_fs_monotone')
def _slip_monotone(i):
    return [set_pick(_monotone_set(i, 'decreases' if i['want'] == 'increases' else 'increases'), 'the other way')]


def _extrema(f):
    """[(x, value, 'maximum' or 'minimum')] from f′ = 0 and the sign of f″."""
    out = []
    for x0 in _real_roots(sympy.diff(f, X)):
        f2 = sympy.diff(f, X, 2).subs(X, x0)
        if f2 != 0:
            out.append((x0, f.subs(X, x0), 'maximum' if f2 < 0 else 'minimum'))
    return out


@solver('m67_fs_extremum')
def _fs_extremum(want, **coefs):
    hits = [v for _, v, kind in _extrema(_poly(coefs)) if kind == want]
    if len(hits) != 1:
        raise core.Cannot(f'{len(hits)} local {want}s')
    return [exact(hits[0], f'local {want}')]


@typed_slip('k67.extremum_max_min', 'm67_fs_extremum')
def _slip_ext_other(i):
    return [v for _, v, kind in _extrema(_poly(i)) if kind != i['want']]


@typed_slip('k67.extremum_x_not_value', 'm67_fs_extremum')
def _slip_ext_x(i):
    return [x0 for x0, _, kind in _extrema(_poly(i)) if kind == i['want']]


@solver('m67_fs_extremum_k')
def _fs_extremum_k(x0, c, d, kind):
    # x³ + kx² + cx + d with a local extremum of the given kind at x0
    k = sympy.Symbol('k')
    f = X ** 3 + k * X ** 2 + _n(c) * X + _n(d)
    sols = sympy.solve(sympy.diff(f, X).subs(X, _n(x0)), k)
    if len(sols) != 1:
        raise core.Cannot('no single k')
    g = f.subs(k, sols[0])
    hits = [x for x, _, kd in _extrema(g) if x == _n(x0) and kd == kind]
    if len(hits) != 1:
        raise core.Cannot('not that kind of extremum there')
    return [exact(sols[0], 'k')]


@typed_slip('k67.extremum_k_sign', 'm67_fs_extremum_k')
def _slip_ext_k(i):
    return [-_fs_extremum_k(i['x0'], i['c'], i['d'], i['kind'])[0]]


@solver('m67_fs_inflexion_k')
def _fs_inflexion_k(a, x0, c, d):
    k = sympy.Symbol('k')
    f = _n(a) * X ** 3 + k * X ** 2 + _n(c) * X + _n(d)
    sols = sympy.solve(sympy.diff(f, X, 2).subs(X, _n(x0)), k)
    if len(sols) != 1:
        raise core.Cannot('no single k')
    return [exact(sols[0], 'k')]


@typed_slip('k67.inflexion_from_f_prime', 'm67_fs_inflexion_k')
def _slip_inflexion_k(i):
    # f′(x0) = 0 used instead of f″(x0) = 0
    k = sympy.Symbol('k')
    f = _n(i['a']) * X ** 3 + k * X ** 2 + _n(i['c']) * X + _n(i['d'])
    return sympy.solve(sympy.diff(f, X).subs(X, _n(i['x0'])), k)


@solver('m67_fs_extremum_x')
def _fs_extremum_x(a, b):
    f = (X + _n(b)) * sympy.exp(_n(a) * X)
    roots = _real_roots(sympy.diff(f, X))
    if len(roots) != 1:
        raise core.Cannot('one stationary point expected')
    return [exact(roots[0], 'x')]


@typed_slip('k67.extremum_zero_of_f', 'm67_fs_extremum_x')
def _slip_ext_zero(i):
    return [-_n(i['b'])]


def _inflexions(f):
    f2, f3 = sympy.diff(f, X, 2), sympy.diff(f, X, 3)
    return [x0 for x0 in _real_roots(f2) if sign_set(f2, -OO, True).contains(x0 + sympy.Rational(1, 1000)) !=
            sign_set(f2, -OO, True).contains(x0 - sympy.Rational(1, 1000))]


@solver('m67_fs_inflexion')
def _fs_inflexion(a, b, c, d):
    f = _n(a) * X ** 3 + _n(b) * X ** 2 + _n(c) * X + _n(d)
    pts = _inflexions(f)
    if len(pts) != 1:
        raise core.Cannot('one point of inflexion expected')
    return [exact(pts[0], 'x')]


@typed_slip('k67.inflexion_vertex', 'm67_fs_inflexion')
def _slip_inflexion_vertex(i):
    return [-_n(i['b']) / (2 * _n(i['a']))]


@solver('m67_fs_inflexion_exp')
def _fs_inflexion_exp(a):
    pts = _inflexions(X * sympy.exp(_n(a) * X))
    if len(pts) != 1:
        raise core.Cannot('one point of inflexion expected')
    return [exact(pts[0], 'x')]


@typed_slip('k67.inflexion_from_f_prime', 'm67_fs_inflexion_exp')
def _slip_inflexion_fp(i):
    return _real_roots(sympy.diff(X * sympy.exp(_n(i['a']) * X), X))


def _sign_fn(i):
    form = i['form']
    if form == 'x_minus_a_ln':
        return (X - _rat(q_frac(i['a']))) * sympy.log(X), 0
    a, e = _n(i['a']), sympy.exp(_n(i['sgn']) * X)
    return ((a - X) * e if form == 'a_minus_x' else (X - a) * e), -OO


@solver('m67_fs_sign')
def _fs_sign(form, a, sgn=None):
    f, lo = _sign_fn({'form': form, 'a': a, 'sgn': sgn})
    return [set_pick(sign_set(f, lo, True), 'f(x) > 0')]


@typed_slip('k67.sign_reversed', 'm67_fs_sign')
def _slip_fs_sign(i):
    f, lo = _sign_fn(i)
    return [set_pick(sign_set(f, lo, False), 'f(x) < 0')]


@typed_slip('k67.sign_ln_factor', 'm67_fs_sign')
def _slip_fs_sign_ln(i):
    return [set_pick(Iv(_rat(q_frac(i['a'])), OO, True, True), 'the sign of x - a only')]


def _count_crossings(g, lo, hi, step):
    """The zeros of g on [lo, hi]: sign changes between grid points, and grid points where g is 0."""
    n, prev, x0 = 0, None, lo
    vals = []
    while x0 <= hi + 1e-9:
        vals.append(g(x0))
        x0 += step
    for k, v in enumerate(vals):
        if v == 0:
            n += 1
        elif prev is not None and prev != 0 and (prev > 0) != (v > 0):
            n += 1
        prev = v
    return n


@solver('m67_fs_count')
def _fs_count(form, k, x1=None, x2=None, M=None, m=None, c=None, sgn=None):
    if form == 'table':
        # a cubic with f′ = 3α(x − x1)(x − x2), f(x1) = M and f(x2) = m: α = 2(M − m)/(x2 − x1)³
        x1, x2, M, m = _n(x1), _n(x2), _n(M), _n(m)
        alpha = 2 * (M - m) / (x2 - x1) ** 3
        t = sympy.Symbol('t', real=True)
        f = M + sympy.integrate(3 * alpha * (t - x1) * (t - x2), (t, x1, X))
        if sympy.simplify(f.subs(X, x2) - m) != 0:
            raise core.Cannot('the cubic does not fit the table')
        return [F(len(set(sympy.real_roots(sympy.Poly(f - _n(k), X)))))]
    if form == 'cubic':
        return [F(len(set(sympy.real_roots(sympy.Poly(X ** 3 - 3 * X + _n(c) - _n(k), X)))))]
    kv = float(q_frac(k))
    s_ = int(sgn)
    return [F(_count_crossings(lambda v: s_ * v * math.exp(-v) - kv, -30.0, 80.0, 0.001))]


@typed_slip('k67.count_every_part', 'm67_fs_count')
def _slip_count_parts(i):
    return [sympy.Integer(2 if i['form'] == 'x_exp' else 3)]


@typed_slip('k67.count_turning_twice', 'm67_fs_count')
def _slip_count_turning(i):
    # k is the value at a turning point: the shared end of two parts counted twice gives 3
    if i['form'] == 'x_exp':
        return []
    k = _n(i['k'])
    top, low = (_n(i['M']), _n(i['m'])) if i['form'] == 'table' else (2 + _n(i['c']), -2 + _n(i['c']))
    return [sympy.Integer(3)] if k in (top, low) else []


def _range_fn(i):
    form, k = i['form'], _n(i.get('k') or 1)
    return {
        'x_exp': (X * sympy.exp(-k * X), -OO),
        'exp_minus_kx': (sympy.exp(X) - k * X, -OO),
        'ln_minus_kx': (sympy.log(X) - k * X, 0),
        'x_ln': (X * sympy.log(X), 0),
    }[form]


def _range_set(i, extreme_closed=True):
    f, lo = _range_fn(i)
    ext = [f.subs(X, x0) for x0 in _real_roots(sympy.diff(f, X), lo)]
    if len(ext) != 1:
        raise core.Cannot('one extreme value expected')
    ends = [_limit(f, '+oo'), sympy.limit(f, X, lo, '+') if lo != -OO else _limit(f, '-oo')]
    low, high = min(ends + ext, key=lambda v: float(v) if v.is_finite else (-1e300 if v == -OO else 1e300)), \
        max(ends + ext, key=lambda v: float(v) if v.is_finite else (-1e300 if v == -OO else 1e300))
    return Iv(low, high, not (extreme_closed and low == ext[0]), not (extreme_closed and high == ext[0]))


@solver('m67_fs_range')
def _fs_range(form, k=None):
    return [set_pick(_range_set({'form': form, 'k': k}), 'range')]


@typed_slip('k67.range_extreme_open', 'm67_fs_range')
def _slip_range_open(i):
    return [set_pick(_range_set(i, extreme_closed=False), 'the extreme value left out')]


def _global(i):
    f, lo, hi = _poly(i), _n(i['lo']), _n(i['hi'])
    inside = [x0 for x0 in _real_roots(sympy.diff(f, X)) if lo < x0 < hi]
    pick = max if i['want'] == 'maximum' else min
    return pick([f.subs(X, v) for v in [lo, hi] + inside]), [f.subs(X, v) for v in inside], pick


@solver('m67_op_global')
def _op_global(want, lo, hi, **coefs):
    best, _, _ = _global(dict(coefs, want=want, lo=lo, hi=hi))
    return [exact(best, f'global {want}')]


@typed_slip('k67.global_ends_forgotten', 'm67_op_global')
def _slip_global(i):
    # the best stationary value of the asked nature in [lo, hi], ends included (forgetting the ends gives that)
    best, _, pick = _global(i)
    f, lo, hi = _poly(i), _n(i['lo']), _n(i['hi'])
    d2 = sympy.diff(f, X, 2)
    typed = [f.subs(X, v) for v in _real_roots(sympy.diff(f, X))
             if lo <= v <= hi and (d2.subs(X, v) < 0) == (i['want'] == 'maximum')]
    return [pick(typed)] if typed and pick(typed) != best else []


def _build(i):
    form = i['form']
    if form == 'rect_perimeter':          # length A/x
        A = _n(i['A'])
        return 2 * X + 2 * (A / X), X + A / X
    if form == 'rect_area':               # length p/2 - x
        p = _n(i['p'])
        return X * (p / 2 - X), X * (p - X)
    if form == 'box_open':                # base side a - 2x, height x
        a = _n(i['a'])
        return X * (a - 2 * X) ** 2, X * (a - X) ** 2
    if form == 'fence_wall':              # two sides x, the third L - 2x
        L = _n(i['L'])
        return X * (L - 2 * X), X * (L - X)
    raise core.Cannot(f'unknown form {form!r}')


@solver('m67_op_build')
def _op_build(form, **rest):
    return [function_pick(_build(dict(rest, form=form))[0], 'the quantity')]


@typed_slip('k67.perimeter_half', 'm67_op_build')
@typed_slip('k67.box_cut_once', 'm67_op_build')
@typed_slip('k67.fence_two_sides', 'm67_op_build')
def _slip_build(i):
    return [function_pick(_build(i)[1], 'one side counted once')]


def _ax_b(i):
    a, b, c = _n(i['a']), _n(i['b']), _n(i['c'])
    f = a * X + b / X + c
    x0 = [r for r in _real_roots(sympy.diff(f, X)) if r > 0]
    if len(x0) != 1:
        raise core.Cannot('one positive stationary point expected')
    return f, x0[0]


def _perimeter(i):
    # P(x) = 2x + 2A/x for x > 0
    A = _n(i['area'])
    P = 2 * X + 2 * A / X
    x0 = [r for r in _real_roots(sympy.diff(P, X)) if r > 0]
    if len(x0) != 1:
        raise core.Cannot('one positive stationary point expected')
    return P, x0[0]


@solver('m67_op_ax_b')
def _op_ax_b(a=None, b=None, c=None, form=None, area=None):
    if form == 'perimeter':
        P, x0 = _perimeter({'area': area})
        return [exact(sympy.simplify(P.subs(X, x0)), 'least perimeter')]
    f, x0 = _ax_b({'a': a, 'b': b, 'c': c})
    return [exact(sympy.simplify(f.subs(X, x0)), 'least value')]


@typed_slip('k67.extremum_x_not_value', 'm67_op_ax_b')
def _slip_ax_b(i):
    if i.get('form') == 'perimeter':
        return [_perimeter(i)[1]]
    return [_ax_b(i)[1]]


@typed_slip('k67.perimeter_half', 'm67_op_ax_b')
def _slip_perimeter_half(i):
    if i.get('form') != 'perimeter':
        return []
    P, x0 = _perimeter(i)
    return [sympy.simplify(P.subs(X, x0)) / 2]


def _rectangle(i):
    if i.get('form') == 'semicircle':
        area = 2 * X * sympy.sqrt(_n(i['r']) ** 2 - X ** 2)
        t = [r for r in sympy.solve(sympy.diff(area, X), X) if r.is_positive]
        if len(t) != 1:
            raise core.Cannot('one positive stationary point expected')
        return sympy.simplify(area.subs(X, t[0]))
    a, k = _n(i['a']), _n(i['k'])
    area = 2 * X * (a - k * X ** 2)
    t = [r for r in _real_roots(sympy.diff(area, X)) if r > 0]
    if len(t) != 1:
        raise core.Cannot('one positive stationary point expected')
    return sympy.simplify(area.subs(X, t[0]))


@solver('m67_op_rectangle')
def _op_rectangle(a=None, k=None, form=None, r=None):
    return [exact(_rectangle({'a': a, 'k': k, 'form': form, 'r': r}), 'largest area')]


@typed_slip('k67.rectangle_half_width', 'm67_op_rectangle')
def _slip_rectangle(i):
    return [_rectangle(i) / 2]


@solver('m67_op_closest_line')
def _op_closest_line(m, c, p, q):
    m, c, p, q = (_n(v) for v in (m, c, p, q))
    d2 = (X - p) ** 2 + (m * X + c - q) ** 2
    roots = _real_roots(sympy.diff(d2, X))
    return [exact(roots[0], 'x')]


@typed_slip('k67.closest_vertical', 'm67_op_closest_line')
def _slip_closest_line(i):
    return [_n(i['p'])]


def _closest_root(a):
    d2 = (X - _n(a)) ** 2 + X           # AP² with P(x, √x)
    x0 = _real_roots(sympy.diff(d2, X), 0)[0]
    return x0, d2.subs(X, x0)


@solver('m67_op_closest_root')
def _op_closest_root(a):
    return [exact(_closest_root(a)[1], 'least AP^2')]


@typed_slip('k67.extremum_x_not_value', 'm67_op_closest_root')
def _slip_closest_root(i):
    return [_closest_root(i['a'])[0]]


@solver('m67_op_area_a')
def _op_area_a(b, c, h):
    a = sympy.Symbol('a', real=True)
    area = sympy.integrate(X ** 2 - _n(b) * X + _n(c), (X, a, a + _n(h)))
    roots = sympy.solve(sympy.diff(area, a), a)
    if len(roots) != 1 or sympy.diff(area, a, 2) <= 0:
        raise core.Cannot('one minimum expected')
    return [exact(roots[0], 'a')]


@typed_slip('k67.strip_start_at_vertex', 'm67_op_area_a')
def _slip_area_a(i):
    return [_n(i['b']) / 2]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_primitives and 5p_definite_integral (primitives by SymPy's integrate from the rebuilt function)
# ---------------------------------------------------------------------------------------------------------------------

T_ = sympy.Symbol('t', real=True)


def _from(f, start, x=X):
    """The primitive of f that is 0 at ``start``."""
    return sympy.integrate(f.subs(X, T_), (T_, start, x))


@solver('m67_pr_polynomial')
def _pr_polynomial(a, b, **coefs):
    f = _poly(coefs)
    return [function_pick(_n(b) + _from(f, _n(a)), 'F(x)')]


@typed_slip('k67.primitive_no_constant', 'm67_pr_polynomial')
def _slip_pr_constant(i):
    return [function_pick(_from(_poly(i), 0), 'F without C')]


def _table_f(i):
    a, b, n = _n(i['a']), _n(i.get('b') or 0), i.get('n')
    u = a * X + b
    return {'exp': sympy.exp(a * X), 'sin': sympy.sin(u), 'cos': sympy.cos(u), 'exp_shift': sympy.exp(u),
            'power': u ** (int(n) if n is not None else 1), 'recip': 1 / u, 'sqrt': sympy.sqrt(u)}[i['form']]


@solver('m67_pr_table')
def _pr_table(form, a, b=None, n=None):
    return [function_pick(_from(_table_f({'form': form, 'a': a, 'b': b, 'n': n}), 0), 'F(x)')]


@typed_slip('k67.primitive_times_a', 'm67_pr_table')
def _slip_pr_times_a(i):
    return [function_pick(_n(i['a']) ** 2 * _from(_table_f(i), 0), 'multiplied by a')]


def _rev_f(i):
    k, form = _n(i['k']), i['form']
    if form == 'power':
        return k * X * (X ** 2 + _n(i['c'])) ** int(i['n'])
    if form == 'recip':
        return k * X / (X ** 2 + _n(i['c']))
    return k * X * sympy.exp(X ** 2)


@solver('m67_pr_reverse_chain')
def _pr_reverse_chain(form, k, c=None, n=None):
    return [function_pick(_from(_rev_f({'form': form, 'k': k, 'c': c, 'n': n}), 0), 'F(x)')]


@typed_slip('k67.reverse_chain_factor', 'm67_pr_reverse_chain')
def _slip_rev_factor(i):
    return [function_pick(2 * _from(_rev_f(i), 0), 'the 1/2 missing')]


@solver('m67_pr_linear_over_linear')
def _pr_lol(a, b, c):
    a, b, c = _n(a), _n(b), _n(c)
    # for t > -c: (at + b)/(t + c), the primitive that is 0 at t = 1 - c
    return [function_pick(_from((a * X + b) / (X + c), 1 - c), 'F(x)')]


@typed_slip('k67.split_wrong_k', 'm67_pr_linear_over_linear')
def _slip_lol(i):
    a, b, c = _n(i['a']), _n(i['b']), _n(i['c'])
    return [function_pick(a * X + b * sympy.log(X + c) - a * (1 - c), 'k taken as b')]


def _motion(i, v0=None):
    form = i['form']
    if form == 'const':
        acc = _n(i['acc'])
    elif form == 'linear':
        acc = _n(i['p']) * X + _n(i['q'])
    else:
        acc = _n(i['p']) * X ** 2 + _n(i['q'])
    v0 = _n(i['v0']) if v0 is None else v0
    v = v0 + _from(acc, 0)
    s_ = _n(i['s0']) + _from(v, 0)
    return (v if i['want'] == 'v' else s_).subs(X, _n(i['T']))


def _rest_times(i):
    # v = v0 + ∫(p t + q): the positive times where v = 0, in order
    v = _n(i['v0']) + _from(_n(i['p']) * X + _n(i['q']), 0)
    return sorted(r for r in _real_roots(v) if r > 0)


@solver('m67_pr_motion')
def _pr_motion(form, want, T, v0, s0=0, acc=None, p=None, q=None):
    if form == 'rest':
        times = _rest_times({'v0': v0, 'p': p, 'q': q})
        if not times:
            raise core.Cannot('never at rest')
        return [exact(times[0], 'the first time at rest')]
    return [exact(_motion({'form': form, 'want': want, 'T': T, 'v0': v0, 's0': s0, 'acc': acc, 'p': p, 'q': q}),
                  f'{want}(T)')]


@typed_slip('k67.motion_second_time', 'm67_pr_motion')
def _slip_motion_second(i):
    return _rest_times(i)[1:2] if i['form'] == 'rest' else []


@typed_slip('k67.motion_forgot_v0', 'm67_pr_motion')
def _slip_motion(i):
    return [_motion(i, v0=0)]


@solver('m67_di_polynomial')
def _di_polynomial(lo, hi, **coefs):
    return [exact(sympy.integrate(_poly(coefs), (X, _n(lo), _n(hi))), 'integral')]


@typed_slip('k67.integral_order', 'm67_di_polynomial')
def _slip_di_order(i):
    return [sympy.integrate(_poly(i), (X, _n(i['hi']), _n(i['lo'])))]


def _combine(i):
    """The integrals as differences of a primitive G of f (G(a) = 0) and H of g, with the values given."""
    P = _n(i['P'])
    Q = _n(i['T']) - P if i.get('T') is not None else _n(i.get('Q') or 0)
    G = {'a': 0, 'b': P, 'c': P + Q}
    H = {'a': 0, 'b': _n(i.get('R') or 0)}
    form = i['form']
    if form == 'join':
        return G['c'] - G['a']
    if form == 'swap':
        return G['a'] - G['b']
    if form == 'linear':
        return _n(i['k']) * (G['b'] - G['a']) + _n(i['m']) * (H['b'] - H['a'])
    if form == 'join_back':
        return G['c'] - G['b']
    if form == 'mixed':
        return _n(i['k']) * (G['a'] - G['c'])
    raise core.Cannot(f'unknown form {form!r}')


@solver('m67_di_combine')
def _di_combine(form, P, Q=None, R=None, k=None, m=None, T=None):
    return [exact(_combine({'form': form, 'P': P, 'Q': Q, 'R': R, 'k': k, 'm': m, 'T': T}), 'integral')]


@typed_slip('k67.integral_swap_sign', 'm67_di_combine')
def _slip_combine_swap(i):
    return [-_combine(i)]


@typed_slip('k67.linearity_factor', 'm67_di_combine')
def _slip_combine_linear(i):
    return [_n(i['k']) * _n(i['P']) + _n(i['R'])]


@typed_slip('k67.join_ends', 'm67_di_combine')
def _slip_combine_join(i):
    if i['form'] == 'join':
        return [_n(i['P']) - _n(i['Q'])]
    return [_n(i['T']) + _n(i['P'])]                              # join_back: the total plus the piece


def bounds_of(i):
    """(m, M): the least and greatest values of f on [a, b] for the f of K116 (monotonic, or a parabola)."""
    if i['form'] == 'parab':
        a, b, h, k = _n(i['a']), _n(i['b']), _n(i['h']), _n(i['k'])
        f = (X - h) ** 2 + k
        vals = [f.subs(X, a), f.subs(X, b)] + ([f.subs(X, h)] if a <= h <= b else [])
        return min(vals), max(vals), a, b
    a, b, c = _n(i['a']), _n(i['b']), _n(i['c'])
    f = 1 / (X + c) if i['form'] == 'recip' else sympy.sqrt(X + c)
    ends = [f.subs(X, a), f.subs(X, b)]
    d = sympy.diff(f, X)
    if not all(_num(d, a + (b - a) * k / 10) * _num(d, a) > 0 for k in range(11)):
        raise core.Cannot('f is not monotonic on [a, b]')
    return min(ends), max(ends), a, b


def read_pair(text):
    """The two numbers of 'between x and y' (TeX or plain)."""
    from .latex import plain
    t = plain(str(text)).replace('between', '')
    parts = [p.strip() for p in t.split(' and ')]
    if len(parts) != 2:
        raise core.Cannot(f'not a pair: {text!r}')
    return tuple(read_value(p.replace(' ', '')) for p in parts)


def pair_pick(lo, hi, what):
    def test(text):
        try:
            got = read_pair(text)
        except (core.Cannot, TypeError, ValueError):
            return False
        return same(got[0], lo) and same(got[1], hi)
    return core.Pick(test, what)


@solver('m67_di_bounds')
def _di_bounds(form, a, b, c=None, h=None, k=None):
    m, M, a_, b_ = bounds_of({'form': form, 'a': a, 'b': b, 'c': c, 'h': h, 'k': k})
    return [pair_pick(m * (b_ - a_), M * (b_ - a_), 'm(b - a) and M(b - a)')]


def abs_area(f, a, b):
    """The area between the graph of f and the x-axis on [a, b]: the integral split at the zeros of f."""
    edges = [a] + [z for z in _real_roots(f) if a < z < b] + [b]
    return sum(abs(sympy.integrate(f, (X, lo, hi))) for lo, hi in zip(edges, edges[1:]))


def _area_sign_f(i):
    form = i['form']
    if form == 'line':
        return _n(i['m']) * (X - _n(i['z']))
    if form == 'square':
        return X ** 2 - _n(i['k']) ** 2
    return X * (X - _n(i['p']))


@solver('m67_di_area_sign')
def _di_area_sign(form, a, b, m=None, z=None, k=None, p=None):
    f = _area_sign_f({'form': form, 'm': m, 'z': z, 'k': k, 'p': p})
    return [exact(abs_area(f, _n(a), _n(b)), 'area')]


@typed_slip('k67.area_signed', 'm67_di_area_sign')
def _slip_area_signed(i):
    return [sympy.integrate(_area_sign_f(i), (X, _n(i['a']), _n(i['b'])))]


def _between(i):
    g = sum(_n(i[f'gp{p}']) * X ** p for p in (2, 1, 0) if i.get(f'gp{p}') is not None)
    h = sum(_n(i[f'hp{p}']) * X ** p for p in (2, 1, 0) if i.get(f'hp{p}') is not None)
    meet = _real_roots(h - g)
    if len(meet) != 2:
        raise core.Cannot('two meeting points expected')
    return abs(sympy.integrate(h - g, (X, meet[0], meet[1])))


@solver('m67_di_area_between')
def _di_area_between(form, **coefs):
    return [exact(_between(coefs), 'area')]


@typed_slip('k67.area_top_bottom', 'm67_di_area_between')
def _slip_between(i):
    return [-_between(i)]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_integration_techniques and 5p_improper_volumes (each integral done in x by SymPy, not by the method asked)
# ---------------------------------------------------------------------------------------------------------------------

def _sub_parts(i):
    form, n = i['form'], int(i.get('n') or 1)
    u = sympy.Symbol('u')
    if form == 'poly':
        return 2 * X * (X ** 2 + 1) ** n, 0, 1, u ** n
    if form == 'ln':
        return sympy.log(X) ** n / X, 1, sympy.E, u ** n
    if form == 'sin':
        return sympy.cos(X) * sympy.sin(X) ** n, 0, PI / 2, u ** n
    if form == 'exp':
        return X * sympy.exp(X ** 2), 0, 1, sympy.exp(u) / 2
    raise core.Cannot(f'unknown form {form!r}')


@solver('m67_it_substitution')
def _it_substitution(form, n=None):
    body, lo, hi, _ = _sub_parts({'form': form, 'n': n})
    return [exact(sympy.integrate(body, (X, lo, hi)), 'integral')]


@typed_slip('k67.sub_bounds_unchanged', 'm67_it_substitution')
def _slip_sub_bounds(i):
    _, lo, hi, g = _sub_parts(i)
    u = sympy.Symbol('u')
    return [sympy.integrate(g, (u, lo, hi))]


@solver('m67_it_sub_root')
def _it_sub_root(form, a, hi):
    a = _n(a)
    body = X / sympy.sqrt(X + a) if form == 'over_root' else X * sympy.sqrt(X + a)
    return [exact(sympy.integrate(body, (X, 0, _n(hi))), 'integral')]


@typed_slip('k67.sub_bounds_unchanged', 'm67_it_sub_root')
def _slip_sub_root_bounds(i):
    # the integral in u taken between the old ends 0 and hi
    u, a = sympy.Symbol('u', positive=True), _n(i['a'])
    g = (u - a) / sympy.sqrt(u) if i['form'] == 'over_root' else (u - a) * sympy.sqrt(u)
    return [sympy.integrate(g, (u, 0, _n(i['hi'])))]


def _parts_parts(i):
    form = i['form']
    if form in ('lin_exp', 'lin_exp_c'):
        a, b, c = _n(i['a']), _n(i['b']), _n(i.get('c') or 1)
        return a * X + b, sympy.exp(c * X), 0, 1
    k = _n(i['k'])
    if form == 'x_sin':
        return X, sympy.sin(k * X), 0, PI / k
    return X, sympy.cos(k * X), 0, PI / (2 * k)


@solver('m67_it_parts')
def _it_parts(form, a=None, b=None, c=None, k=None):
    u, dv, lo, hi = _parts_parts({'form': form, 'a': a, 'b': b, 'c': c, 'k': k})
    return [exact(sympy.integrate(u * dv, (X, lo, hi)), 'integral')]


@typed_slip('k67.parts_sign', 'm67_it_parts')
def _slip_parts(i):
    u, dv, lo, hi = _parts_parts(i)
    v = sympy.integrate(dv, X)
    return [(u * v).subs(X, hi) - (u * v).subs(X, lo) + sympy.integrate(sympy.diff(u, X) * v, (X, lo, hi))]


def _parts_ln_parts(i):
    if i['form'] == 'xn_ln':
        return X ** int(i['n']) * sympy.log(X), X ** int(i['n']), sympy.E
    return sympy.log(X), sympy.Integer(1), read_value(str(i['hi']))


@solver('m67_it_parts_ln')
def _it_parts_ln(form, n=None, hi=None):
    body, _, top = _parts_ln_parts({'form': form, 'n': n, 'hi': hi})
    return [exact(sympy.integrate(body, (X, 1, top)), 'integral')]


@typed_slip('k67.parts_sign', 'm67_it_parts_ln')
def _slip_parts_ln(i):
    _, dv, top = _parts_ln_parts(i)
    v = sympy.integrate(dv, X)
    u = sympy.log(X)
    return [(u * v).subs(X, top) - (u * v).subs(X, 1) + sympy.integrate(v / X, (X, 1, top))]


@solver('m67_it_lol')
def _it_lol(c, hi, a=None, b=None, form=None, p=None, r=None, k=None):
    c = _n(c)
    if form == 'quad':
        top = (X + c) * (_n(p) * X + _n(r)) + _n(k)
        return [exact(sympy.integrate(top / (X + c), (X, 0, _n(hi))), 'integral')]
    a, b = _n(a), _n(b)
    return [exact(sympy.integrate((a * X + b) / (X + c), (X, 0, _n(hi))), 'integral')]


@typed_slip('k67.division_remainder_dropped', 'm67_it_lol')
def _slip_it_lol_rem(i):
    if i.get('form') != 'quad':
        return []
    return [sympy.integrate(_n(i['p']) * X + _n(i['r']), (X, 0, _n(i['hi'])))]


@typed_slip('k67.split_wrong_k', 'm67_it_lol')
def _slip_it_lol(i):
    if i.get('form') == 'quad':
        return []
    a, b, c, hi = _n(i['a']), _n(i['b']), _n(i['c']), _n(i['hi'])
    return [a * hi + b * sympy.log((hi + c) / c)]


_IT_WORDS = {'substitution': 'substitution', 'parts': 'by parts', 'rewrite': 'rewrite first', 'table': 'table'}


@solver('m67_it_method')
def _it_method(task):
    w = _IT_WORDS[task]
    return [core.Pick(lambda t, w=w: w in core.norm_text(t), w)]


def _infinite(i):
    p, a = _n(i['p']), _n(i['a'])
    body = {'power': X ** (-p), 'exp': sympy.exp(-p * X), 'xexp': X * sympy.exp(-p * X)}[i['form']]
    return sympy.integrate(body, (X, a, OO))


@solver('m67_iv_infinite_end')
def _iv_infinite_end(form, p, a):
    v = _infinite({'form': form, 'p': p, 'a': a})
    if not v.is_finite:
        raise core.Cannot('diverges')
    return [exact(v, 'integral')]


@typed_slip('k67.improper_sign', 'm67_iv_infinite_end')
def _slip_improper(i):
    return [-_infinite(i)]


def _volume_f(i):
    form = i['form']
    if form == 'line':
        return _n(i['m']) * X + _n(i['c'])
    if form == 'root':
        return sympy.sqrt(_n(i['a']) * X + _n(i['b']))
    if form == 'parab_c':
        return _n(i['k']) * X ** 2 + _n(i['c'])
    return _n(i['k']) * X ** 2


@typed_slip('k67.volume_square_terms', 'm67_iv_volume')
def _slip_volume_terms(i):
    # (kx² + c)² taken as k²x⁴ + c²: the middle term 2kcx² left out
    if i['form'] != 'parab_c':
        return []
    k, c = _n(i['k']), _n(i['c'])
    return [sympy.integrate(k * k * X ** 4 + c * c, (X, _n(i['lo']), _n(i['hi'])))]


@solver('m67_iv_volume')
def _iv_volume(form, lo, hi, m=None, c=None, a=None, b=None, k=None):
    f = _volume_f({'form': form, 'm': m, 'c': c, 'a': a, 'b': b, 'k': k})
    return [exact(sympy.integrate(f ** 2, (X, _n(lo), _n(hi))), 'V / pi')]


@typed_slip('k67.volume_not_squared', 'm67_iv_volume')
def _slip_volume(i):
    return [sympy.integrate(_volume_f(i), (X, _n(i['lo']), _n(i['hi'])))]


def _trapezium(i, doubled=False):
    form = i['form']
    if form == 'table':
        h = _rat(q_frac(i['h']))
        ys = [_rat(q_frac(v)) for v in str(i['ys']).split(',')]
    else:
        n = int(i['n'])
        f, a, b = {'recip': (1 / (1 + X ** 2), 0, 1), 'exp_sq': (sympy.exp(-X ** 2), 0, 1),
                   'root_cube': (sympy.sqrt(1 + X ** 3), 0, 1), 'ln': (sympy.log(X), 1, 3)}[form]
        h = sympy.Rational(b - a, n)
        ys = [f.subs(X, a + h * k) for k in range(n + 1)]
    if doubled:
        return h * sum(ys)
    return h * (sum(ys) - (ys[0] + ys[-1]) / 2)          # h(y0/2 + y1 + ... + yn/2)


@solver('m67_iv_trapezium')
def _iv_trapezium(form, n=None, h=None, ys=None):
    return [approx(_trapezium({'form': form, 'n': n, 'h': h, 'ys': ys}), 2)]


@typed_slip('k67.trapezium_ends_doubled', 'm67_iv_trapezium')
def _slip_trapezium(i):
    return [_trapezium(i, doubled=True)]
