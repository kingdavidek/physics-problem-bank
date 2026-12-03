"""Solvers for the S7 5P geometry-in-space kinds (lines, vector product, planes, distances, angles), from the inputs.

See ``solvers_eursc_maths67`` for the rules and the atoms. Every function here is written from the maths with SymPy
matrices and imports nothing from the generators.
"""
from __future__ import annotations

import math
from fractions import Fraction

import sympy

from . import core
from .registry import fr, solver
from .solvers_eursc_maths67 import approx, exact, q_frac, tuple_pick, typed_slip

F = Fraction
M = sympy.Matrix


def _r(v):
    v = fr(v) if not isinstance(v, (int, F)) else F(v)
    return sympy.Rational(v.numerator, v.denominator)


def vec(i, prefix):
    return M([_r(i[f'{prefix}{k}']) for k in (1, 2, 3)])


def _pick(v, what, direction=False):
    return tuple_pick([x for x in v], what, direction=direction)


# ---------------------------------------------------------------------------------------------------------------------
# 5p_lines_3d
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_l3_distance')
def _l3_distance(**i):
    return [exact((vec(i, 'b') - vec(i, 'a')).norm(), 'AB')]


@typed_slip('k67.distance_no_root', 'm67_l3_distance')
def _slip_l3_distance(i):
    d = vec(i, 'b') - vec(i, 'a')
    return [d.dot(d)]


def _param_point(i):
    A, u = vec(i, 'a'), vec(i, 'u')
    if i['form'] == 't':
        t = _r(i['t'])
    else:
        k = 'xyz'.index(i['axis'])
        t = sympy.solve(sympy.Eq(A[k] + sympy.Symbol('t') * u[k], 0))[0]
    return A, u, t


@solver('m67_l3_param_point')
def _l3_param_point(form, axis=None, t=None, **i):
    A, u, t_ = _param_point(dict(i, form=form, axis=axis, t=t))
    return [_pick(A + t_ * u, 'the point')]


@typed_slip('k67.param_forgot_point', 'm67_l3_param_point')
def _slip_param_point(i):
    _, u, t_ = _param_point(i)
    return [_pick(t_ * u, 't u without A')]


def _cartesian_dir(i):
    p = vec(i, 'p')
    if i['form'] == 'scaled':                    # (kx - ka)/p: x - a over p/k
        p = M([p[0] / _r(i['k']), p[1], p[2]])
    return p


@solver('m67_l3_cartesian')
def _l3_cartesian(form, k=None, **i):
    return [_pick(_cartesian_dir(dict(i, form=form, k=k)), 'a direction', direction=True)]


@typed_slip('k67.cartesian_point_not_direction', 'm67_l3_cartesian')
def _slip_cartesian(i):
    return [_pick(vec(i, 'a'), 'the point (a, b, c)', direction=True)]


def _parallel_k(i):
    slot = int(i['slot'])
    u = vec(i, 'u')
    known = [j for j in range(3) if j != slot]
    m = _r(i[f'v{known[0] + 1}']) / u[known[0]]
    if _r(i[f'v{known[1] + 1}']) != m * u[known[1]]:
        raise core.Cannot('the given components are not in one ratio')
    return m * u[slot], u, known


@solver('m67_l3_parallel_k')
def _l3_parallel_k(slot, **i):
    return [exact(_parallel_k(dict(i, slot=slot))[0], 'k')]


@typed_slip('k67.parallel_not_multiple', 'm67_l3_parallel_k')
def _slip_parallel(i):
    _, u, known = _parallel_k(i)
    slot, other = int(i['slot']), (int(i['slot']) + 1) % 3
    return [u[slot] + (_r(i[f'v{other + 1}']) - u[other])]


def _perp_c(i):
    u = vec(i, 'u')
    c = sympy.Symbol('c')
    v = M([_r(i['v1']), _r(i['v2']), c])
    return sympy.solve(sympy.Eq(u.dot(v), 0), c)[0]


@solver('m67_l3_perpendicular')
def _l3_perpendicular(**i):
    return [exact(_perp_c(i), 'c')]


