"""Solvers for the S7 5P analysis kinds of the second wave (Phase 2b), from the recorded inputs only.

See ``solvers_eursc_maths67`` for the rules and the atoms. Every function here is written from the maths and imports
nothing from the generators. The readers of option texts (``option_fn``, ``limit_option``, ``interval_option``) are
shared with the option slips in ``mcq_notes_s67``.
"""
from __future__ import annotations

import re
from fractions import Fraction

import sympy

from . import core
from .latex import plain
from .registry import fr, solver
from .solvers_eursc67_analysis import abs_area
from .solvers_eursc_maths67 import (
    PI, X, approx, exact, function_pick, list_pick, read_value, same_function, typed_slip,
)

F = Fraction
OO = sympy.oo
E = sympy.E


def _n(v):
    return sympy.Integer(int(v))


def _rat(v):
    v = fr(v)
    return sympy.Rational(v.numerator, v.denominator)


def option_fn(text):
    """An expression option as SymPy (y = ..., \\sin, e^{3x} flattened to e^3x all read)."""
    t = plain(str(text)).replace(' ', '').replace('\\', '')
    t = t.split('=')[-1]
    t = re.sub(r'e\^(-?\d*x)', r'e^(\1)', t)
    return read_value(t)


# ---------------------------------------------------------------------------------------------------------------------
# 5p_functions_review
# ---------------------------------------------------------------------------------------------------------------------

def _zeros_f(i):
    form = i['form']
    if form == 'poly':
        return _n(i['a']) * (X - _n(i['r1'])) * (X - _n(i['r2'])) * (X - _n(i['r3'])), sympy.Reals
    if form == 'exp':
        return (X - _n(i['p'])) * (sympy.exp(X) - _n(i['c'])), sympy.Reals
    return (X + _n(i['q'])) * sympy.log(X), sympy.Interval.open(0, OO)


@solver('m67_fr_zeros')
def _fr_zeros(form, a=None, r1=None, r2=None, r3=None, p=None, c=None, q=None):
    f, dom = _zeros_f({'form': form, 'a': a, 'r1': r1, 'r2': r2, 'r3': r3, 'p': p, 'c': c, 'q': q})
    sols = sympy.solveset(f, X, dom)
    if not isinstance(sols, sympy.FiniteSet):
        raise core.Cannot('not a finite set of zeros')
    return [list_pick(list(sols), 'the x-intercepts')]


@typed_slip('k67.zero_sign', 'm67_fr_zeros')
def _slip_zero_sign(i):
    return [list_pick([-_n(i[k]) for k in ('r1', 'r2', 'r3')], 'the signs kept')]


@typed_slip('k67.exp_zero_ln', 'm67_fr_zeros')
def _slip_exp_zero(i):
    return [list_pick([_n(i['p']), _n(i['c'])], 'e^x = c read as x = c')]


@typed_slip('k67.zero_outside_domain', 'm67_fr_zeros')
def _slip_zero_domain(i):
    return [list_pick([-_n(i['q']), sympy.Integer(1)], 'the outsider kept')]


def _bisect_n(i):
    w, eps = fr(i['b']) - fr(i['a']), fr(i['eps'])
    n = 0
    while w / 2 ** n >= eps:
        n += 1
    return n


@solver('m67_bisection_count')
def _bisection_count(a, b, eps):
    return [F(_bisect_n({'a': a, 'b': b, 'eps': eps}))]


@typed_slip('k67.threshold_not_rounded_up', 'm67_bisection_count')
def _slip_bisect(i):
    return [sympy.Integer(_bisect_n(i) - 1)]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_composite_inverse
# ---------------------------------------------------------------------------------------------------------------------

def _compose(i, order=None):
    f, g, a = read_value(i['f']), read_value(i['g']), _n(i['a'])
    order = order or i['order']
    inner, outer = (g, f) if order == 'fg' else (f, g)
    return outer.subs(X, inner.subs(X, a))


@solver('m67_ci_value')
def _ci_value(f, g, a, order):
    return [exact(_compose({'f': f, 'g': g, 'a': a, 'order': order}), 'the composite value')]


