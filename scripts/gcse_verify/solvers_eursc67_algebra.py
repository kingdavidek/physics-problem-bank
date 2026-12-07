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
def _cplx_modulus(a, b, form=None, n=None, c=None, d=None):
    if form == 'power':
        return [exact(sympy.Abs(sympy.expand(_z(a, b) ** int(n))), '|z^n|')]
    if form == 'quotient':
        return [exact(sympy.Abs(sympy.simplify(_z(a, b) / _z(c, d))), '|z1/z2|')]
    return [exact(sympy.sqrt(fr(a) ** 2 + fr(b) ** 2), f'|{a}+{b}i|')]


@typed_slip('k67.mod_sum', 'm67_cplx_modulus')
def _slip_mod_sum(i):
    return [] if i.get('form') else [sympy.Integer(abs(int(i['a'])) + abs(int(i['b'])))]


@typed_slip('k67.mod_no_root', 'm67_cplx_modulus')
def _slip_mod_no_root(i):
    return [] if i.get('form') else [sympy.Integer(int(i['a']) ** 2 + int(i['b']) ** 2)]


@typed_slip('k67.mod_power_times', 'm67_cplx_modulus')
def _slip_mod_power(i):
    return [int(i['n']) * sympy.Abs(_z(i['a'], i['b']))] if i.get('form') == 'power' else []


@typed_slip('k67.mod_quotient_times', 'm67_cplx_modulus')
def _slip_mod_quotient(i):
    return [sympy.Abs(_z(i['a'], i['b'])) * sympy.Abs(_z(i['c'], i['d']))] if i.get('form') == 'quotient' else []


@solver('m67_cplx_trig_alg')
def _cplx_trig_alg(**i):
    if i.get('form') == 'product':
        r = _rat(i['r1']) * _rat(i['r2'])
        t = _rat(q_frac(i['t1'])) + _rat(q_frac(i['t2']))
        return [value_pick(_cis(r, t), 'z1 z2', test_form=alg_form)]
    return [value_pick(_cis(_r(i['r']), _rat(q_frac(i['theta']))), f"{i['r']} cis {i['theta']}π", test_form=alg_form)]


@typed_slip('k67.exp_mod_add', 'm67_cplx_trig_alg')
def _slip_trig_mod_add(i):
    if i.get('form') != 'product':
        return []
    return [_cis(_rat(i['r1']) + _rat(i['r2']), _rat(q_frac(i['t1'])) + _rat(q_frac(i['t2'])))]


@typed_slip('k67.cplx_cos_sin_swap', 'm67_cplx_trig_alg')
def _slip_swap(i):
    r, t = _r(i['r']), _rat(q_frac(i['theta']))
    return [sympy.expand(r * sympy.sin(t * PI) + I * r * sympy.cos(t * PI))]


@typed_slip('k67.cplx_forgot_r', 'm67_cplx_trig_alg')
def _slip_forgot_r(i):
    return [_cis(1, _rat(q_frac(i['theta'])))]


@solver('m67_cplx_alg_exp')
def _cplx_alg_exp(a=None, b=None, form=None, r=None, theta=None):
    if form == 'neg_trig':
        z = -_cis(_r(r), _rat(q_frac(theta)))
        return [value_pick(z, '-r cis θ in exponential form', test_form=exp_form)]
    z = _r(a) + _r(b) * I
    return [value_pick(z, f'{a}+{b}i in exponential form', test_form=exp_form)]


@typed_slip('k67.exp_negative_modulus', 'm67_cplx_alg_exp')
def _slip_neg_modulus(i):
    # the minus sign dropped: r e^{iθ}
    return [_r(i['r']) * sympy.exp(I * _rat(q_frac(i['theta'])) * PI)] if i.get('form') == 'neg_trig' else []


@typed_slip('k67.arg_quadrant', 'm67_cplx_alg_exp')
def _slip_quadrant(i):
    if i.get('form') == 'neg_trig':
        return []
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


def _power_base(i):
    w = _r(i['a']) + _r(i['b']) * I
    if i.get('form') == 'quot':
        w = sympy.simplify(w / (_r(i['c']) + _r(i['d']) * I))
    return w