@typed_slip('k67.perp_sign', 'm67_l3_perpendicular')
def _slip_perp(i):
    return [-_perp_c(i)]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_vector_product
# ---------------------------------------------------------------------------------------------------------------------

def _middle_sign(w):
    return M([w[0], -w[1], w[2]])


@solver('m67_vp_compute')
def _vp_compute(**i):
    return [_pick(vec(i, 'u').cross(vec(i, 'v')), 'u x v')]


@typed_slip('k67.cross_middle_sign', 'm67_vp_compute')
def _slip_vp_compute(i):
    return [_pick(_middle_sign(vec(i, 'u').cross(vec(i, 'v'))), 'the middle sign changed')]


@solver('m67_vp_perp_unit')
def _vp_perp_unit(**i):
    w = vec(i, 'u').cross(vec(i, 'v'))
    unit = w / w.norm()
    if unit[0] < 0:
        unit = -unit
    return [_pick(unit, 'the unit normal')]


@typed_slip('k67.unit_not_divided', 'm67_vp_perp_unit')
def _slip_vp_unit(i):
    w = vec(i, 'u').cross(vec(i, 'v'))
    return [_pick(w if w[0] > 0 else -w, 'u x v not divided')]


def _area(i, half=None):
    A, B, C = vec(i, 'a'), vec(i, 'b'), vec(i, 'c')
    full = (B - A).cross(C - A).norm()
    tri = i['shape'] == 'triangle' if half is None else half
    return full / 2 if tri else full


@solver('m67_vp_area')
def _vp_area(shape, **i):
    return [exact(_area(dict(i, shape=shape)), 'area')]


@typed_slip('k67.triangle_half', 'm67_vp_area')
def _slip_vp_area(i):
    return [_area(i, half=i['shape'] != 'triangle')]


@solver('m67_vp_triple')
def _vp_triple(**i):
    return [exact(vec(i, 'u').cross(vec(i, 'v')).dot(vec(i, 'w')), 'triple product')]


@typed_slip('k67.cross_middle_sign', 'm67_vp_triple')
def _slip_vp_triple(i):
    return [_middle_sign(vec(i, 'u').cross(vec(i, 'v'))).dot(vec(i, 'w'))]


@solver('m67_vp_coplanar')
def _vp_coplanar(dx, dy, **i):
    A, B, C = vec(i, 'a'), vec(i, 'b'), vec(i, 'c')
    d = sympy.Symbol('d')
    D = M([_r(dx), _r(dy), d])
    sol = sympy.solve(sympy.Eq((B - A).cross(C - A).dot(D - A), 0), d)
    if len(sol) != 1:
        raise core.Cannot('no single d')
    return [exact(sol[0], 'd')]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_planes_intersections
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_pl_param_point')
def _pl_param_point(s, t, **i):
    return [_pick(vec(i, 'a') + _r(q_frac(s)) * vec(i, 'u') + _r(q_frac(t)) * vec(i, 'v'), 'the point')]


@typed_slip('k67.param_forgot_point', 'm67_pl_param_point')
def _slip_pl_param(i):
    return [_pick(_r(q_frac(i['s'])) * vec(i, 'u') + _r(q_frac(i['t'])) * vec(i, 'v'), 'without OA')]


@solver('m67_pl_cartesian_d')
def _pl_cartesian_d(form, d0=None, **i):
    n, P = vec(i, 'n'), vec(i, 'p')
    return [exact(n.dot(P), 'd')]


@typed_slip('k67.plane_d_sign', 'm67_pl_cartesian_d')
def _slip_pl_d(i):
    return [-vec(i, 'n').dot(vec(i, 'p'))]


@solver('m67_pl_two_planes_line')
def _pl_two_planes(d1, d2, **i):
    m, n = vec(i, 'm'), vec(i, 'n')
    # a direction: the difference of two points of the line, found by fixing one coordinate at 0 and then at 1
    xyz = sympy.symbols('x y z')
    for fixed in (2, 1, 0):
        free = [xyz[k] for k in range(3) if k != fixed]
        pts = []
        for value in (0, 1):
            point = [xyz[k] if k != fixed else value for k in range(3)]
            eqs = [sum(c * p for c, p in zip(m, point)) - _r(d1), sum(c * p for c, p in zip(n, point)) - _r(d2)]
            sol = sympy.solve(eqs, free, dict=True)
            if len(sol) != 1 or any(f not in sol[0] for f in free):
                break
            pts.append(M([sol[0].get(xyz[k], value if k == fixed else None) for k in range(3)]))
        if len(pts) == 2:
            return [_pick(pts[1] - pts[0], 'a direction', direction=True)]
    raise core.Cannot('the planes do not meet in a line')


