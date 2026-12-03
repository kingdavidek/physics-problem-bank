"""The slips behind the notes on S6-S7 wrong options (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 1).

``mcq_notes.verify_option`` checks a tagged option against ``mcq_notes.SLIPS[(note id, family)]``; this module adds the
S6-S7 entries, worked out from the recorded inputs as in ``mcq_notes`` (written from the maths, importing no generator).
It is not a solver module, so it may import ``mcq_notes``; the S6-S7 kinds smoke imports it.
"""
from __future__ import annotations

from .mcq_notes import Pred, slip
from .solvers_eursc_maths67 import tends


@slip('k67.growth_linear_wins', 'm67_compared_growth')
def _linear_wins(i):
    # the arithmetic part decides: a quotient by q^n grows like n, a product with 0 < q < 1 grows like n
    wins = {'lin_over_geo': 'oo', 'geo_over_lin': '0', 'lin_times_small_geo': 'oo'}[i['form']]
    return [Pred(lambda opt, v=wins: tends(opt.raw, v), f'tends to {wins}')]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_functions_review: even, odd or neither
# ---------------------------------------------------------------------------------------------------------------------

import sympy  # noqa: E402

from .solvers_eursc67_analysis import parity_of  # noqa: E402
from .solvers_eursc_maths67 import X, read_value  # noqa: E402


def _is(word):
    return Pred(lambda opt, w=word: opt.raw.strip().lower() == w.lower(), word)


@slip('k67.parity_product', 'm67_parity')
def _parity_product(i):
    # the parity of a product taken as the parity of one factor: odd read as even and even read as odd
    actual = parity_of(read_value(i['fn']))
    if actual == 'Neither':
        return []
    return [_is('Even' if actual == 'Odd' else 'Odd')]


@slip('k67.parity_constant', 'm67_parity')
def _parity_constant(i):
    # the constant term left out: the parity of what is left
    f = read_value(i['fn'])
    return [_is(parity_of(sympy.expand(f - f.subs(X, 0))))]


@slip('k67.parity_mixed', 'm67_parity')
def _parity_mixed(i):
    # only the term of highest degree looked at
    poly = sympy.Poly(read_value(i['fn']), X)
    (degree,), coef = poly.terms()[0]
    return [_is(parity_of(coef * X ** degree))]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_asymptotes: all the asymptotes of a rational function
# ---------------------------------------------------------------------------------------------------------------------

from fractions import Fraction  # noqa: E402

from .solvers_eursc67_analysis import asym_parts, asymptotes_of, read_asymptotes  # noqa: E402


def _lists(want, why):
    want = frozenset(want)

    def test(opt):
        try:
            return read_asymptotes(opt.raw) == want
        except Exception:  # noqa: BLE001 - an option that cannot be read is not this slip
            return False
    return [Pred(test, why)]


def _split(i):
    top, bottom = asym_parts(i)
    got = asymptotes_of(top, bottom)
    return top, bottom, {a for a in got if a[0] == 'x'}, {a for a in got if a[0] == 'y'}


@slip('k67.asymptote_hole_kept', 'm67_asymptotes_all')
def _hole_kept(i):
    # every zero of the bottom taken as an asymptote, the cancelled bracket too
    top, bottom, vas, lines = _split(i)
    zeros = {('x', Fraction(str(r))) for r in sympy.roots(sympy.Poly(bottom, X))}
    return _lists(zeros | lines, 'the hole kept as an asymptote')


@slip('k67.asymptote_sign', 'm67_asymptotes_all')
def _sign(i):
    _, _, vas, lines = _split(i)
    return _lists({('x', -v) for _, v in vas} | lines, 'x = -c for x - c = 0')


@slip('k67.asymptote_equal_degrees', 'm67_asymptotes_all')
def _equal_degrees(i):
    _, _, vas, _ = _split(i)
    return _lists(vas | {('y', Fraction(0), Fraction(0))}, 'y = 0 with equal degrees')


@slip('k67.asymptote_oblique_missed', 'm67_asymptotes_all')
def _oblique_missed(i):
    _, _, vas, _ = _split(i)
    return _lists(vas, 'the oblique asymptote left out')


@slip('k67.asymptote_horizontal_for_oblique', 'm67_asymptotes_all')
def _horizontal_for_oblique(i):
    top, bottom, vas, _ = _split(i)
    ratio = Fraction(str(sympy.Poly(top, X).LC() / sympy.Poly(bottom, X).LC()))
    return _lists(vas | {('y', Fraction(0), ratio)}, 'y = the ratio of the leading coefficients')


@slip('k67.limit_degree_ratio', 'm67_asymptotes_all')
def _degree_ratio(i):
    top, bottom, vas, _ = _split(i)
    ratio = Fraction(str(sympy.Poly(top, X).LC() / sympy.Poly(bottom, X).LC()))
    return _lists(vas | {('y', Fraction(0), ratio)}, 'y = the ratio of the leading coefficients')


@slip('k67.asymptote_one_missed', 'm67_asymptotes_all')
def _one_missed(i):
    _, _, vas, lines = _split(i)
    return _lists({min(vas)} | lines, 'one vertical asymptote only')


# ---------------------------------------------------------------------------------------------------------------------
# 5p_definite_integral: the two numbers an integral lies between
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_analysis import bounds_of, read_pair  # noqa: E402
from .solvers_eursc_maths67 import same  # noqa: E402


def _pair_is(lo, hi, why):
    def test(opt):
        try:
            got = read_pair(opt.raw)
        except Exception:  # noqa: BLE001 - an option that cannot be read is not this slip
            return False
        return same(got[0], lo) and same(got[1], hi)
    return [Pred(test, why)]


@slip('k67.bounds_width', 'm67_di_bounds')
def _bounds_width(i):
    m, M, _, _ = bounds_of(i)
    return _pair_is(m, M, 'm and M, the width left out')


@slip('k67.bounds_width_b', 'm67_di_bounds')
def _bounds_width_b(i):
    m, M, _, b = bounds_of(i)
    return _pair_is(m * b, M * b, 'the width taken as b')


