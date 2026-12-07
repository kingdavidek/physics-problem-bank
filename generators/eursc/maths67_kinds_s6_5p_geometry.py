"""European School maths S6 5P, geometry in the plane: the first-wave kinds (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md,
Phase 4a).

5p_vectors_distance (K407-K411), 5p_line_equations (K414-K417), 5p_circles (K420-K425), 5p_intersecting_lines
(K428-K431), 5p_scalar_product (K436-K442), 5p_projection_distances (K444-K448) and 5p_velocity_vectors (K451-K455).
Every computed kind records the numbers its question shows with ``record('m67_s6_...')``;
``scripts/gcse_verify/solvers_eursc67_s6_geometry.py`` works the answer and every named slip out again from them.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as F

import sympy as sp

from generators.eursc.maths67_kinds import mcq_kind, practice_kind
from generators.eursc.maths67_kinds_s7_3p_analysis import _num_key, _num_tex
from generators.eursc.maths67_kinds_s7_5p_analysis import _fixed_options, _slips
from generators.eursc.maths67_kinds_tools import (
    D_, F_, I_, NONUNIT, X, frac_key, frac_tex, key, par, rounded, rounded_key, tex,
)
from generators.eursc.maths_kinds_common import practice
from generators.shared.verify_hook import record

_SEP = r',\,'


def _col(v):
    """A column vector in TeX, the lessons' way: \\left(\\begin{array}{c}3\\\\ -2\\end{array}\\right)."""
    return r"\left(\begin{array}{c}" + r"\\ ".join(frac_tex(F(x)) for x in v) + r"\end{array}\right)"


def _pt(name, p):
    return rf"{name}\left({_SEP.join(frac_tex(F(x)) for x in p)}\right)"


def _k(v):
    """A pair as a key: (3, -1/2)."""
    return '(' + ', '.join(frac_key(F(x)) for x in v) + ')'


def _lt(a, b, letter='t'):
    """a + bt in TeX: -2-t, 5+3t, 4 (a 0 coefficient leaves the constant)."""
    a = frac_tex(F(a))
    if not b:
        return a
    return f"{a}{'+' if b > 0 else '-'}{'' if abs(b) == 1 else frac_tex(F(abs(b)))}{letter}"


def _pair():
    return random.randint(-6, 6), random.randint(-6, 6)


def _eq(a, b, c):
    """ax + by = c in TeX (a 0 term left out, 1 not written)."""
    out = ''
    for coef, var in ((a, 'x'), (b, 'y')):
        if not coef:
            continue
        body = ('' if abs(coef) == 1 else str(abs(coef))) + var
        out += ('-' if coef < 0 else ('+' if out else '')) + body
    return f'{out} = {c}'


def _line_y(m, p):
    """y = mx + p as an expression key and its TeX."""
    e = sp.Rational(m.numerator, m.denominator) * X + sp.Rational(p.numerator, p.denominator)
    return key(e), tex(e)


def _shuffled(items):
    items = list(items)
    random.shuffle(items)
    return items


# =====================================================================================================================
# 5p_vectors_distance
# =====================================================================================================================

@practice_kind('K407')
def vd6_vector_ab(tier):
    while True:
        A, B = _pair(), _pair()
        if A != B:
            break
    rev = tier == I_                        # intermediate: the vector BA, from the point named second
    start, end, name = (B, A, 'BA') if rev else (A, B, 'AB')
    v = (end[0] - start[0], end[1] - start[1])
    q = rf"\({_pt('A', A)}\) and \({_pt('B', B)}\). Find the vector \(\vec{{{name}}}\) as a column vector (top, bottom)."
    s = (rf"End minus start: \(\vec{{{name}}} = \left(\begin{{array}}{{c}}{end[0]}-{par(start[0])}\\ {end[1]}-{par(start[1])}"
         rf"\end{{array}}\right) = {_col(v)}\).")
    record('m67_s6_vector_ab', ax=A[0], ay=A[1], bx=B[0], by=B[1], rev=int(rev), derived=('rev',))
    return practice(q, s, 'The vector from a start point to an end point is end minus start.', 1, _k(v), atype='vector',
                    fmt='e.g. (3, −2)', answer_slips=_slips((_k((-v[0], -v[1])), 'k67.vector_start_end')))


@practice_kind('K408')
def vd6_combination(tier):
    u, v = _pair(), _pair()
    # foundational: au − bv; intermediate: a negative number in front of v as well (signs to combine)
    a, b = random.choice((2, 3, -2, 4)), random.choice((-1, -3)) if tier == I_ else random.choice((2, 3))
    sign = -1 if tier == F_ or random.random() < 0.5 else 1
    w = (a * u[0] + sign * b * v[0], a * u[1] + sign * b * v[1])
    op = '-' if sign < 0 else '+'
    b_tex = '' if b == 1 else str(b)
    combo = rf"{a}\vec{{u}}{op}{b_tex}\vec{{v}}".replace('+-', '-').replace('--', '+')
    q = rf"\(\vec{{u}} = {_col(u)}\) and \(\vec{{v}} = {_col(v)}\). Find \({combo}\)."
    s = (rf"Multiply each vector by its number, then combine the top components and the bottom components: "
         rf"\({combo} = {_col(w)}\).")
    record('m67_s6_combination', u1=u[0], u2=u[1], v1=v[0], v2=v[1], a=a, b=sign * b)
    slip = (a * u[0] - sign * b * v[0], a * u[1] - sign * b * v[1])
    return practice(q, s, 'Work component by component: top with top, bottom with bottom.', 1, _k(w), atype='vector',
                    fmt='e.g. (3, −2)', answer_slips=_slips((_k(slip), 'k67.vector_combo_sign')))


_TRIPLES = ((3, 4), (6, 8), (5, 12), (8, 6), (4, 3), (12, 5))


@practice_kind('K409')
def vd6_distance(tier):
    while True:
        A = _pair()
        if tier == F_:
            dx, dy = random.choice(_TRIPLES)
            dx, dy = dx * random.choice((1, -1)), dy * random.choice((1, -1))
        else:
            dx, dy = random.randint(-7, 7), random.randint(-7, 7)
        n = dx * dx + dy * dy
        if not n:
            continue
        whole = math.isqrt(n) ** 2 == n
        if tier != F_ and whole:
            continue
        if tier == D_ and sp.sqrt(n).is_Pow:          # d: a root that simplifies, such as √72 = 6√2
            continue
        if tier == I_ and not sp.sqrt(n).is_Pow:      # i: a root that does not simplify
            continue
        break
    B = (A[0] + dx, A[1] + dy)
    d = sp.sqrt(n)
    q = rf"Find the distance between \({_pt('A', A)}\) and \({_pt('B', B)}\). Give the exact value."
    s = rf"\(\vec{{AB}} = {_col((dx, dy))}\), so \(AB = \sqrt{{{par(dx)}^2+{par(dy)}^2}} = \sqrt{{{n}}}\)" + \
        (rf" \(= {tex(d)}\)." if tex(d) != rf"\sqrt{{{n}}}" else '.')
    record('m67_s6_distance', ax=A[0], ay=A[1], bx=B[0], by=B[1])
    return practice(q, s, 'Find the vector AB, then use Pythagoras: square the components, add, take the square root.', 1,
                    key(d), atype='exact_value', fmt='e.g. 2√5',
                    answer_slips=_slips((str(n), 'k67.distance_no_root'), (str(abs(dx) + abs(dy)), 'k67.distance_add')))


@practice_kind('K410')
def vd6_division_point(tier):
    while True:
        A, B = _pair(), _pair()
        if A != B:
            break
    if tier == F_:
        M = (F(A[0] + B[0], 2), F(A[1] + B[1], 2))
        q = rf"Find the midpoint \(M\) of \([AB]\), with \({_pt('A', A)}\) and \({_pt('B', B)}\)."
        s = rf"The mean of the coordinates: \(M = \left(\dfrac{{{A[0]}+{par(B[0])}}}{{2}},\,\dfrac{{{A[1]}+{par(B[1])}}}{{2}}\right)\) \(= {_pt('', M)}\)."
        record('m67_s6_division', form='mid', ax=A[0], ay=A[1], bx=B[0], by=B[1])
        return practice(q, s, 'The midpoint has the mean of the x-coordinates and the mean of the y-coordinates.', 1, _k(M),
                        atype='point', fmt='e.g. (3/2, −1)',
                        answer_slips=_slips((_k((F(B[0] - A[0], 2), F(B[1] - A[1], 2))), 'k67.midpoint_difference')))
    if tier == I_:
        M = A
        q = rf"\(M\) is the midpoint of \([AB]\). \({_pt('A', B)}\) and \({_pt('M', M)}\). Find \(B\)."
        Bn = (2 * M[0] - B[0], 2 * M[1] - B[1])
        s = rf"\(B = 2M-A\): \(B = \left(2\times {par(M[0])}-{par(B[0])},\,2\times {par(M[1])}-{par(B[1])}\right)\) \(= {_pt('', Bn)}\)."
        record('m67_s6_division', form='end', ax=B[0], ay=B[1], mx=M[0], my=M[1])
        return practice(q, s, 'M is halfway: double M and subtract A.', 2, _k(Bn), atype='point', fmt='e.g. (3, −1)',
                        answer_slips=_slips((_k((F(M[0] + B[0], 2), F(M[1] + B[1], 2))), 'k67.midpoint_end')))
    t = random.choice((F(1, 3), F(2, 3), F(1, 4), F(3, 4)))
    P = (A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1]))
    words = {F(1, 3): 'one third', F(2, 3): 'two thirds', F(1, 4): 'one quarter', F(3, 4): 'three quarters'}[t]
    q = (rf"\({_pt('A', A)}\) and \({_pt('B', B)}\). Find the point \(P\) {words} of the way from \(A\) to \(B\) "
         rf"(\(\vec{{AP}} = {frac_tex(t)}\vec{{AB}}\)).")
    s = (rf"\(\vec{{AB}} = {_col((B[0] - A[0], B[1] - A[1]))}\), so \(P = A+{frac_tex(t)}\vec{{AB}}\) \(= {_pt('', P)}\).")
    record('m67_s6_division', form='frac', ax=A[0], ay=A[1], bx=B[0], by=B[1], t=frac_key(t), derived=('t',))
    other = (A[0] + (1 - t) * (B[0] - A[0]), A[1] + (1 - t) * (B[1] - A[1]))
    return practice(q, s, 'Find the vector AB, take the fraction of it, and add it to A.', 2, _k(P), atype='point',
                    fmt='e.g. (3/2, −1)', answer_slips=_slips((_k(other), 'k67.fraction_from_b')))


def _lin_k(p, q_):
    """pk + q in TeX."""
    head = '' if p == 0 else (('' if p == 1 else '-' if p == -1 else str(p)) + 'k')
    if not q_:
        return head or '0'
    return f'{head}{q_:+d}' if head else str(q_)


@practice_kind('K411')
def vd6_parallel_k(tier):
    while True:
        if tier == F_:
            p1, q1, p2, q2 = 1, 0, 0, random.choice(NONUNIT)          # u = (k, q2'), v = (c, d)
            a2, b1, b2 = random.choice(NONUNIT), random.choice(NONUNIT), random.choice(NONUNIT)
            u, v = ((1, 0), (0, a2)), ((0, b1), (0, b2))
        elif tier == I_:
            u = ((random.choice((1, 2)), random.randint(-3, 3)), (0, random.choice(NONUNIT)))
            v = ((0, random.choice(NONUNIT)), (0, random.choice(NONUNIT)))
        else:
            u = ((random.choice((1, 2, -1)), random.randint(-3, 3)), (0, random.choice(NONUNIT)))
            v = ((random.choice((1, -1)), random.randint(-3, 3)), (0, random.choice(NONUNIT)))
        k = sp.Symbol('k')
        comp = [[pq[0] * k + pq[1] for pq in vec] for vec in (u, v)]
        eq = sp.expand(comp[0][0] * comp[1][1] - comp[0][1] * comp[1][0])
        sols = sp.solve(eq, k)
        if len(sols) != 1 or not sols[0].is_Rational:
            continue
        kv = F(int(sols[0].p), int(sols[0].q))
        slip_eq = sp.expand(comp[0][0] * comp[1][1] + comp[0][1] * comp[1][0])
        ss = sp.solve(slip_eq, k)
        if abs(kv.numerator) <= 30:
            break
    ut = [_lin_k(*pq) for pq in u]
    vt = [_lin_k(*pq) for pq in v]
    q = (rf"\(\vec{{u}} = \left(\begin{{array}}{{c}}{ut[0]}\\ {ut[1]}\end{{array}}\right)\) and "
         rf"\(\vec{{v}} = \left(\begin{{array}}{{c}}{vt[0]}\\ {vt[1]}\end{{array}}\right)\). Find \(k\) so that "
         rf"\(\vec{{u}}\) and \(\vec{{v}}\) are parallel.")
    s = (rf"Parallel when \(ad-bc = 0\): \(({ut[0]})({vt[1]})-({ut[1]})({vt[0]}) = 0\), that is \({tex(eq).replace('x', 'k')} = 0\), "
         rf"so \(k = {frac_tex(kv)}\).")
    record('m67_s6_parallel_k', u1p=u[0][0], u1q=u[0][1], u2p=u[1][0], u2q=u[1][1], v1p=v[0][0], v1q=v[0][1],
           v2p=v[1][0], v2q=v[1][1], derived=('u1p', 'u1q', 'u2p', 'v1p', 'v1q', 'v2p'))
    slips = _slips((_num_key(F(int(ss[0].p), int(ss[0].q))), 'k67.parallel_cross_sign')) if len(ss) == 1 and ss[0].is_Rational else []
    return practice(q, s, 'Two vectors (a, b) and (c, d) are parallel when ad − bc = 0.', 2, _num_key(kv),
                    atype='fraction', answer_slips=slips)


# =====================================================================================================================
# 5p_line_equations
# =====================================================================================================================

def _dir():
    while True:
        u = (random.randint(-4, 4), random.randint(-4, 4))
        if u[0] and u[1] and math.gcd(abs(u[0]), abs(u[1])) == 1:
            return u


def _param_tex(A, u, letter='t'):
    def one(a, b):
        return f'{a}' + (f'{"+" if b > 0 else "-"}{"" if abs(b) == 1 else abs(b)}{letter}' if b else '')
    return rf"\begin{{cases}} x = {one(*[A[0], u[0]])}\\ y = {one(*[A[1], u[1]])}\end{{cases}}"


@practice_kind('K414')
def le6_param_point(tier):
    A, u = _pair(), _dir()
    if tier == F_:
        t = random.choice((-3, -2, 2, 3, 4))
        P = (A[0] + t * u[0], A[1] + t * u[1])
        q = rf"A line has the parametric equations \({_param_tex(A, u)}\). Find the point of the line for \(t = {t}\)."
        s = rf"Put \(t = {t}\) in: \(x = {A[0]}+({t})({u[0]}) = {P[0]}\), \(y = {A[1]}+({t})({u[1]}) = {P[1]}\). The point is \(({P[0]},\,{P[1]})\)."
        record('m67_s6_param_point', form='t', ax=A[0], ay=A[1], u1=u[0], u2=u[1], t=t)
        slips = [(_k((A[0] + u[0], A[1] + u[1])), 'k67.param_t_missing')]
    elif tier == I_:
        t = random.choice((-3, -2, -1, 1, 2, 3))
        X0 = A[0] + t * u[0]
        P = (X0, A[1] + t * u[1])
        q = (rf"A line has the parametric equations \({_param_tex(A, u)}\). Find the point of the line whose "
             rf"\(x\)-coordinate is \({X0}\).")
        s = rf"\({_lt(A[0], u[0])} = {X0}\) gives \(t = {t}\); then \(y = {A[1]}{u[1]:+d}\times({t}) = {P[1]}\). The point is \(({P[0]},\,{P[1]})\)."
        record('m67_s6_param_point', form='x', ax=A[0], ay=A[1], u1=u[0], u2=u[1], x=X0)
        slips = []
    else:
        t = F(-A[0], u[0])
        P = (0, A[1] + t * u[1])
        q = rf"A line has the parametric equations \({_param_tex(A, u)}\). Find the point where it crosses the \(y\)-axis."
        s = (rf"On the \(y\)-axis \(x = 0\): \({_lt(A[0], u[0])} = 0\) gives \(t = {frac_tex(t)}\); then "
             rf"\(y = {frac_tex(F(P[1]))}\). The point is \({_pt('', P)}\).")
        record('m67_s6_param_point', form='yaxis', ax=A[0], ay=A[1], u1=u[0], u2=u[1])
        slips = [(_k((0, A[1] - t * u[1])), 'k67.param_t_sign')]
    return practice(q, s, 'Each value of t gives one point: put t into both equations.', 1 if tier == F_ else 2, _k(P),
                    atype='point', fmt='e.g. (3, −1)', answer_slips=_slips(*slips))


