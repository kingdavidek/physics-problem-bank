"""Solvers for the S6 5P kinds of geometry in the plane (vectors, lines, circles, the scalar product, projections and
distances, velocity vectors), from the recorded inputs only.

See ``solvers_eursc_maths67`` for the rules and the atoms. Every function here is written from the maths and imports
nothing from the generators: points and vectors with Fractions, systems with SymPy's ``solve``, angles with ``acos``.
"""
from __future__ import annotations

import math
from fractions import Fraction

import sympy

from . import core
from .registry import fr, solver
from .solvers_eursc_maths67 import X, approx, function_pick, list_pick, tuple_pick, typed_slip, value_pick

F = Fraction
Y = sympy.Symbol('y', real=True)
T = sympy.Symbol('t', real=True)
S_ = sympy.Symbol('s', real=True)
K = sympy.Symbol('k')


def _q(x):
    x = fr(x)
    return sympy.Rational(x.numerator, x.denominator)


def _p(i, *names):
    return [_q(i[n]) for n in names]


def _word_pick(want):
    return core.Pick(lambda t, w=want: core.norm_text(t) == core.norm_text(w), want)


def _exact(v):
    v = sympy.nsimplify(v)
    return F(int(v.p), int(v.q)) if v.is_Rational else value_pick(v, 'the exact value')


# ---------------------------------------------------------------------------------------------------------------------
# 5p_vectors_distance
# ---------------------------------------------------------------------------------------------------------------------

def _ab(i):
    ax, ay, bx, by = _p(i, 'ax', 'ay', 'bx', 'by')
    v = [bx - ax, by - ay]
    return [-c for c in v] if int(i['rev']) else v


@solver('m67_s6_vector_ab')
def _vector_ab(**i):
    return [tuple_pick(_ab(i), 'the vector')]


@typed_slip('k67.vector_start_end', 'm67_s6_vector_ab')
def _slip_start_end(i):
    return [tuple_pick([-c for c in _ab(i)], 'start minus end')]


def _combo(i, sign=1):
    u1, u2, v1, v2, a, b = _p(i, 'u1', 'u2', 'v1', 'v2', 'a', 'b')
    return [a * u1 + sign * b * v1, a * u2 + sign * b * v2]


@solver('m67_s6_combination')
def _combination(**i):
    return [tuple_pick(_combo(i), 'the combination')]


@typed_slip('k67.vector_combo_sign', 'm67_s6_combination')
def _slip_combo(i):
    return [tuple_pick(_combo(i, -1), 'the sign of the second term')]


def _d(i):
    ax, ay, bx, by = _p(i, 'ax', 'ay', 'bx', 'by')
    return bx - ax, by - ay


@solver('m67_s6_distance')
def _distance(**i):
    dx, dy = _d(i)
    return [_exact(sympy.sqrt(dx ** 2 + dy ** 2))]


@typed_slip('k67.distance_no_root', 'm67_s6_distance')
def _slip_dist_root(i):
    dx, dy = _d(i)
    return [dx ** 2 + dy ** 2]


@typed_slip('k67.distance_add', 'm67_s6_distance')
def _slip_dist_add(i):
    dx, dy = _d(i)
    return [abs(dx) + abs(dy)]


@solver('m67_s6_division')
def _division(**i):
    form = i['form']
    if form == 'mid':
        ax, ay, bx, by = _p(i, 'ax', 'ay', 'bx', 'by')
        return [tuple_pick([(ax + bx) / 2, (ay + by) / 2], 'the midpoint')]
    if form == 'end':
        ax, ay, mx, my = _p(i, 'ax', 'ay', 'mx', 'my')
        return [tuple_pick([2 * mx - ax, 2 * my - ay], 'the other end')]
    ax, ay, bx, by, t = _p(i, 'ax', 'ay', 'bx', 'by', 't')
    return [tuple_pick([ax + t * (bx - ax), ay + t * (by - ay)], 'the point')]


@typed_slip('k67.midpoint_difference', 'm67_s6_division')
def _slip_mid_diff(i):
    ax, ay, bx, by = _p(i, 'ax', 'ay', 'bx', 'by')
    return [tuple_pick([(bx - ax) / 2, (by - ay) / 2], 'half the difference')]


@typed_slip('k67.midpoint_end', 'm67_s6_division')
def _slip_mid_end(i):
    ax, ay, mx, my = _p(i, 'ax', 'ay', 'mx', 'my')
    return [tuple_pick([(ax + mx) / 2, (ay + my) / 2], 'the midpoint of A and M')]


@typed_slip('k67.fraction_from_b', 'm67_s6_division')
def _slip_from_b(i):
    ax, ay, bx, by, t = _p(i, 'ax', 'ay', 'bx', 'by', 't')
    return [tuple_pick([bx - t * (bx - ax), by - t * (by - ay)], 'the fraction from B')]


def _kvec(i, name):
    return [_q(i[f'{name}1p']) * K + _q(i[f'{name}1q']), _q(i[f'{name}2p']) * K + _q(i[f'{name}2q'])]


def _solve_k(eq):
    sols = sympy.solve(eq, K)
    if len(sols) != 1:
        raise core.Cannot('not one value of k')
    return sols[0]