# ---------------------------------------------------------------------------------------------------------------------
# 5p_planes_intersections: two lines in space
# ---------------------------------------------------------------------------------------------------------------------

from .core import norm_text  # noqa: E402
from .solvers_eursc67_geometry import lines_relation  # noqa: E402

_WORDS = {'meet': 'meet at one point', 'parallel': 'parallel', 'same': 'same line', 'skew': 'skew'}


def _says(word):
    return [Pred(lambda opt, w=word: w in norm_text(opt.raw), word)]


@slip('k67.lines_skew_not_meet', 'm67_pl_two_lines')
def _skew_not_meet(i):
    return _says(_WORDS['meet']) if lines_relation(i) == 'skew' else []


@slip('k67.lines_meet_not_skew', 'm67_pl_two_lines')
def _meet_not_skew(i):
    return _says(_WORDS['skew']) if lines_relation(i) == 'meet' else []


@slip('k67.lines_same_or_parallel', 'm67_pl_two_lines')
def _same_or_parallel(i):
    rel = lines_relation(i)
    return _says(_WORDS['parallel' if rel == 'same' else 'same']) if rel in ('same', 'parallel') else []


# ---------------------------------------------------------------------------------------------------------------------
# 5p_bivariate_statistics: a line by eye
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_stats import _points, line_quality  # noqa: E402


def _line_of(i, label):
    v = i.get(f'line{label}')
    return tuple(Fraction(c) for c in str(v).split(',')) if v else None


def _eye(i, want):
    P = _points(i['pts'])
    names = [k[4:] for k in i if k.startswith('line') and line_quality(P, *_line_of(i, k[4:])) == want]
    return [Pred(lambda opt, ns=tuple(names): norm_text(opt.raw) in {f'line {n}' for n in ns}, f'{want} lines')]


@slip('k67.eye_line_not_through_g', 'm67_bv_line_by_eye')
def _eye_off(i):
    return _eye(i, 'off_g')


@slip('k67.eye_line_slope', 'm67_bv_line_by_eye')
def _eye_slope(i):
    return _eye(i, 'through_g')


# ---------------------------------------------------------------------------------------------------------------------
# 3p_integration: which function is a primitive
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_3p_analysis import option_expr, which_f  # noqa: E402
from .solvers_eursc_maths67 import same_function  # noqa: E402


def _is_function(target, why):
    def test(opt):
        try:
            return same_function(option_expr(opt.raw), target)
        except Exception:  # noqa: BLE001 - an option that does not read is not this slip
            return False
    return Pred(test, why)


def _poly_parts(i):
    return int(i['p2']), int(i['p1']), int(i['p0'])


@slip('k67.primitive_derivative', 'm67_in3_which')
def _which_derivative(i):
    # f′ given instead of a primitive
    return [_is_function(sympy.diff(which_f(i), X), "f'")]


@slip('k67.primitive_not_divided', 'm67_in3_which')
def _which_not_divided(i):
    # each power raised by 1, nothing divided
    p, q, r = _poly_parts(i)
    return [_is_function(p * X ** 3 + q * X ** 2 + r * X, 'powers raised, not divided')]


@slip('k67.primitive_old_power', 'm67_in3_which')
def _which_old_power(i):
    # each power raised by 1 and divided by the old power
    p, q, r = _poly_parts(i)
    return [_is_function(sympy.Rational(p, 2) * X ** 3 + q * X ** 2 + r * X, 'divided by the old power')]


@slip('k67.primitive_times_a', 'm67_in3_which')
def _which_times_a(i):
    # k e^(ax) "integrated" by multiplying by a
    k, a, m = int(i['k']), int(i['a']), int(i['m'])
    return [_is_function(k * a * sympy.exp(a * X) + m * X, 'multiplied by a')]


@slip('k67.primitive_factor_missing', 'm67_in3_which')
def _which_factor_missing(i):
    # e^(ax) kept with no factor 1/a
    k, a, m = int(i['k']), int(i['a']), int(i['m'])
    return [_is_function(k * sympy.exp(a * X) + m * X, 'no factor 1/a')]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_bivariate_statistics, 3p_hypothesis_testing: options read in words
# ---------------------------------------------------------------------------------------------------------------------

import math as _math  # noqa: E402

from .registry import fr as _fr  # noqa: E402
from .solvers_eursc67_3p_stats import (  # noqa: E402
    classify, conclusion_of, conclusion_want, corr_of, describe_r, hyp_of, interp_of, interp_want, p0_of, r_of,
)


def _reads_as(reader, want, why):
    def test(opt):
        try:
            return reader(opt.raw) == want
        except Exception:  # noqa: BLE001 - an option that does not read this way is not this slip
            return False
    return Pred(test, why)


def _true_corr(i):
    if i.get('pts') is not None:
        return classify(r_of(_points(i['pts'])))
    return classify(describe_r(i))


@slip('k67.correlation_direction', 'm67_b3_describe', 'm67_b3_describe_r')
def _corr_direction(i):
    strength, direction = _true_corr(i)
    return [_reads_as(corr_of, (strength, 'negative' if direction == 'positive' else 'positive'), 'the other direction')]


@slip('k67.correlation_strength', 'm67_b3_describe', 'm67_b3_describe_r')
def _corr_strength(i):
    strength, direction = _true_corr(i)
    return [_reads_as(corr_of, (s, direction), f'{s}, not {strength}') for s in ('strong', 'moderate', 'weak')
            if s != strength]


@slip('k67.r_squared_as_r', 'm67_b3_describe_r')
def _corr_r2(i):
    # r² judged as if it were r, with the right sign
    r2 = float(_fr(i['r2']))
    return [_reads_as(corr_of, classify(_math.copysign(r2, int(i['sign']))), 'r squared read as r')]


@slip('k67.slope_direction', 'm67_b3_interpret')
def _interp_direction(i):
    kind, up, amount, unit, per = interp_want(i)
    return [_reads_as(interp_of, (kind, not up, amount, unit, per), 'the other direction')]


