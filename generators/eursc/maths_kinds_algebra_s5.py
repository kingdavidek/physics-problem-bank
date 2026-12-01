"""European School kinds, S5 number and algebra (docs/EURSC_MATHS_S4_S5_PLAN.md, Phase 3).

N5 SI prefixes and calculator notation (4P), N6 accuracy and precision (4P, concept), N7 rational and negative
indices (4P: the indices −1, −2, −3, ½, ⅓ and ⅔ only, which 6P questions keep too), N13 for 4P ((x + 1)ⁿ only),
N14 (a ± b)³ (4P), N16 y = a(x − p)² + q, N20 to N22 exponential models, N28 and N29 algorithms (a flowchart, a
loop, Heron's method).

As in Phase 2: every computed kind records its inputs for ``scripts/gcse_verify/solvers_eursc_maths.py``, and the
wrong options of a multiple-choice kind are computed slips whose notes ``scripts/gcse_verify/mcq_notes.py``
re-derives.
"""
from __future__ import annotations

import math
import random
from decimal import Decimal
from fractions import Fraction as F

from generators.eursc.maths_drawings import flowchart
from generators.eursc.maths_kinds import concept_items, mcq_kind, practice_kind
from generators.eursc.maths_kinds_algebra import _binomial_tex, _br, _expansion, _row, _row_text
from generators.eursc.maths_kinds_common import (
    choice,
    fixed,
    frac,
    minus,
    notes_kept,
    num,
    nz,
    opts,
    poly_text,
    practice,
    sopts,
    table_html,
    tex_frac,
)
from generators.shared.utils import quadratic_roots_format_hint, quadratic_roots_ui_labels
from generators.shared.verify_hook import record

F_, I_, D_ = 'foundational', 'intermediate', 'difficult'


def _code(lines):
    """A short program, one instruction per line (pseudo-code as both syllabuses write it)."""
    body = '\n'.join(lines)
    return f'<pre style="padding:8px 12px;border:1px solid currentColor;border-radius:6px;line-height:1.5;">{body}</pre>'


def _decimal(x):
    """An exact decimal (a Fraction whose denominator divides a power of ten), no trailing zeros."""
    d = Decimal(F(x).numerator) / Decimal(F(x).denominator)
    return format(d.normalize(), 'f')


def _exact2(*vals):
    return all((F(v) * 100).denominator == 1 for v in vals)


# ══════════════════════════════════════════════════════════════════════════════
# N5 SI prefixes and calculator notation (4P)
# ══════════════════════════════════════════════════════════════════════════════

# the 4P syllabus lists micro, nano, pico, femto … giga, tera, peta, exa (Phase 6 review: pico, femto, peta, exa added)
_PREFIXES = (('micro', 'µ', -6), ('milli', 'm', -3), ('kilo', 'k', 3), ('mega', 'M', 6), ('giga', 'G', 9),
             ('tera', 'T', 12), ('nano', 'n', -9), ('pico', 'p', -12), ('femto', 'f', -15), ('peta', 'P', 15),
             ('exa', 'E', 18))
_PREFIX_POWER = {n: p for n, _s, p in _PREFIXES}
_PREFIX_SYMBOL = {n: s for n, s, _p in _PREFIXES}
_UNITS = (('metres', 'm'), ('grams', 'g'), ('seconds', 's'), ('watts', 'W'), ('joules', 'J'))


def _sf_text(coef, power):
    return f'{_decimal(coef)} × 10^{power}'


def _prefix_pick(tier):
    return random.choice(_PREFIXES[:4] if tier == F_ else _PREFIXES)


@practice_kind('N5', 'powers_scientific_notation', 'fid')
def n5_prefix(tier):
    """A quantity with an SI prefix written in the base unit, in scientific notation."""
    name, sym, base = _prefix_pick(tier)
    unit, usym = random.choice(_UNITS)
    coef = F(random.randint(11, 99), 10)
    shift = 0 if tier == F_ else random.choice([1, 2])        # 350 nm = 3.5 × 10^-7 m
    shown = coef * 10 ** shift
    power = base + shift
    q = (f"Write <strong>{_decimal(shown)} {sym}{usym}</strong> in {unit}, in scientific notation. "
         f"(The prefix {name}, {sym}, means 10^{base}.)")
    s = (f"{_decimal(shown)} {sym}{usym} = {_decimal(shown)} × 10^{base} {unit} = {_sf_text(coef, power)} {unit}: "
         f"the front number is between 1 and 10.")
    record('es_prefix_value', number_word=_decimal(shown), prefix=name)
    return practice(q, s, 'Replace the prefix by its power of ten, then move the decimal point so one digit is before it.',
                    2, f'{_decimal(coef)}|{power}', 'standard_form', 'Coefficient and power of 10')


@practice_kind('N5', 'powers_scientific_notation', 'fid')
def n5_calculator(tier):
    """A calculator display in E notation written as an ordinary number."""
    coef = F(random.randint(11, 99), 10) if tier == F_ else F(random.randint(101, 999), 100)
    power = random.choice([3, 4, 5, -2, -3] if tier == F_ else [-4, -5, 4, 6, -3])
    value = coef * F(10) ** power
    q = f"A calculator shows <strong>{_decimal(coef)}E{minus(power)}</strong>. Write this number as an ordinary number."
    s = f"E{minus(power)} means × 10^{power}: {_decimal(coef)} × 10^{power} = {_decimal(value)}."
    record('es_e_notation', coef_word=_decimal(coef), power=power)
    return practice(q, s, 'The number after E is the power of ten. Move the decimal point that many places.', 1,
                    _decimal(value))


@practice_kind('N5', 'powers_scientific_notation', 'id')
def n5_convert(tier):
    """From one prefix to another."""
    big, small = random.choice((('micro', 'nano'), ('milli', 'micro'), ('kilo', 'milli'), ('mega', 'kilo'),
                                ('giga', 'mega')))
    unit, usym = random.choice(_UNITS[:3])
    amount = F(random.randint(11, 95), 10)
    gap = _PREFIX_POWER[big] - _PREFIX_POWER[small]
    value = amount * F(10) ** gap
    q = f"How many {small}{unit} are in <strong>{_decimal(amount)} {_PREFIX_SYMBOL[big]}{usym}</strong>?"
    s = (f"1 {_PREFIX_SYMBOL[big]}{usym} = 10^{gap} {_PREFIX_SYMBOL[small]}{usym}, so {_decimal(amount)} "
         f"{_PREFIX_SYMBOL[big]}{usym} = {_decimal(value)} {_PREFIX_SYMBOL[small]}{usym}.")
    record('es_prefix_convert', amount_word=_decimal(amount), big=big, small=small)
    return practice(q, s, 'Write both prefixes as powers of ten and find how many of the small one fit in the big one.', 2,
                    _decimal(value))


@mcq_kind('N5', 'powers_scientific_notation', 'fid')
def n5_m_prefix(tier):
    name, sym, power = _prefix_pick(tier)
    near = [p for p in (power - 3, power + 3, power - 6, power + 6, power + 9) if p and p != -power][:2]
    tagged = [(f'10^{-power}', 'mcq.es_prefix_sign')] + [(f'10^{p}', 'mcq.es_prefix_neighbour') for p in near]
    o, letter = sopts(f'10^{power}', tagged)
    q = f"What power of ten does the prefix <strong>{name}</strong> ({sym}) stand for?"
    s = f"{name.capitalize()} means 10^{power}. Answer: <strong>{letter}</strong>"
    record('es_prefix_power', prefix=name)
    return q, s, 'Kilo, mega and giga are thousands, millions and billions; milli, micro and nano are thousandths and smaller.', 1, o, letter


@mcq_kind('N5', 'powers_scientific_notation', 'fid')
def n5_m_value(tier):
    name, sym, power = _prefix_pick(tier)
    unit, usym = random.choice(_UNITS)
    coef = F(random.randint(11, 99), 10)
    near = sorted({p for _n, _s, p in _PREFIXES} - {power, -power}, key=lambda p: (abs(p - power), p))[:2]
    tagged = [(_sf_text(coef, -power), 'mcq.es_prefix_sign')] + [(_sf_text(coef, p), 'mcq.es_prefix_neighbour') for p in near]
    o, letter = sopts(_sf_text(coef, power), tagged)
    q = f"Write {_decimal(coef)} {sym}{usym} in {unit}."
    s = f"{name.capitalize()} means 10^{power}, so {_decimal(coef)} {sym}{usym} = {_sf_text(coef, power)} {unit}. Answer: <strong>{letter}</strong>"
    record('es_prefix_value', number_word=_decimal(coef), prefix=name)
    return q, s, 'Replace the prefix by its power of ten.', 1, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N6 accuracy and precision (4P, concept)
# ══════════════════════════════════════════════════════════════════════════════

_AP = ('accurate and precise', 'precise but not accurate', 'accurate but not precise', 'neither accurate nor precise')


