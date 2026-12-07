"""Solvers for the S6 5P function kinds (domain and range, properties, combining, inverses, transformations, rational
functions), from the recorded inputs only.

See ``solvers_eursc_maths67`` for the rules and the atoms. Every function here is written from the maths and imports
nothing from the generators. Inequalities are solved with a sign table built here (test values between the critical
points), domains with SymPy's ``continuous_domain`` and ranges with ``function_range``.
"""
from __future__ import annotations

import re
from fractions import Fraction

import sympy

from . import core
from .registry import fr, solver
from .solvers_eursc_maths67 import (
    X, function_pick, list_pick, read_value, same, same_function, set_pick, tuple_pick, typed_slip,
)

F = Fraction
OO = sympy.oo


def _q(x):
    x = fr(x)
    return sympy.Rational(x.numerator, x.denominator)


def domain_of(f):
    from sympy.calculus.util import continuous_domain
    return continuous_domain(f, X, sympy.Reals)


def range_of(f):
    from sympy.calculus.util import function_range
    return function_range(f, X, domain_of(f))


def _crit(expr):
    """The real zeros of the top and of the bottom of a rational expression."""
    num, den = sympy.fraction(sympy.together(expr))
    tops = sorted({r for r in sympy.Poly(num, X).real_roots()}, key=float) if num.has(X) else []
    bots = sorted({r for r in sympy.Poly(den, X).real_roots()}, key=float) if den.has(X) else []
    return tops, bots


def ineq_set(expr, rel):
    """{x : expr rel 0} for a rational expression, from a sign table: a test value in each part, the zeros of the top
    added for ≥ and ≤, the zeros of the bottom never."""
    tops, bots = _crit(expr)
    pts = sorted(set(tops) | set(bots), key=float)
    edges = [-OO] + pts + [OO]
    out = sympy.EmptySet
    want = 1 if rel in ('>', '>=') else -1
    for lo, hi in zip(edges, edges[1:]):
        probe = hi - 1 if lo == -OO else lo + 1 if hi == OO else (lo + hi) / 2
        if lo == -OO and hi == OO:
            probe = 0
        v = expr.subs(X, probe)
        if sympy.sign(v) == want:
            out = sympy.Union(out, sympy.Interval.open(lo, hi))
    if rel in ('>=', '<='):
        out = sympy.Union(out, sympy.FiniteSet(*[t for t in tops if t not in bots]))
    return sympy.simplify(out) if out != sympy.EmptySet else out


_FLIP = {'>': '<', '<': '>', '>=': '<=', '<=': '>='}


def _option_body(text):
    """The right side of 'f(x) = ...' in an option, as plain text for the reader."""
    from .latex import plain
    t = plain(str(text)).replace('\\', '')
    return t.split('=', 1)[1] if '=' in t else t


# ---------------------------------------------------------------------------------------------------------------------
# 5p_functions_domain_range
# ---------------------------------------------------------------------------------------------------------------------

_PAIR = re.compile(r'\((-?\d+),\s*(-?\d+)\)')
_Y = sympy.Symbol('y', real=True)


def relation_kind(text):
    """'function', 'x_twice' (a list with one x and two y) or 'two_y' (an equation with an x giving two y)."""
    from .latex import plain
    t = plain(str(text)).replace('\\', '')
    pairs = _PAIR.findall(t)
    if pairs and '=' not in t:
        seen = {}
        for a, b in pairs:
            if a in seen and seen[a] != b:
                return 'x_twice'
            seen[a] = b
        return 'function'
    lhs, rhs = t.split('=', 1)
    e = read_value(lhs) - read_value(rhs)
    e = e.subs(sympy.Symbol('x', real=True), X).subs(sympy.Symbol('y', real=True), _Y)
    for x0 in (-5, -3, -2, -1, 0, 1, 2, 3, 5, 7, 10):
        try:
            sols = {s for s in sympy.solve(e.subs(X, x0), _Y) if s.is_real}
        except Exception:  # noqa: BLE001 - a value of x outside the domain
            continue
        if len(sols) > 1:
            return 'two_y'
    return 'function'


def graph_relation(text, i):
    """The recorded equation of the graph an option 'Graph n' names (None for any other option)."""
    m = re.search(r'Graph\s*(\d)', str(text))
    return i.get(f'g{m.group(1)}') if m else None


@solver('m67_s6_is_function')
def _is_function(level, form=None, **g):
    if form == 'graph':
        def test(t):
            rel = graph_relation(t, g)
            return rel is not None and relation_kind(rel) == 'function'
        return [core.Pick(test, 'the graph that every vertical line meets at most once')]
    return [core.Pick(lambda t: relation_kind(t) == 'function', 'the option that is a function')]


def _evaluate(i, slip=False):
    a = fr(i['a'])
    if i['form'] == 'quad':
        sq = -a * a if slip else a * a
        return fr(i['p']) * sq + fr(i['q']) * a + fr(i['r'])
    return (fr(i['p']) * a + fr(i['q'])) / (fr(i['r']) * a + fr(i['t']))


@solver('m67_s6_evaluate')
def _evaluate_solver(**i):
    return [_evaluate(i)]


@typed_slip('k67.square_negative', 'm67_s6_evaluate')
def _slip_square_negative(i):
    return [_evaluate(i, True)] if i['form'] == 'quad' and fr(i['a']) < 0 else []


def _graph_fn(i):
    if i['form'] == 'line':
        return lambda x: fr(i['m']) * x + fr(i['c'])
    return lambda x: fr(i['a']) * (x - fr(i['h'])) ** 2 + fr(i['k'])


def _graph_sets(i):
    x1, x2, c1, c2 = fr(i['x1']), fr(i['x2']), bool(int(i['c1'])), bool(int(i['c2']))
    dom = sympy.Interval(_q(x1), _q(x2), not c1, not c2)
    f = _graph_fn(i)
    cand = [(f(x1), c1), (f(x2), c2)]
    if i['form'] == 'quad' and x1 < fr(i['h']) < x2:
        cand.append((fr(i['k']), True))
    lo, hi = min(v for v, _ in cand), max(v for v, _ in cand)
    rng = sympy.Interval(_q(lo), _q(hi), not any(c for v, c in cand if v == lo), not any(c for v, c in cand if v == hi))
    return dom, rng


