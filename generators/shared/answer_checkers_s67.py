"""Answer checkers for European School maths S6-S7 (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 1).

The S7 map (`generators/eursc/maths67_kinds_map.py`, ANSWERS) needs answers the GCSE checkers cannot read: exact values
and expressions with e, ln and the trigonometric functions, complex numbers, intervals, limits, points and vectors in
space, directions, planes, lists of exact values, and values rounded as a question asks or read from a GDC. They live
here, apart from `answer_checkers.py`, so that no GCSE or S4/S5 answer is graded differently; that module imports this
one at its end, which registers them.

Pupil text is read by one parser (`parse_math`): the usual signs (−, ×, ÷, ·, π, √, ∞, superscripts), implicit
multiplication (2x, xe^x, 2ln x, sin 2x), `e` for Euler's number, `ln` and `log` (base 10), `i` where a complex
number is asked, and only the letters the question allows. It never evaluates Python: identifiers are whitelisted
before SymPy sees the text, and the tree is size-checked before anything is simplified. Equal values are compared
numerically to 1e-9 (an exact check would need SymPy to prove identities such as ln 6 = ln 2 + ln 3); expressions are
compared at sample points where the key is defined.

Every checker returns the usual dict: ``correct``, ``normalized_user``, ``normalized_correct``, ``feedback``, and
``wrong_form`` when the value is right but written in a form the question does not accept (a decimal for an exact
value, a + bi where r·e^{iθ} is asked).
"""
from __future__ import annotations

import math
import re

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

from generators.shared.answer_checkers import register_checker

MAX_LEN = 200
MAX_NODES = 200
MAX_INT_DIGITS = 12
MAX_POWER = 12                       # |a literal exponent|; e^(...) may have any exponent
TOL = 1e-9

_TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)
class _log10(sp.Function):
    """log typed by a pupil: base 10, as on a calculator (ln is the natural logarithm)."""

    @classmethod
    def eval(cls, arg):
        return sp.log(arg, 10)


_FUNCS = {
    'sqrt': sp.sqrt, 'exp': sp.exp, 'ln': sp.log, 'log': _log10,
    'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan,
}
_CONSTS = {'pi': sp.pi, 'e': sp.E, 'oo': sp.oo}
# SymPy's own names for the parser (Add, Mul, Integer, ...), without the one-letter ones (E, I, N, O, Q, S: N(pi, 10**8)
# would run while parsing); pupil text cannot name them, since `_check_identifiers` whitelists every identifier first.
_GLOBALS = {name: getattr(sp, name) for name in sp.__all__ if len(name) > 1}
_SUPERS = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻', '0123456789-')
_DECIMAL_COMMA = re.compile(r'^\s*[+-]?\d+,\d+\s*$')

CORRECT = 'Correct!'
NOT_QUITE = 'Not quite. Check your working.'


class Unreadable(ValueError):
    """The pupil's text is not a maths expression this checker can read (the message says why)."""


# ---------------------------------------------------------------------------------------------------------------------
# Reading pupil text
# ---------------------------------------------------------------------------------------------------------------------

def _superscripts(s):
    """x² -> x^(2), e⁻ˣ is not typed by pupils; a run of superscript digits becomes one exponent."""
    return re.sub(r'[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+', lambda m: '^(' + m.group(0).translate(_SUPERS) + ')', s)


def _roots(s):
    """√(…) -> sqrt(…), √2 -> sqrt(2), √x -> sqrt(x)."""
    s = s.replace('√(', 'sqrt(')
    return re.sub(r'√\s*([0-9.]+|[A-Za-z])', r'sqrt(\1)', s)


def normalize(text):
    """Pupil text with the typographic signs replaced by the ones the parser reads."""
    s = str(text or '').strip()
    s = (s.replace('−', '-').replace('–', '-').replace('—', '-').replace('×', '*').replace('·', '*')
         .replace('÷', '/').replace('π', 'pi').replace('∞', 'oo').replace('ℯ', 'e').replace('ⅈ', 'i')
         .replace('**', '^'))
    s = re.sub(r'(?i)\binfinity\b|\binf\b', 'oo', s)
    s = _superscripts(_roots(s))
    # sin²x, sin^2 x, sin^(2)(2x): the power of a trigonometric function, written (sin x)^2 for the parser
    s = re.sub(r'\b(sin|cos|tan)\s*\^\s*\(?\s*(\d)\s*\)?\s*(\([^()]*\)|[0-9]*[A-Za-z])',
               r'(\1(\3))^\2', s)
    # a function name typed against a number: ln2x, cos3x -> ln 2x, cos 3x (sinx is split with the letters)
    s = re.sub(r'(?<![A-Za-z])(sin|cos|tan|ln|log|exp|sqrt)(?=[0-9])', r'\1 ', s)
    return s


