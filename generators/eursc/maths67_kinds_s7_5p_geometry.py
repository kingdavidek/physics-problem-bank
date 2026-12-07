"""European School maths S7 5P, geometry in space: the first-wave kinds (generators plan, Phase 2a).

Every computed kind records the numbers its question shows with ``record('m67_...')``;
``scripts/gcse_verify/solvers_eursc67_geometry.py`` works the answer and every named slip out again from them.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as F

import sympy as sp

from generators.eursc.maths67_kinds import mcq_kind, practice_kind
from generators.eursc.maths67_kinds_tools import D_, F_, I_, chain, frac_key, frac_tex, key, rounded, rounded_key, tex
from generators.eursc.maths_kinds_common import practice, sopts
from generators.shared.verify_hook import record
from generators.shared import option_notes

QUADS = ((1, 2, 2), (2, 1, 2), (2, 2, 1), (2, 3, 6), (2, 6, 3), (3, 2, 6), (6, 2, 3), (1, 4, 8), (4, 4, 7), (4, 7, 4),
         (2, 6, 9), (6, 2, 9), (1, 8, 4), (8, 4, 1))          # whole numbers with a whole length: 3, 7, 9, 11


def par(v):
    return str(v) if v >= 0 else f'({v})'


def _sq(v):
    return [(-1) ** random.randint(0, 1) * x for x in v]


def _vec(rng=(-5, 5), nonzero=True):
    while True:
        v = [random.randint(*rng) for _ in range(3)]
        if not nonzero or any(v):
            return v


def _col(v):
    """A column vector in TeX, the lessons' way."""
    return r"\begin{pmatrix}" + "\\\\ ".join(frac_tex(F(x)) if not isinstance(x, str) else x for x in v) + r"\end{pmatrix}"


_SEP = r',\,'


def _pt(name, p):
    return rf"{name}\left({_SEP.join(frac_tex(F(x)) for x in p)}\right)"


def _tkey(v):
    return '(' + ', '.join(key(x) if isinstance(x, sp.Basic) else frac_key(F(x)) for x in v) + ')'


def _sub(a, b):
    return [x - y for x, y in zip(a, b)]


def _add(a, b):
    return [x + y for x, y in zip(a, b)]


def _mul(k, a):
    return [k * x for x in a]


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _cross(u, v):
    return [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]


def _cross_slip(u, v):
    """u × v with the middle component's sign kept the wrong way round."""
    w = _cross(u, v)
    return [w[0], -w[1], w[2]]


def _norm2(a):
    return _dot(a, a)


def _slips(*pairs):
    out, seen = [], set()
    for value, note in pairs:
        if value is None or value in seen:
            continue
        seen.add(value)
        out.append([value, note])
    return out


def _rec_vec(prefix, v):
    return {f'{prefix}{i + 1}': x for i, x in enumerate(v)}


def _vec_of(prefix, inputs):
    return [inputs[f'{prefix}{i}'] for i in (1, 2, 3)]


# =====================================================================================================================
# 5p_lines_3d
# =====================================================================================================================

@practice_kind('K135')
def l3_distance(tier):
    A = _vec((-5, 6), nonzero=False)
    if tier == I_:
        # the distance is given and a coordinate of B is found backwards
        while True:
            d = _sq(random.choice(QUADS))
            A = _vec((-5, 6), nonzero=False)
            if abs(A[1]) < abs(d[1]):                # one value of k positive, the other negative
                break
        L, k = math.isqrt(_norm2(d)), A[1] + abs(d[1])
        B_tex = rf"B\left({A[0] + d[0]},\,k,\,{A[2] + d[2]}\right)"
        q = (rf"The points \({_pt('A', A)}\) and \({B_tex}\) are at a distance \(AB = {L}\). Find the positive value "
             rf"of \(k\).")
        rest = L * L - d[0] ** 2 - d[2] ** 2
        km = rf"k{-A[1]:+d}" if A[1] else 'k'
        s = (rf"\(AB^2 = {par(d[0])}^2+({km})^2+{par(d[2])}^2 = {L * L}\), so \(({km})^2 = {rest}\) and "
             rf"\({km} = \pm{math.isqrt(rest)}\). So \(k = {A[1] + abs(d[1])}\) or \(k = {A[1] - abs(d[1])}\); "
             rf"the positive value is \(k = {k}\).")
        record('m67_l3_distance', form='find_k', **_rec_vec('a', A), b1=A[0] + d[0], b3=A[2] + d[2], dist=L)
        return practice(q, s, "Write AB² with k in it, set it equal to the distance squared and solve.", 1, key(sp.Integer(k)),
                        atype='exact_value', fmt='a whole number', answer_slips=_slips((str(A[1] - abs(d[1])), 'k67.distance_other_root'),
                                                              (str(abs(d[1])), 'k67.distance_k_offset')))
    if tier == F_:
        d = _sq(random.choice(QUADS))
    else:
        while True:
            d = _vec((-5, 5))
            if math.isqrt(_norm2(d)) ** 2 != _norm2(d):
                break
    B = _add(A, d)
    n2 = _norm2(d)
    dist = sp.sqrt(n2)
    q = rf"Find the distance between \({_pt('A', A)}\) and \({_pt('B', B)}\). Give the exact value."
    squares = '+'.join(f'({x})^2' if x < 0 else f'{x}^2' for x in d)
    tail = '' if tex(dist) == rf"\sqrt{{{n2}}}" else rf" = {tex(dist)}"
    s = rf"\(\overrightarrow{{AB}} = {_col(d)}\), so \(AB = \sqrt{{{squares}}} = \sqrt{{{n2}}}{tail}\)."
    record('m67_l3_distance', **_rec_vec('a', A), **_rec_vec('b', B))
    return practice(q, s, "AB = √((x₂ − x₁)² + (y₂ − y₁)² + (z₂ − z₁)²).", 1, key(dist), atype='exact_value',
                    fmt='e.g. 3√2', answer_slips=_slips((str(n2), 'k67.distance_no_root')))


@practice_kind('K138')
def l3_param_point(tier):
    A, u = _vec((-4, 5), nonzero=False), _vec((-3, 3))
    if tier == F_:
        t = random.choice((2, 3, -1, -2, 4))
        P = _add(A, _mul(t, u))
        q = (rf"The line \(d\) has the vector equation \(\vec r = {_col(A)}+t{_col(u)}\). Find the point of \(d\) with "
             rf"\(t = {t}\).")
        coef = ('+' if t > 0 else '-') + ('' if abs(t) == 1 else str(abs(t)))
        s = rf"Put \(t = {t}\) in: \(\vec r = {_col(A)}{coef}{_col(u)} = {_col(P)}\)."
        record('m67_l3_param_point', form='t', t=t, **_rec_vec('a', A), **_rec_vec('u', u))
        slip = _tkey(_mul(t, u))
    else:
        axis = random.choice((0, 1, 2))
        while u[axis] == 0 or A[axis] % u[axis] != 0 or A[axis] == 0:
            A, u = _vec((-6, 6), nonzero=False), _vec((-3, 3))
        t = F(-A[axis], u[axis])
        P = [F(x) for x in _add(A, _mul(t, u))]
        name = 'xyz'[axis]
        q = (rf"The line \(d\) has the vector equation \(\vec r = {_col(A)}+t{_col(u)}\). Find the point where \(d\) meets "
             rf"the plane \({name} = 0\).")
        ut = ('+' if u[axis] > 0 else '-') + ('' if abs(u[axis]) == 1 else str(abs(u[axis]))) + 't'
        s = (rf"\({name} = {A[axis]}{ut} = 0\) gives \(t = {frac_tex(t)}\). Then \(\vec r = {_col(P)}\).")
        record('m67_l3_param_point', form='plane', axis=name, **_rec_vec('a', A), **_rec_vec('u', u))
        slip = _tkey(_mul(t, u))
    hint = ("Put the value of t into the vector equation." if 'Find the point of' in q else
            "Find the t that makes that coordinate 0, then put it into the vector equation.")
    return practice(q, s, hint, 1, _tkey(P), atype='point',
                    fmt='e.g. (2, −1, 5)', answer_slips=_slips((slip, 'k67.param_forgot_point')))


@practice_kind('K140')
def l3_cartesian(tier):
    a = _vec((-5, 5), nonzero=False)
    p = _vec((-4, 4))
    while 0 in p:
        p = _vec((-4, 4))
    if tier == I_:
        parts = [rf"\dfrac{{{('x' if i == 0 else 'y' if i == 1 else 'z')}{-a[i]:+d}}}{{{p[i]}}}".replace('+0', '')
                 for i in range(3)]
        direction = p
        work = rf"Read the bottoms: a direction vector is \({_col(p)}\)"
        record('m67_l3_cartesian', form='plain', **_rec_vec('a', a), **_rec_vec('p', p))
    else:
        k = random.choice((2, 3))
        parts = [rf"\dfrac{{{k}x{-k * a[0]:+d}}}{{{p[0]}}}".replace('+0', '')] + \
            [rf"\dfrac{{{('y' if i == 1 else 'z')}{-a[i]:+d}}}{{{p[i]}}}".replace('+0', '') for i in (1, 2)]
        direction = [F(p[0], k), p[1], p[2]]
        work = (rf"Divide the top and the bottom of the first fraction by \({k}\): \(\dfrac{{x{-a[0]:+d}}}{{{frac_tex(F(p[0], k))}}}\). "
                rf"A direction vector is \({_col(direction)}\), or any multiple of it").replace('+0', '')
        record('m67_l3_cartesian', form='scaled', k=k, **_rec_vec('a', a), **_rec_vec('p', p), derived=('a1',))
    q = rf"A line has the Cartesian equations \({' = '.join(parts)}\). Give a direction vector of the line."
    s = f"{work}."
    return practice(q, s, "In (x − a)/p = (y − b)/q = (z − c)/r, the direction is (p, q, r) and the point is (a, b, c).", 1,
                    _tkey(direction), atype='direction', fmt='e.g. (2, −1, 3)',
                    answer_slips=_slips((_tkey(a) if any(a) else None, 'k67.cartesian_point_not_direction')))


@practice_kind('K141')
def l3_parallel_k(tier):
    while True:
        u = _vec((-4, 4))
        if 0 not in u:
            break
    m = random.choice((2, 3, -1, -2)) if tier == F_ else random.choice((F(3, 2), F(1, 2), F(-3, 2), F(5, 2)))
    if tier != F_:
        u = [2 * x for x in u]
    slot = random.randint(0, 2)
    v = [m * x for x in u]
    ka, kb = (random.choice((2, 3)), random.choice((1, -1, 2, -3, 4))) if tier == D_ else (1, 0)
    k = (v[slot] - kb) / F(ka)                       # the slot holds ka·k + kb (k itself below the difficult tier)
    k_tex = 'k' if ka == 1 else (rf"{ka}k{kb:+d}" if kb else rf"{ka}k")
    shown = [frac_tex(F(x)) if i != slot else k_tex for i, x in enumerate(v)]
    q = (rf"\(\vec u = {_col(u)}\) and \(\vec v = {_col(shown)}\). Find the value of \(k\) that makes \(\vec u\) and "
         rf"\(\vec v\) parallel.")
    other = (slot + 1) % 3
    s = (rf"\(\vec v = m\vec u\) for one number \(m\): the {'first second third'.split()[other]} components give "
         rf"\(m = \dfrac{{{frac_tex(F(v[other]))}}}{{{u[other]}}} = {frac_tex(F(m))}\). "
         + (rf"So \(k = {frac_tex(F(m))}\times{par(u[slot])} = {frac_tex(F(k))}\)." if ka == 1 else
            rf"So \({k_tex} = {frac_tex(F(m))}\times{par(u[slot])} = {frac_tex(F(v[slot]))}\), and \(k = {frac_tex(F(k))}\)."))
    record('m67_l3_parallel_k', slot=slot, ka=ka, kb=kb, **_rec_vec('u', u),
           **{f'v{i + 1}': frac_key(F(x)) for i, x in enumerate(v) if i != slot}, derived=('slot', 'ka', 'kb'))
    if ka == 1:
        slips = [(frac_key(F(u[slot] + (v[other] - u[other]))), 'k67.parallel_not_multiple')]
    else:
        slips = [(frac_key(F(v[slot])), 'k67.k_expression_not_solved')]
    hint = ("Parallel means v = m u: find m from a known pair of components." if ka == 1 else
            "Parallel means v = m u: find m from a known pair, work out the missing component, then solve for k.")
    return practice(q, s, hint, 1, frac_key(F(k)), atype='fraction', answer_slips=_slips(*slips))