@solver('m67_s6_parallel_k')
def _parallel_k(**i):
    u, v = _kvec(i, 'u'), _kvec(i, 'v')
    return [_exact(_solve_k(u[0] * v[1] - u[1] * v[0]))]


@typed_slip('k67.parallel_cross_sign', 'm67_s6_parallel_k')
def _slip_parallel(i):
    u, v = _kvec(i, 'u'), _kvec(i, 'v')
    return [_solve_k(u[0] * v[1] + u[1] * v[0])]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_line_equations
# ---------------------------------------------------------------------------------------------------------------------

def _line_pt(i, t):
    ax, ay, u1, u2 = _p(i, 'ax', 'ay', 'u1', 'u2')
    return [ax + t * u1, ay + t * u2]


@solver('m67_s6_param_point')
def _param_point(**i):
    form = i['form']
    if form == 't':
        return [tuple_pick(_line_pt(i, _q(i['t'])), 'the point')]
    ax, u1 = _p(i, 'ax', 'u1')
    target = _q(i['x']) if form == 'x' else 0
    t = sympy.solve(ax + T * u1 - target, T)[0]
    return [tuple_pick(_line_pt(i, t), 'the point')]


@typed_slip('k67.param_t_missing', 'm67_s6_param_point')
def _slip_t_missing(i):
    return [tuple_pick(_line_pt(i, 1), 'A + u')] if i['form'] == 't' else []


@typed_slip('k67.param_t_sign', 'm67_s6_param_point')
def _slip_t_sign(i):
    if i['form'] != 'yaxis':
        return []
    ax, u1 = _p(i, 'ax', 'u1')
    t = -ax / u1
    # the wrong sign of t carried into the y-equation (x = 0 kept, the point being on the y-axis)
    return [tuple_pick([0, _line_pt(i, -t)[1]], 'the sign of t')]


def _y_line(ax, ay, slope):
    return slope * (X - ax) + ay


@solver('m67_s6_to_cartesian')
def _to_cartesian(ax, ay, u1, u2):
    x_ = _q(ax) + T * _q(u1)
    t_of_x = sympy.solve(x_ - X, T)[0]
    return [function_pick(_q(ay) + t_of_x * _q(u2), 'y in terms of x')]


@typed_slip('k67.slope_inverted', 'm67_s6_to_cartesian')
def _slip_cart_inv(i):
    ax, ay, u1, u2 = _p(i, 'ax', 'ay', 'u1', 'u2')
    return [function_pick(_y_line(ax, ay, u1 / u2), 'slope u1/u2')]


@solver('m67_s6_slope')
def _slope(form, a=None, b=None, c=None, u1=None, u2=None):
    if form == 'eq':
        y = sympy.solve(_q(a) * X + _q(b) * Y - _q(c), Y)[0]
        return [_exact(sympy.diff(y, X))]
    return [_exact(_q(u2) / _q(u1))]


@typed_slip('k67.slope_sign_ax_by', 'm67_s6_slope')
def _slip_slope_sign(i):
    return [_q(i['a']) / _q(i['b'])] if i['form'] == 'eq' else []


@typed_slip('k67.slope_inverted', 'm67_s6_slope')
def _slip_slope_inv(i):
    if i['form'] == 'eq':
        return [-_q(i['b']) / _q(i['a'])]
    return [_q(i['u1']) / _q(i['u2'])]


@solver('m67_s6_two_points')
def _two_points(ax, ay, bx, by):
    ax, ay, bx, by = (_q(v) for v in (ax, ay, bx, by))
    m, p = sympy.symbols('m p')
    sol = sympy.solve([m * ax + p - ay, m * bx + p - by], [m, p], dict=True)[0]
    return [function_pick(sol[m] * X + sol[p], 'the line')]


@typed_slip('k67.slope_inverted', 'm67_s6_two_points')
def _slip_two_inv(i):
    ax, ay, bx, by = _p(i, 'ax', 'ay', 'bx', 'by')
    return [function_pick(_y_line(ax, ay, (bx - ax) / (by - ay)), 'dx/dy')]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_circles
# ---------------------------------------------------------------------------------------------------------------------

def _r2(i):
    if i['form'] == 'point':
        cx, cy, px, py = _p(i, 'cx', 'cy', 'px', 'py')
        return (px - cx) ** 2 + (py - cy) ** 2
    return _q(i['n'])


@solver('m67_s6_radius')
def _radius(**i):
    return [_exact(sympy.sqrt(_r2(i)))]


@typed_slip('k67.radius_squared', 'm67_s6_radius')
def _slip_radius(i):
    return [_r2(i)]


def _axes_roots(i):
    a, b, r2 = _p(i, 'a', 'b', 'r2')
    circle = (X - a) ** 2 + (Y - b) ** 2 - r2
    if i['axis'] == 'x':
        return [s for s in sympy.solve(circle.subs(Y, 0), X) if s.is_real]
    return [s for s in sympy.solve(circle.subs(X, 0), Y) if s.is_real]


@solver('m67_s6_axes')
def _axes(**i):
    return [list_pick(_axes_roots(i), 'where the circle cuts the axis')]


@typed_slip('k67.axes_one_root', 'm67_s6_axes')
def _slip_axes(i):
    return _axes_roots(i)


def _centre(i):
    lead, D, E = _p(i, 'lead', 'D', 'E')
    return [-D / (2 * lead), -E / (2 * lead)]


