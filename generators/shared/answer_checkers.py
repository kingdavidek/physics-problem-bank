"""Server-side answer checkers for typed (non-MCQ) practice questions."""

from __future__ import annotations

import json
import re
import math
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from fractions import Fraction
from functools import lru_cache

import sympy
from sympy import Add, Integer, Mul, Pow, expand, factor_list, nsimplify, simplify, sqrt, pi
from sympy.core.sympify import SympifyError
from sympy.polys.polyerrors import PolynomialError
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

from generators.shared import answer_units
from generators.shared.answer_units import UNIT_ANSWER_TYPES
from generators.shared.sql_checker import (
    compare_sql_queries,
    normalize_sql_query,
    score_sql_queries,
    sql_partial_credit_threshold,
)
from generators.shared.text_keywords import text_keyword_aliases, text_keyword_labels

CHECKERS: dict[str, callable] = {}

# Answer types that use SymPy expression parsing — require session-bound keys on the API.
SYMPY_ANSWER_TYPES = frozenset({'algebraic', 'quadratic_roots', 'formula_fraction',
                                # European School maths S6-S7 (answer_checkers_s67, registered at the end of this file)
                                'exact_value', 'rounded', 'limit', 'expression', 'complex', 'point', 'vector3',
                                'direction', 'exact_list', 'plane', 'interval'})

MAX_USER_ANSWER_LEN = 2000
MAX_UNIT_ECHO_LEN = 80            # the typed text echoed back in a unit refusal
MAX_SYMPY_EXPR_LEN = 200
# Size caps applied to every parsed pupil expression (see _within_sympy_caps).
MAX_SYMPY_NODES = 160
MAX_SYMPY_EXPONENT = 12           # |exponent| of any single power
MAX_SYMPY_NESTED_EXPONENT = 100   # product of the exponents of nested powers, ((x^9)^9)^9 -> 729
MAX_SYMPY_INT_DIGITS = 12
MAX_SYMPY_TOTAL_POWER = 8         # sum of the exponents of every power that has a letter in its base
MAX_SYMPY_SYMBOLS = 6
MAX_SYMPY_EXPANDED_TERMS = 400    # bound on the terms once multiplied out (see _expanded_terms_bound)

_SAFE_SYMPY_TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)
_SAFE_SYMPY_LOCALS = {
    'sqrt': sqrt,
    'pi': pi,
}
_SAFE_SYMPY_IDENTIFIERS = frozenset({'sqrt', 'pi'})
_UNSAFE_SYMPY_CHARS = frozenset('\'"[]{};@`$\\!?=%<>|&~#,')
# parse_expr's default namespace is `from sympy import *`, which binds the one-letter names E, I, N, O, Q
# and S; N(pi, 99999999) then runs while the text is being parsed. Without them a capital letter is a plain
# symbol like any other.
_SAFE_SYMPY_GLOBALS = {name: getattr(sympy, name) for name in sympy.__all__ if len(name) > 1}


def register_checker(name: str):
    def decorator(fn):
        CHECKERS[name] = fn
        return fn
    return decorator


def _is_safe_math_expr(expr: str) -> bool:
    """Allow only simple arithmetic / single-letter symbols / sqrt / pi."""
    s = str(expr or '').strip()
    if not s or len(s) > MAX_SYMPY_EXPR_LEN:
        return False
    if '__' in s or any(ch in s for ch in _UNSAFE_SYMPY_CHARS):
        return False
    if re.search(r'(?i)\b(import|exec|eval|open|system|getattr|setattr|delattr|globals|locals|vars|breakpoint)\b', s):
        return False
    for ident in re.findall(r'[A-Za-z_][A-Za-z0-9_]*', s):
        low = ident.lower()
        if low in _SAFE_SYMPY_IDENTIFIERS:
            continue
        if len(ident) == 1 and ident.isalpha():
            continue
        return False
    # Dots only as decimal points (e.g. 0.5), not attribute access.
    if re.search(r'(?<!\d)\.|\.(?!\d)', s):
        return False
    return True


def _literal_exponent(exp):
    """The numeric value of an exponent written as a plain number or a plain fraction, else None."""
    if exp.is_Number:
        return exp
    if isinstance(exp, Mul):
        value = Integer(1)
        for arg in exp.args:
            if arg.is_Number:
                value = value * arg
            elif isinstance(arg, Pow) and arg.args[0].is_Number and arg.args[1] == -1:
                value = value / arg.args[0]
            else:
                return None
        return value
    return None


def _within_sympy_caps(expr) -> bool:
    """Reject expressions big enough to hang SymPy: huge or symbolic powers, huge numbers, huge trees.

    Runs on the unevaluated tree, before anything is simplified or expanded, so a pupil typing
    9**9**9**9 or (x+1)**99999 is refused instead of being computed.
    """
    nodes = 0
    total_power = 0
    if len(expr.free_symbols) > MAX_SYMPY_SYMBOLS:
        return False
    stack = [(expr, 1)]
    while stack:
        node, nested = stack.pop()
        nodes += 1
        if nodes > MAX_SYMPY_NODES:
            return False
        if isinstance(node, Integer) and len(str(abs(node.p))) > MAX_SYMPY_INT_DIGITS:
            return False
        if isinstance(node, Pow):
            base, exponent = node.args
            value = _literal_exponent(exponent)
            if value is None or abs(value) > MAX_SYMPY_EXPONENT:
                return False
            nested *= max(1, abs(value))
            if nested > MAX_SYMPY_NESTED_EXPONENT:
                return False
            # Effective degree of this power once outer powers are applied. A power whose base is itself a power
            # ((x^2)^3) adds nothing here: its exponent is already in the inner power's ``nested`` (6), so counting
            # it again made (x^2)^3 total 9 and refused a right answer (review 2026-10-28).
            # The same holds for a power of a product ((2x^2)^3, (x^2y)^2): each letter or power inside the product
            # is counted once with the outer power applied (the Mul case below), not once more here. Review
            # 2026-10-28: (2x^2)^3 totalled 9 and the right answer 8x^6 was refused as "Not quite".
            if base.free_symbols and not isinstance(base, (Pow, Mul)):
                total_power += nested
                if total_power > MAX_SYMPY_TOTAL_POWER:
                    return False
            stack.append((base, nested))
            continue
        if isinstance(node, Mul) and nested > 1:
            # a product under an outer power: its plain letters and sums carry that power (powers count themselves)
            for arg in node.args:
                if not isinstance(arg, Pow) and arg.free_symbols:
                    total_power += nested
            if total_power > MAX_SYMPY_TOTAL_POWER:
                return False
        for arg in node.args:
            stack.append((arg, nested))
    return _expanded_terms_bound(expr) <= MAX_SYMPY_EXPANDED_TERMS


def _expanded_terms_bound(node) -> int:
    """Upper bound on the number of terms once ``node`` is multiplied out.

    The degree caps alone let a short product such as (a+b+c+d+e+f)(a-b+c+d+e+f)... (11 brackets,
    143 characters) through, and expanding it took about 12 s. Sums add, products multiply, and a
    whole-number power n of a t-term sum gives at most C(t+n-1, n) terms. Stops early once over the cap.
    """
    cap = MAX_SYMPY_EXPANDED_TERMS + 1
    if isinstance(node, Add):
        return min(cap, sum(_expanded_terms_bound(a) for a in node.args))
    if isinstance(node, Mul):
        total = 1
        for a in node.args:
            total = min(cap, total * _expanded_terms_bound(a))
        return total
    if isinstance(node, Pow):
        base_terms = _expanded_terms_bound(node.args[0])
        value = _literal_exponent(node.args[1])
        if value is not None and value.is_Integer and abs(value) > 1:
            n = int(abs(value))
            return min(cap, math.comb(base_terms + n - 1, n))
        return base_terms
    if node.args:
        return min(cap, sum(_expanded_terms_bound(a) for a in node.args))
    return 1


def _safe_sympify(expr):
    """Parse a math expression without evaluating arbitrary Python (no bare sympify)."""
    s = str(expr or '').strip()
    if not _is_safe_math_expr(s):
        return None
    try:
        parsed = parse_expr(
            s,
            local_dict=dict(_SAFE_SYMPY_LOCALS),
            global_dict=dict(_SAFE_SYMPY_GLOBALS),
            transformations=_SAFE_SYMPY_TRANSFORMATIONS,
            evaluate=False,
        )
    except (SympifyError, SyntaxError, TypeError, ValueError, AttributeError, NameError, Exception):
        return None
    if not isinstance(parsed, sympy.Expr) or not _within_sympy_caps(parsed):
        return None
    return parsed


# A comma is a thousands separator only in groups of exactly three digits (1,100 or -12,345.5). Review 2026-10-28:
# every comma used to be deleted, so a decimal comma such as 3,5 typed in a box of a pair, vector or ratio was read
# as 35. Any other comma now stays, the number does not parse and the pupil gets the type's "enter a number" line.
_THOUSANDS_ONLY_RE = re.compile(r'[+\-\u2212]?\s*\d{1,3}(?:,\d{3})+(?:\.\d+)?')


def _normalize_numeric_string(value) -> str:
    s = str(value or '').strip()
    if ',' in s and _THOUSANDS_ONLY_RE.fullmatch(s):
        s = s.replace(',', '')
    s = s.replace('°', '')
    s = s.replace('\u2212', '-').replace('−', '-')
    if s.startswith('+'):
        s = s[1:].strip()
    return s


_VULGAR_FRACTIONS = {
    '½': (1, 2), '⅓': (1, 3), '⅔': (2, 3), '¼': (1, 4), '¾': (3, 4), '⅕': (1, 5), '⅖': (2, 5), '⅗': (3, 5),
    '⅘': (4, 5), '⅙': (1, 6), '⅚': (5, 6), '⅐': (1, 7), '⅛': (1, 8), '⅜': (3, 8), '⅝': (5, 8), '⅞': (7, 8),
    '⅑': (1, 9), '⅒': (1, 10),
}
_VULGAR_CLASS = '[' + ''.join(_VULGAR_FRACTIONS) + ']'
_VULGAR_RE = re.compile(_VULGAR_CLASS)
_VULGAR_ALONE_RE = re.compile(rf'(\s*\(?\s*)([+\-\u2212]?)\s*(\d*)\s*({_VULGAR_CLASS})(\s*\)?\s*)')
_VULGAR_MIXED_RE = re.compile(rf'(\d+)\s*({_VULGAR_CLASS})')
MAX_VULGAR_INPUT_LEN = 400


def _expand_vulgar_fractions(value):
    """Pupil text typed with the single-character fractions (½, 2½, ½x, 1⁄2) as plain ASCII.

    A piece that is only a number (pieces are split at | , ; and the field separator) becomes 1/2 or the
    mixed number 2 1/2, which every numeric parser reads; inside an expression the characters become (1/2) and
    (2+1/2), so no digit can run into another (3½ is never read as 31/2). Long inputs are left alone, so the
    usual length caps still refuse them.
    """
    if not isinstance(value, str) or len(value) > MAX_VULGAR_INPUT_LEN:
        return value
    if not _VULGAR_RE.search(value) and '\u2044' not in value:
        return value
    value = value.replace('\u2044', '/')
    out = []
    for piece in re.split(r'([|,;\x1e])', value):
        m = _VULGAR_ALONE_RE.fullmatch(piece)
        if m:
            num, den = _VULGAR_FRACTIONS[m.group(4)]
            core = f'{m.group(3)} {num}/{den}' if m.group(3) else f'{num}/{den}'
            out.append(f'{m.group(1)}{m.group(2)}{core}{m.group(5)}')
            continue
        piece = _VULGAR_MIXED_RE.sub(
            lambda mm: '({}+{}/{})'.format(mm.group(1), *_VULGAR_FRACTIONS[mm.group(2)]), piece)
        piece = _VULGAR_RE.sub(lambda mm: '({}/{})'.format(*_VULGAR_FRACTIONS[mm.group(0)]), piece)
        out.append(piece)
    return ''.join(out)


def _parse_number(value) -> Decimal | None:
    s = _normalize_numeric_string(value)
    if not s:
        return None
    if not re.fullmatch(r'-?(?:\d+(?:\.\d+)?|\.\d+)', s):      # 0.375 and .375
        return None
    try:
        return Decimal(s)
    except InvalidOperation:
        return None


def _parse_mixed_number(s: str) -> Decimal | None:
    """Parse "13 3/4" (whole part, then a proper fraction) to an exact Decimal."""
    m = re.fullmatch(r'(-?)(\d+)\s+(\d+)\s*/\s*(\d+)', s.strip())
    if not m:
        return None
    sign, whole, num, den = m.group(1), Decimal(m.group(2)), Decimal(m.group(3)), Decimal(m.group(4))
    if den == 0 or num >= den:
        return None
    value = (whole * den + num) / den
    return -value if sign else value


def _parse_fraction_or_number(value) -> Decimal | None:
    """Parse a plain number or a fraction with exactly one slash."""
    s = _normalize_numeric_string(value)
    if not s:
        return None
    if '/' not in s:
        return _parse_number(s)
    if s.count('/') != 1:
        return None
    num_s, den_s = s.split('/', 1)
    num = _parse_number(num_s.strip())
    den = _parse_number(den_s.strip())
    if num is None or den is None or den == 0:
        return None
    return num / den


def _looks_like_fraction(value) -> bool:
    return '/' in str(value or '')


def _looks_like_mixed_fraction(value) -> bool:
    return bool(re.search(r'\d+\s+\d+/\d+', str(value or '')))


def _format_fraction(fr: Fraction) -> str:
    if fr.denominator == 1:
        return str(fr.numerator)
    return f'{fr.numerator}/{fr.denominator}'


def _parse_fraction_value(value) -> Fraction | None:
    """Parse a fraction, mixed number, decimal, or integer (e.g. 3/4, 1 1/2, 0.75)."""
    s = _normalize_numeric_string(value)
    if not s:
        return None

    mixed = re.fullmatch(r'(-?\d+)\s+(\d+)/(\d+)', s)
    if mixed:
        whole = int(mixed.group(1))
        num = int(mixed.group(2))
        den = int(mixed.group(3))
        if den == 0 or num < 0:
            return None
        sign = -1 if whole < 0 else 1
        abs_whole = abs(whole)
        return Fraction(sign * (abs_whole * den + num), den)

    if '/' in s:
        if s.count('/') != 1:
            return None
        num_s, den_s = s.split('/', 1)
        num = _parse_number(num_s.strip())
        den = _parse_number(den_s.strip())
        if num is None or den is None or den == 0:
            return None
        if num != num.to_integral_value() or den != den.to_integral_value():
            return None
        return Fraction(int(num), int(den))

    as_decimal = _parse_fraction_or_number(s)
    if as_decimal is None:
        return None
    try:
        return Fraction(as_decimal)
    except (ValueError, ZeroDivisionError):
        return None


def _parse_fraction_raw(raw) -> Fraction | None:
    """Parse canonical correct_answer_raw for answer_type fraction."""
    s = str(raw or '').strip()
    if not s:
        return None
    if '|' in s and '/' not in s:
        num_s, den_s = s.split('|', 1)
        num = _parse_number(num_s.strip())
        den = _parse_number(den_s.strip())
        if num is None or den is None or den == 0:
            return None
        if num != num.to_integral_value() or den != den.to_integral_value():
            return None
        return Fraction(int(num), int(den))
    return _parse_fraction_value(s)


def _format_fraction_user_display(user_answer, fr: Fraction) -> str:
    raw = str(user_answer or '').strip()
    if _looks_like_mixed_fraction(raw):
        return _normalize_numeric_string(raw)
    if _looks_like_fraction(raw):
        return _normalize_numeric_string(raw)
    as_decimal = _parse_fraction_or_number(raw)
    if as_decimal is not None:
        return _format_number(as_decimal)
    return _format_fraction(fr)


_PERCENT_RE = re.compile(r'(\d+(?:\.\d+)?|\.\d+)\s*%')


def _percentage_value(value) -> Decimal | None:
    """37.5% -> Decimal('0.375'). Only a whole answer that is a number and a percent sign counts."""
    s = _normalize_numeric_string(value)
    m = _PERCENT_RE.fullmatch(s)
    if not m or len(s) > 24:
        return None
    try:
        return Decimal(m.group(1)) / 100
    except InvalidOperation:
        return None


def _terminates(fr: Fraction) -> bool:
    d = fr.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1


_RECURRING_FEEDBACK = 'Close. A decimal cannot show this exactly, so give it as a fraction.'


def _is_key_as_decimal(user_text, actual, expected) -> bool:
    """The typed decimal is the key rounded or cut off at the places typed (0.33 or 0.333 for 1/3).

    Review 2026-10-26: "Close" used to be any decimal within 0.01 of the key, so for a small probability a wrong
    answer was called close (0.071429, which is 1/14, for a key of 1/15). Never looser than that old rule.
    """
    m = re.fullmatch(r'-?\d*\.(\d{1,12})', _normalize_numeric_string(user_text))
    if not m or abs(actual - expected) >= Fraction(1, 100):
        return False
    unit = Fraction(1, 10 ** len(m.group(1)))
    size = abs(expected)
    near = {math.floor(size / unit + Fraction(1, 2)) * unit, math.floor(size / unit) * unit}
    return abs(actual) in near and (actual >= 0) == (expected >= 0)


_TYPED_FRACTION_RE = re.compile(r'-?(?:(\d+)\s+)?(\d+)\s*/\s*(\d+)')


def _fraction_form_slip(user_text, expected: Fraction) -> str | None:
    """Why a value-equal typed fraction is not in its simplest form, or None when it is.

    "Give your answer as a fraction in its simplest form" (whole-change review C2, fix pass 1a 2026-11-03: 48/88 was
    right for 6/11, 0.8 for 4/5 and 6 26/60 for 6 13/30): a fraction or the fraction part of a mixed number whose top
    and bottom share a factor is 'common_factor'; a decimal for a key that is not a whole number is
    'decimal_not_fraction'. An improper fraction in lowest terms (193/30) is equal and simplest, so it passes."""
    s = _normalize_numeric_string(user_text)
    m = _TYPED_FRACTION_RE.fullmatch(s)
    if m:
        num, den = int(m.group(2)), int(m.group(3))
        return 'common_factor' if math.gcd(num, den) > 1 else None
    if expected.denominator != 1 and '/' not in s:
        return 'decimal_not_fraction'
    return None


@register_checker('fraction')
def check_fraction(correct_raw, user_answer, form=None):
    expected = _parse_fraction_raw(correct_raw)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    normalized_correct = _format_fraction(expected)

    user_s = str(user_answer or '').strip()
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter a fraction.',
        }

    actual = _parse_fraction_value(user_answer)
    as_percent = False
    if actual is None and form == FORM_PROBABILITY:
        pct = _percentage_value(user_answer)
        if pct is not None:
            actual, as_percent = Fraction(pct), True
    if actual is None:
        return {
            'correct': False,
            'normalized_user': _normalize_numeric_string(user_answer),
            'normalized_correct': normalized_correct,
            'feedback': (
                'Enter a valid fraction, mixed number, or decimal '
                '(e.g. 3/4, 1 1/2, or 0.75).'
            ),
        }

    correct = actual == expected
    if correct and form == FORM_SIMPLIFIED:
        kind = _fraction_form_slip(user_s, expected)
        if kind:
            return _wrong_form_result(_format_fraction_user_display(user_answer, actual), normalized_correct, kind)
    feedback = 'Correct!' if correct else 'Not quite. Check your fraction.'
    if (not correct and form == FORM_PROBABILITY and not as_percent and '/' not in str(user_answer)
            and not _terminates(expected) and _is_key_as_decimal(user_s, actual, expected)):
        feedback = _RECURRING_FEEDBACK
    return {
        'correct': correct,
        'normalized_user': (
            _normalize_numeric_string(user_answer) if as_percent
            else _format_fraction_user_display(user_answer, actual)
        ),
        'normalized_correct': normalized_correct,
        'feedback': feedback,
    }


def _format_number(value: Decimal) -> str:
    if value == value.to_integral_value():
        return str(int(value))
    normalized = format(value.normalize(), 'f')
    if '.' in normalized:
        normalized = normalized.rstrip('0').rstrip('.')
    return normalized


def _parse_standard_form_pair(raw) -> tuple[Decimal, int] | None:
    """Parse 'coefficient|exponent' into a canonical standard-form pair."""
    s = str(raw or '').strip()
    if '|' not in s:
        return None
    coeff_s, exp_s = s.split('|', 1)
    coeff = _parse_number(coeff_s)
    exp_val = _parse_number(exp_s)
    if coeff is None or exp_val is None:
        return None
    if exp_val != exp_val.to_integral_value():
        return None
    exp = int(exp_val)
    if coeff == 0:
        return Decimal('0'), 0
    c = coeff
    e = exp
    while abs(c) >= 10:
        c /= Decimal('10')
        e += 1
    while abs(c) < 1:
        c *= Decimal('10')
        e -= 1
    return c, e


def _format_standard_form(coeff: Decimal, exp: int) -> str:
    return f'{_format_number(coeff)}|{exp}'


@register_checker('standard_form')
def check_standard_form(correct_raw, user_answer):
    expected = _parse_standard_form_pair(correct_raw)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    exp_coeff, exp_power = expected
    normalized_correct = _format_standard_form(exp_coeff, exp_power)

    user_s = str(user_answer or '').strip()
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter the coefficient and power of 10.',
        }

    actual = _parse_standard_form_pair(user_s)
    if actual is None:
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': 'Enter a valid coefficient and a whole-number power (e.g. 3.2 and 5).',
        }

    act_coeff, act_power = actual
    correct = act_coeff == exp_coeff and act_power == exp_power
    normalized_user = _format_standard_form(act_coeff, act_power)
    return {
        'correct': correct,
        'normalized_user': normalized_user,
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check your coefficient and power.',
    }


BEARING_RANGE_FEEDBACK = 'Bearings are between 000\u00b0 and 360\u00b0. Check your angle.'


@register_checker('bearing')
def check_bearing(correct_raw, user_answer):
    expected_s = _normalize_numeric_string(correct_raw)
    expected = _parse_number(expected_s)
    if expected is None:
        raise ValueError('invalid_correct_answer')
    expected_deg = int(round(expected)) % 360
    normalized_correct = f'{expected_deg:03d}'

    user_s = _normalize_numeric_string(user_answer)
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter a 3-figure bearing.',
        }

    actual = _parse_number(user_s)
    if actual is None:
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': 'Enter a valid bearing (e.g. 045 or 045°).',
        }

    # Bearings are not accepted modulo 360 (decision 2026-10-26): only 000 to 360 are valid typed values.
    # 360 is accepted only for a key of 000, since examiners commonly take 360 for north.
    actual_deg = int(round(actual))
    if actual_deg < 0 or actual_deg > 360:
        return {
            'correct': False,
            'normalized_user': str(actual_deg),
            'normalized_correct': normalized_correct,
            'feedback': BEARING_RANGE_FEEDBACK,
            'out_of_range': True,
        }
    if actual_deg == 360 and expected_deg == 0:
        actual_deg = 0
    correct = actual_deg == expected_deg
    return {
        'correct': correct,
        'normalized_user': f'{actual_deg:03d}',
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check your bearing.',
    }