@solver('m67_s6_domain_graph')
def _domain_graph(**i):
    dom, rng = _graph_sets(i)
    return [set_pick(dom if i['ask'] == 'domain' else rng, i['ask'])]


@typed_slip('k67.range_domain_swapped', 'm67_s6_domain_graph')
@typed_slip('k67.domain_range_swapped', 'm67_s6_domain_graph')
def _slip_graph_swapped(i):
    dom, rng = _graph_sets(i)
    return [set_pick(rng if i['ask'] == 'domain' else dom, 'the other set')]


@typed_slip('k67.open_end_closed', 'm67_s6_domain_graph')
def _slip_graph_closed(i):
    dom, rng = _graph_sets(i)
    s = dom if i['ask'] == 'domain' else rng
    return [set_pick(sympy.Interval(s.start, s.end, False, s.right_open), 'left end closed'),
            set_pick(sympy.Interval(s.start, s.end, s.left_open, False), 'right end closed')]


def _formula(i):
    a = _q(i['a'])
    form = i['form']
    if form == 'root':
        return sympy.sqrt(a * X + _q(i['b']))
    if form == 'root_quot':
        return sympy.sqrt(X + a) / (X - _q(i['b']))
    if form == 'inv_root':
        return 1 / sympy.sqrt(a * X + _q(i['b']))
    return sympy.sqrt(X + a) / (X ** 2 - _q(i['k']) ** 2)


@solver('m67_s6_domain_formula')
def _domain_formula(**i):
    return [set_pick(domain_of(_formula(i)), 'the domain')]


def _end(s):
    return s.inf if s.inf != -OO else s.sup


@typed_slip('k67.domain_root_closed', 'm67_s6_domain_formula')
def _slip_domain_root(i):
    d = domain_of(_formula(i))
    return [set_pick(d - sympy.FiniteSet(_end(d)), 'the end left out')]


@typed_slip('k67.domain_closed', 'm67_s6_domain_formula')
def _slip_domain_closed(i):
    d = domain_of(_formula(i))
    return [set_pick(d + sympy.FiniteSet(_end(d)), 'the end included')]


@typed_slip('k67.domain_pole_kept', 'm67_s6_domain_formula')
def _slip_domain_pole(i):
    return [set_pick(domain_of(sympy.sqrt(X + _q(i['a']))), 'the root condition only')]


def _range_fn(i):
    form = i['form']
    if form == 'vertex':
        return fr(i['a']) * (X - _q(i['h'])) ** 2 + _q(i['k'])
    if form in ('expanded', 'expanded2'):
        return _q(i['p2']) * X ** 2 + _q(i['p1']) * X + _q(i['p0'])
    if form == 'root':
        return sympy.sqrt(X - _q(i['a'])) + _q(i['b'])
    return _q(i['m']) / (X - _q(i['h'])) + _q(i['v'])


@solver('m67_s6_range_formula')
def _range_formula(**i):
    return [set_pick(range_of(_range_fn(i)), 'the range')]


@typed_slip('k67.range_parabola_direction', 'm67_s6_range_formula')
def _slip_range_direction(i):
    r = range_of(_range_fn(i))
    top = r.inf if r.sup == OO else r.sup
    return [set_pick(sympy.Interval(-OO, top) if r.sup == OO else sympy.Interval(top, OO), 'the other side')]


@typed_slip('k67.range_vertex_x', 'm67_s6_range_formula')
def _slip_range_vertex_x(i):
    f = _range_fn(i)
    hx = sympy.solve(sympy.diff(f, X), X)[0]
    r = range_of(f)
    return [set_pick(sympy.Interval(hx, OO) if r.sup == OO else sympy.Interval(-OO, hx), 'the x of the vertex')]


@typed_slip('k67.range_forgot_shift', 'm67_s6_range_formula')
def _slip_range_shift(i):
    return [set_pick(sympy.Interval(0, OO), 'the range of the root alone')]


@typed_slip('k67.range_asymptote_x', 'm67_s6_range_formula')
def _slip_range_asym_x(i):
    h = _q(i['h'])
    return [set_pick(sympy.Union(sympy.Interval.open(-OO, h), sympy.Interval.open(h, OO)), 'all but h')]


def _model_conds(i):
    """Each length as (coefficient of x, constant): every one must be positive."""
    form = i['form']
    if form == 'rect':
        return [(1, 0), (-1, F(fr(i['P']), 2))]
    if form == 'fence':
        return [(1, 0), (-2, fr(i['L']))]
    return [(1, 0), (-2, fr(i['a'])), (-2, fr(i['b']))]


def _solve_positive(conds):
    lo, hi = -OO, OO
    for c, k in conds:
        bound = _q(F(-k, c) if not isinstance(k, F) else -k / c)
        if c > 0:
            lo = bound if lo == -OO else max(lo, bound)
        else:
            hi = bound if hi == OO else min(hi, bound)
    return lo, hi


@solver('m67_s6_model_domain')
def _model_domain(**i):
    lo, hi = _solve_positive(_model_conds(i))
    return [set_pick(sympy.Interval.open(lo, hi), 'the domain in context')]


@typed_slip('k67.model_end_included', 'm67_s6_model_domain')
def _slip_model_closed(i):
    lo, hi = _solve_positive(_model_conds(i))
    return [set_pick(sympy.Interval(lo, hi), 'closed')]


@typed_slip('k67.model_both_sides', 'm67_s6_model_domain')
def _slip_model_sides(i):
    if i['form'] != 'box':
        return []
    return [set_pick(sympy.Interval.open(0, _q(max(fr(i['a']), fr(i['b']))) / 2), 'the larger side')]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_function_properties
# ---------------------------------------------------------------------------------------------------------------------

def _zeros_fn(i, single=False):
    f = fr(i['lead'])
    for n in range(3):
        if f'r{n}' in i:
            f = f * (X - _q(i[f'r{n}'])) ** (1 if single else int(i[f'm{n}']))
    return f


@solver('m67_s6_zeros_sign')
def _zeros_sign(**i):
    return [set_pick(ineq_set(_zeros_fn(i), i['rel']), 'where f has the sign asked')]


@typed_slip('k67.sign_reversed', 'm67_s6_zeros_sign')
def _slip_zeros_reversed(i):
    return [set_pick(ineq_set(_zeros_fn(i), _FLIP[i['rel']]), 'the other sign')]


