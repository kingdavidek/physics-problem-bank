"""Verification of the notes on multiple-choice distractors (docs/GCSE_MATHS_HINTS.md section 4, Phase 4).

A note says "this option is what you get if you make slip X". This module recomputes what slip X gives from the numbers
the question printed (the inputs the generator records with ``record()``) and checks that the tagged option is exactly
that value, so a note can never be attached to an option the slip does not lead to.

Independence rule (as the other verification modules): the slips below are written from the maths. They import no
generator and no helper of one; they read only the recorded inputs and the option text. The standard library and the
production note catalogue (to know which note ids exist) are all they use.

``SLIPS[(note_id, family)]`` is a function ``(inputs) -> [matcher, ...]``. A matcher is either a ``Val(x, unit)`` (the
option is the number x, rounded to the places it prints, in that unit when one is given) or a ``Pred(fn, why)`` (the
option text satisfies a test, for text options such as ``a x 10^b`` or an interval). A note id that is also the
message of a typed-answer rule (``misconception_topics.RULES``) falls back to that rule's values for the same family.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable, Optional

# ---------------------------------------------------------------------------------------------
# Reading an option
# ---------------------------------------------------------------------------------------------

_NUM = r'-?\d+(?:\.\d+)?'
_STD = re.compile(rf'^\s*({_NUM})\s*×\s*10\^\s*(-?\d+)\s*$')
_POW = re.compile(rf'^\s*({_NUM})\s*\^\s*(-?\d+)\s*$')
_FRAC = re.compile(r'^\s*(-?\d+)\s*/\s*(\d+)\s*$')
_RATIO = re.compile(r'^\s*(\d+)\s*:\s*(\d+)\s*$')
_INTERVAL = re.compile(rf'^\s*({_NUM})\s*(≤|<)\s*x\s*(≤|<)\s*({_NUM})\s*$')
_PLAIN = re.compile(rf'^\s*(£)?\s*({_NUM})\s*(%|°|[A-Za-z][A-Za-z ]*)?\s*$')   # ° since Phase 4 of the variety plan (angle options)


def F(x):
    if isinstance(x, Fraction):
        return x
    if isinstance(x, bool):
        raise ValueError('bool')
    if isinstance(x, int):
        return Fraction(x)
    if isinstance(x, float):
        return Fraction(repr(x))
    return Fraction(str(x).strip().replace('−', '-'))


def dp_of(token):
    return len(token.split('.')[1]) if '.' in token else 0


@dataclass(frozen=True)
class Opt:
    kind: str                       # 'num', 'std', 'pow', 'ratio', 'interval' or 'text'
    value: Optional[Fraction] = None
    unit: str = ''
    dp: int = 0
    parts: tuple = ()               # std: (front number, power); pow: (base, exponent); ratio: (a, b); interval: (lo, lo_op, hi_op, hi)
    raw: str = ''                   # the text as shown


def read(text):
    from dataclasses import replace
    return replace(_read(text), raw=str(text).strip())


def _read(text):
    """The structure of an option's text, or ``Opt('text')`` when it is not a number, a power, a ratio or an interval."""
    t = str(text).strip().replace('−', '-')
    m = _STD.match(t)
    if m:
        front, power = F(m.group(1)), int(m.group(2))
        return Opt('std', front * Fraction(10) ** power, '', 0, (front, power))
    m = _POW.match(t)
    if m and abs(int(m.group(2))) <= 400:
        base, exp = F(m.group(1)), int(m.group(2))
        return Opt('pow', base ** exp if base != 0 or exp > 0 else None, '', 0, (base, exp))
    m = _FRAC.match(t)
    if m and int(m.group(2)):
        return Opt('num', Fraction(int(m.group(1)), int(m.group(2))), '', -1)
    m = _RATIO.match(t)
    if m:
        return Opt('ratio', None, '', 0, (int(m.group(1)), int(m.group(2))))
    m = _INTERVAL.match(t)
    if m:
        return Opt('interval', None, '', 0, (F(m.group(1)), m.group(2), m.group(3), F(m.group(4))))
    m = _PLAIN.match(t)
    if m:
        unit = (m.group(3) or '').strip().lower()
        if m.group(1):
            unit = '£' + unit
        return Opt('num', F(m.group(2)), unit, dp_of(m.group(2)))
    return Opt('text')


def half_up(x, dp):
    x = F(x)
    scale = Fraction(10) ** dp
    n = abs(x) * scale
    r = (n + Fraction(1, 2)).__floor__()
    return (r if x >= 0 else -r) / scale


# ---------------------------------------------------------------------------------------------
# Matchers
# ---------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Val:
    x: Fraction
    unit: Optional[str] = None


@dataclass(frozen=True)
class Pred:
    fn: Callable
    why: str = ''


def matches(opt, matcher, key_dp=None):
    """Does the option show what the matcher gives? A value is rounded half up to the places the option prints, but
    never to fewer places than the key prints (review: "£3" is not what a change of £2.50 gives when the key is "£12.5")."""
    if isinstance(matcher, Pred):
        return bool(matcher.fn(opt))
    if opt.kind in ('std', 'pow'):
        return opt.value is not None and opt.value == matcher.x
    if opt.kind != 'num' or opt.value is None:
        return False
    if matcher.unit is not None and opt.unit != matcher.unit:
        return False
    if opt.dp < 0 or matcher.x == opt.value:
        return matcher.x == opt.value
    if key_dp is not None and opt.dp < key_dp:
        return False
    return half_up(matcher.x, opt.dp) == opt.value


# lengths in metres, so "300 m" is seen to be worth the same as a key of "0.3 km" (review of Phase 4)
_LENGTH = {'mm': Fraction(1, 1000), 'cm': Fraction(1, 100), 'm': Fraction(1), 'km': Fraction(1000)}
# slips that are a coarser rounding: an option that is the key rounded is exactly what they describe
ROUNDING_SLIPS = frozenset({'gen.accuracy', 'mcq.round_dropped', 'mcq.round_place', 'mcq.digits_cut'})


def _base(opt):
    if opt.unit in _LENGTH:
        return opt.value * _LENGTH[opt.unit], 'length'
    return opt.value, opt.unit