def _segment(ident, tokens):
    """``ident`` as a run of known tokens, longest first at each step (ipi -> i pi, xlnx -> x ln x), or None."""
    best = {0: []}
    for start in range(len(ident)):
        if start not in best:
            continue
        for tok in tokens:
            end = start + len(tok)
            if ident.startswith(tok, start) and (end not in best or len(best[start]) + 1 < len(best[end])):
                best[end] = best[start] + [tok]
    return best.get(len(ident))


def _respace(s, letters):
    """Every identifier split into known tokens with spaces between them; Unreadable for anything else."""
    tokens = set(_FUNCS) | set(_CONSTS) | set(letters) | {'e'}

    def repl(m):
        ident = m.group(0)
        if '_' in ident:
            raise Unreadable('Use only numbers, letters and the usual signs.')
        parts = _segment(ident, tokens)
        if parts is None:
            if 'C' in ident or (ident == 'c' and 'c' not in letters):
                raise Unreadable('Leave out the constant: the question fixes the value, so there is no + C.')
            raise Unreadable(f'"{ident}" is not something this answer can contain.')
        return ' ' + ' '.join(parts) + ' '
    return re.sub(r'[A-Za-z_][A-Za-z_]*', repl, s)


MAX_E_POWER = 700                   # e^700 is about 1e304, the largest a float holds


def _bound(node, depth=0):
    """An upper bound on |value| of a constant tree (unevaluated), or None when unknown or too large to compute safely:
    9^(9^9) has no bound, so it is refused before SymPy tries to evaluate it."""
    if depth > 30:
        return None
    if node.is_Number:
        try:
            return abs(float(node))
        except (TypeError, OverflowError):
            return None
    if node in (sp.pi, sp.E):
        return 3.2
    if node == sp.I:
        return 1.0
    if node.free_symbols:
        return None
    args = [_bound(a, depth + 1) for a in node.args]
    if any(a is None for a in args):
        return None
    if isinstance(node, sp.Add):
        return sum(args)
    if isinstance(node, sp.Mul):
        out = 1.0
        for a in args:
            out *= max(a, 1e-300)
            if out > 1e300:
                return None
        return out
    if isinstance(node, sp.Pow):
        base, exponent = args
        limit = MAX_E_POWER if node.args[0] == sp.E else MAX_POWER * 4
        if exponent > limit:
            return None
        try:
            return max(base, 1.0) ** exponent
        except OverflowError:
            return None
    if isinstance(node, sp.exp):
        return None if args[0] > MAX_E_POWER else math.exp(args[0])
    if isinstance(node, (sp.sin, sp.cos)):
        return 1.0
    if args:
        return max(max(args), 1.0) * 1e6       # ln, tan, log10: generous, still finite
    return None


def _within_caps(expr):
    nodes, stack = 0, [expr]
    while stack:
        node = stack.pop()
        nodes += 1
        if nodes > MAX_NODES:
            return False
        if isinstance(node, sp.Integer) and len(str(abs(node.p))) > MAX_INT_DIGITS:
            return False
        if isinstance(node, sp.Pow):
            base, exponent = node.args
            if exponent.free_symbols:
                if base.free_symbols:
                    # x^x and the like: no lesson asks for one (2^x, 1.08^t and e^(2x) are fine)
                    return False
            else:
                size = _bound(exponent)
                if size is None or size > (MAX_E_POWER if base == sp.E else MAX_POWER):
                    return False
        if isinstance(node, sp.exp) and not node.args[0].free_symbols:
            size = _bound(node.args[0])
            if size is None or size > MAX_E_POWER:
                return False
        stack.extend(node.args)
    return True


