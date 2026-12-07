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


def _freq_points(i):
    P = _points(i['pts'])
    fs = [int(f) for f in str(i['freq']).split(';')]
    if len(fs) != len(P) or sum(fs) != int(i['n']):
        raise core.Cannot('the frequencies do not match')
    return [p for p, f in zip(P, fs) for _ in range(f)]


def _missing_point(i, count=None):
    # the point P with the known points and P having the mean point G; count = n for the right answer
    P, n = _points(i['pts']), int(i['n'])
    if len(P) != n - 1:
        raise core.Cannot('the number of points does not match')
    c = n if count is None else count
    return (c * q_frac(i['gx']) - sum(p[0] for p in P), c * q_frac(i['gy']) - sum(p[1] for p in P))


@solver('m67_bv_mean_point')
def _bv_mean_point(pts, n, **i):
    i = dict(i, pts=pts, n=n)
    if i.get('form') == 'freq':
        return [tuple_pick(_mean_point(_freq_points(i)), 'G')]
    if i.get('form') == 'missing':
        return [tuple_pick(_missing_point(i), 'P')]
    P = _points(pts)
    if len(P) != int(n):
        raise core.Cannot('the number of points does not match')
    return [tuple_pick(_mean_point(P), 'G')]


@typed_slip('k67.mean_not_divided', 'm67_bv_mean_point')
def _slip_mean(i):
    if i.get('form') in ('freq', 'missing'):
        return []
    P = _points(i['pts'])
    return [tuple_pick((sum(p[0] for p in P), sum(p[1] for p in P)), 'the totals')]


@typed_slip('k67.mean_frequencies_ignored', 'm67_bv_mean_point')
def _slip_mean_freq(i):
    return [tuple_pick(_mean_point(_points(i['pts'])), 'G without the frequencies')] if i.get('form') == 'freq' else []


@typed_slip('k67.mean_missing_count', 'm67_bv_mean_point')
def _slip_mean_missing(i):
    if i.get('form') != 'missing':
        return []
    return [tuple_pick(_missing_point(i, count=int(i['n']) - 1), 'P with n − 1 points')]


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


def _lsq_summary(i):
    """(x̄, ȳ, m) from the summary the question gives: the means and s_xy, s_x²; the sums; or r and the deviations."""
    if i.get('form') == 'sums':
        n = _r(i['n'])
        xb, yb = _r(i['sx']) / n, _r(i['sy']) / n
        sxx, sxy = _r(i['sxx2']) / n - xb ** 2, _r(i['sxy2']) / n - xb * yb
        return xb, yb, sxy / sxx
    if i.get('form') == 'r':
        return _r(i['xb']), _r(i['yb']), _r(i['r']) * _r(i['sy']) / _r(i['sx'])
    return _r(i['xb']), _r(i['yb']), _r(i['sxy']) / _r(i['sxx'])


@solver('m67_bv_least_squares')
def _bv_least_squares(**i):
    xb, yb, m = _lsq_summary(i)
    return [_line_pick(m, yb - m * xb)]


@typed_slip('k67.lsq_sums_not_centred', 'm67_bv_least_squares')
def _slip_lsq_sums(i):
    # Σxy / Σx² taken as the slope, without the means
    if i.get('form') != 'sums':
        return []
    xb, yb, _ = _lsq_summary(i)
    m = _r(i['sxy2']) / _r(i['sxx2'])
    return [_line_pick(m, yb - m * xb)]


def _line_pick(m, p):
    from .solvers_eursc_maths67 import function_pick
    return function_pick(m * X + p, f'y = {m}x + {p}')


@typed_slip('k67.lsq_slope_flipped', 'm67_bv_least_squares')
def _slip_lsq_flip(i):
    if i.get('form') == 'sums':
        return []
    if i.get('form') == 'r':
        m = _r(i['r']) * _r(i['sx']) / _r(i['sy'])
    else:
        m = _r(i['sxx']) / _r(i['sxy'])
    return [_line_pick(m, _r(i['yb']) - m * _r(i['xb']))]


@typed_slip('k67.lsq_intercept_sign', 'm67_bv_least_squares')
def _slip_lsq_sign(i):
    xb, yb, m = _lsq_summary(i)
    return [_line_pick(m, yb + m * xb)]


