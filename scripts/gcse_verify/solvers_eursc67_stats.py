"""Solvers for the S7 5P statistics kinds (bivariate data, continuous distributions, the normal distribution).

See ``solvers_eursc_maths67`` for the rules and the atoms. Every function here is written from the maths and imports
nothing from the generators: means and least squares from the data, densities integrated by SymPy, normal
probabilities from the error function.
"""
from __future__ import annotations

import math
from fractions import Fraction

import sympy

from . import core
from .registry import solver
from .solvers_eursc_maths67 import approx_sf, exact, q_frac, tuple_pick, typed_slip

F = Fraction
X = sympy.Symbol('x', real=True)


def _r(v):
    v = q_frac(str(v))
    return sympy.Rational(v.numerator, v.denominator)


def _points(text):
    return [tuple(q_frac(c) for c in p.split(':')) for p in str(text).split(';')]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_bivariate_statistics
# ---------------------------------------------------------------------------------------------------------------------

def _mean_point(pts):
    n = len(pts)
    return sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n


@solver('m67_bv_mean_point')
def _bv_mean_point(pts, n):
    P = _points(pts)
    if len(P) != int(n):
        raise core.Cannot('the number of points does not match')
    return [tuple_pick(_mean_point(P), 'G')]


@typed_slip('k67.mean_not_divided', 'm67_bv_mean_point')
def _slip_mean(i):
    P = _points(i['pts'])
    return [tuple_pick((sum(p[0] for p in P), sum(p[1] for p in P)), 'the totals')]


def lsq(P):
    gx, gy = _mean_point(P)
    sxy = sum((x - gx) * (y - gy) for x, y in P)
    sxx = sum((x - gx) ** 2 for x, _ in P)
    m = sxy / sxx
    return m, gy - m * gx, gx, gy


def line_quality(P, m, p):
    """'good' for a line through G whose slope is within a quarter of the least squares slope."""
    ml, _, gx, gy = lsq(P)
    through = abs(m * gx + p - gy) <= F(1, 100)
    close = abs(m - ml) <= abs(ml) / 4
    return 'good' if through and close else ('through_g' if through else 'off_g')


@solver('m67_bv_line_by_eye')
def _bv_line_by_eye(pts, **lines):
    P = _points(pts)
    good = [k for k, v in lines.items() if line_quality(P, *(q_frac(c) for c in str(v).split(','))) == 'good']
    if len(good) != 1:
        raise core.Cannot(f'{len(good)} good lines')
    want = f'line {good[0][4:]}'
    return [core.Pick(lambda t, w=want: core.norm_text(t) == w, want)]


@solver('m67_bv_least_squares')
def _bv_least_squares(xb, yb, sxy, sxx):
    m = _r(sxy) / _r(sxx)
    return [_line_pick(m, _r(yb) - m * _r(xb))]


def _line_pick(m, p):
    from .solvers_eursc_maths67 import function_pick
    return function_pick(m * X + p, f'y = {m}x + {p}')


@typed_slip('k67.lsq_slope_flipped', 'm67_bv_least_squares')
def _slip_lsq_flip(i):
    m = _r(i['sxx']) / _r(i['sxy'])
    return [_line_pick(m, _r(i['yb']) - m * _r(i['xb']))]


@typed_slip('k67.lsq_intercept_sign', 'm67_bv_least_squares')
def _slip_lsq_sign(i):
    m = _r(i['sxy']) / _r(i['sxx'])
    return [_line_pick(m, _r(i['yb']) + m * _r(i['xb']))]


@solver('m67_bv_r_squared')
def _bv_r_squared(form, r=None, r2=None, slope=None):
    if form == 'percent':
        return [q_frac(r) ** 2 * 100]
    root = sympy.sqrt(_r(r2))
    if not root.is_Rational:
        raise core.Cannot('r is not a terminating decimal')
    return [F(int(root.p), int(root.q)) * (1 if slope == 'increasing' else -1)]


@typed_slip('k67.r_not_squared', 'm67_bv_r_squared')
def _slip_r(i):
    return [abs(_r(i['r'])) * 100]


@typed_slip('k67.r_sign_from_slope', 'm67_bv_r_squared')
def _slip_r_sign(i):
    return [sympy.sqrt(_r(i['r2'])) * (-1 if i['slope'] == 'increasing' else 1)]