@solver('m67_s6_centre')
def _centre_solver(**i):
    return [tuple_pick(_centre(i), 'the centre')]


@typed_slip('k67.centre_sign_de', 'm67_s6_centre')
def _slip_centre(i):
    return [tuple_pick([-c for c in _centre(i)], 'the signs of D/2 and E/2')]


def circle_word(i):
    D, E, Fc = _p(i, 'D', 'E', 'Fc')
    k = D ** 2 / 4 + E ** 2 / 4 - Fc
    return 'A circle' if k > 0 else 'A single point' if k == 0 else 'No points'


@solver('m67_s6_circle_or_not')
def _circle_or_not(**i):
    return [_word_pick(circle_word(i))]


def inside_word(i, compare_r=False):
    a, b, r2, px, py = _p(i, 'a', 'b', 'r2', 'px', 'py')
    d2 = (px - a) ** 2 + (py - b) ** 2
    ref = sympy.sqrt(r2) if compare_r else r2
    return 'Inside the circle' if d2 < ref else 'On the circle' if d2 == ref else 'Outside the circle'


@solver('m67_s6_inside')
def _inside(**i):
    return [_word_pick(inside_word(i))]


@solver('m67_s6_contact')
def _contact(**i):
    a, b, r2, la, lb, lc = _p(i, 'a', 'b', 'r2', 'la', 'lb', 'lc')
    sols = sympy.solve([(X - a) ** 2 + (Y - b) ** 2 - r2, la * X + lb * Y - lc], [X, Y], dict=True)
    pts = {(s[X], s[Y]) for s in sols}
    if len(pts) != 1:
        raise core.Cannot('the line is not a tangent')
    (x0, y0), = pts
    return [tuple_pick([x0, y0], 'the point of contact')]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_intersecting_lines
# ---------------------------------------------------------------------------------------------------------------------

def _system(i, n=2):
    eqs = []
    for k in range(1, n + 1):
        a, b, c = _p(i, f'a{k}', f'b{k}', f'c{k}')
        eqs.append(a * X + b * Y - c)
    return eqs


def position_word(i):
    sols = sympy.solve(_system(i), [X, Y], dict=True)
    if not sols:
        return 'They are parallel (no common point)'
    if len(sols[0]) < 2:
        return 'They are the same line'
    return 'They meet at one point'


@solver('m67_s6_position')
def _position(**i):
    return [_word_pick(position_word(i))]


@solver('m67_s6_meet')
def _meet(**i):
    s = sympy.solve(_system(i), [X, Y], dict=True)
    if len(s) != 1 or len(s[0]) != 2:
        raise core.Cannot('the lines do not meet at one point')
    return [tuple_pick([s[0][X], s[0][Y]], 'the point')]


@typed_slip('k67.meet_swapped', 'm67_s6_meet')
def _slip_meet(i):
    s = sympy.solve(_system(i), [X, Y], dict=True)[0]
    return [tuple_pick([s[Y], s[X]], 'x and y swapped')]


@solver('m67_s6_meet_param')
def _meet_param(**i):
    ax, ay, u1, u2 = _p(i, 'ax', 'ay', 'u1', 'u2')
    x1, y1 = ax + T * u1, ay + T * u2
    if i['form'] == 'cart':
        a, b, c = _p(i, 'a', 'b', 'c')
        t = sympy.solve(a * x1 + b * y1 - c, T)[0]
    else:
        bx, by, v1, v2 = _p(i, 'bx', 'by', 'v1', 'v2')
        sol = sympy.solve([x1 - (bx + S_ * v1), y1 - (by + S_ * v2)], [T, S_], dict=True)[0]
        t = sol[T]
    return [tuple_pick([x1.subs(T, t), y1.subs(T, t)], 'the point')]


def concurrent_word(i):
    eqs = _system(i, 3)
    norms = [(_q(i[f'a{k}']), _q(i[f'b{k}'])) for k in (1, 2, 3)]
    for m in range(3):
        for n in range(m + 1, 3):
            if norms[m][0] * norms[n][1] - norms[m][1] * norms[n][0] == 0:
                return 'Two of them are parallel'
    s = sympy.solve(eqs[:2], [X, Y], dict=True)[0]
    return 'They are concurrent (they meet at one point)' if eqs[2].subs(s) == 0 else 'They form a triangle'


@solver('m67_s6_concurrent')
def _concurrent(**i):
    return [_word_pick(concurrent_word(i))]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_scalar_product
# ---------------------------------------------------------------------------------------------------------------------

def _uv(i):
    """The two vectors: given, or AB and AC from the points A, B, C."""
    if i.get('form') == 'points':
        ax, ay, bx, by, cx, cy = (fr(i[n]) for n in ('ax', 'ay', 'bx', 'by', 'cx', 'cy'))
        return (bx - ax, by - ay), (cx - ax, cy - ay)
    return (fr(i['u1']), fr(i['u2'])), (fr(i['v1']), fr(i['v2']))


@solver('m67_s6_dot')
def _dot(**i):
    u, v = _uv(i)
    return [u[0] * v[0] + u[1] * v[1]]


@typed_slip('k67.dot_cross_terms', 'm67_s6_dot')
def _slip_dot(i):
    u, v = _uv(i)
    return [u[0] * v[1] + u[1] * v[0]]


