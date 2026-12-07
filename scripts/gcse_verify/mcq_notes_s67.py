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
    wins = {'lin_over_geo': 'oo', 'geo_over_lin': '0', 'lin_times_small_geo': 'oo', 'quad_over_geo': 'oo'}[i['form']]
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


@slip('k67.bounds_ends_only', 'm67_di_bounds')
def _bounds_ends(i):
    # the values at the two ends taken as the least and greatest values
    from .solvers_eursc_maths67 import X
    a, b, h, k = (sympy.Rational(str(i[n])) for n in ('a', 'b', 'h', 'k'))
    f = (X - h) ** 2 + k
    lo, hi = sorted((f.subs(X, a), f.subs(X, b)))
    return _pair_is(lo * (b - a), hi * (b - a), 'the values at the ends only')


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


@slip('k67.graph_sign', 'm67_tr_graph_match')
def _wave_sign(i):
    return [_wave_is(-int(i['lam']), i['fn'], i['a'], i['c'], 'the sign of the factor')]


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
@slip('k67.directions_not_multiples', 'm67_l3_collinear')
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
@slip('k67.normals_not_multiples', 'm67_pl_relation')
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
@slip('k67.rect_side', 'm67_aa_over_under')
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
@slip('k67.area_between_order', 'm67_in3_gdc_setup')
def _setup_signed(i):
    (lo, hi), _, two = _setup_ends(i)
    return _setup_pred(i, [(lo, hi, 'f(x)-g(x)' if two else 'f(x)')], 'no absolute value')


@slip('k67.area_wrong_ends', 'm67_in3_gdc_setup')
@slip('k67.area_given_ends', 'm67_in3_gdc_setup')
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


# ---------------------------------------------------------------------------------------------------------------------
# S6 5P (Phase 4a): 5p_sequences
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_s6_algebra import mono_word  # noqa: E402

_MONO_WORDS = ('Increasing', 'Decreasing', 'Neither increasing nor decreasing')


def _mono(i, slip):
    right = mono_word(i['form'], i['p'], i['q'], i['start'])
    return [] if slip == right else [_is(slip)]


@slip('k67.mono_minus_fraction', 'm67_s6_monotone')
def _mono_minus_fraction(i):
    # a − b/(n + 1) read as decreasing: the fraction shrinks, but it is subtracted
    return _mono(i, 'Decreasing') if i['form'] == 'minus_frac' else []


@slip('k67.mono_plus_fraction', 'm67_s6_monotone')
def _mono_plus_fraction(i):
    return _mono(i, 'Increasing') if i['form'] == 'plus_frac' else []


@slip('k67.mono_every_n', 'm67_s6_monotone')
def _mono_every_n(i):
    # u(n+1) − u(n) = 2n + 1 − p judged from large n only
    return _mono(i, 'Increasing') if i['form'] == 'quad' else []


@slip('k67.mono_ratio', 'm67_s6_monotone')
def _mono_ratio(i):
    # the ratio compared the wrong way round with 1: the other monotone word
    if i['form'] not in ('n_over_q', 'q_over_n'):
        return []
    right = mono_word(i['form'], i['p'], i['q'], i['start'])
    return [_is('Increasing' if right == 'Decreasing' else 'Decreasing')]


# ---------------------------------------------------------------------------------------------------------------------
# S6 5P (Phase 4a): functions
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_s6_functions import (  # noqa: E402
    combine_parity as s6_combine_parity, decompose_pair as s6_decompose_pair, describe_stretch as s6_describe_stretch, monotone_on_domain as s6_monotone_on_domain,
    option_fn as s6_option_fn, parity6 as s6_parity6, relation_kind as s6_relation_kind, self_inverse as s6_self_inverse,
)


def _pred(fn, why):
    def test(opt):
        try:
            return bool(fn(opt.raw))
        except Exception:  # noqa: BLE001 - an option the reader cannot read is not the slip
            return False
    return [Pred(test, why)]


@slip('k67.func_x_twice', 'm67_s6_is_function')
def _func_x_twice(i):
    return _pred(lambda t: s6_relation_kind(t) == 'x_twice', 'a list with an x twice')


@slip('k67.func_two_y', 'm67_s6_is_function')
def _func_two_y(i):
    return _pred(lambda t: s6_relation_kind(t) == 'two_y', 'an equation where one x gives two y')


@slip('k67.func_vertical_line', 'm67_s6_is_function')
def _func_vertical_line(i):
    from .solvers_eursc67_s6_functions import graph_relation
    return _pred(lambda t: graph_relation(t, i) is not None and s6_relation_kind(graph_relation(t, i)) == 'two_y',
                 'a graph that a vertical line meets twice')


