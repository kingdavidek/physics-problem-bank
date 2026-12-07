"""Solvers for the S6 5P calculus kinds (limits, the derivative and its rules and applications, exponentials and
logarithms), from the recorded inputs only.

See ``solvers_eursc_maths67`` for the rules and the atoms. Every function here is written from the maths and imports
nothing from the generators: limits by SymPy's ``limit``, derivatives by ``diff``, equations by ``solve``, extrema
from the sign of the derivative on each side.
"""
from __future__ import annotations

import re
from fractions import Fraction

import sympy

from . import core
from .registry import fr, solver
from .solvers_eursc67_s6_functions import ineq_set
from .solvers_eursc_maths67 import (
    X, approx, approx_sf, exact, function_pick, infinite_pick, list_pick, read_value, same_function, set_pick,
    tuple_pick, typed_slip, value_pick,
)

F = Fraction
OO = sympy.oo


def _q(x):
    x = fr(x)
    return sympy.Rational(x.numerator, x.denominator)


def _num(v):
    """A rational SymPy value as a Fraction atom, else an exact Pick."""
    v = sympy.nsimplify(v)
    if v.is_Rational:
        return F(int(v.p), int(v.q))
    return value_pick(v, 'the value')


def lim_atom(v):
    if v == OO:
        return infinite_pick(1)
    if v == -OO:
        return infinite_pick(-1)
    return _num(v)


def _opp(v):
    return [infinite_pick(-1)] if v == OO else [infinite_pick(1)] if v == -OO else []


def _word_pick(want):
    return core.Pick(lambda t, w=want: core.norm_text(t) == core.norm_text(w), want)


def _poly(i, names=('p3', 'p2', 'p1', 'p0')):
    deg = len(names) - 1
    return sum(_q(i[n]) * X ** (deg - k) for k, n in enumerate(names))


# ---------------------------------------------------------------------------------------------------------------------
# 5p_limits
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_s6_lim_sub')
def _lim_sub(**i):
    if i['form'] == 'poly':
        f = _q(i['p2']) * X ** 2 + _q(i['p1']) * X + _q(i['p0'])
    else:
        f = (X ** 2 + _q(i['p'])) / (X + _q(i['q']))
    return [lim_atom(sympy.limit(f, X, _q(i['a'])))]


def _factor_fn(i):
    a = _q(i['a'])
    form = i['form']
    if form == 'sq':
        return (X ** 2 - a ** 2) / (X - a)
    if form == 'quad':
        return (X ** 2 + _q(i['b']) * X + _q(i['c'])) / (X - a)
    if form == 'quad2':
        return (X ** 2 + _q(i['b']) * X + _q(i['c'])) / (X ** 2 + _q(i['d']) * X + _q(i['e']))
    return (sympy.sqrt(X) - sympy.sqrt(a)) / (X - a)


@solver('m67_s6_lim_factor')
def _lim_factor(**i):
    return [lim_atom(sympy.limit(_factor_fn(i), X, _q(i['a'])))]


@typed_slip('k67.limit_00_is_0', 'm67_s6_lim_factor')
def _slip_00(i):
    return [sympy.Integer(0)]


def _pieces(i):
    if i.get('form') == 'frac':
        a = _q(i['a'])
        left = sympy.expand((X - a) * (X - _q(i['r']))) / (X - a)
    else:
        left = X ** 2 + _q(i['c1']) if int(i['sq']) else _q(i['m1']) * X + _q(i['c1'])
    return left, _q(i['m2']) * X + _q(i['c2'])


@solver('m67_s6_lim_side')
def _lim_side(**i):
    if i.get('form') == 'k':                    # k with x² + c1 (left) and m2·x + k (right) equal at a
        a = _q(i['a'])
        return [lim_atom(a * a + _q(i['c1']) - _q(i['m2']) * a)]
    left, right = _pieces(i)
    a = _q(i['a'])
    v = sympy.limit(left if i['side'] == '-' else right, X, a, dir=i['side'])
    return [lim_atom(v)]


@typed_slip('k67.limit_k_term_dropped', 'm67_s6_lim_side')
def _slip_piece_k(i):
    if i.get('form') != 'k':
        return []
    a = _q(i['a'])
    return [lim_atom(a * a + _q(i['c1']))]


@typed_slip('k67.limit_wrong_piece', 'm67_s6_lim_side')
def _slip_piece(i):
    if i.get('form') == 'k':
        return []
    left, right = _pieces(i)
    return [(right if i['side'] == '-' else left).subs(X, _q(i['a']))]


@typed_slip('k67.zero_over_zero_one', 'm67_s6_lim_side')
def _slip_piece_zero_over_zero(i):
    return [sympy.Integer(1)] if i.get('form') == 'frac' else []


def _inf_fn(i):
    a = _q(i['a'])
    form = i['form']
    if form == 'k':
        return _q(i['k']) / (X - a)
    if form == 'lin':
        return (_q(i['p']) * X + _q(i['q'])) / (X - a)
    if form == 'sq':
        return _q(i['k']) / (X - a) ** 2
    return (_q(i['p']) * X + _q(i['q'])) / ((X - a) * (X - _q(i['b'])))


@solver('m67_s6_lim_inf')
def _lim_inf(**i):
    return [lim_atom(sympy.limit(_inf_fn(i), X, _q(i['a']), dir=i['side']))]


@typed_slip('k67.limit_side', 'm67_s6_lim_inf')
def _slip_lim_inf(i):
    return _opp(sympy.limit(_inf_fn(i), X, _q(i['a']), dir=i['side']))


def _infinity_fn(i):
    a, b, c, d = (_q(i[n]) for n in 'abcd')
    return {'lin': (a * X + b) / (c * X + d), 'low': (a * X + b) / (c * X ** 2 + d),
            'equal': (a * X ** 2 + b) / (c * X ** 2 + d), 'high': (a * X ** 3 + b) / (c * X ** 2 + d)}[i['form']]