@practice_kind('K415')
def le6_to_cartesian(tier):
    A, u = _pair(), _dir()
    if tier == F_:
        u = (1, random.choice(NONUNIT))
    m = F(u[1], u[0])
    p = A[1] - m * A[0]
    k_, t_ = _line_y(m, p)
    q = (rf"A line has the parametric equations \({_param_tex(A, u)}\). Find its Cartesian equation, in the form "
         rf"\(y = mx+p\).")
    xa = 'x' if A[0] == 0 else f'x{-A[0]:+d}'
    s = (rf"From the first equation, \(t = \dfrac{{{xa}}}{{{u[0]}}}\)".replace(rf"\dfrac{{{xa}}}{{1}}", xa)
         + rf". Put it into the second: \(y = {A[1]}{'+' if m >= 0 else '-'}{frac_tex(abs(m))}({xa})\), so \(y = {t_}\).")
    record('m67_s6_to_cartesian', ax=A[0], ay=A[1], u1=u[0], u2=u[1])
    mi = F(u[0], u[1])
    slip = _line_y(mi, A[1] - mi * A[0])[0]
    return practice(q, s, 'Make t the subject of one equation and put it into the other.', 2, k_, atype='expression',
                    fmt='e.g. y = 2x − 3', answer_slips=_slips((slip, 'k67.slope_inverted')))


@practice_kind('K416')
def le6_slope(tier):
    if tier == F_ or random.random() < 0.5:
        a, b = random.choice(NONUNIT), random.choice(NONUNIT)
        c = random.randint(-9, 9)
        m = F(-a, b)
        q = rf"Find the slope of the line \({_eq(a, b, c)}\)."
        s = (rf"Make \(y\) the subject: \({b}y = {-a}x{f'{c:+d}' if c else ''}\), so \(y = {frac_tex(m)}x+\dots\): the slope is "
             rf"\({frac_tex(m)}\).").replace('+-', '-')
        record('m67_s6_slope', form='eq', a=a, b=b, c=c)
        slips = [(_num_key(F(a, b)), 'k67.slope_sign_ax_by'), (_num_key(F(-b, a)), 'k67.slope_inverted')]
    else:
        u = _dir()
        m = F(u[1], u[0])
        q = rf"A line has direction vector \({_col(u)}\). Find its slope."
        s = rf"The slope is the second number divided by the first: \(\dfrac{{{u[1]}}}{{{u[0]}}} = {frac_tex(m)}\)."
        record('m67_s6_slope', form='dir', u1=u[0], u2=u[1])
        slips = [(_num_key(F(u[0], u[1])), 'k67.slope_inverted')]
    return practice(q, s, 'Write the line as y = mx + p; the slope is m. From a direction vector: bottom over top.', 1,
                    _num_key(m), atype='fraction', answer_slips=_slips(*[(v, n) for v, n in slips if v != _num_key(m)]))


@practice_kind('K417')
def le6_two_points(tier):
    while True:
        A, B = _pair(), _pair()
        if A[0] != B[0] and A[1] != B[1]:
            m = F(B[1] - A[1], B[0] - A[0])
            if tier == F_ and m.denominator != 1:
                continue
            if tier == D_ and m.denominator == 1:
                continue
            break
    p = A[1] - m * A[0]
    k_, t_ = _line_y(m, p)
    s = (rf"\(m = \dfrac{{{B[1]}-({A[1]})}}{{{B[0]}-({A[0]})}} = {frac_tex(m)}\). Then \(p = {A[1]}-{frac_tex(m)}\times({A[0]}) = "
         rf"{frac_tex(p)}\), so \(y = {t_}\).")
    if tier == D_:
        # difficult: B is not given; it is the midpoint of CD
        d_ = (random.randint(-6, 6), random.randint(-6, 6))
        C_ = (2 * B[0] - d_[0], 2 * B[1] - d_[1])
        q = (rf"\(M\) is the midpoint of \({_pt('C', C_)}\) and \({_pt('D', d_)}\). Find the equation of the line through "
             rf"\({_pt('A', A)}\) and \(M\), in the form \(y = mx+p\).")
        s = rf"First \(M = \left(\dfrac{{{C_[0]}+{par(d_[0])}}}{{2}},\,\dfrac{{{C_[1]}+{par(d_[1])}}}{{2}}\right) = ({B[0]},\,{B[1]})\). " + s
        record('m67_s6_two_points', ax=A[0], ay=A[1], bx=B[0], by=B[1], derived=('bx', 'by'))
    else:
        q = rf"Find the equation of the line through \({_pt('A', A)}\) and \({_pt('B', B)}\), in the form \(y = mx+p\)."
        record('m67_s6_two_points', ax=A[0], ay=A[1], bx=B[0], by=B[1])
    mi = 1 / m
    return practice(q, s, 'Slope m = (y_B − y_A)/(x_B − x_A); then put A into y = mx + p to find p.', 2, k_,
                    atype='expression', fmt='e.g. y = 2x − 3',
                    answer_slips=_slips((_line_y(mi, A[1] - mi * A[0])[0], 'k67.slope_inverted')))


# =====================================================================================================================
# 5p_circles
# =====================================================================================================================

def _circle_tex(a, b, rhs):
    xa = 'x^2' if a == 0 else rf"(x{-a:+d})^2"
    yb = 'y^2' if b == 0 else rf"(y{-b:+d})^2"
    return rf"{xa}+{yb} = {rhs}"


@practice_kind('K420')
def cr6_radius(tier):
    C = _pair()
    if tier == I_:                          # intermediate: the radius as a distance; foundational: read off
        dx, dy = random.choice(_TRIPLES + ((1, 2), (2, 3), (1, 3)))
        P = (C[0] + dx * random.choice((1, -1)), C[1] + dy * random.choice((1, -1)))
        n = (P[0] - C[0]) ** 2 + (P[1] - C[1]) ** 2
        q = rf"A circle has centre \({_pt('C', C)}\) and passes through \({_pt('P', P)}\). Find its radius. Give the exact value."
        s = rf"The radius is \(CP = \sqrt{{{par(P[0] - C[0])}^2+{par(P[1] - C[1])}^2}} = \sqrt{{{n}}}\)" + \
            (rf" \(= {tex(sp.sqrt(n))}\)." if tex(sp.sqrt(n)) != rf"\sqrt{{{n}}}" else '.')
        record('m67_s6_radius', form='point', cx=C[0], cy=C[1], px=P[0], py=P[1])
    else:
        n = random.choice((8, 12, 18, 20, 27, 45, 50, 9, 16, 25, 49, 7, 13))
        q = rf"Find the radius of the circle \({_circle_tex(C[0], C[1], n)}\). Give the exact value."
        s = rf"The number on the right is \(r^2 = {n}\), so \(r = \sqrt{{{n}}}\)" + \
            (rf" \(= {tex(sp.sqrt(n))}\)." if tex(sp.sqrt(n)) != rf"\sqrt{{{n}}}" else '.')
        record('m67_s6_radius', form='eq', cx=C[0], cy=C[1], n=n)
    return practice(q, s, 'The radius is the distance from the centre to the circle; in (x − a)² + (y − b)² = r², the '
                    'right side is r².', 1, key(sp.sqrt(n)), atype='exact_value', fmt='e.g. 2√5',
                    answer_slips=_slips((str(n), 'k67.radius_squared')))


@practice_kind('K421')
def cr6_axes(tier):
    while True:
        a, b = random.randint(-5, 5), random.randint(-5, 5)
        axis = random.choice(('x', 'y'))
        off = b if axis == 'x' else a                   # the other coordinate of the centre
        r2 = off * off + (random.choice((1, 4, 9, 16, 25)) if tier == F_ else random.choice((2, 3, 5, 7, 8, 12, 13)))
        k = r2 - off * off
        cen = a if axis == 'x' else b
        if (cen != 0 or tier != F_) and (cen != 0 or tier != D_):   # difficult: a square to complete
            break
    roots = [cen + sp.sqrt(k), cen - sp.sqrt(k)]
    other = 'y' if axis == 'x' else 'x'
    sq = rf"({axis}{-cen:+d})^2" if cen else rf"{axis}^2"
    pm = rf"\pm{tex(sp.sqrt(k))}" if cen == 0 else rf"{cen}\pm{tex(sp.sqrt(k))}"
    if tier == D_:
        # the circle written out as x² + y² + Dx + Ey + F = 0: put the other letter = 0 and solve the quadratic
        y = sp.Symbol('y')
        full = X ** 2 + y ** 2 - 2 * a * X - 2 * b * y + a * a + b * b - r2
        v = sp.Symbol(axis)
        quad = sp.expand(full.subs({X: v, y: 0}) if axis == 'x' else full.subs({X: 0, y: v}))
        q = (rf"Find the \({axis}\)-coordinates of the points where the circle \({tex(full)} = 0\) cuts the "
             rf"\({axis}\)-axis. Give exact values, separated by a comma.")
        s = (rf"Put \({other} = 0\): \({tex(quad)} = 0\). Complete the square: \({sq} = {k}\), so "
             rf"\({axis} = {pm}\): \({tex(roots[0])}\) and \({tex(roots[1])}\).")
        record('m67_s6_axes', a=a, b=b, r2=r2, axis=axis, derived=('a', 'b', 'r2'))
    else:
        q = (rf"Find the \({axis}\)-coordinates of the points where the circle \({_circle_tex(a, b, r2)}\) cuts the "
             rf"\({axis}\)-axis. Give exact values, separated by a comma.")
        s = (rf"Put \({other} = 0\): \({sq}+{off * off} = {r2}\), so \({sq} = {k}\) and "
             rf"\({axis} = {pm}\): \({tex(roots[0])}\) and \({tex(roots[1])}\).")
        record('m67_s6_axes', a=a, b=b, r2=r2, axis=axis)
    key_ = ', '.join(key(r) for r in roots)
    return practice(q, s, 'On the x-axis y = 0 (on the y-axis x = 0): put it in, then solve (x − a)² = k by taking ± square roots.', 2, key_,
                    atype='exact_list', fmt='e.g. 2 + √3, 2 − √3', answer_slips=_slips((key(roots[0]), 'k67.axes_one_root')))


@practice_kind('K422')
def cr6_centre(tier):
    lead = 1 if tier != D_ else random.choice((2, 3))
    while True:
        if tier == F_:
            a, b = F(random.randint(-6, 6)), F(random.randint(-6, 6))
        else:
            a, b = F(random.randint(-9, 9), 2), F(random.randint(-9, 9), 2)
        r2 = random.choice((4, 9, 16, 25, 13, 20))
        D, E = -2 * a, -2 * b
        Fc = a * a + b * b - r2
        if a or b:
            if all(v.denominator == 1 for v in (D, E, Fc)):
                break
    coeffs = [lead, lead, lead * D, lead * E, lead * Fc]
    eq = tex(lead * X ** 2 + lead * sp.Symbol('y') ** 2 + int(lead * D) * X + int(lead * E) * sp.Symbol('y') + int(lead * Fc))
    q = rf"Find the centre of the circle \({eq} = 0\), by completing the square."
    s = ((rf"Divide by {lead}. " if lead != 1 else '')
         + rf"Complete the squares: \(\left(x{'-' if a > 0 else '+'}{frac_tex(abs(a))}\right)^2+\left(y{'-' if b > 0 else '+'}{frac_tex(abs(b))}\right)^2 = {r2}\)"
           .replace(r'\left(x+0\right)^2', 'x^2').replace(r'\left(y+0\right)^2', 'y^2')
         + rf". The centre is \({_pt('', (a, b))}\).")
    record('m67_s6_centre', lead=lead, D=int(lead * D), E=int(lead * E), Fc=int(lead * Fc), derived=('lead',))
    _ = coeffs
    return practice(q, s, 'Complete the square for x and for y: x² + Dx = (x + D/2)² − D²/4.', 2, _k((a, b)),
                    atype='point', fmt='e.g. (−2, 3/2)', answer_slips=_slips((_k((-a, -b)), 'k67.centre_sign_de')))


_CIRCLE_WORDS = ('A circle', 'A single point', 'No points')


@mcq_kind('K423')
def cr6_circle_or_not(tier):
    a, b = random.randint(-5, 5), random.randint(-5, 5)
    k = random.choice((-9, -4, -1, 0, 0, 4, 9, 13))
    Fc = a * a + b * b - k
    y = sp.Symbol('y')
    lead = 1 if tier == I_ else random.choice((2, 3, -2))   # difficult: divide by the leading number first
    eq = tex(lead * (X ** 2 + y ** 2 - 2 * a * X - 2 * b * y + Fc))
    right = _CIRCLE_WORDS[0] if k > 0 else _CIRCLE_WORDS[1] if k == 0 else _CIRCLE_WORDS[2]
    notes = {} if k > 0 else {'A circle': 'k67.circle_sign_k'}
    o, letter = _fixed_options(list(_CIRCLE_WORDS), right, notes)
    q = rf"What does the equation \({eq} = 0\) describe?"
    first = '' if lead == 1 else rf"Divide by \({lead}\) first: \({tex(X ** 2 + y ** 2 - 2 * a * X - 2 * b * y + Fc)} = 0\). "
    s = first + (rf"Complete the squares: \({_circle_tex(a, b, k)}\). A sum of two squares is never negative, and it is 0 only "
         rf"when both are 0. The right side is {'positive' if k > 0 else '0' if k == 0 else 'negative'}, so: "
         f"{right.lower()}. Answer: <strong>{letter}</strong>")
    record('m67_s6_circle_or_not', D=-2 * a, E=-2 * b, Fc=Fc, derived=('D', 'E', 'Fc'))
    return q, s, 'Complete the squares and look at the sign of the number on the right.', 2, o, letter


_SIDE_WORDS = ('Inside the circle', 'On the circle', 'Outside the circle')


@mcq_kind('K424')
def cr6_inside(tier):
    if tier == I_:
        return _inside_general()
    while True:
        a, b = random.randint(-4, 4), random.randint(-4, 4)
        r = random.choice((2, 3, 4, 5))
        P = (a + random.randint(-r - 1, r + 1), b + random.randint(-r - 1, r + 1))
        d2 = (P[0] - a) ** 2 + (P[1] - b) ** 2
        if d2 != r and (d2 - r * r) * (d2 - r) <= 0 or random.random() < 0.6:   # often a point where r and r² differ
            break
    right = _SIDE_WORDS[0] if d2 < r * r else _SIDE_WORDS[1] if d2 == r * r else _SIDE_WORDS[2]
    wrong = _SIDE_WORDS[0] if d2 < r else _SIDE_WORDS[1] if d2 == r else _SIDE_WORDS[2]
    o, letter = _fixed_options(list(_SIDE_WORDS), right, {wrong: 'k67.inside_compare_r'} if wrong != right else {})
    q = rf"Is the point \({_pt('P', P)}\) inside, on or outside the circle \({_circle_tex(a, b, r * r)}\)?"
    s = (rf"Put \(P\) into the left side: \(({P[0]}{-a:+d})^2+({P[1]}{-b:+d})^2 = {d2}\), and compare with \(r^2 = {r * r}\): "
         rf"\({d2} {'<' if d2 < r * r else '=' if d2 == r * r else '>'} {r * r}\). So \(P\) is {right.lower()}. "
         f"Answer: <strong>{letter}</strong>")
    record('m67_s6_inside', a=a, b=b, r2=r * r, px=P[0], py=P[1])
    return q, s, 'Put the point into the left side and compare with r² (the number on the right).', 1, o, letter