@typed_slip('k67.dot_points_not_vectors', 'm67_s6_dot')
def _slip_dot_points(i):
    if i.get('form') != 'points':
        return []
    return [fr(i['bx']) * fr(i['cx']) + fr(i['by']) * fr(i['cy'])]


@solver('m67_s6_perp_k')
def _perp_k(**i):
    u, v = _kvec(i, 'u'), _kvec(i, 'v')
    return [_exact(_solve_k(u[0] * v[0] + u[1] * v[1]))]


@typed_slip('k67.perp_sign', 'm67_s6_perp_k')
def _slip_perp(i):
    u, v = _kvec(i, 'u'), _kvec(i, 'v')
    return [-_solve_k(u[0] * v[0] + u[1] * v[1])]


def _angle(u, v):
    c = (u[0] * v[0] + u[1] * v[1]) / (math.sqrt(u[0] ** 2 + u[1] ** 2) * math.sqrt(v[0] ** 2 + v[1] ** 2))
    return math.acos(max(-1.0, min(1.0, c)))


def _fuv(i):
    u, v = _uv(i)
    return (float(u[0]), float(u[1])), (float(v[0]), float(v[1]))


@solver('m67_s6_angle_vec')
def _angle_vec(**i):
    return [approx(sympy.Float(math.degrees(_angle(*_fuv(i))), 30), 1)]


@typed_slip('k67.angle_radians', 'm67_s6_angle_vec')
def _slip_angle_rad(i):
    return [sympy.Float(_angle(*_fuv(i)), 30)]


@typed_slip('k67.angle_points_not_vectors', 'm67_s6_angle_vec')
def _slip_angle_points(i):
    if i.get('form') != 'points':
        return []
    b, c = (float(i['bx']), float(i['by'])), (float(i['cx']), float(i['cy']))
    if not any(b) or not any(c):
        return []
    return [sympy.Float(math.degrees(_angle(b, c)), 30)]


def _acute(i):
    t = math.degrees(_angle((float(i['a1']), float(i['b1'])), (float(i['a2']), float(i['b2']))))
    return min(t, 180 - t)


@solver('m67_s6_angle_lines')
def _angle_lines(**i):
    return [approx(sympy.Float(_acute(i), 30), 1)]


@typed_slip('k67.angle_obtuse_lines', 'm67_s6_angle_lines')
def _slip_angle_obtuse(i):
    return [sympy.Float(180 - _acute(i), 30)]


@typed_slip('k67.angle_normal_direction', 'm67_s6_angle_lines')
def _slip_angle_complement(i):
    return [sympy.Float(90 - _acute(i), 30)] if i.get('form') == 'mixed' else []


def par_perp_word(i):
    a1, b1, a2, b2 = _p(i, 'a1', 'b1', 'a2', 'b2')
    if a1 * b2 - a2 * b1 == 0:
        return 'Parallel'
    if a1 * a2 + b1 * b2 == 0:
        return 'Perpendicular'
    return 'Neither'


@solver('m67_s6_par_perp')
def _par_perp(**i):
    return [_word_pick(par_perp_word(i))]


def _through(i, rel):
    a, b, px, py = _p(i, 'a', 'b', 'px', 'py')
    n = (a, b) if rel == 'parallel' else (b, -a)          # a normal vector of the new line
    y = sympy.solve(n[0] * (X - px) + n[1] * (Y - py), Y)[0]
    return y


@solver('m67_s6_line_through')
def _line_through(**i):
    return [function_pick(_through(i, i['rel_word']), 'the line')]


@typed_slip('k67.parallel_perp_swapped', 'm67_s6_line_through')
def _slip_through(i):
    other = 'perpendicular' if i['rel_word'] == 'parallel' else 'parallel'
    return [function_pick(_through(i, other), 'the other relation')]


@solver('m67_s6_right_triangle')
def _right_triangle(**i):
    ax, ay, bx, by, cx = _p(i, 'ax', 'ay', 'bx', 'by', 'cx')
    if i['form'] == 'area':
        cy = _q(i['cy'])
        BA, BC = (ax - bx, ay - by), (cx - bx, cy - by)
        if BA[0] * BC[0] + BA[1] * BC[1] != 0:
            raise core.Cannot('no right angle at B')
        return [_exact(sympy.sqrt(BA[0] ** 2 + BA[1] ** 2) * sympy.sqrt(BC[0] ** 2 + BC[1] ** 2) / 2)]
    k = sympy.solve((ax - bx) * (cx - bx) + (ay - by) * (K - by), K)
    return [_exact(k[0])]


@typed_slip('k67.area_no_half', 'm67_s6_right_triangle')
def _slip_area(i):
    ax, ay, bx, by, cx, cy = _p(i, 'ax', 'ay', 'bx', 'by', 'cx', 'cy')
    return [sympy.sqrt((ax - bx) ** 2 + (ay - by) ** 2) * sympy.sqrt((cx - bx) ** 2 + (cy - by) ** 2)]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_projection_distances
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_s6_proj_vec')
def _proj_vec(**i):
    ax, ay, u1, u2, px, py = _p(i, 'ax', 'ay', 'u1', 'u2', 'px', 'py')
    hx, hy = ax + T * u1, ay + T * u2
    t = sympy.solve((hx - px) * u1 + (hy - py) * u2, T)[0]
    return [tuple_pick([hx.subs(T, t), hy.subs(T, t)], 'the projection')]