@typed_slip('k67.compose_order', 'm67_ci_value')
def _slip_ci_order(i):
    return [_compose(i, 'gf' if i['order'] == 'fg' else 'fg')]


_IV = re.compile(r'\[\s*(-?\d+)\s*,\s*(-?\d+)\s*\]')


def interval_option(text):
    m = _IV.search(plain(str(text)))
    if not m:
        raise core.Cannot(f'not an interval: {text!r}')
    return int(m.group(1)), int(m.group(2))


def monotone_on(fn, lo, hi):
    """True when f′ has no zero strictly inside ]lo, hi[ (so f is strictly monotonic on [lo, hi])."""
    d = sympy.Poly(sympy.diff(read_value(fn), X), X)
    return lo < hi and not any(lo < r < hi for r in d.real_roots())


@solver('m67_ci_inverse_exists')
def _ci_inverse(fn):
    def test(text):
        try:
            lo, hi = interval_option(text)
        except core.Cannot:
            return False
        return monotone_on(fn, lo, hi)
    return [core.Pick(test, 'an interval where f is strictly monotonic')]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_trig_functions
# ---------------------------------------------------------------------------------------------------------------------

_TRIG = {'sin': sympy.sin, 'cos': sympy.cos, 'tan': sympy.tan}


def wave(lam, fn, a, c):
    return _n(lam) * _TRIG[fn](_n(a) * X) + _n(c)


@solver('m67_tr_graph_match')
def _tr_graph_match(fn, lam, a, c):
    target = wave(lam, fn, a, c)

    def test(text):
        try:
            return same_function(option_fn(text), target)
        except (core.Cannot, TypeError, ValueError):
            return False
    return [core.Pick(test, 'the equation of the drawn wave')]


_M = {'1/2': sympy.Rational(1, 2), '-1/2': -sympy.Rational(1, 2), 'sqrt(2)/2': sympy.sqrt(2) / 2,
      '-sqrt(2)/2': -sympy.sqrt(2) / 2, 'sqrt(3)/2': sympy.sqrt(3) / 2, '-sqrt(3)/2': -sympy.sqrt(3) / 2,
      '1': sympy.Integer(1), '-1': sympy.Integer(-1), 'sqrt(3)': sympy.sqrt(3), '-sqrt(3)': -sympy.sqrt(3),
      'sqrt(3)/3': sympy.sqrt(3) / 3}


def _trig_sols(i):
    k = 2 if i.get('form') == 'double' else 1
    sols = sympy.solveset(_TRIG[i['fn']](k * X) - _M[i['m']], X, sympy.Interval(0, 2 * PI))
    return sorted(sols, key=float)


@solver('m67_tr_equation_solve')
def _tr_equation_solve(fn, m, form=None):
    return [list_pick(_trig_sols({'fn': fn, 'm': m, 'form': form}), 'the solutions in [0, 2π]')]


@typed_slip('k67.trig_double_one_turn', 'm67_tr_equation_solve')
def _slip_trig_double(i):
    # u = 2x taken over one turn only
    return [list_pick([s for s in _trig_sols(i) if s <= PI], 'one turn of u')] if i.get('form') == 'double' else []


@typed_slip('k67.trig_one_solution', 'm67_tr_equation_solve')
def _slip_trig_one(i):
    return [list_pick(_trig_sols(i)[:1], 'one solution only')]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_exp_log_functions
# ---------------------------------------------------------------------------------------------------------------------

def _el_quad(i):
    b, c = _n(i['b']), _n(i['c'])
    sols = sympy.solveset(sympy.exp(2 * X) + b * sympy.exp(X) + c, X, sympy.Reals)
    if not isinstance(sols, sympy.FiniteSet) or not sols:
        raise core.Cannot('no finite set of solutions')
    return sorted(sols, key=float)


@solver('m67_el_quad')
def _el_quad_solve(b, c):
    return [list_pick(_el_quad({'b': b, 'c': c}), 'the solutions')]


