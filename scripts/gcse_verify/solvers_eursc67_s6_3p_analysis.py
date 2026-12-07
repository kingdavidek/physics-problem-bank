"""Solvers for the S6 3P function and calculus kinds of Phase 5 that do not serve an S6 5P generator, from the recorded
inputs only.

See ``solvers_eursc_maths67`` for the rules and the atoms. Every function here is written from the maths and imports
nothing from the generators: a drawn function is read as the polyline through its recorded grid points (values,
pieces that go up or down, signs, crossings), quadratics with SymPy's ``solve``, derivatives with ``diff``, limits by
putting h = 0 into the simplified slope, periods from their definition.
"""
from __future__ import annotations

import math
from fractions import Fraction

import sympy

from . import core
from .registry import fr, solver
from .solvers_eursc67_s6_functions import ineq_set, smallest_period
from .solvers_eursc_maths67 import (
    X, approx_sf, function_pick, list_pick, read_value, same, set_pick, tuple_pick, typed_slip, value_pick,
)

F = Fraction
OO = sympy.oo


def _q(x):
    x = fr(x)
    return sympy.Rational(x.numerator, x.denominator)


def _word(want):
    def n(t):
        return core.norm_text(str(t).replace('−', '-'))
    return core.Pick(lambda t, w=want: n(t) == n(w), want)


def _poly(i, names=('p3', 'p2', 'p1', 'p0')):
    deg = len(names) - 1
    return sum(_q(i[n]) * X ** (deg - k) for k, n in enumerate(names))


# ---------------------------------------------------------------------------------------------------------------------
# 3p_functions_from_graphs: the polyline through the recorded grid points
# ---------------------------------------------------------------------------------------------------------------------

def _pts(i):
    return [(F(a), F(b)) for a, b in (p.split(':') for p in str(i['pts']).split(','))]


def _at(pts, x):
    x = F(x)
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if x1 <= x <= x2:
            return y1 + (y2 - y1) * (x - x1) / (x2 - x1)
    raise core.Cannot('outside the drawn domain')


def _level_set(pts, test):
    """{x in the drawn domain : test(f(x))} as a SymPy set, from the polyline: the pieces between the points where f
    meets the levels 0 (or crosses), tested at their middles, the meeting points tested on their own."""
    xs = sorted({x for x, _ in pts})
    marks = set(xs)
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        for lvl in (0,):
            if (y1 - lvl) * (y2 - lvl) < 0:
                marks.add(x1 + (lvl - y1) * (x2 - x1) / (y2 - y1))
    marks = sorted(marks)
    out = sympy.EmptySet
    for a, b in zip(marks, marks[1:]):
        if test(_at(pts, (a + b) / 2)):
            out = sympy.Union(out, sympy.Interval.open(_q(a), _q(b)))
    for m in marks:
        if test(_at(pts, m)):
            out = sympy.Union(out, sympy.FiniteSet(_q(m)))
    return sympy.simplify(out)


def _shift(pts, k):
    return [(x, y - k) for x, y in pts]


@solver('m67_s63_read_value')
def _read_value(ask, pts, at=None, k=None):
    p = _pts({'pts': pts})
    if ask == 'value':
        return [_at(p, at)]
    xs = []
    for (x1, y1), (x2, y2) in zip(p, p[1:]):
        if y1 != y2 and min(y1, y2) <= fr(k) <= max(y1, y2):
            xs.append(x1 + (fr(k) - y1) * (x2 - x1) / (y2 - y1))
    xs = sorted(set(xs))
    if len(xs) != 1:
        raise core.Cannot(f'{len(xs)} solutions')
    return [xs[0]]


@typed_slip('k67.read_value_axes', 'm67_s63_read_value')
def _slip_read_axes(i):
    p = _pts(i)
    if i['ask'] == 'value':
        return [fr(i['at'])]
    try:
        return [_at(p, i['k'])]
    except core.Cannot:
        return []


def _monotone(pts, up):
    out = sympy.EmptySet
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if (y2 > y1) == up:
            out = sympy.Union(out, sympy.Interval(_q(x1), _q(x2)))
    return sympy.simplify(out)


@solver('m67_s63_monotone')
def _monotone_solver(want, pts):
    return [set_pick(_monotone(_pts({'pts': pts}), want == 'increases'), want)]


@typed_slip('k67.graph_up_down_swapped', 'm67_s63_monotone')
def _slip_monotone(i):
    return [set_pick(_monotone(_pts(i), i['want'] != 'increases'), 'the other direction')]


@solver('m67_s63_sign')
def _sign(want_word, pts, form=None):
    p = _pts({'pts': pts})
    if form == 'and_up':                        # positive and increasing at once
        return [set_pick(sympy.Intersection(_level_set(p, lambda v: v > 0), _monotone(p, True)), 'both')]
    if form == 'or_zero':                       # f(x) ≥ 0 or f(x) ≤ 0: the zeros included
        return [set_pick(_level_set(p, (lambda v: v >= 0) if want_word == 'positive' else (lambda v: v <= 0)),
                         want_word)]
    return [set_pick(_level_set(p, (lambda v: v > 0) if want_word == 'positive' else (lambda v: v < 0)), want_word)]