def _end(i):
    return OO if i['end'] == '+' else -OO


@solver('m67_s6_lim_infinity')
def _lim_infinity(**i):
    return [lim_atom(sympy.limit(_infinity_fn(i), X, _end(i)))]


@typed_slip('k67.limit_constant_ratio', 'm67_s6_lim_infinity')
def _slip_constant_ratio(i):
    if i['form'] not in ('lin', 'equal') or not fr(i['d']):
        return []
    return [_q(i['b']) / _q(i['d'])]


@typed_slip('k67.limit_degree_ratio', 'm67_s6_lim_infinity')
def _slip_degree_ratio(i):
    return [_q(i['a']) / _q(i['c'])] if i['form'] == 'low' else []


@typed_slip('k67.limit_sign_minus_inf', 'm67_s6_lim_infinity')
def _slip_sign_minus_inf(i):
    return _opp(sympy.limit(_infinity_fn(i), X, _end(i))) if i['form'] == 'high' else []


def _end_fn(i):
    c = _q(i['c'])
    if i['form'] == 'inv':
        return _q(i['k']) / sympy.sqrt(X - c), '+'
    if i['form'] == 'quot':
        return (X + _q(i['p'])) / sympy.sqrt(c - X), '-'
    return (X + _q(i['p'])) * sympy.sqrt(X - c) + _q(i['q']), '+'


@solver('m67_s6_lim_end')
def _lim_end(**i):
    f, side = _end_fn(i)
    return [lim_atom(sympy.limit(f, X, _q(i['c']), dir=side))]


@typed_slip('k67.limit_side', 'm67_s6_lim_end')
def _slip_lim_end(i):
    f, side = _end_fn(i)
    return _opp(sympy.limit(f, X, _q(i['c']), dir=side))


def limit_method(i):
    top = _q(i['t2']) * X ** 2 + _q(i['t1']) * X + _q(i['t0'])
    bot = _q(i['b2']) * X ** 2 + _q(i['b1']) * X + _q(i['b0'])
    if i['at'] == 'oo':
        return 'Divide by the highest power of x'
    a = _q(i['at'])
    t, b = top.subs(X, a), bot.subs(X, a)
    if b != 0:
        return 'Put the value in'
    if t == 0:
        return 'Factorise and cancel'
    return 'Check the sign of the bottom on each side'


@solver('m67_s6_lim_method')
def _lim_method(**i):
    return [_word_pick(limit_method(i))]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_derivative
# ---------------------------------------------------------------------------------------------------------------------

def _rate(i, divide=True):
    f = _q(i['p']) * X ** 2 + _q(i['q']) * X + _q(i['r'])
    a, b = _q(i['a']), _q(i['b'])
    d = f.subs(X, b) - f.subs(X, a)
    return d / (b - a) if divide else d


@solver('m67_s6_avg_rate')
def _avg_rate(**i):
    return [_num(_rate(i))]


@typed_slip('k67.rate_not_divided', 'm67_s6_avg_rate')
def _slip_rate(i):
    return [_rate(i, False)]


def _fp_fn(i):
    if i['form'] == 'quad':
        return _q(i['a']) * X ** 2 + _q(i['b']) * X + _q(i['c'])
    return _q(i['a']) / X


@solver('m67_s6_first_principles')
def _first_principles(**i):
    h = sympy.Symbol('h')
    f = _fp_fn(i)
    return [function_pick(sympy.limit((f.subs(X, X + h) - f) / h, h, 0), "f'(x)")]


@typed_slip('k67.fp_square_expand', 'm67_s6_first_principles')
def _slip_fp_square(i):
    # (x + h)² read as x² + h²: the 2xh term is lost, and only b is left after h → 0
    return [function_pick(_q(i['b']) + 0 * X, 'b')] if i['form'] == 'quad' else []


@typed_slip('k67.fp_reciprocal_sign', 'm67_s6_first_principles')
def _slip_fp_recip(i):
    return [function_pick(_q(i['a']) / X ** 2, 'the sign lost')] if i['form'] == 'recip' else []


@solver('m67_s6_tangent')
def _tangent(fn, a):
    f = read_value(fn)
    a = _q(a)
    m = sympy.diff(f, X).subs(X, a)
    return [function_pick(m * (X - a) + f.subs(X, a), 'the tangent')]


@typed_slip('k67.tangent_point_forgotten', 'm67_s6_tangent')
def _slip_tangent(i):
    f, a = read_value(i['fn']), _q(i['a'])
    return [function_pick(sympy.diff(f, X).subs(X, a) * (X - a), 'without f(a)')]


def _cubic_f(i):
    """f from its derivative k(x − r)(x − s), or k(x − r) when no s is recorded (f is then a parabola)."""
    k, r = _q(i['k']), _q(i['r'])
    fp = k * (X - r) * (X - _q(i['s'])) if 's' in i else k * (X - r)
    g = sympy.integrate(fp, X)
    return g - g.subs(X, 0) + _q(i['c'])


def fprime_panel(i, want):
    """The label 'Graph 1'.. of the panel whose curve is ``want`` (a SymPy function), or None."""
    for n in range(4):
        if same_function(read_value(i[f'p{n}']), want):
            return f'Graph {n + 1}'
    return None


@solver('m67_s6_read_fprime')
def _read_fprime(**i):
    f = _cubic_f(i)
    want = fprime_panel(i, sympy.diff(f, X))
    if want is None:
        raise core.Cannot('no panel is f′')
    return [_word_pick(want)]


@solver('m67_s6_power_rule')
def _power_rule(fn):
    return [function_pick(sympy.diff(read_value(fn), X), "f'(x)")]


@typed_slip('k67.constant_derivative', 'm67_s6_power_rule')
def _slip_constant(i):
    f = read_value(i['fn'])
    const = f.subs(X, 0) if f.is_polynomial(X) else 0
    return [function_pick(sympy.diff(f, X) + const, 'the constant kept')] if const else []