@practice_kind('N6', 'powers_scientific_notation', 'fid')
def n6_accuracy(tier):
    true = random.choice([F(981, 100), F(250), F(1000), F(343)])
    case = random.randrange(4)
    unit = true / 100
    centre = true if case in (0, 2) else true + random.choice([8, -8]) * unit
    width = unit / 4 if case in (0, 1) else unit * 3
    vals = [centre - width, centre + width / 2, centre, centre + width]
    random.shuffle(vals)
    dp = 3 if true.denominator > 1 else 1
    shown = [fixed(v, dp) for v in vals]
    q = (f"The true value of a quantity is <strong>{num(true)}</strong>. Four measurements of it are "
         f"<strong>{', '.join(shown)}</strong>. How would you describe the measurements?")
    s = ("Precise means the measurements are close to each other; accurate means they are close to the true value "
         f"(their mean is). Here they are {_AP[case]}. Answer: {{L}}")
    record('es_accuracy', true=str(true), shown=tuple(shown))
    return choice(q, s, 'Look at two things: how close the measurements are to each other, and to the true value.', 1,
                  list(_AP), _AP[case])


@concept_items('N6', 'powers_scientific_notation', 'fid')
def n6_items(tier):
    letters = 'ABCD'
    rows = (
        ('Measurements that are all very close to each other but far from the true value are', list(_AP), 1),
        ('Measurements that are spread out but whose mean is very close to the true value are', list(_AP), 2),
        ('Measurements that are close to each other and to the true value are', list(_AP), 0),
        ('A ruler marked only every centimetre gives measurements that are',
         ['less precise than with a ruler marked every millimetre', 'more precise than with a ruler marked every millimetre',
          'always more accurate', 'always the true value'], 0),
    )
    return [{'q': text + ':', 'opts': [f'{letters[i]}  {t}' for i, t in enumerate(options)], 'ans': letters[ans],
             'sol': 'Precise: close to each other (a finer scale). Accurate: close to the true value.',
             'hint': 'Precise is about agreement; accurate is about the true value.', 'marks': 1,
             'difficulty': tier, 'concept': True} for text, options, ans in rows]


# ══════════════════════════════════════════════════════════════════════════════
# N7 negative and rational indices (both; the 4P indices only)
# ══════════════════════════════════════════════════════════════════════════════

def _power_tex(base, p, q):
    b = str(base.numerator) if base.denominator == 1 else rf'\left({tex_frac(base)}\right)'
    idx = str(p) if q == 1 else (rf'\frac{{{p}}}{{{q}}}' if p > 0 else rf'-\frac{{{-p}}}{{{q}}}')
    return rf'{b}^{{{idx}}}'


def _rational_setup(tier):
    kind = random.choice({F_: ['half', 'third', 'minus1'], I_: ['two_thirds', 'minus2', 'half'],
                          D_: ['minus3', 'two_thirds', 'frac_half', 'frac_minus2']}[tier])
    if kind == 'half':
        r = random.randint(3, 12)
        return F(r * r), 1, 2
    if kind == 'third':
        return F(random.randint(2, 6) ** 3), 1, 3
    if kind == 'two_thirds':
        return F(random.randint(2, 5) ** 3), 2, 3
    if kind == 'minus1':
        return F(random.randint(2, 10)), -1, 1
    if kind == 'minus2':
        return F(random.randint(2, 9)), -2, 1
    if kind == 'minus3':
        return F(random.randint(2, 5)), -3, 1
    if kind == 'frac_half':
        return F(*random.choice([(4, 9), (9, 16), (1, 25), (16, 49), (25, 4)])), 1, 2
    return F(*random.choice([(2, 3), (3, 4), (1, 5), (2, 5), (5, 2)])), -2, 1


def _root(x, q):
    """The exact q-th root of a Fraction whose numerator and denominator are perfect q-th powers."""
    return F(round(x.numerator ** (1 / q)), round(x.denominator ** (1 / q)))


def _rational_value(base, p, q):
    return base ** p if q == 1 else _root(base, q) ** p


@practice_kind('N7', 'rational_indices', 'fid')
def n7_evaluate(tier):
    base, p, q = _rational_setup(tier)
    v = _rational_value(base, p, q)
    q_ = rf"Work out \({_power_tex(base, p, q)}\). Give your answer as a whole number or a fraction."
    if q == 1:
        s = rf"A negative index means one over the power: \({_power_tex(base, p, q)} = \frac{{1}}{{{_power_tex(base, -p, 1)}}} = {tex_frac(v)}\)."
    else:
        s = (rf"The denominator {q} of the index is a {'square' if q == 2 else 'cube'} root and the numerator {p} a power: "
             rf"\({_power_tex(base, p, q)} = {tex_frac(v)}\).")
    record('es_rational_power', base_num=base.numerator, base_den=base.denominator, p=p, q=q)
    return practice(q_, s, 'x to the power one half is the square root of x; x to the power minus one is one over x.', 2,
                    frac(v), 'fraction')


@mcq_kind('N7', 'rational_indices', 'fid')
def n7_m_evaluate(tier):
    for _ in range(500):
        base, p, q = _rational_setup(tier)
        v = _rational_value(base, p, q)
        idx = F(p, q)
        if p < 0:
            cands = [(-1 / v, 'mcq.es_index_negative_sign'), (1 / v, 'mcq.es_index_reciprocal_missed'),
                     (base * idx, 'mcq.es_index_multiplied')]
        elif p == 1:
            cands = [(base * idx, 'mcq.es_index_multiplied'), (base ** q, 'mcq.es_index_inverted'),
                     (1 / v, 'mcq.es_index_fraction_as_reciprocal')]
        else:
            cands = [(base * idx, 'mcq.es_index_multiplied'), (base ** 2, 'mcq.es_index_power_only'),
                     (_root(base, q), 'mcq.es_index_root_only')]
        if len({frac(c) for c, _ in cands} | {frac(v)}) == 4:
            break
    o, letter = opts(v, cands, fmt=lambda x: minus(frac(x)))
    q_ = rf"What is \({_power_tex(base, p, q)}\)?"
    s = rf"\({_power_tex(base, p, q)} = {tex_frac(v)}\). Answer: <strong>{letter}</strong>"
    record('es_rational_power', base_num=base.numerator, base_den=base.denominator, p=p, q=q)
    return q_, s, 'A fraction index is a root (the denominator) and a power (the numerator). A negative index is one over.', 2, o, letter


_ROOT_FORMS = {
    F_: ((r'\sqrt{x}', 1, 2), (r'\sqrt[3]{x}', 1, 3), (r'\frac{1}{x}', -1, 1)),
    I_: ((r'\sqrt[3]{x^{2}}', 2, 3), (r'\frac{1}{x^{2}}', -2, 1), (r'\sqrt{x}', 1, 2)),
    D_: ((r'\frac{1}{x^{3}}', -3, 1), (r'\sqrt[3]{x^{2}}', 2, 3), (r'\frac{1}{x^{2}}', -2, 1)),
}


@practice_kind('N7', 'rational_indices', 'fid')
def n7_root_index(tier):
    tex, p, q = random.choice(_ROOT_FORMS[tier])
    idx = F(p, q)
    q_ = rf"Write \({tex}\) as a power of x, \(x^n\). What is n?"
    s = (rf"\({tex} = x^{{{tex_frac(idx)}}}\): a root becomes a fraction index (the root is the denominator) and "
         rf"one over a power becomes a negative index. So n = {minus(frac(idx))}.")
    record('es_root_index', tex=tex)
    return practice(q_, s, 'A square root is the power one half, a cube root the power one third; one over is a minus sign.',
                    1, frac(idx), 'fraction')


@mcq_kind('N7', 'rational_indices', 'fid')
def n7_m_root_index(tier):
    tex, p, q = random.choice(_ROOT_FORMS[tier])
    idx = F(p, q)
    cands = [(-idx, 'mcq.es_index_sign'), (1 / idx, 'mcq.es_index_inverted'), (F(p * q), 'mcq.es_index_multiplied'),
             (idx - 1, 'mcq.es_index_off_by_one'), (idx + 1, 'mcq.es_index_off_by_one')]
    uniq, seen = [], {frac(idx)}
    for c, n in cands:
        if frac(c) not in seen and len(uniq) < 3:
            seen.add(frac(c))
            uniq.append((c, n))
    o, letter = opts(idx, uniq, fmt=lambda x: minus(frac(x)))
    q_ = rf"\({tex} = x^n\). What is n?"
    s = rf"\({tex} = x^{{{tex_frac(idx)}}}\), so n = {minus(frac(idx))}. Answer: <strong>{letter}</strong>"
    record('es_root_index', tex=tex)
    return q_, s, 'A root becomes a fraction index; one over a power becomes a negative index.', 1, o, letter