def parse_math(text, letters=(), *, complex_unit=False):
    """A SymPy expression for pupil text, using only ``letters`` (and i when ``complex_unit``); raises Unreadable."""
    s = normalize(text)
    if not s:
        raise Unreadable('Enter your answer.')
    if len(s) > MAX_LEN:
        raise Unreadable('That answer is too long.')
    if _DECIMAL_COMMA.match(s):
        s = s.replace(',', '.')
    if any(ch in s for ch in '\'"[]{};@`$\\!?%<>|&~#=,:'):
        raise Unreadable('Enter one value, using numbers and the usual signs.')
    if re.search(r'(?<!\d)\.|\.(?!\d)', s):
        raise Unreadable('A dot can only be a decimal point.')
    if '()' in s.replace(' ', ''):
        raise Unreadable('Check the brackets in your answer.')
    if re.search(r'(?i)\b(import|exec|eval|open|lambda|class|def)\b', s):
        raise Unreadable('Enter a maths expression.')
    if re.search(r'(?<![A-Za-z])e\s*\^\s*-?\d+(\.\d+)?\s*[A-Za-z(]', s):
        raise Unreadable('Put the power of e in brackets: e^(2x), not e^2x.')
    names = set(letters) | ({'i'} if complex_unit else set())
    s = _respace(s, names)
    local = dict(_FUNCS)
    local.update(_CONSTS)
    for name in names:
        local[name] = sp.I if (name == 'i' and complex_unit) else sp.Symbol(name, real=True)
    try:
        raw = parse_expr(s, local_dict=dict(local), global_dict=dict(_GLOBALS), transformations=_TRANSFORMS,
                         evaluate=False)
        if not isinstance(raw, sp.Expr) or not _within_caps(raw):
            raise Unreadable('That expression is too big to check.')
        out = parse_expr(s, local_dict=dict(local), global_dict=dict(_GLOBALS), transformations=_TRANSFORMS)
        if out.has(sp.nan, sp.zoo):
            raise Unreadable('That is not a number: check for a division by 0 or ∞ − ∞.')
        return out
    except Unreadable:
        raise
    except Exception as exc:  # noqa: BLE001 - any parser failure is unreadable text
        raise Unreadable('Check the brackets and signs in your answer.') from exc


def _value(expr):
    """A complex float for a constant expression, or None (undefined, infinite or not a number)."""
    try:
        v = complex(sp.N(expr, 30))
    except (TypeError, ValueError, ZeroDivisionError, OverflowError):
        return None
    if math.isnan(v.real) or math.isnan(v.imag) or math.isinf(v.real) or math.isinf(v.imag):
        return None
    return v


def same_value(a, b):
    va, vb = _value(a), _value(b)
    if va is None or vb is None:
        return False
    return abs(va - vb) <= TOL * max(1.0, abs(vb))


def pretty(text):
    """A key as the pupil reads it: 2√5, π/3, ∞, x², without the parser's * and **."""
    s = str(text)
    s = s.replace('**', '^').replace('sqrt', '√').replace('pi', 'π').replace('-oo', '−∞').replace('oo', '∞')
    s = re.sub(r'(?<=[0-9)])\*(?=[A-Za-zπ√(])', '', s)
    s = s.replace('*', '×').replace('-', '−')
    return s


def _result(correct, user, key, feedback=None, **extra):
    out = {'correct': bool(correct), 'normalized_user': str(user or '').strip()[:MAX_LEN],
           'normalized_correct': pretty(key), 'feedback': feedback or (CORRECT if correct else NOT_QUITE)}
    out.update(extra)
    return out


def _unreadable(user, key, exc):
    return _result(False, user, key, str(exc))


def _split_key(raw):
    """``value|option`` -> (value, option or '')."""
    value, _, option = str(raw).partition('|')
    return value.strip(), option.strip()


# ---------------------------------------------------------------------------------------------------------------------
# Single values
# ---------------------------------------------------------------------------------------------------------------------

def _is_decimal_text(text):
    return bool(re.search(r'\d[.,]\d', str(text)))