@typed_slip('k67.cross_middle_sign', 'm67_pl_two_planes_line')
def _slip_pl_two(i):
    return [_pick(_middle_sign(vec(i, 'm').cross(vec(i, 'n'))), 'middle sign changed', direction=True)]


def lines_relation(i):
    A, u, B, v = vec(i, 'a'), vec(i, 'u'), vec(i, 'b'), vec(i, 'v')
    if all(x == 0 for x in u.cross(v)):
        return 'same' if all(x == 0 for x in (B - A).cross(u)) else 'parallel'
    t, s = sympy.symbols('t s')
    sol = sympy.solve(list(A + t * u - B - s * v), [t, s], dict=True)
    return 'meet' if sol else 'skew'


_LINE_WORDS = {'meet': 'meet at one point', 'parallel': 'parallel', 'same': 'same line', 'skew': 'skew'}


@solver('m67_pl_two_lines')
def _pl_two_lines(**i):
    want = _LINE_WORDS[lines_relation(i)]
    return [core.Pick(lambda text, w=want: w in core.norm_text(text), want)]


def _line_plane(i):
    n, A, u = vec(i, 'n'), vec(i, 'a'), vec(i, 'u')
    t = sympy.Symbol('t')
    sol = sympy.solve(sympy.Eq(n.dot(A + t * u), _r(i['d'])), t)
    if len(sol) != 1:
        raise core.Cannot('no single meeting point')
    return A, u, sol[0]


@solver('m67_pl_line_plane_point')
def _pl_line_plane(d, **i):
    A, u, t = _line_plane(dict(i, d=d))
    return [_pick(A + t * u, 'the meeting point')]


@typed_slip('k67.line_plane_t_sign', 'm67_pl_line_plane_point')
def _slip_line_plane(i):
    A, u, t = _line_plane(i)
    return [_pick(A - t * u, 't with the other sign')]


def _projection(i):
    n, P = vec(i, 'n'), vec(i, 'p')
    k = (n.dot(P) - _r(i['d'])) / n.dot(n)
    return P - k * n, P, k, n


@solver('m67_pl_projection')
def _pl_projection(d, **i):
    return [_pick(_projection(dict(i, d=d))[0], 'H')]


@typed_slip('k67.projection_sign', 'm67_pl_projection')
def _slip_projection(i):
    _, P, k, n = _projection(i)
    return [_pick(P + k * n, 'moved away from the plane')]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_distances_angles_3d
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_da_point_plane')
def _da_point_plane(d, **i):
    n, P = vec(i, 'n'), vec(i, 'p')
    return [exact(abs(n.dot(P) - _r(d)) / n.norm(), 'distance')]


@typed_slip('k67.distance_no_norm', 'm67_da_point_plane')
def _slip_point_plane(i):
    return [abs(vec(i, 'n').dot(vec(i, 'p')) - _r(i['d']))]


@solver('m67_da_parallel_planes')
def _da_parallel_planes(d1, d2, m, **i):
    n = vec(i, 'n')
    A = n * _r(d1) / n.dot(n)                  # a point of the first plane
    n2 = _r(m) * n
    return [exact(abs(n2.dot(A) - _r(d2)) / n2.norm(), 'distance')]


@typed_slip('k67.planes_not_rescaled', 'm67_da_parallel_planes')
def _slip_planes(i):
    return [abs(_r(i['d2']) - _r(i['d1'])) / vec(i, 'n').norm()]


@solver('m67_da_point_line')
def _da_point_line(**i):
    A, u, P = vec(i, 'a'), vec(i, 'u'), vec(i, 'p')
    t = sympy.Symbol('t')
    foot = A + sympy.solve(sympy.Eq((P - A - t * u).dot(u), 0), t)[0] * u     # H with PH perpendicular to u
    return [exact((P - foot).norm(), 'distance')]