_FORMULAS = (
    (r'F = \frac{k}{d^{2}}', r'F = k\,d^{n}', -2, 1, 'the force between two charges'),
    (r'I = \frac{P}{4\pi r^{2}}', r'I = \frac{P}{4\pi}\,r^{n}', -2, 1, 'the intensity of light at a distance r'),
    (r'v = \sqrt{2gh}', r'v = (2gh)^{n}', 1, 2, 'the speed of a falling object'),
    (r'r = \sqrt[3]{\frac{3V}{4\pi}}', r'r = \left(\frac{3V}{4\pi}\right)^{n}', 1, 3, 'the radius of a sphere of volume V'),
    (r'f = \frac{1}{T}', r'f = T^{n}', -1, 1, 'the frequency of a wave of period T'),
    (r'T = 2\pi\sqrt{\frac{l}{g}}', r'T = 2\pi\left(\frac{l}{g}\right)^{n}', 1, 2, 'the period of a pendulum'),
    (r'E = \frac{k}{r^{3}}', r'E = k\,r^{n}', -3, 1, 'a field that weakens with the cube of the distance'),
)


def _index_slips(idx):
    """Three wrong indices: the sign, upside down, and one off (or times the root)."""
    out, seen = [], {frac(idx)}
    for c, n in ((-idx, 'mcq.es_index_sign'), (1 / idx, 'mcq.es_index_inverted'), (idx + 1, 'mcq.es_index_off_by_one'),
                 (idx - 1, 'mcq.es_index_off_by_one')):
        if frac(c) not in seen and len(out) < 3:
            seen.add(frac(c))
            out.append((c, n))
    return out


@practice_kind('N7', 'rational_indices', 'fid')
def n7_formula(tier):
    formula, rewritten, p, q, what = random.choice(_FORMULAS)
    idx = F(p, q)
    q_ = rf"The formula for {what} is \({formula}\). Written with an index it is \({rewritten}\). What is n?"
    s = rf"So n = {minus(frac(idx))}: a root is a fraction index and one over a power is a negative index."
    record('es_formula_index', formula=formula)
    return practice(q_, s, 'A square root is the power one half; one over a power is a negative index.', 1, frac(idx),
                    'fraction')


@mcq_kind('N7', 'rational_indices', 'fid')
def n7_m_formula(tier):
    formula, rewritten, p, q, what = random.choice(_FORMULAS)
    idx = F(p, q)
    o, letter = opts(idx, _index_slips(idx), fmt=lambda x: minus(frac(x)))
    q_ = rf"The formula \({formula}\) is written \({rewritten}\). What is n?"
    s = rf"n = {minus(frac(idx))}. Answer: <strong>{letter}</strong>"
    record('es_formula_index', formula=formula)
    return q_, s, 'A square root is the power one half; one over a power is a negative index.', 1, o, letter


_UNIT_FORMS = (('m/s', 'm', 's', -1), ('m/s²', 'm', 's', -2), ('kg/m³', 'kg', 'm', -3), ('J/s', 'J', 's', -1),
               ('N/m²', 'N', 'm', -2), ('g/cm³', 'g', 'cm', -3))


@practice_kind('N7', 'rational_indices', 'fid')
def n7_unit(tier):
    unit, top, bottom, p = random.choice(_UNIT_FORMS)
    q_ = rf"Write the unit <strong>{unit}</strong> with a negative index, as \(\mathrm{{{top}}}\cdot\mathrm{{{bottom}}}^{{n}}\). What is n?"
    s = rf"Dividing by a power is multiplying by the negative power: {unit} = \(\mathrm{{{top}}}\cdot\mathrm{{{bottom}}}^{{{p}}}\), so n = {minus(p)}."
    record('es_unit_index', unit=unit)
    return practice(q_, s, 'Dividing by s is multiplying by s to the power minus one.', 1, p)


@mcq_kind('N7', 'rational_indices', 'fid')
def n7_m_unit(tier):
    unit, top, bottom, p = random.choice(_UNIT_FORMS)
    cands = [(F(-p), 'mcq.es_index_sign'), (F(1, -p), 'mcq.es_index_fraction_for_negative'), (F(p - 1), 'mcq.es_index_off_by_one')]
    if -p == 1:
        cands[1] = (F(p + 1), 'mcq.es_index_off_by_one')
    o, letter = opts(F(p), cands, fmt=lambda x: minus(frac(x)))
    q_ = rf"The unit {unit} is written \(\mathrm{{{top}}}\cdot\mathrm{{{bottom}}}^{{n}}\). What is n?"
    s = rf"{unit} = \(\mathrm{{{top}}}\cdot\mathrm{{{bottom}}}^{{{p}}}\). Answer: <strong>{letter}</strong>"
    record('es_unit_index', unit=unit)
    return q_, s, 'Dividing by a power is multiplying by the negative power.', 1, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N13 for 4P: (x + 1)ⁿ only; N14 (a ± b)³ (4P)
# ══════════════════════════════════════════════════════════════════════════════

def _n_x1(tier):
    return {F_: random.randint(4, 6), I_: random.randint(6, 8), D_: random.randint(8, 10)}[tier]


@practice_kind('N13', 'pascal_binomial', 'fid', courses=('4p',))
def n13_coeff_x1(tier):
    n = _n_x1(tier)
    k = random.randint(2, n - 2)
    c = math.comb(n, k)
    q = rf"What is the coefficient of \(x^{{{k}}}\) in the expansion of \((x + 1)^{{{n}}}\)?"
    s = (rf"The coefficients of \((x + 1)^{{{n}}}\) are row {n} of Pascal's triangle: {_row_text(_row(n))}. "
         rf"The term in \(x^{{{k}}}\) has the coefficient {c}.")
    record('es_binom_coeff', n=n, k=k, a=1, b=1)
    return practice(q, s, "Write out the row of Pascal's triangle whose second number is the power.", 2, c)


@mcq_kind('N13', 'pascal_binomial', 'fid', courses=('4p',))
def n13_m_coeff_x1(tier):
    while True:
        n = _n_x1(tier)
        k = random.randint(2, n - 2)
        c = math.comb(n, k)
        tagged = [(math.comb(n - 1, k), 'mcq.es_pascal_row_above'), (math.comb(n + 1, k), 'mcq.es_pascal_row_below'),
                  (n * k, 'mcq.es_binom_times')]
        if len({v for v, _ in tagged} | {c}) == 4:
            break
    o, letter = opts(c, tagged)
    q = rf"What is the coefficient of \(x^{{{k}}}\) in the expansion of \((x + 1)^{{{n}}}\)?"
    s = rf"Row {n} of Pascal's triangle is {_row_text(_row(n))}, so the coefficient is {c}. Answer: <strong>{letter}</strong>"
    record('es_binom_coeff', n=n, k=k, a=1, b=1)
    return q, s, "Write out the row of Pascal's triangle whose second number is the power.", 2, o, letter


@practice_kind('N13', 'pascal_binomial', 'fid', courses=('4p',))
def n13_expand_x1(tier):
    n = {F_: 3, I_: 4, D_: 5}[tier]
    terms = _expansion(1, 1, n)
    q = rf"Expand \((x + 1)^{{{n}}}\) fully."
    s = rf"Row {n} of Pascal's triangle gives the coefficients {_row_text(_row(n))}: \((x + 1)^{{{n}}} = {poly_text(terms)}\)."
    record('es_binom_expand', n=n, a=1, b=1)
    return practice(q, s, "Use the row of Pascal's triangle for the power.", 3, poly_text(terms, style='plain'), 'algebraic',
                    'Enter the expanded expression', answer_form='expanded')


@mcq_kind('N13', 'pascal_binomial', 'fid', courses=('4p',))
def n13_m_expand_x1(tier):
    n = {F_: 3, I_: 4, D_: 5}[tier]
    terms = _expansion(1, 1, n)
    tagged = [(poly_text([(1, n), (1, 0)], style='uni'), 'mcq.es_binom_ends_only'),
              (poly_text([(1, k) for k in range(n, -1, -1)], style='uni'), 'mcq.es_binom_no_coefficients'),
              (poly_text([(math.comb(n - 1, k) if k < n else 1, k) for k in range(n, -1, -1)], style='uni'),
               'mcq.es_pascal_row_above')]
    o, letter = sopts(poly_text(terms, style='uni'), tagged)
    q = rf"Which is the expansion of \((x + 1)^{{{n}}}\)?"
    s = rf"The coefficients are row {n} of Pascal's triangle, {_row_text(_row(n))}. Answer: <strong>{letter}</strong>"
    record('es_binom_expand', n=n, a=1, b=1)
    return q, s, "Use the row of Pascal's triangle for the power.", 2, o, letter


@practice_kind('N13', 'pascal_binomial', 'fid', courses=('4p',))
def n13_sum_x1(tier):
    n = _n_x1(tier)
    q = (f"What is the sum of the numbers in the row of Pascal's triangle that starts 1, {n}, {math.comb(n, 2)}, …?"
         if tier == F_ else rf"What is the sum of the coefficients in the expansion of \((x + 1)^{{{n}}}\)?")
    s = rf"With x = 1, every term of \((x + 1)^{{{n}}}\) becomes its coefficient: \(2^{{{n}}} = {2 ** n}\)."
    record('es_binom_sum', n=n, a=1, b=1)
    return practice(q, s, 'Put x = 1 into the expansion: every term becomes its coefficient.', 2, 2 ** n)