@solver('m67_bv_r_squared')
def _bv_r_squared(form, r=None, r2=None, slope=None, sxy=None, sx2=None, sy2=None):
    if form == 'percent':
        return [q_frac(r) ** 2 * 100]
    if form == 'summary':
        return [q_frac(sxy) ** 2 / (q_frac(sx2) * q_frac(sy2)) * 100]
    root = sympy.sqrt(_r(r2))
    if not root.is_Rational:
        raise core.Cannot('r is not a terminating decimal')
    return [F(int(root.p), int(root.q)) * (1 if slope == 'increasing' else -1)]


@typed_slip('k67.r_not_squared', 'm67_bv_r_squared')
def _slip_r(i):
    if i['form'] == 'summary':
        root = sympy.sqrt(_r(i['sx2']) * _r(i['sy2']))
        return [abs(_r(i['sxy'])) / root * 100]
    return [abs(_r(i['r'])) * 100]


@typed_slip('k67.r_sign_from_slope', 'm67_bv_r_squared')
def _slip_r_sign(i):
    return [sympy.sqrt(_r(i['r2'])) * (-1 if i['slope'] == 'increasing' else 1)]


@solver('m67_bv_exp_model')
def _bv_exp_model(m, p, form=None, y=None):
    from .solvers_eursc_maths67 import approx
    if form == 'x_for_y':
        return [approx((sympy.log(_r(y)) - _r(p)) / _r(m), 2)]
    return [approx(sympy.exp(_r(p)), 2)]


@typed_slip('k67.c_is_p', 'm67_bv_exp_model')
def _slip_c(i):
    return [] if i.get('form') == 'x_for_y' else [_r(i['p'])]


@typed_slip('k67.exp_x_forgot_p', 'm67_bv_exp_model')
def _slip_exp_x(i):
    return [sympy.log(_r(i['y'])) / _r(i['m'])] if i.get('form') == 'x_for_y' else []


def _predict_p(i):
    # p given, or from the mean point: p = ȳ − m x̄
    if i.get('form') == 'g':
        return q_frac(i['gy']) - q_frac(i['m']) * q_frac(i['gx'])
    return q_frac(i['p'])


@solver('m67_bv_predict')
def _bv_predict(m, x, p=None, year=None, form=None, gx=None, gy=None):
    return [q_frac(m) * q_frac(x) + _predict_p({'p': p, 'form': form, 'gx': gx, 'gy': gy, 'm': m})]


@typed_slip('k67.predict_g_as_intercept', 'm67_bv_predict')
def _slip_predict_g(i):
    return [_r(i['m']) * _r(i['x']) + _r(i['gy'])] if i.get('form') == 'g' else []


@typed_slip('k67.predict_year_not_x', 'm67_bv_predict')
def _slip_predict_year(i):
    return [_r(i['m']) * _r(i['year']) + _r(i['p'])] if i.get('year') is not None else []


@typed_slip('k67.predict_forgot_p', 'm67_bv_predict')
def _slip_predict(i):
    return [] if i.get('form') == 'g' else [_r(i['m']) * _r(i['x'])]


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
def _cd_cdf(a, n, c, d, form=None):
    Fx = (X / int(a)) ** int(n)
    Fc, Fd = Fx.subs(X, _r(c)), Fx.subs(X, _r(d))
    if form == 'conditional':
        return [exact((Fd - Fc) / (1 - Fc), 'P')]
    return [exact(Fd - Fc, 'P')]


@typed_slip('k67.cdf_one_end', 'm67_cd_cdf')
def _slip_cdf(i):
    return [((X / int(i['a'])) ** int(i['n'])).subs(X, _r(i['d']))]


@typed_slip('k67.cdf_complement', 'm67_cd_cdf')
def _slip_cdf_complement(i):
    return [1 - ((X / int(i['a'])) ** int(i['n'])).subs(X, _r(i['d']))]


@typed_slip('k67.conditional_not_divided', 'm67_cd_cdf')
def _slip_cdf_conditional(i):
    Fx = (X / int(i['a'])) ** int(i['n'])
    return [Fx.subs(X, _r(i['d'])) - Fx.subs(X, _r(i['c']))]