@typed_slip('k67.point_line_to_A', 'm67_da_point_line')
def _slip_point_line(i):
    return [(vec(i, 'p') - vec(i, 'a')).norm()]


def _deg(u, v):
    c = u.dot(v) / (u.norm() * v.norm())
    return math.degrees(math.acos(float(c)))


@solver('m67_da_angle_lines')
def _da_angle_lines(lines, **i):
    ang = _deg(vec(i, 'u'), vec(i, 'v'))
    if int(lines):
        ang = min(ang, 180 - ang)
    return [approx(sympy.Float(ang, 30), 1)]


@typed_slip('k67.line_angle_acute', 'm67_da_angle_lines')
def _slip_angle_lines(i):
    return [sympy.Float(max(_deg(vec(i, 'u'), vec(i, 'v')), 180 - _deg(vec(i, 'u'), vec(i, 'v'))), 30)]


@solver('m67_da_angle_planes')
def _da_angle_planes(d1, d2, **i):
    ang = _deg(vec(i, 'm'), vec(i, 'n'))
    return [approx(sympy.Float(min(ang, 180 - ang), 30), 1)]


@typed_slip('k67.line_angle_acute', 'm67_da_angle_planes')
def _slip_angle_planes(i):
    ang = _deg(vec(i, 'm'), vec(i, 'n'))
    return [sympy.Float(max(ang, 180 - ang), 30)]


def _line_plane_angle(i):
    n, u = vec(i, 'n'), vec(i, 'u')
    s = abs(float(n.dot(u))) / float(n.norm() * u.norm())        # sin of the angle with the plane
    return math.degrees(math.asin(s))


@solver('m67_da_angle_line_plane')
def _da_angle_line_plane(d, **i):
    return [approx(sympy.Float(_line_plane_angle(i), 30), 1)]


@typed_slip('k67.line_plane_normal_angle', 'm67_da_angle_line_plane')
def _slip_angle_line_plane(i):
    return [sympy.Float(90 - _line_plane_angle(i), 30)]


# =====================================================================================================================
# Second wave (Phase 2b)
# =====================================================================================================================

from .latex import plain as _plain  # noqa: E402
from .solvers_eursc67_read import tuple_of as _read_tuple  # noqa: E402
from .solvers_eursc_maths67 import list_pick, plane_pick  # noqa: E402


def option_point(text):
    return M([sympy.nsimplify(x) for x in _read_tuple(_plain(str(text)).replace(' ', ''))])


def _text_is(word):
    return core.Pick(lambda t, w=word: core.norm_text(_plain(str(t))) == core.norm_text(w), word)


@solver('m67_l3_unit')
def _l3_unit(**i):
    v = vec(i, 'v')
    return [_pick(v / v.norm(), 'the unit vector')]


@typed_slip('k67.unit_by_square', 'm67_l3_unit')
def _slip_unit(i):
    v = vec(i, 'v')
    return [_pick(v / v.dot(v), 'divided by |v|^2')]


def on_line(A, u, P):
    t = sympy.Symbol('t')
    return bool(sympy.solve(list(A + t * u - P), t, dict=True))


@solver('m67_l3_on_line')
def _l3_on_line(**i):
    A, u = vec(i, 'a'), vec(i, 'u')

    def test(text):
        try:
            return on_line(A, u, option_point(text))
        except (core.Cannot, TypeError, ValueError):
            return False
    return [core.Pick(test, 'a point of the line')]


@solver('m67_l3_two_points')
def _l3_two_points(**i):
    return [_pick(vec(i, 'b') - vec(i, 'a'), 'AB', direction=True)]


@typed_slip('k67.direction_sum', 'm67_l3_two_points')
def _slip_two_points(i):
    return [_pick(vec(i, 'b') + vec(i, 'a'), 'A + B', direction=True)]


