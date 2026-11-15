"""European School kinds, statistics (docs/EURSC_MATHS_S4_S5_PLAN.md, Phase 2).

N43 levels of measurement (concept), N44 misleading graphs and claims (a truncated axis, a pictogram scaled in two
directions, a percentage of a small base, a count compared without the population), N45 Simpson's paradox (6P),
N46 relative and cumulative frequency, N47 what an extreme value does to the mean and the median, N61 a histogram
with equal class widths (frequency on the vertical axis).

Every computed kind records its inputs for ``scripts/gcse_verify/solvers_eursc_maths.py``; the wrong options of a
multiple-choice kind are computed slips whose notes ``scripts/gcse_verify/mcq_notes.py`` re-derives.
"""
from __future__ import annotations

import random
from fractions import Fraction as F

from generators.eursc.maths_drawings import frequency_histogram
from generators.eursc.maths_kinds import concept_items, mcq_kind, practice_kind
from generators.eursc.maths_kinds_common import choice, fixed, frac, num, opts, practice, sopts, table_html, tex_frac
from generators.shared.verify_hook import record

F_, I_, D_ = 'foundational', 'intermediate', 'difficult'


def _pct(v):
    return f'{num(v, 1)}%'


# ══════════════════════════════════════════════════════════════════════════════
# N43 levels of measurement (concept)
# ══════════════════════════════════════════════════════════════════════════════

_LEVELS = ('nominal', 'ordinal', 'interval', 'ratio')
_VARIABLES = {
    F_: (('the colour of a car', 'nominal'), ('the type of pet a family has', 'nominal'),
         ('the T-shirt size S, M, L or XL', 'ordinal'), ('the finishing position in a race (1st, 2nd, 3rd, …)', 'ordinal'),
         ('the height of a pupil in cm', 'ratio'), ('the mass of a parcel in kg', 'ratio')),
    I_: (('the way a pupil travels to school', 'nominal'), ('a rating of a film from one to five stars', 'ordinal'),
         ('the temperature in °C at noon', 'interval'), ('the number of brothers and sisters a pupil has', 'ratio'),
         ('the time taken to run 100 m', 'ratio'), ('a level of satisfaction: low, medium or high', 'ordinal')),
    D_: (('the calendar year in which a building was finished', 'interval'), ('the temperature in °C of a freezer', 'interval'),
         ('the price of a book in euros', 'ratio'), ('the shirt number of a football player', 'nominal'),
         ('a school grade from A to E', 'ordinal'), ('the distance from home to school in km', 'ratio')),
}
_LEVEL_WHY = {
    'nominal': 'the values are names or labels with no order (a number used as a label is still nominal)',
    'ordinal': 'the values have an order, but the gaps between them are not equal amounts',
    'interval': 'equal gaps mean equal amounts, but zero is not "none" (0 °C is not "no temperature"), so ratios mean nothing',
    'ratio': 'equal gaps mean equal amounts and zero means none, so "twice as much" makes sense',
}


@practice_kind('N43', 'data_collection', 'fid', concept=True)
def n43_level(tier):
    variable, level = random.choice(_VARIABLES[tier])
    q = f"What is the level of measurement of <strong>{variable}</strong>?"
    s = f"It is {level}: {_LEVEL_WHY[level]}. Answer: {{L}}"
    return choice(q, s, 'Ask: is there an order? Are the gaps equal? Does zero mean none?', 1, list(_LEVELS), level)


@concept_items('N43', 'data_collection', 'fid')
def n43_items(tier):
    items = []
    for variable, level in _VARIABLES[tier]:
        letters = 'ABCD'
        items.append({
            'q': f"Which level of measurement does <strong>{variable}</strong> have?",
            'opts': [f'{letters[i]}  {t}' for i, t in enumerate(_LEVELS)],
            'ans': letters[_LEVELS.index(level)],
            'sol': f"It is {level}: {_LEVEL_WHY[level]}.",
            'hint': 'Ask: is there an order? Are the gaps equal? Does zero mean none?',
            'marks': 1,
            'difficulty': tier,
            'concept': True,
        })
    return items


# ══════════════════════════════════════════════════════════════════════════════
# N44 misleading graphs and claims
# ══════════════════════════════════════════════════════════════════════════════

def _truncated_setup(tier):
    while True:
        start = random.randrange(20, 90, 2)
        lo = start + random.randint(1, 6)
        ratio = F(random.choice([2, 3, 4] if tier == F_ else [F(3, 2), F(5, 2), 2, 3, F(7, 2)]))
        hi = start + ratio * (lo - start)
        if hi.denominator == 1 and hi < 200:
            return start, int(hi), lo, ratio


def _truncated_q(start, hi, lo, things):
    return (f"A bar chart compares {things}: <strong>{hi}</strong> for shop A and <strong>{lo}</strong> for shop B. "
            f"Its vertical axis starts at <strong>{start}</strong>, not at zero.")


_THINGS = ('the number of customers on one day', 'the number of bikes sold in a month', 'the number of visitors in a week')