def verify_option(note_id, family, inputs, text, key_text):
    """(ok, why) for one tagged option: the text is a value the slip gives, and it is not worth the key."""
    opt = read(text)
    key = read(key_text)
    # (standard form options such as 80 x 10^2 beside 8 x 10^3 are the same number in the wrong form: that is the slip)
    same_form = opt.kind != 'std' or key.kind != 'std' or opt.parts == key.parts
    if opt.value is not None and key.value is not None and _base(opt) == _base(key) and same_form:
        return False, 'the option is worth the same as the key'
    if (opt.kind == key.kind == 'num' and opt.value is not None and key.value is not None and opt.unit == key.unit
            and 0 <= opt.dp < key.dp and half_up(key.value, opt.dp) == opt.value and note_id not in ROUNDING_SLIPS):
        return False, 'the option is the key rounded to fewer places, so a pupil who rounded the right answer picks it'
    fn = SLIPS.get((note_id, family))
    ms = None
    if fn is not None:
        try:
            ms = fn(inputs)
        except (KeyError, ValueError, TypeError, ZeroDivisionError, ArithmeticError) as exc:
            return False, f'the slip could not be worked out ({type(exc).__name__}: {exc})'
    else:
        ms = typed_rule_values(note_id, family, inputs)
        if ms is None:
            return False, f'no slip is defined for {note_id!r} on family {family!r}'
    if not ms:
        return False, 'the slip gives no value for these inputs'
    key_dp = key.dp if key.kind == 'num' and key.value is not None and key.dp >= 0 else None
    if any(matches(opt, m, key_dp) for m in ms):
        return True, ''
    shown = [m.x if isinstance(m, Val) else m.why for m in ms][:4]
    return False, f'{text!r} is not what the slip gives ({[str(v) for v in shown]})'


def typed_rule_values(note_id, family, inputs):
    """Values of the typed-answer rules whose id or message is ``note_id`` for this family (None when there are none)."""
    from generators.shared import misconception_topics as T
    rules = [r for r in T.RULES if (r.id == note_id or r.message == note_id) and family in r.families]
    if not rules:
        return None
    out = []
    for r in rules:
        try:
            out.extend(Val(F(v)) for v in r.slip(inputs, 1) if v is not None)
        except (KeyError, ValueError, TypeError, ZeroDivisionError, ArithmeticError):
            continue
    return out


# ---------------------------------------------------------------------------------------------
# Slips
# ---------------------------------------------------------------------------------------------

SLIPS: dict = {}


def slip(note_id, *families):
    def deco(fn):
        for fam in families:
            SLIPS[(note_id, fam)] = fn
        return fn
    return deco


def vals(*xs, unit=None):
    return [Val(F(x), unit) for x in xs]


def _expr_numbers(expr, pattern):
    m = re.fullmatch(pattern, str(expr).replace('−', '-').strip())
    if not m:
        raise ValueError(f'unexpected expression {expr!r}')
    return [F(g) for g in m.groups()]


# bidmas -----------------------------------------------------------------------------------------

@slip('bidmas.left_to_right', 'arith')
def _left_to_right(i):
    a, b, c = _expr_numbers(i['expr'], r'(\d+) \+ (\d+) × (\d+)')
    return vals((a + b) * c)


@slip('mcq.power_one_term', 'arith')
def _power_one_term(i):
    a, b, p = _expr_numbers(i['expr'], r'\((\d+) \+ (\d+)\)\^(\d+)')
    return vals(a ** int(p) + b, a + b ** int(p))


# fractions, decimals, percentages -------------------------------------------------------------------

@slip('mcq.pct_as_amount', 'num_reverse_pct')
def _reverse_as_amount(i):
    return vals(F(i['final']) - F(i['pct']), F(i['final']) + F(i['pct']))


@slip('mcq.pct_as_amount', 'num_pct_of')
def _pct_of_as_amount(i):
    return vals(F(i['amount']) + F(i['pct']), F(i['amount']) - F(i['pct']))


@slip('mcq.pct_as_amount', 'num_pct_change')
def _change_as_amount(i):
    return vals(F(i['amount']) + F(i['pct']), F(i['amount']) - F(i['pct']))


@slip('mcq.fraction_remainder', 'num_frac_of')
def _remainder(i):
    amount, num, den = F(i['amount']), F(i['num']), F(i['den'])
    return vals(amount - amount * num / den)


@slip('fdp.bottom_only', 'num_frac_of')
def _bottom_only(i):
    return vals(F(i['amount']) / F(i['den']))


@slip('mcq.direction_text', 'fdp_pct_change_text')
def _direction(i):
    orig, new = F(i['original']), F(i['new'])
    pct = abs(new - orig) / orig * 100
    word = 'decrease' if new > orig else 'increase'
    shown = f'{float(pct):g}% {word}'
    return [Pred(lambda o: o.raw == shown, shown)]


@slip('gen.as_percentage', 'fdp_decimal_to_pct')
def _as_percentage(i):
    return vals(F(i['x']))


@slip('gen.pow10', 'fdp_decimal_to_pct')
def _pct_pow10(i):
    pct = F(i['x']) * 100
    return vals(pct / 10, pct * 10)


@slip('gen.pow10', 'quotient')
def _quotient_pow10(i):
    return vals(F(i['a']) / F(i['b']) / 10)


@slip('gen.pow10', 'product')
def _product_pow10(i):
    return vals(F(i['a']) * F(i['b']) * 10)


@slip('op.multiplied_for_quotient', 'quotient')
def _multiplied_for_quotient(i):
    return vals(F(i['a']) * F(i['b']))


@slip('op.divided_for_product', 'product')
def _divided_for_product(i):
    return vals(F(i['a']) / F(i['b']), F(i['b']) / F(i['a']))


def _bounds_interval(i):
    n, unit = F(i['value']), F(i['unit'])
    return n, unit


def _interval_pred(lo, lo_op, hi_op, hi, why):
    return Pred(lambda o: o.kind == 'interval' and o.parts == (lo, lo_op, hi_op, hi), why)


@slip('mcq.bounds_truncated', 'num_error_interval_text')
def _bounds_truncated(i):
    n, unit = _bounds_interval(i)
    # the value taken as the lower bound (cutting off), whichever unit of accuracy the question names
    return [_interval_pred(n, '≤', '<', n + unit, 'value as lower bound')]


@slip('mcq.bounds_signs', 'num_error_interval_text')
def _bounds_signs(i):
    n, unit = _bounds_interval(i)
    return [_interval_pred(n - unit / 2, '<', '≤', n + unit / 2, 'signs the other way round')]


@slip('mcq.bounds_full_unit', 'num_error_interval_text')
def _bounds_full_unit(i):
    n, unit = _bounds_interval(i)
    return [_interval_pred(n - unit, '≤', '<', n + unit, 'a whole unit each side')]


@slip('mcq.bounds_wrong_unit', 'num_error_interval_text')
def _bounds_wrong_unit(i):
    n, unit = _bounds_interval(i)
    return [_interval_pred(n - unit / 20, '≤', '<', n + unit / 20, 'half of a tenth of the unit')]


# mensuration, pythagoras, trigonometry ----------------------------------------------------------------

PI_314 = Fraction(314, 100)


@slip('mens.circumference_formula', 'mens_circle_area_314')
def _circle_uses_circumference(i):
    return vals(2 * PI_314 * F(i['r']))


@slip('mens.not_squared', 'mens_circle_area_314')
def _circle_not_squared(i):
    return vals(PI_314 * F(i['r']))


@slip('mcq.circle_pi_missing', 'mens_circle_area_314')
def _circle_pi_missing(i):
    return vals(F(i['r']) ** 2)


@slip('mcq.trapezium_one_side', 'mens_trapezium')
def _trapezium_one_side(i):
    return vals(F(i['a']) * F(i['h']), F(i['b']) * F(i['h']))