@typed_slip('k67.ex_substitution_back', 'm67_el_quad')
def _slip_el_quad(i):
    Y = sympy.Symbol('Y')
    roots = sympy.solve(Y ** 2 + _n(i['b']) * Y + _n(i['c']), Y)
    return [list_pick(sorted((r for r in roots if r > 0), key=float), 'the values of e^x')]


def _ln_eq(i):
    if i['form'] == 'single':
        return [(sympy.exp(_n(i['k'])) - _n(i['b'])) / _n(i['a'])], []
    p, q, c = _n(i['p']), _n(i['q']), _n(i['c'])
    roots = sympy.solve((X + p) * (X + q) - c, X)
    keep = [r for r in roots if r + p > 0 and r + q > 0]
    drop = [r for r in roots if r not in keep]
    return keep, drop


@solver('m67_el_ln_eq')
def _el_ln_eq(form, a=None, b=None, k=None, p=None, q=None, c=None):
    keep, _ = _ln_eq({'form': form, 'a': a, 'b': b, 'k': k, 'p': p, 'q': q, 'c': c})
    if len(keep) != 1:
        raise core.Cannot(f'{len(keep)} solutions')
    return [exact(keep[0], 'x')]


@typed_slip('k67.ln_undo_with_exp', 'm67_el_ln_eq')
def _slip_ln_undo(i):
    return [(_n(i['k']) - _n(i['b'])) / _n(i['a'])]


@typed_slip('k67.ln_outsider_kept', 'm67_el_ln_eq')
def _slip_ln_outsider(i):
    return _ln_eq(i)[1]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_limits_growth
# ---------------------------------------------------------------------------------------------------------------------

def _split_group(t):
    """The first bracketed group of t and the rest."""
    if not t.startswith('('):
        raise core.Cannot('no bracket')
    depth = 0
    for j, ch in enumerate(t):
        depth += ch == '('
        depth -= ch == ')'
        if depth == 0:
            return t[1:j], t[j + 1:]
    raise core.Cannot('unbalanced')


def limit_option(text):
    """(kind, point, first part, second part) of a limit option."""
    t = plain(str(text)).replace(' ', '')
    m = re.search(r'\\to([+-]?\\infty|-?\d+)(.*)$', t)
    if not m:
        raise core.Cannot(f'not a limit: {text!r}')
    point = {'+\\infty': OO, '\\infty': OO, '-\\infty': -OO}.get(m.group(1))
    point = point if point is not None else sympy.Integer(int(m.group(1)))
    body = m.group(2)

    def rd(part):
        return read_value(re.sub(r'e\^(-?\d*x)', r'e^(\1)', part.replace('\\', '')))
    if body.startswith('('):
        first, rest = _split_group(body)
        if rest.startswith('/('):
            second, _ = _split_group(rest[1:])
            return 'q', point, rd(first), rd(second)
    # a product written by hand, 2x² or (x + 4)e^(−x): a number or a polynomial times the other factor
    expr = rd(body)
    num, rest = expr.as_coeff_Mul()
    if num != 1 and rest != 1:
        return 'p', point, num, rest
    facs = sympy.Mul.make_args(expr)
    exps = [f for f in facs if f.has(sympy.exp)]
    others = [f for f in facs if not f.has(sympy.exp)]
    if len(exps) != 1 or not others:
        raise core.Cannot(f'not a product of two parts: {text!r}')
    return 'p', point, sympy.Mul(*others), exps[0]


def indeterminate(kind, point, u, v):
    lu, lv = sympy.limit(u, X, point), sympy.limit(v, X, point)
    inf = lambda w: w in (OO, -OO)                     # noqa: E731
    if kind == 'q':
        return (lu == 0 and lv == 0) or (inf(lu) and inf(lv))
    return (lu == 0 and inf(lv)) or (inf(lu) and lv == 0)


@solver('m67_lim_indeterminate')
def _lim_indeterminate(kind, point, top, bottom):
    def test(text):
        try:
            return indeterminate(*limit_option(text))
        except (core.Cannot, TypeError, ValueError):
            return False
    return [core.Pick(test, 'the indeterminate form')]