@practice_kind('N44', ('data_collection', 'sampling_inference'), 'fid')
def n44_truncated(tier):
    start, hi, lo, ratio = _truncated_setup(tier)
    things = random.choice(_THINGS)
    if tier == D_:
        q = _truncated_q(start, hi, lo, things) + " By how many times is shop A's value really bigger than shop B's? Give your answer to 2 decimal places."
        ans = fixed(F(hi, lo), 2)
        s = (f"The real comparison uses the values themselves: {hi} ÷ {lo} = {ans}. The bars suggest {num(ratio)} times, "
             f"because only the parts above {start} are drawn.")
        ask = 'real'
    else:
        q = _truncated_q(start, hi, lo, things) + " How many times as tall as shop B's bar does shop A's bar look?"
        ans = num(ratio)
        s = (f"The bars are drawn from {start}: A's bar is {hi} − {start} = {hi - start} tall and B's is {lo} − {start} = "
             f"{lo - start}. So A's bar looks {hi - start} ÷ {lo - start} = {ans} times as tall, although {hi} is only "
             f"{fixed(F(hi, lo), 2)} times {lo}.")
        ask = 'apparent'
    record('es_truncated', a=hi, b=lo, start=start, ask=ask)
    return practice(q, s, 'A bar drawn from a starting value shows only the part above that value.', 2, ans)


@mcq_kind('N44', ('data_collection', 'sampling_inference'), 'fid')
def n44_m_truncated(tier):
    while True:
        start, hi, lo, ratio = _truncated_setup(tier)
        tagged = [(F(hi, lo), 'mcq.es_trunc_real_ratio'), (hi - lo, 'mcq.es_trunc_difference'), (hi - start, 'mcq.es_trunc_height_only')]
        shown = [fixed(v, 2) if v == F(hi, lo) else num(v) for v, _ in tagged]
        if len(set(shown) | {num(ratio)}) == 4:
            break
    o, letter = opts(ratio, tagged, fmt=lambda v: fixed(v, 2) if v == F(hi, lo) else num(v))
    q = _truncated_q(start, hi, lo, random.choice(_THINGS)) + " How many times as tall as shop B's bar does shop A's bar look?"
    s = (f"The bars start at {start}: ({hi} − {start}) ÷ ({lo} − {start}) = {hi - start} ÷ {lo - start} = {num(ratio)}. "
         f"Answer: <strong>{letter}</strong>")
    record('es_truncated', a=hi, b=lo, start=start, ask='apparent')
    return q, s, 'A bar drawn from a starting value shows only the part above that value.', 2, o, letter


@practice_kind('N44', 'data_collection', 'fi')
def n44_pictogram(tier):
    k = F(random.choice([2, 3, 4])) if tier == F_ else F(random.choice([F(3, 2), F(5, 2), 3]))
    q = (f"A poster shows that a club's members grew <strong>{num(k)}</strong> times. Its picture of the new year is "
         f"{num(k)} times as tall <strong>and</strong> {num(k)} times as wide as the old one. How many times as big "
         f"(in area) does the new picture look?")
    s = (f"The area is multiplied by {num(k)} × {num(k)} = {num(k * k)}, so the picture looks {num(k * k)} times as big, "
         f"although the number only grew {num(k)} times.")
    record('es_pictogram', k=k)
    return practice(q, s, 'Scaling both the height and the width multiplies the area by the factor twice.', 1, num(k * k))


@mcq_kind('N44', 'data_collection', 'fid')
def n44_m_pictogram(tier):
    k = F(random.choice([3, 4] if tier == F_ else [3, 4, F(3, 2), F(5, 2)]))
    tagged = [(k, 'mcq.es_picto_one_direction'), (2 * k, 'mcq.es_picto_doubled'), (k ** 3, 'mcq.es_picto_volume')]
    o, letter = opts(k * k, tagged, fmt=lambda v: num(v, 3))
    q = (f"A chart shows a value growing {num(k)} times by drawing the new picture {num(k)} times as tall and {num(k)} "
         f"times as wide. How many times as big (in area) does the new picture look?")
    s = f"Area factor = {num(k)} × {num(k)} = {num(k * k)}. Answer: <strong>{letter}</strong>"
    record('es_pictogram', k=k)
    return q, s, 'Scaling both the height and the width multiplies the area by the factor twice.', 1, o, letter


def _small_base(tier):
    while True:
        first = random.choice([2, 4, 5, 8, 10, 20])
        final = random.randint(first + 1, first * 4) if tier != D_ else random.choice(
            [random.randint(first + 1, first * 4), random.randint(1, first - 1)])
        pct = F(final - first, first) * 100
        if pct.denominator == 1 and final != first:
            return first, final, pct


@practice_kind('N44', 'data_collection', 'fid')
def n44_small_base(tier):
    first, final, pct = _small_base(tier)
    word = 'rose' if final > first else 'fell'
    q = (f"A headline says that complaints about a cinema {word} from <strong>{first}</strong> last year to "
         f"<strong>{final}</strong> this year. Find the percentage change. (A positive answer is an increase.)")
    s = (f"Change ÷ first value × 100 = ({final} − {first}) ÷ {first} × 100 = {num(pct)}%. A large percentage of a small "
         f"number can still be a small change: only {abs(final - first)} complaints.")
    record('es_pct_change', first=first, final=final)
    return practice(q, s, 'Divide the change by the first value, not by the new one, then multiply by 100.', 2, num(pct))