@slip('k67.slope_units_swapped', 'm67_b3_interpret')
def _interp_units(i):
    # the slope read as units of x for each unit of y
    _, up, amount, _, _ = interp_want(i)
    one_y = i['yu'][:-1] if i['yu'].endswith('s') else i['yu']
    return [_reads_as(interp_of, ('slope', up, amount, i['xu'], one_y), 'x and y units swapped')]


@slip('k67.slope_as_intercept', 'm67_b3_interpret')
def _interp_slope_value(i):
    # the slope read as the value of y at x = 0
    return [_reads_as(interp_of, ('value', abs(_fr(i['m'])), i['yu'], i['xu']), 'the slope as the value at 0')]


@slip('k67.intercept_as_slope', 'm67_b3_interpret')
def _interp_value_slope(i):
    # the intercept read as a change for each unit of x (either way)
    p = _fr(i['p'])
    return [_reads_as(interp_of, ('slope', up, p, i['yu'], i['xu1']), 'the intercept as a slope') for up in (True, False)]


@slip('k67.intercept_axes_swapped', 'm67_b3_interpret')
def _interp_axes(i):
    # the intercept read as a value of x when y is 0
    return [_reads_as(interp_of, ('value', _fr(i['p']), i['xu'], i['yu']), 'a value of x')]


_REL = {'higher': '>', 'lower': '<', 'changed': '!='}


@slip('k67.hypotheses_swapped', 'm67_h3_hypotheses')
def _hyp_swapped(i):
    v = p0_of(i)
    return [_reads_as(hyp_of, (_REL[i['claim']], v, '=', v), 'H0 and H1 swapped')]


@slip('k67.h1_direction', 'm67_h3_hypotheses')
def _hyp_direction(i):
    v = p0_of(i)
    return [_reads_as(hyp_of, ('=', v, {'higher': '<', 'lower': '>'}[i['claim']], v), 'the other direction')]


@slip('k67.h1_two_tailed', 'm67_h3_hypotheses')
def _hyp_two(i):
    v = p0_of(i)
    return [_reads_as(hyp_of, ('=', v, '!=', v), 'two-tailed for a one-way suspicion')]


@slip('k67.h1_one_tailed', 'm67_h3_hypotheses')
def _hyp_one(i):
    v = p0_of(i)
    return [_reads_as(hyp_of, ('=', v, rel, v), 'one-tailed for a change') for rel in ('>', '<')]


@slip('k67.decision_reversed', 'm67_h3_conclusion')
def _concl_reversed(i):
    decision, evidence, direction, _ = conclusion_want(i)
    flipped = 'accept' if decision == 'reject' else 'reject'
    return [_reads_as(conclusion_of, (flipped, not evidence, direction, False), 'the other decision')]


@slip('k67.h0_proved_true', 'm67_h3_conclusion')
def _concl_proved(i):
    return [_reads_as(conclusion_of, ('accept', None, None, True), 'H0 taken as shown true')]


@slip('k67.conclusion_direction', 'm67_h3_conclusion')
def _concl_direction(i):
    decision, evidence, direction, _ = conclusion_want(i)
    other = 'lower' if direction == 'higher' else 'higher'
    return [_reads_as(conclusion_of, (decision, evidence, other, False), 'the other direction')]


# ---------------------------------------------------------------------------------------------------------------------
# Phase 2b: 5p_complex_numbers, 5p_complex_roots, sequences and sums (options read as points, numbers, words, sums)
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_algebra import (  # noqa: E402
    exp_option_value, interest_kind, kind_of, point_map, point_of, seq_kind, seq_terms, sigma_terms, sum_kind_want,
)
from .latex import plain as _plain_text  # noqa: E402


def _is_point(i, what):
    pts = point_map(i['pts'])

    def test(opt):
        try:
            return pts.get(_plain_text(opt.raw).strip().upper()) == point_of(i, what)
        except Exception:  # noqa: BLE001
            return False
    return Pred(test, f'the point of {what}')


for _note, _whats in (('k67.point_conj_slip', ('conj',)), ('k67.point_neg_slip', ('neg',)), ('k67.point_iz_slip', ('iz',)),
                      ('k67.point_negconj_slip', ('negconj',)), ('k67.point_difference_slip', ('zminusw', 'wminusz')),
                      ('k67.point_neg_sum_slip', ('negsum',))):
    def _mk(whats):
        def fn(i):
            return [_is_point(i, w) for w in whats if (w in ('conj', 'neg', 'iz', 'negconj')) or i.get('c') is not None]
        return fn
    slip(_note, 'm67_cplx_point')(_mk(_whats))


def _is_value(target, why):
    def test(opt):
        try:
            return abs(complex(sympy.N(exp_option_value(opt.raw) - target))) < 1e-9
        except Exception:  # noqa: BLE001
            return False
    return Pred(test, why)


@slip('k67.unity_forgot_2', 'm67_unity_which')
def _unity_forgot(i):
    n, k = int(i['n']), int(i['k'])
    return [_is_value(sympy.exp(sympy.I * sympy.pi * sympy.Rational(k, n)), 'argument kπ/n')]


@slip('k67.unity_wrong_n', 'm67_unity_which')
def _unity_wrong_n(i):
    n, k = int(i['n']), int(i['k'])
    return [_is_value(sympy.exp(sympy.I * sympy.pi * sympy.Rational(2 * k, n + m)), f'2kπ/{n + m}') for m in (1, -1)]


@slip('k67.unity_modulus', 'm67_unity_which')
def _unity_modulus(i):
    n, k = int(i['n']), int(i['k'])
    return [_is_value(2 * sympy.exp(sympy.I * sympy.pi * sympy.Rational(2 * k, n)), 'modulus 2')]


def _word_is(word, why):
    return Pred(lambda opt, w=word: _plain_text(opt.raw).strip().lower().startswith(w), why)


def _seq_kind_of(i):
    return seq_kind(seq_terms(i))


@slip('k67.seq_check_difference', 'm67_seq_type', 'm67_simple_compound')
def _seq_not_arith(i):
    kind = interest_kind(i['values']) if i.get('values') is not None else _seq_kind_of(i)
    return [] if kind in ('arithmetic', 'simple') else [_word_is('arithmetic', 'called arithmetic'),
                                                          _word_is('simple', 'called simple')]