@register_checker('exact_value')
def check_exact_value(correct_raw, user_answer):
    """An exact value (ln 3 / 2, 2√5, e², π/3). A decimal close to it is refused with a note, unless the key is a
    terminating decimal itself."""
    key_text, _ = _split_key(correct_raw)
    key = parse_math(key_text)
    try:
        user = parse_math(user_answer)
    except Unreadable as exc:
        return _unreadable(user_answer, key_text, exc)
    if user.free_symbols:
        return _result(False, user_answer, key_text, 'Give a number, not an expression in a letter.')
    if same_value(user, key):
        if _is_decimal_text(user_answer) and not (key.is_Rational and _terminates(key)):
            return _result(False, user_answer, key_text, 'That is a decimal: give the exact value.', wrong_form=True)
        return _result(True, user_answer, key_text)
    va, vk = _value(user), _value(key)
    if (_is_decimal_text(user_answer) and va is not None and vk is not None
            and abs(va - vk) <= 0.005 * max(1.0, abs(vk))):
        return _result(False, user_answer, key_text, 'That is a rounded decimal: give the exact value.',
                       wrong_form=True)
    return _result(False, user_answer, key_text)


def _terminates(r):
    q = sp.Rational(r).q
    while q % 2 == 0:
        q //= 2
    while q % 5 == 0:
        q //= 5
    return q == 1


@register_checker('rounded')
def check_rounded(correct_raw, user_answer):
    """A value rounded as the question says, or read from a GDC: ``key|unit`` (4.62|0.01). Accepted within one unit of
    the last place of the key, so a calculator that rounds the other way at a half is not marked wrong; more digits
    are accepted too. Too few digits gets a note on the accuracy."""
    key_text, unit_text = _split_key(correct_raw)
    key = float(sp.Rational(key_text))
    unit = float(sp.Rational(unit_text or '0'))
    if unit <= 0:
        raise ValueError('invalid_correct_answer')
    try:
        user = parse_math(user_answer)
    except Unreadable as exc:
        return _unreadable(user_answer, key_text, exc)
    v = _value(user)
    if v is None or abs(v.imag) > TOL:
        return _result(False, user_answer, key_text, 'Enter a number.')
    diff = abs(v.real - key)
    if diff <= unit * (1 + 1e-9):
        return _result(True, user_answer, key_text)
    shown = _decimals(user_answer)
    needed = _decimals(key_text)
    if shown is not None and shown < needed and diff <= 10 ** (-shown) * 0.5 + unit:
        return _result(False, user_answer, key_text, 'Give your answer to the accuracy the question asks.',
                       wrong_form=True)
    return _result(False, user_answer, key_text)


def _decimals(text):
    m = re.search(r'\d+(?:[.,](\d+))?\s*$', normalize(text))
    if not m:
        return None
    return len(m.group(1) or '')


@register_checker('limit')
def check_limit(correct_raw, user_answer):
    """A limit: a value, +∞ or −∞ (∞ alone is +∞)."""
    key_text, _ = _split_key(correct_raw)
    key = parse_math(key_text)
    text = normalize(user_answer).replace(' ', '')
    if re.fullmatch(r'\+?oo', text):
        return _result(key == sp.oo, user_answer, key_text)
    if text == '-oo':
        return _result(key == -sp.oo, user_answer, key_text)
    if key in (sp.oo, -sp.oo):
        try:
            parse_math(user_answer)
        except Unreadable as exc:
            return _unreadable(user_answer, key_text, exc)
        return _result(False, user_answer, key_text)
    return check_exact_value(key_text, user_answer)


# ---------------------------------------------------------------------------------------------------------------------
# Expressions in a letter
# ---------------------------------------------------------------------------------------------------------------------

_SAMPLES = (0.37, 0.81, 1.23, 1.67, 2.29, 2.83, 3.41, 4.07, 5.37, 6.71, 8.13, 10.6, 12.9,
            -0.43, -1.27, -2.11, -3.05, -4.59, -6.23, -8.17, -10.3, -12.7)


def _strip_lhs(text):
    """'y = 3x + 1', "f'(x) = 6x", 'F(x)=x^2' -> the right-hand side (one '=' only)."""
    s = str(text or '')
    if s.count('=') == 1:
        return s.split('=', 1)[1]
    return s