@typed_slip('k67.power_negative_index', 'm67_s6_power_rule')
def _slip_negative_index(i):
    # (xⁿ)′ taken as n·xⁿ⁺¹ for a negative n (the power moved the wrong way)
    f = read_value(i['fn'])
    out = 0
    for t in sympy.Add.make_args(sympy.expand(f)):
        c, p = t.as_coeff_exponent(X)
        out += c * p * X ** (p + 1) if p < 0 else sympy.diff(t, X)
    return [function_pick(out, 'n·xⁿ⁺¹ for negative n')]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_differentiation_rules
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_s6_product')
def _product(u, v):
    return [function_pick(sympy.diff(read_value(u) * read_value(v), X), "f'(x)")]


@typed_slip('k67.product_rule_one_term', 'm67_s6_product')
def _slip_product(i):
    return [function_pick(sympy.diff(read_value(i['u']), X) * sympy.diff(read_value(i['v']), X), "u'v'")]


@solver('m67_s6_quotient')
def _quotient(u, v):
    return [function_pick(sympy.diff(read_value(u) / read_value(v), X), "f'(x)")]


@typed_slip('k67.quotient_rule_sign', 'm67_s6_quotient')
def _slip_quotient(i):
    return [function_pick(-sympy.diff(read_value(i['u']) / read_value(i['v']), X), "(uv' − u'v)/v²")]


def _inner(f):
    """The inside of a composite: the base of a power, or the argument of sin, cos, exp or ln."""
    for node in sympy.preorder_traversal(f):
        if isinstance(node, (sympy.sin, sympy.cos, sympy.exp, sympy.log)):
            return node.args[0]
        if isinstance(node, sympy.Pow) and node.base.has(X) and node.base != X:
            return node.base
    return None


def _forgot_inner(f):
    u = _inner(f)
    if u is None:
        return []
    du = sympy.diff(u, X)
    return [function_pick(sympy.diff(f, X) / du, "without u'")] if du != 1 else []


@solver('m67_s6_chain')
def _chain(fn):
    return [function_pick(sympy.diff(read_value(fn), X), "f'(x)")]


@typed_slip('k67.chain_forgot_inner', 'm67_s6_chain')
def _slip_chain(i):
    return _forgot_inner(read_value(i['fn']))


@solver('m67_s6_trig_deriv')
def _trig_deriv(fn):
    return [function_pick(sympy.diff(read_value(fn), X), "f'(x)")]


@typed_slip('k67.trig_cos_sign', 'm67_s6_trig_deriv')
def _slip_cos_sign(i):
    # (cos u)′ taken as +u′ sin u
    out = 0
    for t in sympy.Add.make_args(read_value(i['fn'])):
        d = sympy.diff(t, X)
        out += -d if t.has(sympy.cos) else d
    return [function_pick(out, '(cos)′ = +sin')]


@typed_slip('k67.chain_forgot_inner', 'm67_s6_trig_deriv')
def _slip_trig_inner(i):
    return _forgot_inner(read_value(i['fn']))


def which_rule(fn):
    f = read_value(fn)
    if isinstance(f, sympy.Add):
        return 'Differentiate term by term (a sum)'
    if isinstance(f, sympy.Mul):
        parts = [p for p in f.args if p.has(X)]
        if len(parts) >= 2:
            if any(isinstance(p, sympy.Pow) and p.exp.is_negative for p in parts):
                return 'The quotient rule'
            return 'The product rule'
        f = parts[0]
    return 'The chain rule'


@solver('m67_s6_which_rule')
def _which_rule(fn):
    return [_word_pick(which_rule(fn))]


@solver('m67_s6_second')
def _second(fn, a):
    return [_num(sympy.diff(read_value(fn), X, 2).subs(X, _q(a)))]


@typed_slip('k67.second_is_first', 'm67_s6_second')
def _slip_second(i):
    return [sympy.diff(read_value(i['fn']), X).subs(X, _q(i['a']))]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_derivative_applications
# ---------------------------------------------------------------------------------------------------------------------

def _monotone_set(i, want):
    d = sympy.diff(_poly(i), X)
    return ineq_set(d, '>=' if want == 'increases' else '<=')


@solver('m67_s6_monotone_f')
def _monotone_f(want_word, **i):
    return [set_pick(_monotone_set(i, want_word), f'where f {want_word}')]


@typed_slip('k67.monotone_sign_swapped', 'm67_s6_monotone_f')
def _slip_monotone(i):
    other = 'decreases' if i['want_word'] == 'increases' else 'increases'
    return [set_pick(_monotone_set(i, other), 'the other way')]


def _stationary(f):
    """[(x, 'maximum'|'minimum'|'neither')] from the sign of f′ just before and after each zero of f′."""
    d = sympy.diff(f, X)
    out = []
    for c in sorted({r for r in sympy.solve(d, X) if r.is_real}, key=float):
        lo, hi = d.subs(X, c - sympy.Rational(1, 100)), d.subs(X, c + sympy.Rational(1, 100))
        out.append((c, 'maximum' if lo > 0 > hi else 'minimum' if lo < 0 < hi else 'neither'))
    return out


@solver('m67_s6_extremum')
def _extremum(kind_word, form=None, V=None, **i):
    if form == 'k':                         # f = the recorded terms + k, with local extremum value V: find k
        f = _poly({**i, 'p0': 0})
        pts = [c for c, k in _stationary(f) if k == kind_word]
        if len(pts) != 1:
            raise core.Cannot('not one extremum of that kind')
        return [_num(_q(V) - f.subs(X, pts[0]))]
    f = _poly(i)
    pts = [c for c, k in _stationary(f) if k == kind_word]
    if len(pts) != 1:
        raise core.Cannot('not one extremum of that kind')
    return [_num(f.subs(X, pts[0]))]


@typed_slip('k67.extremum_x_not_value', 'm67_s6_extremum')
def _slip_extremum(i):
    if i.get('form') == 'k':
        return []
    return [c for c, k in _stationary(_poly(i)) if k == i['kind_word']]