@slip('k67.seq_check_ratio', 'm67_seq_type', 'm67_simple_compound')
def _seq_not_geo(i):
    kind = interest_kind(i['values']) if i.get('values') is not None else _seq_kind_of(i)
    return [] if kind in ('geometric', 'compound') else [_word_is('geometric', 'called geometric'),
                                                          _word_is('compound', 'called compound')]


@slip('k67.seq_check_both', 'm67_seq_type', 'm67_simple_compound')
def _seq_not_neither(i):
    kind = interest_kind(i['values']) if i.get('values') is not None else _seq_kind_of(i)
    return [] if kind == 'neither' else [_word_is('neither', 'called neither')]


def _terms_pred(fn, why):
    def test(opt):
        try:
            return fn(sigma_terms(opt.raw))
        except Exception:  # noqa: BLE001
            return False
    return Pred(test, why)


@slip('k67.count_off_by_one', 'm67_sigma_read')
def _sigma_off(i):
    want = [int(x) for x in str(i['terms']).split(',')]
    # one term too few, or one too many: the same start, the count off by one
    return [_terms_pred(lambda got: abs(len(got) - len(want)) == 1 and got[:min(len(got), len(want))] ==
                        want[:min(len(got), len(want))], 'a bound off by one')]


@slip('k67.sigma_term_shift', 'm67_sigma_read')
def _sigma_shift(i):
    want = [int(x) for x in str(i['terms']).split(',')]
    # the general term taken one step on: the terms start at the second written term
    return [_terms_pred(lambda got: len(got) == len(want) and got[:-1] == want[1:], 'the term of k + 1')]


def _kind_pred(want, why):
    def test(opt):
        try:
            return kind_of(opt.raw) == want
        except Exception:  # noqa: BLE001
            return False
    return Pred(test, why)


@slip('k67.sum_kind_fixed', 'm67_sum_kind')
def _kind_fixed(i):
    _, u1, step = sum_kind_want(i)
    return [_kind_pred(('geometric', u1, step), 'a geometric sum for a fixed rise')]


@slip('k67.sum_first_term', 'm67_sum_kind')
def _kind_first(i):
    kind, u1, step = sum_kind_want(i)
    return [_kind_pred((kind, u1 + step, step), 'the second year as the first term')]


@slip('k67.percent_as_ratio', 'm67_sum_kind')
def _kind_ratio(i):
    _, u1, _ = sum_kind_want(i)
    p = _fr(i['p'])
    return [_kind_pred(('geometric', u1, p), 'ratio p'), _kind_pred(('geometric', u1, p / 100), 'ratio p/100')]


@slip('k67.sum_kind_percent', 'm67_sum_kind')
def _kind_percent(i):
    _, u1, _ = sum_kind_want(i)
    return [_kind_pred(('arithmetic', u1, _fr(i['p'])), 'an arithmetic sum for a percentage rise')]


# ---------------------------------------------------------------------------------------------------------------------
# Phase 2b: 5P analysis, second wave
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_analysis2 import (  # noqa: E402
    check_f, convergence_option, hole_or_asymptote, improper, indeterminate, interval_option, limit_option, monotone_on,
    option_fn, over_under, position, wave,
)


def _safe(fn):
    def test(opt):
        try:
            return bool(fn(opt.raw))
        except Exception:  # noqa: BLE001 - an option that does not read this way is not this slip
            return False
    return test


@slip('k67.inverse_not_monotonic', 'm67_ci_inverse_exists')
def _inv_not_mono(i):
    return [Pred(_safe(lambda raw: not monotone_on(i['fn'], *interval_option(raw))), 'f turns inside')]


def _wave_is(lam, fn, a, c, why):
    target = wave(lam, fn, a, c)
    return Pred(_safe(lambda raw: same_function(option_fn(raw), target)), why)


@slip('k67.graph_amplitude', 'm67_tr_graph_match')
def _wave_amp(i):
    return [_wave_is(2 * int(i['lam']), i['fn'], i['a'], i['c'], 'amplitude doubled')]


@slip('k67.graph_midline', 'm67_tr_graph_match')
def _wave_mid(i):
    c = int(i['c'])
    return [_wave_is(i['lam'], i['fn'], i['a'], -c if c else abs(int(i['lam'])), 'the middle line misread')]


@slip('k67.graph_period', 'm67_tr_graph_match')
def _wave_period(i):
    a = int(i['a'])
    return [_wave_is(i['lam'], i['fn'], other, i['c'], 'the period misread') for other in ({2} if a == 1 else {a + 1, 1})]


@slip('k67.not_indeterminate', 'm67_lim_indeterminate')
def _not_indet(i):
    return [Pred(_safe(lambda raw: not indeterminate(*limit_option(raw))), 'a definite form')]


def _starts(word):
    return Pred(lambda opt, w=word: _plain_text(opt.raw).strip().lower().startswith(w), word)


@slip('k67.hole_vs_asymptote', 'm67_as_hole')
def _hole_wrong(i):
    return [_starts('a hole')] if hole_or_asymptote(i) == 'asymptote' else []


@slip('k67.asymptote_hole_kept', 'm67_as_hole')
def _asym_wrong(i):
    return [_starts('a vertical asymptote')] if hole_or_asymptote(i) == 'hole' else []


@slip('k67.denominator_zero_undefined', 'm67_as_hole')
def _neither_wrong(i):
    return [_starts('neither')]


@slip('k67.position_sign', 'm67_as_position')
def _position_wrong(i):
    right = position(i)
    return [_starts(w) for w in ('above', 'below', 'on') if w != right]


def _prim_is(target, why):
    # primitives are compared through their derivatives (a constant apart is the same primitive)
    d = sympy.diff(target, X)
    return Pred(_safe(lambda raw: same_function(sympy.diff(option_fn(raw), X), d)), why)


def _primitive_of(i):
    return sympy.integrate(check_f(i), X)


@slip('k67.primitive_derivative', 'm67_pr_check')
def _prc_derivative(i):
    d = sympy.diff(check_f(i), X)
    return [Pred(_safe(lambda raw: same_function(option_fn(raw), d)), "f'")]