@solver('m67_cplx_power')
def _cplx_power(**i):
    w = _power_base(i)
    return [value_pick(sympy.expand(sympy.simplify(w ** int(i['n']))), 'the power', test_form=alg_form)]


@typed_slip('k67.power_arg_not_multiplied', 'm67_cplx_power')
def _slip_power_arg(i):
    w = _power_base(i)
    return [sympy.simplify(sympy.Abs(w) ** int(i['n'])) * sympy.exp(I * sympy.arg(w))]


@typed_slip('k67.power_mod_not_powered', 'm67_cplx_power')
def _slip_power_mod(i):
    w = _power_base(i)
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


def _quad_roots(i):
    # z² + p z + q = 0 with complex p and q: both roots, the larger real part first
    p = int(i['pa']) + int(i['pb']) * I
    q = int(i['qa']) + int(i['qb']) * I
    Z = sympy.Symbol('z')
    roots = [sympy.expand(r) for r in sympy.solve(Z ** 2 + p * Z + q, Z)]
    if len(roots) != 2 or sympy.re(roots[0]) == sympy.re(roots[1]):
        raise core.Cannot('no single root with the larger real part')
    return sorted(roots, key=lambda r: -float(sympy.re(r)))


@solver('m67_sqroot_alg')
def _sqroot_alg(**i):
    if i.get('form') == 'quadratic':
        return [value_pick(_quad_roots(i)[0], 'the root with the larger real part', test_form=alg_form)]
    p, q = i['p'], i['q']
    x, y = _sqrt_pos(int(p), int(q))
    return [value_pick(x + y * I, f'sqrt({p}+{q}i)', test_form=alg_form)]


@typed_slip('k67.quadratic_other_root', 'm67_sqroot_alg')
def _slip_quad_other(i):
    return [_quad_roots(i)[1]] if i.get('form') == 'quadratic' else []


@typed_slip('k67.sqroot_conj', 'm67_sqroot_alg')
def _slip_sqroot_conj(i):
    if i.get('form') == 'quadratic':
        return []
    x, y = _sqrt_pos(int(i['p']), int(i['q']))
    return [x - y * I]


@typed_slip('k67.sqroot_other', 'm67_sqroot_alg')
def _slip_sqroot_other(i):
    if i.get('form') == 'quadratic':
        return []
    x, y = _sqrt_pos(int(i['p']), int(i['q']))
    return [-x - y * I]


@solver('m67_unity_root')
def _unity_root(n, k, form=None, j=None):
    if form == 'product':
        return [value_pick(_cis(1, sympy.Rational(2 * (int(j) + int(k)), int(n))), 'z_j z_k', test_form=alg_form)]
    return [value_pick(_cis(1, sympy.Rational(2 * int(k), int(n))), f'e^(2·{k}πi/{n})', test_form=alg_form)]


@typed_slip('k67.unity_forgot_2', 'm67_unity_root')
def _slip_unity(i):
    return [] if i.get('form') == 'product' else [_cis(1, sympy.Rational(int(i['k']), int(i['n'])))]


@typed_slip('k67.unity_args_multiplied', 'm67_unity_root')
def _slip_unity_mult(i):
    if i.get('form') != 'product':
        return []
    return [_cis(1, sympy.Rational(2 * int(i['j']) * int(i['k']), int(i['n'])))]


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


def _arith_system(i):
    # u_a + u_b = s and u_c = t, with u_n = u_1 + (n − 1)d
    u1, d = sympy.symbols('u1 d')
    term = lambda k: u1 + (int(k) - 1) * d                       # noqa: E731
    sol = sympy.solve([term(i['a']) + term(i['b']) - int(i['s']), term(i['c']) - int(i['t'])], [u1, d], dict=True)
    if len(sol) != 1:
        raise core.Cannot('no single sequence')
    return sol[0][u1], sol[0][d]


@solver('m67_arith_two')
def _arith_two(n, p=None, up=None, q=None, uq=None, **i):
    if i.get('form') == 'system':
        u1, d = _arith_system(i)
        return [F(str(u1 + (int(n) - 1) * d))]
    d = (q_frac(uq) - F(up)) / (int(q) - int(p))
    return [F(up) + (int(n) - int(p)) * d]