def _proj_cart(i):
    a, b, c, px, py = _p(i, 'a', 'b', 'c', 'px', 'py')
    sol = sympy.solve([a * X + b * Y - c, b * (X - px) - a * (Y - py)], [X, Y], dict=True)[0]
    return sol[X], sol[Y], a, b, px, py


@solver('m67_s6_proj_cart')
def _proj_cart_solver(**i):
    hx, hy, *_ = _proj_cart(i)
    return [tuple_pick([hx, hy], 'the projection')]


@typed_slip('k67.projection_t_sign', 'm67_s6_proj_cart')
def _slip_proj_sign(i):
    hx, hy, a, b, px, py = _proj_cart(i)
    return [tuple_pick([2 * px - hx, 2 * py - hy], 'the other way along the normal')]


def _pl(i):
    a, b, c, px, py = _p(i, 'a', 'b', 'c', 'px', 'py')
    return a * px + b * py - c, a * a + b * b


@solver('m67_s6_point_line')
def _point_line(**i):
    hx, hy = _proj_cart(i)[:2]
    px, py = _p(i, 'px', 'py')
    return [_exact(sympy.sqrt((hx - px) ** 2 + (hy - py) ** 2))]


@typed_slip('k67.distance_square_norm', 'm67_s6_point_line')
def _slip_pl(i):
    top, n = _pl(i)
    return [abs(top) / n]


def _par_dist(i, same=False):
    a, b, c1, k, c2 = _p(i, 'a', 'b', 'c1', 'k', 'c2')
    c2n = c2 if same else c2 / k
    # the distance from a point of the first line to the second
    p0 = (c1 / a, 0) if a else (0, c1 / b)
    if same:
        return abs(c1 - c2) / sympy.sqrt(a * a + b * b)
    return abs(a * p0[0] + b * p0[1] - c2n) / sympy.sqrt(a * a + b * b)


@solver('m67_s6_parallel_dist')
def _parallel_dist(**i):
    return [_exact(_par_dist(i))]


@typed_slip('k67.parallel_same_ab', 'm67_s6_parallel_dist')
def _slip_par_dist(i):
    return [_par_dist(i, same=True)]


@typed_slip('k67.distance_square_norm', 'm67_s6_parallel_dist')
def _slip_par_dist_norm(i):
    if fr(i['k']) != 1:
        return []
    a, b, c1, c2 = (fr(i[n]) for n in ('a', 'b', 'c1', 'c2'))
    return [abs(c2 - c1) / (a * a + b * b)]


@solver('m67_s6_reflection')
def _reflection(**i):
    hx, hy, *_ = _proj_cart(i)
    px, py = _p(i, 'px', 'py')
    return [tuple_pick([2 * hx - px, 2 * hy - py], 'the reflection')]


@typed_slip('k67.reflection_is_h', 'm67_s6_reflection')
def _slip_reflection(i):
    hx, hy, *_ = _proj_cart(i)
    return [tuple_pick([hx, hy], 'H')]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_velocity_vectors
# ---------------------------------------------------------------------------------------------------------------------

def _pos(i, t):
    x0, y0, v1, v2 = _p(i, 'x0', 'y0', 'v1', 'v2')
    return [x0 + t * v1, y0 + t * v2]


@solver('m67_s6_position_v')
def _position_v(**i):
    return [tuple_pick(_pos(i, _q(i['t'])), 'the position')]


@typed_slip('k67.param_t_missing', 'm67_s6_position_v')
def _slip_pos(i):
    return [tuple_pick(_pos(i, 1), 'the start plus one velocity')]


@solver('m67_s6_speed')
def _speed(v1, v2):
    return [_exact(sympy.sqrt(_q(v1) ** 2 + _q(v2) ** 2))]


@typed_slip('k67.distance_no_root', 'm67_s6_speed')
def _slip_speed(i):
    return [_q(i['v1']) ** 2 + _q(i['v2']) ** 2]


def _path_t(i, form=None):
    x, y = _pos(i, T)
    form = form or i['form']
    if form == 'dist':                          # the first time at distance R from O
        sols = sorted(s for s in sympy.solve(x ** 2 + y ** 2 - _p(i, 'R')[0] ** 2, T) if s.is_real and s > 0)
        if not sols:
            raise core.Cannot('never at that distance')
        return sols[0]
    if form == 'xaxis':
        eq = y
    elif form == 'yaxis':
        eq = x
    else:
        a, b, c = _p(i, 'a', 'b', 'c')
        eq = a * x + b * y - c
    sols = sympy.solve(eq, T)
    if len(sols) != 1:
        raise core.Cannot('no single time')
    return sols[0]


@solver('m67_s6_path_time')
def _path_time(**i):
    return [_exact(_path_t(i))]


@typed_slip('k67.axis_coordinate', 'm67_s6_path_time')
def _slip_path(i):
    if i['form'] in ('line', 'dist'):
        return []
    return [_path_t(i, 'yaxis' if i['form'] == 'xaxis' else 'xaxis')]


@typed_slip('k67.path_other_root', 'm67_s6_path_time')
def _slip_path_other(i):
    if i['form'] != 'dist':
        return []
    x, y = _pos(i, T)
    sols = sorted(s for s in sympy.solve(x ** 2 + y ** 2 - _p(i, 'R')[0] ** 2, T) if s.is_real and s > 0)
    return sols[1:]


