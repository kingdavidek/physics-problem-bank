"""Solvers for the S7 3P statistics kinds (correlation, the normal distribution with the GDC, binomial tests and their
errors, tests on a mean), from the recorded inputs only.

See ``solvers_eursc_maths67`` for the rules and the atoms. Every function here is written from the maths and imports
nothing from the generators: r from the data, binomial probabilities summed exactly, normal probabilities from the
error function and inverse normal values by bisection. The readers of option texts (``corr_of``, ``hyp_of``,
``interp_of``, ``conclusion_of``) are shared with the option slips in ``mcq_notes_s67``.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction

import sympy

from . import core
from .latex import plain
from .registry import fr, solver
from .solvers_eursc67_stats import Phi, _normal_p, _points
from .solvers_eursc_maths67 import X, approx, approx_sf, exact, function_pick, typed_slip

F = Fraction


def _rat(v):
    v = fr(v)
    return sympy.Rational(v.numerator, v.denominator)


# ---------------------------------------------------------------------------------------------------------------------
# 3p_bivariate_statistics
# ---------------------------------------------------------------------------------------------------------------------

def r_of(pts):
    n = len(pts)
    gx, gy = sum(x for x, _ in pts) / n, sum(y for _, y in pts) / n
    sxy = sum((x - gx) * (y - gy) for x, y in pts)
    sxx = sum((x - gx) ** 2 for x, _ in pts)
    syy = sum((y - gy) ** 2 for _, y in pts)
    return float(sxy) / math.sqrt(float(sxx * syy))


def classify(r):
    """(strength, direction) by the lesson's thresholds: |r| > 0.8 strong, 0.5 to 0.8 moderate, below 0.5 weak."""
    a = abs(r)
    if min(abs(a - 0.8), abs(a - 0.5)) < 1e-9:
        raise core.Cannot('r on a threshold')
    return ('strong' if a > 0.8 else 'moderate' if a > 0.5 else 'weak'), ('positive' if r > 0 else 'negative')


def corr_of(text):
    """(strength, direction) named by an option."""
    t = core.norm_text(plain(str(text)))
    strength = [w for w in ('strong', 'moderate', 'weak') if w in t]
    direction = [w for w in ('positive', 'negative') if w in t]
    if len(strength) != 1 or len(direction) != 1:
        raise core.Cannot(f'not a correlation: {text!r}')
    return strength[0], direction[0]


def corr_pick(want, what):
    def test(text):
        try:
            return corr_of(text) == want
        except core.Cannot:
            return False
    return core.Pick(test, what)


@solver('m67_b3_describe')
def _b3_describe(pts):
    return [corr_pick(classify(r_of(_points(pts))), 'the correlation of the points')]


def describe_r(i):
    if i.get('r2') is not None:
        return math.copysign(math.sqrt(float(fr(i['r2']))), int(i['sign']))
    return float(fr(i['r']))


@solver('m67_b3_describe_r')
def _b3_describe_r(r=None, r2=None, sign=None):
    return [corr_pick(classify(describe_r({'r': r, 'r2': r2, 'sign': sign})), 'the correlation for r')]


@solver('m67_b3_line_g')
def _b3_line_g(m, gx, gy):
    m, gx, gy = _rat(m), _rat(gx), _rat(gy)
    return [function_pick(m * (X - gx) + gy, 'the line through G')]


@typed_slip('k67.lsq_intercept_sign', 'm67_b3_line_g')
def _slip_line_g(i):
    m, gx, gy = _rat(i['m']), _rat(i['gx']), _rat(i['gy'])
    return [function_pick(m * X + gy + m * gx, 'p = y + m x')]


_SLOPE = re.compile(r'goes (up|down) by about ([\d.]+) (.+?) for each extra (.+?)\.?$')
_VALUE = re.compile(r'^(.+?) is about ([\d.]+) (.+?) when (.+?) is 0 (.+?)\.?$')


def interp_of(text):
    """('slope', up, amount, unit, per) or ('value', amount, unit, of_what_unit) from an interpretation option."""
    t = core.norm_text(plain(str(text)))
    m = _SLOPE.search(t)
    if m:
        return ('slope', m.group(1) == 'up', fr(m.group(2)), m.group(3), m.group(4))
    m = _VALUE.search(t)
    if m:
        return ('value', fr(m.group(2)), m.group(3), m.group(5))
    raise core.Cannot(f'not an interpretation: {text!r}')


