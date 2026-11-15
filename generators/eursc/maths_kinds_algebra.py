"""European School kinds, number and algebra (docs/EURSC_MATHS_S4_S5_PLAN.md, Phase 2).

N1 exact and approximate values, N2 Σ and Δ, N3 rational numbers and the number sets, N4 √(a²) = |a|, N8 and N8b
direct and inverse proportion (tables and graphs), N9 ax + by + c = 0 and y = mx + p, N10 relation or function,
N11 variable or parameter, N12 degree and coefficients, N13 Pascal's triangle, N15 y = axⁿ and simple quadratics,
N56 products by an identity, N66 the division-by-zero fallacy, N67 the proof that √2 is irrational.

Every computed kind records its inputs (``record``) for ``scripts/gcse_verify/solvers_eursc_maths.py``; the wrong
options of a multiple-choice kind are computed slips whose notes ``scripts/gcse_verify/mcq_notes.py`` re-derives.
"""
from __future__ import annotations

import math
import random
from decimal import ROUND_HALF_UP, Decimal, localcontext
from fractions import Fraction as F

from generators.eursc.maths_drawings import proportion_graph
from generators.eursc.maths_kinds import mcq_kind, practice_kind
from generators.eursc.maths_kinds_common import (
    choice,
    frac,
    minus,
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


def _recurring(x):
    d = F(x).denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d > 1


def _sqrt_dp(n, dp):
    with localcontext() as ctx:
        ctx.prec = 40
        return Decimal(n).sqrt().quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP)


def _square_free(n):
    return all(n % (p * p) for p in range(2, int(math.isqrt(n)) + 1))


def _simplify_root(n):
    k = 1
    for p in range(int(math.isqrt(n)), 1, -1):
        if n % (p * p) == 0:
            k, n = p, n // (p * p)
            break
    return k, n


def _br(v):
    """A number inside an expression, negative ones in brackets."""
    return f'({minus(v)})' if v < 0 else str(v)


# ══════════════════════════════════════════════════════════════════════════════
# N1 exact against approximate values
# ══════════════════════════════════════════════════════════════════════════════

_RECURRING_DENS = (3, 6, 7, 9, 11, 12, 13, 15)