@mcq_kind('N13', 'pascal_binomial', 'fid', courses=('4p',))
def n13_m_sum_x1(tier):
    while True:
        n = _n_x1(tier)
        tagged = [(2 * n, 'mcq.es_binom_sum_times'), (n + 1, 'mcq.es_binom_terms_count'), (2 ** (n - 1), 'mcq.es_pascal_row_above')]
        if len({v for v, _ in tagged} | {2 ** n}) == 4:
            break
    o, letter = opts(2 ** n, tagged)
    q = rf"What is the sum of the coefficients in the expansion of \((x + 1)^{{{n}}}\)?"
    s = rf"Put x = 1: \(2^{{{n}}} = {2 ** n}\). Answer: <strong>{letter}</strong>"
    record('es_binom_sum', n=n, a=1, b=1)
    return q, s, 'Put x = 1 into the expansion: every term becomes its coefficient.', 1, o, letter


def _cube_setup(tier):
    if tier == F_:
        return 1, random.randint(2, 4)
    if tier == I_:
        return 1, -random.randint(2, 5)
    return random.choice([2, 3]), random.choice([1, -1, 2, -2])


@practice_kind('N14', 'pascal_binomial', 'fid')
def n14_expand(tier):
    a, b = _cube_setup(tier)
    terms = _expansion(a, b, 3)
    expr = _binomial_tex(a, b, 3)
    q = rf"Expand \({expr}\) fully."
    s = (rf"\((A + B)^3 = A^3 + 3A^2B + 3AB^2 + B^3\) with \(A = {poly_text([(a, 1)])}\) and \(B = {b}\): "
         rf"\({expr} = {poly_text(terms)}\).")
    record('es_binom_expand', n=3, a=a, b=b)
    return practice(q, s, 'Use (a + b)³ = a³ + 3a²b + 3ab² + b³, keeping the sign of each part.', 3,
                    poly_text(terms, style='plain'), 'algebraic', 'Enter the expanded expression', answer_form='expanded')


@mcq_kind('N14', 'pascal_binomial', 'fid')
def n14_m_expand(tier):
    a, b = _cube_setup(tier)
    terms = _expansion(a, b, 3)
    no_threes = [(a ** k * b ** (3 - k), k) for k in range(3, -1, -1)]
    tagged = [(poly_text([(a ** 3, 3), (b ** 3, 0)], style='uni'), 'mcq.es_binom_ends_only'),
              (poly_text(no_threes, style='uni'), 'mcq.es_cube_no_threes')]
    if b < 0:
        tagged.append((poly_text([(abs(c), k) for c, k in terms], style='uni'), 'mcq.es_cube_signs'))
    else:
        tagged.append((poly_text([(math.comb(3, k), k) for k in range(3, -1, -1)], style='uni'), 'mcq.es_binom_powers_missed'))
    o, letter = sopts(poly_text(terms, style='uni'), tagged)
    expr = _binomial_tex(a, b, 3)
    q = rf"Which is the expansion of \({expr}\)?"
    s = rf"\({expr} = {poly_text(terms)}\). Answer: <strong>{letter}</strong>"
    record('es_binom_expand', n=3, a=a, b=b)
    return q, s, 'Use (a + b)³ = a³ + 3a²b + 3ab² + b³, keeping the sign of each part.', 2, o, letter


@practice_kind('N14', 'pascal_binomial', 'fid')
def n14_cube_number(tier):
    base = random.choice([10, 20, 100] if tier != D_ else [10, 20, 30])
    d = random.choice([1, 2]) * (1 if tier == F_ else random.choice([1, -1]))
    x = base + d
    sg = '+' if d > 0 else '-'
    q = rf"Use \((a {sg} b)^3 = a^3 {sg} 3a^2b + 3ab^2 {sg} b^3\) to work out \({x}^3\) without a calculator."
    s = (rf"\({x}^3 = ({base} {sg} {abs(d)})^3 = {base ** 3} {sg} {3 * base ** 2 * abs(d)} + {3 * base * d * d} {sg} "
         rf"{abs(d) ** 3} = {x ** 3}\).")
    record('es_cube_number', x=x)
    return practice(q, s, 'Write the number as a round number plus or minus a small one.', 2, x ** 3)


@mcq_kind('N14', 'pascal_binomial', 'fid')
def n14_m_coeff(tier):
    while True:
        b = random.randint(2, 5) * (1 if tier == F_ else random.choice([1, -1]))
        k = random.choice([1, 2])
        c = math.comb(3, k) * b ** (3 - k)
        # for x² the "power used once" slip is the key itself (b has power 1), so the other middle term stands in
        # (Phase 6 review: the loop only ever kept the coefficient of x)
        slip = ((math.comb(3, k) * b, 'mcq.es_binom_power_once') if k == 1
                else (math.comb(3, 3 - k) * b ** k, 'mcq.es_binom_other_term'))
        tagged = [(math.comb(3, k), 'mcq.es_binom_powers_missed'), slip,
                  (math.comb(2, k) * b ** (3 - k), 'mcq.es_pascal_row_above')]
        if len({v for v, _ in tagged} | {c}) == 4:
            break
    o, letter = opts(c, tagged, fmt=lambda v: minus(v))
    xw = 'x' if k == 1 else 'x^{2}'
    q = rf"What is the coefficient of \({xw}\) in the expansion of \({_binomial_tex(1, b, 3)}\)?"
    s = rf"The term is \(3 \times {xw} \times {_br(b)}^{{{3 - k}}}\), so the coefficient is {minus(c)}. Answer: <strong>{letter}</strong>"
    record('es_binom_coeff', n=3, k=k, a=1, b=b)
    return q, s, 'The middle terms of (a + b)³ are 3a²b and 3ab². Raise b to its power, with its sign.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N16 y = a(x − p)² + q
# ══════════════════════════════════════════════════════════════════════════════

def _vertex_setup(tier):
    a = 1 if tier == F_ else random.choice([2, 3, -1, -2, F(1, 2)])
    return F(a), nz(-5, 5), nz(-9, 9)


def _vertex_tex(a, p, q):
    head = '' if a == 1 else '-' if a == -1 else tex_frac(a)
    return rf"y = {head}(x {'-' if p > 0 else '+'} {abs(p)})^2 {'+' if q > 0 else '-'} {abs(q)}"


def _vrec(a, p, q, ask):
    record('es_vertex_form', a_num=a.numerator, a_den=a.denominator, p=p, q=q, ask=ask)


@practice_kind('N16', 'quadratic_models', 'fid')
def n16_vertex(tier):
    a, p, q = _vertex_setup(tier)
    q_ = rf"What are the coordinates of the vertex of the parabola \({_vertex_tex(a, p, q)}\)?"
    s = (rf"In \(y = a(x - p)^2 + q\) the vertex is (p, q). Here p = {minus(p)} (the bracket says "
         rf"\(x {'-' if p > 0 else '+'} {abs(p)}\)) and q = {minus(q)}: the vertex is ({minus(p)}, {minus(q)}).")
    _vrec(a, p, q, 'vertex')
    return practice(q_, s, 'Compare with y = a(x − p)² + q. Watch the sign inside the bracket.', 1, f'{p}|{q}', 'vector',
                    'Enter the coordinates, e.g. (3, 4)')


@practice_kind('N16', 'quadratic_models', 'fid')
def n16_extreme(tier):
    a, p, q = _vertex_setup(tier)
    word = 'minimum' if a > 0 else 'maximum'
    q_ = rf"The parabola \({_vertex_tex(a, p, q)}\) has a {word} value. What is it?"
    s = (rf"The squared bracket is never negative and is 0 at x = {minus(p)}. "
         rf"{'With a > 0 the graph opens upwards' if a > 0 else 'With a < 0 the graph opens downwards'}, so the {word} "
         rf"value is y = {minus(q)}.")
    _vrec(a, p, q, 'extreme')
    return practice(q_, s, 'The squared bracket is zero at the vertex. What is y there?', 1, q)


@practice_kind('N16', 'quadratic_models', 'fi')
def n16_axis(tier):
    a, p, q = _vertex_setup(tier)
    q_ = rf"The axis of symmetry of the parabola \({_vertex_tex(a, p, q)}\) is the line x = h. What is h?"
    s = rf"The axis of symmetry goes through the vertex ({minus(p)}, {minus(q)}): it is x = {minus(p)}."
    _vrec(a, p, q, 'axis')
    return practice(q_, s, 'The axis of symmetry is the vertical line through the vertex.', 1, p)


@practice_kind('N16', 'quadratic_models', 'id')
def n16_y_intercept(tier):
    a, p, q = _vertex_setup(tier)
    yi = a * p * p + q
    head = '' if a == 1 else '-' if a == -1 else tex_frac(a)
    q_ = rf"Where does the parabola \({_vertex_tex(a, p, q)}\) cut the y-axis? Give the value of y."
    s = rf"Put x = 0: \(y = {head}({_br(-p)})^2 {'+' if q > 0 else '-'} {abs(q)} = {num(yi)}\)."
    _vrec(a, p, q, 'y_intercept')
    return practice(q_, s, 'On the y-axis, x = 0.', 2, num(yi))