def interp_want(i):
    """The reading of the slope (the change in y for each extra unit of x) or of the intercept (y when x = 0)."""
    if i['want'] == 'slope':
        m = fr(i['m'])
        return ('slope', m > 0, abs(m), i['yu'], i['xu1'])
    return ('value', fr(i['p']), i['yu'], i['xu'])


@solver('m67_b3_interpret')
def _b3_interpret(want, m, p, yu, xu, xu1):
    target = interp_want({'want': want, 'm': m, 'p': p, 'yu': yu, 'xu': xu, 'xu1': xu1})

    def test(text):
        try:
            return interp_of(text) == target
        except core.Cannot:
            return False
    return [core.Pick(test, f'the meaning of the {want}')]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_continuous_distributions
# ---------------------------------------------------------------------------------------------------------------------

def _c3_area(i):
    g = sympy.Integer(1) if i['form'] == 'const' else X
    area = sympy.integrate(g, (X, int(i['a']), int(i['b'])))
    if area <= 0:
        raise core.Cannot('not a density')
    return area


@solver('m67_c3_find_k')
def _c3_find_k(form, a, b):
    return [exact(1 / _c3_area({'form': form, 'a': a, 'b': b}), 'k')]


@typed_slip('k67.density_k_reciprocal', 'm67_c3_find_k')
def _slip_c3_k(i):
    return [_c3_area(i)]


# the empirical rule: P(|Z| <= 1), P(|Z| <= 2), P(|Z| <= 3)
_RULE = {1: F(68, 100), 2: F(95, 100), 3: F(997, 1000)}


def _rule_cdf(z):
    """P(Z <= z) by the empirical rule, for z a whole number of standard deviations (or ±oo)."""
    if z is None:
        raise core.Cannot('no end')
    if z == 0:
        return F(1, 2)
    if abs(z) not in _RULE:
        raise core.Cannot(f'{z} standard deviations is not in the rule')
    half = _RULE[abs(z)] / 2
    return F(1, 2) + half if z > 0 else F(1, 2) - half


def _empirical(i):
    mu, sd = fr(i['mu']), fr(i['sd'])
    z = lambda v: (fr(v) - mu) / sd            # noqa: E731
    top = F(1) if i.get('hi') is None else _rule_cdf(z(i['hi']))
    bottom = F(0) if i.get('lo') is None else _rule_cdf(z(i['lo']))
    for v in (i.get('lo'), i.get('hi')):
        if v is not None and z(v).denominator != 1:
            raise core.Cannot('an end is not a whole number of standard deviations')
    return top - bottom


@solver('m67_c3_empirical')
def _c3_empirical(mu, sd, lo=None, hi=None):
    return [_empirical({'mu': mu, 'sd': sd, 'lo': lo, 'hi': hi})]


@typed_slip('k67.empirical_not_halved', 'm67_c3_empirical')
def _slip_empirical(i):
    # every estimate here takes half of one or two of the rule's central areas: the slip keeps them whole
    return [2 * _empirical(i)]


@typed_slip('k67.cdf_one_end', 'm67_nd_probability')
def _slip_nd_one_end(i):
    return [sympy.Float(_normal_p(dict(i, form='le')), 30)]


def inv_phi(area):
    """z with Phi(z) = area, by bisection."""
    if not 0 < area < 1:
        raise core.Cannot('an area outside ]0, 1[')
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if Phi(mid) < area else (lo, mid)
    return (lo + hi) / 2


def _inverse(i, flip=False):
    pct = float(fr(i['pct'])) / 100
    above = (i['side'] == 'above') != flip
    area = 1 - pct if above else pct                       # the GDC takes the area to the left
    return float(fr(i['mu'])) + float(fr(i['sd'])) * inv_phi(area)


@solver('m67_c3_inverse')
def _c3_inverse(mu, sd, pct, side):
    return [approx_sf(_inverse({'mu': mu, 'sd': sd, 'pct': pct, 'side': side}), 3)]


@typed_slip('k67.inverse_area_above', 'm67_c3_inverse')
def _slip_c3_inverse(i):
    return [_inverse(i, flip=True)]


def _middle(i, halve=True):
    p = float(fr(i['pct'])) / 100
    area = (1 + p) / 2 if halve else p
    return float(fr(i['mu'])) + float(fr(i['sd'])) * inv_phi(area)


@solver('m67_c3_middle')
def _c3_middle(mu, sd, pct):
    return [approx_sf(_middle({'mu': mu, 'sd': sd, 'pct': pct}), 3)]