@register_checker('number')
def check_number(correct_raw, user_answer, form=None):
    expected = _parse_fraction_or_number(correct_raw)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    normalized_correct = (
        str(correct_raw).strip()
        if _looks_like_fraction(correct_raw)
        else _format_number(expected)
    )

    normalized_user = _normalize_numeric_string(user_answer)
    if not normalized_user:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter a number.',
        }

    actual = _parse_fraction_or_number(user_answer)
    mixed = False
    if actual is None:
        actual = _parse_mixed_number(normalized_user)
        mixed = actual is not None
    if actual is None and form == FORM_PROBABILITY:
        actual = _percentage_value(user_answer)
        if actual is not None:
            return {
                'correct': actual == expected,
                'normalized_user': normalized_user,
                'normalized_correct': normalized_correct,
                'feedback': 'Correct!' if actual == expected else 'Not quite. Check your working.',
            }
    if actual is None:
        return {
            'correct': False,
            'normalized_user': normalized_user,
            'normalized_correct': normalized_correct,
            'feedback': 'Enter a valid number or fraction with one slash (e.g. 1/16).',
        }

    correct = actual == expected
    normalized_user_out = (
        normalized_user
        if _looks_like_fraction(user_answer) or mixed
        else _format_number(actual)
    )
    return {
        'correct': correct,
        'normalized_user': normalized_user_out,
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check your working.',
    }


def _strip_pi_suffix(value) -> str:
    """Remove a trailing π/pi so users can type 4 or 4π."""
    s = str(value or '').strip()
    s = s.replace(',', '').replace('\u2212', '-').replace('−', '-')
    if s.startswith('+'):
        s = s[1:].strip()
    s = re.sub(r'(?i)\s*[*×x]?\s*(π|pi)\s*$', '', s).strip()
    return s


def _pi_multiple_value(raw: str) -> Decimal | None:
    """Coefficient k when the student typed a whole expression such as 10π/3 or 10pi/3.

    Uses the allowlisted SymPy parser only (no eval). Returns None when the text
    does not contain π, is not a rational multiple of π, or cannot be parsed, so
    the plain "type the coefficient" path still handles everything else.
    """
    text = str(raw or '').strip().lower().replace('π', 'pi').replace('\u2212', '-').replace('−', '-')
    if 'pi' not in text or len(text) > MAX_SYMPY_EXPR_LEN or '^' in text or '**' in text:
        return None
    text = re.sub(r'\s+', '', text).replace(',', '').replace('×', '*').replace('÷', '/')
    # Numbers, π and + - * / ( ) only: other symbols let a short input such as
    # pi*(a+b+...+h)(a+b+...+h)... make simplify() run for close to a minute.
    if not re.fullmatch(r'(?:pi|[0-9.+\-*/()])+', text):
        return None
    text = re.sub(r'(\d)(pi)', r'\1*\2', text)
    text = re.sub(r'(pi)(\d)', r'\1*\2', text)
    text = re.sub(r'(\))(pi|\()', r'\1*\2', text)
    text = re.sub(r'(pi)(\()', r'\1*\2', text)
    expr = _safe_sympify(text)
    if expr is None:
        return None
    try:
        ratio = simplify(expr / pi)
        if ratio.free_symbols or not ratio.is_Rational:
            return None
        return Decimal(int(ratio.p)) / Decimal(int(ratio.q))
    except (TypeError, ValueError, ZeroDivisionError, AttributeError):
        return None


@register_checker('pi_multiple')
def check_pi_multiple(correct_raw, user_answer):
    """Grade the coefficient of a multiple of π (UI shows π beside the input)."""
    expected = _parse_fraction_or_number(correct_raw)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    normalized_correct = (
        str(correct_raw).strip()
        if _looks_like_fraction(correct_raw)
        else _format_number(expected)
    ) + 'π'

    raw_user = str(user_answer or '').strip()
    if not raw_user:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter the coefficient of π.',
        }

    spelled = _pi_multiple_value(raw_user)
    if spelled is not None:
        correct = spelled == expected
        return {
            'correct': correct,
            'normalized_user': raw_user,
            'normalized_correct': normalized_correct,
            'feedback': 'Correct!' if correct else 'Not quite. Check your working.',
        }

    # A coefficient is short; the π-suffix pattern backtracks badly on long runs of spaces (2,000 characters
    # took 46 s), so longer text is refused before it runs.
    stripped = _strip_pi_suffix(raw_user) if len(raw_user) <= MAX_SYMPY_EXPR_LEN else ''
    if not stripped:
        return {
            'correct': False,
            'normalized_user': raw_user,
            'normalized_correct': normalized_correct,
            'feedback': 'Enter the number that multiplies π.',
        }

    actual = _parse_fraction_or_number(stripped)
    if actual is None:
        return {
            'correct': False,
            'normalized_user': stripped,
            'normalized_correct': normalized_correct,
            'feedback': 'Enter a number or fraction (π is already shown).',
        }

    correct = actual == expected
    normalized_user_out = (
        stripped if _looks_like_fraction(stripped) else _format_number(actual)
    ) + 'π'
    return {
        'correct': correct,
        'normalized_user': normalized_user_out,
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check your working.',
    }


def _normalize_surd_string(value) -> str:
    s = str(value or '').strip()
    s = s.replace('\u221a', '√').replace('−', '-').replace('\u2212', '-')
    s = re.sub(r'\s+', '', s)
    if s.startswith('+'):
        s = s[1:]
    return s


def _simplify_surd_pair(coeff: Decimal, radicand: Decimal) -> tuple[Decimal, Decimal] | None:
    if radicand <= 0:
        return None
    if radicand == 1:
        return coeff, Decimal('1')
    if radicand != radicand.to_integral_value():
        return coeff, radicand
    r = int(radicand)
    c = coeff
    i = 2
    while i * i <= r:
        sq = i * i
        if r % sq == 0:
            c *= Decimal(i)
            r //= sq
        else:
            i += 1
    return c, Decimal(r)


def _parse_surd_pair(raw) -> tuple[Decimal, Decimal] | None:
    """Parse expected surd stored as radicand or coeff|radicand."""
    s = str(raw or '').strip()
    if '|' in s:
        coeff_s, rad_s = s.split('|', 1)
        coeff = _parse_fraction_or_number(coeff_s)
        rad = _parse_number(rad_s)
        if coeff is None or rad is None:
            return None
        return _simplify_surd_pair(coeff, rad)
    rad = _parse_number(s)
    if rad is None:
        return None
    return _simplify_surd_pair(Decimal('1'), rad)


def _parse_surd_expression(value, simplify=True) -> tuple[Decimal, Decimal] | None:
    """Read k√r; ``simplify=False`` keeps the radicand exactly as the pupil wrote it."""
    simplify_pair = _simplify_surd_pair if simplify else (lambda c, r: (c, r) if r > 0 else None)
    s = _normalize_surd_string(value)
    if not s:
        return None
    # √(3) is √3; a middle dot is a times sign; the coefficient may come after the root (√3×2, sqrt(3)*2).
    s = re.sub(r'√\((\d+(?:\.\d+)?)\)', r'√\1', s).replace('·', '*').replace('⋅', '*')
    m = (re.fullmatch(r'√(\d+(?:\.\d+)?)[*×](\d+(?:\.\d+)?)', s)
         or re.fullmatch(r'(?i)sqrt\((\d+(?:\.\d+)?)\)[*×](\d+(?:\.\d+)?)', s))
    if m:
        s = f'{m.group(2)}√{m.group(1)}'

    m = re.fullmatch(r'(-?\d+(?:\.\d+)?)[*×x]?√(\d+(?:\.\d+)?)', s)
    if m:
        coeff = _parse_fraction_or_number(m.group(1))
        rad = _parse_number(m.group(2))
        if coeff is None or rad is None:
            return None
        return simplify_pair(coeff, rad)

    m = re.fullmatch(r'√(\d+(?:\.\d+)?)', s)
    if m:
        rad = _parse_number(m.group(1))
        if rad is None:
            return None
        return simplify_pair(Decimal('1'), rad)

    m = re.fullmatch(r'(?i)(-?\d+(?:\.\d+)?)\*?sqrt\((\d+(?:\.\d+)?)\)', s)
    if m:
        coeff = _parse_fraction_or_number(m.group(1))
        rad = _parse_number(m.group(2))
        if coeff is None or rad is None:
            return None
        return simplify_pair(coeff, rad)

    m = re.fullmatch(r'(?i)sqrt\((\d+(?:\.\d+)?)\)', s)
    if m:
        rad = _parse_number(m.group(1))
        if rad is None:
            return None
        return simplify_pair(Decimal('1'), rad)

    if '√' not in s and 'sqrt' not in s.lower():
        val = _parse_fraction_or_number(s)
        if val is not None:
            return simplify_pair(val, Decimal('1'))

    return None


def _format_surd(coeff: Decimal, radicand: Decimal) -> str:
    if radicand == 1:
        return _format_number(coeff)
    if coeff == 1 or coeff == Decimal('1'):
        return f'√{_format_number(radicand)}'
    if coeff == -1 or coeff == Decimal('-1'):
        return f'-√{_format_number(radicand)}'
    return f'{_format_number(coeff)}√{_format_number(radicand)}'


def _split_top_level_division(s: str) -> tuple[str, str] | None:
    """Return (numerator, denominator) when s is *only* one top-level division.

    A top-level + or - (other than a leading sign) or a second top-level / means
    the string is a sum or a chain, not "numerator over denominator", so it is
    left alone (C-7/7 is C - 1, not (C-7)/7).
    """
    depth = 0
    split_at = None
    for i, ch in enumerate(s):
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth = max(0, depth - 1)
        elif depth == 0 and ch in '+-' and i > 0 and s[i - 1] not in '^*/(=':
            return None
        elif depth == 0 and ch in '*×' and split_at is not None:
            # C/2*π is (C/2)×π, not C/(2π).
            return None
        elif ch == '/' and depth == 0:
            if split_at is not None:
                return None
            split_at = i
    if split_at is None:
        return None
    num, den = s[:split_at], s[split_at + 1:]
    if num and den:
        return num, den
    return None


def _wrap_top_level_fraction(s: str) -> str:
    """Canonicalise a/b as (a)/(b) without double-wrapping."""
    split = _split_top_level_division(s)
    if split is None:
        return s
    num, den = split
    if not (num.startswith('(') and num.endswith(')')):
        num = f'({num})'
    if not (den.startswith('(') and den.endswith(')')):
        den = f'({den})'
    return f'{num}/{den}'


def _normalize_algebraic_division(s: str) -> str:
    """Normalise top-level divisions and subject=rhs formulae."""
    if '=' in s:
        subject, rhs = s.split('=', 1)
        return subject + '=' + _wrap_top_level_fraction(rhs)
    return _wrap_top_level_fraction(s)


_SUPERSCRIPT_DIGITS = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789')
_SUPERSCRIPT_RUN = re.compile('[⁰¹²³⁴⁵⁶⁷⁸⁹]+')


def _superscripts_to_caret(s: str, caret: str = '^') -> str:
    """x³ and x¹⁰ typed with superscript digits are x^3 and x^10 (Phase 3 batch A: only ² was read, so a pupil who
    typed or pasted x³ for an answer of x^3 was marked wrong)."""
    return _SUPERSCRIPT_RUN.sub(lambda m: caret + m.group(0).translate(_SUPERSCRIPT_DIGITS), s)


# x*x is x squared, but only where nothing around it changes what the two letters multiply. Review 2026-10-28: the
# rewrite ran on x*x^6 and gave x^2^6, which is x^(2^6) and not x^7 (and 2^x*x became 2^x^2, 1/x*x became 1/x^2). So
# the first letter must not be an exponent (2^x*x) or sit under a division (1/x*x), and the second must not carry a
# power of its own (x*x^6); both are left as written, and SymPy reads them with the usual precedence.
_SAME_LETTER_PRODUCT_CARET_RE = re.compile(r'(?<![\^/])([a-z])\*\1(?![\^\d.])')
_SAME_LETTER_PRODUCT_STAR_RE = re.compile(r'(?<![/^])(?<!\*\*)([a-z])\*\1(?![\^\d.]|\*\*)')

# A power written straight on a power (x^2^3, 2^x^2) is not a GCSE expression and is read in opposite ways by
# calculators and by hand (x^8 or x^6), so it is refused with a message that asks for brackets.
_POWER_TOWER_RE = re.compile(
    r'(?:\^|\*\*)\s*[+\-\u2212]?\s*(?:\d+(?:\.\d+)?|[a-z]|\([^()]{1,20}\))\s*(?:\^|\*\*)')
_SUPERSCRIPT_TOWER_RE = re.compile('[\u2070\u00b9\u00b2\u00b3\u2074-\u2079]+\\s*(?:\\^|\\*\\*)'
                                   '|(?:\\^|\\*\\*)\\s*\\d+\\s*[\u2070\u00b9\u00b2\u00b3\u2074-\u2079]')
POWER_TOWER_FEEDBACK = 'Use brackets for a power of a power, such as (x^2)^3.'
_POWER_TOWER_TYPES = frozenset({'algebraic', 'algebraic_fraction', 'formula_fraction', 'quadratic_roots'})


def has_power_tower(text) -> bool:
    """True when the typed text has a power straight on a power (x^2^3). Bounded: only short text is scanned."""
    s = str(text or '')
    if len(s) > MAX_SYMPY_EXPR_LEN * 2:
        return False
    return bool(_POWER_TOWER_RE.search(s) or _SUPERSCRIPT_TOWER_RE.search(s))


def _normalize_algebraic_powers(s: str) -> str:
    """Unify t^2, t**2, t*t, and t²."""
    s = re.sub(r'\*\*', '^', s)
    s = _superscripts_to_caret(s)
    changed = True
    while changed:
        changed = False
        updated = _SAME_LETTER_PRODUCT_CARET_RE.sub(r'\1^2', s)
        if updated != s:
            s = updated
            changed = True
    return s


def _normalize_algebraic_implicit_mult(s: str) -> str:
    """Remove * only for implicit multiplication (keep numeric products like 0.5*3)."""
    s = re.sub(r'(\d)\*([a-z(])', r'\1\2', s)
    s = re.sub(r'(\))([a-z(])', r'\1\2', s)
    return s


def _algebraic_uses_bc_vector_difference(correct_raw) -> bool:
    """True when the mark scheme uses a b/c component difference (vector BC style)."""
    s = _algebraic_prepare_for_sympy(correct_raw)
    if not re.search(r'(?<![a-z])b(?![a-z])', s) or not re.search(r'(?<![a-z])c(?![a-z])', s):
        return False
    return bool(re.search(r'\([bc]-[bc]\)|(?<![a-z])[bc]-[bc](?![a-z])', s))


def _algebraic_expand_vector_labels(s: str, correct_raw) -> str:
    """Expand GCSE vector names like BC when the answer uses b and c components."""
    if not _algebraic_uses_bc_vector_difference(correct_raw):
        return s
    s = re.sub(r'(?<![a-z])bc(?![a-z])', '(c-b)', s, flags=re.IGNORECASE)
    s = re.sub(r'(?<![a-z])cb(?![a-z])', '(b-c)', s, flags=re.IGNORECASE)
    return s


def _split_letter_runs(s: str) -> str:
    """Read runs of letters as products of single letters (2ba is 2*b*a), leaving sqrt and pi whole.

    Only the single-letter names SymPy is allowed to see remain, so the symbol-count and length caps still apply.
    """
    if len(s) > MAX_SYMPY_EXPR_LEN:
        return s
    pieces = re.split(r'(sqrt|pi)', s)
    for i, piece in enumerate(pieces):
        if i % 2 == 0:
            pieces[i] = re.sub(r'[a-z]{2,}', lambda m: '*'.join(m.group()), piece)
    s = ''.join(pieces)
    s = re.sub(r'([a-z])(?=sqrt|pi)', r'\1*', s)
    s = re.sub(r'(?<=pi)(?=[a-z])', '*', s)
    return re.sub(r'(?<![a-z])([a-z])\(', r'\1*(', s)


def _algebraic_prepare_for_sympy(value, *, context_raw=None, split_letters=False) -> str:
    """Convert a student/correct algebraic string into something SymPy can parse."""
    s = str(value or '').strip().lower()
    s = s.replace('\u221a', '√').replace('−', '-').replace('\u2212', '-')
    s = s.replace('÷', '/').replace('×', '*')          # a ÷ b is a/b and a × b is a*b
    if '=' in s:
        s = s.split('=', 1)[1]
    s = re.sub(r'\s+', '', s)
    s = s.replace('π', 'pi')
    # A half power typed as a decimal is the square root: x^0.5 is x^(1/2) (SymPy would keep the float 0.5 apart
    # from sqrt). Only exactly 0.5 / .5, bare or in its own bracket; ^0.55 and ^0.5x are left alone. The exponent
    # still goes through the caps. (Review 2026-10-27: an optional bracket on each side let "(x^(0.5+1)", which does
    # not parse, become the valid "(x^(1/2)+1)" and be marked right for the key sqrt(x) + 1.)
    s = re.sub(r'(?:\^|\*\*)(?:\(0?\.5\)|0?\.5)(?![\d.])', '^(1/2)', s)
    s = re.sub(r'(?<![a-z])pi(?![a-z])', 'pi', s)
    s = _superscripts_to_caret(s, '**')
    s = re.sub(
        r'(?i)sqrt\(([^()]*(?:\([^()]*\)[^()]*)*)\)',
        r'sqrt(\1)',
        s,
    )
    # √( opens the same bracket as sqrt(, whatever is nested inside it: √((y-3)/5) is sqrt((y-3)/5). (Review
    # 2026-10-26: only a bracket with nothing nested was converted, so √((y-3)/5) never reached SymPy and a right
    # answer was refused unless its text happened to match the key's.)
    s = s.replace('√(', 'sqrt(')
    s = re.sub(r'√([a-z0-9π]+)', r'sqrt(\1)', s)
    s = re.sub(r'\*\*', '**', s)
    s = re.sub(r'\^', '**', s)
    changed = True
    while changed:
        changed = False
        updated = _SAME_LETTER_PRODUCT_STAR_RE.sub(r'\1**2', s)
        if updated != s:
            s = updated
            changed = True
    # Implicit multiplication for SymPy (5t, 3t**2, (s-1)t).
    s = re.sub(r'(\d)([a-z(])', r'\1*\2', s)
    s = re.sub(r'(\))([a-z(])', r'\1*\2', s)
    s = re.sub(r'(?<![a-z])([a-z])\(', r'\1*(', s)     # x(x+1) is x*(x+1); sqrt( and pi are untouched
    if context_raw is not None:
        s = _algebraic_expand_vector_labels(s, context_raw)
    if split_letters:
        s = _split_letter_runs(s)
    return s


_FUNCTION_NAMES_RE = re.compile(r'sin|cos|tan|log|ln|exp|abs', re.IGNORECASE)


def _algebraic_split_letters_ok(correct_raw, user_raw) -> bool:
    """Whether letters written side by side may be read as a product in any order (2ba is 2ab).

    Not when the key names a segment or vector in capitals (AB, 2AB, AB + BC: AB and BA are different vectors),
    not when either whole answer is a bare name such as AB or BC, and not when either side names a function
    (sin(2x) must not become s*i*n*2*x, which would equal 2sin(x)).
    """
    if re.search(r'[A-Z]{2,}', str(correct_raw or '')):
        return False
    for x in (correct_raw, user_raw):
        if _FUNCTION_NAMES_RE.search(str(x or '')):
            return False
        if re.fullmatch(r'[a-z]{2,}', _normalize_algebraic_string(x)) is not None:
            return False
    return True


def _algebraic_sympy_equivalent(correct_raw, user_raw) -> bool:
    """Fallback: accept equivalent forms such as 0.5*3*t**2 and 3*t**2/2."""
    try:
        split = _algebraic_split_letters_ok(correct_raw, user_raw)
        correct_expr = _safe_sympify(_algebraic_prepare_for_sympy(correct_raw, split_letters=split))
        user_expr = _safe_sympify(
            _algebraic_prepare_for_sympy(user_raw, context_raw=correct_raw, split_letters=split)
        )
        if correct_expr is None or user_expr is None:
            return False
        diff = correct_expr - user_expr
        # Cheap exact tests first (expand for polynomials, cancel for rational functions); the open-ended
        # simplify() search is kept only for roots and pi, where those tests cannot see equality.
        if expand(diff) == 0 or sympy.cancel(sympy.together(diff)) == 0:
            return True
        if diff.has(sympy.pi) or any(
            isinstance(n, Pow) and not n.args[1].is_Integer for n in sympy.preorder_traversal(diff)
        ):
            return bool(simplify(diff) == 0)
        return False
    except (TypeError, ValueError, SyntaxError, AttributeError, ZeroDivisionError, PolynomialError, RecursionError):
        return False


def _keep_sum_bracket(part: str) -> str:
    """A numerator or denominator written inside a root: bracketed again when it is a sum or difference.

    Review 2026-10-26: √((y-3)/(5)) was written as √(y-3/5), which is a different expression, so the key was shown
    wrongly and the wrong answer √(y-3/5) was marked right. A single term (2s, 5, π) needs no bracket.
    """
    return f'({part})' if re.search(r'[+\-]', part) else part


def _normalize_algebraic_sqrt_quotient(s: str) -> str:
    """Collapse √a/√b (and parenthesised variants) to √(a/b)."""
    # Allow π in unparenthesised radicals (after pi → π normalisation).
    atom = r'[a-z0-9π]+'
    # Drop trivial parentheses around a single radical, e.g. (√a)/(√π).
    s = re.sub(rf'\((√\({atom}\)|√{atom}|√\([^()]+\))\)', r'\1', s)
    patterns = (
        r'√\(([^()]+)\)/√\(([^()]+)\)',
        rf'√\(([^()]+)\)/√({atom})',
        rf'√({atom})/√\(([^()]+)\)',
        rf'√({atom})/√({atom})',
    )
    changed = True
    while changed:
        changed = False
        for pattern in patterns:
            updated = re.sub(pattern, lambda m: f'√({_keep_sum_bracket(m.group(1))}/{_keep_sum_bracket(m.group(2))})', s)
            if updated != s:
                s = updated
                changed = True
    return s


def _normalize_algebraic_string(value) -> str:
    s = str(value or '').strip().lower()
    s = s.replace('\u221a', '√').replace('−', '-').replace('\u2212', '-')
    s = s.replace('÷', '/').replace('×', '*')
    s = _canonical_plus_minus(s)
    s = re.sub(r'(?<![a-z])pi(?![a-z])', 'π', s)
    s = re.sub(
        r'(?i)sqrt\(([^()]*(?:\([^()]*\)[^()]*)*)\)',
        r'√(\1)',
        s,
    )
    s = re.sub(r'\s+', '', s)
    s = _normalize_algebraic_powers(s)
    s = _normalize_algebraic_implicit_mult(s)
    if s.startswith('+'):
        s = s[1:]
    s = _normalize_algebraic_sqrt_quotient(s)
    s = _normalize_algebraic_division(s)
    s = re.sub(r'√\(\(([^()]+)\)/\(([^()]+)\)\)',
               lambda m: f'√({_keep_sum_bracket(m.group(1))}/{_keep_sum_bracket(m.group(2))})', s)
    return s