@solver('m67_lim_method')
def _lim_method(expr, point):
    f = read_value(expr)
    if any(isinstance(a, sympy.Pow) and a.exp == sympy.Rational(1, 2) for a in sympy.preorder_traversal(f)):
        word = 'conjugate'
    elif f.atoms(sympy.exp):
        word = 'compared growth'
    elif point not in ('+oo', '-oo'):
        word = 'factorise'                              # a finite point where the top and the bottom vanish
    else:
        word = 'highest power'
    return [core.Pick(lambda t, w=word: w in core.norm_text(plain(str(t))), word)]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_asymptotes
# ---------------------------------------------------------------------------------------------------------------------

def _vertical(i):
    f = sympy.cancel((X - _n(i['p'])) * (X + _n(i['q'])) / ((X - _n(i['p'])) * (X - _n(i['c']))))
    _, den = sympy.fraction(f)
    return sympy.solve(den, X)


@solver('m67_as_vertical')
def _as_vertical(p, c, q):
    roots = _vertical({'p': p, 'c': c, 'q': q})
    if len(roots) != 1:
        raise core.Cannot('one asymptote expected')
    return [exact(roots[0], 'c')]


@typed_slip('k67.asymptote_hole_kept', 'm67_as_vertical')
def _slip_as_hole(i):
    return [_n(i['p'])]


def hole_or_asymptote(i):
    f = read_value(i['top']) / read_value(i['bottom'])
    a = _n(i['a'])
    left, right = sympy.limit(f, X, a, '-'), sympy.limit(f, X, a, '+')
    return 'asymptote' if any(v in (OO, -OO) for v in (left, right)) else 'hole'


@solver('m67_as_hole')
def _as_hole(top, bottom, a):
    word = 'a hole' if hole_or_asymptote({'top': top, 'bottom': bottom, 'a': a}) == 'hole' else 'a vertical asymptote'
    return [core.Pick(lambda t, w=word: core.norm_text(plain(str(t))).startswith(w), word)]


def position(i):
    f = read_value(i['top']) / read_value(i['bottom'])
    m = sympy.limit(f / X, X, OO)
    p = sympy.limit(f - m * X, X, OO)
    gap = sympy.cancel(f - m * X - p)
    return 'above' if gap.subs(X, 10 ** 6) > 0 else 'below'


@solver('m67_as_position')
def _as_position(top, bottom, form):
    word = position({'top': top, 'bottom': bottom})
    return [core.Pick(lambda t, w=word: core.norm_text(plain(str(t))).startswith(w), word)]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_function_study and 5p_optimisation
# ---------------------------------------------------------------------------------------------------------------------

def _tangent(i, with_point=True):
    f, a = read_value(i['fn']), read_value(str(i['a']))
    m = sympy.diff(f, X).subs(X, a)
    return m * (X - a) + (f.subs(X, a) if with_point else 0)


@solver('m67_fs_tangent')
def _fs_tangent(fn, a):
    return [function_pick(_tangent({'fn': fn, 'a': a}), 'the tangent')]


@typed_slip('k67.tangent_point_forgotten', 'm67_fs_tangent')
def _slip_fs_tangent(i):
    return [function_pick(_tangent(i, with_point=False), "f'(a)(x - a)")]


def _global(i):
    f, lo, hi = read_value(i['fn']), read_value(str(i['lo'])), read_value(str(i['hi']))
    crit = [c for c in sympy.solve(sympy.diff(f, X), X) if c.is_real and lo < c < hi]
    pick = max if i['want'] == 'greatest' else min
    best = pick([f.subs(X, v) for v in [lo, hi] + crit], key=float)
    local = pick([f.subs(X, v) for v in crit], key=float) if crit else None
    return best, local


@solver('m67_fs_global')
def _fs_global(fn, lo, hi, want):
    return [exact(sympy.simplify(_global({'fn': fn, 'lo': lo, 'hi': hi, 'want': want})[0]), want)]