@typed_slip('k67.middle_not_halved', 'm67_c3_middle')
def _slip_c3_middle(i):
    return [_middle(i, halve=False)]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_hypothesis_testing
# ---------------------------------------------------------------------------------------------------------------------

_HYP = re.compile(r'h_?0\s*:\s*p\s*(=|>|<|\\neq|≠)\s*([\d.]+)\s*,?\s*h_?1\s*:\s*p\s*(=|>|<|\\neq|≠)\s*([\d.]+)')


def hyp_of(text):
    """(relation in H0, value, relation in H1, value) of a pair of hypotheses."""
    t = core.norm_text(plain(str(text))).replace('₀', '0').replace('₁', '1')
    m = _HYP.search(t)
    if not m:
        raise core.Cannot(f'not a pair of hypotheses: {text!r}')
    rel = lambda r: '!=' if r in ('\\neq', '≠') else r          # noqa: E731
    return rel(m.group(1)), fr(m.group(2)), rel(m.group(3)), fr(m.group(4))


def hyp_pick(want, what):
    def test(text):
        try:
            return hyp_of(text) == want
        except core.Cannot:
            return False
    return core.Pick(test, what)


_SUSPECT = {'higher': '>', 'lower': '<', 'changed': '!='}


def p0_of(i):
    """p0 as recorded, or from the percentage the question shows."""
    return fr(i['p0']) if i.get('p0') is not None else fr(i['pct']) / 100


@solver('m67_h3_hypotheses')
def _h3_hypotheses(claim, pct):
    # H0 keeps the old value; H1 says what is suspected
    v = p0_of({'pct': pct})
    return [hyp_pick(('=', v, _SUSPECT[claim], v), 'H0: p = p0, H1 the suspicion')]


def b_ge(n, p, k):
    n, p = int(n), fr(p)
    return sum(F(math.comb(n, j)) * p ** j * (1 - p) ** (n - j) for j in range(max(int(k), 0), n + 1))


def b_le(n, p, k):
    n, p = int(n), fr(p)
    return sum(F(math.comb(n, j)) * p ** j * (1 - p) ** (n - j) for j in range(0, min(int(k), n) + 1))


def _tail(n, p, k, tail):
    return b_ge(n, p, k) if tail == 'upper' else b_le(n, p, k)


@solver('m67_h3_p_value')
def _h3_p_value(n, k, tail, p0=None, pct=None):
    return [approx_sf(_tail(n, p0_of({'p0': p0, 'pct': pct}), k, tail), 3)]


@typed_slip('k67.tail_k_excluded', 'm67_h3_p_value')
def _slip_h3_k(i):
    k = int(i['k']) + (1 if i['tail'] == 'upper' else -1)
    return [_tail(i['n'], p0_of(i), k, i['tail'])]


def critical(n, p0, level, tail):
    """The critical value at the level: the smallest c with P(X >= c) <= level, or the largest with P(X <= c) <=
    level (a level given as a decimal, or as a percentage when above 1)."""
    n, level = int(n), fr(level)
    level = level / 100 if level >= 1 else level
    if tail == 'upper':
        cs = [c for c in range(n + 1) if b_ge(n, p0, c) <= level]
        return min(cs) if cs else None
    cs = [c for c in range(n + 1) if b_le(n, p0, c) <= level]
    return max(cs) if cs else None


@solver('m67_h3_critical')
def _h3_critical(n, p0, level, tail, cs):
    c = critical(n, p0, level, tail)
    if c is None or str(c) not in str(cs).split(','):
        raise core.Cannot('the critical value is not in the table')
    return [F(c)]


@typed_slip('k67.critical_first_above', 'm67_h3_critical')
def _slip_h3_critical(i):
    c = critical(i['n'], i['p0'], i['level'], i['tail'])
    return [F(c - 1 if i['tail'] == 'upper' else c + 1)]


@solver('m67_h3_actual')
def _h3_actual(n, p0, c, tail, level):
    if critical(n, p0, level, tail) != int(c):
        raise core.Cannot('the region given is not the critical region at that level')
    return [approx_sf(_tail(n, p0, c, tail), 3)]


@typed_slip('k67.actual_level_nominal', 'm67_h3_actual')
def _slip_h3_actual(i):
    return [fr(i['level'])]


def _two_tailed_one(n, p0, k):
    """The tail the result lies in: above the mean np0 or below it."""
    if int(k) == int(n) * fr(p0):
        raise core.Cannot('the result is the mean')
    return b_ge(n, p0, k) if int(k) > int(n) * fr(p0) else b_le(n, p0, k)