def _format_algebraic_text(value) -> str:
    return _normalize_algebraic_string(value)


# A plus-or-minus sign, in the ways it gets typed. Only at the start of the right-hand side is it ever read as
# one (x=±√(y/5)); anywhere else (±x=..., x=√(y/5)±, ∓) the answer is not accepted.
_PLUS_MINUS_CHARS = '±∓'
_PLUS_MINUS_TOKENS = ('±', '+/-', '+-')


def _canonical_plus_minus(s: str) -> str:
    """Write a leading +-, +/- or ± of the right-hand side as ± (display only; the value check is separate)."""
    head, eq, rhs = s.partition('=')
    if not eq:
        head, rhs = '', s
    rhs = re.sub(r'\s+', '', rhs)
    for token in _PLUS_MINUS_TOKENS[1:]:
        if rhs.startswith(token):
            rhs = '±' + rhs[len(token):]
            break
    return (head + eq + rhs) if eq else rhs if rhs.startswith('±') else s


def _plus_minus_split(value):
    """(subject, rest) for a typed answer of the form ``x=±rest`` (or ``±rest``), else None.

    The sign must open the right-hand side and occur once; the rest may not start with another sign or
    operator, may not hold a second equals sign, and the whole text keeps the length cap.
    """
    s = str(value or '').strip().lower().replace('\u2212', '-').replace('−', '-')
    if not s or len(s) > 4 * MAX_SYMPY_EXPR_LEN:
        return None
    s = re.sub(r'\s+', '', s)
    subject, eq, rhs = s.partition('=')
    if not eq:
        subject, rhs = '', s
    for token in _PLUS_MINUS_TOKENS:
        if rhs.startswith(token):
            rest = rhs[len(token):]
            break
    else:
        return None
    if not rest or rest[0] in '+-*/^' or '=' in rest or '+/-' in rest or any(c in rest for c in _PLUS_MINUS_CHARS):
        return None
    if any(c in subject for c in _PLUS_MINUS_CHARS) or '+-' in subject:
        return None
    return subject, rest


def _key_is_square_root(correct_raw) -> bool:
    """True when the mark scheme's right-hand side is a single square root (x = √(...)): the case where the
    full answer is plus or minus that root."""
    tree = _safe_sympify(_algebraic_prepare_for_sympy(correct_raw))
    return tree is not None and isinstance(tree, Pow) and tree.args[1] == sympy.S.Half


def _strip_plus_minus(value) -> str:
    """The typed answer without its leading ± (for the written-form checks), or unchanged."""
    parts = _plus_minus_split(value)
    if parts is None:
        return str(value or '')
    subject, rest = parts
    return f'{subject}={rest}' if subject else rest


def _algebraic_plus_minus_equivalent(correct_raw, user_raw) -> bool:
    """x=±√(...) for a key x=√(...): both roots of a square-root rearrangement, which is the full answer.

    Accepted only when the key's right-hand side is one square root, the sign opens the right-hand side, the
    typed subject (if any) is the key's, and the rest is the key's root. A pupil is not required to write ±
    (the positive root alone is still the key); a context that makes the quantity positive still accepts it.
    """
    parts = _plus_minus_split(user_raw)
    # Review 2026-10-27: only a rearrangement (a key with a subject, x = ...) has two roots to give; an expression key
    # such as the index form of a root (x^(1/2) for the square root of x) does not take a plus-or-minus.
    if parts is None or '=' not in str(correct_raw or '') or not _key_is_square_root(correct_raw):
        return False
    subject, rest = parts
    key_subject = str(correct_raw or '').strip().lower().partition('=')[0].strip() if '=' in str(correct_raw) else ''
    if subject and subject != re.sub(r'\s+', '', key_subject):
        return False
    return _algebraic_answers_equivalent(correct_raw, rest)


def _algebraic_subject_matches(correct_raw, user_raw) -> bool:
    """A typed left-hand side must be the key's (x=... for the key x=...); the value check ignores it."""
    c, u = str(correct_raw or ''), str(user_raw or '')
    if '=' not in c or '=' not in u:
        return True
    norm = lambda t: re.sub(r'\s+', '', t.partition('=')[0].lower().replace('\u2212', '-').replace('−', '-'))
    return norm(c) == norm(u)


def _algebraic_answers_equivalent(correct_raw, user_raw) -> bool:
    normalized_correct = _format_algebraic_text(correct_raw)
    normalized_user = _format_algebraic_text(user_raw)
    if not normalized_correct or not normalized_user:
        return False
    if normalized_user == normalized_correct:
        return True
    if any(c in str(user_raw) for c in _PLUS_MINUS_CHARS) or _plus_minus_split(user_raw) is not None:
        return _algebraic_plus_minus_equivalent(correct_raw, user_raw)
    if not _algebraic_subject_matches(correct_raw, user_raw):
        return False
    if '=' in normalized_correct:
        subject, rhs = normalized_correct.split('=', 1)
        if normalized_user == rhs:
            return True
        if normalized_user.startswith(subject + '='):
            if normalized_user == normalized_correct:
                return True
    if _algebraic_sympy_equivalent(correct_raw, user_raw):
        return True
    return False


def _parse_algebraic_surd_binomial_raw(raw) -> tuple[int, int, int, str] | None:
    s = str(raw or '').strip()
    parts = s.split('|')
    if len(parts) != 4:
        return None
    const = _parse_number(parts[0])
    coef = _parse_number(parts[1])
    rad = _parse_number(parts[2])
    sign = parts[3].strip()
    if const is None or coef is None or rad is None:
        return None
    if const != const.to_integral_value() or coef != coef.to_integral_value():
        return None
    if rad != rad.to_integral_value() or int(rad) <= 0:
        return None
    if sign not in ('+', '-'):
        return None
    return int(const), int(coef), int(rad), sign


def _format_algebraic_surd_binomial(const: int, coef: int, radicand: int, sign: str) -> str:
    surd = f'√{radicand}' if coef == 1 else f'{coef}√{radicand}'
    op = '+' if sign == '+' else '-'
    return f'{const}{op}{surd}'


def _parse_algebraic_surd_binomial(value) -> tuple[int, int, int, str] | None:
    s = _normalize_algebraic_string(value)
    if not s:
        return None

    # Returns (const, coef, rad, sign) meaning const + coef√rad when sign is '+' and const - coef√rad when '-'.
    s = re.sub(r'√\((\d+)\)', r'√\1', s)
    patterns = (
        r'^([+-]?\d+)([+-])(?:(\d+)[×x*]?)?√(\d+)$',          # 9 - 4√5
        r'^([+-]?)(?:(\d+)[×x*]?)?√(\d+)([+-]\d+)$',          # -4√5 + 9 (surd term first)
    )
    m = re.fullmatch(patterns[0], s)
    if m:
        const = int(m.group(1))
        sign = m.group(2)
        coef = int(m.group(3) or '1')
        rad = int(m.group(4))
        return const, coef, rad, sign

    m = re.fullmatch(patterns[1], s)
    if m:
        sign = '-' if m.group(1) == '-' else '+'
        coef = int(m.group(2) or '1')
        rad = int(m.group(3))
        const = int(m.group(4))
        return const, coef, rad, sign

    return None


def _parse_algebraic_fraction_surd_raw(raw) -> tuple[int, int, int] | None:
    """Parse coef|radicand|denom for k√r / n answers."""
    s = str(raw or '').strip()
    parts = s.split('|')
    if len(parts) != 3 or parts[0] in ('b', 'd'):
        return None
    coef = _parse_number(parts[0])
    rad = _parse_number(parts[1])
    denom = _parse_number(parts[2])
    if coef is None or rad is None or denom is None:
        return None
    if coef != coef.to_integral_value() or rad != rad.to_integral_value():
        return None
    if denom != denom.to_integral_value() or int(denom) <= 0:
        return None
    if int(rad) <= 0:
        return None
    return int(coef), int(rad), int(denom)


def _parse_algebraic_fraction_binomial_raw(
    raw,
) -> tuple[int, int, int, int, int, str] | None:
    s = str(raw or '').strip()
    parts = s.split('|')
    if len(parts) != 7 or parts[0] != 'b':
        return None
    scale = _parse_number(parts[1])
    const = _parse_number(parts[2])
    surd_coef = _parse_number(parts[3])
    rad = _parse_number(parts[4])
    denom = _parse_number(parts[5])
    bracket_sign = parts[6].strip()
    if None in (scale, const, surd_coef, rad, denom):
        return None
    for val in (scale, const, surd_coef, rad, denom):
        if val != val.to_integral_value():
            return None
    if int(rad) <= 0 or int(denom) <= 0 or int(surd_coef) <= 0:
        return None
    if bracket_sign not in ('+', '-'):
        return None
    return (
        int(scale), int(const), int(surd_coef), int(rad), int(denom), bracket_sign
    )


def _parse_algebraic_fraction_two_surds_raw(
    raw,
) -> tuple[tuple[tuple[int, int], tuple[int, int]], int] | None:
    s = str(raw or '').strip()
    parts = s.split('|')
    if len(parts) != 4 or parts[0] != 'd':
        return None
    rad1 = _parse_number(parts[1])
    rad2 = _parse_number(parts[2])
    denom = _parse_number(parts[3])
    if rad1 is None or rad2 is None or denom is None:
        return None
    if rad1 != rad1.to_integral_value() or rad2 != rad2.to_integral_value():
        return None
    if denom != denom.to_integral_value() or int(denom) <= 0:
        return None
    if int(rad1) <= 0 or int(rad2) <= 0:
        return None
    terms = _normalize_two_surd_sum_terms(int(rad1), int(rad2))
    return terms, int(denom)


def _simplify_algebraic_fraction_surd(
    coef: int, radicand: int, denom: int
) -> tuple[int, int, int]:
    if coef == 0:
        return 0, radicand, denom
    g = math.gcd(abs(coef), denom)
    return coef // g, radicand, denom // g


def _binomial_to_expanded(
    scale: int, const: int, surd_coef: int, rad: int, bracket_sign: str
) -> tuple[int, int, int]:
    abs_scale = abs(scale)
    sign = 1 if scale >= 0 else -1
    int_part = sign * abs_scale * const
    if bracket_sign == '-':
        surd_part = -sign * abs_scale * surd_coef
    else:
        surd_part = sign * abs_scale * surd_coef
    return int_part, surd_part, rad


def _simplify_binomial_expanded(
    int_part: int, surd_coef: int, rad: int, denom: int
) -> tuple[int, int, int, int]:
    g = math.gcd(math.gcd(abs(int_part), abs(surd_coef)), denom)
    return int_part // g, surd_coef // g, rad, denom // g


def _format_algebraic_fraction_surd(coef: int, radicand: int, denom: int) -> str:
    num = _format_surd(Decimal(coef), Decimal(radicand))
    if denom == 1:
        return num
    return f'{num}/{denom}'


def _format_binomial_expanded(int_part: int, surd_coef: int, rad: int, denom: int) -> str:
    op = '+' if surd_coef >= 0 else '-'
    abs_sc = abs(surd_coef)
    surd = f'√{rad}' if abs_sc == 1 else f'{abs_sc}√{rad}'
    num = f'{int_part}{op}{surd}'
    if denom == 1:
        return num
    return f'{num}/{denom}'


def _format_two_surds(rads: tuple[int, int], denom: int) -> str:
    num = f'√{rads[0]}+√{rads[1]}'
    if denom == 1:
        return num
    return f'{num}/{denom}'


def _canonical_surd_term(coef: int, radicand: int) -> tuple[int, int]:
    c, r = _simplify_surd_pair(Decimal(coef), Decimal(radicand))
    return int(c), int(r)


def _normalize_two_surd_sum_terms(
    rad1: int, rad2: int,
) -> tuple[tuple[int, int], tuple[int, int]]:
    terms = sorted(
        [_canonical_surd_term(1, rad1), _canonical_surd_term(1, rad2)],
        key=lambda t: (t[1], t[0]),
    )
    return terms[0], terms[1]


def _format_two_surd_sum_terms(
    terms: tuple[tuple[int, int], tuple[int, int]], denom: int,
) -> str:
    parts = []
    for coef, rad in terms:
        if coef == 1:
            parts.append(f'√{rad}')
        else:
            parts.append(f'{coef}√{rad}')
    num = '+'.join(parts)
    if denom == 1:
        return num
    return f'{num}/{denom}'


def _parse_two_surd_sum_numerator(
    value: str,
) -> tuple[tuple[int, int], tuple[int, int]] | None:
    s = _normalize_algebraic_string(value)
    if not s:
        return None
    if s.startswith('(') and s.endswith(')'):
        s = s[1:-1]
    if '-' in s:
        return None
    parts = [p for p in s.split('+') if p]
    if len(parts) != 2:
        return None
    terms = []
    for part in parts:
        parsed = _parse_surd_expression(part)
        if parsed is None:
            return None
        terms.append(_canonical_surd_term(int(parsed[0]), int(parsed[1])))
    ordered = sorted(terms, key=lambda t: (t[1], t[0]))
    return ordered[0], ordered[1]


def _split_algebraic_fraction_user(value) -> tuple[str, int] | None:
    raw = str(value or '').strip()
    if not raw:
        return None
    if '|' in raw:
        num_text, den_s = raw.rsplit('|', 1)
        num_text = num_text.strip()
        if not num_text:
            return None
        den_s = den_s.strip()
        if not den_s:
            return num_text, 1
        denom = _parse_number(den_s)
        if denom is None or denom != denom.to_integral_value() or int(denom) <= 0:
            return None
        return num_text, int(denom)
    s = _normalize_algebraic_string(raw)
    # A bracketed fraction as the coefficient: (1/3)√6 is √6 over 3 (digits only, so nothing else changes meaning).
    bracketed = re.fullmatch(r'\((\d{1,9})/(\d{1,9})\)(√.+)', s)
    if bracketed:
        denom = int(bracketed.group(2))
        return (f'{bracketed.group(1)}{bracketed.group(3)}', denom) if denom > 0 else None
    if '/' not in s:
        return raw.strip(), 1
    # After normalisation, slash forms may look like (3√5)/(7).
    m = re.fullmatch(r'\((.+)\)/\((\d+)\)', s)
    if not m:
        m = re.fullmatch(r'(.+)/(\d+)', s)
    if not m:
        return None
    denom = _parse_number(m.group(2))
    if denom is None or int(denom) <= 0:
        return None
    return m.group(1), int(denom)


def _parse_algebraic_fraction_surd_user(value, simplify=True) -> tuple[int, int, int] | None:
    """Read k√r over a whole number; ``simplify=False`` keeps the radicand and the fraction as written."""
    split = _split_algebraic_fraction_user(value)
    if split is None:
        return None
    num_text, denom = split
    surd = _parse_surd_expression(num_text, simplify=simplify)
    if surd is None:
        return None
    coef, rad = int(surd[0]), int(surd[1])
    if not simplify:
        return coef, rad, denom
    return _simplify_algebraic_fraction_surd(coef, rad, denom)


def _parse_algebraic_fraction_binomial_user(
    value,
) -> tuple[int, int, int, int] | None:
    split = _split_algebraic_fraction_user(value)
    if split is None:
        return None
    num_text, denom = split
    s = _normalize_algebraic_string(num_text)
    if not s:
        return None

    m = re.fullmatch(
        r'^(-?)(\d+)\((\d+)([+-])((?:\d+[×x*]?)?)?√(\d+)\)$',
        s,
    )
    if m:
        scale = int(m.group(2))
        if m.group(1) == '-':
            scale = -scale
        const = int(m.group(3))
        bracket_sign = m.group(4)
        coef_raw = m.group(5) or '1'
        if coef_raw[-1] in '×x*':
            surd_coef = int(coef_raw[:-1])
        else:
            surd_coef = int(coef_raw)
        rad = int(m.group(6))
        int_part, sc, r = _binomial_to_expanded(
            scale, const, surd_coef, rad, bracket_sign
        )
        return _simplify_binomial_expanded(int_part, sc, r, denom)

    m = re.fullmatch(r'^-\((\d+)([+-])((?:\d+[×x*]?)?)?√(\d+)\)$', s)
    if m:
        const = int(m.group(1))
        bracket_sign = m.group(2)
        coef_raw = m.group(3) or '1'
        if coef_raw[-1] in '×x*':
            surd_coef = int(coef_raw[:-1])
        else:
            surd_coef = int(coef_raw)
        rad = int(m.group(4))
        int_part, sc, r = _binomial_to_expanded(
            -1, const, surd_coef, rad, bracket_sign
        )
        return _simplify_binomial_expanded(int_part, sc, r, denom)

    m = re.fullmatch(r'^\((\d+)([+-])((?:\d+[×x*]?)?)?√(\d+)\)$', s)
    if m:
        const = int(m.group(1))
        bracket_sign = m.group(2)
        coef_raw = m.group(3) or '1'
        if coef_raw[-1] in '×x*':
            surd_coef = int(coef_raw[:-1])
        else:
            surd_coef = int(coef_raw)
        rad = int(m.group(4))
        int_part, sc, r = _binomial_to_expanded(
            1, const, surd_coef, rad, bracket_sign
        )
        return _simplify_binomial_expanded(int_part, sc, r, denom)

    m = re.fullmatch(r'^\((-?\d+)([+-])((?:\d+[×x*]?)?)?√(\d+)\)$', s)
    if m:
        int_part = int(m.group(1))
        sign = m.group(2)
        coef_raw = m.group(3) or '1'
        if coef_raw[-1] in '×x*':
            surd_coef = int(coef_raw[:-1])
        else:
            surd_coef = int(coef_raw)
        rad = int(m.group(4))
        sc = surd_coef if sign == '+' else -surd_coef
        return _simplify_binomial_expanded(int_part, sc, rad, denom)

    m = re.fullmatch(r'^(-?\d+)([+-])((?:\d+[×x*]?)?)?√(\d+)$', s)
    if m:
        int_part = int(m.group(1))
        sign = m.group(2)
        coef_raw = m.group(3) or '1'
        if coef_raw[-1] in '×x*':
            surd_coef = int(coef_raw[:-1])
        else:
            surd_coef = int(coef_raw)
        rad = int(m.group(4))
        sc = surd_coef if sign == '+' else -surd_coef
        return _simplify_binomial_expanded(int_part, sc, rad, denom)

    return None


def _parse_algebraic_fraction_two_surds_user(
    value,
) -> tuple[tuple[tuple[int, int], tuple[int, int]], int] | None:
    split = _split_algebraic_fraction_user(value)
    if split is None:
        return None
    num_text, denom = split
    terms = _parse_two_surd_sum_numerator(num_text)
    if terms is None:
        return None
    return terms, denom


def _parse_algebraic_fraction_expanded_binomial_raw(
    raw,
) -> tuple[int, int, int, int] | None:
    s = str(raw or '').strip()
    parts = s.split('|')
    if len(parts) != 5 or parts[0] != 'e':
        return None
    int_part = _parse_number(parts[1])
    surd_coef = _parse_number(parts[2])
    rad = _parse_number(parts[3])
    denom = _parse_number(parts[4])
    if None in (int_part, surd_coef, rad, denom):
        return None
    for val in (int_part, surd_coef, rad, denom):
        if val != val.to_integral_value():
            return None
    if int(rad) <= 0 or int(denom) <= 0:
        return None
    return _simplify_binomial_expanded(
        int(int_part), int(surd_coef), int(rad), int(denom)
    )


def _binomial_expanded_answers_equal(
    expected: tuple[int, int, int, int],
    actual: tuple[int, int, int, int],
) -> bool:
    if expected[1] == 0:
        return (
            actual[1] == 0
            and expected[0] == actual[0]
            and expected[3] == actual[3]
        )
    return expected == actual


def _check_algebraic_fraction_expanded_binomial(correct_raw, user_answer) -> dict:
    expected = _parse_algebraic_fraction_expanded_binomial_raw(correct_raw)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    normalized_correct = _format_binomial_expanded(*expected)

    raw_user = str(user_answer or '').strip()
    if not raw_user:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter the numerator and denominator.',
        }

    actual = _parse_algebraic_fraction_binomial_user(raw_user)
    if actual is None and expected[1] == 0:
        split = _split_algebraic_fraction_user(raw_user)
        if split is not None:
            val = _parse_number(split[0])
            if val is not None and val == val.to_integral_value():
                actual = _simplify_binomial_expanded(
                    int(val), 0, expected[2], split[1]
                )

    if actual is None:
        return {
            'correct': False,
            'normalized_user': raw_user,
            'normalized_correct': normalized_correct,
            'feedback': (
                'Write the numerator like 6 − 3√3 (or 3(2 − √3)); '
                'denominator optional if it is 1.'
            ),
        }

    correct = _binomial_expanded_answers_equal(expected, actual)
    return {
        'correct': correct,
        'normalized_user': _format_binomial_expanded(*actual),
        'normalized_correct': normalized_correct,
        'feedback': (
            'Correct!'
            if correct
            else 'Not quite. Check your simplified numerator and denominator.'
        ),
    }


def _check_algebraic_fraction_surd(correct_raw, user_answer, form=None) -> dict:
    expected = _parse_algebraic_fraction_surd_raw(correct_raw)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    exp_coef, exp_rad, exp_denom = _simplify_algebraic_fraction_surd(*expected)
    normalized_correct = _format_algebraic_fraction_surd(
        exp_coef, exp_rad, exp_denom
    )

    raw_user = str(user_answer or '').strip()
    if not raw_user:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter the numerator and denominator.',
        }

    actual = _parse_algebraic_fraction_surd_user(raw_user)
    if actual is None:
        return {
            'correct': False,
            'normalized_user': raw_user,
            'normalized_correct': normalized_correct,
            'feedback': (
                'Write the numerator as a surd (e.g. 3√5) and the denominator '
                'as a whole number.'
            ),
        }

    act_coef, act_rad, act_denom = actual
    correct = (
        act_coef == exp_coef
        and act_rad == exp_rad
        and act_denom == exp_denom
    )
    if correct and form == FORM_SIMPLEST_SURD:
        written = _parse_algebraic_fraction_surd_user(raw_user, simplify=False)
        if written is not None and written != actual:
            return _wrong_form_result(
                _format_algebraic_fraction_surd(*written),
                normalized_correct,
                'fraction_not_simplest',
            )
    return {
        'correct': correct,
        'normalized_user': _format_algebraic_fraction_surd(
            act_coef, act_rad, act_denom
        ),
        'normalized_correct': normalized_correct,
        'feedback': (
            'Correct!'
            if correct
            else 'Not quite. Check your surd numerator and simplified denominator.'
        ),
    }