@slip('k67.primitive_factor_missing', 'm67_pr_check')
def _prc_missing(i):
    return [_prim_is(int(i['a']) * _primitive_of(i), 'the factor 1/a missing')]


@slip('k67.primitive_times_a', 'm67_pr_check')
def _prc_times(i):
    return [_prim_is(int(i['a']) ** 2 * _primitive_of(i), 'multiplied by a')]


@slip('k67.primitive_power_rule', 'm67_pr_check')
def _prc_power(i):
    a = int(i['a'])
    return [_prim_is(sympy.exp((a + 1) * X) / (a + 1), 'the power rule on e^(ax)')]


def _conv_is(want, why):
    def fn(raw):
        got = convergence_option(raw)
        if want is None:
            return got is None
        return got is not None and sympy.simplify(got - want) == 0
    return Pred(_safe(fn), why)


@slip('k67.improper_other_end', 'm67_iv_converges')
def _imp_other(i):
    return [_conv_is(None, 'called divergent')] if improper(i) is not None else []


@slip('k67.improper_sign', 'm67_iv_converges')
def _imp_sign(i):
    v = improper(i)
    return [_conv_is(-v, 'the sign changed')] if v is not None else []


@slip('k67.improper_dropped_infinity', 'm67_iv_converges')
def _imp_dropped(i):
    if improper(i) is not None:
        return []
    p = _fr(i['p'])
    v = sympy.Rational((1 / (p + 1)).numerator, (1 / (p + 1)).denominator)
    return [_conv_is(v, 'the infinite term dropped'), _conv_is(-v, 'the infinite term dropped')]


@slip('k67.estimate_side', 'm67_iv_over_under')
def _est_side(i):
    right = 'too ' + over_under(i)
    return [Pred(lambda opt, w=w: w in _plain_text(opt.raw).lower(), w) for w in ('too big', 'too small', 'exact')
            if w != right]


# ---------------------------------------------------------------------------------------------------------------------
# Phase 2b: 5P geometry, second wave (options read as points and as words)
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_geometry import (  # noqa: E402
    collinear_answer, on_line, option_point, pp_answer, relation_answer, right_angle_answer, vec, vp_answer,
)


def _not_answer(answer):
    def test(opt):
        return _plain_text(opt.raw).strip().lower() != answer.lower()
    return Pred(test, f'not "{answer}"')


@slip('k67.line_one_coordinate', 'm67_l3_on_line')
def _not_on_line(i):
    A, u = vec(i, 'a'), vec(i, 'u')
    return [Pred(_safe(lambda raw: not on_line(A, u, option_point(raw))), 'not on the line')]


@slip('k67.collinear_check', 'm67_l3_collinear')
@slip('k67.lines_same_or_parallel', 'm67_l3_collinear')
def _coll_wrong(i):
    return [_not_answer(collinear_answer(i))]


@slip('k67.right_angle_vertex', 'm67_l3_right_angle')
def _right_wrong(i):
    return [_not_answer(right_angle_answer(i))]


@slip('k67.cross_vs_dot', 'm67_vp_meaning')
def _vp_wrong(i):
    return [_not_answer(vp_answer(i))] if i['form'] == 'which' else []


def _vec_is(target, why):
    return Pred(_safe(lambda raw: list(option_point(raw)) == list(target)), why)


@slip('k67.cross_perpendicular', 'm67_vp_meaning')
def _vp_sum(i):
    u, v = vec(i, 'u'), vec(i, 'v')
    return [_vec_is(u + v, 'u + v'), _vec_is(u - v, 'u − v')]


@slip('k67.cross_middle_sign', 'm67_vp_meaning')
def _vp_middle(i):
    w = vec(i, 'u').cross(vec(i, 'v'))
    return [_vec_is([w[0], -w[1], w[2]], 'the middle sign')]


@slip('k67.line_plane_dot', 'm67_pl_relation')
@slip('k67.planes_not_rescaled', 'm67_pl_relation')
def _rel_wrong(i):
    return [_not_answer(relation_answer(i))]


@slip('k67.line_plane_swap', 'm67_da_parallel_perp')
@slip('k67.cross_vs_dot', 'm67_da_parallel_perp')
def _pp_wrong(i):
    return [_not_answer(pp_answer(i))]


# ---------------------------------------------------------------------------------------------------------------------
# Phase 2b: 5P statistics (correlation from r or the variances, interpolation or extrapolation, the continuity
# correction, histograms)
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_stats import (bv_r, continuity_want, hist_shape, histogram_of, ie_of, ie_want,  # noqa: E402
                                    region_of)


@slip('k67.correlation_direction', 'm67_bv_describe_r')
def _bv_corr_direction(i):
    strength, direction = classify(bv_r(i))
    return [_reads_as(corr_of, (strength, 'negative' if direction == 'positive' else 'positive'), 'the other direction')]


@slip('k67.correlation_strength', 'm67_bv_describe_r')
def _bv_corr_strength(i):
    strength, direction = classify(bv_r(i))
    return [_reads_as(corr_of, (s, direction), f'{s}, not {strength}') for s in ('strong', 'moderate', 'weak')
            if s != strength]


@slip('k67.r_variances_not_rooted', 'm67_bv_describe_r')
def _bv_corr_variances(i):
    # r = s_xy / (s_x² s_y²): the variances used without their square roots
    r = float(_fr(i['sxy'])) / (float(_fr(i['sx2'])) * float(_fr(i['sy2'])))
    return [_reads_as(corr_of, classify(r), 'divided by the variances')]


@slip('k67.inside_outside', 'm67_bv_inter_extra')
def _ie_inside(i):
    kind, _ = ie_want(i)
    other = 'extrapolation' if kind == 'interpolation' else 'interpolation'
    return [Pred(lambda opt, o=other: _safe(lambda: ie_of(opt.raw)[0] == o), f'called an {other}')]


@slip('k67.reliability_from_r', 'm67_bv_inter_extra')
def _ie_reliability(i):
    kind, reliable = ie_want(i)
    if kind != 'interpolation':
        return []
    return [_reads_as(ie_of, (kind, not reliable), 'the reliability the other way')]