@solver('m67_h3_two_tailed')
def _h3_two_tailed(n, pct, k):
    return [approx_sf(min(2 * _two_tailed_one(n, p0_of({'pct': pct}), k), F(1)), 3)]


@typed_slip('k67.two_tailed_not_doubled', 'm67_h3_two_tailed')
def _slip_h3_two(i):
    return [_two_tailed_one(i['n'], p0_of(i), i['k'])]


def conclusion_of(text):
    """(decision, evidence for H1, direction, claims H0 shown) from a conclusion option."""
    t = core.norm_text(plain(str(text)))
    decision = 'reject' if t.startswith('reject') else ('accept' if t.startswith('accept') else None)
    if decision is None:
        raise core.Cannot(f'not a conclusion: {text!r}')
    shown = 'shows' in t or 'proves' in t
    evidence = None if shown else ('not enough evidence' not in t and 'evidence' in t)
    direction = 'higher' if 'higher' in t else ('lower' if 'lower' in t else None)
    return decision, evidence, direction, shown


def conclusion_want(i):
    reject = fr(i['pv']) < F(int(i['level']), 100)
    return ('reject' if reject else 'accept'), reject, i['tail'], False


@solver('m67_h3_conclusion')
def _h3_conclusion(pv, level, tail, p0):
    want = conclusion_want({'pv': pv, 'level': level, 'tail': tail})

    def test(text):
        try:
            return conclusion_of(text) == want
        except core.Cannot:
            return False
    return [core.Pick(test, 'the decision and its meaning')]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_test_errors
# ---------------------------------------------------------------------------------------------------------------------

def _type1(i, k_shift=0):
    n, p0 = i['n'], i['p0']
    if i['form'] == 'two':
        return b_le(n, p0, i['lo']) + b_ge(n, p0, i['hi'])
    c = int(i['c']) + (k_shift if i['form'] == 'upper' else -k_shift)
    return _tail(n, p0, c, i['form'])


@solver('m67_te_type1')
def _te_type1(n, p0, form, c=None, lo=None, hi=None):
    # a type 1 error: the result falls in the critical region although H0 is true
    return [approx_sf(_type1({'n': n, 'p0': p0, 'form': form, 'c': c, 'lo': lo, 'hi': hi}), 3)]


@typed_slip('k67.tail_k_excluded', 'm67_te_type1')
def _slip_te_k(i):
    return [_type1(i, k_shift=1)]


@typed_slip('k67.type1_one_tail', 'm67_te_type1')
def _slip_te_one(i):
    return [b_le(i['n'], i['p0'], i['lo']), b_ge(i['n'], i['p0'], i['hi'])]


def _mean_tail(i, flip=False):
    mu0, sd, m = float(fr(i['mu0'])), float(fr(i['sd'])), float(fr(i['m']))
    z = (m - mu0) / sd
    if i['tail'] == 'upper':
        above = True
    elif i['tail'] == 'lower':
        above = False
    else:
        above = z > 0                                   # two-tailed: the side the mean lies on
    above = above != flip
    return 1 - Phi(z) if above else Phi(z)


@solver('m67_te_mean_p')
def _te_mean_p(mu0, sd, m, tail):
    one = _mean_tail({'mu0': mu0, 'sd': sd, 'm': m, 'tail': tail})
    return [approx_sf(2 * one if tail == 'two' else one, 3)]


@typed_slip('k67.two_tailed_not_doubled', 'm67_te_mean_p')
def _slip_te_mean_one(i):
    return [_mean_tail(i)]


@typed_slip('k67.normal_wrong_tail', 'm67_te_mean_p')
def _slip_te_mean_tail(i):
    return [_mean_tail(i, flip=True)]


def _mean_critical(i, flip=False):
    level = float(fr(i['level'])) / 100
    upper = (i['tail'] == 'upper') != flip
    z = inv_phi(1 - level)                              # P(M >= c) = level for an upper tail
    return float(fr(i['mu0'])) + (z if upper else -z) * float(fr(i['sd']))


@solver('m67_te_mean_crit')
def _te_mean_crit(mu0, sd, level, tail):
    return [approx(_mean_critical({'mu0': mu0, 'sd': sd, 'level': level, 'tail': tail}), 2)]


@typed_slip('k67.inverse_area_above', 'm67_te_mean_crit')
def _slip_te_crit(i):
    return [_mean_critical(i, flip=True)]