@mcq_kind('N44', 'data_collection', 'fid')
def n44_m_small_base(tier):
    while True:
        first, final, pct = _small_base(tier if tier != D_ else I_)
        tagged = [(final - first, 'mcq.es_pct_change_amount'), (F(final - first, final) * 100, 'mcq.es_pct_new_base'),
                  (F(final, first) * 100, 'mcq.es_pct_ratio')]
        shown = [_pct(v) for v, _ in tagged]
        if len(set(shown) | {_pct(pct)}) == 4:
            break
    o, letter = opts(pct, tagged, fmt=_pct)
    q = (f"Complaints about a cinema rose from {first} last year to {final} this year. What is the percentage increase?")
    s = f"({final} − {first}) ÷ {first} × 100 = {num(pct)}%. Answer: <strong>{letter}</strong>"
    record('es_pct_change', first=first, final=final)
    return q, s, 'Divide the change by the first value, then multiply by 100.', 2, o, letter


def _rate_setup():
    while True:
        p, q = random.randrange(20000, 90001, 5000), random.randrange(10000, 60001, 2000)
        x, y = random.randint(40, 300), random.randint(30, 250)
        ry = F(y * 1000, q)
        if (ry * 10).denominator == 1 and x > y and F(x, p) < F(y, q):
            return x, p, y, q, ry


@practice_kind('N44', 'data_collection', 'id')
def n44_rate(tier):
    x, p, y, q_, ry = _rate_setup()
    q = (f"Town A had <strong>{x}</strong> bike thefts last year and has <strong>{p:,}</strong> people. Town B had "
         f"<strong>{y}</strong> thefts and has <strong>{q_:,}</strong> people. How many thefts per 1000 people were "
         f"there in town B?")
    s = (f"Rate = thefts ÷ people × 1000 = {y} ÷ {q_} × 1000 = {num(ry)}. Town A's rate is {num(F(x * 1000, p), 2)}: "
         f"town A had more thefts, but town B has the higher rate.")
    record('es_rate', x=x, p=p, y=y, q=q_)
    return practice(q, s, 'Divide the count by the population, then multiply by 1000.', 2, num(ry))


@mcq_kind('N44', 'data_collection', 'id')
def n44_m_rate(tier):
    while True:
        x, p, y, q_, ry = _rate_setup()
        tagged = [(F(y * 100, q_), 'mcq.es_rate_per_hundred'), (F(x * 1000, p), 'mcq.es_rate_other_town'), (y, 'mcq.es_rate_count')]
        shown = [num(v, 2) for v, _ in tagged]
        if len(set(shown) | {num(ry, 2)}) == 4:
            break
    o, letter = opts(ry, tagged, fmt=lambda v: num(v, 2))
    q = (f"Town A had {x} bike thefts and has {p:,} people. Town B had {y} thefts and has {q_:,} people. "
         f"How many thefts per 1000 people were there in town B?")
    s = f"{y} ÷ {q_} × 1000 = {num(ry)}. Answer: <strong>{letter}</strong>"
    record('es_rate', x=x, p=p, y=y, q=q_)
    return q, s, 'Divide the count by the population, then multiply by 1000.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N45 Simpson's paradox (6P)
# ══════════════════════════════════════════════════════════════════════════════

