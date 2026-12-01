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


# ---------------------------------------------------------------------------------------------
# European School maths, the European School's own kinds (docs/EURSC_MATHS_S4_S5_PLAN.md, Phase 2)
#
# The generators are generators/eursc/maths_kinds_algebra.py, _geometry.py and _stats.py. Each slip below works out,
# from the recorded inputs alone, what the slip its note names gives; text options (a point, a list, a set of
# roots, an expression) are compared through small readers written here.
# ---------------------------------------------------------------------------------------------

_Q = Fraction
_ES_MINUS = str.maketrans({'−': '-', '–': '-'})
_ES_SUPERS = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻', '0123456789-')


def _es_text(o):
    return str(o.raw).translate(_ES_MINUS).strip()


def _es_point(o):
    m = re.fullmatch(r'\(\s*(-?[\d./]+)\s*,\s*(-?[\d./]+)\s*\)', _es_text(o))
    return None if not m else (_Q(m.group(1)), _Q(m.group(2)))


def _es_point_is(*targets):
    want = [tuple(_Q(v) for v in t) for t in targets]
    return [Pred(lambda o: _es_point(o) in want, f'the point {want}')]


def _es_roots(o):
    out = set()
    for part in re.split(r'\s*\bor\b\s*', _es_text(o)):
        part = re.sub(r'^x\s*=\s*', '', part.strip())
        try:
            out.add(_Q(part.replace(' ', '')))
        except (ValueError, ZeroDivisionError):
            return None
    return out


def _es_roots_are(*roots):
    want = {_Q(r) for r in roots}
    return [Pred(lambda o: _es_roots(o) == want, f'the roots {sorted(str(r) for r in want)}')]


def _es_list_is(values):
    want = [int(v) for v in values]
    return [Pred(lambda o: [int(s) for s in re.findall(r'\d+', _es_text(o))] == want and '/' not in o.raw, f'the list {want}')]


def _es_expr_value(o):
    t = _es_text(o).replace('²', '**2').replace('×', '*')
    if not re.fullmatch(r'[\d\s+\-*()]+', t):
        return None
    try:
        return eval_expr(t)
    except (ValueError, ZeroDivisionError, SyntaxError):
        return None


def _es_expr_is(value):
    return [Pred(lambda o: _es_expr_value(o) == _Q(value), f'a calculation worth {value}')]


def _es_poly(o):
    t = _es_text(o).translate(_ES_SUPERS).replace(' ', '')
    t = re.sub(r'x(\d+)', r'x^\1', t)
    out = {}
    for term in re.findall(r'[+-]?[^+-]+', t):
        m = re.fullmatch(r'([+-]?)(\d*)(x(?:\^(\d+))?)?', term)
        if not m or (not m.group(2) and not m.group(3)):
            return None
        c = _Q(int(m.group(2))) if m.group(2) else _Q(1)
        c = -c if m.group(1) == '-' else c
        n = 0 if not m.group(3) else int(m.group(4) or 1)
        out[n] = out.get(n, 0) + c
    return {n: c for n, c in out.items() if c}


def _es_poly_is(coeffs):
    want = {n: _Q(c) for n, c in coeffs.items() if c}
    return [Pred(lambda o: _es_poly(o) == want, f'the polynomial {want}')]


def _es_line(o):
    t = _es_text(o).replace(' ', '')
    if not t.endswith('=0'):
        return None
    out = {'x': _Q(0), 'y': _Q(0), '': _Q(0)}
    for sign, coef, var in re.findall(r'([+-]?)(\d*)([xy]?)', t[:-2]):
        if not coef and not var:
            continue
        v = _Q(int(coef)) if coef else _Q(1)
        out[var] += -v if sign == '-' else v
    return out['x'], out['y'], out['']


def _es_line_like(*coeffs):
    """The option is the line a*x + b*y + c = 0, up to a non-zero multiple."""
    ref = tuple(_Q(c) for c in coeffs)

    def test(o):
        got = _es_line(o)
        if got is None:
            return False
        i = next(j for j, r in enumerate(ref) if r)
        if not got[i]:
            return False
        lam = got[i] / ref[i]
        return all(g == lam * r for g, r in zip(got, ref))
    return [Pred(test, f'the line {ref}')]


def _es_formula(o):
    """(kind, constant) of 'y = 3x', 'y = 36/x', 'y = x/1.5', 'y = x + 9', 'y = x − 2'."""
    t = _es_text(o).replace(' ', '')
    for kind, pat in (('direct', r'y=([\d.]*)x'), ('inverse', r'y=([\d.]+)/x'), ('divide', r'y=x/([\d.]+)'),
                      ('add', r'y=x([+-][\d.]+)')):
        m = re.fullmatch(pat, t)
        if m:
            return kind, _Q(m.group(1) or 1)
    return None


def _es_formula_is(kind, const):
    return [Pred(lambda o: _es_formula(o) == (kind, _Q(const)), f'the formula {kind} {const}')]


def _es_interval(o):
    m = re.fullmatch(r'\s*(-?\d+)\s*≤\s*x\s*<\s*(-?\d+)\s*', _es_text(o))
    return None if not m else (int(m.group(1)), int(m.group(2)))


def _es_interval_is(lo, width):
    return [Pred(lambda o: _es_interval(o) == (lo, lo + width), f'the class from {lo}')]


def _es_sqrt(n, dp):
    from decimal import ROUND_HALF_UP, Decimal, localcontext
    n = _Q(n)
    with localcontext() as ctx:
        ctx.prec = 40
        root = (Decimal(n.numerator) / Decimal(n.denominator)).sqrt()
        return _Q(str(root.quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP)))


def _es_isqrt(x):
    x = _Q(x)
    a, b = math.isqrt(x.numerator), math.isqrt(x.denominator)
    return _Q(a, b) if a * a == x.numerator and b * b == x.denominator else None


# number --------------------------------------------------------------------------------------

@slip('mcq.es_exact_rounded', 'es_exact_side')
def _es_exact_rounded(i):
    return [Pred(lambda o: o.kind == 'num' and o.dp > 0 and o.value == _es_sqrt(i['area'], o.dp), 'a rounding of the root')]


@slip('mcq.es_root_halved', 'es_exact_side')
def _es_root_halved(i):
    return vals(_Q(i['area'], 2))


def _es_sigma_terms(i):
    return [i['a'] * k ** i['power'] + i['b'] for k in range(i['lo'], i['hi'] + 1)]


@slip('mcq.es_sigma_first_missed', 'es_sigma')
def _es_sigma_first(i):
    t = _es_sigma_terms(i)
    return vals(sum(t) - t[0])


@slip('mcq.es_sigma_constant_once', 'es_sigma')
def _es_sigma_once(i):
    t = _es_sigma_terms(i)
    return vals(sum(t) - i['b'] * (len(t) - 1))


@slip('mcq.es_sigma_last_term', 'es_sigma')
def _es_sigma_last(i):
    return vals(_es_sigma_terms(i)[-1])


_ES_SETS = ('ℕ', 'ℤ', 'ℚ', 'ℝ')


def _es_set_index(i):
    form = i['form']
    if form in ('int', 'frac', 'decimal'):
        x = _Q(i['value']) if form == 'int' else _Q(i['p'], i['q']) if form == 'frac' else _Q(str(i['decimal_word']).translate(_ES_MINUS))
        return 2 if x.denominator != 1 else 0 if x >= 0 else 1
    if form == 'root':
        r = _es_isqrt(i['rad'])
        return 3 if r is None else 0 if i.get('sign', 1) > 0 else 1
    return 3


@slip('mcq.es_set_not_smallest', 'es_number_set')
def _es_set_bigger(i):
    k = _es_set_index(i)
    return [Pred(lambda o: o.raw in _ES_SETS[k + 1:], 'a bigger set')]


@slip('mcq.es_set_too_small', 'es_number_set')
def _es_set_smaller(i):
    k = _es_set_index(i)
    return [Pred(lambda o: o.raw in _ES_SETS[:k], 'a smaller set')]


@slip('mcq.es_root_sign', 'es_abs_root')
def _es_root_sign(i):
    return vals(i['a'] - i['b'])


@slip('mcq.es_root_not_taken', 'es_abs_root')
def _es_root_not_taken(i):
    return vals((i['a'] - i['b']) ** 2)


@slip('mcq.es_root_sign_inside', 'es_abs_root')
def _es_root_inside(i):
    return vals(abs(i['a'] + i['b']))


# proportion ----------------------------------------------------------------------------------

def _es_prop(i):
    x1, y1, x2 = _Q(i['x1']), _Q(i['y1']), _Q(i['x2'])
    return i['kind'], x1, y1, x2


@slip('mcq.es_prop_direct_for_inverse', 'es_prop_value', 'es_prop_graph')
def _es_prop_direct(i):
    kind, x1, y1, x2 = _es_prop(i)
    return vals(y1 / x1 * x2) if kind == 'inverse' else []


@slip('mcq.es_prop_inverse_for_direct', 'es_prop_value', 'es_prop_graph')
def _es_prop_inverse(i):
    kind, x1, y1, x2 = _es_prop(i)
    return vals(y1 * x1 / x2) if kind == 'direct' else []


@slip('mcq.prop_k_only', 'es_prop_value', 'es_prop_graph')
def _es_prop_k(i):
    kind, x1, y1, x2 = _es_prop(i)
    return vals(y1 / x1 if kind == 'direct' else y1 * x1)


@slip('mcq.es_prop_added', 'es_prop_value', 'es_prop_graph')
def _es_prop_added(i):
    kind, x1, y1, x2 = _es_prop(i)
    return vals(y1 + x2 - x1)


def _es_table(i):
    xs, ys = [_Q(x) for x in i['xs']], [_Q(y) for y in i['ys']]
    direct = len({y / x for x, y in zip(xs, ys)}) == 1
    return xs[0], ys[0], direct


@slip('mcq.es_formula_kind', 'es_prop_formula')
def _es_formula_kind(i):
    x1, y1, direct = _es_table(i)
    return _es_formula_is('inverse', x1 * y1) if direct else _es_formula_is('direct', y1 / x1)


@slip('mcq.es_formula_first_column', 'es_prop_formula')
def _es_formula_first(i):
    x1, y1, _direct = _es_table(i)
    return _es_formula_is('add', y1 - x1)


@slip('mcq.es_formula_ratio_inverted', 'es_prop_formula')
def _es_formula_inverted(i):
    x1, y1, direct = _es_table(i)
    return _es_formula_is('divide', y1 / x1) if direct else []


@slip('mcq.es_formula_constant_kind', 'es_prop_formula')
def _es_formula_constant(i):
    x1, y1, direct = _es_table(i)
    return [] if direct else _es_formula_is('direct', x1 * y1)


# lines and functions -------------------------------------------------------------------------

def _es_line_ref(i):
    # y = (r/s)x + p  <=>  r x - s y + s p = 0
    return _Q(i['m_num']), _Q(-i['m_den']), _Q(i['p'] * i['m_den'])


@slip('mcq.es_line_y_sign', 'es_line_same')
def _es_line_y(i):
    a, b, c = _es_line_ref(i)
    return _es_line_like(a, -b, c)


@slip('mcq.es_line_constant_sign', 'es_line_same')
def _es_line_c(i):
    a, b, c = _es_line_ref(i)
    return _es_line_like(a, b, -c)


@slip('mcq.es_line_swapped', 'es_line_same')
def _es_line_swap(i):
    a, b, c = _es_line_ref(i)
    return _es_line_like(-b, -a, c)


@slip('mcq.es_fn_repeated_x', 'es_which_function')
def _es_fn_repeated(i):
    def repeated(o):
        pairs = re.findall(r'\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)', _es_text(o))
        seen = {}
        for x, y in pairs:
            if x in seen and seen[x] != y:
                return True
            seen.setdefault(x, y)
        return False
    return [Pred(repeated, 'an x with two values of y')]