def collide_word(i, ignore_delay=False):
    ax, ay, u1, u2, bx, by, w1, w2 = _p(i, 'ax', 'ay', 'u1', 'u2', 'bx', 'by', 'w1', 'w2')
    d = 0 if ignore_delay else fr(i.get('delay', 0))
    bx, by = bx - d * w1, by - d * w2           # B + (t − d)w = (B − dw) + tw
    same_time = sympy.solve([ax + T * u1 - (bx + T * w1), ay + T * u2 - (by + T * w2)], [T], dict=True)
    if same_time:
        return 'They collide'
    if u1 * w2 - u2 * w1 == 0:
        return 'Their paths do not cross'
    return 'Their paths cross, but they do not collide'


@solver('m67_s6_collide')
def _collide(**i):
    return [_word_pick(collide_word(i))]


def _closest(i):
    ax, ay, u1, u2, bx, by, v1, v2 = _p(i, 'ax', 'ay', 'u1', 'u2', 'bx', 'by', 'v1', 'v2')
    d2 = (bx + T * v1 - ax - T * u1) ** 2 + (by + T * v2 - ay - T * u2) ** 2
    return sympy.solve(sympy.diff(d2, T), T)[0]


@solver('m67_s6_closest')
def _closest_solver(**i):
    return [_exact(_closest(i))]


@typed_slip('k67.closest_sign', 'm67_s6_closest')
def _slip_closest(i):
    return [-_closest(i)]


# =====================================================================================================================
# Phase 4b: the second wave
# =====================================================================================================================

def option_point(text):
    """The coordinates of an option point C(5, −7) (its TeX or its plain reading)."""
    import re
    from .latex import plain
    from .solvers_eursc_maths67 import read_value
    t = plain(str(text)).replace('\\', '')
    m = re.search(r'\((.*)\)', t)
    if not m:
        raise core.Cannot(f'not a point: {t!r}')
    return [sympy.nsimplify(read_value(part)) for part in m.group(1).split(',')]


def option_column(text):
    """The components of an option column vector \\left(\\begin{array}{c}3\\\\ -2\\end{array}\\right)."""
    import re
    from .latex import plain
    from .solvers_eursc_maths67 import read_value
    t = str(text)
    m = re.search(r'array\}?\s*\{?c\}?\s*(.*?)\\?end', t)
    if not m:
        raise core.Cannot(f'not a column vector: {t!r}')
    body = m.group(1).rstrip('\\ ')
    parts = body.split('\\\\') if '\\\\' in body else body.split('\\')
    out = []
    for part in parts:
        p = part.strip()
        p = plain(rf'\({p}\)') if '\\frac' in p or '{' in p else p
        out.append(sympy.nsimplify(read_value(p.replace('\\', '').strip())))
    return out


def _cross(u, v):
    return u[0] * v[1] - u[1] * v[0]


def collinear_test(i, transform=None):
    """A test on an option point C: AC (or AC changed by ``transform``) a multiple of AB, C not on AB itself."""
    ax, ay, bx, by = _p(i, 'ax', 'ay', 'bx', 'by')
    ab = (bx - ax, by - ay)

    def test(text):
        try:
            cx, cy = option_point(text)
        except (core.Cannot, TypeError, ValueError):
            return False
        ac = (cx - ax, cy - ay)
        if transform is None:
            return _cross(ab, ac) == 0
        return _cross(ab, ac) != 0 and transform(ab, ac)
    return test


@solver('m67_s6_collinear')
def _collinear(**i):
    return [core.Pick(collinear_test(i), 'AC a multiple of AB')]


def _parallelogram(i, which='right'):
    ax, ay, bx, by = _p(i, 'ax', 'ay', 'bx', 'by')
    if i['ask'] == 'D':
        cx, cy = _p(i, 'cx', 'cy')
        return {'right': (ax + cx - bx, ay + cy - by), 'a': (bx + cx - ax, by + cy - ay),
                'b': (ax + bx - cx, ay + by - cy)}[which]
    dx, dy = _p(i, 'dx', 'dy')
    return {'right': (bx + dx - ax, by + dy - ay), 'a': (ax + dx - bx, ay + dy - by),
            'b': (ax + bx - dx, ay + by - dy)}[which]


@solver('m67_s6_parallelogram')
def _parallelogram_solver(**i):
    return [tuple_pick(_parallelogram(i), 'the fourth vertex')]


@typed_slip('k67.parallelogram_order', 'm67_s6_parallelogram')
def _slip_parallelogram(i):
    return [tuple_pick(_parallelogram(i, 'a'), 'another order'), tuple_pick(_parallelogram(i, 'b'), 'another order')]


def on_line(i, p):
    if i['form'] == 'eq':
        a, b, c = _p(i, 'a', 'b', 'c')
        return a * p[0] + b * p[1] == c
    ax, ay, u1, u2 = _p(i, 'ax', 'ay', 'u1', 'u2')
    return (p[0] - ax) * u2 == (p[1] - ay) * u1


@solver('m67_s6_on_line')
def _on_line(**i):
    def test(text):
        try:
            return on_line(i, option_point(text))
        except (core.Cannot, TypeError, ValueError):
            return False
    return [core.Pick(test, 'a point of the line')]