@solver('m67_bv_exp_model')
def _bv_exp_model(m, p):
    from .solvers_eursc_maths67 import approx
    return [approx(sympy.exp(_r(p)), 2)]


@typed_slip('k67.c_is_p', 'm67_bv_exp_model')
def _slip_c(i):
    return [_r(i['p'])]


@solver('m67_bv_predict')
def _bv_predict(m, p, x):
    return [q_frac(m) * q_frac(x) + q_frac(p)]


@typed_slip('k67.predict_forgot_p', 'm67_bv_predict')
def _slip_predict(i):
    return [_r(i['m']) * _r(i['x'])]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_continuous_distributions
# ---------------------------------------------------------------------------------------------------------------------

def _shape(form, a, c=None):
    a = sympy.Integer(int(a))
    return {'const': sympy.Integer(1), 'kx': X, 'kx2': X ** 2, 'k_a_minus_x': a - X,
            'k_x2_plus_c': X ** 2 + sympy.Integer(int(c or 0))}[form]


def density(form, a, c=None):
    """The density k·g on [0, a] with k fixed by a total area of 1."""
    g = _shape(form, a, c)
    total = sympy.integrate(g, (X, 0, int(a)))
    if total <= 0:
        raise core.Cannot('not a density')
    return g / total


@solver('m67_cd_find_k')
def _cd_find_k(form, a, c=None):
    f = density(form, a, c)
    return [exact(sympy.simplify(f / _shape(form, a, c)), 'k')]


@typed_slip('k67.density_k_reciprocal', 'm67_cd_find_k')
def _slip_k(i):
    f = density(i['form'], i['a'], i.get('c'))
    return [sympy.simplify(_shape(i['form'], i['a'], i.get('c')) / f)]


@solver('m67_cd_probability')
def _cd_probability(form, a, c, d):
    return [exact(sympy.integrate(density(form, a), (X, _r(c), _r(d))), 'P')]


@typed_slip('k67.density_not_integrated', 'm67_cd_probability')
def _slip_cd_prob(i):
    f = density(i['form'], i['a'])
    return [f.subs(X, _r(i['d'])) - f.subs(X, _r(i['c']))]


@solver('m67_cd_cdf')
def _cd_cdf(a, n, c, d):
    Fx = (X / int(a)) ** int(n)
    return [exact(Fx.subs(X, _r(d)) - Fx.subs(X, _r(c)), 'P')]


@typed_slip('k67.cdf_one_end', 'm67_cd_cdf')
def _slip_cdf(i):
    return [((X / int(i['a'])) ** int(i['n'])).subs(X, _r(i['d']))]


@solver('m67_cd_expectation')
def _cd_expectation(form, a):
    return [exact(sympy.integrate(X * density(form, a), (X, 0, int(a))), 'E(X)')]


@typed_slip('k67.expectation_midpoint', 'm67_cd_expectation')
def _slip_expect(i):
    return [sympy.Rational(int(i['a']), 2)]


def _moments(i):
    if i['form'] == 'given':
        return _r(i['E']), _r(i['E2'])
    f = density(i['form'], i['a'])
    a = int(i['a'])
    return sympy.integrate(X * f, (X, 0, a)), sympy.integrate(X ** 2 * f, (X, 0, a))


@solver('m67_cd_variance')
def _cd_variance(form, a=None, E=None, E2=None):
    e1, e2 = _moments({'form': form, 'a': a, 'E': E, 'E2': E2})
    return [exact(e2 - e1 ** 2, 'Var(X)')]


@typed_slip('k67.variance_not_squared', 'm67_cd_variance')
def _slip_var(i):
    e1, e2 = _moments(i)
    return [e2 - e1]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_normal_distribution
# ---------------------------------------------------------------------------------------------------------------------

def Phi(z):
    return 0.5 * math.erfc(-float(z) / math.sqrt(2))