@typed_slip('k67.square_sign_change', 'm67_s6_zeros_sign')
def _slip_zeros_square(i):
    return [set_pick(ineq_set(_zeros_fn(i, single=True), i['rel']), 'the square read as a single factor')]


def _table_fn(i):
    form = i['form']
    if form == 'prod':
        return (_q(i['p']) * X + _q(i['q'])) * (X + _q(i['r']))
    if form == 'quad':
        return X ** 2 + _q(i['b']) * X + _q(i['c'])
    if form == 'quot':
        return (X - _q(i['a'])) / (X - _q(i['b']))
    return (X - _q(i['a'])) * (X - _q(i['b'])) / (X - _q(i['c']))


@solver('m67_s6_sign_table')
def _sign_table(**i):
    return [set_pick(ineq_set(_table_fn(i), i['rel']), 'the solution')]


@typed_slip('k67.sign_reversed', 'm67_s6_sign_table')
def _slip_table_reversed(i):
    return [set_pick(ineq_set(_table_fn(i), _FLIP[i['rel']]), 'the other sign')]


@typed_slip('k67.sign_pole_included', 'm67_s6_sign_table')
def _slip_table_pole(i):
    f = _table_fn(i)
    _, bots = _crit(f)
    return [set_pick(sympy.Union(ineq_set(f, i['rel']), sympy.FiniteSet(*bots)), 'with the pole')]


def parity6(fn, lo=None, hi=None):
    """'Even', 'Odd' or 'Neither' for f on [lo, hi] (all of ℝ when no interval is given)."""
    if lo is not None and fr(lo) != -fr(hi):
        return 'Neither'
    f = read_value(fn)
    g = f.subs(X, -X)
    if same_function(g, f):
        return 'Even'
    if same_function(g, -f):
        return 'Odd'
    return 'Neither'


def _word_pick(want):
    return core.Pick(lambda t, w=want: core.norm_text(t) == core.norm_text(w), want)


@solver('m67_s6_parity')
def _parity(fn, lo=None, hi=None):
    return [_word_pick(parity6(fn, lo, hi))]


def _period_of(i, base=None):
    a = abs(fr(i['a']))
    if base is None:
        base = F(1) if i['fn'] == 'tan' else F(2)
    return base / a


def smallest_period(f, steps=60, most=24):
    """The smallest T > 0, a multiple of π/steps up to most·π, with f(x + T) = f(x) at test points: the period by its
    definition (SymPy's ``periodicity`` gives 2π for cos(−2x) and 6π for sin(2x/3 + 1) at times)."""
    import math
    g = sympy.lambdify(X, f, 'math')
    xs = [0.37, 1.1, 2.9, -1.7, 4.3, -3.05]
    for k in range(1, most * steps + 1):
        T = k * math.pi / steps
        if all(abs(g(x + T) - g(x)) < 1e-9 * max(1.0, abs(g(x))) for x in xs):
            return F(k, steps)
    raise core.Cannot('no period found')


@solver('m67_s6_period')
def _period(fn, a, lam, b, c):
    f = {'sin': sympy.sin, 'cos': sympy.cos, 'tan': sympy.tan}[fn](_q(a) * X + _q(b)) * _q(lam) + _q(c)
    return [smallest_period(f)]


@typed_slip('k67.period_lambda', 'm67_s6_period')
def _slip_period_lambda(i):
    return [(F(1) if i['fn'] == 'tan' else F(2)) / abs(fr(i['lam']))]


@typed_slip('k67.period_tan_2pi', 'm67_s6_period')
def _slip_period_tan(i):
    return [F(2) / abs(fr(i['a']))] if i['fn'] == 'tan' else []


@typed_slip('k67.period_times', 'm67_s6_period')
def _slip_period_times(i):
    return [F(2) * abs(fr(i['a']))] if i['fn'] != 'tan' else []


_REP = {'even': X ** 2 + 1, 'odd': X ** 3}


def combine_parity(i):
    if i['form'] == 'concrete':
        return parity6(i['fn'])
    f, g = _REP[i['pf_word']], _REP[i['pg_word']]
    h = {'prod': f * g, 'quot': f / g, 'sum': f + g}[i['op']]
    hg = h.subs(X, -X)
    if same_function(hg, h):
        return 'Even'
    if same_function(hg, -h):
        return 'Odd'
    return 'Neither'


@solver('m67_s6_combine_parity')
def _combine_parity(**i):
    return [_word_pick(combine_parity(i))]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_combining_functions
# ---------------------------------------------------------------------------------------------------------------------

def _ops(i):
    a = _q(i['a'])
    f = sympy.sqrt(X - a)
    g = sympy.sqrt(_q(i['b']) - X) if i['op'] != 'quot2' else X ** 2 - _q(i['k']) ** 2
    return f, g


@solver('m67_s6_operations')
def _operations(op, a, b=None, k=None):
    i = {'op': op, 'a': a, 'b': b, 'k': k}
    f, g = _ops(i)
    h = {'sum': f + g, 'prod': f * g, 'quot': f / g, 'quot_r': g / f, 'quot2': f / g}[op]
    return [set_pick(domain_of(h), 'the domain')]


@typed_slip('k67.domain_union', 'm67_s6_operations')
def _slip_ops_union(i):
    f, g = _ops(i)
    return [set_pick(sympy.Union(domain_of(f), domain_of(g)), 'the union')]


@typed_slip('k67.domain_pole_kept', 'm67_s6_operations')
def _slip_ops_pole(i):
    f, g = _ops(i)
    return [set_pick(sympy.Intersection(domain_of(f), domain_of(g)), 'the overlap only')]


def _fg(i):
    return read_value(i['f_fn']), read_value(i['g_fn'])


@solver('m67_s6_compose')
def _compose(f_fn, g_fn, order):
    f, g = _fg({'f_fn': f_fn, 'g_fn': g_fn})
    return [function_pick(f.subs(X, g) if order == 'fg' else g.subs(X, f), 'the composite')]


@typed_slip('k67.compose_order', 'm67_s6_compose')
def _slip_compose_order(i):
    f, g = _fg(i)
    return [function_pick(g.subs(X, f) if i['order'] == 'fg' else f.subs(X, g), 'the other order')]


@typed_slip('k67.compose_product', 'm67_s6_compose')
def _slip_compose_product(i):
    f, g = _fg(i)
    return [function_pick(f * g, 'the product')]