@typed_slip('k67.arith_steps', 'm67_arith_two')
def _slip_arith_two(i):
    if i.get('form') == 'system':
        u1, d = _arith_system(i)
        return [F(str(u1 + int(i['n']) * d))]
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
    sign = 1
    if target < 0:
        if steps % 2 == 0:
            raise core.Cannot('no real ratio')
        sign, target = -1, -target                # an odd number of steps keeps the sign: one real root
    top, bottom = round(target.numerator ** (1 / steps)), round(target.denominator ** (1 / steps))
    if top ** steps != target.numerator or bottom ** steps != target.denominator:
        raise core.Cannot(f'{target} is not a perfect power {steps}')
    return sign * F(top, bottom)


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
    elif form == 'quad_over_geo':
        limit = '0' if q > 1 else 'oo'
    else:
        raise core.Cannot(f'unknown form {form!r}')
    return [core.Pick(lambda t, v=limit: tends(t, v), f'tends to {limit}')]


@solver('m67_seq_limit')
def _seq_limit(form, a, b=None, q=None, d=None, c=None, e=None):
    if form == 'arith':
        return [infinite_pick(1 if int(d) > 0 else -1)]
    if form == 'ratio':
        n = sympy.Symbol('n', positive=True)
        qv = _rat(q_frac(q))
        lim = sympy.limit((int(a) * qv ** n + int(b)) / (int(c) * qv ** n + int(e)), n, sympy.oo)
        return [F(str(lim))]
    qv = q_frac(q)
    if -1 < qv < 1:
        return [F(a)]
    if qv > 1:
        return [infinite_pick(1 if int(b) > 0 else -1)]
    raise core.Cannot(f'q = {q}: no limit')


@typed_slip('k67.limit_ratio_constants', 'm67_seq_limit')
def _slip_limit_constants(i):
    return [F(int(i['b']), int(i['e']))] if i['form'] == 'ratio' else []


@typed_slip('k67.limit_ratio_infinite', 'm67_seq_limit')
def _slip_limit_infinite(i):
    return [infinite_pick(1)] if i['form'] == 'ratio' else []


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


def _decay_rate(i):
    # the percentage fall from a₀qⁿ = aₙ
    q = (float(q_frac(i['an'])) / float(F(i['a0']))) ** (1 / int(i['n']))
    return 100 * (1 - q)


@solver('m67_decay')
def _decay(a0, n, t=None, form=None, an=None):
    if form == 'rate':
        return [approx(sympy.Float(_decay_rate({'a0': a0, 'an': an, 'n': n}), 30), 1)]
    return [approx(_rat(F(a0) * (1 - q_frac(t) / 100) ** int(n)), 2)]


@typed_slip('k67.decay_factor_as_rate', 'm67_decay')
def _slip_decay_factor(i):
    return [sympy.Float(100 - _decay_rate(i), 30)] if i.get('form') == 'rate' else []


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


def _amount_total(s0, step, a, n):
    # salaries s0 + (k − 1)·step for the years a to n
    return sum(F(s0) + (k - 1) * int(step) for k in range(int(a), int(n) + 1))


def _percent_total(s0, t, a, n):
    q = 1 + q_frac(t) / 100
    return sum(F(s0) * q ** (k - 1) for k in range(int(a), int(n) + 1))


@solver('m67_total_amount')
def _total_amount(s0, step, n, a=1, form=None):
    return [approx(_rat(_amount_total(s0, step, a, n)), 2)]


@typed_slip('k67.rise_first_year', 'm67_total_amount')
def _slip_total_amount(i):
    n = int(i['n'])
    return [_rat(n * F(i['s0']) + F(int(i['step']) * n * (n + 1), 2))]


@typed_slip('k67.window_from_start', 'm67_total_amount')
def _slip_window_amount(i):
    return [_rat(_amount_total(i['s0'], i['step'], 1, i['n']))] if i.get('form') == 'window' else []


@typed_slip('k67.window_from_start', 'm67_total_percent')
def _slip_window_percent(i):
    return [_rat(_percent_total(i['s0'], i['t'], 1, i['n']))] if i.get('form') == 'window' else []


@solver('m67_total_percent')
def _total_percent(s0, t, n, a=1, form=None):
    return [approx(_rat(_percent_total(s0, t, a, n)), 2)]