@solver('m67_cd_expectation')
def _cd_expectation(form, a, alpha=1, beta=0):
    E = sympy.integrate(X * density(form, a), (X, 0, int(a)))
    return [exact(_r(alpha) * E + _r(beta), 'E')]


@typed_slip('k67.density_k_forgotten', 'm67_cd_expectation')
def _slip_expect_k(i):
    # x g(x) integrated without the constant k
    raw = sympy.integrate(X * _shape(i['form'], i['a']), (X, 0, int(i['a'])))
    return [_r(i.get('alpha', 1)) * raw + _r(i.get('beta', 0))]


@typed_slip('k67.expectation_linear', 'm67_cd_expectation')
def _slip_expect_linear(i):
    return [_r(i.get('alpha', 1)) * sympy.integrate(X * density(i['form'], i['a']), (X, 0, int(i['a'])))]


@typed_slip('k67.density_k_forgotten', 'm67_cd_probability')
def _slip_prob_k(i):
    return [sympy.integrate(_shape(i['form'], i['a']), (X, _r(i['c']), _r(i['d'])))]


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
    if i['form'] == 'outside':
        return 1 - (Phi((b - mu) / sd) - Phi((a - mu) / sd))
    if i['form'] == 'conditional':
        # P(X > b | X > a) with a < b
        if not a < b:
            raise core.Cannot('the condition does not contain the event')
        return (1 - Phi((b - mu) / sd)) / (1 - Phi((a - mu) / sd))
    return Phi((b - mu) / sd) - Phi((a - mu) / sd)


@solver('m67_nd_probability')
def _nd_probability(form, mu, var, b, a=None):
    return [approx_sf(_normal_p({'form': form, 'mu': mu, 'var': var, 'b': b, 'a': a}), 3)]


@typed_slip('k67.normal_middle_for_tails', 'm67_nd_probability')
def _slip_nd_middle(i):
    if i['form'] != 'outside':
        return []
    return [sympy.Float(1 - _normal_p(i), 30)]


@typed_slip('k67.normal_conditional', 'm67_nd_probability')
def _slip_nd_conditional(i):
    sd = math.sqrt(float(q_frac(i['var'])))
    return [sympy.Float(1 - Phi((float(q_frac(i['b'])) - float(q_frac(i['mu']))) / sd), 30)]


@typed_slip('k67.normal_wrong_tail', 'm67_nd_probability')
def _slip_nd_tail(i):
    return [sympy.Float(1 - _normal_p(i), 30)]


@typed_slip('k67.normal_variance_as_sd', 'm67_nd_probability')
def _slip_nd_var(i):
    return [sympy.Float(_normal_p(i, sd=float(q_frac(i['var']))), 30)]


@solver('m67_nd_standardise')
def _nd_standardise(**i):
    if i.get('form') == 'two':
        # x = μ + zσ for both values
        mu, sd = sympy.symbols('mu sigma')
        sol = sympy.solve([mu + _r(i['z1']) * sd - _r(i['x1']), mu + _r(i['z2']) * sd - _r(i['x2'])], [mu, sd], dict=True)
        if len(sol) != 1 or sol[0][sd] <= 0:
            raise core.Cannot('no positive sigma')
        return [exact(sol[0][sd], 'sigma')]
    sd = sympy.sqrt(_r(i['var']))
    if i.get('form') == 'x_from_z':
        return [exact(_r(i['mu']) + _r(i['z']) * sd, 'x')]
    return [exact((_r(i['x']) - _r(i['mu'])) / sd, 'z')]


@typed_slip('k67.normal_variance_as_sd', 'm67_nd_standardise')
def _slip_nd_std(i):
    if i.get('form') == 'x_from_z':
        return [_r(i['mu']) + _r(i['z']) * _r(i['var'])]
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
def _nd_approx(n=None, p=None, form=None, mu=None, var=None):
    if form == 'p_from':
        return [exact(1 - _r(var) / _r(mu), 'p')]
    n, p = int(n), _r(p)
    return [exact(sympy.sqrt(n * p * (1 - p)), 'sigma')]


@typed_slip('k67.sd_no_root', 'm67_nd_approx')
def _slip_nd_approx(i):
    p = _r(i['p'])
    return [int(i['n']) * p * (1 - p)]


