"""Solvers for the S7 5P algebra kinds (complex numbers, roots, sequences, sums), from the recorded inputs only.

See ``solvers_eursc_maths67`` for the rules and the atoms. Every function here is written from the maths and imports
nothing from the generators.
"""
from __future__ import annotations

import math
from fractions import Fraction

import sympy

from . import core
from .registry import fr, solver
from .solvers_eursc_maths67 import (
    PI, alg_form, approx, exact, exp_form, infinite_pick, q_frac, read_value, tends, typed_slip, value_pick,
)

F = Fraction
I = sympy.I


def _r(x):
    """A SymPy number from a recorded value (an int or a key string such as 'sqrt(2)' or '35/2')."""
    if isinstance(x, (int, F)):
        return sympy.Rational(x)
    return read_value(str(x))


def _cis(r, t):
    """r(cos tπ + i sin tπ), exact."""
    return sympy.expand(r * sympy.cos(t * PI) + I * r * sympy.sin(t * PI))


def _rat(x):
    x = F(x)
    return sympy.Rational(x.numerator, x.denominator)


# ---------------------------------------------------------------------------------------------------------------------
# 5p_complex_numbers
# ---------------------------------------------------------------------------------------------------------------------

def _z(a, b):
    return fr(a) + fr(b) * I


@solver('m67_cplx_arith')
def _cplx_arith(a, b, c, d, op):
    z1, z2 = _z(a, b), _z(c, d)
    target = {'add': z1 + z2, 'sub': z1 - z2, 'mul': sympy.expand(z1 * z2)}[op]
    return [value_pick(target, f'z1 {op} z2', test_form=alg_form)]


@typed_slip('k67.cplx_sign', 'm67_cplx_arith')
def _slip_cplx_sign(i):
    return [_z(fr(i['a']) - fr(i['c']), fr(i['b']) + fr(i['d']))] if i['op'] == 'sub' else []


@typed_slip('k67.cplx_i2', 'm67_cplx_arith')
def _slip_cplx_i2(i):
    a, b, c, d = (fr(i[k]) for k in 'abcd')
    return [_z(a * c + b * d, a * d + b * c)] if i['op'] == 'mul' else []


@solver('m67_cplx_modulus')
def _cplx_modulus(a, b):
    return [exact(sympy.sqrt(fr(a) ** 2 + fr(b) ** 2), f'|{a}+{b}i|')]


@typed_slip('k67.mod_sum', 'm67_cplx_modulus')
def _slip_mod_sum(i):
    return [sympy.Integer(abs(int(i['a'])) + abs(int(i['b'])))]


@typed_slip('k67.mod_no_root', 'm67_cplx_modulus')
def _slip_mod_no_root(i):
    return [sympy.Integer(int(i['a']) ** 2 + int(i['b']) ** 2)]


@solver('m67_cplx_trig_alg')
def _cplx_trig_alg(r, theta):
    return [value_pick(_cis(_r(r), _rat(q_frac(theta))), f'{r} cis {theta}π', test_form=alg_form)]


@typed_slip('k67.cplx_cos_sin_swap', 'm67_cplx_trig_alg')
def _slip_swap(i):
    r, t = _r(i['r']), _rat(q_frac(i['theta']))
    return [sympy.expand(r * sympy.sin(t * PI) + I * r * sympy.cos(t * PI))]


@typed_slip('k67.cplx_forgot_r', 'm67_cplx_trig_alg')
def _slip_forgot_r(i):
    return [_cis(1, _rat(q_frac(i['theta'])))]


@solver('m67_cplx_alg_exp')
def _cplx_alg_exp(a, b):
    z = _r(a) + _r(b) * I
    return [value_pick(z, f'{a}+{b}i in exponential form', test_form=exp_form)]


@typed_slip('k67.arg_quadrant', 'm67_cplx_alg_exp')
def _slip_quadrant(i):
    a, b = _r(i['a']), _r(i['b'])
    if not a < 0:
        return []
    return [sympy.Abs(a + b * I) * sympy.exp(I * sympy.atan(b / a))]


