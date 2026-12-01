"""European School kinds, S5 statistics and probability (docs/EURSC_MATHS_S4_S5_PLAN.md, Phase 3).

N48 independence tested with P(A ∩ B) = P(A)·P(B), N49 bias in a sample or a survey (concept), N50 stratified sampling
(4P), N51 sample variation from simulated samples, N52 what a sample can say about its population, N53 the standard
deviation of up to six values (and from a calculator summary), N54 mean ± k standard deviations (4P), N65 comparing two
data sets by mean and standard deviation.

As in Phase 2: every computed kind records its inputs for ``scripts/gcse_verify/solvers_eursc_maths.py``, and the
wrong options of a multiple-choice kind are computed slips whose notes ``scripts/gcse_verify/mcq_notes.py``
re-derives.
"""
from __future__ import annotations

import random
from decimal import ROUND_HALF_UP, Decimal, localcontext
from fractions import Fraction as F

from generators.eursc.maths_kinds import concept_items, mcq_kind, practice_kind
from generators.eursc.maths_kinds_common import choice, fixed, notes_kept, num, opts, practice, sopts, table_html
from generators.shared.verify_hook import record

F_, I_, D_ = 'foundational', 'intermediate', 'difficult'


def _dec(x):
    d = Decimal(F(x).numerator) / Decimal(F(x).denominator)
    return format(d.normalize(), 'f')


def _sqrt_fixed(x, dp):
    """The square root of a Fraction to ``dp`` places, halves up, from 40 exact digits."""
    with localcontext() as ctx:
        ctx.prec = 40
        r = (Decimal(F(x).numerator) / Decimal(F(x).denominator)).sqrt()
        return format(r.quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP), 'f')


def _pct(v):
    return f'{num(v, 1)}%'


# ══════════════════════════════════════════════════════════════════════════════
# N48 independent events
# ══════════════════════════════════════════════════════════════════════════════

_P = [F(k, 10) for k in range(1, 10)] + [F(1, 4), F(3, 4)]


def _indep_pair(tier):
    return random.sample(_P[:9] if tier == F_ else _P, 2)


_INDEP, _DEP = 'independent: P(A ∩ B) = P(A) × P(B)', 'not independent: P(A ∩ B) is not P(A) × P(B)'


@practice_kind('N48', 'conditional_probability', 'fid')
def n48_test(tier):
    pa, pb = _indep_pair(tier)
    pab = pa * pb if random.random() < 0.5 else pa * pb + random.choice([F(1, 100), F(2, 100), F(-1, 100), F(5, 100)])
    if pab <= 0 or pab > min(pa, pb):
        pab = pa * pb
    correct = _INDEP if pab == pa * pb else _DEP
    q = (f"For two events, P(A) = {_dec(pa)}, P(B) = {_dec(pb)} and P(A ∩ B) = {_dec(pab)}. Are A and B independent?")
    s = (f"P(A) × P(B) = {_dec(pa)} × {_dec(pb)} = {_dec(pa * pb)}, and P(A ∩ B) = {_dec(pab)}. "
         f"{'They are equal, so A and B are independent' if pab == pa * pb else 'They differ, so A and B are not independent'}. Answer: {{L}}")
    record('es_indep_test', pa=_dec(pa), pb=_dec(pb), pab=_dec(pab))
    return choice(q, s, 'Multiply P(A) by P(B) and compare with P(A ∩ B).', 1, [_INDEP, _DEP], correct)


@practice_kind('N48', 'conditional_probability', 'fid')
def n48_product(tier):
    pa, pb = _indep_pair(tier)
    q = f"A and B are independent events with P(A) = {_dec(pa)} and P(B) = {_dec(pb)}. Find P(A ∩ B)."
    s = f"For independent events P(A ∩ B) = P(A) × P(B) = {_dec(pa)} × {_dec(pb)} = {_dec(pa * pb)}."
    record('es_indep_product', pa=_dec(pa), pb=_dec(pb))
    return practice(q, s, 'For independent events, multiply the probabilities.', 1, _dec(pa * pb))