# ---------------------------------------------------------------------------------------------------------------------
# Phase 3b: the second-wave 3P statistics kinds
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_b3_transformed')
def _b3_transformed(form, m, p, x):
    m, p, x = float(fr(m)), float(fr(p)), float(fr(x))
    return [approx_sf(math.exp(m * x + p) if form == 'lny' else m * math.log(x) + p, 3)]


@typed_slip('k67.transformed_ln_value', 'm67_b3_transformed')
@typed_slip('k67.transformed_x_not_logged', 'm67_b3_transformed')
def _slip_b3_transformed(i):
    return [float(fr(i['m'])) * float(fr(i['x'])) + float(fr(i['p']))]


@typed_slip('k67.area_height_missed', 'm67_cd_probability')
def _slip_area_width(i):
    return [fr(i['d']) - fr(i['c'])]


def binomial_of(text):
    """(n, p) from an option B(n, p)."""
    t = re.sub(r'[\s{}]|\\,|\\\(|\\\)', '', plain(str(text)))
    m = re.fullmatch(r'B\((\d+),([\d.]+)\)', t)
    if not m:
        raise core.Cannot(f'not a binomial distribution: {text!r}')
    return int(m.group(1)), fr(m.group(2))


def fits_normal(n, p, rule=5):
    return n * p >= rule and n * (1 - p) >= rule


@solver('m67_c3_fits')
def _c3_fits(rule):
    def test(text):
        try:
            return fits_normal(*binomial_of(text), rule=int(rule))
        except core.Cannot:
            return False
    return [core.Pick(test, 'np and n(1 - p) at least 5')]


def _count_p(i):
    mu, sd = float(fr(i['mu'])), float(fr(i['sd']))
    a = float(fr(i['a']))
    if i['form'] == 'between':
        return Phi((float(fr(i['b'])) - mu) / sd) - Phi((a - mu) / sd)
    below = Phi((a - mu) / sd)
    return 1 - below if i['form'] == 'gt' else below


@solver('m67_c3_counts')
def _c3_counts(n, mu, sd, form, a, b=None):
    return [approx_sf(int(n) * _count_p({'mu': mu, 'sd': sd, 'form': form, 'a': a, 'b': b}), 3)]


@typed_slip('k67.count_probability_only', 'm67_c3_counts')
def _slip_count_p(i):
    return [_count_p(i)]


@typed_slip('k67.normal_wrong_tail', 'm67_c3_counts')
def _slip_count_tail(i):
    return [int(i['n']) * (1 - _count_p(i))]


@typed_slip('k67.cdf_one_end', 'm67_c3_counts')
def _slip_count_one_end(i):
    mu, sd = float(fr(i['mu'])), float(fr(i['sd']))
    return [int(i['n']) * Phi((float(fr(i['b'])) - mu) / sd)]


def inverse_area(i):
    """The area to the left of the value asked for, to enter in the inverse normal."""
    if i['form'] == 'middle':
        return (1 + F(int(i['pct']), 100)) / 2
    p = fr(i['p'])
    return p if i['form'] == 'below' else 1 - p


@solver('m67_c3_inverse_area')
def _c3_inverse_area(form, p=None, pct=None):
    return [core.Pick(lambda t, w=inverse_area({'form': form, 'p': p, 'pct': pct}): _is_num(t, w), 'the area to the left')]


def _is_num(text, want):
    try:
        return fr(plain(str(text)).strip()) == want
    except (ValueError, ZeroDivisionError, TypeError):
        return False


def decision_of(text):
    """(decision, claims proof) from a decision option."""
    t = core.norm_text(plain(str(text)))
    d = 'reject' if t.startswith('reject') else ('accept' if t.startswith('accept') else None)
    if d is None:
        raise core.Cannot(f'not a decision: {text!r}')
    return d, 'prove' in t


def decision_want(i, double=True):
    pv, level = fr(i['pv']), F(int(i['level']), 100)
    if i['tail'] == 'two' and double:
        pv = 2 * pv
    return 'reject' if pv < level else 'accept'


@solver('m67_h3_decision')
def _h3_decision(pv, level, tail):
    want = (decision_want({'pv': pv, 'level': level, 'tail': tail}), False)

    def test(text):
        try:
            return decision_of(text) == want
        except core.Cannot:
            return False
    return [core.Pick(test, f'{want[0]} H0')]


@solver('m67_h3_critical_gdc')
def _h3_critical_gdc(n, p0, level, tail):
    c = critical(n, p0, level, tail)
    if c is None:
        raise core.Cannot('no critical region')
    return [F(c)]