def _comp_pair(i):
    form = i['form']
    if form == 'root_lin':
        return sympy.sqrt(X), _q(i['a']) - _q(i['b']) * X
    if form == 'inv_quad':
        return 1 / X, X ** 2 - _q(i['k']) ** 2
    if form == 'root_quot':
        return sympy.sqrt(X), (X - _q(i['a'])) / (X - _q(i['b']))
    return 1 / (X - _q(i['c'])), sympy.sqrt(X)


@solver('m67_s6_comp_domain')
def _comp_domain(**i):
    f, g = _comp_pair(i)
    return [set_pick(domain_of(f.subs(X, g)), 'the domain of f∘g')]


@typed_slip('k67.comp_domain_inner_only', 'm67_s6_comp_domain')
def _slip_comp_inner(i):
    return [set_pick(domain_of(_comp_pair(i)[1]), 'the domain of g')]


def decompose_pair(text):
    """(g, f) read from an option 'g(x) = …, f(x) = …'."""
    from .latex import plain
    t = plain(str(text)).replace('\\', '')
    m = re.match(r'\s*g\(x\)\s*=\s*(.*?)\s*,\s*f\(x\)\s*=\s*(.*)$', t)
    if not m:
        raise core.Cannot(f'not a pair: {t!r}')
    return read_value(m.group(1)), read_value(m.group(2))


@solver('m67_s6_decompose')
def _decompose(fn):
    h = read_value(fn)

    def test(text):
        try:
            g, f = decompose_pair(text)
            return same_function(f.subs(X, g), h)
        except (core.Cannot, TypeError, ValueError, ZeroDivisionError):
            return False
    return [core.Pick(test, 'f(g(x)) = h(x)')]


def _unknown(i):
    if i['form'] == 'inner':
        return (_q(i['p']) * X + _q(i['q']) - _q(i['b'])) / _q(i['a'])
    given = _q(i['p2']) * X ** 2 + _q(i['p1']) * X + _q(i['p0'])
    return sympy.expand(given.subs(X, X - _q(i['c'])))


@solver('m67_s6_unknown')
def _unknown_solver(**i):
    return [function_pick(_unknown(i), 'the unknown function')]


@typed_slip('k67.unknown_applied_f', 'm67_s6_unknown')
def _slip_unknown_f(i):
    if i['form'] != 'inner':
        return []
    return [function_pick(_q(i['a']) * (_q(i['p']) * X + _q(i['q'])) + _q(i['b']), 'f applied to the composite')]


@typed_slip('k67.unknown_outer_given', 'm67_s6_unknown')
def _slip_unknown_given(i):
    if i['form'] != 'outer':
        return []
    return [function_pick(_q(i['p2']) * X ** 2 + _q(i['p1']) * X + _q(i['p0']), 'the given expression')]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_inverse_functions
# ---------------------------------------------------------------------------------------------------------------------

def monotone_on_domain(f):
    """True when f is strictly monotonic on its domain (sampled on [−6, 12] at 1/8 steps)."""
    dom = domain_of(f)
    vals = []
    for n in range(-48, 97):
        x0 = sympy.Rational(n, 8)
        if x0 in dom:
            vals.append(float(f.subs(X, x0)))
    steps = [b - a for a, b in zip(vals, vals[1:])]
    return len(vals) > 4 and (all(s > 0 for s in steps) or all(s < 0 for s in steps))


def option_fn(text):
    return read_value(_option_body(text))


@solver('m67_s6_has_inverse')
def _has_inverse(level):
    def test(text):
        try:
            return monotone_on_domain(option_fn(text))
        except (core.Cannot, TypeError, ValueError, ZeroDivisionError):
            return False
    return [core.Pick(test, 'strictly monotonic on its domain')]


def _inverse_target(i):
    form = i['form']
    y = sympy.Symbol('y', real=True)
    if form == 'lin':
        f, dom_ok = _q(i['a']) * X + _q(i['b']), (lambda x0: True)
    elif form == 'frac':
        f, dom_ok = (_q(i['a']) * X + _q(i['b'])) / (_q(i['c']) * X + _q(i['d'])), (lambda x0: True)
    elif form == 'root':
        f = sympy.sqrt(_q(i['a']) * X + _q(i['b']))
        dom_ok = (lambda x0: x0 >= -_q(i['b']) / _q(i['a']))
    else:
        f = (X - _q(i['h'])) ** 2 + _q(i['k'])
        dom_ok = (lambda x0: x0 >= _q(i['h']))
    sols = sympy.solve(sympy.Eq(f, y), X)
    x_test = {'lin': 3, 'frac': 3, 'root': -_q(i.get('b', 0)) / _q(i.get('a', 1)) + 2, 'square': _q(i.get('h', 0)) + 3}[form]
    y0 = f.subs(X, x_test)
    good = [s for s in sols if dom_ok(s.subs(y, y0))]
    if len(good) != 1:
        raise core.Cannot('no single branch')
    return good[0].subs(y, X), f


@solver('m67_s6_inverse_formula')
def _inverse_formula(**i):
    return [function_pick(_inverse_target(i)[0], 'f⁻¹(x)')]


@typed_slip('k67.inverse_sign', 'm67_s6_inverse_formula')
def _slip_inverse_sign(i):
    return [function_pick((X + _q(i['b'])) / _q(i['a']), '(x + b)/a')] if i['form'] == 'lin' else []


@typed_slip('k67.inverse_reciprocal', 'm67_s6_inverse_formula')
def _slip_inverse_recip(i):
    return [function_pick(1 / _inverse_target(i)[1], '1/f(x)')]


@typed_slip('k67.inverse_branch', 'm67_s6_inverse_formula')
def _slip_inverse_branch(i):
    if i['form'] != 'square':
        return []
    return [function_pick(_q(i['h']) - sympy.sqrt(X - _q(i['k'])), 'the negative root')]


def _point_f(i):
    form = i['form']
    if form == 'lin':
        return _q(i['a']) * X + _q(i['b'])
    if form == 'cube':
        return X ** 3 + _q(i['c'])
    return (_q(i['a']) * X + _q(i['b'])) / (X + _q(i['d']))