def _s6_parity_slip(i, note):
    right = s6_parity6(i['fn'], i.get('lo'), i.get('hi'))
    plain = s6_parity6(i['fn'])
    if note == 'k67.parity_domain':
        return [] if 'lo' not in i or plain == right else [_is(plain)]
    if note == 'k67.parity_product':
        return [_is('Even' if right == 'Odd' else 'Odd')] if right != 'Neither' else []
    if note == 'k67.parity_constant':
        return [_is('Odd')] if right == 'Neither' else []
    return [_is('Even')] if right == 'Neither' else []


@slip('k67.parity_product', 'm67_s6_parity')
def _s6_parity_product(i):
    return _s6_parity_slip(i, 'k67.parity_product')


@slip('k67.parity_constant', 'm67_s6_parity')
def _s6_parity_constant(i):
    return _s6_parity_slip(i, 'k67.parity_constant')


@slip('k67.parity_mixed', 'm67_s6_parity')
def _s6_parity_mixed(i):
    return _s6_parity_slip(i, 'k67.parity_mixed')


@slip('k67.parity_domain', 'm67_s6_parity')
def _s6_parity_domain(i):
    # the formula's parity, read without checking that the domain is symmetric
    return _s6_parity_slip(i, 'k67.parity_domain')


@slip('k67.parity_product', 'm67_s6_combine_parity')
@slip('k67.parity_product_h', 'm67_s6_combine_parity')
def _s6_combine_product(i):
    # even × odd taken as even, or odd × odd taken as odd: the other of Even and Odd
    right = s6_combine_parity(i)
    return [_is('Even' if right == 'Odd' else 'Odd')] if right != 'Neither' else []


@slip('k67.parity_mixed', 'm67_s6_combine_parity')
@slip('k67.parity_mixed_h', 'm67_s6_combine_parity')
def _s6_combine_mixed(i):
    return [_is('Even')] if s6_combine_parity(i) == 'Neither' else []


@slip('k67.decompose_swapped', 'm67_s6_decompose')
def _decompose_swapped(i):
    h = read_value(i['fn'])

    def test(t):
        g, f = s6_decompose_pair(t)
        return same_function(g.subs(X, f), h) and not same_function(f.subs(X, g), h)
    return _pred(test, 'g(f(x)) = h')


@slip('k67.decompose_bracket', 'm67_s6_decompose')
@slip('k67.decompose_outer', 'm67_s6_decompose')
def _decompose_wrong(i):
    h = read_value(i['fn'])

    def test(t):
        g, f = s6_decompose_pair(t)
        return not same_function(f.subs(X, g), h)
    return _pred(test, 'a pair that does not compose to h')


@slip('k67.inverse_not_monotonic', 'm67_s6_has_inverse')
def _has_inverse_turns(i):
    return _pred(lambda t: not s6_monotone_on_domain(s6_option_fn(t)) and 'sin' not in t and 'cos' not in t,
                 'a function that turns')


@slip('k67.inverse_periodic', 'm67_s6_has_inverse')
def _has_inverse_periodic(i):
    return _pred(lambda t: ('sin' in t or 'cos' in t) and not s6_monotone_on_domain(s6_option_fn(t)), 'a periodic function')


@slip('k67.self_inverse_ff', 'm67_s6_self_inverse')
def _self_inverse_ff(i):
    return _pred(lambda t: not s6_self_inverse(s6_option_fn(t)), 'f(f(x)) is not x')


@slip('k67.stretch_direction', 'm67_s6_stretch')
def _stretch_direction(i):
    from fractions import Fraction as _F
    k = _F(i['k'])
    other = 'in' if i['where'] == 'out' else 'out'
    shown = s6_describe_stretch(other, k if i['where'] == 'out' else 1 / k)
    return [Pred(lambda o, w=shown: core_norm(o.raw) == core_norm(w), shown)]


@slip('k67.stretch_factor_inverse', 'm67_s6_stretch')
def _stretch_factor(i):
    from fractions import Fraction as _F
    shown = s6_describe_stretch(i['where'], 1 / _F(i['k']))
    return [Pred(lambda o, w=shown: core_norm(o.raw) == core_norm(w), shown)]


@slip('k67.reflect_axis', 'm67_s6_stretch')
def _stretch_axis(i):
    from fractions import Fraction as _F
    shown = s6_describe_stretch(i['where'], _F(i['k']))
    flip = shown.replace('x-axis', 'TMP').replace('y-axis', 'x-axis').replace('TMP', 'y-axis')
    return [Pred(lambda o, w=flip: core_norm(o.raw) == core_norm(w), flip)] if flip != shown else []