def _inside_general():
    """The circle as x² + y² + Dx + Ey + F = 0: the left side at P is d² − r², negative inside."""
    a, b = random.randint(-4, 4), random.randint(-4, 4)
    r = random.choice((2, 3, 4, 5))
    while True:
        P = (a + random.randint(-r - 1, r + 1), b + random.randint(-r - 1, r + 1))
        d2 = (P[0] - a) ** 2 + (P[1] - b) ** 2
        if d2 != r * r or random.random() < 0.3:
            break
    y = sp.Symbol('y')
    left = X ** 2 + y ** 2 - 2 * a * X - 2 * b * y + a * a + b * b - r * r
    val = d2 - r * r
    right = _SIDE_WORDS[0] if val < 0 else _SIDE_WORDS[1] if val == 0 else _SIDE_WORDS[2]
    flip = {_SIDE_WORDS[0]: _SIDE_WORDS[2], _SIDE_WORDS[2]: _SIDE_WORDS[0]}.get(right)
    o, letter = _fixed_options(list(_SIDE_WORDS), right, {flip: 'k67.inside_sign_general'} if flip else {})
    q = rf"Is the point \({_pt('P', P)}\) inside, on or outside the circle \({tex(left)} = 0\)?"
    s = (rf"Complete the squares: the left side is \({_circle_tex(a, b, r * r).replace(' = ', '-')}\), that is "
         r"(distance from the centre)\(^2-r^2\): negative inside the circle, 0 on it, positive outside. "
         rf"At \(P\) the left side is \({left.subs({X: P[0], y: P[1]})}\), "
         + ('negative' if val < 0 else '0' if val == 0 else 'positive')
         + f", so \\(P\\) is {right.lower()}. Answer: <strong>{letter}</strong>")
    record('m67_s6_inside', form='general', a=a, b=b, r2=r * r, px=P[0], py=P[1], derived=('a', 'b', 'r2'))
    return q, s, 'Put the point into the left side: it is negative inside the circle and positive outside.', 2, o, letter


_CONTACT = ((3, 4), (4, 3), (0, 5), (5, 0), (0, 2), (2, 0), (0, 3), (3, 0), (6, 8), (8, 6))


@practice_kind('K425')
def cr6_contact(tier):
    a, b = random.randint(-4, 4), random.randint(-4, 4)
    if tier == I_:                          # a horizontal or vertical tangent: the contact point is beside the centre
        p, q0 = random.choice(((random.randint(2, 5), 0), (0, random.randint(2, 5))))
    else:
        p, q0 = random.choice([c for c in _CONTACT if 0 not in c])
    p, q0 = p * random.choice((1, -1)), q0 * random.choice((1, -1))
    r2 = p * p + q0 * q0
    T = (a + p, b + q0)
    g = math.gcd(abs(p), abs(q0)) or 1
    la, lb = p // g, q0 // g
    if la < 0 or (la == 0 and lb < 0):                 # x = 6 rather than −x = −6
        la, lb = -la, -lb
    lc = la * T[0] + lb * T[1]
    q = (rf"The line \({_eq(la, lb, lc)}\) touches the circle \({_circle_tex(a, b, r2)}\) at one point (it is a tangent). "
         rf"Find the point of contact.")
    if p == 0 or q0 == 0:
        along = 'x' if q0 == 0 else 'y'
        s = (rf"The line \({_eq(la, lb, lc)}\) is {'vertical' if q0 == 0 else 'horizontal'}, and the radius to the point "
             rf"of contact is perpendicular to it, so the point of contact has the same "
             rf"{'y' if q0 == 0 else 'x'}-coordinate as the centre \(({a},\,{b})\): put "
             rf"\({along} = {T[0] if q0 == 0 else T[1]}\) into the circle, and the double solution gives \({_pt('T', T)}\).")
    else:
        s = (r"Make \(x\) or \(y\) the subject of the line's equation and put it into the circle's equation: the "
             rf"quadratic has one (double) solution, which gives the point of contact \({_pt('T', T)}\). (Check: "
             rf"\(\vec{{CT}} = {_col((p, q0))}\) is a normal vector of the line.)")
    record('m67_s6_contact', a=a, b=b, r2=r2, la=la, lb=lb, lc=lc)
    return practice(q, s, 'Substitute the line into the circle: the quadratic has a double root at the point of contact.',
                    3, _k(T), atype='point', fmt='e.g. (3, −1)')


# =====================================================================================================================
# 5p_intersecting_lines
# =====================================================================================================================

_POS_WORDS = ('They meet at one point', 'They are parallel (no common point)', 'They are the same line')


@mcq_kind('K428')
def il6_position(tier):
    a, b = random.choice(NONUNIT), random.choice(NONUNIT)
    c = random.randint(-9, 9)
    k = random.choice((2, 3, -2, -1))
    case = random.choice(('meet', 'parallel', 'same'))
    if tier == I_:
        return _position_slope_form(case, k)
    if case == 'meet':
        a2, b2, c2 = k * a + random.choice((1, -1)), k * b, random.randint(-9, 9)
    elif case == 'parallel':
        a2, b2, c2 = k * a, k * b, k * c + random.choice((1, 2, -3))
    else:
        a2, b2, c2 = k * a, k * b, k * c
    right = _POS_WORDS[('meet', 'parallel', 'same').index(case)]
    notes = {_POS_WORDS[2]: 'k67.lines_check_c'} if case == 'parallel' else {_POS_WORDS[1]: 'k67.lines_check_c'} if case == 'same' else {}
    o, letter = _fixed_options(list(_POS_WORDS), right, notes)
    q = rf"How do the lines \({_eq(a, b, c)}\) and \({_eq(a2, b2, c2)}\) lie?"
    why = {'meet': 'The left sides are not multiples of each other (the slopes differ), so the lines meet at one point.',
           'parallel': rf"The second left side is \({k}\) times the first, but the right side is not \({k}\times({c})\): parallel.",
           'same': rf"The whole second equation is \({k}\) times the first: the same line."}[case]
    s = f"{why} Answer: <strong>{letter}</strong>"
    record('m67_s6_position', a1=a, b1=b, c1=c, a2=a2, b2=b2, c2=c2)
    return q, s, 'Compare the left sides: if they are multiples, compare the right sides too.', 1, o, letter


def _position_slope_form(case, k):
    """One line as y = mx + p, the other as ax + by = c: rewrite one of them first."""
    m, p = random.choice(NONUNIT), random.randint(-6, 6)
    b2 = random.choice((1, -1, 2, -2, 3))
    a2 = -m * b2 if case != 'meet' else -m * b2 + random.choice((1, -1))
    if case == 'same':
        c2 = p * b2
    elif case == 'parallel':
        c2 = p * b2 + random.choice((1, 2, -3))
    else:
        c2 = random.randint(-9, 9)
    right = _POS_WORDS[('meet', 'parallel', 'same').index(case)]
    notes = {_POS_WORDS[2]: 'k67.lines_check_c'} if case == 'parallel' else {_POS_WORDS[1]: 'k67.lines_check_c'} if case == 'same' else {}
    o, letter = _fixed_options(list(_POS_WORDS), right, notes)
    line1 = rf"y = {_line_y(F(m), F(p))[1]}"
    q = rf"How do the lines \({line1}\) and \({_eq(a2, b2, c2)}\) lie?"
    m2 = F(-a2, b2)
    p2 = F(c2, b2)
    rew = rf"Rewrite the second line as \(y = {_line_y(m2, p2)[1]}\): its slope is \({frac_tex(m2)}\)"
    why = {'meet': rf"{rew}, and the first slope is \({m}\). The slopes differ, so the lines meet at one point.",
           'parallel': rf"{rew}, the same as the first, but \(p\) differs (\({frac_tex(p2)}\) and \({p}\)): parallel.",
           'same': rf"{rew}, the same slope and the same \(p\) as the first: the same line."}[case]
    s = f"{why} Answer: <strong>{letter}</strong>"
    record('m67_s6_position', a1=-m, b1=1, c1=p, a2=a2, b2=b2, c2=c2, derived=('a1', 'b1'))
    return q, s, 'Write both lines as y = mx + p and compare the slopes, then p.', 2, o, letter


@practice_kind('K429')
def il6_meet_cartesian(tier):
    while True:
        P = (random.randint(-5, 5), random.randint(-5, 5)) if tier != D_ else (F(random.randint(-9, 9), random.choice((2, 3))),
                                                                              F(random.randint(-9, 9), random.choice((2, 3))))
        a1, b1, a2, b2 = (random.choice(NONUNIT) for _ in range(4))
        if tier == F_:
            a1 = 1                          # foundational: x is ready to be made the subject of the first equation
        if a1 * b2 - a2 * b1 == 0:
            continue
        c1, c2 = a1 * P[0] + b1 * P[1], a2 * P[0] + b2 * P[1]
        if F(c1).denominator == 1 and F(c2).denominator == 1 and P[0] != P[1]:
            break
    c1, c2 = int(c1), int(c2)
    q = rf"Find the point where the lines \({_eq(a1, b1, c1)}\) and \({_eq(a2, b2, c2)}\) meet."
    if tier == F_:
        s = (rf"From the first equation, \(x = {c1}{-b1:+d}y\). Put it into the second: "
             rf"\({a2}({c1}{-b1:+d}y){b2:+d}y = {c2}\), so \(y = {P[1]}\). Then \(x = {c1}{-b1:+d}\times({P[1]}) = {P[0]}\). "
             rf"The point is \({_pt('', P)}\).")
    else:
        s = (rf"Solve the two equations together (eliminate \(x\) or \(y\)): \(x = {frac_tex(F(P[0]))}\) and "
             rf"\(y = {frac_tex(F(P[1]))}\). Check in both equations. The point is \({_pt('', P)}\).")
    record('m67_s6_meet', a1=a1, b1=b1, c1=c1, a2=a2, b2=b2, c2=c2)
    return practice(q, s, 'Multiply the equations so that x (or y) has opposite numbers, then add them.', 2, _k(P),
                    atype='point', fmt='e.g. (3, −1)', answer_slips=_slips((_k((P[1], P[0])), 'k67.meet_swapped')))


@practice_kind('K430')
def il6_meet_param(tier):
    while True:
        A, u = _pair(), _dir()
        t0 = random.randint(-3, 3)
        P = (A[0] + t0 * u[0], A[1] + t0 * u[1])
        form = {F_: 'axis', I_: 'cart', D_: 'param'}[tier]
        if form == 'axis':                  # foundational: the other line is x = k or y = k
            which = random.choice((0, 1))
            a, b, c = (1, 0, P[0]) if which == 0 else (0, 1, P[1])
            var = 'xy'[which]
            q = rf"Find the point where the line \({_param_tex(A, u)}\) meets the line \({_eq(a, b, c)}\)."
            s = (rf"On the line \({var} = {c}\): \({A[which]}{u[which]:+d}t = {c}\), so \(t = {t0}\). Put it back: "
                 rf"the point is \(({P[0]},\,{P[1]})\).").replace('+1t', '+t').replace('-1t', '-t')
            record('m67_s6_meet_param', form='cart', ax=A[0], ay=A[1], u1=u[0], u2=u[1], a=a, b=b, c=c,
                   derived=('a', 'b'))
        elif form == 'cart':
            a, b = random.choice(NONUNIT), random.choice(NONUNIT)
            if a * u[0] + b * u[1] == 0:
                continue
            c = a * P[0] + b * P[1]
            q = (rf"Find the point where the line \({_param_tex(A, u)}\) meets the line \({_eq(a, b, c)}\).")
            s = (rf"Put \(x\) and \(y\) into \({_eq(a, b, c)}\) and solve for \(t\): \(t = {t0}\). Then the point is "
                 rf"\(({P[0]},\,{P[1]})\).")
            record('m67_s6_meet_param', form=form, ax=A[0], ay=A[1], u1=u[0], u2=u[1], a=a, b=b, c=c)
        else:
            v = _dir()
            if u[0] * v[1] - u[1] * v[0] == 0:
                continue
            s0 = random.randint(-3, 3)
            B = (P[0] - s0 * v[0], P[1] - s0 * v[1])
            q = (rf"Find the point where the lines \({_param_tex(A, u)}\) and \({_param_tex(B, v, 's')}\) meet.")
            s = (rf"Set the \(x\)-coordinates equal and the \(y\)-coordinates equal: two equations in \(s\) and \(t\). They give "
                 rf"\(t = {t0}\) and \(s = {s0}\), and both give the point \(({P[0]},\,{P[1]})\).")
            record('m67_s6_meet_param', form=form, ax=A[0], ay=A[1], u1=u[0], u2=u[1], bx=B[0], by=B[1], v1=v[0], v2=v[1])
        break
    return practice(q, s, 'Put the parametric x and y into the other equation (or set the coordinates equal), solve for '
                    'the parameter, then put it back.', 2, _k(P), atype='point', fmt='e.g. (3, −1)')


_CONC_WORDS = ('They are concurrent (they meet at one point)', 'They form a triangle', 'Two of them are parallel')


@mcq_kind('K431')
def il6_concurrent(tier):
    while True:
        P = (random.randint(-4, 4), random.randint(-4, 4))
        lines = []
        for _ in range(2):
            a, b = random.choice(NONUNIT), random.choice(NONUNIT)
            lines.append((a, b, a * P[0] + b * P[1]))
        (a1, b1, _c1), (a2, b2, _c2) = lines
        if a1 * b2 - a2 * b1 == 0:
            continue
        case = random.choice(('conc', 'tri') if tier == I_ else ('par', 'conc', 'tri'))
        a3, b3 = random.choice(NONUNIT), random.choice(NONUNIT)
        if tier == D_ and case != 'par':
            b3 = -1                         # difficult: the third line is given as y = mx + p
        if case == 'par':
            a3, b3 = 2 * a1, 2 * b1
            c3 = a3 * P[0] + b3 * P[1] + random.choice((1, 3, -2))
        else:
            c3 = a3 * P[0] + b3 * P[1] + (0 if case == 'conc' else random.choice((1, 2, -1, -3)))
            if any(a3 * bb - b3 * aa == 0 for aa, bb, _ in lines):
                continue
        break
    lines.append((a3, b3, c3))
    right = _CONC_WORDS[('conc', 'tri', 'par').index(case)]
    notes = {_CONC_WORDS[0]: 'k67.concurrent_check_third'} if case == 'tri' else \
        ({_CONC_WORDS[1]: 'k67.concurrent_check_third'} if case == 'conc' else {})
    o, letter = _fixed_options(list(_CONC_WORDS), right, notes)
    slope_form = tier == D_ and case != 'par'
    shown = [_eq(*ln) for ln in lines]
    if slope_form:
        shown[2] = rf"y = {_line_y(F(a3), F(-c3))[1]}"
    eqs = r'\), \('.join(shown)
    q = rf"How do the three lines \({eqs}\) lie?"
    if case == 'par':
        s = rf"The left side of the third equation is 2 times the left side of the first, and the right side is not: they are parallel."
    elif slope_form:
        s = (rf"The first two lines meet at \(({P[0]},\,{P[1]})\). Put \(x = {P[0]}\) into the third: "
             rf"\(y = {a3}\times({P[0]}){-c3:+d} = {a3 * P[0] - c3}\), "
             + (rf"which is \({P[1]}\). So the three lines are concurrent." if case == 'conc' else
                rf"not \({P[1]}\). So they form a triangle."))
    else:
        s = (rf"The first two lines meet at \(({P[0]},\,{P[1]})\). Put it into the third: \({a3}\times({P[0]}){b3:+d}\times({P[1]}) "
             rf"= {a3 * P[0] + b3 * P[1]}\), {'which is' if case == 'conc' else 'not'} \({c3}\). "
             + ('So the three lines are concurrent.' if case == 'conc' else 'So they form a triangle.'))
    s += f" Answer: <strong>{letter}</strong>"
    rec = {}
    for n, (a, b, c) in enumerate(lines, 1):
        rec.update({f'a{n}': a, f'b{n}': b, f'c{n}': c})
    record('m67_s6_concurrent', **rec, derived=('b3', 'c3') if slope_form else ())
    return q, s, ('First check whether two left sides are multiples of each other (parallel lines); if not, find where two '
                  'of the lines meet and put that point into the third equation.'), 2, o, letter


