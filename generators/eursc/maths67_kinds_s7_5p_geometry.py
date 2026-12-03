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
    return practice(q, s, "Put the value of t into the vector equation.", 1, _tkey(P), atype='point',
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
    m = random.choice((2, 3, -1, -2)) if tier != D_ else random.choice((F(3, 2), F(1, 2), F(-3, 2), F(5, 2)))
    if tier == D_:
        u = [2 * x for x in u]
    slot = random.randint(0, 2)
    v = [m * x for x in u]
    k = v[slot]
    shown = [frac_tex(F(x)) if i != slot else 'k' for i, x in enumerate(v)]
    q = (rf"\(\vec u = {_col(u)}\) and \(\vec v = {_col(shown)}\). Find the value of \(k\) that makes \(\vec u\) and "
         rf"\(\vec v\) parallel.")
    other = (slot + 1) % 3
    s = (rf"\(\vec v = m\vec u\) for one number \(m\): the {'first second third'.split()[other]} components give "
         rf"\(m = \dfrac{{{frac_tex(F(v[other]))}}}{{{u[other]}}} = {frac_tex(F(m))}\). So \(k = {frac_tex(F(m))}\times"
         rf"{par(u[slot])} = {frac_tex(F(k))}\).")
    record('m67_l3_parallel_k', slot=slot, **_rec_vec('u', u), **{f'v{i + 1}': frac_key(F(x)) for i, x in enumerate(v) if i != slot},
           derived=('slot',))
    slip = u[slot] + (v[other] - u[other])
    return practice(q, s, "Parallel means v = m u: find m from a known pair of components.", 1, frac_key(F(k)),
                    atype='fraction', answer_slips=_slips((frac_key(F(slip)), 'k67.parallel_not_multiple')))


@practice_kind('K143')
def l3_perpendicular(tier):
    while True:
        u = _vec((-5, 5))
        v2 = _vec((-5, 5))
        if u[2] != 0 and (tier != F_ or (u[0] * v2[0] + u[1] * v2[1]) % u[2] == 0):
            break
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
    rng = (-3, 4) if tier == F_ else (-6, 6)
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
    k = random.choice((1, -1, 2))
    u = [n[1], -n[0], 0]
    v = [n[2], 0, -n[0]]
    if tier == D_:
        u = _add(u, v)
    w = _cross(u, v)
    length = math.isqrt(_norm2(w))
    unit = [F(x, length) for x in w]
    if unit[0] < 0:
        unit = [-x for x in unit]
    q = (rf"Find the unit vector perpendicular to \(\vec u = {_col(u)}\) and \(\vec v = {_col(v)}\) whose first component is "
         rf"positive.")
    s = (rf"\(\vec u\times\vec v = {_col(w)}\) is perpendicular to both, with length \({length}\). Divide by it (and change "
         rf"the sign if needed): \({_col(unit)}\).")
    record('m67_vp_perp_unit', **_rec_vec('u', u), **_rec_vec('v', v))
    return practice(q, s, "Find u × v, then divide it by its length.", 1, _tkey(unit), atype='vector3',
                    fmt='e.g. (1/3, 2/3, 2/3)', answer_slips=_slips((_tkey(w if w[0] > 0 else [-x for x in w]),
                                                                       'k67.unit_not_divided')))


@practice_kind('K148')
def vp_area(tier):
    A = _vec((-3, 4), nonzero=False)
    while True:
        ab, ac = _vec((-4, 4)), _vec((-4, 4))
        w = _cross(ab, ac)
        if any(w):
            break
    B, C = _add(A, ab), _add(A, ac)
    shape = 'triangle' if tier != F_ else random.choice(('triangle', 'parallelogram'))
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
    q = (rf"Find the value of \(d\) that puts the points \({_pt('A', A)}\), \({_pt('B', B)}\), \({_pt('C', C)}\) and "
         rf"\(D\left({xD},\,{yD},\,d\right)\) in one plane.")
    s = (rf"The points are coplanar when \((\overrightarrow{{AB}}\times\overrightarrow{{AC}})\cdot\overrightarrow{{AD}} = 0\). "
         rf"\(\overrightarrow{{AB}}\times\overrightarrow{{AC}} = {_col(n)}\), and the scalar product with "
         rf"\(\overrightarrow{{AD}}\) is linear in \(d\): it is 0 for \(d = {frac_tex(d)}\).")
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


@practice_kind('K153')
def pl_param_point(tier):
    A, u, v = _vec((-4, 4), nonzero=False), _vec((-3, 3)), _vec((-3, 3))
    s_, t_ = random.choice((1, 2, -1, 3)), random.choice((1, -1, 2, -2))
    if tier == I_:
        s_, t_ = random.choice((2, -2, 3, F(1, 2))), random.choice((-1, 3, F(-1, 2), 2))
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
    if tier == D_:
        d0 = d + random.choice((3, -4, 7, 10))
        q = (rf"Find \(d\) for the plane \({_plane_tex(n, 'd')}\) through \({_pt('P', P)}\), parallel to the plane "
             rf"\({_plane_tex(n, d0)}\).")
        record('m67_pl_cartesian_d', form='parallel', d0=d0, **_rec_vec('n', n), **_rec_vec('p', P))
    else:
        q = (rf"The plane through \({_pt('P', P)}\) with normal vector \(\vec n = {_col(n)}\) has the equation "
             rf"\({_plane_tex(n, 'd')}\). Find \(d\).")
        record('m67_pl_cartesian_d', form='normal', **_rec_vec('n', n), **_rec_vec('p', P))
    times = r'\times '
    terms = '+'.join(f'{par(a)}{times}{par(b)}' for a, b in zip(n, P) if a)
    s = r"\(P\) is in the plane: " + chain('d', terms, str(d)) + '.'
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
    kinds = ('meet', 'parallel', 'skew') if tier == F_ else ('meet', 'parallel', 'same', 'skew')
    rel = random.choice(kinds)
    A, u = _vec((-3, 4), nonzero=False), _vec((-3, 3))
    if rel in ('parallel', 'same'):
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
    q = (rf"How are the lines \(\vec r = {_col(A)}+t{_col(u)}\) and \(\vec r = {_col(B)}+s{_col(v)}\) placed?")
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
        'meet': 'The directions are not parallel, and solving the equations coordinate by coordinate gives one value of t '
                'and s that works in all three: they meet.',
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
        if _dot(n, u) != 0:
            break
    t = random.choice((1, 2, -1, -2, 3)) if tier != D_ else random.choice((F(1, 2), F(-3, 2), 2, -1))
    P = [F(x) for x in _add(A, _mul(t, u))]
    d = _dot(n, P)
    if F(d).denominator != 1:
        return pl_line_plane_point(tier)
    d = int(d)
    q = rf"Find the point where the line \(\vec r = {_col(A)}+t{_col(u)}\) meets the plane \({_plane_tex(n, d)}\)."
    nu = _dot(n, u)
    t_term = ('+' if nu > 0 else '-') + ('' if abs(nu) == 1 else str(abs(nu))) + 't'
    s = (rf"Put the coordinates of the line into the plane's equation: \({_dot(n, A)}{t_term} = {d}\), so "
         rf"\(t = {frac_tex(F(t))}\). The point is \({_col(P)}\).")
    record('m67_pl_line_plane_point', d=d, **_rec_vec('n', n), **_rec_vec('a', A), **_rec_vec('u', u))
    slip = [F(x) for x in _add(A, _mul(-t, u))]
    return practice(q, s, "Put x, y and z of the line into the plane's equation and solve for t.", 1, _tkey(P),
                    atype='point', fmt='e.g. (1, 2, −3)', answer_slips=_slips((_tkey(slip), 'k67.line_plane_t_sign')))


@practice_kind('K162')
def pl_projection(tier):
    n = _sq(random.choice(QUADS)) if tier == D_ else _vec((-2, 2))
    H = _vec((-4, 4), nonzero=False)
    k = random.choice((1, -1, 2, -2))
    P = _add(H, _mul(k, n))
    d = _dot(n, H)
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
    n = _sq(random.choice(QUADS)) if tier != F_ else random.choice(([1, 2, 2], [2, 1, 2], [2, 2, 1], [0, 3, 4], [3, 0, 4]))
    P = _vec((-4, 5), nonzero=False)
    d = random.randint(-9, 9)
    ln = math.isqrt(_norm2(n))
    val = _dot(n, P) - d
    if val == 0:
        return da_point_plane(tier)
    dist = F(abs(val), ln)
    q = rf"Find the distance from \({_pt('P', P)}\) to the plane \({_plane_tex(n, d)}\)."
    s = (rf"\(\dfrac{{|{_dot(n, P)}-{par(d)}|}}{{\sqrt{{{_norm2(n)}}}}} = \dfrac{{{abs(val)}}}{{{ln}}}\)"
         + (rf" \(= {frac_tex(dist)}\)." if dist.denominator != ln else '.'))
    record('m67_da_point_plane', d=d, **_rec_vec('n', n), **_rec_vec('p', P))
    return practice(q, s, "Distance = |ax₀ + by₀ + cz₀ − d| / √(a² + b² + c²).", 1, frac_key(dist), atype='fraction',
                    answer_slips=_slips((str(abs(val)), 'k67.distance_no_norm')))


@practice_kind('K165')
def da_parallel_planes(tier):
    n = _sq(random.choice(QUADS))
    ln = math.isqrt(_norm2(n))
    d1 = random.randint(-9, 9)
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
        A, u, P = _vec((-3, 3), nonzero=False), _vec((-3, 3)), _vec((-4, 4), nonzero=False)
        w = _cross(_sub(P, A), u)
        if any(w):
            break
    dist = sp.sqrt(sp.Rational(_norm2(w), _norm2(u)))
    q = rf"Find the distance from \({_pt('P', P)}\) to the line \(\vec r = {_col(A)}+t{_col(u)}\). Give the exact value."
    s = (rf"\(\overrightarrow{{AP}}\times\vec u = {_col(w)}\), so the distance is "
         rf"\(\dfrac{{|\overrightarrow{{AP}}\times\vec u|}}{{|\vec u|}} = \dfrac{{\sqrt{{{_norm2(w)}}}}}{{\sqrt{{{_norm2(u)}}}}} = {tex(dist)}\).")
    record('m67_da_point_line', **_rec_vec('a', A), **_rec_vec('u', u), **_rec_vec('p', P))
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
    phi = _angle(n, u)
    acute = phi if phi < 90 else 180 - phi
    want = 90 - acute
    q = (rf"Find the angle between the line \(\vec r = {_col(A)}+t{_col(u)}\) and the plane \({_plane_tex(n, d)}\), in degrees "
         rf"to 1 decimal place.")
    s = (rf"The acute angle between the direction and the normal is \(\approx {rounded(acute, 1)}^\circ\) "
         rf"(from \(\cos = \dfrac{{|{_dot(n, u)}|}}{{\sqrt{{{_norm2(n)}}}\sqrt{{{_norm2(u)}}}}}\)). The angle with the plane is "
         rf"\(90^\circ\) minus it: \(\approx {rounded(want, 1)}^\circ\).")
    record('m67_da_angle_line_plane', d=d, **_rec_vec('n', n), **_rec_vec('a', A), **_rec_vec('u', u))
    return practice(q, s, "Find the angle with the normal, then take 90° minus it.", 1, rounded_key(rounded(want, 1)),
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
    if tier == I_:
        v = _mul(random.choice((2, 3)), v)
    length = math.isqrt(_norm2(v))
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
        C = _add(A, _mul(random.choice((2, -1, 3)), u))
        if not on:
            C = list(C)
            C[random.randint(0, 2)] += random.choice((1, -1, 2))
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
        q = rf"How are the lines \(\vec r = {_col(A)}+t{_col(u)}\) and \(\vec r = {_col(B)}+s{_col(v)}\) placed?"
        if any(_cross(u, v)):
            right = _TWO_LINES[2]
        else:
            right = _TWO_LINES[0] if not any(_cross(_sub(B, A), u)) else _TWO_LINES[1]
        notes = {_TWO_LINES[0]: 'k67.lines_same_or_parallel', _TWO_LINES[1]: 'k67.lines_same_or_parallel',
                 _TWO_LINES[2]: 'k67.collinear_check'}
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
        shape = 'box' if tier == I_ else random.choice(('box', 'tetra'))
        if triple != 0 and (shape == 'box' or triple % 6 == 0 or tier == D_):
            break
    B, C, D = _add(A, u), _add(A, v), _add(A, w)
    vol = F(abs(triple)) if shape == 'box' else F(abs(triple), 6)
    what = 'the parallelepiped built on \\(AB\\), \\(AC\\) and \\(AD\\)' if shape == 'box' else 'the tetrahedron \\(ABCD\\)'
    q = (rf"Find the volume of {what}, with \({_pt('A', A)}\), \({_pt('B', B)}\), \({_pt('C', C)}\) and \({_pt('D', D)}\).")
    s = (rf"\(\left(\overrightarrow{{AB}}\times\overrightarrow{{AC}}\right)\cdot\overrightarrow{{AD}} = {triple}\), so the "
         + ("volume is its size, " if shape == 'box' else "volume is a sixth of its size, ") + rf"\({frac_tex(vol)}\).")
    record('m67_vp_volume', shape=shape, **_rec_vec('a', A), **_rec_vec('b', B), **_rec_vec('c', C), **_rec_vec('d', D))
    slip = (frac_key(F(abs(triple))), 'k67.tetra_sixth') if shape == 'tetra' else (frac_key(-F(triple)) if triple < 0 else None,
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
    form = 'line' if tier == F_ or random.random() < 0.6 else 'planes'
    rel = random.choice((0, 1, 2))
    if form == 'line':
        A = _vec((-3, 3), nonzero=False)
        while True:
            u = _vec((-3, 3))
            if (rel == 0) == (_dot(n, u) != 0):
                break
        d = _dot(n, A) + (0 if rel == 2 else (random.choice((1, -2, 3)) if rel == 1 else random.randint(-3, 3)))
        q = rf"How are the line \(\vec r = {_col(A)}+t{_col(u)}\) and the plane \({_plane_tex(n, d)}\) placed?"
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
        q = rf"How are the planes \({_plane_tex(n, d)}\) and \({_plane_tex(m, e)}\) placed?"
        texts = list(_PP_WORDS)
        right = texts[rel]
        s = ("The normals are " + ("not multiples: the planes meet in a line." if rel == 0 else
             "multiples, so the planes are parallel; " + ("the equations are multiples too: the same plane." if rel == 2
                                                          else "the equations are not: different planes.")))
        record('m67_pl_relation', form='planes', d=d, e=e, **_rec_vec('n', n), **_rec_vec('m', m))
        notes = {t: 'k67.planes_not_rescaled' for t in texts}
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
    form = random.choice(('lines', 'planes', 'line_plane'))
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
    return q, f"{why} Here: {rel.lower()}. Answer: <strong>{letter}</strong>", \
        'Multiples: parallel. Scalar product 0: perpendicular. A line and a plane: compare u with the normal n.', 1, o, letter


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