# polynomials, identities, Pascal's triangle --------------------------------------------------

def _es_collect(terms):
    out = {}
    for c, n in terms:
        out[n] = out.get(n, 0) + c
    return {n: c for n, c in out.items() if c}


@slip('mcq.es_deg_coefficient', 'es_poly_degree', 'es_poly_degree_xy')
def _es_deg_coef(i):
    return vals(max(abs(t[0]) for t in i['terms']))


@slip('mcq.es_deg_terms', 'es_poly_degree', 'es_poly_degree_xy')
def _es_deg_terms(i):
    return vals(len(i['terms']))


@slip('mcq.es_deg_first_term', 'es_poly_degree')
def _es_deg_first(i):
    return vals(i['terms'][0][1])


@slip('mcq.es_deg_not_collected', 'es_poly_degree')
def _es_deg_raw(i):
    return vals(max(n for _, n in i['terms']))


@slip('mcq.es_deg_one_variable', 'es_poly_degree_xy')
def _es_deg_one(i):
    return vals(max(e for _, exps in i['terms'] for e in exps))


@slip('mcq.es_coeff_power', 'es_poly_coeff')
def _es_coeff_power(i):
    return vals(i['power'])


@slip('mcq.es_coeff_sign', 'es_poly_coeff')
def _es_coeff_sign(i):
    return vals(-_es_collect(i['terms']).get(i['power'], 0))


@slip('mcq.es_coeff_not_collected', 'es_poly_coeff')
def _es_coeff_first(i):
    return vals(next(c for c, n in i['terms'] if n == i['power']))


@slip('mcq.es_coeff_wrong_term', 'es_poly_coeff')
def _es_coeff_other(i):
    return vals(*[c for c, n in i['terms'] if n != i['power']])


@slip('mcq.es_coeff_one_product', 'es_poly_product_coeff')
def _es_coeff_one(i):
    (a, b), (c, d, _e) = i['p'], i['q']
    return vals(a * d, b * c)


@slip('mcq.es_coeff_wrong_term', 'es_poly_product_coeff')
def _es_coeff_cube(i):
    (a, _b), (c, _d, _e) = i['p'], i['q']
    return vals(a * c)


def _es_base(i):
    x, y = i['x'], i['y']
    return _Q(x + y, 2), _Q(y - x, 2)


@slip('mcq.es_identity_unsquared', 'es_identity_product')
def _es_id_unsq(i):
    base, d = _es_base(i)
    return _es_expr_is(base * base - d)


@slip('mcq.es_identity_sign', 'es_identity_product')
def _es_id_sign(i):
    base, d = _es_base(i)
    return _es_expr_is(base * base + d * d)


@slip('mcq.es_identity_square', 'es_identity_product')
def _es_id_square(i):
    return _es_expr_is(i['x'] ** 2)


def _es_round_ten(x):
    base = int(round(x / 10.0)) * 10
    return base, x - base


@slip('mcq.es_square_two_terms', 'es_identity_square')
def _es_sq_two(i):
    base, d = _es_round_ten(i['x'])
    return _es_expr_is(base * base + d * d)


@slip('mcq.es_square_middle_once', 'es_identity_square')
def _es_sq_once(i):
    base, d = _es_round_ten(i['x'])
    return _es_expr_is(base * base + base * d + d * d)


@slip('mcq.es_square_middle_sign', 'es_identity_square')
def _es_sq_sign(i):
    base, d = _es_round_ten(i['x'])
    return _es_expr_is(base * base - 2 * base * d + d * d)


def _es_row(n):
    return [math.comb(n, k) for k in range(n + 1)]


@slip('mcq.es_pascal_end_missing', 'es_pascal_next')
def _es_pascal_ends(i):
    return _es_list_is(_es_row(len(i['row']))[1:-1])


@slip('mcq.es_pascal_row_above', 'es_pascal_next')
def _es_pascal_above(i):
    return _es_list_is(_es_row(len(i['row']) - 2))


@slip('mcq.es_pascal_two_rows', 'es_pascal_next')
def _es_pascal_two(i):
    return _es_list_is(_es_row(len(i['row']) + 1))


@slip('mcq.es_pascal_row_above', 'es_binom_coeff')
def _es_binom_above(i):
    n, k, a, b = i['n'], i['k'], i['a'], i['b']
    return vals(math.comb(n - 1, k) * a ** k * b ** (n - k))


@slip('mcq.es_pascal_row_below', 'es_binom_coeff')
def _es_binom_below(i):
    return vals(math.comb(i['n'] + 1, i['k']))


@slip('mcq.es_binom_times', 'es_binom_coeff')
def _es_binom_times(i):
    return vals(i['n'] * i['k'])


@slip('mcq.es_binom_powers_missed', 'es_binom_coeff')
def _es_binom_missed(i):
    return vals(math.comb(i['n'], i['k']))


@slip('mcq.es_binom_power_once', 'es_binom_coeff')
def _es_binom_once(i):
    return vals(math.comb(i['n'], i['k']) * i['a'] * i['b'])


@slip('mcq.es_binom_other_term', 'es_binom_coeff')
def _es_binom_other(i):
    n, k, a, b = i['n'], i['k'], i['a'], i['b']
    return vals(math.comb(n, n - k) * a ** (n - k) * b ** k)


def _es_expansion(n, coef):
    return {k: coef(k) for k in range(n + 1)}


@slip('mcq.es_binom_ends_only', 'es_binom_expand')
def _es_exp_ends(i):
    n, a, b = i['n'], i['a'], i['b']
    return _es_poly_is({n: a ** n, 0: b ** n})


@slip('mcq.es_binom_no_coefficients', 'es_binom_expand')
def _es_exp_ones(i):
    return _es_poly_is(_es_expansion(i['n'], lambda k: 1))


@slip('mcq.es_pascal_row_above', 'es_binom_expand')
def _es_exp_above(i):
    n = i['n']
    return _es_poly_is(_es_expansion(n, lambda k: 1 if k == n else math.comb(n - 1, k)))


@slip('mcq.es_binom_powers_missed', 'es_binom_expand')
def _es_exp_missed(i):
    return _es_poly_is(_es_expansion(i['n'], lambda k: math.comb(i['n'], k)))


@slip('mcq.es_binom_power_once', 'es_binom_expand')
def _es_exp_once(i):
    n, a, b = i['n'], i['a'], i['b']
    return _es_poly_is(_es_expansion(n, lambda k: math.comb(n, k) * (a if k else 1) * (b if k < n else 1)))


@slip('mcq.es_binom_sum_times', 'es_binom_sum')
def _es_sum_times(i):
    return vals((i['a'] + i['b']) * i['n'])


@slip('mcq.es_binom_terms_count', 'es_binom_sum')
def _es_sum_terms(i):
    return vals(i['n'] + 1)


@slip('mcq.es_binom_sum_ones', 'es_binom_sum')
def _es_sum_ones(i):
    return vals(2 ** i['n'])


@slip('mcq.es_pascal_row_above', 'es_binom_sum')
def _es_sum_above(i):
    return vals(2 ** (i['n'] - 1))


# power functions and simple equations --------------------------------------------------------

def _es_sq(i):
    return _Q(i['b'] - i.get('c', 0), i['a'])


@slip('mcq.es_root_not_taken', 'es_ax2_b')
def _es_ax2_unrooted(i):
    sq = _es_sq(i)
    return _es_roots_are(sq, -sq)


@slip('mcq.es_root_one_sign', 'es_ax2_b')
def _es_ax2_one(i):
    return _es_roots_are(_es_isqrt(_es_sq(i)))


@slip('mcq.es_root_divided_late', 'es_ax2_b')
def _es_ax2_late(i):
    r = _es_isqrt(i['b'] - i.get('c', 0))
    return [] if r is None else _es_roots_are(r / i['a'], -r / i['a'])


@slip('mcq.es_sqrt_halved', 'es_ax2_b')
def _es_ax2_halved(i):
    h = _es_sq(i) / 2
    return _es_roots_are(h, -h)


@slip('mcq.es_root_zero_lost', 'es_ax2_bx')
def _es_bx_zero(i):
    return _es_roots_are(_Q(-i['b'], i['a']))


@slip('mcq.es_root_sign_flip', 'es_ax2_bx')
def _es_bx_sign(i):
    return _es_roots_are(0, _Q(i['b'], i['a']))


@slip('mcq.es_root_inverted', 'es_ax2_bx')
def _es_bx_inverted(i):
    return _es_roots_are(0, _Q(-i['a'], i['b']))


@slip('mcq.es_power_ignored', 'es_power_find_a')
def _es_pa_ignored(i):
    return vals(_Q(i['y']) / i['x'])


@slip('mcq.es_power_subtracted', 'es_power_find_a')
def _es_pa_sub(i):
    return vals(_Q(i['y']) - i['x'] ** i['n'])


@slip('mcq.es_power_times_n', 'es_power_find_a')
def _es_pa_times(i):
    return vals(_Q(i['y']) / (i['n'] * i['x']))


def _es_power_n(i):
    xs, ys = i['xs'], i['ys']
    return next(n for n in range(1, 8) if all(_Q(y) == _Q(ys[0]) * _Q(x) ** n for x, y in zip(xs, ys)))


@slip('mcq.es_power_ratio', 'es_power_find_n')
def _es_pn_ratio(i):
    return vals(_Q(i['ys'][1], i['ys'][0]))


@slip('mcq.es_power_counted_from_one', 'es_power_find_n')
def _es_pn_plus(i):
    return vals(_es_power_n(i) + 1)


@slip('mcq.es_power_difference', 'es_power_find_n')
def _es_pn_diff(i):
    return vals(i['ys'][1] - i['ys'][0])


@slip('mcq.es_power_whole_product', 'es_power_value')
def _es_pv_whole(i):
    return vals((i['a'] * i['x']) ** i['n'])


@slip('mcq.es_power_times_n', 'es_power_value')
def _es_pv_times(i):
    return vals(i['a'] * i['x'] * i['n'])


@slip('mcq.es_power_added', 'es_power_value')
def _es_pv_added(i):
    return vals(i['a'] + i['x'] ** i['n'])


# geometry ------------------------------------------------------------------------------------

def _es_hyp(i):
    return _es_isqrt(i['a'] ** 2 + i['b'] ** 2)


@slip('mcq.es_median_whole', 'es_median_legs')
def _es_med_whole(i):
    return vals(_es_hyp(i))


@slip('mcq.es_median_legs_mean', 'es_median_legs', 'es_circumcircle')
def _es_med_mean(i):
    return vals(_Q(i['a'] + i['b'], 2))


@slip('mcq.es_median_half_leg', 'es_median_legs', 'es_circumcircle')
def _es_med_half(i):
    return vals(_Q(i['b'], 2))


@slip('mcq.es_diameter_for_radius', 'es_circumcircle')
def _es_circ_d(i):
    return vals(_es_hyp(i))


@slip('mcq.es_circ_radius_only', 'es_circumcircle')
def _es_circ_half(i):
    return vals(_Q(math.pi * float(_es_hyp(i)) / 2))


@slip('mcq.es_circ_diameter_doubled', 'es_circumcircle')
def _es_circ_double(i):
    return vals(_Q(2 * math.pi * float(_es_hyp(i))))


@slip('mcq.es_circ_area', 'es_circumcircle')
def _es_circ_area(i):
    return vals(_Q(math.pi * (float(_es_hyp(i)) / 2) ** 2))


@slip('mcq.es_thales_isosceles', 'es_thales')
def _es_th_iso(i):
    return vals(i['angle'])


@slip('mcq.es_thales_straight', 'es_thales')
def _es_th_straight(i):
    return vals(180 - i['angle'])