# =====================================================================================================================
# 5p_scalar_product
# =====================================================================================================================

@practice_kind('K436')
def sp6_dot(tier):
    if tier == I_:
        return _dot_points()
    u, v = _pair(), _pair()
    d = u[0] * v[0] + u[1] * v[1]
    q = rf"\(\vec{{u}} = {_col(u)}\) and \(\vec{{v}} = {_col(v)}\). Find \(\vec{{u}}\cdot\vec{{v}}\)."
    s = rf"Multiply the first components and the second components, and add: \({u[0]}\times{par(v[0])}+{par(u[1])}\times{par(v[1])} = {d}\)."
    record('m67_s6_dot', u1=u[0], u2=u[1], v1=v[0], v2=v[1])
    return practice(q, s, 'u·v = (first × first) + (second × second).', 1, str(d), atype='number',
                    answer_slips=_slips((str(u[0] * v[1] + u[1] * v[0]), 'k67.dot_cross_terms')))


def _triangle_pts():
    while True:
        A, B, C = _pair(), _pair(), _pair()
        u, v = (B[0] - A[0], B[1] - A[1]), (C[0] - A[0], C[1] - A[1])
        if any(u) and any(v) and u[0] * v[1] - u[1] * v[0] != 0 and max(map(abs, u + v)) <= 9:
            return A, B, C, u, v


def _dot_points():
    """The scalar product AB·AC from three points, and the type of the angle at A from its sign."""
    while True:
        A, B, C, u, v = _triangle_pts()
        d = u[0] * v[0] + u[1] * v[1]
        wrong = B[0] * C[0] + B[1] * C[1]
        if wrong != d:
            break
    q = (rf"\(A({A[0]},\,{A[1]})\), \(B({B[0]},\,{B[1]})\) and \(C({C[0]},\,{C[1]})\). "
         rf"Find \(\vec{{AB}}\cdot\vec{{AC}}\).")
    kind = 'acute' if d > 0 else 'a right angle' if d == 0 else 'obtuse'
    s = (rf"First the vectors: \(\vec{{AB}} = {_col(u)}\) and \(\vec{{AC}} = {_col(v)}\). Then "
         rf"\({u[0]}\times{par(v[0])}+{par(u[1])}\times{par(v[1])} = {d}\). "
         + (rf"The sign tells you the angle \(BAC\): it is {kind}." if d else
            r"It is 0, so the angle \(BAC\) is a right angle."))
    record('m67_s6_dot', form='points', ax=A[0], ay=A[1], bx=B[0], by=B[1], cx=C[0], cy=C[1])
    return practice(q, s, 'Work out the vectors AB and AC first (end minus start), then multiply and add.', 2, str(d),
                    atype='number', answer_slips=_slips((str(wrong), 'k67.dot_points_not_vectors'),
                                                        (str(u[0] * v[1] + u[1] * v[0]), 'k67.dot_cross_terms')))


@practice_kind('K437')
def sp6_perp_k(tier):
    while True:
        if tier == F_:
            u, v = ((1, 0), (0, random.choice(NONUNIT))), ((0, random.choice(NONUNIT)), (0, random.choice(NONUNIT)))
        elif tier == I_:
            u, v = ((random.choice((1, 2)), random.randint(-3, 3)), (0, random.choice(NONUNIT))), \
                ((0, random.choice(NONUNIT)), (0, random.choice(NONUNIT)))
        else:
            u, v = ((random.choice((1, 2)), random.randint(-3, 3)), (0, random.choice(NONUNIT))), \
                ((0, random.choice(NONUNIT)), (random.choice((1, -1)), random.randint(-3, 3)))
        k = sp.Symbol('k')
        cu = [p * k + c for p, c in u]
        cv = [p * k + c for p, c in v]
        eq = sp.expand(cu[0] * cv[0] + cu[1] * cv[1])
        sols = [s_ for s_ in sp.solve(eq, k) if s_.is_Rational]
        if len(sols) == 1 and sp.degree(eq, k) == 1:
            kv = F(int(sols[0].p), int(sols[0].q))
            if abs(kv.numerator) <= 30:
                break
    ut, vt = [_lin_k(*pq) for pq in u], [_lin_k(*pq) for pq in v]
    q = (rf"\(\vec{{u}} = \left(\begin{{array}}{{c}}{ut[0]}\\ {ut[1]}\end{{array}}\right)\) and "
         rf"\(\vec{{v}} = \left(\begin{{array}}{{c}}{vt[0]}\\ {vt[1]}\end{{array}}\right)\). Find \(k\) so that "
         rf"\(\vec{{u}}\) and \(\vec{{v}}\) are perpendicular.")
    s = (rf"Perpendicular when \(\vec{{u}}\cdot\vec{{v}} = 0\): \(({ut[0]})({vt[0]})+({ut[1]})({vt[1]}) = 0\), that is "
         rf"\({tex(eq)} = 0\), so \(k = {frac_tex(kv)}\).")
    record('m67_s6_perp_k', u1p=u[0][0], u1q=u[0][1], u2p=u[1][0], u2q=u[1][1], v1p=v[0][0], v1q=v[0][1],
           v2p=v[1][0], v2q=v[1][1], derived=('u1p', 'u1q', 'u2p', 'v1p', 'v1q', 'v2p'))
    return practice(q, s, 'Set the scalar product equal to 0 and solve for k.', 2, _num_key(kv), atype='fraction',
                    answer_slips=_slips((_num_key(-kv) if kv else None, 'k67.perp_sign')))


def _angle_deg(u, v):
    c = (u[0] * v[0] + u[1] * v[1]) / (math.hypot(*u) * math.hypot(*v))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


@practice_kind('K438')
def sp6_angle_vectors(tier):
    if tier == D_:
        return _angle_points()
    while True:
        u, v = _pair(), _pair()
        if any(u) and any(v) and u[0] * v[1] - u[1] * v[0] != 0:
            if tier == F_ and u[0] * v[0] + u[1] * v[1] < 0:
                continue
            if tier == I_ and u[0] * v[0] + u[1] * v[1] >= 0:      # intermediate: an obtuse angle (cos < 0)
                continue
            break
    ang = _angle_deg(u, v)
    dot = u[0] * v[0] + u[1] * v[1]
    q = (rf"Find the angle between \(\vec{{u}} = {_col(u)}\) and \(\vec{{v}} = {_col(v)}\), in degrees, to 1 decimal place.")
    s = (rf"\(\vec{{u}}\cdot\vec{{v}} = {dot}\), \(|\vec{{u}}| = \sqrt{{{u[0] ** 2 + u[1] ** 2}}}\), \(|\vec{{v}}| = "
         rf"\sqrt{{{v[0] ** 2 + v[1] ** 2}}}\). \(\cos\theta = \dfrac{{{dot}}}{{\sqrt{{{u[0] ** 2 + u[1] ** 2}}}\sqrt{{{v[0] ** 2 + v[1] ** 2}}}}}\), "
         rf"so \(\theta\approx {rounded(ang, 1)}°\).")
    record('m67_s6_angle_vec', u1=u[0], u2=u[1], v1=v[0], v2=v[1])
    return practice(q, s, 'cos θ = (u·v)/(|u||v|), then cos⁻¹ in degrees mode.', 2, rounded_key(rounded(ang, 1)),
                    atype='rounded', fmt='e.g. 63.4',
                    answer_slips=_slips((rounded_key(rounded(math.radians(ang), 1)), 'k67.angle_radians')))


def _angle_points():
    """The angle BAC of a triangle: the vectors AB and AC first."""
    A, B, C, u, v = _triangle_pts()
    ang = _angle_deg(u, v)
    dot = u[0] * v[0] + u[1] * v[1]
    q = (rf"\(A({A[0]},\,{A[1]})\), \(B({B[0]},\,{B[1]})\) and \(C({C[0]},\,{C[1]})\) are the vertices of a triangle. "
         rf"Find the angle \(BAC\), in degrees, to 1 decimal place.")
    s = (rf"The angle at \(A\) is the angle between \(\vec{{AB}} = {_col(u)}\) and \(\vec{{AC}} = {_col(v)}\). "
         rf"\(\vec{{AB}}\cdot\vec{{AC}} = {dot}\), \(AB = \sqrt{{{u[0] ** 2 + u[1] ** 2}}}\), \(AC = "
         rf"\sqrt{{{v[0] ** 2 + v[1] ** 2}}}\). \(\cos\theta = \dfrac{{{dot}}}{{\sqrt{{{u[0] ** 2 + u[1] ** 2}}}"
         rf"\sqrt{{{v[0] ** 2 + v[1] ** 2}}}}}\), so \(\theta\approx {rounded(ang, 1)}°\).")
    record('m67_s6_angle_vec', form='points', ax=A[0], ay=A[1], bx=B[0], by=B[1], cx=C[0], cy=C[1])
    ob = _angle_deg((B[0], B[1]), (C[0], C[1])) if any(B) and any(C) else None
    slips = [(rounded_key(rounded(math.radians(ang), 1)), 'k67.angle_radians')]
    if ob is not None and rounded(ob, 1) != rounded(ang, 1):
        slips.append((rounded_key(rounded(ob, 1)), 'k67.angle_points_not_vectors'))
    return practice(q, s, 'Use the vectors AB and AC (from A), then cos θ = (u·v)/(|u||v|).', 3,
                    rounded_key(rounded(ang, 1)), atype='rounded', fmt='e.g. 63.4', answer_slips=_slips(*slips))


@practice_kind('K439')
def sp6_angle_lines(tier):
    if tier == D_:
        return _angle_lines_mixed()
    while True:
        a1, b1, a2, b2 = (random.choice(NONUNIT + (1, -1)) for _ in range(4))
        if a1 * b2 - a2 * b1 != 0 and a1 * a2 + b1 * b2 != 0:
            break
    c1, c2 = random.randint(-9, 9), random.randint(-9, 9)
    raw = _angle_deg((a1, b1), (a2, b2))
    ang = min(raw, 180 - raw)
    q = (rf"Find the acute angle between the lines \({_eq(a1, b1, c1)}\) and \({_eq(a2, b2, c2)}\), in degrees, to 1 "
         rf"decimal place.")
    s = (rf"Normal vectors: \({_col((a1, b1))}\) and \({_col((a2, b2))}\). \(\cos\theta = \dfrac{{|{a1 * a2 + b1 * b2}|}}"
         rf"{{\sqrt{{{a1 * a1 + b1 * b1}}}\sqrt{{{a2 * a2 + b2 * b2}}}}}\), so \(\theta\approx {rounded(ang, 1)}°\).")
    record('m67_s6_angle_lines', a1=a1, b1=b1, c1=c1, a2=a2, b2=b2, c2=c2)
    slips = [(rounded_key(rounded(180 - ang, 1)), 'k67.angle_obtuse_lines')] if rounded(180 - ang, 1) != rounded(ang, 1) else []
    return practice(q, s, 'Use the normal vectors (a, b) of the two lines, with |u·v| so that the angle is at most 90°.', 2,
                    rounded_key(rounded(ang, 1)), atype='rounded', fmt='e.g. 63.4', answer_slips=_slips(*slips))


def _angle_lines_mixed():
    """One line parametric (a direction vector), the other ax + by = c (a normal vector): turn one into the other."""
    while True:
        A, u = _pair(), _dir()
        a2, b2 = random.choice(NONUNIT + (1, -1)), random.choice(NONUNIT + (1, -1))
        d = (-b2, a2)                               # a direction vector of the second line
        if u[0] * d[1] - u[1] * d[0] != 0 and u[0] * d[0] + u[1] * d[1] != 0:
            break
    c2 = random.randint(-9, 9)
    raw = _angle_deg(u, d)
    ang = min(raw, 180 - raw)
    q = (rf"Find the acute angle between the lines \({_param_tex(A, u)}\) and \({_eq(a2, b2, c2)}\), in degrees, to 1 "
         rf"decimal place.")
    dd = u[0] * d[0] + u[1] * d[1]
    s = (rf"The first line has the direction vector \({_col(u)}\). The second has the normal vector \({_col((a2, b2))}\), "
         rf"so the direction vector \({_col(d)}\). Use the two directions: \(\cos\theta = \dfrac{{|{dd}|}}"
         rf"{{\sqrt{{{u[0] ** 2 + u[1] ** 2}}}\sqrt{{{d[0] ** 2 + d[1] ** 2}}}}}\), so \(\theta\approx {rounded(ang, 1)}°\).")
    a1, b1 = u[1], -u[0]
    record('m67_s6_angle_lines', form='mixed', a1=a1, b1=b1, c1=a1 * A[0] + b1 * A[1], a2=a2, b2=b2, c2=c2,
           derived=('a1', 'b1', 'c1'))
    slips = [(rounded_key(rounded(90 - ang, 1)), 'k67.angle_normal_direction')]
    if rounded(180 - ang, 1) != rounded(ang, 1):
        slips.append((rounded_key(rounded(180 - ang, 1)), 'k67.angle_obtuse_lines'))
    return practice(q, s, 'Use two direction vectors (or two normal vectors), never one of each.', 3,
                    rounded_key(rounded(ang, 1)), atype='rounded', fmt='e.g. 63.4',
                    answer_slips=_slips(*[sl for sl in slips if sl[0] != rounded_key(rounded(ang, 1))]))


_PP_WORDS = ('Parallel', 'Perpendicular', 'Neither')


@mcq_kind('K440')
def sp6_parallel_perp(tier):
    if tier == I_:
        return _par_perp_mixed()
    a, b = random.choice(NONUNIT), random.choice(NONUNIT)
    case = random.choice(('par', 'perp', 'neither'))
    k = random.choice((2, 3, -1, -2))
    if case == 'par':
        a2, b2 = k * a, k * b
    elif case == 'perp':
        a2, b2 = k * b, -k * a
    else:
        while abs(a) == abs(b):                          # slopes 1 and −1 would be perpendicular
            b = random.choice(NONUNIT)
        a2, b2 = a, -b                                   # slopes m and −m: a trap, neither
    c1, c2 = random.randint(-9, 9), random.randint(-9, 9)
    if case == 'par' and c2 == k * c1:
        c2 += 1
    right = _PP_WORDS[('par', 'perp', 'neither').index(case)]
    notes = {'Perpendicular': 'k67.perp_negative_slope'} if case == 'neither' else {}
    o, letter = _fixed_options(list(_PP_WORDS), right, notes)
    q = rf"Are the lines \({_eq(a, b, c1)}\) and \({_eq(a2, b2, c2)}\) parallel, perpendicular or neither?"
    dot = a * a2 + b * b2
    s = (rf"Normal vectors \({_col((a, b))}\) and \({_col((a2, b2))}\): "
         + ('one is a multiple of the other, so the lines are parallel.' if case == 'par' else
            rf"their scalar product is \({dot}\), so the lines are perpendicular." if case == 'perp' else
            rf"they are not multiples, and their scalar product is \({dot}\neq 0\): neither.")
         + f" Answer: <strong>{letter}</strong>")
    record('m67_s6_par_perp', a1=a, b1=b, c1=c1, a2=a2, b2=b2, c2=c2)
    return q, s, 'Parallel: normal vectors are multiples. Perpendicular: their scalar product is 0.', 1, o, letter