@practice_kind('K143')
def l3_perpendicular(tier):
    if tier == D_:
        # c in two components, v = (c, v2, c + r): collect the c terms first
        while True:
            u, v2, r = _vec((-5, 5)), random.randint(-5, 5), random.choice((1, 2, -1, -3, 4))
            if u[0] + u[2] != 0 and u[1] * v2 + u[2] * r != 0:
                break
        c = F(-(u[1] * v2 + u[2] * r), u[0] + u[2])
        v_shown = ['c', str(v2), rf"c{r:+d}"]
        q = (rf"\(\vec u = {_col(u)}\) and \(\vec v = {_col(v_shown)}\). Find the value of \(c\) that makes \(\vec u\) and "
             rf"\(\vec v\) perpendicular.")
        s = (rf"Perpendicular means \(\vec u\cdot\vec v = 0\): \({u[0]}c+{par(u[1])}\times{par(v2)}+{par(u[2])}(c{r:+d}) = 0\), "
             rf"that is \({u[0] + u[2]}c+{u[1] * v2 + u[2] * r} = 0\), so \(c = {frac_tex(c)}\).")
        record('m67_l3_perpendicular', form='two_c', **_rec_vec('u', u), v2=v2, r=r)
        return practice(q, s, "u · v = 0: multiply matching components, add, then collect the terms in c.", 1, frac_key(c),
                        atype='fraction', answer_slips=_slips((frac_key(-c), 'k67.perp_sign')))
    while True:
        u = _vec((-5, 5))
        v2 = _vec((-5, 5))
        if u[2] != 0 and ((u[0] * v2[0] + u[1] * v2[1]) % u[2] == 0) == (tier == F_):
            break                                    # whole c at the foundational tier, a fraction above it
    c = F(-(u[0] * v2[0] + u[1] * v2[1]), u[2])
    if c == 0:
        return l3_perpendicular(tier)
    v_shown = [str(v2[0]), str(v2[1]), 'c']
    q = (rf"\(\vec u = {_col(u)}\) and \(\vec v = {_col(v_shown)}\). Find the value of \(c\) that makes \(\vec u\) and "
         rf"\(\vec v\) perpendicular.")
    s = (rf"Perpendicular means \(\vec u\cdot\vec v = 0\): \({u[0]}\times{par(v2[0])}+{par(u[1])}\times{par(v2[1])}+"
         rf"{par(u[2])}c = 0\), so \(c = {frac_tex(c)}\).")
    record('m67_l3_perpendicular', **_rec_vec('u', u), v1=v2[0], v2=v2[1])
    return practice(q, s, "u · v = 0: multiply matching components and add.", 1, frac_key(c), atype='fraction',
                    answer_slips=_slips((frac_key(-c), 'k67.perp_sign')))


# =====================================================================================================================
# 5p_vector_product
# =====================================================================================================================

@practice_kind('K145')
def vp_compute(tier):
    if tier == D_:
        # a missing component of v found backwards from the given u × v
        while True:
            u, v = _vec((-4, 4)), _vec((-4, 4))
            w = _cross(u, v)
            if u[2] != 0 and u[0] != 0 and v[1] != 0 and all(w):
                break
        k = v[1]
        v_shown = [str(v[0]), 'k', str(v[2])]
        q = (rf"\(\vec u = {_col(u)}\) and \(\vec v = {_col(v_shown)}\), with \(\vec u\times\vec v = {_col(w)}\). "
             rf"Find \(k\) and write down \(\vec v\).")
        s = (rf"The first component of \(\vec u\times\vec v\) is \({par(u[1])}\cdot{par(v[2])}-{par(u[2])}\cdot k = {w[0]}\), "
             rf"so \({u[1] * v[2]}{-u[2]:+d}k = {w[0]}\) and \(k = {k}\). Check with the third component: "
             rf"\({par(u[0])}\cdot{par(k)}-{par(u[1])}\cdot{par(v[0])} = {w[2]}\). So \(\vec v = {_col(v)}\).")
        record('m67_vp_compute', form='find_k', **_rec_vec('u', u), v1=v[0], v3=v[2], **_rec_vec('w', w))
        slip = F(w[0] + u[1] * v[2], u[2])         # the first component taken as u₃v₂ − u₂v₃
        return practice(q, s, "Write the first and third components of u × v with k in them and solve.", 1, _tkey(v),
                        atype='vector3', fmt='e.g. (2, −1, 3)',
                        answer_slips=_slips((_tkey([v[0], slip, v[2]]) if slip != k else None, 'k67.cross_order')))
    if tier == I_:
        # the vectors come from three points first
        while True:
            A, ab, ac = _vec((-4, 4), nonzero=False), _vec((-4, 4)), _vec((-4, 4))
            w = _cross(ab, ac)
            if any(w) and w[1] != 0:
                break
        B, C = _add(A, ab), _add(A, ac)
        q = (rf"For the points \({_pt('A', A)}\), \({_pt('B', B)}\) and \({_pt('C', C)}\), find "
             rf"\(\overrightarrow{{AB}}\times\overrightarrow{{AC}}\).")
        rows = [f'{par(a)}\\cdot {par(b)}-{par(c)}\\cdot {par(d)}' for a, b, c, d in
                ((ab[1], ac[2], ab[2], ac[1]), (ab[2], ac[0], ab[0], ac[2]), (ab[0], ac[1], ab[1], ac[0]))]
        s = (rf"\(\overrightarrow{{AB}} = {_col(ab)}\) and \(\overrightarrow{{AC}} = {_col(ac)}\). Then "
             + chain(r"\overrightarrow{AB}\times\overrightarrow{AC}", _col(rows), _col(w)) + '.')
        record('m67_vp_compute', form='points', **_rec_vec('a', A), **_rec_vec('b', B), **_rec_vec('c', C))
        return practice(q, s, "Find AB and AC first (end point minus start point), then their vector product.", 1, _tkey(w),
                        atype='vector3', fmt='e.g. (2, −1, 3)',
                        answer_slips=_slips((_tkey(_cross_slip(ab, ac)), 'k67.cross_middle_sign'),
                                            (_tkey(_cross(B, C)) if _cross(B, C) != w else None, 'k67.cross_position_vectors')))
    rng = (-3, 4)
    while True:
        u, v = _vec(rng), _vec(rng)
        w = _cross(u, v)
        if any(w) and w[1] != 0:
            break
    q = rf"Find \(\vec u\times\vec v\) for \(\vec u = {_col(u)}\) and \(\vec v = {_col(v)}\)."
    rows = [f'{par(a)}\\cdot {par(b)}-{par(c)}\\cdot {par(d)}' for a, b, c, d in
            ((u[1], v[2], u[2], v[1]), (u[2], v[0], u[0], v[2]), (u[0], v[1], u[1], v[0]))]
    s = chain(r"\vec u\times\vec v", _col(rows), _col(w)) + '.'
    record('m67_vp_compute', **_rec_vec('u', u), **_rec_vec('v', v))
    return practice(q, s, "First component bc′ − cb′, second ca′ − ac′, third ab′ − ba′.", 1, _tkey(w), atype='vector3',
                    fmt='e.g. (2, −1, 3)', answer_slips=_slips((_tkey(_cross_slip(u, v)), 'k67.cross_middle_sign')))


@practice_kind('K147')
def vp_perp_unit(tier):
    while True:
        n = _sq(random.choice(QUADS))
        if n[0] != 0:
            break
    u = [n[1], -n[0], 0]
    v = [n[2], 0, -n[0]]
    w = _cross(u, v)
    length = math.isqrt(_norm2(w))
    unit = [F(x, length) for x in w]
    if unit[0] < 0:
        unit = [-x for x in unit]
    if tier == D_:
        # a unit normal of the plane through three points: AB and AC first
        A = _vec((-3, 3), nonzero=False)
        B, C = _add(A, u), _add(A, v)
        q = (rf"Find the unit vector perpendicular to the plane through \({_pt('A', A)}\), \({_pt('B', B)}\) and "
             rf"\({_pt('C', C)}\) whose first component is positive.")
        s = (rf"\(\overrightarrow{{AB}} = {_col(u)}\) and \(\overrightarrow{{AC}} = {_col(v)}\) lie in the plane. "
             rf"\(\overrightarrow{{AB}}\times\overrightarrow{{AC}} = {_col(w)}\) is perpendicular to both, with length "
             rf"\({length}\). Divide by it (and change the sign if needed): \({_col(unit)}\).")
        record('m67_vp_perp_unit', form='points', **_rec_vec('a', A), **_rec_vec('b', B), **_rec_vec('c', C))
        hint = "Find AB and AC, then AB × AC, then divide it by its length."
    else:
        q = (rf"Find the unit vector perpendicular to \(\vec u = {_col(u)}\) and \(\vec v = {_col(v)}\) whose first "
             rf"component is positive.")
        s = (rf"\(\vec u\times\vec v = {_col(w)}\) is perpendicular to both, with length \({length}\). Divide by it (and "
             rf"change the sign if needed): \({_col(unit)}\).")
        record('m67_vp_perp_unit', **_rec_vec('u', u), **_rec_vec('v', v))
        hint = "Find u × v, then divide it by its length."
    return practice(q, s, hint, 1, _tkey(unit), atype='vector3',
                    fmt='e.g. (1/3, 2/3, 2/3)', answer_slips=_slips((_tkey(w if w[0] > 0 else [-x for x in w]),
                                                                       'k67.unit_not_divided')))