def _check_algebraic_fraction_binomial(correct_raw, user_answer) -> dict:
    expected = _parse_algebraic_fraction_binomial_raw(correct_raw)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    scale, const, surd_coef, rad, denom, bracket_sign = expected
    exp = _simplify_binomial_expanded(
        *_binomial_to_expanded(scale, const, surd_coef, rad, bracket_sign),
        denom,
    )
    normalized_correct = _format_binomial_expanded(*exp)

    raw_user = str(user_answer or '').strip()
    if not raw_user:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter the numerator and denominator.',
        }

    actual = _parse_algebraic_fraction_binomial_user(raw_user)
    if actual is None:
        return {
            'correct': False,
            'normalized_user': raw_user,
            'normalized_correct': normalized_correct,
            'feedback': (
                'Write the numerator like 6 − 3√3 or 2(4 − √6); '
                'denominator optional if it is 1.'
            ),
        }

    correct = actual == exp
    return {
        'correct': correct,
        'normalized_user': _format_binomial_expanded(*actual),
        'normalized_correct': normalized_correct,
        'feedback': (
            'Correct!'
            if correct
            else 'Not quite. Check your simplified numerator and denominator.'
        ),
    }


def _check_algebraic_fraction_two_surds(correct_raw, user_answer) -> dict:
    expected = _parse_algebraic_fraction_two_surds_raw(correct_raw)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    exp_terms, exp_denom = expected
    normalized_correct = _format_two_surd_sum_terms(exp_terms, exp_denom)

    raw_user = str(user_answer or '').strip()
    if not raw_user:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter the numerator and denominator.',
        }

    actual = _parse_algebraic_fraction_two_surds_user(raw_user)
    if actual is None:
        return {
            'correct': False,
            'normalized_user': raw_user,
            'normalized_correct': normalized_correct,
            'feedback': (
                'Write the numerator as a sum of two surds (e.g. √18 + √10); '
                'denominator optional if it is 1.'
            ),
        }

    act_terms, act_denom = actual
    correct = act_terms == exp_terms and act_denom == exp_denom
    return {
        'correct': correct,
        'normalized_user': _format_two_surd_sum_terms(act_terms, act_denom),
        'normalized_correct': normalized_correct,
        'feedback': (
            'Correct!'
            if correct
            else 'Not quite. Check your surd sum and denominator.'
        ),
    }


@register_checker('algebraic_fraction')
def check_algebraic_fraction(correct_raw, user_answer, form=None):
    s = str(correct_raw or '').strip()
    if s.startswith('b|'):
        return _check_algebraic_fraction_binomial(correct_raw, user_answer)
    if s.startswith('e|'):
        return _check_algebraic_fraction_expanded_binomial(correct_raw, user_answer)
    if s.startswith('d|'):
        return _check_algebraic_fraction_two_surds(correct_raw, user_answer)
    # General algebraic/numeric fraction: numerator|denominator (stacked UI).
    if len(s.split('|')) == 2:
        return _check_general_algebraic_fraction(correct_raw, user_answer, form=form)
    return _check_algebraic_fraction_surd(correct_raw, user_answer, form=form)


def _fraction_in_lowest_terms(num_raw, den_raw, context_raw) -> bool | str | None:
    """True when numerator and denominator (as typed) share no common factor; otherwise why not: 'bracket' (a common
    factor with a letter, such as (x + 2)) or 'number' (a common whole number: 2x + 4 over 6, or 6 over 8).

    None when the pair cannot be read as polynomials (the value check alone decides, as before). Phase 3 batch B:
    a 'Simplify' fraction answer typed as the question's own fraction, (x^2-9)/(x^2-x-6), is equal but not simplified.
    """
    try:
        n = _safe_sympify(_algebraic_prepare_for_sympy(num_raw, context_raw=context_raw))
        d = _safe_sympify(_algebraic_prepare_for_sympy(den_raw, context_raw=context_raw))
        if n is None or d is None:
            return None
        n, d = expand(n), expand(d)
        syms = sorted(n.free_symbols | d.free_symbols, key=lambda v: v.name)
        if not syms:
            if n.is_Integer and d.is_Integer and d != 0:        # a numerical fraction: 6/8 is not in lowest terms
                return True if n != 0 and math.gcd(abs(int(n)), abs(int(d))) == 1 else 'number'
            return None                 # a decimal top or bottom (1.5 over 2): the value check alone decides
        if n == 0:
            return 'number'
        g = sympy.gcd(sympy.Poly(n, *syms, domain='QQ').clear_denoms()[1], sympy.Poly(d, *syms, domain='QQ').clear_denoms()[1])
        if g.total_degree() > 0:
            return 'bracket'
        # a common whole-number factor (2x+4 over 6): the content of numerator and denominator together
        pn, pd = sympy.Poly(n, *syms, domain='QQ').clear_denoms()[1], sympy.Poly(d, *syms, domain='QQ').clear_denoms()[1]
        content = math.gcd(*(abs(int(c)) for c in pn.coeffs() + pd.coeffs()))
        return True if content == 1 else 'number'
    except (TypeError, ValueError, SyntaxError, AttributeError, ZeroDivisionError, PolynomialError, RecursionError,
            sympy.polys.polyerrors.CoercionFailed, sympy.polys.polyerrors.GeneratorsError):
        return None


def _check_general_algebraic_fraction(correct_raw, user_answer, form=None):
    """Check algebraic or numeric fractions entered as numerator|denominator."""
    parts = [part.strip() for part in str(correct_raw or '').split('|', 1)]
    if len(parts) != 2 or not parts[0] or not parts[1]:
        raise ValueError('invalid_correct_answer')

    exp_num, exp_den = parts[0], parts[1]
    normalized_correct = f'{_format_algebraic_text(exp_num)}/{_format_algebraic_text(exp_den)}'

    user_s = str(user_answer or '').strip()
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter the numerator and denominator.',
        }

    if '|' in user_s:
        user_parts = [part.strip() for part in user_s.split('|', 1)]
        act_num = user_parts[0]
        act_den = user_parts[1] if len(user_parts) > 1 else ''
        if not act_den:
            act_den = '1'
    else:
        split = _split_algebraic_fraction_user(user_s)
        if split is None:
            return {
                'correct': False,
                'normalized_user': user_s,
                'normalized_correct': normalized_correct,
                'feedback': 'Enter both the numerator and denominator.',
            }
        act_num, act_den_int = split
        act_den = str(act_den_int)

    if not act_num:
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': 'Enter both the numerator and denominator.',
        }

    normalized_user = (
        f'{_format_algebraic_text(act_num)}/{_format_algebraic_text(act_den)}'
    )
    correct = _algebraic_sympy_equivalent(
        f'({exp_num})/({exp_den})',
        f'({act_num})/({act_den})',
    )
    if not correct:
        # Accept matching parts even when overall sympy parse fails on awkward forms.
        correct = (
            _algebraic_answers_equivalent(exp_num, act_num)
            and _algebraic_answers_equivalent(exp_den, act_den)
        )
    if correct and form == FORM_SIMPLIFIED:
        lowest = _fraction_in_lowest_terms(act_num, act_den, exp_num)
        if lowest == 'bracket':
            return _wrong_form_result(normalized_user, normalized_correct, 'not_simplified')
        if lowest == 'number':
            # batch B review: the bracket message ("cancel the matching bracket") misled for 6/8 or (2x + 6)/(2x + 2)
            return _wrong_form_result(normalized_user, normalized_correct, 'common_factor')
    return {
        'correct': correct,
        'normalized_user': normalized_user,
        'normalized_correct': normalized_correct,
        'feedback': (
            'Correct!'
            if correct
            else 'Not quite. Check the numerator and denominator.'
        ),
    }


# Form requirements. A generator sets problem['answer_form']; app.py reads it from the session-stored
# problem (never from the request) and passes it to check_answer.
FORM_EXPANDED = 'expanded'
FORM_FACTORISED = 'factorised'
FORM_SIMPLEST_SURD = 'simplest_surd'
FORM_SIMPLIFIED = 'simplified'     # "Simplify" an algebraic fraction whose answer has no letter left underneath; a
#                                    fraction or ratio answer asked for in its simplest form (no common factor left)
FORM_PROBABILITY = 'probability'   # "Find P(...)": a percentage is accepted as well as a fraction or decimal
ANSWER_FORMS = frozenset({FORM_EXPANDED, FORM_FACTORISED, FORM_SIMPLEST_SURD, FORM_SIMPLIFIED, FORM_PROBABILITY})

_WRONG_FORM_FEEDBACK = {
    'unexpanded': "That's equal, but the question asks you to expand it.",
    'uncollected': "That's equal, and nearly there. Now collect the like terms to finish.",
    'unfactorised': "That's equal, but the question asks you to factorise it fully.",
    'partly_factorised': (
        "That's equal, but you can factorise it further. "
        "Is there a bigger common factor to take out?"
    ),
    'surd_not_simplest': (
        "That's equal, but the surd can be simpler. "
        "Take a square factor out from under the root."
    ),
    'not_simplified': (
        "That's equal, but it can be simpler. "
        "Factorise the top if needed, then cancel the matching bracket."
    ),
    'common_factor': (
        "That's equal, but it can be simpler. "
        "Divide the top and the bottom by a number that goes into both."
    ),
    'powers_not_combined': (
        "That's equal, but it can be simpler. "
        "Use the index laws to write it as a single term."
    ),
    'fraction_not_simplest': (
        "That's equal, but it can be simpler. "
        "Check the surd, then see if the fraction cancels."
    ),
    'decimal_not_fraction': (
        "That's equal, but the question asks for a fraction, not a decimal. "
        "Write it as a fraction."
    ),
    'ratio_not_simplest': (
        "That's equal, but it can be simpler. "
        "Divide every part by a number that goes into all of them."
    ),
}


def _wrong_form_result(normalized_user, normalized_correct, kind):
    return {
        'correct': False,
        'normalized_user': normalized_user,
        'normalized_correct': normalized_correct,
        'feedback': _WRONG_FORM_FEEDBACK[kind],
        'wrong_form': kind,
    }


def _algebraic_user_tree(user_raw, correct_raw):
    """The pupil's expression as an unevaluated SymPy tree, so its written structure survives."""
    # The same letter reading as the value check, so 3(2ab+a) is still seen as not expanded (it used to fail to
    # parse here, and an unreadable structure is accepted once the value is right).
    prepared = _algebraic_prepare_for_sympy(user_raw, context_raw=correct_raw,
                                            split_letters=_algebraic_split_letters_ok(correct_raw, user_raw))
    # SymPy distributes a unary minus over a bracket even unevaluated; write -(x+1) as -1*(x+1) to keep it.
    prepared = re.sub(r'(?<![\w)])-\(', '-1*(', prepared)
    return _safe_sympify(prepared)


def _as_product_factors(node):
    """Flatten a product into its factors; a power of a sum (x+1)^3 stays one factor."""
    out = []
    stack = [node]
    while stack:
        n = stack.pop()
        if isinstance(n, Mul):
            stack.extend(n.args)
        else:
            out.append(n)
    return out


def _has_nested_sum(node, parent_is_add=False) -> bool:
    if isinstance(node, Add) and parent_is_add:
        return True
    return any(_has_nested_sum(a, isinstance(node, Add)) for a in node.args)


def _has_product_of_sum(node) -> bool:
    """True when some sum is still multiplied by something or raised to a power (a bracket left in)."""
    if isinstance(node, Mul) and any(isinstance(a, Add) for a in node.args):
        return True
    if isinstance(node, Pow):
        base, exponent = node.args
        value = _literal_exponent(exponent)
        if isinstance(base, Add) and value is not None and value > 0:
            return True
    return any(_has_product_of_sum(a) for a in node.args)


def _expanded_form_problem(tree):
    """None when ``tree`` is a fully expanded and collected polynomial, else 'unexpanded' or 'uncollected'."""
    if _has_product_of_sum(tree):
        return 'unexpanded'
    written_terms = len(Add.make_args(tree))
    if _has_nested_sum(tree) or written_terms != len(Add.make_args(expand(tree.doit()))):
        return 'uncollected'
    return None


def _irreducible_primitive(factor) -> bool:
    """A sum factor that cannot be factorised further over the integers (no common number or factor left)."""
    content, parts = factor_list(expand(factor))
    return content in (1, -1) and len(parts) == 1 and parts[0][1] == 1


def _factorised_form_problem(tree):
    """None when ``tree`` is a product of irreducible factors, else 'unfactorised' or 'partly_factorised'."""
    if isinstance(tree, Add):
        return 'unfactorised'
    factors = _as_product_factors(tree)
    if len(factors) == 1 and not (isinstance(tree, Pow) and isinstance(tree.args[0], Add)):
        return 'unfactorised'
    for f in factors:
        base = f.args[0] if isinstance(f, Pow) else f
        if isinstance(base, Add) and not _irreducible_primitive(base):
            return 'partly_factorised'
    return None


def _has_letter_denominator(node) -> bool:
    """True when the tree still divides by something with a letter in it, as in (x^2-9)/(x-3)."""
    for n in sympy.preorder_traversal(node):
        if isinstance(n, Pow) and n.args[0].free_symbols:
            value = _literal_exponent(n.args[1])
            if value is not None and value < 0:
                return True
    return False


def _is_single_power_term(node, *, written) -> bool:
    """True when ``node`` is one term: at most one number, each letter once, each power a letter to a whole power.

    ``written=False`` reads a key (evaluated); ``written=True`` reads a pupil's unevaluated tree, where 2x^4*5x^2,
    x^2*x^5, (x^2)^3, (2x^2)^3, 2^3x^6 and 30x^4/(6x^2) are all still more than one term's worth of writing.
    """
    numbers, letters = 0, []
    for f in _as_product_factors(node):
        if isinstance(f, sympy.Number):
            if written and not f.is_Integer:
                return False
            if f not in (1, -1):
                numbers += 1
            continue
        if isinstance(f, sympy.Symbol):
            letters.append(f)
            continue
        if isinstance(f, Pow) and isinstance(f.args[0], sympy.Symbol):
            value = _literal_exponent(f.args[1])
            if value is None or value < 2 or value != int(value):
                return False
            letters.append(f.args[0])
            continue
        return False
    return bool(letters) and numbers <= 1 and len(set(letters)) == len(letters)


def _simplified_form_problem(tree, correct_raw):
    """The 'Simplify' form: None when the pupil's answer is as simple as the key.

    A key with no letter underneath: the pupil's answer must not have one either ('not_simplified'). A key that is a
    single term such as 10x^6 or m^8 (Phase 3 batch A review, the index-law slots): the pupil's answer must be one
    term too ('powers_not_combined'), so the question's own 2x^4 × 5x^2 typed back is not marked right.
    """
    key_tree = _safe_sympify(_algebraic_prepare_for_sympy(correct_raw))
    if key_tree is None:
        return None
    if _is_single_power_term(key_tree.doit(), written=False):
        return None if _is_single_power_term(tree, written=True) else 'powers_not_combined'
    if _has_letter_denominator(key_tree):
        return None          # the expected answer is itself a fraction: nothing to insist on
    return 'not_simplified' if _has_letter_denominator(tree) else None


def _algebraic_form_problem(form, user_raw, correct_raw):
    """The wrong-form kind for the pupil's (value-correct) answer, or None when it is in the asked form."""
    tree = _algebraic_user_tree(user_raw, correct_raw)
    if tree is None:
        return None          # cannot read the written structure: the value check already accepted it
    try:
        if form == FORM_EXPANDED:
            return _expanded_form_problem(tree)
        if form == FORM_FACTORISED:
            return _factorised_form_problem(tree)
        if form == FORM_SIMPLIFIED:
            return _simplified_form_problem(tree, correct_raw)
    except (TypeError, ValueError, ArithmeticError, AttributeError, PolynomialError):
        return None
    return None


@register_checker('algebraic')
def check_algebraic(correct_raw, user_answer, form=None):
    binomial = _parse_algebraic_surd_binomial_raw(correct_raw)
    if binomial is not None:
        exp_const, exp_coef, exp_rad, exp_sign = binomial
        normalized_correct = _format_algebraic_surd_binomial(
            exp_const, exp_coef, exp_rad, exp_sign
        )

        raw_user = str(user_answer or '').strip()
        if not raw_user:
            return {
                'correct': False,
                'normalized_user': '',
                'normalized_correct': normalized_correct,
                'feedback': 'Enter your answer in the form p + q√r.',
            }

        actual = _parse_algebraic_surd_binomial(raw_user)
        if actual is None:
            return {
                'correct': False,
                'normalized_user': raw_user,
                'normalized_correct': normalized_correct,
                'feedback': 'Use the form p + q√r, e.g. 7 + 12√5 (click √ if needed).',
            }

        act_const, act_coef, act_rad, act_sign = actual
        correct = (
            act_const == exp_const
            and act_coef == exp_coef
            and act_rad == exp_rad
            and act_sign == exp_sign
        )
        return {
            'correct': correct,
            'normalized_user': _format_algebraic_surd_binomial(
                act_const, act_coef, act_rad, act_sign
            ),
            'normalized_correct': normalized_correct,
            'feedback': 'Correct!' if correct else 'Not quite. Check your integer and surd terms.',
        }

    normalized_correct = _format_algebraic_text(correct_raw)
    if not normalized_correct:
        raise ValueError('invalid_correct_answer')

    raw_user = str(user_answer or '').strip()
    if not raw_user:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter your simplified expression.',
        }

    normalized_user = _format_algebraic_text(raw_user)
    correct = _algebraic_answers_equivalent(correct_raw, raw_user)
    if correct and form in (FORM_EXPANDED, FORM_FACTORISED, FORM_SIMPLIFIED):
        kind = _algebraic_form_problem(form, _strip_plus_minus(raw_user), correct_raw)
        if kind:
            return _wrong_form_result(normalized_user, normalized_correct, kind)
    return {
        'correct': correct,
        'normalized_user': normalized_user,
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check your simplified expression.',
    }


@register_checker('surd')
def check_surd(correct_raw, user_answer, form=None):
    expected = _parse_surd_pair(correct_raw)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    exp_coeff, exp_rad = expected
    normalized_correct = _format_surd(exp_coeff, exp_rad)

    raw_user = str(user_answer or '').strip()
    if not raw_user:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter your answer in surd form.',
        }

    actual = _parse_surd_expression(raw_user)
    if actual is None:
        return {
            'correct': False,
            'normalized_user': raw_user,
            'normalized_correct': normalized_correct,
            'feedback': 'Use surd form, e.g. √113 or 2√5 (click √ to insert the symbol).',
        }

    act_coeff, act_rad = actual
    correct = act_coeff == exp_coeff and act_rad == exp_rad
    if correct and form == FORM_SIMPLEST_SURD:
        written = _parse_surd_expression(raw_user, simplify=False)
        if written is not None and written != (act_coeff, act_rad):
            return _wrong_form_result(
                _format_surd(*written), normalized_correct, 'surd_not_simplest'
            )
    return {
        'correct': correct,
        'normalized_user': _format_surd(act_coeff, act_rad),
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check your surd form.',
    }


def _parse_number_estimate_raw(raw) -> tuple[Decimal, Decimal] | None:
    s = str(raw or '').strip()
    if '~' in s:
        value_s, tol_s = s.split('~', 1)
    elif '|' in s:
        value_s, tol_s = s.split('|', 1)
    else:
        return None
    expected = _parse_fraction_or_number(value_s)
    tolerance = _parse_number(tol_s)
    if expected is None or tolerance is None or tolerance < 0:
        return None
    return expected, tolerance


@register_checker('number_estimate')
def check_number_estimate(correct_raw, user_answer):
    parsed = _parse_number_estimate_raw(correct_raw)
    if parsed is None:
        raise ValueError('invalid_correct_answer')

    expected, tolerance = parsed
    normalized_correct = _format_number(expected)

    normalized_user = _normalize_numeric_string(user_answer)
    if not normalized_user:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter your estimate from the graph.',
        }

    actual = _parse_fraction_or_number(user_answer)
    if actual is None:
        return {
            'correct': False,
            'normalized_user': normalized_user,
            'normalized_correct': normalized_correct,
            'feedback': 'Enter a valid number for your estimate.',
        }

    diff = abs(actual - expected)
    correct = diff <= tolerance
    normalized_user_out = (
        normalized_user
        if _looks_like_fraction(user_answer)
        else _format_number(actual)
    )
    return {
        'correct': correct,
        'normalized_user': normalized_user_out,
        'normalized_correct': normalized_correct,
        'feedback': (
            'Correct!'
            if correct
            else 'Not quite. Check your estimate from the line of best fit.'
        ),
    }


# Answer types whose checker enforces a written form (problem['answer_form']).
FORM_AWARE_ANSWER_TYPES = frozenset({'algebraic', 'surd', 'algebraic_fraction', 'fraction', 'number', 'ratio'})


# Answers that are code, words or a choice: a ½ typed there is text, never turned into 1/2.
_VERBATIM_ANSWER_TYPES = frozenset({'sql', 'python_run', 'text', 'keyword', 'mcq', 'proof_steps', 'hex', 'binary'})


def check_answer(answer_type: str, correct_raw, user_answer, form=None, subject=None, labels=None,
                 prereqs=None, question=None, multi_part=False) -> dict:
    """Run the checker for ``answer_type``.

    ``form`` is the stored problem's required written form (expanded, factorised or simplest surd), taken
    from server-side problem data only. An unknown form is an error; a form the type does not use is ignored.
    ``labels`` (the stored problem's answer_labels) lets vector_combo read a coefficient typed with its vector
    name (1/2AB in the AB box). Single-character fractions such as ½ are read as 1/2 for every maths type;
    code, words and choices (``_VERBATIM_ANSWER_TYPES``) are checked exactly as typed.
    ``prereqs`` (the stored problem's answer_step_prereqs, from ``problem_answer_prereqs``) lets an ordered
    proof_steps answer come in any order that puts every step after the steps it needs; other types ignore it.
    ``question`` (the stored problem's question text, from ``answer_units.problem_question_text``; never from the
    request) tells the numeric types which unit the question asks for: a unit, %, degree sign or currency symbol
    typed beside the number is dropped when it agrees with the question and refused with a message when it does
    not (generators/shared/answer_units.py). Without it every whitelisted unit is dropped. ``multi_part`` is True when
    ``user_answer`` is one field of a stored number_fields answer checked on its own: a unit asked for another part
    of the question is then not forced on this one.
    """
    checker = CHECKERS.get(answer_type)
    if not checker:
        raise ValueError(f'unknown_answer_type:{answer_type}')
    if answer_type not in _VERBATIM_ANSWER_TYPES:
        user_answer = _expand_vulgar_fractions(user_answer)
    refusal = None
    typed = user_answer if isinstance(user_answer, str) else str(user_answer or '')
    if answer_type == 'number' and question is not None and not multi_part:
        user_answer, letter_slip = _strip_asked_letter(user_answer, question)
        if letter_slip is not None:
            return {'correct': False, 'normalized_user': typed.strip()[:MAX_UNIT_ECHO_LEN],
                    'normalized_correct': str(correct_raw), 'feedback': letter_slip, 'wrong_letter': True}
    if answer_type in UNIT_ANSWER_TYPES:
        user_answer, refusal = answer_units.strip_units(answer_type, user_answer, question=question, form=form,
                                                        multi=multi_part)
    result = _dispatch_check(checker, answer_type, correct_raw, user_answer, form, subject, labels, prereqs, question)
    if refusal:
        result = {**result, 'correct': False, 'feedback': refusal, 'unit_mismatch': True,
                  'normalized_user': typed.strip()[:MAX_UNIT_ECHO_LEN]}
    elif answer_type in _POWER_TOWER_TYPES and has_power_tower(user_answer):
        result = {**result, 'correct': False, 'feedback': POWER_TOWER_FEEDBACK, 'power_tower': True}
    return result