@practice_kind('N16', 'quadratic_models', 'id')
def n16_roots_table(tier):
    while True:
        r1, r2 = sorted(random.sample(range(-3, 7), 2))
        if r2 - r1 >= 2:
            break
    a = random.choice([1, -1, 2])
    xs = list(range(r1 - 1, r2 + 2))
    ys = [a * (x - r1) * (x - r2) for x in xs]
    q = (f"The table shows values of a quadratic function y.{table_html([('x', *xs), ('y', *ys)])}"
         f"Use the table to write down the solutions of y = 0.")
    s = f"y = 0 at x = {minus(r1)} and at x = {minus(r2)}: these are the solutions (the graph cuts the x-axis there)."
    record('es_roots_table', xs=tuple(xs), ys=tuple(ys))
    return practice(q, s, 'Look for the values of x where y is zero.', 1, f'{r1},{r2}', 'quadratic_roots',
                    quadratic_roots_format_hint(2), answer_labels=quadratic_roots_ui_labels(2))


@practice_kind('N16', 'quadratic_models', 'd', courses=('6p',))
def n16_general(tier):
    a = F(random.choice([1, 2, 3, -1, -2]))
    p, q = nz(-5, 5), nz(-9, 9)
    b, c = -2 * a * p, a * p * p + q
    lead = '' if a == 1 else '-' if a == -1 else tex_frac(a)
    q_ = rf"Write \({_vertex_tex(a, p, q)}\) in the form \(y = {lead}x^2 + bx + c\). Give b and c."
    s = (rf"Expand the bracket: \((x {'-' if p > 0 else '+'} {abs(p)})^2 = x^2 {'-' if p > 0 else '+'} {2 * abs(p)}x + {p * p}\). "
         rf"Multiply by {num(a)} and add {minus(q)}: b = {minus(num(b))} and c = {minus(num(c))}.")
    record('es_vertex_general', a_num=a.numerator, a_den=a.denominator, p=p, q=q)
    return practice(q_, s, 'Expand the square first, then multiply by a and add q.', 2, f'{num(b)}|{num(c)}', 'number_pair',
                    'Enter b and c', answer_labels=['b', 'c'], answer_pair_sep='and')


def _pt(x, y):
    return f'({minus(num(x))}, {minus(num(y))})'


@mcq_kind('N16', 'quadratic_models', 'fid')
def n16_m_vertex(tier):
    while True:
        a, p, q = _vertex_setup(tier)
        tagged = [(_pt(-p, q), 'mcq.es_vertex_p_sign'), (_pt(p, -q), 'mcq.es_vertex_q_sign'), (_pt(q, p), 'mcq.es_vertex_swapped')]
        if len({t for t, _ in tagged} | {_pt(p, q)}) == 4:
            break
    o, letter = sopts(_pt(p, q), tagged)
    q_ = rf"What is the vertex of the parabola \({_vertex_tex(a, p, q)}\)?"
    s = rf"In \(y = a(x - p)^2 + q\) the vertex is (p, q) = {_pt(p, q)}. Answer: <strong>{letter}</strong>"
    _vrec(a, p, q, 'vertex')
    return q_, s, 'Compare with y = a(x − p)² + q. Watch the sign inside the bracket.', 1, o, letter


def _shift_text(p, q):
    return f"moved {abs(p)} {'right' if p > 0 else 'left'} and {abs(q)} {'up' if q > 0 else 'down'}"


@mcq_kind('N16', 'quadratic_models', 'fid')
def n16_m_shift(tier):
    while True:
        p, q = nz(-6, 6), nz(-8, 8)
        if abs(p) != abs(q):
            break
    key = _shift_text(p, q)
    tagged = [(_shift_text(-p, q), 'mcq.es_shift_p_sign'), (_shift_text(p, -q), 'mcq.es_shift_q_sign'),
              (_shift_text(q, p), 'mcq.es_shift_swapped')]
    o, letter = sopts(key, tagged)
    q_ = rf"How is the graph of \({_vertex_tex(F(1), p, q)}\) obtained from the graph of \(y = x^2\)?"
    s = (rf"\(y = (x - p)^2 + q\) is \(y = x^2\) moved p to the right and q up. Here p = {minus(p)} and q = {minus(q)}: "
         rf"{key}. Answer: <strong>{letter}</strong>")
    record('es_vertex_shift', p=p, q=q)
    return q_, s, 'x − p inside the bracket moves the graph p to the right; + q outside moves it q up.', 1, o, letter


def _extreme_text(kind, v):
    return f'a {kind} of {minus(num(v))}'


@mcq_kind('N16', 'quadratic_models', 'fid')
def n16_m_extreme(tier):
    while True:
        a, p, q = _vertex_setup(tier)
        word, other = ('minimum', 'maximum') if a > 0 else ('maximum', 'minimum')
        tagged = [(_extreme_text(other, q), 'mcq.es_extreme_kind'), (_extreme_text(word, p), 'mcq.es_extreme_p'),
                  (_extreme_text(word, -q), 'mcq.es_vertex_q_sign')]
        if len({t for t, _ in tagged} | {_extreme_text(word, q)}) == 4:
            break
    o, letter = sopts(_extreme_text(word, q), tagged)
    q_ = rf"Which is true of the parabola \({_vertex_tex(a, p, q)}\)? It has …"
    s = (rf"a = {num(a)} is {'positive, so the parabola opens upwards' if a > 0 else 'negative, so the parabola opens downwards'}; "
         rf"its {word} value is q = {minus(q)}. Answer: <strong>{letter}</strong>")
    _vrec(a, p, q, 'extreme_kind')
    return q_, s, 'The sign of a decides whether the parabola opens upwards or downwards.', 1, o, letter


@mcq_kind('N16', 'quadratic_models', 'fid')
def n16_m_axis(tier):
    while True:
        a, p, q = _vertex_setup(tier)
        tagged = [(f'x = {minus(-p)}', 'mcq.es_vertex_p_sign'), (f'x = {minus(q)}', 'mcq.es_axis_q'),
                  (f'y = {minus(q)}', 'mcq.es_axis_horizontal')]
        if len({t for t, _ in tagged} | {f'x = {minus(p)}'}) == 4:
            break
    o, letter = sopts(f'x = {minus(p)}', tagged)
    q_ = rf"What is the axis of symmetry of the parabola \({_vertex_tex(a, p, q)}\)?"
    s = rf"The vertical line through the vertex ({minus(p)}, {minus(q)}): x = {minus(p)}. Answer: <strong>{letter}</strong>"
    _vrec(a, p, q, 'axis')
    return q_, s, 'The axis of symmetry is the vertical line through the vertex.', 1, o, letter


@mcq_kind('N16', 'quadratic_models', 'id')
def n16_m_y_intercept(tier):
    while True:
        a, p, q = _vertex_setup(tier)
        yi = a * p * p + q
        tagged = [(F(q), 'mcq.es_intercept_q_only'), (F(p * p + q), 'mcq.es_intercept_a_missed'),
                  (a * (0 - p) + q, 'mcq.es_intercept_not_squared')]
        if (len({num(v) for v, _ in tagged} | {num(yi)}) == 4 and _exact2(*(v for v, _ in tagged))
                and (yi <= 0 or all(v > 0 for v, _ in tagged)) and notes_kept(yi, [v for v, _ in tagged], num)):
            break
    o, letter = opts(yi, tagged, fmt=lambda v: minus(num(v)))
    q_ = rf"Where does the parabola \({_vertex_tex(a, p, q)}\) cut the y-axis? y = …"
    s = rf"Put x = 0: y = {num(yi)}. Answer: <strong>{letter}</strong>"
    _vrec(a, p, q, 'y_intercept')
    return q_, s, 'On the y-axis, x = 0.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N20 growth factor, N21 linear or exponential, N22 aˣ = k
# ══════════════════════════════════════════════════════════════════════════════

def _pct_setup(tier):
    pct = random.choice([2, 3, 4, 5, 6, 8, 12, 15] if tier != F_ else [5, 10, 20, 25, 50])
    up = tier == F_ or random.random() < 0.6
    return pct, up


_GROWING = ("A town's population", 'The number of cyclists in a city', 'The value of a painting')


@practice_kind('N20', 'exponential_models', 'fid')
def n20_factor(tier):
    pct, up = _pct_setup(tier)
    factor = 1 + F(pct, 100) * (1 if up else -1)
    q = (f"{random.choice(_GROWING)} {'grows' if up else 'decreases'} by <strong>{pct}%</strong> every year. By what number "
         f"is it multiplied each year?")
    s = (f"{'Adding' if up else 'Taking away'} {pct}% leaves {100 + pct if up else 100 - pct}% of the amount: the factor is "
         f"{100 + pct if up else 100 - pct} ÷ 100 = {_decimal(factor)}.")
    record('es_growth_factor', pct=pct, sign='up' if up else 'down')
    return practice(q, s, 'Start from 100%, add or take away the percentage, then divide by 100.', 1, _decimal(factor))