@slip('mcq.es_thales_right_missed', 'es_thales')
def _es_th_right(i):
    return vals(180 - 2 * i['angle'])


@slip('mcq.es_sides_subtracted', 'es_hyp_diameter')
def _es_hd_sub(i):
    return vals(i['diameter'] - i['leg'])


@slip('mcq.es_root_not_taken', 'es_hyp_diameter')
def _es_hd_sq(i):
    return vals(i['diameter'] ** 2 - i['leg'] ** 2)


@slip('mcq.es_radius_for_side', 'es_hyp_diameter')
def _es_hd_radius(i):
    return vals(_Q(i['diameter'], 2))


def _es_sin_cos(i):
    if 'cos_num' in i:
        return _Q(i['sin_num'], i['sin_den']), _Q(i['cos_num'], i['cos_den'])
    s = _Q(i['num'], i['den'])
    return s, _es_isqrt(1 - s * s)


@slip('mcq.es_tan_inverted', 'es_tan_quotient', 'es_tan_from_sin')
def _es_tan_inv(i):
    s, c = _es_sin_cos(i)
    return vals(c / s)


@slip('mcq.es_tan_multiplied', 'es_tan_quotient', 'es_tan_from_sin')
def _es_tan_mult(i):
    s, c = _es_sin_cos(i)
    return vals(s * c)


@slip('mcq.es_tan_is_sin', 'es_tan_quotient', 'es_tan_from_sin')
def _es_tan_sin(i):
    return vals(_es_sin_cos(i)[0])


@slip('mcq.es_enl_angle_scaled', 'es_enl_angle')
def _es_enl_ang(i):
    return vals(_Q(i['angle']) * _Q(i['k']), _Q(i['angle']) / _Q(i['k']))


@slip('mcq.es_angle_supplement', 'es_enl_angle')
def _es_enl_supp(i):
    return vals(180 - i['angle'])


def _es_k(i):
    return _Q(i['ab2']) / i['ab']


@slip('mcq.es_enl_added', 'es_enl_ratio')
def _es_er_added(i):
    return vals(i['bc'] + _Q(i['ab2']) - i['ab'])


@slip('mcq.es_enl_ratio_inverted', 'es_enl_ratio')
def _es_er_inv(i):
    return vals(_Q(i['bc']) / _es_k(i))


@slip('mcq.es_enl_area_factor', 'es_enl_ratio')
def _es_er_area(i):
    return vals(_es_k(i) ** 2 * i['bc'])


@slip('mcq.es_enl_area_factor', 'es_enl_perimeter')
def _es_ep_area(i):
    return vals(_Q(i['k']) ** 2 * i['perimeter'])


@slip('mcq.es_enl_added_factor', 'es_enl_perimeter')
def _es_ep_added(i):
    return vals(i['perimeter'] + _Q(i['k']))


@slip('mcq.es_enl_divided', 'es_enl_perimeter')
def _es_ep_div(i):
    return vals(i['perimeter'] / _Q(i['k']))


@slip('mcq.es_intercept_whole_part', 'es_intercept')
def _es_ic_whole(i):
    return vals((_Q(i['oa']) + i['ab']) * _Q(i['oa2']) / i['oa']) if i['ask'] == 'ab2' else []


@slip('mcq.es_intercept_part_whole', 'es_intercept')
def _es_ic_part(i):
    return vals(_Q(i['ab']) * _Q(i['oa2']) / i['oa']) if i['ask'] == 'ob2' else []


@slip('mcq.es_intercept_added', 'es_intercept')
def _es_ic_added(i):
    if i['ask'] == 'ab2':
        return vals(i['ab'] + _Q(i['oa2']) - i['oa'])
    return vals(_Q(i['oa2']) + i['ab']) if i['ask'] == 'ob2' else []


@slip('mcq.es_intercept_inverted', 'es_intercept')
def _es_ic_inv(i):
    if i['ask'] == 'ab2':
        return vals(_Q(i['ab']) * i['oa'] / _Q(i['oa2']))
    return vals((_Q(i['oa']) + i['ab']) * i['oa'] / _Q(i['oa2'])) if i['ask'] == 'ob2' else []


@slip('mcq.es_enl_ratio_inverted', 'es_enl_centre_factor')
def _es_cf_inv(i):
    return vals(_Q(i['oa'], i['oa'] + i['ab']))


@slip('mcq.es_intercept_part_whole', 'es_enl_centre_factor')
def _es_cf_part(i):
    return vals(_Q(i['ab'], i['oa']))


@slip('mcq.es_enl_added', 'es_enl_centre_factor')
def _es_cf_added(i):
    return vals(i['ab'])


def _es_frame(i):
    (a, b), (c, d), x, y = i['oi'], i['oj'], i['x'], i['y']
    return a, b, c, d, x, y


@slip('mcq.es_frame_swapped', 'es_frame')
def _es_fr_swap(i):
    a, b, c, d, x, y = _es_frame(i)
    return _es_point_is((y * a + x * c, y * b + x * d))


@slip('mcq.es_frame_transposed', 'es_frame')
def _es_fr_trans(i):
    a, b, c, d, x, y = _es_frame(i)
    return _es_point_is((x * a + y * b, x * c + y * d))


@slip('mcq.es_frame_ordinary', 'es_frame')
def _es_fr_ord(i):
    return _es_point_is((i['x'], i['y']))


@slip('mcq.vec_point_ignored', 'es_equal_vectors')
def _es_ev_vec(i):
    (ax, ay), (bx, by), _c = i['A'], i['B'], i['C']
    return _es_point_is((bx - ax, by - ay))


@slip('mcq.es_vec_reversed', 'es_equal_vectors')
def _es_ev_rev(i):
    (ax, ay), (bx, by), (cx, cy) = i['A'], i['B'], i['C']
    return _es_point_is((cx + ax - bx, cy + ay - by))


@slip('mcq.es_vec_wrong_point', 'es_equal_vectors')
def _es_ev_wrong(i):
    (ax, ay), (bx, by), (cx, cy) = i['A'], i['B'], i['C']
    return _es_point_is((ax + bx - cx, ay + by - cy))


@slip('mcq.es_vec_translated', 'es_vector_image')
def _es_vi_trans(i):
    (a, b), (p, q) = i['u'], i['t']
    return _es_point_is((a + p, b + q))


@slip('mcq.es_vec_reversed_image', 'es_vector_image')
def _es_vi_rev(i):
    a, b = i['u']
    return _es_point_is((-a, -b))


@slip('mcq.es_vec_translation_itself', 'es_vector_image')
def _es_vi_t(i):
    return _es_point_is(i['t'])


@slip('mcq.es_vec_half_turn_kept', 'es_vector_image')
def _es_vi_kept(i):
    return _es_point_is(i['u'])


@slip('mcq.es_vec_one_sign', 'es_vector_image')
def _es_vi_one(i):
    a, b = i['u']
    return _es_point_is((-a, b), (a, -b))


@slip('mcq.es_vec_enl_kept', 'es_vector_image')
def _es_vi_enl_kept(i):
    return _es_point_is(i['u'])


@slip('mcq.es_vec_enl_added', 'es_vector_image')
def _es_vi_enl_add(i):
    (a, b), k = i['u'], _Q(i['k'])
    return _es_point_is((a + k, b + k))


@slip('mcq.es_vec_enl_one', 'es_vector_image')
def _es_vi_enl_one(i):
    (a, b), k = i['u'], _Q(i['k'])
    return _es_point_is((k * a, b))


# statistics ----------------------------------------------------------------------------------

@slip('mcq.es_trunc_real_ratio', 'es_truncated')
def _es_tr_real(i):
    return vals(_Q(i['a'], i['b']))


@slip('mcq.es_trunc_difference', 'es_truncated')
def _es_tr_diff(i):
    return vals(i['a'] - i['b'])


@slip('mcq.es_trunc_height_only', 'es_truncated')
def _es_tr_height(i):
    return vals(i['a'] - i['start'])


@slip('mcq.es_picto_one_direction', 'es_pictogram')
def _es_pi_one(i):
    return vals(_Q(i['k']))


@slip('mcq.es_picto_doubled', 'es_pictogram')
def _es_pi_double(i):
    return vals(2 * _Q(i['k']))


@slip('mcq.es_picto_volume', 'es_pictogram')
def _es_pi_cube(i):
    return vals(_Q(i['k']) ** 3)


@slip('mcq.es_pct_change_amount', 'es_pct_change')
def _es_pc_amount(i):
    return vals(i['final'] - i['first'])


@slip('mcq.es_pct_new_base', 'es_pct_change')
def _es_pc_new(i):
    return vals(_Q(i['final'] - i['first'], i['final']) * 100)


@slip('mcq.es_pct_ratio', 'es_pct_change')
def _es_pc_ratio(i):
    return vals(_Q(i['final'], i['first']) * 100)


@slip('mcq.es_rate_per_hundred', 'es_rate')
def _es_rt_100(i):
    return vals(_Q(i['y'] * 100, i['q']))


@slip('mcq.es_rate_other_town', 'es_rate')
def _es_rt_other(i):
    return vals(_Q(i['x'] * 1000, i['p']))


@slip('mcq.es_rate_count', 'es_rate')
def _es_rt_count(i):
    return vals(i['y'])


def _es_overall(rows):
    return _Q(sum(s for s, _ in rows), sum(n for _, n in rows)) * 100


@slip('mcq.es_simpson_mean_of_rates', 'es_simpson')
def _es_si_mean(i):
    rows = i['a'] if i['who'] == 'A' else i['b']
    return vals((_Q(*rows[0]) + _Q(*rows[1])) * 50)


@slip('mcq.es_simpson_other', 'es_simpson')
def _es_si_other(i):
    return vals(_es_overall(i['b'] if i['who'] == 'A' else i['a']))


@slip('mcq.es_simpson_one_group', 'es_simpson')
def _es_si_one(i):
    rows = i['a'] if i['who'] == 'A' else i['b']
    return vals(_Q(*rows[0]) * 100, _Q(*rows[1]) * 100)


def _es_rel(i):
    counts, k = list(i['counts']), i['index']
    return counts, k, sum(counts)


@slip('mcq.es_rel_count', 'es_rel_freq')
def _es_rf_count(i):
    counts, k, _t = _es_rel(i)
    return vals(counts[k])


@slip('mcq.es_rel_cumulative', 'es_rel_freq')
def _es_rf_cum(i):
    counts, k, t = _es_rel(i)
    return vals(_Q(sum(counts[:k + 1]), t) * 100)


@slip('mcq.es_rel_complement', 'es_rel_freq')
def _es_rf_comp(i):
    counts, k, t = _es_rel(i)
    return vals(100 - _Q(counts[k], t) * 100)


@slip('mcq.es_cum_own_class', 'es_cum_freq')
def _es_cf_own(i):
    return vals(i['counts'][i['index']])


@slip('mcq.es_cum_one_short', 'es_cum_freq')
def _es_cf_short(i):
    return vals(sum(i['counts'][:i['index']]))


@slip('mcq.es_cum_total', 'es_cum_freq')
def _es_cf_total(i):
    return vals(sum(i['counts']))


@slip('mcq.es_mean_of_means', 'es_mean_change')
def _es_mc_means(i):
    return vals(_Q(i['mean'] + i['value'], 2))


@slip('mcq.es_mean_old_count', 'es_mean_change')
def _es_mc_old(i):
    n, m, v = i['n'], i['mean'], i['value']
    return vals(_Q(n * m + v, n) if i['op'] == 'add' else _Q(n * m - v, n))


@slip('mcq.es_mean_unchanged', 'es_mean_change')
def _es_mc_same(i):
    return vals(i['mean'])


def _es_median(values):
    v = sorted(_Q(x) for x in values)
    m = len(v) // 2
    return v[m] if len(v) % 2 else (v[m - 1] + v[m]) / 2