def core_norm(t):
    from .core import norm_text
    return norm_text(t)


# ---------------------------------------------------------------------------------------------------------------------
# S6 5P (Phase 4a): calculus
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_s6_calculus import (  # noqa: E402
    exp_drawn as s6_exp_drawn, from_fprime_answer as s6_from_fprime_answer, limit_method as s6_limit_method,
    nature_word as s6_nature_word, option_curve as s6_option_curve, option_x as s6_option_x, which_rule as s6_which_rule,
)


def _not_word(right):
    return [Pred(lambda o, w=right: core_norm(o.raw) != core_norm(w), f'not {right}')]


@slip('k67.limit_method_check', 'm67_s6_lim_method')
def _s6_lim_method(i):
    return _not_word(s6_limit_method(i))


@slip('k67.rule_last_operation', 'm67_s6_which_rule')
def _s6_which_rule(i):
    return _not_word(s6_which_rule(i['fn']))


def _panel_of(i, text):
    t = core_norm(text)
    for n in range(4):
        if t == core_norm(f'Graph {n + 1}'):
            return read_value(i[f'p{n}'])
    return None


def _s6_fprime_parts(i):
    from fractions import Fraction as _F
    k, r = (sympy.Rational(str(_F(i[n]))) for n in ('k', 'r'))
    fp = k * (X - r) * (X - sympy.Rational(str(_F(i['s'])))) if 's' in i else k * (X - r)
    g = sympy.integrate(fp, X)
    return fp, g - g.subs(X, 0) + sympy.Rational(str(_F(i['c'])))


@slip('k67.fprime_sign', 'm67_s6_read_fprime')
def _s6_fprime_sign(i):
    fp, _f = _s6_fprime_parts(i)
    return _pred(lambda t: same_function(_panel_of(i, t), -fp), 'the graph of −f′')


@slip('k67.fprime_zeros', 'm67_s6_read_fprime')
def _s6_fprime_zeros(i):
    fp, _f = _s6_fprime_parts(i)

    def test(t):
        g = _panel_of(i, t)
        if g is None or not g.is_polynomial(X) or sympy.degree(g, X) != sympy.degree(fp, X):
            return False
        return not same_function(g, fp) and not same_function(g, -fp) and \
            set(sympy.solve(g, X)) != set(sympy.solve(fp, X))
    return _pred(test, 'a curve like f′ with other zeros')


@slip('k67.fprime_is_f', 'm67_s6_read_fprime')
def _s6_fprime_is_f(i):
    _fp, f = _s6_fprime_parts(i)
    return _pred(lambda t: same_function(_panel_of(i, t), f), 'the graph of f')


@slip('k67.nature_fpp_sign', 'm67_s6_nature')
def _s6_nature_sign(i):
    right = s6_nature_word(i['fn'], i['c'])
    other = {'A local maximum': 'A local minimum', 'A local minimum': 'A local maximum'}.get(right)
    return [_is(other)] if other else []


@slip('k67.nature_fpp_zero', 'm67_s6_nature')
def _s6_nature_zero(i):
    from fractions import Fraction as _F
    f = read_value(i['fn'])
    c = sympy.Rational(str(_F(i['c'])))
    if sympy.diff(f, X, 2).subs(X, c) != 0:
        return []
    return _not_word(s6_nature_word(i['fn'], i['c']))


@slip('k67.fprime_max_min_swapped', 'm67_s6_from_fprime')
def _s6_fprime_swapped(i):
    right = s6_from_fprime_answer(i)
    zeros = {f"x = {v}" for v in (i['r'], i['s'])}
    return [Pred(lambda o, w=right, z=zeros: s6_option_x(o.raw) in {core_norm(v) for v in z} and
                 s6_option_x(o.raw) != core_norm(w), 'the other zero of f′')]


@slip('k67.fprime_turning_is_inflexion', 'm67_s6_from_fprime')
def _s6_fprime_turning(i):
    from fractions import Fraction as _F
    m = (_F(i['r']) + _F(i['s'])) / 2
    shown = f'x = {m.numerator}' if m.denominator == 1 else f'x = {m}'
    return [Pred(lambda o, w=shown: s6_option_x(o.raw) == core_norm(w), 'where f′ turns')]


def _exp_parts(g):
    """(increasing?, the level as x → −∞ or +∞ where g levels off, g(1) − that level)."""
    up = bool(g.subs(X, 1) > g.subs(X, 0))
    # far out on the side where aˣ tends to 0 (SymPy 1.14 gets lim 3ˣ at −∞ wrong, so read it at x = ∓40)
    level = round(float(g.subs(X, -40 if up else 40)) * 2) / 2
    return up, level, float(g.subs(X, 1)) - level