@practice_kind('K148')
def vp_area(tier):
    if tier == F_:
        # the parallelogram built on two given vectors: one vector product and its length
        while True:
            u, v = _vec((-3, 3)), _vec((-3, 3))
            w = _cross(u, v)
            if any(w):
                break
        n2 = _norm2(w)
        q = (rf"Find the area of the parallelogram built on \(\vec u = {_col(u)}\) and \(\vec v = {_col(v)}\). "
             rf"Give the exact value.")
        s = (rf"\(\vec u\times\vec v = {_col(w)}\), so the area is \(|\vec u\times\vec v| = \sqrt{{{n2}}}"
             + ('' if tex(sp.sqrt(n2)) == rf"\sqrt{{{n2}}}" else rf" = {tex(sp.sqrt(n2))}") + r"\).")
        record('m67_vp_area', shape='parallelogram', form='vectors', **_rec_vec('u', u), **_rec_vec('v', v))
        return practice(q, s, "The parallelogram built on u and v has area |u × v|.", 1, key(sp.sqrt(n2)), atype='exact_value',
                        fmt='e.g. 3√5', answer_slips=_slips((key(sp.sqrt(n2) / 2), 'k67.parallelogram_not_half')))
    if tier == D_:
        # the triangle cut off by a plane from the three axes: the intercepts first
        while True:
            d = random.choice((6, 12))
            a, b, c = (random.choice([x for x in (1, 2, 3, 4, 6) if d % x == 0 and d // x <= 6]) * random.choice((1, -1))
                       for _ in range(3))
            if len({abs(a), abs(b), abs(c)}) >= 2:
                break
        p, qq, r = d // a, d // b, d // c
        P, Q, R = [p, 0, 0], [0, qq, 0], [0, 0, r]
        pq, pr = _sub(Q, P), _sub(R, P)
        w = _cross(pq, pr)
        n2 = _norm2(w)
        area = sp.sqrt(n2) / 2
        plane = _plane_tex([a, b, c], d)
        q = (rf"The plane \({plane}\) meets the axes at \(P\), \(Q\) and \(R\). Find the area of the triangle \(PQR\). "
             rf"Give the exact value.")
        s = (rf"On the \(x\)-axis \(y = z = 0\), so \(P\left({p},\,0,\,0\right)\); likewise \(Q\left(0,\,{qq},\,0\right)\) and "
             rf"\(R\left(0,\,0,\,{r}\right)\). \(\overrightarrow{{PQ}}\times\overrightarrow{{PR}} = {_col(pq)}\times{_col(pr)} = "
             rf"{_col(w)}\), of length \(\sqrt{{{n2}}}\). The triangle has half of it: \({tex(area)}\).")
        record('m67_vp_area', shape='triangle', form='plane', n1=a, n2=b, n3=c, d=d)
        return practice(q, s, "Find where the plane meets each axis, then use half of |PQ × PR|.", 1, key(area),
                        atype='exact_value', fmt='e.g. 3√5/2', answer_slips=_slips((key(sp.sqrt(n2)), 'k67.triangle_half')))
    A = _vec((-3, 4), nonzero=False)
    while True:
        ab, ac = _vec((-4, 4)), _vec((-4, 4))
        w = _cross(ab, ac)
        if any(w):
            break
    B, C = _add(A, ab), _add(A, ac)
    shape = 'triangle'
    n2 = _norm2(w)
    area = sp.sqrt(n2) / (2 if shape == 'triangle' else 1)
    if shape == 'triangle':
        q = rf"Find the area of the triangle with vertices \({_pt('A', A)}\), \({_pt('B', B)}\) and \({_pt('C', C)}\)."
    else:
        q = (rf"Find the area of the parallelogram \(ABDC\) built on \(\overrightarrow{{AB}}\) and \(\overrightarrow{{AC}}\), "
             rf"with \({_pt('A', A)}\), \({_pt('B', B)}\) and \({_pt('C', C)}\).")
    q += " Give the exact value."
    s = (rf"\(\overrightarrow{{AB}}\times\overrightarrow{{AC}} = {_col(ab)}\times{_col(ac)} = {_col(w)}\), of length "
         rf"\(\sqrt{{{n2}}}\). The {shape} has area \({tex(area)}\)" + (" (half of it)." if shape == 'triangle' else "."))
    record('m67_vp_area', shape=shape, **_rec_vec('a', A), **_rec_vec('b', B), **_rec_vec('c', C))
    slip = sp.sqrt(n2) if shape == 'triangle' else sp.sqrt(n2) / 2
    return practice(q, s, "The parallelogram has area |AB × AC|; the triangle has half of it.", 1, key(area),
                    atype='exact_value', fmt='e.g. 3√5/2', answer_slips=_slips((key(slip), 'k67.triangle_half')))


@practice_kind('K150')
def vp_triple(tier):
    rng = (-3, 3) if tier == F_ else (-5, 5)
    while True:
        u, v, w = _vec(rng), _vec(rng), _vec(rng)
        t = _dot(_cross(u, v), w)
        if t != 0:
            break
    c = _cross(u, v)
    q = rf"Find \((\vec u\times\vec v)\cdot\vec w\) for \(\vec u = {_col(u)}\), \(\vec v = {_col(v)}\) and \(\vec w = {_col(w)}\)."
    s = rf"\(\vec u\times\vec v = {_col(c)}\), and its scalar product with \(\vec w\) is \({t}\)."
    record('m67_vp_triple', **_rec_vec('u', u), **_rec_vec('v', v), **_rec_vec('w', w))
    slip = _dot(_cross_slip(u, v), w)
    return practice(q, s, "Find u × v first, then its scalar product with w.", 1, str(t), atype='number',
                    answer_slips=_slips((str(slip) if slip != t else None, 'k67.cross_middle_sign')))


@practice_kind('K152')
def vp_coplanar(tier):
    while True:
        A = _vec((-3, 3), nonzero=False)
        ab, ac = _vec((-3, 3)), _vec((-3, 3))
        n = _cross(ab, ac)
        if n[2] != 0 and any(n):
            break
    s_, t_ = random.randint(-2, 2), random.randint(-2, 2)
    D = _add(A, _add(_mul(s_, ab), _mul(t_, ac)))
    xD, yD = D[0], D[1]
    # d from n · AD = 0 (z unknown)
    d = F(n[2] * A[2] - n[0] * (xD - A[0]) - n[1] * (yD - A[1]), n[2])
    B, C = _add(A, ab), _add(A, ac)
    def lin(x, a):          # 'x − a' tidily
        return rf"{x}{-a:+d}" if a else x

    def times(c, e):        # c(e), or cd when e is d alone
        return (rf"{'-' if c == -1 else ('' if c == 1 else c)}d" if e == 'd' else rf"{c}({e})")
    if tier == D_:
        # d in two coordinates of D(d, yD, d + r): collect the terms in d
        if n[0] + n[2] == 0:
            return vp_coplanar(tier)
        r = random.choice((1, 2, -1, -2, 3))
        const = n[1] * (yD - A[1]) - n[0] * A[0] + n[2] * (r - A[2])
        d = F(-const, n[0] + n[2])
        q = (rf"Find the value of \(d\) that puts the points \({_pt('A', A)}\), \({_pt('B', B)}\), \({_pt('C', C)}\) and "
             rf"\(D\left(d,\,{yD},\,d{r:+d}\right)\) in one plane.")
        ad = [lin('d', A[0]), str(yD - A[1]), lin('d', A[2] - r)]
        s = (rf"The points are coplanar when \((\overrightarrow{{AB}}\times\overrightarrow{{AC}})\cdot\overrightarrow{{AD}} = 0\). "
             rf"\(\overrightarrow{{AB}} = {_col(ab)}\), \(\overrightarrow{{AC}} = {_col(ac)}\) and "
             rf"\(\overrightarrow{{AB}}\times\overrightarrow{{AC}} = {_col(n)}\). With \(\overrightarrow{{AD}} = {_col(ad)}\): "
             rf"\({times(n[0], ad[0])}+{par(n[1])}\times{par(yD - A[1])}+{times(par(n[2]), ad[2])} = 0\), that is "
             rf"\({n[0] + n[2]}d+{const} = 0\), so \(d = {frac_tex(d)}\).")
        record('m67_vp_coplanar', form='two', **_rec_vec('a', A), **_rec_vec('b', B), **_rec_vec('c', C), dy=yD, dr=r)
        return practice(q, s, "Make the triple product of AB, AC and AD zero, then collect the terms in d.", 1, frac_key(d),
                        atype='fraction')
    ad = [str(xD - A[0]), str(yD - A[1]), lin('d', A[2])]
    const = n[0] * (xD - A[0]) + n[1] * (yD - A[1]) - n[2] * A[2]
    q = (rf"Find the value of \(d\) that puts the points \({_pt('A', A)}\), \({_pt('B', B)}\), \({_pt('C', C)}\) and "
         rf"\(D\left({xD},\,{yD},\,d\right)\) in one plane.")
    s = (rf"The points are coplanar when \((\overrightarrow{{AB}}\times\overrightarrow{{AC}})\cdot\overrightarrow{{AD}} = 0\). "
         rf"\(\overrightarrow{{AB}} = {_col(ab)}\), \(\overrightarrow{{AC}} = {_col(ac)}\) and "
         rf"\(\overrightarrow{{AB}}\times\overrightarrow{{AC}} = {_col(n)}\). With \(\overrightarrow{{AD}} = {_col(ad)}\): "
         rf"\({n[0]}\times{par(xD - A[0])}+{par(n[1])}\times{par(yD - A[1])}+{times(par(n[2]), ad[2])} = 0\), that is "
         rf"\({n[2]}d+{const} = 0\), so \(d = {frac_tex(d)}\).")
    record('m67_vp_coplanar', **_rec_vec('a', A), **_rec_vec('b', B), **_rec_vec('c', C), dx=xD, dy=yD)
    return practice(q, s, "Four points are in one plane when the triple product of AB, AC and AD is 0.", 1, frac_key(d),
                    atype='fraction')


# =====================================================================================================================
# 5p_planes_intersections
# =====================================================================================================================

def _plane_tex(n, d):
    """ax + by + cz = d in TeX (zero terms left out)."""
    out = ''
    for c, name in zip(n, 'xyz'):
        if c == 0:
            continue
        coef = '' if abs(c) == 1 else str(abs(c))
        out += ('-' if c < 0 else ('+' if out else '')) + coef + name
    return f'{out} = {d}'


def _lin_tex(const, terms):
    """const + a s + b t in TeX (zero terms left out)."""
    out = str(const) if const else ''
    for c, name in terms:
        if c == 0:
            continue
        coef = '' if abs(c) == 1 else str(abs(c))
        out += ('-' if c < 0 else ('+' if out else '')) + coef + name
    return out or '0'


@practice_kind('K153')
def pl_param_point(tier):
    if tier == I_:
        # the point on the z-axis: s and t come first, from x = 0 and y = 0
        while True:
            u, v = _vec((-3, 3)), _vec((-3, 3))
            if u[0] * v[1] - u[1] * v[0] != 0:
                break
        s_, t_ = random.choice((1, 2, -1, -2)), random.choice((1, -1, 2, 3))
        A = [-(s_ * u[0] + t_ * v[0]), -(s_ * u[1] + t_ * v[1]), random.randint(-4, 4)]
        z = A[2] + s_ * u[2] + t_ * v[2]
        q = (rf"A plane has the vector equation \(\vec r = {_col(A)}+s{_col(u)}+t{_col(v)}\). Find the point where the plane "
             rf"meets the \(z\)-axis.")
        s = (rf"On the \(z\)-axis \(x = 0\) and \(y = 0\): \({_lin_tex(A[0], ((u[0], 's'), (v[0], 't')))} = 0\) and "
             rf"\({_lin_tex(A[1], ((u[1], 's'), (v[1], 't')))} = 0\). Solving gives \(s = {s_}\) and \(t = {t_}\). Then "
             rf"\(z = {A[2]}+{par(u[2])}\times{par(s_)}+{par(v[2])}\times{par(t_)} = {z}\), and the point is "
             rf"\(\left(0,\,0,\,{z}\right)\).")
        record('m67_pl_param_point', form='axis', **_rec_vec('a', A), **_rec_vec('u', u), **_rec_vec('v', v))
        return practice(q, s, "On the z-axis x = 0 and y = 0: solve these two equations for s and t first.", 1,
                        _tkey([0, 0, z]), atype='point', fmt='e.g. (0, 0, 4)',
                        answer_slips=_slips((_tkey([0, 0, A[2]]) if A[2] != z else None, 'k67.axis_z_not_found')))
    A, u, v = _vec((-4, 4), nonzero=False), _vec((-3, 3)), _vec((-3, 3))
    s_, t_ = random.choice((1, 2, -1, 3)), random.choice((1, -1, 2, -2))
    P = [F(x) for x in _add(A, _add(_mul(s_, u), _mul(t_, v)))]
    q = (rf"A plane has the vector equation \(\vec r = {_col(A)}+s{_col(u)}+t{_col(v)}\). Find the point of the plane with "
         rf"\(s = {frac_tex(F(s_))}\) and \(t = {frac_tex(F(t_))}\).")
    s = rf"Put the values in: \(\vec r = {_col(P)}\)."
    record('m67_pl_param_point', s=frac_key(F(s_)), t=frac_key(F(t_)), **_rec_vec('a', A), **_rec_vec('u', u), **_rec_vec('v', v))
    slip = _add(_mul(s_, u), _mul(t_, v))
    return practice(q, s, "r = OA + s u + t v: start from the point A.", 1, _tkey(P), atype='point',
                    fmt='e.g. (1, 0, 4)', answer_slips=_slips((_tkey(slip), 'k67.param_forgot_point')))


@practice_kind('K154')
def pl_cartesian_d(tier):
    n, P = _vec((-5, 5)), _vec((-5, 5), nonzero=False)
    d = _dot(n, P)
    if tier == I_:
        # the plane contains a line: the line's point gives d (its direction is no point of the plane)
        while True:
            u = _cross(n, _vec((-2, 2)))
            if any(u):
                break
        g = math.gcd(*[abs(x) for x in u])
        u = [x // g for x in u]
        q = (rf"The plane \({_plane_tex(n, 'd')}\) contains the line \(\vec r = {_col(P)}+t{_col(u)}\). Find \(d\).")
        record('m67_pl_cartesian_d', form='line', **_rec_vec('n', n), **_rec_vec('p', P), **_rec_vec('u', u))
        lead = r"The point \(P\) of the line (\(t = 0\)) is in the plane: "
    else:
        q = (rf"The plane through \({_pt('P', P)}\) with normal vector \(\vec n = {_col(n)}\) has the equation "
             rf"\({_plane_tex(n, 'd')}\). Find \(d\).")
        record('m67_pl_cartesian_d', form='normal', **_rec_vec('n', n), **_rec_vec('p', P))
        lead = r"\(P\) is in the plane: "
    times = r'\times '
    terms = '+'.join(f'{par(a)}{times}{par(b)}' for a, b in zip(n, P) if a)
    s = lead + chain('d', terms, str(d)) + '.'
    return practice(q, s, "Put the coordinates of P into ax + by + cz.", 1, str(d), atype='number',
                    answer_slips=_slips((str(-d) if d else None, 'k67.plane_d_sign')))


def _cross_free(n1, n2):
    w = _cross(n1, n2)
    return any(w)


@practice_kind('K157')
def pl_two_planes_line(tier):
    while True:
        n1, n2 = _vec((-4, 4)), _vec((-4, 4))
        w = _cross(n1, n2)
        if any(w) and w[1] != 0:
            break
    d1, d2 = random.randint(-6, 6), random.randint(-6, 6)
    if tier == D_:
        # the second plane is given by three points: its normal AB × AC comes first
        while True:
            A, ab, ac = _vec((-3, 3), nonzero=False), _vec((-2, 2)), _vec((-2, 2))
            n2 = _cross(ab, ac)
            w = _cross(n1, n2)
            if any(n2) and any(w) and w[1] != 0:
                break
        B, C = _add(A, ab), _add(A, ac)
        q = (rf"The plane \({_plane_tex(n1, d1)}\) and the plane through \({_pt('A', A)}\), \({_pt('B', B)}\) and "
             rf"\({_pt('C', C)}\) meet in a line. Give a direction vector of this line.")
        s = (rf"A normal of the plane \(ABC\) is \(\overrightarrow{{AB}}\times\overrightarrow{{AC}} = {_col(ab)}\times{_col(ac)} = "
             rf"{_col(n2)}\). The line is perpendicular to both normals \({_col(n1)}\) and \({_col(n2)}\), so its direction is "
             rf"their vector product: \({_col(w)}\) (or any multiple).")
        record('m67_pl_two_planes_line', form='points', d1=d1, **_rec_vec('m', n1), **_rec_vec('a', A), **_rec_vec('b', B),
               **_rec_vec('c', C))
        slip = _cross_slip(n1, n2)
        bad = any(slip[i] * w[j] != slip[j] * w[i] for i in range(3) for j in range(3))
        return practice(q, s, "Find a normal of the plane ABC first (AB × AC); the direction is n₁ × n₂.", 1, _tkey(w),
                        atype='direction', fmt='e.g. (2, −1, 3)',
                        answer_slips=_slips((_tkey(slip) if bad else None, 'k67.cross_middle_sign')))
    q = (rf"The planes \({_plane_tex(n1, d1)}\) and \({_plane_tex(n2, d2)}\) meet in a line. Give a direction vector of "
         rf"this line.")
    s = (rf"The line is perpendicular to both normals \({_col(n1)}\) and \({_col(n2)}\), so its direction is their vector "
         rf"product: \({_col(w)}\) (or any multiple).")
    record('m67_pl_two_planes_line', d1=d1, d2=d2, **_rec_vec('m', n1), **_rec_vec('n', n2))
    slip = _cross_slip(n1, n2)
    bad = any(slip[i] * w[j] != slip[j] * w[i] for i in range(3) for j in range(3))
    return practice(q, s, "The direction is n₁ × n₂.", 1, _tkey(w), atype='direction', fmt='e.g. (2, −1, 3)',
                    answer_slips=_slips((_tkey(slip) if bad else None, 'k67.cross_middle_sign')))


_LINES = {
    'meet': 'They meet at one point',
    'parallel': 'They are parallel (and different)',
    'same': 'They are the same line',
    'skew': 'They are skew',
}


@mcq_kind('K158')
def pl_two_lines(tier):
    # foundational: a point check (parallel, or the second line starts on the first); intermediate: parallel or the same
    # line; difficult: meet or skew, which needs the system in t and s
    kinds = {F_: ('meet', 'parallel'), I_: ('parallel', 'same'), D_: ('meet', 'skew')}[tier]
    rel = random.choice(kinds)
    A, u = _vec((-3, 4), nonzero=False), _vec((-3, 3))
    if rel == 'meet' and tier == F_:
        while True:
            v = _vec((-3, 3))
            if any(_cross(u, v)):
                break
        B = _add(A, _mul(random.choice((1, -1, 2)), u))
    elif rel in ('parallel', 'same'):
        v = _mul(random.choice((2, -1, 3, -2)), u)
        if rel == 'same':
            B = _add(A, _mul(random.choice((1, 2, -1)), u))
        else:
            while True:
                B = _add(A, _vec((-3, 3)))
                if any(_cross(_sub(B, A), u)):
                    break
    else:
        while True:
            v = _vec((-3, 3))
            if any(_cross(u, v)):
                break
        if rel == 'meet':
            M = _add(A, _mul(random.choice((1, -1, 2)), u))
            B = _sub(M, _mul(random.choice((1, -1, 2)), v))
        else:
            n = _cross(u, v)
            B = _add(A, _add(_mul(random.choice((1, -1)), n), _mul(random.choice((0, 1)), u)))
    q = (rf"What is the relative position of the lines \(\vec r = {_col(A)}+t{_col(u)}\) and \(\vec r = {_col(B)}+s{_col(v)}\)?")
    texts = list(_LINES.values()) if tier != F_ else [_LINES[k] for k in ('meet', 'parallel', 'skew')]
    random.shuffle(texts)
    notes = {}
    if rel == 'skew':
        notes[_LINES['meet']] = 'k67.lines_skew_not_meet'
    if rel == 'same' and tier != F_:
        notes[_LINES['parallel']] = 'k67.lines_same_or_parallel'
    if rel == 'parallel' and tier != F_:
        notes[_LINES['same']] = 'k67.lines_same_or_parallel'
    if rel == 'meet':
        notes[_LINES['skew']] = 'k67.lines_meet_not_skew'
    letters = 'ABCD'
    o = [f'{letters[i]}  {t}' for i, t in enumerate(texts)]
    option_notes.register({t: n for t, n in notes.items() if t in texts and t != _LINES[rel]})
    letter = letters[texts.index(_LINES[rel])]
    why = {
        'meet': ('The directions are not parallel, and the point of the second line is on the first line (take t = '
                 f'{next(F(b - a, c) for a, b, c in zip(A, B, u) if c)}): they meet there.' if tier == F_ else
                 'The directions are not parallel, and solving the equations coordinate by coordinate gives one value of t '
                 'and s that works in all three: they meet.'),
        'parallel': 'The directions are multiples, but the point of one line is not on the other: parallel.',
        'same': 'The directions are multiples, and the point of the second line is on the first: the same line.',
        'skew': 'The directions are not parallel, and the equations have no solution (the third one fails): skew.',
    }[rel]
    s = f"{why} Answer: <strong>{letter}</strong>"
    record('m67_pl_two_lines', **_rec_vec('a', A), **_rec_vec('u', u), **_rec_vec('b', B), **_rec_vec('v', v))
    return q, s, 'Parallel directions? Then check a point. Not parallel? Solve for t and s.', 1, o, letter


@practice_kind('K160')
def pl_line_plane_point(tier):
    while True:
        n, A, u = _vec((-3, 3)), _vec((-4, 4), nonzero=False), _vec((-3, 3))
        if _dot(n, u) != 0 and (tier != D_ or 0 not in u):
            break
    t = random.choice((1, 2, -1, -2, 3)) if tier != D_ else random.choice((F(1, 2), F(-3, 2), 2, -1))
    P = [F(x) for x in _add(A, _mul(t, u))]
    d = _dot(n, P)
    if F(d).denominator != 1:
        return pl_line_plane_point(tier)
    d = int(d)
    nu = _dot(n, u)
    t_term = ('+' if nu > 0 else '-') + ('' if abs(nu) == 1 else str(abs(nu))) + 't'
    put = (rf"Put the coordinates of the line into the plane's equation: \({_dot(n, A)}{t_term} = {d}\), so "
           rf"\(t = {frac_tex(F(t))}\). The point is \({_col(P)}\).")
    if tier == I_:
        # the line through two points: its direction AB first
        B = _add(A, u)
        q = (rf"Find the point where the line through \({_pt('A', A)}\) and \({_pt('B', B)}\) meets the plane "
             rf"\({_plane_tex(n, d)}\).")
        s = rf"\(\overrightarrow{{AB}} = {_col(u)}\), so the line is \(\vec r = {_col(A)}+t{_col(u)}\). " + put
        record('m67_pl_line_plane_point', form='points', d=d, **_rec_vec('n', n), **_rec_vec('a', A), **_rec_vec('b', B))
    elif tier == D_:
        # the line in Cartesian form: read a point and a direction first
        parts = [rf"\dfrac{{{name}{-a:+d}}}{{{p}}}".replace('+0', '') for name, a, p in zip('xyz', A, u)]
        q = (rf"Find the point where the line \({' = '.join(parts)}\) meets the plane \({_plane_tex(n, d)}\).")
        s = rf"The line passes through \({_pt('A', A)}\) with direction \({_col(u)}\): \(\vec r = {_col(A)}+t{_col(u)}\). " + put
        record('m67_pl_line_plane_point', d=d, **_rec_vec('n', n), **_rec_vec('a', A), **_rec_vec('u', u))
    else:
        q = rf"Find the point where the line \(\vec r = {_col(A)}+t{_col(u)}\) meets the plane \({_plane_tex(n, d)}\)."
        s = put
        record('m67_pl_line_plane_point', d=d, **_rec_vec('n', n), **_rec_vec('a', A), **_rec_vec('u', u))
    slip = [F(x) for x in _add(A, _mul(-t, u))]
    return practice(q, s, "Put x, y and z of the line into the plane's equation and solve for t.", 1, _tkey(P),
                    atype='point', fmt='e.g. (1, 2, −3)', answer_slips=_slips((_tkey(slip), 'k67.line_plane_t_sign')))


@practice_kind('K162')
def pl_projection(tier):
    n = _vec((-2, 2))
    H = _vec((-4, 4), nonzero=False)
    k = random.choice((1, -1, 2, -2))
    P = _add(H, _mul(k, n))
    d = _dot(n, H)
    if tier == D_:
        # the plane is given by three points: a normal AB × AC first
        if math.gcd(*[abs(x) for x in n]) != 1:
            return pl_projection(tier)
        while True:
            e1, e2 = _cross(n, _vec((-1, 1))), _cross(n, _vec((-1, 1)))
            if any(_cross(e1, e2)):
                break
        A, B, C = _add(H, e1), _add(H, e2), _add(H, _add(e1, e2))
        if A == H or B == H or C == H:
            return pl_projection(tier)
        N = _cross(_sub(B, A), _sub(C, A))
        g = math.gcd(*[abs(x) for x in N])
        N = [x // g for x in N]
        q = (rf"Find the orthogonal projection \(H\) of \({_pt('P', P)}\) on the plane through \({_pt('A', A)}\), "
             rf"\({_pt('B', B)}\) and \({_pt('C', C)}\).")
        kk = F(_dot(N, _sub(P, A)), _dot(N, N))
        s = (rf"\(\overrightarrow{{AB}}\times\overrightarrow{{AC}}\) is a multiple of \(\vec n = {_col(N)}\), so the plane is "
             rf"\({_plane_tex(N, _dot(N, A))}\). The line through \(P\) along the normal is \(\vec r = {_col(P)}+t{_col(N)}\). "
             rf"Putting it into the plane gives \(t = {frac_tex(-kk)}\), so \(H\) is \({_col(H)}\).")
        record('m67_pl_projection', form='points', **_rec_vec('p', P), **_rec_vec('a', A), **_rec_vec('b', B), **_rec_vec('c', C))
        slip = [F(x) for x in _add(P, _mul(kk, N))]
        return practice(q, s, "Find a normal (AB × AC) and the plane's equation, then move from P along the normal.", 1,
                        _tkey(H), atype='point', fmt='e.g. (1, 0, 2)', answer_slips=_slips((_tkey(slip), 'k67.projection_sign')))
    q = rf"Find the orthogonal projection \(H\) of \({_pt('P', P)}\) on the plane \({_plane_tex(n, d)}\)."
    s = (rf"The line through \(P\) along the normal is \(\vec r = {_col(P)}+t{_col(n)}\). Putting it into the plane gives "
         rf"\(t = {-k}\), so \(H\) is \({_col(H)}\).")
    record('m67_pl_projection', d=d, **_rec_vec('n', n), **_rec_vec('p', P))
    slip = _add(H, _mul(2 * k, n))
    return practice(q, s, "Move from P along the normal until you reach the plane.", 1, _tkey(H), atype='point',
                    fmt='e.g. (1, 0, 2)', answer_slips=_slips((_tkey(slip), 'k67.projection_sign')))


# =====================================================================================================================
# 5p_distances_angles_3d
# =====================================================================================================================

@practice_kind('K164')
def da_point_plane(tier):
    n = _sq(random.choice(QUADS)) if tier == I_ else random.choice(([1, 2, 2], [2, 1, 2], [2, 2, 1], [0, 3, 4], [3, 0, 4]))
    P = _vec((-4, 5), nonzero=False)
    d = random.randint(-9, 9)
    Q = _vec((-3, 3), nonzero=False)
    if tier != F_:
        n = _sq(n)
        d = _dot(n, Q)                                   # the plane goes through Q
    ln = math.isqrt(_norm2(n))
    val = _dot(n, P) - d
    if val == 0:
        return da_point_plane(tier)
    dist = F(abs(val), ln)
    formula = (rf"\(\dfrac{{|{_dot(n, P)}-{par(d)}|}}{{\sqrt{{{_norm2(n)}}}}} = \dfrac{{{abs(val)}}}{{{ln}}}\)"
               + (rf" \(= {frac_tex(dist)}\)." if dist.denominator != ln else '.'))
    if tier == I_:
        # the plane by a point and a normal: its equation (d) first
        q = (rf"Find the distance from \({_pt('P', P)}\) to the plane through \({_pt('Q', Q)}\) with normal vector "
             rf"\(\vec n = {_col(n)}\).")
        s = rf"\(Q\) is in the plane, so \(d = \vec n\cdot\overrightarrow{{OQ}} = {d}\): the plane is \({_plane_tex(n, d)}\). " + formula
        record('m67_da_point_plane', form='point_normal', **_rec_vec('n', n), **_rec_vec('p', P), **_rec_vec('q', Q))
    elif tier == D_:
        # the plane through three points: a normal AB × AC first
        while True:
            e1, e2 = _cross(n, _vec((-1, 1))), _cross(n, _vec((-1, 1)))
            if any(_cross(e1, e2)):
                break
        A, B, C = Q, _add(Q, e1), _add(Q, e2)
        N = _cross(e1, e2)
        q = (rf"Find the distance from \({_pt('P', P)}\) to the plane through \({_pt('A', A)}\), \({_pt('B', B)}\) and "
             rf"\({_pt('C', C)}\).")
        s = (rf"\(\overrightarrow{{AB}}\times\overrightarrow{{AC}} = {_col(e1)}\times{_col(e2)} = {_col(N)}\), a multiple of "
             rf"\(\vec n = {_col(n)}\). With \(A\) in the plane: \({_plane_tex(n, d)}\). " + formula)
        record('m67_da_point_plane', form='points', **_rec_vec('p', P), **_rec_vec('a', A), **_rec_vec('b', B),
               **_rec_vec('c', C))
    else:
        q = rf"Find the distance from \({_pt('P', P)}\) to the plane \({_plane_tex(n, d)}\)."
        s = formula
        record('m67_da_point_plane', d=d, **_rec_vec('n', n), **_rec_vec('p', P))
    return practice(q, s, "Distance = |ax₀ + by₀ + cz₀ − d| / √(a² + b² + c²).", 1, frac_key(dist), atype='fraction',
                    answer_slips=_slips((str(abs(val)) if tier != D_ else None, 'k67.distance_no_norm')))


@practice_kind('K165')
def da_parallel_planes(tier):
    n = _sq(random.choice(QUADS))
    ln = math.isqrt(_norm2(n))
    d1 = random.randint(-9, 9)
    if tier == D_:
        # a line parallel to a plane: every point of the line is at the same distance
        while True:
            u = _cross(n, _vec((-1, 1)))
            if any(u):
                break
        g = math.gcd(*[abs(x) for x in u])
        u = [x // g for x in u]
        A = _vec((-4, 4), nonzero=False)
        val = _dot(n, A) - d1
        if val == 0:
            return da_parallel_planes(tier)
        gap = F(abs(val), ln)
        q = (rf"The line \(\vec r = {_col(A)}+t{_col(u)}\) is parallel to the plane \({_plane_tex(n, d1)}\). Find the distance "
             rf"between the line and the plane.")
        s = (rf"\(\vec n\cdot\vec u = {_dot(n, u)}\), so the line is parallel to the plane and all its points are at the same "
             rf"distance. Take the point \({_pt('A', A)}\): \(\dfrac{{|{_dot(n, A)}-{par(d1)}|}}{{\sqrt{{{_norm2(n)}}}}} = "
             rf"{frac_tex(gap)}\).")
        record('m67_da_parallel_planes', form='line', d1=d1, **_rec_vec('n', n), **_rec_vec('a', A), **_rec_vec('u', u))
        return practice(q, s, "Take one point of the line and find its distance to the plane.", 1, frac_key(gap),
                        atype='fraction', answer_slips=_slips((str(abs(val)) if ln != 1 else None, 'k67.distance_no_norm')))
    m = 1 if tier == F_ else random.choice((2, 3, -2))
    d2 = m * (d1 + random.choice([v for v in range(-12, 13) if v]))
    while d2 % m:
        d2 += 1
    gap = F(abs(F(d2, m) - d1), ln)
    q = (rf"Find the distance between the parallel planes \({_plane_tex(n, d1)}\) and \({_plane_tex(_mul(m, n), d2)}\).")
    s = ((rf"Divide the second equation by \({m}\): \({_plane_tex(n, frac_tex(F(d2, m)))}\). " if m != 1 else '')
         + rf"The distance is \(\dfrac{{|{frac_tex(F(d2, m))}-{par(d1)}|}}{{{ln}}} = {frac_tex(gap)}\).")
    record('m67_da_parallel_planes', d1=d1, d2=d2, m=m, **_rec_vec('n', n), derived=('m',))
    slip = F(abs(d2 - d1), ln)
    return practice(q, s, "Write both planes with the same normal first, then |d₂ − d₁| / |n|.", 1, frac_key(gap),
                    atype='fraction', answer_slips=_slips((frac_key(slip) if m != 1 else None, 'k67.planes_not_rescaled')))


@practice_kind('K166')
def da_point_line(tier):
    while True:
        A, u = _vec((-3, 3), nonzero=False), _vec((-3, 3))
        e = _cross(u, _vec((-1, 1)))                     # P sits off the line along e, perpendicular to u
        if any(e):
            break
    P = _add(_add(A, _mul(random.choice((1, -1, 2)), u)), e)
    ap = _sub(P, A)
    w = _cross(ap, u)
    dist = sp.sqrt(sp.Rational(_norm2(w), _norm2(u)))
    if tier == D_:
        B = _add(A, u)
        q = (rf"Find the distance from \({_pt('P', P)}\) to the line through \({_pt('A', A)}\) and \({_pt('B', B)}\). "
             rf"Give the exact value.")
        start = rf"The line has the direction \(\vec u = \overrightarrow{{AB}} = {_col(u)}\) and passes through \(A\). "
        record('m67_da_point_line', form='points', **_rec_vec('a', A), **_rec_vec('b', B), **_rec_vec('p', P))
    else:
        q = rf"Find the distance from \({_pt('P', P)}\) to the line \(\vec r = {_col(A)}+t{_col(u)}\). Give the exact value."
        start = rf"The line passes through \({_pt('A', A)}\) with direction \(\vec u = {_col(u)}\). "
        record('m67_da_point_line', **_rec_vec('a', A), **_rec_vec('u', u), **_rec_vec('p', P))
    s = (start + rf"\(\overrightarrow{{AP}} = {_col(ap)}\) and \(\overrightarrow{{AP}}\times\vec u = {_col(w)}\), so "
         rf"\(|\overrightarrow{{AP}}\times\vec u| = \sqrt{{{_norm2(w)}}}\) and \(|\vec u| = \sqrt{{{_norm2(u)}}}\). The distance is "
         rf"\(\dfrac{{|\overrightarrow{{AP}}\times\vec u|}}{{|\vec u|}} = \sqrt{{\dfrac{{{_norm2(w)}}}{{{_norm2(u)}}}}} = {tex(dist)}\).")
    return practice(q, s, "Distance = |AP × u| / |u|, with A a point of the line.", 1, key(dist), atype='exact_value',
                    fmt='e.g. √6', answer_slips=_slips((key(sp.sqrt(_norm2(_sub(P, A)))), 'k67.point_line_to_A')))


def _angle(u, v):
    c = sp.Rational(_dot(u, v)) / sp.sqrt(_norm2(u) * _norm2(v))
    return sp.acos(c) * 180 / sp.pi


@practice_kind('K168')
def da_angle_lines(tier):
    while True:
        u, v = _vec((-4, 4)), _vec((-4, 4))
        if _dot(u, v) != 0 and any(_cross(u, v)):
            break
    if tier != F_ and _dot(u, v) > 0:
        v = _mul(-1, v)                          # an obtuse pair, so the line angle differs
    ang = _angle(u, v)
    lines = tier != F_
    want = (180 - ang) if lines and _dot(u, v) < 0 else ang
    text = rounded(want, 1)
    if tier == D_:
        # lines through two points each: both directions come first
        A, C = _vec((-3, 3), nonzero=False), _vec((-3, 3), nonzero=False)
        B, D = _add(A, u), _add(C, v)
        q = (rf"Find the angle between the line through \({_pt('A', A)}\) and \({_pt('B', B)}\) and the line through "
             rf"\({_pt('C', C)}\) and \({_pt('D', D)}\), in degrees to 1 decimal place.")
        s = (rf"The directions are \(\vec u = \overrightarrow{{AB}} = {_col(u)}\) and \(\vec v = \overrightarrow{{CD}} = {_col(v)}\). "
             rf"\(\cos\theta = \dfrac{{\vec u\cdot\vec v}}{{|\vec u|\,|\vec v|}} = \dfrac{{{_dot(u, v)}}}{{\sqrt{{{_norm2(u)}}}"
             rf"\sqrt{{{_norm2(v)}}}}}\), so \(\theta\approx {rounded(ang, 1)}^\circ\). The angle between the lines is the acute "
             rf"one: \(180^\circ-\theta\approx {text}^\circ\).")
        record('m67_da_angle_lines', lines=1, form='points', **_rec_vec('a', A), **_rec_vec('b', B), **_rec_vec('c', C),
               **_rec_vec('e', D))
        return practice(q, s, "Find AB and CD first; cos θ = u·v / (|u||v|); between lines take the acute angle.", 1,
                        rounded_key(text), atype='rounded', fmt='e.g. 63.4',
                        answer_slips=_slips((rounded_key(rounded(ang, 1)), 'k67.line_angle_acute')))
    if lines:
        q = (rf"Find the angle between the lines \(\vec r = t{_col(u)}\) and \(\vec r = {_col(_vec((-2, 2), nonzero=False))}"
             rf"+s{_col(v)}\), in degrees to 1 decimal place.")
    else:
        q = rf"Find the angle between \(\vec u = {_col(u)}\) and \(\vec v = {_col(v)}\), in degrees to 1 decimal place."
    s = (rf"\(\cos\theta = \dfrac{{\vec u\cdot\vec v}}{{|\vec u|\,|\vec v|}} = \dfrac{{{_dot(u, v)}}}{{\sqrt{{{_norm2(u)}}}"
         rf"\sqrt{{{_norm2(v)}}}}}\), so \(\theta\approx {rounded(ang, 1)}^\circ\)"
         + (rf". The angle between the lines is the acute one: \(180^\circ-\theta\approx {text}^\circ\)." if lines else '.'))
    record('m67_da_angle_lines', lines=int(lines), **_rec_vec('u', u), **_rec_vec('v', v))
    slips = _slips((rounded_key(rounded(ang, 1)), 'k67.line_angle_acute')) if lines else []
    return practice(q, s, "cos θ = u·v / (|u||v|); between lines take the acute angle.", 1, rounded_key(text),
                    atype='rounded', fmt='e.g. 63.4', answer_slips=slips)


@practice_kind('K169')
def da_angle_planes(tier):
    while True:
        n1, n2 = _vec((-3, 3)), _vec((-3, 3))
        if _dot(n1, n2) < 0 and any(_cross(n1, n2)):
            break
    ang = _angle(n1, n2)
    want = 180 - ang
    d1, d2 = random.randint(-5, 5), random.randint(-5, 5)
    if tier == D_:
        # the second plane in vector form: its normal is the vector product of its directions
        while True:
            u, v = _vec((-2, 2)), _vec((-2, 2))
            n2 = _cross(u, v)
            if any(n2) and _dot(n1, n2) < 0 and any(_cross(n1, n2)):
                break
        ang = _angle(n1, n2)
        want = 180 - ang
        B = _vec((-3, 3), nonzero=False)
        q = (rf"Find the angle between the plane \({_plane_tex(n1, d1)}\) and the plane \(\vec r = {_col(B)}+s{_col(u)}+"
             rf"t{_col(v)}\), in degrees to 1 decimal place.")
        s = (rf"A normal of the second plane is \({_col(u)}\times{_col(v)} = {_col(n2)}\). With the normal \({_col(n1)}\) of the "
             rf"first: \(\cos\theta = \dfrac{{{_dot(n1, n2)}}}{{\sqrt{{{_norm2(n1)}}}\sqrt{{{_norm2(n2)}}}}}\), "
             rf"\(\theta\approx {rounded(ang, 1)}^\circ\). The angle between the planes is the acute one: \({rounded(want, 1)}^\circ\).")
        record('m67_da_angle_planes', form='param', d1=d1, **_rec_vec('m', n1), **_rec_vec('b', B), **_rec_vec('u', u),
               **_rec_vec('v', v))
        return practice(q, s, "Find a normal of the second plane (u × v) first; use the normals and take the acute angle.", 1,
                        rounded_key(rounded(want, 1)), atype='rounded', fmt='e.g. 70.5',
                        answer_slips=_slips((rounded_key(rounded(ang, 1)), 'k67.line_angle_acute')))
    q = (rf"Find the angle between the planes \({_plane_tex(n1, d1)}\) and \({_plane_tex(n2, d2)}\), in degrees to 1 decimal "
         rf"place.")
    s = (rf"The normals are \({_col(n1)}\) and \({_col(n2)}\): \(\cos\theta = \dfrac{{{_dot(n1, n2)}}}{{\sqrt{{{_norm2(n1)}}}"
         rf"\sqrt{{{_norm2(n2)}}}}}\), \(\theta\approx {rounded(ang, 1)}^\circ\). The angle between the planes is the acute one: "
         rf"\({rounded(want, 1)}^\circ\).")
    record('m67_da_angle_planes', d1=d1, d2=d2, **_rec_vec('m', n1), **_rec_vec('n', n2))
    return practice(q, s, "Use the normals; take the acute angle.", 1, rounded_key(rounded(want, 1)), atype='rounded',
                    fmt='e.g. 70.5', answer_slips=_slips((rounded_key(rounded(ang, 1)), 'k67.line_angle_acute')))


@practice_kind('K170')
def da_angle_line_plane(tier):
    while True:
        n, u = _vec((-3, 3)), _vec((-3, 3))
        if _dot(n, u) != 0 and any(_cross(n, u)):
            break
    A = _vec((-3, 3), nonzero=False)
    d = random.randint(-5, 5)
    lead = ''
    if tier == D_:
        # the plane through three points: a normal AB × AC first
        while True:
            P0, ab, ac = _vec((-3, 3), nonzero=False), _vec((-2, 2)), _vec((-2, 2))
            n = _cross(ab, ac)
            if any(n) and _dot(n, u) != 0 and any(_cross(n, u)):
                break
        P1, P2 = _add(P0, ab), _add(P0, ac)
        plane_words = rf"the plane through \({_pt('A', P0)}\), \({_pt('B', P1)}\) and \({_pt('C', P2)}\)"
        lead = (rf"A normal of the plane is \(\vec n = \overrightarrow{{AB}}\times\overrightarrow{{AC}} = {_col(ab)}\times{_col(ac)}"
                rf" = {_col(n)}\). ")
        record('m67_da_angle_line_plane', form='points', **_rec_vec('l', A), **_rec_vec('u', u), **_rec_vec('a', P0),
               **_rec_vec('b', P1), **_rec_vec('c', P2))
        line_point = A
    else:
        plane_words = rf"the plane \({_plane_tex(n, d)}\)"
        record('m67_da_angle_line_plane', d=d, **_rec_vec('n', n), **_rec_vec('a', A), **_rec_vec('u', u))
        line_point = A
    phi = _angle(n, u)
    acute = phi if phi < 90 else 180 - phi
    want = 90 - acute
    q = (rf"Find the angle between the line \(\vec r = {_col(line_point)}+t{_col(u)}\) and {plane_words}, in degrees "
         rf"to 1 decimal place.")
    s = lead + (rf"The acute angle between the direction and the normal is \(\approx {rounded(acute, 1)}^\circ\) "
         rf"(from \(\cos\alpha = \dfrac{{|\vec n\cdot\vec u|}}{{|\vec n|\,|\vec u|}} = \dfrac{{{abs(_dot(n, u))}}}"
         rf"{{\sqrt{{{_norm2(n)}}}\sqrt{{{_norm2(u)}}}}}\)). The angle with the plane is "
         rf"\(90^\circ\) minus it: \(\approx {rounded(want, 1)}^\circ\).")
    hint = ("Find a normal of the plane (AB × AC), the angle with it, then take 90° minus it." if tier == D_ else
            "Find the angle with the normal, then take 90° minus it.")
    return practice(q, s, hint, 1, rounded_key(rounded(want, 1)),
                    atype='rounded', fmt='e.g. 19.5', answer_slips=_slips((rounded_key(rounded(acute, 1)),
                                                                           'k67.line_plane_normal_angle')))


# =====================================================================================================================
# Second wave (Phase 2b): 5p_lines_3d K136 K137 K139 K142 K144, 5p_vector_product K146 K149 K151,
# 5p_planes_intersections K155 K156 K159 K161 K163, 5p_distances_angles_3d K167 K171 K172
# =====================================================================================================================

def _row(v):
    """A point or vector as a row (x, y, z) in TeX, for option texts."""
    return r"\left(" + _SEP.join(frac_tex(F(x)) for x in v) + r"\right)"


def _fixed(texts, correct, notes):
    letters = 'ABCDEF'
    option_notes.register({t: n for t, n in notes.items() if t != correct and t in texts})
    return [f'{letters[i]}  {t}' for i, t in enumerate(texts)], letters[texts.index(correct)]


@practice_kind('K136')
def l3_unit(tier):
    v = _sq(random.choice(QUADS))
    length = math.isqrt(_norm2(v))
    if tier == I_:
        # a vector of a given length: the unit vector first, then scale it
        L = random.choice([n for n in (2, 4, 5, 6, 10) if n % length])
        w = [F(L * x, length) for x in v]
        q = rf"Find the vector of length \({L}\) in the direction of \(\vec v = {_col(v)}\)."
        squares = '+'.join(f'({x})^2' if x < 0 else f'{x}^2' for x in v)
        s = (rf"\(|\vec v| = \sqrt{{{squares}}} = {length}\). The unit vector is \(\dfrac{{1}}{{{length}}}\vec v\); "
             rf"multiply it by {L}: \({L}\times\dfrac{{1}}{{{length}}}\vec v = {frac_tex(F(L, length))}\vec v = {_col(w)}\).")
        record('m67_l3_unit', **_rec_vec('v', v), length=L)
        return practice(q, s, "Find the unit vector in the direction of v, then multiply it by the length you want.", 1,
                        _tkey(w), atype='vector3', fmt='e.g. (10/3, 20/3, 20/3)',
                        answer_slips=_slips((_tkey([F(x, length) for x in v]), 'k67.length_not_scaled'),
                                            (_tkey(_mul(L, v)), 'k67.length_not_unit')))
    unit = [F(x, length) for x in v]
    q = rf"Find the unit vector in the direction of \(\vec v = {_col(v)}\)."
    squares = '+'.join(f'({x})^2' if x < 0 else f'{x}^2' for x in v)
    s = (rf"\(|\vec v| = \sqrt{{{squares}}} = {length}\). Divide \(\vec v\) by its length: \({_col(unit)}\).")
    record('m67_l3_unit', **_rec_vec('v', v))
    return practice(q, s, "Divide the vector by its length.", 1, _tkey(unit), atype='vector3', fmt='e.g. (1/3, 2/3, 2/3)',
                    answer_slips=_slips((_tkey([F(x, length * length) for x in v]), 'k67.unit_by_square')))


@mcq_kind('K137')
def l3_on_line(tier):
    A, u = _vec((-4, 4), nonzero=False), _vec((-3, 3))
    while sum(1 for x in u if x) < 2:
        u = _vec((-3, 3))
    t0 = random.choice((2, -1, 3, -2)) if tier != D_ else random.choice((F(1, 2), F(-3, 2), F(5, 2)))
    P = [F(x) for x in _add(A, _mul(t0, u))]
    wrong = []
    for k in random.sample(range(3), 3):
        Q = list(P)
        Q[k] += random.choice((1, -1, 2))
        wrong.append(Q)
    texts = [rf"\({_row(P)}\)"] + [rf"\({_row(Q)}\)" for Q in wrong]
    right = texts[0]
    order = list(dict.fromkeys(texts))
    random.shuffle(order)
    o, letter = _fixed(order, right, {t: 'k67.line_one_coordinate' for t in texts[1:]})
    if tier == I_:
        # one more step: the line is given by two of its points, so the direction AB comes first
        B = _add(A, u)
        q = rf"Which point lies on the line through \({_pt('A', A)}\) and \({_pt('B', B)}\)?"
        s = (rf"A direction vector is \(\overrightarrow{{AB}} = {_col(u)}\), so the line is \(\vec r = {_col(A)}+t{_col(u)}\). "
             rf"For \({_row(P)}\) the same value \(t = {frac_tex(F(t0))}\) works in all three coordinates; for each other "
             rf"point the value of \(t\) from one coordinate fails in another. Answer: <strong>{letter}</strong>")
        record('m67_l3_on_line', **_rec_vec('a', A), **_rec_vec('u', u), derived=('u1', 'u2', 'u3'))
        return q, s, 'Find the direction AB first; then find t from one coordinate and check it in the other two.', 1, o, letter
    q = rf"Which point lies on the line \(\vec r = {_col(A)}+t{_col(u)}\)?"
    s = (rf"For \({_row(P)}\) the same value \(t = {frac_tex(F(t0))}\) works in all three coordinates. For each other point "
         rf"the value of \(t\) from one coordinate fails in another. Answer: <strong>{letter}</strong>")
    record('m67_l3_on_line', **_rec_vec('a', A), **_rec_vec('u', u))
    return q, s, 'Find t from one coordinate, then check it in the other two.', 1, o, letter


@practice_kind('K139')
def l3_two_points(tier):
    while True:
        A, B = _vec((-5, 5), nonzero=False), _vec((-5, 5), nonzero=False)
        AB = _sub(B, A)
        S = _add(A, B)
        if any(AB) and any(_cross(AB, S)) and any(_cross(AB, B)):
            break
    q = rf"Give a direction vector of the line through \({_pt('A', A)}\) and \({_pt('B', B)}\)."
    s = rf"\(\overrightarrow{{AB}} = \vec b-\vec a = {_col(AB)}\) (or any non-zero multiple of it)."
    record('m67_l3_two_points', **_rec_vec('a', A), **_rec_vec('b', B))
    return practice(q, s, "A direction vector is AB = B − A.", 1, _tkey(AB), atype='direction', fmt='e.g. (2, −1, 3)',
                    answer_slips=_slips((_tkey(S), 'k67.direction_sum')))


_COLLINEAR = ('They lie on one line', 'They do not lie on one line', 'Two of them are the same point')
_TWO_LINES = ('They are the same line', 'They are parallel (and different)', 'They are neither parallel nor the same')


@mcq_kind('K142')
def l3_collinear(tier):
    if tier == I_:
        A, u = _vec((-4, 4), nonzero=False), _vec((-3, 3))
        B = _add(A, u)
        on = random.random() < 0.5
        while True:
            C = _add(A, _mul(random.choice((2, -1, 3)), u))
            if not on:
                C = list(C)
                C[random.randint(0, 2)] += random.choice((1, -1, 2))
            if list(C) != list(A) and list(C) != list(B):
                break
        q = (rf"Do the points \({_pt('A', A)}\), \({_pt('B', B)}\) and \({_pt('C', C)}\) lie on one line?")
        right = _COLLINEAR[0] if not any(_cross(_sub(B, A), _sub(C, A))) else _COLLINEAR[1]
        notes = {t: 'k67.collinear_check' for t in _COLLINEAR}
        s = (rf"\(\overrightarrow{{AB}} = {_col(_sub(B, A))}\) and \(\overrightarrow{{AC}} = {_col(_sub(C, A))}\) "
             + ("are multiples: the points lie on one line." if right == _COLLINEAR[0] else
                "are not multiples: the points do not lie on one line."))
        record('m67_l3_collinear', form='points', **_rec_vec('a', A), **_rec_vec('b', B), **_rec_vec('c', C))
        texts = list(_COLLINEAR)
    else:
        A, u = _vec((-3, 4), nonzero=False), _vec((-3, 3))
        rel = random.choice(('same', 'parallel', 'neither'))
        if rel == 'neither':
            while True:
                v = _vec((-3, 3))
                if any(_cross(u, v)):
                    break
            B = _add(A, _vec((-2, 2)))
        else:
            v = _mul(random.choice((2, -1, -2, 3)), u)
            B = _add(A, _mul(random.choice((1, -1, 2)), u)) if rel == 'same' else _add(A, _vec((-3, 3)))
            if rel == 'parallel' and not any(_cross(_sub(B, A), u)):
                B = _add(B, [1, 0, 0] if u[1] or u[2] else [0, 1, 0])
        q = rf"What is the relative position of the lines \(\vec r = {_col(A)}+t{_col(u)}\) and \(\vec r = {_col(B)}+s{_col(v)}\)?"
        if any(_cross(u, v)):
            right = _TWO_LINES[2]
        else:
            right = _TWO_LINES[0] if not any(_cross(_sub(B, A), u)) else _TWO_LINES[1]
        notes = {_TWO_LINES[0]: 'k67.lines_same_or_parallel', _TWO_LINES[1]: 'k67.lines_same_or_parallel',
                 _TWO_LINES[2]: 'k67.collinear_check'}
        if right == _TWO_LINES[2]:
            notes = {_TWO_LINES[0]: 'k67.directions_not_multiples', _TWO_LINES[1]: 'k67.directions_not_multiples'}
        s = ("The directions are " + ("not multiples: the lines are neither parallel nor the same." if right == _TWO_LINES[2]
             else "multiples, and the point of the second line is " + ("on" if right == _TWO_LINES[0] else "not on")
             + " the first line."))
        record('m67_l3_collinear', form='lines', **_rec_vec('a', A), **_rec_vec('u', u), **_rec_vec('b', B),
               **_rec_vec('v', v))
        texts = list(_TWO_LINES)
    o, letter = _fixed(texts, right, notes)
    return q, s + f" Answer: <strong>{letter}</strong>", 'Compare the vectors: are they multiples?', 1, o, letter


_RIGHT_AT = ('The right angle is at A', 'The right angle is at B', 'The right angle is at C', 'There is no right angle')


@mcq_kind('K144')
def l3_right_angle(tier):
    while True:
        V = _vec((-3, 3), nonzero=False)
        p_ = _vec((-3, 3))
        q_ = _vec((-3, 3))
        if _dot(p_, q_) == 0 and any(_cross(p_, q_)):
            break
    at = random.randint(0, 2)
    others = [_add(V, p_), _add(V, q_)]
    pts = others[:]
    pts.insert(at, V)
    A, B, C = pts
    q = (rf"The triangle \(ABC\) has \({_pt('A', A)}\), \({_pt('B', B)}\) and \({_pt('C', C)}\). Where is its right angle?")
    name = 'ABC'[at]
    o1, o2 = [n for n in 'ABC' if n != name]
    s = (rf"At \({name}\), \(\overrightarrow{{{name}{o1}}}\cdot\overrightarrow{{{name}{o2}}} = 0\): the two sides meeting "
         rf"there are perpendicular.")
    right = _RIGHT_AT[at]
    o, letter = _fixed(list(_RIGHT_AT), right, {t: 'k67.right_angle_vertex' for t in _RIGHT_AT})
    record('m67_l3_right_angle', **_rec_vec('a', A), **_rec_vec('b', B), **_rec_vec('c', C))
    return q, s + f" Answer: <strong>{letter}</strong>", 'At each vertex, take the scalar product of the two sides.', 1, o, letter


_VP_WORDS = ('u and v are parallel (u × v = 0)', 'u and v are perpendicular (u · v = 0)',
             'u and v are neither parallel nor perpendicular')


@mcq_kind('K146')
def vp_meaning(tier):
    if tier == F_:
        rel = random.choice(('parallel', 'perp', 'neither'))
        while True:
            u = _vec((-4, 4))
            if rel == 'parallel':
                v = _mul(random.choice((2, -1, 3, -2)), u)
            else:
                v = _vec((-4, 4))
            if rel == 'perp' and _dot(u, v) != 0:
                continue
            if rel == 'neither' and (_dot(u, v) == 0 or not any(_cross(u, v))):
                continue
            if rel != 'parallel' and not any(_cross(u, v)):
                continue
            break
        right = {'parallel': _VP_WORDS[0], 'perp': _VP_WORDS[1], 'neither': _VP_WORDS[2]}[rel]
        q = rf"\(\vec u = {_col(u)}\) and \(\vec v = {_col(v)}\). Which statement is true?"
        s = (rf"\(\vec u\times\vec v = {_col(_cross(u, v))}\) and \(\vec u\cdot\vec v = {_dot(u, v)}\). "
             + {'parallel': "The vector product is zero: parallel.", 'perp': "The scalar product is zero: perpendicular.",
                'neither': "Neither product is zero."}[rel])
        o, letter = _fixed(list(_VP_WORDS), right, {t: 'k67.cross_vs_dot' for t in _VP_WORDS})
        record('m67_vp_meaning', form='which', **_rec_vec('u', u), **_rec_vec('v', v))
    else:
        while True:
            u, v = _vec((-3, 3)), _vec((-3, 3))
            w = _cross(u, v)
            plus, minus, slip = _add(u, v), _sub(u, v), _cross_slip(u, v)
            cands = [w, plus, minus, slip]
            if any(w) and len({tuple(c) for c in cands}) == 4 and _dot(plus, u) != 0 and _dot(minus, u) != 0 and \
                    any(slip[i] * w[j] != slip[j] * w[i] for i in range(3) for j in range(3)):
                break
        texts = [rf"\({_row(c)}\)" for c in cands]
        right = texts[0]
        notes = {texts[1]: 'k67.cross_perpendicular', texts[2]: 'k67.cross_perpendicular', texts[3]: 'k67.cross_middle_sign'}
        order = texts[:]
        random.shuffle(order)
        o, letter = _fixed(order, right, notes)
        q = rf"\(\vec u = {_col(u)}\) and \(\vec v = {_col(v)}\). Which vector is perpendicular to both \(\vec u\) and \(\vec v\)?"
        s = rf"\(\vec u\times\vec v = {_col(w)}\) is perpendicular to both (its scalar product with each is 0)."
        record('m67_vp_meaning', form='perp', **_rec_vec('u', u), **_rec_vec('v', v))
    return q, s + f" Answer: <strong>{letter}</strong>", 'u × v = 0: parallel. u · v = 0: perpendicular. u × v is ⊥ to both.', \
        1, o, letter


@practice_kind('K149')
def vp_height(tier):
    while True:
        A = _vec((-3, 3), nonzero=False)
        u, v = _vec((-3, 3)), _vec((-3, 3))
        w = _cross(u, v)
        if any(w) and math.isqrt(_norm2(u)) ** 2 == _norm2(u):
            break
    B, D = _add(A, u), _add(A, v)
    area = sp.sqrt(_norm2(w))
    base = math.isqrt(_norm2(u))
    h = sp.nsimplify(area / base)
    q = (rf"\(ABCD\) is a parallelogram with \({_pt('A', A)}\), \({_pt('B', B)}\) and \({_pt('D', D)}\). Find its height "
         rf"measured from the side \(AB\). Give the exact value.")
    s = (rf"The area is \(|\overrightarrow{{AB}}\times\overrightarrow{{AD}}| = \left|{_col(w)}\right| = {tex(area)}\) and the "
         rf"base is \(AB = {base}\), so the height is " + chain(rf"\dfrac{{{tex(area)}}}{{{base}}}",
                                                               *([tex(h)] if sp.simplify(area / base - h) != 0 or
                                                                 '/' not in key(h) else [])) + '.')
    record('m67_vp_height', **_rec_vec('a', A), **_rec_vec('b', B), **_rec_vec('d', D))
    return practice(q, s, "Height = area ÷ base, with the area |AB × AD|.", 1, key(h), atype='exact_value', fmt='e.g. 3√2/2',
                    answer_slips=_slips((key(area) if base != 1 else None, 'k67.height_area')))


@practice_kind('K151')
def vp_volume(tier):
    while True:
        A = _vec((-3, 3), nonzero=False)
        u, v, w = _vec((-3, 3)), _vec((-3, 3)), _vec((-3, 3))
        triple = _dot(_cross(u, v), w)
        shape = 'box' if tier == I_ else 'tetra'        # the tetrahedron is a sixth of the box: one more step
        if triple != 0:
            break
    B, C, D = _add(A, u), _add(A, v), _add(A, w)
    vol = F(abs(triple)) if shape == 'box' else F(abs(triple), 6)
    what = 'the parallelepiped built on \\(AB\\), \\(AC\\) and \\(AD\\)' if shape == 'box' else 'the tetrahedron \\(ABCD\\)'
    q = (rf"Find the volume of {what}, with \({_pt('A', A)}\), \({_pt('B', B)}\), \({_pt('C', C)}\) and \({_pt('D', D)}\).")
    s = (rf"\(\left(\overrightarrow{{AB}}\times\overrightarrow{{AC}}\right)\cdot\overrightarrow{{AD}} = {triple}\), so the "
         + ("volume is its size, " if shape == 'box' else "volume is a sixth of its size, ") + rf"\({frac_tex(vol)}\).")
    record('m67_vp_volume', shape=shape, **_rec_vec('a', A), **_rec_vec('b', B), **_rec_vec('c', C), **_rec_vec('d', D))
    slip = (frac_key(F(abs(triple))), 'k67.tetra_sixth') if shape == 'tetra' else (frac_key(F(triple)) if triple < 0 else None,
                                                                                    'k67.volume_negative')
    return practice(q, s, "Volume of the box: |(AB × AC) · AD|; of the tetrahedron: a sixth of it.", 1, frac_key(vol),
                    atype='fraction', answer_slips=_slips(slip))


@practice_kind('K155')
def pl_normal(tier):
    while True:
        n = _vec((-5, 5))
        zero = random.randint(0, 2)
        n[zero] = 0
        d = random.choice([v for v in range(-9, 10) if v])
        if sum(1 for x in n if x) == 2:
            break
    q = rf"Give a normal vector of the plane \({_plane_tex(n, d)}\)."
    s = rf"The normal vector is made of the coefficients of \(x\), \(y\) and \(z\): \({_col(n)}\) (a missing letter gives 0)."
    record('m67_pl_normal', d=d, **_rec_vec('n', n), derived=('n1', 'n2', 'n3'))
    slip = [x for x in n if x] + [d]
    return practice(q, s, "The normal is (a, b, c) from ax + by + cz = d.", 1, _tkey(n), atype='direction',
                    fmt='e.g. (2, 0, −1)', answer_slips=_slips((_tkey(slip), 'k67.normal_missing_term')))


@practice_kind('K156')
def pl_three_points(tier):
    while True:
        A = _vec((-3, 3), nonzero=False)
        u, v = _vec((-3, 3)), _vec((-3, 3))
        n = _cross(u, v)
        if any(n) and n[1] != 0 and math.gcd(*[abs(x) for x in n]) == 1:
            break
    B, C = _add(A, u), _add(A, v)
    d = _dot(n, A)
    if tier == D_:
        # through a point and a line: the second direction is AP
        P = C
        q = (rf"Find a Cartesian equation of the plane through \({_pt('P', P)}\) that contains the line "
             rf"\(\vec r = {_col(A)}+t{_col(u)}\).")
        s = (rf"The plane contains the point \({_pt('A', A)}\) of the line, so \(\overrightarrow{{AP}} = {_col(v)}\) and the "
             rf"direction \({_col(u)}\) lie in it. \(\vec n = {_col(u)}\times{_col(v)} = {_col(n)}\), and \(A\) in the plane "
             rf"gives \(d = {d}\): \({_plane_tex(n, d)}\).")
        record('m67_pl_three_points', form='line', **_rec_vec('p', P), **_rec_vec('a', A), **_rec_vec('u', u))
        ns = _cross_slip(u, v)
        return practice(q, s, "Use the line's point A: n = u × AP, then d from A.", 1, _plane_tex(n, d), atype='plane',
                        fmt='e.g. 2x − y + 3z = 7',
                        answer_slips=_slips((_plane_tex(ns, _dot(ns, A)) if any(ns) else None, 'k67.cross_middle_sign')))
    q = (rf"Find a Cartesian equation of the plane through \({_pt('A', A)}\), \({_pt('B', B)}\) and \({_pt('C', C)}\).")
    s = (rf"\(\vec n = \overrightarrow{{AB}}\times\overrightarrow{{AC}}\) \(= {_col(u)}\times{_col(v)}\) \(= {_col(n)}\), and \(A\) "
         rf"in the plane gives \(d = {d}\): \({_plane_tex(n, d)}\).")
    record('m67_pl_three_points', **_rec_vec('a', A), **_rec_vec('b', B), **_rec_vec('c', C))
    ns = _cross_slip(u, v)
    return practice(q, s, "n = AB × AC, then d from the point A.", 1, _plane_tex(n, d), atype='plane',
                    fmt='e.g. 2x − y + 3z = 7',
                    answer_slips=_slips((_plane_tex(ns, _dot(ns, A)) if any(ns) else None, 'k67.cross_middle_sign')))


@practice_kind('K159')
def pl_lines_meet(tier):
    while True:
        M = _vec((-4, 4), nonzero=False)
        u, v = _vec((-3, 3)), _vec((-3, 3))
        t0, s0 = random.choice((1, 2, -1, 3)), random.choice((-2, 1, 2, -1))
        if any(_cross(u, v)) and t0 != s0:
            break
    A, B = _sub(M, _mul(t0, u)), _sub(M, _mul(s0, v))
    q = (rf"The lines \(\vec r = {_col(A)}+t{_col(u)}\) and \(\vec r = {_col(B)}+s{_col(v)}\) meet. Find their meeting point.")
    s = (rf"Solve \({_col(A)}+t{_col(u)} = {_col(B)}+s{_col(v)}\) with two of the coordinates: \(t = {t0}\) and \(s = {s0}\) "
         rf"(the third coordinate checks). The point is \({_col(M)}\).")
    record('m67_pl_lines_meet', **_rec_vec('a', A), **_rec_vec('u', u), **_rec_vec('b', B), **_rec_vec('v', v))
    slip = _add(A, _mul(s0, u))
    return practice(q, s, "Use two parameters, t and s: solve two coordinates, check the third.", 1, _tkey(M), atype='point',
                    fmt='e.g. (1, 2, −3)', answer_slips=_slips((_tkey(slip), 'k67.meet_wrong_parameter')))


_LP_WORDS = ('The line meets the plane at one point', 'The line is parallel to the plane', 'The line lies in the plane')
_PP_WORDS = ('The planes meet in a line', 'The planes are parallel (and different)', 'The planes are the same plane')


@mcq_kind('K161')
def pl_line_plane_relation(tier):
    n = _vec((-3, 3))
    form = 'planes' if tier == F_ else 'line'        # two normals to compare, then a normal against a direction and a point
    rel = random.choice((0, 1, 2))
    if form == 'line':
        A = _vec((-3, 3), nonzero=False)
        while True:
            u = _vec((-3, 3))
            if (rel == 0) == (_dot(n, u) != 0):
                break
        d = _dot(n, A) + (0 if rel == 2 else (random.choice((1, -2, 3)) if rel == 1 else random.randint(-3, 3)))
        q = rf"What is the relative position of the line \(\vec r = {_col(A)}+t{_col(u)}\) and the plane \({_plane_tex(n, d)}\)?"
        texts = list(_LP_WORDS)
        right = texts[rel]
        s = (rf"\(\vec n\cdot\vec u = {_dot(n, u)}\)" + (", not 0, so the line meets the plane." if rel == 0 else
             rf", so the line is parallel to the plane or in it. Putting the point \(A\) of the line into "
             rf"\({_plane_tex(n, d).split(' = ')[0]}\) gives \({_dot(n, A)}\)"
             + (", which is d: the line is in the plane." if rel == 2 else rf", not \({d}\): the line is parallel to the plane.")))
        record('m67_pl_relation', form='line', d=d, **_rec_vec('n', n), **_rec_vec('a', A), **_rec_vec('u', u))
        notes = {t: 'k67.line_plane_dot' for t in texts}
    else:
        d = random.randint(-6, 6)
        if rel == 0:
            while True:
                m = _vec((-3, 3))
                if any(_cross(n, m)):
                    break
            e = random.randint(-6, 6)
        else:
            k = random.choice((2, -1, 3, -2))
            m = _mul(k, n)
            e = k * d if rel == 2 else k * d + random.choice((1, -2, 3))
        q = rf"What is the relative position of the planes \({_plane_tex(n, d)}\) and \({_plane_tex(m, e)}\)?"
        texts = list(_PP_WORDS)
        right = texts[rel]
        s = ("The normals are " + ("not multiples: the planes meet in a line." if rel == 0 else
             "multiples, so the planes are parallel; " + ("the equations are multiples too: the same plane." if rel == 2
                                                          else "the equations are not: different planes.")))
        record('m67_pl_relation', form='planes', d=d, e=e, **_rec_vec('n', n), **_rec_vec('m', m))
        notes = ({t: 'k67.normals_not_multiples' for t in texts} if rel == 0 else
                 {t: 'k67.planes_not_rescaled' for t in texts})
    o, letter = _fixed(texts, right, notes)
    return q, s + f" Answer: <strong>{letter}</strong>", 'Compare the normal with the direction (or the two normals).', 1, o, letter


@practice_kind('K163')
def pl_reflection(tier):
    n = _sq(random.choice(QUADS)) if random.random() < 0.5 else _vec((-2, 2))
    H = _vec((-4, 4), nonzero=False)
    k = random.choice((1, -1, 2, -2))
    P = _add(H, _mul(k, n))
    R = _sub(H, _mul(k, n))
    d = _dot(n, H)
    q = rf"Find the reflection \(P^{{\prime}}\) of \({_pt('P', P)}\) in the plane \({_plane_tex(n, d)}\)."
    s = (rf"The line through \(P\) along the normal meets the plane at \(H{_row(H)}\) (with \(t = {-k}\)). \(P^{{\prime}}\) is "
         rf"as far beyond \(H\): \(\overrightarrow{{OP^{{\prime}}}} = \overrightarrow{{OP}}+2\overrightarrow{{PH}} = {_col(R)}\).")
    record('m67_pl_reflection', d=d, **_rec_vec('n', n), **_rec_vec('p', P))
    return practice(q, s, "Find the projection H of P on the plane, then go as far again beyond it.", 1, _tkey(R),
                    atype='point', fmt='e.g. (1, 0, 2)', answer_slips=_slips((_tkey(H), 'k67.reflection_half')))


@practice_kind('K167')
def da_parallel_lines(tier):
    while True:
        A, u = _vec((-3, 3), nonzero=False), _vec((-3, 3))
        B = _add(A, _vec((-3, 3)))
        w = _cross(_sub(B, A), u)
        if any(w) and math.isqrt(_norm2(u)) ** 2 == _norm2(u):
            break
    v = _mul(random.choice((2, -1, 3)), u)
    dist = sp.nsimplify(sp.sqrt(_norm2(w)) / math.isqrt(_norm2(u)))
    q = (rf"Find the distance between the parallel lines \(\vec r = {_col(A)}+t{_col(u)}\) and \(\vec r = {_col(B)}+s{_col(v)}\). "
         rf"Give the exact value.")
    s = (rf"Take \(A\) and \(B\) on the two lines: the distance is \(\dfrac{{|\overrightarrow{{AB}}\times\vec u|}}{{|\vec u|}} = "
         rf"\dfrac{{\left|{_col(w)}\right|}}{{{math.isqrt(_norm2(u))}}} = {tex(dist)}\).")
    record('m67_da_parallel_lines', **_rec_vec('a', A), **_rec_vec('u', u), **_rec_vec('b', B), **_rec_vec('v', v))
    AB = sp.sqrt(_norm2(_sub(B, A)))
    return practice(q, s, "Distance = |AB × u| / |u|, with A and B on the two lines.", 1, key(dist), atype='exact_value',
                    fmt='e.g. √5', answer_slips=_slips((key(AB) if sp.simplify(AB - dist) != 0 else None,
                                                        'k67.parallel_lines_points')))


_PP3 = ('Parallel', 'Perpendicular', 'Neither')


@mcq_kind('K171')
def da_parallel_perp(tier):
    # foundational: two directions or two normals; intermediate: a direction against a normal, where the words swap
    form = random.choice(('lines', 'planes')) if tier == F_ else 'line_plane'
    rel = random.choice(_PP3)
    while True:
        a = _vec((-3, 3))
        if rel == 'Parallel':
            b = _mul(random.choice((2, -1, 3)), a) if form != 'line_plane' else None
            if form == 'line_plane':
                b = _vec((-3, 3))
                if _dot(a, b) != 0:
                    continue
        elif rel == 'Perpendicular':
            if form == 'line_plane':
                b = _mul(random.choice((2, -1, 3)), a)
            else:
                b = _vec((-3, 3))
                if _dot(a, b) != 0:
                    continue
        else:
            b = _vec((-3, 3))
            if _dot(a, b) == 0 or not any(_cross(a, b)):
                continue
        if any(b):
            break
    if form == 'lines':
        q = rf"Two lines have the direction vectors \({_col(a)}\) and \({_col(b)}\). Are they parallel, perpendicular or neither?"
        why = "Multiples: parallel. Scalar product 0: perpendicular."
    elif form == 'planes':
        q = rf"Two planes have the equations \({_plane_tex(a, 1)}\) and \({_plane_tex(b, -2)}\). Are they parallel, perpendicular or neither?"
        why = "Compare the normals: multiples give parallel planes, a scalar product of 0 gives perpendicular planes."
    else:
        q = (rf"A line has the direction vector \(\vec u = {_col(a)}\) and a plane has the equation \({_plane_tex(b, 3)}\). Is "
             rf"the line parallel to the plane, perpendicular to it, or neither?")
        why = ("Compare \\(\\vec u\\) with the normal \\(\\vec n\\): \\(\\vec u\\cdot\\vec n = 0\\) means the line is parallel "
               "to the plane; \\(\\vec u\\) a multiple of \\(\\vec n\\) means it is perpendicular.")
    o, letter = _fixed(list(_PP3), rel, {t: ('k67.line_plane_swap' if form == 'line_plane' else 'k67.cross_vs_dot') for t in _PP3})
    record('m67_da_parallel_perp', form=form, **_rec_vec('a', a), **_rec_vec('b', b))
    hint = ('A line and a plane: compare u with the normal n. u · n = 0: the line is parallel to the plane; u a multiple '
            'of n: the line is perpendicular to it.' if form == 'line_plane' else
            'Multiples: parallel. Scalar product 0: perpendicular.')
    return q, f"{why} Here: {rel.lower()}. Answer: <strong>{letter}</strong>", hint, 1, o, letter


@practice_kind('K172')
def da_points_at_distance(tier):
    while True:
        n = _sq(random.choice(QUADS))
        A, u = _vec((-3, 3), nonzero=False), _vec((-2, 2))
        nu = _dot(n, u)
        if nu != 0:
            break
    ln = math.isqrt(_norm2(n))
    k = random.choice((1, 2, 3))
    d = _dot(n, A) + random.randint(-3, 3) * ln
    ts = sorted({F(sgn * k * ln - (_dot(n, A) - d), nu) for sgn in (1, -1)})
    q = (rf"Find the values of \(t\) for which the point of the line \(\vec r = {_col(A)}+t{_col(u)}\) is at a distance "
         rf"\({k}\) from the plane \({_plane_tex(n, d)}\). Separate them with commas.")
    s = (rf"The distance of the point is \(\dfrac{{|{_dot(n, A) - d}{nu:+d}t|}}{{{ln}}}\). Setting it equal to \({k}\) gives "
         rf"\({_dot(n, A) - d}{nu:+d}t = \pm {k * ln}\), so \(t = " + r"\) or \(t = ".join(frac_tex(t) for t in ts) + r"\).")
    s = s.replace('{0+', '{').replace('|0+', '|').replace('|0-', '|-')
    record('m67_da_points_dist', k=k, d=d, **_rec_vec('n', n), **_rec_vec('a', A), **_rec_vec('u', u))
    return practice(q, s, "Write the distance as a function of t and set it equal to k: two signs give two values.", 1,
                    ', '.join(frac_key(t) for t in ts), atype='exact_list', fmt='e.g. −1, 2',
                    answer_slips=_slips((frac_key(ts[-1]), 'k67.distance_two_sides')))
