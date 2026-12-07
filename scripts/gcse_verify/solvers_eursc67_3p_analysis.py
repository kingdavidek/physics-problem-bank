"""Solvers for the S7 3P analysis kinds (functions, exponential and ln models, areas, integrals), from the recorded
inputs only.

See ``solvers_eursc_maths67`` for the rules and the atoms. Every function here is written from the maths and imports
nothing from the generators. The 3P kinds that serve a 5P calculation (a monotone cubic, the greatest value on an
interval, a definite integral, combined integrals, an area split at a zero, a volume) are re-solved by the 5P families
in ``solvers_eursc67_analysis``.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction

import sympy

from . import core
from .registry import fr, solver
from .solvers_eursc67_analysis import _n, _poly, abs_area
from .solvers_eursc_maths67 import (
    X, approx, approx_sf, exact, function_pick, read_value, same_function, set_pick, typed_slip,
)

F = Fraction
OO = sympy.oo
Iv = sympy.Interval
E = sympy.E


def _rat(x):
    x = fr(x)
    return sympy.Rational(x.numerator, x.denominator)


def _ln(v):
    return sympy.log(v)


# ---------------------------------------------------------------------------------------------------------------------
# 3p_functions_review
# ---------------------------------------------------------------------------------------------------------------------

def _turns(f, lo, hi):
    """The x-values strictly inside ]lo, hi[ where f′ = 0, in order (exact)."""
    d = sympy.Poly(sympy.diff(f, X), X)
    return [z for z in d.real_roots() if lo < z < hi] if d.degree() > 0 else []


def _monotone_closed(f, lo, hi, increasing):
    """The union of the closed pieces of [lo, hi] where f goes up (or down), split where f′ = 0."""
    edges = [lo] + sorted(set(_turns(f, lo, hi)), key=float) + [hi]
    out = sympy.EmptySet
    d = sympy.diff(f, X)
    for a, b in zip(edges, edges[1:]):
        slope = d.subs(X, (a + b) / 2)
        if (slope > 0) == increasing and slope != 0:
            out = sympy.Union(out, Iv(a, b))
    return out


@solver('m67_fr3_read_graph')
def _fr3_read_graph(form, want, lo, hi, **coefs):
    f, lo, hi = _poly(coefs), _n(lo), _n(hi)
    if want == 'range':
        values = [f.subs(X, v) for v in [lo, hi] + _turns(f, lo, hi)]
        return [set_pick(Iv(min(values), max(values)), 'range')]
    return [set_pick(_monotone_closed(f, lo, hi, want == 'increasing'), f'where f is {want}')]


@typed_slip('k67.range_domain_swapped', 'm67_fr3_read_graph')
def _slip_range_domain(i):
    return [set_pick(Iv(_n(i['lo']), _n(i['hi'])), 'the domain')]


@typed_slip('k67.graph_up_down_swapped', 'm67_fr3_read_graph')
def _slip_read_monotone(i):
    return [set_pick(_monotone_closed(_poly(i), _n(i['lo']), _n(i['hi']), i['want'] != 'increasing'), 'the other way')]


def _count_in(g, lo, hi):
    return len({r for r in sympy.Poly(g, X).real_roots() if lo <= r <= hi})


@solver('m67_fr3_solutions_graph')
def _fr3_solutions(k, lo, hi, **coefs):
    return [F(_count_in(_poly(coefs) - _n(k), _n(lo), _n(hi)))]


@typed_slip('k67.graph_count_zeros', 'm67_fr3_solutions_graph')
def _slip_count_zeros(i):
    return [F(_count_in(_poly(i), _n(i['lo']), _n(i['hi'])))]


def _avg(fn, t1, t2):
    f = read_value(fn)
    return f.subs(X, _n(t2)) - f.subs(X, _n(t1)), _n(t2) - _n(t1)


@solver('m67_fr3_average_rate')
def _fr3_average_rate(fn, t1=None, t2=None, form=None, a=None, r=None):
    if form == 'find_b':
        b = sympy.Symbol('b')
        f, a_ = read_value(fn), _n(a)
        sols = [s for s in sympy.solve(sympy.Eq(f.subs(X, b) - f.subs(X, a_), _n(r) * (b - a_)), b) if s != a_ and s > a_]
        if len(sols) != 1:
            raise core.Cannot('no single b')
        return [exact(sols[0], 'b')]
    change, width = _avg(fn, t1, t2)
    return [exact(change / width, 'average rate')]


@typed_slip('k67.rate_value_for_end', 'm67_fr3_average_rate')
def _slip_rate_for_end(i):
    return [_n(i['r'])] if i.get('form') == 'find_b' else []


@typed_slip('k67.rate_not_divided', 'm67_fr3_average_rate')
def _slip_rate_not_divided(i):
    return [_avg(i['fn'], i['t1'], i['t2'])[0]]


@solver('m67_fr3_differentiate')
def _fr3_differentiate(fn):
    return [function_pick(sympy.diff(read_value(fn), X), "f'(x)")]


@typed_slip('k67.derivative_product_of_derivatives', 'm67_fr3_differentiate')
def _slip_product_of_derivatives(i):
    # (ax + b)(cx² + d): the two derivatives multiplied, a × 2cx
    f = sympy.Poly(read_value(i['fn']), X)
    top = f.LC()                                        # a·c, the cubic coefficient
    return [function_pick(2 * top * X, "a × 2cx")] if f.degree() == 3 else []


@typed_slip('k67.derivative_constant_kept', 'm67_fr3_differentiate')
def _slip_constant_kept(i):
    f = read_value(i['fn'])
    return [function_pick(sympy.diff(f, X) + f.subs(X, 0), "f'(x) with f's constant term")]


def _optimise(i):
    """(x, value) of the largest value of the model on its natural interval."""
    form = i['form']
    if form == 'fence':                       # width x, length p/2 − x
        p = _n(i['p'])
        f, lo, hi = X * (p / 2 - X), 0, p / 2
    elif form == 'box':                       # squares of side x cut from a card of side a
        a = _n(i['a'])
        f, lo, hi = X * (a - 2 * X) ** 2, 0, a / 2
    elif form == 'profit':
        f, lo, hi = -_n(i['a']) * X ** 2 + _n(i['b']) * X - _n(i['c']), 0, OO
    else:
        raise core.Cannot(f'unknown form {form!r}')
    cands = [z for z in sympy.solve(sympy.diff(f, X), X) if z.is_real and lo < z < hi]
    best = max(cands, key=lambda z: float(f.subs(X, z)))
    if float(sympy.diff(f, X, 2).subs(X, best)) >= 0:
        raise core.Cannot('not a maximum')
    return best, f.subs(X, best)


@solver('m67_fr3_optimise')
def _fr3_optimise(form, p=None, a=None, b=None, c=None):
    return [exact(_optimise({'form': form, 'p': p, 'a': a, 'b': b, 'c': c})[1], 'the largest value')]


@typed_slip('k67.extremum_x_not_value', 'm67_fr3_optimise')
def _slip_optimise_x(i):
    return [_optimise(i)[0]]


# The method a question about a model asks for: a value or a time -> solve; a change over an interval -> the average
# rate; a rate at one moment -> the derivative there; going up or down -> the sign of the derivative.
_METHOD_WORDS = {'read': ('solve',), 'average': ('average',), 'tangent': ('tangent',), 'sign': ('negative',)}


@solver('m67_fr3_method')
def _fr3_method(task):
    words = _METHOD_WORDS[task]
    return [core.Pick(lambda t, w=words: all(x in core.norm_text(t) for x in w), f'the method with {words}')]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_exponential_function
# ---------------------------------------------------------------------------------------------------------------------

def _percent(i, square_step=True):
    A = fr(i['A'])
    if i['form'] == 'growth':
        return (A - 1) * 100
    if i['form'] == 'decay':
        return (1 - A) * 100
    factor = A * A if square_step else A             # y = C·A^(2x): one step multiplies by A²
    return (factor - 1) * 100


@solver('m67_ex3_percentage')
def _ex3_percentage(form, C, A):
    return [_percent({'form': form, 'A': A})]


@typed_slip('k67.factor_as_percent', 'm67_ex3_percentage')
def _slip_factor_percent(i):
    return [fr(i['A']) * 100]


@typed_slip('k67.factor_power_step', 'm67_ex3_percentage')
def _slip_power_step(i):
    return [_percent(i, square_step=False)]


def _tangent_e(i, with_point=True, chain=True):
    K, a, b = _n(i['K']), read_value(str(i['a'])), _n(i.get('b') or 1)
    y0 = K * sympy.exp(b * a)                        # (K e^{bx})′ = bK e^{bx}
    m = b * y0 if chain else y0
    return m * (X - a) + (y0 if with_point else 0)


@solver('m67_ex3_tangent')
def _ex3_tangent(K, a, b=None):
    return [function_pick(_tangent_e({'K': K, 'a': a, 'b': b}), 'tangent')]


@typed_slip('k67.chain_forgot_inner', 'm67_ex3_tangent')
def _slip_tangent_chain(i):
    return [function_pick(_tangent_e(i, chain=False), 'slope without b')] if i.get('b') else []


@typed_slip('k67.tangent_point_forgotten', 'm67_ex3_tangent')
def _slip_tangent_point(i):
    return [function_pick(_tangent_e(i, with_point=False), "f'(a)(x - a) only")]


def _ex3_f(i):
    return _n(i['K']) * sympy.exp(_n(i['a']) * X + _n(i.get('b') or 0)) + _n(i.get('c') or 0) * X ** 2


@solver('m67_ex3_derivative')
def _ex3_derivative(K, a, b=0, c=0):
    return [function_pick(sympy.diff(_ex3_f({'K': K, 'a': a, 'b': b, 'c': c}), X), "f'(x)")]


@typed_slip('k67.chain_forgot_inner', 'm67_ex3_derivative')
def _slip_ex3_chain(i):
    u = _n(i['a']) * X + _n(i.get('b') or 0)
    return [function_pick(_n(i['K']) * sympy.exp(u) + 2 * _n(i.get('c') or 0) * X, 'the inner derivative left out')]


@solver('m67_ex3_growth_factor')
def _ex3_growth_factor(form, K, a):
    A = sympy.exp(_rat(a))
    return [approx_sf(A if form == 'factor' else (A - 1) * 100, 3)]


@typed_slip('k67.rate_as_factor', 'm67_ex3_growth_factor')
def _slip_rate_as_factor(i):
    a = _rat(i['a'])
    return [1 + a if i['form'] == 'factor' else 100 * a]


def _ex3_when(i, divide=True, shift=True):
    K, a, c, d = _n(i['K']), _rat(i['a']), _n(i['c']), _n(i.get('d') or 0)
    top = (c - d) if shift else c
    return _ln(top / K if divide else top) / a


@solver('m67_ex3_when')
def _ex3_when_solve(K, a, c, d=0):
    return [approx_sf(_ex3_when({'K': K, 'a': a, 'c': c, 'd': d}), 3)]


@typed_slip('k67.exp_divide_first', 'm67_ex3_when')
def _slip_ex3_divide(i):
    return [_ex3_when(i, divide=False)]


@typed_slip('k67.exp_constant_forgotten', 'm67_ex3_when')
def _slip_ex3_constant(i):
    return [_ex3_when(i, shift=False)]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_natural_logarithm
# ---------------------------------------------------------------------------------------------------------------------

def _ln3_value(i):
    form, k = i['form'], _n(i['k'])
    if form == 'ln_e_k':
        return sympy.log(sympy.exp(k))
    if form == 'e_ln_k':
        return sympy.exp(sympy.log(k))
    if form == 'ln_recip':
        return sympy.log(1 / sympy.exp(k))
    if form == 'ln_root':
        return sympy.log(sympy.root(E, _n(i['n'])))
    if form == 'ln_product':
        return sympy.log(sympy.exp(_n(i['a'])) * sympy.exp(_n(i['b'])))
    if form == 'e_2ln':
        return sympy.exp(_n(i['m']) * sympy.log(k))
    if form == 'e_minus_ln':
        return sympy.exp(-sympy.log(k))
    if form == 'ln_quotient':
        return sympy.log(sympy.exp(_n(i['a'])) / sympy.exp(_n(i['b'])))
    raise core.Cannot(f'unknown form {form!r}')


@solver('m67_ln3_exact')
def _ln3_exact(form, k, n=None, a=None, b=None, m=None):
    return [exact(sympy.simplify(_ln3_value({'form': form, 'k': k, 'n': n, 'a': a, 'b': b, 'm': m})), 'value')]


@typed_slip('k67.ln_reciprocal_sign', 'm67_ln3_exact')
def _slip_ln_recip(i):
    return [_n(i['k'])]


@typed_slip('k67.ln_product_powers', 'm67_ln3_exact')
def _slip_ln_powers(i):
    a, b = _n(i['a']), _n(i['b'])
    return [a * b if i['form'] == 'ln_product' else a / b]


@typed_slip('k67.exp_ln_power', 'm67_ln3_exact')
def _slip_exp_ln_power(i):
    return [_n(i['m']) * _n(i['k'])]


@typed_slip('k67.exp_ln_minus', 'm67_ln3_exact')
def _slip_exp_ln_minus(i):
    return [-_n(i['k'])]


def _ln3_solve(i, divide=True, shift=True, by_b=True):
    a, b, c, d = _n(i['a']), _n(i['b']), _n(i['c']), _n(i.get('d') or 0)
    top = c - d if shift else c
    inside = top / a if divide else top - a
    return _ln(inside) / (b if by_b else 1)


@solver('m67_ln3_solve_exact')
def _ln3_solve_exact(a, b, c, d=0):
    return [exact(_ln3_solve({'a': a, 'b': b, 'c': c, 'd': d}), 'x')]


@typed_slip('k67.exp_eq_forgot_b', 'm67_ln3_solve_exact')
def _slip_ln3_forgot_b(i):
    return [_ln3_solve(i, by_b=False)]


@typed_slip('k67.exp_divide_first', 'm67_ln3_solve_exact')
def _slip_ln3_divide(i):
    return [_ln3_solve(i, divide=False)]


@typed_slip('k67.exp_constant_forgotten', 'm67_ln3_solve_exact')
def _slip_ln3_constant(i):
    return [_ln3_solve(i, shift=False)]


@solver('m67_ln3_gdc')
def _ln3_gdc(a, b, c):
    return [approx_sf(_ln(_rat(c) / _n(a)) / _ln(_rat(b)), 3)]


@typed_slip('k67.power_base_times_a', 'm67_ln3_gdc')
def _slip_ln3_gdc_base(i):
    return [_ln(_rat(i['c'])) / _ln(_n(i['a']) * _rat(i['b']))]


def _ln3_f(i):
    k, a, b = _n(i['k']), _n(i['a']), _n(i.get('b') or 0)
    return k * sympy.log(a * X + b) + _n(i.get('p1') or 0) * X + _n(i.get('p2') or 0) * X ** 2


@solver('m67_ln3_derivative')
def _ln3_derivative(k, a, b=0, p1=0, p2=0):
    return [function_pick(sympy.diff(_ln3_f({'k': k, 'a': a, 'b': b, 'p1': p1, 'p2': p2}), X), "f'(x)")]


@typed_slip('k67.chain_forgot_inner', 'm67_ln3_derivative')
def _slip_ln3_chain(i):
    rest = _n(i.get('p1') or 0) + 2 * _n(i.get('p2') or 0) * X
    return [function_pick(_n(i['k']) / (_n(i['a']) * X + _n(i.get('b') or 0)) + rest, 'the inner derivative left out')]


@typed_slip('k67.derivative_factor_dropped', 'm67_ln3_derivative')
def _slip_ln3_factor(i):
    k = _n(i['k'])
    return [function_pick(sympy.sign(k) / X + _n(i.get('p1') or 0), 'the factor k left out')] if abs(k) != 1 else []


@solver('m67_ln3_doubling')
def _ln3_doubling(C, A, r):
    return [approx_sf(_ln(_rat(r)) / _ln(_rat(A)), 3)]


@typed_slip('k67.double_the_start', 'm67_ln3_doubling')
def _slip_ln3_start(i):
    return [_ln(_rat(i['r']) * _n(i['C'])) / _ln(_rat(i['A']))]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_exp_log_models
# ---------------------------------------------------------------------------------------------------------------------

def _ln_domain(a, b, closed=False):
    """The x with a(x + b) > 0 (>= 0 when closed)."""
    edge = -_n(b)
    if _n(a) > 0:
        return Iv(edge, OO, not closed, True)
    return Iv(-OO, edge, True, not closed)


@solver('m67_em3_domain')
def _em3_domain(k, a, b):
    return [set_pick(_ln_domain(a, b), 'domain')]


@typed_slip('k67.domain_shift_sign', 'm67_em3_domain')
def _slip_em3_shift(i):
    return [set_pick(_ln_domain(i['a'], -_n(i['b'])), 'x > b')]


@typed_slip('k67.domain_closed', 'm67_em3_domain')
def _slip_em3_closed(i):
    return [set_pick(_ln_domain(i['a'], i['b'], closed=True), 'with the edge')]


@typed_slip('k67.domain_negative_a', 'm67_em3_domain')
def _slip_em3_negative(i):
    return [set_pick(_ln_domain(1, i['b']), 'the sign of a ignored')]


@solver('m67_em3_half_life')
def _em3_half_life(form, K, a=None, T=None):
    if form == 'rate':                                   # K e^(aT) = K/2
        return [approx_sf(_ln(sympy.Rational(1, 2)) / _n(T), 3)]
    rate = _rat(a)
    target = 2 if form == 'doubling' else sympy.Rational(1, 2)
    return [approx_sf(_ln(target) / rate, 3)]


@typed_slip('k67.growth_not_linear', 'm67_em3_half_life')
def _slip_em3_linear(i):
    rate = _rat(i['a'])
    return [1 / rate if i['form'] == 'doubling' else sympy.Rational(1, 2) / -rate]


@typed_slip('k67.decay_rate_sign', 'm67_em3_half_life')
def _slip_em3_rate_sign(i):
    return [_ln(2) / _n(i['T'])]


def _em3_value(i, linear=False):
    C, p, n = _n(i['C']), _rat(i['p']) / 100, _n(i['n'])
    sign = 1 if i['form'] == 'growth' else -1
    return C * (1 + sign * n * p) if linear else C * (1 + sign * p) ** n


@solver('m67_em3_percentage')
def _em3_percentage(form, C, p, n):
    return [approx(_em3_value({'form': form, 'C': C, 'p': p, 'n': n}), 2)]


@typed_slip('k67.simple_for_compound', 'm67_em3_percentage')
def _slip_em3_simple(i):
    return [_em3_value(i, linear=True)]


@typed_slip('k67.decay_linear', 'm67_em3_percentage')
def _slip_em3_decay_linear(i):
    return [_em3_value(i, linear=True)]


def _first_time(model, c):
    """The first t >= 0 with model(t) = c, for a model that rises from below c (bisection)."""
    lo, hi = 0.0, 1.0
    if model(lo) >= c:
        raise core.Cannot('the model starts at or above c')
    while model(hi) < c:
        lo, hi = hi, hi * 2
        if hi > 1e6:
            raise core.Cannot('the model never reaches c')
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if model(mid) < c else (lo, mid)
    return (lo + hi) / 2


@solver('m67_em3_when')
def _em3_when(form, c, P0=None, A=None, L=None, a=None, b=None):
    c = float(fr(c))
    if form == 'power':
        P0f, Af = float(fr(P0)), float(fr(A))
        return [approx_sf(_first_time(lambda t: P0f * Af ** t, c), 3)]
    if form == 'limit':
        Lf, bf = float(fr(L)), float(fr(b))
        return [approx_sf(_first_time(lambda t: Lf * (1 - math.exp(-bf * t)), c), 3)]
    if form == 'logistic':
        Lf, af, bf = float(fr(L)), float(fr(a)), float(fr(b))
        return [approx_sf(_first_time(lambda t: Lf / (1 + af * math.exp(-bf * t)), c), 3)]
    raise core.Cannot(f'unknown form {form!r}')


@typed_slip('k67.power_base_times_a', 'm67_em3_when')
def _slip_em3_base(i):
    return [_ln(_n(i['c'])) / _ln(_n(i['P0']) * _rat(i['A']))]


@typed_slip('k67.limit_model_complement', 'm67_em3_when')
def _slip_em3_complement(i):
    return [-_ln(_n(i['c']) / _n(i['L'])) / _rat(i['b'])]


_T = sympy.Symbol('t', positive=True)


def _logistic(i, a=None):
    a = _rat(i['a']) if a is None else a
    return _rat(i['L']) / (1 + a * sympy.exp(-_rat(i['b']) * _T))


@solver('m67_em3_logistic')
def _em3_logistic(want, L, b, a=None, N0=None):
    i = {'L': L, 'b': b, 'a': a}
    if want == 'limit':
        return [exact(sympy.limit(_logistic(i), _T, OO), 'limit')]
    if want == 'start':
        return [exact(_logistic(i).subs(_T, 0), 'N(0)')]
    A = sympy.Symbol('A')
    sols = sympy.solve(sympy.Eq(_logistic(i, a=A).subs(_T, 0), _rat(N0)), A)
    if len(sols) != 1:
        raise core.Cannot('one a expected')
    return [exact(sols[0], 'a')]


@typed_slip('k67.logistic_start_for_limit', 'm67_em3_logistic')
def _slip_logistic_start(i):
    return [_rat(i['L']) / (1 + _rat(i['a']))]


@typed_slip('k67.exp_zero_is_one', 'm67_em3_logistic')
def _slip_logistic_e0(i):
    return [_rat(i['L'])]


@typed_slip('k67.logistic_minus_one', 'm67_em3_logistic')
def _slip_logistic_minus(i):
    return [_rat(i['L']) / _rat(i['N0'])]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_area_approximation
# ---------------------------------------------------------------------------------------------------------------------

def _corners(text):
    return [tuple(_rat(v) for v in p.split(',')) for p in str(text).split(';')]


@solver('m67_aa_distance')
def _aa_distance(pts):
    t = sympy.Symbol('t')
    total = 0
    for (x0, y0), (x1, y1) in zip(_corners(pts), _corners(pts)[1:]):
        if y0 < 0 or y1 < 0:
            raise core.Cannot('a speed below 0')
        total += sympy.integrate(y0 + (y1 - y0) * (t - x0) / (x1 - x0), (t, x0, x1))
    return [exact(total, 'distance')]


@typed_slip('k67.distance_max_times_time', 'm67_aa_distance')
def _slip_aa_rectangle(i):
    pts = _corners(i['pts'])
    return [max(y for _, y in pts) * (pts[-1][0] - pts[0][0])]


def _aa_sum(i, rule=None):
    rule = rule or i['rule']
    if rule == 'mean':
        return (_rat(i['L']) + _rat(i['R'])) / 2
    f, a, h, n = read_value(i['fn']), _rat(i['a']), _rat(i['h']), int(i['n'])
    y = [f.subs(X, a + j * h) for j in range(n + 1)]
    if rule == 'gap':                              # the right estimate minus the left one
        return h * sum(y[1:]) - h * sum(y[:n])
    if rule == 'left':
        return h * sum(y[:n])
    if rule == 'right':
        return h * sum(y[1:])
    if rule == 'trapezium':                        # each strip a trapezium: h (y_j + y_{j+1}) / 2
        return sum(h * (y[j] + y[j + 1]) / 2 for j in range(n))
    if rule == 'middle':
        return h * sum(f.subs(X, a + (j + sympy.Rational(1, 2)) * h) for j in range(n))
    raise core.Cannot(f'unknown rule {rule!r}')


@solver('m67_aa_sum')
def _aa_sum_solve(rule, fn=None, a=None, h=None, n=None, L=None, R=None):
    return [exact(_aa_sum({'rule': rule, 'fn': fn, 'a': a, 'h': h, 'n': n, 'L': L, 'R': R}), 'estimate')]


@typed_slip('k67.left_right_swapped', 'm67_aa_sum')
def _slip_aa_side(i):
    return [_aa_sum(i, 'right' if i['rule'] == 'left' else 'left')]


@typed_slip('k67.strip_width_forgotten', 'm67_aa_sum')
def _slip_aa_width(i):
    return [_aa_sum(i) / _rat(i['h'])]


@typed_slip('k67.trapezium_ends_doubled', 'm67_aa_sum')
def _slip_aa_ends(i):
    # h/2 times every value doubled: h times the sum of all the values
    f, a, h, n = read_value(i['fn']), _rat(i['a']), _rat(i['h']), int(i['n'])
    return [h * sum(f.subs(X, a + j * h) for j in range(n + 1))]


@typed_slip('k67.middle_at_left_end', 'm67_aa_sum')
def _slip_aa_middle(i):
    return [_aa_sum(i, 'left')]


@typed_slip('k67.trapezium_mean_not_halved', 'm67_aa_sum')
def _slip_aa_mean(i):
    return [_rat(i['L']) + _rat(i['R'])]


def _line_area(i):
    f = _rat(i['m']) * X + _n(i['c'])
    a, b = _n(i['a']), _n(i['b'])
    if f.subs(X, a) < 0 or f.subs(X, b) < 0:
        raise core.Cannot('the line is not above the x-axis')
    return sympy.integrate(f, (X, a, b))


@solver('m67_aa_exact_line')
def _aa_exact_line(m, c, a, b):
    return [exact(_line_area({'m': m, 'c': c, 'a': a, 'b': b}), 'area')]


@typed_slip('k67.trapezium_no_half', 'm67_aa_exact_line')
def _slip_aa_no_half(i):
    return [2 * _line_area(i)]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_integration
# ---------------------------------------------------------------------------------------------------------------------

def option_expr(text):
    """An expression option (TeX or plain) as SymPy: e^{3x} flattens to e^3x, read as e^(3x)."""
    from .latex import plain
    t = plain(str(text)).replace(' ', '')
    t = re.sub(r'e\^(-?\d*x)', r'e^(\1)', t)
    return read_value(t)


def which_f(i):
    if i['form'] == 'poly':
        return _n(i['p2']) * X ** 2 + _n(i['p1']) * X + _n(i['p0'])
    return _n(i['k']) * sympy.exp(_n(i['a']) * X) + _n(i['m'])


@solver('m67_in3_which')
def _in3_which(form, p2=None, p1=None, p0=None, k=None, a=None, m=None):
    f = which_f({'form': form, 'p2': p2, 'p1': p1, 'p0': p0, 'k': k, 'a': a, 'm': m})

    def test(text):
        try:
            return same_function(sympy.diff(option_expr(text), X), f)
        except (core.Cannot, TypeError, ValueError, ZeroDivisionError):
            return False
    return [core.Pick(test, 'a primitive of f')]


@solver('m67_in3_area_function')
def _in3_area_function(form, fn):
    g = read_value(fn)
    return [function_pick(g if form == 'f_given' else sympy.diff(g, X), "A'(x) = f(x)")]


@typed_slip('k67.area_function_primitive', 'm67_in3_area_function')
@typed_slip('k67.area_function_integrated', 'm67_in3_area_function')
def _slip_area_function(i):
    t = sympy.Symbol('t')
    g = read_value(i['fn']).subs(X, t)
    return [function_pick(sympy.integrate(g, (t, 0, X)), 'integrated from 0 to x')]


def _primitive(i, fixed=True):
    t = sympy.Symbol('t', real=True)
    f = read_value(i['fn']).subs(X, t)
    if fixed:
        return sympy.integrate(f, (t, _n(i['x0']), X))
    return sympy.integrate(f, t).subs(t, X)


@solver('m67_in3_primitive')
def _in3_primitive(form, fn, x0):
    return [function_pick(_primitive({'fn': fn, 'x0': x0}), 'F with F(x0) = 0')]


@typed_slip('k67.primitive_no_constant', 'm67_in3_primitive')
def _slip_in3_no_constant(i):
    return [function_pick(_primitive(i, fixed=False), 'a primitive with no constant')]


def _simpson(g, a, b, n=2000):
    h = (b - a) / n
    return h / 3 * (g(a) + g(b) + sum((4 if j % 2 else 2) * g(a + j * h) for j in range(1, n)))


def _meet_points(h, lo=-10.0, hi=10.0, step=0.005):
    out, x = [], lo
    while x < hi:
        if h(x) * h(x + step) < 0:
            a, b = x, x + step
            for _ in range(100):
                mid = (a + b) / 2
                a, b = (mid, b) if (h(a) < 0) == (h(mid) < 0) else (a, mid)
            out.append((a + b) / 2)
        x += step
    return out


def _gdc_pair(i):
    if i['form'] == 'parab_exp':
        c, b = float(fr(i['c'])), float(fr(i['b']))
        return lambda x: c - x * x, lambda x: math.exp(b * x)
    k = float(fr(i['k']))
    return lambda x: x + k, math.exp


def _gdc_area(i, signed=False, ends=None):
    f, g = _gdc_pair(i)
    meet = _meet_points(lambda x: f(x) - g(x))
    if len(meet) != 2:
        raise core.Cannot(f'{len(meet)} meeting points')
    a, b = ends or meet
    if signed:
        return _simpson(lambda x: g(x) - f(x), a, b)
    return _simpson(lambda x: abs(f(x) - g(x)), a, b)


@solver('m67_in3_gdc_area')
def _in3_gdc_area(form, c=None, b=None, k=None):
    return [approx_sf(_gdc_area({'form': form, 'c': c, 'b': b, 'k': k}), 3)]


@typed_slip('k67.area_wrong_ends', 'm67_in3_gdc_area')
def _slip_gdc_ends(i):
    r = math.sqrt(float(fr(i['c'])))
    return [_gdc_area(i, ends=(-r, r))]


@typed_slip('k67.area_between_order', 'm67_in3_gdc_area')
def _slip_gdc_signed(i):
    return [_gdc_area(i, signed=True)]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_integration_applications
# ---------------------------------------------------------------------------------------------------------------------

def _motion(i, want=None):
    v, T = read_value(i['fn']), _n(i['T'])
    if (want or i['want']) == 'displacement':
        return sympy.integrate(v, (X, 0, T))
    return abs_area(v, 0, T)


@solver('m67_ia_motion')
def _ia_motion(want, fn, T):
    return [exact(_motion({'want': want, 'fn': fn, 'T': T}), want)]


@typed_slip('k67.displacement_not_distance', 'm67_ia_motion')
def _slip_ia_distance(i):
    return [_motion(i, 'distance')]


@typed_slip('k67.area_signed', 'm67_ia_motion')
def _slip_ia_displacement(i):
    return [_motion(i, 'displacement')]


def _speeds(i):
    return [_n(v) for v in str(i['vs']).split(',')]


@solver('m67_ia_table')
def _ia_table(h, vs):
    v = _speeds({'vs': vs})
    return [exact(sum(_n(h) * v[j] for j in range(len(v) - 1)), 'left sum')]


@typed_slip('k67.left_last_included', 'm67_ia_table')
def _slip_ia_last(i):
    return [_n(i['h']) * sum(_speeds(i))]


@typed_slip('k67.strip_width_forgotten', 'm67_ia_table')
def _slip_ia_width(i):
    return [sum(_speeds(i)[:-1])]


def _accel(i, v0=None):
    """Integrate the acceleration from t = 0 with v(0) = v0 (and s(0) = 0)."""
    t = sympy.Symbol('t', real=True)
    v0 = _n(i['v0']) if v0 is None else v0
    form = i['form']
    if form == 'speed':
        return v0 + sympy.integrate(_rat(i['a']), (t, 0, _n(i['t'])))
    if form == 'stop':
        v = v0 - _n(i['d']) * t
        stop = sympy.solve(sympy.Eq(v, 0), t)[0]
        return sympy.integrate(v, (t, 0, stop))
    if form == 'linear':
        u = sympy.Symbol('u', real=True)
        v = v0 + sympy.integrate(_n(i['k']) * u, (u, 0, t))
        return sympy.integrate(v, (t, 0, _n(i['t'])))
    raise core.Cannot(f'unknown form {form!r}')


@solver('m67_ia_accel')
def _ia_accel(form, v0, t=None, a=None, d=None, k=None):
    return [exact(_accel({'form': form, 'v0': v0, 't': t, 'a': a, 'd': d, 'k': k}), form)]


@typed_slip('k67.motion_forgot_v0', 'm67_ia_accel')
def _slip_ia_v0(i):
    return [_accel(i, v0=0)]


@typed_slip('k67.stopping_half_missing', 'm67_ia_accel')
def _slip_ia_half(i):
    return [_n(i['v0']) ** 2 / _n(i['d'])]


def _added(i):
    t = sympy.Symbol('t', real=True)
    return sympy.integrate(_n(i['p']) + _n(i['q']) * t, (t, 0, _n(i['T'])))


@solver('m67_ia_total')
def _ia_total(V0, p, q, T):
    return [exact(_n(V0) + _added({'p': p, 'q': q, 'T': T}), 'amount')]


@typed_slip('k67.total_start_forgotten', 'm67_ia_total')
def _slip_ia_start(i):
    return [_added(i)]


def _arc(i, with_one=True):
    m = _rat(i['m'])
    f = m * X + _n(i['c'])
    d = sympy.diff(f, X)
    body = sympy.sqrt((1 if with_one else 0) + d ** 2)
    return sympy.integrate(body, (X, _n(i['a']), _n(i['b'])))


@solver('m67_ia_arc')
def _ia_arc(m, c, a, b):
    return [exact(_arc({'m': m, 'c': c, 'a': a, 'b': b}), 'length')]


@typed_slip('k67.arc_one_forgotten', 'm67_ia_arc')
def _slip_ia_arc(i):
    return [_arc(i, with_one=False)]