@register_checker('expression')
def check_expression(correct_raw, user_answer):
    """An expression in one letter (x by default, ``key|t`` for t): a derivative, a primitive fixed by a value, an
    inverse, a line y = mx + p. Equal when the two agree at every sample point where the key is defined (at least
    four)."""
    key_text, letter = _split_key(correct_raw)
    letter = letter or 'x'
    var = sp.Symbol(letter, real=True)
    key = parse_math(key_text, (letter,))
    try:
        user = parse_math(_strip_lhs(user_answer), (letter,))
    except Unreadable as exc:
        return _unreadable(user_answer, key_text, exc)
    fk = sp.lambdify(var, key, modules='mpmath')
    try:
        fu = sp.lambdify(var, user, modules='mpmath')
    except Exception:  # noqa: BLE001 - 1/0 and the like: not a function to compare
        return _result(False, user_answer, key_text)
    used = 0
    for x0 in _SAMPLES:
        try:
            k = complex(fk(x0))
        except (ZeroDivisionError, ValueError, OverflowError, TypeError):
            continue
        if abs(k.imag) > TOL or math.isinf(k.real) or math.isnan(k.real):
            continue
        try:
            u = complex(fu(x0))
        except (ZeroDivisionError, ValueError, OverflowError, TypeError):
            return _result(False, user_answer, key_text)
        if not (abs(u - k) <= TOL * max(1.0, abs(k))):       # written so that a NaN fails too
            return _result(False, user_answer, key_text)
        used += 1
    if used < 4:
        raise ValueError('invalid_correct_answer')
    return _result(True, user_answer, key_text)


# ---------------------------------------------------------------------------------------------------------------------
# Complex numbers
# ---------------------------------------------------------------------------------------------------------------------

_EXP_FORM = re.compile(r'^\s*(?P<r>.*?)\s*\*?\s*(?:e\s*\^|exp)\s*\(\s*(?P<arg>.+)\)\s*$')


@register_checker('complex')
def check_complex(correct_raw, user_answer):
    """A complex number; ``key|alg`` asks for a + bi, ``key|exp`` for r·e^{iθ} with r > 0 and θ in ]−π, π]."""
    key_text, form = _split_key(correct_raw)
    key = parse_math(key_text, complex_unit=True)
    try:
        user = parse_math(user_answer, complex_unit=True)
    except Unreadable as exc:
        return _unreadable(user_answer, key_text, exc)
    if not same_value(user, key):
        return _result(False, user_answer, key_text)
    text = normalize(user_answer)
    if form == 'alg' and re.search(r'e\s*\^|exp|sin|cos', text):
        return _result(False, user_answer, key_text, 'Right value: now write it in the form a + bi.', wrong_form=True)
    if form == 'exp':
        m = _EXP_FORM.match(text)
        if not m or 'i' not in m.group('arg'):
            return _result(False, user_answer, key_text, 'Right value: now write it in the form r·e^(iθ).',
                           wrong_form=True)
        r_text = m.group('r').strip()
        try:
            r = sp.Integer(1) if r_text in ('', '+') else parse_math(r_text)
            theta = sp.simplify(parse_math(m.group('arg'), complex_unit=True) / sp.I)
        except Unreadable:
            return _result(False, user_answer, key_text, 'Right value: now write it in the form r·e^(iθ).',
                           wrong_form=True)
        rv, tv = _value(r), _value(theta)
        if rv is None or tv is None or abs(rv.imag) > TOL or abs(tv.imag) > TOL or rv.real <= 0:
            return _result(False, user_answer, key_text, 'In r·e^(iθ), r is the modulus: a positive number.',
                           wrong_form=True)
        if not (-math.pi + TOL < tv.real <= math.pi + TOL):
            return _result(False, user_answer, key_text, 'Right number: give the argument θ in ]−π, π].',
                           wrong_form=True)
    return _result(True, user_answer, key_text)


# ---------------------------------------------------------------------------------------------------------------------
# Points, vectors, directions, lists
# ---------------------------------------------------------------------------------------------------------------------

def _tuple(text, what='coordinates'):
    s = normalize(text).strip()
    s = re.sub(r'^[A-Za-z]\s*(?=\()', '', s)               # P(1, 2) -> (1, 2)
    if s.startswith('(') and s.endswith(')'):
        s = s[1:-1]
    parts = [p for p in re.split(r'[;,]', s)]
    if len(parts) < 2 or any(not p.strip() for p in parts):
        raise Unreadable(f'Separate the {what} with commas: (1, 2, 3).')
    return [parse_math(p) for p in parts]