def _par_perp_mixed():
    """A parametric line (direction u) against ax + by = c (normal n): parallel when u·n = 0, perpendicular when u ∥ n."""
    A, u = _pair(), _dir()
    case = random.choice(('par', 'perp', 'neither'))
    k = random.choice((1, 2, -1, 3))
    if case == 'par':
        a2, b2 = k * u[1], -k * u[0]
    elif case == 'perp':
        a2, b2 = k * u[0], k * u[1]
    else:
        while True:
            a2, b2 = random.choice(NONUNIT + (1,)), random.choice(NONUNIT + (1,))
            if a2 * u[0] + b2 * u[1] != 0 and a2 * u[1] - b2 * u[0] != 0:
                break
    c2 = random.randint(-9, 9)
    right = _PP_WORDS[('par', 'perp', 'neither').index(case)]
    notes = {'Perpendicular': 'k67.direction_vs_normal'} if case == 'par' else \
        {'Parallel': 'k67.direction_vs_normal'} if case == 'perp' else {}
    o, letter = _fixed_options(list(_PP_WORDS), right, notes)
    q = rf"Are the lines \({_param_tex(A, u)}\) and \({_eq(a2, b2, c2)}\) parallel, perpendicular or neither?"
    n = (a2, b2)
    dot = u[0] * a2 + u[1] * b2
    s = (rf"The first line has the direction vector \(\vec{{u}} = {_col(u)}\); the second has the normal vector "
         rf"\(\vec{{n}} = {_col(n)}\). "
         + (rf"\(\vec{{u}}\cdot\vec{{n}} = 0\): the direction of the first line is perpendicular to the normal of the "
            r"second, so the lines are parallel." if case == 'par' else
            r"\(\vec{u}\) is a multiple of \(\vec{n}\): the first line goes along the normal of the second, so the "
            r"lines are perpendicular." if case == 'perp' else
            rf"\(\vec{{u}}\cdot\vec{{n}} = {dot}\neq 0\) and \(\vec{{u}}\) is not a multiple of \(\vec{{n}}\): neither.")
         + f" Answer: <strong>{letter}</strong>")
    a1, b1 = u[1], -u[0]
    record('m67_s6_par_perp', form='mixed', a1=a1, b1=b1, c1=a1 * A[0] + b1 * A[1], a2=a2, b2=b2, c2=c2,
           derived=('a1', 'b1', 'c1') + _small(('a2', a2), ('b2', b2)))
    return q, s, 'A direction vector is perpendicular to a normal vector: compare like with like.', 2, o, letter


def _perp_to_ab():
    """Difficult: perpendicular to the line through two points, so the slope of AB comes first."""
    while True:
        A, B, P = _pair(), _pair(), _pair()
        dx, dy = B[0] - A[0], B[1] - A[1]
        if dx and dy and P not in (A, B):
            break
    m_ab = F(dy, dx)
    m = -1 / m_ab
    p = P[1] - m * P[0]
    k_, t_ = _line_y(m, p)
    q = (rf"Find the line through \({_pt('P', P)}\) perpendicular to the line through \({_pt('A', A)}\) and "
         rf"\({_pt('B', B)}\). Give it as \(y = mx+p\).")
    m_tex = frac_tex(m) if m >= 0 else r'\left(' + frac_tex(m) + r'\right)'
    s = (rf"The slope of \(AB\) is \(\dfrac{{{B[1]}-({A[1]})}}{{{B[0]}-({A[0]})}} = {frac_tex(m_ab)}\). A perpendicular "
         rf"line has slope \(-\dfrac{{1}}{{{frac_tex(m_ab)}}} = {frac_tex(m)}\); through \(P\): "
         rf"\(p = {P[1]}-{m_tex}\times{par(P[0])} = {frac_tex(p)}\). So \(y = {t_}\).")
    a, b = dy, -dx
    record('m67_s6_line_through', a=a, b=b, c=a * A[0] + b * A[1], px=P[0], py=P[1], rel_word='perpendicular',
           derived=('a', 'b', 'c'))
    return practice(q, s, 'The slope of AB first; a perpendicular line has slope −1/m.', 3, k_, atype='expression',
                    fmt='e.g. y = 2x − 3',
                    answer_slips=_slips((_line_y(m_ab, P[1] - m_ab * P[0])[0], 'k67.parallel_perp_swapped')))


@practice_kind('K441')
def sp6_line_through(tier):
    while True:
        a, b = random.choice(NONUNIT), random.choice(NONUNIT)
        P = _pair()
        # foundational: parallel; intermediate: perpendicular; difficult: perpendicular to the line through A and B
        rel = 'parallel' if tier == F_ else 'perpendicular'
        m = F(-a, b) if rel == 'parallel' else F(b, a)
        if tier != D_ and m.denominator != 1 and random.random() < 0.7:
            continue
        break
    if tier == D_:
        return _perp_to_ab()
    c = random.randint(-9, 9)
    p = P[1] - m * P[0]
    k_, t_ = _line_y(m, p)
    m_tex = frac_tex(m) if m >= 0 else r'\left(' + frac_tex(m) + r'\right)'
    q = rf"Find the line through \({_pt('P', P)}\) {rel} to \({_eq(a, b, c)}\). Give it as \(y = mx+p\)."
    s = (rf"The slope of \({_eq(a, b, c)}\) is \({frac_tex(F(-a, b))}\). "
         + (rf"A parallel line has the same slope" if rel == 'parallel' else
            rf"A perpendicular line has slope \(-\dfrac{{1}}{{m}} = {frac_tex(m)}\)")
         + rf"; through \(P\): \(p = {P[1]}-{m_tex}\times{par(P[0])} = {frac_tex(p)}\). "
           rf"So \(y = {t_}\).")
    record('m67_s6_line_through', a=a, b=b, c=c, px=P[0], py=P[1], rel_word=rel)
    mo = F(b, a) if rel == 'parallel' else F(-a, b)
    return practice(q, s, 'Parallel: the same slope. Perpendicular: the slopes multiply to −1.', 2, k_, atype='expression',
                    fmt='e.g. y = 2x − 3', answer_slips=_slips((_line_y(mo, P[1] - mo * P[0])[0], 'k67.parallel_perp_swapped')))


@practice_kind('K442')
def sp6_right_triangle(tier):
    B = _pair()
    while True:
        u = _pair()
        if any(u) and u[1]:
            break
    k = random.choice((1, 2, -1, -2))
    v = (-u[1] * k, u[0] * k)
    A, C = (B[0] + u[0], B[1] + u[1]), (B[0] + v[0], B[1] + v[1])
    if tier == I_:
        area = F(abs(u[0] * v[1] - u[1] * v[0]), 2)
        q = (rf"\({_pt('A', A)}\), \({_pt('B', B)}\) and \({_pt('C', C)}\). Show that the triangle has a right angle at "
             rf"\(B\), and find its area.")
        s = (rf"\(\vec{{BA}} = {_col(u)}\) and \(\vec{{BC}} = {_col(v)}\): \(\vec{{BA}}\cdot\vec{{BC}} = 0\), so the angle at \(B\) "
             rf"is right. Area \(= \dfrac{{1}}{{2}}BA\times BC = {_num_tex(area)}\).")
        record('m67_s6_right_triangle', form='area', ax=A[0], ay=A[1], bx=B[0], by=B[1], cx=C[0], cy=C[1])
        return practice(q, s, 'Show BA·BC = 0; the area is half the product of the two sides at the right angle.', 3,
                        _num_key(area), atype='fraction', answer_slips=_slips((_num_key(2 * area), 'k67.area_no_half')))
    kk = C[1]
    q = (rf"\({_pt('A', A)}\), \({_pt('B', B)}\) and \(C({C[0]},\,k)\). Find \(k\) so that the triangle has a right angle at \(B\).")
    s = (rf"\(\vec{{BA}} = {_col(u)}\) and \(\vec{{BC}} = \left(\begin{{array}}{{c}}{v[0]}\\ k{-B[1]:+d}\end{{array}}\right)\). "
         rf"\(\vec{{BA}}\cdot\vec{{BC}} = 0\) gives \(k = {kk}\).").replace('k+0', 'k')
    record('m67_s6_right_triangle', form='k', ax=A[0], ay=A[1], bx=B[0], by=B[1], cx=C[0])
    return practice(q, s, 'A right angle at B means BA·BC = 0: write it with k and solve.', 3, str(kk), atype='number')


# =====================================================================================================================
# 5p_projection_distances
# =====================================================================================================================

def _perp(u):
    return (-u[1], u[0])


@practice_kind('K444')
def pd6_projection_vector(tier):
    A, u = _pair(), _dir()
    if tier == F_:                        # foundational: the line goes through the origin, so H = t·u
        A = (0, 0)
    if tier == D_:                        # H with halves, P whole: u with two odd components, t and the step both halves
        while u[0] % 2 == 0 or u[1] % 2 == 0:
            u = _dir()
        t0, sN = F(random.choice((-3, -1, 1, 3)), 2), F(random.choice((-3, -1, 1, 3)), 2)
    else:
        t0, sN = F(random.randint(-3, 3)), random.choice((1, 2, -1, -2))
    H = (A[0] + t0 * u[0], A[1] + t0 * u[1])
    n = _perp(u)
    P = (H[0] + sN * n[0], H[1] + sN * n[1])
    if tier == F_:
        q = (rf"The line \(d\) through the origin has vector equation \(\vec{{r}} = t{_col(u)}\). Find the projection "
             rf"\(H\) of the point \({_pt('P', P)}\) on \(d\).")
        pu, uu = P[0] * u[0] + P[1] * u[1], u[0] ** 2 + u[1] ** 2
        s = (rf"\(H = t\vec{{u}}\) with \(\vec{{PH}}\cdot\vec{{u}} = 0\), which gives "
             rf"\(t = \dfrac{{\vec{{OP}}\cdot\vec{{u}}}}{{|\vec{{u}}|^2}} = \dfrac{{{pu}}}{{{uu}}} = {frac_tex(t0)}\), so "
             rf"\(H = {frac_tex(t0)}{_col(u)} = {_pt('', H)}\).")
    else:
        q = (rf"The line \(d\) has vector equation \(\vec{{r}} = {_col(A)}+t{_col(u)}\). Find the projection \(H\) of the "
             rf"point \({_pt('P', P)}\) on \(d\).")
        s = (rf"\(H = ({_lt(A[0], u[0])},\,{_lt(A[1], u[1])})\) and \(\vec{{PH}}\cdot\vec{{u}} = 0\). This gives "
             rf"\(t = {frac_tex(t0)}\), so \(H = {_pt('', H)}\).")
    record('m67_s6_proj_vec', ax=A[0], ay=A[1], u1=u[0], u2=u[1], px=P[0], py=P[1])
    return practice(q, s, 'Write H with the unknown t; then the vector PH is perpendicular to the direction vector.', 3,
                    _k(H), atype='point', fmt='e.g. (3/2, −1)')


@practice_kind('K445')
def pd6_projection_cartesian(tier):
    a, b = random.choice(NONUNIT + (1, -1)), random.choice(NONUNIT + (1, -1))
    if tier == D_:                          # difficult: the line is given as y = mx + p (b = −1)
        b = -1
    H = _pair()
    c = a * H[0] + b * H[1]
    sN = random.choice((1, 2, -1, -2))
    P = (H[0] - sN * a, H[1] - sN * b)
    t = F(c - a * P[0] - b * P[1], a * a + b * b)
    s = (rf"The perpendicular from \(P\) has the direction of the normal vector \({_col((a, b))}\): \(x = {_lt(P[0], a)}\), "
         rf"\(y = {_lt(P[1], b)}\). Put them into the equation: \(t = {frac_tex(t)}\), so \(H = {_pt('', H)}\).")
    if tier == D_:
        q = rf"Find the projection \(H\) of \({_pt('P', P)}\) on the line \(y = {_line_y(F(a), F(-c))[1]}\)."
        s = rf"Write the line as \({_eq(a, b, c)}\): its normal vector is \({_col((a, b))}\). " + s
        record('m67_s6_proj_cart', a=a, b=b, c=c, px=P[0], py=P[1], derived=('b', 'c'))
    else:
        q = rf"Find the projection \(H\) of \({_pt('P', P)}\) on the line \({_eq(a, b, c)}\)."
        record('m67_s6_proj_cart', a=a, b=b, c=c, px=P[0], py=P[1])
    slip = (P[0] - t * a, P[1] - t * b)
    return practice(q, s, 'Go from P along the normal vector (a, b): x = x_P + ta, y = y_P + tb, then solve for t.', 3,
                    _k(H), atype='point', fmt='e.g. (3, −1)', answer_slips=_slips((_k(slip), 'k67.projection_t_sign')))


@practice_kind('K446')
def pd6_distance(tier):
    while True:
        if tier == F_:
            a, b = random.choice(((3, 4), (4, 3), (6, 8), (5, 12), (4, -3), (3, -4)))
        elif tier == I_:
            a, b = random.choice(NONUNIT + (1,)), random.choice(NONUNIT + (1,))
        else:                               # difficult: the line is given as y = mx + p, so b = −1
            a, b = random.choice(NONUNIT), -1
        c, P = random.randint(-9, 9), _pair()
        top = a * P[0] + b * P[1] - c
        n = a * a + b * b
        if top and (tier == F_ or math.isqrt(n) ** 2 != n):
            break
    d = sp.radsimp(sp.Integer(abs(top)) / sp.sqrt(n))      # nsimplify here gave a wrong key now and then
    if tier == D_:
        line = rf"y = {_line_y(F(a), F(-c))[1]}"
        q = rf"Find the distance from \({_pt('P', P)}\) to the line \({line}\). Give the exact value."
        s = (rf"First write the line as \(ax+by = c\): \({_eq(a, b, c)}\). Then "
             rf"\(d = \dfrac{{|ax_P+by_P-c|}}{{\sqrt{{a^2+b^2}}}} = \dfrac{{|{top}|}}{{\sqrt{{{n}}}}} = {tex(d)}\).")
        record('m67_s6_point_line', a=a, b=b, c=c, px=P[0], py=P[1], derived=('b', 'c'))
    else:
        q = rf"Find the distance from \({_pt('P', P)}\) to the line \({_eq(a, b, c)}\). Give the exact value."
        s = (rf"\(d = \dfrac{{|ax_P+by_P-c|}}{{\sqrt{{a^2+b^2}}}} = \dfrac{{|{top}|}}{{\sqrt{{{n}}}}} = {tex(d)}\).")
        record('m67_s6_point_line', a=a, b=b, c=c, px=P[0], py=P[1])
    return practice(q, s, 'd = |ax + by − c|/√(a² + b²), with the coordinates of P.', 2, key(d), atype='exact_value',
                    fmt='e.g. 3√5/5', answer_slips=_slips((_num_key(F(abs(top), n)), 'k67.distance_square_norm')))