@slip('k67.exp_increasing', 'm67_s6_exp_graph')
def _s6_exp_up(i):
    up, _l, _v = _exp_parts(s6_exp_drawn(i))
    return _pred(lambda t: _exp_parts(s6_option_curve(t))[0] != up, 'the other direction')


@slip('k67.exp_point_1', 'm67_s6_exp_graph')
def _s6_exp_point(i):
    up, level, v1 = _exp_parts(s6_exp_drawn(i))

    def test(t):
        u, lv, w = _exp_parts(s6_option_curve(t))
        return u == up and lv == level and abs(w - v1) > 1e-9
    return _pred(test, 'another base')


@slip('k67.exp_asymptote', 'm67_s6_exp_graph')
def _s6_exp_asym(i):
    up, level, _v = _exp_parts(s6_exp_drawn(i))

    def test(t):
        u, lv, _w = _exp_parts(s6_option_curve(t))
        return u == up and lv != level
    return _pred(test, 'another asymptote')


# ---------------------------------------------------------------------------------------------------------------------
# S6 5P (Phase 4a): geometry in the plane
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_s6_geometry import (  # noqa: E402
    circle_word as s6_circle_word, collide_word as s6_collide_word, concurrent_word as s6_concurrent_word,
    inside_word as s6_inside_word, par_perp_word as s6_par_perp_word, position_word as s6_position_word,
)


@slip('k67.circle_sign_k', 'm67_s6_circle_or_not')
def _s6_circle_sign(i):
    return [_is('A circle')] if s6_circle_word(i) != 'A circle' else []


@slip('k67.inside_compare_r', 'm67_s6_inside')
def _s6_inside_r(i):
    w = s6_inside_word(i, compare_r=True)
    return [_is(w)] if w != s6_inside_word(i) else []


@slip('k67.inside_sign_general', 'm67_s6_inside')
def _s6_inside_general(i):
    w = s6_inside_word(i)
    other = {'Inside the circle': 'Outside the circle', 'Outside the circle': 'Inside the circle'}.get(w)
    return [_is(other)] if other and i.get('form') == 'general' else []


@slip('k67.lines_check_c', 'm67_s6_position')
def _s6_lines_c(i):
    right = s6_position_word(i)
    other = {'They are parallel (no common point)': 'They are the same line',
             'They are the same line': 'They are parallel (no common point)'}.get(right)
    return [_is(other)] if other else []


@slip('k67.concurrent_check_third', 'm67_s6_concurrent')
def _s6_concurrent(i):
    right = s6_concurrent_word(i)
    other = {'They form a triangle': 'They are concurrent (they meet at one point)',
             'They are concurrent (they meet at one point)': 'They form a triangle'}.get(right)
    return [_is(other)] if other else []


@slip('k67.direction_vs_normal', 'm67_s6_par_perp')
def _s6_direction_vs_normal(i):
    if i.get('form') != 'mixed':
        return []
    other = {'Parallel': 'Perpendicular', 'Perpendicular': 'Parallel'}.get(s6_par_perp_word(i))
    return [_is(other)] if other else []


@slip('k67.perp_negative_slope', 'm67_s6_par_perp')
def _s6_perp_negative(i):
    from fractions import Fraction as _F
    a1, b1, a2, b2 = (_F(i[n]) for n in ('a1', 'b1', 'a2', 'b2'))
    if s6_par_perp_word(i) != 'Neither' or not b1 or not b2 or -a1 / b1 != a2 / b2:
        return []
    return [_is('Perpendicular')]


@slip('k67.collide_delay', 'm67_s6_collide')
def _s6_collide_delay(i):
    if not i.get('delay'):
        return []
    from .solvers_eursc67_s6_geometry import collide_word
    w = collide_word(i, ignore_delay=True)
    return [_is(w)] if w != collide_word(i) else []


@slip('k67.collide_same_time', 'm67_s6_collide')
def _s6_collide(i):
    return [_is('They collide')] if s6_collide_word(i) == 'Their paths cross, but they do not collide' else []


# ---------------------------------------------------------------------------------------------------------------------
# S6 5P (Phase 4a): counting and probability
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_s6_probability import gap_ok as s6_gap_ok, independent_word as s6_independent_word  # noqa: E402


@slip('k67.factorial_step', 'm67_s6_factorial_proof')
def _s6_factorial_step(i):
    return [Pred(lambda o: not s6_gap_ok(o.raw), 'a step that is not equal')]


@slip('k67.independent_product', 'm67_s6_independent')
def _s6_independent(i):
    right = s6_independent_word(i)
    return [_is('Not independent' if right == 'Independent' else 'Independent')]