@slip('k67.extrapolation_trusted', 'm67_bv_inter_extra')
def _ie_trusted(i):
    return [_reads_as(ie_of, ('extrapolation', True), 'an extrapolation trusted')]


def _cont(i, region, why):
    return [_reads_as(region_of, region, why)]


@slip('k67.continuity_wrong_way', 'm67_nd_continuity')
def _cont_wrong_way(i):
    lo, hi = continuity_want(i)
    return _cont(i, (None, hi - 1) if lo is None else (lo + 1, None), 'half a unit the wrong way')


@slip('k67.continuity_strict', 'm67_nd_continuity')
def _cont_strict(i):
    lo, hi = continuity_want(i)
    return _cont(i, (None, hi + 1) if lo is None else (lo - 1, None), 'k kept for a strict inequality')


@slip('k67.continuity_missing', 'm67_nd_continuity')
def _cont_missing(i):
    k = _fr(i['k'])
    return [_reads_as(region_of, (None, k), 'no correction'), _reads_as(region_of, (k, None), 'no correction')]


@slip('k67.continuity_interval', 'm67_nd_continuity')
def _cont_interval(i):
    k = _fr(i['k'])
    return _cont(i, (k - _fr('1/2'), k + _fr('1/2')), 'the interval for X = k')


@slip('k67.continuity_equal_zero', 'm67_nd_continuity')
def _cont_zero(i):
    return _cont(i, ('point', _fr(i['k'])), 'P(Y = k)')


@slip('k67.continuity_cumulative', 'm67_nd_continuity')
def _cont_cumulative(i):
    return _cont(i, (None, _fr(i['k']) + _fr('1/2')), 'P(X ≤ k) for P(X = k)')


@slip('k67.continuity_whole_unit', 'm67_nd_continuity')
def _cont_unit(i):
    k = _fr(i['k'])
    return _cont(i, (k, k + 1), 'a whole unit above k')


def _hist_pred(i, shapes, why):
    hits = {int(name[1:]) for name, v in i.items() if name[0] == 'h' and name[1:].isdigit() and hist_shape(v) in shapes}
    return [Pred(lambda opt, h=frozenset(hits): _safe(lambda: histogram_of(opt.raw) in h), why)]


@slip('k67.histogram_skewed', 'm67_nd_histogram')
def _hist_skewed(i):
    return _hist_pred(i, ('skew_right', 'skew_left'), 'a skewed histogram')


@slip('k67.histogram_two_peaks', 'm67_nd_histogram')
def _hist_two(i):
    return _hist_pred(i, ('two_peaks',), 'a histogram with two peaks')


@slip('k67.histogram_flat', 'm67_nd_histogram')
def _hist_flat(i):
    return _hist_pred(i, ('flat',), 'a flat histogram')


# ---------------------------------------------------------------------------------------------------------------------
# Phase 3b: 3P analysis (growth models, eˣ against xⁿ, the sign of ln, transformations, log scales, how a model
# changes, rectangle sums, GDC integrals)
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_3p_analysis2 import (  # noqa: E402
    change_of, change_want, compare_statement, growth_kind, growth_model, ineq_set, integral_option, log_line,
    model_of, ou_of, over_under_h, transformation, transformation_of,
)
from .solvers_eursc_maths67 import same_function as _same_fn  # noqa: E402


def _growth_pred(i, test, why):
    other = 'decay' if i['ask'] == 'growth' else 'growth'

    def pred(opt):
        try:
            C, _, neg = growth_model(opt.raw)
            return growth_kind(opt.raw) == other and test(C, neg)
        except Exception:  # noqa: BLE001 - an option that does not read this way is not this slip
            return False
    return [Pred(pred, why)]


@slip('k67.growth_decay_base', 'm67_ex3_growth_decay')
def _gd_base(i):
    return _growth_pred(i, lambda C, neg: not neg and 1 <= C < 100, 'the other kind, judged wrongly')


@slip('k67.growth_decay_coefficient', 'm67_ex3_growth_decay')
def _gd_coefficient(i):
    return _growth_pred(i, lambda C, neg: not neg and (C < 1 or C >= 100), 'judged by the number in front')


@slip('k67.growth_negative_exponent', 'm67_ex3_growth_decay')
def _gd_negative(i):
    return _growth_pred(i, lambda C, neg: neg, 'the minus in the exponent ignored')


@slip('k67.power_beats_exp', 'm67_ex3_compare')
def _cmp_power(i):
    # the power taken as larger for good: xⁿ above eˣ on an interval with no end
    return [Pred(lambda opt: _safe(lambda: (lambda s: s[0] == 'p' and s[2] is None)(compare_statement(opt.raw))),
                 'the power larger for ever')]


@slip('k67.between_crossings', 'm67_ex3_compare')
def _cmp_between(i):
    x1, x2 = float(_fr(i['x1'])), float(_fr(i['x2']))
    return [Pred(lambda opt: _safe(lambda: compare_statement(opt.raw)[:3] == ('e', x1, x2)), 'eˣ above between the crossings')]


def _ln_slip(i, which, why):
    a = _fr(i['a'])
    A, B = sympy.Rational(a.numerator, a.denominator), sympy.Rational(a.numerator, a.denominator) + 1
    sets = {'forgotten': sympy.Interval(-sympy.oo, B, True, True), 'negative_input': sympy.Interval(-sympy.oo, A, True, True),
            'whole': sympy.Interval(A, sympy.oo, True, True), 'one_zero': sympy.Interval(B, sympy.oo, False, True),
            'reversed': (sympy.Interval(B, sympy.oo, True, True) if i['want'] == 'negative' else sympy.Interval(A, B, True, True))}
    return [_reads_as(ineq_set, sets[which], why)]


@slip('k67.ln_domain_forgotten', 'm67_ln3_sign')
def _ln_forgotten(i):
    return _ln_slip(i, 'forgotten', 'the domain of ln left out')


@slip('k67.ln_negative_input', 'm67_ln3_sign')
def _ln_negative_input(i):
    return _ln_slip(i, 'negative_input', 'ln of a negative number')