@solver('m67_s6_inverse_point')
def _inverse_point(**i):
    if i['form'] == 'point':
        return [tuple_pick([_q(i['q']), _q(i['p'])], 'the swapped point')]
    k = _q(i['k'])
    xs = [s for s in sympy.solve(sympy.Eq(_point_f(i), k), X) if s.is_real]
    if len(xs) != 1:
        raise core.Cannot('not one solution')
    return [tuple_pick([k, xs[0]], '(k, f⁻¹(k))')]


@typed_slip('k67.inverse_point_same', 'm67_s6_inverse_point')
def _slip_point_same(i):
    return [tuple_pick([_q(i['p']), _q(i['q'])], 'the same point')] if i['form'] == 'point' else []


@typed_slip('k67.inverse_evaluated', 'm67_s6_inverse_point')
def _slip_point_evaluated(i):
    if i['form'] == 'point':
        return []
    k = _q(i['k'])
    return [tuple_pick([k, _point_f(i).subs(X, k)], '(k, f(k))')]


def self_inverse(f):
    return same_function(sympy.simplify(f.subs(X, f)), X)


@solver('m67_s6_self_inverse')
def _self_inverse(level):
    def test(text):
        try:
            return self_inverse(option_fn(text))
        except (core.Cannot, TypeError, ValueError, ZeroDivisionError):
            return False
    return [core.Pick(test, 'f(f(x)) = x')]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_graph_transformations
# ---------------------------------------------------------------------------------------------------------------------

def _vertex(i):
    a, b, c = _q(i['p2']), _q(i['p1']), _q(i['p0'])
    h = -b / (2 * a)
    return h, a * h * h + b * h + c


@solver('m67_s6_vertex')
def _vertex_solver(p2, p1, p0):
    return [tuple_pick(list(_vertex({'p2': p2, 'p1': p1, 'p0': p0})), 'the vertex')]


@typed_slip('k67.vertex_h_sign', 'm67_s6_vertex')
def _slip_vertex_sign(i):
    h, k = _vertex(i)
    return [tuple_pick([-h, k], '(−h, k)')]


@solver('m67_s6_translate')
def _translate(fn, h, k):
    f = read_value(fn)
    return [function_pick(f.subs(X, X - _q(h)) + _q(k), 'the moved graph')]


@typed_slip('k67.translate_inside_sign', 'm67_s6_translate')
def _slip_translate(i):
    f = read_value(i['fn'])
    return [function_pick(f.subs(X, X + _q(i['h'])) + _q(i['k']), 'the wrong way')]


def describe_stretch(where, k):
    k = fr(k)
    factor = abs(k) if where == 'out' else 1 / abs(k)
    ftext = str(factor.numerator) if factor.denominator == 1 else f'{factor.numerator}/{factor.denominator}'
    text = ('Vertical' if where == 'out' else 'Horizontal') + f' stretch, factor {ftext}'
    if k < 0:
        text += ', and reflection in the ' + ('x-axis' if where == 'out' else 'y-axis')
    return text


@solver('m67_s6_stretch')
def _stretch(where, k):
    return [_word_pick(describe_stretch(where, k))]


def _reflect(i, slip=None):
    p, q, k, form = _q(i['p']), _q(i['q']), _q(i['k']), i['form']
    if form == 'neg_f':
        return [-p, q] if slip else [p, -q]
    if form == 'f_neg':
        return [p, -q] if slip else [-p, q]
    if form == 'kf':
        return [k * p, q] if slip else [p, k * q]
    return [k * p, q] if slip else [p / k, q]


@solver('m67_s6_reflect')
def _reflect_solver(**i):
    return [tuple_pick(_reflect(i), 'the image')]


@typed_slip('k67.reflect_axis', 'm67_s6_reflect')
def _slip_reflect_axis(i):
    return [tuple_pick(_reflect(i, True), 'the other axis')] if i['form'] in ('neg_f', 'f_neg') else []


@typed_slip('k67.stretch_direction', 'm67_s6_reflect')
def _slip_reflect_direction(i):
    return [tuple_pick(_reflect(i, True), 'x multiplied')] if i['form'] == 'kf' else []


@typed_slip('k67.stretch_factor_inverse', 'm67_s6_reflect')
def _slip_reflect_factor(i):
    return [tuple_pick(_reflect(i, True), 'x multiplied by k')] if i['form'] == 'k_neg' else []


def _combined(i, slip=False):
    a, b, c, k, x0, y0 = (_q(i[n]) for n in ('a', 'b', 'c', 'k', 'x0', 'y0'))
    t = sympy.Symbol('t')
    nx = x0 / b - c if slip else sympy.solve(sympy.Eq(b * t + c, x0), t)[0]
    return [nx, a * y0 + k]


@solver('m67_s6_combined')
def _combined_solver(**i):
    return [tuple_pick(_combined(i), 'the image')]


@typed_slip('k67.bracket_b_first', 'm67_s6_combined')
def _slip_combined(i):
    return [tuple_pick(_combined(i, True), 'x/b − c')]


def _centre(i):
    a, b, c, d = (_q(i[n]) for n in 'abcd')
    f = (a * X + b) / (c * X + d)
    vx = sympy.solve(c * X + d, X)[0]
    hy = sympy.limit(f, X, OO)
    return vx, hy


@solver('m67_s6_rational_centre')
def _rational_centre(**i):
    return [tuple_pick(list(_centre(i)), 'where the asymptotes cross')]


@typed_slip('k67.centre_sign', 'm67_s6_rational_centre')
def _slip_centre_sign(i):
    vx, hy = _centre(i)
    return [tuple_pick([-vx, hy], 'the sign of x')]


@typed_slip('k67.centre_a_over_c', 'm67_s6_rational_centre')
def _slip_centre_a(i):
    vx, _ = _centre(i)
    return [tuple_pick([vx, _q(i['a'])], 'y = a')]


@solver('m67_s6_sine_range')
def _sine_range(fn, lam, a, b, c):
    f = _q(lam) * {'sin': sympy.sin, 'cos': sympy.cos}[fn](_q(a) * X + _q(b)) + _q(c)
    return [set_pick(range_of(f), 'the range')]


@typed_slip('k67.range_forgot_shift', 'm67_s6_sine_range')
def _slip_sine_shift(i):
    lam = abs(_q(i['lam']))
    return [set_pick(sympy.Interval(-lam, lam), 'without c')]