@slip('mens.full_rectangle', 'mens_trapezium')
def _trapezium_full(i):
    return vals((F(i['a']) + F(i['b'])) * F(i['h']))


@slip('pyth.sides_not_squares', 'pyth_hyp')
def _hyp_sides(i):
    a, b = F(i['a']), F(i['b'])
    return vals(a + b, abs(a - b))


@slip('pyth.sides_not_squares', 'pyth_leg')
def _leg_sides(i):
    c, a = F(i['c']), F(i['a'])
    return vals(c - a, c + a)


def _sin_cos_tan(angle):
    d = math.radians(float(angle))
    return {'sin': math.sin(d), 'cos': math.cos(d), 'tan': math.tan(d)}


@slip('trig.wrong_ratio', 'trig_side')
def _wrong_ratio(i):
    # the side is known adjacent and the unknown opposite; the right ratio is tan, so sin and cos (either way up) are the slips
    known, angle = F(i['known']), i['angle']
    f = _sin_cos_tan(angle)
    right = 'tan' if (i['known_kind'], i['find_kind']) in (('adj', 'opp'), ('opp', 'adj')) else None
    out = []
    for name in ('sin', 'cos', 'tan'):
        if name == right:
            continue
        r = Fraction(round(f[name], 10)).limit_denominator(10 ** 10)
        out.append(Val(known * r))
        if r:
            out.append(Val(known / r))
    return out


# number -----------------------------------------------------------------------------------------------