@practice_kind('N1', 'calculations', 'fi')
def n1_exact_value(tier):
    """The exact value of a fraction sum, difference or product whose decimal recurs (a calculator rounds it)."""
    ops = ('add',) if tier == F_ else ('add', 'sub', 'mul')
    while True:
        b, d = random.sample(_RECURRING_DENS, 2)
        a, c = random.randint(1, b - 1), random.randint(1, d - 1)
        if math.gcd(a, b) != 1 or math.gcd(c, d) != 1:
            continue
        op = random.choice(ops)
        x = F(a, b) + F(c, d) if op == 'add' else F(a, b) - F(c, d) if op == 'sub' else F(a, b) * F(c, d)
        if x > 0 and _recurring(x) and x.denominator <= 99:
            break
    sym = {'add': '+', 'sub': '-', 'mul': r'\times'}[op]
    expr = rf'\frac{{{a}}}{{{b}}} {sym} \frac{{{c}}}{{{d}}}'
    shown = f'{float(x):.10g}'
    if op == 'mul':
        last = '' if F(a * c, b * d) == x and x.denominator == b * d else f' = {tex_frac(x)}'
        work = rf'\(\frac{{{a} \times {c}}}{{{b} \times {d}}} = \frac{{{a * c}}}{{{b * d}}}{last}\)'
    else:
        lcm = b * d // math.gcd(b, d)
        top = a * (lcm // b) + (c * (lcm // d) if op == 'add' else -c * (lcm // d))
        last = '' if x.denominator == lcm else f' = {tex_frac(x)}'
        work = (rf'Use the common denominator {lcm}: \(\frac{{{a * (lcm // b)}}}{{{lcm}}} {sym} '
                rf'\frac{{{c * (lcm // d)}}}{{{lcm}}} = \frac{{{top}}}{{{lcm}}}{last}\)')
    q = (rf"A calculator in approximate (decimal) mode shows <strong>{shown}</strong> for \({expr}\). "
         rf"Give the <strong>exact</strong> value as a fraction in its simplest form.")
    s = (f"{work}.<br>The decimal on the screen is rounded, because it never ends; the fraction is the exact value. "
         rf"Answer: \({tex_frac(x)}\)")
    record('es_frac_op', a=a, b=b, c=c, d=d, op=op)
    return practice(q, s, 'Work with the fractions, not the decimal: use a common denominator, then simplify.', 2,
                    frac(x), 'fraction', answer_form='simplified')


_DIAGONAL_PAIRS = ((2, 4), (3, 6), (2, 6), (4, 6), (3, 9), (4, 8), (2, 8), (6, 9), (4, 10), (5, 10), (6, 12), (3, 12))


@practice_kind('N1', 'roots_surds', 'fi')
def n1_exact_diagonal(tier):
    """The exact length of a diagonal as a surd in its simplest form."""
    if tier == F_:
        a = random.randint(2, 9)
        b = a
        q = (f"A square has sides of <strong>{a} cm</strong>. Find the <strong>exact</strong> length of its diagonal, "
             f"in cm. Give your answer as a surd in its simplest form.")
    else:
        a, b = random.choice(_DIAGONAL_PAIRS)
        q = (f"A rectangle measures <strong>{a} cm</strong> by <strong>{b} cm</strong>. Find the <strong>exact</strong> "
             f"length of its diagonal, in cm. Give your answer as a surd in its simplest form.")
    n = a * a + b * b
    k, r = _simplify_root(n)
    s = (rf"By Pythagoras, \(d^2 = {a}^2 + {b}^2 = {n}\), so \(d = \sqrt{{{n}}} = \sqrt{{{k * k} \times {r}}} = {k}\sqrt{{{r}}}\) cm. "
         rf"A decimal such as {_sqrt_dp(n, 2)} would only be an approximation.")
    record('es_diagonal', a=a, b=b)
    return practice(q, s, 'Use Pythagoras, then take the largest square factor out of the root.', 2,
                    f'{k}|{r}', 'surd', 'Enter a surd, e.g. 3√2', answer_form='simplest_surd')


@mcq_kind('N1', 'roots_surds', 'fi')
def n1_m_exact_side(tier):
    """Which value is exact: the root, or one of its roundings."""
    n = random.choice([v for v in range(11, 80) if _square_free(v)])
    two, four = _sqrt_dp(n, 2), _sqrt_dp(n, 4 if tier == I_ else 3)
    key = f'√{n} cm'
    tagged = [(f'{two} cm', 'mcq.es_exact_rounded'), (f'{four} cm', 'mcq.es_exact_rounded'),
              (f'{num(F(n, 2))} cm', 'mcq.es_root_halved')]
    o, letter = sopts(key, tagged)
    q = (f"A square has an area of <strong>{n} cm²</strong>. Which of these is the <strong>exact</strong> length "
         f"of its side?")
    s = (rf"The side is the number whose square is {n}: \(\sqrt{{{n}}}\) cm. Its decimal never ends, so "
         rf"{two} cm and {four} cm are only roundings of it. Answer: <strong>{letter}</strong>")
    record('es_exact_side', area=n)
    return q, s, 'An exact value is not rounded. Which option is not a rounded decimal?', 1, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N2 Σ and Δ
# ══════════════════════════════════════════════════════════════════════════════

def _sigma_setup(tier):
    if tier == I_:
        a, b, p = random.randint(2, 6), random.choice([-3, -2, -1, 1, 2, 3, 4, 5]), 1
        lo = 1
        hi = random.randint(4, 6)
    else:
        a, b, p = random.choice([1, 2, 3]), random.choice([-4, -2, -1, 1, 3, 5]), 2
        lo = random.randint(1, 3)
        hi = lo + random.randint(3, 4)
    return a, b, p, lo, hi


def _sigma_term_tex(a, b, p):
    head = f"{'' if a == 1 else a}k{'^2' if p == 2 else ''}"
    return f"{head} {'+' if b > 0 else '-'} {abs(b)}"


def _sigma_q(a, b, p, lo, hi, tail):
    return (rf"Work out \(\displaystyle\sum_{{k={lo}}}^{{{hi}}} \left({_sigma_term_tex(a, b, p)}\right)\){tail}")


@practice_kind('N2', 'calculations', 'id')
def n2_sigma(tier):
    """Evaluate a sum written with Σ."""
    a, b, p, lo, hi = _sigma_setup(tier)
    terms = [a * k ** p + b for k in range(lo, hi + 1)]
    total = sum(terms)
    q = _sigma_q(a, b, p, lo, hi, '.')
    s = (rf"Put \(k = {lo}, {lo + 1}, \ldots, {hi}\) into \({_sigma_term_tex(a, b, p)}\) and add the terms: "
         rf"\({' + '.join(_br(t) for t in terms)} = {total}\).")
    record('es_sigma', a=a, b=b, power=p, lo=lo, hi=hi)
    return practice(q, s, 'Write out every term, from the first value of k to the last, then add them.', 2, total)


@mcq_kind('N2', 'calculations', 'id')
def n2_m_sigma(tier):
    a, b, p, lo, hi = _sigma_setup(tier)
    terms = [a * k ** p + b for k in range(lo, hi + 1)]
    total = sum(terms)
    tagged = [(total - terms[0], 'mcq.es_sigma_first_missed'), (total - b * (len(terms) - 1), 'mcq.es_sigma_constant_once'),
              (terms[-1], 'mcq.es_sigma_last_term')]
    o, letter = opts(total, tagged, fmt=lambda v: minus(v))
    q = _sigma_q(a, b, p, lo, hi, '.')
    s = (rf"The terms for \(k = {lo}\) to \({hi}\) are \({', '.join(_br(t) for t in terms)}\); their sum is {total}. "
         rf"Answer: <strong>{letter}</strong>")
    record('es_sigma', a=a, b=b, power=p, lo=lo, hi=hi)
    return q, s, 'Write out every term, from the first value of k to the last, then add them.', 2, o, letter


@practice_kind('N2', 'calculations', 'fi')
def n2_delta(tier):
    """Δ as final value minus first value."""
    if random.random() < 0.5:
        if tier == F_:
            first, final = random.randint(2, 9), random.randint(12, 24)
        else:
            first, final = random.choice([(random.randint(-9, -2), random.randint(3, 14)),
                                          (random.randint(8, 18), random.randint(-8, 5))])
        what = (rf"The temperature was <strong>{minus(first)} °C</strong> in the morning and <strong>{minus(final)} °C</strong> "
                rf"in the afternoon. Find \(\Delta T\), in °C.")
    else:
        first = random.randrange(300, 1900, 10)
        final = first + random.randrange(120, 800, 10) * (1 if tier == F_ else random.choice([1, -1]))
        what = (rf"A walker climbs from <strong>{first} m</strong> to <strong>{final} m</strong> above sea level"
                if final > first else
                rf"A walker comes down from <strong>{first} m</strong> to <strong>{final} m</strong> above sea level")
        what += r". Find \(\Delta h\), the change in height, in metres."
    delta = final - first
    q = rf"\(\Delta\) (delta) means 'the change in': final value minus first value. {what}"
    s = rf"\(\Delta = {minus(final)} - {_br(first)} = {minus(delta)}\). A fall gives a negative change."
    record('es_delta', first=first, final=final)
    return practice(q, s, 'Take the first value away from the final value. Keep the sign.', 1, delta)


# ══════════════════════════════════════════════════════════════════════════════
# N3 rational numbers, decimals and the number sets
# ══════════════════════════════════════════════════════════════════════════════

@practice_kind('N3', 'calculations', 'fid')
def n3_decimal_fraction(tier):
    """A terminating (F) or recurring (I, D) decimal as a fraction in its simplest form."""
    if tier == F_:
        while True:
            x = F(random.randint(1, 60), random.choice([4, 5, 8, 20, 25, 40]))
            if x.denominator > 2 and x < 3:
                break
        word = format(Decimal(x.numerator) / Decimal(x.denominator), 'f')
        places = len(word.split('.')[1])
        q = f"Write <strong>{word}</strong> as a fraction in its simplest form."
        s = (rf"\({word} = \frac{{{word.replace('.', '').lstrip('0')}}}{{{10 ** places}}} = {tex_frac(x)}\) "
             rf"(divide the top and the bottom by their highest common factor).")
        record('es_decimal_fraction', decimal_word=word)
        return practice(q, s, 'Write the decimal over 10, 100 or 1000, then simplify.', 2, frac(x), 'fraction',
                        answer_form='simplified')
    while True:
        if tier == I_:
            fixed, rep = '', random.choice([str(random.randint(1, 8)), f'{random.randint(0, 9)}{random.randint(1, 9)}'])
        else:
            fixed, rep = str(random.randint(1, 9)), str(random.randint(1, 8))
        if len(rep) == 2 and rep[0] == rep[1]:
            continue
        if fixed and fixed == rep:
            continue
        break
    m, r = len(fixed), len(rep)
    x = (F(int(fixed), 10 ** m) if fixed else F(0)) + F(int(rep), (10 ** r - 1) * 10 ** m)
    expanded = '0.' + fixed + rep * (6 // r)
    q = (rf"Write the recurring decimal \(0.{fixed}\overline{{{rep}}}\) (that is, {expanded}…) as a fraction in its "
         rf"simplest form.")
    if not fixed:
        s = (rf"Let \(x = 0.\overline{{{rep}}}\). Then \({10 ** r}x = {rep}.\overline{{{rep}}}\), so "
             rf"\({10 ** r - 1}x = {int(rep)}\) and \(x = \frac{{{int(rep)}}}{{{10 ** r - 1}}} = {tex_frac(x)}\).")
    else:
        s = (rf"Let \(x = 0.{fixed}\overline{{{rep}}}\). Then \(10x = {fixed}.\overline{{{rep}}}\) and "
             rf"\(100x = {fixed}{rep}.\overline{{{rep}}}\), so \(90x = {fixed}{rep} - {fixed} = {int(fixed + rep) - int(fixed)}\) "
             rf"and \(x = \frac{{{int(fixed + rep) - int(fixed)}}}{{90}} = {tex_frac(x)}\).")
    record('es_recurring_fraction', fixed_word=fixed, rep_word=rep)
    return practice(q, s, 'Call the decimal x. Multiply by 10 or 100 so the recurring parts line up, then subtract.', 3,
                    frac(x), 'fraction', answer_form='simplified')


_TERMINATING, _RECURRING = 'a terminating decimal', 'a recurring decimal'


@practice_kind('N3', 'calculations', 'id')
def n3_terminating(tier):
    """Terminating or recurring, from the prime factors of the denominator in lowest terms."""
    while True:
        b = random.choice([6, 7, 8, 12, 15, 16, 18, 20, 24, 25, 30, 35, 40, 45, 48, 50, 56, 60, 75, 80])
        a = random.randint(1, b - 1)
        if tier == I_ and math.gcd(a, b) != 1:
            continue
        if tier == D_ and math.gcd(a, b) == 1:
            continue
        break
    x = F(a, b)
    d = x.denominator
    rest = d
    for p in (2, 5):
        while rest % p == 0:
            rest //= p
    correct = _RECURRING if rest > 1 else _TERMINATING
    simp = '' if x.denominator == b else rf"First simplify: \(\frac{{{a}}}{{{b}}} = {tex_frac(x)}\). "
    why = (f"the denominator {d} has only 2 and 5 as prime factors" if rest == 1 else
           f"the denominator {d} has the prime factor {min(p for p in range(3, rest + 1) if rest % p == 0)}, "
           f"which is not 2 or 5")
    q = (rf"Without dividing, decide whether \(\frac{{{a}}}{{{b}}}\) is a terminating decimal or a recurring decimal.")
    s = f"{simp}In lowest terms, {why}, so it is {correct}. Answer: {{L}}"
    record('es_terminating', a=a, b=b)
    return choice(q, s, 'Write the fraction in lowest terms, then look at the prime factors of the denominator.', 1,
                  [_TERMINATING, _RECURRING], correct)


_SETS = ('ℕ', 'ℤ', 'ℚ', 'ℝ')


def _number_for_set(tier):
    """(shown text, record inputs, index of the smallest set) for N3."""
    kinds = ['nat', 'neg', 'frac', 'root'] + (['sq_root', 'neg_sq_root', 'whole_frac', 'dec', 'pi', 'root_mult']
                                               if tier == I_ else ['dec', 'pi'])
    kind = random.choice(kinds)
    if kind == 'nat':
        v = random.randint(2, 40)
        return str(v), dict(form='int', value=v), 0
    if kind == 'neg':
        v = -random.randint(2, 40)
        return minus(v), dict(form='int', value=v), 1
    if kind == 'frac':
        while True:
            p, q = random.randint(1, 12) * random.choice([1, -1]), random.randint(2, 9)
            if math.gcd(p, q) == 1:
                return rf'\({"-" if p < 0 else ""}\frac{{{abs(p)}}}{{{q}}}\)', dict(form='frac', p=p, q=q), 2
    if kind == 'whole_frac':
        q = random.randint(2, 6)
        p = q * random.randint(2, 9)
        return rf'\(\frac{{{p}}}{{{q}}}\)', dict(form='frac', p=p, q=q), 0
    if kind == 'dec':
        v = F(random.choice([-1, 1]) * random.randint(1, 39), random.choice([4, 10]))
        if v.denominator == 1:
            v += F(1, 4)
        word = minus(format(Decimal(v.numerator) / Decimal(v.denominator), 'f'))
        return word, dict(form='decimal', decimal_word=word), 2
    if kind == 'root':
        r = random.choice([v for v in range(2, 60) if math.isqrt(v) ** 2 != v])
        return rf'\(\sqrt{{{r}}}\)', dict(form='root', rad=r, sign=1), 3
    if kind == 'sq_root':
        r = random.randint(2, 9) ** 2
        return rf'\(\sqrt{{{r}}}\)', dict(form='root', rad=r, sign=1), 0
    if kind == 'neg_sq_root':
        r = random.randint(2, 9) ** 2
        return rf'\(-\sqrt{{{r}}}\)', dict(form='root', rad=r, sign=-1), 1
    if kind == 'root_mult':
        k, r = random.randint(2, 5), random.choice([2, 3, 5, 6, 7])
        return rf'\({k}\sqrt{{{r}}}\)', dict(form='root', rad=r, sign=1, mult=k), 3
    return r'\(\pi\)', dict(form='pi'), 3


@mcq_kind('N3', 'calculations', 'fi')
def n3_m_number_set(tier):
    shown, inputs, idx = _number_for_set(tier)
    key = _SETS[idx]
    tagged = [(t, 'mcq.es_set_not_smallest' if i > idx else 'mcq.es_set_too_small') for i, t in enumerate(_SETS) if i != idx]
    o, letter = sopts(key, tagged)
    names = {0: 'a natural number', 1: 'a negative whole number', 2: 'a fraction of two whole numbers that is not whole',
             3: 'not a fraction of two whole numbers (it is irrational)'}
    q = f"Which is the smallest of the number sets ℕ, ℤ, ℚ and ℝ that contains {shown}?"
    s = f"{shown} is {names[idx]}, so the smallest set that contains it is {key}. Answer: <strong>{letter}</strong>"
    record('es_number_set', **inputs)
    return q, s, 'ℕ ⊂ ℤ ⊂ ℚ ⊂ ℝ. Work out the number first, then find the first set it belongs to.', 1, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N66 the division-by-zero fallacy (6P, concept)
# ══════════════════════════════════════════════════════════════════════════════

@practice_kind('N66', 'calculations', 'd', concept=True)
def n66_false_proof(tier):
    """Find the step of a false proof that divides by zero."""
    if random.random() < 0.5:
        steps = [r'Let \(a = b\).', r'Multiply both sides by \(a\): \(a^2 = ab\).',
                 r'Subtract \(b^2\): \(a^2 - b^2 = ab - b^2\).', r'Factorise: \((a + b)(a - b) = b(a - b)\).',
                 r'Divide both sides by \((a - b)\): \(a + b = b\).', r'So \(2b = b\), and \(2 = 1\).']
        bad = r'\(a - b = 0\)'
    else:
        n = random.randint(3, 9)
        steps = [rf'Let \(x = {n}\).', rf'Multiply both sides by \(x\): \(x^2 = {n}x\).',
                 rf'Subtract {n * n}: \(x^2 - {n * n} = {n}x - {n * n}\).',
                 rf'Factorise: \((x + {n})(x - {n}) = {n}(x - {n})\).',
                 rf'Divide both sides by \((x - {n})\): \(x + {n} = {n}\).', rf'So \({2 * n} = {n}\).']
        bad = rf'\(x - {n} = 0\)'
    listing = '<br>'.join(f'Step {i + 1}: {t}' for i, t in enumerate(steps))
    texts = [f'Step {i}' for i in (2, 3, 4, 5)]
    q = f"This argument ends with a false result:<br>{listing}<br>Which step is not allowed?"
    s = (f"Step 5 divides by {bad}: dividing by zero is not allowed, so the argument breaks there. "
         "The other steps are correct. Answer: {L}")
    return choice(q, s, 'Look for a step that divides. What is the value of the thing it divides by?', 2,
                  texts, 'Step 5')


# ══════════════════════════════════════════════════════════════════════════════
# N4 √(a²) = |a|
# ══════════════════════════════════════════════════════════════════════════════

def _abs_setup(tier):
    if tier == I_:
        a = random.randint(1, 9)
        b = a + random.randint(3, 12)
        return a, b, rf"\(\sqrt{{({a} - {b})^2}}\)"
    if random.random() < 0.5:
        x = -random.randint(2, 9)
        b = random.randint(2, 9)
        return x, b, rf"\(\sqrt{{(x - {b})^2}}\) when \(x = {minus(x)}\)"
    x = random.randint(1, 6)
    b = x + random.randint(2, 9)
    return x, b, rf"\(\sqrt{{(x - {b})^2}}\) when \(x = {x}\)"


@practice_kind('N4', 'roots_surds', 'id')
def n4_abs_root(tier):
    a, b, expr = _abs_setup(tier)
    d = a - b
    q = f"Work out the square root {expr}."
    s = (rf"The bracket is \({_br(a)} - {b} = {minus(d)}\) and \(({minus(d)})^2 = {d * d}\). "
         rf"\(\sqrt{{{d * d}}} = {abs(d)}\): a square root is never negative, so \(\sqrt{{a^2}} = |a|\).")
    record('es_abs_root', a=a, b=b)
    return practice(q, s, 'Work out the bracket, square it, then take the square root. Can a square root be negative?',
                    2, abs(d))


@mcq_kind('N4', 'roots_surds', 'id')
def n4_m_abs(tier):
    while True:
        a, b, expr = _abs_setup(tier)
        d = a - b
        tagged = [(d, 'mcq.es_root_sign'), (d * d, 'mcq.es_root_not_taken'), (abs(a + b), 'mcq.es_root_sign_inside')]
        if len({v for v, _ in tagged} | {abs(d)}) == 4:
            break
    o, letter = opts(abs(d), tagged, fmt=lambda v: minus(v))
    q = f"What is the value of the square root {expr}?"
    s = (rf"\({_br(a)} - {b} = {minus(d)}\), \(({minus(d)})^2 = {d * d}\) and \(\sqrt{{{d * d}}} = {abs(d)}\). "
         rf"Answer: <strong>{letter}</strong>")
    record('es_abs_root', a=a, b=b)
    return q, s, 'A square root is never negative: the square root of a squared number is its size, its absolute value.', 1, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N67 the proof that √2 is irrational (6P, concept)
# ══════════════════════════════════════════════════════════════════════════════

_PROOF = [
    r'Suppose \(\sqrt{2} = \frac{p}{q}\), where \(p\) and \(q\) are whole numbers with no common factor.',
    r'Squaring, \(2 = \frac{p^2}{q^2}\), so \(p^2 = 2q^2\).',
    r'So \(p^2\) is even, and therefore \(p\) is even: write \(p = 2m\).',
    r'Then \(4m^2 = 2q^2\), so \(q^2 = 2m^2\): \(q^2\) is even, so \(q\) is even.',
    r'So \(p\) and \(q\) have the common factor 2, which contradicts the first line. So \(\sqrt{2}\) is irrational.',
]
_PROOF_WRONG = {
    1: (r'So \(p = 2q\).', r'So \(\sqrt{2}\) is a whole number.', r'So \(p\) and \(q\) are both odd.'),
    2: (r'So \(p\) is odd.', r'So \(q = 2p\).', r'So \(p^2\) is a square number, so \(q\) is 1.'),
    3: (r'So \(p\) and \(q\) are both odd.', r'So \(m = q\).', r'So \(\sqrt{2} = m\).'),
    4: (r'So \(\sqrt{2}\) is rational.', r'So \(p = q\).', r'So the first line was correct.'),
}


@practice_kind('N67', 'roots_surds', 'd', concept=True)
def n67_root2_proof(tier):
    """The missing line of the proof that √2 is irrational."""
    gap = random.choice(sorted(_PROOF_WRONG))
    lines = [f'{i + 1}. ' + (t if i != gap else '<strong>?</strong>') for i, t in enumerate(_PROOF)]
    texts = list(_PROOF_WRONG[gap]) + [_PROOF[gap]]
    random.shuffle(texts)
    q = "Here is a proof that \\(\\sqrt{2}\\) is irrational, with one line missing:<br>" + '<br>'.join(lines) + \
        "<br>Which line is missing?"
    s = f"The missing line {gap + 1} is: {_PROOF[gap]} Each line follows from the one before it. Answer: {{L}}"
    return choice(q, s, 'Read the line before the gap and the line after it. What has to be true in between?', 2,
                  texts, _PROOF[gap])


# ══════════════════════════════════════════════════════════════════════════════
# N8 and N8b direct and inverse proportion
# ══════════════════════════════════════════════════════════════════════════════

_DIRECT, _INVERSE, _NEITHER = 'y is directly proportional to x', 'y is inversely proportional to x', 'neither'


def _divisors(k):
    return [d for d in range(2, k) if k % d == 0]


def _prop_values(kind, tier):
    if kind == 'direct':
        k = F(random.choice([2, 3, 4, 5, 6] if tier == F_ else [2, 3, 4, 5, F(3, 2), F(5, 2)]))
        xs = sorted(random.sample(range(1, 11), 4))
        return xs, [k * x for x in xs]
    if kind == 'inverse':
        k = random.choice([12, 24, 36, 48, 60, 72])
        xs = sorted(random.sample(_divisors(k), 4))
        return xs, [F(k, x) for x in xs]
    xs = sorted(random.sample(range(1, 9), 4))
    shape = random.choice(['add'] if tier == F_ else ['linear', 'square', 'linear'])
    if shape == 'add':
        c = random.randint(2, 6)
        return xs, [F(x + c) for x in xs]
    if shape == 'square':
        return xs, [F(x * x) for x in xs]
    k, c = random.randint(2, 4), random.choice([-3, -2, -1, 1, 2, 3, 5])
    if k * xs[0] + c <= 0:
        c = abs(c)
    return xs, [F(k * x + c) for x in xs]


def _prop_table(xs, ys):
    return table_html([('x', *xs), ('y', *[num(y) for y in ys])])


@practice_kind('N8', 'proportionality', 'fid')
def n8_table_kind(tier):
    """Is a table a direct proportion, an inverse proportion, or neither?"""
    kind = random.choice(['direct', 'inverse', 'neither'])
    xs, ys = _prop_values(kind, tier)
    ratios = [y / x for x, y in zip(xs, ys)]
    products = [y * x for x, y in zip(xs, ys)]
    if kind == 'direct':
        correct, why = _DIRECT, rf"\(y \div x = {num(ratios[0])}\) for every pair, so \(y = {num(ratios[0])}x\)."
    elif kind == 'inverse':
        correct, why = _INVERSE, rf"\(x \times y = {num(products[0])}\) for every pair, so \(y = \frac{{{num(products[0])}}}{{x}}\)."
    else:
        correct, why = _NEITHER, (f"\\(y \\div x\\) takes the values {', '.join(num(r) for r in ratios)} and \\(x \\times y\\) "
                                  f"takes {', '.join(num(p) for p in products)}: neither is the same every time.")
    q = f"Look at the table.{_prop_table(xs, ys)}Is y directly proportional to x, inversely proportional to x, or neither?"
    s = f"{why} Answer: {{L}}"
    record('es_prop_table', xs=tuple(xs), ys=tuple(ys))
    return choice(q, s, 'Direct: y ÷ x is always the same. Inverse: x × y is always the same.', 1,
                  [_DIRECT, _INVERSE, _NEITHER], correct)


def _prop_pair(kind, tier):
    """(x1, y1, x2, y2) of a direct or inverse proportion with whole or simple decimal values."""
    while True:
        if kind == 'direct':
            k = F(random.choice([2, 3, 4, 5, 6, 8] if tier == F_ else [F(3, 2), F(5, 2), F(4, 5), 3, 6, F(5, 4)]))
            x1, x2 = random.sample(range(2, 13), 2)
            y1, y2 = k * x1, k * x2
        else:
            k = random.choice([24, 36, 48, 60, 72, 90, 120])
            x1, x2 = random.sample(_divisors(k) if tier == F_ else [d for d in range(2, 25) if (k * 10) % d == 0], 2)
            y1, y2 = F(k, x1), F(k, x2)
        if y1 != y2 and y1 * 100 % 1 == 0 and y2 * 100 % 1 == 0 and y1 != x2 and y2 != y1 + x2 - x1:
            return x1, y1, x2, y2


@practice_kind('N8', 'proportionality', 'fid')
def n8_missing(tier):
    """A missing value in the table of a direct or inverse proportion."""
    kind = random.choice(['direct', 'inverse'])
    x1, y1, x2, y2 = _prop_pair(kind, tier)
    ask = 'x' if tier == D_ and random.random() < 0.5 else 'y'
    word = 'directly' if kind == 'direct' else 'inversely'
    table = (table_html([('x', x1, x2), ('y', num(y1), '?')]) if ask == 'y'
             else table_html([('x', x1, '?'), ('y', num(y1), num(y2))]))
    q = f"y is {word} proportional to x.{table}Find the missing value of {ask}."
    k = y1 / x1 if kind == 'direct' else y1 * x1
    rule = rf"\(y = {num(k)}x\)" if kind == 'direct' else rf"\(y = \frac{{{num(k)}}}{{x}}\)"
    found = num(y2) if ask == 'y' else str(x2)
    s = f"From the first column, {rule}. So the missing {ask} is {found}."
    if ask == 'y':
        record('es_prop_missing', kind=kind, x1=x1, y1=y1, x2=x2, ask='y')
        ans = y2
    else:
        record('es_prop_missing', kind=kind, x1=x1, y1=y1, y2=y2, ask='x')
        ans = x2
    return practice(q, s, 'Find the constant from the full column first: y ÷ x for direct, x × y for inverse.', 2, num(ans))


def _value_q(kind, x1, y1, x2):
    word = 'directly' if kind == 'direct' else 'inversely'
    return (f"y is {word} proportional to x. When x = {x1}, y = {num(y1)}. Find y when x = {x2}.")


@mcq_kind('N8', 'proportionality', 'fid')
def n8_m_value(tier):
    while True:
        kind = random.choice(['direct', 'inverse'])
        x1, y1, x2, y2 = _prop_pair(kind, tier)
        other = y1 * x1 / x2 if kind == 'direct' else y1 * x2 / x1
        k = y1 / x1 if kind == 'direct' else y1 * x1
        tagged = [(other, 'mcq.es_prop_inverse_for_direct' if kind == 'direct' else 'mcq.es_prop_direct_for_inverse'),
                  (k, 'mcq.prop_k_only'), (y1 + x2 - x1, 'mcq.es_prop_added')]
        shown = [num(v) for v, _ in tagged]
        if len(set(shown) | {num(y2)}) == 4 and all(v > 0 for v, _ in tagged) and all(len(t) <= 6 for t in shown):
            break
    o, letter = opts(y2, tagged, fmt=num)
    rule = rf"\(y = {num(k)}x\)" if kind == 'direct' else rf"\(y = \frac{{{num(k)}}}{{x}}\)"
    s = f"{rule}, so when x = {x2}, y = {num(y2)}. Answer: <strong>{letter}</strong>"
    record('es_prop_value', kind=kind, x1=x1, y1=y1, x2=x2)
    return _value_q(kind, x1, y1, x2), s, 'Find the constant first: y ÷ x for direct, x × y for inverse.', 2, o, letter


def _graph_setup(kind, tier):
    if kind == 'direct':
        k = random.choice([2, 3, 4, F(1, 2), F(3, 2), F(5, 2)] if tier != F_ else [2, 3, 4, 5])
        a = random.choice([v for v in range(2, 9) if (k * v).denominator == 1])
        b = k * a
        x2 = random.choice([v for v in range(2, 13) if v != a and (k * v) * 10 % 1 == 0])
        return k, (a, int(b)), x2, k * x2, 10 if a <= 8 else 12, max(int(k * 12) + 2, int(b) + 2)
    k = random.choice([12, 18, 24, 30, 36])
    a = random.choice([d for d in _divisors(k) if 2 <= d <= 6])
    x2 = random.choice([d for d in range(2, 13) if d != a and (F(k, d) * 10) % 1 == 0])
    return k, (a, k // a), x2, F(k, x2), 12, k // 2 + 2


@practice_kind('N8b', 'proportionality', 'fid')
def n8b_graph(tier):
    """Read the constant from the graph of a direct or an inverse proportion, then use it."""
    kind = random.choice(['direct', 'inverse'])
    k, (a, b), x2, y2, x_max, y_max = _graph_setup(kind, tier)
    word = 'a direct proportion: a straight line through the origin' if kind == 'direct' else \
        'an inverse proportion between x and y'
    svg = proportion_graph(kind, k, (a, b), x_max=x_max, y_max=y_max)
    q = f"The graph shows {word}. The marked point is on the graph.{svg}Find y when x = {x2}."
    rule = rf"\(y = {num(F(b, a))}x\)" if kind == 'direct' else rf"\(y = \frac{{{a * b}}}{{x}}\)"
    s = f"From the marked point ({a}, {b}), {rule}. When x = {x2}, y = {num(y2)}."
    record('es_prop_graph', kind=kind, x1=a, y1=b, x2=x2)
    return practice(q, s, 'Use the marked point to find the constant, then the rule for y.', 2, num(y2))


@mcq_kind('N8b', 'proportionality', 'fid')
def n8b_m_graph(tier):
    while True:
        kind = random.choice(['direct', 'inverse'])
        k, (a, b), x2, y2, x_max, y_max = _graph_setup(kind, tier)
        other = F(a * b, x2) if kind == 'direct' else F(b * x2, a)
        const = F(b, a) if kind == 'direct' else F(a * b)
        tagged = [(other, 'mcq.es_prop_inverse_for_direct' if kind == 'direct' else 'mcq.es_prop_direct_for_inverse'),
                  (const, 'mcq.prop_k_only'), (b + x2 - a, 'mcq.es_prop_added')]
        shown = [num(v) for v, _ in tagged]
        if len(set(shown) | {num(y2)}) == 4 and all(v > 0 for v, _ in tagged) and all(len(t) <= 6 for t in shown):
            break
    o, letter = opts(y2, tagged, fmt=num)
    word = 'a direct proportion: a straight line through the origin' if kind == 'direct' else \
        'an inverse proportion between x and y'
    svg = proportion_graph(kind, k, (a, b), x_max=x_max, y_max=y_max)
    q = f"The graph shows {word}, through the marked point.{svg}What is y when x = {x2}?"
    s = f"The marked point is ({a}, {b}), so the constant is {num(const)} and y = {num(y2)}. Answer: <strong>{letter}</strong>"
    record('es_prop_graph', kind=kind, x1=a, y1=b, x2=x2)
    return q, s, 'Use the marked point to find the constant, then the rule for y.', 2, o, letter


def _formula(kind, c):
    if kind == 'direct':
        return f'y = {num(c)}x' if c != 1 else 'y = x'
    if kind == 'inverse':
        return f'y = {num(c)}/x'
    if kind == 'divide':
        return f'y = x/{num(c)}'
    return f'y = x + {num(c)}' if c >= 0 else f'y = x − {num(-c)}'


@mcq_kind('N8', 'proportionality', 'id')
def n8_m_formula(tier):
    """Which formula fits every column of a table?"""
    kind = random.choice(['direct', 'inverse'])
    while True:
        xs, ys = _prop_values(kind, tier)
        x1, y1 = xs[0], ys[0]
        # every constant an option shows must be exact to two places (y = 1.125x would print as 1.13)
        if y1 != x1 and (kind == 'inverse' or y1 / x1 != 1) and all((v * 100).denominator == 1 for v in (y1 / x1, x1 * y1)):
            break
    if kind == 'direct':
        k = ys[0] / xs[0]
        key = _formula('direct', k)
        tagged = [(_formula('inverse', x1 * y1), 'mcq.es_formula_kind'), (_formula('add', y1 - x1), 'mcq.es_formula_first_column'),
                  (_formula('divide', k), 'mcq.es_formula_ratio_inverted')]
    else:
        k = xs[0] * ys[0]
        key = _formula('inverse', k)
        tagged = [(_formula('direct', y1 / x1), 'mcq.es_formula_kind'), (_formula('add', y1 - x1), 'mcq.es_formula_first_column'),
                  (_formula('direct', k), 'mcq.es_formula_constant_kind')]
    o, letter = sopts(key, tagged)
    q = f"Which formula fits every column of this table?{_prop_table(xs, ys)}"
    check = 'y ÷ x' if kind == 'direct' else 'x × y'
    s = (f"{check} is {num(k)} in every column, so {key}. A formula that fits the first column only is not enough. "
         f"Answer: <strong>{letter}</strong>")
    record('es_prop_formula', xs=tuple(xs), ys=tuple(ys))
    return q, s, 'Test each formula on two or more columns, not only the first.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N9 ax + by + c = 0 and y = mx + p
# ══════════════════════════════════════════════════════════════════════════════

def _mx_tex(m):
    """m x in LaTeX: x, -x, 3x, -\\frac{2}{3}x, 0.5x."""
    m = F(m)
    if m == 1:
        return 'x'
    if m == -1:
        return '-x'
    if m.denominator in (1, 2, 4, 5):
        return f'{num(m)}x'
    return f'{tex_frac(m)}x'


def _slope_form_tex(m, p):
    return rf"y = {_mx_tex(m)} {'+' if p >= 0 else '-'} {num(abs(F(p)))}" if p else rf"y = {_mx_tex(m)}"


def _general_tex(a, b, c):
    out = poly_text([(a, (('x', 1),)), (b, (('y', 1),)), (c, 0)], style='tex')
    return f'{out} = 0'


def _general_uni(a, b, c):
    return f"{poly_text([(a, (('x', 1),)), (b, (('y', 1),)), (c, 0)], style='uni')} = 0"


@practice_kind('N9', 'linear_models', 'fid')
def n9_to_slope_form(tier):
    """ax + by + c = 0 to y = mx + p: give m and p."""
    while True:
        b = random.choice([1, -1]) if tier == F_ else random.choice([2, 4, 5, -2, -4] if tier == I_ else [-2, -4, -5, 4, 5])
        a = nz(-9, 9)
        c = nz(-12, 12)
        m, p = F(-a, b), F(-c, b)
        if m != p and m != 0:
            break
    q = (rf"Write the equation \({_general_tex(a, b, c)}\) in the form \(y = mx + p\). "
         rf"Give the values of m and p.")
    rest = poly_text([(-a, 1), (-c, 0)], style='tex')
    s = (rf"Keep the y term on its own: \({poly_text([(b, (('y', 1),))])} = {rest}\). "
         rf"Divide by {_br(b)}: \({_slope_form_tex(m, p)}\). So m = {minus(num(m))} and p = {minus(num(p))}.")
    record('es_line_general', a=a, b=b, c=c)
    return practice(q, s, 'Move the x term and the number to the other side, then divide by the number in front of y.',
                    2, f'{num(m)}|{num(p)}', 'number_pair', 'Enter m and p', answer_labels=['m', 'p'], answer_pair_sep='and')


def _slope_line(tier):
    if tier == I_:
        r, s_, p = random.choice([-6, -5, -4, -3, -2, 2, 3, 4, 5, 6]), 1, nz(-9, 9)
    else:
        while True:
            s_ = random.choice([2, 3, 4, 5])
            r = nz(-7, 7)
            if math.gcd(abs(r), s_) == 1:
                break
        p = nz(-6, 6)
    return r, s_, p


def _slope_tex(r, s_, p):
    m = rf"\frac{{{abs(r)}}}{{{s_}}}x" if s_ != 1 else f'{abs(r)}x'
    return rf"y = {'-' if r < 0 else ''}{m} {'+' if p > 0 else '-'} {abs(p)}"


@practice_kind('N9', 'linear_models', 'id')
def n9_to_general(tier):
    """y = mx + p to ax + by + c = 0 with a given: give b and c."""
    r, s_, p = _slope_line(tier)
    a = r * (random.choice([1, -1]) if tier == D_ else 1)
    lam = F(a, F(r, s_))
    b, c = -lam, lam * p
    q = (rf"Write \({_slope_tex(r, s_, p)}\) in the form \(ax + by + c = 0\) with \(a = {a}\). Give the values of b and c.")
    s = (rf"Move every term to one side: \({_mx_tex(F(r, s_))} - y {'+' if p > 0 else '-'} {abs(p)} = 0\). "
         rf"Multiply by {num(lam)} so that a = {a}: \({_general_tex(a, int(b), int(c))}\). So b = {minus(num(b))} and c = {minus(num(c))}.")
    record('es_line_to_general', m_num=r, m_den=s_, p=p, a=a)
    return practice(q, s, 'Bring every term to one side, then multiply so the x term has the coefficient you were given.',
                    2, f'{num(b)}|{num(c)}', 'number_pair', 'Enter b and c', answer_labels=['b', 'c'], answer_pair_sep='and')


@mcq_kind('N9', 'linear_models', 'id')
def n9_m_same_line(tier):
    """Which equation ax + by + c = 0 is the same line as y = mx + p?"""
    r, s_, p = _slope_line(tier)
    scale = random.choice([1, 2]) if tier == D_ else 1
    a, b, c = r * scale, -s_ * scale, p * s_ * scale
    key = _general_uni(a, b, c)
    tagged = [(_general_uni(a, -b, c), 'mcq.es_line_y_sign'), (_general_uni(a, b, -c), 'mcq.es_line_constant_sign'),
              (_general_uni(-b, -a, c), 'mcq.es_line_swapped')]
    o, letter = sopts(key, tagged)
    q = rf"Which equation describes the same line as \({_slope_tex(r, s_, p)}\)?"
    s = (rf"Bring every term to one side and clear any fraction: \({_general_tex(a, b, c)}\). Rearranged for y it gives "
         rf"\({_slope_tex(r, s_, p)}\) again. Answer: <strong>{letter}</strong>")
    record('es_line_same', m_num=r, m_den=s_, p=p)
    return q, s, 'Rearrange each option for y, or put every term of the given line on one side.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N10 relation or function, N11 variable or parameter
# ══════════════════════════════════════════════════════════════════════════════

_FN_YES, _FN_NO = 'yes: each x has exactly one value of y', 'no: some x has two different values of y'


@practice_kind('N10', 'linear_models', 'fi')
def n10_function_table(tier):
    """Does a table give y as a function of x?"""
    xs = random.sample(range(-3, 9), 5)
    ys = [random.randint(-5, 12) for _ in xs]
    case = random.choice(['function', 'not', 'repeat_same'] if tier == I_ else ['function', 'not', 'repeat_y'])
    if case == 'not':
        i, j = random.sample(range(5), 2)
        xs[j] = xs[i]
        while ys[j] == ys[i]:
            ys[j] = random.randint(-5, 12)
    elif case == 'repeat_same':
        i, j = random.sample(range(5), 2)
        xs[j], ys[j] = xs[i], ys[i]
    elif case == 'repeat_y':
        i, j = random.sample(range(5), 2)
        ys[j] = ys[i]
    pairs = {}
    clash = None
    for x, y in zip(xs, ys):
        if x in pairs and pairs[x] != y:
            clash = x
        pairs.setdefault(x, y)
    correct = _FN_NO if clash is not None else _FN_YES
    why = (f"x = {minus(clash)} is paired with two different values of y, so this relation is not a function."
           if clash is not None else
           "No value of x has two different values of y (a value of y may repeat, and a pair may be listed twice), "
           "so y is a function of x.")
    q = f"Does this table give y as a function of x?{table_html([('x', *xs), ('y', *ys)])}"
    record('es_function_table', xs=tuple(xs), ys=tuple(ys))
    return choice(q, f'{why} Answer: {{L}}', 'A function gives each x one value of y. Look for an x that appears twice.',
                  1, [_FN_YES, _FN_NO], correct)


def _pairs_text(pairs):
    return '{' + ', '.join(f'({minus(x)}, {minus(y)})' for x, y in pairs) + '}'


@mcq_kind('N10', 'linear_models', 'fi')
def n10_m_which_function(tier):
    """Which set of pairs (x, y) is a function?"""
    def relation(function):
        xs = random.sample(range(-2, 7), 4)
        ys = [random.randint(-3, 9) for _ in xs]
        if tier == I_ and function:
            ys[1] = ys[0]                     # a repeated y does not stop it being a function
        if not function:
            j = random.randint(1, 3)
            xs[j] = xs[0]
            while ys[j] == ys[0]:
                ys[j] = random.randint(-3, 9)
        return _pairs_text(list(zip(xs, ys)))
    key = relation(True)
    tagged = [(relation(False), 'mcq.es_fn_repeated_x') for _ in range(3)]
    o, letter = sopts(key, tagged)
    q = "Which of these sets of pairs (x, y) describes y as a function of x?"
    s = ("In a function each value of x has exactly one value of y. Each wrong option pairs one x with two different "
         f"values of y. Answer: <strong>{letter}</strong>")
    record('es_which_function')
    return q, s, 'Look in each set for a value of x that appears twice with different values of y.', 1, o, letter


_PARAMETER_QS = (
    (r"In the formula \(y = ax + 3\), the number a is chosen first and then stays fixed while x and y change. What is a?",
     ['a parameter', 'a variable', 'the constant term', 'the value of y'], 'a parameter'),
    (r"A car travels at a fixed speed v. The distance it covers is \(s = vt\), where t is the time. Which letter is a "
     r"parameter here?", ['v', 's', 't', 'none of them'], 'v'),
    (r"In \(y = kx\), y is directly proportional to x for each fixed value of k. Which letters are the variables?",
     ['x and y', 'k only', 'k and x', 'k and y'], 'x and y'),
    (r"The lines \(y = 2x + p\) are drawn for p = 1, 2, 3 and 4. What changes from one line to the next?",
     ['the parameter p, which moves the line up', 'the variable x only', 'the gradient', 'nothing'],
     'the parameter p, which moves the line up'),
)


@practice_kind('N11', 'linear_models', 'd', concept=True)
def n11_parameter(tier):
    q, texts, correct = random.choice(_PARAMETER_QS)
    s = ("A variable changes within one situation (x and y along a line). A parameter is fixed for one situation and "
         "changes from one situation to another (a speed, the k of a proportion, the p that moves a line). Answer: {L}")
    return choice(q, s, 'Ask which letters change together, and which letter is fixed for the situation.', 1, texts, correct)


# ══════════════════════════════════════════════════════════════════════════════
# N12 degree and coefficients
# ══════════════════════════════════════════════════════════════════════════════

def _poly_terms(tier):
    """Terms (coef, power) of one variable, not in order; at I one top term cancels after collecting."""
    powers = random.sample(range(0, 6), 4)
    terms = [(nz(-9, 9), n) for n in powers]
    if tier == I_:
        top = max(n for _, n in terms)
        c = next(c for c, n in terms if n == top)
        terms.insert(random.randint(1, len(terms)), (-c, top))
    random.shuffle(terms)
    if terms[0][1] == max(n for _, n in terms) and tier != F_:
        terms.append(terms.pop(0))
    return terms


def _two_var_terms():
    while True:
        terms = [(nz(-9, 9), (('x', random.randint(0, 4)), ('y', random.randint(0, 4)))) for _ in range(3)]
        degs = [sum(e for _, e in pw) for _, pw in terms]
        if len(set(degs)) == 3 and all(d > 0 for d in degs) and len({pw for _, pw in terms}) == 3:
            return [(c, tuple((v, e) for v, e in pw if e)) for c, pw in terms]


def _collected(terms):
    out = {}
    for c, n in terms:
        out[n] = out.get(n, 0) + c
    return {n: c for n, c in out.items() if c}


def _term_record(terms):
    return tuple((c, n) if not isinstance(n, tuple) else (c, sum(e for _, e in n), max(e for _, e in n)) for c, n in terms)


@practice_kind('N12', ('polynomials', 'pascal_binomial'), 'fid')
def n12_degree(tier):
    """The degree of a polynomial: unordered (F), after collecting (I), in two variables (D)."""
    if tier == D_:
        terms = _two_var_terms()
        deg = max(sum(e for _, e in pw) for _, pw in terms)
        expr = poly_text(terms, style='tex')
        s = (f"The degree of a term is the sum of its powers of x and y; the degree of the polynomial is the largest of "
             f"these: {deg}.")
        record('es_poly_degree_xy', terms=tuple((c, tuple(e for _, e in pw)) for c, pw in terms))
    else:
        terms = _poly_terms(tier)
        col = _collected(terms)
        deg = max(col)
        expr = poly_text(terms, style='tex')
        s = (f"Collect like terms and look for the highest power of x with a non-zero coefficient: x to the power {deg}. "
             f"The degree is {deg}.")
        record('es_poly_degree', terms=tuple(terms))
    q = rf"What is the degree of the polynomial \({expr}\)?"
    return practice(q, s, 'Collect like terms first. The degree is the highest power left, not the first one written.', 1, deg)


@practice_kind('N12', ('polynomials', 'pascal_binomial'), 'fid')
def n12_coefficient(tier):
    """A coefficient after collecting like terms; at D, in the product of two polynomials."""
    if tier == D_:
        a, b = random.choice([2, 3, -2, 1]), nz(-5, 5)
        c, d, e = 1, nz(-6, 6), nz(-6, 6)
        want = 2
        coef = a * d + b * c
        q = (rf"What is the coefficient of \(x^2\) when \(({poly_text([(a, 1), (b, 0)])})({poly_text([(c, 2), (d, 1), (e, 0)])})\) "
             rf"is expanded?")
        s = (rf"Only two products give \(x^2\): \({poly_text([(a, 1)])} \times {poly_text([(d, 1)])}\) and "
             rf"\({_br(b)} \times x^2\). So the coefficient is \({a} \times {_br(d)} + {_br(b)} \times 1 = {coef}\).")
        record('es_poly_product_coeff', p=(a, b), q=(c, d, e), power=want)
        return practice(q, s, 'Find every pair of terms, one from each bracket, whose powers add up to two.', 2, coef)
    terms = _poly_terms(F_)
    col = _collected(terms)
    want = random.choice([n for n in col if n > 0])
    if tier == I_:
        extra = nz(-6, 6)
        terms.insert(random.randint(0, len(terms)), (extra, want))
        col = _collected(terms)
        if want not in col:
            terms.append((1, want))
            col = _collected(terms)
    coef = col[want]
    xw = 'x' if want == 1 else f'x^{want}'
    q = rf"What is the coefficient of \({xw}\) in \({poly_text(terms)}\)?"
    s = (rf"Collect the \({xw}\) terms: their coefficients add up to {coef}. The coefficient is the number in front of "
         rf"\({xw}\), with its sign.")
    record('es_poly_coeff', terms=tuple(terms), power=want)
    return practice(q, s, 'Collect the like terms first, and keep the sign in front of each term.', 1, coef)


@mcq_kind('N12', ('polynomials', 'pascal_binomial'), 'fid')
def n12_m_degree(tier):
    for _ in range(200):
        if tier == D_:
            terms = _two_var_terms()
            deg = max(sum(e for _, e in pw) for _, pw in terms)
            tagged = [(max(e for _, pw in terms for _, e in pw), 'mcq.es_deg_one_variable'),
                      (max(abs(c) for c, _ in terms), 'mcq.es_deg_coefficient'), (len(terms), 'mcq.es_deg_terms')]
            inputs = dict(terms=tuple((c, tuple(e for _, e in pw)) for c, pw in terms))
            family = 'es_poly_degree_xy'
        else:
            terms = _poly_terms(tier)
            col = _collected(terms)
            deg = max(col)
            tagged = [(terms[0][1], 'mcq.es_deg_first_term'), (max(abs(c) for c, _ in terms), 'mcq.es_deg_coefficient'),
                      (len(terms), 'mcq.es_deg_terms')]
            if tier == I_:
                tagged[0] = (max(n for _, n in terms), 'mcq.es_deg_not_collected')
            inputs = dict(terms=tuple(terms))
            family = 'es_poly_degree'
        if len({v for v, _ in tagged} | {deg}) == 4 and all(v > 0 for v, _ in tagged):
            break
    o, letter = opts(deg, tagged)
    q = rf"What is the degree of \({poly_text(terms)}\)?"
    s = (f"The degree is the highest total power of a term with a non-zero coefficient, after collecting like terms: {deg}. "
         f"Answer: <strong>{letter}</strong>")
    record(family, **inputs)
    return q, s, 'Collect like terms first. The degree is the highest power left, not the first one written.', 1, o, letter


@mcq_kind('N12', ('polynomials', 'pascal_binomial'), 'fid')
def n12_m_coefficient(tier):
    for _ in range(200):
        terms = _poly_terms(F_)
        col = _collected(terms)
        want = random.choice([n for n in col if n > 1])
        if tier != F_:
            terms.insert(random.randint(0, len(terms)), (nz(-6, 6), want))
            col = _collected(terms)
        if want not in col:
            continue
        coef = col[want]
        first = next(c for c, n in terms if n == want)
        neighbours = [c for c, n in terms if n != want]
        tagged = [(want, 'mcq.es_coeff_power'), (-coef, 'mcq.es_coeff_sign')]
        tagged.append((first, 'mcq.es_coeff_not_collected') if tier != F_ else (neighbours[0], 'mcq.es_coeff_wrong_term'))
        # a printed "− 3x" (not a bare "− x") tells the option checks that negative options are expected here
        if len({v for v, _ in tagged} | {coef}) == 4 and any(c < -1 for c, _ in terms):
            break
    o, letter = opts(coef, tagged, fmt=lambda v: minus(v))
    xw = f'x^{want}'
    q = rf"What is the coefficient of \({xw}\) in \({poly_text(terms)}\)?"
    s = (rf"Collect the \({xw}\) terms: the coefficient is {minus(coef)}, the number in front of \({xw}\) with its sign. "
         rf"Answer: <strong>{letter}</strong>")
    record('es_poly_coeff', terms=tuple(terms), power=want)
    return q, s, 'Collect the like terms first, and keep the sign in front of each term.', 1, o, letter


@mcq_kind('N12', ('polynomials', 'pascal_binomial'), 'd')
def n12_m_product_coeff(tier):
    while True:
        a, b = random.choice([2, 3, -2]), nz(-5, 5)
        c, d, e = 1, nz(-6, 6), nz(-6, 6)
        coef = a * d + b * c
        tagged = [(a * d, 'mcq.es_coeff_one_product'), (b * c, 'mcq.es_coeff_one_product'), (a * c, 'mcq.es_coeff_wrong_term')]
        # a negative option beside a positive key needs a printed "− 3" in the question (the option checks read it)
        shows_minus = a < 0 or b < 0 or d < -1 or e < 0
        if len({v for v, _ in tagged} | {coef}) == 4 and (coef <= 0 or shows_minus or all(v > 0 for v, _ in tagged)):
            break
    o, letter = opts(coef, tagged, fmt=lambda v: minus(v))
    q = (rf"What is the coefficient of \(x^2\) in the expansion of "
         rf"\(({poly_text([(a, 1), (b, 0)])})({poly_text([(c, 2), (d, 1), (e, 0)])})\)?")
    s = (rf"Two products give \(x^2\): \({poly_text([(a, 1)])} \times {poly_text([(d, 1)])}\) and \({_br(b)} \times x^2\). "
         rf"So the coefficient is {a * d} + {_br(b * c)} = {coef}. Answer: <strong>{letter}</strong>")
    record('es_poly_product_coeff', p=(a, b), q=(c, d, e), power=2)
    return q, s, 'Find every pair of terms, one from each bracket, whose powers add up to two.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N56 a product by an identity (4P)
# ══════════════════════════════════════════════════════════════════════════════

def _identity_setup(tier):
    if tier == D_:
        base = random.choice([20, 30, 40, 50, 60, 70, 100])
        d = random.choice([1, 2]) * random.choice([1, -1])
        return 'square', base, d
    base = random.choice([20, 30, 40, 50, 60, 70, 80])
    d = 1 if tier == F_ else random.randint(2, 4)
    return 'product', base, d


@practice_kind('N56', 'polynomials', 'fid')
def n56_identity(tier):
    kind, base, d = _identity_setup(tier)
    if kind == 'square':
        x = base + d
        ans = x * x
        q = rf"Use \((a {'+' if d > 0 else '-'} b)^2 = a^2 {'+' if d > 0 else '-'} 2ab + b^2\) to work out \({x}^2\) without a calculator."
        s = (rf"\({x}^2 = ({base} {'+' if d > 0 else '-'} {abs(d)})^2 = {base ** 2} {'+' if d > 0 else '-'} "
             rf"{2 * base * abs(d)} + {d * d} = {ans}\).")
        record('es_identity_square', x=x)
    else:
        x, y = base - d, base + d
        ans = x * y
        q = rf"Use \((a - b)(a + b) = a^2 - b^2\) to work out \({x} \times {y}\) without a calculator."
        s = rf"\({x} \times {y} = ({base} - {d})({base} + {d}) = {base}^2 - {d}^2 = {base ** 2} - {d * d} = {ans}\)."
        record('es_identity_product', x=x, y=y)
    return practice(q, s, 'Write the numbers as a round number plus or minus a small one, then use the identity.', 2, ans)


@mcq_kind('N56', 'polynomials', 'id')
def n56_m_identity(tier):
    kind, base, d = _identity_setup(tier)
    if kind == 'square':
        x = base + d
        sg = '+' if d > 0 else '−'
        key = f'{base}² {sg} 2 × {base} × {abs(d)} + {d * d}'
        tagged = [(f'{base}² + {d * d}', 'mcq.es_square_two_terms'), (f'{base}² {sg} {base} × {abs(d)} + {d * d}', 'mcq.es_square_middle_once'),
                  (f"{base}² {'−' if d > 0 else '+'} 2 × {base} × {abs(d)} + {d * d}", 'mcq.es_square_middle_sign')]
        q = rf"Which calculation gives \({x}^2\)?"
        s = rf"\({x}^2 = ({base} {'+' if d > 0 else '-'} {abs(d)})^2\), and \((a \pm b)^2 = a^2 \pm 2ab + b^2\). "
        record('es_identity_square', x=x)
    else:
        x, y = base - d, base + d
        key = f'{base}² − {d}²'
        tagged = [(f'{base}² − {d}', 'mcq.es_identity_unsquared'), (f'{base}² + {d}²', 'mcq.es_identity_sign'),
                  (f'({base} − {d})²', 'mcq.es_identity_square')]
        q = rf"Which calculation gives \({x} \times {y}\)?"
        s = rf"\({x} \times {y} = ({base} - {d})({base} + {d}) = {base}^2 - {d}^2\). "
        record('es_identity_product', x=x, y=y)
    o, letter = sopts(key, tagged)
    s += f"Answer: <strong>{letter}</strong>"
    return q, s, 'Write the numbers as a round number plus or minus a small one, then match an identity.', 1, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N13 Pascal's triangle and the binomial expansion (6P)
# ══════════════════════════════════════════════════════════════════════════════

def _row(n):
    return [math.comb(n, k) for k in range(n + 1)]


def _row_text(row):
    return ', '.join(str(v) for v in row)


def _binomial_tex(a, b, n):
    return rf"({poly_text([(a, 1), (b, 0)])})^{{{n}}}"


def _expansion(a, b, n):
    return [(math.comb(n, k) * a ** k * b ** (n - k), k) for k in range(n, -1, -1)]


@practice_kind('N13', 'pascal_binomial', 'fi')
def n13_next_row(tier):
    n = random.randint(4, 6) if tier == F_ else random.randint(7, 9)
    row, nxt = _row(n), _row(n + 1)
    q = f"Here is one row of Pascal's triangle: <strong>{_row_text(row)}</strong>. Write down the next row."
    s = (f"Each number is the sum of the two numbers above it, and the row starts and ends with 1: "
         f"<strong>{_row_text(nxt)}</strong>.")
    record('es_pascal_next', row=tuple(row))
    return practice(q, s, 'Add each pair of neighbours, and put a 1 at each end.', 2, ','.join(map(str, nxt)), 'number_list',
                    'Enter the numbers in order, separated by commas')


@mcq_kind('N13', 'pascal_binomial', 'fid')
def n13_m_next_row(tier):
    n = {F_: random.randint(4, 6), I_: random.randint(7, 8), D_: random.randint(9, 10)}[tier]
    row = _row(n)
    nxt = _row(n + 1)
    tagged = [(_row_text(nxt[1:-1]), 'mcq.es_pascal_end_missing'), (_row_text(_row(n - 1)), 'mcq.es_pascal_row_above'),
              (_row_text(_row(n + 2)), 'mcq.es_pascal_two_rows')]
    o, letter = sopts(_row_text(nxt), tagged)
    q = f"Here is one row of Pascal's triangle: <strong>{_row_text(row)}</strong>. Which row comes next?"
    s = f"Add each pair of neighbours and put a 1 at each end: {_row_text(nxt)}. Answer: <strong>{letter}</strong>"
    record('es_pascal_next', row=tuple(row))
    return q, s, 'Each number is the sum of the two numbers above it.', 1, o, letter


def _coeff_setup(tier):
    if tier == F_:
        a, b, n = 1, 1, random.randint(4, 6)
    elif tier == I_:
        a, b, n = random.choice([(1, 1), (2, 1), (1, 2), (1, 3)]) + (random.randint(4, 6),)
    else:
        a, b, n = random.choice([(2, -1), (2, 3), (3, -1), (1, -2), (2, -3)]) + (random.randint(4, 5),)
    k = random.randint(1, n - 1)
    if a == b == 1 and k in (1, n - 1):
        k = 2
    return a, b, n, k


@practice_kind('N13', 'pascal_binomial', 'fid', courses=('6p',))
def n13_coeff(tier):
    a, b, n, k = _coeff_setup(tier if tier != D_ else random.choice([I_, D_]))
    c = math.comb(n, k) * a ** k * b ** (n - k)
    xw = 'x' if k == 1 else f'x^{{{k}}}'
    q = rf"What is the coefficient of \({xw}\) in the expansion of \({_binomial_tex(a, b, n)}\)?"
    s = (rf"Row {n} of Pascal's triangle is {_row_text(_row(n))}. The term in \({xw}\) is "
         rf"\({math.comb(n, k)} \times ({poly_text([(a, 1)])})^{{{k}}} \times {_br(b)}^{{{n - k}}}\), so its coefficient is "
         rf"{math.comb(n, k)} × {_br(a ** k)} × {_br(b ** (n - k))} = {c}.")
    record('es_binom_coeff', n=n, k=k, a=a, b=b)
    return practice(q, s, "Take the coefficient from Pascal's triangle, then multiply by the powers of both terms.", 2, c)


@mcq_kind('N13', 'pascal_binomial', 'fid', courses=('6p',))
def n13_m_coeff(tier):
    for _ in range(200):
        a, b, n, k = _coeff_setup(tier)
        c = math.comb(n, k) * a ** k * b ** (n - k)
        if a == b == 1:
            tagged = [(math.comb(n - 1, k), 'mcq.es_pascal_row_above'), (math.comb(n + 1, k), 'mcq.es_pascal_row_below'),
                      (n * k, 'mcq.es_binom_times')]
        else:
            tagged = [(math.comb(n, k), 'mcq.es_binom_powers_missed'), (math.comb(n, k) * a * b, 'mcq.es_binom_power_once'),
                      (math.comb(n - 1, k) * a ** k * b ** (n - k), 'mcq.es_pascal_row_above')]
        if len({v for v, _ in tagged} | {c}) == 4:
            break
    o, letter = opts(c, tagged, fmt=lambda v: minus(v))
    xw = 'x' if k == 1 else f'x^{{{k}}}'
    q = rf"What is the coefficient of \({xw}\) in the expansion of \({_binomial_tex(a, b, n)}\)?"
    s = (rf"From row {n} of Pascal's triangle ({_row_text(_row(n))}), the coefficient is {math.comb(n, k)} × "
         rf"{_br(a)}^{k} × {_br(b)}^{n - k} = {c}. Answer: <strong>{letter}</strong>")
    record('es_binom_coeff', n=n, k=k, a=a, b=b)
    return q, s, "Take the coefficient from Pascal's triangle, then multiply by the powers of both terms.", 2, o, letter


@practice_kind('N13', 'pascal_binomial', 'fid', courses=('6p',))
def n13_expand(tier):
    if tier == F_:
        a, b, n = 1, 1, random.randint(3, 4)
    elif tier == I_:
        a, b, n = 1, random.choice([1, 2, -1]), random.randint(3, 4)
    else:
        a, b, n = random.choice([(2, 1), (2, -1), (1, -3), (3, 1)]) + (3,)
    terms = _expansion(a, b, n)
    expr = _binomial_tex(a, b, n)
    q = rf"Expand \({expr}\) fully."
    s = (rf"Row {n} of Pascal's triangle gives the coefficients {_row_text(_row(n))}. "
         rf"\({expr} = {poly_text(terms)}\).")
    record('es_binom_expand', n=n, a=a, b=b)
    return practice(q, s, "Use the row of Pascal's triangle for the power, then the powers of both terms.", 3,
                    poly_text(terms, style='plain'), 'algebraic', 'Enter the expanded expression', answer_form='expanded')


@mcq_kind('N13', 'pascal_binomial', 'fid', courses=('6p',))
def n13_m_expand(tier):
    if tier == F_:
        a, b, n = 1, 1, random.randint(3, 4)
    elif tier == I_:
        a, b, n = 1, random.choice([2, 3, -2]), 3
    else:
        a, b, n = random.choice([(2, 1), (2, -1), (3, -1), (2, 3)]) + (3,)
    terms = _expansion(a, b, n)
    key = poly_text(terms, style='uni')
    ends = [(a ** n, n), (b ** n, 0)]
    plain_coeffs = [(math.comb(n, k), k) for k in range(n, -1, -1)]
    once = [(math.comb(n, k) * (a if k else 1) * (b if k < n else 1), k) for k in range(n, -1, -1)]
    tagged = [(poly_text(ends, style='uni'), 'mcq.es_binom_ends_only')]
    if a == b == 1:
        tagged += [(poly_text([(1, k) for k in range(n, -1, -1)], style='uni'), 'mcq.es_binom_no_coefficients'),
                   (poly_text([(math.comb(n - 1, k) if k < n else 1, k) for k in range(n, -1, -1)], style='uni'),
                    'mcq.es_pascal_row_above')]
    else:
        tagged += [(poly_text(plain_coeffs, style='uni'), 'mcq.es_binom_powers_missed'),
                   (poly_text(once, style='uni'), 'mcq.es_binom_power_once')]
    o, letter = sopts(key, tagged)
    q = rf"Which is the expansion of \({_binomial_tex(a, b, n)}\)?"
    s = (rf"The coefficients of row {n} are {_row_text(_row(n))}; with the powers of both terms, "
         rf"\({_binomial_tex(a, b, n)} = {poly_text(terms)}\). Answer: <strong>{letter}</strong>")
    record('es_binom_expand', n=n, a=a, b=b)
    return q, s, "Use the row of Pascal's triangle for the power, then raise both terms to their powers.", 2, o, letter


@practice_kind('N13', 'pascal_binomial', 'fid', courses=('6p',))
def n13_sum(tier):
    if tier == F_:
        n = random.randint(5, 9)
        q = f"What is the sum of the numbers in the row of Pascal's triangle that starts 1, {n}, {math.comb(n, 2)}, …?"
        a, b = 1, 1
    else:
        a, b = (1, 1) if tier == I_ else random.choice([(2, 1), (1, 2), (3, 1), (2, -1)])
        n = random.randint(4, 8)
        q = rf"What is the sum of the coefficients in the expansion of \({_binomial_tex(a, b, n)}\)?"
    total = (a + b) ** n
    s = (rf"Put x = 1: the sum of the coefficients is \(({a} {'+' if b > 0 else '-'} {abs(b)})^{{{n}}} = {total}\)." if tier != F_
         else rf"The numbers of row {n} are the coefficients of \((x + 1)^{{{n}}}\); with x = 1 their sum is \(2^{{{n}}} = {total}\).")
    record('es_binom_sum', n=n, a=a, b=b)
    return practice(q, s, 'Put x = 1 into the expansion: every term becomes its coefficient.', 2, total)


@mcq_kind('N13', 'pascal_binomial', 'fid', courses=('6p',))
def n13_m_sum(tier):
    for _ in range(100):
        a, b = (1, 1) if tier != D_ else random.choice([(2, 1), (1, 2), (3, 1)])
        n = random.randint(4, 8)
        total = (a + b) ** n
        tagged = [((a + b) * n, 'mcq.es_binom_sum_times'), (n + 1, 'mcq.es_binom_terms_count')]
        tagged.append((2 ** n, 'mcq.es_binom_sum_ones') if (a, b) != (1, 1) else (2 ** (n - 1), 'mcq.es_pascal_row_above'))
        if len({v for v, _ in tagged} | {total}) == 4:
            break
    o, letter = opts(total, tagged)
    q = rf"What is the sum of the coefficients in the expansion of \({_binomial_tex(a, b, n)}\)?"
    s = rf"Put x = 1: \(({a} + {b})^{{{n}}} = {total}\). Answer: <strong>{letter}</strong>"
    record('es_binom_sum', n=n, a=a, b=b)
    return q, s, 'Put x = 1 into the expansion: every term becomes its coefficient.', 1, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N15 y = axⁿ, axⁿ = b and ax² + bx = 0 (6P)
# ══════════════════════════════════════════════════════════════════════════════

def _roots_text(roots):
    roots = sorted(set(roots), reverse=True)
    return ' or '.join(f'x = {minus(frac(r))}' for r in roots)


def _ax2_setup(tier):
    if tier == F_:
        r = random.randint(2, 9)
        a = random.choice([1, 2, 3])
        return a, a * r * r, 0, F(r)
    if tier == I_:
        r = F(random.randint(1, 7), random.choice([2, 3, 5]))
        if r.denominator == 1:
            r += F(1, 2)
        a = r.denominator ** 2
        return a, int(a * r * r), 0, r
    r = random.randint(2, 7)
    a = random.choice([2, 3, 5])
    c = nz(-20, 20)
    return a, a * r * r + c, c, F(r)


def _ax2_tex(a, b, c):
    return rf"{'' if a == 1 else a}x^2 {'+' if c > 0 else '-'} {abs(c)} = {b}" if c else rf"{'' if a == 1 else a}x^2 = {b}"


@practice_kind('N15', 'power_equations', 'fid')
def n15_ax2_eq_b(tier):
    a, b, c, r = _ax2_setup(tier)
    q = rf"Solve \({_ax2_tex(a, b, c)}\)."
    s = (rf"\(x^2 = \frac{{{b - c}}}{{{a}}} = {tex_frac(r * r)}\), so \(x = \pm {tex_frac(r)}\): both "
         rf"\({tex_frac(r)}\) and \(-{tex_frac(r)}\) square to {num(r * r)}.")
    record('es_ax2_b', a=a, b=b, c=c)
    return practice(q, s, 'Get x² on its own, then take the square root. There are two solutions.', 2,
                    f'{frac(r)},{frac(-r)}', 'quadratic_roots', quadratic_roots_format_hint(2),
                    answer_labels=quadratic_roots_ui_labels(2))


@mcq_kind('N15', 'power_equations', 'fid')
def n15_m_ax2(tier):
    for _ in range(100):
        a, b, c, r = _ax2_setup(tier)
        sq = r * r
        tagged = [(_roots_text([sq, -sq]), 'mcq.es_root_not_taken'), (_roots_text([r]), 'mcq.es_root_one_sign')]
        late = F(math.isqrt(b - c), a) if math.isqrt(b - c) ** 2 == b - c and a > 1 else F(b - c, 2 * a)
        tagged.append((_roots_text([late, -late]), 'mcq.es_root_divided_late' if a > 1 and math.isqrt(b - c) ** 2 == b - c
                       else 'mcq.es_sqrt_halved'))
        texts = {t for t, _ in tagged} | {_roots_text([r, -r])}
        if len(texts) == 4:
            break
    key = _roots_text([r, -r])
    o, letter = sopts(key, tagged)
    q = rf"Solve \({_ax2_tex(a, b, c)}\)."
    s = rf"\(x^2 = {tex_frac(sq)}\), so \(x = \pm {tex_frac(r)}\). Answer: <strong>{letter}</strong>"
    record('es_ax2_b', a=a, b=b, c=c)
    return q, s, 'Get x² on its own, then take the square root. There are two solutions.', 2, o, letter


def _ax2bx_setup(tier):
    if tier == F_:
        return 1, nz(-9, 9)
    if tier == I_:
        a = random.choice([2, 3, 4, 5])
        return a, a * nz(-6, 6)
    while True:
        a, b = random.choice([2, 3, 4, 5, 6]), nz(-9, 9)
        if b % a:
            return a, b


@practice_kind('N15', 'power_equations', 'fid')
def n15_ax2_bx(tier):
    a, b = _ax2bx_setup(tier)
    r = F(-b, a)
    expr = rf"{'' if a == 1 else a}x^2 {'+' if b > 0 else '-'} {'' if abs(b) == 1 else abs(b)}x = 0"
    q = rf"Solve \({expr}\)."
    s = (rf"Factorise: \(x({'' if a == 1 else a}x {'+' if b > 0 else '-'} {abs(b)}) = 0\). So \(x = 0\) or "
         rf"\({'' if a == 1 else a}x = {-b}\), \(x = {tex_frac(r)}\). Dividing by x would lose the solution x = 0.")
    record('es_ax2_bx', a=a, b=b)
    return practice(q, s, 'Take x out as a common factor. A product is zero when one of its factors is zero.', 2,
                    f'0,{frac(r)}', 'quadratic_roots', quadratic_roots_format_hint(2),
                    answer_labels=quadratic_roots_ui_labels(2))


@mcq_kind('N15', 'power_equations', 'fid')
def n15_m_factor(tier):
    while True:
        a, b = _ax2bx_setup(tier)
        r = F(-b, a)
        if r != F(-a, b) and r != -r:
            break
    key = _roots_text([0, r])
    tagged = [(_roots_text([r]), 'mcq.es_root_zero_lost'), (_roots_text([0, -r]), 'mcq.es_root_sign_flip'),
              (_roots_text([0, F(-a, b)]), 'mcq.es_root_inverted')]
    o, letter = sopts(key, tagged)
    expr = rf"{'' if a == 1 else a}x^2 {'+' if b > 0 else '-'} {'' if abs(b) == 1 else abs(b)}x = 0"
    q = rf"Solve \({expr}\)."
    s = rf"\(x({'' if a == 1 else a}x {'+' if b > 0 else '-'} {abs(b)}) = 0\), so x = 0 or x = {minus(frac(r))}. Answer: <strong>{letter}</strong>"
    record('es_ax2_bx', a=a, b=b)
    return q, s, 'Take x out as a common factor. Do not divide by x: that loses a solution.', 2, o, letter


def _power_table(tier):
    n = 2 if tier == F_ else random.choice([2, 3])
    a = F(random.choice([2, 3, 4, 5])) if tier != I_ else F(random.choice([1, 3, 5]), 2)
    xs = [1, 2, 3] if tier == F_ else [2, 3, 4] if n == 2 else [2, 3, 4]
    return n, a, xs, [a * x ** n for x in xs]


@practice_kind('N15', 'power_equations', 'fid')
def n15_find_a(tier):
    n, a, xs, ys = _power_table(tier)
    q = rf"The table shows values of \(y = ax^{n}\).{table_html([('x', *xs), ('y', *[num(y) for y in ys])])}Find a."
    s = rf"Use any column: \({num(ys[0])} = a \times {xs[0]}^{n} = {xs[0] ** n}a\), so \(a = {num(a)}\). Check with another column."
    record('es_power_find_a', n=n, x=xs[0], y=ys[0])
    return practice(q, s, 'Put one column into the formula and solve for a. Remember to work out the power of x.', 2, num(a))


@mcq_kind('N15', 'power_equations', 'fid')
def n15_m_find_a(tier):
    while True:
        n, a, xs, ys = _power_table(tier)
        x, y = xs[-1], ys[-1]
        tagged = [(y / x, 'mcq.es_power_ignored'), (y - x ** n, 'mcq.es_power_subtracted'), (y / (n * x), 'mcq.es_power_times_n')]
        vals = {num(v) for v, _ in tagged} | {num(a)}
        if len(vals) == 4 and all(v > 0 for v, _ in tagged):
            break
    o, letter = opts(a, tagged, fmt=num)
    q = rf"The table shows values of \(y = ax^{n}\).{table_html([('x', *xs), ('y', *[num(v) for v in ys])])}What is a?"
    s = rf"\({num(y)} = a \times {x}^{n} = {x ** n}a\), so \(a = {num(a)}\). Answer: <strong>{letter}</strong>"
    record('es_power_find_a', n=n, x=x, y=y)
    return q, s, 'Put one column into the formula and solve for a. Work out the power of x first.', 2, o, letter


def _find_n_setup():
    n = random.choice([2, 3, 4])
    a = random.choice([1, 2, 3, 5])
    xs = [1, 2, 3]
    return n, a, xs, [a * x ** n for x in xs]


@practice_kind('N15', 'power_equations', 'id')
def n15_find_n(tier):
    n, a, xs, ys = _find_n_setup()
    q = rf"The table shows values of \(y = ax^n\), where n is a whole number.{table_html([('x', *xs), ('y', *ys)])}Find n."
    s = (rf"When x = 1, y = a, so a = {a}. When x = 2, \(y = {a} \times 2^n = {ys[1]}\), so \(2^n = {ys[1] // a}\) "
         rf"and n = {n}. Check: \({a} \times 3^{n} = {ys[2]}\).")
    record('es_power_find_n', xs=tuple(xs), ys=tuple(ys))
    return practice(q, s, 'The column x = 1 gives a. Then ask which power of two the next column needs.', 2, n)


@mcq_kind('N15', 'power_equations', 'id')
def n15_m_find_n(tier):
    while True:
        n, a, xs, ys = _find_n_setup()
        tagged = [(ys[1] // ys[0], 'mcq.es_power_ratio'), (n + 1, 'mcq.es_power_counted_from_one'), (ys[1] - ys[0], 'mcq.es_power_difference')]
        if len({v for v, _ in tagged} | {n}) == 4:
            break
    o, letter = opts(n, tagged)
    q = rf"The table shows values of \(y = ax^n\), where n is a whole number.{table_html([('x', *xs), ('y', *ys)])}What is n?"
    s = rf"a = {a} (the column x = 1), and \({a} \times 2^n = {ys[1]}\) gives \(2^n = {ys[1] // a}\), n = {n}. Answer: <strong>{letter}</strong>"
    record('es_power_find_n', xs=tuple(xs), ys=tuple(ys))
    return q, s, 'The column x = 1 gives a. Then ask which power of two the next column needs.', 2, o, letter


@practice_kind('N15', 'power_equations', 'id')
def n15_cube(tier):
    r = random.randint(2, 5) * (random.choice([1, -1]) if tier == D_ else 1)
    a = random.choice([1, 2, 3, 4, 5])
    b = a * r ** 3
    q = rf"Solve \({'' if a == 1 else a}x^3 = {b}\)."
    s = rf"\(x^3 = \frac{{{b}}}{{{a}}} = {r ** 3}\), so \(x = \sqrt[3]{{{r ** 3}}} = {r}\). A cube has one real root, with the sign of the number."
    record('es_ax3_b', a=a, b=b)
    return practice(q, s, 'Get x³ on its own, then take the cube root. A cube root can be negative.', 2, r)


def _value_setup(tier):
    a, n = random.choice([2, 3, 4, 5]), random.choice([2, 3])
    x = random.randint(2, 5) if tier == F_ else random.choice([-3, -2, 2, 3, 4])
    return a, n, x


@practice_kind('N15', 'power_equations', 'f')
def n15_power_value(tier):
    a, n, x = _value_setup(tier)
    q = rf"For \(y = {a}x^{n}\), find y when x = {minus(x)}."
    s = rf"Work out the power first: \({_br(x)}^{n} = {x ** n}\), then multiply: \(y = {a} \times {_br(x ** n)} = {a * x ** n}\)."
    record('es_power_value', a=a, n=n, x=x)
    return practice(q, s, 'The power belongs to x only: work it out first, then multiply by the number in front.', 1, a * x ** n)


@mcq_kind('N15', 'power_equations', 'fi')
def n15_m_value(tier):
    while True:
        a, n, x = _value_setup(tier)
        y = a * x ** n
        tagged = [((a * x) ** n, 'mcq.es_power_whole_product'), (a * x * n, 'mcq.es_power_times_n'), (a + x ** n, 'mcq.es_power_added')]
        if len({v for v, _ in tagged} | {y}) == 4:
            break
    o, letter = opts(y, tagged, fmt=lambda v: minus(v))
    q = rf"For \(y = {a}x^{n}\), what is y when x = {minus(x)}?"
    s = rf"\({_br(x)}^{n} = {x ** n}\) and \({a} \times {_br(x ** n)} = {y}\). Answer: <strong>{letter}</strong>"
    record('es_power_value', a=a, n=n, x=x)
    return q, s, 'The power belongs to x only: work it out first, then multiply by the number in front.', 1, o, letter