# "Find the value of x", "Work out the value of k.", "For what value of t is ...", "Find t.": the one letter a number
# answer is the value of. Not "the value of x^2 + y^2", "the value of 3x", "the minimum value of y = (x + 6)^2 - 3" or
# "for all values of x".
_VALUE_OF_LETTER_RE = re.compile(
    r'\bvalue\s+of\s+([a-z])(?![a-z0-9_^(\'′])(?!\s*(?:[\^(+\-−×*/÷]|=\s*[a-z0-9(\\]))'
    r'|\b(?:find|work\s+out|calculate)\s+([a-z])\s*(?:[.?!]|$)')
_TYPED_LETTER_RE = re.compile(r'\s*([A-Za-z])\s*=\s*(\S.*?)\s*')


@lru_cache(maxsize=512)
def _asked_letter(question) -> str | None:
    """The one letter a question asks the value of, or None (no letter, or more than one)."""
    letters = {a or b for a, b in _VALUE_OF_LETTER_RE.findall(answer_units.question_plain_text(question))}
    return letters.pop() if len(letters) == 1 else None


def _strip_asked_letter(user_answer, question):
    """(answer, None) with a leading "x =" dropped where the question asks for the value of x; (answer, message) for
    another letter. Whole-change review C12 (fix pass 1a, 2026-11-03): "find the value of x" is keyed as a number in
    some slots and a linear answer in others, so "x = 20" was right in one and "Enter a valid number" in the next."""
    if not isinstance(user_answer, str) or len(user_answer) > answer_units.MAX_UNIT_FIELD_LEN:
        return user_answer, None
    m = _TYPED_LETTER_RE.fullmatch(user_answer)
    if not m:
        return user_answer, None
    asked = _asked_letter(str(question))
    if asked is None:
        return user_answer, None        # no letter asked for: the number checker's own message stands
    if m.group(1).lower() != asked:
        return user_answer, f'Check the letter. This question asks you to find {asked}.'
    return m.group(2), None


def _dispatch_check(checker, answer_type, correct_raw, user_answer, form, subject, labels, prereqs,
                    question=None) -> dict:
    if answer_type == 'number_fields':
        return checker(correct_raw, user_answer, question=question)
    if answer_type == 'vector_combo':
        return checker(correct_raw, user_answer, labels=labels)
    if answer_type == 'proof_steps':
        return checker(correct_raw, user_answer, prereqs=prereqs)
    if form:
        if form not in ANSWER_FORMS:
            raise ValueError('invalid_answer_form')
        if answer_type in FORM_AWARE_ANSWER_TYPES:
            return checker(correct_raw, user_answer, form=form)
    if answer_type == 'formula_fraction':
        return checker(correct_raw, user_answer, subject=subject)
    return checker(correct_raw, user_answer)


def problem_answer_form(problem):
    """The written form a stored problem requires (None when it asks for none)."""
    form = problem.get('answer_form') if isinstance(problem, dict) else None
    return form if form in ANSWER_FORMS else None


def problem_answer_prereqs(problem):
    """The step prerequisites a stored ordered-proof problem carries (None when it has none).

    Server-side data set by the generator (``proof_steps_answer(after=...)``); it is never part of the
    client payload and a request can not supply it.
    """
    prereqs = problem.get('answer_step_prereqs') if isinstance(problem, dict) else None
    return prereqs if isinstance(prereqs, dict) and prereqs else None


def _parse_delimited_numbers(raw, delimiter=',') -> list[Decimal] | None:
    s = str(raw or '').strip()
    if not s:
        return None
    parts = [p.strip() for p in s.split(delimiter)]
    if not parts or any(not p for p in parts):
        return None
    nums = []
    for part in parts:
        val = _parse_number(part)
        if val is None:
            return None
        nums.append(val)
    return nums


def _format_number_list(nums: list[Decimal]) -> str:
    return ','.join(_format_number(n) for n in nums)


def _parse_number_field_part(part) -> tuple[str, object] | None:
    """Parse one pipe-delimited field as a number or ratio (a:b)."""
    s = str(part or '').strip()
    if not s:
        return None
    if ':' in s or '|' in s:
        ratio = _parse_ratio_parts(s)
        if ratio is not None:
            return 'ratio', _normalize_ratio_parts(*ratio)
    num = _parse_fraction_or_number(s)
    if num is not None:
        return 'number', num
    return None


def _format_number_field_part(kind: str, value) -> str:
    if kind == 'ratio':
        return _format_ratio(*value)
    return _format_number(value)


def _parse_number_fields(raw) -> list[tuple[str, object]] | None:
    """Parse pipe-delimited fields; each may be a number/fraction or ratio."""
    s = str(raw or '').strip()
    if not s:
        return None
    sep = '\x1e' if '\x1e' in s else '|'
    parts = [part.strip() for part in s.split(sep)]
    if not parts or any(not part for part in parts):
        return None
    values = [_parse_number_field_part(part) for part in parts]
    if any(value is None for value in values):
        return None
    return values


def _normalize_number_fields(raw) -> str:
    parsed = _parse_number_fields(raw)
    s = str(raw or '').strip()
    sep = '\x1e' if '\x1e' in s else '|'
    if parsed is None:
        return sep.join(part.strip() for part in s.split(sep))
    return sep.join(_format_number_field_part(kind, val) for kind, val in parsed)


@register_checker('coordinate_pairs')
def check_coordinate_pairs(correct_raw, user_answer):
    def _parse_correct(raw):
        parts = [p.strip() for p in str(raw or '').split('|')]
        if len(parts) != 4:
            return None
        nums = [_parse_number(p) for p in parts]
        if any(n is None for n in nums):
            return None
        return [(nums[0], nums[1]), (nums[2], nums[3])]

    def _parse_pair_field(text):
        s = str(text or '').strip()
        if not s:
            return None
        if s.startswith('(') and s.endswith(')'):
            s = s[1:-1].strip()
        if ',' in s:
            parts = [p.strip() for p in s.split(',', 1)]
        elif '|' in s:
            parts = [p.strip() for p in s.split('|', 1)]
        else:
            return None
        if len(parts) != 2:
            return None
        x = _parse_number(parts[0])
        y = _parse_number(parts[1])
        if x is None or y is None:
            return None
        return (x, y)

    def _parse_user(raw):
        s = str(raw or '').strip()
        if not s:
            return None
        parts = [p.strip() for p in s.split('|')]
        if len(parts) == 4 and all(_parse_number(p) is not None for p in parts):
            nums = [_parse_number(p) for p in parts]
            return [(nums[0], nums[1]), (nums[2], nums[3])]
        if len(parts) == 2:
            pairs = [_parse_pair_field(p) for p in parts]
            if all(p is not None for p in pairs):
                return pairs
        single = _parse_pair_field(s)
        if single is not None:
            return [single]
        return None

    def _format_pairs(pairs):
        return '|'.join(
            f'({_format_number(x)}, {_format_number(y)})' for x, y in pairs
        )

    expected = _parse_correct(correct_raw)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    normalized_correct = _format_pairs(expected)
    user_s = str(user_answer or '').strip()
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter both coordinate pairs.',
        }

    actual = _parse_user(user_s)
    if actual is None or len(actual) != len(expected):
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': 'Enter each solution as coordinates, e.g. (-2, 4).',
        }

    exp_sorted = sorted(expected, key=lambda p: (p[0], p[1]))
    act_sorted = sorted(actual, key=lambda p: (p[0], p[1]))
    correct = all(
        exp_x == act_x and exp_y == act_y
        for (exp_x, exp_y), (act_x, act_y) in zip(exp_sorted, act_sorted)
    )
    return {
        'correct': correct,
        'normalized_user': _format_pairs(act_sorted),
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check both (x, y) pairs.',
    }


_NUMERIC_NUMBER_FIELD_TYPES = frozenset({
    '',
    'number',
    'number_estimate',
    'fraction',
    'ratio',
    'ratio_exact',
})


def _split_number_field_payload(raw) -> tuple[list[str], str]:
    s = str(raw or '')
    sep = '\x1e' if '\x1e' in s else '|'
    return [part.strip() for part in s.split(sep)], sep


def _number_field_types_are_numeric(field_types, n_parts: int) -> bool:
    if not field_types:
        return True
    types = list(field_types)
    while len(types) < n_parts:
        types.append('number')
    return all(
        str(kind or 'number').strip().lower() in _NUMERIC_NUMBER_FIELD_TYPES
        for kind in types[:n_parts]
    )


def _checker_name_for_number_field(field_type: str | None, expected_part: str) -> str:
    ft = str(field_type or '').strip().lower()
    if ft in ('pick', 'order'):
        return 'proof_steps'
    if ft == 'mcq':
        return 'mcq'
    if ft and ft in CHECKERS and ft not in ('number_fields', 'number'):
        return ft
    if expected_part.startswith('pick|'):
        return 'proof_steps'
    if _parse_proof_steps_raw(expected_part) is not None:
        return 'proof_steps'
    if len(expected_part) == 1 and expected_part.isalpha():
        return 'mcq'
    if _parse_number_field_part(expected_part) is not None:
        return 'number'
    return 'keyword'


def _check_one_number_field(field_type, expected_part, user_part, question=None, multi=False):
    ft = str(field_type or '').strip().lower()
    numeric_expected = _parse_number_field_part(expected_part)
    if numeric_expected is not None and (
        not ft or ft in _NUMERIC_NUMBER_FIELD_TYPES
    ):
        refusal = None
        if ':' not in str(user_part or '') and '|' not in str(user_part or ''):
            user_part, refusal = answer_units.strip_value_units(user_part, question=question, kind='number',
                                                                multi=multi)
        numeric_user = _parse_number_field_part(user_part)
        expected_fmt = _format_number_field_part(*numeric_expected)
        if numeric_user is None:
            return {
                'correct': False,
                'normalized_user': str(user_part or '').strip(),
                'normalized_correct': expected_fmt,
                'feedback': refusal or 'Enter a valid number, fraction, or ratio (a:b).',
                **({'unit_mismatch': True} if refusal else {}),
            }
        ok = (
            numeric_expected[0] == numeric_user[0]
            and numeric_expected[1] == numeric_user[1]
        ) and not refusal
        return {
            'correct': ok,
            'normalized_user': _format_number_field_part(*numeric_user),
            'normalized_correct': expected_fmt,
            'feedback': refusal or ('Correct!' if ok else 'Not quite. Check this field.'),
            **({'unit_mismatch': True} if refusal else {}),
        }
    checker_name = _checker_name_for_number_field(ft, expected_part)
    try:
        return check_answer(checker_name, expected_part, user_part, question=question, multi_part=multi)
    except ValueError:
        return {
            'correct': False,
            'normalized_user': str(user_part or '').strip(),
            'normalized_correct': str(expected_part or '').strip(),
            'feedback': 'Could not check this part.',
        }


def _strip_number_field_units(user_s, question):
    """(text with every numeric field's unit dropped, refusal per field) for the pipe- or RS-separated fields."""
    sep = '\x1e' if '\x1e' in user_s else '|'
    parts = user_s.split(sep)
    if len(parts) > 40:
        return user_s, [None] * len(parts)
    multi = len(parts) > 1
    cleaned, refusals = [], []
    for part in parts:
        if ':' in part:
            cleaned.append(part)
            refusals.append(None)
            continue
        text, refusal = answer_units.strip_value_units(part, question=question, kind='number', multi=multi)
        cleaned.append(text)
        refusals.append(refusal)
    return sep.join(cleaned), refusals


@register_checker('number_fields')
def check_number_fields(correct_raw, user_answer, field_types=None, question=None):
    user_answer = _expand_vulgar_fractions(user_answer)
    expected_parts, sep = _split_number_field_payload(correct_raw)
    if not expected_parts or any(not part for part in expected_parts):
        raise ValueError('invalid_correct_answer')

    numeric_expected = _parse_number_fields(correct_raw)
    use_numeric = (
        numeric_expected is not None
        and _number_field_types_are_numeric(field_types, len(expected_parts))
    )
    if use_numeric:
        normalized_correct = _normalize_number_fields(correct_raw)
        n_total = len(numeric_expected)
        user_s = str(user_answer or '').strip()
        if not user_s:
            return {
                'correct': False,
                'normalized_user': '',
                'normalized_correct': normalized_correct,
                'feedback': 'Complete every answer field.',
                'score': 0,
                'score_total': n_total,
            }

        # a unit, %, currency symbol or thousands separator typed in a field is dropped field by field; a field whose
        # unit disagrees with the question is wrong with the unit message (never read as another unit)
        user_s, refusals = _strip_number_field_units(user_s, question)
        actual = _parse_number_fields(user_s)
        if actual is None or len(actual) != len(numeric_expected):
            refusal = next((r for r in refusals if r), None)
            return {
                'correct': False,
                'normalized_user': user_s,
                'normalized_correct': normalized_correct,
                'feedback': refusal or (
                    f'Enter a valid number, fraction, or ratio (a:b) in all {n_total} fields. '
                    'Use at most one slash per fraction.'
                ),
                'score': 0,
                'score_total': n_total,
                **({'unit_mismatch': True} if refusal else {}),
            }

        n_ok = sum(
            1
            for i, ((_, exp_val), (_, act_val)) in enumerate(zip(numeric_expected, actual))
            if exp_val == act_val and not refusals[i]
        )
        correct = n_ok == n_total
        refusal = next((r for r in refusals if r), None)
        return {
            'correct': correct,
            'normalized_user': _normalize_number_fields(user_s),
            'normalized_correct': normalized_correct,
            'feedback': 'Correct!' if correct else (refusal or 'Not quite. Check each field.'),
            'score': n_ok,
            'score_total': n_total,
            **({'unit_mismatch': True} if refusal else {}),
        }

    n_total = len(expected_parts)
    normalized_correct = sep.join(expected_parts)
    user_s = str(user_answer or '').strip()
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Complete every answer field.',
            'score': 0,
            'score_total': n_total,
        }

    if sep == '\x1e' and sep not in user_s:
        user_parts = [user_s]
    else:
        user_parts = [part.strip() for part in user_s.split(sep)]

    types = list(field_types or [])
    while len(types) < n_total:
        types.append(None)

    if len(user_parts) != n_total:
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': f'Complete all {n_total} parts.',
            'score': 0,
            'score_total': n_total,
        }

    part_results = [
        _check_one_number_field(types[i], expected_parts[i], user_parts[i], question=question, multi=n_total > 1)
        for i in range(n_total)
    ]
    n_ok = sum(1 for item in part_results if item.get('correct'))
    all_ok = n_ok == n_total
    refusal = next((item['feedback'] for item in part_results if item.get('unit_mismatch')), None)
    return {
        'correct': all_ok,
        'normalized_user': sep.join(
            str(item.get('normalized_user') or '') for item in part_results
        ),
        'normalized_correct': sep.join(
            str(item.get('normalized_correct') or expected_parts[i])
            for i, item in enumerate(part_results)
        ),
        'feedback': 'Correct!' if all_ok else (refusal or 'Not quite. Check each field.'),
        'score': n_ok,
        'score_total': n_total,
        'part_results': part_results,
        **({'unit_mismatch': True} if refusal else {}),
    }


def _parse_ratio_parts(value) -> tuple[int, int] | None:
    """Parse a ratio from a:b or a|b notation (positive integers only)."""
    s = _normalize_numeric_string(value).replace(' ', '')
    if '|' in s:
        parts = s.split('|', 1)
    elif ':' in s:
        parts = s.split(':', 1)
    else:
        return None
    if len(parts) != 2:
        return None
    a = _parse_number(parts[0])
    b = _parse_number(parts[1])
    if a is None or b is None:
        return None
    if a != a.to_integral_value() or b != b.to_integral_value():
        return None
    ai, bi = int(a), int(b)
    if ai <= 0 or bi <= 0:
        return None
    return ai, bi


def _normalize_ratio_parts(a: int, b: int) -> tuple[int, int]:
    g = math.gcd(a, b)
    return a // g, b // g


def _format_ratio(a: int, b: int) -> str:
    return f'{a}:{b}'


def _ratio_checker_result(correct: bool, user_parts: tuple[int, int], expected_parts: tuple[int, int]) -> dict:
    exp_n = _normalize_ratio_parts(*expected_parts)
    act_n = _normalize_ratio_parts(*user_parts)
    return {
        'correct': correct,
        'normalized_user': _format_ratio(*act_n),
        'normalized_correct': _format_ratio(*exp_n),
        'feedback': 'Correct!' if correct else 'Not quite. Check your ratio.',
    }


@register_checker('ratio')
def check_ratio(correct_raw, user_answer, form=None):
    """An equal ratio in any terms; with the 'simplified' form ("Simplify the ratio 45:55", "Give your answer in its
    simplest form") only the simplest one: 45:55 and 18:22 are equal to 9:11 but refused (whole-change review C3, fix
    pass 1a 2026-11-03)."""
    expected = _parse_ratio_parts(str(correct_raw or '').replace('|', ':'))
    if expected is None:
        raise ValueError('invalid_correct_answer')

    user_parts = _parse_ratio_parts(user_answer)
    if user_parts is None:
        return {
            'correct': False,
            'normalized_user': str(user_answer or '').strip(),
            'normalized_correct': _format_ratio(*_normalize_ratio_parts(*expected)),
            'feedback': 'Enter a ratio as a:b (e.g. 3:5).',
        }

    exp_n = _normalize_ratio_parts(*expected)
    act_n = _normalize_ratio_parts(*user_parts)
    if exp_n == act_n and form == FORM_SIMPLIFIED and math.gcd(*user_parts) > 1:
        return _wrong_form_result(_format_ratio(*user_parts), _format_ratio(*exp_n), 'ratio_not_simplest')
    return _ratio_checker_result(exp_n == act_n, user_parts, expected)


@register_checker('ratio_exact')
def check_ratio_exact(correct_raw, user_answer):
    expected = _parse_ratio_parts(str(correct_raw or ''))
    if expected is None:
        raise ValueError('invalid_correct_answer')

    user_parts = _parse_ratio_parts(user_answer)
    if user_parts is None:
        return {
            'correct': False,
            'normalized_user': str(user_answer or '').strip(),
            'normalized_correct': _format_ratio(*expected),
            'feedback': 'Enter a ratio as a:b (e.g. 8:12).',
        }

    return _ratio_checker_result(user_parts == expected, user_parts, expected)


def _parse_linear_equation(value) -> tuple[Decimal, Decimal] | None:
    """Parse y = mx + c (or variants without spaces / y =)."""
    s = str(value or '').strip().lower().replace(' ', '')
    s = s.replace('\u2212', '-').replace('\u2013', '-')
    s = re.sub(r'(?<=\d)[*×·](?=x)', '', s)          # 2*x or 2×x typed for 2x
    s = re.sub(r'^y=', '', s)
    if not s:
        return None
    m = re.match(r'^([+-]?\d*)x([+-]\d+(?:\.\d+)?)?$', s)
    if m:
        ms, cs = m.group(1), m.group(2)
        if ms in ('', '+'):
            m_val = Decimal(1)
        elif ms == '-':
            m_val = Decimal(-1)
        else:
            m_val = _parse_number(ms)
            if m_val is None:
                return None
        c_val = _parse_number(cs) if cs else Decimal(0)
        if c_val is None:
            return None
        return m_val, c_val
    c_only = _parse_number(s)
    if c_only is not None:
        return Decimal(0), c_only
    return _parse_linear_equation_terms(s)


def _parse_linear_equation_terms(s: str) -> tuple[Decimal, Decimal] | None:
    """Parse k, x, kx terms in any order (-3+2x, 2x-3); anything fancier is rejected."""
    s = s.replace('\u2212', '-').replace('−', '-')
    if not s or not re.fullmatch(r'[+\-0-9.x]+', s):
        return None
    terms = re.findall(r'[+-]?[^+-]+', s)
    if ''.join(terms) != s.lstrip('+') and ''.join(terms) != s:
        return None
    m_val = Decimal(0)
    c_val = Decimal(0)
    seen_x = seen_c = False
    for term in terms:
        body = term.lstrip('+')
        if body.endswith('x'):
            if seen_x:
                return None
            seen_x = True
            coef = body[:-1]
            if coef in ('', '+'):
                m_val += Decimal(1)
            elif coef == '-':
                m_val += Decimal(-1)
            else:
                v = _parse_number(coef)
                if v is None:
                    return None
                m_val += v
        else:
            if seen_c:
                return None
            seen_c = True
            v = _parse_number(body)
            if v is None:
                return None
            c_val += v
    return m_val, c_val


def _format_linear_equation(m: Decimal, c: Decimal) -> str:
    mi = int(m) if m == m.to_integral_value() else m
    ci = int(c) if c == c.to_integral_value() else c
    if m == 0:
        return f'y = {ci}'
    if m == 1:
        mx = 'x'
    elif m == -1:
        mx = '-x'
    else:
        mx = f'{mi}x'
    if c == 0:
        return f'y = {mx}'
    if c > 0:
        return f'y = {mx} + {ci}'
    return f'y = {mx} - {abs(int(c) if c == c.to_integral_value() else c)}'


def _parse_two_var_equation_correct(raw) -> tuple[str, str, int, int, int] | None:
    s = str(raw or '').strip()
    if not s.startswith('eq:'):
        return None
    parts = s[3:].split(':')
    if len(parts) != 4 or ',' not in parts[0]:
        return None
    var1, var2 = [v.strip().lower() for v in parts[0].split(',', 1)]
    if not var1 or not var2 or var1 == var2:
        return None
    coef1 = _parse_number(parts[1])
    coef2 = _parse_number(parts[2])
    total = _parse_number(parts[3])
    if coef1 is None or coef2 is None or total is None:
        return None
    if (
        coef1 != coef1.to_integral_value()
        or coef2 != coef2.to_integral_value()
        or total != total.to_integral_value()
    ):
        return None
    return var1, var2, int(coef1), int(coef2), int(total)


def _normalize_two_var_equation_text(value) -> str:
    s = str(value or '').strip().lower()
    s = s.replace('\u2212', '-').replace('−', '-')
    s = s.replace('\u00d7', '*').replace('×', '*')
    s = re.sub(r'\s+', '', s)
    s = s.replace('*', '')
    return s