def collinear_answer(i):
    if i['form'] == 'points':
        A, B, C = vec(i, 'a'), vec(i, 'b'), vec(i, 'c')
        return 'They lie on one line' if all(x == 0 for x in (B - A).cross(C - A)) else 'They do not lie on one line'
    A, u, B, v = vec(i, 'a'), vec(i, 'u'), vec(i, 'b'), vec(i, 'v')
    if any(x != 0 for x in u.cross(v)):
        return 'They are neither parallel nor the same'
    return 'They are the same line' if all(x == 0 for x in (B - A).cross(u)) else 'They are parallel (and different)'


@solver('m67_l3_collinear')
def _l3_collinear(form, **i):
    return [_text_is(collinear_answer(dict(i, form=form)))]


def right_angle_answer(i):
    P = {n: vec(i, n.lower()) for n in 'ABC'}
    hits = [n for n in 'ABC' if (P[[m for m in 'ABC' if m != n][0]] - P[n]).dot(P[[m for m in 'ABC' if m != n][1]] - P[n]) == 0]
    if len(hits) > 1:
        raise core.Cannot('two right angles')
    return f'The right angle is at {hits[0]}' if hits else 'There is no right angle'


@solver('m67_l3_right_angle')
def _l3_right_angle(**i):
    return [_text_is(right_angle_answer(i))]


def vp_answer(i):
    u, v = vec(i, 'u'), vec(i, 'v')
    if all(x == 0 for x in u.cross(v)):
        return 'u and v are parallel (u × v = 0)'
    if u.dot(v) == 0:
        return 'u and v are perpendicular (u · v = 0)'
    return 'u and v are neither parallel nor perpendicular'


@solver('m67_vp_meaning')
def _vp_meaning(form, **i):
    if form == 'which':
        return [_text_is(vp_answer(i))]
    u, v = vec(i, 'u'), vec(i, 'v')

    def test(text):
        try:
            w = option_point(text)
        except (core.Cannot, TypeError, ValueError):
            return False
        return any(x != 0 for x in w) and w.dot(u) == 0 and w.dot(v) == 0
    return [core.Pick(test, 'perpendicular to both')]


@solver('m67_vp_height')
def _vp_height(**i):
    A, B, D = vec(i, 'a'), vec(i, 'b'), vec(i, 'd')
    return [exact((B - A).cross(D - A).norm() / (B - A).norm(), 'the height')]


@typed_slip('k67.height_area', 'm67_vp_height')
def _slip_height(i):
    A, B, D = vec(i, 'a'), vec(i, 'b'), vec(i, 'd')
    return [(B - A).cross(D - A).norm()]


def _triple(i):
    A = vec(i, 'a')
    return (vec(i, 'b') - A).cross(vec(i, 'c') - A).dot(vec(i, 'd') - A)


@solver('m67_vp_volume')
def _vp_volume(shape, **i):
    t = abs(_triple(i))
    return [exact(t if shape == 'box' else t / 6, 'the volume')]


@typed_slip('k67.tetra_sixth', 'm67_vp_volume')
def _slip_tetra(i):
    return [abs(_triple(i))]


@typed_slip('k67.volume_negative', 'm67_vp_volume')
def _slip_vol_neg(i):
    return [_triple(i)]


@solver('m67_pl_normal')
def _pl_normal(d, **i):
    return [_pick(vec(i, 'n'), 'n', direction=True)]


@typed_slip('k67.normal_missing_term', 'm67_pl_normal')
def _slip_pl_normal(i):
    n = vec(i, 'n')
    return [_pick([x for x in n if x != 0] + [_r(i['d'])], 'the coefficients present and d', direction=True)]


def _three_points(i, slip=False):
    A, B, C = vec(i, 'a'), vec(i, 'b'), vec(i, 'c')
    n = (B - A).cross(C - A)
    if slip:
        n = M([n[0], -n[1], n[2]])
    return n, n.dot(A)


@solver('m67_pl_three_points')
def _pl_three_points(**i):
    n, d = _three_points(i)
    return [plane_pick(list(n) + [d], 'the plane')]


@typed_slip('k67.cross_middle_sign', 'm67_pl_three_points')
def _slip_three_points(i):
    n, d = _three_points(i, slip=True)
    return [plane_pick(list(n) + [d], 'the middle sign kept')]