@solver('m67_cplx_prodquot')
def _cplx_prodquot(r1, t1, r2, t2, op):
    r1, r2, t1, t2 = _rat(r1), _rat(r2), _rat(q_frac(t1)), _rat(q_frac(t2))
    z = r1 * r2 * sympy.exp(I * (t1 + t2) * PI) if op == 'mul' else r1 / r2 * sympy.exp(I * (t1 - t2) * PI)
    return [value_pick(z, f'z1 {op} z2', test_form=exp_form)]


@typed_slip('k67.exp_mod_add', 'm67_cplx_prodquot')
def _slip_mod_add(i):
    t = _rat(q_frac(i['t1'])) + _rat(q_frac(i['t2']))
    return [(_rat(i['r1']) + _rat(i['r2'])) * sympy.exp(I * t * PI)] if i['op'] == 'mul' else []


@typed_slip('k67.exp_quot_add', 'm67_cplx_prodquot')
def _slip_quot_add(i):
    t = _rat(q_frac(i['t1'])) + _rat(q_frac(i['t2']))
    return [_rat(i['r1']) / _rat(i['r2']) * sympy.exp(I * t * PI)] if i['op'] == 'div' else []


@solver('m67_cplx_power')
def _cplx_power(a, b, n):
    w = _r(a) + _r(b) * I
    return [value_pick(sympy.expand(w ** int(n)), f'({a}+{b}i)^{n}', test_form=alg_form)]


@typed_slip('k67.power_arg_not_multiplied', 'm67_cplx_power')
def _slip_power_arg(i):
    w = _r(i['a']) + _r(i['b']) * I
    return [sympy.Abs(w) ** int(i['n']) * sympy.exp(I * sympy.arg(w))]


@typed_slip('k67.power_mod_not_powered', 'm67_cplx_power')
def _slip_power_mod(i):
    w = _r(i['a']) + _r(i['b']) * I
    return [sympy.Abs(w) * sympy.exp(I * int(i['n']) * sympy.arg(w))]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_complex_roots
# ---------------------------------------------------------------------------------------------------------------------

def _sqrt_pos(p, q):
    """The square root of p + qi with a positive real part, from x^2 - y^2 = p, 2xy = q and x^2 + y^2 = |p + qi|."""
    m = sympy.sqrt(sympy.Integer(p) ** 2 + sympy.Integer(q) ** 2)
    x = sympy.sqrt((m + p) / 2)
    y = sympy.sign(q) * sympy.sqrt((m - p) / 2)
    return sympy.nsimplify(x), sympy.nsimplify(y)


@solver('m67_sqroot_alg')
def _sqroot_alg(p, q):
    x, y = _sqrt_pos(int(p), int(q))
    return [value_pick(x + y * I, f'sqrt({p}+{q}i)', test_form=alg_form)]


@typed_slip('k67.sqroot_conj', 'm67_sqroot_alg')
def _slip_sqroot_conj(i):
    x, y = _sqrt_pos(int(i['p']), int(i['q']))
    return [x - y * I]


@typed_slip('k67.sqroot_other', 'm67_sqroot_alg')
def _slip_sqroot_other(i):
    x, y = _sqrt_pos(int(i['p']), int(i['q']))
    return [-x - y * I]


@solver('m67_unity_root')
def _unity_root(n, k):
    return [value_pick(_cis(1, sympy.Rational(2 * int(k), int(n))), f'e^(2·{k}πi/{n})', test_form=alg_form)]


@typed_slip('k67.unity_forgot_2', 'm67_unity_root')
def _slip_unity(i):
    return [_cis(1, sympy.Rational(int(i['k']), int(i['n'])))]


def _abs_a(a):
    return sympy.Abs(sympy.expand(read_value(str(a))))


@solver('m67_root_modulus')
def _root_modulus(n, a):
    return [exact(sympy.root(_abs_a(a), int(n)), f'|{a}|^(1/{n})')]


@typed_slip('k67.root_mod_divide', 'm67_root_modulus')
def _slip_root_divide(i):
    return [_abs_a(i['a']) / int(i['n'])]