@typed_slip('k67.extremum_k_other_point', 'm67_s6_extremum')
def _slip_extremum_k_other(i):
    if i.get('form') != 'k':
        return []
    f = _poly({**i, 'p0': 0})
    return [_num(_q(i['V']) - f.subs(X, c)) for c, k in _stationary(f) if k not in (i['kind_word'], 'neither')]


def nature_word(fn, c):
    f = read_value(fn)
    kinds = dict(_stationary(f))
    k = kinds.get(_q(c))
    if k is None:
        raise core.Cannot('not a stationary point')
    return {'maximum': 'A local maximum', 'minimum': 'A local minimum', 'neither': 'Neither a maximum nor a minimum'}[k]


@solver('m67_s6_nature')
def _nature(fn, c):
    return [_word_pick(nature_word(fn, c))]


@solver('m67_s6_inflexion')
def _inflexion(**i):
    f = _poly(i)
    d2 = sympy.diff(f, X, 2)
    xs = [r for r in sympy.solve(d2, X) if r.is_real and d2.subs(X, r - 1) * d2.subs(X, r + 1) < 0]
    if len(xs) != 1:
        raise core.Cannot('not one point of inflexion')
    return [tuple_pick([xs[0], f.subs(X, xs[0])], 'the point of inflexion')]


def from_fprime_answer(i):
    k, r, s = _q(i['k']), _q(i['r']), _q(i['s'])
    pts = _stationary(sympy.integrate(k * (X - r) * (X - s), X))
    want = [c for c, kind in pts if kind == i['ask_word']]
    return f'x = {want[0]}' if want else f'f has no local {i["ask_word"]}'


def option_x(text):
    from .latex import plain
    return core.norm_text(plain(str(text)).replace('\\', ''))


@solver('m67_s6_from_fprime')
def _from_fprime(**i):
    want = from_fprime_answer(i)
    return [core.Pick(lambda t, w=want: option_x(t) == core.norm_text(w), want)]


def _opt_fn(i):
    form = i['form']
    if form == 'fence':
        L = _q(i['L'])
        return X * (L - 2 * X), (0, L / 2)
    if form == 'product':
        S = _q(i['S'])
        return X * (S - X) ** 2, (0, S)
    a = _q(i['a'])
    return X * (a - 2 * X) ** 2, (0, a / 2)


def _best(i):
    f, (lo, hi) = _opt_fn(i)
    cands = [c for c, k in _stationary(f) if k == 'maximum' and lo < c < hi]
    if len(cands) != 1:
        raise core.Cannot('no single maximum inside the domain')
    return cands[0], f.subs(X, cands[0])


@solver('m67_s6_optimise')
def _optimise(**i):
    return [_num(_best(i)[1])]


@typed_slip('k67.extremum_x_not_value', 'm67_s6_optimise')
def _slip_optimise(i):
    return [_best(i)[0]]


def _motion(i, what):
    st = _poly(i)
    v, a = sympy.diff(st, X), sympy.diff(st, X, 2)
    if what == 'v':
        return v.subs(X, _q(i['t']))
    if what == 'a':
        return a.subs(X, _q(i['t']))
    if what == 's':
        return st.subs(X, _q(i['t']))
    if what == 'v_at':
        return v.subs(X, _q(i['t']))
    turns = [c for c, k in _stationary(st) if k != 'neither' and c > 0]
    if what == 'turn':
        return min(turns)
    return [r for r in sympy.solve(a, X)][0]


@solver('m67_s6_motion')
def _motion_solver(**i):
    return [_num(_motion(i, i['ask']))]


@typed_slip('k67.motion_position', 'm67_s6_motion')
def _slip_motion_pos(i):
    return [_motion(i, 's')] if i['ask'] == 'v' else []


@typed_slip('k67.second_is_first', 'm67_s6_motion')
def _slip_motion_first(i):
    return [_motion(i, 'v_at')] if i['ask'] == 'a' else []


@typed_slip('k67.motion_accel_zero', 'm67_s6_motion')
def _slip_motion_acc(i):
    return [_motion(i, 'acc0')] if i['ask'] == 'turn' else []


@solver('m67_s6_count')
def _count(K, r=None, s=None, M=None, m=None, form=None, **p):
    if form == 'formula':                       # the number of distinct real solutions of f(x) = K
        return [F(len(set(sympy.Poly(_poly(p) - _q(K), X).real_roots())))]
    M, m, K = fr(M), fr(m), fr(K)
    found = set()
    if K <= M:                                  # ]−∞, r]: from −∞ up to M
        found.add('r' if K == M else 'left')
    if m <= K <= M:                             # [r, s]: from M down to m
        found.add('r' if K == M else 's' if K == m else 'middle')
    if K >= m:                                  # [s, +∞[: from m up to +∞
        found.add('s' if K == m else 'right')
    return [F(len(found))]


@typed_slip('k67.count_turning_points', 'm67_s6_count')
def _slip_count_turning(i):
    if i.get('form') != 'formula':
        return []
    return [F(len({c for c in sympy.solve(sympy.diff(_poly(i), X), X) if c.is_real}))]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_exp_log
# ---------------------------------------------------------------------------------------------------------------------

_BASES = {'2': sympy.Integer(2), '3': sympy.Integer(3), 'e': sympy.E, '1/2': sympy.Rational(1, 2),
          '1/3': sympy.Rational(1, 3)}


def option_curve(text):
    from .latex import plain
    t = plain(str(text)).replace('\\', '')
    return read_value(t.split('=', 1)[1])


def exp_drawn(i):
    return _BASES[i['base']] ** X + _q(i['k'])


@solver('m67_s6_exp_graph')
def _exp_graph(base, k):
    target = exp_drawn({'base': base, 'k': k})

    def test(text):
        try:
            return same_function(option_curve(text), target)
        except (core.Cannot, TypeError, ValueError, ZeroDivisionError):
            return False
    return [core.Pick(test, 'the drawn function')]