def _tuple_check(correct_raw, user_answer, what, *, direction=False):
    key_text, _ = _split_key(correct_raw)
    key = _tuple(key_text, what)
    try:
        user = _tuple(user_answer, what)
    except Unreadable as exc:
        return _unreadable(user_answer, key_text, exc)
    if len(user) != len(key):
        return _result(False, user_answer, key_text, f'Give {len(key)} {what}.')
    if direction:
        ku = [_value(k) for k in key]
        uu = [_value(u) for u in user]
        if any(v is None for v in ku + uu):
            return _result(False, user_answer, key_text)
        if all(abs(v) <= TOL for v in uu):
            return _result(False, user_answer, key_text, 'The zero vector has no direction.')
        ok = all(abs(uu[a] * ku[b] - uu[b] * ku[a]) <= TOL * max(1.0, abs(uu[a] * ku[b]))
                 for a in range(len(ku)) for b in range(a + 1, len(ku)))
        return _result(ok, user_answer, key_text)
    return _result(all(same_value(u, k) for u, k in zip(user, key)), user_answer, key_text)


@register_checker('point')
def check_point(correct_raw, user_answer):
    """A point (x, y) or (x, y, z) with exact coordinates."""
    return _tuple_check(correct_raw, user_answer, 'coordinates')


@register_checker('vector3')
def check_vector3(correct_raw, user_answer):
    """A vector in space, its three components exact: (2, −1, 3)."""
    return _tuple_check(correct_raw, user_answer, 'components')


@register_checker('direction')
def check_direction(correct_raw, user_answer):
    """A direction or normal vector: any non-zero multiple of the key."""
    return _tuple_check(correct_raw, user_answer, 'components', direction=True)


def _items(text, complex_unit=False):
    s = normalize(text)
    s = re.sub(r'(?i)\b(or|and)\b', ',', s)
    s = re.sub(r'\b[A-Za-z]\s*=\s*', '', s)                # x = 1, x = 2
    parts = [p for p in re.split(r'[;,]', s) if p.strip()]
    if not parts:
        raise Unreadable('Enter the values separated by commas.')
    return [parse_math(p, complex_unit=complex_unit) for p in parts]


@register_checker('exact_list')
def check_exact_list(correct_raw, user_answer):
    """Several exact values in any order (the solutions of an equation): '1, ln 3', 'π/6, 5π/6'. A key marked
    ``|cplx`` holds complex numbers ('2+3i, 2-3i|cplx': the two roots of a quadratic), and i is read as the unit."""
    key_text, form = _split_key(correct_raw)
    cu = form == 'cplx'
    key = _items(key_text, cu)
    try:
        user = _items(user_answer, cu)
    except Unreadable as exc:
        return _unreadable(user_answer, key_text, exc)
    left = list(key)
    for u in user:
        hit = next((k for k in left if same_value(u, k)), None)
        if hit is None:
            return _result(False, user_answer, key_text,
                           'Not quite: check each value, and that you have every solution and only those.')
        left.remove(hit)
    if left:
        return _result(False, user_answer, key_text, 'Not quite: check that you have every solution.')
    return _result(True, user_answer, key_text)


# ---------------------------------------------------------------------------------------------------------------------
# Planes
# ---------------------------------------------------------------------------------------------------------------------

_XYZ = ('x', 'y', 'z')


def _plane_coefficients(text):
    s = normalize(text)
    if s.count('=') != 1:
        raise Unreadable('Write an equation such as 2x − y + 3z = 7.')
    left, right = s.split('=')
    expr = sp.expand(parse_math(left, _XYZ) - parse_math(right, _XYZ))
    syms = [sp.Symbol(c, real=True) for c in _XYZ]
    poly = sp.Poly(expr, *syms)
    if poly.total_degree() != 1:
        raise Unreadable('A plane has an equation ax + by + cz = d, with no powers or products of x, y, z.')
    coefs = [poly.coeff_monomial(s) for s in syms] + [poly.coeff_monomial(1)]
    return coefs