@typed_slip('k67.global_ends_forgotten', 'm67_fs_global')
def _slip_fs_global(i):
    # the best stationary value of the asked nature in [lo, hi], ends included (forgetting the ends gives that)
    f, lo, hi = read_value(i['fn']), read_value(str(i['lo'])), read_value(str(i['hi']))
    best = _global(i)[0]
    d2 = sympy.diff(f, X, 2)
    typed = [f.subs(X, c) for c in sympy.solve(sympy.diff(f, X), X)
             if c.is_real and lo <= c <= hi and (d2.subs(X, c) < 0) == (i['want'] == 'greatest')]
    pick = max if i['want'] == 'greatest' else min
    local = pick(typed, key=float) if typed else None
    return [local] if local is not None and sympy.simplify(local - best) != 0 else []


def _box(i):
    a, b = _n(i['a']), _n(i['b'])
    V = X * (a - 2 * X) * (b - 2 * X)
    inside = [c for c in sympy.solve(sympy.diff(V, X), X) if 0 < c < min(a, b) / 2]
    best = max(inside, key=lambda c: float(V.subs(X, c)))
    return best, V.subs(X, best)


@solver('m67_op_box')
def _op_box(a, b):
    return [exact(_box({'a': a, 'b': b})[1], 'the largest volume')]


@typed_slip('k67.extremum_x_not_value', 'm67_op_box')
def _slip_op_box(i):
    return [_box(i)[0]]


def _tangent_triangle(i):
    c, t = _n(i['c']), _n(i['t'])
    f = c - X ** 2
    line = sympy.diff(f, X).subs(X, t) * (X - t) + f.subs(X, t)
    y_cut = line.subs(X, 0)
    x_cut = sympy.solve(line, X)[0]
    return abs(x_cut * y_cut) / 2


@solver('m67_op_tangent_triangle')
def _op_tangent_triangle(c, t):
    return [exact(_tangent_triangle({'c': c, 't': t}), 'the area')]


@typed_slip('k67.triangle_half_area', 'm67_op_tangent_triangle')
def _slip_tangent_triangle(i):
    return [2 * _tangent_triangle(i)]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_primitives
# ---------------------------------------------------------------------------------------------------------------------

def check_f(i):
    a, form = _n(i['a']), i['form']
    if form == 'cos':
        return sympy.cos(a * X)
    if form == 'sin':
        return sympy.sin(a * X)
    if form == 'exp':
        return sympy.exp(a * X)
    return (a * X + _n(i['b'])) ** _n(i['n'])


@solver('m67_pr_check')
def _pr_check(form, a, b=None, n=None):
    f = check_f({'form': form, 'a': a, 'b': b, 'n': n})

    def test(text):
        try:
            return same_function(sympy.diff(option_fn(text), X), f)
        except (core.Cannot, TypeError, ValueError):
            return False
    return [core.Pick(test, 'a primitive of f')]


def _reverse(i, factor=False):
    n, k = _n(i['n']), _n(i['k'])
    if i['form'] == 'x':
        f, scale = X * (X ** 2 + k) ** n, 2
    else:
        f, scale = X ** 2 * (X ** 3 + k) ** n, 3
    value = sympy.integrate(f, (X, 0, 1))
    return value * scale if factor else value


@solver('m67_pr_reverse')
def _pr_reverse(form, n, k):
    return [exact(_reverse({'form': form, 'n': n, 'k': k}), 'F(1)')]


@typed_slip('k67.reverse_chain_factor', 'm67_pr_reverse')
@typed_slip('k67.reverse_chain_factor_n', 'm67_pr_reverse')
def _slip_reverse(i):
    return [_reverse(i, factor=True)]


@solver('m67_pr_find_k')
def _pr_find_k(a, b, c):
    k = sympy.Symbol('k')
    a, b, c = _n(a), _n(b), _n(c)
    gap = sympy.simplify((sympy.diff((a * X + k) * sympy.exp(b * X), X) - (a * b * X + c) * sympy.exp(b * X)) / sympy.exp(b * X))
    sols = sympy.solve(sympy.Poly(sympy.expand(gap), X).coeffs(), k)
    if not sols:
        raise core.Cannot('no k')
    return [exact(sols[k] if isinstance(sols, dict) else sols[0], 'k')]