def _ln_eq(i):
    form = i['form']
    if form == 'exp':
        return sympy.exp(_q(i['a']) * X) - _q(i['b'])
    if form == 'ln':
        return sympy.log(X - _q(i['a'])) - _q(i['b'])
    return _q(i['k']) * sympy.exp(_q(i['a']) * X) + _q(i['m']) - _q(i['n'])


@solver('m67_s6_ln_solve')
def _ln_solve(**i):
    sols = [s for s in sympy.solve(_ln_eq(i), X) if s.is_real]
    if len(sols) != 1:
        raise core.Cannot('not one real solution')
    return [value_pick(sols[0], 'x')]


@typed_slip('k67.ln_coefficient', 'm67_s6_ln_solve')
def _slip_ln_coef(i):
    if i['form'] == 'exp':
        return [_q(i['a']) * sympy.log(_q(i['b']))]
    if i['form'] == 'expk':
        return [_q(i['a']) * sympy.log((_q(i['n']) - _q(i['m'])) / _q(i['k']))]
    return []


@typed_slip('k67.ln_exp_swapped', 'm67_s6_ln_solve')
def _slip_ln_swap(i):
    return [_q(i['a']) + sympy.log(_q(i['b']))] if i['form'] == 'ln' and fr(i['b']) > 0 else []


@solver('m67_s6_log_value')
def _log_value(base, x):
    v = sympy.log(_q(x), int(base))
    return [_num(sympy.nsimplify(v))]


@typed_slip('k67.log_negative_power', 'm67_s6_log_value')
def _slip_log_neg(i):
    return [-sympy.nsimplify(sympy.log(_q(i['x']), int(i['base'])))]


@solver('m67_s6_log_laws')
def _log_laws(a, b, c, ka, kb, kc):
    v = _q(ka) * sympy.log(_q(a)) + _q(kb) * sympy.log(_q(b)) - _q(kc) * sympy.log(_q(c))
    return [value_pick(v, 'the single logarithm')]


@typed_slip('k67.log_power_times', 'm67_s6_log_laws')
def _slip_log_times(i):
    # k ln u read as ln(ku)
    return [sympy.log(_q(i['ka']) * _q(i['a'])) + sympy.log(_q(i['kb']) * _q(i['b']) if fr(i['kb']) != 1 else _q(i['b']))
            - sympy.log(_q(i['kc']) * _q(i['c']))]


def _log_roots(i):
    a, b, c = _q(i['a']), _q(i['b']), _q(i['c'])
    if i.get('form') == 'power':                # 2 ln(x + a) = ln(bx + c)
        return [r for r in sympy.solve((X + a) ** 2 - (b * X + c), X) if r.is_real], a, b
    return [r for r in sympy.solve((X + a) * (X + b) - c, X) if r.is_real], a, b


@solver('m67_s6_log_equation')
def _log_equation(a, b, c, form=None):
    roots, a, b = _log_roots({'a': a, 'b': b, 'c': c, 'form': form})
    if form == 'power':
        good = [r for r in roots if r + a > 0 and b * r + _q(c) > 0]
    else:
        good = [r for r in roots if r + a > 0 and r + b > 0]
    return [list_pick(good, 'the solutions in the domain')]


@typed_slip('k67.log_domain_reject', 'm67_s6_log_equation')
def _slip_log_domain(i):
    return [list_pick(_log_roots(i)[0], 'every root kept')]


@solver('m67_s6_explog_deriv')
def _explog_deriv(fn):
    return [function_pick(sympy.diff(read_value(fn), X), "f'(x)")]


@typed_slip('k67.chain_forgot_inner', 'm67_s6_explog_deriv')
def _slip_el_inner(i):
    return _forgot_inner(read_value(i['fn']))


@typed_slip('k67.product_rule_one_term', 'm67_s6_explog_deriv')
def _slip_el_product(i):
    f = read_value(i['fn'])
    parts = [p for p in sympy.Mul.make_args(f) if p.has(X)]
    if len(parts) != 2:
        return []
    return [function_pick(sympy.diff(parts[0], X) * sympy.diff(parts[1], X), "u'v'")]


@typed_slip('k67.quotient_rule_sign', 'm67_s6_explog_deriv')
def _slip_el_quotient(i):
    return [function_pick(-sympy.diff(read_value(i['fn']), X), 'the sign of the top')]


def _model_n(i, t):
    return _q(i['n0']) * sympy.exp(int(i['sign']) * _q(i['k']) * t)


@solver('m67_s6_exp_model')
def _exp_model(n0, k, sign, t=None, form=None, t1=None, t2=None):
    i = {'n0': n0, 'k': k, 'sign': sign}
    if form == 'change':
        return [approx(abs(_model_n(i, _q(t2)) - _model_n(i, _q(t1))), 1)]
    return [approx(_model_n(i, _q(t)), 1)]


@typed_slip('k67.model_sign_k', 'm67_s6_exp_model')
def _slip_exp_sign(i):
    if i.get('form') == 'change':
        return []
    return [_q(i['n0']) * sympy.exp(-int(i['sign']) * _q(i['k']) * _q(i['t']))]


@typed_slip('k67.model_time_difference', 'm67_s6_exp_model')
def _slip_exp_time_difference(i):
    if i.get('form') != 'change':
        return []
    return [abs(_model_n(i, _q(i['t2']) - _q(i['t1'])) - _q(i['n0']))]


@solver('m67_s6_find_k')
def _find_k(n0, n1, t1, decay):
    k = sympy.Symbol('k', positive=True)
    s = -1 if int(decay) else 1
    sols = sympy.solve(sympy.Eq(_q(n0) * sympy.exp(s * k * _q(t1)), _q(n1)), k)
    if len(sols) != 1:
        raise core.Cannot('no single k')
    return [value_pick(sols[0], 'k')]