@register_checker('plane')
def check_plane(correct_raw, user_answer):
    """A Cartesian equation of a plane: any non-zero multiple of the key's equation."""
    key_text, _ = _split_key(correct_raw)
    key = _plane_coefficients(key_text)
    try:
        user = _plane_coefficients(user_answer)
    except Unreadable as exc:
        return _unreadable(user_answer, key_text, exc)
    except Exception:  # noqa: BLE001 - Poly refuses something unusual: unreadable
        return _result(False, user_answer, key_text, 'Write an equation such as 2x − y + 3z = 7.')
    kv = [_value(k) for k in key]
    uv = [_value(u) for u in user]
    if any(v is None for v in kv + uv):
        return _result(False, user_answer, key_text)
    ok = all(abs(uv[a] * kv[b] - uv[b] * kv[a]) <= TOL * max(1.0, abs(uv[a] * kv[b]))
             for a in range(4) for b in range(a + 1, 4))
    return _result(ok, user_answer, key_text)


# ---------------------------------------------------------------------------------------------------------------------
# Intervals
# ---------------------------------------------------------------------------------------------------------------------

_INTERVAL = re.compile(r'^\s*([\[\](])\s*(.+?)\s*[;,]\s*(.+?)\s*([\[\])])\s*$')
_REALS = re.compile(r'^\s*(?:R|ℝ|reals?)\s*$', re.I)
_REALS_MINUS = re.compile(r'^\s*(?:R|ℝ)\s*(?:\\|∖|-)\s*\{(.+)\}\s*$', re.I)
_INEQ_CHAIN = re.compile(r'^\s*(.+?)\s*(<=|<|≤)\s*x\s*(<=|<|≤)\s*(.+?)\s*$')
_INEQ_ONE = re.compile(r'^\s*x\s*(<=|>=|<|>|≤|≥)\s*(.+?)\s*$')


def _endpoint(text):
    t = normalize(text).replace(' ', '')
    if re.fullmatch(r'\+?oo', t):
        return sp.oo
    if t == '-oo':
        return -sp.oo
    return parse_math(text)


def _piece(text):
    """One interval, the real line, the real line minus points, or an inequality in x."""
    if _REALS.match(text):
        return sp.S.Reals
    m = _REALS_MINUS.match(text)
    if m:
        points = [parse_math(p) for p in re.split(r'[;,]', m.group(1)) if p.strip()]
        return sp.Complement(sp.S.Reals, sp.FiniteSet(*points))
    m = _INTERVAL.match(text)
    if m:
        lb, a, b, rb = m.groups()
        lo, hi = _endpoint(a), _endpoint(b)
        left_open = lb in '](' or lo == -sp.oo
        right_open = rb in '[)' or hi == sp.oo
        if (lo == -sp.oo and lb == '[') or (hi == sp.oo and rb == ']'):
            raise Unreadable('∞ is never included: write ]−∞ or +∞[.')
        return sp.Interval(lo, hi, left_open, right_open)
    t = normalize(text)
    m = _INEQ_CHAIN.match(t)
    if m:
        a, op1, op2, b = m.groups()
        return sp.Interval(_endpoint(a), _endpoint(b), op1 == '<', op2 == '<')
    m = _INEQ_ONE.match(t)
    if m:
        op, a = m.groups()
        v = _endpoint(a)
        if op in ('<', '<=', '≤'):
            return sp.Interval(-sp.oo, v, True, op == '<')
        return sp.Interval(v, sp.oo, op == '>', True)
    raise Unreadable('Write an interval such as ]−2, 3], or a union with ∪.')


def parse_set(text):
    s = str(text or '').replace('∪', ' U ').replace('⋃', ' U ')
    s = normalize(s)
    pieces = [p for p in re.split(r'\s*[Uu]\s*(?=[\[\](]|R\b|ℝ)|\s+or\s+', s) if p.strip()]
    if not pieces:
        raise Unreadable('Enter an interval.')
    out = sp.EmptySet
    for p in pieces:
        out = sp.Union(out, _piece(p))
    return out


@register_checker('interval')
def check_interval(correct_raw, user_answer):
    """An interval or a union, in the lessons' notation ]a, b] or with (a, b], ℝ, ℝ∖{1}, or as an inequality in x."""
    key_text, _ = _split_key(correct_raw)
    key = parse_set(key_text)
    try:
        user = parse_set(user_answer)
    except Unreadable as exc:
        return _unreadable(user_answer, key_text, exc)
    try:
        same = sp.simplify(sp.SymmetricDifference(user, key)) == sp.EmptySet
    except Exception:  # noqa: BLE001
        same = False
    return _result(same, user_answer, key_text)