@typed_slip('k67.product_rule_term_missing', 'm67_pr_find_k')
def _slip_find_k(i):
    return [_n(i['c']) / _n(i['b'])]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_definite_integral and 5p_integration_techniques
# ---------------------------------------------------------------------------------------------------------------------

def _di_f(i):
    a, form = _n(i['a']), i['form']
    b = _n(i.get('b') or 0)
    return {'exp': sympy.exp(a * X), 'recip': 1 / (a * X + b), 'cos': sympy.cos(a * X),
            'uprime': 2 * X / (X ** 2 + b)}[form]


@solver('m67_di_exact')
def _di_exact(form, a, lo, hi, b=0):
    i = {'form': form, 'a': a, 'b': b}
    return [exact(sympy.integrate(_di_f(i), (X, read_value(lo), read_value(hi))), 'the integral')]


@typed_slip('k67.primitive_times_a', 'm67_di_exact')
def _slip_di_exact(i):
    return [sympy.integrate(_n(i['a']) ** 2 * _di_f(i), (X, read_value(i['lo']), read_value(i['hi'])))]


def _odd(i, want=None):
    f, a = read_value(i['fn']), _n(i['a'])
    if sympy.simplify(f.subs(X, -X) + f) != 0:
        raise core.Cannot('not odd')
    if (want or i['want']) == 'integral':
        return sympy.integrate(f, (X, -a, a))
    return abs_area(f, -a, a)


@solver('m67_di_odd')
def _di_odd(fn, a, want):
    return [exact(_odd({'fn': fn, 'a': a, 'want': want}), want)]


@typed_slip('k67.odd_doubled', 'm67_di_odd')
def _slip_odd_doubled(i):
    return [2 * sympy.integrate(read_value(i['fn']), (X, 0, _n(i['a'])))]


@typed_slip('k67.area_signed', 'm67_di_odd')
def _slip_odd_signed(i):
    return [_odd(i, 'integral')]


def _unknown_end(i):
    t = sympy.Symbol('t', real=True)
    f = _n(i['p']) * X + _n(i['c'])
    return sorted(sympy.solve(sympy.integrate(f, (X, 0, t)) - _rat(i['k']), t), key=float)


@solver('m67_di_unknown_end')
def _di_unknown_end(p, c, k):
    pos = [r for r in _unknown_end({'p': p, 'c': c, 'k': k}) if r > 0]
    if len(pos) != 1:
        raise core.Cannot('one positive end expected')
    return [exact(pos[0], 'b')]


@typed_slip('k67.unknown_end_negative', 'm67_di_unknown_end')
def _slip_unknown_end(i):
    return [r for r in _unknown_end(i) if r < 0]


def _parts_wrong(n, k):
    """∫xⁿe^{kx} by parts with the second part added each time: xⁿe^{kx}/k + (n/k)·I_{n−1}."""
    if n == 0:
        return sympy.exp(k * X) / k
    return X ** n * sympy.exp(k * X) / k + sympy.Rational(n) / k * _parts_wrong(n - 1, k)


@solver('m67_it_parts2')
def _it_parts2(form, c):
    k = 1 if form == 'plus' else -1
    return [exact(sympy.integrate(X ** 2 * sympy.exp(k * X), (X, 0, _n(c))), 'the integral')]


@typed_slip('k67.parts_sign', 'm67_it_parts2')
def _slip_parts2(i):
    k = 1 if i['form'] == 'plus' else -1
    G = _parts_wrong(2, k)
    return [G.subs(X, _n(i['c'])) - G.subs(X, 0)]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_improper_volumes
# ---------------------------------------------------------------------------------------------------------------------

def improper(i):
    p = _rat(i['p'])
    v = sympy.integrate(X ** p, (X, 1, OO)) if i['end'] == 'inf' else sympy.integrate(X ** p, (X, 0, 1))
    return None if v in (OO, -OO) or not v.is_finite else v


_CONV = re.compile(r'converges to (-?\(?\d+\)?(?:/\(?\d+\)?)?)')