# ---------------------------------------------------------------------------------------------------------------------
# S6 5P second wave (Phase 4b): complex numbers and sequences
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_s6_algebra import (  # noqa: E402
    option_is as s6_option_is, osc_answer as s6_osc_answer, panel_points as s6_panel_points,
    rule_of_option as s6_rule_of_option, seq_rule_value as s6_seq_rule_value,
)


def _cz(i):
    from fractions import Fraction as _F
    return _F(i['a']), _F(i['b'])


@slip('k67.conj_real_negated', 'm67_s6_conj_mcq')
def _s6_conj_real(i):
    a, b = _cz(i)
    return _pred(s6_option_is(-a + b * sympy.I), '−a + bi') if i['form'] == 'conj' else []


@slip('k67.conj_both_negated', 'm67_s6_conj_mcq')
def _s6_conj_both(i):
    a, b = _cz(i)
    return _pred(s6_option_is(-a - b * sympy.I), '−a − bi') if i['form'] == 'conj' else []


@slip('k67.conj_swapped', 'm67_s6_conj_mcq')
def _s6_conj_swapped(i):
    a, b = _cz(i)
    return _pred(s6_option_is(b + a * sympy.I), 'b + ai') if i['form'] == 'conj' else []


@slip('k67.inverse_parts', 'm67_s6_conj_mcq')
def _s6_inv_parts(i):
    a, b = _cz(i)
    return _pred(s6_option_is(sympy.Rational(1) / a + 1 / (b * sympy.I)), '1/a + 1/(bi)') if i['form'] == 'inv' else []


@slip('k67.inverse_no_division', 'm67_s6_conj_mcq')
def _s6_inv_no_division(i):
    a, b = _cz(i)
    return _pred(s6_option_is(a - b * sympy.I), 'z̄ not divided') if i['form'] == 'inv' else []


@slip('k67.inverse_conj_sign', 'm67_s6_conj_mcq')
def _s6_inv_conj_sign(i):
    a, b = _cz(i)
    return _pred(s6_option_is((a + b * sympy.I) / (a * a + b * b)), 'z/(zz̄)') if i['form'] == 'inv' else []


def _rule_values(text, start, count):
    f = s6_rule_of_option(text)
    return [f(n) for n in range(start, start + count)]


def _given_terms(i, count):
    from fractions import Fraction as _F
    return [_F(i[f't{k}']) for k in range(count)]


@slip('k67.seq_rule_first_terms', 'm67_s6_find_rule')
def _s6_rule_first(i):
    t, st = _given_terms(i, 4), int(i['start'])
    return _pred(lambda raw: (lambda v: v[0] == t[0] and v != t)(_rule_values(raw, st, 4)), 'the first term only')


@slip('k67.seq_rule_index', 'm67_s6_find_rule')
def _s6_rule_index(i):
    t, st = _given_terms(i, 4), int(i['start'])
    return _pred(lambda raw: _rule_values(raw, st, 3) == t[1:], 'the terms one index out')


def _graph_want(i):
    return [s6_seq_rule_value(i, n) for n in range(5)]


@slip('k67.seq_rule_first_terms', 'm67_s6_seq_graph')
def _s6_graph_first(i):
    want = _graph_want(i)
    return _pred(lambda raw: (lambda v: v is not None and v[0] == want[0] and v != want)(s6_panel_points(i, raw)),
                 'the first point only')


@slip('k67.seq_rule_index', 'm67_s6_seq_graph')
def _s6_graph_index(i):
    want = _graph_want(i)
    return _pred(lambda raw: (lambda v: v is not None and v[:4] == want[1:])(s6_panel_points(i, raw)),
                 'the points one index out')


@slip('k67.oscillate_converges', 'm67_s6_oscillating')
def _s6_osc_converges(i):
    if s6_osc_answer(i['form'], i.get('a'), i.get('c')) != 'It has no limit':
        return []
    return _pred(lambda raw: core_norm(raw).startswith(core_norm('It converges')), 'a limit for an oscillation')


@slip('k67.oscillate_shrinks', 'm67_s6_oscillating')
def _s6_osc_shrinks(i):
    if 'alt' not in i['form'] or s6_osc_answer(i['form'], i.get('a'), i.get('c')) == 'It has no limit':
        return []
    return [_is('It has no limit')]


@slip('k67.seqlim_constants', 'm67_s6_oscillating')
def _s6_osc_constants(i):
    from fractions import Fraction as _F
    if i['form'] != 'frac':
        return []
    return [_is(f"It converges to {_F(1) / _F(i['c'])}")]