@mcq_kind('N20', 'exponential_models', 'fid')
def n20_m_factor(tier):
    while True:
        pct, up = _pct_setup(tier)
        sg = 1 if up else -1
        factor = 1 + F(pct, 100) * sg
        tagged = [(F(pct, 100), 'mcq.es_factor_rate_only'), (1 - F(pct, 100) * sg, 'mcq.es_factor_direction'),
                  (1 + F(pct, 10) * sg, 'mcq.es_factor_decimal_place')]
        if all(v > 0 for v, _ in tagged) and len({_decimal(v) for v, _ in tagged} | {_decimal(factor)}) == 4:
            break
    o, letter = opts(factor, tagged, fmt=_decimal)
    q = f"An amount {'grows' if up else 'decreases'} by {pct}% each year. By what number is it multiplied each year?"
    s = f"{100 + sg * pct}% of the amount is left: the factor is {_decimal(factor)}. Answer: <strong>{letter}</strong>"
    record('es_growth_factor', pct=pct, sign='up' if up else 'down')
    return q, s, 'Start from 100%, add or take away the percentage, then divide by 100.', 1, o, letter


@practice_kind('N20', 'exponential_models', 'fid')
def n20_percent(tier):
    pct, up = _pct_setup(tier)
    factor = 1 + F(pct, 100) * (1 if up else -1)
    q = (f"Each year an amount is multiplied by <strong>{_decimal(factor)}</strong>. By what percentage does it "
         f"{'increase' if up else 'decrease'} each year?")
    s = f"{_decimal(factor)} is {num(factor * 100)}% of the amount: {'an increase' if up else 'a decrease'} of {pct}%."
    record('es_factor_percent', factor_word=_decimal(factor))
    return practice(q, s, 'Write the factor as a percentage of the amount, then compare it with 100%.', 1, pct)


def _value_setup(tier):
    if tier == F_:
        return random.choice([50, 100, 200, 300]), F(random.choice([2, 3])), random.randint(3, 5), None
    start = random.choice([800, 1500, 2000, 2500, 5000])
    pct = random.choice([2, 3, 4, 5, 6])
    up = tier == I_ or random.random() < 0.5
    return start, 1 + F(pct, 100) * (1 if up else -1), random.randint(3, 6), (pct, up)


def _value_q(start, factor, years, rate):
    if rate is None:
        return (f"A colony of <strong>{start}</strong> bacteria is multiplied by <strong>{num(factor)}</strong> every hour. "
                f"How many bacteria are there after <strong>{years}</strong> hours?")
    pct, up = rate
    return (f"€{start} is in an account that {'grows' if up else 'falls'} by {pct}% each year. How many euros is it worth "
            f"after <strong>{years}</strong> years? Give your answer to the nearest cent.")


def _value_record(start, factor, years, rate):
    if rate is None:
        record('es_growth_value', start=start, factor=factor, steps=years)
    else:
        record('es_growth_value', start=start, pct=rate[0], steps=years, sign='up' if rate[1] else 'down')


@practice_kind('N20', 'exponential_models', 'fid')
def n20_value(tier):
    start, factor, years, rate = _value_setup(tier)
    v = start * factor ** years
    shown = num(v) if rate is None else fixed(v, 2)
    s = (rf"Multiply by the factor once for each step: \({start} \times {_decimal(factor)}^{{{years}}} = {shown}\)"
         + ('.' if rate is None else ' euros.'))
    _value_record(start, factor, years, rate)
    return practice(_value_q(start, factor, years, rate), s, 'Find the factor for one step, then raise it to the number of steps.',
                    2, shown)


@mcq_kind('N20', 'exponential_models', 'fid')
def n20_m_value(tier):
    while True:
        start, factor, years, rate = _value_setup(tier)
        v = start * factor ** years
        fmt = num if rate is None else (lambda x: fixed(x, 2))
        tagged = [(start * (1 + (factor - 1) * years), 'mcq.es_growth_simple'), (start * factor * years, 'mcq.es_growth_times_n'),
                  (start * factor ** (years - 1), 'mcq.es_growth_one_step_short')]
        if len({fmt(x) for x, _ in tagged} | {fmt(v)}) == 4:
            break
    o, letter = opts(v, tagged, fmt=fmt)
    s = rf"\({start} \times {_decimal(factor)}^{{{years}}} = {fmt(v)}\). Answer: <strong>{letter}</strong>"
    _value_record(start, factor, years, rate)
    return _value_q(start, factor, years, rate), s, 'Multiply by the factor once for each step.', 2, o, letter


@practice_kind('N20', 'exponential_models', 'id')
def n20_factor_table(tier):
    start = random.choice([200, 400, 500, 800, 1000])
    factor = random.choice([F(11, 10), F(6, 5), F(3, 2), F(4, 5), F(9, 10), F(1, 2)])
    xs = [0, 1, 2, 3]
    ys = [start * factor ** n for n in xs]
    rows = [('year', *xs), ('amount', *[num(y) for y in ys])]
    q = f"The table shows an amount that is multiplied by the same number each year.{table_html(rows)}By what number is it multiplied each year?"
    s = (f"Divide one year's amount by the year before: {num(ys[1])} ÷ {num(ys[0])} = {_decimal(factor)} "
         f"(check: {num(ys[2])} ÷ {num(ys[1])} = {_decimal(factor)}).")
    record('es_factor_table', xs=tuple(xs), ys=tuple(ys))
    return practice(q, s, 'Divide each amount by the one before it.', 2, _decimal(factor))


_LINEAR_T = 'linear: the same amount is added each time'
_EXP_T = 'exponential: each value is multiplied by the same number'
_NEITHER_T = 'neither'


def _lin_exp(tier):
    kind = random.choice(['linear', 'exponential', 'neither'] if tier != F_ else ['linear', 'exponential'])
    start = random.randint(2, 9)
    if kind == 'linear':
        d = nz(-5, 8)
        while start + 4 * d <= 0:
            start += 5
        return kind, [F(start + d * k) for k in range(5)]
    if kind == 'exponential':
        f = random.choice([2, 3]) if tier == F_ else random.choice([2, 3, F(1, 2)])
        if f == F(1, 2):
            start = 16 * random.randint(1, 4)
        return kind, [start * F(f) ** k for k in range(5)]
    return kind, [F(start + k * k) for k in range(5)]


def _lin_exp_table(ys):
    return table_html([('t', *range(5)), ('y', *[num(y) for y in ys])])


@practice_kind('N21', 'exponential_models', 'fid')
def n21_table_kind(tier):
    kind, ys = _lin_exp(tier)
    correct = {'linear': _LINEAR_T, 'exponential': _EXP_T, 'neither': _NEITHER_T}[kind]
    diffs = [ys[k + 1] - ys[k] for k in range(4)]
    ratios = [ys[k + 1] / ys[k] for k in range(4)]
    why = {'linear': 'The differences are equal', 'exponential': 'The ratios are equal',
           'neither': 'Neither the differences nor the ratios are equal'}[kind]
    q = f"Look at the table.{_lin_exp_table(ys)}Is y linear in t, exponential, or neither?"
    s = (f"The differences are {', '.join(minus(num(d)) for d in diffs)} and the ratios are "
         f"{', '.join(num(r) for r in ratios)}. {why}. Answer: {{L}}")
    record('es_lin_exp_table', ys=tuple(ys))
    return choice(q, s, 'Linear: the differences are equal. Exponential: the ratios are equal.', 1,
                  [_LINEAR_T, _EXP_T, _NEITHER_T], correct)


def _lin_exp_next(ys, kind):
    return ys[-1] + (ys[1] - ys[0]) if kind == 'linear' else ys[-1] * ys[1] / ys[0]


@practice_kind('N21', 'exponential_models', 'fid')
def n21_next(tier):
    while True:
        kind, ys = _lin_exp(tier)
        if kind != 'neither':
            break
    nxt = _lin_exp_next(ys, kind)
    q = f"The table shows {'a linear' if kind == 'linear' else 'an exponential'} pattern.{_lin_exp_table(ys)}What is y when t = 5?"
    step = minus(num(ys[1] - ys[0])) if kind == 'linear' else num(ys[1] / ys[0])
    s = f"{'The same amount' if kind == 'linear' else 'The same factor'}, {step}, each step: y = {num(nxt)}."
    record('es_lin_exp_next', ys=tuple(ys))
    return practice(q, s, 'Find what is added (linear) or what multiplies (exponential) each time.', 1, num(nxt))