@slip('k67.ln_whole_domain', 'm67_ln3_sign')
def _ln_whole(i):
    return _ln_slip(i, 'whole', 'the whole domain')


@slip('k67.ln_one_zero', 'm67_ln3_sign')
def _ln_one(i):
    return _ln_slip(i, 'one_zero', 'ln 1 = 0 counted as positive')


@slip('k67.ln_sign_reversed', 'm67_ln3_sign')
def _ln_reversed(i):
    return _ln_slip(i, 'reversed', 'the sign the other way')


def _tr_pred(targets, why):
    return [Pred(lambda opt, ts=tuple(targets): _safe(lambda: transformation_of(opt.raw) in ts), why)]


def _tr_params(i):
    return _fr(i['k']), _fr(i['a']), _fr(i['b'])


@slip('k67.shift_direction', 'm67_em3_params')
def _tr_shift_dir(i):
    kind, d = transformation(i)
    return _tr_pred([(kind, -d)] if kind == 'shift_x' else [], 'the shift the other way')


@slip('k67.shift_axis', 'm67_em3_params')
def _tr_shift_axis(i):
    _, _, b = _tr_params(i)
    return _tr_pred([('shift_y', b), ('shift_y', -b)] if b else [], 'up or down instead of sideways')


@slip('k67.stretch_axis', 'm67_em3_params')
def _tr_stretch_axis(i):
    k, a, _ = _tr_params(i)
    out = []
    if k not in (1, -1):
        out += [('stretch_x', k), ('stretch_x', 1 / k)]
    if a not in (1, -1):
        out += [('stretch_y', a), ('stretch_y', 1 / a)]
    return _tr_pred(out, 'the other axis')


@slip('k67.stretch_factor_inverse', 'm67_em3_params')
def _tr_stretch_inverse(i):
    _, a, _ = _tr_params(i)
    return _tr_pred([('stretch_x', a)] if a not in (1, -1) else [], 'a, not 1/a')


@slip('k67.stretch_as_shift', 'm67_em3_params')
def _tr_stretch_shift(i):
    k, a, _ = _tr_params(i)
    v = k if k not in (1, -1) else (a if a not in (1, -1) else None)
    return _tr_pred([(kind, s * v) for kind in ('shift_x', 'shift_y') for s in (1, -1)] if v else [], 'a shift')


@slip('k67.reflection_axis', 'm67_em3_params')
def _tr_reflect_axis(i):
    kind, ax = transformation(i)
    return _tr_pred([('reflect', 'y' if ax == 'x' else 'x')] if kind == 'reflect' else [], 'the other axis')


@slip('k67.reflection_as_shift', 'm67_em3_params')
def _tr_reflect_shift(i):
    kind, _ = transformation(i)
    one = _fr(1)
    return _tr_pred([(k_, s * one) for k_ in ('shift_x', 'shift_y') for s in (1, -1)] if kind == 'reflect' else [],
                    'a shift of 1')


def _log_pred(i, fn, why):
    m, p = log_line(i)
    X_ = sympy.Symbol('x', real=True)
    target = fn(m, p, X_)
    return [Pred(lambda opt: _safe(lambda: _same_fn(model_of(opt.raw), target)), why)]


@slip('k67.log_scale_linear', 'm67_em3_log_scale')
def _log_linear(i):
    return _log_pred(i, lambda m, p, x: m * x + p, 'y linear in t')


@slip('k67.log_intercept_not_exp', 'm67_em3_log_scale')
def _log_intercept(i):
    return _log_pred(i, lambda m, p, x: p * sympy.exp(m * x), 'C = p')


@slip('k67.log_slope_intercept_swapped', 'm67_em3_log_scale')
def _log_swapped(i):
    return _log_pred(i, lambda m, p, x: sympy.exp(m) * sympy.exp(p * x), 'm and p swapped')


def _change_pred(i, test, why):
    want = change_want(i)
    return [Pred(lambda opt: _safe(lambda: test(change_of(opt.raw), want)), why)]


@slip('k67.change_speed', 'm67_em3_change')
def _change_speed(i):
    # the right direction with the speeds the other way round
    flip = {'faster': 'slower', 'slower': 'faster'}
    return _change_pred(i, lambda got, want: got[0] == want[0] and got[1] == tuple(flip[s] for s in want[1]),
                        'faster and slower swapped')


@slip('k67.change_direction', 'm67_em3_change')
def _change_direction(i):
    return _change_pred(i, lambda got, want: got[0] != want[0], 'up and down swapped')


@slip('k67.logistic_switch', 'm67_em3_change')
def _change_switch(i):
    # one speed for all t where the model switches
    return _change_pred(i, lambda got, want: got[0] == want[0] and len(want[1]) == 2 and len(got[1]) == 1,
                        'no switch')


@slip('k67.estimate_side', 'm67_aa_over_under')
def _ou_side(i):
    side, _ = over_under_h(i)
    return [Pred(lambda opt: _safe(lambda: ou_of(opt.raw)[0] != side), 'the other side')]


@slip('k67.narrower_strips', 'm67_aa_over_under')
def _ou_narrow(i):
    side, effect = over_under_h(i)
    return [Pred(lambda opt: _safe(lambda: ou_of(opt.raw) == (side, 'further' if effect == 'closer' else 'closer')),
                 'narrower strips the wrong way')]


def _setup_ends(i):
    """The region's ends, the meeting points (or zeros of f), and whether there is a second graph."""
    f = read_value(i['fn'])
    if i.get('gn'):
        g = read_value(i['gn'])
        xs = sorted((z for z in sympy.solve(sympy.Eq(f, g), X) if z.is_real), key=float)
        return (xs[0], xs[-1]), xs, True
    zs = sorted((z for z in sympy.solve(f, X) if z.is_real), key=float)
    lo, hi = _fr(i['lo']), _fr(i['hi'])
    return (sympy.Rational(lo.numerator, lo.denominator), sympy.Rational(hi.numerator, hi.denominator)), zs, False


def _setup_pred(i, wants, why):
    return [Pred(lambda opt, ws=tuple(wants): _safe(lambda: integral_option(opt.raw) in ws), why)]