def convergence_option(text):
    t = core.norm_text(plain(str(text)))
    if 'diverges' in t:
        return None
    m = _CONV.search(t.replace(' ', ' '))
    if not m:
        raise core.Cannot(f'not a convergence option: {text!r}')
    return read_value(m.group(1).replace(' ', ''))


@solver('m67_iv_converges')
def _iv_converges(p, end):
    v = improper({'p': p, 'end': end})

    def test(text):
        try:
            got = convergence_option(text)
        except (core.Cannot, TypeError, ValueError):
            return False
        return got is None if v is None else (got is not None and sympy.simplify(got - v) == 0)
    return [core.Pick(test, 'converges or diverges')]


@solver('m67_iv_asym_end')
def _iv_asym_end(p, a):
    return [exact(sympy.integrate(X ** _rat(p), (X, 0, _n(a))), 'the integral')]


@typed_slip('k67.primitive_old_power', 'm67_iv_asym_end')
def _slip_asym_end(i):
    p = _rat(i['p'])
    return [_n(i['a']) ** (p + 1) / p]


def _solid(i, squared=True):
    form = i['form']
    if form == 'cone':
        y, lo, hi = _n(i['r']) * X / _n(i['h']), 0, _n(i['h'])
    elif form == 'sphere':
        R = _n(i['R'])
        y, lo, hi = sympy.sqrt(R ** 2 - X ** 2), -R, R
    else:
        R = _n(i['R'])
        y, lo, hi = sympy.sqrt(R ** 2 - X ** 2), _n(i['a']), R
    return sympy.integrate(y ** 2 if squared else y, (X, lo, hi))


@solver('m67_iv_solid')
def _iv_solid(form, r=None, h=None, R=None, a=None):
    return [exact(_solid({'form': form, 'r': r, 'h': h, 'R': R, 'a': a}), 'V / pi')]


@typed_slip('k67.volume_not_squared', 'm67_iv_solid')
def _slip_solid(i):
    return [_solid(i, squared=False)]


_RECT = {'recip': (1 / (1 + X ** 2), 0, 1), 'exp_sq': (sympy.exp(-X ** 2), 0, 1),
         'root_cube': (sympy.sqrt(1 + X ** 3), 0, 1), 'ln': (sympy.log(X), 1, 3)}


def _rect(i, side=None):
    f, a, b = _RECT[i['form']]
    n = int(i['n'])
    h = sympy.Rational(b - a, n)
    side = side or i['side']
    ks = range(n) if side == 'left' else range(1, n + 1)
    return sum(h * f.subs(X, a + h * k) for k in ks)


@solver('m67_iv_rect')
def _iv_rect(form, n, side):
    return [approx(_rect({'form': form, 'n': n, 'side': side}), 3)]


@typed_slip('k67.rect_wrong_ends', 'm67_iv_rect')
def _slip_rect(i):
    return [_rect(i, 'right' if i['side'] == 'left' else 'left')]


def over_under(i):
    """'big' or 'small': the rule with 4 strips against the integral itself, by numbers."""
    f, a, b = read_value(i['fn']), _n(i['a']), _n(i['b'])
    n = 4
    h = (b - a) / n
    ys = [f.subs(X, a + h * k) for k in range(n + 1)]
    est = {'left': h * sum(ys[:-1]), 'right': h * sum(ys[1:]),
           'trapezium': h * (sum(ys) - (ys[0] + ys[-1]) / 2),
           'middle': h * sum(f.subs(X, a + h * (k + sympy.Rational(1, 2))) for k in range(n))}[i['rule']]
    true = sympy.integrate(f, (X, a, b))
    gap = float(sympy.N(est - true, 30))
    if abs(gap) < 1e-12:
        raise core.Cannot('the estimate is exact')
    return 'big' if gap > 0 else 'small'


@solver('m67_iv_over_under')
def _iv_over_under(fn, a, b, rule):
    word = 'too ' + over_under({'fn': fn, 'a': a, 'b': b, 'rule': rule})
    return [core.Pick(lambda t, w=word: w in core.norm_text(plain(str(t))), word)]