@typed_slip('k67.both_only_positive', 'm67_s63_sign')
def _slip_both_pos(i):
    return [set_pick(_level_set(_pts(i), lambda v: v > 0), 'positive only')] if i.get('form') == 'and_up' else []


@typed_slip('k67.both_only_increasing', 'm67_s63_sign')
def _slip_both_up(i):
    return [set_pick(_monotone(_pts(i), True), 'increasing only')] if i.get('form') == 'and_up' else []


@typed_slip('k67.sign_zero_excluded', 'm67_s63_sign')
def _slip_sign_zero_out(i):
    if i.get('form') != 'or_zero':
        return []
    p = _pts(i)
    return [set_pick(_level_set(p, (lambda v: v > 0) if i['want_word'] == 'positive' else (lambda v: v < 0)), 'strict')]


@typed_slip('k67.sign_reversed', 'm67_s63_sign')
def _slip_sign_rev(i):
    if i.get('form') == 'and_up':
        return []
    p = _pts(i)
    if i.get('form') == 'or_zero':
        return [set_pick(_level_set(p, (lambda v: v <= 0) if i['want_word'] == 'positive' else (lambda v: v >= 0)),
                         'other')]
    return [set_pick(_level_set(p, (lambda v: v < 0) if i['want_word'] == 'positive' else (lambda v: v > 0)), 'other')]


@typed_slip('k67.sign_zero_included', 'm67_s63_sign')
def _slip_sign_zero(i):
    if i.get('form') in ('and_up', 'or_zero'):
        return []
    p = _pts(i)
    return [set_pick(_level_set(p, (lambda v: v >= 0) if i['want_word'] == 'positive' else (lambda v: v <= 0)),
                     'with the zeros')]


@solver('m67_s63_count')
def _count(k, pts):
    p = _shift(_pts({'pts': pts}), fr(k))
    if any(y == 0 for _, y in p):
        raise core.Cannot('the level touches a grid point')
    return [F(sum(1 for (x1, y1), (x2, y2) in zip(p, p[1:]) if y1 * y2 < 0))]


@solver('m67_s63_above')
def _above_solver(k, pts, form=None, k2=None):
    p = _shift(_pts({'pts': pts}), fr(k))
    if form == 'between':                       # k < f(x) < k2
        p2 = _shift(_pts({'pts': pts}), fr(k2))
        return [set_pick(sympy.Intersection(_level_set(p, lambda v: v > 0), _level_set(p2, lambda v: v < 0)),
                         'between the lines')]
    return [set_pick(_level_set(p, lambda v: v > 0), 'f(x) > k')]


@typed_slip('k67.between_one_line', 'm67_s63_above')
def _slip_between(i):
    if i.get('form') != 'between':
        return []
    return [set_pick(_level_set(_shift(_pts(i), fr(i['k'])), lambda v: v > 0), 'above the lower line only')]


@typed_slip('k67.sign_reversed', 'm67_s63_above')
def _slip_above(i):
    if i.get('form') == 'between':
        return []
    p = _shift(_pts(i), fr(i['k']))
    return [set_pick(_level_set(p, lambda v: v < 0), 'f(x) < k')]


@solver('m67_s63_abs')
def _abs(a, b, m, k):
    a, b, m, k = (_q(v) for v in (a, b, m, k))
    sols = sympy.solve(sympy.Eq(sympy.Abs(a * X + b) + m, k), X)
    return [list_pick(sols, 'the solutions')]


@typed_slip('k67.abs_one_case', 'm67_s63_abs')
def _slip_abs(i):
    a, b, m, k = (_q(i[v]) for v in ('a', 'b', 'm', 'k'))
    return [list_pick([(k - m - b) / a], 'only the positive case')]


def abs_panel(base, label):
    f = read_value(base)
    return {'abs': sympy.Abs(f), 'inside': f.subs(X, sympy.Abs(X)), 'neg_abs': -sympy.Abs(f), 'neg': -f}[label]


def panel_label(i, text):
    t = core.norm_text(text)
    for k in range(4):
        if t == core.norm_text(f'Graph {k + 1}'):
            return i[f'p{k}']
    return None


def _same_on_grid(f, g):
    return all(same(f.subs(X, t), g.subs(X, t)) for t in [sympy.Rational(n, 3) for n in range(-15, 16)])


@solver('m67_s63_abs_graph')
def _abs_graph(base, p0, p1, p2, p3):
    i = {'base': base, 'p0': p0, 'p1': p1, 'p2': p2, 'p3': p3}
    want = sympy.Abs(read_value(base))

    def test(text):
        lab = panel_label(i, text)
        return lab is not None and _same_on_grid(abs_panel(base, lab), want)
    return [core.Pick(test, '|f(x)|')]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_quadratic_functions