@typed_slip('k67.total_last_only', 'm67_total_percent')
def _slip_total_last(i):
    q = 1 + q_frac(i['t']) / 100
    return [_rat(int(i['n']) * F(i['s0']) * q ** (int(i['n']) - 1))]


def _savings(p, t, n):
    q = 1 + q_frac(t) / 100
    return F(p) * q * (q ** int(n) - 1) / (q - 1), F(p) * (q ** int(n) - 1) / (q - 1)


@solver('m67_savings')
def _savings_solver(t, n, p=None, form=None, target=None):
    if form == 'deposit':
        return [approx(_rat(F(target) / _savings(1, t, n)[0]), 2)]
    return [approx(_rat(_savings(p, t, n)[0]), 2)]


@typed_slip('k67.savings_end_of_year', 'm67_savings')
def _slip_savings_end(i):
    if i.get('form') == 'deposit':
        return [_rat(F(i['target']) / _savings(1, i['t'], i['n'])[1])]
    return [_rat(_savings(i['p'], i['t'], i['n'])[1])]


@typed_slip('k67.savings_no_interest', 'm67_savings')
def _slip_savings_none(i):
    if i.get('form') == 'deposit':
        return [_rat(F(int(i['target']), int(i['n'])))]
    return [sympy.Integer(int(i['n']) * int(i['p']))]


# =====================================================================================================================
# Second wave (Phase 2b)
# =====================================================================================================================

import re  # noqa: E402

from .latex import plain as _plain  # noqa: E402


def point_map(pts):
    """{'P': (x, y), ...} from 'P:2,3;Q:...'."""
    out = {}
    for part in str(pts).split(';'):
        name, xy = part.split(':')
        x, y = xy.split(',')
        out[name.strip().upper()] = (int(x), int(y))
    return out


def point_of(i, what):
    """The point of z (and w) the question names, by complex arithmetic."""
    z = _z(i['a'], i['b'])
    w = _z(i['c'], i['d']) if i.get('c') is not None else None
    v = {'conj': sympy.conjugate(z), 'neg': -z, 'iz': sympy.expand(I * z), 'negconj': -sympy.conjugate(z),
         'sum': (z + w) if w is not None else None, 'zminusw': (z - w) if w is not None else None,
         'wminusz': (w - z) if w is not None else None, 'negsum': -(z + w) if w is not None else None}[what]
    if v is None:
        raise core.Cannot('no w')
    v = sympy.expand(v)
    return int(sympy.re(v)), int(sympy.im(v))


def label_pick(i, target, what):
    pts = point_map(i['pts'])

    def test(text):
        return pts.get(str(_plain(str(text))).strip().upper()) == target
    return core.Pick(test, what)


@solver('m67_cplx_point')
def _cplx_point(ask, a, b, pts, c=None, d=None):
    i = {'ask': ask, 'a': a, 'b': b, 'pts': pts, 'c': c, 'd': d}
    return [label_pick(i, point_of(i, ask), f'the point of {ask}')]


def _arg_pi(z):
    return F(str(sympy.nsimplify(sympy.arg(z) / PI)))


def _arg_parts(i):
    z1 = _r(i['a']) + _r(i['b']) * I
    z2 = _r(i['c']) + _r(i['d']) * I
    return _arg_pi(z1), _arg_pi(z2)


@solver('m67_cplx_argument')
def _cplx_argument(a, b, form=None, c=None, d=None):
    if form == 'quotient':
        return [_arg_pi(sympy.simplify((_r(a) + _r(b) * I) / (_r(c) + _r(d) * I)))]
    return [_arg_pi(_r(a) + _r(b) * I)]


@typed_slip('k67.arg_quadrant', 'm67_cplx_argument')
def _slip_arg_quadrant(i):
    if i.get('form') == 'quotient':
        return []
    a, b = _r(i['a']), _r(i['b'])
    return [sympy.atan(b / a) / PI] if a != 0 else []


@typed_slip('k67.arg_range', 'm67_cplx_argument')
def _slip_arg_range(i):
    if i.get('form') == 'quotient':
        return []
    return [_rat(_arg_pi(_r(i['a']) + _r(i['b']) * I) + 2)]