# ---------------------------------------------------------------------------------------------------------------------
# S6 5P second wave (Phase 4b): functions
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_s6_functions import (  # noqa: E402
    asymptote_pair as s6_asymptote_pair, asymptotes_of as s6_asymptotes_of, combo_of_option as s6_combo_of_option,
    graph_number as s6_graph_number, panel_fn as s6_panel_fn, symmetric_elsewhere as s6_symmetric_elsewhere,
    transformed as s6_transformed,
)


def _panel_parity(i, raw):
    k = s6_graph_number(raw)
    return None if k is None else s6_parity6(i[f'p{k}'])


@slip('k67.parity_graph_odd', 'm67_s6_parity_graph')
def _s6_pg_odd(i):
    return _pred(lambda raw: _panel_parity(i, raw) == 'Odd', 'an odd graph') if i['want'] == 'Even' else []


@slip('k67.parity_graph_even', 'm67_s6_parity_graph')
def _s6_pg_even(i):
    return _pred(lambda raw: _panel_parity(i, raw) == 'Even', 'an even graph') if i['want'] == 'Odd' else []


@slip('k67.parity_graph_shifted', 'm67_s6_parity_graph')
def _s6_pg_shifted(i):
    return _pred(lambda raw: _panel_parity(i, raw) == 'Neither' and s6_symmetric_elsewhere(s6_panel_fn(i, raw)),
                 'symmetric in another line or point')


@slip('k67.compose_order', 'm67_s6_order')
def _s6_order_swapped(i):
    from .solvers_eursc67_s6_functions import combo_value as _cv
    h = read_value(i['h_fn'])
    right = 'fg' if same_function(_cv(i, 'fg'), h) else 'gf'
    return _pred(lambda raw: s6_combo_of_option(raw) == ('gf' if right == 'fg' else 'fg'), 'the other order')


@slip('k67.compose_product', 'm67_s6_order')
def _s6_order_product(i):
    return _pred(lambda raw: s6_combo_of_option(raw) == 'prod', 'the product')


def _is_panel(i, kind, k=None, k2=None):
    targets = [s6_transformed(i['base'], kind, k)] + ([s6_transformed(i['base'], kind, k2)] if k2 is not None else [])

    def fn(raw):
        g = s6_panel_fn(i, raw)
        return g is not None and any(same_function(g, t) for t in targets)
    return fn


def _neg(k):
    from fractions import Fraction as _F
    return str(-_F(k))


def _inv(k):
    from fractions import Fraction as _F
    return str(1 / _F(k))


@slip('k67.translate_inside_sign', 'm67_s6_which_graph')
def _s6_wg_inside_sign(i):
    return _pred(_is_panel(i, 'shift_x', _neg(i['k'])), 'f(x + k)') if i['kind'] == 'shift_x' else []


@slip('k67.transform_inside_outside', 'm67_s6_which_graph')
def _s6_wg_inside_outside(i):
    if i['kind'] == 'shift_x':
        return _pred(_is_panel(i, 'shift_y', i['k']), 'f(x) + k')
    if i['kind'] == 'shift_y':
        return _pred(_is_panel(i, 'shift_x', i['k'], _neg(i['k'])), 'f(x ∓ k)')
    return []


@slip('k67.stretch_direction', 'm67_s6_which_graph')
def _s6_wg_stretch_dir(i):
    if i['kind'] == 'stretch_y':
        return _pred(_is_panel(i, 'stretch_x', i['k']), 'f(kx)')
    if i['kind'] == 'stretch_x':
        return _pred(_is_panel(i, 'stretch_y', i['k']), 'k f(x)')
    return []


@slip('k67.stretch_as_shift', 'm67_s6_which_graph')
def _s6_wg_stretch_shift(i):
    return _pred(_is_panel(i, 'shift_y', i['k']), 'f(x) + k') if i['kind'] == 'stretch_y' else []


@slip('k67.stretch_factor_inverse', 'm67_s6_which_graph')
def _s6_wg_stretch_inverse(i):
    return _pred(_is_panel(i, 'stretch_x', _inv(i['k'])), 'f(x/k)') if i['kind'] == 'stretch_x' else []


@slip('k67.reflect_axis', 'm67_s6_which_graph')
def _s6_wg_reflect(i):
    if i['kind'] == 'reflect_x':
        return _pred(_is_panel(i, 'reflect_y'), 'f(−x)')
    if i['kind'] == 'reflect_y':
        return _pred(_is_panel(i, 'reflect_x'), '−f(x)')
    return []


def _asym_is(i, fn):
    def test(raw):
        x0, y0 = s6_asymptote_pair(raw)
        v, hz = s6_asymptotes_of(i)
        want_x, want_y = fn(v, hz)
        return same(x0, want_x) and same(y0, want_y)
    return test


