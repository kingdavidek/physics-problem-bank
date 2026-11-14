"""Solvers for the Phase 4 multiple-choice kinds of docs/GCSE_MATHS_VARIETY.md (generators/gcse/maths_mcq_growth.py).

Each family recomputes the answer from the numbers the question prints (the inputs its generator records), written
from the maths. A column vector, a point or a text option is checked with a ``Pick`` test on the option text, so the
engine can confirm that the keyed option, and no other, is the recomputed answer.

Independence rule: this module recomputes answers from first principles.  It must not import any generator module
or helper (checked by the test); only the standard library and the sibling verification modules.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction

from .core import Approx, Pick
from .latex import plain
from .registry import fr, solver


def _text(t):
    return plain(str(t)).replace('−', '-').replace('−', '-').strip()


def _pair_pick(x, y, what):
    """A test for an option written "(x, y)": a column vector or a point."""
    want = (fr(x), fr(y))

    def test(text):
        m = re.fullmatch(r'\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)', _text(text))
        return bool(m) and (Fraction(int(m.group(1))), Fraction(int(m.group(2)))) == want
    return Pick(test, f'the {what} ({want[0]}, {want[1]})')


# ─────────────────────────────────────────────────────────────────────────────
# Vectors and points
# ─────────────────────────────────────────────────────────────────────────────

@solver('vec_sub_options')
def _vec_sub_options(ax, ay, bx, by):
    """a - b, column by column."""
    return [_pair_pick(fr(ax) - fr(bx), fr(ay) - fr(by), 'column')]


@solver('vec_ab_options')
def _vec_ab_options(ax, ay, bx, by):
    """The vector from the point A to the point B: B's coordinates take away A's."""
    return [_pair_pick(fr(bx) - fr(ax), fr(by) - fr(ay), 'column')]


@solver('vec_combo_options')
def _vec_combo_options(m, ax, ay, n, bx, by):
    """m a + n b."""
    return [_pair_pick(fr(m) * fr(ax) + fr(n) * fr(bx), fr(m) * fr(ay) + fr(n) * fr(by), 'column')]


@solver('vec_translate_options')
def _vec_translate_options(px, py, vx, vy):
    """The image of the point P under the translation by the column (vx, vy)."""
    return [_pair_pick(fr(px) + fr(vx), fr(py) + fr(vy), 'point')]


@solver('trans_rotate_point')
def _trans_rotate_point(px, py, turn):
    """A point turned about the origin: a quarter turn clockwise takes (x, y) to (y, -x)."""
    x, y = fr(px), fr(py)
    quarters = {'90 clockwise': 1, '180': 2, '90 anticlockwise': 3}[turn]
    for _ in range(quarters):
        x, y = y, -x
    return [_pair_pick(x, y, 'point')]


@solver('trans_enlarge_point')
def _trans_enlarge_point(px, py, k, cx, cy):
    """A point enlarged by scale factor k from the centre C: C + k (P - C)."""
    k = fr(k)
    return [_pair_pick(fr(cx) + k * (fr(px) - fr(cx)), fr(cy) + k * (fr(py) - fr(cy)), 'point')]


@solver('loci_within_options')
def _loci_within_options(ax, ay, r, pts):
    """Of the points offered, the one whose distance from A is less than r (the others are r or more away)."""
    r2 = fr(r) ** 2
    near = [p for p in pts if (fr(p[0]) - fr(ax)) ** 2 + (fr(p[1]) - fr(ay)) ** 2 < r2]
    if len(near) != 1:
        return [Pick(lambda text: False, f'{len(near)} of the offered points lie within {r} of A')]
    x, y = near[0]
    return [_pair_pick(x, y, 'point')]


# ─────────────────────────────────────────────────────────────────────────────
# Pythagoras
# ─────────────────────────────────────────────────────────────────────────────

@solver('pyth_right_set')
def _pyth_right_set(a=None, b=None):
    """The option whose three lengths satisfy a² + b² = c² for the longest side c.  (The recorded shorter sides a and b
    of the keyed set are read only by the note checks; the answer is found from the options alone.)"""
    def test(text):
        nums = [Fraction(v) for v in re.findall(r'\d+(?:\.\d+)?', _text(text))]
        if len(nums) != 3:
            return False
        a, b, c = sorted(nums)
        return a * a + b * b == c * c
    return [Pick(test, 'the three lengths with a² + b² = c²')]


# ─────────────────────────────────────────────────────────────────────────────
# Simultaneous equations
# ─────────────────────────────────────────────────────────────────────────────

@solver('sim_solve2')
def _sim_solve2(a1, b1, c1, a2, b2, c2, ask):
    """a1 x + b1 y = c1 and a2 x + b2 y = c2, solved by Cramer's rule; the letter asked for."""
    a1, b1, c1, a2, b2, c2 = (fr(v) for v in (a1, b1, c1, a2, b2, c2))
    det = a1 * b2 - a2 * b1
    if det == 0:
        raise ArithmeticError('the two equations have no single solution')
    x = (c1 * b2 - c2 * b1) / det
    y = (a1 * c2 - a2 * c1) / det
    return [x if ask == 'x' else y]