@practice_kind('N48', 'conditional_probability', 'id')
def n48_table(tier):
    total = random.choice([100, 200, 80, 120])
    pa = random.choice([F(1, 4), F(2, 5), F(1, 2), F(3, 5)])
    pb = random.choice([F(1, 4), F(3, 10), F(1, 2), F(2, 5)])
    a_n = int(total * pa)
    ab = a_n * pb
    nab = (total - a_n) * pb
    if ab.denominator != 1 or nab.denominator != 1:
        return n48_table(tier)
    ab, nab = int(ab), int(nab)
    if random.random() < 0.5:
        ab += random.choice([-2, 2, 3])
    cells = ((ab, a_n - ab), (nab, total - a_n - nab))
    rows = [('', 'B', 'not B'), ('A', *cells[0]), ('not A', *cells[1])]
    pab, pa_, pb_ = F(cells[0][0], total), F(sum(cells[0]), total), F(cells[0][0] + cells[1][0], total)
    correct = _INDEP if pab == pa_ * pb_ else _DEP
    q = f"The table shows {total} people.{table_html(rows)}Are the events A and B independent?"
    s = (f"P(A) = {sum(cells[0])}/{total}, P(B) = {cells[0][0] + cells[1][0]}/{total}, so P(A) × P(B) = {_dec(pa_ * pb_)}; "
         f"P(A ∩ B) = {cells[0][0]}/{total} = {_dec(pab)}. Answer: {{L}}")
    record('es_indep_table', cells=cells)
    return choice(q, s, 'Find P(A), P(B) and P(A ∩ B) from the totals, then compare P(A ∩ B) with P(A) × P(B).', 2,
                  [_INDEP, _DEP], correct)


@mcq_kind('N48', 'conditional_probability', 'fid')
def n48_m_product(tier):
    while True:
        pa, pb = _indep_pair(tier)
        tagged = [(pa + pb, 'mcq.es_indep_added'), (pa + pb - pa * pb, 'mcq.es_indep_union'), ((pa + pb) / 2, 'mcq.es_indep_mean')]
        if len({_dec(v) for v, _ in tagged} | {_dec(pa * pb)}) == 4:
            break
    o, letter = opts(pa * pb, tagged, fmt=_dec)
    q = f"A and B are independent, P(A) = {_dec(pa)} and P(B) = {_dec(pb)}. What is P(A ∩ B)?"
    s = f"P(A) × P(B) = {_dec(pa * pb)}. Answer: <strong>{letter}</strong>"
    record('es_indep_product', pa=_dec(pa), pb=_dec(pb))
    return q, s, 'For independent events, multiply the probabilities.', 1, o, letter


@mcq_kind('N48', 'conditional_probability', 'fid')
def n48_m_missing(tier):
    while True:
        pa, pb = _indep_pair(tier)
        pab = pa * pb
        tagged = [(pab * pa, 'mcq.es_indep_multiplied'), (pa - pab, 'mcq.es_indep_subtracted'), (1 - pa, 'mcq.es_indep_complement')]
        if (len({_dec(v) for v, _ in tagged} | {_dec(pb)}) == 4 and all(v > 0 for v, _ in tagged)
                and notes_kept(pb, [v for v, _ in tagged], _dec)):
            break
    o, letter = opts(pb, tagged, fmt=_dec)
    q = f"A and B are independent, P(A) = {_dec(pa)} and P(A ∩ B) = {_dec(pab)}. What is P(B)?"
    s = f"P(A ∩ B) = P(A) × P(B), so P(B) = {_dec(pab)} ÷ {_dec(pa)} = {_dec(pb)}. Answer: <strong>{letter}</strong>"
    record('es_indep_missing', pa=_dec(pa), pab=_dec(pab))
    return q, s, 'For independent events P(A ∩ B) = P(A) × P(B): solve for the missing one.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N49 bias (concept)
# ══════════════════════════════════════════════════════════════════════════════