@typed_slip('k67.binomial_q_for_p', 'm67_nd_approx')
def _slip_nd_q(i):
    return [_r(i['var']) / _r(i['mu'])] if i.get('form') == 'p_from' else []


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


def _fit_z(i):
    if i.get('form') == 'sums':
        n = q_frac(i['n'])
        xbar = q_frac(i['sx']) / n
        s = math.sqrt(float(q_frac(i['sxx']) / n - xbar * xbar))
        return (float(q_frac(i['c'])) - float(xbar)) / s
    return (float(q_frac(i['c'])) - float(q_frac(i['xbar']))) / float(q_frac(i['s']))


@solver('m67_nd_fit')
def _nd_fit(c, above, **i):
    z = _fit_z(dict(i, c=c))
    return [approx_sf(1 - Phi(z) if int(above) else Phi(z), 3)]


@typed_slip('k67.normal_wrong_tail', 'm67_nd_fit')
def _slip_fit(i):
    z = _fit_z(i)
    return [sympy.Float(Phi(z) if int(i['above']) else 1 - Phi(z), 30)]


# ---------------------------------------------------------------------------------------------------------------------
# Phase 2b: the second-wave 5P statistics kinds
# ---------------------------------------------------------------------------------------------------------------------

import re  # noqa: E402

from .latex import plain  # noqa: E402
from .solvers_eursc_maths67 import function_pick  # noqa: E402


def lsq_all(P):
    """(m, p, r, slope of x on y, intercept of x on y) for the points P."""
    m, p, gx, gy = lsq(P)
    sxy = sum((x - gx) * (y - gy) for x, y in P)
    sxx = sum((x - gx) ** 2 for x, _ in P)
    syy = sum((y - gy) ** 2 for _, y in P)
    r = float(sxy) / math.sqrt(float(sxx) * float(syy))
    m_xy = sxy / syy
    return m, p, r, m_xy, gx - m_xy * gy


@solver('m67_bv_gdc_line')
def _bv_gdc_line(pts, ask, x0=None):
    m, p, r, _, _ = lsq_all(_points(pts))
    if ask == 'predict':
        return [approx_sf(m * q_frac(x0) + p, 3)]
    return [approx_sf({'m': m, 'p': p, 'r': r}[ask], 3)]


@typed_slip('k67.gdc_lists_swapped', 'm67_bv_gdc_line')
def _slip_gdc_swapped(i):
    _, _, _, m_xy, p_xy = lsq_all(_points(i['pts']))
    if i['ask'] == 'predict':
        return [float(m_xy * q_frac(i['x0']) + p_xy)]
    if i['ask'] not in ('m', 'p'):
        raise core.Cannot('swapped lists keep r')
    return [float(m_xy if i['ask'] == 'm' else p_xy)]


@typed_slip('k67.r_squared_given', 'm67_bv_gdc_line')
def _slip_gdc_r2(i):
    if i['ask'] == 'predict':
        return []
    return [lsq_all(_points(i['pts']))[2] ** 2]


def bv_r(i):
    """r from the recorded r, or r = s_xy / (s_x s_y) from the variances."""
    if i['form'] == 'r':
        return float(q_frac(i['r']))
    return float(q_frac(i['sxy'])) / math.sqrt(float(q_frac(i['sx2'])) * float(q_frac(i['sy2'])))


@solver('m67_bv_describe_r')
def _bv_describe_r(form, r=None, sxy=None, sx2=None, sy2=None):
    from .solvers_eursc67_3p_stats import classify, corr_pick
    return [corr_pick(classify(bv_r({'form': form, 'r': r, 'sxy': sxy, 'sx2': sx2, 'sy2': sy2})), 'the correlation')]


def ie_of(text):
    """('interpolation' or 'extrapolation', reliable?) read from a statement."""
    t = core.norm_text(plain(str(text)))
    kinds = [w for w in ('interpolation', 'extrapolation') if w in t]
    if len(kinds) != 1:
        raise core.Cannot(f'not an estimate: {text!r}')
    return kinds[0], not re.search(r'\b(not|less) reliable', t)


def ie_want(i):
    lo, hi, x0, r = q_frac(i['lo']), q_frac(i['hi']), q_frac(i['x0']), abs(float(q_frac(i['r'])))
    if x0 in (lo, hi):
        raise core.Cannot('the value is an end of the data')
    if not lo < x0 < hi:
        return 'extrapolation', False
    if r > 0.8:
        return 'interpolation', True
    if r < 0.5:
        return 'interpolation', False
    raise core.Cannot('a moderate correlation')