@typed_slip('k67.exp_quot_add', 'm67_cplx_argument')
def _slip_arg_quot_add(i):
    if i.get('form') != 'quotient':
        return []
    t1, t2 = _arg_parts(i)
    t = t1 + t2
    while t <= -1:
        t += 2
    while t > 1:
        t -= 2
    return [_rat(t)]


@typed_slip('k67.arg_not_reduced', 'm67_cplx_argument')
def _slip_arg_unreduced(i):
    if i.get('form') != 'quotient':
        return []
    t1, t2 = _arg_parts(i)
    return [_rat(t1 - t2)]


@solver('m67_cplx_quotient')
def _cplx_quotient(a, b, c, d):
    return [value_pick((fr(a) + fr(b) * I) / (fr(c) + fr(d) * I), 'the quotient', test_form=alg_form)]


@typed_slip('k67.conj_denominator_minus', 'm67_cplx_quotient')
def _slip_conj_minus(i):
    a, b, c, d = (fr(i[k]) for k in 'abcd')
    return [sympy.expand((a + b * I) * (c - d * I)) / (c * c - d * d)]


@typed_slip('k67.quotient_parts', 'm67_cplx_quotient')
def _slip_quotient_parts(i):
    a, b, c, d = (fr(i[k]) for k in 'abcd')
    return [_rat(a / c) + _rat(b / d) * I]


def _arg_rule(i, slip=None):
    z1 = _cis(1, _rat(q_frac(i['t1'])))
    z2 = _cis(1, _rat(q_frac(i['t2']))) if i.get('t2') is not None else None
    op = i['op']
    if slip == 'unreduced':
        raw = {'mul': q_frac(i['t1']) + q_frac(i.get('t2') or 0), 'pow': int(i.get('n') or 1) * q_frac(i['t1'])}[op]
        return _rat(raw)
    if slip == 'added':
        v = z1 * z2
    elif slip == 'z1':
        v = z1
    else:
        v = {'mul': lambda: z1 * z2, 'div': lambda: z1 / z2, 'inv': lambda: 1 / z1, 'conj': lambda: sympy.conjugate(z1),
             'pow': lambda: z1 ** int(i['n'])}[op]()
    return _rat(_arg_pi(sympy.nsimplify(sympy.expand(sympy.radsimp(v)))))


@solver('m67_cplx_arg_rule')
def _cplx_arg_rule(op, t1, t2=None, n=None):
    return [F(str(_arg_rule({'op': op, 't1': t1, 't2': t2, 'n': n})))]


@typed_slip('k67.arg_not_reduced', 'm67_cplx_arg_rule')
def _slip_arg_unreduced(i):
    return [_arg_rule(i, 'unreduced')]


@typed_slip('k67.exp_quot_add', 'm67_cplx_arg_rule')
def _slip_arg_added(i):
    return [_arg_rule(i, 'added')]


@typed_slip('k67.arg_sign_kept', 'm67_cplx_arg_rule')
@typed_slip('k67.power_arg_not_multiplied', 'm67_cplx_arg_rule')
def _slip_arg_z1(i):
    return [_arg_rule(i, 'z1')]


def _in_half_plane(w):
    t = float(sympy.N(sympy.arg(w) / PI))
    return -0.5 + 1e-12 < t <= 0.5 + 1e-12


@solver('m67_sqroot_exp')
def _sqroot_exp(R, t):
    a = int(R) * sympy.exp(I * PI * _rat(q_frac(t)))
    w = sympy.sqrt(int(R)) * sympy.exp(I * PI * _rat(q_frac(t)) / 2)
    if not _in_half_plane(w):
        w = -w
    if abs(complex(sympy.N(w ** 2 - a))) > 1e-9 or not _in_half_plane(w):
        raise core.Cannot('no square root in the half-plane')
    return [value_pick(w, 'the square root', test_form=exp_form)]


@typed_slip('k67.sqroot_arg_not_halved', 'm67_sqroot_exp')
def _slip_sqroot_arg(i):
    return [sympy.sqrt(int(i['R'])) * sympy.exp(I * PI * _rat(q_frac(i['t'])))]