@typed_slip('k67.find_k_no_ln', 'm67_s6_find_k')
def _slip_find_k(i):
    r = _q(i['n1']) / _q(i['n0'])
    return [(1 / r if int(i['decay']) else r) / _q(i['t1'])]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_exp_log_methods
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_s6_own_deriv')
def _own_deriv(form, c, a=None, m=None):
    y = _q(c) * sympy.exp(X)
    if form == 'slope':
        return [value_pick(sympy.diff(y, X).subs(X, _q(a)), 'the slope')]
    xs = sympy.solve(sympy.Eq(sympy.diff(y, X), _q(m)), X)
    return [value_pick([s for s in xs if s.is_real][0], 'x')]


@typed_slip('k67.slope_factor_missed', 'm67_s6_own_deriv')
def _slip_own(i):
    if i['form'] == 'slope':
        return [sympy.exp(_q(i['a']))]
    return [sympy.log(_q(i['m']))]


def _euler(h, a, short=0):
    y, x = F(1), F(0)
    h, a = fr(h), fr(a)
    while x < a - h * short:
        y = y + h * y
        x += h
    return y


@solver('m67_s6_euler')
def _euler_solver(h, a):
    return [approx(_q(_euler(h, a)), 4)]


@typed_slip('k67.euler_one_step_short', 'm67_s6_euler')
def _slip_euler(i):
    return [_q(_euler(i['h'], i['a'], short=1))]


def _newton(i, plus=False):
    f = read_value(i['fn'])
    d = sympy.diff(f, X)
    x = _q(i['x0'])
    for _ in range(int(i['steps'])):
        x = x + f.subs(X, x) / d.subs(X, x) if plus else x - f.subs(X, x) / d.subs(X, x)
    return x


@solver('m67_s6_newton')
def _newton_solver(fn, x0, steps):
    return [approx(_newton({'fn': fn, 'x0': x0, 'steps': steps}), 4)]


@typed_slip('k67.newton_plus', 'm67_s6_newton')
def _slip_newton(i):
    return [_newton(i, plus=True)]


def _growth(i):
    f = read_value(i['fn'])
    end = i['end']
    if end == '0+':
        return sympy.limit(f, X, 0, dir='+')
    return sympy.limit(f, X, OO if end == '+oo' else -OO)


@solver('m67_s6_growth_limit')
def _growth_limit(fn, end):
    return [lim_atom(_growth({'fn': fn, 'end': end}))]


@typed_slip('k67.power_beats_exp', 'm67_s6_growth_limit')
@typed_slip('k67.ln_beats_power', 'm67_s6_growth_limit')
def _slip_growth(i):
    # the wrong function taken as the winner: 0 and ±∞ swapped (a finite non-zero limit has no such slip)
    v = _growth(i)
    f = read_value(i['fn'])
    if v == 0:
        sign = sympy.sign(f.subs(X, 2 if i['end'] != '0+' else sympy.Rational(1, 2)))
        return [infinite_pick(1), infinite_pick(-1)] if sign else []
    zero = value_pick(sympy.Integer(0), '0')
    if v in (OO, -OO):
        return [zero, infinite_pick(-1 if v == OO else 1)]
    return [zero, infinite_pick(1), infinite_pick(-1)]


def _el_extremum(i):
    f = read_value(i['fn'])
    pts = [(c, k) for c, k in _stationary(f) if c > 0 and k == i['kind_word']]
    if len(pts) != 1:
        raise core.Cannot('not one extremum')
    return pts[0][0], f.subs(X, pts[0][0])


@solver('m67_s6_extremum_el')
def _extremum_el(fn, kind_word):
    return [value_pick(_el_extremum({'fn': fn, 'kind_word': kind_word})[1], 'the extreme value')]


@typed_slip('k67.extremum_x_not_value', 'm67_s6_extremum_el')
def _slip_extremum_el(i):
    return [_el_extremum(i)[0]]


def _model_el(i):
    if i['form'] == 'drug':
        c = _q(i['a']) * X * sympy.exp(-_q(i['b']) * X)
        tmax = [t for t, k in _stationary(c) if k == 'maximum'][0]
        return c.subs(X, tmax), tmax
    t = sympy.Symbol('t', positive=True)
    T = _q(i['R']) + _q(i['D']) * sympy.exp(-_q(i['k']) * t)
    sols = sympy.solve(sympy.Eq(T, _q(i['V'])), t)
    return sols[0], None


@solver('m67_s6_model_el')
def _model_el_solver(**i):
    return [approx(_model_el(i)[0], 2)]


@typed_slip('k67.extremum_x_not_value', 'm67_s6_model_el')
def _slip_model_x(i):
    return [_model_el(i)[1]] if i['form'] == 'drug' else []


@typed_slip('k67.model_room_temp_missed', 'm67_s6_model_el')
def _slip_model_room(i):
    # the room temperature left out: D·e^(−kt) = V
    if i['form'] != 'cool':
        return []
    return [sympy.log(_q(i['D']) / _q(i['V'])) / _q(i['k'])]


_ = (exact, re)


# =====================================================================================================================
# Phase 4b: the second wave
# =====================================================================================================================

def _cont_pieces(i):
    a = _q(i['a'])
    k = sympy.Symbol('k')
    if i['form'] == 'lin_sq':
        left, right = _q(i['p']) * X + _q(i['q']), X ** 2 + k
        return k, sympy.limit(left, X, a, '-'), right.subs(X, a)
    top = X ** 2 + _q(i['m']) * X + _q(i['n'])
    return k, sympy.limit(top / (X - a), X, a), k


@solver('m67_s6_continuity')
def _continuity(**i):
    k, lhs, rhs = _cont_pieces(i)
    sol = sympy.solve(sympy.Eq(lhs, rhs), k)
    if len(sol) != 1:
        raise core.Cannot('no single k')
    return [_num(sol[0])]


@typed_slip('k67.continuity_one_piece', 'm67_s6_continuity')
def _slip_cont_one(i):
    return [_q(i['p']) * _q(i['a']) + _q(i['q'])] if i['form'] == 'lin_sq' else []