@solver('m67_bv_inter_extra')
def _bv_inter_extra(lo, hi, x0, r):
    want = ie_want({'lo': lo, 'hi': hi, 'x0': x0, 'r': r})

    def test(text):
        try:
            return ie_of(text) == want
        except core.Cannot:
            return False
    return [core.Pick(test, f'{want[0]}, reliable: {want[1]}')]


def cdf_given(form, a, n=None, c=None):
    a = sympy.Integer(int(a))
    if form == 'power':
        Fx = (X / a) ** int(n)
    elif form == 'mixed':
        c = sympy.Integer(int(c))
        Fx = (X ** 2 + c * X) / (a ** 2 + c * a)
    else:
        raise core.Cannot(f'unknown F: {form}')
    if Fx.subs(X, 0) != 0 or Fx.subs(X, a) != 1:
        raise core.Cannot('not a cumulative distribution function')
    return Fx


def cdf_of(f):
    t = sympy.Symbol('t', real=True)
    return sympy.integrate(f.subs(X, t), (t, 0, X))


def _shifted_density(i):
    # kx on [b, a], k from a total area of 1
    a, b = int(i['a']), int(i['b'])
    g = X
    return g / sympy.integrate(g, (X, b, a)), b


@solver('m67_cd_density_cdf')
def _cd_density_cdf(way, form, a, n=None, c=None, b=None):
    if form == 'kx_shift':
        f, b0 = _shifted_density({'a': a, 'b': b})
        t = sympy.Symbol('t', real=True)
        return [function_pick(sympy.integrate(f.subs(X, t), (t, b0, X)), 'F from b')]
    if way == 'f_from_F':
        return [function_pick(sympy.diff(cdf_given(form, a, n, c), X), "f = F'")]
    return [function_pick(cdf_of(density(form, a)), 'F')]


@typed_slip('k67.cdf_lower_limit', 'm67_cd_density_cdf')
def _slip_cdf_lower(i):
    # the antiderivative without its value at the lower end b
    f, _ = _shifted_density(i)
    return [function_pick(sympy.integrate(f, X), 'F from 0')]


@typed_slip('k67.cdf_integrated', 'm67_cd_density_cdf')
def _slip_cdf_integrated(i):
    return [function_pick(cdf_of(cdf_given(i['form'], i['a'], i.get('n'), i.get('c'))), 'F integrated')]


@typed_slip('k67.cdf_differentiated', 'm67_cd_density_cdf')
def _slip_cdf_differentiated(i):
    f = _shifted_density(i)[0] if i['form'] == 'kx_shift' else density(i['form'], i['a'])
    return [function_pick(sympy.diff(f, X), 'f differentiated')]


def _median_cdf(form, a, c=None):
    a_ = sympy.Integer(int(a))
    if form == 'F_power':
        return cdf_given('power', a, 2)
    if form == 'F_mixed':
        return cdf_given('mixed', a, c=c)
    f = {'f_kx': 2 * X / a_ ** 2, 'f_a_minus_x': 2 * (a_ - X) / a_ ** 2}[form]
    if sympy.integrate(f, (X, 0, a_)) != 1:
        raise core.Cannot('not a density')
    return cdf_of(f)


def median_roots(form, a, c=None):
    """(the median, the other solution of F(m) = 1/2)."""
    Fx = _median_cdf(form, a, c)
    roots = sympy.solve(sympy.Eq(Fx, sympy.Rational(1, 2)), X)
    a = int(a)
    inside = [v for v in roots if 0 <= v <= a]
    outside = [v for v in roots if not 0 <= v <= a]
    if len(inside) != 1:
        raise core.Cannot(f'{len(inside)} medians')
    return inside[0], (outside[0] if outside else None)


@solver('m67_cd_median')
def _cd_median(form, a, c=None):
    return [exact(median_roots(form, a, c)[0], 'm')]


@typed_slip('k67.median_midpoint', 'm67_cd_median')
def _slip_median_mid(i):
    return [sympy.Rational(int(i['a']), 2)]