# ---------------------------------------------------------------------------------------------------------------------

def _abc(i):
    return _q(i['a']) * X ** 2 + _q(i['b']) * X + _q(i['c'])


@solver('m67_s63_quad_value')
def _quad_value(ask, a, b, c, t=None):
    f = _abc({'a': a, 'b': b, 'c': c})
    return [fr(f.subs(X, 0 if ask == 'intercept' else _q(t)))]


@typed_slip('k67.square_negative', 'm67_s63_quad_value')
def _slip_quad_square(i):
    if i['ask'] != 'value' or fr(i['t']) >= 0:
        return []
    t = _q(i['t'])
    return [fr(-_q(i['a']) * t * t + _q(i['b']) * t + _q(i['c']))]


@typed_slip('k67.intercept_leading', 'm67_s63_quad_value')
def _slip_quad_lead(i):
    return [fr(i['a'])] if i['ask'] == 'intercept' else []


@solver('m67_s63_vertex_form')
def _vertex_form(a, h, k):
    f = _q(a) * (X - _q(h)) ** 2 + _q(k)
    x0 = sympy.solve(sympy.diff(f, X), X)[0]
    return [tuple_pick((x0, f.subs(X, x0)), 'the vertex')]


@typed_slip('k67.vertex_h_sign', 'm67_s63_vertex_form')
def _slip_vertex(i):
    return [tuple_pick((-_q(i['h']), _q(i['k'])), '(−h, k)')]


def _intercept_f(i):
    if 'r' in i:
        return _q(i['a']) * (X - _q(i['r'])) * (X - _q(i['t']))
    return _abc(i)


@solver('m67_s63_intercepts')
def _intercepts(**i):
    return [list_pick([z for z in sympy.solve(_intercept_f(i), X) if z.is_real], 'the x-intercepts')]


@typed_slip('k67.solve_value_sign', 'm67_s63_intercepts')
def _slip_int_sign(i):
    return [list_pick([-z for z in sympy.solve(_intercept_f(i), X) if z.is_real], 'the signs changed')]


@typed_slip('k67.formula_minus_b', 'm67_s63_intercepts')
def _slip_int_b(i):
    if 'r' in i:
        return []
    f = _q(i['a']) * X ** 2 - _q(i['b']) * X + _q(i['c'])
    return [list_pick([z for z in sympy.solve(f, X) if z.is_real], 'b for −b')]


_REL = {'>': lambda e: e > 0, '<': lambda e: e < 0, '>=': lambda e: e >= 0, '<=': lambda e: e <= 0}


@solver('m67_s63_quad_ineq')
def _quad_ineq(a, b, c, rel):
    return [set_pick(ineq_set(_abc({'a': a, 'b': b, 'c': c}), rel), 'the solution set')]


@typed_slip('k67.sign_reversed', 'm67_s63_quad_ineq')
def _slip_quad_ineq(i):
    flip = {'>': '<', '<': '>', '>=': '<=', '<=': '>='}[i['rel']]
    return [set_pick(ineq_set(_abc(i), flip), 'the other sign')]


def _quad_model_f(i):
    if i['ask'] == 'land':
        return -5 * X ** 2 + _q(i['b']) * X + _q(i['c'])
    return -5 * X ** 2 + _q(i['v0']) * X + _q(i['h0'])


@solver('m67_s63_quad_model')
def _quad_model(**i):
    h = _quad_model_f(i)
    if i['ask'] == 'land':
        ts = [t for t in sympy.solve(h, X) if t.is_real and t > 0]
        if len(ts) != 1:
            raise core.Cannot('no single landing time')
        return [fr(ts[0])]
    t0 = sympy.solve(sympy.diff(h, X), X)[0]
    return [fr(h.subs(X, t0) if i['ask'] == 'height' else t0)]


@typed_slip('k67.model_negative_time', 'm67_s63_quad_model')
def _slip_qm_neg(i):
    if i['ask'] != 'land':
        return []
    return [fr(t) for t in sympy.solve(_quad_model_f(i), X) if t.is_real and t < 0]


@typed_slip('k67.extremum_x_not_value', 'm67_s63_quad_model')
def _slip_qm_x(i):
    return [fr(sympy.solve(sympy.diff(_quad_model_f(i), X), X)[0])] if i['ask'] == 'height' else []


@typed_slip('k67.model_time_not_height', 'm67_s63_quad_model')
def _slip_qm_h(i):
    if i['ask'] != 'time':
        return []
    h = _quad_model_f(i)
    return [fr(h.subs(X, sympy.solve(sympy.diff(h, X), X)[0]))]