@slip('k67.asym_v_sign', 'm67_s6_asymptotes_mcq')
def _s6_am_sign(i):
    return _pred(_asym_is(i, lambda v, hz: (-v, hz)), 'x = d/c')


@slip('k67.asym_swapped', 'm67_s6_asymptotes_mcq')
def _s6_am_swapped(i):
    return _pred(_asym_is(i, lambda v, hz: (hz, v)), 'the two swapped')


@slip('k67.asym_h_constants', 'm67_s6_asymptotes_mcq')
def _s6_am_constants(i):
    return _pred(_asym_is(i, lambda v, hz: (v, sympy.Rational(int(i['b']), int(i['d'])))), 'y = b/d')


# ---------------------------------------------------------------------------------------------------------------------
# S6 5P second wave (Phase 4b): geometry
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_s6_geometry import (  # noqa: E402
    collinear_test as s6_collinear_test, normal_test as s6_normal_test, on_both as s6_on_both,
    on_line as s6_on_line, option_point as s6_option_point, side_word as s6_side_word,
)


def _cross2(u, v):
    return u[0] * v[1] - u[1] * v[0]


@slip('k67.collinear_swapped', 'm67_s6_collinear')
def _s6_col_swapped(i):
    return _pred(s6_collinear_test(i, lambda ab, ac: _cross2(ab, (ac[1], ac[0])) == 0), 'AC with x and y swapped')


@slip('k67.collinear_sign', 'm67_s6_collinear')
def _s6_col_sign(i):
    return _pred(s6_collinear_test(i, lambda ab, ac: _cross2(ab, (ac[0], -ac[1])) == 0), 'AC with a sign changed')


@slip('k67.collinear_one_coordinate', 'm67_s6_collinear')
def _s6_col_one(i):
    return _pred(s6_collinear_test(i, lambda ab, ac: ac[1] == ab[1] and ac[0] != ab[0] and ab[0] != 0
                                   and (ac[0] / ab[0]) != 1), 'only the x-step multiplied')


@slip('k67.on_line_swapped', 'm67_s6_on_line')
def _s6_on_line_swapped(i):
    return _pred(lambda raw: (lambda p: not s6_on_line(i, p) and s6_on_line(i, (p[1], p[0])))(s6_option_point(raw)),
                 '(y, x) is on the line')


@slip('k67.meet_swapped', 'm67_s6_check_point')
def _s6_check_swapped(i):
    return _pred(lambda raw: (lambda p: not all(s6_on_both(i, p)) and all(s6_on_both(i, (p[1], p[0]))))(
        s6_option_point(raw)), '(y, x) is the meeting point')


@slip('k67.check_one_line', 'm67_s6_check_point')
def _s6_check_one(i):
    return _pred(lambda raw: sum(s6_on_both(i, s6_option_point(raw))) == 1, 'on one line only')


@slip('k67.normal_is_direction', 'm67_s6_normal')
def _s6_normal_dir(i):
    return _pred(s6_normal_test(i, lambda a, b, v: v[0] * a + v[1] * b == 0 and any(v)), 'a direction vector')


@slip('k67.normal_sign', 'm67_s6_normal')
def _s6_normal_sign(i):
    return _pred(s6_normal_test(i, lambda a, b, v: _cross2((a, -b), v) == 0 and _cross2((a, b), v) != 0), '(a, −b)')


@slip('k67.normal_swapped', 'm67_s6_normal')
def _s6_normal_swapped(i):
    return _pred(s6_normal_test(i, lambda a, b, v: _cross2((b, a), v) == 0 and _cross2((a, b), v) != 0), '(b, a)')


@slip('k67.side_sign_c', 'm67_s6_side')
def _s6_side_c(i):
    wrong = s6_side_word(i, plus_c=True)
    return [_is(wrong)] if wrong != s6_side_word(i) else []


# ---------------------------------------------------------------------------------------------------------------------
# S6 3P (Phase 5): counting, probability and models
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_s6_3p_stats import (  # noqa: E402
    MODEL_WORDS as s63_MODEL_WORDS, better_answer as s63_better_answer, compare_answer as s63_compare_answer,
    model_of as s63_model_of,
)


@slip('k67.model_ratios', 'm67_s63_model_table')
def _s63_model_ratios(i):
    kind = s63_model_of([int(v) for v in str(i['xs']).split(',')], [int(v) for v in str(i['ys']).split(',')])
    return [_is(s63_MODEL_WORDS['quad'])] if kind == 'exp' else []


@slip('k67.compare_spread_for_mean', 'm67_s63_compare')
def _s63_compare_mean(i):
    if i['ask'] != 'better':
        return []
    wrong = s63_compare_answer(i, by='spread')
    return [_is(wrong)] if wrong != s63_compare_answer(i) else []