_BIAS_QS = (
    ("To find out how the pupils of a school travel to school, which sample is most likely to be biased?",
     ['the pupils waiting at the bus stop one morning', 'every tenth pupil on the school list',
      'pupils picked at random from every class', 'pupils whose names are drawn from a hat with every name in it'], 0),
    ("Which survey question is a leading question?",
     ["Don't you agree that the new canteen is much better?", 'How often do you eat in the canteen each week?',
      'Which meal did you choose today?', 'How many pupils are in your class?'], 0),
    ("A question asks 'How many hours of television do you watch a day? less than 1, 1 to 2, 3 to 4.' What is wrong with its answers?",
     ['they do not cover every possible answer', 'they are too precise', 'they overlap a lot', 'nothing is wrong'], 0),
    ("A magazine asks its readers to send in their opinion of the magazine. Why are the results likely to be biased?",
     ['only readers with strong opinions are likely to reply', 'the sample is too large', 'the question is too short',
      'they are not biased'], 0),
)


@practice_kind('N49', 'sampling_inference', 'fid', concept=True)
def n49_bias(tier):
    q, texts, k = random.choice(_BIAS_QS)
    s = ("A sample is biased when some members of the population are more likely to be chosen, or to answer, than others; "
         "a leading question pushes towards one answer; answer choices must cover every possibility. Answer: {L}")
    return choice(q, s, 'Ask who could be left out, or which answer the question pushes you towards.', 1, texts, texts[k])


@concept_items('N49', 'sampling_inference', 'fid')
def n49_items(tier):
    letters = 'ABCD'
    return [{'q': q, 'opts': [f'{letters[i]}  {t}' for i, t in enumerate(texts)], 'ans': letters[k],
             'sol': 'A fair sample gives every member of the population the same chance; a fair question pushes nobody.',
             'hint': 'Ask who could be left out, or which answer the question pushes you towards.', 'marks': 1,
             'difficulty': tier, 'concept': True} for q, texts, k in _BIAS_QS]


# ══════════════════════════════════════════════════════════════════════════════
# N50 stratified sampling (4P)
# ══════════════════════════════════════════════════════════════════════════════

def _strata():
    while True:
        sizes = [random.randrange(60, 400, 20) for _ in range(3)]
        total = sum(sizes)
        sample = random.choice([20, 30, 40, 50, 60])
        if all((F(sample * s, total)).denominator == 1 for s in sizes):
            return sizes, sample


_GROUPS = ('S4', 'S5', 'S6')


