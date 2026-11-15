"""European School kinds, 6P-only S5 statistics (docs/EURSC_MATHS_S4_S5_PLAN.md, Phase 4).

N55 a linear change of the data, y = a·x + b: the mean becomes a·mean + b and the standard deviation |a|·σ.

As in Phases 2 and 3: every computed kind records its inputs for ``scripts/gcse_verify/solvers_eursc_maths.py``, and
the wrong options of a multiple-choice kind are computed slips whose notes ``scripts/gcse_verify/mcq_notes.py``
re-derives.
"""
from __future__ import annotations

import random
from fractions import Fraction as F

from generators.eursc.maths_kinds import mcq_kind, practice_kind
from generators.eursc.maths_kinds_common import notes_kept, num, opts, practice
from generators.shared.verify_hook import record

F_, I_, D_ = 'foundational', 'intermediate', 'difficult'


def _record(a, b, mean, sd, ask):
    record('es_linear_change', a=a, b=b, mean=mean, sd=sd, ask=ask)


def _setup(tier, mcq=False):
    """(a, b, mean, sd, wording): every value x becomes a·x + b."""
    kinds = ['scale'] if tier == F_ else ['scale', 'shift', 'celsius'] if tier == I_ else ['scale', 'celsius', 'reflect']
    if mcq:
        kinds = [k for k in kinds if k != 'reflect'] + (['scale'] if tier == F_ else [])
    kind = random.choice(kinds)
    if kind == 'celsius':
        mean, sd = random.choice([10, 15, 20, 25]), random.choice([2, 3, 4, 5])
        return F(9, 5), 32, mean, sd, (f"Daily temperatures have mean {mean} °C and standard deviation {sd} °C. In "
                                       f"degrees Fahrenheit each temperature is 1.8 × C + 32.")
    mean, sd = random.randint(12, 60), random.randint(2, 9)
    if kind == 'reflect':
        return -1, 100, mean, sd, (f"A data set has mean {mean} and standard deviation {sd}. Every value x is replaced "
                                   f"by 100 − x.")
    if kind == 'shift':
        b = random.choice([5, 8, 10, 12])
        return 1, b, mean, sd, (f"A test has mean {mean} and standard deviation {sd}. Every mark is increased by {b}.")
    a, b = random.choice([2, 3, 4]), random.choice([5, 10, -3, -5, 20])
    step = f'then {b} is added' if b > 0 else f'then {-b} is taken away'
    return a, b, mean, sd, (f"A test has mean {mean} and standard deviation {sd}. Every mark is multiplied by {a} and "
                            f"{step}.")


@practice_kind('N55', 'standard_deviation', 'fid')
def n55_mean(tier):
    a, b, mean, sd, text = _setup(tier)
    v = a * mean + b
    q = f"{text} What is the new mean?"
    s = (f"The mean goes through the same change as every value: {num(a)} × {mean} {'+' if b >= 0 else '−'} {abs(b)} = "
         f"{num(v)}.")
    _record(a, b, mean, sd, 'mean')
    return practice(q, s, 'The mean changes in the same way as every value.', 1, num(v))


@practice_kind('N55', 'standard_deviation', 'fid')
def n55_sd(tier):
    a, b, mean, sd, text = _setup(tier)
    v = abs(a) * sd
    q = f"{text} What is the new standard deviation?"
    s = (f"Adding or taking away moves every value the same way, so the spread does not change; multiplying by "
         f"{num(a)} multiplies the spread by {num(abs(a))}: {num(abs(a))} × {sd} = {num(v)}.")
    _record(a, b, mean, sd, 'sd')
    return practice(q, s, 'Adding the same number to every value does not change the spread; multiplying does.', 2, num(v))


@practice_kind('N55', 'standard_deviation', 'd')
def n55_both(tier):
    a, b, mean, sd, text = _setup(tier)
    m2, s2 = a * mean + b, abs(a) * sd
    q = f"{text} Find the new mean and the new standard deviation."
    s = (f"Mean: {num(a)} × {mean} {'+' if b >= 0 else '−'} {abs(b)} = {num(m2)}. Standard deviation: only the "
         f"multiplication changes the spread, by its size: {num(abs(a))} × {sd} = {num(s2)}.")
    _record(a, b, mean, sd, 'both')
    return practice(q, s, 'The mean follows the change; the standard deviation is multiplied by the size of a only.', 3,
                    f'{num(m2)}|{num(s2)}', 'number_pair', 'Enter the mean and the standard deviation',
                    answer_labels=['mean', 'standard deviation'], answer_pair_sep='and')


@mcq_kind('N55', 'standard_deviation', 'fid')
def n55_m_sd(tier):
    while True:
        a, b, mean, sd, text = _setup(tier, mcq=True)
        if a == 1:
            continue
        key = abs(a) * sd
        tagged = [(a * sd + b, 'mcq.es_linsd_added'), (F(sd), 'mcq.es_linsd_unchanged'), (a * a * sd, 'mcq.es_linsd_squared')]
        if (len({num(v) for v, _ in tagged} | {num(key)}) == 4 and all(v > 0 for v, _ in tagged)
                and notes_kept(key, [v for v, _ in tagged], num)):
            break
    o, letter = opts(key, tagged, fmt=num)
    q = f"{text} What is the new standard deviation?"
    s = f"Only the multiplication changes the spread: {num(a)} × {sd} = {num(key)}. Answer: <strong>{letter}</strong>"
    _record(a, b, mean, sd, 'sd')
    return q, s, 'Adding the same number to every value does not change the spread; multiplying does.', 2, o, letter


@mcq_kind('N55', 'standard_deviation', 'fid')
def n55_m_mean(tier):
    while True:
        a, b, mean, sd, text = _setup(tier, mcq=True)
        if a == 1:
            continue
        key = a * mean + b
        tagged = [(a * mean, 'mcq.es_linmean_no_add'), (F(mean + b), 'mcq.es_linmean_no_times'),
                  (a * (mean + b), 'mcq.es_linmean_order')]
        if (len({num(v) for v, _ in tagged} | {num(key)}) == 4 and all(v > 0 for v, _ in tagged)
                and notes_kept(key, [v for v, _ in tagged], num)):
            break
    o, letter = opts(key, tagged, fmt=num)
    q = f"{text} What is the new mean?"
    s = f"{num(a)} × {mean} {'+' if b >= 0 else '−'} {abs(b)} = {num(key)}. Answer: <strong>{letter}</strong>"
    _record(a, b, mean, sd, 'mean')
    return q, s, 'The mean changes in the same way as every value: multiply first, then add.', 1, o, letter