def _simpson():
    """Two players: A scores more often at each distance, B more often overall (B takes more of the easy shots)."""
    while True:
        a_close, a_long = random.choice([90, 85, 80]), random.choice([50, 45, 40])
        b_close, b_long = a_close - random.choice([5, 10]), a_long - random.choice([5, 10])
        a_n = (20, 80) if random.random() < 0.5 else (40, 160)
        b_n = (a_n[1], a_n[0])
        A = ((a_close * a_n[0] // 100, a_n[0]), (a_long * a_n[1] // 100, a_n[1]))
        B = ((b_close * b_n[0] // 100, b_n[0]), (b_long * b_n[1] // 100, b_n[1]))
        ra = F(A[0][0] + A[1][0], A[0][1] + A[1][1]) * 100
        rb = F(B[0][0] + B[1][0], B[0][1] + B[1][1]) * 100
        if ra < rb and (ra * 10).denominator == 1 and (rb * 10).denominator == 1:
            return A, B, ra, rb


def _simpson_table(A, B):
    return table_html([('player', 'close shots: scored / taken', 'long shots: scored / taken'),
                       ('A', f'{A[0][0]} / {A[0][1]}', f'{A[1][0]} / {A[1][1]}'),
                       ('B', f'{B[0][0]} / {B[0][1]}', f'{B[1][0]} / {B[1][1]}')])


@practice_kind('N45', 'data_collection', 'id')
def n45_simpson(tier):
    A, B, ra, rb = _simpson()
    who = random.choice(['A', 'B'])
    P, r = (A, ra) if who == 'A' else (B, rb)
    q = (f"Two basketball players took close shots and long shots.{_simpson_table(A, B)}Player A has the better success "
         f"rate for close shots and for long shots. Find player {who}'s overall success rate, as a percentage.")
    s = (f"Player {who} scored {P[0][0] + P[1][0]} of {P[0][1] + P[1][1]} shots: {num(r)}%. Player A's overall rate is "
         f"{num(ra)}% and player B's is {num(rb)}%: B is better overall although A is better at each distance, because "
         f"B took far more of the easier close shots (Simpson's paradox).")
    record('es_simpson', a=A, b=B, who=who)
    return practice(q, s, 'Add up all the shots scored and all the shots taken, then divide.', 2, num(r))


@mcq_kind('N45', 'data_collection', 'id')
def n45_m_overall(tier):
    while True:
        A, B, ra, rb = _simpson()
        mean_rates = (F(A[0][0], A[0][1]) + F(A[1][0], A[1][1])) * 50
        tagged = [(mean_rates, 'mcq.es_simpson_mean_of_rates'), (rb, 'mcq.es_simpson_other'),
                  (F(A[0][0], A[0][1]) * 100, 'mcq.es_simpson_one_group')]
        if len({_pct(v) for v, _ in tagged} | {_pct(ra)}) == 4:
            break
    o, letter = opts(ra, tagged, fmt=_pct)
    q = f"Two basketball players took close shots and long shots.{_simpson_table(A, B)}What is player A's overall success rate?"
    s = (f"A scored {A[0][0] + A[1][0]} of {A[0][1] + A[1][1]} shots: {num(ra)}%. The two rates cannot simply be averaged, "
         f"because A took more long shots than close ones. Answer: <strong>{letter}</strong>")
    record('es_simpson', a=A, b=B, who='A')
    return q, s, 'Add up all the shots scored and all the shots taken, then divide.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N46 relative and cumulative frequency
# ══════════════════════════════════════════════════════════════════════════════

def _freq_setup():
    total = random.choice([20, 25, 40, 50])
    while True:
        counts = [random.randint(1, total // 3) for _ in range(4)]
        counts.append(total - sum(counts))
        if counts[-1] >= 1 and len(set(counts)) >= 4:
            return counts


_GOALS_HEAD = 'goals scored in a match'


def _goals(i):
    return f'{i} goal' if i == 1 else f'{i} goals'


def _freq_table(counts):
    return table_html([(_GOALS_HEAD, *range(len(counts))), ('number of matches', *counts)])


@practice_kind('N46', 'organising_data', 'fid')
def n46_relative(tier):
    counts = _freq_setup()
    total = sum(counts)
    i = random.randrange(len(counts))
    table = _freq_table(counts)
    if tier == F_:
        q = f"The table shows the goals a team scored in its matches.{table}What is the relative frequency of {_goals(i)}, as a fraction in its simplest form?"
        val = F(counts[i], total)
        s = rf"Relative frequency = {counts[i]} ÷ {total} = \({tex_frac(val)}\)."
        record('es_rel_freq', counts=tuple(counts), index=i, form='fraction')
        return practice(q, s, 'Relative frequency = frequency of the value ÷ total frequency.', 1, frac(val), 'fraction',
                        answer_form='simplified')
    if tier == I_:
        val = F(counts[i], total) * 100
        q = f"The table shows the goals a team scored in its matches.{table}What percentage of the matches had {_goals(i)}?"
        s = f"{counts[i]} of the {total} matches: {counts[i]} ÷ {total} × 100 = {num(val)}%."
        record('es_rel_freq', counts=tuple(counts), index=i, form='percent')
    else:
        i = random.randrange(1, len(counts) - 1)
        val = F(sum(counts[:i + 1]), total) * 100
        q = (f"The table shows the goals a team scored in its matches.{table}What is the cumulative relative frequency of "
             f"{_goals(i)} or fewer, as a percentage?")
        s = f"{' + '.join(map(str, counts[:i + 1]))} = {sum(counts[:i + 1])} matches of {total}: {num(val)}%."
        record('es_rel_freq', counts=tuple(counts), index=i, form='cumulative')
    return practice(q, s, 'Relative frequency = frequency ÷ total. Cumulative means this value and every value before it.', 2,
                    num(val))


@practice_kind('N46', 'organising_data', 'fid')
def n46_cumulative(tier):
    counts = _freq_setup()
    i = random.randrange(1, len(counts) - 1)
    table = _freq_table(counts)
    if tier == D_:
        val = sum(counts[i + 1:])
        q = f"The table shows the goals a team scored in its matches.{table}In how many matches did the team score more than {_goals(i)}?"
        s = f"Total {sum(counts)} minus the cumulative frequency of {_goals(i)} or fewer ({sum(counts[:i + 1])}) = {val}."
        record('es_cum_freq', counts=tuple(counts), index=i, ask='above')
    else:
        val = sum(counts[:i + 1])
        q = f"The table shows the goals a team scored in its matches.{table}What is the cumulative frequency of {_goals(i)} or fewer?"
        s = f"Add the frequencies up to and including {_goals(i)}: {' + '.join(map(str, counts[:i + 1]))} = {val}."
        record('es_cum_freq', counts=tuple(counts), index=i, ask='upto')
    return practice(q, s, 'A cumulative frequency is a running total: add every frequency up to that value.', 1, val)


@practice_kind('N46', 'organising_data', 'id')
def n46_count_from_rel(tier):
    total = random.choice([40, 60, 80, 120, 200])
    pct = random.choice([p for p in (5, 10, 15, 20, 25, 30, 35, 40, 45) if (total * p) % 100 == 0])
    q = (f"In a survey of <strong>{total}</strong> pupils, the relative frequency of the answer 'by bus' is "
         f"<strong>{pct}%</strong>. How many pupils answered 'by bus'?")
    s = f"{pct}% of {total} = {pct} ÷ 100 × {total} = {total * pct // 100} pupils."
    record('es_count_from_rel', total=total, pct=pct)
    return practice(q, s, 'Frequency = relative frequency × total.', 1, total * pct // 100)


@mcq_kind('N46', 'organising_data', 'fid')
def n46_m_relative(tier):
    while True:
        counts = _freq_setup()
        total = sum(counts)
        i = random.randrange(1, len(counts) - 1)
        val = F(counts[i], total) * 100
        tagged = [(counts[i], 'mcq.es_rel_count'), (F(sum(counts[:i + 1]), total) * 100, 'mcq.es_rel_cumulative'),
                  (100 - val, 'mcq.es_rel_complement')]
        if len({_pct(v) for v, _ in tagged} | {_pct(val)}) == 4:
            break
    o, letter = opts(val, tagged, fmt=_pct)
    q = f"The table shows the goals a team scored in its matches.{_freq_table(counts)}What percentage of the matches had {_goals(i)}?"
    s = f"{counts[i]} ÷ {total} × 100 = {num(val)}%. Answer: <strong>{letter}</strong>"
    record('es_rel_freq', counts=tuple(counts), index=i, form='percent')
    return q, s, 'Relative frequency = frequency of the value ÷ total frequency.', 1, o, letter


@mcq_kind('N46', 'organising_data', 'fid')
def n46_m_cumulative(tier):
    while True:
        counts = _freq_setup()
        i = random.randrange(1, len(counts) - 1)
        val = sum(counts[:i + 1])
        tagged = [(counts[i], 'mcq.es_cum_own_class'), (sum(counts[:i]), 'mcq.es_cum_one_short'), (sum(counts), 'mcq.es_cum_total')]
        if len({v for v, _ in tagged} | {val}) == 4:
            break
    o, letter = opts(val, tagged)
    q = f"The table shows the goals a team scored in its matches.{_freq_table(counts)}What is the cumulative frequency of {_goals(i)} or fewer?"
    s = f"{' + '.join(map(str, counts[:i + 1]))} = {val}. Answer: <strong>{letter}</strong>"
    record('es_cum_freq', counts=tuple(counts), index=i, ask='upto')
    return q, s, 'A cumulative frequency is a running total: add every frequency up to that value.', 1, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N47 an extreme value and the averages
# ══════════════════════════════════════════════════════════════════════════════

def _mean_setup(tier):
    while True:
        n = random.randint(4, 9)
        mean = random.randint(8, 30)
        value = random.randint(mean * 3, mean * 6) if tier != F_ else random.randint(mean + 5, mean * 3)
        new = F(n * mean + value, n + 1)
        if new.denominator == 1:
            return n, mean, value, new


@practice_kind('N47', 'averages_spread', 'fid')
def n47_new_mean(tier):
    if tier == D_ and random.random() < 0.5:
        while True:
            n, mean = random.randint(5, 10), random.randint(10, 30)
            value = random.randint(mean * 3, mean * 5)
            new = F(n * mean - value, n - 1)
            if new.denominator == 1 and new > 0:
                break
        q = (f"The mean of <strong>{n}</strong> values is <strong>{mean}</strong>. One extreme value, <strong>{value}</strong>, "
             f"is removed. Find the mean of the values that are left.")
        s = (f"Total = {n} × {mean} = {n * mean}. Without {value}: {n * mean - value}, shared by {n - 1} values: "
             f"{n * mean - value} ÷ {n - 1} = {num(new)}. One extreme value moves the mean a long way.")
        record('es_mean_change', n=n, mean=mean, value=value, op='remove')
        return practice(q, s, 'Work with the total: mean × number of values. Then change the total and the count.', 2, num(new))
    n, mean, value, new = _mean_setup(tier)
    q = (f"The mean of <strong>{n}</strong> values is <strong>{mean}</strong>. An extreme value, <strong>{value}</strong>, is "
         f"added. Find the new mean.")
    s = (f"Total = {n} × {mean} = {n * mean}. With {value}: {n * mean + value}, shared by {n + 1} values: "
         f"{n * mean + value} ÷ {n + 1} = {num(new)}.")
    record('es_mean_change', n=n, mean=mean, value=value, op='add')
    return practice(q, s, 'Work with the total: mean × number of values. Then change the total and the count.', 2, num(new))


@mcq_kind('N47', 'averages_spread', 'fid')
def n47_m_new_mean(tier):
    while True:
        n, mean, value, new = _mean_setup(tier)
        tagged = [(F(mean + value, 2), 'mcq.es_mean_of_means'), (F(n * mean + value, n), 'mcq.es_mean_old_count'),
                  (mean, 'mcq.es_mean_unchanged')]
        if len({num(v) for v, _ in tagged} | {num(new)}) == 4:
            break
    o, letter = opts(new, tagged, fmt=num)
    q = f"The mean of {n} values is {mean}. An extreme value, {value}, is added. What is the new mean?"
    s = f"({n} × {mean} + {value}) ÷ {n + 1} = {n * mean + value} ÷ {n + 1} = {num(new)}. Answer: <strong>{letter}</strong>"
    record('es_mean_change', n=n, mean=mean, value=value, op='add')
    return q, s, 'Work with the total: mean × number of values. Then change the total and the count.', 2, o, letter


def _median(values):
    v = sorted(values)
    m = len(v) // 2
    return F(v[m]) if len(v) % 2 else F(v[m - 1] + v[m], 2)


def _median_setup(tier):
    while True:
        n = random.choice([6, 7]) if tier == F_ else random.choice([6, 7, 8])
        values = sorted(random.sample(range(3, 40), n))
        new = random.randint(90, 250)
        old_med, new_med = _median(values), _median(values + [new])
        if old_med != new_med:
            return values, new, old_med, new_med


@practice_kind('N47', 'averages_spread', 'fid')
def n47_median_after(tier):
    values, new, old_med, new_med = _median_setup(tier)
    shuffled = values[:]
    random.shuffle(shuffled)
    q = (f"Here are some values: <strong>{', '.join(map(str, shuffled))}</strong>. An extreme value, <strong>{new}</strong>, "
         f"is added. Find the new median.")
    s = (f"In order: {', '.join(map(str, sorted(values + [new])))}. The middle of {len(values) + 1} values is {num(new_med)}. "
         f"The median moved only from {num(old_med)} to {num(new_med)}: an extreme value hardly changes it.")
    record('es_median_add', values=tuple(shuffled), new=new)
    return practice(q, s, 'Put the values in order with the new one, then find the middle.', 2, num(new_med))


@mcq_kind('N47', 'averages_spread', 'fid')
def n47_m_median_after(tier):
    while True:
        values, new, old_med, new_med = _median_setup(tier)
        shuffled = values[:]
        random.shuffle(shuffled)
        written = shuffled + [new]
        m = len(written) // 2
        unsorted_mid = F(written[m]) if len(written) % 2 else F(written[m - 1] + written[m], 2)
        mean = F(sum(written), len(written))
        tagged = [(old_med, 'mcq.es_median_unchanged'), (mean, 'mcq.es_median_mean'), (unsorted_mid, 'mcq.es_median_unsorted')]
        if len({num(v, 1) for v, _ in tagged} | {num(new_med, 1)}) == 4:
            break
    o, letter = opts(new_med, tagged, fmt=lambda v: num(v, 1))
    q = f"Here are some values: {', '.join(map(str, shuffled))}. The value {new} is added. What is the new median?"
    s = f"In order: {', '.join(map(str, sorted(written)))}. The middle value is {num(new_med)}. Answer: <strong>{letter}</strong>"
    record('es_median_add', values=tuple(shuffled), new=new)
    return q, s, 'Put the values in order with the new one, then find the middle.', 2, o, letter


_CHANGES = ('the mean only', 'the median only', 'the mean and the median', 'the mean, the median and the mode')


def _averages(values):
    counts = {v: values.count(v) for v in values}
    top = max(counts.values())
    modes = tuple(sorted(v for v, c in counts.items() if c == top))
    return F(sum(values), len(values)), _median(values), modes


@practice_kind('N47', 'averages_spread', 'id')
def n47_which_changes(tier):
    while True:
        base = sorted(random.sample(range(2, 20), 5))
        values = sorted(base + [random.choice(base[1:4])])      # one repeated value: the mode
        change = random.choice(['replace_max', 'add'])
        new = random.randint(60, 120)
        after = values[:-1] + [new] if change == 'replace_max' else values + [new]
        before_avg, after_avg = _averages(values), _averages(after)
        moved = [name for name, x, y in zip(('mean', 'median', 'mode'), before_avg, after_avg) if x != y]
        label = {('mean',): _CHANGES[0], ('median',): _CHANGES[1], ('mean', 'median'): _CHANGES[2],
                 ('mean', 'median', 'mode'): _CHANGES[3]}.get(tuple(moved))
        if label:
            break
    what = (f"The largest value, {values[-1]}, is replaced by {new}." if change == 'replace_max'
            else f"A new value, {new}, is added to the data.")
    q = (f"Here are some data: <strong>{', '.join(map(str, values))}</strong>. {what} Which of the mean, the median and the "
         f"mode change?")
    s = (f"Before: mean {num(before_avg[0], 2)}, median {num(before_avg[1])}, mode {', '.join(map(str, before_avg[2]))}. "
         f"After: mean {num(after_avg[0], 2)}, median {num(after_avg[1])}, mode {', '.join(map(str, after_avg[2]))}. "
         f"So the averages that change are: {label}. The mean uses the size of every value; the median and the mode do not. "
         f"Answer: {{L}}")
    record('es_which_changes', values=tuple(values), change=change, new=new)
    return choice(q, s, 'Work out each average before and after. Which ones use the size of every value?', 2,
                  list(_CHANGES), label)


# ══════════════════════════════════════════════════════════════════════════════
# N61 histograms with equal class widths
# ══════════════════════════════════════════════════════════════════════════════

def _hist_setup(tier):
    width = random.choice([5, 10]) if tier != D_ else random.choice([10, 20])
    start = random.choice([0, 10, 20]) if width == 10 else random.choice([0, 5, 10]) if width == 5 else random.choice([0, 20, 40])
    k = random.choice([4, 5]) if tier == F_ else random.choice([5, 6])
    while True:
        freqs = [random.randint(1, 14) for _ in range(k)]
        if len(set(freqs)) == k:
            break
    return [start + i * width for i in range(k)], width, freqs


_HIST_CONTEXT = (('the times, in minutes, that pupils took to walk to school', 'Time (minutes)'),
                 ('the masses, in grams, of apples in a box', 'Mass (grams)'),
                 ('the heights, in cm, of seedlings', 'Height (cm)'))


def _hist_q(lows, width, freqs, ask):
    what, label = random.choice(_HIST_CONTEXT)
    svg = frequency_histogram(lows, width, freqs, x_label=label)
    return f"The histogram shows {what}. All the classes have the same width.{svg}{ask}"


def _interval(low, width):
    return f'{low} ≤ x < {low + width}'


@practice_kind('N61', 'statistical_charts', 'fid')
def n61_total(tier):
    lows, width, freqs = _hist_setup(tier)
    q = _hist_q(lows, width, freqs, 'How many values are shown altogether?')
    s = f"Add the frequencies of all the bars: {' + '.join(map(str, freqs))} = {sum(freqs)}."
    record('es_hist_total', derived=('width',), lows=tuple(lows), width=width, freqs=tuple(freqs))
    return practice(q, s, 'With equal class widths, the height of each bar is its frequency.', 1, sum(freqs))


@practice_kind('N61', 'statistical_charts', 'fi')
def n61_class_frequency(tier):
    lows, width, freqs = _hist_setup(tier)
    i = random.randrange(len(lows))
    q = _hist_q(lows, width, freqs, f"How many values are in the class {_interval(lows[i], width)}?")
    s = f"The bar from {lows[i]} to {lows[i] + width} has height {freqs[i]}, so its frequency is {freqs[i]}."
    record('es_hist_class', derived=('width',), lows=tuple(lows), width=width, freqs=tuple(freqs), low=lows[i])
    return practice(q, s, 'With equal class widths, the height of each bar is its frequency.', 1, freqs[i])


@practice_kind('N61', 'statistical_charts', 'fid')
def n61_at_least(tier):
    lows, width, freqs = _hist_setup(tier)
    i = random.randrange(1, len(lows))
    q = _hist_q(lows, width, freqs, f"How many values are at least {lows[i]}?")
    s = f"Add the bars from {lows[i]} upwards: {' + '.join(map(str, freqs[i:]))} = {sum(freqs[i:])}."
    record('es_hist_at_least', derived=('width',), lows=tuple(lows), width=width, freqs=tuple(freqs), bound=lows[i])
    return practice(q, s, 'Find the bars that start at that value or later, and add their frequencies.', 2, sum(freqs[i:]))


@practice_kind('N61', 'statistical_charts', 'fi')
def n61_modal_class(tier):
    lows, width, freqs = _hist_setup(tier)
    texts = [_interval(low, width) for low in lows]
    correct = texts[freqs.index(max(freqs))]
    q = _hist_q(lows, width, freqs, 'Which is the modal class?')
    s = f"The modal class has the tallest bar: {correct}, with frequency {max(freqs)}. Answer: {{L}}"
    record('es_hist_modal', derived=('width',), lows=tuple(lows), width=width, freqs=tuple(freqs))
    return choice(q, s, 'With equal class widths, the modal class is the one with the tallest bar.', 1, texts, correct)


def _hist_mean(lows, width, freqs):
    return F(sum((2 * low + width) * f for low, f in zip(lows, freqs)), 2 * sum(freqs))


@practice_kind('N61', 'statistical_charts', 'id')
def n61_mean(tier):
    lows, width, freqs = _hist_setup(tier)
    mean = _hist_mean(lows, width, freqs)
    mids = [F(2 * low + width, 2) for low in lows]
    q = _hist_q(lows, width, freqs, 'Estimate the mean, to 1 decimal place.')
    s = (f"Use the midpoints {', '.join(num(m) for m in mids)}: Σ(midpoint × frequency) = "
         f"{num(sum(m * f for m, f in zip(mids, freqs)))}, and Σf = {sum(freqs)}. "
         f"Mean ≈ {num(sum(m * f for m, f in zip(mids, freqs)))} ÷ {sum(freqs)} = {fixed(mean, 1)}.")
    record('es_hist_mean', derived=('width',), lows=tuple(lows), width=width, freqs=tuple(freqs))
    return practice(q, s, 'Use the midpoint of each class, multiply by the frequency, add, then divide by the total.', 3,
                    fixed(mean, 1))


@mcq_kind('N61', 'statistical_charts', 'fid')
def n61_m_total(tier):
    while True:
        lows, width, freqs = _hist_setup(tier)
        tagged = [(len(freqs), 'mcq.es_hist_bars_counted'), (max(freqs), 'mcq.es_hist_tallest_bar'),
                  (sum(freqs) - freqs[-1], 'mcq.es_hist_bar_missed')]
        if len({v for v, _ in tagged} | {sum(freqs)}) == 4:
            break
    o, letter = opts(sum(freqs), tagged)
    q = _hist_q(lows, width, freqs, 'How many values are shown altogether?')
    s = f"{' + '.join(map(str, freqs))} = {sum(freqs)}. Answer: <strong>{letter}</strong>"
    record('es_hist_total', derived=('width',), lows=tuple(lows), width=width, freqs=tuple(freqs))
    return q, s, 'With equal class widths, the height of each bar is its frequency.', 1, o, letter


@mcq_kind('N61', 'statistical_charts', 'fid')
def n61_m_at_least(tier):
    while True:
        lows, width, freqs = _hist_setup(tier)
        i = random.randrange(1, len(lows) - 1)
        tagged = [(sum(freqs[i + 1:]), 'mcq.es_hist_boundary_class'), (sum(freqs[:i]), 'mcq.es_hist_other_side'),
                  (freqs[i], 'mcq.es_hist_one_bar')]
        if len({v for v, _ in tagged} | {sum(freqs[i:])}) == 4:
            break
    o, letter = opts(sum(freqs[i:]), tagged)
    q = _hist_q(lows, width, freqs, f"How many values are at least {lows[i]}?")
    s = f"The bars from {lows[i]} upwards: {' + '.join(map(str, freqs[i:]))} = {sum(freqs[i:])}. Answer: <strong>{letter}</strong>"
    record('es_hist_at_least', derived=('width',), lows=tuple(lows), width=width, freqs=tuple(freqs), bound=lows[i])
    return q, s, 'Find the bars that start at that value or later, and add their frequencies.', 2, o, letter


@mcq_kind('N61', 'statistical_charts', 'id')
def n61_m_mean(tier):
    while True:
        lows, width, freqs = _hist_setup(tier)
        mean = _hist_mean(lows, width, freqs)
        mids = [F(2 * low + width, 2) for low in lows]
        tagged = [(F(sum(low * f for low, f in zip(lows, freqs)), sum(freqs)), 'mcq.es_hist_lower_bound'),
                  (F(sum(m * f for m, f in zip(mids, freqs)), len(freqs)), 'mcq.es_hist_divided_by_bars'),
                  (F(sum(mids), len(mids)), 'mcq.es_hist_midpoints_only')]
        if len({fixed(v, 1) for v, _ in tagged} | {fixed(mean, 1)}) == 4:
            break
    o, letter = opts(mean, tagged, fmt=lambda v: fixed(v, 1))
    q = _hist_q(lows, width, freqs, 'Estimate the mean, to 1 decimal place.')
    s = (f"Σ(midpoint × frequency) ÷ Σf = {num(sum(m * f for m, f in zip(mids, freqs)))} ÷ {sum(freqs)} = {fixed(mean, 1)}. "
         f"Answer: <strong>{letter}</strong>")
    record('es_hist_mean', derived=('width',), lows=tuple(lows), width=width, freqs=tuple(freqs))
    return q, s, 'Use the midpoint of each class, multiply by the frequency, add, then divide by the total.', 3, o, letter


@mcq_kind('N61', 'statistical_charts', 'fid')
def n61_m_modal(tier):
    while True:
        lows, width, freqs = _hist_setup(tier)
        top = freqs.index(max(freqs))
        low_i = freqs.index(min(freqs))
        mid_i = len(lows) // 2
        last = len(lows) - 1
        if len({top, low_i, mid_i, last}) == 4:
            break
    key = _interval(lows[top], width)
    tagged = [(_interval(lows[low_i], width), 'mcq.es_hist_shortest_bar'), (_interval(lows[mid_i], width), 'mcq.es_hist_middle_class'),
              (_interval(lows[last], width), 'mcq.es_hist_highest_class')]
    o, letter = sopts(key, tagged)
    q = _hist_q(lows, width, freqs, 'Which is the modal class?')
    s = f"The modal class has the tallest bar: {key}, with frequency {max(freqs)}. Answer: <strong>{letter}</strong>"
    record('es_hist_modal', derived=('width',), lows=tuple(lows), width=width, freqs=tuple(freqs))
    return q, s, 'With equal class widths, the modal class is the one with the tallest bar.', 1, o, letter