@mcq_kind('N21', 'exponential_models', 'fid')
def n21_m_next(tier):
    while True:
        kind, ys = _lin_exp(tier)
        if kind == 'neither':
            continue
        key = _lin_exp_next(ys, kind)
        if kind == 'linear':
            tagged = [(ys[-1] * ys[1] / ys[0], 'mcq.es_next_exponential'), (ys[-1] + 2 * (ys[1] - ys[0]), 'mcq.es_next_two_steps')]
        else:
            tagged = [(ys[-1] + (ys[-1] - ys[-2]), 'mcq.es_next_linear'), (key * ys[1] / ys[0], 'mcq.es_next_two_steps')]
        tagged.append((ys[-1], 'mcq.es_next_repeat'))
        if (len({num(v) for v, _ in tagged} | {num(key)}) == 4 and all(v > 0 for v, _ in tagged) and key > 0
                and _exact2(*(v for v, _ in tagged))):
            break
    o, letter = opts(key, tagged, fmt=num)
    q = f"The table shows {'a linear' if kind == 'linear' else 'an exponential'} pattern.{_lin_exp_table(ys)}What is y when t = 5?"
    s = f"y = {num(key)}. Answer: <strong>{letter}</strong>"
    record('es_lin_exp_next', ys=tuple(ys))
    return q, s, 'Linear patterns add the same amount; exponential patterns multiply by the same number.', 1, o, letter


def _exp_eq(tier):
    a = random.choice([2, 3, 5, 10] if tier == F_ else [2, 3, 4, 5])
    x = random.randint(2, 5) if tier == F_ else random.choice([-3, -2, -1, 2, 3, 4, 5])
    c = 1 if tier != D_ else random.choice([2, 3, 5])
    return a, x, c, c * F(a) ** x


def _exp_lhs(a, c):
    return rf'{c} \cdot {a}^x' if c != 1 else f'{a}^x'


@practice_kind('N22', 'exponential_models', 'fid')
def n22_solve(tier):
    a, x, c, k = _exp_eq(tier)
    powers = ', '.join(rf'\({a}^{{{n}}} = {tex_frac(F(a) ** n)}\)' for n in range(-3, 6))
    q = rf"Solve \({_exp_lhs(a, c)} = {tex_frac(k)}\). These powers may help: {powers}."
    s = (rf"{'Divide by ' + str(c) + ': ' if c != 1 else ''}\({a}^x = {tex_frac(k / c)}\), and "
         rf"\({a}^{{{x}}} = {tex_frac(k / c)}\), so x = {minus(x)}.")
    record('es_exp_equation', a=a, c=c, k_num=k.numerator, k_den=k.denominator)
    return practice(q, s, 'Find which power of the base gives the number. A fraction comes from a negative power.', 2, x)


@mcq_kind('N22', 'exponential_models', 'fid')
def n22_m_solve(tier):
    while True:
        a, x, c, k = _exp_eq(tier)
        rhs = k / c
        tagged = [(rhs / a, 'mcq.es_exp_divided'), (F(x + 1), 'mcq.es_exp_off_by_one'), (F(-x), 'mcq.es_exp_sign')]
        if len({num(v) for v, _ in tagged} | {num(x)}) == 4 and _exact2(rhs / a):
            break
    o, letter = opts(F(x), tagged, fmt=lambda v: minus(num(v)))
    q = rf"Solve \({_exp_lhs(a, c)} = {tex_frac(k)}\)."
    s = rf"\({a}^{{{x}}} = {tex_frac(rhs)}\), so x = {minus(x)}. Answer: <strong>{letter}</strong>"
    record('es_exp_equation', a=a, c=c, k_num=k.numerator, k_den=k.denominator)
    return q, s, 'Find which power of the base gives the number.', 2, o, letter


def _first_setup():
    while True:
        start = random.choice([1000, 1500, 2000, 2500])
        pct = random.choice([4, 5, 6, 8, 10])
        target = start * random.choice([F(3, 2), F(7, 5), F(13, 10), F(8, 5)])
        values = [start * (1 + F(pct, 100)) ** n for n in range(10)]
        first = next((n for n, v in enumerate(values) if v > target), None)
        if first is not None and 2 <= first <= 8 and target.denominator == 1 and all(v != target for v in values):
            return start, pct, int(target), values, first


def _first_q(start, pct, target, values, first):
    rows = [('year', *range(first + 2)), ('value (€)', *[fixed(v, 2) for v in values[:first + 2]])]
    return (f"€{start} grows by {pct}% each year. The table shows its value.{table_html(rows)}"
            f"After how many whole years is it first worth more than €{target}?")


# an inequality ("first worth more than") is 6P: 6p.s5.A09 (Phase 6 review)
@practice_kind('N22', 'exponential_models', 'id', courses=('6p',))
def n22_first_year(tier):
    start, pct, target, values, first = _first_setup()
    s = (f"After {first - 1} years it is €{fixed(values[first - 1], 2)}; after {first} years €{fixed(values[first], 2)}, "
         f"more than €{target}. So {first} years.")
    record('es_first_exceed', start=start, pct=pct, target=target)
    return practice(_first_q(start, pct, target, values, first), s,
                    'Read along the table to the first value that is more than the target.', 2, first)


@mcq_kind('N22', 'exponential_models', 'id', courses=('6p',))
def n22_m_first_year(tier):
    start, pct, target, values, first = _first_setup()
    tagged = [(first - 1, 'mcq.es_first_time_before'), (first + 1, 'mcq.es_first_time_after'),
              (first + 2, 'mcq.es_first_time_after')]
    o, letter = opts(first, tagged)
    s = f"After {first} years it is €{fixed(values[first], 2)}, the first value above €{target}. Answer: <strong>{letter}</strong>"
    record('es_first_exceed', start=start, pct=pct, target=target)
    return _first_q(start, pct, target, values, first), s, 'Read along the table to the first value that is more than the target.', 1, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N28 flowcharts, N29 loops and programs
# ══════════════════════════════════════════════════════════════════════════════

def _flow_branch():
    return random.randint(2, 5), random.randint(1, 9), random.randint(10, 30), random.randint(2, 12), random.randint(1, 9)


def _branch(y, t, sub):
    return y - sub if y > t else y


def _flow_chart(m, c, t, sub):
    return flowchart('branch', ['Input x', f'y = {m}x + {c}', f'Is y > {t}?', f'y = y − {sub}', 'Output y'])


@practice_kind('N28', 'algorithms', 'fid')
def n28_flow_output(tier):
    m, c, t, sub, x = _flow_branch()
    y = m * x + c
    out = _branch(y, t, sub)
    q = f"Follow the flowchart.{_flow_chart(m, c, t, sub)}What is the output when the input is <strong>{x}</strong>?"
    step = f'Yes, so y = {y} − {sub} = {out}' if y > t else f'No, so y stays {y}'
    s = f"y = {m} × {x} + {c} = {y}. Is {y} > {t}? {step}. The output is {out}."
    record('es_flowchart', m=m, c=c, t=t, sub=sub, x=x)
    return practice(q, s, 'Work out each box in turn. At the question, follow Yes or No.', 2, out)


@mcq_kind('N28', 'algorithms', 'fid')
def n28_m_flow_output(tier):
    while True:
        m, c, t, sub, x = _flow_branch()
        y = m * x + c
        out = _branch(y, t, sub)
        tagged = [(y if y > t else y - sub, 'mcq.es_flow_other_branch'), (_branch(m * (x + c), t, sub), 'mcq.es_flow_order'),
                  (_branch(m * x, t, sub), 'mcq.es_flow_step_missed')]
        if len({v for v, _ in tagged} | {out}) == 4 and all(v > 0 for v, _ in tagged) and out > 0:
            break
    o, letter = opts(out, tagged)
    q = f"Follow the flowchart.{_flow_chart(m, c, t, sub)}What is the output when the input is {x}?"
    s = f"y = {m} × {x} + {c} = {y}; {y} {'>' if y > t else '≤'} {t}, so the output is {out}. Answer: <strong>{letter}</strong>"
    record('es_flowchart', m=m, c=c, t=t, sub=sub, x=x)
    return q, s, 'Work out each box in turn. At the question, follow Yes or No.', 2, o, letter


def _flow_loop():
    while True:
        n0, m, t = random.randint(2, 9), random.choice([2, 3]), random.choice([50, 100, 200, 500])
        values = [n0]
        while values[-1] <= t:
            values.append(values[-1] * m)
        if 3 <= len(values) - 1 <= 6:
            return n0, m, t, values


def _loop_chart(m, t):
    return flowchart('loop', ['Input n', f'n = {m}n', f'Is n > {t}?', 'Output n'])


@practice_kind('N28', 'algorithms', 'id')
def n28_flow_loop(tier):
    n0, m, t, values = _flow_loop()
    q = f"Follow the flowchart.{_loop_chart(m, t)}What is the output when the input is <strong>{n0}</strong>?"
    s = (f"n goes {', '.join(map(str, values))}. The first value more than {t} is {values[-1]}, so the loop stops and "
         f"outputs {values[-1]}.")
    record('es_flow_loop', n0=n0, m=m, t=t)
    return practice(q, s, 'Go round the loop, writing n down each time, until the answer to the question is Yes.', 2,
                    values[-1])