@solver('m67_s6_direction')
def _direction(ask, a, b, c):
    a, b = _q(a), _q(b)
    return [tuple_pick((-b, a) if ask == 'direction' else (a, b), f'a {ask} vector', direction=True)]


@typed_slip('k67.direction_is_normal', 'm67_s6_direction')
def _slip_dir_normal(i):
    return [tuple_pick(_p(i, 'a', 'b'), 'the normal', direction=True)] if i['ask'] == 'direction' else []


@typed_slip('k67.normal_is_direction', 'm67_s6_direction')
def _slip_normal_dir(i):
    a, b = _p(i, 'a', 'b')
    return [tuple_pick((-b, a), 'a direction', direction=True)] if i['ask'] == 'normal' else []


def _general_circle(i):
    m, D, E, Fc = _p(i, 'm', 'D', 'E', 'Fc')
    D, E, Fc = D / m, E / m, Fc / m
    return D, E, Fc


@solver('m67_s6_radius_general')
def _radius_general(m, D, E, Fc):
    D, E, Fc = _general_circle({'m': m, 'D': D, 'E': E, 'Fc': Fc})
    r2 = D ** 2 / 4 + E ** 2 / 4 - Fc
    if r2 <= 0:
        raise core.Cannot('not a circle')
    return [_exact(sympy.sqrt(r2))]


@typed_slip('k67.radius_squared', 'm67_s6_radius_general')
def _slip_rg_squared(i):
    D, E, Fc = _general_circle(i)
    return [D ** 2 / 4 + E ** 2 / 4 - Fc]


@typed_slip('k67.radius_sign_f', 'm67_s6_radius_general')
def _slip_rg_sign(i):
    D, E, Fc = _general_circle(i)
    v = D ** 2 / 4 + E ** 2 / 4 + Fc
    return [sympy.sqrt(v)] if v > 0 else []


def _meet_count(i, compare_r2=False):
    a, b, r2, la, lb, lc = _p(i, 'a', 'b', 'r2', 'la', 'lb', 'lc')
    if compare_r2:
        d = sympy.sqrt((la * a + lb * b - lc) ** 2 / (la ** 2 + lb ** 2))
        return 2 if d < r2 else 1 if d == r2 else 0
    eqs = [sympy.Eq((X - a) ** 2 + (Y - b) ** 2, r2), sympy.Eq(la * X + lb * Y, lc)]
    sols = {(s[0], s[1]) for s in sympy.solve(eqs, [X, Y]) if s[0].is_real and s[1].is_real}
    return len(sols)


@solver('m67_s6_meet_count')
def _meet_count_solver(**i):
    return [F(_meet_count(i))]


@typed_slip('k67.meet_count_r2', 'm67_s6_meet_count')
def _slip_meet_count(i):
    return [F(_meet_count(i, compare_r2=True))]


def _plk(i):
    if i['form'] == 'eq':
        a2, b2, b1 = _p(i, 'a2', 'b2', 'b1')
        return a2 * b1 / b2
    m, b1 = _q(i['m']), _q(i['b1'])
    return -m * b1


@solver('m67_s6_parallel_lines_k')
def _parallel_lines_k(**i):
    k = sympy.Symbol('k')
    if i['form'] == 'eq':
        a2, b2, b1 = _p(i, 'a2', 'b2', 'b1')
        sol = sympy.solve(sympy.Eq(k * b2 - a2 * b1, 0), k)     # (k, b1) parallel to (a2, b2)
    else:
        sol = sympy.solve(sympy.Eq(-k / _q(i['b1']), _q(i['m'])), k)
    if len(sol) != 1:
        raise core.Cannot('no single k')
    return [_exact(sol[0])]


@typed_slip('k67.parallel_cross_sign', 'm67_s6_parallel_lines_k')
def _slip_plk_cross(i):
    return [-_plk(i)] if i['form'] == 'eq' else []


@typed_slip('k67.parallel_slope_sign', 'm67_s6_parallel_lines_k')
def _slip_plk_slope(i):
    return [-_plk(i)] if i['form'] == 'slope' else []


def _two_lines(i):
    a1, b1, c1, a2, b2, c2 = _p(i, 'a1', 'b1', 'c1', 'a2', 'b2', 'c2')
    return (a1, b1, c1), (a2, b2, c2)


def on_both(i, p):
    (a1, b1, c1), (a2, b2, c2) = _two_lines(i)
    return a1 * p[0] + b1 * p[1] == c1, a2 * p[0] + b2 * p[1] == c2


@solver('m67_s6_check_point')
def _check_point(**i):
    def test(text):
        try:
            return all(on_both(i, option_point(text)))
        except (core.Cannot, TypeError, ValueError):
            return False
    return [core.Pick(test, 'on both lines')]


def _meet_of(l1, l2):
    sol = sympy.solve([sympy.Eq(l1[0] * X + l1[1] * Y, l1[2]), sympy.Eq(l2[0] * X + l2[1] * Y, l2[2])], [X, Y], dict=True)
    if len(sol) != 1:
        raise core.Cannot('the lines do not meet at one point')
    return sol[0][X], sol[0][Y]


def _tri_lines(i):
    return [tuple(_p(i, f'{n}a', f'{n}b', f'{n}c')) for n in ('l1', 'l2', 'l3')]