@slip('mcq.digit_not_value', 'num_digit_value')
def _digit_not_value(i):
    n, col = int(F(i['n'])), int(F(i['column']))
    return vals((n // col) % 10)


@slip('mcq.wrong_column', 'num_digit_value')
def _wrong_column(i):
    n, col = int(F(i['n'])), int(F(i['column']))
    digit = (n // col) % 10
    return vals(*(digit * c for c in (1, 10, 100, 1000, 10000) if c != col and c != 1))


@slip('gen.accuracy', 'num_round_dp')
def _round_more_places(i):
    n, dp = F(i['n']), int(i['dp'])
    return vals(half_up(n, dp + 1), half_up(n, dp + 2))


@slip('mcq.round_dropped', 'num_round_dp')
def _round_dropped(i):
    return vals(math.floor(F(i['n'])))


@slip('gen.accuracy', 'num_round_sf')
def _round_sf_more(i):
    n = F(i['n'])
    return vals(half_up(n, -1), half_up(n, -2))


@slip('mcq.round_place', 'num_round_sf')
def _round_sf_place(i):
    n = F(i['n'])
    return vals(half_up(n, -3), half_up(n, -4))


@slip('mcq.digits_cut', 'num_round_sf')
def _digits_cut(i):
    return vals(int(str(int(F(i['n'])))[:int(i['sf'])]))


@slip('mcq.pct_of_inverted', 'num_pct_of')
def _pct_of_inverted(i):
    return vals(F(i['pct']) / F(i['amount']) * 100)


@slip('pct.change_not_applied', 'num_pct_change')
def _change_only(i):
    return vals(F(i['amount']) * F(i['pct']) / 100)


@slip('pct.opposite', 'num_pct_change')
def _change_opposite(i):
    sign = 1 if i['sign'] == 'up' else -1
    return vals(F(i['amount']) * (1 - sign * F(i['pct']) / 100))


def _true_standard_value(family, i):
    if family == 'num_to_standard_form':
        return F(i['n'])
    if family == 'num_sf_product':
        return F(i['a']) * Fraction(10) ** int(i['p']) * F(i['b']) * Fraction(10) ** int(i['q'])
    raise ValueError(family)


def _std_pred(fn, why):
    return Pred(lambda o: o.kind == 'std' and fn(o.parts[0], o.parts[1], o.value), why)


def _register_standard_form():
    for fam in ('num_to_standard_form', 'num_sf_product'):
        def power_off(i, fam=fam):
            v = _true_standard_value(fam, i)
            return [_std_pred(lambda front, power, value: 1 <= front < 10 and value in (v / 10, v * 10), 'power one out')]

        def front_number(i, fam=fam):
            v = _true_standard_value(fam, i)
            return [_std_pred(lambda front, power, value: not (1 <= front < 10) and value == v, 'right value, front number not 1 to 10')]

        SLIPS[('mcq.sf_power_off', fam)] = power_off
        SLIPS[('mcq.sf_front_number', fam)] = front_number


_register_standard_form()


@slip('mcq.index_mult', 'num_sf_product')
def _sf_multiplied_powers(i):
    v = _true_standard_value('num_sf_product', i)
    front, power = v, 0
    while front >= 10:
        front, power = front / 10, power + 1
    while 0 < front < 1:
        front, power = front * 10, power - 1
    wrong = front * Fraction(10) ** (int(i['p']) * int(i['q']))
    return [Val(wrong)]


@slip('idx.power_sign_ignored', 'num_from_standard_form')
def _sign_ignored_sf(i):
    return vals(F(i['coef']) * Fraction(10) ** abs(int(i['power'])))


@slip('gen.pow10', 'num_from_standard_form')
def _sf_place_off(i):
    return vals(F(i['coef']) * Fraction(10) ** (int(i['power']) + 1))


@slip('mcq.power_as_divisor', 'num_from_standard_form')
def _power_as_divisor(i):
    return vals(F(i['coef']) / abs(int(i['power'])))


def _pow_pred(fn, why):
    return Pred(lambda o: o.kind == 'pow' and fn(*o.parts), why)


@slip('mcq.index_mult', 'num_index_mult')
def _index_mult(i):
    base, a, b = F(i['base']), int(i['a']), int(i['b'])
    return [_pow_pred(lambda bs, ex: bs == base and ex in (a * b, a - b), 'indices multiplied or subtracted')]


@slip('mcq.index_base_changed', 'num_index_mult')
def _index_base_changed(i):
    base, a, b = F(i['base']), int(i['a']), int(i['b'])
    return [_pow_pred(lambda bs, ex: bs == base * base and ex == a + b, 'bases multiplied')]


@slip('mcq.index_div', 'num_index_div')
def _index_div(i):
    base, a, b = F(i['base']), int(i['a']), int(i['b'])
    return [_pow_pred(lambda bs, ex: bs == base and ex in (a + b, a * b), 'indices added or multiplied')]


@slip('idx.power_sign_ignored', 'num_neg_index')
def _neg_index_sign(i):
    return vals(F(i['base']) ** int(i['power']))


@slip('idx.negative_power', 'num_neg_index')
def _neg_index_negative(i):
    b, p = F(i['base']), int(i['power'])
    return vals(-(b ** p), -(1 / b ** p))


@slip('mcq.base_times_power', 'num_neg_index')
def _base_times_power(i):
    return vals(1 / (F(i['base']) * int(i['power'])))


@slip('pct.error_wrong_base', 'num_pct_error')
def _error_wrong_base(i):
    e, a = F(i['estimate']), F(i['actual'])
    return vals(abs(a - e) / e * 100)


@slip('pct.error_not_compared', 'num_pct_error')
def _error_not_compared(i):
    return vals(abs(F(i['actual']) - F(i['estimate'])))


@slip('mcq.pct_error_ratio', 'num_pct_error')
def _error_ratio(i):
    return vals(F(i['actual']) / F(i['estimate']) * 100)


@slip('mcq.hcf_cofactor', 'num_hcf')
def _hcf_cofactor(i):
    # only when the cofactor does not divide the other number; otherwise it is a smaller common factor (next slip)
    a, b = int(F(i['a'])), int(F(i['b']))
    co = a // math.gcd(a, b)
    return vals(co) if b % co else []


@slip('mcq.hcf_not_highest', 'num_hcf')
def _hcf_not_highest(i):
    a, b = int(F(i['a'])), int(F(i['b']))
    g = math.gcd(a, b)
    return [Pred(lambda o: o.kind == 'num' and o.value is not None and o.value.denominator == 1
                 and 1 < o.value < g and a % int(o.value) == 0 and b % int(o.value) == 0, 'a common factor below the HCF')]


@slip('mcq.hcf_for_lcm', 'num_hcf')
def _hcf_for_lcm(i):
    a, b = int(F(i['a'])), int(F(i['b']))
    return vals(a * b // math.gcd(a, b))


@slip('pct.same_each_year', 'num_compound')
def _simple_interest(i):
    p, r, y = F(i['principal']), F(i['rate']), int(i['years'])
    sign = 1 if i.get('sign', 'up') == 'up' else -1
    return vals(p * (1 + sign * r / 100 * y))


@slip('pct.years_missed', 'num_compound')
def _wrong_years(i):
    p, r, y = F(i['principal']), F(i['rate']), int(i['years'])
    sign = 1 if i.get('sign', 'up') == 'up' else -1
    m = 1 + sign * r / 100
    return vals(p * m ** (y - 1), p * m ** (y + 1))


# ratio and proportion ---------------------------------------------------------------------------------

def _ratio_pred(fn, why):
    return Pred(lambda o: o.kind == 'ratio' and fn(*o.parts), why)


@slip('mcq.ratio_unsimplified', 'ratio_simplify')
def _ratio_unsimplified(i):
    a, b = int(F(i['a'])), int(F(i['b']))
    return [_ratio_pred(lambda x, y: (x, y) == (a, b), 'the ratio as given')]


@slip('mcq.ratio_one_side', 'ratio_simplify')
def _ratio_one_side(i):
    a, b = int(F(i['a'])), int(F(i['b']))
    g = math.gcd(a, b)
    sa, sb = a // g, b // g
    return [_ratio_pred(lambda x, y: (x, y) in ((a, sb), (sa, b)), 'one part divided and not the other')]


def _parts_of(i):
    parts = i['parts']
    return [int(F(p)) for p in parts]


@slip('mcq.ratio_smaller_share', 'ratio_larger_share')
def _smaller_share(i):
    parts, total = _parts_of(i), F(i['total'])
    return vals(total / sum(parts) * min(parts), unit='£')


@slip('mcq.ratio_one_part', 'ratio_larger_share', 'ratio_share_one')
def _one_part(i):
    parts, total = _parts_of(i), F(i['total'])
    return vals(total / sum(parts))


@slip('mcq.ratio_equal_split', 'ratio_larger_share')
def _equal_split_money(i):
    # an equal split between the two people (exactly half: an odd total has no whole-pound half)
    return vals(F(i['total']) / 2, unit='£') if len(_parts_of(i)) == 2 else []


@slip('mcq.ratio_equal_split', 'ratio_share_one')
def _equal_split(i):
    return vals(F(i['total']) / 2) if len(_parts_of(i)) == 2 else []


@slip('ratio.parts_swapped', 'ratio_share_one')
def _other_part(i):
    parts, total, which = _parts_of(i), F(i['total']), int(i['which'])
    one = total / sum(parts)
    return vals(*(one * p for k, p in enumerate(parts) if k != which))


@slip('mcq.ratio_part_as_amount', 'ratio_share_one')
def _part_as_amount(i):
    parts, which = _parts_of(i), int(i['which'])
    return vals(parts[which])


@slip('mcq.unitary_given_total', 'ratio_unitary')
def _unitary_given_total(i):
    return vals(F(i['total']), unit='£')


@slip('ratio.unit_only', 'ratio_unitary')
def _unitary_one(i):
    return vals(F(i['total']) / F(i['n1']), unit='£')


@slip('mcq.map_km_factor', 'ratio_map_scale')
def _map_km_factor(i):
    return vals(F(i['cm']) * F(i['scale']) / 1000, unit='km')


@slip('mcq.map_scale_ignored', 'ratio_map_scale')
def _map_scale_ignored(i):
    return vals(F(i['cm']), unit='km')


@slip('ratio.direct_for_inverse', 'prop_inverse')
def _inverse_as_direct(i):
    a, b, c = F(i['a']), F(i['b']), F(i['c'])
    return vals(b * c / a, unit='hours')


@slip('mcq.work_not_shared', 'prop_inverse')
def _work_not_shared(i):
    return vals(F(i['a']) * F(i['b']), unit='hours')


# ---------------------------------------------------------------------------------------------
# Phase 4 of docs/GCSE_MATHS_VARIETY.md (generators/gcse/maths_mcq_growth.py)
# ---------------------------------------------------------------------------------------------

def _fl(x):
    return Fraction(round(float(x), 10)).limit_denominator(10 ** 10)


def _trig_pair(i):
    """(ratio, function) of the two sides a trig_angle record gives."""
    if i.get('opp') is not None and i.get('adj') is not None:
        return F(i['opp']) / F(i['adj']), 'tan'
    if i.get('opp') is not None and i.get('hyp') is not None:
        return F(i['opp']) / F(i['hyp']), 'sin'
    return F(i['adj']) / F(i['hyp']), 'cos'


def _trig_angle_value(i):
    r, fn = _trig_pair(i)
    g = {'sin': math.asin, 'cos': math.acos, 'tan': math.atan}[fn]
    return math.degrees(g(float(r)))


@slip('mcq.trig_other_angle', 'trig_angle')
def _trig_other_angle(i):
    return vals(_fl(90 - _trig_angle_value(i)))


@slip('mcq.trig_wrong_inverse', 'trig_angle')
def _trig_wrong_inverse(i):
    r, fn = _trig_pair(i)
    out = []
    for name, g in (('sin', math.asin), ('cos', math.acos), ('tan', math.atan)):
        if name != fn and (name == 'tan' or r <= 1):
            out.append(_fl(math.degrees(g(float(r)))))
    return vals(*out)


@slip('mcq.trig_divided', 'trig_side')
def _trig_divided(i):
    if i['known_kind'] != 'hyp':
        return []
    return vals(_fl(float(F(i['known'])) / _sin_cos_tan(i['angle'])['sin' if i['find_kind'] == 'opp' else 'cos']))


@slip('mcq.trig_multiplied', 'trig_side')
def _trig_multiplied(i):
    if i['find_kind'] != 'hyp':
        return []
    return vals(_fl(float(F(i['known'])) * _sin_cos_tan(i['angle'])['sin' if i['known_kind'] == 'opp' else 'cos']))


@slip('mcq.trig_exact_value', 'trig_exact_expr')
def _trig_exact_value(i):
    m = re.fullmatch(r'(\d+) (sin 30|cos 60)° \+ (\d+) tan 45°', str(i['expr']))
    if not m:
        return []
    a, b = F(m.group(1)), F(m.group(3))
    return vals(a + b / 2, (a + b) / 2, a + b)



# Phase 4, the other bank topics ------------------------------------------------------------------

def _pair_of(opt):
    m = re.fullmatch(r'\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)', opt.raw.replace('−', '-'))
    return (F(m.group(1)), F(m.group(2))) if m else None


def _col_is(x, y):
    want = (F(x), F(y))
    return Pred(lambda o: _pair_of(o) == want, f'({want[0]}, {want[1]})')


def _set_is(*t):
    want = sorted(F(v) for v in t)
    return Pred(lambda o: sorted(F(v) for v in re.findall(r'\d+(?:\.\d+)?', o.raw)) == want, ', '.join(map(str, want)))


@slip('pyth.subtracted_for_hyp', 'pyth_dist')
def _dist_subtracted(i):
    dx, dy = F(i['x2']) - F(i['x1']), F(i['y2']) - F(i['y1'])
    return vals(_fl(math.sqrt(abs(dx * dx - dy * dy))))


@slip('mcq.pyth_sum_test', 'pyth_right_set')
def _right_set_sum(i):
    return [_set_is(i['a'], i['b'], F(i['a']) + F(i['b']))]


@slip('mcq.pyth_not_rooted', 'pyth_right_set')
def _right_set_not_rooted(i):
    return [_set_is(i['a'], i['b'], F(i['a']) ** 2 + F(i['b']) ** 2)]


def _ab(i, p='a', q='b'):
    return F(i[p + 'x']), F(i[p + 'y']), F(i[q + 'x']), F(i[q + 'y'])


@slip('mcq.vec_added', 'vec_sub_options')
def _vec_sub_added(i):
    ax, ay, bx, by = _ab(i)
    return [_col_is(ax + bx, ay + by)]


@slip('mcq.vec_order_swapped', 'vec_sub_options')
def _vec_sub_swapped(i):
    ax, ay, bx, by = _ab(i)
    return [_col_is(bx - ax, by - ay)]


@slip('mcq.vec_order', 'vec_ab_options')
def _vec_ab_order(i):
    ax, ay, bx, by = _ab(i)
    return [_col_is(ax - bx, ay - by)]


@slip('mcq.vec_points_added', 'vec_ab_options')
def _vec_ab_added(i):
    ax, ay, bx, by = _ab(i)
    return [_col_is(ax + bx, ay + by)]


@slip('mcq.vec_components_swapped', 'vec_ab_options')
def _vec_ab_swapped(i):
    ax, ay, bx, by = _ab(i)
    return [_col_is(by - ay, bx - ax)]


@slip('mcq.vec_translate_back', 'vec_translate_options')
def _vec_translate_back(i):
    px, py, vx, vy = _ab(i, 'p', 'v')
    return [_col_is(px - vx, py - vy)]


@slip('mcq.vec_components_swapped', 'vec_translate_options')
def _vec_translate_swapped(i):
    px, py, vx, vy = _ab(i, 'p', 'v')
    return [_col_is(px + vy, py + vx)]


@slip('mcq.vec_scalar_missed', 'vec_combo_options')
def _vec_scalar_missed(i):
    m, n = F(i['m']), F(i['n'])
    ax, ay, bx, by = _ab(i)
    sgn = 1 if n > 0 else -1
    return [_col_is(ax + n * bx, ay + n * by), _col_is(m * ax + sgn * bx, m * ay + sgn * by), _col_is(ax + sgn * bx, ay + sgn * by)]


@slip('mcq.vec_added', 'vec_combo_options')
def _vec_combo_added(i):
    m, n = F(i['m']), F(i['n'])
    ax, ay, bx, by = _ab(i)
    return [_col_is(m * ax - n * bx, m * ay - n * by)] if n < 0 else []


def _solve2(i):
    a1, b1, c1, a2, b2, c2 = (F(i[k]) for k in ('a1', 'b1', 'c1', 'a2', 'b2', 'c2'))
    det = a1 * b2 - a2 * b1
    return (c1 * b2 - c2 * b1) / det, (a1 * c2 - a2 * c1) / det


@slip('mcq.sim_other_unknown', 'sim_solve2')
def _sim_other(i):
    x, y = _solve2(i)
    return vals(y if i['ask'] == 'x' else x)


@slip('alg.sign_moved', 'sim_solve2')
def _sim_sign_moved(i):
    """y found from a2 x - y = c2 as c2 - a2 x: the sign of y lost."""
    x, y = _solve2(i)
    return vals(-y) if i['ask'] == 'y' and F(i['b2']) == -1 else []


@slip('mcq.sim_not_divided', 'sim_solve2')
def _sim_not_divided(i):
    """Equal y terms: the difference of the totals taken as the price of one x."""
    return vals(F(i['c1']) - F(i['c2'])) if i['ask'] == 'x' and F(i['b1']) == F(i['b2']) else []


@slip('mcq.sim_rhs_not_multiplied', 'sim_solve2')
def _sim_rhs(i):
    """The second equation multiplied by b1 on the left only, then taken away."""
    a1, b1, c1, a2, b2, c2 = (F(i[k]) for k in ('a1', 'b1', 'c1', 'a2', 'b2', 'c2'))
    if i['ask'] != 'x' or b2 != 1 or a1 == b1 * a2:
        return []
    return vals((c1 - c2) / (a1 - b1 * a2))


@slip('mcq.sim_other_unknown', 'sim_sum_diff')
def _sum_diff_other(i):
    s, d = F(i['s']), F(i['d'])
    return vals((s - d) / 2 if i['ask'] == 'larger' else (s + d) / 2)


@slip('mcq.sim_not_halved', 'sim_sum_diff')
def _sum_diff_not_halved(i):
    s, d = F(i['s']), F(i['d'])
    return vals(s + d if i['ask'] == 'larger' else s - d)


@slip('alg.lin_wrong_inverse', 'eq_div_two_step')
def _div_wrong_inverse(i):
    return vals((F(i['c']) - F(i['b'])) / F(i['a']))


@slip('alg.lin_sign_moved', 'eq_div_two_step')
def _div_sign_moved(i):
    return vals(F(i['a']) * (F(i['c']) + F(i['b'])))


@slip('eq.think_undo_order', 'eq_div_two_step')
def _div_undo_order(i):
    return vals(F(i['a']) * F(i['c']) - F(i['b']))


@slip('alg.lin_bracket_partial', 'eq_bracket_both')
def _bracket_partial(i):
    k, p, c, d = (F(i[n]) for n in 'kpcd')
    return vals((d - p) / (k - c))


@slip('alg.lin_sign_moved', 'eq_bracket_both')
def _bracket_sign_moved(i):
    k, p, c, d = (F(i[n]) for n in 'kpcd')
    return vals((d - k * p) / (k + c), (d + k * p) / (k - c))


_UNDO_OP = {'+': lambda v, n: v - n, '-': lambda v, n: v + n, '*': lambda v, n: v / n, '/': lambda v, n: v * n}
_DO_OP = {'+': lambda v, n: v + n, '-': lambda v, n: v - n, '*': lambda v, n: v * n, '/': lambda v, n: v / n}


@slip('eq.think_undo_order', 'eq_think')
def _think_order(i):
    v = F(i['result'])
    for op, n in i['steps']:                      # undone first step first
        v = _UNDO_OP[op](v, F(n))
    return vals(v)


@slip('eq.think_wrong_inverse', 'eq_think')
def _think_inverse(i):
    v = F(i['result'])
    for op, n in reversed(i['steps']):            # an added number added again, a taken away one taken away again
        v = (_DO_OP if op in '+-' else _UNDO_OP)[op](v, F(n))
    return vals(v)


def _ineq_is(op, bound):
    def test(o):
        m = re.fullmatch(r'x\s*(<|>|≤|≥)\s*(-?\d+(?:/\d+)?)', o.raw.replace('−', '-'))
        return bool(m) and m.group(1) == op and F(m.group(2)) == F(bound)
    return Pred(test, f'x {op} {bound}')


_FLIP_OP = {'<': '>', '>': '<', '≤': '≥', '≥': '≤'}


@slip('mcq.ineq_flipped', 'ineq_linear_options')
def _ineq_flipped(i):
    a, b, c = F(i['a']), F(i['b']), F(i['c'])
    return [_ineq_is(_FLIP_OP[i['op']], (c - b) / a)]


@slip('mcq.eq_not_divided', 'ineq_linear_options')
def _ineq_not_divided(i):
    return [_ineq_is(i['op'], F(i['c']) - F(i['b']))]


@slip('alg.lin_sign_moved', 'ineq_linear_options')
def _ineq_sign_moved(i):
    return [_ineq_is(i['op'], (F(i['c']) + F(i['b'])) / F(i['a']))]


def _terms_of(text):
    t = text.replace('−', '-').replace(' ', '')
    if not re.fullmatch(r'[+-]?\d*[a-z](?:[+-]\d*[a-z])*', t):
        return None
    out = {}
    for sign, num, letter in re.findall(r'([+-]?)(\d*)([a-z])', t):
        k = int(num) if num else 1
        out[letter] = out.get(letter, 0) + (-k if sign == '-' else k)
    return {v: k for v, k in out.items() if k}


@slip('mcq.alg_sign_ignored', 'alg_collect_options')
def _collect_sign_ignored(i):
    want = {}
    for k, v in i['terms']:
        want[v] = want.get(v, 0) + abs(int(k))
    return [Pred(lambda o: _terms_of(o.raw) == want, 'every term added')]


@slip('mcq.alg_unlike_added', 'alg_collect_options')
def _collect_unlike(i):
    total = sum(int(k) for k, _ in i['terms'])
    letters = sorted({v for _, v in i['terms']})

    def test(o):
        m = re.fullmatch(r'(\d+)([a-z])([a-z])', o.raw.replace(' ', ''))
        return bool(m) and int(m.group(1)) == total and sorted(m.group(2, 3)) == letters
    return [Pred(test, f'{total}{"".join(letters)}')]


@slip('mcq.sub_square_whole', 'alg_subst_sq')
def _subst_square_whole(i):
    a, x, b, y = (F(i[n]) for n in 'axby')
    return vals((a * x) ** 2 + b * y)


@slip('bidmas.power_multiplied', 'alg_subst_sq')
def _subst_power_multiplied(i):
    a, x, b, y = (F(i[n]) for n in 'axby')
    return vals(2 * a * x + b * y)


@slip('bidmas.left_to_right', 'bid_power_term')
def _power_term_ltr(i):
    a, b, c = (F(i[n]) for n in 'abc')
    return vals((a + b) * c * c)


@slip('mcq.bid_power_first', 'bid_power_term')
def _power_term_whole(i):
    a, b, c = (F(i[n]) for n in 'abc')
    return vals(a + (b * c) ** 2)


@slip('bidmas.power_multiplied', 'bid_power_term')
def _power_term_times_two(i):
    a, b, c = (F(i[n]) for n in 'abc')
    return vals(a + 2 * b * c)


@slip('bidmas.left_to_right', 'bid_sub_div')
def _sub_div_ltr(i):
    a, b, c = (F(i[n]) for n in 'abc')
    return vals((a - b) / c)


@slip('mcq.isos_not_halved', 'ang_isos_base')
def _isos_not_halved(i):
    return vals(180 - F(i['apex']))


@slip('mens.full_rectangle', 'mens_tri_area_slant')
def _tri_slant_rectangle(i):
    return vals(F(i['b']) * F(i['h']))


@slip('mcq.mens_slant_height', 'mens_tri_area_slant')
def _tri_slant_used(i):
    return vals(F(i['b']) * F(i['slant']) / 2)


@slip('mcq.cm_formula_upside', 'cm_mass_from_density')
def _density_upside(i):
    d, v = F(i['density']), F(i['volume'])
    return vals(v / d, d / v)


@slip('ratio.scale_direction', 'loci_map_real')
def _map_divided(i):
    return vals(F(i['map_cm']) / F(i['cm_per']))


@slip('ratio.additive', 'loci_map_real')
def _map_added(i):
    return vals(F(i['map_cm']) + F(i['cm_per']))


def _dist2(i, o):
    p = _pair_of(o)
    return None if p is None else (p[0] - F(i['ax'])) ** 2 + (p[1] - F(i['ay'])) ** 2


@slip('mens.whole_circle', 'loci_graze')
def _graze_whole(i):
    return vals(_fl(math.pi * float(F(i['radius'])) ** 2)) if F(i['angle']) != 360 else []


@slip('mens.arc_formula', 'loci_graze')
def _graze_arc(i):
    return vals(_fl(float(F(i['angle'])) / 360 * 2 * math.pi * float(F(i['radius']))))


@slip('dec.whole_minus_decimal', 'dec_whole_minus')
def _whole_minus_digits_kept(i):
    """No zeros written: the whole parts taken away and the decimal digits brought down."""
    w, d = F(i['w']), F(i['d'])
    whole = d.numerator // d.denominator
    return vals(w - whole + (d - whole))


@slip('mcq.seq_term_for_position', 'seq_position')
def _seq_term_in_rule(i):
    return vals(F(i['a']) * F(i['term']) + F(i['b']))


@slip('mcq.seq_not_divided', 'seq_position')
def _seq_not_divided(i):
    return vals(F(i['term']) - F(i['b']))


@slip('alg.lin_sign_moved', 'seq_position')
def _seq_sign_moved(i):
    return vals((F(i['term']) + F(i['b'])) / F(i['a']))


@slip('mcq.index_power_added', 'num_index_pow')
def _index_power_added(i):
    return vals(F(i['base']) ** (int(i['a']) + int(i['b'])))


@slip('mcq.index_base_changed', 'num_index_pow')
def _index_pow_base(i):
    return vals((F(i['base']) * int(i['b'])) ** int(i['a']))


@slip('mcq.est_one_rounded', 'num_estimate_product_1sf')
def _estimate_one_rounded(i):
    a, b = F(i['a']), F(i['b'])
    ra, rb = F(float(f"{float(a):.1g}")), F(float(f"{float(b):.1g}"))
    return vals(ra * b, a * rb)


@slip('mcq.bounds_full_unit', 'num_bounds_area_upper')
def _area_upper_full(i):
    u = F(i['unit'])
    return vals((F(i['length']) + u) * (F(i['width']) + u))


@slip('mcq.bounds_signs', 'num_bounds_area_upper')
def _area_upper_signs(i):
    h = F(i['unit']) / 2
    return vals((F(i['length']) - h) * (F(i['width']) - h))


@slip('mcq.bounds_product_once', 'num_bounds_area_upper')
def _area_upper_once(i):
    return vals(F(i['length']) * F(i['width']) + F(i['unit']) / 2)


@slip('mcq.prop_k_only', 'prop_direct')
def _direct_k(i):
    return vals(F(i['y1']) / F(i['x1']))


@slip('mcq.prop_k_only', 'prop_square')
def _square_k(i):
    return vals(F(i['y1']) / F(i['x1']) ** 2)


@slip('mcq.prop_k_only', 'prop_inverse_xy')
def _inverse_k(i):
    return vals(F(i['y1']) * F(i['x1']))


@slip('ratio.direct_for_inverse', 'prop_inverse_xy')
def _inverse_as_direct_xy(i):
    return vals(F(i['y1']) * F(i['x2']) / F(i['x1']))


@slip('mcq.ratio_given_amount', 'ratio_find_missing')
def _missing_given(i):
    return vals(F(i['known']))


@slip('ratio.additive', 'ratio_find_missing')
def _missing_additive(i):
    return vals(F(i['known']) + F(i['b']) - F(i['a']))


@slip('fn.composite_order', 'fn_solve_fg')
def _fg_as_gf(i):
    a, b, c, d, k = (F(i[n]) for n in 'abcdk')
    return vals(((k - d) / c - b) / a)


@slip('mcq.fn_inner_missed', 'fn_solve_fg')
def _fg_inner_missed(i):
    return vals((F(i['k']) - F(i['b'])) / F(i['a']))


@slip('mcq.sim_point_one_graph', 'gsim_point_both_options')
def _point_one_line(i):
    m1, c1, m2, c2 = (F(i[n]) for n in ('m1', 'c1', 'm2', 'c2'))

    def test(o):
        p = _pair_of(o)
        if p is None:
            return False
        on1, on2 = p[1] == m1 * p[0] + c1, p[1] == m2 * p[0] + c2
        return on1 != on2
    return [Pred(test, 'a point on one line only')]


@slip('mcq.gsim_y_for_x', 'gsim_cross_horizontal')
def _cross_y(i):
    return vals(F(i['k']))


@slip('alg.sign_moved', 'gsim_cross_horizontal')
def _cross_sign(i):
    return vals((F(i['k']) + F(i['c'])) / F(i['m']))


def _quad_of(o):
    t = o.raw.replace('−', '-').replace(' ', '').replace('\\(', '').replace('\\)', '')
    m = re.fullmatch(r'x\^2(?:([+-])(\d*)x)?(?:([+-])(\d+))?=0', t)
    if not m:
        return None
    p = 0 if m.group(1) is None else (-1 if m.group(1) == '-' else 1) * int(m.group(2) or 1)
    q = 0 if m.group(3) is None else (-1 if m.group(3) == '-' else 1) * int(m.group(4))
    return F(p), F(q)


@slip('alg.sign_moved', 'qsim_rearrange_options')
def _rearrange_sign(i):
    c, m, k = F(i['c']), F(i['m']), F(i['k'])
    wrong = [(m, c - k), (-m, c + k)]                       # the x term or the number moved without its sign changing
    return [Pred(lambda o: _quad_of(o) in wrong, 'one moved term with its sign kept')]


def _space_hits(i):
    """(hits, outcomes) for a sum sample space and an event worded as the generators word it, or None."""
    n1, n2 = int(i['n1']), int(i['n2'])
    if i['op'] != 'sum':
        return None
    w = i['event_word']
    tests = [(r'equal to (\d+)', lambda v, k: v == k), (r'more than (\d+)', lambda v, k: v > k),
             (r'less than (\d+)', lambda v, k: v < k), (r'a multiple of (\d+)', lambda v, k: v % k == 0)]
    fixed = {'an even number': lambda v: v % 2 == 0, 'an odd number': lambda v: v % 2 == 1,
             'a prime number': lambda v: v > 1 and all(v % d for d in range(2, math.isqrt(v) + 1)),
             'a square number': lambda v: math.isqrt(v) ** 2 == v}
    test = fixed.get(w)
    if test is None:
        for pat, fn in tests:
            m = re.fullmatch(pat, w)
            if m:
                test = (lambda fn, k: lambda v: fn(v, k))(fn, int(m.group(1)))
                break
    if test is None:
        return None
    totals = [a + b for a in range(1, n1 + 1) for b in range(1, n2 + 1)]
    return sum(1 for v in totals if test(v)), len(totals)


@slip('mcq.prob_outcomes_added', 'prob_sample_space')
def _space_added(i):
    """The count of cells that fit, over n1 + n2 outcomes in place of n1 n2."""
    p = _space_hits(i)
    return vals(F(p[0]) / (int(i['n1']) + int(i['n2']))) if p else []


@slip('mcq.prob_complement_given', 'prob_sample_space')
def _space_complement(i):
    p = _space_hits(i)
    return vals(1 - F(p[0]) / p[1]) if p else []


@slip('mcq.two_way_whole_table', 'stats_two_way_read')
def _two_way_whole(i):
    return vals(sum(F(v) for row in i['cells'] for v in row)) if i['ask'] != 'all' else []


@slip('mcq.elev_all_cubes', 'mens_front_elevation')
def _elev_all(i):
    return vals(sum(F(v) for row in i['grid'] for v in row))


@slip('mcq.elev_side_view', 'mens_front_elevation')
def _elev_side(i):
    return vals(sum(max(F(v) for v in row) for row in i['grid']))


@slip('mcq.elev_plan_area', 'mens_front_elevation')
def _elev_plan(i):
    return vals(len(i['grid']) * len(i['grid'][0]))


@slip('mcq.vec_point_ignored', 'vec_translate_options')
def _translate_vector_only(i):
    return [_col_is(i['vx'], i['vy'])]


@slip('mcq.think_result_given', 'eq_think')
def _think_result(i):
    return vals(F(i['result']))


@slip('mcq.bid_division_skipped', 'bid_sub_div')
def _sub_div_skipped(i):
    return vals(F(i['a']) - F(i['b']))


@slip('mcq.mens_lengths_added', 'mens_tri_area_slant')
def _tri_lengths_added(i):
    return vals(F(i['b']) + F(i['h']) + F(i['slant']))


@slip('mcq.loci_on_edge', 'loci_within_options')
def _within_edge(i):
    return [Pred(lambda o: _dist2(i, o) == F(i['r']) ** 2, 'a point exactly r away')]


@slip('mcq.loci_square', 'loci_within_options')
def _within_square(i):
    r = F(i['r'])

    def test(o):
        p, d2 = _pair_of(o), _dist2(i, o)
        return p is not None and d2 > r * r and abs(p[0] - F(i['ax'])) < r and abs(p[1] - F(i['ay'])) < r
    return [Pred(test, 'a point less than r across and up, but more than r away')]


@slip('mcq.circ_stopped_at_centre', 'circ_centre_isos')
def _centre_isos_stopped(i):
    return vals(2 * F(i['acb']))


@slip('mcq.circ_isos_not_halved', 'circ_centre_isos')
def _centre_isos_not_halved(i):
    return vals(180 - 2 * F(i['acb']))


@slip('mcq.circ_tangent_angle_only', 'circ_tangent_oab')
def _tangent_pab(i):
    return vals((180 - F(i['p'])) / 2)


@slip('mcq.circ_centre_for_oab', 'circ_tangent_oab')
def _tangent_aob(i):
    return vals(180 - F(i['p']))


@slip('mcq.circ_not_doubled', 'circ_reflex')
def _reflex_not_doubled(i):
    return vals(360 - F(i['arc']))


@slip('sim.direction', 'sim_missing_side')
def _missing_side_inverted(i):
    return vals(F(i['other']) * F(i['small']) / F(i['big']))


@slip('ratio.additive', 'sim_missing_side')
def _missing_side_added(i):
    return vals(F(i['other']) + F(i['big']) - F(i['small']))


@slip('unit.not_converted', 'sim_model_length')
def _model_cm(i):
    return vals(F(i['model_cm']) * F(i['scale']))


@slip('sim.direction', 'sim_model_length')
def _model_divided(i):
    return vals(F(i['model_cm']) / F(i['scale']))


@slip('ratio.additive', 'sim_model_length')
def _model_added(i):
    return vals(F(i['model_cm']) + F(i['scale']))


@slip('bidmas.power_multiplied', 'surds_square')
def _surd_square_doubled(i):
    return vals(2 * F(i['k']) * F(i['r']))


@slip('mcq.surd_square_of_root', 'surds_square')
def _surd_square_root_squared(i):
    return vals(F(i['k']) ** 2 * F(i['r']) ** 2)


def _rotated(x, y, quarters):
    for _ in range(quarters % 4):
        x, y = y, -x
    return x, y


_QUARTERS = {'90 clockwise': 1, '180': 2, '90 anticlockwise': 3}


@slip('mcq.trans_turn_direction', 'trans_rotate_point')
def _rotate_other_way(i):
    q = _QUARTERS[i['turn']]
    return [_col_is(*_rotated(F(i['px']), F(i['py']), 4 - q))] if q != 2 else []


@slip('mcq.trans_swapped_only', 'trans_rotate_point')
def _rotate_swapped(i):
    return [_col_is(i['py'], i['px'])] if i['turn'] != '180' else []


@slip('mcq.trans_one_sign', 'trans_rotate_point')
def _rotate_one_sign(i):
    x, y = F(i['px']), F(i['py'])
    return [_col_is(-x, y), _col_is(x, -y)] if i['turn'] == '180' else []


@slip('mcq.trans_centre_ignored', 'trans_enlarge_point')
def _enlarge_from_origin(i):
    k = F(i['k'])
    return [_col_is(k * F(i['px']), k * F(i['py']))]


@slip('mcq.trans_from_point', 'trans_enlarge_point')
def _enlarge_from_point(i):
    k, px, py, cx, cy = (F(i[n]) for n in ('k', 'px', 'py', 'cx', 'cy'))
    return [_col_is(px + k * (px - cx), py + k * (py - cy))]

# ---------------------------------------------------------------------------------------------
# Fixed bank questions (BANK_WHY rows)
# ---------------------------------------------------------------------------------------------

def eval_expr(expr):
    """Exact value (Fraction) of a small arithmetic expression: numbers, + - * / **, unary minus, int() (truncation)."""
    import ast
    import operator

    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
           ast.Pow: operator.pow}

    def go(node):
        if isinstance(node, ast.Expression):
            return go(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return F(repr(node.value))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -go(node.operand)
        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            a, b = go(node.left), go(node.right)
            if isinstance(node.op, ast.Pow):
                if b.denominator != 1:
                    raise ValueError('fractional power')
                return a ** int(b)
            return ops[type(node.op)](a, b)
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == 'int'
                and len(node.args) == 1):
            return F(math.trunc(go(node.args[0])))
        raise ValueError(f'unsupported expression {expr!r}')

    return go(ast.parse(expr, mode='eval'))


def verify_bank_row(row, items):
    """(ok, why) for one ``BANK_WHY`` row against the bank items (dicts with q, opts, ans): the question exists with the
    stated key, the distractor is one of its options, and (when the row gives the slip as an expression) the distractor
    is what the expression gives, to the places it prints."""
    note_id, question, key_text, option, expr = row
    found = False
    for item in items:
        if item.get('q') != question:
            continue
        opts = {str(o)[0]: str(o)[3:] for o in item.get('opts') or []}
        if opts.get(str(item.get('ans', '')).strip().upper()[:1]) != key_text:
            continue
        if option in opts.values() and option != key_text:
            found = True
            break
    if not found:
        return False, 'no bank item has this question, this key and this distractor'
    if expr is None:
        return True, ''
    opt = read(re.sub(r'[°²]', '', option))        # degrees and square units: Phase 5 angle and area rows
    if opt.kind != 'num' or opt.value is None:
        return False, 'the distractor is not a plain number, so an expression cannot check it'
    try:
        got = eval_expr(expr)
    except (ValueError, ZeroDivisionError, SyntaxError) as exc:
        return False, f'the expression does not work out ({exc})'
    if half_up(got, opt.dp) != opt.value:
        return False, f'{expr} gives {float(got):g}, not {option}'
    return True, ''


def bank_row_pin(row, note_text):
    """A short hash of a reviewed row and the words of its note: change either and the pin in the smoke must be re-reviewed."""
    import hashlib
    return hashlib.sha1('\x1f'.join([*(str(x) for x in row), note_text]).encode()).hexdigest()[:10]