@typed_slip('k67.continuity_zero_over_zero', 'm67_s6_continuity')
def _slip_cont_zero(i):
    return [F(0)] if i['form'] == 'hole' else []


@solver('m67_s6_value')
def _value(fn, a):
    return [_num(sympy.diff(read_value(fn), X).subs(X, _q(a)))]


@typed_slip('k67.value_f_not_fprime', 'm67_s6_value')
def _slip_value_f(i):
    v = read_value(i['fn']).subs(X, _q(i['a']))
    return [_num(v)] if sympy.nsimplify(v).is_Rational else []


def _given_slope(i):
    if i['form'] == 'quad':
        f = _q(i['a']) * X ** 2 + _q(i['b']) * X + _q(i['c'])
    else:
        f = X ** 3 + _q(i['p']) * X + _q(i['c'])
    xs = [x for x in sympy.solve(sympy.Eq(sympy.diff(f, X), _q(i['m'])), X) if x.is_real]
    if i['form'] == 'cubic':
        xs = [x for x in xs if x > 0]
    if len(xs) != 1:
        raise core.Cannot(f'{len(xs)} points')
    return f, xs[0]


@solver('m67_s6_given_slope')
def _given_slope_solver(**i):
    f, x0 = _given_slope(i)
    return [tuple_pick((x0, f.subs(X, x0)), 'the point')]


@typed_slip('k67.slope_as_y', 'm67_s6_given_slope')
def _slip_slope_as_y(i):
    f, x0 = _given_slope(i)
    return [tuple_pick((x0, _q(i['m'])), '(x, slope)')]


@solver('m67_s6_combined_rules')
def _combined_rules(form, fn, **_):
    return [function_pick(sympy.diff(read_value(fn), X), "f′(x)")]


@typed_slip('k67.chain_forgot_inner', 'm67_s6_combined_rules')
def _slip_combined_inner(i):
    form, a = i['form'], _q(i['a'])
    if form == 'x_pow':
        b, n = _q(i['b']), int(i['n'])
        return [function_pick((a * X + b) ** n + n * X * (a * X + b) ** (n - 1), 'without the inner derivative')]
    if form == 'x2_sin':
        return [function_pick(2 * X * sympy.sin(a * X) + X ** 2 * sympy.cos(a * X), 'without the inner derivative')]
    if form == 'x_root':
        r = sympy.sqrt(a * X + _q(i['b']))
        return [function_pick(r + X / (2 * r), 'without the inner derivative')]
    return []


@typed_slip('k67.quotient_rule_sign', 'm67_s6_combined_rules')
def _slip_combined_quotient(i):
    if i['form'] != 'sin_over_x':
        return []
    a = _q(i['a'])
    u, v = sympy.sin(a * X), X
    return [function_pick((u * sympy.diff(v, X) - sympy.diff(u, X) * v) / v ** 2, "(uv′ − u′v)/v²")]


def _slope_parts(i):
    form = i['form']
    if form == 'product':
        u, v = X + _q(i['q']), _q(i['p']) * X ** 2 + _q(i['r'])
        return u * v, u, v
    if form == 'quotient':
        u, v = _q(i['p']) * X + _q(i['q']), X + _q(i['r'])
        return u / v, u, v
    u = _q(i['p']) * X + _q(i['q'])
    return u ** int(i['n']), u, None


@solver('m67_s6_slope_value')
def _slope_value(**i):
    f, _, _ = _slope_parts(i)
    return [_num(sympy.diff(f, X).subs(X, _q(i['a'])))]


@typed_slip('k67.product_rule_one_term', 'm67_s6_slope_value')
def _slip_slope_product(i):
    if i['form'] != 'product':
        return []
    _, u, v = _slope_parts(i)
    return [_num((sympy.diff(u, X) * sympy.diff(v, X)).subs(X, _q(i['a'])))]


@typed_slip('k67.quotient_rule_sign', 'm67_s6_slope_value')
def _slip_slope_quotient(i):
    if i['form'] != 'quotient':
        return []
    _, u, v = _slope_parts(i)
    return [_num(((u * sympy.diff(v, X) - sympy.diff(u, X) * v) / v ** 2).subs(X, _q(i['a'])))]


@typed_slip('k67.chain_forgot_inner', 'm67_s6_slope_value')
def _slip_slope_chain(i):
    if i['form'] != 'chain':
        return []
    _, u, _ = _slope_parts(i)
    n = int(i['n'])
    return [_num((n * u ** (n - 1)).subs(X, _q(i['a'])))]


def _convex_f(i):
    names = ('p4', 'p3', 'p2', 'p1', 'p0') if 'p4' in i else ('p3', 'p2', 'p1', 'p0')
    return _poly(i, names)


@solver('m67_s6_convex')
def _convex(**i):
    return [set_pick(ineq_set(sympy.diff(_convex_f(i), X, 2), '>'), "f″(x) > 0")]


@typed_slip('k67.convex_concave_swapped', 'm67_s6_convex')
def _slip_convex(i):
    return [set_pick(ineq_set(sympy.diff(_convex_f(i), X, 2), '<'), "f″(x) < 0")]


_TWO = {'x2y': ((1, 1), 2, 1), 'xy_2': ((1, 2), 1, 1), 'xy_23': ((2, 3), 1, 1), 'x3y': ((1, 1), 3, 1)}


def _two_best(form, S):
    (cx, cy), px, py = _TWO[form]
    S = _q(S)
    y = (S - cx * X) / cy
    P = X ** px * y ** py
    lo, hi = sympy.Integer(0), S / cx                        # x > 0 and y > 0
    crit = [c for c in sympy.solve(sympy.diff(P, X), X) if c.is_real and lo < c < hi]
    if not crit:
        raise core.Cannot('no turning point inside')
    best = max(crit, key=lambda c: P.subs(X, c))
    return best, P.subs(X, best)


@solver('m67_s6_optimise_two')
def _optimise_two(form, S):
    return [_num(_two_best(form, S)[1])]