@typed_slip('k67.median_root_outside', 'm67_cd_median')
def _slip_median_out(i):
    other = median_roots(i['form'], i['a'], i.get('c'))[1]
    if other is None:
        raise core.Cannot('one solution only')
    return [exact(other, 'the other solution')]


def _uniform(i):
    a, b = _r(i['a']), _r(i['b'])
    f = 1 / (b - a)
    ask = i['ask']
    if ask == 'mean':
        return sympy.integrate(X * f, (X, a, b))
    if ask == 'variance':
        E = sympy.integrate(X * f, (X, a, b))
        return sympy.integrate(X ** 2 * f, (X, a, b)) - E ** 2
    c, d = _r(i['c']), _r(i['d'])
    if not a <= c < d <= b:
        raise core.Cannot('the interval is not inside [a, b]')
    return sympy.integrate(f, (X, c, d))


@solver('m67_cd_uniform')
def _cd_uniform(a, b, ask, c=None, d=None, p=None):
    if ask == 'quantile':
        return [exact(_r(a) + _r(p) * (_r(b) - _r(a)), 'c')]
    return [exact(_uniform({'a': a, 'b': b, 'ask': ask, 'c': c, 'd': d}), ask)]


@typed_slip('k67.uniform_quantile_from_0', 'm67_cd_uniform')
def _slip_uniform_quantile(i):
    return [_r(i['p']) * (_r(i['b']) - _r(i['a']))] if i['ask'] == 'quantile' else []


@typed_slip('k67.uniform_mean_width', 'm67_cd_uniform')
def _slip_uniform_mean(i):
    return [(_r(i['b']) - _r(i['a'])) / 2]


@typed_slip('k67.uniform_var_not_squared', 'm67_cd_uniform')
def _slip_uniform_var(i):
    return [(_r(i['b']) - _r(i['a'])) / 12]


@typed_slip('k67.uniform_not_divided', 'm67_cd_uniform')
def _slip_uniform_prob(i):
    return [_r(i['d']) - _r(i['c'])]


def _inverse5(i, sd=None, flip=False):
    from .solvers_eursc67_3p_stats import inv_phi
    p = float(q_frac(i['p']))
    sd = math.sqrt(float(q_frac(i['var']))) if sd is None else sd
    if i['side'] == 'sym':
        # the half-width a of the middle interval with probability p (flip: p not split between the tails)
        return sd * inv_phi(p if flip else (1 + p) / 2)
    area = p if (i['side'] == 'le') != flip else 1 - p
    return float(q_frac(i['mu'])) + sd * inv_phi(area)


@typed_slip('k67.inverse_symmetric_split', 'm67_nd_inverse')
def _slip_inverse_sym(i):
    return [_inverse5(i, flip=True)] if i['side'] == 'sym' else []


@solver('m67_nd_inverse')
def _nd_inverse(mu, var, p, side):
    return [approx_sf(_inverse5({'mu': mu, 'var': var, 'p': p, 'side': side}), 3)]


@typed_slip('k67.normal_variance_as_sd', 'm67_nd_inverse')
def _slip_inverse_var(i):
    return [_inverse5(i, sd=float(q_frac(i['var'])))]


@typed_slip('k67.inverse_area_above', 'm67_nd_inverse')
def _slip_inverse_area(i):
    return [_inverse5(i, flip=True)]


def _both(i, z2_area=None):
    from .solvers_eursc67_3p_stats import inv_phi
    x1, x2 = float(q_frac(i['x1'])), float(q_frac(i['x2']))
    z1 = inv_phi(float(q_frac(i['p1'])))
    z2 = inv_phi(1 - float(q_frac(i['p2'])) if z2_area is None else z2_area)
    if z2 <= z1:
        raise core.Cannot('no positive sigma')
    sd = (x2 - x1) / (z2 - z1)
    return sd, x1 - z1 * sd, z1


@solver('m67_nd_both')
def _nd_both(x1, p1, x2, p2, want):
    sd, mu, _ = _both({'x1': x1, 'p1': p1, 'x2': x2, 'p2': p2})
    return [approx_sf(sd if want == 'sigma' else mu, 3)]


@typed_slip('k67.normal_z_sign', 'm67_nd_both')
def _slip_both_sign(i):
    sd, _, z1 = _both(i)
    return [float(q_frac(i['x1'])) + z1 * sd]