@typed_slip('k67.critical_first_above', 'm67_h3_critical_gdc')
def _slip_h3_critical_gdc(i):
    c = critical(i['n'], i['p0'], i['level'], i['tail'])
    return [F(c - 1 if i['tail'] == 'upper' else c + 1)]


def error_kind(i):
    """1, 2 or 0 (no error) from whether H0 is true and the decision."""
    return {('true', 'reject'): 1, ('false', 'accept'): 2}.get((i['truth'], i['decision']), 0)


def error_of(text):
    t = core.norm_text(plain(str(text)))
    if 'no error' in t:
        return 0
    m = re.search(r'type (ii|i|[12]) error', t)          # the syllabus writes type I and type II
    if not m:
        raise core.Cannot(f'not an error: {text!r}')
    return {'i': 1, 'ii': 2}.get(m.group(1)) or int(m.group(1))


@solver('m67_te_which')
def _te_which(truth, decision):
    want = error_kind({'truth': truth, 'decision': decision})

    def test(text):
        try:
            return error_of(text) == want
        except core.Cannot:
            return False
    return [core.Pick(test, f'type {want}' if want else 'no error')]


def _type2(i, p=None, shift=0):
    """P(X outside the critical region) with the true p (or the one given)."""
    n, c, tail = int(i['n']), int(i['c']), i['tail']
    p = fr(i['p1']) if p is None else p
    if critical(n, i['p0'], 5, tail) != c:
        raise core.Cannot('the region given is not the 5 % critical region')
    return b_le(n, p, c - 1 + shift) if tail == 'upper' else b_ge(n, p, c + 1 - shift)


@solver('m67_te_type2')
def _te_type2(n, p0, p1, c, tail):
    return [approx_sf(_type2({'n': n, 'p0': p0, 'p1': p1, 'c': c, 'tail': tail}), 3)]


@typed_slip('k67.type2_power', 'm67_te_type2')
def _slip_type2_power(i):
    return [1 - _type2(i)]


@typed_slip('k67.type2_under_h0', 'm67_te_type2')
def _slip_type2_h0(i):
    return [_type2(i, p=fr(i['p0']))]


@typed_slip('k67.type2_boundary', 'm67_te_type2')
def _slip_type2_boundary(i):
    return [_type2(i, shift=1)]


def mean_decision_want(i):
    m, c = fr(i['m']), fr(i['c'])
    mu0, level = fr(i['mu0']), float(fr(i['level'])) / 100
    if i['tail'] == 'upper':
        if c <= mu0:
            raise core.Cannot('an upper critical value below the mean')
        reject = m >= c
    else:
        if c >= mu0:
            raise core.Cannot('a lower critical value above the mean')
        reject = m <= c
    if not 0 < level < 1:
        raise core.Cannot('a level outside ]0, 100[ %')
    return ('reject' if reject else 'accept'), reject, ('higher' if i['tail'] == 'upper' else 'lower'), False


@solver('m67_te_mean_decision')
def _te_mean_decision(mu0, c, m, tail, level):
    want = mean_decision_want({'mu0': mu0, 'c': c, 'm': m, 'tail': tail, 'level': level})

    def test(text):
        try:
            return conclusion_of(text) == want
        except core.Cannot:
            return False
    return [core.Pick(test, 'the decision and its meaning')]


def _crit2(i, area=None):
    level = float(fr(i['level'])) / 100
    z = inv_phi(1 - level / 2 if area is None else area)
    return float(fr(i['mu0'])) + z * float(fr(i['sd']))


@solver('m67_te_mean_crit2')
def _te_mean_crit2(mu0, sd, level):
    return [approx(_crit2({'mu0': mu0, 'sd': sd, 'level': level}), 2)]


@typed_slip('k67.two_tailed_half_level', 'm67_te_mean_crit2')
def _slip_crit2_half(i):
    return [_crit2(i, area=1 - float(fr(i['level'])) / 100)]


@typed_slip('k67.inverse_area_above', 'm67_te_mean_crit2')
def _slip_crit2_lower(i):
    return [_crit2(i, area=float(fr(i['level'])) / 200)]


@solver('m67_c3_binom_sd')
def _c3_binom_sd(n, p):
    p = fr(p)
    return [approx_sf(math.sqrt(int(n) * p * (1 - p)), 3)]


@typed_slip('k67.sd_no_root', 'm67_c3_binom_sd')
def _slip_c3_binom_sd(i):
    p = fr(i['p'])
    return [float(int(i['n']) * p * (1 - p))]