@typed_slip('k67.sqroot_mod_halved', 'm67_sqroot_exp')
def _slip_sqroot_mod(i):
    return [sympy.Rational(int(i['R']), 2) * sympy.exp(I * PI * _rat(q_frac(i['t'])) / 2)]


_EXP_OPT = re.compile(r'^(?P<r>\d*)e\^(?P<s>-?)i(?:π|\((?P<k>\d*)π\)/\((?P<d>\d+)\))$')


def exp_option_value(text):
    """r·e^{iθ} from an option written in TeX (plain text: 2e^-i(π)/(3), e^iπ)."""
    t = _plain(str(text)).replace(' ', '')
    m = _EXP_OPT.match(t)
    if not m:
        raise core.Cannot(f'not an exponential form: {text!r}')
    r = int(m.group('r')) if m.group('r') else 1
    if m.group('d') is None:
        theta = sympy.Integer(1)
    else:
        theta = sympy.Rational(int(m.group('k') or 1), int(m.group('d')))
    if m.group('s'):
        theta = -theta
    return r * sympy.exp(I * PI * theta)


@solver('m67_unity_which')
def _unity_which(n, k):
    n = int(n)

    def test(text):
        try:
            v = exp_option_value(text)
        except core.Cannot:
            return False
        return abs(complex(sympy.N(v ** n - 1))) < 1e-9
    return [core.Pick(test, f'a solution of z^{n} = 1')]


def _roots(n, R, phi):
    """The n solutions of zⁿ = R·e^{iφπ}: modulus the nth root of R, arguments (φ + 2k)π/n, each checked."""
    n, R, phi = int(n), int(R), _rat(q_frac(phi))
    a = R * sympy.exp(I * PI * phi)
    out = []
    for k in range(n):
        z = sympy.root(R, n) * sympy.exp(I * PI * (phi + 2 * k) / n)
        if abs(complex(sympy.N(z ** n - a))) > 1e-9:
            raise core.Cannot('a root does not check')
        out.append(z)
    return out


@solver('m67_root_solve')
def _root_solve(n, R, phi, lo, hi):
    lo_, hi_ = float(q_frac(lo)), float(q_frac(hi))
    inside = [z for z in _roots(n, R, phi) if lo_ - 1e-12 <= float(sympy.N(sympy.arg(z) / PI)) < hi_ - 1e-12]
    if len(inside) != 1:
        raise core.Cannot(f'{len(inside)} solutions in the interval')
    return [value_pick(inside[0], 'the solution in the interval', test_form=exp_form)]


@typed_slip('k67.root_mod_unchanged', 'm67_root_solve')
def _slip_root_solve_mod(i):
    lo_, hi_ = float(q_frac(i['lo'])), float(q_frac(i['hi']))
    z = next(z for z in _roots(i['n'], i['R'], i['phi']) if lo_ - 1e-12 <= float(sympy.N(sympy.arg(z) / PI)) < hi_)
    return [int(i['R']) * z / sympy.Abs(z)]


@typed_slip('k67.root_first_solution', 'm67_root_solve')
def _slip_root_first(i):
    return [_roots(i['n'], i['R'], i['phi'])[0]]


def _turn(t):
    t = F(t)
    while t <= -1:
        t += 2
    while t > 1:
        t -= 2
    return t


@solver('m67_root_angle')
def _root_angle(n, R, phi, ask, k=None):
    n = int(n)
    _roots(n, R, phi)                                         # the roots exist and are listed as given
    if ask == 'gap':
        return [F(2, n)]                                      # neighbours on the circle: a full turn shared n ways
    if ask == 'kth':
        return [_turn((q_frac(phi) + 2 * int(k)) / n)]
    return [F(str(sympy.nsimplify(q_frac(phi) / n)))]


@typed_slip('k67.arg_not_reduced', 'm67_root_angle')
def _slip_root_kth(i):
    return [(q_frac(i['phi']) + 2 * int(i['k'])) / int(i['n'])] if i['ask'] == 'kth' else []


@typed_slip('k67.unity_forgot_2', 'm67_root_angle')
def _slip_root_gap(i):
    return [sympy.Rational(1, int(i['n']))]


@typed_slip('k67.root_arg_not_divided', 'm67_root_angle')
def _slip_root_not_divided(i):
    return [_rat(q_frac(i['phi']))]