def _normal_p(i, sd=None):
    mu = float(q_frac(i['mu']))
    sd = math.sqrt(float(q_frac(i['var']))) if sd is None else sd
    b = float(q_frac(i['b']))
    if i['form'] == 'le':
        return Phi((b - mu) / sd)
    if i['form'] == 'ge':
        return 1 - Phi((b - mu) / sd)
    a = float(q_frac(i['a']))
    return Phi((b - mu) / sd) - Phi((a - mu) / sd)


@solver('m67_nd_probability')
def _nd_probability(form, mu, var, b, a=None):
    return [approx_sf(_normal_p({'form': form, 'mu': mu, 'var': var, 'b': b, 'a': a}), 3)]


@typed_slip('k67.normal_wrong_tail', 'm67_nd_probability')
def _slip_nd_tail(i):
    return [sympy.Float(1 - _normal_p(i), 30)]


@typed_slip('k67.normal_variance_as_sd', 'm67_nd_probability')
def _slip_nd_var(i):
    return [sympy.Float(_normal_p(i, sd=float(q_frac(i['var']))), 30)]


@solver('m67_nd_standardise')
def _nd_standardise(mu, var, x):
    sd = sympy.sqrt(_r(var))
    return [exact((_r(x) - _r(mu)) / sd, 'z')]


@typed_slip('k67.normal_variance_as_sd', 'm67_nd_standardise')
def _slip_nd_std(i):
    return [(_r(i['x']) - _r(i['mu'])) / _r(i['var'])]


def _nd_find(i):
    z, p = _r(i['z']), _r(i['p'])
    if abs(Phi(float(z)) - float(p)) > 5e-4:
        raise core.Cannot('the given value of Phi is wrong')
    x = _r(i['x'])
    if i['want'] == 'mu':
        sd = sympy.sqrt(_r(i['var']))
        return x - z * sd, x + z * sd
    mu = _r(i['mu'])
    return (x - mu) / z, (x - mu) * z


@solver('m67_nd_find')
def _nd_find_solver(want, side, z, p, x, var=None, mu=None):
    return [exact(_nd_find({'want': want, 'z': z, 'p': p, 'x': x, 'var': var, 'mu': mu})[0], want)]


@typed_slip('k67.normal_z_sign', 'm67_nd_find')
@typed_slip('k67.normal_z_times', 'm67_nd_find')
def _slip_nd_find(i):
    return [_nd_find(i)[1]]


@solver('m67_nd_approx')
def _nd_approx(n, p):
    n, p = int(n), _r(p)
    return [exact(sympy.sqrt(n * p * (1 - p)), 'sigma')]


@typed_slip('k67.sd_no_root', 'm67_nd_approx')
def _slip_nd_approx(i):
    p = _r(i['p'])
    return [int(i['n']) * p * (1 - p)]


def _expo(i):
    lam, form = _r(i['lam']), i['form']
    if form == 'gt':
        return sympy.exp(-lam * int(i['a']))
    if form == 'le':
        return 1 - sympy.exp(-lam * int(i['a']))
    if form == 'between':
        return sympy.exp(-lam * int(i['a'])) - sympy.exp(-lam * int(i['b']))
    m = sympy.Symbol('m', positive=True)
    return sympy.solve(sympy.Eq(1 - sympy.exp(-lam * m), sympy.Rational(1, 2)), m)[0]


@solver('m67_nd_exponential')
def _nd_exponential(form, lam, a=None, b=None):
    return [exact(_expo({'form': form, 'lam': lam, 'a': a, 'b': b}), 'value')]


@typed_slip('k67.exp_tail_complement', 'm67_nd_exponential')
def _slip_expo(i):
    return [1 - _expo(i)]


@typed_slip('k67.exp_median_mean', 'm67_nd_exponential')
def _slip_expo_mean(i):
    return [1 / _r(i['lam'])]


@solver('m67_nd_fit')
def _nd_fit(xbar, s, c, above):
    z = (float(q_frac(c)) - float(q_frac(xbar))) / float(q_frac(s))
    return [approx_sf(1 - Phi(z) if int(above) else Phi(z), 3)]


@typed_slip('k67.normal_wrong_tail', 'm67_nd_fit')
def _slip_fit(i):
    z = (float(q_frac(i['c'])) - float(q_frac(i['xbar']))) / float(q_frac(i['s']))
    return [sympy.Float(Phi(z) if int(i['above']) else 1 - Phi(z), 30)]