@slip('k67.compare_mean_for_spread', 'm67_s63_compare')
def _s63_compare_spread(i):
    if i['ask'] != 'safer':
        return []
    wrong = s63_compare_answer(i, by='mean')
    return [_is(wrong)] if wrong != s63_compare_answer(i) else []


def _s63_texts(i):
    what, unit, xunit, xname, p1 = i['what'], i['unit'], i['xunit'], i['xname'], i['p1']
    start = f'The {what} when {xname} = 0' + (f', in {unit}' if unit else '')
    rate = f'The change in the {what} per {xunit}' + (f', in {unit} per {xunit}' if unit else '')
    factor = f'Each {xunit} the {what} is multiplied by {p1}'
    return start, rate, factor


@slip('k67.meaning_slope_intercept', 'm67_s63_meaning')
def _s63_meaning_si(i):
    start, rate, factor = _s63_texts(i)
    if i['which'] == 'p1':
        return [_is(start)]
    return [_is(rate if i['form'] == 'lin' else factor)]


@slip('k67.meaning_factor_added', 'm67_s63_meaning')
def _s63_meaning_added(i):
    if i['form'] != 'exp' or i['which'] != 'p1':
        return []
    up = 'goes up' if float(i['p1']) > 1 else 'goes down'
    return [_is(f"Each {i['xunit']} the {i['what']} {up} by {i['p1']}")]


@slip('k67.meaning_percent', 'm67_s63_meaning')
def _s63_meaning_pct(i):
    if i['form'] != 'exp' or i['which'] != 'p1':
        return []
    return [_is(f"Each {i['xunit']} the {i['what']} changes by {abs(round(float(i['p1']) * 100))}%")]


@slip('k67.errors_cancel', 'm67_s63_better')
def _s63_errors_cancel(i):
    wrong = s63_better_answer(i, signed=True)
    return [_is(wrong)] if wrong != s63_better_answer(i) else []


# ---------------------------------------------------------------------------------------------------------------------
# S6 3P (Phase 5): functions and calculus
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_s6_3p_analysis import (  # noqa: E402
    METHOD_WORDS as s63_METHOD_WORDS, panel_label as s63_panel_label, wave_answer as s63_wave_answer,
)


def _s63_panel_is(i, label):
    return _pred(lambda raw: s63_panel_label(i, raw) == label, f'the graph of {label}')


@slip('k67.abs_inside', 'm67_s63_abs_graph')
def _s63_abs_inside(i):
    return _s63_panel_is(i, 'inside')


@slip('k67.abs_negated', 'm67_s63_abs_graph')
def _s63_abs_negated(i):
    return _s63_panel_is(i, 'neg_abs')


@slip('k67.abs_reflect_all', 'm67_s63_abs_graph')
def _s63_abs_reflect(i):
    return _s63_panel_is(i, 'neg')


def _s63_rate(i, value_only=False):
    from fractions import Fraction as _F
    val = _F(i['val'])
    if value_only:
        return f"At {i['xname']} = {i['at']}, the {i['what']} is {abs(val)} {i['unit']}"
    word = 'decreasing' if val > 0 else 'increasing'
    return f"At {i['xname']} = {i['at']}, the {i['what']} is {word} at {abs(val)} {i['unit']} per {i['xunit']}"


@slip('k67.rate_as_value', 'm67_s63_rate_meaning')
def _s63_rate_value(i):
    return [_is(_s63_rate(i, value_only=True))]


@slip('k67.rate_sign', 'm67_s63_rate_meaning')
def _s63_rate_sign(i):
    return [_is(_s63_rate(i))]


@slip('k67.method_ends_missed', 'm67_s63_method')
def _s63_method_ends(i):
    return [_is(s63_METHOD_WORDS['extrema'])] if i['qtype'] == 'ends' else []


def _s63_wave_text(amp, period):
    from fractions import Fraction as _F
    amp, period = _F(amp), _F(period)
    show = (lambda v: str(v.numerator) if v.denominator == 1 else str(float(v)))
    return f'Amplitude {show(amp)}, period {show(period)}'


@slip('k67.amplitude_full_range', 'm67_s63_wave')
def _s63_wave_full(i):
    from fractions import Fraction as _F
    return [_is(_s63_wave_text(_F(i['hi']) - _F(i['lo']), i['P']))]


@slip('k67.period_half_read', 'm67_s63_wave')
def _s63_wave_half(i):
    from fractions import Fraction as _F
    return [_is(_s63_wave_text((_F(i['hi']) - _F(i['lo'])) / 2, _F(i['P']) / 2))]