@solver('sim_sum_diff')
def _sim_sum_diff(s, d, ask):
    """Two numbers with sum s and difference d: the larger is (s + d) / 2, the smaller (s - d) / 2."""
    s, d = fr(s), fr(d)
    return [(s + d) / 2 if ask == 'larger' else (s - d) / 2]


# ─────────────────────────────────────────────────────────────────────────────
# Equations and inequalities
# ─────────────────────────────────────────────────────────────────────────────

@solver('eq_div_two_step')
def _eq_div_two_step(a, b, c):
    """x / a + b = c."""
    return [fr(a) * (fr(c) - fr(b))]


@solver('eq_both_sides')
def _eq_both_sides(a, b, c, d):
    """a x + b = c x + d."""
    return [(fr(d) - fr(b)) / (fr(a) - fr(c))]


@solver('eq_bracket_both')
def _eq_bracket_both(k, p, c, d):
    """k (x + p) = c x + d."""
    return [(fr(d) - fr(k) * fr(p)) / (fr(k) - fr(c))]


@solver('eq_think')
def _eq_think(steps, result):
    """Think of a number: the steps (('+', n), ('-', n), ('*', n), ('/', n)) run backwards from the result."""
    v = fr(result)
    undo = {'+': lambda v, n: v - n, '-': lambda v, n: v + n, '*': lambda v, n: v / n, '/': lambda v, n: v * n}
    for op, n in reversed(steps):
        v = undo[op](v, fr(n))
    return [v]


@solver('ineq_linear_options')
def _ineq_linear_options(a, b, c, op):
    """a x + b (op) c with a > 0: x (op) (c - b) / a, the sign kept."""
    bound = (fr(c) - fr(b)) / fr(a)
    if fr(a) <= 0:
        raise ArithmeticError('only a positive x coefficient is solved here')

    def test(text):
        m = re.fullmatch(r'x\s*(<|>|≤|≥|\\le|\\ge|\\lt|\\gt)\s*(-?\d+(?:/\d+)?)', _text(text).replace(' ', ' '))
        if not m:
            return False
        sym = {'\\le': '≤', '\\ge': '≥', '\\lt': '<', '\\gt': '>'}.get(m.group(1), m.group(1))
        return sym == op and Fraction(m.group(2)) == bound
    return [Pick(test, f'x {op} {bound}')]


# ─────────────────────────────────────────────────────────────────────────────
# Algebra and BIDMAS
# ─────────────────────────────────────────────────────────────────────────────

def _linear_terms(text):
    """{letter: coefficient} of an expression such as "2a + 7b" or "5x − y"; None when it is not one."""
    t = _text(text).replace(' ', '')
    if not t or not re.fullmatch(r'[+-]?\d*[a-z](?:[+-]\d*[a-z])*', t):
        return None
    out = {}
    for sign, num, letter in re.findall(r'([+-]?)(\d*)([a-z])', t):
        k = int(num) if num else 1
        out[letter] = out.get(letter, 0) + (-k if sign == '-' else k)
    return out


@solver('alg_collect_options')
def _alg_collect_options(terms):
    """The like terms of ((coefficient, letter), ...) collected."""
    want = {}
    for k, letter in terms:
        want[letter] = want.get(letter, 0) + int(k)
    want = {v: k for v, k in want.items() if k != 0}

    def test(text):
        got = _linear_terms(text)
        return got is not None and {v: k for v, k in got.items() if k != 0} == want
    return [Pick(test, ' + '.join(f'{k}{v}' for v, k in sorted(want.items())))]


@solver('alg_subst_sq')
def _alg_subst_sq(a, x, b, y):
    """a x² + b y."""
    return [fr(a) * fr(x) ** 2 + fr(b) * fr(y)]


@solver('bid_power_term')
def _bid_power_term(a, b, c):
    """a + b × c²: the power first, then the product, then the sum."""
    return [fr(a) + fr(b) * fr(c) ** 2]


@solver('bid_sub_div')
def _bid_sub_div(a, b, c):
    """a − b ÷ c."""
    return [fr(a) - fr(b) / fr(c)]


# ─────────────────────────────────────────────────────────────────────────────
# Shapes and measures
# ─────────────────────────────────────────────────────────────────────────────

@solver('ang_isos_base')
def _ang_isos_base(apex):
    """Each base angle of an isosceles triangle with the given apex angle."""
    return [(180 - fr(apex)) / 2]


@solver('circ_centre_isos')
def _circ_centre_isos(acb):
    """C on the major arc with angle ACB: angle AOB is double it, and triangle AOB is isosceles (OA = OB)."""
    aob = 2 * fr(acb)
    if not 0 < aob < 180:
        raise ArithmeticError('the angle at the centre must be less than 180°')
    return [(180 - aob) / 2]