@solver('m67_s6_triangle_vertex')
def _triangle_vertex(**i):
    l1, l2, _ = _tri_lines(i)
    return [tuple_pick(_meet_of(l1, l2), 'l₁ ∩ l₂')]


@typed_slip('k67.triangle_wrong_vertex', 'm67_s6_triangle_vertex')
def _slip_tri_vertex(i):
    l1, l2, l3 = _tri_lines(i)
    return [tuple_pick(_meet_of(l1, l3), 'l₁ ∩ l₃'), tuple_pick(_meet_of(l2, l3), 'l₂ ∩ l₃')]


@typed_slip('k67.meet_swapped', 'm67_s6_triangle_vertex')
def _slip_tri_swapped(i):
    l1, l2, _ = _tri_lines(i)
    x, y = _meet_of(l1, l2)
    return [tuple_pick((y, x), '(y, x)')]


def _axis_triangle(i):
    l1, l2 = _two_lines(i)
    axis = (sympy.Integer(0), sympy.Integer(1), sympy.Integer(0))          # y = 0
    pts = [_meet_of(l1, l2), _meet_of(l1, axis), _meet_of(l2, axis)]
    (x1, y1), (x2, y2), (x3, y3) = pts
    return sympy.Abs((x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)) / 2


@solver('m67_s6_triangle_area')
def _triangle_area(**i):
    return [_exact(_axis_triangle(i))]


@typed_slip('k67.triangle_area_half', 'm67_s6_triangle_area')
def _slip_area_half(i):
    return [2 * _axis_triangle(i)]


def normal_test(i, transform=None):
    a, b = _p(i, 'a', 'b')

    def test(text):
        try:
            v = option_column(text)
        except (core.Cannot, TypeError, ValueError):
            return False
        if transform is not None:
            return transform(a, b, v)
        return _cross((a, b), v) == 0 and any(v)
    return test


@solver('m67_s6_normal')
def _normal(a, b, c):
    return [core.Pick(normal_test({'a': a, 'b': b}), 'a multiple of (a, b)')]


_SIDE_LINE = ('On the same side of the line', 'On opposite sides of the line', 'One of them is on the line')


def side_word(i, plus_c=False):
    a, b, c, px, py, qx, qy = _p(i, 'a', 'b', 'c', 'px', 'py', 'qx', 'qy')
    c = -c if plus_c else c
    sp_, sq = a * px + b * py - c, a * qx + b * qy - c
    if sp_ == 0 or sq == 0:
        return _SIDE_LINE[2]
    return _SIDE_LINE[0] if sp_ * sq > 0 else _SIDE_LINE[1]


@solver('m67_s6_side')
def _side(**i):
    return [_word_pick(side_word(i))]


def _abc_area(i):
    ax, ay, bx, by, cx, cy = _p(i, 'ax', 'ay', 'bx', 'by', 'cx', 'cy')
    ab = sympy.sqrt((bx - ax) ** 2 + (by - ay) ** 2)
    # the distance from C to the line AB: |AB × AC| / |AB|
    d = sympy.Abs((bx - ax) * (cy - ay) - (by - ay) * (cx - ax)) / ab
    return sympy.nsimplify(ab * d / 2)


@solver('m67_s6_triangle_area_d')
def _triangle_area_d(**i):
    return [_exact(_abc_area(i))]


@typed_slip('k67.triangle_area_half', 'm67_s6_triangle_area_d')
def _slip_area_d_half(i):
    return [2 * _abc_area(i)]


def _speed(i):
    from .solvers_eursc_maths67 import read_value
    return read_value(str(i['speed'])) if i.get('form') == 'surd' else _q(i['speed'])


@solver('m67_s6_velocity_speed')
def _velocity_speed(u1, u2, speed, form=None):
    i = {'u1': u1, 'u2': u2, 'speed': speed, 'form': form}
    u = sympy.Matrix(_p(i, 'u1', 'u2'))
    v = _speed(i) * u / u.norm()
    return [tuple_pick([sympy.nsimplify(x) for x in v], 'the velocity')]


@typed_slip('k67.velocity_not_unit', 'm67_s6_velocity_speed')
def _slip_velocity(i):
    u1, u2 = _p(i, 'u1', 'u2')
    s = _speed(i)
    return [tuple_pick((s * u1, s * u2), 'speed × u')]


def _path(i):
    if i['form'] == 'velocity':
        x0, y0, v1, v2 = _p(i, 'x0', 'y0', 'v1', 'v2')
        return x0, y0, v1, v2
    ax, ay, bx, by, t1, t2 = _p(i, 'ax', 'ay', 'bx', 'by', 't1', 't2')
    return ax, ay, (bx - ax) / (t2 - t1), (by - ay) / (t2 - t1)


@solver('m67_s6_path_equation')
def _path_equation(**i):
    x0, y0, v1, v2 = _path(i)
    if v1 == 0:
        raise core.Cannot('a vertical path')
    return [function_pick(v2 / v1 * (X - x0) + y0, 'the path')]


@typed_slip('k67.slope_inverted', 'm67_s6_path_equation')
def _slip_path(i):
    x0, y0, v1, v2 = _path(i)
    return [function_pick(v1 / v2 * (X - x0) + y0, 'v₁/v₂ as the slope')] if v2 else []