@solver('m67_s63_line_meets')
def _line_meets(a, b, c, m, p):
    f = _abc({'a': a, 'b': b, 'c': c}) - (_q(m) * X + _q(p))
    return [list_pick([z for z in sympy.solve(f, X) if z.is_real], 'the x-coordinates')]


@typed_slip('k67.solve_value_sign', 'm67_s63_line_meets')
def _slip_lm(i):
    f = _abc(i) - (_q(i['m']) * X + _q(i['p']))
    return [list_pick([-z for z in sympy.solve(f, X) if z.is_real], 'the signs changed')]


def _n_roots(f):
    return F(len({z for z in sympy.solve(f, X) if z.is_real}))


@solver('m67_s63_discriminant')
def _discriminant(a, b, c=None, form=None):
    if form == 'touch':                         # the c with b² − 4ac = 0
        cc = sympy.Symbol('cc')
        return [F(str(sympy.solve(_q(b) ** 2 - 4 * _q(a) * cc, cc)[0]))]
    return [_n_roots(_abc({'a': a, 'b': b, 'c': c}))]


@typed_slip('k67.touch_c_forgot_a', 'm67_s63_discriminant')
def _slip_touch_a(i):
    return [F(int(i['b']) ** 2, 4)] if i.get('form') == 'touch' else []


@typed_slip('k67.discriminant_sign', 'm67_s63_discriminant')
def _slip_disc(i):
    if i.get('form') == 'touch':
        return [-F(int(i['b']) ** 2, 4 * int(i['a']))]
    a, b, c = (fr(i[v]) for v in 'abc')
    d = b * b + 4 * a * c
    return [F(2 if d > 0 else 1 if d == 0 else 0)]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_linear_inverse_exponential
# ---------------------------------------------------------------------------------------------------------------------

def _two(i):
    return fr(i['x1']), fr(i['y1']), fr(i['x2']), fr(i['y2'])