@typed_slip('k67.extremum_x_not_value', 'm67_s6_optimise_two')
def _slip_two_x(i):
    return [_num(_two_best(i['form'], i['S'])[0])]


def _when_parts(i):
    k = sympy.nsimplify(i['k']) * int(i['sign'])
    return sympy.Rational(int(i['target']), int(i['n0'])), k


@solver('m67_s6_when')
def _when(n0, k, sign, target):
    t = sympy.Symbol('t', real=True)
    sol = sympy.solve(sympy.Eq(_q(n0) * sympy.exp(sympy.nsimplify(k) * int(sign) * t), _q(target)), t)
    if len(sol) != 1:
        raise core.Cannot('no single time')
    return [approx_sf(sol[0], 3)]


@typed_slip('k67.when_no_ln', 'm67_s6_when')
def _slip_when_no_ln(i):
    r, k = _when_parts(i)
    return [r / k]


@typed_slip('k67.when_log10', 'm67_s6_when')
def _slip_when_log10(i):
    r, k = _when_parts(i)
    return [sympy.log(r, 10) / k]


def _exp_ineq_set(i, flip=False, no_domain=False):
    a, b, c, rel = _q(i['a']), _q(i['b']), _q(i['c']), i['rel']
    if flip:
        rel = {'>': '<', '<': '>', '>=': '<=', '<=': '>='}[rel]
    ops = {'>': sympy.Gt, '<': sympy.Lt, '>=': sympy.Ge, '<=': sympy.Le}
    if i['form'] == 'exp':
        if flip:                                              # the sign kept when dividing by a negative a
            bound = (sympy.log(c) - b) / a
            return sympy.solveset(ops[rel](-X, -bound), X, sympy.Reals)
        return sympy.solveset(ops[rel](sympy.exp(a * X + b), c), X, sympy.Reals)
    body = sympy.solveset(ops[rel](a * X + b, sympy.exp(c)), X, sympy.Reals)
    if no_domain:
        return body
    return sympy.Intersection(body, sympy.solveset(a * X + b > 0, X, sympy.Reals))


@solver('m67_s6_exp_ineq')
def _exp_ineq(**i):
    return [set_pick(_exp_ineq_set(i), 'the solution set')]


@typed_slip('k67.ineq_not_flipped', 'm67_s6_exp_ineq')
def _slip_ineq_flip(i):
    return [set_pick(_exp_ineq_set(i, flip=True), 'the sign not turned')] if i['form'] == 'exp' and _q(i['a']) < 0 \
        else []


@typed_slip('k67.ineq_domain_forgotten', 'm67_s6_exp_ineq')
def _slip_ineq_domain(i):
    return [set_pick(_exp_ineq_set(i, no_domain=True), 'without the domain')] if i['form'] == 'ln' else []


def _ln_domain_f(i):
    form = i['form']
    if form == 'ln_over':
        return sympy.log(X - _q(i['h'])) / (X - _q(i['c']))
    if form == 'ln_frac':
        return sympy.log((X - _q(i['top'])) / (X - _q(i['bot'])))
    return 1 / sympy.log(X - _q(i['h']))


def _ln_domain(f):
    """Where f is defined: every ln argument > 0 and every bottom ≠ 0 (worked out here, not by SymPy's domain)."""
    dom = sympy.Reals
    for lg in f.atoms(sympy.log):
        dom = sympy.Intersection(dom, ineq_set(sympy.together(lg.args[0]), '>'))
    num, den = sympy.fraction(sympy.together(f))
    for z in sympy.solve(den, X):
        dom = sympy.Complement(dom, sympy.FiniteSet(z))
    return sympy.simplify(dom)


@solver('m67_s6_ln_domain')
def _ln_domain_solver(**i):
    return [set_pick(_ln_domain(_ln_domain_f(i)), 'the domain')]


@typed_slip('k67.domain_pole_kept', 'm67_s6_ln_domain')
def _slip_ln_pole(i):
    return [set_pick(sympy.Interval.open(_q(i['h']), OO), 'the ln condition only')] if i['form'] == 'ln_over' else []


@typed_slip('k67.domain_ln_closed', 'm67_s6_ln_domain')
def _slip_ln_closed(i):
    if i['form'] != 'ln_over':
        return []
    return [set_pick(sympy.Union(_ln_domain(_ln_domain_f(i)), sympy.FiniteSet(_q(i['h']))), 'with x = h')]


@typed_slip('k67.sign_reversed', 'm67_s6_ln_domain')
def _slip_ln_sign(i):
    if i['form'] != 'ln_frac':
        return []
    return [set_pick(ineq_set((X - _q(i['top'])) / (X - _q(i['bot'])), '<'), 'the fraction negative')]


@typed_slip('k67.domain_ln_zero_kept', 'm67_s6_ln_domain')
def _slip_ln_zero(i):
    return [set_pick(sympy.Interval.open(_q(i['h']), OO), 'ln = 0 kept')] if i['form'] == 'recip_ln' else []


def _euler_estimate(a, h):
    a, h = _q(a), sympy.nsimplify(h)
    n = a / h
    if not n.is_Integer:
        raise core.Cannot('a is not a whole number of steps')
    return (1 + h) ** int(n)


@solver('m67_s6_euler_error')
def _euler_error(a, h1, h2, which):
    h = h1 if which == 'h1' else h2
    return [approx_sf(sympy.exp(_q(a)) - _euler_estimate(a, h), 3)]


@typed_slip('k67.euler_error_other_h', 'm67_s6_euler_error')
def _slip_euler_other(i):
    h = i['h2'] if i['which'] == 'h1' else i['h1']
    return [sympy.exp(_q(i['a'])) - _euler_estimate(i['a'], h)]


@typed_slip('k67.euler_estimate_not_error', 'm67_s6_euler_error')
def _slip_euler_estimate(i):
    return [_euler_estimate(i['a'], i['h1'] if i['which'] == 'h1' else i['h2'])]