def _shifted(i):
    c = read_value(str(i['c']))
    ws = _roots(i['n'], i['R'], i['phi'])
    zs = [sympy.expand(c + sympy.expand_complex(w)) for w in ws]
    best = max(range(len(zs)), key=lambda j: float(sympy.N(sympy.re(zs[j]))))
    tops = [j for j in range(len(zs)) if abs(float(sympy.N(sympy.re(zs[j] - zs[best])))) < 1e-9]
    if len(tops) != 1:
        raise core.Cannot('two solutions share the largest real part')
    return zs[best], sympy.expand_complex(ws[best])


@solver('m67_root_shift')
def _root_shift(n, R, phi, c):
    return [value_pick(_shifted({'n': n, 'R': R, 'phi': phi, 'c': c})[0], 'the solution', test_form=alg_form)]


@typed_slip('k67.shift_forgotten', 'm67_root_shift')
def _slip_shift(i):
    return [_shifted(i)[1]]


def _rank(i):
    value = F(i['value'])
    if i.get('u1') is not None:
        n = (value - F(i['u1'])) / F(i['d']) + 1
    else:
        d = (F(i['uq']) - F(i['up'])) / (int(i['q']) - int(i['p']))
        n = int(i['p']) + (value - F(i['up'])) / d
    if n.denominator != 1 or n < 1:
        raise core.Cannot('not a term of the sequence')
    return n


@solver('m67_arith_rank')
def _arith_rank(value, u1=None, d=None, p=None, up=None, q=None, uq=None):
    return [_rank({'value': value, 'u1': u1, 'd': d, 'p': p, 'up': up, 'q': q, 'uq': uq})]


@typed_slip('k67.arith_steps', 'm67_arith_rank')
def _slip_rank(i):
    return [_rat(_rank(i) - 1)]


def seq_terms(i):
    if i.get('terms') is not None:
        return [q_frac(t) for t in str(i['terms']).split(',')]
    form = i['form']
    if form == 'lin':
        return [F(i['a']) * n + F(i['b']) for n in range(1, 6)]
    if form == 'geo':
        return [F(i['c']) * q_frac(i['q']) ** n for n in range(1, 6)]
    if form == 'square':
        return [F(i['c']) * n * n + F(i['b']) for n in range(1, 6)]
    if form == 'power_plus':
        return [F(2) ** n + F(i['b']) for n in range(1, 6)]
    raise core.Cannot(f'unknown form {form!r}')


def seq_kind(terms):
    diffs = {b - a for a, b in zip(terms, terms[1:])}
    if len(diffs) == 1:
        return 'arithmetic'
    if all(t != 0 for t in terms) and len({b / a for a, b in zip(terms, terms[1:])}) == 1:
        return 'geometric'
    return 'neither'


@solver('m67_seq_type')
def _seq_type(terms=None, form=None, a=None, b=None, c=None, q=None):
    kind = seq_kind(seq_terms({'terms': terms, 'form': form, 'a': a, 'b': b, 'c': c, 'q': q}))
    return [core.Pick(lambda t, k=kind: core.norm_text(_plain(str(t))) == k, kind)]


def _threshold(i):
    if i['kind'] == 'overtake':
        # A: c0 at t %, B: cb at tb %; the first n with A > B
        va, vb = q_frac(i['c0']), q_frac(i['cb'])
        qa, qb = 1 + q_frac(i['t']) / 100, 1 + q_frac(i['tb']) / 100
        n = 0
        while va <= vb:
            n, va, vb = n + 1, va * qa, vb * qb
            if n > 1000:
                raise core.Cannot('never overtakes')
        return n, math.log(float(q_frac(i['cb']) / q_frac(i['c0']))) / math.log(float(qa / qb))
    c0, t, target = q_frac(i['c0']), q_frac(i['t']), q_frac(i['target'])
    qf = 1 + t / 100 if i['kind'] == 'grow' else 1 - t / 100
    n, v = 0, c0
    while (v < target) if i['kind'] == 'grow' else (v >= target):
        n, v = n + 1, v * qf
        if n > 1000:
            raise core.Cannot('never reached')
    return n, math.log(float(target / c0)) / math.log(float(qf))