@typed_slip('k67.range_b_amplitude', 'm67_s6_sine_range')
def _slip_sine_b(i):
    a, c = abs(_q(i['a'])), _q(i['c'])
    return [set_pick(sympy.Interval(c - a, c + a), 'a as the amplitude')]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_rational_functions
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_s6_asymptote')
def _asymptote(which, a, b, c, d):
    f = (_q(a) * X + _q(b)) / (_q(c) * X + _q(d))
    if which == 'v':
        v = sympy.solve(sympy.denom(sympy.together(f)), X)[0]
    else:
        v = sympy.limit(f, X, OO)
    return [F(int(v.p), int(v.q))]


@typed_slip('k67.asym_v_sign', 'm67_s6_asymptote')
def _slip_asym_v(i):
    return [F(fr(i['d']), fr(i['c']))] if i['which'] == 'v' else []


@typed_slip('k67.asym_h_constants', 'm67_s6_asymptote')
def _slip_asym_h(i):
    return [F(fr(i['b']), fr(i['d']))] if i['which'] == 'h' else []


def _meet(i):
    if i['form'] == 'parabola':
        return X ** 2 + _q(i['p']) * X + _q(i['q']) - (_q(i['m']) * X + _q(i['c']))
    if i['form'] == 'two_parab':
        return X ** 2 + _q(i['p']) * X + _q(i['q']) - (2 * X ** 2 + _q(i['m']) * X + _q(i['c']))
    return _q(i['k']) / X - (X + _q(i['c']))


@solver('m67_s6_meet_ineq')
def _meet_ineq(**i):
    return [set_pick(ineq_set(_meet(i), i['rel']), 'where f is above or below g')]


@typed_slip('k67.sign_reversed', 'm67_s6_meet_ineq')
def _slip_meet_reversed(i):
    if i['form'] == 'two_parab':
        return []
    return [set_pick(ineq_set(_meet(i), _FLIP[i['rel']]), 'the other sign')]


@typed_slip('k67.leading_negative', 'm67_s6_meet_ineq')
def _slip_meet_leading(i):
    if i['form'] != 'two_parab':
        return []
    return [set_pick(ineq_set(-_meet(i), i['rel']), 'the minus in front dropped')]


@typed_slip('k67.multiply_by_x', 'm67_s6_meet_ineq')
def _slip_meet_times_x(i):
    if i['form'] != 'hyper':
        return []
    return [set_pick(ineq_set(_q(i['k']) - X * (X + _q(i['c'])), i['rel']), 'multiplied by x')]


def _frac_ineq(i):
    a, b, c, d, k = (_q(i[n]) for n in 'abcdk')
    return (a * X + b) / (c * X + d) - k, (a * X + b) - k * (c * X + d)


@solver('m67_s6_fraction_ineq')
def _fraction_ineq(**i):
    return [set_pick(ineq_set(_frac_ineq(i)[0], i['rel']), 'the solution')]


@typed_slip('k67.fraction_cross_multiply', 'm67_s6_fraction_ineq')
def _slip_frac_cross(i):
    return [set_pick(ineq_set(_frac_ineq(i)[1], i['rel']), 'multiplied across')]


@typed_slip('k67.sign_pole_included', 'm67_s6_fraction_ineq')
def _slip_frac_pole(i):
    e = _frac_ineq(i)[0]
    _, bots = _crit(e)
    return [set_pick(sympy.Union(ineq_set(e, i['rel']), sympy.FiniteSet(*bots)), 'with the pole')]


def _var_fn(i):
    if i['form'] == 'quad':
        return _q(i['p2']) * X ** 2 + _q(i['p1']) * X + _q(i['p0'])
    return (_q(i['a']) * X + _q(i['b'])) / (X + _q(i['d']))


def _monotone_set(f, up):
    """Where f′ ≥ 0 (up) or ≤ 0, with the points where f′ = 0 kept and the domain respected, as a union of the largest
    intervals: from the sign of the derivative."""
    d = sympy.together(sympy.diff(f, X))
    s = ineq_set(d, '>=' if up else '<=')
    return sympy.Intersection(s, domain_of(f))


@solver('m67_s6_variations')
def _variations(**i):
    f = _var_fn(i)
    up = i['form'] == 'quad' or i.get('want_word') == 'increases'
    return [set_pick(_monotone_set(f, up), 'where f increases' if up else 'where f decreases')]


@typed_slip('k67.variation_direction', 'm67_s6_variations')
def _slip_var_dir(i):
    return [set_pick(_monotone_set(_var_fn(i), False), 'where f decreases')] if i['form'] == 'quad' else []


@typed_slip('k67.variation_asymptote_kept', 'm67_s6_variations')
def _slip_var_asym(i):
    return [set_pick(sympy.Reals, 'the asymptote kept')] if i['form'] == 'hyper' else []


_ = tuple_pick


# =====================================================================================================================
# Phase 4b: the second wave
# =====================================================================================================================

def _solve_value_roots(i, value=None):
    f = _q(i['a']) * X ** 2 + _q(i['b']) * X + _q(i['c'])
    m = _q(i['m']) if value is None else value
    return [r for r in sympy.solve(sympy.Eq(f, m), X) if r.is_real]


@solver('m67_s6_solve_value')
def _solve_value(a, b, c, m):
    roots = _solve_value_roots({'a': a, 'b': b, 'c': c, 'm': m})
    if not roots:
        raise core.Cannot('no real solution')
    return [list_pick(roots, 'the x-values')]


@typed_slip('k67.solve_value_sign', 'm67_s6_solve_value')
def _slip_solve_value_sign(i):
    return [list_pick([-r for r in _solve_value_roots(i)], 'the roots with their signs changed')]


@typed_slip('k67.solve_value_zero', 'm67_s6_solve_value')
def _slip_solve_value_zero(i):
    roots = _solve_value_roots(i, 0)
    return [list_pick(roots, 'the zeros of f')] if roots and all(r.is_rational for r in roots) else []


def _periodic_f(i):
    return lambda x: fr(i['p2']) * x * x + fr(i['p1']) * x + fr(i['p0'])


@solver('m67_s6_periodic_value')
def _periodic_value(T, p2, p1, p0, at):
    i = {'p2': p2, 'p1': p1, 'p0': p0}
    T, at = int(T), int(at)
    return [_periodic_f(i)(at % T)]                  # Python's % brings any x into [0, T[