@solver('m67_s63_linear')
def _linear(ask, x1, y1, x2, y2, x3=None):
    a, b, c, d = _two({'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2})
    m = (d - b) / (c - a)
    return [m if ask == 'slope' else b + m * (fr(x3) - a)]


@typed_slip('k67.slope_inverted', 'm67_s63_linear')
def _slip_lin_inv(i):
    a, b, c, d = _two(i)
    return [(c - a) / (d - b)] if i['ask'] == 'slope' and d != b else []


@typed_slip('k67.linear_start_missed', 'm67_s63_linear')
def _slip_lin_start(i):
    if i['ask'] != 'value':
        return []
    a, b, c, d = _two(i)
    return [(d - b) / (c - a) * fr(i['x3'])]


@solver('m67_s63_inverse')
def _inverse(x1, y1, x2):
    k = fr(x1) * fr(y1)
    return [k / fr(x2)]


@typed_slip('k67.inverse_as_direct', 'm67_s63_inverse')
def _slip_inv(i):
    return [fr(i['y1']) * fr(i['x2']) / fr(i['x1'])]


@solver('m67_s63_exponential')
def _exponential(ask, p, up, a=None, n=None, v=None):
    b = 1 + (1 if int(up) else -1) * F(int(p), 100)
    if ask == 'start':                          # a from a·bⁿ = v
        return [approx_sf(fr(v) / b ** int(n), 3)]
    return [approx_sf(b if ask == 'factor' else fr(a) * b ** int(n), 3)]


@typed_slip('k67.start_multiplied', 'm67_s63_exponential')
def _slip_exp_start(i):
    if i['ask'] != 'start':
        return []
    b = 1 + (1 if int(i['up']) else -1) * F(int(i['p']), 100)
    return [fr(i['v']) * b ** int(i['n'])]


@typed_slip('k67.factor_percent_only', 'm67_s63_exponential')
def _slip_exp_pct(i):
    return [F(int(i['p']), 100)] if i['ask'] == 'factor' else []


@typed_slip('k67.factor_sign', 'm67_s63_exponential')
def _slip_exp_sign(i):
    return [1 - (1 if int(i['up']) else -1) * F(int(i['p']), 100)] if i['ask'] == 'factor' else []


@typed_slip('k67.exp_as_linear', 'm67_s63_exponential')
def _slip_exp_lin(i):
    if i['ask'] == 'start':
        p, n = F(int(i['p']), 100), int(i['n'])
        return [fr(i['v']) / (1 + (1 if int(i['up']) else -1) * p * n)]
    if i['ask'] != 'value':
        return []
    a, p, n = fr(i['a']), F(int(i['p']), 100), int(i['n'])
    return [a + (1 if int(i['up']) else -1) * a * p * n]


@solver('m67_s63_overtake')
def _overtake(a, b, c, m):
    a, b, c, m = fr(a), fr(b), fr(c), fr(m)
    for x in range(0, 200):
        if a * b ** x > c + m * x:
            return [F(x)]
    raise core.Cannot('A never passes B')


@typed_slip('k67.overtake_off_by_one', 'm67_s63_overtake')
def _slip_overtake(i):
    return [_overtake(i['a'], i['b'], i['c'], i['m'])[0] - 1]


@solver('m67_s63_exp_solve')
def _exp_solve(a, b, c, d=0):
    t = sympy.Symbol('t', real=True)
    sol = sympy.solve(sympy.Eq(_q(a) * _q(b) ** t + _q(d), _q(c)), t)
    if len(sol) != 1:
        raise core.Cannot('no single solution')
    return [approx_sf(sol[0], 3)]


@typed_slip('k67.exp_solve_divide', 'm67_s63_exp_solve')
def _slip_exp_solve(i):
    return [float((fr(i['c']) - fr(i.get('d', 0))) / (fr(i['a']) * fr(i['b'])))]


@typed_slip('k67.exp_solve_order', 'm67_s63_exp_solve')
def _slip_exp_order(i):
    if not fr(i.get('d', 0)):
        return []
    w = fr(i['c']) / fr(i['a'])
    return [math.log(float(w)) / math.log(float(fr(i['b'])))] if w > 0 else []


@solver('m67_s63_two_points')
def _two_points(x1, y1, x2, y2, ask):
    a, b = sympy.symbols('a b', positive=True)
    sol = sympy.solve([sympy.Eq(a * b ** int(x1), _q(y1)), sympy.Eq(a * b ** int(x2), _q(y2))], [a, b], dict=True)
    if len(sol) != 1:
        raise core.Cannot('no single (a, b)')
    return [fr(sol[0][a if ask == 'a' else b])]


@typed_slip('k67.two_points_linear', 'm67_s63_two_points')
def _slip_two_lin(i):
    a, b, c, d = _two(i)
    return [(d - b) / (c - a)] if i['ask'] == 'b' else []


# ---------------------------------------------------------------------------------------------------------------------
# 3p_rate_of_change
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_s63_secant')
def _secant(x1, x2, **i):
    f = _poly(i)
    a, b = _q(x1), _q(x2)
    m = (f.subs(X, b) - f.subs(X, a)) / (b - a)
    return [function_pick(m * (X - a) + f.subs(X, a), 'the secant')]


@typed_slip('k67.secant_point_missed', 'm67_s63_secant')
def _slip_secant(i):
    f = _poly(i)
    a, b = _q(i['x1']), _q(i['x2'])
    return [function_pick((f.subs(X, b) - f.subs(X, a)) / (b - a) * X, 'y = mx')]


@solver('m67_s63_estimate')
def _estimate(a, b, c, at):
    f = _abc({'a': a, 'b': b, 'c': c})
    h = sympy.Symbol('h')
    return [fr(sympy.limit((f.subs(X, _q(at) + h) - f.subs(X, _q(at))) / h, h, 0))]


@typed_slip('k67.estimate_first_value', 'm67_s63_estimate')
def _slip_estimate(i):
    f = _abc(i)
    h = sympy.Rational(1, 10)
    return [fr((f.subs(X, _q(i['at']) + h) - f.subs(X, _q(i['at']))) / h)]


@solver('m67_s63_slope_h')
def _slope_h(at, **i):
    f = _poly(i)
    h = sympy.Symbol('h')
    m = sympy.cancel((f.subs(X, _q(at) + h) - f.subs(X, _q(at))) / h)
    return [fr(m.subs(h, 0))]


@typed_slip('k67.limit_h_one', 'm67_s63_slope_h')
def _slip_slope_h(i):
    f = _poly(i)
    a = _q(i['at'])
    return [fr(f.subs(X, a + 1) - f.subs(X, a))]


def _tangent_parts(i):
    a = _q(i['a'])
    if i['form'] == 'given':
        return a, _q(i['fa']), _q(i['m'])
    f = read_value(i['fn'])
    return a, f.subs(X, a), sympy.diff(f, X).subs(X, a)


@solver('m67_s63_tangent')
def _tangent(**i):
    a, fa, m = _tangent_parts(i)
    return [function_pick(m * (X - a) + fa, 'the tangent')]


@typed_slip('k67.tangent_a_missed', 'm67_s63_tangent')
def _slip_tangent(i):
    a, fa, m = _tangent_parts(i)
    return [function_pick(m * X + fa, 'y = mx + f(a)')] if a != 0 else []


@solver('m67_s63_read_tangent')
def _read_tangent(x1, y1, x2, y2):
    return [(fr(y2) - fr(y1)) / (fr(x2) - fr(x1))]


@typed_slip('k67.slope_inverted', 'm67_s63_read_tangent')
def _slip_read_tangent(i):
    return [(fr(i['x2']) - fr(i['x1'])) / (fr(i['y2']) - fr(i['y1']))]


def rate_answer(i):
    val = fr(i['val'])
    word = 'increasing' if val > 0 else 'decreasing'
    return f"At {i['xname']} = {i['at']}, the {i['what']} is {word} at {abs(val)} {i['unit']} per {i['xunit']}"


@solver('m67_s63_rate_meaning')
def _rate_meaning(**i):
    return [_word(rate_answer(i))]


@solver('m67_s63_rate_table')
def _rate_table(t0, h, before, after, mid):
    return [(fr(after) - fr(before)) / (2 * fr(h))]


@typed_slip('k67.rate_not_divided', 'm67_s63_rate_table')
def _slip_rate_nd(i):
    return [fr(i['after']) - fr(i['before'])]


@typed_slip('k67.rate_one_side', 'm67_s63_rate_table')
def _slip_rate_one(i):
    return [(fr(i['after']) - fr(i['mid'])) / fr(i['h'])]


@solver('m67_s63_tangent_estimate')
def _tangent_estimate(a, fa, m, x):
    return [fr(fa) + fr(m) * (fr(x) - fr(a))]


@typed_slip('k67.tangent_estimate_change_only', 'm67_s63_tangent_estimate')
def _slip_te(i):
    return [fr(i['m']) * (fr(i['x']) - fr(i['a']))]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_derivative and 3p_derivative_applications
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_s63_gradient')
def _gradient(at, **i):
    return [fr(sympy.diff(_poly(i), X).subs(X, _q(at)))]


@typed_slip('k67.value_f_not_fprime', 'm67_s63_gradient')
def _slip_gradient(i):
    return [fr(_poly(i).subs(X, _q(i['at'])))]


@solver('m67_s63_power')
def _power(fn):
    return [function_pick(sympy.diff(read_value(fn), X), "f′(x)")]


@typed_slip('k67.derivative_constant_kept', 'm67_s63_power')
def _slip_power_const(i):
    f = read_value(i['fn'])
    c = f.subs(X, 0)
    return [function_pick(sympy.diff(f, X) + c, 'with the constant')] if c != 0 else []


@typed_slip('k67.power_rule_exponent', 'm67_s63_power')
def _slip_power_exp(i):
    f = sympy.expand(read_value(i['fn']))
    out = 0
    for term in sympy.Add.make_args(f):
        n = sympy.degree(term, X) if term.has(X) else 0
        out += n * term if n >= 2 else (sympy.diff(term, X) if n == 1 else 0)     # xⁿ (n ≥ 2) kept as xⁿ
    return [function_pick(out, 'the power not lowered')] if f.has(X) else []


@solver('m67_s63_polynomial')
def _polynomial(form, fn):
    return [function_pick(sympy.diff(sympy.expand(read_value(fn)), X), "f′(x)")]


@typed_slip('k67.product_not_derivative', 'm67_s63_polynomial')
def _slip_poly_prod(i):
    coeff, factors = sympy.factor_list(read_value(i['fn']), X)
    fs = [b for b, e in factors for _ in range(e)]
    if len(fs) != 2 or any(sympy.degree(b, X) != 1 for b in fs):
        return []
    return [function_pick(coeff * sympy.diff(fs[0], X) * sympy.diff(fs[1], X), "u′v′")]


@solver('m67_s63_read_fprime')
def _read_fprime(want, fprime):
    fp = read_value(fprime)
    return [set_pick(ineq_set(fp, '>=' if want == 'increases' else '<='), 'where f ' + want)]


@typed_slip('k67.sign_reversed', 'm67_s63_read_fprime')
def _slip_read_fprime(i):
    fp = read_value(i['fprime'])
    return [set_pick(ineq_set(fp, '<=' if i['want'] == 'increases' else '>='), 'the other sign')]


def _stationary(f):
    fp = sympy.diff(f, X)
    out = {}
    for z in sorted((z for z in sympy.solve(fp, X) if z.is_real), key=float):
        left, right = fp.subs(X, z - sympy.Rational(1, 100)), fp.subs(X, z + sympy.Rational(1, 100))
        out[z] = 'maximum' if left > 0 > right else 'minimum' if left < 0 < right else 'neither'
    return out


@solver('m67_s63_extremum')
def _extremum(ask, **i):
    f = _poly(i)
    pts = [z for z, kind in _stationary(f).items() if kind == ask]
    if len(pts) != 1:
        raise core.Cannot('not one point of that kind')
    return [tuple_pick((pts[0], f.subs(X, pts[0])), f'the local {ask}')]


@typed_slip('k67.extremum_other_point', 'm67_s63_extremum')
def _slip_extremum(i):
    f = _poly(i)
    other = 'minimum' if i['ask'] == 'maximum' else 'maximum'
    return [tuple_pick((z, f.subs(X, z)), 'the other point') for z, kind in _stationary(f).items() if kind == other]


@solver('m67_s63_interval')
def _interval(ask, lo, hi, **i):
    f = _poly(i)
    cands = [_q(lo), _q(hi)] + [z for z in _stationary(f) if _q(lo) <= z <= _q(hi)]
    vals = [f.subs(X, x) for x in cands]
    return [fr(max(vals) if ask == 'greatest' else min(vals))]


@typed_slip('k67.interval_ends_missed', 'm67_s63_interval')
def _slip_interval(i):
    f = _poly(i)
    kind = 'maximum' if i['ask'] == 'greatest' else 'minimum'
    return [fr(f.subs(X, z)) for z, k in _stationary(f).items() if k == kind]


@solver('m67_s63_steepest')
def _steepest(form, **i):
    if form == 'percent':
        f = _q(i['a']) * X ** 2 + _q(i['b']) * X
        return [fr(sympy.diff(f, X).subs(X, _q(i['at'])) * 100)]
    f = -X ** 3 + _q(i['p2']) * X ** 2 + _q(i['p1']) * X
    fp = sympy.diff(f, X)
    top = [z for z in sympy.solve(sympy.diff(fp, X), X) if sympy.diff(fp, X, 2).subs(X, z) < 0]
    if len(top) != 1:
        raise core.Cannot('no single steepest point')
    return [fr(top[0])]


@typed_slip('k67.percent_not_100', 'm67_s63_steepest')
def _slip_steep_pct(i):
    if i['form'] != 'percent':
        return []
    f = _q(i['a']) * X ** 2 + _q(i['b']) * X
    return [fr(sympy.diff(f, X).subs(X, _q(i['at'])))]


@typed_slip('k67.steepest_highest', 'm67_s63_steepest')
def _slip_steep_high(i):
    if i['form'] != 'steepest':
        return []
    f = -X ** 3 + _q(i['p2']) * X ** 2 + _q(i['p1']) * X
    return [fr(z) for z, k in _stationary(f).items() if k == 'maximum' and z.is_rational]


METHOD_WORDS = {'tangent': 'The tangent: y = f′(a)(x − a) + f(a)', 'sign': 'The sign of f′(x)',
                'extrema': 'Solve f′(x) = 0 and check the sign of f′ on each side',
                'ends': 'Compare f at the stationary points and at the ends of the interval'}


@solver('m67_s63_method')
def _method(qtype):
    return [_word(METHOD_WORDS[qtype])]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_periodic_models
# ---------------------------------------------------------------------------------------------------------------------

def _trig(fn):
    return {'sin': sympy.sin, 'cos': sympy.cos}[fn]


@solver('m67_s63_key_values')
def _key_values(fn, p, q):
    return [value_pick(_trig(fn)(sympy.pi * sympy.Rational(int(p), int(q))), f'{fn} of the angle')]


@typed_slip('k67.sin_cos_swapped', 'm67_s63_key_values')
def _slip_kv_swap(i):
    other = 'cos' if i['fn'] == 'sin' else 'sin'
    return [_trig(other)(sympy.pi * sympy.Rational(int(i['p']), int(i['q'])))]


@typed_slip('k67.trig_sign_quadrant', 'm67_s63_key_values')
def _slip_kv_sign(i):
    return [-_trig(i['fn'])(sympy.pi * sympy.Rational(int(i['p']), int(i['q'])))]


def _sine_model(i):
    return _q(i['a']) * _trig(i['fn'])(_q(i['b']) * X) + _q(i['d'])


@solver('m67_s63_amplitude')
def _amplitude(ask, fn, a, b, d):
    f = _sine_model({'fn': fn, 'a': a, 'b': b, 'd': d})
    xs = [sympy.pi * sympy.Rational(k, 24) for k in range(0, 49)]
    vals = [float(f.subs(X, x)) for x in xs]
    hi, lo = max(vals), min(vals)
    v = (hi - lo) / 2 if ask == 'amplitude' else (hi + lo) / 2
    return [F(round(v * 1000), 1000)]


@typed_slip('k67.amplitude_negative', 'm67_s63_amplitude')
def _slip_amp_neg(i):
    return [fr(i['a'])] if i['ask'] == 'amplitude' and fr(i['a']) < 0 else []


@typed_slip('k67.amplitude_midline_swapped', 'm67_s63_amplitude')
def _slip_amp_swap(i):
    return [fr(i['d'])] if i['ask'] == 'amplitude' else [abs(fr(i['a']))]


@solver('m67_s63_period')
def _period(fn, b, c):
    return [smallest_period(_trig(fn)(_q(b) * X + _q(c)))]


@typed_slip('k67.period_times', 'm67_s63_period')
def _slip_period(i):
    return [2 * abs(fr(i['b']))]


@solver('m67_s63_phase')
def _phase(form, b, c, e):
    # where the argument b·x − (shift) is 0: the shift of sin(b(x − c)) from sin(bx)
    if form == 'factored':
        inner = _q(b) * (X - _q(c))
    else:
        inner = _q(b) * X - _q(e)
    return [fr(sympy.solve(inner, X)[0])]


@typed_slip('k67.phase_sign', 'm67_s63_phase')
def _slip_phase_sign(i):
    return [-fr(i['c'])]


@typed_slip('k67.phase_not_factored', 'm67_s63_phase')
def _slip_phase_nf(i):
    return [fr(i['e'])] if i['form'] == 'expanded' else []


def _fit_parts(i):
    M, m, tmax, tmin = fr(i['M']), fr(i['m']), fr(i['tmax']), fr(i['tmin'])
    P = 2 * (tmin - tmax)
    return M, m, tmax, P


@solver('m67_s63_fit')
def _fit(**i):
    M, m, tmax, P = _fit_parts(i)
    if i['ask'] == 'a':
        return [(M - m) / 2]
    if i['ask'] == 'd':
        return [(M + m) / 2]
    if i['ask'] == 'b':
        return [value_pick(2 * sympy.pi / _q(P), 'b')]
    c = tmax - P / 4                      # sin is greatest a quarter period after the start of its rise
    while c < 0:
        c += P
    while c >= P:
        c -= P
    return [c]


@typed_slip('k67.amplitude_full_range', 'm67_s63_fit')
def _slip_fit_full(i):
    M, m, _, _ = _fit_parts(i)
    return [M - m] if i['ask'] == 'a' else []


@typed_slip('k67.midline_half_range', 'm67_s63_fit')
def _slip_fit_mid(i):
    M, m, _, _ = _fit_parts(i)
    return [(M - m) / 2] if i['ask'] == 'd' else []


@typed_slip('k67.phase_at_max', 'm67_s63_fit')
def _slip_fit_phase(i):
    return [fr(i['tmax'])] if i['ask'] == 'c' else []


@typed_slip('k67.period_half_read', 'm67_s63_fit')
def _slip_fit_half(i):
    _, _, _, P = _fit_parts(i)
    return [value_pick(4 * sympy.pi / _q(P), 'b')] if i['ask'] == 'b' else []


@typed_slip('k67.b_is_period', 'm67_s63_fit')
def _slip_fit_b_period(i):
    _, _, _, P = _fit_parts(i)
    return [P] if i['ask'] == 'b' else []


def _use_model(i):
    t = sympy.Symbol('t', real=True)
    return t, _q(i['a']) * sympy.sin(2 * sympy.pi / _q(i['P']) * (t - _q(i['c']))) + _q(i['d'])


@solver('m67_s63_use')
def _use(**i):
    t, y = _use_model(i)
    if i['ask'] == 'value':
        return [approx_sf(y.subs(t, _q(i['t'])), 3)]
    P = _q(i['P'])
    cands = []
    for z in sympy.solve(sympy.diff(y, t), t):          # the stationary times, moved into ]0, P]
        z = sympy.nsimplify(z)
        while z <= 0:
            z += P
        while z > P:
            z -= P
        if sympy.diff(y, t, 2).subs(t, z) < 0:
            cands.append(z)
    if not cands:
        raise core.Cannot('no maximum found')
    return [approx_sf(min(cands), 3)]


@typed_slip('k67.calc_degrees', 'm67_s63_use')
def _slip_use_deg(i):
    if i['ask'] != 'value':
        return []
    arg = 2 * math.pi / float(i['P']) * (float(i['t']) - float(i['c']))
    return [float(i['a']) * math.sin(math.radians(arg)) + float(i['d'])]


@typed_slip('k67.phase_at_max', 'm67_s63_use')
def _slip_use_phase(i):
    return [float(fr(i['c']))] if i['ask'] == 'max' and fr(i['c']) else []


@solver('m67_s63_above_level')
def _above_level(a, P, d, L):
    a, P, d, L = float(a), float(P), float(d), float(L)

    def g(t):
        return a * math.sin(2 * math.pi * t / P) + d - L
    n = 400
    edges = [0.0]
    for k in range(n):                                    # bracket each crossing, then halve to 1e-12
        lo, hi = P * k / n, P * (k + 1) / n
        if g(lo) * g(hi) < 0:
            for _ in range(80):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if g(lo) * g(mid) > 0 else (lo, mid)
            edges.append((lo + hi) / 2)
    edges.append(P)
    total = sum(b - a_ for a_, b in zip(edges, edges[1:]) if g((a_ + b) / 2) > 0)
    return [approx_sf(total, 3)]


@typed_slip('k67.above_level_half', 'm67_s63_above_level')
def _slip_above_half(i):
    return [float(i['P']) / 2]


def wave_answer(i):
    lo, hi, P = fr(i['lo']), fr(i['hi']), fr(i['P'])
    amp = (hi - lo) / 2
    show = (lambda v: str(v.numerator) if v.denominator == 1 else str(float(v)))
    return f'Amplitude {show(amp)}, period {show(P)}'


@solver('m67_s63_wave')
def _wave(lo, hi, P):
    return [_word(wave_answer({'lo': lo, 'hi': hi, 'P': P}))]