def _side_coefs_two_var(side: str, var1: str, var2: str) -> tuple[int, int, int] | None:
    if not side:
        return 0, 0, 0
    side = side.replace('-', '+-')
    if side.startswith('+'):
        side = side[1:]
    coef1 = coef2 = const = 0
    for term in (part for part in side.split('+') if part):
        if term in (var1, f'+{var1}'):
            coef1 += 1
            continue
        if term == f'-{var1}':
            coef1 -= 1
            continue
        if term in (var2, f'+{var2}'):
            coef2 += 1
            continue
        if term == f'-{var2}':
            coef2 -= 1
            continue
        if term.endswith(var1) and len(term) > len(var1):
            num = term[:-len(var1)]
            if num in ('', '+'):
                coef1 += 1
            elif num == '-':
                coef1 -= 1
            else:
                val = _parse_number(num)
                if val is None or val != val.to_integral_value():
                    return None
                coef1 += int(val)
            continue
        if term.endswith(var2) and len(term) > len(var2):
            num = term[:-len(var2)]
            if num in ('', '+'):
                coef2 += 1
            elif num == '-':
                coef2 -= 1
            else:
                val = _parse_number(num)
                if val is None or val != val.to_integral_value():
                    return None
                coef2 += int(val)
            continue
        val = _parse_number(term)
        if val is None or val != val.to_integral_value():
            return None
        const += int(val)
    return coef1, coef2, const


def _parse_two_var_equation_user(value, var1: str, var2: str) -> tuple[int, int, int] | None:
    s = _normalize_two_var_equation_text(value)
    if not s or s.count('=') != 1:
        return None
    left, right = s.split('=', 1)
    left_vals = _side_coefs_two_var(left, var1, var2)
    right_vals = _side_coefs_two_var(right, var1, var2)
    if left_vals is None or right_vals is None:
        return None
    lc1, lc2, lconst = left_vals
    rc1, rc2, rconst = right_vals
    return lc1 - rc1, lc2 - rc2, rconst - lconst


def _canonical_two_var_form(coef1: int, coef2: int, total: int) -> tuple[int, int, int] | None:
    if coef1 == 0 and coef2 == 0:
        return None
    if total < 0:
        coef1, coef2, total = -coef1, -coef2, -total
    if coef1 < 0 or (coef1 == 0 and coef2 < 0):
        coef1, coef2, total = -coef1, -coef2, -total
    return coef1, coef2, total


def _format_two_var_equation(var1: str, var2: str, coef1: int, coef2: int, total: int) -> str:
    def term(coef: int, var: str) -> str:
        if coef == 0:
            return ''
        if coef == 1:
            return f'+{var}'
        if coef == -1:
            return f'-{var}'
        if coef > 0:
            return f'+{coef}{var}'
        return f'{coef}{var}'

    parts = [part for part in (term(coef1, var1), term(coef2, var2)) if part]
    if not parts:
        lhs = '0'
    else:
        lhs = parts[0]
        if lhs.startswith('+'):
            lhs = lhs[1:]
        for extra in parts[1:]:
            lhs += extra
    return f'{lhs}={total}'


@register_checker('two_var_equation')
def check_two_var_equation(correct_raw, user_answer):
    expected = _parse_two_var_equation_correct(correct_raw)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    var1, var2, exp_a, exp_b, exp_c = expected
    normalized_correct = _format_two_var_equation(var1, var2, exp_a, exp_b, exp_c)

    user_s = str(user_answer or '').strip()
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Write the equation using c and t.',
        }

    actual = _parse_two_var_equation_user(user_s, var1, var2)
    if actual is None:
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': (
                f'Use the form ac + bt = total with a, b, c as numbers '
                f'(e.g. {exp_a}{var1} + {exp_b}{var2} = {exp_c}).'
            ),
        }

    act_a, act_b, act_c = actual
    exp_canonical = _canonical_two_var_form(exp_a, exp_b, exp_c)
    act_canonical = _canonical_two_var_form(act_a, act_b, act_c)
    if exp_canonical is None or act_canonical is None:
        correct = False
    else:
        correct = act_canonical == exp_canonical
    if act_canonical is not None:
        act_a, act_b, act_c = act_canonical
    return {
        'correct': correct,
        'normalized_user': _format_two_var_equation(var1, var2, act_a, act_b, act_c),
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check the coefficients and total.',
    }


def linear_format_hint(correct_raw):
    """The answer-box example for a one-variable linear key.

    The example names the letter the key asks for ("k = 3 or just 3" under k=12, "x = 3" for the plain key 12) and a
    value other than the answer, so following it is never refused as the wrong letter and never hands over the key.
    """
    raw = str(correct_raw or '').strip()
    m = re.match(r'([A-Za-z])\s*=\s*(.+)$', raw)
    letter, value = (m.group(1), m.group(2).strip()) if m else ('x', raw)
    example = '7' if value == '3' else '3'
    return f'Enter the value (e.g. {letter} = {example} or just {example})'


def _parse_linear_solution(value):
    """Parse a one-variable linear solution such as x=3, t = -2, or plain 3."""
    raw = str(value or '').strip()
    if not raw:
        return None, None

    compact = raw.lower().replace(' ', '')
    compact = compact.replace('\u2212', '-').replace('−', '-')

    eq_match = re.fullmatch(r'([a-z])=(-?.+)', compact)
    if eq_match:
        var = eq_match.group(1)
        val = _parse_fraction_or_number(eq_match.group(2))
        if val is None:
            return None, None
        return var, val

    val = _parse_fraction_or_number(raw)
    if val is not None:
        return None, val
    return None, None


def _format_linear_solution(var: str | None, value: Decimal) -> str:
    formatted = _format_number(value)
    if var:
        return f'{var} = {formatted}'
    return formatted


_INEQUALITY_SIGN_ALIASES = {
    '>': '>',
    '<': '<',
    '=': '=',
    '>=': '>=',
    '<=': '<=',
    '≥': '>=',
    '≤': '<=',
    'gt': '>',
    'lt': '<',
    'ge': '>=',
    'le': '<=',
    '\\gt': '>',
    '\\lt': '<',
    '\\geq': '>=',
    '\\ge': '>=',
    '\\leq': '<=',
    '\\le': '<=',
}


def _normalize_inequality_sign(sign) -> str | None:
    s = str(sign or '').strip().replace('\u2212', '-').replace('−', '-')
    if not s:
        return None
    return _INEQUALITY_SIGN_ALIASES.get(s.lower(), _INEQUALITY_SIGN_ALIASES.get(s))


def _format_inequality_sign(sign: str) -> str:
    display = {
        '>=': '≥',
        '<=': '≤',
        '>': '>',
        '<': '<',
        '=': '=',
    }
    return display.get(sign, sign)


def _format_linear_inequality(var: str, sign: str, value: Decimal) -> str:
    return f'{var} {_format_inequality_sign(sign)} {_format_number(value)}'


def _parse_linear_inequality_raw(raw) -> tuple[str, str, Decimal] | None:
    s = str(raw or '').strip()
    if not s:
        return None
    parts = [part.strip() for part in s.split('|')]
    if len(parts) == 3 and all(parts):
        var = parts[0].lower()
        sign = _normalize_inequality_sign(parts[1])
        val = _parse_fraction_or_number(parts[2])
        if var and sign is not None and val is not None:
            return var, sign, val

    # Natural forms: "m < 40", "m≤40", "x >= 3"
    s = s.replace('−', '-').replace('\u2212', '-')
    s = s.replace('≤', '<=').replace('≥', '>=').replace('≦', '<=').replace('≧', '>=')
    s = re.sub(r'\s+', '', s.lower())
    m = re.fullmatch(r'([a-z])(<=|>=|<|>|=)(-?\d+(?:\.\d+)?(?:/\d+)?)', s)
    if not m:
        # Reversed form: 3 > x means x < 3.
        rev = re.fullmatch(r'(-?\d+(?:\.\d+)?(?:/\d+)?)(<=|>=|<|>|=)([a-z])', s)
        if not rev:
            return None
        flipped = {'<': '>', '>': '<', '<=': '>=', '>=': '<=', '=': '='}[rev.group(2)]
        sign = _normalize_inequality_sign(flipped)
        val = _parse_fraction_or_number(rev.group(1))
        if sign is None or val is None:
            return None
        return rev.group(3), sign, val
    sign = _normalize_inequality_sign(m.group(2))
    val = _parse_fraction_or_number(m.group(3))
    if sign is None or val is None:
        return None
    return m.group(1), sign, val


@register_checker('linear_inequality')
def check_linear_inequality(correct_raw, user_answer):
    expected = _parse_linear_inequality_raw(correct_raw)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    exp_var, exp_sign, exp_val = expected
    normalized_correct = _format_linear_inequality(exp_var, exp_sign, exp_val)

    user_s = str(user_answer or '').strip()
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter an inequality, e.g. m < 40.',
        }

    actual = _parse_linear_inequality_raw(user_s)
    if actual is None:
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': 'Enter an inequality, e.g. m < 40.',
        }

    act_var, act_sign, act_val = actual
    correct = act_var == exp_var and act_sign == exp_sign and act_val == exp_val
    return {
        'correct': correct,
        'normalized_user': _format_linear_inequality(act_var, act_sign, act_val),
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check the sign and value.',
    }


def _parse_compound_inequality_raw(raw) -> tuple[str, str, Decimal, str, Decimal] | None:
    s = str(raw or '').strip()
    if not s:
        return None
    parts = [part.strip() for part in s.split('|')]
    if len(parts) != 5 or not all(parts):
        return None
    var = parts[0].lower()
    left_sign = _normalize_inequality_sign(parts[1])
    left_val = _parse_fraction_or_number(parts[2])
    right_sign = _normalize_inequality_sign(parts[3])
    right_val = _parse_fraction_or_number(parts[4])
    if (
        not var
        or left_sign is None
        or left_val is None
        or right_sign is None
        or right_val is None
    ):
        return None
    return var, left_sign, left_val, right_sign, right_val


def _format_compound_inequality(
    var: str,
    left_sign: str,
    left_val: Decimal,
    right_sign: str,
    right_val: Decimal,
) -> str:
    return (
        f'{_format_number(left_val)} {_format_inequality_sign(left_sign)} '
        f'{var} {_format_inequality_sign(right_sign)} {_format_number(right_val)}'
    )


@register_checker('compound_inequality')
def check_compound_inequality(correct_raw, user_answer):
    expected = _parse_compound_inequality_raw(correct_raw)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    exp_var, exp_ls, exp_lv, exp_rs, exp_rv = expected
    normalized_correct = _format_compound_inequality(
        exp_var, exp_ls, exp_lv, exp_rs, exp_rv
    )

    user_s = str(user_answer or '').strip()
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Fill in both bounds and choose each sign.',
        }

    actual = _parse_compound_inequality_raw(user_s)
    if actual is None:
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': 'Fill in both bounds and choose each sign.',
        }

    act_var, act_ls, act_lv, act_rs, act_rv = actual
    correct = (
        act_var == exp_var
        and act_ls == exp_ls
        and act_lv == exp_lv
        and act_rs == exp_rs
        and act_rv == exp_rv
    )
    return {
        'correct': correct,
        'normalized_user': _format_compound_inequality(
            act_var, act_ls, act_lv, act_rs, act_rv
        ),
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check both bounds and signs.',
    }


def _formula_part_expr(text, subject=None):
    """(expression, problem) for one typed numerator or denominator.

    ``problem`` is None, or 'letter' when the pupil wrote "<letter> = ..." with the wrong letter on the left.
    """
    raw = str(text or '').strip()
    if '=' in raw:
        left = re.sub(r'\s+', '', raw.split('=', 1)[0]).lower()
        if not (subject and left == str(subject).strip().lower()):
            return None, 'letter'
    return _safe_sympify(_algebraic_prepare_for_sympy(raw)), None


def _formulas_equal(exp_num, exp_den, act_num, act_den) -> bool:
    """num/den against num/den as rational functions. cancel() only, so no unbounded simplify search."""
    try:
        diff = Add(exp_num / exp_den, -(act_num / act_den))
        if diff.has(sympy.zoo, sympy.nan, sympy.oo):
            return False
        return sympy.cancel(sympy.together(diff)) == 0
    except (TypeError, ValueError, ArithmeticError, AttributeError, PolynomialError, RecursionError):
        return False


@register_checker('formula_fraction')
def check_formula_fraction(correct_raw, user_answer, subject=None):
    """Check a formula written as numerator|denominator, e.g. x = (d-b)/(a-c).

    Any algebraically equivalent formula in the same letters is accepted ((b-d)/(c-a), (2p-2)/12 for
    (p-1)/6). Both sides go through _safe_sympify (character whitelist, 200 characters, size and exponent
    caps) and are compared with cancel(). ``subject`` (the stored problem's answer_subject) is the letter
    allowed on the left of an "=" the pupil may type.
    """
    s = str(correct_raw or '').strip()
    parts = [part.strip() for part in s.split('|')]
    if len(parts) != 2 or not all(parts):
        raise ValueError('invalid_correct_answer')

    exp_num_expr = _safe_sympify(_algebraic_prepare_for_sympy(parts[0]))
    exp_den_expr = _safe_sympify(_algebraic_prepare_for_sympy(parts[1]))
    if exp_num_expr is None or exp_den_expr is None:
        raise ValueError('invalid_correct_answer')

    exp_num = _format_algebraic_text(parts[0])
    exp_den = _format_algebraic_text(parts[1])
    normalized_correct = f'{exp_num}/{exp_den}'

    user_s = str(user_answer or '').strip()
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter the numerator and denominator.',
        }

    user_parts = [part.strip() for part in user_s.split('|')]
    if len(user_parts) != 2 or not user_parts[0] or not user_parts[1]:
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': 'Enter both the numerator and denominator.',
        }

    act_num = _format_algebraic_text(user_parts[0])
    act_den = _format_algebraic_text(user_parts[1])
    normalized_user = f'{act_num}/{act_den}'

    num_expr, num_problem = _formula_part_expr(user_parts[0], subject)
    den_expr, den_problem = _formula_part_expr(user_parts[1], subject)
    if 'letter' in (num_problem, den_problem):
        return {
            'correct': False,
            'normalized_user': normalized_user,
            'normalized_correct': normalized_correct,
            'feedback': (
                'Check the letter before the equals sign, '
                'or type only the top and bottom of the fraction.'
            ),
            'wrong_letter': True,
        }

    if act_num == exp_num and act_den == exp_den:
        correct = True
    elif num_expr is None or den_expr is None:
        return {
            'correct': False,
            'normalized_user': normalized_user,
            'normalized_correct': normalized_correct,
            'feedback': 'Use only letters, numbers, brackets and maths signs on the top and bottom.',
        }
    elif not _within_sympy_caps(Mul(num_expr, Pow(den_expr, -1, evaluate=False), evaluate=False)):
        # Each part can pass the caps alone; cancel() on two large parts together is the slow case.
        correct = False
    else:
        correct = _formulas_equal(exp_num_expr, exp_den_expr, num_expr, den_expr)
    return {
        'correct': correct,
        'normalized_user': normalized_user,
        'normalized_correct': normalized_correct,
        'feedback': (
            'Correct!'
            if correct
            else 'Not quite. Check the numerator and denominator.'
        ),
    }


@register_checker('number_line')
def check_number_line(correct_raw, user_answer):
    """Same raw format as compound_inequality; feedback tuned for the number-line UI."""
    result = check_compound_inequality(correct_raw, user_answer)
    user_s = str(user_answer or '').strip()
    if not user_s:
        result['feedback'] = 'Set both endpoints on the number line.'
    elif not result.get('correct'):
        if 'Fill in' in (result.get('feedback') or ''):
            result['feedback'] = (
                'Set both endpoints and choose open or closed circles.'
            )
        else:
            result['feedback'] = (
                'Not quite. Check the endpoints and whether each circle '
                'is open or closed.'
            )
    return result


def _parse_linear_correct_raw(correct_raw) -> tuple[str, Decimal]:
    var, val = _parse_linear_solution(correct_raw)
    if val is None:
        raise ValueError('invalid_correct_answer')
    return (var or 'x'), val


@register_checker('linear')
def check_linear(correct_raw, user_answer):
    """Check a single-variable linear equation solution (e.g. x = 3)."""
    exp_var, exp_val = _parse_linear_correct_raw(correct_raw)
    normalized_correct = _format_linear_solution(exp_var, exp_val)

    user_var, user_val = _parse_linear_solution(user_answer)
    if user_val is None:
        return {
            'correct': False,
            'normalized_user': str(user_answer or '').strip(),
            'normalized_correct': normalized_correct,
            'feedback': 'Enter the value (e.g. x = 3 or just 3).',
        }

    key_letter, _ = _parse_linear_solution(correct_raw)
    if key_letter and user_var and user_var != key_letter:
        # The key names its letter (w = 12) and the pupil named a different one (y = 12).
        return {
            'correct': False,
            'normalized_user': _format_linear_solution(user_var, user_val),
            'normalized_correct': normalized_correct,
            'feedback': f'Check the letter. This question asks you to find {key_letter}.',
            'wrong_letter': True,
        }

    display_var = user_var or exp_var
    normalized_user = _format_linear_solution(display_var, user_val)
    correct = user_val == exp_val
    return {
        'correct': correct,
        'normalized_user': normalized_user,
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check your value.',
    }


def _split_quadratic_roots_raw(raw) -> list[str] | None:
    s = str(raw or '').strip()
    if not s:
        return None
    if s.startswith('{') and s.endswith('}'):
        s = s[1:-1].strip()
    s = re.sub(r'\s+or\s+', ',', s, flags=re.IGNORECASE)
    s = re.sub(r'\s+and\s+', ',', s, flags=re.IGNORECASE)
    sep = '|' if '|' in s and ',' not in s else ','
    parts = [part.strip() for part in s.split(sep)]
    parts = [part for part in parts if part]
    if not parts:
        return None
    return parts


def _strip_root_prefix(part: str) -> str:
    return re.sub(r'^[a-z]\s*=\s*', '', part.strip(), flags=re.IGNORECASE)


def _normalize_quadratic_root_expr(value) -> str:
    s = str(value or '').strip()
    s = s.replace('\u221a', '√').replace('−', '-').replace('\u2212', '-')
    s = re.sub(r'(?i)sqrt\((\d+(?:\.\d+)?)\)', r'sqrt(\1)', s)
    s = re.sub(r'(\d+)√(\d+(?:\.\d+)?)', r'\1*sqrt(\2)', s)
    s = re.sub(r'√(\d+(?:\.\d+)?)', r'sqrt(\1)', s)
    return s


def _expand_quadratic_root_pm(parts: list[str]) -> list[str]:
    expanded: list[str] = []
    for part in parts:
        if '±' not in part and '\u00b1' not in part:
            expanded.append(part)
            continue
        plus = part.replace('±', '+').replace('\u00b1', '+')
        minus = part.replace('±', '-').replace('\u00b1', '-')
        expanded.extend([plus, minus])
    return expanded


def _root_to_sympy(value):
    s = _strip_root_prefix(str(value or '').strip())
    if not s:
        return None

    num = _parse_fraction_or_number(s)
    if num is not None:
        return nsimplify(num)

    normalized = _normalize_quadratic_root_expr(s).replace('^', '**')
    try:
        parsed = _safe_sympify(normalized)
        if parsed is None:
            return None
        return nsimplify(parsed)
    except (TypeError, ValueError, AttributeError, SyntaxError):
        return None


def _sympy_roots_equal(left, right) -> bool:
    try:
        return bool(nsimplify(left - right) == 0)
    except (TypeError, ValueError, AttributeError):
        return False


def _sort_sympy_roots(roots):
    def sort_key(expr):
        try:
            if expr.is_real:
                return (0, float(expr.evalf()))
        except (TypeError, ValueError):
            pass
        return (1, str(expr))

    return sorted(roots, key=sort_key)


def _format_quadratic_root(expr) -> str:
    if hasattr(expr, 'is_Rational') and expr.is_Rational:
        if expr.q == 1:
            return str(int(expr.p))
        return f'{int(expr.p)}/{int(expr.q)}'
    if hasattr(expr, 'is_Integer') and expr.is_Integer:
        return str(int(expr))
    try:
        val = _parse_fraction_or_number(str(expr))
        if val is not None:
            return _format_number(val)
    except (TypeError, ValueError):
        pass
    return str(expr)


def _format_quadratic_root_set(roots) -> str:
    ordered = _sort_sympy_roots(roots)
    return ','.join(_format_quadratic_root(root) for root in ordered)


@register_checker('quadratic_roots')
def check_quadratic_roots(correct_raw, user_answer):
    """Compare quadratic roots as an order-independent set (via SymPy)."""
    expected_parts = _split_quadratic_roots_raw(correct_raw)
    if expected_parts is None:
        raise ValueError('invalid_correct_answer')

    expected = [_root_to_sympy(part) for part in expected_parts]
    if any(root is None for root in expected):
        raise ValueError('invalid_correct_answer')

    normalized_correct = _format_quadratic_root_set(expected)

    user_s = str(user_answer or '').strip()
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter the roots.',
        }

    actual_parts = _split_quadratic_roots_raw(user_s)
    if actual_parts is None:
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': 'Enter each root (e.g. 3 and -2).',
        }

    actual_parts = _expand_quadratic_root_pm(actual_parts)

    actual = [_root_to_sympy(part) for part in actual_parts]
    if any(root is None for root in actual):
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': 'Enter valid roots (e.g. 3 and -2).',
        }

    if len(actual) != len(expected):
        if len(expected) == 4:
            count_msg = 'Not quite. Hint: this problem has four solutions!'
        else:
            count_msg = f'Enter {len(expected)} roots.'
        return {
            'correct': False,
            'normalized_user': _format_quadratic_root_set(actual),
            'normalized_correct': normalized_correct,
            'feedback': count_msg,
        }

    exp_sorted = _sort_sympy_roots(expected)
    act_sorted = _sort_sympy_roots(actual)
    correct = all(
        _sympy_roots_equal(exp, act)
        for exp, act in zip(exp_sorted, act_sorted)
    )
    if correct:
        wrong_feedback = 'Correct!'
    elif len(expected) == 4:
        wrong_feedback = 'Not quite. Hint: this problem has four solutions!'
    elif len(expected) == 2:
        wrong_feedback = 'Not quite. Check both roots.'
    else:
        wrong_feedback = 'Not quite. Check your roots.'
    return {
        'correct': correct,
        'normalized_user': _format_quadratic_root_set(actual),
        'normalized_correct': normalized_correct,
        'feedback': wrong_feedback,
    }


_VECTOR_PMATRIX_RE = re.compile(
    r'\\begin\{pmatrix\}\s*([^\\]+?)\s*(?:\\\\|\\)\s*([^\\]+?)\s*\\end\{pmatrix\}',
    re.IGNORECASE | re.DOTALL,
)
_VECTOR_DP_SUFFIX_RE = re.compile(r'\|dp:(\d+)$')


def _split_vector_correct_raw(raw) -> tuple[str, int | None]:
    s = str(raw or '').strip()
    match = _VECTOR_DP_SUFFIX_RE.search(s)
    if not match:
        return s, None
    required_dp = int(match.group(1))
    return s[:match.start()], required_dp