@slip('k67.area_signed', 'm67_in3_gdc_setup')
def _setup_signed(i):
    (lo, hi), _, two = _setup_ends(i)
    return _setup_pred(i, [(lo, hi, 'f(x)-g(x)' if two else 'f(x)')], 'no absolute value')


@slip('k67.area_wrong_ends', 'm67_in3_gdc_setup')
def _setup_ends_wrong(i):
    (lo, hi), pts, two = _setup_ends(i)
    if two:
        return _setup_pred(i, [(sympy.Integer(0), hi, '|f(x)-g(x)|')], 'from 0')
    return _setup_pred(i, [(pts[0], pts[-1], '|f(x)|')], 'between the zeros of f')


@slip('k67.area_part_missed', 'm67_in3_gdc_setup')
def _setup_part(i):
    (lo, hi), pts, two = _setup_ends(i)
    if two:
        return _setup_pred(i, [(pts[0], pts[1], '|f(x)-g(x)|')] if len(pts) > 2 else [], 'one of the two parts')
    inside = [z for z in pts if lo < z < hi]
    return _setup_pred(i, [(lo, inside[0], 'f(x)')] if inside else [], 'up to the zero only')


@slip('k67.area_one_graph', 'm67_in3_gdc_setup')
def _setup_one_graph(i):
    (lo, hi), _, two = _setup_ends(i)
    return _setup_pred(i, [(lo, hi, '|f(x)|')] if two else [], 'one graph only')


# ---------------------------------------------------------------------------------------------------------------------
# Phase 3b: 3P statistics (the normal fit rule, the area for the inverse normal, decisions, errors, tests on a mean)
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_3p_stats import (  # noqa: E402
    binomial_of, decision_of, decision_want, error_kind, error_of, mean_decision_want,
)


@slip('k67.normal_fit_np', 'm67_c3_fits')
def _fit_np(i):
    return [Pred(lambda opt: _safe(lambda: (lambda n, p: n * p < 5)(*binomial_of(opt.raw))), 'np below 5')]


@slip('k67.normal_fit_nq', 'm67_c3_fits')
def _fit_nq(i):
    return [Pred(lambda opt: _safe(lambda: (lambda n, p: n * (1 - p) < 5)(*binomial_of(opt.raw))), 'n(1 - p) below 5')]


def _area_pred(values, why):
    def test(opt):
        try:
            return _fr(_plain_text(opt.raw).strip()) in values
        except (ValueError, ZeroDivisionError, TypeError):
            return False
    return [Pred(test, why)]


def _area_p(i):
    return _fr(i['p']) if i.get('p') is not None else _fr(i['pct']) / 100


@slip('k67.inverse_area_left', 'm67_c3_inverse_area')
def _area_left(i):
    return _area_pred({1 - _area_p(i)}, '1 - p for an area already to the left')


@slip('k67.area_halved', 'm67_c3_inverse_area')
def _area_halved(i):
    p = _area_p(i)
    return _area_pred({p / 2, (1 + p) / 2, 1 - p / 2}, 'halved for a one-sided area')


@slip('k67.inverse_area_above', 'm67_c3_inverse_area')
def _area_above(i):
    return _area_pred({_area_p(i)}, 'the area to the right')


@slip('k67.middle_not_halved', 'm67_c3_inverse_area')
def _area_middle_p(i):
    return _area_pred({_area_p(i)}, 'p itself')


@slip('k67.middle_lower_end', 'm67_c3_inverse_area')
def _area_middle_lower(i):
    return _area_pred({(1 - _area_p(i)) / 2}, 'the lower end')


@slip('k67.middle_area_outside', 'm67_c3_inverse_area')
def _area_middle_outside(i):
    return _area_pred({1 - _area_p(i)}, 'the area outside')


def _dec_pred(want, why):
    return [Pred(lambda opt: _safe(lambda: decision_of(opt.raw) == want), why)]


@slip('k67.decision_reversed', 'm67_h3_decision')
def _hd_reversed(i):
    d = decision_want(i)
    return _dec_pred(('accept' if d == 'reject' else 'reject', False), 'the other decision')


@slip('k67.two_tailed_not_doubled', 'm67_h3_decision')
def _hd_not_doubled(i):
    return _dec_pred((decision_want(i, double=False), False), 'the tail not doubled')


@slip('k67.h0_proved_true', 'm67_h3_decision')
def _hd_proved(i):
    return _dec_pred(('accept', True), 'H0 proved')


@slip('k67.test_proves', 'm67_h3_decision')
def _hd_proves(i):
    return _dec_pred(('reject', True), 'H0 disproved')


def _err_pred(test, why):
    return [Pred(lambda opt: _safe(lambda: test(error_of(opt.raw))), why)]


@slip('k67.error_types_swapped', 'm67_te_which')
def _err_swapped(i):
    k = error_kind(i)
    return _err_pred(lambda got: k and got == 3 - k, 'type 1 and type 2 swapped')


@slip('k67.error_missed', 'm67_te_which')
def _err_missed(i):
    k = error_kind(i)
    return _err_pred(lambda got: k and got == 0, 'no error seen')


@slip('k67.error_when_right', 'm67_te_which')
def _err_when_right(i):
    k = error_kind(i)
    return _err_pred(lambda got: not k and got in (1, 2), 'an error when the decision is right')


@slip('k67.decision_reversed', 'm67_te_mean_decision')
def _tm_reversed(i):
    decision, evidence, direction, _ = mean_decision_want(i)
    flipped = 'accept' if decision == 'reject' else 'reject'
    return [_reads_as(conclusion_of, (flipped, not evidence, direction, False), 'the other decision')]


@slip('k67.h0_proved_true', 'm67_te_mean_decision')
def _tm_proved(i):
    return [_reads_as(conclusion_of, ('accept', None, None, True), 'H0 taken as shown true')]


@slip('k67.conclusion_direction', 'm67_te_mean_decision')
def _tm_direction(i):
    decision, evidence, direction, _ = mean_decision_want(i)
    other = 'lower' if direction == 'higher' else 'higher'
    return [_reads_as(conclusion_of, (decision, evidence, other, False), 'the other direction')]
