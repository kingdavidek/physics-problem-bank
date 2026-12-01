"""Solvers for the European School's own maths kinds (docs/EURSC_MATHS_S4_S5_PLAN.md, Phases 2 and 3).

The generators live in ``generators/eursc/maths_kinds_algebra.py``, ``_geometry.py`` and ``_stats.py`` (S4) and in
the same three modules with an ``_s5`` suffix (S5); each records the numbers it printed with ``record('es_...', ...)``.
Every solver here works the answer out again from those inputs, written from the maths and importing nothing from the
generators (the independence rule of the GCSE verification).
A solver returns the expected answer atoms: a Fraction, an ``Approx`` for a rounded value, a ``Surd``, or a ``Pick``
(a test on the key or option text) where the answer is a set, a list, a point, an expression or a choice of words.
Solvers registered with ``problem=True`` read the problem only to tell a typed answer from an option.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction

from . import core
from .registry import diagram, fr, solver
from .solvers_loci import _steps_verdicts
from .solvers_number import eval_expression

F = Fraction
_MINUS = str.maketrans({'−': '-', '–': '-'})
_SUPERS = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻', '0123456789-')


def _clean(text):
    return str(text).translate(_MINUS).strip()


def _num(text):
    t = _clean(text).replace(' ', '')
    return F(t)


def _is_option(p):
    return bool(p.get('options'))


def _point_of(text):
    """(a, b) from '(3, −2)' or '3|-2'."""
    t = _clean(text)
    m = re.fullmatch(r'\(?\s*(-?[\d./]+)\s*[,|]\s*(-?[\d./]+)\s*\)?', t)
    return None if not m else (F(m.group(1)), F(m.group(2)))


def _point_pick(target, what):
    target = tuple(F(v) for v in target)
    return core.Pick(lambda t: _point_of(t) == target, f'{what} is {tuple(str(v) for v in target)}')


def _vector_answer(p, target, what):
    if _is_option(p):
        return [_point_pick(target, what)]
    return [F(target[0]), F(target[1])]


def _sqrt_exact(n):
    n = F(n)
    a, b = math.isqrt(n.numerator), math.isqrt(n.denominator)
    if a * a == n.numerator and b * b == n.denominator:
        return F(a, b)
    return None


def _median(values):
    v = sorted(F(x) for x in values)
    m = len(v) // 2
    return v[m] if len(v) % 2 else (v[m - 1] + v[m]) / 2


def _words(test, desc):
    return core.Pick(lambda t: test(core.norm_text(t)), desc)


# ─────────────────────────────────────────────────────────────────────────────
# number
# ─────────────────────────────────────────────────────────────────────────────

@solver('es_frac_op')
def _frac_op(a, b, c, d, op):
    x, y = F(a, b), F(c, d)
    return [{'add': x + y, 'sub': x - y, 'mul': x * y}[op]]


@solver('es_diagonal')
def _diagonal(a, b):
    n = a * a + b * b
    k = max(j for j in range(1, math.isqrt(n) + 1) if n % (j * j) == 0)
    return [core.Surd(k, n // (k * k))]


@solver('es_exact_side')
def _exact_side(area):
    def test(t):
        m = re.fullmatch(r'√\s*(\d+)\s*(?:cm)?', _clean(t))
        return bool(m) and int(m.group(1)) == area
    return [core.Pick(test, f'the exact side is √{area} cm (no rounded decimal)')]


@solver('es_sigma')
def _sigma(a, b, power, lo, hi):
    return [F(sum(a * k ** power + b for k in range(lo, hi + 1)))]


@solver('es_delta')
def _delta(first, final):
    return [fr(final) - fr(first)]


@solver('es_decimal_fraction')
def _decimal_fraction(decimal_word):
    return [F(_clean(decimal_word))]


@solver('es_recurring_fraction')
def _recurring_fraction(fixed_word, rep_word):
    m, r = len(fixed_word), len(rep_word)
    head = F(int(fixed_word), 10 ** m) if fixed_word else F(0)
    return [head + F(int(rep_word), (10 ** r - 1) * 10 ** m)]


@solver('es_terminating')
def _terminating(a, b):
    d = F(a, b).denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    word = 'terminating' if d == 1 else 'recurring'
    return [_words(lambda t: word in t and ('recurring' if word == 'terminating' else 'terminating') not in t,
                   f'a/b in lowest terms is {word}')]


_SET_ORDER = ('ℕ', 'ℤ', 'ℚ', 'ℝ')


def _smallest_set(form, **i):
    if form == 'int':
        v = i['value']
        return 0 if v >= 0 else 1
    if form == 'frac':
        x = F(i['p'], i['q'])
        return 2 if x.denominator != 1 else (0 if x >= 0 else 1)
    if form == 'decimal':
        x = F(_clean(i['decimal_word']))
        return 2 if x.denominator != 1 else (0 if x >= 0 else 1)
    if form == 'root':
        r = _sqrt_exact(i['rad'])
        if r is None:
            return 3
        return 0 if i.get('sign', 1) > 0 else 1
    if form == 'pi':
        return 3
    raise core.Cannot(f'unknown number form {form!r}')


@solver('es_number_set')
def _number_set(form, **i):
    want = _SET_ORDER[_smallest_set(form, **i)]
    return [core.Pick(lambda t: _clean(t) == want, f'the smallest set is {want}')]


@solver('es_abs_root')
def _abs_root(a, b):
    return [abs(fr(a) - fr(b))]


# ─────────────────────────────────────────────────────────────────────────────
# proportion
# ─────────────────────────────────────────────────────────────────────────────

def _prop_kind(xs, ys):
    xs, ys = [fr(x) for x in xs], [fr(y) for y in ys]
    if len({y / x for x, y in zip(xs, ys)}) == 1:
        return 'direct'
    if len({y * x for x, y in zip(xs, ys)}) == 1:
        return 'inverse'
    return 'neither'


@solver('es_prop_table')
def _prop_table(xs, ys):
    kind = _prop_kind(xs, ys)
    if kind == 'direct':
        return [_words(lambda t: 'directly' in t, 'y ÷ x is constant: direct proportion')]
    if kind == 'inverse':
        return [_words(lambda t: 'inversely' in t, 'x × y is constant: inverse proportion')]
    return [_words(lambda t: t == 'neither', 'neither the quotient nor the product is constant')]


def _prop_y(kind, x1, y1, x2):
    x1, y1, x2 = fr(x1), fr(y1), fr(x2)
    return y1 / x1 * x2 if kind == 'direct' else y1 * x1 / x2


@solver('es_prop_missing')
def _prop_missing(kind, x1, y1, ask, x2=None, y2=None):
    if ask == 'y':
        return [_prop_y(kind, x1, y1, x2)]
    x1, y1, y2 = fr(x1), fr(y1), fr(y2)
    return [y2 / (y1 / x1) if kind == 'direct' else y1 * x1 / y2]


@solver('es_prop_value')
def _prop_value(kind, x1, y1, x2):
    return [_prop_y(kind, x1, y1, x2)]


@solver('es_prop_graph')
def _prop_graph(kind, x1, y1, x2):
    return [_prop_y(kind, x1, y1, x2)]


def _formula_fn(text):
    """A function x -> y for 'y = 3x', 'y = 36/x', 'y = x/1.5', 'y = x + 9', 'y = x − 2', 'y = x' (None if unread)."""
    t = _clean(text).replace(' ', '')
    m = re.fullmatch(r'y=(-?[\d.]*)x', t)
    if m:
        k = F(m.group(1)) if m.group(1) not in ('', '-') else F(-1 if m.group(1) == '-' else 1)
        return lambda x: k * x
    m = re.fullmatch(r'y=([\d.]+)/x', t)
    if m:
        k = F(m.group(1))
        return lambda x: k / x
    m = re.fullmatch(r'y=x/([\d.]+)', t)
    if m:
        k = F(m.group(1))
        return lambda x: x / k
    m = re.fullmatch(r'y=x([+-][\d.]+)', t)
    if m:
        c = F(m.group(1))
        return lambda x: x + c
    return None


@solver('es_prop_formula')
def _prop_formula(xs, ys):
    pts = [(fr(x), fr(y)) for x, y in zip(xs, ys)]

    def fits(t):
        f = _formula_fn(t)
        return f is not None and all(f(x) == y for x, y in pts)
    return [core.Pick(fits, 'the formula fits every column of the table')]


# ─────────────────────────────────────────────────────────────────────────────
# lines, functions, parameters
# ─────────────────────────────────────────────────────────────────────────────

@solver('es_line_general')
def _line_general(a, b, c):
    return [F(-a, b), F(-c, b)]


@solver('es_line_to_general')
def _line_to_general(m_num, m_den, p, a):
    # y = (r/s)x + p  <=>  (r/s)x - y + p = 0; scale so the x coefficient is a
    lam = F(a) / F(m_num, m_den)
    return [-lam, lam * p]


def _line_coeffs(text):
    """(a, b, c) of 'ax + by + c = 0' (None if unread)."""
    t = _clean(text).replace(' ', '')
    if not t.endswith('=0'):
        return None
    body = t[:-2]
    out = {'x': F(0), 'y': F(0), '': F(0)}
    for sign, coef, var in re.findall(r'([+-]?)(\d*)([xy]?)', body):
        if not coef and not var:
            continue
        v = F(int(coef)) if coef else F(1)
        out[var] += -v if sign == '-' else v
    return out['x'], out['y'], out['']


@solver('es_line_same')
def _line_same(m_num, m_den, p):
    ref = (F(m_num, m_den), F(-1), F(p))

    def same(t):
        got = _line_coeffs(t)
        if got is None or got[1] == 0:
            return False
        lam = got[1] / ref[1]
        return all(g == lam * r for g, r in zip(got, ref))
    return [core.Pick(same, f'the line y = ({m_num}/{m_den})x + {p} with every term on one side')]


@solver('es_function_table')
def _function_table(xs, ys):
    seen = {}
    ok = True
    for x, y in zip(xs, ys):
        if x in seen and seen[x] != y:
            ok = False
        seen.setdefault(x, y)
    return [_words(lambda t: t.startswith('yes') if ok else t.startswith('no'),
                   'each x has one value of y' if ok else 'some x has two values of y')]


def _pairs(text):
    t = _clean(text)
    return [(int(a), int(b)) for a, b in re.findall(r'\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)', t)]


def _is_function(pairs):
    seen = {}
    for x, y in pairs:
        if x in seen and seen[x] != y:
            return False
        seen[x] = y
    return bool(pairs)


@solver('es_which_function')
def _which_function():
    return [core.Pick(lambda t: _is_function(_pairs(t)), 'no x is paired with two different values of y')]


# ─────────────────────────────────────────────────────────────────────────────
# polynomials, identities, Pascal's triangle
# ─────────────────────────────────────────────────────────────────────────────

def _collect(terms):
    out = {}
    for c, n in terms:
        out[n] = out.get(n, 0) + c
    return {n: c for n, c in out.items() if c}


@solver('es_poly_degree')
def _poly_degree(terms):
    return [F(max(_collect(terms)))]


@solver('es_poly_degree_xy')
def _poly_degree_xy(terms):
    return [F(max(sum(exps) for c, exps in terms if c))]


@solver('es_poly_coeff')
def _poly_coeff(terms, power):
    return [F(_collect(terms).get(power, 0))]


@solver('es_poly_product_coeff')
def _poly_product_coeff(p, q, power):
    # p = (a1, a0) for a1 x + a0; q = (b2, b1, b0)
    lin = {1: p[0], 0: p[1]}
    quad = {2: q[0], 1: q[1], 0: q[2]}
    return [F(sum(lin[i] * quad[j] for i in lin for j in quad if i + j == power))]


def _expr_value(text):
    """The value of a short arithmetic expression: digits, ², ×, +, −, brackets (None if unread)."""
    t = _clean(text).replace('²', '^2')
    if not re.fullmatch(r'[\d\s+\-×^()]+', t):
        return None
    try:
        return F(eval_expression(t))
    except (ValueError, ZeroDivisionError, IndexError, TypeError, core.Cannot):
        return None


def _identity(p, value, what):
    if _is_option(p):
        return [core.Pick(lambda t: _expr_value(t) == value, f'the calculation gives {what} = {value}')]
    return [F(value)]


@solver('es_identity_product', problem=True)
def _identity_product(x, y, _p=None, _records=None):
    return _identity(_p, x * y, f'{x} × {y}')


@solver('es_identity_square', problem=True)
def _identity_square(x, _p=None, _records=None):
    return _identity(_p, x * x, f'{x}²')


def _int_list(text):
    parts = [s.strip() for s in _clean(text).split(',') if s.strip()]
    if not parts or not all(re.fullmatch(r'\d+', s) for s in parts):
        return None
    return [int(s) for s in parts]


@solver('es_pascal_next', problem=True)
def _pascal_next(row, _p=None, _records=None):
    nxt = [1] + [row[i] + row[i + 1] for i in range(len(row) - 1)] + [1]
    if _is_option(_p):
        return [core.Pick(lambda t: _int_list(t) == nxt, f'the next row is {nxt}')]
    return [F(v) for v in nxt]


@solver('es_binom_coeff')
def _binom_coeff(n, k, a, b):
    return [F(math.comb(n, k) * a ** k * b ** (n - k))]


def _poly_of(text, var='x'):
    """{power: coefficient} of a polynomial in one variable (x^3, x³, 3x^{2}, unicode minus); None if unread."""
    t = _clean(text).translate(_SUPERS).replace(' ', '').replace('{', '').replace('}', '')
    t = re.sub(rf'{var}(\d+)', rf'{var}^\1', t)
    if not t or re.search(rf'[^\d{var}^+\-*.]', t):
        return None
    out = {}
    for term in re.findall(r'[+-]?[^+-]+', t):
        m = re.fullmatch(rf'([+-]?)(\d*)\*?({var}(?:\^(\d+))?)?', term)
        if not m or (not m.group(2) and not m.group(3)):
            return None
        c = F(int(m.group(2))) if m.group(2) else F(1)
        if m.group(1) == '-':
            c = -c
        n = 0 if not m.group(3) else int(m.group(4) or 1)
        out[n] = out.get(n, 0) + c
    return {n: c for n, c in out.items() if c}


@solver('es_binom_expand')
def _binom_expand(n, a, b):
    want = {k: F(math.comb(n, k) * a ** k * b ** (n - k)) for k in range(n + 1)}
    want = {k: c for k, c in want.items() if c}
    return [core.Pick(lambda t: _poly_of(t) == want, f'the expansion of ({a}x + {b})^{n}')]


@solver('es_binom_sum')
def _binom_sum(n, a, b):
    return [F((a + b) ** n)]


# ─────────────────────────────────────────────────────────────────────────────
# power functions and simple equations
# ─────────────────────────────────────────────────────────────────────────────

def _root_set(text):
    t = _clean(text)
    parts = re.split(r'\s*(?:,|\bor\b|\band\b)\s*', t)
    out = set()
    for part in parts:
        part = re.sub(r'^x\s*=\s*', '', part.strip())
        if not part:
            continue
        try:
            out.add(F(part.replace(' ', '')))
        except (ValueError, ZeroDivisionError):
            return None
    return out


def _roots_pick(roots, what):
    roots = {F(r) for r in roots}
    return [core.Pick(lambda t: _root_set(t) == roots, f'{what}: {sorted(str(r) for r in roots)}')]


@solver('es_ax2_b')
def _ax2_b(a, b, c=0):
    sq = F(b - c, a)
    r = _sqrt_exact(sq)
    if r is None:
        raise core.Cannot(f'x^2 = {sq} has no exact root')
    return _roots_pick({r, -r}, 'both square roots')


@solver('es_ax2_bx')
def _ax2_bx(a, b):
    return _roots_pick({F(0), F(-b, a)}, 'x = 0 and the root of the bracket')


@solver('es_power_find_a')
def _power_find_a(n, x, y):
    return [fr(y) / fr(x) ** n]


@solver('es_power_find_n')
def _power_find_n(xs, ys):
    if xs[0] != 1:
        raise core.Cannot('the table must start at x = 1')
    a = F(ys[0])
    for n in range(1, 8):
        if all(F(y) == a * F(x) ** n for x, y in zip(xs, ys)):
            return [F(n)]
    raise core.Cannot('no whole power fits the table')


@solver('es_ax3_b')
def _ax3_b(a, b):
    v = F(b, a)
    r = round(abs(v) ** (1 / 3)) if v.denominator == 1 else None
    if r is None or r ** 3 != abs(v):
        raise core.Cannot(f'x^3 = {v} has no whole root')
    return [F(r if v > 0 else -r)]


@solver('es_power_value')
def _power_value(a, n, x):
    return [F(a * x ** n)]


# ─────────────────────────────────────────────────────────────────────────────
# geometry
# ─────────────────────────────────────────────────────────────────────────────

def _hyp(a, b):
    c = _sqrt_exact(F(a * a + b * b))
    if c is None:
        raise core.Cannot(f'legs {a}, {b} give no whole hypotenuse')
    return c


@solver('es_median_hyp')
def _median_hyp(hyp):
    return [fr(hyp) / 2]


@solver('es_median_legs')
def _median_legs(a, b):
    return [_hyp(a, b) / 2]


@solver('es_complementary')
def _complementary(angle):
    return [F(90) - fr(angle)]


@solver('es_circumcircle')
def _circumcircle(a, b, ask):
    c = _hyp(a, b)
    if ask == 'radius':
        return [c / 2]
    return [core.Approx(math.pi * float(c), ('dp', 1))]


@solver('es_thales')
def _thales(angle, ask):
    return [F(90) - fr(angle)]          # angle CBA; OCB equals it (isosceles triangle OBC)


@solver('es_hyp_diameter')
def _hyp_diameter(diameter, leg):
    b = _sqrt_exact(F(diameter * diameter - leg * leg))
    if b is None:
        raise core.Cannot('no whole third side')
    return [b]


@solver('es_tan_quotient')
def _tan_quotient(sin_num, sin_den, cos_num, cos_den):
    return [F(sin_num, sin_den) / F(cos_num, cos_den)]


@solver('es_tan_from_sin')
def _tan_from_sin(num, den):
    s = F(num, den)
    c = _sqrt_exact(1 - s * s)
    if c is None:
        raise core.Cannot('cos x is not rational')
    return [s / c]


@solver('es_enl_angle')
def _enl_angle(angle, k=None):
    return [fr(angle)]


@solver('es_enl_ratio')
def _enl_ratio(ab, bc, ab2):
    return [fr(bc) * fr(ab2) / fr(ab)]


@solver('es_enl_perimeter')
def _enl_perimeter(perimeter, k):
    return [fr(perimeter) * fr(k)]


@solver('es_enl_centre_factor')
def _enl_centre_factor(oa, ab):
    return [(fr(oa) + fr(ab)) / fr(oa)]


@solver('es_intercept')
def _intercept(ask, oa=None, ab=None, oa2=None, ab2=None):
    # parallel lines AA', BB' through two lines from O: OA : AB = OA' : A'B'
    if ask == 'ab2':
        return [fr(ab) * fr(oa2) / fr(oa)]
    if ask == 'ob2':
        return [(fr(oa) + fr(ab)) * fr(oa2) / fr(oa)]
    if ask == 'oa':
        return [fr(ab) * fr(oa2) / fr(ab2)]
    raise core.Cannot(f'unknown ask {ask!r}')


@solver('es_intercept_converse')
def _intercept_converse(oa, ab, oa2, ab2):
    parallel = fr(oa) / fr(ab) == fr(oa2) / fr(ab2)
    return [_words(lambda t: t.startswith('yes') if parallel else t.startswith('no'),
                   'equal ratios: parallel' if parallel else 'different ratios: not parallel')]


@solver('es_frame', problem=True)
def _frame(oi, oj, x, y, _p=None, _records=None):
    m = (x * oi[0] + y * oj[0], x * oi[1] + y * oj[1])
    return _vector_answer(_p, m, 'OM = x OI + y OJ')


@solver('es_frame_inverse')
def _frame_inverse(oi, oj, m):
    det = F(oi[0] * oj[1] - oi[1] * oj[0])
    x = (F(m[0]) * oj[1] - F(m[1]) * oj[0]) / det
    y = (F(oi[0]) * m[1] - F(oi[1]) * m[0]) / det
    return [x, y]


@solver('es_equal_vectors', problem=True)
def _equal_vectors(A, B, C, _p=None, _records=None):
    D = (C[0] + B[0] - A[0], C[1] + B[1] - A[1])
    return _vector_answer(_p, D, 'D = C + AB')


@solver('es_vector_image', problem=True)
def _vector_image(u, kind, k=None, t=None, _p=None, _records=None):
    if kind == 'translation':
        img = u
    elif kind == 'half_turn':
        img = (-u[0], -u[1])
    elif kind == 'enlargement':
        img = (fr(k) * u[0], fr(k) * u[1])
    else:
        raise core.Cannot(f'unknown transformation {kind!r}')
    return _vector_answer(_p, img, f'the image of the vector under the {kind}')


# ─────────────────────────────────────────────────────────────────────────────
# statistics
# ─────────────────────────────────────────────────────────────────────────────

@solver('es_truncated')
def _truncated(a, b, start, ask):
    if ask == 'real':
        return [F(a, b)]
    return [F(a - start, b - start)]


@solver('es_pictogram')
def _pictogram(k):
    return [fr(k) ** 2]


@solver('es_pct_change')
def _pct_change(first, final):
    return [(fr(final) - fr(first)) / fr(first) * 100]


@solver('es_rate')
def _rate(x, p, y, q):
    return [F(y * 1000, q)]


@solver('es_simpson')
def _simpson(a, b, who):
    rows = a if who == 'A' else b
    return [F(sum(s for s, _ in rows), sum(n for _, n in rows)) * 100]


@solver('es_rel_freq')
def _rel_freq(counts, index, form):
    total = sum(counts)
    if form == 'fraction':
        return [F(counts[index], total)]
    if form == 'percent':
        return [F(counts[index], total) * 100]
    if form == 'cumulative':
        return [F(sum(counts[:index + 1]), total) * 100]
    raise core.Cannot(f'unknown form {form!r}')


@solver('es_cum_freq')
def _cum_freq(counts, index, ask):
    return [F(sum(counts[:index + 1]) if ask == 'upto' else sum(counts[index + 1:]))]


@solver('es_count_from_rel')
def _count_from_rel(total, pct):
    return [F(total * pct, 100)]


@solver('es_mean_change')
def _mean_change(n, mean, value, op):
    if op == 'add':
        return [F(n * mean + value, n + 1)]
    return [F(n * mean - value, n - 1)]


@solver('es_median_add')
def _median_add(values, new):
    return [_median(list(values) + [new])]


def _averages(values):
    vs = [F(v) for v in values]
    counts = {v: vs.count(v) for v in vs}
    top = max(counts.values())
    return sum(vs) / len(vs), _median(vs), tuple(sorted(v for v, c in counts.items() if c == top))


@solver('es_which_changes')
def _which_changes(values, change, new):
    values = list(values)
    after = values[:-1] + [new] if change == 'replace_max' else values + [new]
    if change == 'replace_max' and max(values) != values[-1]:
        raise core.Cannot('the data are not listed in order')
    moved = {name for name, x, y in zip(('mean', 'median', 'mode'), _averages(values), _averages(after)) if x != y}

    def test(t):
        said = {name for name in ('mean', 'median', 'mode') if name in t}
        return said == moved
    return [_words(test, f'the averages that change: {sorted(moved)}')]


@solver('es_hist_total')
def _hist_total(lows, width, freqs):
    return [F(sum(freqs))]


@solver('es_hist_class')
def _hist_class(lows, width, freqs, low):
    return [F(freqs[list(lows).index(low)])]


@solver('es_hist_at_least')
def _hist_at_least(lows, width, freqs, bound):
    return [F(sum(f for lo, f in zip(lows, freqs) if lo >= bound))]


def _interval_of(text):
    m = re.fullmatch(r'\s*(-?\d+)\s*≤\s*x\s*<\s*(-?\d+)\s*', _clean(text))
    return None if not m else (int(m.group(1)), int(m.group(2)))


@solver('es_hist_modal')
def _hist_modal(lows, width, freqs):
    top = max(freqs)
    lo = [lo for lo, f in zip(lows, freqs) if f == top]
    if len(lo) != 1:
        raise core.Cannot('two classes share the tallest bar')
    return [core.Pick(lambda t: _interval_of(t) == (lo[0], lo[0] + width), f'the modal class starts at {lo[0]}')]


@solver('es_hist_mean')
def _hist_mean(lows, width, freqs):
    mids = [F(lo) + F(width, 2) for lo in lows]
    return [sum(m * f for m, f in zip(mids, freqs)) / sum(freqs)]


# ═════════════════════════════════════════════════════════════════════════════
# S5 (Phase 3): generators/eursc/maths_kinds_algebra_s5.py, _geometry_s5.py and _stats_s5.py
# ═════════════════════════════════════════════════════════════════════════════

_SI = {'femto': -15, 'pico': -12, 'nano': -9, 'micro': -6, 'milli': -3, 'kilo': 3, 'mega': 6, 'giga': 9, 'tera': 12,
       'peta': 15, 'exa': 18}


def _scientific(x):
    """(front, power) of a positive Fraction written a × 10^n with 1 ≤ a < 10."""
    x = F(x)
    if x <= 0:
        raise core.Cannot(f'{x} is not positive')
    n = 0
    while x >= 10:
        x, n = x / 10, n + 1
    while x < 1:
        x, n = x * 10, n - 1
    return x, n


@solver('es_prefix_value')
def _prefix_value(number_word, prefix):
    front, n = _scientific(F(_clean(number_word)) * F(10) ** _SI[prefix])
    return [core.SF(front, n)]


@solver('es_e_notation')
def _e_notation(coef_word, power):
    return [F(_clean(coef_word)) * F(10) ** power]


@solver('es_prefix_convert')
def _prefix_convert(amount_word, big, small):
    return [F(_clean(amount_word)) * F(10) ** (_SI[big] - _SI[small])]


@solver('es_prefix_power')
def _prefix_power(prefix):
    return [core.Pw(10, _SI[prefix])]


def _int_root(n, q):
    """The whole q-th root of a whole number n ≥ 0 (None when there is none)."""
    r = round(n ** (1 / q))
    for c in (r - 1, r, r + 1):
        if c >= 0 and c ** q == n:
            return c
    return None


@diagram('es_wave_graph')
def _check_wave_graph(inputs, html):
    """Read the drawn wave (Phase 6 review: the period was echoed and nothing compared it with the curve): scale the
    curve with the axis labels, then its highest and lowest values and the distance between its first two peaks."""
    svg = html[html.find('<svg'):html.find('</svg>') + 6]
    texts = re.findall(r'<text x="([\d.]+)" y="([\d.]+)"[^>]*>([^<]*)</text>', svg)
    xt = [(float(x), float(t[:-1])) for x, _y, t in texts if t.endswith('°')]
    # a y label sits 4 px below its grid line (the text baseline)
    yt = [(float(y) - 4, float(t.replace('−', '-'))) for _x, y, t in texts if re.fullmatch(r'[−-]?\d+(\.\d+)?', t)]
    curve = max(re.findall(r'<path d="M([\d., L]+)"', svg), key=len, default='')
    pts = [tuple(map(float, q.split(','))) for q in curve.replace('L', '').split()]
    if len(xt) < 2 or len(yt) < 2 or len(pts) < 10:
        return ['the wave, its x labels or its y labels cannot be read']
    (x0, d0), (x1, d1) = xt[0], xt[-1]
    (y0, v0), (y1, v1) = min(yt), max(yt)
    deg = lambda px: d0 + (px - x0) * (d1 - d0) / (x1 - x0)           # noqa: E731
    val = lambda py: v0 + (py - y0) * (v1 - v0) / (y1 - y0)           # noqa: E731
    vals = [val(py) for _px, py in pts]
    out = []
    top, bottom = max(vals), min(vals)
    if abs(top - fr(inputs['top'])) > 0.1 or abs(bottom - fr(inputs['bottom'])) > 0.1:
        out.append(f'the drawn wave runs from {bottom:.2f} to {top:.2f}, the question was built for {inputs["bottom"]} to {inputs["top"]}')
    # one crest (or trough) for each stretch of the curve above (below) its middle; a stretch cut off by the edge of the
    # drawing is left out, since its top may not be drawn (rounded coordinates also make small wiggles at a top)
    def extremes(above):
        found, run = [], []
        for i, ((px, _py), v) in enumerate(zip(pts, vals)):
            inside = v > (top + bottom) / 2 if above else v < (top + bottom) / 2
            if inside:
                run.append((v if above else -v, px, i))
            elif run:
                if run[0][2] != 0:
                    found.append(deg(max(run)[1]))
                run = []
        return found                                        # a stretch still open at the right edge is dropped

    peaks, troughs = extremes(True), extremes(False)
    period = None
    if len(peaks) >= 2:
        period = peaks[1] - peaks[0]
    elif peaks and troughs:
        period = 2 * min(abs(t - peaks[0]) for t in troughs)
    if period is not None and abs(period - fr(inputs['period'])) > 3:
        out.append(f'the drawn wave repeats every {period:.1f}°, the question was built with a period of {inputs["period"]}°')
    return out


# ── Phase 6 review kinds (generators/eursc/maths_kinds_review.py) ─────────────────────────────────────────────────

def _wave_feature_x(fn, b, s):
    """Where y = fn(b(x − s)) first crosses the x-axis going up (sin) or peaks (cos) in [0°, 360°/b), by scanning."""
    period, step = 360 / b, 0.01
    f = (lambda x: math.sin(_RAD(b * (x - s)))) if fn == 'sin' else (lambda x: math.cos(_RAD(b * (x - s))))
    xs = [k * step for k in range(int(period / step))]
    if fn == 'sin':
        x = next(x for x in xs if f(x - step) < 0 <= f(x))
    else:
        x = max(xs, key=f)
    return round(x)


@solver('es_wave_shift')
def _wave_shift(fn, b, s):
    return [_wave_feature_x(fn, b, s)]


@solver('es_wave_shift_m')
def _wave_shift_m(fn, b, s):
    x0 = _wave_feature_x(fn, b, s)
    return [core.Pick(lambda t: core.norm_text(_clean(t)) == f'moved {x0}° to the right', f'moved {x0}° to the right')]


@solver('es_tan_asymptote')
def _tan_asymptote(b):
    x = next(k / 100 for k in range(1, 18001) if math.cos(_RAD(b * k / 100)) <= 0)
    return [F(round(x * 2), 2)]


@solver('es_tan_period')
def _tan_period(b):
    # the smallest T > 0 with tan(b(x + T)) = tan(bx) at a few points, from whole and half degrees
    pts = (10.0, 23.0, 37.0)
    for twice in range(1, 721):
        T = twice / 2
        if all(abs(math.tan(_RAD(b * (x + T))) - math.tan(_RAD(b * x))) < 1e-6 for x in pts):
            return [F(twice, 2)]
    raise core.Cannot('no period found')


_ES_VALUES = {'half': 0.5, 'r2': math.sqrt(2) / 2, 'r3': math.sqrt(3) / 2, 'mhalf': -0.5}


def _roots_scan(g, lo, hi, step=1e-4):
    """The sign changes of g on [lo, hi] (no tangent roots arise: the values are never ±1)."""
    out, x, prev = [], lo, g(lo)
    while x < hi:
        nx = min(x + step, hi)
        cur = g(nx)
        if prev == 0 or prev * cur < 0:
            out.append(nx)
        x, prev = nx, cur
    return out


@solver('es_shifted_eq')
def _shifted_eq(fn, value, c):
    v, fun = _ES_VALUES[value], {'sin': math.sin, 'cos': math.cos}[fn]
    roots = _roots_scan(lambda x: fun(x + c * math.pi / 12) - v, 1e-6, 2 * math.pi)
    return [F(round(roots[0] / math.pi * 12), 12)]


@solver('es_count_solutions')
def _count_solutions(fn, value, lo, hi):
    v, fun = _ES_VALUES[value], {'sin': math.sin, 'cos': math.cos}[fn]
    return [len(_roots_scan(lambda x: fun(x) - v, lo * math.pi, hi * math.pi, step=1e-3))]


@solver('es_trig_identity_quad')
def _trig_identity_quad(A, B, C):
    # A cos² x + B sin x + C = 0 with cos² x = 1 − sin² x: −A s² + B s + (A + C) = 0, s = sin x
    a, b, c = -A, B, A + C
    disc = b * b - 4 * a * c
    if disc < 0:
        return [0]
    root = math.isqrt(disc)
    if root * root != disc:
        raise core.Cannot('the quadratic in sin x has no rational roots')
    ss = {F(-b + root, 2 * a), F(-b - root, 2 * a)}
    return [sum(2 if -1 < s_ < 1 else (1 if abs(s_) == 1 else 0) for s_ in ss)]


_ES_PHASE_WORDS = (('Conclusion', ('answer the question', 'how sure')), ('Analysis', ('median', 'compare the two', 'box plot')),
                   ('Data', ('collect', 'frequency table')), ('Plan', ('choose to ask', 'which measurements', 'avoid a biased')),
                   ('Problem', ('decide on the question',)))
_ES_PHASE_ORDER = ('Problem', 'Plan', 'Data', 'Analysis', 'Conclusion')


@solver('es_enquiry_phase')
def _enquiry_phase(step, ask):
    text = step.lower()
    phase = next(p for p, words in _ES_PHASE_WORDS if any(w in text for w in words))
    if ask == 'next':
        phase = _ES_PHASE_ORDER[(_ES_PHASE_ORDER.index(phase) + 1) % 5]
    return [core.Pick(lambda t: core.norm_text(_clean(t)) == phase.lower(), phase)]


@solver('es_event_kinds')
def _event_kinds(a, b):
    exhaustive, exclusive = set(a) | set(b) == {1, 2, 3, 4, 5, 6}, not set(a) & set(b)
    want = (('exhaustive' if exhaustive else 'neither exhaustive' if not exclusive else 'mutually exclusive but not exhaustive'))
    text = {(True, True): 'exhaustive and mutually exclusive', (True, False): 'exhaustive but not mutually exclusive',
            (False, True): 'mutually exclusive but not exhaustive',
            (False, False): 'neither exhaustive nor mutually exclusive'}[(exhaustive, exclusive)]
    del want
    return [core.Pick(lambda t: core.norm_text(_clean(t)) == text, text)]


@solver('es_inverse_behaviour')
def _inverse_behaviour(k, where):
    near, far = [k / x for x in (1e-3, 1e-6)], [k / x for x in (1e3, 1e6)]
    text = 'y gets larger and larger' if where == 'zero' and near[1] > near[0] > 1000 else (
        'y gets closer and closer to 0' if where == 'large' and abs(far[1]) < abs(far[0]) < 1 else None)
    if text is None:
        raise core.Cannot('no clear behaviour')
    return [core.Pick(lambda t: core.norm_text(_clean(t)) == text, text)]


@solver('es_line_circle')
def _line_circle(r, d):
    d = F(d)
    text = 'a tangent' if d == r else ('a secant' if d < r else 'neither: it misses the circle')
    return [core.Pick(lambda t: core.norm_text(_clean(t)) == text, text)]


@solver('es_enl_third_angle')
def _enl_third_angle(p, q, k):
    return [180 - p - q]


@solver('es_accuracy')
def _accuracy(true, shown):
    """Precise: the measurements lie within 2% of the true value of each other; accurate: their mean lies within 3%
    of it (the generator spreads them by 0.5% or 6% around a centre that is the true value or 8% away)."""
    t, xs = F(true), [F(x) for x in shown]
    unit = t / 100
    precise = max(xs) - min(xs) < 2 * unit
    accurate = abs(sum(xs) / len(xs) - t) < 3 * unit
    want = {(True, True): 'accurate and precise', (True, False): 'precise but not accurate',
            (False, True): 'accurate but not precise', (False, False): 'neither accurate nor precise'}[(precise, accurate)]
    return [core.Pick(lambda text: core.norm_text(_clean(text)) == want, want)]


@solver('es_rational_power')
def _rational_power(base_num, base_den, p, q):
    top, bottom = _int_root(base_num, q), _int_root(base_den, q)
    if top is None or bottom is None:
        raise core.Cannot(f'{base_num}/{base_den} has no exact root of order {q}')
    return [F(top, bottom) ** p]


def _shown_index(tex):
    """The index n of the form shown, read from its TeX (Phase 6 review: the solvers used to return the generator's
    own table values): a root of order q of x^p (or of a whole bracket) is p/q; one over v^k is −k."""
    t = tex.split('=')[-1].replace(' ', '')
    m = re.search(r'\\sqrt(?:\[(\d+)\])?\{', t)
    if m:
        inner = re.match(r'x\^\{(\d+)\}\}$', t[m.end():])
        return F(int(inner.group(1)) if inner else 1, int(m.group(1) or 2))
    m = re.search(r'\\frac\{[^{}]*\}\{[^{}]*?([a-zA-Z])(?:\^\{(\d+)\})?\}$', t)
    if m:
        return F(-int(m.group(2) or 1))
    raise core.Cannot(f'cannot read an index from {tex!r}')


@solver('es_root_index')
def _root_index(tex):
    return [_shown_index(tex)]


@solver('es_formula_index')
def _formula_index(formula):
    return [_shown_index(formula)]


@solver('es_unit_index')
def _unit_index(unit):
    m = re.fullmatch(r'[A-Za-z]+/([A-Za-z]+)([²³]?)', unit)
    if not m:
        raise core.Cannot(f'cannot read the unit {unit!r}')
    return [F(-{'': 1, '²': 2, '³': 3}[m.group(2)])]


@solver('es_cube_number')
def _cube_number(x):
    return [F(x) ** 3]


def _shift_of(text):
    """(x shift, y shift) of 'moved 3 right and 2 down' (None if unread)."""
    m = re.fullmatch(r'moved (\d+) (right|left) and (\d+) (up|down)', core.norm_text(text))
    if not m:
        return None
    return (int(m.group(1)) * (1 if m.group(2) == 'right' else -1), int(m.group(3)) * (1 if m.group(4) == 'up' else -1))


@solver('es_vertex_form', problem=True)
def _vertex_form(a_num, a_den, p, q, ask, _p=None, _records=None):
    a = F(a_num, a_den)
    if ask == 'vertex':
        return _vector_answer(_p, (p, q), 'the vertex (p, q) of y = a(x − p)² + q')
    if ask == 'extreme':
        return [F(q)]
    if ask == 'extreme_kind':
        word = 'minimum' if a > 0 else 'maximum'
        return [_words(lambda t: re.fullmatch(rf'a {word} of (-?[\d./]+)', t.translate(_MINUS)) is not None
                       and F(t.translate(_MINUS).split()[-1]) == q, f'a {word} of {q} (a is {a})')]
    if ask == 'axis':
        if _is_option(_p):
            def axis(t):
                m = re.fullmatch(r'x\s*=\s*(-?[\d./]+)', _clean(t))
                return bool(m) and F(m.group(1)) == p
            return [core.Pick(axis, f'the line x = {p}')]
        return [F(p)]
    if ask == 'y_intercept':
        return [a * p * p + q]
    raise core.Cannot(f'unknown ask {ask!r}')


@solver('es_roots_table')
def _roots_table(xs, ys):
    roots = {F(x) for x, y in zip(xs, ys) if y == 0}
    if len(roots) != 2:
        raise core.Cannot('the table does not show two zeros of y')
    return _roots_pick(roots, 'the values of x where y = 0')


@solver('es_vertex_general')
def _vertex_general(a_num, a_den, p, q):
    a = F(a_num, a_den)
    return [-2 * a * p, a * p * p + q]


@solver('es_vertex_shift')
def _vertex_shift(p, q):
    return [core.Pick(lambda t: _shift_of(t) == (p, q), f'{p} to the right and {q} up')]


@solver('es_growth_factor')
def _growth_factor(pct, sign):
    return [1 + F(pct, 100) * (1 if sign == 'up' else -1)]


@solver('es_factor_percent')
def _factor_percent(factor_word):
    return [abs(F(_clean(factor_word)) - 1) * 100]


@solver('es_growth_value')
def _growth_value(start, steps, factor=None, pct=None, sign=None):
    if factor is None:
        factor = 1 + F(pct, 100) * (1 if sign == 'up' else -1)
    return [F(start) * fr(factor) ** steps]


def _ratios(ys):
    ys = [fr(y) for y in ys]
    if any(y == 0 for y in ys[:-1]):
        return None
    out = {ys[k + 1] / ys[k] for k in range(len(ys) - 1)}
    return out.pop() if len(out) == 1 else None


def _differences(ys):
    ys = [fr(y) for y in ys]
    out = {ys[k + 1] - ys[k] for k in range(len(ys) - 1)}
    return out.pop() if len(out) == 1 else None


@solver('es_factor_table')
def _factor_table(xs, ys):
    if list(xs) != list(range(xs[0], xs[0] + len(xs))):
        raise core.Cannot('the years are not consecutive')
    r = _ratios(ys)
    if r is None:
        raise core.Cannot('the amounts are not multiplied by one number')
    return [r]


@solver('es_lin_exp_table')
def _lin_exp_table(ys):
    if _differences(ys) is not None:
        word = 'linear'
    elif _ratios(ys) is not None:
        word = 'exponential'
    else:
        word = 'neither'
    return [_words(lambda t: t.split(':')[0].strip() == word, f'the table is {word}')]


@solver('es_lin_exp_next')
def _lin_exp_next(ys):
    d, r = _differences(ys), _ratios(ys)
    if d is not None:
        return [fr(ys[-1]) + d]
    if r is not None:
        return [fr(ys[-1]) * r]
    raise core.Cannot('the table is neither linear nor exponential')


@solver('es_exp_equation')
def _exp_equation(a, c, k_num, k_den):
    k = F(k_num, k_den)
    xs = [x for x in range(-12, 13) if c * F(a) ** x == k]
    if len(xs) != 1:
        raise core.Cannot(f'{c}·{a}^x = {k} has no whole solution')
    return [F(xs[0])]


@solver('es_first_exceed')
def _first_exceed(start, pct, target):
    v, n = F(start), 0
    while v <= target:
        v, n = v * (1 + F(pct, 100)), n + 1
        if n > 100:
            raise core.Cannot('the value never passes the target')
    return [F(n)]


@solver('es_flowchart')
def _flowchart(m, c, t, sub, x):
    y = m * x + c
    if y > t:
        y = y - sub
    return [F(y)]


@solver('es_flow_loop')
def _flow_loop(n0, m, t):
    n, rounds = n0, 0
    while True:                     # the box n = mn comes before the question, so the loop runs at least once
        n, rounds = n * m, rounds + 1
        if n > t:
            return [F(n)]
        if rounds > 100:
            raise core.Cannot('the loop never stops')


@solver('es_loop_repeat')
def _loop_repeat(start, times, mult, add):
    x = start
    for _ in range(times):
        x = mult * x + add
    return [F(x)]


@solver('es_loop_while')
def _loop_while(target, step):
    n = total = 0
    while total < target:
        n += 1
        total += n if step == 0 else step
        if n > 1000:
            raise core.Cannot('the loop never stops')
    return [F(n)]


@solver('es_assign')
def _assign(p, q):
    a = p
    b = a + q
    a = a * b
    b = a - b
    return [F(b)]


@solver('es_heron')
def _heron(n, x0, steps):
    x = F(x0)
    for _ in range(steps):
        x = (x + F(n) / x) / 2
    return [x]


# geometry ---------------------------------------------------------------------------------------

@solver('es_wave_graph')
def _wave_graph(top, bottom, period, ask):
    if ask == 'amplitude':
        return [F(top - bottom, 2)]
    if ask == 'midline':
        return [F(top + bottom, 2)]
    if ask == 'period':
        return [F(period)]
    raise core.Cannot(f'unknown ask {ask!r}')


@solver('es_wave_equation')
def _wave_equation(a, b, d, ask):
    if ask == 'max':
        return [F(d + abs(a))]
    if ask == 'min':
        return [F(d - abs(a))]
    if ask == 'period':
        return [F(360, b)]
    raise core.Cannot(f'unknown ask {ask!r}')


def _pi_multiple(text):
    """k of 'π', '2π', 'π/3', '5π/6', '90π' (None if unread)."""
    m = re.fullmatch(r'(\d*)\s*π\s*(?:/\s*(\d+))?', _clean(text))
    if not m:
        return None
    return F(int(m.group(1) or 1), int(m.group(2) or 1))


@solver('es_deg_to_rad', problem=True)
def _deg_to_rad(deg, _p=None, _records=None):
    k = F(deg, 180)
    if _is_option(_p):
        return [core.Pick(lambda t: _pi_multiple(t) == k, f'{deg}° = {k}π')]
    return [k]


@solver('es_rad_to_deg')
def _rad_to_deg(num, den):
    return [F(num, den) * 180]


_TRIG = {'sin': math.sin, 'cos': math.cos, 'tan': math.tan}


def _surd_value(text):
    """The value of '0', '1', '1/2', '√3', '√3/2', '2√3/3' as a float (None if unread)."""
    m = re.fullmatch(r'(\d*)(√(\d+))?(?:/(\d+))?', _clean(text).replace(' ', ''))
    if not m or (not m.group(1) and not m.group(2)):
        return None
    k = int(m.group(1)) if m.group(1) else 1
    r = int(m.group(3)) if m.group(3) else 1
    return k * math.sqrt(r) / int(m.group(4) or 1)


@solver('es_exact_trig', problem=True)
def _exact_trig(fn, deg=None, rad_num=None, rad_den=None, _p=None, _records=None):
    angle = math.radians(deg) if deg is not None else math.pi * rad_num / rad_den
    value = _TRIG[fn](angle)
    if _is_option(_p):
        return [core.Pick(lambda t: _surd_value(t) is not None and abs(_surd_value(t) - value) < 1e-9,
                          f'{fn} of the angle is {value:.6f}')]
    exact = F(value).limit_denominator(12)
    if abs(float(exact) - value) > 1e-9:
        raise core.Cannot(f'{fn} of the angle is not rational')
    return [exact]


@solver('es_trig_angle')
def _trig_angle(fn, k, rad, den):
    value = k * math.sqrt(rad) / den
    found = [d for d in range(1, 90) if abs(_TRIG[fn](math.radians(d)) - value) < 1e-9]
    if len(found) != 1:
        raise core.Cannot(f'no single acute angle has {fn} = {value}')
    return [F(found[0])]


def _whole_root(n, what):
    r = _sqrt_exact(F(n))
    if r is None:
        raise core.Cannot(f'{what}: {n} is not a perfect square')
    return r


@solver('es_cone_slant')
def _cone_slant(r, h):
    return [_whole_root(r * r + h * h, 'slant height')]


@solver('es_cone_height')
def _cone_height(r, l):
    return [_whole_root(l * l - r * r, 'height')]


@solver('es_pyramid_height')
def _pyramid_height(side, slant):
    return [_whole_root(F(slant) ** 2 - F(side, 2) ** 2, 'height')]


@solver('es_cuboid_diagonal')
def _cuboid_diagonal(a, b, c):
    return [core.sqrt_atom(a * a + b * b + c * c, ('dp', 1))]


@solver('es_cone_section')
def _cone_section(R, H, h):
    return [F(R) * F(h, H)]


@solver('es_pyramid_surface')
def _pyramid_surface(side, slant):
    return [F(side) ** 2 + 4 * F(side) * F(slant) / 2]


# statistics and probability ---------------------------------------------------------------------

def _indep_words(independent):
    return _words(lambda t: t.startswith('independent') if independent else t.startswith('not independent'),
                  'P(A ∩ B) = P(A) × P(B)' if independent else 'P(A ∩ B) differs from P(A) × P(B)')


@solver('es_indep_test')
def _indep_test(pa, pb, pab):
    return [_indep_words(fr(pa) * fr(pb) == fr(pab))]


@solver('es_indep_product')
def _indep_product(pa, pb):
    return [fr(pa) * fr(pb)]


@solver('es_indep_table')
def _indep_table(cells):
    (ab, a_not_b), (not_a_b, neither) = cells
    total = F(ab + a_not_b + not_a_b + neither)
    return [_indep_words(F(ab) / total == F(ab + a_not_b) / total * (F(ab + not_a_b) / total))]


@solver('es_indep_missing')
def _indep_missing(pa, pab):
    return [fr(pab) / fr(pa)]


@solver('es_stratified')
def _stratified(sizes, sample, size):
    if size not in sizes:
        raise core.Cannot(f'{size} is not one of the strata {sizes}')
    return [F(sample) * size / sum(sizes)]


@solver('es_sample_means')
def _sample_means(means):
    vs = [F(_clean(m)) for m in means]
    return [max(vs) - min(vs)]


@solver('es_sample_within')
def _sample_within(means, mu, d):
    return [F(sum(1 for m in means if abs(F(_clean(m)) - fr(mu)) <= d))]


@solver('es_estimate_total')
def _estimate_total(sample, count, population):
    return [F(count, sample) * population]


@solver('es_estimate_percent')
def _estimate_percent(sample, count, population=None):
    return [F(count, sample) * 100]


def _variance(values, sample=False):
    vs = [F(v) for v in values]
    mean = sum(vs) / len(vs)
    return sum((v - mean) ** 2 for v in vs) / (len(vs) - 1 if sample else len(vs))


@solver('es_sd_values')
def _sd_values(values, kind):
    return [core.sqrt_atom(_variance(values, sample=(kind == 'sample')), ('dp', 2))]


@solver('es_sd_summary')
def _sd_summary(n, sx, sxx):
    return [core.sqrt_atom(F(sxx, n) - F(sx, n) ** 2)]


@solver('es_sd_value')
def _sd_value(mean, sd, k, side):
    return [F(mean) + k * F(sd) * (1 if side == 'above' else -1)]


_EMPIRICAL = {1: F(68), 2: F(95), 3: F(997, 10)}


@solver('es_sd_rule')
def _sd_rule(mean, sd, lo, hi):
    k_lo, k_hi = F(mean - lo, sd), F(hi - mean, sd)
    if k_lo != k_hi or k_lo not in _EMPIRICAL:
        raise core.Cannot(f'{lo} to {hi} is not mean ± 1, 2 or 3 standard deviations')
    return [_EMPIRICAL[int(k_lo)]]


@solver('es_sd_within')
def _sd_within(values, lo, hi):
    return [F(sum(1 for v in values if lo <= v <= hi))]


def _class_statement(text):
    """(class, consistency claim) of 'class A did better on average, and its marks were more consistent'."""
    m = re.fullmatch(r'class ([ab]) did better on average, (?:and|but) its marks were (more|less) consistent',
                     core.norm_text(text))
    return None if not m else (m.group(1).upper(), m.group(2))


@solver('es_compare_sets')
def _compare_sets(mean_a, sd_a, mean_b, sd_b):
    if mean_a == mean_b or sd_a == sd_b:
        raise core.Cannot('the two classes tie')
    better = 'A' if mean_a > mean_b else 'B'
    steadier = 'A' if sd_a < sd_b else 'B'
    want = (better, 'more' if better == steadier else 'less')
    return [core.Pick(lambda t: _class_statement(t) == want,
                      f'class {better} has the higher mean; class {steadier} the smaller standard deviation')]


@solver('es_compare_spread')
def _compare_spread(a, b):
    va, vb = _variance(a), _variance(b)
    word = 'set a has the larger' if va > vb else 'set b has the larger' if vb > va else 'equal'
    return [_words(lambda t: word in t, f'the population variances are {va} and {vb}')]


# ═════════════════════════════════════════════════════════════════════════════
# 6P-only S5 (Phase 4): generators/eursc/maths_kinds_algebra_6p.py, _geometry_6p.py and _stats_6p.py
# ═════════════════════════════════════════════════════════════════════════════

def _poly_at(coeffs, x):
    v = F(0)
    for c in coeffs:
        v = v * x + F(c)
    return v


def _exact_quadratic_roots(a, b, c):
    """The rational roots of a·x² + b·x + c = 0 (Cannot when they are not rational)."""
    a, b, c = F(a), F(b), F(c)
    disc = b * b - 4 * a * c
    if disc < 0:
        return []
    r = _sqrt_exact(disc)
    if r is None:
        raise core.Cannot(f'the discriminant {disc} is not a square')
    return sorted({(-b - r) / (2 * a), (-b + r) / (2 * a)})



@solver('es_factor_value')
def _factor_value(coeffs, a):
    return [_poly_at(coeffs, a)]


@solver('es_factor_test')
def _factor_test(coeffs, a):
    zero = _poly_at(coeffs, a) == 0
    return [_words(lambda t: t.startswith('yes') if zero else t.startswith('no'),
                   'f(a) = 0: a factor' if zero else 'f(a) is not 0: not a factor')]


@solver('es_factor_k')
def _factor_k(coeffs, a, hidden):
    n = len(coeffs) - 1
    if coeffs[n - hidden] is not None:
        raise core.Cannot('the hidden coefficient is shown')
    known = sum(F(c) * F(a) ** (n - i) for i, c in enumerate(coeffs) if c is not None)
    return [-known / F(a) ** hidden]          # f(a) = known + k·a^hidden = 0


@solver('es_factor_roots')
def _factor_roots(coeffs, a):
    quotient, carry = [], F(0)
    for c in coeffs:
        carry = carry * a + F(c)
        quotient.append(carry)
    if quotient.pop() != 0:
        raise core.Cannot(f'x = {a} is not a root')
    if len(quotient) != 3:
        raise core.Cannot('the quotient is not a quadratic')
    return _roots_pick(_exact_quadratic_roots(*quotient), 'the roots of the quadratic factor')


def _linear_factor_root(text):
    m = re.fullmatch(r'x\s*([+-])\s*(\d+)', _clean(text).replace('(', '').replace(')', ''))
    if not m:
        return None
    return -F(m.group(2)) if m.group(1) == '+' else F(m.group(2))


@solver('es_factor_which')
def _factor_which(coeffs):
    def test(t):
        r = _linear_factor_root(t)
        return r is not None and _poly_at(coeffs, r) == 0
    return [core.Pick(test, 'the bracket is zero at a root of f')]


def _lin_zero(fq):
    p, q = fq
    return -F(q) / p


def _h_value(f, g, x):
    return (f[0] * F(x) + f[1]) * (g[0] * F(x) + g[1])


@solver('es_sign_zeros')
def _sign_zeros(f, g):
    return _roots_pick({_lin_zero(f), _lin_zero(g)}, 'each bracket equal to zero')


@solver('es_sign_at')
def _sign_at(f, g, x):
    v = _h_value(f, g, x)
    word = 'zero' if v == 0 else 'positive' if v > 0 else 'negative'
    return [_words(lambda t: t == word, f'h({x}) is {word}')]


def _region_test(text):
    """x -> bool for '\\(x \\lt a\\) or \\(x \\gt b\\)', '\\(a \\lt x \\lt b\\)', '\\(x \\gt a\\)' (None if unread)."""
    t = _clean(text).replace('\\lt', '<').replace('\\gt', '>').replace(' ', '')
    m = re.fullmatch(r'x<(-?\d+)orx>(-?\d+)', t)
    if m:
        lo, hi = F(m.group(1)), F(m.group(2))
        return lambda x: x < lo or x > hi
    m = re.fullmatch(r'(-?\d+)<x<(-?\d+)', t)
    if m:
        lo, hi = F(m.group(1)), F(m.group(2))
        return lambda x: lo < x < hi
    m = re.fullmatch(r'x([<>])(-?\d+)', t)
    if m:
        z = F(m.group(2))
        return (lambda x: x < z) if m.group(1) == '<' else (lambda x: x > z)
    return None


def _sign_probe(f, g):
    zs = sorted({_lin_zero(f), _lin_zero(g)})
    return [zs[0] - 7 + F(k, 2) for k in range(int((zs[-1] - zs[0] + 14) * 2) + 1)]


@solver('es_sign_interval')
def _sign_interval(f, g, ask):
    def want(x):
        v = _h_value(f, g, x)
        return v > 0 if ask == '>' else v < 0

    def test(t):
        pred = _region_test(t)
        return pred is not None and all(bool(pred(x)) == want(x) for x in _sign_probe(f, g))
    return [core.Pick(test, f'the x where h(x) {ask} 0')]


@solver('es_sign_count')
def _sign_count(f, g, ask):
    def want(x):
        v = _h_value(f, g, x)
        return v > 0 if ask == '>' else v < 0
    if want(10 ** 6) or want(-10 ** 6):
        raise core.Cannot('the region is not bounded')
    zs = sorted({_lin_zero(f), _lin_zero(g)})
    return [F(sum(1 for x in range(math.floor(zs[0]) - 1, math.ceil(zs[-1]) + 2) if want(x)))]


def _log_exact(base, arg):
    arg = F(arg)
    for q in range(1, 13):
        for p in range(-60, 61):
            if F(base) ** p == arg ** q:
                return F(p, q)
    raise core.Cannot(f'log base {base} of {arg} is not a simple fraction')


@solver('es_log_value')
def _log_value(base, num, den):
    return [_log_exact(base, F(num, den))]


@solver('es_log_between')
def _log_between(base, n):
    k = 0
    while base ** (k + 1) <= n:
        k += 1
    if base ** k == n:
        raise core.Cannot(f'{n} is a power of {base}')
    return [F(k)]


def _log_arg(a, ka, c, op):
    return F(a) ** ka * c if op == '+' else F(a) ** ka / c


@solver('es_log_combine')
def _log_combine(base, a, ka, c, op):
    return [_log_exact(base, _log_arg(a, ka, c, op))]


@solver('es_log_combine_arg')
def _log_combine_arg(base, a, ka, c, op):
    return [_log_arg(a, ka, c, op)]


_SUPER_DIGITS = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789')


def _log_form(text):
    t = _clean(text).replace(' ', '').replace('×', '*').replace('·', '*')
    return re.sub(r'([⁰¹²³⁴⁵⁶⁷⁸⁹]+)', lambda m: '^' + m.group(1).translate(_SUPER_DIGITS), t)


@solver('es_log_rule')
def _log_rule(rule, k):
    want = {'sum': {'log(xy)', 'log(x*y)'}, 'difference': {'log(x/y)'}, 'power': {f'log(x^{k})'}}[rule]
    return [core.Pick(lambda t: _log_form(t) in want, f'the {rule} rule: {sorted(want)}')]


@solver('es_log_equation')
def _log_equation(base, k, m, c):
    x = (F(base) ** k - c) / m
    if m * x + c <= 0:
        raise core.Cannot('the logarithm is not defined at the solution')
    return [x]


@solver('es_exp_log')
def _exp_log(base_word, n):
    return [core.Approx(math.log(n) / math.log(float(F(_clean(base_word)))), ('dp', 2))]


def _root_set_text(text):
    """{x} of 'x = 3 only', 'x = 3 or x = -9', 'no solution' (None if unread)."""
    t = core.norm_text(_clean(text))
    if t == 'no solution':
        return set()
    t = re.sub(r'\s*only$', '', t)
    parts = re.split(r'\s+or\s+', t)
    out = set()
    for part in parts:
        m = re.fullmatch(r'x\s*=\s*(-?\d+(?:/\d+)?)', part.strip())
        if not m:
            return None
        out.add(F(m.group(1)))
    return out


@solver('es_log_sum_equation', problem=True)
def _log_sum_equation(base, m, k, _p=None, _records=None):
    roots = _exact_quadratic_roots(1, m, -F(base) ** k)        # x(x + m) = base^k
    valid = {r for r in roots if r > 0 and r + m > 0}
    if _is_option(_p):
        return [core.Pick(lambda t: _root_set_text(t) == valid, f'only the roots where both logs exist: {sorted(valid)}')]
    if len(valid) != 1:
        raise core.Cannot('the equation has no single solution')
    return [valid.pop()]


_RAD = math.radians
_TRIG_FN = {'sin': math.sin, 'cos': math.cos, 'tan': math.tan}


@solver('es_coterminal')
def _coterminal(deg):
    return [F(deg % 360)]


@solver('es_associated')
def _associated(fn, deg, given_fn, x, value_word):
    r = _TRIG_FN[fn](_RAD(deg)) / _TRIG_FN[given_fn](_RAD(x))
    if abs(abs(r) - 1) > 1e-9:
        raise core.Cannot(f'{fn} {deg}° is not ± {given_fn} {x}°')
    return [F(_clean(value_word)) * (1 if r > 0 else -1)]


@solver('es_same_ratio')
def _same_ratio(fn, deg):
    target = _TRIG_FN[fn](_RAD(deg))
    found = [d for d in range(360) if d != deg and abs(_TRIG_FN[fn](_RAD(d)) - target) < 1e-9]
    if len(found) != 1:
        raise core.Cannot('no single other angle')
    return [F(found[0])]


def _quadrant_signs(lo, hi):
    mid = _RAD((lo + hi) / 2)
    return (1 if math.sin(mid) > 0 else -1), (1 if math.cos(mid) > 0 else -1)


def _sin_cos(given, value, lo, hi):
    """(sin x, cos x) from one of them and the quadrant lo < x < hi, by sin² + cos² = 1."""
    ss, cs = _quadrant_signs(lo, hi)
    other = _sqrt_exact(1 - F(value) ** 2)
    if other is None:
        raise core.Cannot('the other ratio is not rational')
    if given == 'sin':
        if (value > 0) != (ss > 0):
            raise core.Cannot('the sign of sin x does not fit the quadrant')
        return F(value), cs * other
    if (value > 0) != (cs > 0):
        raise core.Cannot('the sign of cos x does not fit the quadrant')
    return ss * other, F(value)


@solver('es_pyth_identity')
def _pyth_identity(given, num, den, lo, hi, ask):
    s, c = _sin_cos(given, F(num, den), lo, hi)
    return [{'sin': s, 'cos': c, 'tan': s / c}[ask]]


def _degree_set(text):
    t = _clean(text)
    found = re.findall(r'(-?\d+)\s*°', t)
    if not found:
        return None
    rest = re.sub(r'(-?\d+)\s*°', '', t).replace('and', '').replace('only', '').strip()
    return None if rest else {int(v) for v in found}


@solver('es_trig_eq', problem=True)
def _trig_eq(fn, k, rad, den, _p=None, _records=None):
    value = k * math.sqrt(rad) / den
    sols = [d for d in range(360) if not (fn == 'tan' and d % 180 == 90) and abs(_TRIG_FN[fn](_RAD(d)) - value) < 1e-9]
    if len(sols) != 2:
        raise core.Cannot(f'{fn} x = {value} has {len(sols)} whole-degree solutions')
    if _is_option(_p):
        return [core.Pick(lambda t: _degree_set(t) == set(sols), f'the solutions {sols}')]
    return [F(sols[0]), F(sols[1])]


@solver('es_trig_quadratic')
def _trig_quadratic(fn, a, b, c):
    count = 0
    for r in _exact_quadratic_roots(a, b, c):
        if abs(r) < 1:
            count += 2           # two angles in [0°, 360°) for a sine or a cosine strictly between -1 and 1
        elif abs(r) == 1:
            count += 1
    return [F(count)]


@solver('es_double_angle')
def _double_angle(s_num, s_den, lo, hi, ask):
    s, c = _sin_cos('sin', F(s_num, s_den), lo, hi)
    return [2 * s * c if ask == 'sin' else c * c - s * s]


@solver('es_compound_angle')
def _compound_angle(sa_num, sa_den, cb_num, cb_den, ask):
    sa, cb = F(sa_num, sa_den), F(cb_num, cb_den)
    ca, sb = _sqrt_exact(1 - sa * sa), _sqrt_exact(1 - cb * cb)     # A and B are acute: both positive
    if ca is None or sb is None:
        raise core.Cannot('the other ratios are not rational')
    return [{'sin+': sa * cb + ca * sb, 'sin-': sa * cb - ca * sb, 'cos+': ca * cb - sa * sb, 'cos-': ca * cb + sa * sb}[ask]]


def _surd_sum_value(text):
    """The value of '(√6 + √2)/4', '(1 + √2)/2', '√2/4', '(√2 − √6)/4' (None if unread)."""
    t = _clean(text).replace(' ', '')
    m = re.fullmatch(r'\((.+)\)/(\d+)', t) or re.fullmatch(r'(.+)/(\d+)', t)
    if not m:
        return None
    total = 0.0
    for sign, body in re.findall(r'([+-]?)([^+-]+)', m.group(1)):
        mt = re.fullmatch(r'(\d*)√(\d+)', body) or re.fullmatch(r'(\d+)()', body)
        if not mt:
            return None
        k = int(mt.group(1)) if mt.group(1) else 1
        r = int(mt.group(2)) if mt.group(2) else 1
        total += (-1 if sign == '-' else 1) * k * math.sqrt(r)
    return total / int(m.group(2))


@solver('es_compound_exact')
def _compound_exact(fn, deg, a, b):
    if deg not in (a + b, a - b):
        raise core.Cannot('the angle is not the sum or difference shown')
    target = _TRIG_FN[fn](_RAD(deg))
    return [core.Pick(lambda t: _surd_sum_value(t) is not None and abs(_surd_sum_value(t) - target) < 1e-9,
                      f'{fn} {deg}° = {target:.6f}')]


@solver('es_vec_dependent')
def _vec_dependent(u, v):
    dep = u[0] * v[1] - u[1] * v[0] == 0
    return [_words(lambda t: t.startswith('dependent') if dep else t.startswith('independent'),
                   'one vector is a multiple of the other' if dep else 'the determinant is not zero')]


@solver('es_vec_k')
def _vec_k(p, v):
    return [F(p * v[1], v[0])]                  # (p, k) parallel to (v0, v1): p·v1 − k·v0 = 0


@solver('es_vec_combination')
def _vec_combination(u, v, w):
    det = F(u[0] * v[1] - u[1] * v[0])
    if det == 0:
        raise core.Cannot('u and v are not a basis')
    return [(F(w[0]) * v[1] - F(w[1]) * v[0]) / det, (F(u[0]) * w[1] - F(u[1]) * w[0]) / det]


@solver('es_dot')
def _dot(u, v):
    return [F(u[0] * v[0] + u[1] * v[1])]


@solver('es_dot_angle')
def _dot_angle(mu, mv, deg):
    value = mu * mv * math.cos(_RAD(deg))
    if abs(value * 2 - round(value * 2)) > 1e-9:
        raise core.Cannot('the scalar product is not exact')
    return [F(round(value * 2), 2)]


@solver('es_perp_k')
def _perp_k(a, v):
    return [F(-a * v[0], v[1])]                 # (a, k)·(v0, v1) = 0


@solver('es_vec_angle')
def _vec_angle(u, v):
    d = u[0] * v[0] + u[1] * v[1]
    return [core.Approx(math.degrees(math.acos(d / math.hypot(*u) / math.hypot(*v))), ('dp', 1))]


@solver('es_orthonormal')
def _orthonormal(u, v):
    uf, vf = [F(n, d) for n, d in u], [F(n, d) for n, d in v]
    dot = uf[0] * vf[0] + uf[1] * vf[1]
    unit = uf[0] ** 2 + uf[1] ** 2 == 1 and vf[0] ** 2 + vf[1] ** 2 == 1
    if dot:
        return [_words(lambda t: t.startswith('not orthogonal'), 'the scalar product is not zero')]
    if unit:
        return [_words(lambda t: t.startswith('orthonormal'), 'perpendicular and both of length 1')]
    return [_words(lambda t: t.startswith('orthogonal,'), 'perpendicular but not of length 1')]


# the steps of each proof, as patterns on the lower-case step text (written from the proofs themselves)
_PROOF_STEPS = {
    'area': (r'draw the height h from a\b', r'sin c = h/b\b', r'^so h = b sin c\b', r'½ × base × height = ½ × a × h',
             r'^so the area is ½ab sin c'),
    'sine': (r'draw the height h from c\b', r'contains a, sin a = h/b, so h = b sin a\b',
             r'contains b, sin b = h/a, so h = a sin b\b', r'^so b sin a = a sin b\b', r'a/sin a = b/sin b'),
    'cosine': (r'draw the height ch from c to ab', r'ahc: ch² = b² - x²', r'bhc: ch² = a² - \(c - x\)²',
               r'gives a² = b² \+ c² - 2cx', r'^in triangle ahc, x = b cos a\b', r'^so a² = b² \+ c² - 2bc cos a\b'),
}


# What each step of the proofs rests on, read from the mathematics (1-based positions): the area needs only the height
# (step 1); the two expressions for h (sine rule) or for CH² (cosine rule) need only the drawn height; x = b cos A needs
# only the height. Any other step needs the one before it.
_PROOF_NEEDS = {
    'area': {1: (), 2: (1,), 3: (2,), 4: (1,), 5: (3, 4)},
    'sine': {1: (), 2: (1,), 3: (1,), 4: (2, 3), 5: (4,)},
    'cosine': {1: (), 2: (1,), 3: (1,), 4: (2, 3), 5: (1,), 6: (4, 5)},
}


@solver('es_proof_order', problem=True)
def _proof_order(proof, _p=None, _records=None):
    out = [v for v in _steps_verdicts(_p, _PROOF_STEPS[proof]) if not v.ok]
    # the orders a pupil may give: the stored prerequisites must be exactly what the mathematics needs
    keyed = str(_p.get('correct_answer_raw') or '').split('|')[1:]
    stored = _p.get('answer_step_prereqs') or {}
    for pos, sid in enumerate(keyed, 1):
        want = sorted(keyed[n - 1] for n in _PROOF_NEEDS[proof][pos])
        if sorted(stored.get(sid) or []) != want:
            out.append(core.Verdict(False, f'step {pos} is stored as needing {stored.get(sid)}, the proof needs {want}'))
    return out or [core.Verdict(True)]


@solver('es_proof_next')
def _proof_next(proof, done):
    """Every step that can come next (all it needs is shown) is a right answer: the engine reports a second option
    that passes."""
    needs = _PROOF_NEEDS[proof]
    pats = [_PROOF_STEPS[proof][pos - 1] for pos in needs if pos > done and all(n <= done for n in needs[pos])]
    return [core.Pick(lambda t: any(re.search(pat, core.norm_text(_clean(t))) for pat in pats),
                      f'a step that can follow step {done} of the proof')]


def _exact_trig_value(fn, deg):
    """sin or cos of a whole number of degrees as a Fraction when it is one of 0, ±1/2, ±1 (else None)."""
    v = _TRIG_FN[fn](_RAD(deg))
    two = round(v * 2)
    return F(two, 2) if abs(v * 2 - two) < 1e-12 else None


@solver('es_tri_area')
def _tri_area(a, b, C):
    s = _exact_trig_value('sin', C)
    if s is not None:
        return [F(a * b) * s / 2]
    return [core.Approx(0.5 * a * b * math.sin(_RAD(C)), ('dp', 1))]


@solver('es_cos_rule_side')
def _cos_rule_side(a, b, C):
    cs = _exact_trig_value('cos', C)
    if cs is not None:
        return [core.sqrt_atom(F(a * a + b * b) - 2 * a * b * cs, ('dp', 1))]
    return [core.Approx(math.sqrt(a * a + b * b - 2 * a * b * math.cos(_RAD(C))), ('dp', 1))]


@solver('es_sin_rule_side')
def _sin_rule_side(a, A, B):
    return [core.Approx(a * math.sin(_RAD(B)) / math.sin(_RAD(A)), ('dp', 1))]


@solver('es_cos_rule_angle')
def _cos_rule_angle(a, b, c):
    cos_c = F(a * a + b * b - c * c, 2 * a * b)
    if abs(cos_c) > 1:
        raise core.Cannot('no triangle has these sides')
    deg = math.degrees(math.acos(float(cos_c)))
    if abs(deg - round(deg)) < 1e-9:
        return [F(round(deg))]
    return [core.Approx(deg, ('dp', 1))]


@solver('es_linear_change')
def _linear_change(a, b, mean, sd, ask):
    m2, s2 = fr(a) * mean + fr(b), abs(fr(a)) * sd
    return {'mean': [m2], 'sd': [s2], 'both': [m2, s2]}[ask]