@practice_kind('K447')
def pd6_parallel_distance(tier):
    while True:
        a, b = random.choice(NONUNIT + (1,)), random.choice(NONUNIT + (1,))
        k = random.choice((2, 3, -2)) if tier == D_ else 1     # intermediate: the same a and b already
        c1, c2 = random.randint(-9, 9), random.randint(-12, 12)
        if F(c2, k) != c1:
            break
    n = a * a + b * b
    d = sp.radsimp(sp.Abs(sp.Rational(c2, k) - c1) / sp.sqrt(n))
    q = (rf"Find the distance between the parallel lines \({_eq(a, b, c1)}\) and \({_eq(k * a, k * b, c2)}\). "
         rf"Give the exact value.")
    if k == 1:
        s = (rf"The two equations have the same \(a\) and \(b\), so "
             rf"\(d = \dfrac{{|c_1-c_2|}}{{\sqrt{{a^2+b^2}}}} = \dfrac{{|{c1}-({c2})|}}{{\sqrt{{{n}}}}} = {tex(d)}\).")
    else:
        s = (rf"Divide the second equation by \({k}\): \({_eq(a, b, '')}{frac_tex(F(c2, k))}\). Then "
             rf"\(d = \dfrac{{|c_1-c_2|}}{{\sqrt{{a^2+b^2}}}} = \dfrac{{|{c1}-({frac_tex(F(c2, k))})|}}{{\sqrt{{{n}}}}} = {tex(d)}\).")
    record('m67_s6_parallel_dist', a=a, b=b, c1=c1, k=k, c2=c2, derived=('k',))
    slip = sp.radsimp(sp.Abs(c2 - c1) / sp.sqrt(n))
    slips = [(key(slip), 'k67.parallel_same_ab')] if k != 1 else \
        [(key(sp.radsimp(sp.Abs(c2 - c1) / sp.Integer(n))), 'k67.distance_square_norm')]
    return practice(q, s, 'Write both equations with the same a and b first; then d = |c₁ − c₂|/√(a² + b²).',
                    3 if k != 1 else 2, key(d), atype='exact_value', fmt='e.g. 3√5/5', answer_slips=_slips(*slips))


@practice_kind('K448')
def pd6_reflection(tier):
    a, b = random.choice(NONUNIT + (1, -1)), random.choice(NONUNIT + (1, -1))
    H = _pair()
    c = a * H[0] + b * H[1]
    sN = random.choice((1, -1))
    P = (H[0] - sN * a, H[1] - sN * b)
    R = (2 * H[0] - P[0], 2 * H[1] - P[1])
    q = rf"Find the reflection \(P'\) of \({_pt('P', P)}\) in the line \({_eq(a, b, c)}\)."
    s = (rf"First the projection: along the normal \({_col((a, b))}\) from \(P\), \(H = {_pt('', H)}\). \(H\) is the midpoint "
         rf"of \([PP']\), so \(P' = 2H-P = {_pt('', R)}\).")
    record('m67_s6_reflection', a=a, b=b, c=c, px=P[0], py=P[1])
    return practice(q, s, "Find the projection H of P; then P′ = 2H − P (H is the midpoint).", 3, _k(R), atype='point',
                    fmt='e.g. (3, −1)', answer_slips=_slips((_k(H), 'k67.reflection_is_h')))


# =====================================================================================================================
# 5p_velocity_vectors
# =====================================================================================================================

@practice_kind('K451')
def vv6_position(tier):
    r0, v = _pair(), _dir()
    t = random.choice((2, 3, 4, 5)) if tier == F_ else random.choice((F(1, 2), F(3, 2), F(5, 2), 6))
    P = (r0[0] + t * v[0], r0[1] + t * v[1])
    q = (rf"A boat starts at \({_pt('', r0)}\) (coordinates in km) and moves with constant velocity \({_col(v)}\) km/h. Find its position after "
         rf"\({_num_tex(F(t))}\) hours.")
    s = rf"\(\vec{{r}} = \vec{{r}}_0+t\vec{{v}}\) with \(t = {_num_tex(F(t))}\): the position is \({_pt('', P)}\)."
    record('m67_s6_position_v', x0=r0[0], y0=r0[1], v1=v[0], v2=v[1], t=_num_key(F(t)))
    return practice(q, s, 'Position = start + time × velocity.', 1, _k(P), atype='point', fmt='e.g. (7, −2)',
                    answer_slips=_slips((_k((r0[0] + v[0], r0[1] + v[1])), 'k67.param_t_missing')))


@practice_kind('K452')
def vv6_speed(tier):
    while True:
        v = _pair()
        n = v[0] ** 2 + v[1] ** 2
        if n and (tier == F_) == (math.isqrt(n) ** 2 == n):
            break
    sp_ = sp.sqrt(n)
    q = rf"An object moves with velocity \({_col(v)}\) m/s. Find its speed, in m/s. Give the exact value."
    s = rf"The speed is the length of the velocity vector: \(\sqrt{{{par(v[0])}^2+{par(v[1])}^2}} = {tex(sp_)}\) m/s."
    record('m67_s6_speed', v1=v[0], v2=v[1])
    return practice(q, s, 'Speed = length of the velocity vector = √(v₁² + v₂²).', 1, key(sp_), atype='exact_value',
                    fmt='e.g. 5 or 2√13', answer_slips=_slips((str(n), 'k67.distance_no_root')))


@practice_kind('K453')
def vv6_path(tier):
    while True:
        r0, v = _pair(), _dir()
        form = {F_: random.choice(('xaxis', 'yaxis')), I_: 'line', D_: 'dist'}[tier]
        if form == 'dist':                  # the first time the object is at distance R from O
            R, Pc = random.choice(((5, (3, 4)), (5, (4, 3)), (5, (5, 0)), (5, (0, 5)), (10, (6, 8)), (10, (8, 6)),
                                   (13, (5, 12)), (13, (12, 5))))
            Pc = (Pc[0] * random.choice((1, -1)), Pc[1] * random.choice((1, -1)))
            tt = random.randint(1, 4)
            r0 = (Pc[0] - tt * v[0], Pc[1] - tt * v[1])
            vv = v[0] ** 2 + v[1] ** 2
            other = F(-2 * (r0[0] * v[0] + r0[1] * v[1]), vv) - tt          # the other root of the quadratic
            if other == tt or max(abs(r0[0]), abs(r0[1])) > 12 or 0 <= other < tt:
                continue
            t = F(tt)
            break
        if form == 'xaxis' and v[1] and -r0[1] * v[1] > 0:
            t = F(-r0[1], v[1])
            break
        if form == 'yaxis' and v[0] and -r0[0] * v[0] > 0:
            t = F(-r0[0], v[0])
            break
        if form == 'line':
            a, b = random.choice(NONUNIT), random.choice(NONUNIT)
            den = a * v[0] + b * v[1]
            tt = random.randint(1, 5)
            if den:
                c = a * (r0[0] + tt * v[0]) + b * (r0[1] + tt * v[1])
                t = F(tt)
                break
    if form == 'dist':
        q = (rf"An object starts at \({_pt('', r0)}\) (coordinates in metres) and moves with velocity \({_col(v)}\) m/s. "
             rf"At what time is it first at a distance of {R} m from the origin \(O\)?")
        quad = sp.expand((r0[0] + sp.Symbol('t') * v[0]) ** 2 + (r0[1] + sp.Symbol('t') * v[1]) ** 2 - R * R)
        roots = sorted({tt, other})
        s = (rf"At time \(t\) the object is at \(({_lt(r0[0], v[0])},\,{_lt(r0[1], v[1])})\). Its distance from \(O\) is "
             rf"{R} when \(({_lt(r0[0], v[0])})^2+({_lt(r0[1], v[1])})^2 = {R * R}\), that is \({tex(quad)} = 0\), with "
             rf"the solutions \(t = {_num_tex(roots[0])}\) and \(t = {_num_tex(roots[1])}\). "
             + ('The time cannot be negative, so ' if other < 0 else 'The first time is the smaller one: ')
             + rf"\(t = {_num_tex(t)}\) s.")
        record('m67_s6_path_time', form=form, x0=r0[0], y0=r0[1], v1=v[0], v2=v[1], R=R)
        slips = [(_num_key(other), 'k67.path_other_root')] if other > 0 else []
    elif form == 'line':
        q = (rf"An object starts at \({_pt('', r0)}\) (coordinates in metres) and moves with velocity \({_col(v)}\) m/s. At what time does it reach "
             rf"the line \({_eq(a, b, c)}\)?")
        s = rf"Put \(x = {_lt(r0[0], v[0])}\) and \(y = {_lt(r0[1], v[1])}\) into the equation and solve: \(t = {_num_tex(t)}\) s."
        record('m67_s6_path_time', form=form, x0=r0[0], y0=r0[1], v1=v[0], v2=v[1], a=a, b=b, c=c)
        slips = []
    else:
        ax = 'x' if form == 'xaxis' else 'y'
        coord = 'y' if form == 'xaxis' else 'x'
        q = (rf"An object starts at \({_pt('', r0)}\) (coordinates in metres) and moves with velocity \({_col(v)}\) m/s. At what time does it cross "
             rf"the \({ax}\)-axis?")
        comp = (r0[1], v[1]) if form == 'xaxis' else (r0[0], v[0])
        s = rf"On the \({ax}\)-axis \({coord} = 0\): \({_lt(comp[0], comp[1])} = 0\), so \(t = {_num_tex(t)}\) s."
        record('m67_s6_path_time', form=form, x0=r0[0], y0=r0[1], v1=v[0], v2=v[1])
        oc = (r0[0], v[0]) if form == 'xaxis' else (r0[1], v[1])
        slips = [(_num_key(F(-oc[0], oc[1])), 'k67.axis_coordinate')] if oc[1] and F(-oc[0], oc[1]) != t else []
    return practice(q, s, 'Write x and y in terms of t; on the x-axis y = 0, on the y-axis x = 0.', 2, _num_key(t),
                    atype='fraction', answer_slips=_slips(*slips))


_COL_WORDS = ('They collide', 'Their paths cross, but they do not collide', 'Their paths do not cross')


@mcq_kind('K454')
def vv6_collide(tier):
    while True:
        P = _pair()
        u, w = _dir(), _dir()
        if u[0] * w[1] - u[1] * w[0] == 0:
            continue
        case = random.choice(('collide', 'cross') if tier == I_ else ('collide', 'cross', 'parallel'))
        delay = 0 if tier == I_ else random.choice((1, 2))      # difficult: the second object starts later
        t1 = random.randint(1, 4) + delay
        if delay:
            # the parameter of the second object at P: the trap is to read it as the time
            s2 = t1 - delay if case == 'collide' else t1
        else:
            s2 = t1 if case == 'collide' else t1 + random.choice((1, 2, -1)) if t1 > 1 else t1 + 1
        A = (P[0] - t1 * u[0], P[1] - t1 * u[1])
        if case == 'parallel':
            w = (2 * u[0], 2 * u[1])
            B = (A[0] + random.choice((1, 2)), A[1] - random.choice((1, 3)))
            if (B[0] - A[0]) * u[1] - (B[1] - A[1]) * u[0] == 0:
                continue
        else:
            B = (P[0] - s2 * w[0], P[1] - s2 * w[1])
        t2 = s2 + delay
        break
    right = _COL_WORDS[('collide', 'cross', 'parallel').index(case)]
    if delay:
        notes = {_COL_WORDS[0]: 'k67.collide_delay'} if case == 'cross' else \
            {_COL_WORDS[1]: 'k67.collide_delay'} if case == 'collide' else {}
        q = (rf"Two objects move with constant velocities, \(t\) in seconds. The first is at "
             rf"\(\vec{{r}}_1 = {_col(A)}+t{_col(u)}\). The second starts {delay} s later: for \(t\geq {delay}\) it is at "
             rf"\(\vec{{r}}_2 = {_col(B)}+(t-{delay}){_col(w)}\). Do they collide?")
    else:
        notes = {_COL_WORDS[0]: 'k67.collide_same_time'} if case == 'cross' else {}
        q = (rf"Two objects move with constant velocities: \(\vec{{r}}_1 = {_col(A)}+t{_col(u)}\) and "
             rf"\(\vec{{r}}_2 = {_col(B)}+t{_col(w)}\), with \(t\) in seconds. Do they collide?")
    o, letter = _fixed_options(list(_COL_WORDS), right, notes)
    if case == 'parallel':
        s = r"The velocities are multiples of each other and the paths are different lines: the paths are parallel and never cross."
    elif case == 'collide':
        s = rf"Setting the \(x\)-coordinates equal and the \(y\)-coordinates equal gives the same \(t = {t1}\) both times: they collide at \(({P[0]},\,{P[1]})\)."
    else:
        s = (rf"Setting \(\vec{{r}}_1 = \vec{{r}}_2\) gives no single \(t\): the objects are never at the same place at the same "
             rf"time. Their paths cross at \(({P[0]},\,{P[1]})\), reached at \(t = {t1}\) by the first and \(t = {t2}\) by the second.")
    if delay:
        s = rf"For the second object use \(t-{delay}\), not \(t\). " + s
    s += f" Answer: <strong>{letter}</strong>"
    record('m67_s6_collide', ax=A[0], ay=A[1], u1=u[0], u2=u[1], bx=B[0], by=B[1], w1=w[0], w2=w[1],
           **({'delay': delay} if delay else {}))
    return q, s, 'They collide only if they are at the same place at the same time: both coordinates must give the same t.', \
        2, o, letter


@practice_kind('K455')
def vv6_closest(tier):
    while True:
        D0, W = _pair(), _pair()
        ww = W[0] ** 2 + W[1] ** 2
        if not ww:
            continue
        t = F(-(D0[0] * W[0] + D0[1] * W[1]), ww)
        if t > 0 and t.denominator <= 10:
            break
    A, u = _pair(), _dir()
    B = (A[0] + D0[0], A[1] + D0[1])
    v = (u[0] + W[0], u[1] + W[1])
    q = (rf"Two objects move as \(\vec{{r}}_1 = {_col(A)}+t{_col(u)}\) and \(\vec{{r}}_2 = {_col(B)}+t{_col(v)}\), with \(t\) "
         rf"in hours. At what time are they closest?")
    s = (rf"\(\vec{{r}}_2-\vec{{r}}_1 = {_col(D0)}+t{_col(W)}\), so \(d(t)^2 = ({_lt(D0[0], W[0])})^2+({_lt(D0[1], W[1])})^2\), a "
         rf"quadratic in \(t\). Its vertex is at \(t = {_num_tex(t)}\) h.")
    record('m67_s6_closest', ax=A[0], ay=A[1], u1=u[0], u2=u[1], bx=B[0], by=B[1], v1=v[0], v2=v[1])
    return practice(q, s, 'Square the distance between them: d(t)² is a quadratic, smallest at its vertex.', 3, _num_key(t),
                    atype='fraction', answer_slips=_slips((_num_key(-t), 'k67.closest_sign')))


# =====================================================================================================================
# Phase 4b: the second wave (K412 K413 K418 K419 K426 K427 K432 K433 K434 K435 K443 K449 K450 K456 K457)
# =====================================================================================================================

def _small(*pairs):
    return tuple(n for n, v in pairs if v in (0, 1, -1))


def _pt_options(name, right, wrong):
    """Point options: {TeX: note} for the wrong ones, the right TeX, and the shuffled texts (no repeats)."""
    r_tex = rf"\({_pt(name, right)}\)"
    notes, seen = {}, {tuple(right)}
    for p, n in wrong:
        if tuple(p) in seen:
            continue
        seen.add(tuple(p))
        notes[rf"\({_pt(name, p)}\)"] = n
    return r_tex, notes


