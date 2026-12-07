"""European School maths S6 3P, counting, probability and models: the kinds of Phase 5
(docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md).

3p_counting (K561-K567), 3p_combinations (K568-K573), 3p_probability_rules (K574-K580), 3p_conditional_probability
(K581-K587), 3p_random_variables (K588-K593), 3p_binomial (K594-K600) and 3p_models_overview (K601-K608). Where a 3P
line asks for the same calculation as an S6 5P one, the 3P kind serves the 5P generator (and its solver checks it);
the others record the numbers their question shows with ``record('m67_s63_...')`` for
``scripts/gcse_verify/solvers_eursc67_s6_3p_stats.py``. The 3P course works with the GDC: values to 3 significant
figures unless a question says otherwise.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as F

from generators.eursc import maths67_kinds_s6_5p_probability as P6
from generators.eursc import maths67_kinds_s7_5p_stats as S5
from generators.eursc.maths67_kinds import mcq_kind, practice_kind
from generators.eursc.maths67_kinds_s7_3p_analysis import _num_key, _num_tex
from generators.eursc.maths67_kinds_s7_5p_analysis import _fixed_options, _slips
from generators.eursc.maths67_kinds_tools import D_, F_, I_, exact_note, frac_key, frac_tex, rounded_key, sig3
from generators.eursc.maths_kinds_common import choice, practice, table_html
from generators.shared.verify_hook import record

C = math.comb
P = math.perm


def _dec(v):
    return _num_tex(F(v))


def _num(v, hint, marks, slips, q, s):
    """A typed exact answer: a whole number, a terminating decimal or a fraction; slips equal to the key dropped."""
    v = F(v)
    return practice(q, s, hint, marks, _num_key(v), atype='number' if v.denominator == 1 else 'fraction',
                    answer_slips=_slips(*[(_num_key(F(sl)), n) for sl, n in slips
                                          if sl is not None and F(sl) != v and F(sl) >= 0]))


def _gdc(v, hint, marks, slips, q, s, fmt='e.g. 0.215'):
    """A GDC value to 3 significant figures."""
    k = rounded_key(sig3(v))
    return practice(q, s, hint, marks, k, atype='rounded', fmt=fmt,
                    answer_slips=_slips(*[(rounded_key(sig3(sl)), n) for sl, n in slips
                                          if sl is not None and rounded_key(sig3(sl)) != k]))


def _shuffled(items):
    items = list(items)
    random.shuffle(items)
    return items


# =====================================================================================================================
# 3p_counting
# =====================================================================================================================

@practice_kind('K561')
def ct6_multiply(tier):
    return P6.co6_stages(tier)


@practice_kind('K562')
def ct6_cases(tier):
    if tier == F_:
        n = random.choice((4, 5, 6))
        k1, k2 = 2, 3
        syms = 'ABCDEFG'[:n]
        q = (rf"A code is made of \({k1}\) or \({k2}\) symbols chosen from {', '.join(syms)} (a symbol may repeat). How "
             rf"many codes are there?")
        v = n ** k1 + n ** k2
        s = (rf"Two separate cases, added: \({k1}\) symbols give \({n}^{k1} = {n ** k1}\) codes, \({k2}\) symbols give "
             rf"\({n}^{k2} = {n ** k2}\). Together \({v}\).")
        record('m67_s63_cases', form='lengths', n=n, k1=k1, k2=k2, derived=('n',))
        slips = [(n ** k1 * n ** k2, 'k67.count_or_multiply')]
    elif tier == I_:
        n, m = random.choice((4, 5, 6, 8)), 10
        k1, k2 = 2, random.choice((2, 3))
        q = (rf"A locker code is either \({k1}\) letters from the first \({n}\) letters of the alphabet, or \({k2}\) digits "
             rf"(0 to 9). Letters and digits may repeat. How many codes are possible?")
        v = n ** k1 + m ** k2
        s = rf"Either letters or digits: two cases, added. \({n}^{k1}+{m}^{k2} = {n ** k1}+{m ** k2} = {v}\)."
        record('m67_s63_cases', form='letters_digits', n=n, m=m, k1=k1, k2=k2, derived=('m',))
        slips = [(n ** k1 * m ** k2, 'k67.count_or_multiply')]
    else:
        n = random.choice((5, 6, 7, 8))
        q = (rf"How many codes of \(1\), \(2\) or \(3\) different symbols can be made from \({n}\) symbols (no symbol used "
             rf"twice in a code)?")
        v = P(n, 1) + P(n, 2) + P(n, 3)
        s = (rf"Three cases, added: \({P6._perm(n, 1)}+{P6._perm(n, 2)}+{P6._perm(n, 3)} = {n}+{P(n, 2)}+{P(n, 3)} = "
             rf"{v}\).")
        record('m67_s63_cases', form='no_repeat', n=n)
        slips = [(n + n ** 2 + n ** 3, 'k67.count_symbols_repeat'), (P(n, 3), 'k67.cases_some_missed')]
    return _num(v, 'Either … or …: count each case separately and add.', 2, slips, q, s)


@practice_kind('K563')
def ct6_repetition(tier):
    if tier == F_:
        n, k = 10, random.choice((3, 4, 5, 6))
        q = rf"How many \({k}\)-digit PIN codes are there (digits 0 to 9, a digit may repeat, a first 0 allowed)?"
        s = rf"\({k}\) places, \(10\) choices for each: \(10^{k} = {10 ** k}\)."
        record('m67_s63_repetition', form='pin', k=k)
        v = n ** k
    elif tier == I_:
        a, b = random.choice((2, 3)), random.choice((2, 3, 4))
        q = (rf"A number plate has \({a}\) letters (A to Z) followed by \({b}\) digits (0 to 9). Letters and digits may "
             rf"repeat. How many plates are possible?")
        v = 26 ** a * 10 ** b
        s = rf"Each place is a stage: \(26^{a}\times 10^{b} = {26 ** a}\times {10 ** b} = {v}\)."
        record('m67_s63_repetition', form='plate', a=a, b=b)
        n, k = 26, a
    else:
        n, k = random.choice((5, 6, 7)), random.choice((3, 4))
        q = (rf"A lock has \({k}\) dials, each showing one of \({n}\) symbols. How many settings have at least one symbol "
             rf"repeated?")
        v = n ** k - P(n, k)
        s = (rf"All settings: \({n}^{k} = {n ** k}\). No symbol twice: \({P6._perm(n, k)} = {P(n, k)}\). At least one "
             rf"repeated: \({n ** k}-{P(n, k)} = {v}\).")
        record('m67_s63_repetition', form='repeat_some', n=n, k=k)
        return _num(v, 'All the settings minus the ones with no repeat.', 3,
                    [(n ** k, 'k67.count_total_not_subtracted'), (P(n, k), 'k67.count_complement_missed')], q, s)
    norep = P(10, k) if tier == F_ else P(26, a) * P(10, b)
    return _num(v, 'With repetition, every place has all the choices: multiply, nᵏ.', 1,
                [(norep, 'k67.count_no_repeat_assumed'), (k ** n if tier == F_ else None, 'k67.power_swapped')], q, s)


@practice_kind('K564')
def ct6_factorial(tier):
    return P6.co6_factorial(tier)


@practice_kind('K565')
def ct6_permutation(tier):
    return P6.co6_permutations(tier)


_SIT3 = (
    ('the number of 4-digit PINs when digits may repeat', 'nᵏ'),
    ('the number of ways to put 6 different books in a row on a shelf', 'n!'),
    ('the number of ways to award first, second and third place among 10 runners', 'ⁿPₖ'),
    ('the number of 3-letter passwords when letters may repeat', 'nᵏ'),
    ('the number of orders in which 8 people can queue', 'n!'),
    ('the number of ways to choose a president and a secretary from 20 members', 'ⁿPₖ'),
    ('the number of 3-digit codes with no digit used twice', 'ⁿPₖ'),
    ('the number of ways to seat 5 guests on 5 chairs in a row', 'n!'),
    ('the number of outcomes when a die is thrown 4 times', 'nᵏ'),
)
_COUNT3 = {'nᵏ': 'nᵏ', 'n!': 'n!', 'ⁿPₖ': 'ⁿPₖ with k smaller than n'}


# the clue is in the story, not in the words "repeat" or "order"
_SIT3_HIDDEN = (
    ('the number of ways 3 different prizes can be given to 3 of 9 pupils (one prize each)', 'ⁿPₖ'),
    ('the number of ways to answer 6 true-or-false questions', 'nᵏ'),
    ('the number of anagrams of the word MATHS', 'n!'),
    ('the number of ways 5 people can sit on a bench with 5 seats', 'n!'),
    ('the number of ways to fill 3 different jobs with 3 of 8 applicants', 'ⁿPₖ'),
    ('the number of results when a coin is tossed 7 times, in order', 'nᵏ'),
)


@practice_kind('K566', concept=True)
def ct6_which_count(tier):
    sit, right = random.choice(_SIT3 if tier == F_ else _SIT3_HIDDEN)
    why = {'nᵏ': 'Each of k places has all n choices, as symbols can repeat: nᵏ.',
           'n!': 'All n objects are put in order: n! = n × (n − 1) × … × 1.',
           'ⁿPₖ': 'k of the n objects (k smaller than n) are put in order, none twice: ⁿPₖ = n × (n − 1) × … (k factors).'}[right]
    q = f"Which formula gives {sit}?"
    s = f"{why} Answer: <strong>{{L}}</strong>"
    return choice(q, s, 'Can a symbol repeat? Are all the objects used? Does the order matter?', 1, list(_COUNT3.values()),
                  _COUNT3[right], keep_order=True)


@practice_kind('K567')
def ct6_restricted(tier):
    return P6.co6_digits(tier)


# =====================================================================================================================
# 3p_combinations
# =====================================================================================================================

@practice_kind('K568')
def cm6_choose(tier):
    return P6.cb6_choose(I_ if tier == D_ else tier)


@practice_kind('K569')
def cm6_must_in(tier):
    return P6.cb6_must_in(tier)


@practice_kind('K570')
def cm6_pascal(tier):
    return P6.bt6_pascal(tier)


@practice_kind('K571')
def cm6_groups(tier):
    return P6.cb6_groups(tier) if random.random() < 0.5 else P6.cb6_at_least(tier)


_ORDER_SIT = (
    ('the number of ways to choose 3 pupils from a class to carry a table', 'comb'),
    ('the number of ways to choose a captain and a vice-captain from a team', 'perm'),
    ('the number of hands of 5 cards from a pack', 'comb'),
    ('the number of ways to award the first three places in a race', 'perm'),
    ('the number of ways to choose 6 numbers in a lottery', 'comb'),
    ('the number of 4-letter codes with no letter twice', 'perm'),
    ('the number of groups of 4 friends that can be chosen to go to a concert', 'comb'),
    ('the number of 3-digit PINs when digits may repeat', 'rep'),
)
_ORDER_TEXTS = {'perm': 'A permutation ⁿPₖ: the order matters', 'comb': 'A combination C(n, k): the order does not matter',
                'rep': 'nᵏ: the order matters and the choices can repeat'}


_ORDER_SIT_HIDDEN = (
    ('the number of ways 3 identical prizes can be given to 3 of 9 pupils', 'comb'),
    ('the number of ways 3 different prizes can be given to 3 of 9 pupils', 'perm'),
    ('the number of handshakes when 10 people each shake hands once with each other', 'comb'),
    ('the number of ways to answer 5 questions, each with the options A, B or C', 'rep'),
    ('the number of ways to choose 2 pupils to go to a meeting from a class of 25', 'comb'),
    ('the number of ways to fill the posts of chair and treasurer from 12 members', 'perm'),
)


@practice_kind('K572', concept=True)
def cm6_perm_or_comb(tier):
    sit, right = random.choice(_ORDER_SIT if tier == F_ else _ORDER_SIT_HIDDEN)
    why = {'perm': 'Swapping two of the chosen gives a different outcome, so the order matters.',
           'comb': 'Swapping two of the chosen gives the same group, so the order does not matter.',
           'rep': 'The order matters, and the same digit can be used again.'}[right]
    q = f"Which count gives {sit}?"
    s = f"{why} Answer: <strong>{{L}}</strong>"
    return choice(q, s, 'Swap two of the chosen objects: is it a different outcome?', 1, list(_ORDER_TEXTS.values()),
                  _ORDER_TEXTS[right], keep_order=True)


@practice_kind('K573')
def cm6_probability(tier):
    if random.random() < 0.5:
        n, w, k = random.choice((20, 25, 30, 40)), random.choice((5, 6, 8)), random.choice((3, 4))
        j = random.randint(2, min(k, w) - 1) if tier == D_ else 1
        what = (rf"A lottery has \({n}\) numbers, \({w}\) of them winning numbers. A ticket has \({k}\) different "
                rf"numbers. Find the probability that exactly \({j}\) of them {'is a winning number' if j == 1 else 'are winning numbers'}.")
    else:
        n, w, k = 52, 13, random.choice((3, 4, 5))
        j = 1 if tier == I_ else random.randint(2, 3)
        what = (rf"A hand of \({k}\) cards is dealt from a pack of \(52\) (\(13\) of them hearts). Find the probability that "
                rf"exactly \({j}\) of them "
                rf"{'is a heart' if j == 1 else 'are hearts'}.")
    v = F(C(w, j) * C(n - w, k - j), C(n, k))
    q = what + " Give an exact fraction."
    s = (rf"All hands: \({P6._binom(n, k)} = {C(n, k)}\). Hands with exactly \({j}\): \({P6._binom(w, j)}"
         rf"{P6._binom(n - w, k - j)} = {C(w, j) * C(n - w, k - j)}\). So the probability is \({frac_tex(v)}\).")
    record('m67_s63_comb_prob', n=n, w=w, k=k, j=j)
    return practice(q, s, 'Count the good hands (choose from each group) and divide by all the hands.', 3, frac_key(v),
                    atype='fraction', answer_slips=_slips((frac_key(F(C(w, j), C(n, k))), 'k67.hand_other_part_missed')))


# =====================================================================================================================
# 3p_probability_rules
# =====================================================================================================================

@practice_kind('K574')
def pr6_count(tier):
    return P6.pb6_equally_likely(tier)


@practice_kind('K575')
def pr6_frequency(tier):
    if tier == F_:
        n = random.choice((40, 50, 60, 80, 100, 120, 200))
        a = random.randint(n // 10, n // 2)
        what = random.choice(('a drawing pin lands point up', 'a spinner stops on red', 'a bus is late'))
        q = rf"In \({n}\) trials, {what} \({a}\) times. Find the relative frequency of this event."
        v = F(a, n)
        s = rf"Relative frequency \(= \dfrac{{\text{{number of times}}}}{{\text{{number of trials}}}} = \dfrac{{{a}}}{{{n}}} = {_dec(v)}\)."
        record('m67_s63_frequency', form='rel', n=n, a=a)
        slips = [(F(a, n - a), 'k67.relfreq_other_count')]
    else:
        p = random.choice((F(1, 4), F(1, 5), F(3, 10), F(2, 5), F(3, 20), F(1, 8)))
        n = random.choice((40, 80, 120, 200, 240, 400))
        if (n * p).denominator != 1:
            n = 40 * p.denominator
        q = (rf"The probability that a seed grows is \({_dec(p)}\). \({n}\) seeds are planted. How many are expected "
             rf"to grow?")
        v = n * p
        s = rf"Expected number \(= n\times p = {n}\times {_dec(p)} = {_dec(v)}\)."
        record('m67_s63_frequency', form='expected', n=n, p=frac_key(p), derived=('p',))
        slips = [(n * (1 - p), 'k67.expected_complement')]
    return _num(v, 'Relative frequency = times it happened ÷ trials; expected number = n × p.', 1, slips, q, s)


@practice_kind('K576')
def pr6_complement_or(tier):
    return P6.pb6_addition(tier)


def _venn_svg(a_only, both, b_only, neither, la='A', lb='B'):
    W, H = 300, 180
    out = [f'<rect x="4" y="4" width="{W - 8}" height="{H - 8}" rx="8" fill="#fff" stroke="#333"/>',
           f'<circle cx="115" cy="92" r="62" fill="none" stroke="#01696f" stroke-width="2"/>',
           f'<circle cx="185" cy="92" r="62" fill="none" stroke="#a13544" stroke-width="2"/>',
           f'<text x="60" y="24" font-size="14" font-weight="bold" fill="#01696f">{la}</text>',
           f'<text x="240" y="24" font-size="14" font-weight="bold" fill="#a13544" text-anchor="end">{lb}</text>']
    for x, y, v in ((88, 97, a_only), (150, 97, both), (212, 97, b_only), (268, 165, neither)):
        out.append(f'<text x="{x}" y="{y}" font-size="16" text-anchor="middle" fill="#333">{v}</text>')
    return ('<div style="text-align:center;margin:10px 0;"><svg width="300" height="180" viewBox="0 0 300 180" '
            'style="background:#f9f8f5;border-radius:8px;display:block;margin:0 auto;max-width:100%;" role="img" '
            f'aria-label="A Venn diagram: {a_only} in {la} only, {both} in both, {b_only} in {lb} only, {neither} in '
            f'neither">{"".join(out)}</svg></div>')


_VENN_ASK = {'both': 'both', 'a_only': 'A only', 'neither': 'neither', 'one': 'exactly one of them', 'either': 'A or B'}


@practice_kind('K577')
def pr6_venn(tier):
    a0, ab, b0, nn = random.randint(3, 15), random.randint(2, 10), random.randint(3, 15), random.randint(2, 12)
    N = a0 + ab + b0 + nn
    A, B = a0 + ab, b0 + ab
    (la, ga), (lb, gb), people = random.choice(((('Football', 'the football club'), ('Tennis', 'the tennis club'), 'pupils'),
                                                (('Choir', 'the choir'), ('Orchestra', 'the orchestra'), 'pupils'),
                                                (('French', 'the French class'), ('Spanish', 'the Spanish class'),
                                                 'students')))
    ask = random.choice(('both', 'a_only', 'neither', 'either')) if tier != D_ else random.choice(('neither', 'one'))
    words = {'both': f'is in both {ga} and {gb}', 'a_only': f'is in {ga} but not in {gb}',
             'neither': f'is in neither {ga} nor {gb}', 'one': f'is in exactly one of {ga} and {gb}',
             'either': f'is in {ga} or {gb} (or both)'}[ask]
    cnt = {'both': ab, 'a_only': a0, 'neither': nn, 'one': a0 + b0, 'either': a0 + ab + b0}[ask]
    v = F(cnt, N)
    if tier == F_:
        q = (rf"The Venn diagram shows the {N} {people} of a group: {la} is {ga} and {lb} is {gb}. One is chosen at random. "
             rf"Find the "
             rf"probability that it {words}.{_venn_svg(a0, ab, b0, nn, la, lb)}")
        record('m67_s63_venn', form='diagram', a0=a0, ab=ab, b0=b0, nn=nn, ask=ask)
    else:
        q = (rf"Of \({N}\) {people}, \({A}\) are in {ga}, \({B}\) are in {gb} and \({ab}\) are in both. One is chosen at "
             rf"random. Find the probability that it {words}.")
        record('m67_s63_venn', form='totals', N=N, A=A, B=B, ab=ab, ask=ask)
    s = (rf"Fill the Venn diagram from the middle: both \({ab}\), only {ga} \({a0}\), only {gb} \({b0}\), neither "
         rf"\({nn}\) (they add up to \({N}\)). The count wanted is \({cnt}\), so the probability is "
         rf"\(\dfrac{{{cnt}}}{{{N}}}{'' if v == F(cnt, N) and (v.numerator, v.denominator) == (cnt, N) else ' = ' + frac_tex(v)}\).")
    slips = []
    if ask == 'neither' and tier != F_:
        slips.append((F(N - A - B, N) if N - A - B > 0 else None, 'k67.venn_both_twice'))
    if ask == 'a_only':
        slips.append((F(A, N), 'k67.venn_only_includes_both'))
    if ask == 'either' and tier != F_:
        slips.append((F(A + B, N) if A + B <= N else None, 'k67.venn_both_twice'))
    if ask == 'one':
        slips.append((F(A + B, N) if A + B <= N else None, 'k67.venn_both_twice'))
    return practice(q, s, 'Start a Venn diagram in the middle (both), then the parts only in one set, then neither.', 2,
                    frac_key(v), atype='fraction', answer_slips=_slips(*[(frac_key(x), n) for x, n in slips if x]))


@practice_kind('K578')
def pr6_tree(tier):
    r, g = random.randint(3, 8), random.randint(2, 7)
    n = r + g
    repl = tier == F_
    # foundational: with replacement; intermediate: without; difficult: without, and two paths or the complement
    ask = random.choice(('two_red', 'one_each')) if tier != D_ else random.choice(('same', 'at_least_one'))
    if repl:
        pr = {'two_red': F(r * r, n * n), 'one_each': F(2 * r * g, n * n), 'same': F(r * r + g * g, n * n)}[ask]
    else:
        pr = {'two_red': F(r * (r - 1), n * (n - 1)), 'one_each': F(2 * r * g, n * (n - 1)),
              'same': F(r * (r - 1) + g * (g - 1), n * (n - 1)),
              'at_least_one': 1 - F(g * (g - 1), n * (n - 1))}[ask]
    words = {'two_red': 'both are red', 'one_each': 'one is red and one is green', 'same': 'both are the same colour',
             'at_least_one': 'at least one is red'}[ask]
    q = (rf"A bag holds \({r}\) red and \({g}\) green counters. Two are taken at random, "
         + ('the first put back before the second is taken' if repl else 'without putting the first back')
         + rf". Find the probability that {words}. Give an exact fraction.")
    m = n if repl else n - 1                        # the counters left for the second draw

    def fr_(a, b):
        return rf"\frac{{{a}}}{{{b}}}"
    rr = rf"{fr_(r, n)}\times{fr_(r if repl else r - 1, m)}"
    rg = rf"{fr_(r, n)}\times{fr_(g, m)}"
    gr = rf"{fr_(g, n)}\times{fr_(r, m)}"
    gg = rf"{fr_(g, n)}\times{fr_(g if repl else g - 1, m)}"
    paths = {'two_red': (rr, 'the red–red path'), 'one_each': (rf"{rg}+{gr}", 'the red–green and green–red paths'),
             'same': (rf"{rr}+{gg}", 'the red–red and green–green paths'),
             'at_least_one': (rf"1-{gg}", 'the green–green path, and take it from 1')}[ask]
    s = ((rf"Draw the tree; the first counter is put back, so the second draw is like the first. " if repl else
          rf"Draw the tree; the second draw has one counter fewer ({m} left, and one fewer of the colour taken). ")
         + (r"At least one red is everything except green–green. " if ask == 'at_least_one' else '')
         + rf"Multiply along {paths[1]}{' and add them' if '+' in paths[0] else ''}: \({paths[0]} = {frac_tex(pr)}\).")
    record('m67_s63_tree', r=r, g=g, repl=int(repl), ask=ask, derived=('repl',))
    slips = []
    if not repl:
        wr = {'two_red': F(r * r, n * n), 'one_each': F(2 * r * g, n * n), 'same': F(r * r + g * g, n * n),
              'at_least_one': 1 - F(g * g, n * n)}[ask]
        slips.append((wr, 'k67.tree_replacement'))
    if ask == 'one_each':
        slips.append((pr / 2, 'k67.tree_one_path'))
    if ask == 'at_least_one':
        slips.append((F(r * (r - 1), n * (n - 1)), 'k67.at_least_one_only_both'))
    return practice(q, s, 'Multiply along a path of the tree; add the paths that give the event.', 3, frac_key(pr),
                    atype='fraction', answer_slips=_slips(*[(frac_key(x), n) for x, n in slips if x != pr]))


@practice_kind('K579')
def pr6_at_least_one(tier):
    if tier == I_:
        p = random.choice((F(1, 10), F(1, 5), F(1, 4), F(3, 10), F(1, 2)))
        k = random.choice((2, 3, 4))
        thing, adj = random.choice((('light bulb', 'faulty'), ('pupil', 'absent'), ('flight', 'late')))
        v = 1 - (1 - p) ** k
        q = (rf"The probability that a {thing} is {adj} is \({_dec(p)}\), independently of the others. For \({k}\) "
             rf"{thing}s, find the probability that at least one is {adj}." + exact_note(v))
        s = (rf"At least one is the opposite of none: \(1-(1-{_dec(p)})^{{{k}}} = 1-{_dec(1 - p)}^{{{k}}} = "
             rf"{_dec(v)}\).")
        record('m67_s63_at_least_one', form='indep', p=frac_key(p), k=k, derived=('p',))
        slips = [(k * p if k * p <= 1 else None, 'k67.at_least_one_added'), (1 - p ** k, 'k67.complement_wrong_event')]
    else:
        r, g, k = random.randint(2, 5), random.randint(4, 8), random.choice((2, 3))
        n = r + g
        q = (rf"A box holds \({r}\) red and \({g}\) blue pens. \({k}\) pens are taken at random, without putting any back. "
             rf"Find the probability that at least one is red. Give an exact fraction.")
        none = F(C(g, k), C(n, k))
        v = 1 - none
        s = (rf"None red means all \({k}\) blue: \(\dfrac{{{P6._binom(g, k)}}}{{{P6._binom(n, k)}}} = {frac_tex(none)}\) "
             rf"(or multiply \(\frac{{{g}}}{{{n}}}\times\frac{{{g - 1}}}{{{n - 1}}}\dots\)). So "
             rf"\(P(\text{{at least one red}}) = 1-{frac_tex(none)} = {frac_tex(v)}\).")
        record('m67_s63_at_least_one', form='draw', r=r, g=g, k=k)
        slips = [(1 - F(g, n) ** k, 'k67.tree_replacement')]
    return practice(q, s, 'P(at least one) = 1 − P(none).', 2, _num_key(v), atype='fraction',
                    answer_slips=_slips(*[(_num_key(F(x)), n) for x, n in slips if x is not None and F(x) != v]))


_METHOD_SIT = (
    ('Two dice are thrown. Find the probability that the total is 9.', 'count'),
    ('In a class, 18 pupils play football, 12 play tennis and 5 play both. Find the probability that a pupil plays '
     'neither.', 'venn'),
    ('A bag has 4 red and 6 blue beads. Two are taken one after the other. Find the probability that they have different '
     'colours.', 'tree'),
    ('A coin is tossed 8 times. Find the probability of at least one head.', 'complement'),
    ('A letter is chosen at random from the word PROBABILITY. Find the probability that it is a B.', 'count'),
    ('Of 30 guests, 20 drink coffee, 14 drink tea and 6 drink both. Find the probability that a guest drinks only tea.',
     'venn'),
    ('It rains on a day with probability 0.3; if it rains, the bus is late with probability 0.4, otherwise 0.1. Find '
     'the probability that the bus is late.', 'tree'),
    ('A machine makes 5 parts, each faulty with probability 0.02. Find the probability that at least one is faulty.',
     'complement'),
)
_METHOD_TEXTS = {'count': 'Count equally likely outcomes', 'venn': 'A Venn diagram of the two groups',
                 'tree': 'A tree diagram of the two stages', 'complement': '1 − P(none): the complement'}


# the key words are missing: the situation itself tells the method
_METHOD_SIT_HIDDEN = (
    ('A card is taken from a pack of 52. Find the probability that it is a heart or a king.', 'venn'),
    ('Two cards are taken from a pack, one after the other. Find the probability that the second is an ace.', 'tree'),
    ('A die is thrown 5 times. Find the probability that a six comes up at some point.', 'complement'),
    ('A code of two digits from 0 to 9 is chosen at random. Find the probability that its digits add up to 10.',
     'count'),
    ('Of 40 pupils, 25 study French, 18 study Spanish and 7 study neither. Find the probability that a pupil studies '
     'both.', 'venn'),
    ('A machine works on a day with probability 0.9, and a second machine fixes the faults half of the time. Find the '
     'probability that a day is lost.', 'tree'),
)


@practice_kind('K580', concept=True)
def pr6_method(tier):
    sit, right = random.choice(_METHOD_SIT if tier == F_ else _METHOD_SIT_HIDDEN)
    why = {'count': 'All the outcomes are equally likely and easy to list: count them.',
           'venn': 'Two overlapping groups with a "both": a Venn diagram, filled from the middle.',
           'tree': 'Two stages, the second depending on the first: a tree diagram.',
           'complement': '"At least one" over several trials: 1 − P(none) is one calculation.'}[right]
    q = f"Which method fits this question best? <em>{sit}</em>"
    s = f"{why} Answer: <strong>{{L}}</strong>"
    return choice(q, s, 'Look for the key words: both/neither, then/after, at least one, equally likely.', 1,
                  list(_METHOD_TEXTS.values()), _METHOD_TEXTS[right], keep_order=True)


# =====================================================================================================================
# 3p_conditional_probability
# =====================================================================================================================

@practice_kind('K581')
def cp6_given(tier):
    return P6.pb6_conditional(tier)


@mcq_kind('K582')
def cp6_independent(tier):
    return P6.pb6_independent(tier)


@practice_kind('K583')
def cp6_total(tier):
    return P6.pb6_total(tier)


@practice_kind('K584')
def cp6_bayes(tier):
    return P6.pb6_bayes(tier)


_TEST_WORDS = {'sens': 'the sensitivity of the test (the probability that an ill person tests positive)',
               'spec': 'the specificity of the test (the probability that a person who is not ill tests negative)',
               'acc': 'the accuracy of the test (the probability that a result is right)',
               'ppv': 'the probability that a person who tests positive is ill'}


@practice_kind('K585')
def cp6_test(tier):
    while True:
        tp, fn, fp, tn = random.randint(20, 90), random.randint(2, 15), random.randint(5, 40), random.randint(100, 400)
        if len({tp, fn, fp, tn}) == 4:
            break
    # intermediate: a rate of the test (the row is the whole); difficult: P(ill | positive), the column is the whole
    ask = random.choice(('sens', 'spec', 'acc')) if tier == I_ else 'ppv'
    N = tp + fn + fp + tn
    rows = [['', 'positive', 'negative', 'total'], ['ill', str(tp), str(fn), str(tp + fn)],
            ['not ill', str(fp), str(tn), str(fp + tn)], ['total', str(tp + fp), str(fn + tn), str(N)]]
    v = {'sens': F(tp, tp + fn), 'spec': F(tn, tn + fp), 'acc': F(tp + tn, N), 'ppv': F(tp, tp + fp)}[ask]
    how = {'sens': rf"only the ill people count: \(\dfrac{{{tp}}}{{{tp + fn}}}\)",
           'spec': rf"only the people who are not ill count: \(\dfrac{{{tn}}}{{{tn + fp}}}\)",
           'acc': rf"the right results are the ill positives and the well negatives: \(\dfrac{{{tp}+{tn}}}{{{N}}}\)",
           'ppv': rf"only the positive results count: \(\dfrac{{{tp}}}{{{tp + fp}}}\)"}[ask]
    q = f"A test for an illness gave these results. Find {_TEST_WORDS[ask]}. Give an exact fraction.{table_html(rows)}"
    s = rf"Use the right cells of the table: {how} \(= {frac_tex(v)}\)."
    record('m67_s63_test', tp=tp, fn=fn, fp=fp, tn=tn, ask=ask)
    slips = {'sens': [(F(tp, tp + fp), 'k67.test_given_swapped')], 'ppv': [(F(tp, tp + fn), 'k67.test_given_swapped')],
             'spec': [(F(tn, tn + fn), 'k67.test_given_swapped')], 'acc': [(F(tp, N), 'k67.test_accuracy_half')]}[ask]
    return practice(q, s, 'The words after "given" or "of those who" say which row or column is the whole.', 2,
                    frac_key(v), atype='fraction', answer_slips=_slips(*[(frac_key(x), n) for x, n in slips if x != v]))


_COND_SIT = (
    ('In a table of 200 pupils by year and by sport, find the probability that a pupil plays rugby given that the pupil '
     'is in S6.', 'given'),
    ('P(A) = 0.4, P(B) = 0.5 and P(A ∩ B) = 0.2. Decide whether A and B are independent.', 'indep'),
    ('A factory has two machines; each has its own rate of faulty parts. Find the probability that a part is faulty.',
     'tree'),
    ('A part is faulty. Find the probability that machine M made it.', 'bayes'),
    ('A person tests positive. Find the probability that the person is ill, from the test\'s rates.', 'bayes'),
    ('Two dice are thrown and the total is 8. Find the probability that one of them shows a 6.', 'given'),
    ('It snows with probability 0.2; the train is late with probability 0.7 if it snows and 0.1 if not. Find the '
     'probability that the train is late.', 'tree'),
    ('Is passing the test independent of the class, from the counts in a two-way table?', 'indep'),
)
_COND_TEXTS = {'given': 'Restrict to the condition: P(A | B) = n(A and B) / n(B)',
               'indep': 'Compare P(A ∩ B) with P(A) × P(B)',
               'tree': 'A tree: multiply along each path, add the paths',
               'bayes': 'Bayes: the path to the result ÷ all the paths to it'}


# no "given", "independent" or "faulty": the story says which method
_COND_SIT_HIDDEN = (
    ('Among the pupils who walk to school, find the proportion who live less than 2 km away, from a two-way table.',
     'given'),
    ('A shop finds that customers who buy bread buy milk just as often as other customers. Check this with the '
     'probabilities.', 'indep'),
    ('Every morning a bus is late with a probability that depends on the weather. Find the chance that it is late '
     'tomorrow.', 'tree'),
    ('A pupil arrives late. Find the probability that it rained, from the rain and lateness rates.', 'bayes'),
    ('Of the cars that failed a check, find the share that are more than 10 years old, from a table of counts.',
     'given'),
    ('An alarm went off. Find the probability that there really was a fire, from how often it fires falsely.',
     'bayes'),
)


@practice_kind('K586', concept=True)
def cp6_method(tier):
    sit, right = random.choice(_COND_SIT if tier == F_ else _COND_SIT_HIDDEN)
    why = {'given': 'A condition is given: only the outcomes in it count.',
           'indep': 'Independence is checked with the product rule.',
           'tree': 'Two stages, the second depending on the first: total probability from a tree.',
           'bayes': 'The result of the second stage is known and the first stage is asked: Bayes.'}[right]
    q = f"Which method fits this question best? <em>{sit}</em>"
    s = f"{why} Answer: <strong>{{L}}</strong>"
    return choice(q, s, 'Ask what is known and what is asked: a condition, a product check, two stages, or the stage '
                  'reversed.', 1, list(_COND_TEXTS.values()), _COND_TEXTS[right], keep_order=True)


@practice_kind('K587')
def cp6_and_independent(tier):
    pa, pb = F(random.randint(1, 9), 10), F(random.randint(1, 9), 10)
    a, b = random.choice((('it rains on Monday', 'the bus is late on Friday'), ('a die shows a six', 'a coin shows heads'),
                          ('Ana passes her test', 'Ben passes his test')))
    q = (rf"\(A\): {a}; \(B\): {b}. They are independent, with \(P(A) = {_dec(pa)}\) and \(P(B) = {_dec(pb)}\). Find "
         rf"\(P(A\text{{ and }}B)\).")
    v = pa * pb
    s = rf"For independent events, \(P(A\cap B) = P(A)\times P(B)\) \(= {_dec(pa)}\times {_dec(pb)} = {_dec(v)}\)."
    record('m67_s63_and_indep', pa=frac_key(pa), pb=frac_key(pb))
    return _num(v, 'Independent: multiply the probabilities.', 1,
                [(pa + pb if pa + pb <= 1 else None, 'k67.and_added')], q, s)


# =====================================================================================================================
# 3p_random_variables
# =====================================================================================================================

@practice_kind('K588')
def rq6_distribution(tier):
    return P6.rv6_missing(tier)


def _k_tex(m):
    return 'k' if m == 1 else f'{m}k'


@practice_kind('K589')
def rq6_unknown(tier):
    xs = sorted(random.sample(range(0, 6), 4))
    if tier == F_:
        ms = [random.randint(1, 4) for _ in xs]
        cells = [_k_tex(m) for m in ms]
        kv = F(1, sum(ms))
        table = table_html([['x'] + [str(x) for x in xs], ['P(X = x)'] + ['\\(' + c + '\\)' for c in cells]])
        q = f"The table gives the distribution of \\(X\\). Find \\(k\\).{table}"
        s = rf"The probabilities add up to 1: \({sum(ms)}k = 1\), so \(k = {frac_tex(kv)}\)."
        record('m67_s63_unknown', form='k', cells=','.join(cells), **{f'x{i}': x for i, x in enumerate(xs)})
        return _num(kv, 'The probabilities of a distribution add up to 1.', 1, [(F(1, len(xs)), 'k67.k_equal_shares')], q, s)
    while True:
        known = [F(random.randint(1, 4), 10), F(random.randint(1, 4), 10)]
        m1, m2 = 1, random.choice((2, 3))
        kv = (1 - sum(known)) / (m1 + m2)
        pos = _shuffled(range(4))
        # the difficult tier asks P(X ≥ xs[2]): one of the k-cells is among the last two, so k is needed
        if kv > 0 and (kv * 100).denominator == 1 and (tier != D_ or max(pos[2], pos[3]) >= 2):
            break
    cells = [None] * 4
    cells[pos[0]], cells[pos[1]] = _dec(known[0]), _dec(known[1])
    cells[pos[2]], cells[pos[3]] = _k_tex(m1), _k_tex(m2)
    probs = [None] * 4
    probs[pos[0]], probs[pos[1]], probs[pos[2]], probs[pos[3]] = known[0], known[1], m1 * kv, m2 * kv
    table = table_html([['x'] + [str(x) for x in xs], ['P(X = x)'] + [f'\\({c}\\)' for c in cells]])
    rec = {'cells': ','.join(cells), **{f'x{i}': x for i, x in enumerate(xs)}}
    if tier == I_:
        q = f"The table gives the distribution of \\(X\\). Find \\(k\\).{table}"
        s = (rf"The probabilities add up to 1: \({_dec(known[0])}+{_dec(known[1])}+{m1 + m2}k = 1\), so "
             rf"\({m1 + m2}k = {_dec(1 - sum(known))}\) and \(k = {_dec(kv)}\).")
        record('m67_s63_unknown', form='k', **rec)
        return _num(kv, 'The probabilities add up to 1: solve for k.', 2,
                    [(1 - sum(known), 'k67.k_coefficients_missed')], q, s)
    t = xs[2]
    v = sum(p for x, p in zip(xs, probs) if x >= t)
    q = f"The table gives the distribution of \\(X\\). Find \\(P(X\\geq {t})\\) (find \\(k\\) first).{table}"
    s = (rf"\({_dec(known[0])}+{_dec(known[1])}+{m1 + m2}k = 1\) gives \(k = {_dec(kv)}\). Then add the probabilities of "
         rf"the values from \({t}\) on: \(P(X\geq {t}) = {_dec(v)}\).")
    record('m67_s63_unknown', form='at_least', t=t, **rec)
    strict = sum(p for x, p in zip(xs, probs) if x > t)
    return _num(v, 'Find k first, then add the probabilities of the values asked for.', 3,
                [(strict, 'k67.inequality_strict')], q, s)


@practice_kind('K590')
def rq6_expectation(tier):
    return P6.rv6_expectation(tier)


@practice_kind('K591')
def rq6_fair(tier):
    return P6.rv6_fair_game(tier)


def _moments(xs, ps):
    ex = sum(x * p for x, p in zip(xs, ps))
    ex2 = sum(x * x * p for x, p in zip(xs, ps))
    return ex, ex2 - ex * ex


@practice_kind('K592')
def rq6_sd(tier):
    xs, ps = P6._dist(random.choice((3, 4)) if tier == I_ else random.choice((4, 5)), lo=random.choice((0, 1)))
    ex, var = _moments(xs, ps)
    sd = math.sqrt(var)
    q = (f"The table gives the distribution of \\(X\\). Find the standard deviation \\(\\sigma(X)\\), to 3 significant "
         f"figures.{P6._dist_table(xs, ps)}")
    s = (rf"With the GDC (one-variable statistics, the values with the probabilities as frequencies), or by hand: "
         rf"\(E(X) = {_dec(ex)}\), \(\mathrm{{Var}}(X) = E(X^2)-E(X)^2 = {_dec(var)}\), so \(\sigma(X) = "
         rf"\sqrt{{{_dec(var)}}}\approx {sig3(sd)}\).")
    rec = {f'x{i}': x_ for i, x_ in enumerate(xs)}
    rec.update({f'p{i}': _num_key(p) for i, p in enumerate(ps)})
    record('m67_s63_sd', **rec)
    ex2 = var + ex * ex
    return _gdc(sd, 'σ(X) is the square root of the variance E(X²) − E(X)².', 2,
                [(var, 'k67.sd_is_variance'), (math.sqrt(ex2), 'k67.sd_mean_square')], q, s)


def _game():
    prizes = sorted(random.sample((0, 1, 2, 3, 5, 8, 10, 20), 3))
    while True:
        a, b = random.randint(1, 15), random.randint(1, 15)
        if a + b < 20:
            return prizes, [F(20 - a - b, 20), F(a, 20), F(b, 20)]


_COMPARE = ('Game 1', 'Game 2', 'They are the same')


@mcq_kind('K593')
def rq6_compare(tier):
    while True:
        (xa, pa), (xb, pb) = _game(), _game()
        ea, va = _moments(xa, pa)
        eb, vb = _moments(xb, pb)
        if ea != eb and va != vb and (ea > eb) == (va > vb):
            break
    ask = random.choice(('better', 'safer'))
    hi = 'Game 1' if ea > eb else 'Game 2'
    lo = 'Game 2' if hi == 'Game 1' else 'Game 1'
    right = hi if ask == 'better' else lo
    notes = {lo: 'k67.compare_spread_for_mean'} if ask == 'better' else {hi: 'k67.compare_mean_for_spread'}
    o, letter = _fixed_options(list(_COMPARE), right, notes)
    rows = lambda xs, ps: table_html([['prize (€)'] + [str(x) for x in xs], ['probability'] + [_dec(p) for p in ps]])  # noqa: E731
    words = 'gives the larger prize on average' if ask == 'better' else 'is safer (its prize varies less)'
    q = f"Two games have these prize distributions. Which game {words}?<p>Game 1:</p>{rows(xa, pa)}<p>Game 2:</p>{rows(xb, pb)}"
    s = (rf"With \(X_1\) and \(X_2\) the prizes of games 1 and 2: \(E(X_1) = {_dec(ea)}\), \(\sigma(X_1)\approx {sig3(math.sqrt(va))}\); \(E(X_2) = {_dec(eb)}\), "
         rf"\(\sigma(X_2)\approx {sig3(math.sqrt(vb))}\). "
         + ('On average: compare the expected values' if ask == 'better' else 'Safer: compare the standard deviations')
         + f": {right}. Answer: <strong>{letter}</strong>")
    rec = {f'a{i}': x for i, x in enumerate(xa)}
    rec.update({f'b{i}': x for i, x in enumerate(xb)})
    rec.update({f'pa{i}': _num_key(p) for i, p in enumerate(pa)})
    rec.update({f'pb{i}': _num_key(p) for i, p in enumerate(pb)})
    record('m67_s63_compare', ask=ask, **rec)
    return q, s, 'On average: the expected value E(X). Safer: the smaller standard deviation σ.', 2, o, letter


# =====================================================================================================================
# 3p_binomial
# =====================================================================================================================

@practice_kind('K594')
def bi6_formula(tier):
    return P6.bn6_exact(tier)


@practice_kind('K595')
def bi6_cumulative(tier):
    return P6.bn6_cumulative(tier)


@practice_kind('K596')
def bi6_trials(tier):
    # the 5P kind solves with ln; S6 3P has no logarithms, so the solution uses a GDC table of 1 − (1 − p)ⁿ
    while True:
        p = random.choice((F(1, 10), F(1, 20), F(1, 6), F(1, 4), F(3, 100), F(1, 5), F(2, 25)))
        c = random.choice((F(9, 10), F(95, 100), F(99, 100), F(3, 4)))
        n = math.ceil(math.log(1 - float(c)) / math.log(1 - float(p)))
        if 1 - (1 - p) ** n >= c and 1 - (1 - p) ** (n - 1) < c:
            break
    pt = P6._p_tex
    q = (rf"Each trial succeeds with probability \({pt(p)}\). Find the smallest number \(n\) of trials such that the "
         rf"probability of at least one success is at least \({_dec(c)}\).")
    below, above = 1 - (1 - p) ** (n - 1), 1 - (1 - p) ** n
    s = (rf"\(P(\text{{at least one}}) = 1-(1-{pt(p)})^n\). A GDC table of this for \(n = 1, 2, 3, \dots\) gives "
         rf"\(n = {n - 1}\): \(\approx {sig3(below)}\), below \({_dec(c)}\); \(n = {n}\): \(\approx {sig3(above)}\), at least "
         rf"\({_dec(c)}\). So \(n = {n}\).")
    record('m67_s6_at_least_one', p=frac_key(p), c=_num_key(c), derived=('p',))
    return _num(n, 'P(at least one) = 1 − (1 − p)ⁿ: make a table of it on the GDC and find the first n that reaches the '
                'target.', 3, [(n - 1, 'k67.at_least_round_down')], q, s)


@practice_kind('K597')
def bi6_mean_sd(tier):
    n = random.choice((10, 12, 15, 20, 25, 30, 40, 50))
    p = random.choice((F(1, 2), F(1, 4), F(1, 5), F(3, 10), F(2, 5), F(1, 10), F(3, 5)))
    ask = 'mean' if tier == F_ else 'sd'
    if ask == 'mean':
        v = float(n * p)
        q = rf"\(X\sim B({n},\,{_dec(p)})\). Find \(E(X)\)."
        s = rf"\(E(X) = np = {n}\times {_dec(p)} = {_dec(n * p)}\)."
        slips = [(float(n * (1 - p)), 'k67.binom_mean_q')]
    else:
        var = n * p * (1 - p)
        v = math.sqrt(var)
        q = rf"\(X\sim B({n},\,{_dec(p)})\). Find the standard deviation \(\sigma(X)\), to 3 significant figures."
        s = (rf"\(\sigma(X) = \sqrt{{np(1-p)}}\) \(= \sqrt{{{n}\times {_dec(p)}\times {_dec(1 - p)}}}\) \(= \sqrt{{{_dec(var)}}}"
             rf"\approx {sig3(v)}\).")
        slips = [(float(var), 'k67.sd_is_variance')]
    record('m67_s63_mean_sd', ask=ask, n=n, p=frac_key(p), derived=('p',))
    return _gdc(v, 'For X ~ B(n, p): E(X) = np and σ(X) = √(np(1 − p)).', 1, slips, q, s, fmt='e.g. 3.46')


_SAMPLE_SIT = (
    ('A fair die is thrown 20 times; X is the number of sixes.', 'yes'),
    ('10 pupils are chosen from a school of 1,200, of whom 30% walk to school; X is the number who walk.', 'approx'),
    ('5 pupils are chosen from a class of 12, of whom 4 wear glasses; X is the number with glasses.', 'no_small'),
    ('A coin is tossed until it shows heads; X is the number of tosses.', 'no_fixed'),
    ('A pupil guesses all 15 answers of a multiple-choice test with 4 options; X is the number right.', 'yes'),
    ('20 bulbs are tested from a batch of 50,000, of which 2% are faulty; X is the number of faulty bulbs.', 'approx'),
    ('3 cards are dealt from a pack of 52; X is the number of aces.', 'no_small'),
    ('Calls arrive at a help desk during an hour; X is the number of calls.', 'no_fixed'),
)
_SAMPLE_TEXTS = {'yes': 'Binomial: a fixed number of independent trials with the same p',
                 'approx': 'Close to binomial: a small sample from a large population',
                 'no_small': 'Not binomial: the sample is a large part of a small population',
                 'no_fixed': 'Not binomial: there is no fixed number of trials'}


@practice_kind('K598', concept=True)
def bi6_sampling(tier):
    sit, right = random.choice(_SAMPLE_SIT)
    why = {'yes': 'The trials are independent and p stays the same.',
           'approx': 'Taking one out hardly changes p in a large population, so B(n, p) is a good model.',
           'no_small': 'Each draw changes the proportion left a lot, so the trials are not independent.',
           'no_fixed': 'The number of trials is not fixed in advance.'}[right]
    q = f"Is a binomial model right here? <em>{sit}</em>"
    s = f"{why} Answer: <strong>{{L}}</strong>"
    return choice(q, s, 'Check: a fixed n, independent trials, the same p. Sampling without replacement is close to '
                  'binomial only from a large population.', 1, list(_SAMPLE_TEXTS.values()), _SAMPLE_TEXTS[right],
                  keep_order=True)


@practice_kind('K599')
def bi6_grid(tier):
    a, b = random.randint(2, 6), random.randint(2, 5)
    if tier == I_:
        # through a given point: the routes to it times the routes from it
        p, r = random.randint(1, a - 1), random.randint(1, b - 1)
        v = C(p + r, p) * C(a - p + b - r, a - p)
        q = (rf"On a grid you may only move right or up, one square at a time. How many shortest routes go from "
             rf"\((0,\,0)\) to \(({a},\,{b})\) through the point \(({p},\,{r})\)?")
        s = (rf"Routes to \(({p},\,{r})\): \({P6._binom(p + r, p)} = {C(p + r, p)}\). Routes from there to \(({a},\,{b})\): "
             rf"\({a - p}\) steps right and \({b - r}\) up, \({P6._binom(a - p + b - r, a - p)} = {C(a - p + b - r, a - p)}\). "
             rf"Each first part goes with each second part: \({C(p + r, p)}\times {C(a - p + b - r, a - p)} = {v}\).")
        record('m67_s63_grid', a=a, b=b, p=p, r=r)
        return _num(v, 'Count the routes to the point and from the point, then multiply.', 3,
                    [(C(p + r, p) + C(a - p + b - r, a - p), 'k67.grid_via_added'), (C(a + b, a), 'k67.grid_via_ignored')],
                    q, s)
    q = (rf"On a grid you may only move right or up, one square at a time. How many shortest routes go from \((0,\,0)\) to "
         rf"\(({a},\,{b})\)?")
    v = C(a + b, a)
    s = (rf"Every shortest route has \({a + b}\) steps, \({a}\) of them to the right; choose which: "
         rf"\({P6._binom(a + b, a)} = {v}\).")
    record('m67_s63_grid', a=a, b=b)
    return _num(v, 'A route is a list of steps R and U: choose the places of the R steps.', 2,
                [(2 ** (a + b), 'k67.grid_all_paths'), (a * b, 'k67.grid_product')], q, s)


@practice_kind('K600')
def bi6_sample_probability(tier):
    p = random.choice((F(1, 5), F(1, 4), F(3, 10), F(2, 5), F(3, 20), F(1, 10)))
    n = random.choice((8, 10, 12, 15, 20))
    k = max(1, min(n - 1, round(float(n * p)) + random.randint(-1, 1)))
    ask = 'ge' if tier == D_ else random.choice(('eq', 'le'))
    pop = random.choice((('a large town', 'own a dog', 'people'), ('a large school', 'cycle to school', 'pupils'),
                         ('a big batch of seeds', 'do not grow', 'seeds')))
    sign = {'eq': '=', 'le': r'\leq', 'ge': r'\geq'}[ask]
    q = (rf"In {pop[0]}, \({_dec(p * 100)}\%\) of the {pop[2]} {pop[1]}. A random sample of \({n}\) {pop[2]} is taken; "
         rf"\(X\) is the number in the sample that {pop[1]}. Using a binomial model, find \(P(X {sign} {k})\), to 3 "
         rf"significant figures.")
    pmf = [C(n, j) * float(p) ** j * float(1 - p) ** (n - j) for j in range(n + 1)]
    v = {'eq': pmf[k], 'le': sum(pmf[:k + 1]), 'ge': sum(pmf[k:])}[ask]
    s = (rf"\(X\sim B({n},\,{_dec(p)})\) (a small sample from a large group). With the GDC: "
         + {'eq': 'binomial pdf', 'le': 'binomial cdf', 'ge': r'\(1-P(X\leq ' + str(k - 1) + r')\)'}[ask]
         + rf", \(P(X {sign} {k})\approx {sig3(v)}\).")
    record('m67_s63_sample_prob', ask=ask, n=n, pct=_num_key(p * 100), k=k)
    slips = []
    if ask == 'le':
        slips.append((pmf[k], 'k67.binom_cdf_point'))
    if ask == 'ge':
        slips.append((1 - sum(pmf[:k + 1]), 'k67.binom_at_least_off_by_one'))
    return _gdc(v, 'X ~ B(n, p); use binomial pdf for =, cdf for ≤, and 1 − P(X ≤ k − 1) for ≥.', 2, slips, q, s)


# =====================================================================================================================
# 3p_models_overview (the table classifier is shared with K527 in 3p_linear_inverse_exponential)
# =====================================================================================================================

MODEL_TEXTS = {'lin': 'Linear: equal differences', 'quad': 'Quadratic: equal second differences',
               'exp': 'Exponential: equal ratios', 'inv': 'Inverse proportion: equal products x·y',
               'per': 'Periodic: a repeating pattern'}


def model_table(kind):
    """(xs, ys) of a small exact table of one model."""
    if kind == 'lin':
        a, d = random.randint(-5, 10), random.choice((2, 3, 4, 5, -2, -3))
        xs = list(range(0, 5))
        return xs, [a + d * x for x in xs]
    if kind == 'quad':
        a, c = random.choice((1, 2, -1)), random.randint(-4, 6)
        b = random.randint(-3, 3)
        xs = list(range(0, 5))
        return xs, [a * x * x + b * x + c for x in xs]
    if kind == 'exp':
        a, r = random.choice((1, 2, 3, 5)), random.choice((2, 3))
        xs = list(range(0, 5))
        return xs, [a * r ** x for x in xs]
    if kind == 'inv':
        k = random.choice((60, 120, 240))
        xs = [1, 2, 3, 4, 5]
        return xs, [k // x for x in xs]
    pat = random.choice(([2, 5, 2, -1], [3, 6, 3, 0], [1, 4, 1, -2], [4, 4, 1, 1]))
    xs = list(range(0, 8))
    return xs, [pat[x % 4] for x in xs]


def _model_mcq(tier, pool, note_key, want=None):
    kind = random.choice(want or pool)
    xs, ys = model_table(kind)
    right = MODEL_TEXTS[kind]
    notes = {MODEL_TEXTS['quad']: 'k67.model_ratios'} if kind == 'exp' and 'quad' in pool else {}
    o, letter = _fixed_options([MODEL_TEXTS[k] for k in pool], right, notes)
    return kind, xs, ys, o, letter


def _model_solution(kind, xs, ys):
    if kind == 'lin':
        return rf"The differences are all \({ys[1] - ys[0]}\): linear."
    if kind == 'quad':
        d = [b - a for a, b in zip(ys, ys[1:])]
        return rf"The differences \({', '.join(map(str, d))}\) change by \({d[1] - d[0]}\) each time: quadratic."
    if kind == 'exp':
        return rf"Each value is \({ys[1] // ys[0]}\) times the one before: equal ratios, exponential."
    if kind == 'inv':
        return rf"\(x\cdot y = {xs[0] * ys[0]}\) every time: inverse proportion."
    return r"The values repeat every \(4\) steps: periodic."


@mcq_kind('K601')
def mo6_table(tier):
    pool = ['lin', 'quad', 'exp', 'per']
    kind, xs, ys, o, letter = _model_mcq(tier, pool, 'k67.model_ratios',
                                         want=('lin', 'exp') if tier == F_ else ('quad', 'per'))
    rows = [['\\(x\\)'] + [f'\\({x}\\)' for x in xs], ['\\(y\\)'] + [f'\\({y}\\)' for y in ys]]
    q = f"Which model fits this table?{table_html(rows)}"
    s = f"{_model_solution(kind, xs, ys)} Answer: <strong>{letter}</strong>"
    record('m67_s63_model_table', xs=','.join(map(str, xs)), ys=','.join(map(str, ys)))
    return q, s, 'Look at the differences, the second differences, the ratios and any repeat.', 1, o, letter


@mcq_kind('K602')
def mo6_graph(tier):
    from generators.eursc.maths67_kinds_s6_tools import graph_svg
    pool = ['lin', 'quad', 'exp', 'per']
    while True:
        kind, xs, ys, o, letter = _model_mcq(tier, pool, 'k67.model_ratios',
                                             want=('lin', 'exp') if tier == F_ else ('quad', 'per'))
        if all(-6 <= y <= 18 for y in ys):
            break
    lo, hi = min(min(ys) - 1, -1), max(ys) + 2
    lo, hi = lo - lo % 2, hi + hi % 2
    svg = graph_svg([], -1, max(xs) + 1, lo, hi, y_step=2, dots=[(x, y, True) for x, y in zip(xs, ys)],
                    aria='Data points drawn on a grid')
    q = f"The points of a data set are drawn. Which model fits them?{svg}"
    s = f"Read the points: \\(y = {', '.join(map(str, ys))}\\). {_model_solution(kind, xs, ys)} Answer: <strong>{letter}</strong>"
    record('m67_s63_model_table', xs=','.join(map(str, xs)), ys=','.join(map(str, ys)))
    return q, s, 'Read the points, then look at the differences, the ratios and any repeat.', 1, o, letter


def _reg(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    m = sxy / sxx
    return m, my - m * mx


@practice_kind('K603')
def mo6_gdc_fit(tier):
    form = 'lin' if tier == I_ else 'exp'           # difficult: the exponential regression
    xs = [1, 2, 3, 4, 5]
    if form == 'lin':
        a, b = random.choice((1.5, 2.4, -1.8, 3.2, 0.7)), random.choice((4, 10, 2.5, 12, 6))
        ys = [round(a * x + b + random.choice((-0.3, -0.2, -0.1, 0.1, 0.2, 0.3)), 1) for x in xs]
        m, c = _reg(xs, ys)
        ask = random.choice(('a', 'b'))
        v = m if ask == 'a' else c
        q = (rf"Fit the linear model \(y = ax+b\) to this table with the GDC (linear regression). Find \({ask}\), to 3 "
             rf"significant figures.")
        other = c if ask == 'a' else m
        s = rf"LinReg on the GDC gives \(a\approx {sig3(m)}\) and \(b\approx {sig3(c)}\), so \({ask}\approx {sig3(v)}\)."
    else:
        a, b = random.choice((2, 5, 10, 50)), random.choice((1.3, 1.5, 0.8, 1.2, 2))
        ys = [round(a * b ** x * random.choice((0.97, 0.98, 1.02, 1.03)), 1) for x in xs]
        m, c = _reg(xs, [math.log(y) for y in ys])
        A, B = math.exp(c), math.exp(m)
        ask = random.choice(('a', 'b'))
        v = A if ask == 'a' else B
        other = B if ask == 'a' else A
        q = (rf"Fit the exponential model \(y = a\cdot b^x\) to this table with the GDC (exponential regression). Find "
             rf"\({ask}\), to 3 significant figures.")
        s = rf"ExpReg on the GDC gives \(a\approx {sig3(A)}\) and \(b\approx {sig3(B)}\), so \({ask}\approx {sig3(v)}\)."
    rows = [['\\(x\\)'] + [f'\\({x}\\)' for x in xs], ['\\(y\\)'] + [f'\\({_dec(F(str(y)))}\\)' for y in ys]]
    q += table_html(rows)
    record('m67_s63_gdc_fit', form=form, ask=ask, ys=','.join(str(y) for y in ys))
    return _gdc(v, 'Enter the table in the GDC lists and run the regression of the model asked for.', 2,
                [(other, 'k67.fit_a_b_swapped')], q, s, fmt='e.g. 2.37')


_CONTEXTS = (
    ('lin', r'A taxi ride costs \(C = {p0}+{p1}d\) euros for \(d\) km.', 'cost', 'euros', 'km', 'd',
     ('3.5', '4', '2.8'), ('1.2', '0.9', '1.5')),
    ('lin', r'A candle is \(h = {p0}-{p1}t\) cm tall \(t\) hours after it is lit.', 'height', 'cm', 'hour', 't',
     ('20', '25', '18'), ('1.5', '2', '0.8')),
    ('exp', r'A colony has \(N = {p0}\times {p1}^t\) bacteria \(t\) hours after the start.', 'number of bacteria', '',
     'hour', 't', ('500', '200', '1000'), ('1.05', '1.2', '1.08')),
    ('exp', r'A car is worth \(V = {p0}\times {p1}^t\) euros \(t\) years after it is bought.', 'value', 'euros', 'year',
     't', ('20000', '15000', '30000'), ('0.85', '0.9', '0.8')),
)


def meaning_texts(form, which, what, unit, xunit, xname, p1):
    """The options for what a number of a model means: right first, then the wrong ones with their notes."""
    xs_ = {'km': 'km', 'hour': 'hours', 'year': 'years'}.get(xunit, xunit + 's')
    if form == 'lin':
        rate = f'The change in the {what} per {xunit}' + (f', in {unit} per {xunit}' if unit else '')
        start = f'The {what} when {xname} = 0' + (f', in {unit}' if unit else '')
        if which == 'p1':
            return [(rate, None), (start, 'k67.meaning_slope_intercept'),
                    (f'The number of {xs_} for each unit of {what}', None), (f'The {what} at the end', None)]
        return [(start, None), (rate, 'k67.meaning_slope_intercept'),
                (f'The {what} at the end', None), (f'The number of {xs_} in all', None)]
    pct = round((float(p1) - 1) * 100)
    factor = f'Each {xunit} the {what} is multiplied by {p1}'
    start = f'The {what} when {xname} = 0' + (f', in {unit}' if unit else '')
    added = f'Each {xunit} the {what} goes up by {p1}' if pct > 0 else f'Each {xunit} the {what} goes down by {p1}'
    if which == 'p1':
        return [(factor, None), (added, 'k67.meaning_factor_added'), (start, 'k67.meaning_slope_intercept'),
                (f'Each {xunit} the {what} changes by {abs(round(float(p1) * 100))}%', 'k67.meaning_percent')]
    return [(start, None), (factor, 'k67.meaning_slope_intercept'), (added, None),
            (f'The {what} after one {xunit}', None)]


@mcq_kind('K604')
def mo6_meaning(tier):
    form, sentence, what, unit, xunit, xname, p0s, p1s = random.choice(_CONTEXTS)
    p0, p1 = random.choice(p0s), random.choice(p1s)
    which = random.choice(('p0', 'p1'))
    opts_ = meaning_texts(form, which, what, unit, xunit, xname, p1)
    right = opts_[0][0]
    texts = _shuffled([t for t, _ in opts_])
    o, letter = _fixed_options(texts, right, {t: n for t, n in opts_[1:] if n})
    num = p0 if which == 'p0' else p1
    q = sentence.format(p0=p0, p1=p1) + rf" What does the number \({num}\) mean?"
    if form == 'lin':
        why = (f"In a linear model the number in front of {xname} is the change per {xunit}; the number on its own is the "
               f"value when {xname} = 0.")
    else:
        why = (f"In a·bᵗ, b is the factor each {xunit} (b > 1 growth, b < 1 decay) and a is the value when {xname} = 0.")
    s = f"{why} Answer: <strong>{letter}</strong>"
    record('m67_s63_meaning', form=form, which=which, what=what, unit=unit, xunit=xunit, xname=xname, p0=p0, p1=p1)
    return q, s, 'The number on its own is the start; the number with the variable is the rate (or the factor).', 1, o, \
        letter


@practice_kind('K605')
def mo6_error(tier):
    xs = [1, 2, 3, 4]
    if tier == F_:
        a, b = random.choice((2, 3, 5, -2)), random.randint(0, 10)
        model, m_tex = (lambda x: F(a * x + b)), rf"y = {a}x+{b}".replace('+0', '').replace('+-', '-')
        form = {'form': 'lin', 'a': a, 'b': b}
    elif tier == I_:
        a, c = random.choice((1, 2)), random.randint(-3, 5)
        model, m_tex = (lambda x: F(a * x * x + c)), rf"y = {'' if a == 1 else a}x^2{c:+d}".replace('+0', '')
        form = {'form': 'quad', 'a': a, 'c': c}
    else:
        # pairs whose model values have at most 2 decimals on x = 0 to 3 (no 1747/256 in the table)
        a, r = random.choice(((2, F(2)), (3, F(2)), (5, F(2)), (2, F(3, 2)), (4, F(3, 2)), (8, F(3, 2))))
        xs = [0, 1, 2, 3]
        model, m_tex = (lambda x: a * r ** x), rf"y = {a}\times {_dec(r)}^x"
        form = {'form': 'exp', 'a': a, 'r': frac_key(r)}
    data = [model(x) + F(random.choice((-12, -8, -5, -3, 3, 5, 8, 12)), 10) for x in xs]
    j = random.randrange(4)
    rows = [['\\(x\\)'] + [f'\\({x}\\)' for x in xs], ['\\(y\\)'] + [f'\\({_dec(y)}\\)' for y in data]]
    q = (rf"The model \({m_tex}\) is fitted to this data. Find the error of the model at \(x = {xs[j]}\) (the data value "
         rf"minus the model value).{table_html(rows)}")
    v = data[j] - model(xs[j])
    s = (rf"The model gives \({_dec(model(xs[j]))}\) at \(x = {xs[j]}\); the data value is \({_dec(data[j])}\). Error "
         rf"\(= {_dec(data[j])}-{_dec(model(xs[j]))} = {_dec(v)}\).")
    record('m67_s63_error', at=xs[j], y=_num_key(data[j]),
           derived=tuple(k for k, x in form.items() if k in ('a', 'b', 'c') and x in (0, 1)), **form)
    return practice(q, s, 'Error = data value − model value: its sign says whether the model is too low or too high.', 1,
                    _num_key(v), atype='fraction' if F(v).denominator != 1 else 'number',
                    answer_slips=_slips((_num_key(-v), 'k67.error_sign')))


@mcq_kind('K606')
def mo6_better(tier):
    xs = [1, 2, 3, 4]
    while True:
        m, c = random.choice((2, 3)), random.randint(0, 6)
        data = [m * x + c + random.choice((-1, 0, 1)) for x in xs]
        ma, ca = m, c + random.choice((1, -1))
        mb, cb = m + random.choice((1, -1)) * F(1, 2), c - random.choice((1, 2))
        ea = [d - (ma * x + ca) for x, d in zip(xs, data)]
        eb = [d - (mb * x + cb) for x, d in zip(xs, data)]
        sa, sb = sum(e * e for e in ea), sum(e * e for e in eb)
        if sa != sb:
            break
    right = 'Model P' if sa < sb else 'Model Q'
    wrong_sum = 'Model P' if abs(sum(ea)) < abs(sum(eb)) else 'Model Q' if abs(sum(eb)) < abs(sum(ea)) else None
    notes = {wrong_sum: 'k67.errors_cancel'} if wrong_sum and wrong_sum != right else {}
    o, letter = _fixed_options(['Model P', 'Model Q', 'They fit equally well'], right, notes)
    rows = [['\\(x\\)'] + [f'\\({x}\\)' for x in xs], ['\\(y\\)'] + [f'\\({d}\\)' for d in data]]
    q = (rf"Model P is \(y = {ma}x{ca:+d}\) and model Q is \(y = {_dec(mb)}x{cb:+d}\). Using the sum of the squared "
         rf"errors, which model fits this data better?{table_html(rows)}").replace('+0\\)', '\\)')
    s = (rf"Errors of P: \({', '.join(_dec(e) for e in ea)}\), sum of squares \({_dec(sa)}\). Errors of Q: "
         rf"\({', '.join(_dec(e) for e in eb)}\), sum of squares \({_dec(sb)}\). The smaller sum fits better: {right}. "
         f"Answer: <strong>{letter}</strong>")
    record('m67_s63_better', ma=ma, ca=ca, mb=frac_key(F(mb)), cb=cb, ys=','.join(map(str, data)),
           derived=('ca', 'cb') if 0 in (ca, cb) else ())
    return q, s, 'Square each error (data − model) and add: the smaller total fits better.', 2, o, letter


@mcq_kind('K607')
def mo6_predict(tier):
    return S5.bv_inter_extra(tier)


@practice_kind('K608')
def mo6_virus(tier):
    n0 = random.choice((2, 3, 4, 5, 10))
    # foundational: one generation, R whole; intermediate: one generation, R = 1.5; difficult: the total
    R = random.choice((2, 3)) if tier == F_ else F(3, 2) if tier == I_ else random.choice((2, 3, F(3, 2)))
    n = random.randint(3, 6)
    if F(R).denominator != 1:
        n0 = 2 ** n * random.choice((1, 3))
    if tier != D_:
        v = n0 * F(R) ** n
        q = (rf"An outbreak starts with \({n0}\) cases (generation 0), and each case passes the illness to \({_dec(R)}\) "
             rf"new people in the next generation. How many new cases are there in generation \({n}\)?")
        s = rf"Each generation is \({_dec(R)}\) times the one before: \({n0}\times {_dec(R)}^{{{n}}} = {_dec(v)}\)."
        record('m67_s63_virus', ask='gen', n0=n0, R=frac_key(F(R)), n=n)
        slips = [(n0 * F(R) * n, 'k67.virus_linear'), (n0 * F(R) ** (n - 1), 'k67.virus_index')]
    else:
        v = sum(n0 * F(R) ** k for k in range(n + 1))
        q = (rf"An outbreak starts with \({n0}\) cases (generation 0), and each case passes the illness to \({_dec(R)}\) "
             rf"new people in the next generation. How many people have been ill in all, from generation 0 to "
             rf"generation \({n}\)?")
        s = (rf"Add the generations: \({n0}+{n0}\times {_dec(R)}+\dots+{n0}\times {_dec(R)}^{{{n}}} = {_dec(v)}\) "
             rf"(a geometric sum).")
        record('m67_s63_virus', ask='total', n0=n0, R=frac_key(F(R)), n=n)
        slips = [(n0 * F(R) ** n, 'k67.virus_total_last')]
    return _num(v, 'Generation n has N₀·Rⁿ new cases; the total adds all the generations.', 2, slips, q, s)