@typed_slip('k67.root_mod_unchanged', 'm67_root_modulus')
def _slip_root_unchanged(i):
    return [_abs_a(i['a'])]


def _polygon(n, R):
    rho = sympy.root(sympy.Integer(R), int(n))
    side = 2 * rho * sympy.sin(PI / int(n))
    area = sympy.Rational(int(n), 2) * rho ** 2 * sympy.sin(2 * PI / int(n))
    return rho, side, area


@solver('m67_root_polygon')
def _root_polygon(n, R, ask):
    rho, side, area = _polygon(n, R)
    return [exact({'radius': rho, 'side': side, 'area': area}[ask], f'{ask} of the {n}-gon')]


@typed_slip('k67.polygon_side_radius', 'm67_root_polygon')
def _slip_polygon_side(i):
    return [_polygon(i['n'], i['R'])[0]] if i['ask'] == 'side' else []


@typed_slip('k67.polygon_area_half', 'm67_root_polygon')
def _slip_polygon_area(i):
    return [2 * _polygon(i['n'], i['R'])[2]] if i['ask'] == 'area' else []


# ---------------------------------------------------------------------------------------------------------------------
# 5p_arithmetic_geometric_sequences
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_arith_term')
def _arith_term(start, u, d, n):
    return [F(u) + (int(n) - int(start)) * F(d)]


@typed_slip('k67.arith_steps', 'm67_arith_term')
def _slip_arith_term(i):
    steps = int(i['n']) if int(i['start']) == 1 else int(i['n']) - 1
    return [sympy.Rational(F(i['u']) + steps * F(i['d']))]


@solver('m67_arith_two')
def _arith_two(p, up, q, uq, n):
    d = (q_frac(uq) - F(up)) / (int(q) - int(p))
    return [F(up) + (int(n) - int(p)) * d]


@typed_slip('k67.arith_steps', 'm67_arith_two')
def _slip_arith_two(i):
    d = (q_frac(i['uq']) - F(i['up'])) / (int(i['q']) - int(i['p']) + 1)
    return [_rat(F(i['up']) + (int(i['n']) - int(i['p'])) * d)]


@solver('m67_geom_term')
def _geom_term(start, u, q, n):
    return [F(u) * q_frac(q) ** (int(n) - int(start))]


@typed_slip('k67.geom_steps', 'm67_geom_term')
def _slip_geom_steps(i):
    power = int(i['n']) if int(i['start']) == 1 else int(i['n']) - 1
    return [_rat(F(i['u']) * q_frac(i['q']) ** power)]


@typed_slip('k67.geom_as_arith', 'm67_geom_term')
def _slip_geom_arith(i):
    return [_rat(F(i['u']) + (int(i['n']) - int(i['start'])) * q_frac(i['q']))]


def _ratio(up, uq, steps):
    """The positive q with q^steps = uq/up, as a Fraction."""
    target = q_frac(uq) / q_frac(up)
    top, bottom = round(target.numerator ** (1 / steps)), round(target.denominator ** (1 / steps))
    if top ** steps != target.numerator or bottom ** steps != target.denominator:
        raise core.Cannot(f'{target} is not a perfect power {steps}')
    return F(top, bottom)


@solver('m67_geom_two')
def _geom_two(p, up, q, uq, n):
    r = _ratio(up, uq, int(q) - int(p))
    return [q_frac(up) * r ** (int(n) - int(p))]


@typed_slip('k67.geom_as_arith', 'm67_geom_two')
def _slip_geom_two(i):
    r = _ratio(i['up'], i['uq'], int(i['q']) - int(i['p']))
    return [_rat(q_frac(i['up']) + (int(i['n']) - int(i['p'])) * r)]


@solver('m67_compared_growth')
def _compared_growth(form, p, r, q):
    q = q_frac(q)
    if form == 'lin_over_geo':
        limit = '0' if q > 1 else 'oo'
    elif form == 'geo_over_lin':
        limit = 'oo' if q > 1 else '0'
    elif form == 'lin_times_small_geo':
        limit = '0' if 0 < q < 1 else 'oo'
    else:
        raise core.Cannot(f'unknown form {form!r}')
    return [core.Pick(lambda t, v=limit: tends(t, v), f'tends to {limit}')]