@mcq_kind('K412')
def vd6_collinear(tier):
    while True:
        A, u = _pair(), _dir()
        k = random.choice((2, 3, -2, -1)) if tier == F_ else random.choice((F(1, 2), F(3, 2), F(-1, 2), F(5, 2)))
        if tier != F_ and F(k).denominator != 1:
            u = (2 * u[0], 2 * u[1])
        B = (A[0] + u[0], A[1] + u[1])
        C = (A[0] + k * u[0], A[1] + k * u[1])
        wrong = [((A[0] + k * u[1], A[1] + k * u[0]), 'k67.collinear_swapped'),
                 ((A[0] + k * u[0], A[1] - k * u[1]), 'k67.collinear_sign'),
                 ((A[0] + k * u[0], A[1] + u[1]), 'k67.collinear_one_coordinate')]
        r_tex, notes = _pt_options('C', C, wrong)
        if abs(u[0]) == abs(u[1]):                       # (1, −1): the swapped point would be on the line too
            continue
        if len(notes) == 3 and all(F(v).denominator == 1 for v in C) and all(abs(v) <= 20 for v in C):
            break
    texts = _shuffled([r_tex] + list(notes))
    o, letter = _fixed_options(texts, r_tex, notes)
    q = rf"\({_pt('A', A)}\) and \({_pt('B', B)}\). For which point \(C\) are \(A\), \(B\) and \(C\) on one line?"
    AC = (C[0] - A[0], C[1] - A[1])
    s = (rf"\(\vec{{AB}} = {_col(u)}\). For {r_tex}, \(\vec{{AC}} = {_col(AC)} = {frac_tex(F(k))}\,\vec{{AB}}\): a "
         rf"multiple, so the three points are on one line. Answer: <strong>{letter}</strong>")
    record('m67_s6_collinear', ax=A[0], ay=A[1], bx=B[0], by=B[1])
    return q, s, 'A, B and C are on one line when AC is a multiple of AB (both coordinates by the same number).', 1, o, \
        letter


@practice_kind('K413')
def vd6_parallelogram(tier):
    while True:
        A, B, C = _pair(), _pair(), _pair()
        cross = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0])
        if cross:
            break
    if tier == I_:
        ask, got = 'D', (A[0] + C[0] - B[0], A[1] + C[1] - B[1])
        given = rf"\({_pt('A', A)}\), \({_pt('B', B)}\) and \({_pt('C', C)}\)"
        s = (rf"In \(ABCD\), \(\vec{{AD}} = \vec{{BC}}\) (opposite sides): \(D = A+\vec{{BC}} = A+C-B = "
             rf"{_pt('', got)}\).")
        slips = [(_k((B[0] + C[0] - A[0], B[1] + C[1] - A[1])), 'k67.parallelogram_order'),
                 (_k((A[0] + B[0] - C[0], A[1] + B[1] - C[1])), 'k67.parallelogram_order')]
        record('m67_s6_parallelogram', ask=ask, ax=A[0], ay=A[1], bx=B[0], by=B[1], cx=C[0], cy=C[1])
    else:
        ask = 'C'
        D = C
        got = (B[0] + D[0] - A[0], B[1] + D[1] - A[1])
        given = rf"\({_pt('A', A)}\), \({_pt('B', B)}\) and \({_pt('D', D)}\)"
        s = (rf"In \(ABCD\), \(\vec{{DC}} = \vec{{AB}}\) (opposite sides): \(C = D+\vec{{AB}} = B+D-A = "
             rf"{_pt('', got)}\).")
        slips = [(_k((A[0] + D[0] - B[0], A[1] + D[1] - B[1])), 'k67.parallelogram_order'),
                 (_k((A[0] + B[0] - D[0], A[1] + B[1] - D[1])), 'k67.parallelogram_order')]
        record('m67_s6_parallelogram', ask=ask, ax=A[0], ay=A[1], bx=B[0], by=B[1], dx=D[0], dy=D[1])
    q = rf"{given} are three vertices of the parallelogram \(ABCD\). Find \({ask}\)."
    return practice(q, s, 'The vertices go round in order: AB = DC and AD = BC as vectors.', 2, _k(got), atype='point',
                    fmt='e.g. (3, −1)', answer_slips=_slips(*[(v, n) for v, n in slips if v != _k(got)]))


@mcq_kind('K418')
def le6_on_line(tier):
    while True:
        if tier == F_:
            a, b = random.choice(NONUNIT + (1,)), random.choice(NONUNIT + (1, -1))
            P = _pair()
            c = a * P[0] + b * P[1]
            line = rf"\({_eq(a, b, c)}\)"

            def on(p, a=a, b=b, c=c):
                return a * p[0] + b * p[1] == c
            rec = {'form': 'eq', 'a': a, 'b': b, 'c': c}
            rule = rf"Put each point into \({_eq(a, b, c)}\)"
        else:
            A, u = _pair(), _dir()
            t = random.choice((-2, -1, 2, 3))
            P = (A[0] + t * u[0], A[1] + t * u[1])
            line = rf"\({_param_tex(A, u)}\)"

            def on(p, A=A, u=u):
                return (p[0] - A[0]) * u[1] == (p[1] - A[1]) * u[0]
            rec = {'form': 'param', 'ax': A[0], 'ay': A[1], 'u1': u[0], 'u2': u[1]}
            rule = r"For each point, find \(t\) from \(x\) and check that the same \(t\) gives \(y\)"
        wrong = [((P[1], P[0]), 'k67.on_line_swapped'), ((P[0], P[1] + random.choice((1, -1, 2))), None),
                 ((P[0] + random.choice((1, -1)), P[1]), None)]
        wrong = [(p, n) for p, n in wrong if not on(p)]
        r_tex, notes = _pt_options('P', P, wrong)
        if len(notes) == 3 and P[0] != P[1]:
            break
    texts = _shuffled([r_tex] + list(notes))
    o, letter = _fixed_options(texts, r_tex, {t: n for t, n in notes.items() if n})
    q = f"Which point lies on the line {line}?"
    s = f"{rule}: only {r_tex} fits. Answer: <strong>{letter}</strong>"
    record('m67_s6_on_line', derived=_small(*[(k_, v) for k_, v in rec.items() if k_ != 'form']), **rec)
    return q, s, 'A point is on the line when its coordinates make the equation true.', 1, o, letter


@practice_kind('K419')
def le6_direction(tier):
    while True:
        a, b = random.choice(NONUNIT + (1,)), random.choice(NONUNIT + (1, -1))
        c = random.randint(-9, 9)
        if math.gcd(abs(a), abs(b)) == 1:
            break
    ask = 'normal' if tier == I_ else 'direction'      # the normal is read off; the direction is turned from it
    q = rf"Give a {ask} vector of the line \({_eq(a, b, c)}\)."
    if ask == 'direction':
        right, other = (-b, a), (a, b)
        s = (rf"A normal vector is \({_col((a, b))}\) (the numbers in front of \(x\) and \(y\)); a direction vector is "
             rf"at right angles to it: \({_col((-b, a))}\) (any non-zero multiple is right too).")
        note = 'k67.direction_is_normal'
    else:
        right, other = (a, b), (-b, a)
        s = (rf"The numbers in front of \(x\) and \(y\) give a normal vector: \({_col((a, b))}\) (any non-zero multiple "
             rf"is right too).")
        note = 'k67.normal_is_direction'
    record('m67_s6_direction', ask=ask, a=a, b=b, c=c, derived=_small(('a', a), ('b', b)))
    return practice(q, s, 'ax + by = c has normal vector (a, b) and direction vector (−b, a).', 1, _k(right),
                    atype='direction', fmt='e.g. (2, −1)', answer_slips=_slips((_k(other), note)))


@practice_kind('K426')
def cr6_radius_general(tier):
    while True:
        a, b = random.randint(-5, 5), random.randint(-5, 5)
        r2 = random.choice((4, 9, 16, 25, 5, 8, 10, 13, 18, 20))
        Fc = a * a + b * b - r2
        if (a or b) and Fc:
            break
    m = 1 if tier == I_ else random.choice((2, 3))
    y = sp.Symbol('y')
    lhs = sp.expand(m * (X ** 2 + y ** 2 - 2 * a * X - 2 * b * y + Fc))
    q = rf"Find the radius of the circle \({tex(lhs)} = 0\). Give the exact value."
    div = rf"Divide by \({m}\): \({tex(lhs / m)} = 0\). " if m != 1 else ''
    s = (rf"{div}Complete the squares: \({_circle_tex(a, b, r2)}\), so \(r^2 = {r2}\) and \(r = {tex(sp.sqrt(r2))}\).")
    record('m67_s6_radius_general', m=m, D=-2 * a * m, E=-2 * b * m, Fc=Fc * m, derived=('m', 'D', 'E', 'Fc'))
    slips = [(str(r2), 'k67.radius_squared')]
    if a * a + b * b + Fc > 0:
        slips.append((key(sp.sqrt(a * a + b * b + Fc)), 'k67.radius_sign_f'))
    return practice(q, s, 'Make the x² and y² coefficients 1, complete both squares, and read r² on the right.', 3,
                    key(sp.sqrt(r2)), atype='exact_value', fmt='e.g. 2√5',
                    answer_slips=_slips(*[(v, n) for v, n in slips if v != key(sp.sqrt(r2))]))


@practice_kind('K427')
def cr6_meet_count(tier):
    a, b = (0, 0) if tier == F_ else (random.randint(-4, 4), random.randint(-4, 4))
    case = random.choice((0, 1, 2))
    if case == 1:
        p, q0 = random.choice(_CONTACT)
        p, q0 = p * random.choice((1, -1)), q0 * random.choice((1, -1))
        r2 = p * p + q0 * q0
        g = math.gcd(abs(p), abs(q0)) or 1
        la, lb = p // g, q0 // g
        lc = la * (a + p) + lb * (b + q0)
    else:
        while True:
            r2 = random.choice((4, 9, 16, 25))
            la, lb = random.choice(NONUNIT + (1,)), random.choice(NONUNIT + (1, -1))
            lc = random.randint(-20, 20)
            d2 = F((la * a + lb * b - lc) ** 2, la * la + lb * lb)
            if (case == 2 and d2 < r2) or (case == 0 and d2 > r2):
                break
    d2 = F((la * a + lb * b - lc) ** 2, la * la + lb * lb)
    n = 2 if d2 < r2 else 1 if d2 == r2 else 0
    q = (rf"How many points do the line \({_eq(la, lb, lc)}\) and the circle \({_circle_tex(a, b, r2)}\) have in "
         rf"common?")
    s = (r"Make \(x\) or \(y\) the subject of the line's equation and put it into the circle's equation; the "
         r"discriminant of the quadratic tells the number of solutions (\(\Delta > 0\): 2, \(\Delta = 0\): 1, "
         r"\(\Delta < 0\): 0). Or compare the distance from the centre to the line, \(d = \dfrac{|"
         + rf"{la}\times {par(a)}+{par(lb)}\times {par(b)}-{par(lc)}|}}{{\sqrt{{{la * la + lb * lb}}}}}\), with "
         + rf"\(r = {tex(sp.sqrt(r2))}\): here \(d^2 = {frac_tex(d2)}\) and \(r^2 = {r2}\), so there "
         + ('are 2 points' if n == 2 else 'is 1 point (a tangent)' if n == 1 else 'are no points') + '.')
    record('m67_s6_meet_count', a=a, b=b, r2=r2, la=la, lb=lb, lc=lc, derived=_small(('a', a), ('b', b), ('la', la),
                                                                                     ('lb', lb), ('lc', lc)))
    d = d2 ** 0.5
    wrong_n = 2 if d < r2 else 1 if d == r2 else 0
    return practice(q, s, 'Substitute the line into the circle and look at the discriminant of the quadratic.', 2, str(n),
                    atype='number', answer_slips=_slips((str(wrong_n) if wrong_n != n else None, 'k67.meet_count_r2')))


@practice_kind('K432')
def il6_parallel_k(tier):
    while True:
        if tier == F_:
            a2, b2, b1 = random.choice(NONUNIT), random.choice(NONUNIT), random.choice(NONUNIT)
            kv = F(a2 * b1, b2)
            if kv.denominator != 1 or kv == 0:
                continue
            c1, c2 = random.randint(-9, 9), random.randint(-9, 9)
            q = rf"Find \(k\) so that the lines \(kx{'+' if b1 > 0 else '-'}{abs(b1)}y = {c1}\) and \({_eq(a2, b2, c2)}\) are parallel."
            s = (rf"Parallel lines have proportional normal vectors: \(\dfrac{{k}}{{{a2}}} = \dfrac{{{b1}}}{{{b2}}}\), so "
                 rf"\(k = {frac_tex(kv)}\) (and then the equations are not multiples, so the lines are not the same).")
            if F(c1, b1) == F(c2, b2):
                continue
            record('m67_s6_parallel_lines_k', form='eq', a2=a2, b2=b2, b1=b1, c1=c1, c2=c2)
            slips = [(_num_key(-kv), 'k67.parallel_cross_sign')]
        else:
            m = F(random.choice(NONUNIT + (1, -1)), random.choice((1, 1, 2, 3)))
            p, b1, c1 = random.randint(-6, 6), random.choice((2, 3, 4, -2)), random.randint(-9, 9)
            kv = -m * b1
            q = (rf"Find \(k\) so that the line \(kx{'+' if b1 > 0 else '-'}{abs(b1)}y = {c1}\) is parallel to "
                 rf"\(y = {tex(sp.Rational(m.numerator, m.denominator) * X + p)}\).")
            slope = rf"-\dfrac{{k}}{{{b1}}}" if b1 > 0 else rf"\dfrac{{k}}{{{-b1}}}"
            s = (rf"Make \(y\) the subject: the slope of \(kx{b1:+d}y = {c1}\) is \({slope}\). Parallel: "
                 rf"\({slope} = {frac_tex(m)}\), so \(k = {frac_tex(kv)}\).")
            record('m67_s6_parallel_lines_k', form='slope', m=frac_key(m), p=p, b1=b1, c1=c1,
                   derived=('p',) if p in (0, 1, -1) else ())
            slips = [(_num_key(-kv), 'k67.parallel_slope_sign')]
        break
    return practice(q, s, 'Parallel lines have the same slope (proportional normal vectors).', 1, _num_key(kv),
                    atype='fraction', answer_slips=_slips(*[(v, n) for v, n in slips if v != _num_key(kv)]))


@mcq_kind('K433')
def il6_check_point(tier):
    if tier == I_:
        return _check_point_param()
    while True:
        P = _pair()
        a1, b1, a2, b2 = (random.choice(NONUNIT + (1,)) for _ in range(4))
        if a1 * b2 - a2 * b1 == 0 or P[0] == P[1]:
            continue
        c1, c2 = a1 * P[0] + b1 * P[1], a2 * P[0] + b2 * P[1]
        # a point on the first line only, and one on the second only
        Q1 = (P[0] + b1, P[1] - a1)
        Q2 = (P[0] + b2, P[1] - a2)
        wrong = [((P[1], P[0]), 'k67.meet_swapped'), (Q1, 'k67.check_one_line'), (Q2, 'k67.check_one_line')]
        r_tex, notes = _pt_options('P', P, wrong)
        if len(notes) == 3 and all(abs(v) <= 15 for p, _ in wrong for v in p):
            break
    texts = _shuffled([r_tex] + list(notes))
    o, letter = _fixed_options(texts, r_tex, notes)
    q = rf"Which point lies on both lines \({_eq(a1, b1, c1)}\) and \({_eq(a2, b2, c2)}\)?"
    s = (rf"Put each point into both equations: {r_tex} gives \({a1 * P[0] + b1 * P[1]} = {c1}\) and "
         rf"\({a2 * P[0] + b2 * P[1]} = {c2}\). The others fail at least one equation. Answer: <strong>{letter}</strong>")
    record('m67_s6_check_point', a1=a1, b1=b1, c1=c1, a2=a2, b2=b2, c2=c2,
           derived=_small(('a1', a1), ('b1', b1), ('a2', a2), ('b2', b2), ('c1', c1), ('c2', c2)))
    return q, s, 'The point must make both equations true.', 1, o, letter