@solver('m67_seq_threshold')
def _seq_threshold(kind, c0, t, target=None, cb=None, tb=None):
    return [F(_threshold({'kind': kind, 'c0': c0, 't': t, 'target': target, 'cb': cb, 'tb': tb})[0])]


@typed_slip('k67.threshold_not_rounded_up', 'm67_seq_threshold')
def _slip_threshold(i):
    return [sympy.Integer(math.floor(_threshold(i)[1]))]


def interest_kind(values):
    v = [q_frac(x) for x in str(values).split(',')]
    if len({b - a for a, b in zip(v, v[1:])}) == 1:
        return 'simple'
    if len({b / a for a, b in zip(v, v[1:])}) == 1:
        return 'compound'
    return 'neither'


@solver('m67_simple_compound')
def _simple_compound(values):
    kind = interest_kind(values)
    return [core.Pick(lambda t, k=kind: core.norm_text(_plain(str(t))).startswith(k), kind)]


_SIGMA = re.compile(r'sum_\s*k\s*=\s*(-?\d+)\s*\^\s*(-?\d+)\s*(.+)$')
_LIN = re.compile(r'^\((-?\d*)k([+-]\d+)?\)$')
_GEO = re.compile(r'^(?:(\d+)·)?(\d+)\^k$')


def sigma_terms(text):
    """The terms of a Σ option: Σ from k = p to m of (ak + b) or c·q^k."""
    t = _plain(str(text))
    m = _SIGMA.search(t)
    if not m:
        raise core.Cannot(f'not a sum: {text!r}')
    p, top = int(m.group(1)), int(m.group(2))
    body = m.group(3).replace(' ', '')
    lin, geo = _LIN.match(body), _GEO.match(body)
    if lin:
        a = int(lin.group(1)) if lin.group(1) not in ('', '-') else (-1 if lin.group(1) == '-' else 1)
        b = int(lin.group(2) or 0)
        return [a * k + b for k in range(p, top + 1)]
    if geo:
        c, q = int(geo.group(1) or 1), int(geo.group(2))
        return [c * q ** k for k in range(p, top + 1)]
    raise core.Cannot(f'unknown general term: {body!r}')


@solver('m67_sigma_read')
def _sigma_read(terms):
    want = [int(x) for x in str(terms).split(',')]

    def test(text):
        try:
            return sigma_terms(text) == want
        except core.Cannot:
            return False
    return [core.Pick(test, 'the sum of the written terms')]


_KIND = re.compile(r'(arithmetic|geometric) sum: first term ([\d.]+), (difference|ratio) ([\d.]+)')


def kind_of(text):
    m = _KIND.search(core.norm_text(_plain(str(text))))
    if not m:
        raise core.Cannot(f'not a kind of sum: {text!r}')
    return m.group(1), q_frac(m.group(2)), q_frac(m.group(4))


def sum_kind_want(i):
    if i['form'] == 'fixed':                                 # the same amount added: a constant difference
        return 'arithmetic', q_frac(i['u1']), q_frac(i['step'])
    return 'geometric', q_frac(i['u1']), 1 + q_frac(i['p']) / 100   # the same percentage: a constant ratio


@solver('m67_sum_kind')
def _sum_kind(form, u1, n, step=None, p=None):
    want = sum_kind_want({'form': form, 'u1': u1, 'step': step, 'p': p})

    def test(text):
        try:
            return kind_of(text) == want
        except core.Cannot:
            return False
    return [core.Pick(test, 'the kind of sum')]


def _find_n(i):
    target, a = q_frac(i['target']), q_frac(i['a'])
    total, n = F(0), 0
    while total <= target:
        n += 1
        total += a + (n - 1) * q_frac(i['d']) if i['kind'] == 'arith' else a * q_frac(i['q']) ** (n - 1)
        if n > 10000:
            raise core.Cannot('never passes')
    return n


@solver('m67_sum_find_n')
def _sum_find_n(kind, a, target, d=None, q=None):
    return [F(_find_n({'kind': kind, 'a': a, 'target': target, 'd': d, 'q': q}))]


@typed_slip('k67.threshold_not_rounded_up', 'm67_sum_find_n')
def _slip_find_n(i):
    return [sympy.Integer(_find_n(i) - 1)]