@slip('mcq.es_median_unchanged', 'es_median_add')
def _es_md_old(i):
    return vals(_es_median(i['values']))


@slip('mcq.es_median_mean', 'es_median_add')
def _es_md_mean(i):
    allv = list(i['values']) + [i['new']]
    return vals(_Q(sum(allv), len(allv)))


@slip('mcq.es_median_unsorted', 'es_median_add')
def _es_md_unsorted(i):
    w = [_Q(v) for v in list(i['values']) + [i['new']]]
    m = len(w) // 2
    return vals(w[m] if len(w) % 2 else (w[m - 1] + w[m]) / 2)


@slip('mcq.es_hist_bars_counted', 'es_hist_total')
def _es_ht_bars(i):
    return vals(len(i['freqs']))


@slip('mcq.es_hist_tallest_bar', 'es_hist_total')
def _es_ht_tall(i):
    return vals(max(i['freqs']))


@slip('mcq.es_hist_bar_missed', 'es_hist_total')
def _es_ht_missed(i):
    return vals(*[sum(i['freqs']) - f for f in i['freqs']])


def _es_bars(i):
    return list(zip(i['lows'], i['freqs']))


@slip('mcq.es_hist_boundary_class', 'es_hist_at_least')
def _es_hl_boundary(i):
    return vals(sum(f for lo, f in _es_bars(i) if lo > i['bound']))


@slip('mcq.es_hist_other_side', 'es_hist_at_least')
def _es_hl_below(i):
    return vals(sum(f for lo, f in _es_bars(i) if lo < i['bound']))


@slip('mcq.es_hist_one_bar', 'es_hist_at_least')
def _es_hl_one(i):
    return vals(*[f for lo, f in _es_bars(i) if lo == i['bound']])


@slip('mcq.es_hist_lower_bound', 'es_hist_mean')
def _es_hm_low(i):
    return vals(_Q(sum(lo * f for lo, f in _es_bars(i)), sum(i['freqs'])))


def _es_mids(i):
    return [_Q(lo) + _Q(i['width'], 2) for lo in i['lows']]


@slip('mcq.es_hist_divided_by_bars', 'es_hist_mean')
def _es_hm_bars(i):
    return vals(sum(m * f for m, f in zip(_es_mids(i), i['freqs'])) / len(i['freqs']))


@slip('mcq.es_hist_midpoints_only', 'es_hist_mean')
def _es_hm_mids(i):
    mids = _es_mids(i)
    return vals(sum(mids) / len(mids))


@slip('mcq.es_hist_shortest_bar', 'es_hist_modal')
def _es_hmo_short(i):
    lows, freqs = i['lows'], i['freqs']
    return _es_interval_is(lows[freqs.index(min(freqs))], i['width'])


