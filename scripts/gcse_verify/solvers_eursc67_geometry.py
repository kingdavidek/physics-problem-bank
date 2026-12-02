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