def _check_point_param():
    """The first line in parametric form: a point is on it when both coordinates give the same t."""
    while True:
        P, u = _pair(), _dir()
        t0 = random.randint(-3, 3)
        A = (P[0] - t0 * u[0], P[1] - t0 * u[1])
        a2, b2 = random.choice(NONUNIT + (1,)), random.choice(NONUNIT + (1,))
        if a2 * u[0] + b2 * u[1] == 0 or P[0] == P[1] or max(abs(v) for v in A) > 12:
            continue
        c2 = a2 * P[0] + b2 * P[1]
        t1 = t0 + random.choice((1, -1, 2))
        Q1 = (A[0] + t1 * u[0], A[1] + t1 * u[1])          # on the first line only
        Q2 = (P[0] + b2, P[1] - a2)                          # on the second line only
        wrong = [((P[1], P[0]), 'k67.meet_swapped'), (Q1, 'k67.check_one_line'), (Q2, 'k67.check_one_line')]
        r_tex, notes = _pt_options('P', P, wrong)
        if len(notes) == 3 and all(abs(v) <= 15 for p, _ in wrong for v in p):
            break
    texts = _shuffled([r_tex] + list(notes))
    o, letter = _fixed_options(texts, r_tex, notes)
    q = rf"Which point lies on both the line \({_param_tex(A, u)}\) and the line \({_eq(a2, b2, c2)}\)?"
    s = (rf"For {r_tex}: in the first line, \(x = {P[0]}\) and \(y = {P[1]}\) both give \(t = {t0}\), so it is on the "
         rf"first line; and \({a2 * P[0] + b2 * P[1]} = {c2}\), so it is on the second. The other points give two "
         rf"different values of \(t\), or fail the second equation. Answer: <strong>{letter}</strong>")
    a1, b1 = u[1], -u[0]
    c1 = a1 * A[0] + b1 * A[1]
    record('m67_s6_check_point', a1=a1, b1=b1, c1=c1, a2=a2, b2=b2, c2=c2,
           derived=('a1', 'b1', 'c1') + _small(('a2', a2), ('b2', b2), ('c2', c2)))
    return q, s, 'On a parametric line, both coordinates must give the same value of t.', 2, o, letter


def _line_through(P, Q):
    """ax + by = c through P and Q, with whole a, b, c (a > 0, or b > 0 when a = 0)."""
    a, b = Q[1] - P[1], P[0] - Q[0]
    g = math.gcd(abs(a), abs(b)) or 1
    a, b = a // g, b // g
    if a < 0 or (a == 0 and b < 0):
        a, b = -a, -b
    return a, b, a * P[0] + b * P[1]


@practice_kind('K434')
def il6_triangle_vertex(tier):
    while True:
        A, B, C = _pair(), _pair(), _pair()
        cross = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0])
        if cross and len({A, B, C}) == 3 and A[0] != A[1]:
            break
    L1, L2, L3 = _line_through(A, B), _line_through(A, C), _line_through(B, C)
    q = (rf"The lines \(l_1: {_eq(*L1)}\), \(l_2: {_eq(*L2)}\) and \(l_3: {_eq(*L3)}\) form a triangle. Find the vertex "
         rf"that is not on \(l_3\).")
    s = (rf"The vertex not on \(l_3\) is where \(l_1\) and \(l_2\) meet. Solve them together: \(x = {A[0]}\), "
         rf"\(y = {A[1]}\). The vertex is \(({A[0]},\,{A[1]})\).")
    record('m67_s6_triangle_vertex', **{f'{n}{k}': v for n, L in (('l1', L1), ('l2', L2), ('l3', L3))
                                         for k, v in zip('abc', L)},
           derived=tuple(f'{n}{k}' for n, L in (('l1', L1), ('l2', L2), ('l3', L3)) for k, v in zip('abc', L)
                         if v in (0, 1, -1)))
    slips = [(_k(B), 'k67.triangle_wrong_vertex'), (_k(C), 'k67.triangle_wrong_vertex'), (_k((A[1], A[0])), 'k67.meet_swapped')]
    return practice(q, s, 'A vertex is where two of the lines meet: the one not on l₃ is on l₁ and l₂.', 3, _k(A),
                    atype='point', fmt='e.g. (3, −1)', answer_slips=_slips(*slips))


@practice_kind('K435')
def il6_triangle_area(tier):
    while True:
        x1, x2 = sorted(random.sample(range(-6, 7), 2))
        apex = (random.randint(-5, 6), random.choice([v for v in range(-6, 7) if v]))
        if apex[0] in (x1, x2):
            continue
        L1, L2 = _line_through((x1, 0), apex), _line_through((x2, 0), apex)
        if L1[1] and L2[1]:
            break
    area = F(abs(x2 - x1) * abs(apex[1]), 2)
    q = (rf"Find the area of the triangle formed by the lines \({_eq(*L1)}\), \({_eq(*L2)}\) and the \(x\)-axis.")
    s = (rf"On the \(x\)-axis \(y = 0\): the first line meets it at \(x = {x1}\), the second at \(x = {x2}\), so the base "
         rf"is \({x2 - x1}\). The two lines meet at \(({apex[0]},\,{apex[1]})\), so the height is \({abs(apex[1])}\). "
         rf"Area \(= \tfrac{{1}}{{2}}\times {x2 - x1}\times {abs(apex[1])} = {_num_tex(area)}\).")
    record('m67_s6_triangle_area', a1=L1[0], b1=L1[1], c1=L1[2], a2=L2[0], b2=L2[1], c2=L2[2],
           derived=_small(('a1', L1[0]), ('b1', L1[1]), ('c1', L1[2]), ('a2', L2[0]), ('b2', L2[1]), ('c2', L2[2])))
    return practice(q, s, 'Find the three vertices; take the side on the axis as the base and the other vertex for the '
                    'height.', 4, _num_key(area), atype='fraction',
                    answer_slips=_slips((_num_key(2 * area), 'k67.triangle_area_half')))


@mcq_kind('K443')
def sp6_normal(tier):
    while True:
        a, b = random.choice(NONUNIT + (1,)), random.choice(NONUNIT + (1, -1))
        if abs(a) != abs(b):
            break
    c = random.randint(-9, 9)
    k = 1 if tier == F_ else random.choice((2, 3, -2))
    right = rf"\({_col((k * a, k * b))}\)"
    notes = {rf"\({_col((-b, a))}\)": 'k67.normal_is_direction', rf"\({_col((a, -b))}\)": 'k67.normal_sign',
             rf"\({_col((b, a))}\)": 'k67.normal_swapped'}
    texts = _shuffled([right] + list(notes))
    o, letter = _fixed_options(texts, right, notes)
    q = rf"Which vector is normal (at right angles) to the line \({_eq(a, b, c)}\)?"
    s = (rf"The numbers in front of \(x\) and \(y\) give a normal vector \({_col((a, b))}\)"
         + (rf"; any non-zero multiple is normal too, such as {right}." if k != 1 else
            rf". (Any non-zero multiple, such as \({_col((2 * a, 2 * b))}\), is normal too.)")
         + f" Answer: <strong>{letter}</strong>")
    record('m67_s6_normal', a=a, b=b, c=c, derived=_small(('a', a), ('b', b), ('c', c)))
    return q, s, 'A normal vector is at right angles to the direction vector (−b, a) of the line.', 1, o, letter


_SIDE_LINE = ('On the same side of the line', 'On opposite sides of the line', 'One of them is on the line')


@mcq_kind('K449')
def pd6_side(tier):
    if tier == I_:
        return _side_slope_form()
    while True:
        a, b = random.choice(NONUNIT + (1,)), random.choice(NONUNIT + (1, -1))
        c = random.randint(-9, 9)
        P, Q = _pair(), _pair()
        sp_, sq = a * P[0] + b * P[1] - c, a * Q[0] + b * Q[1] - c
        if sp_ and sq and P != Q:
            break
    right = _SIDE_LINE[0] if sp_ * sq > 0 else _SIDE_LINE[1]
    tp, tq = a * P[0] + b * P[1] + c, a * Q[0] + b * Q[1] + c
    slip = None if not tp or not tq else _SIDE_LINE[0] if tp * tq > 0 else _SIDE_LINE[1]
    o, letter = _fixed_options(list(_SIDE_LINE), right, {slip: 'k67.side_sign_c'} if slip and slip != right else {})
    q = rf"Are \({_pt('P', P)}\) and \({_pt('Q', Q)}\) on the same side of the line \({_eq(a, b, c)}\)?"
    s = (rf"Work out \(ax+by-c\) for each point: \({sp_}\) for \(P\) and \({sq}\) for \(Q\). "
         + ('The same sign: the same side.' if sp_ * sq > 0 else 'Opposite signs: opposite sides.')
         + f" Answer: <strong>{letter}</strong>")
    record('m67_s6_side', a=a, b=b, c=c, px=P[0], py=P[1], qx=Q[0], qy=Q[1], derived=_small(('a', a), ('b', b), ('c', c)))
    return q, s, 'Points on the same side give ax + by − c the same sign.', 1, o, letter


def _side_slope_form():
    """The line as y = mx + p: each point is above or below it (the sign of y − (mx + p))."""
    while True:
        m, p = random.choice(NONUNIT + (1, -1)), random.randint(-6, 6)
        P, Q = _pair(), _pair()
        dp, dq = P[1] - (m * P[0] + p), Q[1] - (m * Q[0] + p)
        if dp and dq and P != Q:
            break
    right = _SIDE_LINE[0] if dp * dq > 0 else _SIDE_LINE[1]
    o, letter = _fixed_options(list(_SIDE_LINE), right, {})
    line = rf"y = {_line_y(F(m), F(p))[1]}"
    q = rf"Are \({_pt('P', P)}\) and \({_pt('Q', Q)}\) on the same side of the line \({line}\)?"
    where = lambda d: 'above' if d > 0 else 'below'
    s = (rf"At \(x = {P[0]}\) the line has \(y = {m * P[0] + p}\), and \(P\) has \(y = {P[1]}\): \(P\) is {where(dp)} the "
         rf"line. At \(x = {Q[0]}\) the line has \(y = {m * Q[0] + p}\), and \(Q\) has \(y = {Q[1]}\): \(Q\) is "
         rf"{where(dq)} the line. " + ('Both on the same side.' if dp * dq > 0 else 'Opposite sides.')
         + f" Answer: <strong>{letter}</strong>")
    record('m67_s6_side', a=m, b=-1, c=-p, px=P[0], py=P[1], qx=Q[0], qy=Q[1], derived=('a', 'b', 'c'))
    return q, s, 'Compare the y of each point with the y of the line at the same x: above or below?', 2, o, letter


@practice_kind('K450')
def pd6_triangle_area(tier):
    while True:
        A, B, C = _pair(), _pair(), _pair()
        cross = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0])
        if cross and A != B:
            break
    a, b, c = _line_through(A, B)
    AB2 = (B[0] - A[0]) ** 2 + (B[1] - A[1]) ** 2
    top = a * C[0] + b * C[1] - c
    area = F(abs(cross), 2)
    q = (rf"Find the area of the triangle with vertices \({_pt('A', A)}\), \({_pt('B', B)}\) and \({_pt('C', C)}\), using "
         rf"the base \([AB]\) and the distance from \(C\) to the line \(AB\).")
    s = (rf"\(AB = \sqrt{{{AB2}}}\). The line \(AB\) is \({_eq(a, b, c)}\), so \(d(C, AB) = \dfrac{{|{top}|}}"
         rf"{{\sqrt{{{a * a + b * b}}}}}\). Area \(= \tfrac{{1}}{{2}}\times AB\times d = {_num_tex(area)}\).")
    record('m67_s6_triangle_area_d', ax=A[0], ay=A[1], bx=B[0], by=B[1], cx=C[0], cy=C[1])
    return practice(q, s, 'Area = ½ × base × height: the height is the distance from C to the line AB.', 4,
                    _num_key(area), atype='fraction', answer_slips=_slips((_num_key(2 * area), 'k67.triangle_area_half')))


@practice_kind('K456')
def vv6_velocity_speed(tier):
    if tier == I_:
        u = random.choice(((3, 4), (4, 3), (6, 8), (5, 12), (8, 6), (12, 5)))
        u = (u[0] * random.choice((1, -1)), u[1] * random.choice((1, -1)))
        n = math.isqrt(u[0] ** 2 + u[1] ** 2)
        speed = random.choice([v for v in (n * 2, n * 3, 10, 15, 20, 26) if v != n])
    else:
        u = random.choice(((1, 2), (2, 1), (1, 3), (1, -2), (2, -3), (-1, 3), (2, 4), (3, -1)))
        c = random.choice((2, 3))                                    # c = 1 would make the answer the given vector
        speed = c * sp.sqrt(u[0] ** 2 + u[1] ** 2)                     # a speed such as 3√5: whole components
    L = sp.sqrt(u[0] ** 2 + u[1] ** 2)
    v = [sp.nsimplify(speed * c_ / L) for c_ in u]
    q = (rf"An object moves at \({tex(speed)}\) m/s in the direction of \({_col(u)}\). Find its velocity vector. Give "
         rf"exact values.")
    s = (rf"\(\left|{_col(u)}\right| = {tex(L)}\), so the unit vector is \(\dfrac{{1}}{{{tex(L)}}}{_col(u)}\). Multiply "
         rf"by the speed: \(\vec{{v}} = \dfrac{{{tex(speed)}}}{{{tex(L)}}}{_col(u)} = \left({tex(v[0])},\,{tex(v[1])}\right)\).")
    if tier == I_:
        record('m67_s6_velocity_speed', u1=u[0], u2=u[1], speed=speed)
        slips = _slips((_k((speed * u[0], speed * u[1])), 'k67.velocity_not_unit'))
    else:
        record('m67_s6_velocity_speed', u1=u[0], u2=u[1], form='surd', speed=key(speed))
        slips = []
    return practice(q, s, 'Velocity = speed × the unit vector of the direction: divide the vector by its length first.',
                    2, '(' + ', '.join(key(c_) for c_ in v) + ')', atype='vector', fmt='e.g. (6, −8)', answer_slips=slips)


@practice_kind('K457')
def vv6_path_equation(tier):
    while True:
        r0, v = _pair(), _dir()
        if v[0]:
            break
    if tier == I_:
        q = (rf"An object starts at \({_pt('', r0)}\) and moves with velocity \({_col(v)}\). Find the Cartesian equation "
             rf"of its path, in the form \(y = mx+p\).")
        A = r0
        rec = {'form': 'velocity', 'x0': r0[0], 'y0': r0[1], 'v1': v[0], 'v2': v[1]}
        how = rf"The path has direction \({_col(v)}\), so its slope is \(\dfrac{{{v[1]}}}{{{v[0]}}}\)"
    else:
        t1, t2 = 1, random.choice((2, 3))
        A = (r0[0] + t1 * v[0], r0[1] + t1 * v[1])
        B = (r0[0] + t2 * v[0], r0[1] + t2 * v[1])
        q = (rf"An object moving with constant velocity is at \({_pt('A', A)}\) at \(t = {t1}\) s and at \({_pt('B', B)}\) "
             rf"at \(t = {t2}\) s. Find the Cartesian equation of its path, in the form \(y = mx+p\).")
        rec = {'form': 'two_times', 'ax': A[0], 'ay': A[1], 'bx': B[0], 'by': B[1], 't1': t1, 't2': t2}
        how = rf"The path goes through \(A\) and \(B\): its slope is \(\dfrac{{{B[1]}-({A[1]})}}{{{B[0]}-({A[0]})}}\)"
    m = F(v[1], v[0])
    p = A[1] - m * A[0]
    k_, t_ = _line_y(m, p)
    s = rf"{how} \(= {frac_tex(m)}\). Through \(({A[0]},\,{A[1]})\): \(p = {A[1]}-{frac_tex(m)}\times({A[0]}) = {frac_tex(p)}\), so \(y = {t_}\)."
    record('m67_s6_path_equation', **rec)
    mi = F(v[0], v[1]) if v[1] else None
    slips = [(_line_y(mi, A[1] - mi * A[0])[0], 'k67.slope_inverted')] if mi is not None else []
    return practice(q, s, 'The path is a line: its slope is v₂/v₁; then put a point of the path into y = mx + p.', 2, k_,
                    atype='expression', fmt='e.g. y = 2x − 3', answer_slips=_slips(*slips))