@typed_slip('k67.periodic_formula_outside', 'm67_s6_periodic_value')
def _slip_periodic_outside(i):
    return [_periodic_f(i)(int(i['at']))]


@typed_slip('k67.periodic_negative_rest', 'm67_s6_periodic_value')
def _slip_periodic_negative(i):
    at, T = int(i['at']), int(i['T'])
    return [_periodic_f(i)(-((-at) % T))] if at < 0 else []


def graph_number(text):
    """1 to 4 for an option 'Graph 2', else None."""
    t = core.norm_text(text)
    for k in range(4):
        if t == core.norm_text(f'Graph {k + 1}'):
            return k
    return None


def panel_fn(i, text):
    k = graph_number(text)
    return None if k is None else read_value(i[f'p{k}'])


def symmetric_elsewhere(f):
    """True when the graph is symmetric in a vertical line x = h (h ≠ 0) or about a point (h, f(h)) other than the
    origin, for h from −3 to 3."""
    t = sympy.Symbol('t', real=True)
    for h in (-3, -2, -1, 0, 1, 2, 3):
        left, right = f.subs(X, h - t), f.subs(X, h + t)
        if h and same_function(left.subs(t, X), right.subs(t, X)):
            return True
        if same_function((left + right).subs(t, X), 2 * f.subs(X, h) + 0 * X):
            return True
    return False


@solver('m67_s6_parity_graph')
def _parity_graph(want, p0, p1, p2, p3):
    i = {'p0': p0, 'p1': p1, 'p2': p2, 'p3': p3}

    def test(text):
        k = graph_number(text)
        return k is not None and parity6(i[f'p{k}']) == want
    return [core.Pick(test, f'the {want.lower()} function')]


def _fg_value(i, order=None):
    f, g = _fg(i)
    a = _q(i['at'])
    order = order or i['order']
    return f.subs(X, g.subs(X, a)) if order == 'fg' else g.subs(X, f.subs(X, a))


@solver('m67_s6_compose_value')
def _compose_value(f_fn, g_fn, order, at):
    return [fr(_fg_value({'f_fn': f_fn, 'g_fn': g_fn, 'order': order, 'at': at}))]


@typed_slip('k67.compose_order', 'm67_s6_compose_value')
def _slip_compose_value_order(i):
    return [fr(_fg_value(i, 'gf' if i['order'] == 'fg' else 'fg'))]


@typed_slip('k67.compose_product', 'm67_s6_compose_value')
def _slip_compose_value_product(i):
    f, g = _fg(i)
    a = _q(i['at'])
    return [fr(f.subs(X, a) * g.subs(X, a))]


def combo_of_option(text):
    """'fg', 'gf', 'prod' or 'sum' for an option h(x) = f(g(x)), g(f(x)), f(x) × g(x) or f(x) + g(x)."""
    from .latex import plain
    t = re.sub(r'\s|\\big|\\Big|\\left|\\right|[{}]', '', plain(str(text))).replace('\\', '')
    t = t.split('=', 1)[1] if '=' in t else t
    return {'f(g(x))': 'fg', 'g(f(x))': 'gf', 'f(x)×g(x)': 'prod', 'f(x)timesg(x)': 'prod', 'f(x)+g(x)': 'sum'}.get(t)


def combo_value(i, combo):
    f, g = _fg(i)
    return {'fg': lambda: f.subs(X, g), 'gf': lambda: g.subs(X, f), 'prod': lambda: f * g,
            'sum': lambda: f + g}[combo]()


@solver('m67_s6_order')
def _order(f_fn, g_fn, h_fn):
    i = {'f_fn': f_fn, 'g_fn': g_fn}
    h = read_value(h_fn)

    def test(text):
        c = combo_of_option(text)
        return c is not None and same_function(combo_value(i, c), h)
    return [core.Pick(test, 'the combination that gives h')]


def _inv_f(i):
    form = i['form']
    if form == 'lin':
        return _q(i['a']) * X + _q(i['b'])
    if form == 'cube':
        return X ** 3 + _q(i['c'])
    return sympy.sqrt(X + _q(i['c']))


@solver('m67_s6_inverse_value')
def _inverse_value(**i):
    f, m = _inv_f(i), _q(i['m'])
    xs = [x for x in sympy.solve(sympy.Eq(f, m), X) if x.is_real and same(f.subs(X, x), m)]
    if len(xs) != 1:
        raise core.Cannot(f'{len(xs)} solutions')
    return [fr(xs[0])]


@typed_slip('k67.inverse_evaluated', 'm67_s6_inverse_value')
def _slip_inverse_value_f(i):
    v = _inv_f(i).subs(X, _q(i['m']))
    return [fr(v)] if v.is_rational else []


@typed_slip('k67.inverse_reciprocal', 'm67_s6_inverse_value')
def _slip_inverse_value_recip(i):
    v = _inv_f(i).subs(X, _q(i['m']))
    return [fr(1 / v)] if v.is_rational and v != 0 else []


def _inv_domain_f(i):
    form = i['form']
    if form == 'root':
        return sympy.sqrt(X - _q(i['h'])) + _q(i['k']), None
    if form == 'neg_root':
        return _q(i['k']) - sympy.sqrt(X - _q(i['h'])), None
    if form == 'frac':
        return (_q(i['a']) * X + _q(i['b'])) / (X + _q(i['d'])), None
    return (X - _q(i['h'])) ** 2 + _q(i['k']), sympy.Interval(_q(i['h']), OO)


@solver('m67_s6_inv_domain')
def _inv_domain(**i):
    from sympy.calculus.util import function_range
    f, dom = _inv_domain_f(i)
    return [set_pick(function_range(f, X, dom if dom is not None else domain_of(f)), 'the range of f')]


@typed_slip('k67.inverse_domain_is_domain', 'm67_s6_inv_domain')
def _slip_inv_domain(i):
    f, dom = _inv_domain_f(i)
    return [set_pick(dom if dom is not None else domain_of(f), 'the domain of f')]


def _restrict_parts(i):
    a, b = _q(i['a']), _q(i['b'])
    return -b / (2 * a), _q(i['p'])


@solver('m67_s6_restrict')
def _restrict(a, b, c, p):
    h, p = _restrict_parts({'a': a, 'b': b, 'p': p})
    if p == h:
        raise core.Cannot('p is the vertex')
    return [set_pick(sympy.Interval(h, OO) if p > h else sympy.Interval(-OO, h), 'the side of the vertex with p')]