def _extract_vector_component_texts(raw) -> tuple[str, str] | None:
    s = str(raw or '').strip()
    if not s:
        return None

    match = _VECTOR_PMATRIX_RE.search(s)
    if match:
        return match.group(1).strip(), match.group(2).strip()

    bracket = re.search(r'[\[(]\s*([^,\];|]+)\s*[,;|]\s*([^)\]]+)\s*[\])]', s)
    if bracket:
        return bracket.group(1).strip(), bracket.group(2).strip()

    if '|' in s:
        left, right = s.split('|', 1)
        return left.strip(), right.strip()

    for sep in (',', ';'):
        if sep in s:
            parts = [part.strip() for part in s.split(sep)]
            if len(parts) == 2:
                return parts[0], parts[1]

    return None


def _infer_decimal_places_from_text(text: str) -> int | None:
    s = _normalize_numeric_string(text)
    if not s or '/' in s:
        return None
    if '.' not in s:
        return 0
    return len(s.split('.', 1)[1])


def _round_decimal(value: Decimal, dp: int) -> Decimal:
    if dp <= 0:
        return value.quantize(Decimal('1'), rounding=ROUND_HALF_UP)
    quant = Decimal('1').scaleb(-dp)
    return value.quantize(quant, rounding=ROUND_HALF_UP)


def _vector_component_matches(
    expected: Decimal,
    actual: Decimal,
    user_text: str | None,
    *,
    required_dp: int | None,
) -> bool:
    if expected == actual:
        return True
    if required_dp is not None:
        return (
            _round_decimal(expected, required_dp)
            == _round_decimal(actual, required_dp)
        )
    if user_text is None:
        return False
    dp = _infer_decimal_places_from_text(user_text)
    if dp is None:
        return expected == actual
    if dp == 0:
        return expected == actual
    return _round_decimal(expected, dp) == actual


_VECTOR_NAMED_COMPONENTS_RE = re.compile(
    r'\s*([xy])\s*=\s*([^,;=xy]+?)\s*(?:[,;]|\band\b)?\s*([xy])\s*=\s*([^,;=xy]+?)\s*', re.I)


# A column vector is never long; the bracket pattern below backtracks badly on long runs of spaces
# ('(' + 2,000 spaces took 36 s), so longer text is refused before any pattern runs.
MAX_VECTOR_INPUT_LEN = 200


def _parse_vector_pair(raw) -> tuple[Decimal, Decimal] | None:
    """Parse column-vector components (top, bottom) from raw or user text."""
    s, _ = _split_vector_correct_raw(raw)
    if not s or len(s) > MAX_VECTOR_INPUT_LEN:
        return None

    m = _VECTOR_PMATRIX_RE.search(s)
    if m:
        top = _parse_fraction_or_number(m.group(1).strip())
        bottom = _parse_fraction_or_number(m.group(2).strip())
        if top is not None and bottom is not None:
            return top, bottom

    bracket = re.search(r'[\[(]\s*([^,\];|]+)\s*[,;|]\s*([^)\]]+)\s*[\])]', s)
    if bracket:
        top = _parse_fraction_or_number(bracket.group(1).strip())
        bottom = _parse_fraction_or_number(bracket.group(2).strip())
        if top is not None and bottom is not None:
            return top, bottom

    if '|' in s:
        left, right = s.split('|', 1)
        top = _parse_fraction_or_number(left.strip())
        bottom = _parse_fraction_or_number(right.strip())
        if top is not None and bottom is not None:
            return top, bottom

    named = _VECTOR_NAMED_COMPONENTS_RE.fullmatch(s)          # x = 3, y = -4 (either order)
    if named and named.group(1).lower() != named.group(3).lower():
        values = {named.group(1).lower(): named.group(2), named.group(3).lower(): named.group(4)}
        top = _parse_fraction_or_number(values['x'].strip())
        bottom = _parse_fraction_or_number(values['y'].strip())
        if top is not None and bottom is not None:
            return top, bottom

    for sep in (',', ';'):
        if sep in s:
            parts = [part.strip() for part in s.split(sep)]
            if len(parts) == 2:
                top = _parse_fraction_or_number(parts[0])
                bottom = _parse_fraction_or_number(parts[1])
                if top is not None and bottom is not None:
                    return top, bottom

    spaced = re.search(r'[\[(]\s*(\S+)\s+(\S+)\s*[\])]', s)    # (3 -4)
    parts = list(spaced.groups()) if spaced else s.split()      # or just 3 -4
    if len(parts) == 2:
        top = _parse_fraction_or_number(parts[0])
        bottom = _parse_fraction_or_number(parts[1])
        if top is not None and bottom is not None:
            return top, bottom

    return None


def _format_vector_pair(top: Decimal, bottom: Decimal) -> str:
    return f'({_format_number(top)}, {_format_number(bottom)})'


def _parse_two_vectors_raw(raw) -> tuple[tuple[Decimal, Decimal], tuple[Decimal, Decimal]] | None:
    s, _ = _split_vector_correct_raw(raw)
    if not s:
        return None
    parts = [part.strip() for part in s.split('|')]
    if len(parts) != 4 or any(not part for part in parts):
        return None
    nums = [_parse_fraction_or_number(part) for part in parts]
    if any(num is None for num in nums):
        return None
    return (nums[0], nums[1]), (nums[2], nums[3])


def _format_two_vectors(
    x: tuple[Decimal, Decimal],
    y: tuple[Decimal, Decimal],
    labels: tuple[str, str] = ('x', 'y'),
) -> str:
    return (
        f'{labels[0]}={_format_vector_pair(*x)}, '
        f'{labels[1]}={_format_vector_pair(*y)}'
    )


@register_checker('vector_pair')
def check_vector_pair(correct_raw, user_answer):
    raw_correct, required_dp = _split_vector_correct_raw(correct_raw)
    expected = _parse_two_vectors_raw(raw_correct)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    exp_x, exp_y = expected
    normalized_correct = _format_two_vectors(exp_x, exp_y)

    user_s = str(user_answer or '').strip()
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter both vectors x and y.',
        }

    actual = _parse_two_vectors_raw(user_s)
    if actual is None:
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': 'Enter both components of each vector.',
        }

    act_x, act_y = actual
    component_texts = _extract_vector_component_texts(user_s)
    if component_texts and '|' in user_s and user_s.count('|') >= 3:
        texts = [part.strip() for part in user_s.split('|')[:4]]
    else:
        texts = [None, None, None, None]

    checks = (
        (exp_x[0], act_x[0], texts[0]),
        (exp_x[1], act_x[1], texts[1]),
        (exp_y[0], act_y[0], texts[2]),
        (exp_y[1], act_y[1], texts[3]),
    )
    correct = all(
        _vector_component_matches(exp, act, text, required_dp=required_dp)
        for exp, act, text in checks
    )
    return {
        'correct': correct,
        'normalized_user': _format_two_vectors(act_x, act_y),
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check both vectors.',
    }


@register_checker('vector')
def check_vector(correct_raw, user_answer):
    """Check a 2D column vector (top, bottom components)."""
    raw_correct, required_dp = _split_vector_correct_raw(correct_raw)
    expected = _parse_vector_pair(raw_correct)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    exp_top, exp_bottom = expected
    normalized_correct = _format_vector_pair(exp_top, exp_bottom)

    user_s = str(user_answer or '').strip()
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter the vector (e.g. (3, 4)).',
        }

    actual = _parse_vector_pair(user_s)
    if actual is None:
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': 'Enter both components (e.g. (3, 4) or 3, 4).',
        }

    act_top, act_bottom = actual
    component_texts = _extract_vector_component_texts(user_s)
    top_text = component_texts[0] if component_texts else None
    bottom_text = component_texts[1] if component_texts else None
    correct = (
        _vector_component_matches(
            exp_top, act_top, top_text, required_dp=required_dp
        )
        and _vector_component_matches(
            exp_bottom, act_bottom, bottom_text, required_dp=required_dp
        )
    )
    return {
        'correct': correct,
        'normalized_user': _format_vector_pair(act_top, act_bottom),
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check both components.',
    }


@register_checker('linear_equation')
def check_linear_equation(correct_raw, user_answer):
    s = str(correct_raw or '').strip()
    if '|' in s:
        m_s, c_s = s.split('|', 1)
    elif ':' in s:
        m_s, c_s = s.split(':', 1)
    else:
        raise ValueError('invalid_correct_answer')
    exp_m = _parse_number(m_s)
    exp_c = _parse_number(c_s)
    if exp_m is None or exp_c is None:
        raise ValueError('invalid_correct_answer')

    actual = _parse_linear_equation(user_answer)
    if actual is None:
        return {
            'correct': False,
            'normalized_user': str(user_answer or '').strip(),
            'normalized_correct': _format_linear_equation(exp_m, exp_c),
            'feedback': 'Enter the equation as y = mx + c (e.g. y = 2x + 3).',
        }
    act_m, act_c = actual
    correct = act_m == exp_m and act_c == exp_c
    return {
        'correct': correct,
        'normalized_user': _format_linear_equation(act_m, act_c),
        'normalized_correct': _format_linear_equation(exp_m, exp_c),
        'feedback': 'Correct!' if correct else 'Not quite. Check your gradient and y-intercept.',
    }


_KEYWORD_ALIASES = {
    'positive': ('positive', 'positive correlation'),
    'negative': ('negative', 'negative correlation'),
    'none': ('none', 'no correlation', 'no'),
    'yes': ('yes', 'right-angled', 'right angled'),
    'no': ('no', 'not right-angled', 'not right angled'),
    'both': ('both', 'both triangles', '1 and 2', 'triangles 1 and 2', '1 & 2'),
    'neither': ('neither', 'none', 'no triangle', 'not right angled', 'not right-angled'),
    '1': ('1', 'triangle 1', 'one', 'first'),
    '2': ('2', 'triangle 2', 'two', 'second'),
    'float': ('float', 'floats'),
    'sink': ('sink', 'sinks'),
    'reflection': ('reflection', 'reflect', 'reflected', 'reflecting'),
    'rotation': ('rotation', 'rotate', 'rotated', 'rotating'),
    'translation': ('translation', 'translate', 'translated', 'translating'),
    'enlargement': ('enlargement', 'enlarge', 'enlarged', 'enlarging'),
    'object b': ('object b', 'b'),
    'material y': ('material y', 'y'),
    'stone b': ('stone b', 'b'),
    'ne': ('ne', 'north-east', 'north east', 'ne (between north and east)'),
    'se': ('se', 'south-east', 'south east', 'se (between east and south)'),
    'sw': ('sw', 'south-west', 'south west', 'sw (between south and west)'),
    'nw': ('nw', 'north-west', 'north west', 'nw (between west and north)'),
    'lossy': ('lossy',),
    'lossless': ('lossless',),
    'doubles': (
        'doubles',
        'double',
        'doubles the file size',
        'double the file size',
        'twice',
        'twice as large',
        '2 times',
        'x2',
    ),
    'origin': (
        'origin',
        'the origin',
        '(0,0)',
        '(0, 0)',
        '0,0',
        '0, 0',
        'only the origin',
    ),
    'centre of rotation': (
        'centre of rotation',
        'center of rotation',
        'the centre of rotation',
        'the center of rotation',
        'centre',
        'center',
    ),
    'ram': ('ram', 'random access memory'),
    'ssd': ('ssd', 'solid state', 'solid state drive'),
    'input': ('input',),
    'output': ('output',),
    'application': ('application', 'application software'),
    'phishing': ('phishing',),
    'fdw': ('fdw',),
    'copyright': ('copyright', 'copyright designs and patents act'),
    'computer misuse act': ('computer misuse act', 'computer misuse act 1990', 'cma'),
    'shoulder surfing': ('shoulder surfing', 'shoulder-surfing', 'observation'),
    '2fa': ('2fa', 'two factor', 'two-factor', 'two factor authentication'),
    'privacy': ('privacy', 'privacy screen', 'shield', 'shield keyboard'),
    'convenient': ('convenient', 'convenience', 'easy'),
    'fingerprint': ('fingerprint', 'biometric', 'stolen'),
    'full': ('full', 'full backup'),
    'incremental': ('incremental', 'incremental backup', 'changes'),
}


def _normalize_keyword(value) -> str:
    return re.sub(r'\s+', ' ', str(value or '').strip().lower())


def _normalize_text(value) -> str:
    s = str(value or '').strip().lower()
    s = re.sub(r'[^\w\s]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def _text_contains_keyword(text: str, keyword: str) -> bool:
    for variant in text_keyword_aliases(keyword):
        kw = _normalize_text(variant)
        if not kw:
            continue
        if ' ' in kw:
            if kw in text:
                return True
            continue
        if re.search(
            r'(?<!\w)' + re.escape(kw) + r'(?:s|es|ed|ing|ies|tion|ions|ity|ities)?(?!\w)',
            text,
        ):
            return True
        if len(kw) >= 5 and kw in text:
            return True
    return False


@register_checker('sql')
def check_sql(correct_raw, user_answer):
    """Compare GCSE SQL queries by token sequence; allow partial credit when close."""
    correct = str(correct_raw or '').strip()
    if not correct:
        raise ValueError('invalid_correct_answer')
    user = str(user_answer or '').strip()
    exp_display = normalize_sql_query(correct)
    if not user:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': exp_display,
            'feedback': 'Write your SQL query.',
        }
    ok = compare_sql_queries(correct, user)
    act_display = normalize_sql_query(user)
    scoring = score_sql_queries(correct, user)
    score = int(scoring['score'])
    score_total = int(scoring['score_total'])
    result = {
        'correct': ok,
        'normalized_user': act_display,
        'normalized_correct': exp_display,
        'score': score,
        'score_total': score_total,
    }
    if ok:
        result['feedback'] = 'Correct!'
    elif sql_partial_credit_threshold(score, score_total):
        result['feedback'] = f'{score}/{score_total} parts correct.'
    else:
        result['feedback'] = (
            'Not quite — check your SQL syntax, clauses, and column names match the question.'
        )
    return result


def _normalize_python_stdout(value) -> str:
    return str(value or '').replace('\r\n', '\n').replace('\r', '\n').strip()


_INTERNAL_PYTHON_ERROR_MARKERS = (
    '_pyodide',
    'pyodide',
    'python311.zip',
    '/lib/python',
    '<exec>',
    '<setup>',
    '_base.py',
    'eval_code',
)


def _sanitize_python_student_error(raw) -> str:
    """Strip Pyodide/runtime paths; keep only student-code traceback lines."""
    text = str(raw or '').strip()
    if not text:
        return 'Your code raised an error.'
    lines = []
    for line in text.splitlines():
        lower = line.lower()
        if 'traceback (most recent call last)' in lower:
            continue
        if any(marker in lower for marker in _INTERNAL_PYTHON_ERROR_MARKERS):
            continue
        stripped = line.lstrip()
        if stripped.startswith('File "') and '<student>' not in line and 'your code' not in lower:
            continue
        if stripped.startswith('File ') and '<student>' not in line and 'your code' not in lower:
            continue
        line = line.replace('"<student>"', 'your code').replace('<student>', 'your code')
        lines.append(line)
    cleaned = '\n'.join(lines).strip()
    if not cleaned:
        return 'Your code raised an error.'
    return cleaned


def _python_run_validate_stdout(validate_key, stdout) -> tuple[bool, str]:
    """Flexible stdout checks for open-ended python_run tasks."""
    key = str(validate_key or '').strip()
    text = _normalize_python_stdout(stdout)
    if key == 'variables_triple':
        parts = text.split()
        if len(parts) != 3:
            return False, (
                'Print exactly three values on one line: '
                'name (text), age (integer), height (number).'
            )
        name, age_s, height_s = parts
        if not name or name.replace('_', '').isdigit():
            return False, 'The first value should be a name (text), not a number.'
        try:
            age = int(age_s)
        except ValueError:
            return False, 'The second value should be an integer age.'
        if '.' in age_s:
            return False, 'The second value should be an integer age.'
        try:
            height = float(height_s)
        except ValueError:
            return False, 'The third value should be a height (decimal number).'
        if age < 0 or age > 130:
            return False, 'Choose a sensible integer age.'
        if height <= 0 or height > 250:
            return False, 'Choose a sensible height.'
        return True, ''
    return False, 'Could not validate your output.'


def _python_run_check_result(correct_raw, user_answer, *, correct, feedback):
    return {
        'correct': correct,
        'feedback': feedback,
        'normalized_correct': str(correct_raw or '').strip(),
        'normalized_user': str(user_answer or '').strip(),
    }


@register_checker('python_run')
def check_python_run(correct_raw, user_answer):
    """Compare client-side Pyodide stdout captures against expected fixtures."""
    correct_s = str(correct_raw or '').strip()
    if not correct_s:
        raise ValueError('invalid_correct_answer')
    user_s = str(user_answer or '').strip()
    if not user_s:
        return _python_run_check_result(
            correct_raw,
            user_answer,
            correct=False,
            feedback='Write your Python code first.',
        )
    try:
        expected = json.loads(correct_s)
        actual = json.loads(user_s)
    except json.JSONDecodeError:
        return _python_run_check_result(
            correct_raw,
            user_answer,
            correct=False,
            feedback='Could not read your program output — try Check again.',
        )
    if not isinstance(expected, list) or not isinstance(actual, list):
        return _python_run_check_result(
            correct_raw,
            user_answer,
            correct=False,
            feedback='Could not read your program output — try Check again.',
        )
    if len(actual) != len(expected):
        return _python_run_check_result(
            correct_raw,
            user_answer,
            correct=False,
            feedback=(
                f'Expected {len(expected)} test run(s), got {len(actual)}.'
            ),
        )
    for idx, (exp_item, act_item) in enumerate(zip(expected, actual), start=1):
        if not isinstance(exp_item, dict) or not isinstance(act_item, dict):
            return _python_run_check_result(
                correct_raw,
                user_answer,
                correct=False,
                feedback=f'Test {idx} output was invalid.',
            )
        err = act_item.get('error')
        if err:
            safe_err = _sanitize_python_student_error(err)
            return _python_run_check_result(
                correct_raw,
                user_answer,
                correct=False,
                feedback=f'Test {idx} raised an error:\n{safe_err}',
            )
        exp_min = exp_item.get('min_inputs')
        if exp_min is not None:
            try:
                required = int(exp_min)
            except (TypeError, ValueError):
                required = None
            if required is not None and required > 0:
                try:
                    actual_calls = int(act_item.get('input_calls', 0))
                except (TypeError, ValueError):
                    actual_calls = 0
                if actual_calls < required:
                    return _python_run_check_result(
                        correct_raw,
                        user_answer,
                        correct=False,
                        feedback=(
                            f'Test {idx}: your code must call input() '
                            f'at least {required} time(s) '
                            f'(got {actual_calls}).'
                        ),
                    )
        exp_validate = exp_item.get('validate')
        if exp_validate:
            act_out = _normalize_python_stdout(act_item.get('stdout'))
            ok, hint = _python_run_validate_stdout(exp_validate, act_out)
            if not ok:
                return _python_run_check_result(
                    correct_raw,
                    user_answer,
                    correct=False,
                    feedback=f'Test {idx}: {hint}',
                )
            continue
        exp_out = _normalize_python_stdout(exp_item.get('stdout'))
        act_out = _normalize_python_stdout(act_item.get('stdout'))
        if act_out != exp_out:
            return _python_run_check_result(
                correct_raw,
                user_answer,
                correct=False,
                feedback=(
                    f'Test {idx} output did not match '
                    '(check input(), int(), and print()).'
                ),
            )
    return _python_run_check_result(
        correct_raw,
        user_answer,
        correct=True,
        feedback='Correct!',
    )


@register_checker('text')
def check_text(correct_raw, user_answer):
    raw_s = str(correct_raw or '').strip()
    required = None
    if '@' in raw_s:
        head, rest = raw_s.split('@', 1)
        if head.isdigit():
            required = int(head)
            raw_s = rest
    keywords = [
        k.strip().lower()
        for k in raw_s.split('|')
        if k.strip()
    ]
    if not keywords:
        raise ValueError('invalid_correct_answer')
    if required is None:
        required = len(keywords)
    pick_any = required < len(keywords)
    user = _normalize_text(user_answer)
    if not user:
        return {
            'correct': False,
            'confidence': 'low',
            'score': 0,
            'score_total': required,
            'normalized_user': '',
            'normalized_correct': raw_s if '@' not in str(correct_raw or '') else '|'.join(keywords),
            'feedback': 'Enter an answer.',
        }
    matched = [kw for kw in keywords if _text_contains_keyword(user, kw)]
    match_count = len(matched)
    if pick_any:
        score = min(match_count, required)
        ok = match_count >= required
        total = required
    else:
        score = match_count
        ok = match_count == required
        total = required
    if ok:
        feedback = 'Correct!'
        confidence = 'high'
    elif score == 0:
        if pick_any:
            feedback = f'Not quite — mention {required} key ideas from the model answer.'
        else:
            feedback = f'Not quite — mention the key ideas ({total} needed).'
        confidence = 'low'
    else:
        feedback = f'{score}/{total} key ideas found.'
        confidence = 'medium'
    missing = [kw for kw in keywords if kw not in matched]
    result = {
        'correct': ok,
        'confidence': confidence,
        'score': score,
        'score_total': total,
        'normalized_user': user,
        'normalized_correct': '|'.join(keywords),
        'feedback': feedback,
    }
    if missing and not pick_any:
        result['missing_keywords'] = missing
        result['missing_keyword_labels'] = text_keyword_labels(missing)
    elif pick_any and not ok:
        result['acceptable_keywords'] = keywords
        result['acceptable_keyword_labels'] = text_keyword_labels(keywords)
    if matched:
        result['matched_keywords'] = matched
    return result


@register_checker('mcq')
def check_mcq(correct_raw, user_answer):
    """Check a single-letter MCQ choice (A, B, C, …)."""
    correct = str(correct_raw or '').strip().upper()[:1]
    if not correct or correct not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
        raise ValueError('invalid_correct_answer')
    user = str(user_answer or '').strip().upper()[:1]
    if not user:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': correct,
            'feedback': 'Choose an option.',
        }
    ok = user == correct
    return {
        'correct': ok,
        'normalized_user': user,
        'normalized_correct': correct,
        'feedback': 'Correct!' if ok else 'Not quite. Try another option.',
    }


_LETTER_FILLER = frozenset({
    'vector', 'the', 'is', 'are', 'has', 'have', 'it', 'its', 'length', 'magnitude', 'longer', 'larger', 'bigger',
    'greater', 'option', 'answer', 'i', 'think', 'because', 'size', 'bigger', 'higher', 'more',
})


def _single_letter_answer(key: str, user: str) -> bool:
    """A key that is one letter (vector a, vector b) must not be matched inside other words: 'b is larger' is not
    an answer of 'a'. The letter must be the only letter named, ignoring filler such as 'vector' and 'is longer'."""
    text = re.sub(r'[^a-z0-9 ]', ' ', user.lower())
    text = text.split(' than ')[0]                                  # 'b is larger than a' is about b
    text = re.sub(r'\ba (?=(?:greater|larger|longer|bigger|higher|bigger)\b)', '', text)
    tokens = [t for t in text.split() if t not in _LETTER_FILLER]
    return {t for t in tokens if len(t) == 1 and t.isalpha()} == {key}


