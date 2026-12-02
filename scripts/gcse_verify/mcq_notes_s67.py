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