@typed_slip('k67.restrict_wrong_side', 'm67_s6_restrict')
def _slip_restrict_side(i):
    h, p = _restrict_parts(i)
    return [set_pick(sympy.Interval(-OO, h) if p > h else sympy.Interval(h, OO), 'the other side')]


@typed_slip('k67.restrict_vertex_sign', 'm67_s6_restrict')
def _slip_restrict_sign(i):
    h, p = _restrict_parts(i)
    return [set_pick(sympy.Interval(-h, OO) if p > h else sympy.Interval(-OO, -h), 'the vertex at b/(2a)')]


@typed_slip('k67.restrict_open', 'm67_s6_restrict')
def _slip_restrict_open(i):
    h, p = _restrict_parts(i)
    return [set_pick(sympy.Interval.open(h, OO) if p > h else sympy.Interval.open(-OO, h), 'the vertex left out')]


@solver('m67_s6_sine_period')
def _sine_period(fn, b, amp, c, d):
    f = _q(amp) * {'sin': sympy.sin, 'cos': sympy.cos}[fn](_q(b) * X + _q(c)) + _q(d)
    return [smallest_period(f)]


@typed_slip('k67.period_lambda', 'm67_s6_sine_period')
def _slip_sine_period_amp(i):
    return [F(2) / abs(fr(i['amp']))]


@typed_slip('k67.period_times', 'm67_s6_sine_period')
def _slip_sine_period_times(i):
    return [F(2) * abs(fr(i['b']))]


def transformed(base, kind, k=None):
    """y = f(x) moved, stretched or reflected, from the base formula and the transformation."""
    f = read_value(base)
    k = _q(k) if k is not None else None
    return {'shift_x': lambda: f.subs(X, X - k), 'shift_y': lambda: f + k, 'stretch_y': lambda: k * f,
            'stretch_x': lambda: f.subs(X, k * X), 'reflect_x': lambda: -f, 'reflect_y': lambda: f.subs(X, -X)}[kind]()


@solver('m67_s6_which_graph')
def _which_graph(base, kind, p0, p1, p2, p3, k=None):
    i = {'p0': p0, 'p1': p1, 'p2': p2, 'p3': p3}
    want = transformed(base, kind, k)

    def test(text):
        g = panel_fn(i, text)
        return g is not None and same_function(g, want)
    return [core.Pick(test, f'the graph of {want}')]


def _meet_xs(i):
    line = _q(i['m']) * X + _q(i['p'])
    if i['form'] == 'parabola':
        curve = X ** 2 + _q(i['b']) * X + _q(i['c'])
    else:
        curve = _q(i['a']) / (X - _q(i['h']))
    xs = sorted((x for x in sympy.solve(sympy.Eq(curve, line), X) if x.is_real), key=float)
    return xs, line


@solver('m67_s6_meet_point')
def _meet_point(**i):
    xs, line = _meet_xs(i)
    if len(xs) != 2:
        raise core.Cannot(f'{len(xs)} meeting points')
    x0 = xs[1] if i['which'] == 'larger' else xs[0]
    return [tuple_pick((x0, line.subs(X, x0)), 'the meeting point')]


@typed_slip('k67.meet_other_point', 'm67_s6_meet_point')
def _slip_meet_other(i):
    xs, line = _meet_xs(i)
    x1 = xs[0] if i['which'] == 'larger' else xs[1]
    return [tuple_pick((x1, line.subs(X, x1)), 'the other point')]


def _icpt_f(i):
    return (_q(i['a']) * X + _q(i['b'])) / (_q(i['c']) * X + _q(i['d']))


@solver('m67_s6_intercepts')
def _intercepts(which, a, b, c, d):
    f = _icpt_f({'a': a, 'b': b, 'c': c, 'd': d})
    if which == 'y':
        return [tuple_pick((0, f.subs(X, 0)), 'the y-intercept')]
    xs = [x for x in sympy.solve(f, X) if x.is_real]
    if len(xs) != 1:
        raise core.Cannot('not one x-intercept')
    return [tuple_pick((xs[0], 0), 'the x-intercept')]


@typed_slip('k67.intercept_bottom', 'm67_s6_intercepts')
def _slip_icpt_bottom(i):
    return [tuple_pick((-_q(i['d']) / _q(i['c']), 0), 'where the bottom is 0')] if i['which'] == 'x' else []


@typed_slip('k67.intercept_other_axis', 'm67_s6_intercepts')
def _slip_icpt_swapped(i):
    f = _icpt_f(i)
    if i['which'] == 'x':
        return [tuple_pick((0, f.subs(X, 0)), 'the y-intercept')]
    return [tuple_pick((-_q(i['b']) / _q(i['a']), 0), 'the x-intercept')]


@typed_slip('k67.intercept_asymptote', 'm67_s6_intercepts')
def _slip_icpt_asym(i):
    return [tuple_pick((0, _q(i['a']) / _q(i['c'])), 'the horizontal asymptote')] if i['which'] == 'y' else []


def asymptote_pair(text):
    """(x-value, y-value) of an option 'x = … and y = …'."""
    from .latex import plain
    t = plain(str(text)).replace('\\', '')
    m = re.search(r'x\s*=\s*(.+?)\s+and\s+y\s*=\s*(.+)$', t)
    if not m:
        raise core.Cannot(f'not a pair: {t!r}')
    return read_value(m.group(1)), read_value(m.group(2))


def asymptotes_of(i):
    f = _icpt_f(i)
    num, den = sympy.fraction(sympy.together(f))
    v = [r for r in sympy.solve(den, X) if r.is_real]
    hz = sympy.limit(f, X, OO)
    if len(v) != 1 or not hz.is_finite:
        raise core.Cannot('not one pair of asymptotes')
    return v[0], hz


@solver('m67_s6_asymptotes_mcq')
def _asymptotes_mcq(a, b, c, d):
    v, hz = asymptotes_of({'a': a, 'b': b, 'c': c, 'd': d})

    def test(text):
        try:
            x0, y0 = asymptote_pair(text)
        except (core.Cannot, TypeError, ValueError):
            return False
        return same(x0, v) and same(y0, hz)
    return [core.Pick(test, f'x = {v} and y = {hz}')]