@register_checker('keyword')
def check_keyword(correct_raw, user_answer):
    correct_key = _normalize_keyword(correct_raw)
    legacy = _KEYWORD_ALIASES.get(correct_key, ())
    aliases = set(text_keyword_aliases(correct_key)) | set(legacy) | {correct_key}
    user = _normalize_keyword(user_answer)
    if not user:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': correct_key,
            'feedback': 'Enter an answer.',
        }
    if len(correct_key) == 1 and correct_key.isalpha():
        ok = _single_letter_answer(correct_key, user)
    elif correct_key in ('yes', 'no') and user in ('y', 'n'):
        ok = user == correct_key[0]         # a lone y or n answers a yes/no question; never matched inside words
    else:
        ok = any(alias in user or user == alias for alias in aliases)
    return {
        'correct': ok,
        'normalized_user': user,
        'normalized_correct': correct_key,
        'feedback': 'Correct!' if ok else 'Not quite. Check your wording.',
    }


def _parse_number_pair(raw) -> tuple[Decimal, Decimal] | None:
    s = str(raw or '').strip()
    if '|' not in s:
        return None
    left, right = s.split('|', 1)
    a = _parse_number(left)
    b = _parse_number(right)
    if a is None or b is None:
        return None
    return a, b


def _format_number_pair(a: Decimal, b: Decimal) -> str:
    return f'{_format_number(a)}|{_format_number(b)}'


def _parse_power_pair(raw) -> tuple[int, int] | None:
    s = str(raw or '').strip()
    if '|' not in s:
        return None
    base_s, exp_s = s.split('|', 1)
    base = _parse_number(base_s.strip())
    exp_val = _parse_number(exp_s.strip())
    if base is None or exp_val is None:
        return None
    if base != base.to_integral_value() or exp_val != exp_val.to_integral_value():
        return None
    return int(base), int(exp_val)


def _format_power_pair(base: int, exponent: int) -> str:
    return f'{base}|{exponent}'


@register_checker('power')
def check_power(correct_raw, user_answer):
    expected = _parse_power_pair(correct_raw)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    exp_base, exp_power = expected
    normalized_correct = _format_power_pair(exp_base, exp_power)

    user_s = str(user_answer or '').strip()
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter the base and index.',
        }

    actual = _parse_power_pair(user_s)
    if actual is None:
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': 'Enter a whole-number base and index (e.g. 2 and 12).',
        }

    act_base, act_power = actual
    correct = act_base == exp_base and act_power == exp_power
    return {
        'correct': correct,
        'normalized_user': _format_power_pair(act_base, act_power),
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check the base and index.',
    }


@register_checker('number_pair')
def check_number_pair(correct_raw, user_answer):
    expected = _parse_number_pair(correct_raw)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    exp_a, exp_b = expected
    normalized_correct = _format_number_pair(exp_a, exp_b)

    user_s = str(user_answer or '').strip()
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter both values.',
        }

    actual = _parse_number_pair(user_s)
    if actual is None:
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': 'Enter a valid number in each box.',
        }

    act_a, act_b = actual
    correct = act_a == exp_a and act_b == exp_b
    return {
        'correct': correct,
        'normalized_user': _format_number_pair(act_a, act_b),
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check both values.',
    }


_COMPLETED_SQUARE_KINDS = frozenset({'plus', 'minus', 'scaled', 'expand'})
_COMPLETED_SQUARE_FIELD_COUNTS = {
    'plus': 2,
    'minus': 2,
    'scaled': 3,
    'expand': 2,
}


def _parse_completed_square_values(raw, *, kind=None, require_kind=False):
    """Parse completed-square field values; optional kind prefix on stored answer."""
    s = str(raw or '').strip()
    if not s:
        return None
    parts = [part.strip() for part in s.split('|')]
    if not parts or any(not part for part in parts):
        return None
    if parts[0].lower() in _COMPLETED_SQUARE_KINDS:
        parsed_kind = parts[0].lower()
        values = parts[1:]
    elif kind:
        parsed_kind = kind.lower()
        values = parts
    else:
        return None
    if parsed_kind not in _COMPLETED_SQUARE_KINDS:
        return None
    expected_count = _COMPLETED_SQUARE_FIELD_COUNTS[parsed_kind]
    if require_kind and parts[0].lower() not in _COMPLETED_SQUARE_KINDS:
        return None
    if len(values) != expected_count:
        return None
    numbers = [_parse_number(part) for part in values]
    if any(num is None for num in numbers):
        return None
    return parsed_kind, numbers


def _format_completed_square(kind, numbers) -> str:
    return kind + '|' + '|'.join(_format_number(num) for num in numbers)


def _format_vector_combo_coef(value: Fraction) -> str:
    if value.denominator == 1:
        return str(value.numerator)
    return f'{value.numerator}/{value.denominator}'


def _parse_vector_combo_raw(raw) -> list[Fraction] | None:
    s = str(raw or '').strip()
    if not s:
        return None
    parts = [part.strip() for part in s.split('|')]
    if not parts or any(not part for part in parts):
        return None
    coeffs = [_parse_fraction_value(part) for part in parts]
    if any(coef is None for coef in coeffs):
        return None
    return coeffs


def _format_vector_combo(coefficients: list[Fraction]) -> str:
    return '|'.join(_format_vector_combo_coef(coef) for coef in coefficients)


def _parse_vector_combo_named(user_s, labels) -> list[Fraction] | None:
    """Coefficients typed with the box's own vector name: 1/2AB, -AB, b/5 or 2b in the box labelled AB or b.
    The name must be the label of that box (case and spaces ignored); anything else is not read."""
    parts = [part.strip() for part in str(user_s).split('|')]
    if len(parts) != len(labels) or len(user_s) > 200:
        return None
    out = []
    for part, label in zip(parts, labels):
        name = re.sub(r'[\s\u2192\u20d7]', '', str(label)).lower()
        text = re.sub(r'[\s\u2192\u20d7]', '', part).replace('\u2212', '-').lower()
        if not name or not name.isalpha():
            return None
        coef = None
        if text.endswith(name):
            head = text[: -len(name)].rstrip('*×')
            bracketed = re.fullmatch(r'([+-]?)\(([^()]*)\)', head)       # (1/2)AB, as ½AB is read
            if bracketed:
                head = bracketed.group(1) + bracketed.group(2)
            coef = Fraction(1) if head in ('', '+') else Fraction(-1) if head == '-' else _parse_fraction_value(head)
        else:
            m = re.fullmatch(rf'([+-]?){re.escape(name)}/(\d+)', text)
            if m and int(m.group(2)) != 0:
                coef = Fraction(-1 if m.group(1) == '-' else 1, int(m.group(2)))
            elif re.fullmatch(r'[-+0-9./]+', text):
                coef = _parse_fraction_value(text)
        if coef is None:
            return None
        out.append(coef)
    return out


@register_checker('vector_combo')
def check_vector_combo(correct_raw, user_answer, labels=None):
    expected = _parse_vector_combo_raw(correct_raw)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    normalized_correct = _format_vector_combo(expected)
    user_s = str(user_answer or '').strip()
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter a coefficient for each vector.',
        }

    actual = _parse_vector_combo_raw(user_s)
    if actual is None and labels and len(labels) == len(expected):
        actual = _parse_vector_combo_named(user_s, [str(label) for label in labels])
    if actual is None:
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': 'Enter each coefficient as a fraction or number (e.g. 1/5).',
        }

    if len(actual) != len(expected):
        return {
            'correct': False,
            'normalized_user': _format_vector_combo(actual),
            'normalized_correct': normalized_correct,
            'feedback': 'Enter a coefficient for each vector shown.',
        }

    correct = actual == expected
    return {
        'correct': correct,
        'normalized_user': _format_vector_combo(actual),
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check each coefficient.',
    }


@register_checker('completed_square')
def check_completed_square(correct_raw, user_answer):
    expected = _parse_completed_square_values(correct_raw, require_kind=True)
    if expected is None:
        raise ValueError('invalid_correct_answer')

    kind, exp_numbers = expected
    normalized_correct = _format_completed_square(kind, exp_numbers)

    user_s = str(user_answer or '').strip()
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Fill in every blank.',
        }

    actual = _parse_completed_square_values(user_s, kind=kind)
    if actual is None:
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': 'Use + or − for each term, then enter a number in every blank.',
        }

    _, act_numbers = actual
    correct = act_numbers == exp_numbers
    return {
        'correct': correct,
        'normalized_user': _format_completed_square(kind, act_numbers),
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check each blank.',
    }


def _parse_proof_steps_raw(raw):
    """Parse proof-steps grading payloads.

    Formats:
    - ``pick|N|id1|id2|...`` — choose exactly N ids from the correct pool
    - ``orderFlag|id1|id2|...`` — orderFlag is 0 (set) or 1 (ordered sequence)
    - bare id list — legacy ordered sequence
    """
    s = str(raw or '').strip()
    if not s:
        return None
    parts = [p.strip() for p in s.split('|') if p.strip()]
    if len(parts) < 2:
        return None
    flag = parts[0]
    if flag == 'pick':
        if len(parts) < 3:
            return None
        try:
            pick_count = int(parts[1])
        except ValueError:
            return None
        correct_ids = parts[2:]
        if pick_count < 1 or not correct_ids:
            return None
        return {'mode': 'pick', 'pick_count': pick_count, 'correct_ids': correct_ids}
    if flag not in ('0', '1'):
        return {'mode': 'ordered', 'expected_ids': parts}
    ids = parts[1:]
    if not ids:
        return None
    if flag == '1':
        return {'mode': 'ordered', 'expected_ids': ids}
    return {'mode': 'all', 'expected_ids': ids}


def _clean_proof_prereqs(expected_ids, prereqs):
    """``prereqs`` as {id: set of ids} when it is a well-formed spec for exactly these steps, else None.

    Anything malformed (wrong keys, unknown, non-text or self references, or a spec the canonical order itself
    breaks, which covers every cycle) is ignored, which leaves the strict canonical order in force: a bad spec
    can never make an answer easier to get right by accident.
    """
    if not isinstance(prereqs, dict) or len(prereqs) != len(expected_ids):
        return None
    expected_set = set(expected_ids)
    if len(expected_set) != len(expected_ids):
        return None
    clean = {}
    for key, needs in prereqs.items():
        if key not in expected_set or not isinstance(needs, (list, tuple)) or len(needs) > len(expected_ids):
            return None
        if not all(isinstance(n, str) for n in needs):
            return None
        needs = set(needs)
        if key in needs or not needs <= expected_set:
            return None
        clean[key] = needs
    # The canonical key is always a valid order, so a spec it breaks (a cycle, say) is not the generator's.
    canonical_pos = {step: i for i, step in enumerate(expected_ids)}
    if any(canonical_pos[n] > canonical_pos[key] for key, needs in clean.items() for n in needs):
        return None
    return clean


def _proof_order_is_valid(expected_ids, clean, user_ids):
    """True when ``user_ids`` uses every step exactly once and puts each step after the steps it needs."""
    if clean is None or len(user_ids) != len(expected_ids):
        return False
    position = {}
    for i, uid in enumerate(user_ids):
        if uid not in clean or uid in position:
            return False
        position[uid] = i
    return all(position[n] < position[uid] for uid, needs in clean.items() for n in needs)


def _proof_steps_step_feedback(mode, expected_ids, user_ids, clean_prereqs=None):
    """Per-step status hints when a proof-steps answer is not fully correct."""
    if not user_ids:
        return []
    expected_set = set(expected_ids)
    feedback = []
    if mode == 'ordered' and clean_prereqs is not None:
        seen = set()
        for uid in user_ids:
            if uid not in expected_set:
                feedback.append({
                    'id': uid,
                    'status': 'wrong',
                    'hint': 'This step does not belong in the proof.',
                })
            elif uid in seen:
                feedback.append({'id': uid, 'status': 'wrong', 'hint': 'This step is used more than once.'})
            elif clean_prereqs[uid] <= seen:
                feedback.append({
                    'id': uid,
                    'status': 'correct',
                    'hint': 'This step works in this place.',
                })
            else:
                feedback.append({
                    'id': uid,
                    'status': 'wrong_order',
                    'hint': 'This step needs an earlier step to come before it.',
                })
            seen.add(uid)
    elif mode == 'ordered':
        for i, uid in enumerate(user_ids):
            if uid not in expected_set:
                feedback.append({
                    'id': uid,
                    'status': 'wrong',
                    'hint': 'This step does not belong in the proof.',
                })
            elif i < len(expected_ids) and uid == expected_ids[i]:
                feedback.append({
                    'id': uid,
                    'status': 'correct',
                    'hint': 'Correct step in the correct place.',
                })
            else:
                try:
                    target = expected_ids.index(uid) + 1
                except ValueError:
                    target = None
                hint = (
                    f'This step should be in position {target}, not {i + 1}.'
                    if target is not None
                    else 'This step is in the wrong order.'
                )
                feedback.append({
                    'id': uid,
                    'status': 'wrong_order',
                    'hint': hint,
                })
    else:
        for uid in user_ids:
            if uid in expected_set:
                feedback.append({
                    'id': uid,
                    'status': 'correct',
                    'hint': 'This is a correct step.',
                })
            else:
                feedback.append({
                    'id': uid,
                    'status': 'wrong',
                    'hint': 'This step should not be selected.',
                })
    return feedback


def _proof_steps_wrong_feedback(mode, step_feedback):
    """Summary feedback when proof steps are partially or fully wrong."""
    if not step_feedback:
        if mode == 'ordered':
            return 'Not quite. Check which steps belong and their order.'
        if mode == 'pick':
            return 'Not quite. Select the correct options and leave out the rest.'
        return 'Not quite. Select every correct statement and leave out the rest.'

    correct_n = sum(1 for s in step_feedback if s['status'] == 'correct')
    wrong_n = sum(1 for s in step_feedback if s['status'] == 'wrong')
    order_n = sum(1 for s in step_feedback if s['status'] == 'wrong_order')

    if mode == 'ordered':
        parts = []
        if correct_n:
            parts.append(f'{correct_n} step{"s" if correct_n != 1 else ""} correct')
        if order_n:
            parts.append(
                f'{order_n} in the wrong order'
            )
        if wrong_n:
            parts.append(f'{wrong_n} do not belong')
        summary = ', '.join(parts) + '.' if parts else ''
        return (
            f'Not quite. {summary} '
            'Green = correct, amber = wrong order, red = not part of this proof.'
        ).strip()

    parts = []
    if correct_n:
        parts.append(f'{correct_n} correct')
    if wrong_n:
        parts.append(f'{wrong_n} should not be selected')
    summary = ', '.join(parts) + '.' if parts else ''
    return (
        f'Not quite. {summary} '
        'Green = correct choice, red = should not be selected.'
    ).strip()


@register_checker('proof_steps')
def check_proof_steps(correct_raw, user_answer, prereqs=None):
    """Plan C: selected step ids from a bank (order optional).

    An ordered key is the canonical order shown to pupils. With ``prereqs`` ({step id: ids it needs first},
    from the stored problem) any order that puts every step after its prerequisites is also correct, so a
    pupil who swaps two independent steps is marked right; swapping dependent steps is still wrong.
    """
    parsed = _parse_proof_steps_raw(correct_raw)
    if parsed is None:
        raise ValueError('invalid_correct_answer')
    mode = parsed['mode']
    expected_ids = parsed.get('expected_ids') or parsed.get('correct_ids') or []
    normalized_correct = '|'.join(expected_ids)

    user_s = str(user_answer or '').strip()
    if not user_s:
        empty_feedback = {
            'ordered': 'Put the steps in the correct order.',
            'all': 'Select all correct statements.',
            'pick': f"Select {parsed.get('pick_count', 0)} correct options.",
        }
        empty_result = {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': empty_feedback.get(mode, 'Select your answer.'),
        }
        if mode == 'pick':
            empty_result['score'] = 0
            empty_result['score_total'] = parsed.get('pick_count', 0)
        return empty_result

    user_ids = [p.strip() for p in user_s.split('|') if p.strip()]
    if not user_ids:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Select your answer.',
        }

    step_feedback = None

    clean_prereqs = None
    if mode == 'ordered':
        clean_prereqs = _clean_proof_prereqs(expected_ids, prereqs)
        correct = user_ids == expected_ids or _proof_order_is_valid(expected_ids, clean_prereqs, user_ids)
        feedback = 'Correct!' if correct else None
    elif mode == 'pick':
        pick_count = parsed['pick_count']
        correct_pool = set(parsed['correct_ids'])
        user_set = set(user_ids)
        score = len([uid for uid in user_ids if uid in correct_pool])
        score_total = pick_count
        correct = (
            len(user_ids) == pick_count
            and len(user_set) == pick_count
            and user_set.issubset(correct_pool)
        )
        if correct:
            feedback = 'Correct!'
        elif score == 0:
            feedback = (
                f'Not quite. Select exactly {pick_count} correct options '
                'and leave out the rest.'
            )
        else:
            feedback = f'{score}/{score_total} correct.'
        if not correct:
            step_feedback = _proof_steps_step_feedback(mode, expected_ids, user_ids)
            if score > 0 and score < score_total:
                feedback = (
                    f'{score}/{score_total} correct. '
                    + _proof_steps_wrong_feedback(mode, step_feedback)
                )
            else:
                feedback = _proof_steps_wrong_feedback(mode, step_feedback)
        return {
            'correct': correct,
            'score': score,
            'score_total': score_total,
            'normalized_user': '|'.join(user_ids),
            'normalized_correct': normalized_correct,
            'feedback': feedback,
            **({'step_feedback': step_feedback} if step_feedback else {}),
        }
    else:
        correct = set(user_ids) == set(expected_ids)
        feedback = 'Correct!' if correct else None

    if not correct:
        step_feedback = _proof_steps_step_feedback(mode, expected_ids, user_ids, clean_prereqs)
        feedback = _proof_steps_wrong_feedback(mode, step_feedback)

    result = {
        'correct': correct,
        'normalized_user': '|'.join(user_ids),
        'normalized_correct': normalized_correct,
        'feedback': feedback,
    }
    if step_feedback is not None:
        result['step_feedback'] = step_feedback
    return result


@register_checker('number_list')
def check_number_list(correct_raw, user_answer):
    expected = _parse_delimited_numbers(correct_raw, ',')
    if expected is None:
        raise ValueError('invalid_correct_answer')

    normalized_correct = _format_number_list(expected)
    user_s = str(user_answer or '').strip()
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter your answer.',
        }

    actual = _parse_delimited_numbers(user_s, ',')
    if actual is None or len(actual) != len(expected):
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': f'Enter {len(expected)} numbers separated by commas.',
        }

    correct = actual == expected
    return {
        'correct': correct,
        'normalized_user': _format_number_list(actual),
        'normalized_correct': normalized_correct,
        'feedback': 'Correct!' if correct else 'Not quite. Check the order and values.',
    }


def _normalize_bit_string(value) -> str:
    return re.sub(r'\s+', '', str(value or '').strip())


def _normalize_hex_string(value) -> str:
    return str(value or '').strip().upper().replace('0X', '').replace(' ', '')


def _parse_width_value_spec(raw, *, kind: str) -> tuple[int, str] | None:
    s = str(raw or '').strip()
    if '|' in s:
        width_s, value = s.split('|', 1)
        try:
            width = int(width_s.strip())
        except ValueError:
            return None
    else:
        width = 0
        value = s
    if kind == 'binary':
        value = _normalize_bit_string(value)
        if not value or not re.fullmatch(r'[01]+', value):
            return None
    else:
        value = _normalize_hex_string(value)
        if not value or not re.fullmatch(r'[0-9A-F]+', value):
            return None
    if width < 0:
        return None
    return width, value


def _canonical_binary(bits: str, width: int) -> str | None:
    bits = _normalize_bit_string(bits)
    if not bits or not re.fullmatch(r'[01]+', bits):
        return None
    if width > 0:
        if len(bits) > width:
            return None
        return format(int(bits, 2), f'0{width}b')
    return bits.lstrip('0') or '0'


def _canonical_hex(hex_value: str, width: int) -> str | None:
    hex_value = _normalize_hex_string(hex_value)
    if not hex_value or not re.fullmatch(r'[0-9A-F]+', hex_value):
        return None
    if width > 0:
        if len(hex_value) > width:
            return None
        return format(int(hex_value, 16), f'0{width}X')
    return format(int(hex_value, 16), 'X')


def _format_binary_spec(width: int, bits: str) -> str:
    return f'{width}|{_canonical_binary(bits, width)}'


def _format_hex_spec(width: int, hex_value: str) -> str:
    return f'{width}|{_canonical_hex(hex_value, width)}'


@register_checker('binary')
def check_binary(correct_raw, user_answer):
    expected = _parse_width_value_spec(correct_raw, kind='binary')
    if expected is None:
        raise ValueError('invalid_correct_answer')

    width, expected_bits = expected
    normalized_correct = _format_binary_spec(width, expected_bits)
    exp_canonical = _canonical_binary(expected_bits, width)

    user_s = _normalize_bit_string(user_answer)
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter a binary number using 0 and 1.',
        }

    act_canonical = _canonical_binary(user_s, width)
    if act_canonical is None:
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': 'Use only the digits 0 and 1.',
        }

    correct = act_canonical == exp_canonical
    return {
        'correct': correct,
        'normalized_user': act_canonical,
        'normalized_correct': normalized_correct.split('|', 1)[1],
        'feedback': 'Correct!' if correct else 'Not quite — check your binary digits.',
    }


@register_checker('hex')
def check_hex(correct_raw, user_answer):
    expected = _parse_width_value_spec(correct_raw, kind='hex')
    if expected is None:
        raise ValueError('invalid_correct_answer')

    width, expected_hex = expected
    normalized_correct = _format_hex_spec(width, expected_hex)
    exp_canonical = _canonical_hex(expected_hex, width)

    user_s = _normalize_hex_string(user_answer)
    if not user_s:
        return {
            'correct': False,
            'normalized_user': '',
            'normalized_correct': normalized_correct,
            'feedback': 'Enter a hexadecimal value (0–9, A–F).',
        }

    act_canonical = _canonical_hex(user_s, width)
    if act_canonical is None:
        return {
            'correct': False,
            'normalized_user': user_s,
            'normalized_correct': normalized_correct,
            'feedback': 'Use hexadecimal digits 0–9 and A–F only.',
        }

    correct = act_canonical == exp_canonical
    return {
        'correct': correct,
        'normalized_user': act_canonical,
        'normalized_correct': normalized_correct.split('|', 1)[1],
        'feedback': 'Correct!' if correct else 'Not quite — check your hex digits.',
    }


# European School maths S6-S7 checkers (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 1): a module of their own, so
# no GCSE or S4/S5 answer is graded differently; importing it registers them in CHECKERS.
from generators.shared import answer_checkers_s67  # noqa: E402,F401