@practice_kind('N50', 'sampling_inference', 'fid')
def n50_stratified(tier):
    sizes, sample = _strata()
    i = random.randrange(3)
    total = sum(sizes)
    rows = [('year', *_GROUPS), ('pupils', *sizes)]
    q = (f"A stratified sample of <strong>{sample}</strong> pupils is taken from the three years in the table."
         f"{table_html(rows)}How many pupils of {_GROUPS[i]} are in the sample?")
    s = f"Each year gets its share of the sample: {sample} × {sizes[i]} ÷ {total} = {sample * sizes[i] // total}."
    record('es_stratified', sizes=tuple(sizes), sample=sample, size=sizes[i])
    return practice(q, s, 'Each group gets the same fraction of the sample as it is of the population.', 2,
                    sample * sizes[i] // total)


@mcq_kind('N50', 'sampling_inference', 'fid')
def n50_m_stratified(tier):
    while True:
        sizes, sample = _strata()
        i = random.randrange(3)
        total = sum(sizes)
        key = F(sample * sizes[i], total)
        tagged = [(F(sample, 3), 'mcq.es_strat_equal'), (F(100 * sizes[i], total), 'mcq.es_strat_percent'),
                  (F(sample * sizes[i], total - sizes[i]), 'mcq.es_strat_wrong_total')]
        if len({num(v, 1) for v, _ in tagged} | {num(key)}) == 4 and all((v * 10).denominator == 1 for v, _ in tagged):
            break
    rows = [('year', *_GROUPS), ('pupils', *sizes)]
    o, letter = opts(key, tagged, fmt=lambda v: num(v, 1))
    q = f"A stratified sample of {sample} pupils is taken from these three years.{table_html(rows)}How many pupils of {_GROUPS[i]} are in it?"
    s = f"{sample} × {sizes[i]} ÷ {total} = {num(key)}. Answer: <strong>{letter}</strong>"
    record('es_stratified', sizes=tuple(sizes), sample=sample, size=sizes[i])
    return q, s, 'Each group gets the same fraction of the sample as it is of the population.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N51 sample variation, N52 from a sample to the population
# ══════════════════════════════════════════════════════════════════════════════

def _sample_means():
    mu = F(random.randint(150, 175))          # mean heights in cm (Phase 6 review: 40 to 70 cm)
    means = [mu + F(random.randint(-30, 30), 10) for _ in range(8)]
    return mu, means


def _means_table(means):
    return table_html([('sample', *range(1, 9)), ('mean', *[_dec(m) for m in means])])


@practice_kind('N51', 'sampling_inference', 'fid')
def n51_range(tier):
    mu, means = _sample_means()
    q = (f"Eight random samples of 20 pupils were simulated, and the mean height (in cm) of each sample worked out."
         f"{_means_table(means)}What is the range of the sample means?")
    s = f"Largest {_dec(max(means))} minus smallest {_dec(min(means))} = {_dec(max(means) - min(means))} cm: different samples give different means."
    record('es_sample_means', means=tuple(_dec(m) for m in means))
    return practice(q, s, 'Range = largest value − smallest value.', 1, _dec(max(means) - min(means)))


@practice_kind('N51', 'sampling_inference', 'fid')
def n51_within(tier):
    mu, means = _sample_means()
    d = random.choice([1, 2])
    count = sum(1 for m in means if abs(m - mu) <= d)
    q = (f"The mean height of all the pupils is {num(mu)} cm. Eight random samples of 20 pupils gave these means."
         f"{_means_table(means)}How many of the sample means are within {d} cm of {num(mu)} cm (between "
         f"{num(mu - d)} and {num(mu + d)} cm, those included)?")
    s = f"The means from {num(mu - d)} to {num(mu + d)} cm: {count} of the 8."
    record('es_sample_within', means=tuple(_dec(m) for m in means), mu=mu, d=d)
    return practice(q, s, 'Check each sample mean against the two limits.', 1, count)


@mcq_kind('N51', 'sampling_inference', 'fid')
def n51_m_range(tier):
    while True:
        mu, means = _sample_means()
        key = max(means) - min(means)
        tagged = [(max(means), 'mcq.es_range_max'), (sum(means) / 8, 'mcq.es_range_mean'), (abs(means[-1] - means[0]), 'mcq.es_range_ends')]
        if (len({num(v, 2) for v, _ in tagged} | {num(key)}) == 4 and all((v * 100).denominator == 1 for v, _ in tagged)
                and all(v > 0 for v, _ in tagged)):
            break
    o, letter = opts(key, tagged, fmt=lambda v: num(v, 2))
    q = f"Eight random samples gave these mean heights, in cm.{_means_table(means)}What is the range of the sample means?"
    s = f"{_dec(max(means))} − {_dec(min(means))} = {_dec(key)}. Answer: <strong>{letter}</strong>"
    record('es_sample_means', means=tuple(_dec(m) for m in means))
    return q, s, 'Range = largest value − smallest value.', 1, o, letter


def _estimate_setup():
    while True:
        sample = random.choice([40, 50, 80, 100, 120])
        count = random.randint(5, sample // 2)
        population = random.choice([600, 800, 1000, 1200, 1500, 2000])
        est = F(count * population, sample)
        if est.denominator == 1 and (F(count * 100, sample) * 10).denominator == 1:
            return sample, count, population, est


@practice_kind('N52', 'sampling_inference', 'fid')
def n52_total(tier):
    sample, count, population, est = _estimate_setup()
    q = (f"In a random sample of <strong>{sample}</strong> pupils from a school of <strong>{population}</strong>, "
         f"<strong>{count}</strong> walk to school. Estimate how many pupils of the whole school walk to school.")
    s = f"The sample proportion is {count}/{sample}; for the school: {count}/{sample} × {population} = {est}. It is only an estimate: another sample would give a different one."
    record('es_estimate_total', sample=sample, count=count, population=population)
    return practice(q, s, 'Use the proportion in the sample for the whole population.', 2, est)


@practice_kind('N52', 'sampling_inference', 'fid')
def n52_percent(tier):
    sample, count, population, est = _estimate_setup()
    p = F(count * 100, sample)
    q = (f"In a random sample of <strong>{sample}</strong> voters, <strong>{count}</strong> say they will vote yes. "
         f"Estimate the percentage of all voters who will vote yes.")
    s = f"{count} ÷ {sample} × 100 = {num(p, 1)}%: an estimate for all voters, with some uncertainty."
    record('es_estimate_percent', sample=sample, count=count)
    return practice(q, s, 'Use the proportion in the sample.', 1, num(p, 1))


@mcq_kind('N52', 'sampling_inference', 'fid')
def n52_m_total(tier):
    while True:
        sample, count, population, est = _estimate_setup()
        tagged = [(count, 'mcq.es_estimate_sample_count'), (population - est, 'mcq.es_estimate_complement'),
                  (F(count * population, 100), 'mcq.es_estimate_count_as_percent')]
        if len({num(v, 1) for v, _ in tagged} | {num(est)}) == 4 and all((F(v) * 10).denominator == 1 for v, _ in tagged):
            break
    o, letter = opts(est, tagged, fmt=lambda v: num(v, 1))
    q = (f"In a random sample of {sample} pupils from a school of {population}, {count} walk to school. "
         f"Estimate how many pupils of the school walk to school.")
    s = f"{count}/{sample} × {population} = {est}. Answer: <strong>{letter}</strong>"
    record('es_estimate_total', sample=sample, count=count, population=population)
    return q, s, 'Use the proportion in the sample for the whole population.', 2, o, letter


@mcq_kind('N52', 'sampling_inference', 'fid')
def n52_m_percent(tier):
    while True:
        sample, count, population, est = _estimate_setup()
        p = F(count * 100, sample)
        tagged = [(F(count), 'mcq.es_estimate_sample_count'), (100 - p, 'mcq.es_estimate_complement'),
                  (F(count * 100, population), 'mcq.es_estimate_wrong_total')]
        if len({_pct(v) for v, _ in tagged} | {_pct(p)}) == 4 and all((v * 10).denominator == 1 for v, _ in tagged):
            break
    o, letter = opts(p, tagged, fmt=_pct)
    q = (f"A school has {population} pupils. In a random sample of {sample} of them, {count} play in a band. "
         f"Estimate the percentage of the school's pupils who play in a band.")
    s = f"{count} ÷ {sample} × 100 = {num(p, 1)}%. Answer: <strong>{letter}</strong>"
    record('es_estimate_percent', sample=sample, count=count, population=population)
    return q, s, 'Use the proportion in the sample: count over sample size.', 1, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N53 the standard deviation, N54 mean ± k standard deviations (4P)
# ══════════════════════════════════════════════════════════════════════════════

def _small_data(tier):
    n = random.choice([4, 5]) if tier == F_ else random.choice([5, 6])
    while True:
        vals = [random.randint(2, 20) for _ in range(n)]
        if sum(vals) % n == 0 and len(set(vals)) > 2:
            return vals


def _var(vals, sample=False):
    m = F(sum(vals), len(vals))
    ss = sum((F(v) - m) ** 2 for v in vals)
    return ss / (len(vals) - 1 if sample else len(vals))


@practice_kind('N53', 'standard_deviation', 'fid')
def n53_population(tier):
    vals = _small_data(tier)
    m = F(sum(vals), len(vals))
    var = _var(vals)
    q = (f"Find the standard deviation of the {len(vals)} values <strong>{', '.join(map(str, vals))}</strong>, "
         f"taken as a whole population. Give your answer to 2 decimal places.")
    s = (f"Mean = {num(m)}. Squared deviations: {', '.join(num((F(v) - m) ** 2) for v in vals)}; their mean is {num(var, 3)}. "
         f"σ = √{num(var, 3)} = {_sqrt_fixed(var, 2)}.")
    record('es_sd_values', values=tuple(vals), kind='population')
    return practice(q, s, 'Find the mean, square each distance from it, find the mean of the squares, then take the root.', 3,
                    _sqrt_fixed(var, 2))


@practice_kind('N53', 'standard_deviation', 'id')
def n53_sample(tier):
    vals = _small_data(tier)
    m = F(sum(vals), len(vals))
    var = _var(vals, sample=True)
    q = (f"The values <strong>{', '.join(map(str, vals))}</strong> are a sample. Find the sample standard deviation s "
         f"(divide by n − 1). Give your answer to 2 decimal places.")
    ss = sum((F(v) - m) ** 2 for v in vals)
    s = f"Mean = {num(m)}; the squared deviations add up to {num(ss)}; s = √({num(ss)} ÷ {len(vals) - 1}) = {_sqrt_fixed(var, 2)}."
    record('es_sd_values', values=tuple(vals), kind='sample')
    return practice(q, s, 'Work as for the population, but divide the sum of the squares by n − 1.', 3, _sqrt_fixed(var, 2))


@practice_kind('N53', 'standard_deviation', 'd')
def n53_summary(tier):
    while True:
        n = random.choice([10, 20, 25, 40])
        mean = random.randint(5, 40)
        sd = random.randint(2, 9)
        sx, sxx = n * mean, n * (sd * sd + mean * mean)
        if sd < mean:
            break
    q = (f"A calculator gives this summary of a data set: n = {n}, Σx = {sx}, Σx² = {sxx}. Find the standard deviation "
         f"(of the data as a population).")
    s = rf"Mean = {sx} ÷ {n} = {mean}. \(\sigma = \sqrt{{\frac{{\Sigma x^2}}{{n}} - \bar{{x}}^2}} = \sqrt{{{sxx // n} - {mean * mean}}} = {sd}\)."
    record('es_sd_summary', n=n, sx=sx, sxx=sxx)
    return practice(q, s, 'σ² is the mean of the squares minus the square of the mean.', 3, sd)


@mcq_kind('N53', 'standard_deviation', 'fid')
def n53_m_population(tier):
    while True:
        vals = _small_data(tier)
        m = F(sum(vals), len(vals))
        var = _var(vals)
        mad = sum(abs(F(v) - m) for v in vals) / len(vals)
        tagged = [(var, 'mcq.es_sd_variance'), (_var(vals, sample=True), 'mcq.es_sd_sample_for_population'),
                  (mad, 'mcq.es_sd_mean_deviation')]
        shown = [_sqrt_fixed(tagged[1][0], 2), fixed(var, 2), fixed(mad, 2)]
        if len(set(shown) | {_sqrt_fixed(var, 2)}) == 4:
            break
    key = _sqrt_fixed(var, 2)
    options = [(fixed(var, 2), 'mcq.es_sd_variance'), (_sqrt_fixed(tagged[1][0], 2), 'mcq.es_sd_sample_for_population'),
               (fixed(mad, 2), 'mcq.es_sd_mean_deviation')]
    o, letter = sopts(key, options)
    q = (f"What is the standard deviation of the values {', '.join(map(str, vals))}, taken as a whole population, to 2 "
         f"decimal places?")
    s = f"Mean {num(m)}, mean of the squared deviations {num(var, 3)}, σ = {key}. Answer: <strong>{letter}</strong>"
    record('es_sd_values', values=tuple(vals), kind='population')
    return q, s, 'Square the distances from the mean, find their mean, then take the square root.', 3, o, letter


def _sd_setup(tier):
    mean = random.choice([40, 50, 60, 70, 100])
    sd = random.choice([4, 5, 6, 8, 10, 12, 15])
    k = random.choice([1, 2]) if tier == F_ else random.choice([1, 2, 3])
    return mean, sd, k


@practice_kind('N54', 'standard_deviation', 'fid')
def n54_value(tier):
    mean, sd, k = _sd_setup(tier)
    up = random.random() < 0.5
    v = mean + k * sd * (1 if up else -1)
    q = (f"A data set has mean <strong>{mean}</strong> and standard deviation <strong>{sd}</strong>. What value is "
         f"<strong>{k}</strong> standard deviation{'s' if k > 1 else ''} {'above' if up else 'below'} the mean?")
    s = f"{mean} {'+' if up else '−'} {k} × {sd} = {v}."
    record('es_sd_value', mean=mean, sd=sd, k=k, side='above' if up else 'below')
    return practice(q, s, 'One standard deviation is one step of size σ away from the mean.', 1, v)


@mcq_kind('N54', 'standard_deviation', 'fid')
def n54_m_value(tier):
    while True:
        mean, sd, k = _sd_setup(tier)
        k = max(k, 2)
        v = mean + k * sd
        tagged = [(mean + k, 'mcq.es_sd_added_k'), (mean + sd, 'mcq.es_sd_once'), (k * sd, 'mcq.es_sd_mean_missed')]
        if len({x for x, _ in tagged} | {v}) == 4:
            break
    o, letter = opts(v, tagged)
    q = f"A data set has mean {mean} and standard deviation {sd}. Which value is {k} standard deviations above the mean?"
    s = f"{mean} + {k} × {sd} = {v}. Answer: <strong>{letter}</strong>"
    record('es_sd_value', mean=mean, sd=sd, k=k, side='above')
    return q, s, 'k standard deviations above the mean is the mean plus k times σ.', 1, o, letter


_RULE = {1: F(68), 2: F(95), 3: F(997, 10)}


@practice_kind('N54', 'standard_deviation', 'fid')
def n54_rule(tier):
    mean, sd, k = _sd_setup(tier)
    q = (f"The heights in a large group are bell-shaped (normally distributed) with mean {mean} cm and standard deviation "
         f"{sd} cm. About what percentage of the heights lie between {mean - k * sd} cm and {mean + k * sd} cm? (About 68%, "
         f"95% and 99.7% of the values lie within 1, 2 and 3 standard deviations of the mean.)")
    s = f"{mean - k * sd} and {mean + k * sd} are {k} standard deviation{'s' if k > 1 else ''} from the mean: about {num(_RULE[k], 1)}%."
    record('es_sd_rule', mean=mean, sd=sd, lo=mean - k * sd, hi=mean + k * sd, derived=('mean', 'sd'))
    return practice(q, s, 'Count how many standard deviations each end is from the mean.', 1, num(_RULE[k], 1))


@mcq_kind('N54', 'standard_deviation', 'fid')
def n54_m_rule(tier):
    mean, sd, k = _sd_setup(tier)
    others = [r for j, r in _RULE.items() if j != k]
    tagged = [(others[0], 'mcq.es_rule_wrong_band'), (others[1], 'mcq.es_rule_wrong_band'), (_RULE[k] / 2, 'mcq.es_rule_half')]
    o, letter = opts(_RULE[k], tagged, fmt=_pct)
    q = (f"Test marks are bell-shaped with mean {mean} and standard deviation {sd}. About what percentage of the marks lie "
         f"between {mean - k * sd} and {mean + k * sd}?")
    s = f"Those are the mean ± {k} standard deviation{'s' if k > 1 else ''}: about {num(_RULE[k], 1)}%. Answer: <strong>{letter}</strong>"
    record('es_sd_rule', mean=mean, sd=sd, lo=mean - k * sd, hi=mean + k * sd, derived=('mean', 'sd'))
    return q, s, 'About 68%, 95% and 99.7% of the values lie within 1, 2 and 3 standard deviations of the mean.', 1, o, letter


@practice_kind('N54', 'standard_deviation', 'id')
def n54_within(tier):
    mean, sd = random.choice([(20, 4), (30, 5), (50, 6), (12, 3)])
    vals = sorted(random.sample(range(mean - 3 * sd, mean + 3 * sd + 1), 8))
    count = sum(1 for v in vals if mean - sd <= v <= mean + sd)
    q = (f"A data set has mean {mean} and standard deviation {sd}. Eight of its values are <strong>{', '.join(map(str, vals))}"
         f"</strong>. How many of these are within one standard deviation of the mean (from {mean - sd} to {mean + sd}, "
         f"those included)?")
    s = f"The values from {mean - sd} to {mean + sd}: {count} of them."
    record('es_sd_within', values=tuple(vals), lo=mean - sd, hi=mean + sd, derived=('lo', 'hi'))
    return practice(q, s, 'Work out mean − σ and mean + σ first, then count.', 1, count)


# ══════════════════════════════════════════════════════════════════════════════
# N65 comparing two data sets
# ══════════════════════════════════════════════════════════════════════════════

def _statement(higher, steadier):
    if higher == steadier:
        return f'{higher} did better on average, and its marks were more consistent'
    return f'{higher} did better on average, but its marks were less consistent'


def _compare_setup():
    while True:
        ma, mb = random.sample(range(48, 80), 2)
        sa, sb = random.sample(range(4, 16), 2)
        if abs(ma - mb) >= 2 and abs(sa - sb) >= 2:
            return ma, sa, mb, sb


@practice_kind('N65', 'standard_deviation', 'fid')
def n65_compare(tier):
    ma, sa, mb, sb = _compare_setup()
    higher, steadier = ('class A' if ma > mb else 'class B'), ('class A' if sa < sb else 'class B')
    texts = [_statement(h, st) for h in ('class A', 'class B') for st in ('class A', 'class B')]
    correct = _statement(higher, steadier)
    q = (f"In a test, class A had mean {ma} and standard deviation {sa}; class B had mean {mb} and standard deviation {sb}. "
         f"Which statement is true?")
    s = (f"The higher mean is {higher}'s; the smaller standard deviation (less spread, more consistent) is {steadier}'s. "
         "Answer: {L}")
    record('es_compare_sets', mean_a=ma, sd_a=sa, mean_b=mb, sd_b=sb)
    return choice(q, s, 'A larger mean is better on average; a smaller standard deviation means more consistent.', 1, texts, correct)


@mcq_kind('N65', 'standard_deviation', 'fid')
def n65_m_compare(tier):
    ma, sa, mb, sb = _compare_setup()
    higher, steadier = ('class A' if ma > mb else 'class B'), ('class A' if sa < sb else 'class B')
    other = {'class A': 'class B', 'class B': 'class A'}
    tagged = [(_statement(higher, other[steadier]), 'mcq.es_compare_sd_reversed'),
              (_statement(other[higher], steadier), 'mcq.es_compare_mean_reversed'),
              (_statement(other[higher], other[steadier]), 'mcq.es_compare_both_reversed')]
    o, letter = sopts(_statement(higher, steadier), tagged)
    q = f"Class A: mean {ma}, standard deviation {sa}. Class B: mean {mb}, standard deviation {sb}. Which statement is true?"
    s = f"Higher mean: {higher}. Smaller standard deviation: {steadier}. Answer: <strong>{letter}</strong>"
    record('es_compare_sets', mean_a=ma, sd_a=sa, mean_b=mb, sd_b=sb)
    return q, s, 'A larger mean is better on average; a smaller standard deviation means more consistent.', 1, o, letter


_SPREAD = ('set A has the larger standard deviation', 'set B has the larger standard deviation',
           'their standard deviations are equal')


@practice_kind('N65', 'standard_deviation', 'fid')
def n65_spread(tier):
    while True:
        m = random.randint(8, 20)
        a = [m + d for d in random.choice([(-1, 0, 1, 0), (-2, -1, 1, 2), (-1, -1, 1, 1)])]
        b = [m + d for d in random.choice([(-6, -2, 2, 6), (-5, 0, 0, 5), (-4, -4, 4, 4)])]
        if random.random() < 0.5:
            a, b = b, a
        va, vb = _var(a), _var(b)
        if va != vb:
            break
    correct = _SPREAD[0] if va > vb else _SPREAD[1]
    q = (f"Set A: <strong>{', '.join(map(str, a))}</strong>. Set B: <strong>{', '.join(map(str, b))}</strong>. Both have "
         f"mean {m}. Which is true?")
    s = (f"The values of {'A' if va > vb else 'B'} are further from the mean {m}, so its standard deviation is larger "
         f"(σ = {_sqrt_fixed(max(va, vb), 2)} against {_sqrt_fixed(min(va, vb), 2)}). Answer: {{L}}")
    record('es_compare_spread', a=tuple(a), b=tuple(b))
    return choice(q, s, 'The standard deviation measures how far the values are from the mean.', 1, list(_SPREAD), correct)