@typed_slip('k67.inverse_area_above', 'm67_nd_both')
def _slip_both_area(i):
    return [_both(i, z2_area=float(q_frac(i['p2'])))[0]]


_REGION_SUBS = ((r'\leq', '≤'), (r'\le', '≤'), ('<=', '≤'), (r'\geq', '≥'), (r'\ge', '≥'), ('>=', '≥'), (r'\lt', '<'),
                (r'\gt', '>'), (r'\(', ''), (r'\)', ''), (r'\,', ''), ('−', '-'))


def region_of(text):
    """A probability for Y as a region: (None, b) for Y ≤ b or Y < b, (a, None) for Y ≥ a or Y > a, (a, b) for
    a ≤ Y ≤ b, ('point', k) for Y = k."""
    t = str(text)
    for a, b in _REGION_SUBS:
        t = t.replace(a, b)
    t = re.sub(r'\s+', '', t)
    m = re.fullmatch(r'P\(Y([≤≥<>=])(-?[\d.]+)\)', t)
    if m:
        v = F(m.group(2))
        return {'≤': (None, v), '<': (None, v), '≥': (v, None), '>': (v, None), '=': ('point', v)}[m.group(1)]
    m = re.fullmatch(r'P\((-?[\d.]+)[≤<]Y[≤<](-?[\d.]+)\)', t)
    if m:
        return F(m.group(1)), F(m.group(2))
    raise core.Cannot(f'not a probability for Y: {text!r}')


def continuity_want(i):
    k, h = F(int(i['k'])), F(1, 2)
    n, p = int(i['n']), q_frac(i['p'])
    if n * p * (1 - p) <= 9:
        raise core.Cannot('npq is too small for the normal approximation')
    return {'le': (None, k + h), 'ge': (k - h, None), 'lt': (None, k - h), 'gt': (k + h, None),
            'eq': (k - h, k + h)}[i['rel']]


@solver('m67_nd_continuity')
def _nd_continuity(n, p, k, rel):
    want = continuity_want({'n': n, 'p': p, 'k': k, 'rel': rel})

    def test(text):
        try:
            return region_of(text) == want
        except core.Cannot:
            return False
    return [core.Pick(test, f'the region {want}')]


def skewness(h):
    tot = sum(h)
    mean = sum(i * v for i, v in enumerate(h)) / tot
    m2 = sum((i - mean) ** 2 * v for i, v in enumerate(h)) / tot
    m3 = sum((i - mean) ** 3 * v for i, v in enumerate(h)) / tot
    return m3 / m2 ** 1.5


def hist_shape(text):
    """'flat', 'two_peaks', 'bell', 'skew_right' or 'skew_left' for the bar heights 'h1,h2,...'."""
    h = [int(v) for v in str(text).split(',')]
    top, low = max(h), min(h)
    if top < 2 * low:
        return 'flat'
    ext = [0] + h + [0]
    peaks = [i for i in range(1, len(ext) - 1) if ext[i] > ext[i - 1] and ext[i] >= ext[i + 1] and ext[i] >= 0.6 * top]
    if len(peaks) >= 2:
        return 'two_peaks'
    g = skewness(h)
    if abs(g) < 0.15 and max(h[0], h[-1]) <= 0.4 * top:
        return 'bell'
    if g > 0.3:
        return 'skew_right'
    if g < -0.3:
        return 'skew_left'
    raise core.Cannot(f'an unclear shape: {text}')


def histogram_of(text):
    m = re.fullmatch(r'histogram (\d)', core.norm_text(plain(str(text))))
    if not m:
        raise core.Cannot(f'not a histogram: {text!r}')
    return int(m.group(1))


@solver('m67_nd_histogram')
def _nd_histogram(**bars):
    shapes = {int(k[1:]): hist_shape(v) for k, v in bars.items()}
    bells = [k for k, s in shapes.items() if s == 'bell']
    if len(bells) != 1:
        raise core.Cannot(f'{len(bells)} bell-shaped histograms')

    def test(text, k=bells[0]):
        try:
            return histogram_of(text) == k
        except core.Cannot:
            return False
    return [core.Pick(test, f'histogram {bells[0]}')]