@solver('cm_mass_from_density')
def _cm_mass_from_density(density, volume):
    """mass = density × volume."""
    return [fr(density) * fr(volume)]


@solver('sim_missing_side')
def _sim_missing_side(small, big, other):
    """Similar shapes with corresponding sides small and big: the side matching ``other`` on the small shape."""
    return [fr(other) * fr(big) / fr(small)]


@solver('sim_model_length')
def _sim_model_length(scale, model_cm):
    """A model at 1 : scale, model length in cm: the real length in metres."""
    return [fr(model_cm) * fr(scale) / 100]


@solver('loci_map_real')
def _loci_map_real(cm_per, unit, map_cm):
    """A scale "1 cm represents cm_per unit": the real distance of map_cm cm, in that unit."""
    return [fr(map_cm) * fr(cm_per)]



@solver('circ_tangent_oab')
def _circ_tangent_oab(p):
    """Tangents PA and PB from P meet at angle p: PA = PB, so angle PAB = (180 - p) / 2, and OA is at right angles to
    PA, so angle OAB = 90 - PAB = p / 2."""
    pab = (180 - fr(p)) / 2
    return [90 - pab]


@solver('mens_tri_area_slant')
def _mens_tri_area_slant(b, h, slant):
    """Half the base times the perpendicular height (the sloping side is printed too, and is not used)."""
    return [fr(b) * fr(h) / 2]


@solver('loci_graze')
def _loci_graze(angle, radius):
    """The grass a tethered goat can reach: angle/360 of a circle with the rope as radius (to 1 decimal place)."""
    return [Approx(float(fr(angle)) / 360 * math.pi * float(fr(radius)) ** 2, ('dp', 1))]


@solver('dec_whole_minus')
def _dec_whole_minus(w, d):
    """A whole number take away a decimal."""
    return [fr(w) - fr(d)]


@solver('seq_position')
def _seq_position(a, b, term):
    """The position n with a n + b equal to the term (a whole number of a term, or no such term)."""
    n = (fr(term) - fr(b)) / fr(a)
    if n.denominator != 1 or n < 1:
        raise ArithmeticError(f'{term} is not a term of {a}n + {b}')
    return [n]


@solver('num_bounds_area_upper')
def _num_bounds_area_upper(length, width, unit):
    """The upper bound of a rectangle's area from two lengths rounded to the nearest ``unit``."""
    h = fr(unit) / 2
    return [(fr(length) + h) * (fr(width) + h)]


@solver('prop_inverse_xy')
def _prop_inverse_xy(x1, y1, x2):
    """y inversely proportional to x: x y is the constant k."""
    return [fr(x1) * fr(y1) / fr(x2)]


@solver('fn_solve_fg')
def _fn_solve_fg(a, b, c, d, k):
    """f(x) = a x + b, g(x) = c x + d: fg(x) = f(g(x)) = a(c x + d) + b = k."""
    return [((fr(k) - fr(b)) / fr(a) - fr(d)) / fr(c)]


@solver('gsim_point_both_options')
def _gsim_point_both_options(m1, c1, m2, c2, pts):
    """Of the offered points, the one on both y = m1 x + c1 and y = m2 x + c2."""
    both = [p for p in pts if fr(p[1]) == fr(m1) * fr(p[0]) + fr(c1) and fr(p[1]) == fr(m2) * fr(p[0]) + fr(c2)]
    if len(both) != 1:
        return [Pick(lambda text: False, f'{len(both)} offered points lie on both lines')]
    return [_pair_pick(both[0][0], both[0][1], 'point')]


@solver('gsim_cross_horizontal')
def _gsim_cross_horizontal(m, c, k):
    """y = m x + c meets y = k where m x + c = k."""
    return [(fr(k) - fr(c)) / fr(m)]


def _quadratic_zero(text):
    """(p, q) of an option "x^2 + p x + q = 0", or None."""
    t = _text(text).replace(' ', '')
    m = re.fullmatch(r'x\^2(?:([+-])(\d*)x)?(?:([+-])(\d+))?=0', t)
    if not m:
        return None
    p = 0 if m.group(1) is None else (-1 if m.group(1) == '-' else 1) * int(m.group(2) or 1)
    q = 0 if m.group(3) is None else (-1 if m.group(3) == '-' else 1) * int(m.group(4))
    return Fraction(p), Fraction(q)


@solver('qsim_rearrange_options')
def _qsim_rearrange_options(c, m, k):
    """x² + c = m x + k rearranged: x² - m x + (c - k) = 0."""
    want = (-fr(m), fr(c) - fr(k))
    return [Pick(lambda text: _quadratic_zero(text) == want, f'x^2 + ({want[0]})x + ({want[1]}) = 0')]


@solver('mens_front_elevation')
def _mens_front_elevation(grid):
    """The front elevation of stacked cubes: each column shows its tallest stack."""
    return [Fraction(sum(max(int(row[c]) for row in grid) for c in range(len(grid[0]))))]