@solver('m67_seq_limit')
def _seq_limit(form, a, b=None, q=None, d=None):
    if form == 'arith':
        return [infinite_pick(1 if int(d) > 0 else -1)]
    qv = q_frac(q)
    if -1 < qv < 1:
        return [F(a)]
    if qv > 1:
        return [infinite_pick(1 if int(b) > 0 else -1)]
    raise core.Cannot(f'q = {q}: no limit')


@typed_slip('k67.limit_qn_to_0', 'm67_seq_limit')
def _slip_limit_to_0(i):
    return [sympy.Integer(int(i['a']))] if i['form'] == 'big' else []


@typed_slip('k67.limit_qn_to_1', 'm67_seq_limit')
def _slip_limit_to_1(i):
    return [sympy.Integer(int(i['a']) + int(i['b']))] if i['form'] in ('small', 'neg') else []


def _interest(c0, t, n):
    c0, t, n = F(c0), q_frac(t), int(n)
    return c0 * (1 + n * t / 100), c0 * (1 + t / 100) ** n


@solver('m67_interest')
def _interest_solver(c0, t, n, kind):
    simple, compound = _interest(c0, t, n)
    return [approx(_rat({'simple': simple, 'compound': compound, 'difference': compound - simple}[kind]), 2)]


@typed_slip('k67.compound_for_simple', 'm67_interest')
def _slip_compound_for_simple(i):
    return [_rat(_interest(i['c0'], i['t'], i['n'])[1])] if i['kind'] == 'simple' else []


@typed_slip('k67.simple_for_compound', 'm67_interest')
def _slip_simple_for_compound(i):
    return [_rat(_interest(i['c0'], i['t'], i['n'])[0])] if i['kind'] == 'compound' else []


@solver('m67_decay')
def _decay(a0, t, n):
    return [approx(_rat(F(a0) * (1 - q_frac(t) / 100) ** int(n)), 2)]


@typed_slip('k67.decay_linear', 'm67_decay')
def _slip_decay_linear(i):
    return [_rat(F(i['a0']) * (1 - int(i['n']) * q_frac(i['t']) / 100))]


@typed_slip('k67.decay_rate_as_factor', 'm67_decay')
def _slip_decay_rate(i):
    return [_rat(F(i['a0']) * (q_frac(i['t']) / 100) ** int(i['n']))]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_sums_of_terms
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_count_sigma')
def _count_sigma(p, m):
    return [F(int(m) - int(p) + 1)]


@typed_slip('k67.count_off_by_one', 'm67_count_sigma')
def _slip_count_sigma(i):
    return [sympy.Integer(int(i['m']) - int(i['p']))]


@solver('m67_count_list')
def _count_list(a, d, last):
    return [F(int(last) - int(a), int(d)) + 1]


@typed_slip('k67.count_off_by_one', 'm67_count_list')
def _slip_count_list(i):
    return [_rat(F(int(i['last']) - int(i['a']), int(i['d'])))]


def _arith_sum(a, d, n):
    a, d = F(a), F(d)
    return n * (2 * a + (n - 1) * d) / 2


def _arith_params(family, i):
    if family == 'm67_arith_sum_n':
        return F(i['a']), F(i['d']), int(i['n'])
    if family == 'm67_arith_sum_list':
        return F(i['a']), F(i['d']), int((F(i['last']) - F(i['a'])) / F(i['d'])) + 1
    alpha, beta, p, m = int(i['alpha']), int(i['beta']), int(i['p']), int(i['m'])
    return F(alpha * p + beta), F(alpha), m - p + 1