def _meet(i):
    A, u, B, v = vec(i, 'a'), vec(i, 'u'), vec(i, 'b'), vec(i, 'v')
    t, s = sympy.symbols('t s')
    sol = sympy.solve(list(A + t * u - B - s * v), [t, s], dict=True)
    if len(sol) != 1:
        raise core.Cannot('the lines do not meet once')
    return A, u, sol[0][t], sol[0][s]


@solver('m67_pl_lines_meet')
def _pl_lines_meet(**i):
    A, u, t, _ = _meet(i)
    return [_pick(A + t * u, 'the meeting point')]


@typed_slip('k67.meet_wrong_parameter', 'm67_pl_lines_meet')
def _slip_meet(i):
    A, u, _, s = _meet(i)
    return [_pick(A + s * u, 's put into the first line')]


def relation_answer(i):
    if i['form'] == 'line':
        n, A, u, d = vec(i, 'n'), vec(i, 'a'), vec(i, 'u'), _r(i['d'])
        if n.dot(u) != 0:
            return 'The line meets the plane at one point'
        return 'The line lies in the plane' if n.dot(A) == d else 'The line is parallel to the plane'
    n, m, d, e = vec(i, 'n'), vec(i, 'm'), _r(i['d']), _r(i['e'])
    if any(x != 0 for x in n.cross(m)):
        return 'The planes meet in a line'
    k = next(mm / nn for nn, mm in zip(n, m) if nn != 0)
    return 'The planes are the same plane' if e == k * d else 'The planes are parallel (and different)'


@solver('m67_pl_relation')
def _pl_relation(form, **i):
    return [_text_is(relation_answer(dict(i, form=form)))]


def _reflection(i):
    n, P, d = vec(i, 'n'), vec(i, 'p'), _r(i['d'])
    k = (n.dot(P) - d) / n.dot(n)
    H = P - k * n
    return 2 * H - P, H


@solver('m67_pl_reflection')
def _pl_reflection(d, **i):
    return [_pick(_reflection(dict(i, d=d))[0], "P'")]


@typed_slip('k67.reflection_half', 'm67_pl_reflection')
def _slip_reflection(i):
    return [_pick(_reflection(i)[1], 'the projection H')]


@solver('m67_da_parallel_lines')
def _da_parallel_lines(**i):
    A, u, B, v = vec(i, 'a'), vec(i, 'u'), vec(i, 'b'), vec(i, 'v')
    if any(x != 0 for x in u.cross(v)):
        raise core.Cannot('the lines are not parallel')
    return [exact((B - A).cross(u).norm() / u.norm(), 'the distance')]


@typed_slip('k67.parallel_lines_points', 'm67_da_parallel_lines')
def _slip_parallel_lines(i):
    return [(vec(i, 'b') - vec(i, 'a')).norm()]


def pp_answer(i):
    a, b = vec(i, 'a'), vec(i, 'b')
    multiples = all(x == 0 for x in a.cross(b))
    if i['form'] == 'line_plane':                 # b is the normal of the plane
        if a.dot(b) == 0:
            return 'Parallel'
        return 'Perpendicular' if multiples else 'Neither'
    if multiples:
        return 'Parallel'
    return 'Perpendicular' if a.dot(b) == 0 else 'Neither'


@solver('m67_da_parallel_perp')
def _da_parallel_perp(form, **i):
    return [_text_is(pp_answer(dict(i, form=form)))]


def _points_dist(i):
    n, A, u = vec(i, 'n'), vec(i, 'a'), vec(i, 'u')
    t = sympy.Symbol('t', real=True)
    expr = (n.dot(A + t * u) - _r(i['d'])) / n.norm()
    return sorted(sympy.solve(sympy.Eq(expr ** 2, _r(i['k']) ** 2), t), key=float)


@solver('m67_da_points_dist')
def _da_points_dist(k, d, **i):
    return [list_pick(_points_dist(dict(i, k=k, d=d)), 'the two values of t')]


@typed_slip('k67.distance_two_sides', 'm67_da_points_dist')
def _slip_points_dist(i):
    return [list_pick([t], 'one value only') for t in _points_dist(i)]
