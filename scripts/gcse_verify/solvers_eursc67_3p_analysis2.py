"""Solvers for the second-wave S7 3P analysis kinds (Phase 3b), from the recorded inputs only.

See ``solvers_eursc_maths67`` for the rules and the atoms. Every function here is written from the maths and imports
nothing from the generators: derivatives and integrals by SymPy, crossings and turning points by bisection, and the
options of the choice kinds read back from their text (TeX or plain) by the readers below, which the option slips in
``mcq_notes_s67`` share.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction

import sympy

from . import core
from .latex import plain
from .registry import fr, solver
from .solvers_eursc_maths67 import X, approx_sf, exact, function_pick, read_value, typed_slip

F = Fraction
T = sympy.Symbol('t', real=True)


def _rat(v):
    v = fr(v)
    return sympy.Rational(v.numerator, v.denominator)


def _num(v):
    return float(fr(v))


def _flat(text):
    """TeX or plain text without delimiters, braces, sizing commands or spaces; ×/\\times as *, \\lt/\\gt as < >,
    \\leq/\\geq as ≤ ≥."""
    t = str(text)
    for a, b in ((r'\(', ''), (r'\)', ''), (r'\displaystyle', ''), (r'\left', ''), (r'\right', ''), (r'\,', ''),
                 (r'\times', '*'), ('×', '*'), (r'\leq', '≤'), (r'\le', '≤'), (r'\geq', '≥'), (r'\ge', '≥'),
                 (r'\lt', '<'), (r'\gt', '>'), ('−', '-'), (r'\dfrac', r'\frac')):
        t = t.replace(a, b)
    return re.sub(r'[\s{}]', '', t)


def _poly(i):
    """The polynomial from the recorded coefficients p3, p2, p1, p0."""
    return sum(_rat(i.get(f'p{k}', 0) or 0) * X ** k for k in range(4))


# ---------------------------------------------------------------------------------------------------------------------
# 3p_functions_review
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_fr3_rate_point')
def _fr3_rate_point(fn, a=None, form=None, v=None):
    if form == 'when':
        sols = [s for s in sympy.solve(sympy.Eq(sympy.diff(read_value(fn), X), _rat(v)), X) if s > 0]
        if len(sols) != 1:
            raise core.Cannot('no single moment')
        return [exact(sols[0], 't')]
    return [exact(sympy.diff(read_value(fn), X).subs(X, _rat(a)), "f'(a)")]


@typed_slip('k67.speed_constant_dropped', 'm67_fr3_rate_point')
def _slip_speed_constant(i):
    # s′(t) = 2at + b solved without the b
    if i.get('form') != 'when':
        return []
    lead = sympy.Poly(read_value(i['fn']), X).LC()
    return [_rat(i['v']) / (2 * lead)]


@typed_slip('k67.rate_is_value', 'm67_fr3_rate_point')
def _slip_rate_value(i):
    return [read_value(i['fn']).subs(X, _rat(i['a']))]


@typed_slip('k67.rate_average_for_instant', 'm67_fr3_rate_point')
def _slip_rate_average(i):
    f, a = read_value(i['fn']), _rat(i['a'])
    return [(f.subs(X, a) - f.subs(X, 0)) / a]


def _tangent(f, a, with_point=True):
    m = sympy.diff(f, X).subs(X, a)
    return m * (X - a) + (f.subs(X, a) if with_point else 0)


@solver('m67_fr3_tangent')
def _fr3_tangent(fn, a=None, form=None, m=None, k=None):
    f = read_value(fn)
    if form == 'parallel':
        xs = sympy.solve(sympy.Eq(sympy.diff(f, X), _rat(m)), X)
        if len(xs) != 1:
            raise core.Cannot('no single point of contact')
        return [function_pick(_tangent(f, xs[0]), 'the tangent')]
    return [function_pick(_tangent(f, _rat(a)), 'the tangent')]


@typed_slip('k67.tangent_is_the_line', 'm67_fr3_tangent')
def _slip_tangent_line(i):
    return [function_pick(_rat(i['m']) * X + _rat(i['k']), 'the given line')] if i.get('form') == 'parallel' else []


@typed_slip('k67.tangent_point_forgotten', 'm67_fr3_tangent')
def _slip_fr3_tangent(i):
    if i.get('form') == 'parallel':
        return []
    return [function_pick(_tangent(read_value(i['fn']), _rat(i['a']), with_point=False), 'no f(a)')]


def _extrema(i):
    """{'maximum': x, 'minimum': x} for a cubic with two turning points, from the sign of f''."""
    f = _poly(i)
    out = {}
    for z in sympy.solve(sympy.diff(f, X), X):
        if not z.is_real:
            continue
        curv = sympy.diff(f, X, 2).subs(X, z)
        if curv == 0:
            raise core.Cannot('a stationary point of inflexion')
        out['maximum' if curv < 0 else 'minimum'] = z
    if len(out) != 2:
        raise core.Cannot('no local maximum and minimum')
    return f, out


def _quartic(i):
    # x⁴ − 2a²x² + c: minima at ±a, a maximum at 0
    a, c = _rat(i['a']), _rat(i['c'])
    f = X ** 4 - 2 * a * a * X ** 2 + c
    vals = {}
    for z in sympy.solve(sympy.diff(f, X), X):
        kind = 'maximum' if sympy.diff(f, X, 2).subs(X, z) < 0 else 'minimum'
        vals.setdefault(kind, set()).add((z, f.subs(X, z)))
    return vals


@solver('m67_fr3_extremum')
def _fr3_extremum(want, form=None, **coefs):
    if form == 'quartic':
        hits = {v for _, v in _quartic(coefs).get(want, set())}
        if len(hits) != 1:
            raise core.Cannot('no single local value')
        return [exact(hits.pop(), f'the local {want} value')]
    f, ex = _extrema(coefs)
    return [exact(f.subs(X, ex[want]), f'the local {want} value')]


@typed_slip('k67.extremum_x_not_value', 'm67_fr3_extremum')
def _slip_fr3_ext_x(i):
    if i.get('form') == 'quartic':
        return [z for z, _ in _quartic(i).get(i['want'], set()) if z > 0]
    return [_extrema(i)[1][i['want']]]


@typed_slip('k67.extremum_max_min', 'm67_fr3_extremum')
def _slip_fr3_ext_other(i):
    if i.get('form') == 'quartic':
        other = 'maximum' if i['want'] == 'minimum' else 'minimum'
        return sorted({v for _, v in _quartic(i).get(other, set())})
    f, ex = _extrema(i)
    return [f.subs(X, ex['minimum' if i['want'] == 'maximum' else 'maximum'])]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_exponential_function
# ---------------------------------------------------------------------------------------------------------------------

_POW = re.compile(r'^(?:y=)?(?:(?P<C>[\d.]+)\*)?(?P<A>[\d.]+)\^(?P<s>-?)x$')
_EXPF = re.compile(r'^(?:y=)?(?P<C>[\d.]*)\*?e\^(?P<a>-?[\d.]*)x$')


def growth_model(text):
    """(start value C, factor per step of x, written with a negative exponent?) of y = C·Aˣ, C·A⁻ˣ or K·e^(ax)."""
    t = _flat(text)
    m = _EXPF.match(t)
    if m:
        a = m.group('a')
        a = -1.0 if a == '-' else (1.0 if a == '' else float(a))
        return float(m.group('C') or 1), math.exp(a), False
    m = _POW.match(t)
    if m:
        A = float(m.group('A'))
        neg = m.group('s') == '-'
        return float(m.group('C') or 1), (1 / A if neg else A), neg
    raise core.Cannot(f'not a growth model: {text!r}')


def growth_kind(text):
    _, factor, _ = growth_model(text)
    if abs(factor - 1) < 1e-12:
        raise core.Cannot('a constant model')
    return 'growth' if factor > 1 else 'decay'


@solver('m67_ex3_growth_decay')
def _ex3_growth_decay(ask):
    def test(text):
        try:
            return growth_kind(text) == ask
        except core.Cannot:
            return False
    return [core.Pick(test, f'the model of exponential {ask}')]


def _grad(i, chain=True):
    K, a, b, x = (_num(i[k]) for k in ('K', 'a', 'b', 'x'))
    return (a if chain else 1) * K * math.exp(a * x + b)


@solver('m67_ex3_gradient')
def _ex3_gradient(K, a, b, x):
    return [approx_sf(_grad({'K': K, 'a': a, 'b': b, 'x': x}), 3)]


@typed_slip('k67.chain_forgot_inner', 'm67_ex3_gradient')
def _slip_ex3_gradient(i):
    return [_grad(i, chain=False)]


def exp_power_crossings(n):
    """The two positive x with eˣ = xⁿ (n ≥ 3), from x = n·ln x by bisection."""
    n = int(n)
    h = lambda x: x - n * math.log(x)                 # noqa: E731
    roots, x, step = [], 0.5, 0.01
    while x < 200 and len(roots) < 3:
        if h(x) * h(x + step) < 0:
            lo, hi = x, x + step
            for _ in range(80):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if (h(lo) > 0) == (h(mid) > 0) else (lo, mid)
            roots.append((lo + hi) / 2)
        x += step
    if len(roots) != 2:
        raise core.Cannot(f'{len(roots)} crossings')
    return roots


_CMP = re.compile(r'^(e\^x|x\^(\d))>(e\^x|x\^(\d))for(all)?(?:x>(-?[\d.]+)|(-?[\d.]+)<x<(-?[\d.]+))$')


def _unit(text):
    """The unit of the last place of a number written as text: 12.7 -> 0.1, 1.30 -> 0.01, 5 -> 1."""
    return 10.0 ** -len(text.split('.')[1]) if '.' in text else 1.0


def compare_statement(text):
    """(the larger: 'e' or 'p', lo, hi, the rounding unit of the ends) from 'eˣ > xⁿ for x > c' or 'for a < x < b'
    (hi None for no end)."""
    m = _CMP.match(_flat(plain(str(text))))
    if not m:
        raise core.Cannot(f'not a comparison: {text!r}')
    big = 'e' if m.group(1) == 'e^x' else 'p'
    if m.group(6) is not None:
        return big, float(m.group(6)), None, _unit(m.group(6))
    return big, float(m.group(7)), float(m.group(8)), max(_unit(m.group(7)), _unit(m.group(8)))


def statement_true(n, big, lo, hi, unit=0.01):
    """Whether e^x > x^n (big 'e') or x^n > e^x (big 'p') at every sample inside ]lo, hi[, with the ends read as
    rounded GDC values (one unit of the last place of play)."""
    n = int(n)
    a, b = lo + unit, (hi - unit if hi is not None else lo + 200)
    if b <= a:
        return False
    k = 400
    for j in range(k + 1):
        x = a + (b - a) * j / k
        gap = x - n * math.log(x)                     # > 0 exactly when e^x > x^n
        if (gap > 0) != (big == 'e'):
            return False
    return True


@solver('m67_ex3_compare')
def _ex3_compare(n, x1, x2):
    c1, c2 = exp_power_crossings(n)
    if abs(c1 - _num(x1)) > _unit(str(x1)) / 2 + 1e-9 or abs(c2 - _num(x2)) > _unit(str(x2)) / 2 + 1e-9:
        raise core.Cannot('the crossings given are not those of the GDC')

    def test(text):
        try:
            return statement_true(n, *compare_statement(text))
        except core.Cannot:
            return False
    return [core.Pick(test, 'the true statement')]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_natural_logarithm
# ---------------------------------------------------------------------------------------------------------------------

def ineq_set(text):
    """An inequality in x (a < x < b, x < b, x ≥ a, ...) as a SymPy set."""
    t = _flat(plain(str(text)))
    m = re.fullmatch(r'(-?[\d.]+)([<≤])x([<≤])(-?[\d.]+)', t)
    if m:
        return sympy.Interval(_rat(m.group(1)), _rat(m.group(4)), m.group(2) == '<', m.group(3) == '<')
    m = re.fullmatch(r'x([<≤>≥])(-?[\d.]+)', t)
    if m:
        v, op = _rat(m.group(2)), m.group(1)
        if op in '<≤':
            return sympy.Interval(-sympy.oo, v, True, op == '<')
        return sympy.Interval(v, sympy.oo, op == '>', True)
    raise core.Cannot(f'not an inequality: {text!r}')


def ln_sign_set(a, want):
    """Where ln(x − a) is negative or positive: solved from u = x − a, 0 < u < 1 or u > 1."""
    x = sympy.Symbol('x', real=True)
    rel = sympy.log(x - _rat(a)) < 0 if want == 'negative' else sympy.log(x - _rat(a)) > 0
    return sympy.solveset(rel, x, sympy.Interval.open(_rat(a), sympy.oo))


@solver('m67_ln3_sign')
def _ln3_sign(a, want):
    target = ln_sign_set(a, want)

    def test(text):
        try:
            return ineq_set(text) == target
        except core.Cannot:
            return False
    return [core.Pick(test, f'where ln is {want}')]


def _ln_point(a):
    return read_value(a)


@solver('m67_ln3_tangent')
def _ln3_tangent(k, a):
    f = _rat(k) * sympy.log(X)
    return [function_pick(_tangent(f, _ln_point(a)), 'the tangent')]


@typed_slip('k67.tangent_point_forgotten', 'm67_ln3_tangent')
def _slip_ln3_tangent(i):
    f = _rat(i['k']) * sympy.log(X)
    return [function_pick(_tangent(f, _ln_point(i['a']), with_point=False), 'no f(a)')]


@solver('m67_ln3_convert')
def _ln3_convert(C, A, k):
    return [approx_sf(int(k) * sympy.log(_rat(A)), 3)]


@typed_slip('k67.convert_a_minus_one', 'm67_ln3_convert')
def _slip_ln3_convert_rate(i):
    return [int(i['k']) * (_rat(i['A']) - 1)]


@typed_slip('k67.convert_power_forgotten', 'm67_ln3_convert')
def _slip_ln3_convert_power(i):
    return [sympy.log(_rat(i['A']))]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_exp_log_models
# ---------------------------------------------------------------------------------------------------------------------

def transformation(i):
    """The one change from e^x or ln x to k·f(a(x + b)): ('shift_x', d) with d > 0 to the right, ('stretch_y', k),
    ('stretch_x', 1/a) or ('reflect', 'x' / 'y')."""
    k, a, b = fr(i['k']), fr(i['a']), fr(i['b'])
    changed = [k != 1, a != 1, b != 0]
    if sum(changed) != 1:
        raise core.Cannot('not exactly one change')
    if b != 0:
        return 'shift_x', -b
    if k == -1:
        return 'reflect', 'x'
    if k != 1:
        if k < 0:
            raise core.Cannot('a stretch and a reflection')
        return 'stretch_y', k
    if a == -1:
        return 'reflect', 'y'
    if a < 0:
        raise core.Cannot('a stretch and a reflection')
    return 'stretch_x', 1 / a


def transformation_of(text):
    t = core.norm_text(plain(str(text)))
    m = re.fullmatch(r'a shift of ([\d./]+) (to the left|to the right|upwards|downwards)', t)
    if m:
        d = fr(m.group(1))
        return {'to the left': ('shift_x', -d), 'to the right': ('shift_x', d), 'upwards': ('shift_y', d),
                'downwards': ('shift_y', -d)}[m.group(2)]
    m = re.fullmatch(r'a (vertical|horizontal) stretch by ([\d./]+)', t)
    if m:
        return ('stretch_y' if m.group(1) == 'vertical' else 'stretch_x'), fr(m.group(2))
    m = re.fullmatch(r'a reflection in the ([xy])-axis', t)
    if m:
        return 'reflect', m.group(1)
    raise core.Cannot(f'not a transformation: {text!r}')


@solver('m67_em3_params')
def _em3_params(base, k, a, b):
    want = transformation({'k': k, 'a': a, 'b': b})

    def test(text):
        try:
            return transformation_of(text) == want
        except core.Cannot:
            return False
    return [core.Pick(test, f'the transformation {want}')]


def _factor(i):
    a, n = _num(i['a']), int(i['n'])
    return math.exp(a * n)


@solver('m67_em3_factor')
def _em3_factor(K, a, want, n):
    f = _factor({'a': a, 'n': n})
    return [approx_sf(f if want == 'factor_n' else (f - 1) * 100, 3)]


@typed_slip('k67.factor_one_period', 'm67_em3_factor')
def _slip_em3_one(i):
    return [math.exp(_num(i['a']))]


@typed_slip('k67.rate_as_factor', 'm67_em3_factor')
def _slip_em3_rate(i):
    return [_num(i['a']) * 100]


@typed_slip('k67.percent_added', 'm67_em3_factor')
def _slip_em3_added(i):
    return [int(i['n']) * (math.exp(_num(i['a'])) - 1) * 100]


def log_line(i):
    """(m, p) of ln y = mt + p, from the line or from its two points."""
    if i.get('m') is not None:
        return _rat(i['m']), _rat(i['p'])
    t1, l1, t2, l2 = (_rat(i[k]) for k in ('t1', 'l1', 't2', 'l2'))
    m = (l2 - l1) / (t2 - t1)
    return m, l1 - m * t1


def model_of(text):
    """A model option y = ... in t, as a SymPy function of x."""
    t = plain(str(text)).replace(' ', '').replace('×', '*')
    t = t.split('=', 1)[1] if '=' in t else t
    t = re.sub(r'e\^(-?[\d.]*t)', r'e^(\1)', t).replace('t', '*x').replace('(*x', '(x').replace('**x', '*x')
    t = re.sub(r'(\d)\*?e\^', r'\1*e^', t)
    return read_value(t.lstrip('*'))


@solver('m67_em3_log_scale')
def _em3_log_scale(m=None, p=None, t1=None, l1=None, t2=None, l2=None):
    mm, pp = log_line({'m': m, 'p': p, 't1': t1, 'l1': l1, 't2': t2, 'l2': l2})
    target = sympy.exp(mm * X + pp)

    def test(text):
        from .solvers_eursc_maths67 import same_function
        try:
            return same_function(model_of(text), target)
        except (core.Cannot, TypeError, ValueError, ZeroDivisionError):
            return False
    return [core.Pick(test, 'y = e^p e^(mt)')]


def change_model(i):
    form, a = i['form'], _rat(i['a'])
    if form in ('exp_growth', 'exp_decay'):
        return _rat(i['K']) * sympy.exp(a * T)
    if form == 'limited':
        return _rat(i['L']) - _rat(i['C']) * sympy.exp(-a * T)
    return _rat(i['L']) / (1 + _rat(i['c']) * sympy.exp(-a * T))


def change_want(i):
    """('increases'/'decreases', the speeds in order ('faster'/'slower'), where it switches) for t ≥ 0, by the signs of
    N′ and N″ on a grid of t."""
    f = change_model(i)
    d1, d2 = sympy.lambdify(T, sympy.diff(f, T)), sympy.lambdify(T, sympy.diff(f, T, 2))
    ts = [j / 20 for j in range(0, 2001)]
    ups = {d1(t) > 0 for t in ts}
    if len(ups) != 1:
        raise core.Cannot('the direction changes')
    up = ups.pop()
    speeds, switch = [], None
    for t in ts:
        bends_up = d2(t) > 0
        speed = 'faster' if bends_up == up else 'slower'
        if not speeds or speeds[-1] != speed:
            if speeds:
                lo, hi = t - 0.05, t
                for _ in range(60):
                    mid = (lo + hi) / 2
                    lo, hi = (mid, hi) if (d2(mid) > 0) == (d2(lo) > 0) else (lo, mid)
                switch = (lo + hi) / 2
            speeds.append(speed)
    return ('increases' if up else 'decreases'), tuple(speeds), switch


def change_of(text):
    t = core.norm_text(plain(str(text)))
    direction = 'increases' if 'increases' in t else ('decreases' if 'decreases' in t else None)
    if direction is None:
        raise core.Cannot(f'not a description of change: {text!r}')
    marks = sorted([(m.start(), 'faster') for m in re.finditer('faster and faster', t)]
                   + [(m.start(), 'slower') for m in re.finditer('more and more slowly', t)])
    m = re.search(r'until t ≈ ([\d.]+)', t)
    return direction, tuple(s for _, s in marks), (float(m.group(1)) if m else None)


def same_change(got, want):
    if got[0] != want[0] or got[1] != want[1]:
        return False
    if want[2] is None or got[2] is None:
        return want[2] is None and got[2] is None
    return abs(got[2] - want[2]) <= 0.01 * max(1.0, abs(want[2]))


@solver('m67_em3_change')
def _em3_change(form, a, K=None, L=None, C=None, c=None, ts=None):
    want = change_want({'form': form, 'a': a, 'K': K, 'L': L, 'C': C, 'c': c})

    def test(text):
        try:
            return same_change(change_of(text), want)
        except core.Cannot:
            return False
    return [core.Pick(test, f'it {want[0]}, {want[1]}')]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_area_approximation
# ---------------------------------------------------------------------------------------------------------------------

def rect_sum(f, a, b, n, rule):
    h = (b - a) / n
    xs = [a + h * j for j in (range(n) if rule == 'left' else range(1, n + 1))]
    return h * sum(f.subs(X, x) for x in xs)


def over_under_h(i):
    """('big'/'small', 'closer'/'further'): the sum against the integral, and the sum with half the width."""
    f, a, b, n = read_value(i['fn']), _rat(i['a']), _rat(i['b']), int(i['n'])
    true = sympy.integrate(f, (X, a, b))
    e1 = float(sympy.N(rect_sum(f, a, b, n, i['rule']) - true, 30))
    e2 = float(sympy.N(rect_sum(f, a, b, 2 * n, i['rule']) - true, 30))
    if abs(e1) < 1e-12:
        raise core.Cannot('the sum is exact')
    return ('big' if e1 > 0 else 'small'), ('closer' if abs(e2) < abs(e1) else 'further')


def ou_of(text):
    t = core.norm_text(plain(str(text)))
    side = 'big' if t.startswith('too big') else ('small' if t.startswith('too small') else None)
    effect = 'closer' if 'closer' in t else ('further' if 'further' in t else None)
    if side is None or effect is None:
        raise core.Cannot(f'not an estimate: {text!r}')
    return side, effect


@solver('m67_aa_over_under')
def _aa_over_under(fn, a, b, rule, n):
    want = over_under_h({'fn': fn, 'a': a, 'b': b, 'rule': rule, 'n': n})

    def test(text):
        try:
            return ou_of(text) == want
        except core.Cannot:
            return False
    return [core.Pick(test, f'too {want[0]}, {want[1]}')]


def _table(i):
    return int(i['h']), [int(v) for v in str(i['vs']).split(',')]


@solver('m67_aa_table')
def _aa_table(h, vs, rule):
    h, ys = _table({'h': h, 'vs': vs})
    if rule == 'left':
        return [F(h * sum(ys[:-1]))]
    return [F(h, 2) * (ys[0] + 2 * sum(ys[1:-1]) + ys[-1])]


@typed_slip('k67.left_last_included', 'm67_aa_table')
@typed_slip('k67.trapezium_ends_doubled', 'm67_aa_table')
def _slip_table_all(i):
    h, ys = _table(i)
    return [F(h * sum(ys))]


@typed_slip('k67.strip_width_forgotten', 'm67_aa_table')
def _slip_table_width(i):
    return [F(sum(_table(i)[1][:-1]))]


@typed_slip('k67.trapezium_no_half', 'm67_aa_table')
def _slip_table_half(i):
    h, ys = _table(i)
    return [F(h) * (ys[0] + 2 * sum(ys[1:-1]) + ys[-1])]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_integration
# ---------------------------------------------------------------------------------------------------------------------

def _primitive(fn):
    f = read_value(fn)
    return sympy.integrate(f.subs(X, T), T).subs(T, X)


@solver('m67_in3_prim_point')
def _in3_prim_point(form, fn, x0, y0):
    G = _primitive(fn)
    C = _rat(y0) - G.subs(X, _rat(x0))
    return [function_pick(G + C, 'F through the point')]


@typed_slip('k67.primitive_no_constant', 'm67_in3_prim_point')
def _slip_prim_point_c(i):
    return [function_pick(_primitive(i['fn']), 'no constant')]


@typed_slip('k67.primitive_point_value', 'm67_in3_prim_point')
def _slip_prim_point_y(i):
    return [function_pick(_primitive(i['fn']) + _rat(i['y0']), 'C = y0')]


def between(i):
    """(the area between the two graphs, the meeting points, top − bottom)."""
    f, g = read_value(i['fn']), read_value(i['gn'])
    xs = sorted(sympy.solve(sympy.Eq(f, g), X), key=float)
    if len(xs) != 2:
        raise core.Cannot(f'{len(xs)} meeting points')
    mid = (xs[0] + xs[1]) / 2
    top = (f - g) if (f - g).subs(X, mid) > 0 else (g - f)
    return sympy.integrate(top, (X, xs[0], xs[1])), xs, top


@solver('m67_in3_between')
def _in3_between(fn, gn):
    return [exact(between({'fn': fn, 'gn': gn})[0], 'the area')]


@typed_slip('k67.area_between_order', 'm67_in3_between')
def _slip_between_signed(i):
    return [-between(i)[0]]


@typed_slip('k67.area_wrong_ends', 'm67_in3_between')
def _slip_between_ends(i):
    _, xs, top = between(i)
    return [sympy.integrate(top, (X, 0, xs[1]))]


_INT = re.compile(r'^\\?int_(-?[\d.]+)\^(-?[\d.]+)(.+?)dx$')


def integral_option(text):
    """(lo, hi, integrand) of an option ∫ from lo to hi of |f(x)|, f(x), |f(x) − g(x)| or (f(x) − g(x))."""
    t = _flat(plain(str(text))).replace('∫', 'int')
    m = _INT.match(t)
    if not m:
        raise core.Cannot(f'not an integral: {text!r}')
    body = m.group(3)
    if body.startswith('(') and body.endswith(')'):
        body = body[1:-1]
    if body not in ('|f(x)|', 'f(x)', '|f(x)-g(x)|', 'f(x)-g(x)'):
        raise core.Cannot(f'not an integrand: {body!r}')
    return _rat(m.group(1)), _rat(m.group(2)), body


def integral_value(i, lo, hi, body):
    """The integral of the option: the polynomial f, f − g or their absolute value, by exact pieces between the real
    roots (where the sign can change)."""
    f = read_value(i['fn'])
    g = read_value(i['gn']) if i.get('gn') else sympy.Integer(0)
    h = sympy.expand(f - g if 'g' in body else f)
    if not body.startswith('|'):
        return float(sympy.integrate(h, (X, lo, hi)))
    roots = sorted({z for z in sympy.Poly(h, X).real_roots() if lo < z < hi}, key=float)
    edges = [lo] + roots + [hi]
    return float(sum(abs(sympy.integrate(h, (X, a, b))) for a, b in zip(edges, edges[1:])))


def region_area(i):
    """The area of the region: |f| from lo to hi, or |f − g| between the first and the last meeting point."""
    f = read_value(i['fn'])
    if not i.get('gn'):
        return integral_value(i, _rat(i['lo']), _rat(i['hi']), '|f(x)|')
    g = read_value(i['gn'])
    xs = sorted((z for z in sympy.solve(sympy.Eq(f, g), X) if z.is_real), key=float)
    if len(xs) < 2:
        raise core.Cannot('the graphs do not enclose a region')
    return integral_value(i, xs[0], xs[-1], '|f(x)-g(x)|')


@solver('m67_in3_gdc_setup')
def _in3_gdc_setup(fn, gn=None, lo=None, hi=None):
    i = {'fn': fn, 'gn': gn, 'lo': lo, 'hi': hi}
    area = region_area(i)

    def test(text):
        try:
            return abs(integral_value(i, *integral_option(text)) - area) < 1e-9 * max(1.0, area)
        except core.Cannot:
            return False
    return [core.Pick(test, 'the integral of the area')]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_integration_applications
# ---------------------------------------------------------------------------------------------------------------------

def _speeds(i):
    v, T_end = read_value(i['fn']), _rat(i['T'])
    zeros = sorted(z for z in sympy.solve(v, X) if z.is_real and 0 < z < T_end)
    edges = [sympy.Integer(0)] + zeros + [T_end]
    dist = sum(abs(sympy.integrate(v, (X, p, q))) for p, q in zip(edges, edges[1:]))
    return v, T_end, dist


@solver('m67_ia_average')
def _ia_average(fn, T):
    v, T_end, dist = _speeds({'fn': fn, 'T': T})
    return [exact(dist / T_end, 'the average speed')]


@typed_slip('k67.average_not_divided', 'm67_ia_average')
def _slip_avg_not_divided(i):
    return [_speeds(i)[2]]


@typed_slip('k67.average_of_ends', 'm67_ia_average')
def _slip_avg_ends(i):
    v, T_end, _ = _speeds(i)
    return [(v.subs(X, 0) + v.subs(X, T_end)) / 2]


@typed_slip('k67.average_velocity_for_speed', 'm67_ia_average')
def _slip_avg_velocity(i):
    v, T_end, _ = _speeds(i)
    return [sympy.integrate(v, (X, 0, T_end)) / T_end]


def _arc(i, form='full'):
    f, a, b = read_value(i['fn']), _rat(i['a']), _rat(i['b'])
    d = sympy.diff(f, X)
    body = {'full': sympy.sqrt(1 + d ** 2), 'no_one': sympy.Abs(d), 'no_square': sympy.sqrt(1 + d)}[form]
    return float(sympy.Integral(body, (X, a, b)).evalf(30))


@solver('m67_ia_arc_gdc')
def _ia_arc_gdc(fn, a, b):
    return [approx_sf(_arc({'fn': fn, 'a': a, 'b': b}), 3)]


@typed_slip('k67.arc_one_forgotten', 'm67_ia_arc_gdc')
def _slip_arc_one(i):
    return [_arc(i, 'no_one')]


@typed_slip('k67.arc_not_squared', 'm67_ia_arc_gdc')
def _slip_arc_square(i):
    return [_arc(i, 'no_square')]