for _fam in ('m67_arith_sum_n', 'm67_arith_sum_list', 'm67_arith_sum_sigma'):
    def _make(fam):
        @solver(fam)
        def _solve(**i):
            a, d, n = _arith_params(fam, i)
            return [_arith_sum(a, d, n)]

        @typed_slip('k67.sum_arith_no_half', fam)
        def _no_half(i):
            a, d, n = _arith_params(fam, i)
            return [_rat(n * (2 * a + (n - 1) * d))]

        @typed_slip('k67.count_off_by_one', fam)
        def _off(i):
            a, d, n = _arith_params(fam, i)
            return [_rat(_arith_sum(a, d, n - 1))]
    _make(_fam)


def _geom_params(family, i):
    if family == 'm67_geom_sum_n':
        return F(i['a']), q_frac(i['q']), int(i['n'])
    if family == 'm67_geom_sum_list':
        return F(i['a']), q_frac(i['q']), int(i['m']) + 1
    return F(i['a']), q_frac(i['q']), int(i['m']) - int(i['p']) + 1


def _geom_sum(a, q, n):
    return a * (1 - q ** n) / (1 - q)


for _fam in ('m67_geom_sum_n', 'm67_geom_sum_list', 'm67_geom_sum_sigma'):
    def _make_g(fam):
        @solver(fam)
        def _solve(**i):
            return [_geom_sum(*_geom_params(fam, i))]

        @typed_slip('k67.count_off_by_one', fam)
        def _off(i):
            a, q, n = _geom_params(fam, i)
            return [_rat(_geom_sum(a, q, n - 1))]
    _make_g(_fam)


@solver('m67_recurring')
def _recurring(digit):
    return [F(int(digit), 9)]


@typed_slip('k67.sum_limit_sign', 'm67_recurring')
def _slip_recurring(i):
    return [_rat(F(int(i['digit']), 10) / (1 + F(1, 10)))]


def _q_from_terms(a, t2, t3):
    q = q_frac(t2) / q_frac(a)
    if q_frac(t3) != q_frac(t2) * q:
        raise core.Cannot('the three terms are not geometric')
    return q


@solver('m67_geom_sum_limit')
def _geom_sum_limit(a, t2, t3):
    q = _q_from_terms(a, t2, t3)
    if not -1 < q < 1:
        raise core.Cannot(f'q = {q}: the sums have no limit')
    return [q_frac(a) / (1 - q)]


@typed_slip('k67.sum_limit_sign', 'm67_geom_sum_limit')
def _slip_sum_limit(i):
    return [_rat(q_frac(i['a']) / (1 + _q_from_terms(i['a'], i['t2'], i['t3'])))]


@solver('m67_total_amount')
def _total_amount(s0, step, n):
    n = int(n)
    return [approx(_rat(n * F(s0) + F(int(step) * n * (n - 1), 2)), 2)]


@typed_slip('k67.count_off_by_one', 'm67_total_amount')
def _slip_total_amount(i):
    n = int(i['n'])
    return [_rat(n * F(i['s0']) + F(int(i['step']) * n * (n + 1), 2))]


@solver('m67_total_percent')
def _total_percent(s0, t, n):
    q = 1 + q_frac(t) / 100
    return [approx(_rat(F(s0) * (q ** int(n) - 1) / (q - 1)), 2)]


@typed_slip('k67.total_last_only', 'm67_total_percent')
def _slip_total_last(i):
    q = 1 + q_frac(i['t']) / 100
    return [_rat(int(i['n']) * F(i['s0']) * q ** (int(i['n']) - 1))]


def _savings(p, t, n):
    q = 1 + q_frac(t) / 100
    return F(p) * q * (q ** int(n) - 1) / (q - 1), F(p) * (q ** int(n) - 1) / (q - 1)


@solver('m67_savings')
def _savings_solver(p, t, n):
    return [approx(_rat(_savings(p, t, n)[0]), 2)]


@typed_slip('k67.savings_end_of_year', 'm67_savings')
def _slip_savings_end(i):
    return [_rat(_savings(i['p'], i['t'], i['n'])[1])]


@typed_slip('k67.savings_no_interest', 'm67_savings')
def _slip_savings_none(i):
    return [sympy.Integer(int(i['n']) * int(i['p']))]