@mcq_kind('N28', 'algorithms', 'id')
def n28_m_flow_loop(tier):
    n0, m, t, values = _flow_loop()
    tagged = [(values[-2], 'mcq.es_loop_one_short'), (values[-1] * m, 'mcq.es_loop_one_extra'),
              (len(values) - 1, 'mcq.es_loop_count_for_value')]
    o, letter = opts(values[-1], tagged)
    q = f"Follow the flowchart.{_loop_chart(m, t)}What is the output when the input is {n0}?"
    s = f"n goes {', '.join(map(str, values))}; the loop stops at {values[-1]}. Answer: <strong>{letter}</strong>"
    record('es_flow_loop', n0=n0, m=m, t=t)
    return q, s, 'Go round the loop until the answer to the question is Yes.', 2, o, letter


def _repeat_setup(tier):
    start = random.randint(1, 6)
    times = random.randint(3, 4) if tier == F_ else random.randint(3, 5)
    mult = 2 if tier == F_ else random.choice([2, 3])
    add = random.choice([0, 1]) if tier == F_ else random.choice([1, -1, 2, 3])
    return start, times, mult, add


def _repeat_program(start, times, mult, add):
    rhs = f'{mult} × x' + ('' if add == 0 else f" {'+' if add > 0 else '−'} {abs(add)}")
    return _code([f'x ← {start}', f'repeat {times} times', f'    x ← {rhs}', 'end repeat', 'output x'])


def _run_repeat(start, times, mult, add):
    seen = [start]
    for _ in range(times):
        seen.append(mult * seen[-1] + add)
    return seen


@practice_kind('N29', 'algorithms', 'fid')
def n29_repeat(tier):
    start, times, mult, add = _repeat_setup(tier)
    seen = _run_repeat(start, times, mult, add)
    q = f"What does this program output?{_repeat_program(start, times, mult, add)}"
    s = f"x takes the values {', '.join(map(str, seen))}: after {times} times through the loop the output is {seen[-1]}."
    record('es_loop_repeat', start=start, times=times, mult=mult, add=add)
    return practice(q, s, 'Write down x after each time through the loop.', 2, seen[-1])


@mcq_kind('N29', 'algorithms', 'fid')
def n29_m_repeat(tier):
    while True:
        start, times, mult, add = _repeat_setup(tier)
        seen = _run_repeat(start, times, mult, add)
        order = start
        for _ in range(times):
            order = mult * (order + add)
        tagged = [(seen[-2], 'mcq.es_loop_one_short'), (mult * seen[-1] + add, 'mcq.es_loop_one_extra'),
                  (order, 'mcq.es_loop_order')]
        if len({v for v, _ in tagged} | {seen[-1]}) == 4:
            break
    o, letter = opts(seen[-1], tagged, fmt=lambda v: minus(v))
    q = f"What does this program output?{_repeat_program(start, times, mult, add)}"
    s = f"x takes the values {', '.join(map(str, seen))}. Answer: <strong>{letter}</strong>"
    record('es_loop_repeat', start=start, times=times, mult=mult, add=add)
    return q, s, 'Write down x after each time through the loop.', 2, o, letter


def _while_setup(tier):
    target = random.randint(15, 60) if tier != D_ else random.randint(40, 120)
    step = random.choice([3, 4, 5, 6]) if tier == F_ else random.choice([0, 0, 3, 5, 7])     # 0: add n itself
    return target, step


def _while_program(target, step):
    add = 'n' if step == 0 else str(step)
    return _code(['n ← 0', 'total ← 0', f'while total &lt; {target}', '    n ← n + 1', f'    total ← total + {add}',
                  'end while', 'output n'])


def _run_while(target, step):
    n = total = 0
    while total < target:
        n += 1
        total += n if step == 0 else step
    return n, total


@practice_kind('N29', 'algorithms', 'fid')
def n29_while(tier):
    target, step = _while_setup(tier)
    n, total = _run_while(target, step)
    q = f"What does this program output?{_while_program(target, step)}"
    s = f"The loop stops when total is no longer less than {target}: that happens with n = {n} (total = {total})."
    record('es_loop_while', target=target, step=step)
    return practice(q, s, 'Make a table of n and total, and stop as soon as the condition is false.', 2, n)


@mcq_kind('N29', 'algorithms', 'fid')
def n29_m_while(tier):
    while True:
        target, step = _while_setup(tier)
        n, total = _run_while(target, step)
        tagged = [(n - 1, 'mcq.es_loop_one_short'), (n + 1, 'mcq.es_loop_one_extra'), (total, 'mcq.es_loop_total_for_count')]
        if len({v for v, _ in tagged} | {n}) == 4 and n > 1:
            break
    o, letter = opts(n, tagged)
    q = f"What does this program output?{_while_program(target, step)}"
    s = f"The loop stops with n = {n} and total = {total}. Answer: <strong>{letter}</strong>"
    record('es_loop_while', target=target, step=step)
    return q, s, 'Make a table of n and total, and stop as soon as the condition is false.', 2, o, letter


def _assign_program(p, q):
    return _code([f'a ← {p}', f'b ← a + {q}', 'a ← a × b', 'b ← a − b', 'output b'])


@practice_kind('N29', 'algorithms', 'fid')
def n29_assign(tier):
    p, q = random.randint(2, 9), random.randint(1, 6)
    b1, a2 = p + q, p * (p + q)
    q_ = f"What does this program output?{_assign_program(p, q)}"
    s = f"a = {p}, then b = {p} + {q} = {b1}, then a = {p} × {b1} = {a2}, then b = {a2} − {b1} = {a2 - b1}. The output is {a2 - b1}."
    record('es_assign', p=p, q=q)
    return practice(q_, s, 'Each line uses the values the variables have at that moment.', 2, a2 - b1)


@mcq_kind('N29', 'algorithms', 'fid')
def n29_m_assign(tier):
    while True:
        p, q = random.randint(2, 9), random.randint(1, 6)
        b1, a2 = p + q, p * (p + q)
        # a ← a × b read as a ← a + b leaves a = p + b, and then b ← a − b gives p back
        tagged = [(p, 'mcq.es_assign_added'), (b1, 'mcq.es_assign_first_value'), (a2, 'mcq.es_assign_other_variable')]
        if len({v for v, _ in tagged} | {a2 - b1}) == 4:
            break
    o, letter = opts(a2 - b1, tagged, fmt=lambda v: minus(v))
    q_ = f"What does this program output?{_assign_program(p, q)}"
    s = f"b = {b1}, a = {a2}, then b = {a2} − {b1} = {a2 - b1}. Answer: <strong>{letter}</strong>"
    record('es_assign', p=p, q=q)
    return q_, s, 'Each line uses the values the variables have at that moment.', 2, o, letter


def _heron_setup():
    n = random.choice([v for v in range(5, 60) if math.isqrt(v) ** 2 != v])
    return n, math.isqrt(n), random.choice([1, 2])


def _heron_program(n, x0, steps):
    return _code([f'x ← {x0}', f'repeat {steps} {"time" if steps == 1 else "times"}', f'    x ← (x + {n} ÷ x) ÷ 2',
                  'end repeat', 'output x'])


def _run_heron(n, x0, steps, step=None):
    """x after ``steps`` passes of the loop; ``step`` replaces the loop body (a pupil's slip)."""
    x = F(x0)
    for _ in range(steps):
        x = step(x) if step else (x + F(n) / x) / 2
    return x


@practice_kind('N29', 'algorithms', 'id')
def n29_heron(tier):
    n, x0, steps = _heron_setup()
    x = _run_heron(n, x0, steps)
    q = (f"This program uses Heron's method to approximate √{n}.{_heron_program(n, x0, steps)}What does it output? "
         f"Give your answer to 3 decimal places.")
    s = (f"Each step replaces x by the mean of x and {n} ÷ x. After {steps} {'step' if steps == 1 else 'steps'} x = "
         f"{fixed(x, 3)} (√{n} ≈ {fixed(F(math.sqrt(n)), 3)}).")
    record('es_heron', n=n, x0=x0, steps=steps)
    return practice(q, s, 'Work out n ÷ x, add x, then halve. Repeat if the loop says so.', 2, fixed(x, 3))


@mcq_kind('N29', 'algorithms', 'id')
def n29_m_heron(tier):
    while True:
        n, x0, steps = _heron_setup()
        x = _run_heron(n, x0, steps)
        other = (_run_heron(n, x0, steps - 1), 'mcq.es_loop_one_short') if steps > 1 else (_run_heron(n, x0, 2), 'mcq.es_loop_one_extra')
        tagged = [(_run_heron(n, x0, steps, lambda x: (x + n) / 2), 'mcq.es_heron_n_not_divided'),
                  (_run_heron(n, x0, steps, lambda x: x + n / x), 'mcq.es_heron_not_halved'), other]
        if len({fixed(v, 3) for v, _ in tagged} | {fixed(x, 3)}) == 4:
            break
    o, letter = opts(x, tagged, fmt=lambda v: fixed(v, 3))
    q = (f"This program uses Heron's method to approximate √{n}.{_heron_program(n, x0, steps)}What does it output, to 3 "
         f"decimal places?")
    s = f"x = {fixed(x, 3)}. Answer: <strong>{letter}</strong>"
    record('es_heron', n=n, x0=x0, steps=steps)
    return q, s, 'Work out n ÷ x, add x, then halve. Repeat if the loop says so.', 2, o, letter