@slip('mcq.es_hist_middle_class', 'es_hist_modal')
def _es_hmo_mid(i):
    return _es_interval_is(i['lows'][len(i['lows']) // 2], i['width'])


@slip('mcq.es_hist_highest_class', 'es_hist_modal')
def _es_hmo_last(i):
    return _es_interval_is(i['lows'][-1], i['width'])


# ---------------------------------------------------------------------------------------------
# European School maths S5 (docs/EURSC_MATHS_S4_S5_PLAN.md, Phase 3): generators/eursc/maths_kinds_algebra_s5.py,
# _geometry_s5.py and _stats_s5.py. Text options (a point, a line x = c, a move, a multiple of pi, an exact value, a
# statement) are read by the small readers below.
# ---------------------------------------------------------------------------------------------

_ES_SI = {'femto': -15, 'pico': -12, 'nano': -9, 'micro': -6, 'milli': -3, 'kilo': 3, 'mega': 6, 'giga': 9, 'tera': 12,
          'peta': 15, 'exa': 18}


def _es_near_powers(power):
    return [power + s for s in (-6, -3, 3, 6) if power + s]


@slip('mcq.es_prefix_sign', 'es_prefix_power')
def _es_pp_sign(i):
    return vals(_Q(10) ** -_ES_SI[i['prefix']])


@slip('mcq.es_prefix_neighbour', 'es_prefix_power')
def _es_pp_near(i):
    return vals(*[_Q(10) ** p for p in _es_near_powers(_ES_SI[i['prefix']])])


@slip('mcq.es_prefix_sign', 'es_prefix_value')
def _es_pv_sign(i):
    return vals(_Q(i['number_word']) * _Q(10) ** -_ES_SI[i['prefix']])


@slip('mcq.es_prefix_neighbour', 'es_prefix_value')
def _es_pv_near(i):
    return vals(*[_Q(i['number_word']) * _Q(10) ** p for p in _es_near_powers(_ES_SI[i['prefix']])])


# indices ----------------------------------------------------------------------------------------

def _es_whole_root(n, q):
    r = round(n ** (1 / q))
    return next(c for c in (r - 1, r, r + 1) if c >= 0 and c ** q == n)


def _es_power_base(i):
    return _Q(i['base_num'], i['base_den'])


def _es_rational_value(i):
    root = _Q(_es_whole_root(i['base_num'], i['q']), _es_whole_root(i['base_den'], i['q']))
    return root ** i['p']


@slip('mcq.es_index_negative_sign', 'es_rational_power')
def _es_rp_neg(i):
    # the minus of the index put on the answer: 2^-3 read as -(2^3)
    return vals(-1 / _es_rational_value(i)) if i['p'] < 0 else []


@slip('mcq.es_index_reciprocal_missed', 'es_rational_power')
def _es_rp_recip(i):
    return vals(1 / _es_rational_value(i)) if i['p'] < 0 else []


@slip('mcq.es_index_fraction_as_reciprocal', 'es_rational_power')
def _es_rp_frac_recip(i):
    return vals(1 / _es_rational_value(i)) if i['q'] > 1 else []


@slip('mcq.es_index_multiplied', 'es_rational_power')
def _es_rp_times(i):
    return vals(_es_power_base(i) * _Q(i['p'], i['q']))


@slip('mcq.es_index_inverted', 'es_rational_power')
def _es_rp_inverted(i):
    return vals(_es_power_base(i) ** i['q']) if i['p'] == 1 else []


@slip('mcq.es_index_power_only', 'es_rational_power')
def _es_rp_power(i):
    return vals(_es_power_base(i) ** i['p'])


@slip('mcq.es_index_root_only', 'es_rational_power')
def _es_rp_root(i):
    return vals(_Q(_es_whole_root(i['base_num'], i['q']), _es_whole_root(i['base_den'], i['q'])))


def _es_index_parts(i):
    """(power, root) of the N7 form shown, read from its TeX or unit (as the solvers read it)."""
    if 'unit' in i:
        m = re.fullmatch(r'[A-Za-z]+/([A-Za-z]+)([²³]?)', i['unit'])
        return -{'': 1, '²': 2, '³': 3}[m.group(2)], 1
    t = (i.get('tex') or i.get('formula') or '').split('=')[-1].replace(' ', '')
    m = re.search(r'\\sqrt(?:\[(\d+)\])?\{', t)
    if m:
        inner = re.match(r'x\^\{(\d+)\}\}$', t[m.end():])
        return (int(inner.group(1)) if inner else 1), int(m.group(1) or 2)
    m = re.search(r'\\frac\{[^{}]*\}\{[^{}]*?[a-zA-Z](?:\^\{(\d+)\})?\}$', t)
    return -int(m.group(1) or 1), 1


def _es_index(i):
    return _Q(*_es_index_parts(i))


@slip('mcq.es_index_sign', 'es_root_index', 'es_formula_index', 'es_unit_index')
def _es_ix_sign(i):
    return vals(-_es_index(i))


@slip('mcq.es_index_inverted', 'es_root_index', 'es_formula_index')
def _es_ix_inverted(i):
    return vals(1 / _es_index(i))


@slip('mcq.es_index_multiplied', 'es_root_index')
def _es_ix_times(i):
    power, root = _es_index_parts(i)
    return vals(power * root)


@slip('mcq.es_index_off_by_one', 'es_root_index', 'es_formula_index', 'es_unit_index')
def _es_ix_off(i):
    return vals(_es_index(i) - 1, _es_index(i) + 1)


@slip('mcq.es_index_fraction_for_negative', 'es_unit_index')
def _es_ix_frac(i):
    return vals(_Q(1, -_es_index_parts(i)[0]))


# (a + b)^3 --------------------------------------------------------------------------------------

@slip('mcq.es_cube_no_threes', 'es_binom_expand')
def _es_be_no_threes(i):
    a, b, n = i['a'], i['b'], i['n']
    return _es_poly_is({k: a ** k * b ** (n - k) for k in range(n + 1)})


@slip('mcq.es_cube_signs', 'es_binom_expand')
def _es_be_signs(i):
    a, b, n = i['a'], i['b'], i['n']
    return _es_poly_is({k: abs(math.comb(n, k) * a ** k * b ** (n - k)) for k in range(n + 1)})


# y = a(x - p)^2 + q -------------------------------------------------------------------------------

def _es_equals(o):
    """('x', value) of 'x = 3' (None if unread)."""
    m = re.fullmatch(r'([xy])\s*=\s*(-?[\d./]+)', _es_text(o))
    return None if not m else (m.group(1), _Q(m.group(2)))


def _es_equals_is(var, value):
    return [Pred(lambda o: _es_equals(o) == (var, _Q(value)), f'the line {var} = {value}')]


def _es_extreme(o):
    m = re.fullmatch(r'a (minimum|maximum) of (-?[\d./]+)', _es_text(o).lower())
    return None if not m else (m.group(1), _Q(m.group(2)))


def _es_extreme_is(word, value):
    return [Pred(lambda o: _es_extreme(o) == (word, _Q(value)), f'a {word} of {value}')]


def _es_vertex_word(i, flip=False):
    up = _Q(i['a_num'], i['a_den']) > 0
    return 'minimum' if up != flip else 'maximum'


@slip('mcq.es_vertex_p_sign', 'es_vertex_form')
def _es_vf_p_sign(i):
    if i['ask'] == 'axis':
        return _es_equals_is('x', -i['p'])
    return _es_point_is((-i['p'], i['q']))


@slip('mcq.es_vertex_q_sign', 'es_vertex_form')
def _es_vf_q_sign(i):
    if i['ask'] == 'extreme_kind':
        return _es_extreme_is(_es_vertex_word(i), -i['q'])
    return _es_point_is((i['p'], -i['q']))


@slip('mcq.es_vertex_swapped', 'es_vertex_form')
def _es_vf_swapped(i):
    return _es_point_is((i['q'], i['p']))


@slip('mcq.es_extreme_kind', 'es_vertex_form')
def _es_vf_kind(i):
    return _es_extreme_is(_es_vertex_word(i, flip=True), i['q'])


@slip('mcq.es_extreme_p', 'es_vertex_form')
def _es_vf_p(i):
    return _es_extreme_is(_es_vertex_word(i), i['p'])


@slip('mcq.es_axis_q', 'es_vertex_form')
def _es_vf_axis_q(i):
    return _es_equals_is('x', i['q'])


@slip('mcq.es_axis_horizontal', 'es_vertex_form')
def _es_vf_axis_y(i):
    return _es_equals_is('y', i['q'])


@slip('mcq.es_intercept_q_only', 'es_vertex_form')
def _es_vf_yi_q(i):
    return vals(i['q'])


@slip('mcq.es_intercept_a_missed', 'es_vertex_form')
def _es_vf_yi_a(i):
    return vals(i['p'] ** 2 + i['q'])


@slip('mcq.es_intercept_not_squared', 'es_vertex_form')
def _es_vf_yi_sq(i):
    return vals(_Q(i['a_num'], i['a_den']) * (0 - i['p']) + i['q'])      # a(0 − p) + q, the bracket left unsquared


def _es_move(o):
    m = re.fullmatch(r'moved (\d+) (right|left) and (\d+) (up|down)', _es_text(o).lower())
    if not m:
        return None
    return (int(m.group(1)) * (1 if m.group(2) == 'right' else -1), int(m.group(3)) * (1 if m.group(4) == 'up' else -1))


def _es_move_is(dx, dy):
    return [Pred(lambda o: _es_move(o) == (dx, dy), f'moved {dx} across and {dy} up')]


@slip('mcq.es_shift_p_sign', 'es_vertex_shift')
def _es_vs_p(i):
    return _es_move_is(-i['p'], i['q'])


@slip('mcq.es_shift_q_sign', 'es_vertex_shift')
def _es_vs_q(i):
    return _es_move_is(i['p'], -i['q'])


@slip('mcq.es_shift_swapped', 'es_vertex_shift')
def _es_vs_swap(i):
    return _es_move_is(i['q'], i['p'])


# growth, linear or exponential, a^x = k ------------------------------------------------------------

def _es_sign(i):
    return 1 if i['sign'] == 'up' else -1


@slip('mcq.es_factor_rate_only', 'es_growth_factor')
def _es_gf_rate(i):
    return vals(_Q(i['pct'], 100))


@slip('mcq.es_factor_direction', 'es_growth_factor')
def _es_gf_dir(i):
    return vals(1 - _es_sign(i) * _Q(i['pct'], 100))


@slip('mcq.es_factor_decimal_place', 'es_growth_factor')
def _es_gf_place(i):
    return vals(1 + _es_sign(i) * _Q(i['pct'], 10))


def _es_factor(i):
    if i.get('factor') is not None:
        return _Q(i['factor'])
    return 1 + _es_sign(i) * _Q(i['pct'], 100)


@slip('mcq.es_growth_simple', 'es_growth_value')
def _es_gv_simple(i):
    return vals(i['start'] * (1 + (_es_factor(i) - 1) * i['steps']))


@slip('mcq.es_growth_times_n', 'es_growth_value')
def _es_gv_times(i):
    return vals(i['start'] * _es_factor(i) * i['steps'])


@slip('mcq.es_growth_one_step_short', 'es_growth_value')
def _es_gv_short(i):
    return vals(i['start'] * _es_factor(i) ** (i['steps'] - 1))


def _es_step(ys):
    """('add', d) or ('times', r) for a linear or exponential table (None for neither)."""
    ys = [_Q(y) for y in ys]
    d = {ys[k + 1] - ys[k] for k in range(len(ys) - 1)}
    if len(d) == 1:
        return 'add', d.pop()
    r = {ys[k + 1] / ys[k] for k in range(len(ys) - 1)} if all(ys[:-1]) else set()
    return ('times', r.pop()) if len(r) == 1 else None


@slip('mcq.es_next_linear', 'es_lin_exp_next')
def _es_ln_linear(i):
    ys = [_Q(y) for y in i['ys']]
    return vals(ys[-1] + (ys[-1] - ys[-2]))


@slip('mcq.es_next_exponential', 'es_lin_exp_next')
def _es_ln_exp(i):
    ys = [_Q(y) for y in i['ys']]
    return vals(ys[-1] * ys[1] / ys[0], ys[-1] * ys[-1] / ys[-2])     # the ratio of the first or of the last two values


@slip('mcq.es_next_two_steps', 'es_lin_exp_next')
def _es_ln_two(i):
    kind, step = _es_step(i['ys'])
    last = _Q(i['ys'][-1])
    return vals(last + 2 * step if kind == 'add' else last * step ** 2)


@slip('mcq.es_next_repeat', 'es_lin_exp_next')
def _es_ln_repeat(i):
    return vals(i['ys'][-1])


def _es_exp_x(i):
    k = _Q(i['k_num'], i['k_den'])
    return next(x for x in range(-12, 13) if i['c'] * _Q(i['a']) ** x == k)


@slip('mcq.es_exp_divided', 'es_exp_equation')
def _es_ee_div(i):
    return vals(_Q(i['k_num'], i['k_den']) / i['c'] / i['a'])


@slip('mcq.es_exp_off_by_one', 'es_exp_equation')
def _es_ee_off(i):
    return vals(_es_exp_x(i) - 1, _es_exp_x(i) + 1)


@slip('mcq.es_exp_sign', 'es_exp_equation')
def _es_ee_sign(i):
    return vals(-_es_exp_x(i))


def _es_first_year(i):
    v, n = _Q(i['start']), 0
    while v <= i['target']:
        v, n = v * (1 + _Q(i['pct'], 100)), n + 1
    return n


@slip('mcq.es_first_time_before', 'es_first_exceed')
def _es_fe_before(i):
    return vals(_es_first_year(i) - 1)


@slip('mcq.es_first_time_after', 'es_first_exceed')
def _es_fe_after(i):
    return vals(_es_first_year(i) + 1, _es_first_year(i) + 2)


# flowcharts and programs --------------------------------------------------------------------------

def _es_branch(y, i):
    return y - i['sub'] if y > i['t'] else y


@slip('mcq.es_flow_other_branch', 'es_flowchart')
def _es_fc_other(i):
    y = i['m'] * i['x'] + i['c']
    return vals(y if y > i['t'] else y - i['sub'])


@slip('mcq.es_flow_order', 'es_flowchart')
def _es_fc_order(i):
    return vals(_es_branch(i['m'] * (i['x'] + i['c']), i))


@slip('mcq.es_flow_step_missed', 'es_flowchart')
def _es_fc_missed(i):
    return vals(_es_branch(i['m'] * i['x'], i), _es_branch(i['x'] + i['c'], i))


def _es_loop_values(i):
    seen = [i['n0']]
    while True:
        seen.append(seen[-1] * i['m'])
        if seen[-1] > i['t']:
            return seen


@slip('mcq.es_loop_one_short', 'es_flow_loop')
def _es_fl_short(i):
    return vals(_es_loop_values(i)[-2])


@slip('mcq.es_loop_one_extra', 'es_flow_loop')
def _es_fl_extra(i):
    return vals(_es_loop_values(i)[-1] * i['m'])


@slip('mcq.es_loop_count_for_value', 'es_flow_loop')
def _es_fl_count(i):
    return vals(len(_es_loop_values(i)) - 1)


def _es_repeat(i, times, body):
    x = i['start']
    for _ in range(times):
        x = body(x)
    return x


@slip('mcq.es_loop_one_short', 'es_loop_repeat')
def _es_lr_short(i):
    return vals(_es_repeat(i, i['times'] - 1, lambda x: i['mult'] * x + i['add']))


@slip('mcq.es_loop_one_extra', 'es_loop_repeat')
def _es_lr_extra(i):
    return vals(_es_repeat(i, i['times'] + 1, lambda x: i['mult'] * x + i['add']))


@slip('mcq.es_loop_order', 'es_loop_repeat')
def _es_lr_order(i):
    return vals(_es_repeat(i, i['times'], lambda x: i['mult'] * (x + i['add'])))


def _es_while(i):
    n = total = 0
    while total < i['target']:
        n += 1
        total += n if i['step'] == 0 else i['step']
    return n, total


@slip('mcq.es_loop_one_short', 'es_loop_while')
def _es_lw_short(i):
    return vals(_es_while(i)[0] - 1)


@slip('mcq.es_loop_one_extra', 'es_loop_while')
def _es_lw_extra(i):
    return vals(_es_while(i)[0] + 1)


@slip('mcq.es_loop_total_for_count', 'es_loop_while')
def _es_lw_total(i):
    return vals(_es_while(i)[1])


@slip('mcq.es_assign_added', 'es_assign')
def _es_as_added(i):
    a = i['p']
    b = a + i['q']
    a = a + b
    return vals(a - b)


@slip('mcq.es_assign_first_value', 'es_assign')
def _es_as_first(i):
    return vals(i['p'] + i['q'])


@slip('mcq.es_assign_other_variable', 'es_assign')
def _es_as_other(i):
    return vals(i['p'] * (i['p'] + i['q']))


def _es_heron(i, steps, body=None):
    x = _Q(i['x0'])
    for _ in range(steps):
        x = body(x) if body else (x + _Q(i['n']) / x) / 2
    return x


@slip('mcq.es_heron_n_not_divided', 'es_heron')
def _es_hn_nd(i):
    return vals(_es_heron(i, i['steps'], lambda x: (x + i['n']) / 2))


@slip('mcq.es_heron_not_halved', 'es_heron')
def _es_hn_nh(i):
    return vals(_es_heron(i, i['steps'], lambda x: x + _Q(i['n']) / x))


@slip('mcq.es_loop_one_short', 'es_heron')
def _es_hn_short(i):
    return vals(_es_heron(i, i['steps'] - 1)) if i['steps'] > 1 else []


@slip('mcq.es_loop_one_extra', 'es_heron')
def _es_hn_extra(i):
    return vals(_es_heron(i, i['steps'] + 1))


# periodic graphs and y = a sin(bx) + d ------------------------------------------------------------

@slip('mcq.es_amp_full_height', 'es_wave_graph')
def _es_wg_full(i):
    return vals(i['top'] - i['bottom'])


@slip('mcq.es_amp_max', 'es_wave_graph')
def _es_wg_max(i):
    return vals(i['top'])


@slip('mcq.es_amp_midline', 'es_wave_graph')
def _es_wg_mid(i):
    return vals(_Q(i['top'] + i['bottom'], 2))


@slip('mcq.es_period_half', 'es_wave_graph')
def _es_wg_half(i):
    return vals(_Q(i['period'], 2))


@slip('mcq.es_period_double', 'es_wave_graph')
def _es_wg_double(i):
    return vals(2 * i['period'])


@slip('mcq.es_period_b', 'es_wave_graph')
def _es_wg_b(i):
    return vals(_Q(360, i['period']))


@slip('mcq.es_period_b', 'es_wave_equation')
def _es_we_b(i):
    return vals(i['b'])


@slip('mcq.es_period_times_b', 'es_wave_equation')
def _es_we_times(i):
    return vals(360 * i['b'])


@slip('mcq.es_period_half', 'es_wave_equation')
def _es_we_half(i):
    return vals(_Q(180, i['b']))


@slip('mcq.es_max_a_only', 'es_wave_equation')
def _es_we_a(i):
    return vals(abs(i['a']))


@slip('mcq.es_max_min', 'es_wave_equation')
def _es_we_min(i):
    return vals(i['d'] - abs(i['a']))


@slip('mcq.es_max_times', 'es_wave_equation')
def _es_we_times_d(i):
    return vals(i['a'] * i['d'])


# radians and exact values ----------------------------------------------------------------------------

def _es_pi(o):
    m = re.fullmatch(r'(\d*)\s*π\s*(?:/\s*(\d+))?', _es_text(o))
    return None if not m else _Q(int(m.group(1) or 1), int(m.group(2) or 1))


def _es_pi_is(k):
    return [Pred(lambda o: _es_pi(o) == _Q(k), f'{k}π')]


@slip('mcq.es_rad_inverted', 'es_deg_to_rad')
def _es_dr_inv(i):
    return _es_pi_is(_Q(180, i['deg']))


@slip('mcq.es_rad_not_divided', 'es_deg_to_rad')
def _es_dr_nd(i):
    return _es_pi_is(i['deg'])


@slip('mcq.es_rad_full_turn', 'es_deg_to_rad')
def _es_dr_full(i):
    return _es_pi_is(_Q(i['deg'], 360))


@slip('mcq.es_deg_full_turn', 'es_rad_to_deg')
def _es_rd_full(i):
    return vals(_Q(i['num'], i['den']) * 360)


@slip('mcq.es_deg_pi_dropped', 'es_rad_to_deg')
def _es_rd_pi(i):
    return vals(_Q(i['num'], i['den']))


@slip('mcq.es_deg_inverted', 'es_rad_to_deg')
def _es_rd_inv(i):
    return vals(180 / _Q(i['num'], i['den']))


_ES_TRIG = {'sin': math.sin, 'cos': math.cos, 'tan': math.tan}


def _es_surd(o):
    m = re.fullmatch(r'(\d*)(√(\d+))?(?:/(\d+))?', _es_text(o).replace(' ', ''))
    if not m or (not m.group(1) and not m.group(2)):
        return None
    return (int(m.group(1)) if m.group(1) else 1) * math.sqrt(int(m.group(3) or 1)) / int(m.group(4) or 1)


def _es_surd_in(values, why):
    return [Pred(lambda o: _es_surd(o) is not None and any(abs(_es_surd(o) - v) < 1e-9 for v in values), why)]


def _es_trig_deg(i):
    return i['deg'] if i.get('deg') is not None else _Q(i['rad_num'], i['rad_den']) * 180


def _es_trig(fn, deg):
    return _ES_TRIG[fn](math.radians(float(deg)))


@slip('mcq.es_exact_other_ratio', 'es_exact_trig')
def _es_et_ratio(i):
    deg = _es_trig_deg(i)
    return _es_surd_in([_es_trig(f, deg) for f in _ES_TRIG if f != i['fn']], 'another ratio of the angle')


@slip('mcq.es_exact_other_angle', 'es_exact_trig')
def _es_et_angle(i):
    deg = _es_trig_deg(i)
    return _es_surd_in([_es_trig(i['fn'], d) for d in (30, 45, 60) if d != deg], 'the ratio of another special angle')


@slip('mcq.es_exact_tan', 'es_exact_trig')
def _es_et_tan(i):
    return _es_surd_in([_es_trig('tan', _es_trig_deg(i))], 'the tangent of the angle')


# lengths in solids --------------------------------------------------------------------------------------

@slip('mcq.es_sides_added', 'es_cone_slant')
def _es_cs_added(i):
    return vals(i['r'] + i['h'])


@slip('mcq.es_root_not_taken', 'es_cone_slant')
def _es_cs_root(i):
    return vals(i['r'] ** 2 + i['h'] ** 2)


@slip('mcq.es_sides_subtracted', 'es_cone_slant')
def _es_cs_sub(i):
    return vals(abs(i['h'] - i['r']))


@slip('mcq.es_sides_subtracted', 'es_pyramid_height')
def _es_ph_sub(i):
    return vals(i['slant'] - _Q(i['side'], 2))


@slip('mcq.es_root_not_taken', 'es_pyramid_height')
def _es_ph_root(i):
    return vals(i['slant'] ** 2 - _Q(i['side'], 2) ** 2)


@slip('mcq.es_pyramid_slant', 'es_pyramid_height')
def _es_ph_slant(i):
    return vals(i['slant'])


@slip('mcq.es_diag_face_only', 'es_cuboid_diagonal')
def _es_cd_face(i):
    edges = (i['a'], i['b'], i['c'])
    faces = [x * x + y * y for j, x in enumerate(edges) for y in edges[j + 1:]]
    return [Pred(lambda o: o.kind == 'num' and o.dp >= 0 and any(o.value == _es_sqrt(f, o.dp) for f in faces),
                 'the diagonal of one face')]


@slip('mcq.es_sides_added', 'es_cuboid_diagonal')
def _es_cd_added(i):
    return vals(i['a'] + i['b'] + i['c'])


@slip('mcq.es_root_not_taken', 'es_cuboid_diagonal')
def _es_cd_root(i):
    return vals(i['a'] ** 2 + i['b'] ** 2 + i['c'] ** 2)


@slip('mcq.es_intercept_inverted', 'es_cone_section')
def _es_cn_inv(i):
    return vals(_Q(i['R'] * i['H'], i['h']))


@slip('mcq.es_intercept_added', 'es_cone_section')
def _es_cn_added(i):
    return vals(i['R'] - (i['H'] - i['h']))


@slip('mcq.es_section_from_base', 'es_cone_section')
def _es_cn_base(i):
    return vals(_Q(i['R'] * (i['H'] - i['h']), i['H']))


# probability and statistics -----------------------------------------------------------------------------

def _es_p(i, key):
    return _Q(i[key])


@slip('mcq.es_indep_added', 'es_indep_product')
def _es_ip_added(i):
    return vals(_es_p(i, 'pa') + _es_p(i, 'pb'))


@slip('mcq.es_indep_union', 'es_indep_product')
def _es_ip_union(i):
    pa, pb = _es_p(i, 'pa'), _es_p(i, 'pb')
    return vals(pa + pb - pa * pb)


@slip('mcq.es_indep_mean', 'es_indep_product')
def _es_ip_mean(i):
    return vals((_es_p(i, 'pa') + _es_p(i, 'pb')) / 2)


@slip('mcq.es_indep_multiplied', 'es_indep_missing')
def _es_im_times(i):
    return vals(_es_p(i, 'pab') * _es_p(i, 'pa'))


@slip('mcq.es_indep_subtracted', 'es_indep_missing')
def _es_im_sub(i):
    return vals(_es_p(i, 'pa') - _es_p(i, 'pab'))


@slip('mcq.es_indep_complement', 'es_indep_missing')
def _es_im_comp(i):
    return vals(1 - _es_p(i, 'pa'))


@slip('mcq.es_strat_equal', 'es_stratified')
def _es_st_equal(i):
    return vals(_Q(i['sample'], len(i['sizes'])))


@slip('mcq.es_strat_percent', 'es_stratified')
def _es_st_pct(i):
    return vals(_Q(100 * i['size'], sum(i['sizes'])))


@slip('mcq.es_strat_wrong_total', 'es_stratified')
def _es_st_total(i):
    return vals(_Q(i['sample'] * i['size'], sum(i['sizes']) - i['size']))


def _es_means(i):
    return [_Q(m) for m in i['means']]


@slip('mcq.es_range_max', 'es_sample_means')
def _es_sm_max(i):
    return vals(max(_es_means(i)))


@slip('mcq.es_range_mean', 'es_sample_means')
def _es_sm_mean(i):
    ms = _es_means(i)
    return vals(sum(ms) / len(ms))


@slip('mcq.es_range_ends', 'es_sample_means')
def _es_sm_ends(i):
    ms = _es_means(i)
    return vals(abs(ms[-1] - ms[0]))


@slip('mcq.es_estimate_sample_count', 'es_estimate_total', 'es_estimate_percent')
def _es_est_count(i):
    return vals(i['count'])


@slip('mcq.es_estimate_complement', 'es_estimate_total')
def _es_et_comp(i):
    return vals(i['population'] - _Q(i['count'] * i['population'], i['sample']))


@slip('mcq.es_estimate_count_as_percent', 'es_estimate_total')
def _es_et_pct(i):
    return vals(_Q(i['count'] * i['population'], 100))


@slip('mcq.es_estimate_complement', 'es_estimate_percent')
def _es_ep_comp(i):
    return vals(100 - _Q(100 * i['count'], i['sample']))


@slip('mcq.es_estimate_wrong_total', 'es_estimate_percent')
def _es_ep_total(i):
    return vals(_Q(100 * i['count'], i['population']))


def _es_spread(values, sample=False):
    vs = [_Q(v) for v in values]
    mean = sum(vs) / len(vs)
    return sum((v - mean) ** 2 for v in vs) / (len(vs) - 1 if sample else len(vs)), mean


@slip('mcq.es_sd_variance', 'es_sd_values')
def _es_sd_var(i):
    return vals(_es_spread(i['values'])[0])


@slip('mcq.es_sd_sample_for_population', 'es_sd_values')
def _es_sd_sample(i):
    var = _es_spread(i['values'], sample=True)[0]
    return [Pred(lambda o: o.kind == 'num' and o.dp >= 0 and o.value == _es_sqrt(var, o.dp), 'the root of the n − 1 spread')]


@slip('mcq.es_sd_mean_deviation', 'es_sd_values')
def _es_sd_mad(i):
    mean = _es_spread(i['values'])[1]
    return vals(sum(abs(_Q(v) - mean) for v in i['values']) / len(i['values']))


@slip('mcq.es_sd_added_k', 'es_sd_value')
def _es_sv_k(i):
    return vals(i['mean'] + i['k'] * (1 if i['side'] == 'above' else -1))


@slip('mcq.es_sd_once', 'es_sd_value')
def _es_sv_once(i):
    return vals(i['mean'] + i['sd'] * (1 if i['side'] == 'above' else -1))


@slip('mcq.es_sd_mean_missed', 'es_sd_value')
def _es_sv_missed(i):
    return vals(i['k'] * i['sd'])


_ES_RULE = {1: _Q(68), 2: _Q(95), 3: _Q(997, 10)}


def _es_rule_k(i):
    return int(_Q(i['hi'] - i['mean'], i['sd']))


@slip('mcq.es_rule_wrong_band', 'es_sd_rule')
def _es_sr_band(i):
    return vals(*[v for k, v in _ES_RULE.items() if k != _es_rule_k(i)])


@slip('mcq.es_rule_half', 'es_sd_rule')
def _es_sr_half(i):
    return vals(_ES_RULE[_es_rule_k(i)] / 2)


def _es_claim(o):
    m = re.fullmatch(r'class ([ab]) did better on average, (?:and|but) its marks were (more|less) consistent',
                     _es_text(o).lower())
    return None if not m else (m.group(1).upper(), m.group(2))


def _es_claim_is(cls, steadier):
    want = (cls, 'more' if cls == steadier else 'less')
    return [Pred(lambda o: _es_claim(o) == want, f'class {cls} better, class {steadier} steadier')]


def _es_classes(i):
    better = 'A' if i['mean_a'] > i['mean_b'] else 'B'
    steadier = 'A' if i['sd_a'] < i['sd_b'] else 'B'
    return better, steadier, {'A': 'B', 'B': 'A'}


@slip('mcq.es_compare_sd_reversed', 'es_compare_sets')
def _es_cs_sd(i):
    better, steadier, other = _es_classes(i)
    return _es_claim_is(better, other[steadier])


@slip('mcq.es_compare_mean_reversed', 'es_compare_sets')
def _es_cs_mean(i):
    better, steadier, other = _es_classes(i)
    return _es_claim_is(other[better], steadier)


@slip('mcq.es_compare_both_reversed', 'es_compare_sets')
def _es_cs_both(i):
    better, steadier, other = _es_classes(i)
    return _es_claim_is(other[better], other[steadier])


# ---------------------------------------------------------------------------------------------
# European School maths, 6P-only S5 (docs/EURSC_MATHS_S4_S5_PLAN.md, Phase 4): generators/eursc/maths_kinds_algebra_6p.py,
# _geometry_6p.py and _stats_6p.py. Helpers here are named _es6_* so they cannot replace an earlier helper.
# ---------------------------------------------------------------------------------------------

def _es6_poly(coeffs, x):
    v = _Q(0)
    for c in coeffs:
        v = v * x + c
    return v


@slip('mcq.es_factor_value_sign', 'es_factor_value')
def _es6_fv_sign(i):
    return vals(_es6_poly(i['coeffs'], -i['a']))


@slip('mcq.es_factor_constant_only', 'es_factor_value')
def _es6_fv_const(i):
    return vals(i['coeffs'][-1])


@slip('mcq.es_factor_power_times', 'es_factor_value')
def _es6_fv_times(i):
    n = len(i['coeffs']) - 1
    return vals(sum(c * (n - j) * i['a'] if j < n else c for j, c in enumerate(i['coeffs'])))


def _es6_bracket_root(o):
    m = re.fullmatch(r'x\s*([+-])\s*(\d+)', _es_text(o))
    return None if not m else (-int(m.group(2)) if m.group(1) == '+' else int(m.group(2)))


@slip('mcq.es_factor_sign', 'es_factor_which')
def _es6_fw_sign(i):
    f = i['coeffs']
    return [Pred(lambda o: _es6_bracket_root(o) is not None and _es6_poly(f, -_es6_bracket_root(o)) == 0
                 and _es6_poly(f, _es6_bracket_root(o)) != 0, 'the bracket of a root with its sign flipped')]


@slip('mcq.es_factor_divisor', 'es_factor_which')
def _es6_fw_div(i):
    f = i['coeffs']

    def test(o):
        r = _es6_bracket_root(o)
        return r is not None and r != 0 and f[-1] % r == 0 and _es6_poly(f, r) != 0
    return [Pred(test, 'a divisor of the constant term that is not a root')]


def _es6_region(o):
    t = _es_text(o).replace('\\lt', '<').replace('\\gt', '>').replace('\\(', '').replace('\\)', '').replace(' ', '')
    for pat, kind in ((r'x<(-?\d+)orx>(-?\d+)', 'out'), (r'(-?\d+)<x<(-?\d+)', 'in'), (r'x<(-?\d+)', 'lt'), (r'x>(-?\d+)', 'gt')):
        m = re.fullmatch(pat, t)
        if m:
            return (kind,) + tuple(int(g) for g in m.groups())
    return None


def _es6_zeros(i):
    return sorted({_Q(-q, p) for p, q in (i['f'], i['g'])})


@slip('mcq.es_sign_reversed', 'es_sign_interval')
def _es6_si_rev(i):
    z1, z2 = _es6_zeros(i)
    lead = i['f'][0] * i['g'][0]
    pos_outside = lead > 0
    other = 'in' if (i['ask'] == '>') == pos_outside else 'out'       # the region of the other sign
    return [Pred(lambda o: _es6_region(o) == (other, z1, z2), 'the region where h has the other sign')]


@slip('mcq.es_sign_one_side', 'es_sign_interval')
def _es6_si_one(i):
    zs = set(_es6_zeros(i))
    return [Pred(lambda o: _es6_region(o) is not None and _es6_region(o)[0] in ('lt', 'gt') and _es6_region(o)[1] in zs,
                 'a half-line from one zero')]


def _es6_log(base, x):
    for q in range(1, 13):
        for p in range(-60, 61):
            if _Q(base) ** p == _Q(x) ** q:
                return _Q(p, q)
    raise ValueError('no simple log')


def _es6_lv(i):
    return _es6_log(i['base'], _Q(i['num'], i['den']))


@slip('mcq.es_log_divided', 'es_log_value')
def _es6_lv_div(i):
    return vals(_Q(i['num'], i['den']) / i['base'])


@slip('mcq.es_log_inverted', 'es_log_value')
def _es6_lv_inv(i):
    return vals(1 / _es6_lv(i))


@slip('mcq.es_log_off_by_one', 'es_log_value')
def _es6_lv_off(i):
    return vals(_es6_lv(i) - 1, _es6_lv(i) + 1)


@slip('mcq.es_log_sign', 'es_log_value')
def _es6_lv_sign(i):
    return vals(-_es6_lv(i))


def _es6_log_form(o):
    sup = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789')
    t = _es_text(o).replace(' ', '').replace('×', '*').replace('÷', '/')
    return re.sub(r'([⁰¹²³⁴⁵⁶⁷⁸⁹]+)', lambda m: '^' + m.group(1).translate(sup), t)


def _es6_form_is(*forms):
    return [Pred(lambda o: _es6_log_form(o) in forms, f'the expression {forms}')]


@slip('mcq.es_logrule_inside', 'es_log_rule')
def _es6_lr_inside(i):
    return _es6_form_is({'sum': 'log(x+y)', 'difference': 'log(x-y)'}.get(i['rule'], ''))


@slip('mcq.es_logrule_logs_multiplied', 'es_log_rule')
def _es6_lr_mul(i):
    return _es6_form_is('log(x)*log(y)')


@slip('mcq.es_logrule_logs_divided', 'es_log_rule')
def _es6_lr_div(i):
    return _es6_form_is('log(x)/log(y)')


@slip('mcq.es_logrule_other_rule', 'es_log_rule')
def _es6_lr_other(i):
    return _es6_form_is({'sum': 'log(x/y)', 'difference': 'log(xy)'}.get(i['rule'], ''))


@slip('mcq.es_logrule_power_times', 'es_log_rule')
def _es6_lr_ptimes(i):
    return _es6_form_is(f"log({i['k']}x)")


@slip('mcq.es_logrule_power_outside', 'es_log_rule')
def _es6_lr_pout(i):
    return _es6_form_is(f"(logx)^{i['k']}")


@slip('mcq.es_logrule_power_added', 'es_log_rule')
def _es6_lr_padd(i):
    return _es6_form_is(f"log(x)+{i['k']}")


def _es6_top(i):
    return _Q(i['a']) ** i['ka']


@slip('mcq.es_logrule_inside', 'es_log_combine_arg')
def _es6_la_inside(i):
    return vals(_es6_top(i) + i['c'] if i['op'] == '+' else _es6_top(i) - i['c'])


@slip('mcq.es_logrule_other_rule', 'es_log_combine_arg')
def _es6_la_other(i):
    return vals(_es6_top(i) / i['c'] if i['op'] == '+' else _es6_top(i) * i['c'])


@slip('mcq.es_logrule_value_instead', 'es_log_combine_arg')
def _es6_la_value(i):
    arg = _es6_top(i) * i['c'] if i['op'] == '+' else _es6_top(i) / i['c']
    return vals(_es6_log(i['base'], arg))


@slip('mcq.es_logrule_power_times', 'es_log_combine_arg')
def _es6_la_ptimes(i):
    return vals(_Q(i['a'] * i['ka']) * i['c'] if i['op'] == '+' else _Q(i['a'] * i['ka'], i['c']))


def _es6_le(i, power):
    return (power - i['c']) / _Q(i['m'])


@slip('mcq.es_logeq_times', 'es_log_equation')
def _es6_le_times(i):
    return vals(_es6_le(i, i['base'] * i['k']))


@slip('mcq.es_logeq_swapped', 'es_log_equation')
def _es6_le_swap(i):
    return vals(_es6_le(i, _Q(i['k']) ** i['base']))


@slip('mcq.es_logeq_added', 'es_log_equation')
def _es6_le_added(i):
    return vals(_es6_le(i, i['base'] + i['k']))


@slip('mcq.es_logeq_shift_sign', 'es_log_equation')
def _es6_le_shift(i):
    return vals((_Q(i['base']) ** i['k'] + i['c']) / i['m'])


def _es6_sum_roots(i):
    """The two roots of x(x + m) = base^k."""
    m, t = i['m'], _Q(i['base']) ** i['k']
    d = _es_isqrt(m * m + 4 * t)
    if d is None:
        raise ValueError('the roots are not rational')
    return sorted({(-m - d) / 2, (-m + d) / 2})


def _es6_root_set(o):
    t = _es_text(o).lower().strip()
    if t == 'no solution':
        return set()
    t = re.sub(r'\s*only$', '', t)
    out = set()
    for part in re.split(r'\s+or\s+', t):
        m = re.fullmatch(r'x\s*=\s*(-?\d+)', part.strip())
        if not m:
            return None
        out.add(_Q(m.group(1)))
    return out


@slip('mcq.es_logeq_not_checked', 'es_log_sum_equation')
def _es6_ls_both(i):
    roots = set(_es6_sum_roots(i))
    return [Pred(lambda o: _es6_root_set(o) == roots, 'both roots of the quadratic, unchecked')]


@slip('mcq.es_logeq_wrong_root', 'es_log_sum_equation')
def _es6_ls_wrong(i):
    bad = {r for r in _es6_sum_roots(i) if r <= 0 or r + i['m'] <= 0}
    return [Pred(lambda o: _es6_root_set(o) == bad and bad, 'the root where a log is not defined')]


@slip('mcq.es_logeq_none', 'es_log_sum_equation')
def _es6_ls_none(i):
    return [Pred(lambda o: _es6_root_set(o) == set(), 'no solution')]


_ES6_TRIG = {'sin': math.sin, 'cos': math.cos, 'tan': math.tan}


def _es6_t(fn, deg):
    return _ES6_TRIG[fn](math.radians(float(deg)))


def _es6_round3(x):
    from decimal import ROUND_HALF_UP, Decimal
    return _Q(str(Decimal(repr(x)).quantize(Decimal('0.001'), rounding=ROUND_HALF_UP)))


def _es6_assoc_key(i):
    sign = 1 if _es6_t(i['fn'], i['deg']) * _es6_t(i['given_fn'], i['x']) > 0 else -1
    return _Q(i['value_word']) * sign


@slip('mcq.es_assoc_sign', 'es_associated')
def _es6_as_sign(i):
    return vals(-_es6_assoc_key(i))


@slip('mcq.es_assoc_other_ratio', 'es_associated')
def _es6_as_other(i):
    w = _es6_round3(_es6_t('cos' if i['given_fn'] == 'sin' else 'sin', i['x']))
    return vals(w, -w)


@slip('mcq.es_assoc_half_turn', 'es_same_ratio')
def _es6_sr_half(i):
    return vals(i['deg'] + 180)


@slip('mcq.es_assoc_cos_pair', 'es_same_ratio')
def _es6_sr_cos(i):
    return vals(360 - i['deg'])


@slip('mcq.es_assoc_sin_pair', 'es_same_ratio')
def _es6_sr_sin(i):
    return vals(180 - i['deg'])


@slip('mcq.es_assoc_complement', 'es_same_ratio')
def _es6_sr_comp(i):
    return vals(90 - i['deg'])


def _es6_other(i):
    """(|given|, the other ratio with its sign) of sin² + cos² = 1 in the quadrant lo < x < hi."""
    g = abs(_Q(i['num'], i['den']))
    other_fn = 'cos' if i['given'] == 'sin' else 'sin'
    mid = (i['lo'] + i['hi']) / 2
    size = _es_isqrt(1 - g * g)
    return g, size * (1 if _es6_t(other_fn, mid) > 0 else -1)


@slip('mcq.es_pythid_quadrant', 'es_pyth_identity')
def _es6_pi_quad(i):
    return vals(-_es6_other(i)[1])


@slip('mcq.es_pythid_unsquared', 'es_pyth_identity')
def _es6_pi_unsq(i):
    return vals(1 - _es6_other(i)[0])


@slip('mcq.es_pythid_root_missed', 'es_pyth_identity')
def _es6_pi_root(i):
    return vals(1 - _es6_other(i)[0] ** 2)


@slip('mcq.es_pythid_ratio', 'es_pyth_identity')
def _es6_pi_ratio(i):
    g, o = _es6_other(i)
    return vals(g / abs(o))


def _es6_degree_set(o):
    t = _es_text(o)
    found = re.findall(r'(\d+)\s*°', t)
    rest = re.sub(r'(\d+)\s*°', '', t).replace('and', '').replace('only', '').strip()
    return None if (not found or rest) else {int(v) for v in found}


def _es6_eq_first(i):
    value = i['k'] * math.sqrt(i['rad']) / i['den']
    sols = [d for d in range(360) if not (i['fn'] == 'tan' and d % 180 == 90) and abs(_es6_t(i['fn'], d) - value) < 1e-9]
    return sols[0]


def _es6_pair_is(*angles):
    want = {a % 360 for a in angles}
    return [Pred(lambda o: _es6_degree_set(o) == want, f'the angles {sorted(want)}')]


@slip('mcq.es_trigeq_sin_pair', 'es_trig_eq')
def _es6_te_sin(i):
    x1 = _es6_eq_first(i)
    return _es6_pair_is(x1, 180 - x1)


@slip('mcq.es_trigeq_cos_pair', 'es_trig_eq')
def _es6_te_cos(i):
    x1 = _es6_eq_first(i)
    return _es6_pair_is(x1, 360 - x1)


@slip('mcq.es_trigeq_half_turn', 'es_trig_eq')
def _es6_te_half(i):
    x1 = _es6_eq_first(i)
    return _es6_pair_is(x1, x1 + 180)


@slip('mcq.es_trigeq_one_solution', 'es_trig_eq')
def _es6_te_one(i):
    return _es6_pair_is(_es6_eq_first(i))


def _es6_sc(i):
    s = _Q(i['s_num'], i['s_den'])
    c = _es_isqrt(1 - s * s) * (1 if _es6_t('cos', (i['lo'] + i['hi']) / 2) > 0 else -1)
    return s, c


@slip('mcq.es_double_twice', 'es_double_angle')
def _es6_da_twice(i):
    return vals(2 * _es6_sc(i)[0])


@slip('mcq.es_double_sin_squared', 'es_double_angle')
def _es6_da_sq(i):
    return vals(2 * _es6_sc(i)[0] ** 2)


@slip('mcq.es_double_two_missed', 'es_double_angle')
def _es6_da_half(i):
    s, c = _es6_sc(i)
    return vals(s * c)


def _es6_surd_value(o):
    t = _es_text(o).replace(' ', '')
    m = re.fullmatch(r'\((.+)\)/(\d+)', t) or re.fullmatch(r'(.+)/(\d+)', t)
    if not m:
        return None
    total = 0.0
    for sign, body in re.findall(r'([+-]?)([^+-]+)', m.group(1)):
        mt = re.fullmatch(r'(\d*)√(\d+)', body) or re.fullmatch(r'(\d+)()', body)
        if not mt:
            return None
        total += (-1 if sign == '-' else 1) * (int(mt.group(1)) if mt.group(1) else 1) * math.sqrt(int(mt.group(2) or 1))
    return total / int(m.group(2))


def _es6_surd_is(value, why):
    return [Pred(lambda o: _es6_surd_value(o) is not None and abs(_es6_surd_value(o) - value) < 1e-9, why)]


@slip('mcq.es_compound_sign', 'es_compound_exact')
def _es6_ce_sign(i):
    a, b, fn = i['a'], i['b'], i['fn']
    sg = 1 if i['deg'] == a + b else -1
    if fn == 'sin':       # sin(a ± b) with the middle sign flipped
        v = _es6_t('sin', a) * _es6_t('cos', b) - sg * _es6_t('cos', a) * _es6_t('sin', b)
    else:                 # cos(a ± b) = cos a cos b ∓ sin a sin b, flipped
        v = _es6_t('cos', a) * _es6_t('cos', b) + sg * _es6_t('sin', a) * _es6_t('sin', b)
    return _es6_surd_is(v, 'the addition formula with the other sign')


@slip('mcq.es_compound_added', 'es_compound_exact')
def _es6_ce_added(i):
    sg = 1 if i['deg'] == i['a'] + i['b'] else -1
    return _es6_surd_is(_es6_t(i['fn'], i['a']) + sg * _es6_t(i['fn'], i['b']), 'the ratio of each angle, added')


@slip('mcq.es_compound_product', 'es_compound_exact')
def _es6_ce_prod(i):
    return _es6_surd_is(_es6_t(i['fn'], i['a']) * _es6_t(i['fn'], i['b']), 'the ratios of the two angles, multiplied')


@slip('mcq.es_vec_ratio_inverted', 'es_vec_k')
def _es6_vk_inv(i):
    return vals(_Q(i['v'][1]) * i['v'][0] / i['p'])


@slip('mcq.es_vec_added', 'es_vec_k')
def _es6_vk_add(i):
    return vals(i['v'][1] - (i['v'][0] - i['p']))


@slip('mcq.es_vec_copied', 'es_vec_k')
def _es6_vk_copy(i):
    return vals(i['v'][1])


@slip('mcq.es_dot_crossed', 'es_dot')
def _es6_dot_cross(i):
    u, v = i['u'], i['v']
    return vals(u[0] * v[1] + u[1] * v[0])


@slip('mcq.es_dot_subtracted', 'es_dot')
def _es6_dot_sub(i):
    u, v = i['u'], i['v']
    return vals(u[0] * v[0] - u[1] * v[1])


@slip('mcq.es_dot_sums', 'es_dot')
def _es6_dot_sums(i):
    u, v = i['u'], i['v']
    return vals((u[0] + u[1]) * (v[0] + v[1]))


@slip('mcq.es_perp_sign', 'es_perp_k')
def _es6_pk_sign(i):
    return vals(_Q(i['a'] * i['v'][0], i['v'][1]))


@slip('mcq.es_perp_parallel', 'es_perp_k')
def _es6_pk_par(i):
    return vals(_Q(i['a'] * i['v'][1], i['v'][0]))       # (a, k) parallel to (b, c): a·c = k·b


@slip('mcq.es_perp_multiplied', 'es_perp_k')
def _es6_pk_mul(i):
    return vals(-i['a'] * i['v'][0] * i['v'][1])


def _es6_theta(i):
    u, v = i['u'], i['v']
    return math.degrees(math.acos((u[0] * v[0] + u[1] * v[1]) / math.hypot(*u) / math.hypot(*v)))


@slip('mcq.es_vecangle_supplement', 'es_vec_angle')
def _es6_va_sup(i):
    return vals(180 - _es6_theta(i))


@slip('mcq.es_vecangle_radians', 'es_vec_angle')
def _es6_va_rad(i):
    return vals(math.radians(_es6_theta(i)))


@slip('mcq.es_vecangle_cos', 'es_vec_angle')
def _es6_va_cos(i):
    return vals(math.cos(math.radians(_es6_theta(i))))


# the proofs, as the slips read them: the true steps in order and the false variants
_ES6_PROOF = {
    'area': ((r'height h from a\b', r'sin c = h/b\b', r'^so h = b sin c\b', r'½ × base × height', r'^so the area is ½ab sin c'),
             (r'^so h = b cos c\b', r'^the area is a × h\b', r'cos c = h/b\b')),
    'sine': ((r'height h from c\b', r'contains a, sin a = h/b', r'contains b, sin b = h/a', r'^so b sin a = a sin b\b',
              r'a/sin a = b/sin b'),
             (r'cos a = h/b', r'^so a sin a = b sin b\b', r'sin a/a = b/sin b')),
    'cosine': ((r'height ch from c', r'ahc: ch² = b² - x²', r'bhc: ch² = a² - \(c - x\)²', r'gives a² = b² \+ c² - 2cx',
                r'x = b cos a\b', r'^so a² = b² \+ c² - 2bc cos a\b'),
               (r'\+ 2bc cos a\b', r'x = b sin a\b', r'ch² = a² \+ \(c - x\)²')),
}


def _es6_step_text(o):
    return re.sub(r'\s+', ' ', _es_text(o).replace('−', '-')).lower()


def _es6_matches(o, patterns):
    return any(re.search(p, _es6_step_text(o)) for p in patterns)


@slip('mcq.es_proof_step_ahead', 'es_proof_next')
def _es6_pn_ahead(i):
    steps = _ES6_PROOF[i['proof']][0]
    return [Pred(lambda o: _es6_matches(o, steps[i['done'] + 1:]), 'a later step of the proof')]


@slip('mcq.es_proof_step_repeated', 'es_proof_next')
def _es6_pn_back(i):
    steps = _ES6_PROOF[i['proof']][0]
    return [Pred(lambda o: _es6_matches(o, steps[:i['done']]), 'a step already shown')]


@slip('mcq.es_proof_false_step', 'es_proof_next')
def _es6_pn_false(i):
    return [Pred(lambda o: _es6_matches(o, _ES6_PROOF[i['proof']][1]), 'a false version of a step')]


@slip('mcq.es_area_half_missed', 'es_tri_area')
def _es6_ta_half(i):
    return vals(i['a'] * i['b'] * math.sin(math.radians(i['C'])))


@slip('mcq.es_area_cos', 'es_tri_area')
def _es6_ta_cos(i):
    return vals(0.5 * i['a'] * i['b'] * math.cos(math.radians(i['C'])))


@slip('mcq.es_area_sin_missed', 'es_tri_area')
def _es6_ta_nosin(i):
    return vals(_Q(i['a'] * i['b'], 2))


@slip('mcq.es_shift_wrong_way', 'es_wave_shift_m')
def _es6_sh_way(i):
    return [Pred(lambda o: _es6_step_text(o) == f"moved {i['s']}° to the left", 'the move to the left')]


@slip('mcq.es_shift_vertical', 'es_wave_shift_m')
def _es6_sh_vert(i):
    return [Pred(lambda o: _es6_step_text(o) == f"moved {i['s']} units down", 'a move down')]


@slip('mcq.es_shift_times_b', 'es_wave_shift_m')
def _es6_sh_times(i):
    return [Pred(lambda o: _es6_step_text(o) == f"moved {i['b'] * i['s']}° to the right", 'b times the move')]


@slip('mcq.es_tan_period_sin', 'es_tan_period')
def _es6_tp_sin(i):
    return vals(_Q(360, i['b']))


@slip('mcq.es_tan_period_asymptote', 'es_tan_period')
def _es6_tp_asym(i):
    return vals(_Q(90, i['b']))


@slip('mcq.es_tan_period_b', 'es_tan_period')
def _es6_tp_b(i):
    return vals(180)


@slip('mcq.es_area_ab', 'es_tri_area')
def _es6_ta_ab(i):
    return vals(i['a'] * i['b'])


def _es6_c2(i, sign=-1):
    return i['a'] ** 2 + i['b'] ** 2 + sign * 2 * i['a'] * i['b'] * math.cos(math.radians(i['C']))


@slip('mcq.es_cosrule_sign', 'es_cos_rule_side')
def _es6_cr_sign(i):
    return vals(math.sqrt(_es6_c2(i, +1)))


@slip('mcq.es_cosrule_pythagoras', 'es_cos_rule_side')
def _es6_cr_pyth(i):
    return vals(math.sqrt(i['a'] ** 2 + i['b'] ** 2))


@slip('mcq.es_root_not_taken', 'es_cos_rule_side')
def _es6_cr_root(i):
    return vals(_es6_c2(i))


@slip('mcq.es_sinrule_inverted', 'es_sin_rule_side')
def _es6_sn_inv(i):
    return vals(i['a'] * math.sin(math.radians(i['A'])) / math.sin(math.radians(i['B'])))


@slip('mcq.es_sinrule_angles', 'es_sin_rule_side')
def _es6_sn_ang(i):
    return vals(_Q(i['a'] * i['B'], i['A']))


@slip('mcq.es_sinrule_cos', 'es_sin_rule_side')
def _es6_sn_cos(i):
    return vals(i['a'] * math.cos(math.radians(i['B'])) / math.cos(math.radians(i['A'])))


@slip('mcq.es_linmean_no_add', 'es_linear_change')
def _es6_lm_noadd(i):
    return vals(_Q(i['a']) * i['mean'])


@slip('mcq.es_linmean_no_times', 'es_linear_change')
def _es6_lm_notimes(i):
    return vals(i['mean'] + _Q(i['b']))


@slip('mcq.es_linmean_order', 'es_linear_change')
def _es6_lm_order(i):
    return vals(_Q(i['a']) * (i['mean'] + _Q(i['b'])))


@slip('mcq.es_linsd_added', 'es_linear_change')
def _es6_ls_added(i):
    return vals(_Q(i['a']) * i['sd'] + _Q(i['b']))


@slip('mcq.es_linsd_unchanged', 'es_linear_change')
def _es6_ls_same(i):
    return vals(i['sd'])


@slip('mcq.es_linsd_squared', 'es_linear_change')
def _es6_ls_sq(i):
    return vals(_Q(i['a']) ** 2 * i['sd'])
