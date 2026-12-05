"""European School maths S6 5P, counting and probability: the first-wave kinds (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md,
Phase 4a).

5p_counting (K458-K465), 5p_combinations (K467-K473), 5p_binomial_theorem (K475-K481), 5p_probability (K482-K487),
5p_random_variables (K489-K495) and 5p_binomial (K498-K504). Every computed kind records the numbers its question
shows with ``record('m67_s6_...')``; ``scripts/gcse_verify/solvers_eursc67_s6_probability.py`` works the answer and
every named slip out again from them.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as F

from generators.eursc.maths67_kinds import mcq_kind, practice_kind
from generators.eursc.maths67_kinds_s7_3p_analysis import _num_key, _num_tex
from generators.eursc.maths67_kinds_s7_5p_analysis import _fixed_options, _slips
from generators.eursc.maths67_kinds_tools import D_, F_, I_, frac_key, frac_tex, rounded, rounded_key, sig3
from generators.eursc.maths_kinds_common import choice, practice, table_html
from generators.shared.verify_hook import record

C = math.comb


def P(n, k):
    return math.perm(n, k)


def _num(v, hint, marks=1, slips=(), q='', s=''):
    return practice(q, s, hint, marks, _num_key(F(v)), atype='fraction' if F(v).denominator != 1 else 'number',
                    answer_slips=_slips(*[(None if sl is None else _num_key(F(sl)), n) for sl, n in slips
                                          if sl is None or F(sl) != F(v)]))


def _binom(n, k):
    return rf"\binom{{{n}}}{{{k}}}"


def _perm(n, k):
    return rf"{{}}^{{{n}}}P_{{{k}}}"


def _terms(vals):
    """A sum of numbers written out: 1 + 4 − 2 + 6."""
    out = str(vals[0])
    for v in vals[1:]:
        out += f' + {v}' if v >= 0 else f' - {-v}'
    return out


def _eq_frac(top, bottom):
    """top/bottom, with its simplified form when it differs: \\dfrac{40}{75} = \\frac{8}{15}."""
    v = F(top, bottom)
    return rf"\dfrac{{{top}}}{{{bottom}}}" + (rf" = {frac_tex(v)}" if (v.numerator, v.denominator) != (top, bottom) else '')


def _dec(v):
    """A probability as the lessons write it: 0.35."""
    return _num_tex(F(v))


# =====================================================================================================================
# 5p_counting
# =====================================================================================================================

@practice_kind('K458')
def co6_stages(tier):
    if tier == F_:
        a, b, c = random.randint(3, 6), random.randint(3, 8), random.randint(2, 5)
        q = (rf"A café offers \({a}\) starters, \({b}\) main courses and \({c}\) desserts. A meal is one of each. How many "
             rf"different meals are possible?")
        v = a * b * c
        s = rf"Three stages: multiply, \({a}\times {b}\times {c} = {v}\)."
        record('m67_s6_stages', form='menu', a=a, b=b, c=c)
        slips = [(a + b + c, 'k67.count_add_stages')]
    else:
        n = random.choice((3, 4))
        rep = random.choice((True, False))
        q = (rf"How many {n}-digit numbers can be made with the digits 0 to 9 (the first digit cannot be 0)"
             + (", if digits may repeat?" if rep else ", if no digit is used twice?"))
        v = 9 * 10 ** (n - 1) if rep else 9 * P(9, n - 1)
        boxes = [9] + ([10] * (n - 1) if rep else [9 - i for i in range(n - 1)])
        s = (r"Fill the restricted box first: the first digit has 9 choices (not 0). Then "
             + r'\(' + r'\times '.join(str(b) for b in boxes) + rf" = {v}\).")
        record('m67_s6_stages', form='digits', n=n, rep=int(rep), derived=('rep',))
        slips = [(10 ** n if rep else P(10, n), 'k67.count_first_digit')]
    return _num(v, 'Draw a box for each stage, fill the restricted boxes first, then multiply.', 1, slips, q, s)


@practice_kind('K459')
def co6_restriction(tier):
    if tier == F_:
        n = random.choice((3, 4, 5))
        k = random.choice((3, 4))
        d = random.choice((7, 3, 5))
        v = 10 ** k - 9 ** k
        q = rf"How many {k}-digit codes (digits 0 to 9, repeats allowed, a first 0 allowed) contain at least one \({d}\)?"
        s = rf"All codes minus the codes with no \({d}\): \(10^{k}-9^{k} = {10 ** k}-{9 ** k} = {v}\)."
        record('m67_s6_restriction', form='digit', k=k, d=d, derived=('d',))
        slips = [(9 ** k, 'k67.count_complement_missed')]
        _ = n
    elif tier == I_:
        m, w, k = random.randint(4, 7), random.randint(3, 6), random.choice((3, 4))
        v = P(m + w, k) - P(m, k)
        q = (rf"A club has \({m}\) men and \({w}\) women. A president, a secretary"
             + (r", a treasurer and a press officer" if k == 4 else r" and a treasurer")
             + rf" are chosen (different people). In how many ways can this be done "
             rf"if at least one of them is a woman?")
        s = (rf"All choices minus the choices with no woman: \({_perm(m + w, k)}-{_perm(m, k)} = {P(m + w, k)}-{P(m, k)} = {v}\).")
        record('m67_s6_restriction', form='officers', m=m, w=w, k=k, derived=('k',))
        slips = [(P(m, k), 'k67.count_complement_missed')]
    else:
        n, k = random.randint(6, 8), random.choice((3, 4))
        v = P(n, k) - P(n - 1, k)
        letters = 'ABCDEFGH'[:n]
        q = (rf"Codes of \({k}\) different letters are made from the letters {', '.join(letters)}. How many codes contain the "
             rf"letter A?")
        s = rf"All codes minus the codes without A: \({_perm(n, k)}-{_perm(n - 1, k)} = {P(n, k)}-{P(n - 1, k)} = {v}\)."
        record('m67_s6_restriction', form='letters', n=n, k=k, derived=('n',))
        slips = [(P(n - 1, k), 'k67.count_complement_missed')]
    return _num(v, 'Count all the outcomes, then subtract the ones you do not want.', 2, slips, q, s)


@practice_kind('K460')
def co6_cases(tier):
    p, r, d = random.randint(3, 8), random.randint(2, 6), random.randint(2, 5)
    q = (rf"A lunch is either a pizza (\({p}\) kinds) or a pasta dish (\({r}\) kinds), with one of \({d}\) drinks. How many "
         rf"different lunches are possible?")
    v = (p + r) * d
    s = rf"Two separate cases: \({p}\times {d}+{r}\times {d} = {v}\) (or \(({p}+{r})\times {d}\))."
    record('m67_s6_cases', p=p, r=r, d=d)
    return _num(v, '“Or” between separate cases: add. “And then”: multiply.', 1, [(p * r * d, 'k67.count_or_multiply')], q, s)


@practice_kind('K461')
def co6_factorial(tier):
    if tier != D_:
        n = random.randint(7, 12)
        k = random.choice((2, 3)) if tier == F_ else random.choice((3, 4))
        v = math.factorial(n) // math.factorial(n - k)
        q = rf"Simplify \(\dfrac{{{n}!}}{{{n - k}!}}\) and give its value."
        prod = r'\times '.join(str(n - i) for i in range(k))
        s = rf"\({n}! = {prod}\times {n - k}!\), so \(\dfrac{{{n}!}}{{{n - k}!}} = {prod} = {v}\)."
        record('m67_s6_factorial', form='value', n=n, k=k, derived=('k',))
        slips = [(math.factorial(k), 'k67.factorial_subtract')]
    else:
        n = random.randint(5, 12)
        v = n
        N = n * (n - 1)
        q = rf"Solve \(\dfrac{{n!}}{{(n-2)!}} = {N}\) for the natural number \(n\)."
        s = (rf"\(\dfrac{{n!}}{{(n-2)!}} = n(n-1)\), so \(n^2-n-{N} = 0\): \(n = {n}\) or \(n = {1 - n}\). Reject the negative "
             rf"solution: \(n = {n}\).")
        record('m67_s6_factorial', form='solve', N=N)
        slips = [(1 - n, 'k67.factorial_negative_root')]
    return _num(v, 'Write the larger factorial as a product down to the smaller one, then cancel.', 2, slips, q, s)


@practice_kind('K462')
def co6_permutations(tier):
    if tier == F_:
        n, k = random.randint(6, 12), 3
        q = rf"\({n}\) runners take part in a race. In how many ways can the gold, silver and bronze medals be given?"
        v = P(n, k)
        s = rf"\(3\) of \({n}\) in order: \({_perm(n, 3)} = {n}\times {n - 1}\times {n - 2} = {v}\)."
        record('m67_s6_perm', form='podium', n=n, k=k, derived=('k',))
    elif tier == I_:
        n, k = random.randint(6, 10), random.choice((3, 4))
        q = rf"How many codes of \({k}\) different symbols can be made from \({n}\) symbols?"
        v = P(n, k)
        s = rf"\({k}\) of \({n}\) in order, no repeats: \({_perm(n, k)} = {v}\)."
        record('m67_s6_perm', form='code', n=n, k=k)
    else:
        n, k = random.randint(7, 12), random.choice((3, 4))
        q = (rf"A committee of \({n}\) people chooses \({k}\) officers (president, secretary, ...) with different jobs. "
             rf"Ana must be the president. In how many ways can the officers be chosen?")
        v = P(n - 1, k - 1)
        s = rf"Fill the restricted place first: Ana is president. The other \({k - 1}\) jobs go to \({n - 1}\) people: \({_perm(n - 1, k - 1)} = {v}\)."
        record('m67_s6_perm', form='fixed', n=n, k=k)
        return _num(v, 'Fill the places with a condition first, then arrange the rest.', 2,
                    [(P(n, k), 'k67.perm_condition_ignored')], q, s)
    return _num(v, 'k of n different objects in order: ⁿPₖ = n(n − 1)…(n − k + 1).', 1, [(C(n, k), 'k67.perm_combination')],
                q, s)


@practice_kind('K463')
def co6_blocks(tier):
    n = random.randint(5, 8)
    m = 2 if tier == I_ else random.choice((2, 3))
    apart = tier == D_ and m == 2 and random.random() < 0.5
    names = ('Ana and Ben', 'Ana, Ben and Cleo')[m - 2]
    if apart:
        v = math.factorial(n) - math.factorial(n - 1) * 2
        q = rf"\({n}\) friends, including Ana and Ben, sit in a row. In how many ways can they sit if Ana and Ben are not next to each other?"
        s = rf"All orders minus the orders with Ana and Ben together: \({n}!-{n - 1}!\times 2! = {math.factorial(n)}-{math.factorial(n - 1) * 2} = {v}\)."
        slips = [(math.factorial(n - 1) * 2, 'k67.count_complement_missed')]
    else:
        v = math.factorial(n - m + 1) * math.factorial(m)
        q = rf"\({n}\) friends, including {names}, sit in a row. In how many ways can they sit if {names} sit together?"
        s = (rf"Glue the {m} into one block: arrange the block and the other \({n - m}\) people, \({n - m + 1}!\) ways; then the "
             rf"block's own order, \({m}!\). Total \({n - m + 1}!\times {m}! = {v}\).")
        slips = [(math.factorial(n - m + 1), 'k67.block_inner_order')]
    record('m67_s6_blocks', n=n, m=m, apart=int(apart), derived=('m', 'apart'))
    return _num(v, 'Glue the objects that must be together into a block; remember the order inside the block.', 2, slips,
                q, s)


_WORDS = {F_: ('APPLE', 'LEVEL', 'CHEESE', 'TOFFEE', 'BALLOON'),
          I_: ('BANANA', 'PEPPER', 'COFFEE', 'LETTER', 'ALGEBRA', 'PARALLEL'),
          D_: ('STATISTICS', 'MISSISSIPPI', 'COMMITTEE', 'ASSESSMENT')}


@practice_kind('K464')
def co6_identical(tier):
    if tier == D_ and random.random() < 0.4:
        p, r = random.randint(3, 6), random.randint(2, 5)
        v = C(p + r, p)
        q = (rf"On a grid, how many shortest routes go from \((0,\,0)\) to \(({p},\,{r})\), using steps of one unit to the right "
             rf"(R) or up (U)?")
        s = rf"Each route is a word of \({p}\) R and \({r}\) U: \(\dfrac{{{p + r}!}}{{{p}!\,{r}!}} = {v}\)."
        record('m67_s6_identical', form='grid', p=p, r=r)
        return _num(v, 'A route is a word of R and U steps: count the words with identical letters.', 2,
                    [(math.factorial(p + r), 'k67.identical_ignored')], q, s)
    word = random.choice(_WORDS[tier])
    counts = sorted((word.count(ch) for ch in set(word)), reverse=True)
    v = math.factorial(len(word))
    for c in counts:
        v //= math.factorial(c)
    reps = [f'{c}!' for c in counts if c > 1]
    q = rf"How many different arrangements of the letters of the word {word} are there?"
    s = (rf"\({len(word)}\) letters, with " + ', '.join(f"{word.count(ch)} × {ch}" for ch in sorted(set(word)) if word.count(ch) > 1)
         + rf": \(\dfrac{{{len(word)}!}}{{{r'\,'.join(reps)}}} = {v}\).")
    record('m67_s6_identical', form='word', word_word=word)
    return _num(v, 'Divide n! by the factorial of the size of each group of identical letters.', 2,
                [(math.factorial(len(word)), 'k67.identical_ignored')], q, s)


_SITUATIONS = (
    ('a 4-digit PIN where digits may repeat', 'nᵏ'),
    ('the number of ways to put 6 different books in a row on a shelf', 'n!'),
    ('the first, second and third places among 10 runners', 'ⁿPₖ'),
    ('a team of 5 chosen from 12 players', 'C(n, k)'),
    ('a password of 3 letters where letters may repeat', 'nᵏ'),
    ('the order in which 8 people queue', 'n!'),
    ('a hand of 4 cards from 52', 'C(n, k)'),
    ('a president and a secretary chosen from 20 members', 'ⁿPₖ'),
)


@practice_kind('K465', concept=True)
def co6_which_count(tier):
    sit, right = random.choice(_SITUATIONS)
    texts = ['nᵏ', 'n!', 'ⁿPₖ', 'C(n, k)']
    why = {'nᵏ': 'The order matters and symbols can repeat: nᵏ.', 'n!': 'All n objects are arranged in order: n!.',
           'ⁿPₖ': 'k of n chosen in order, with no repeats: ⁿPₖ.',
           'C(n, k)': 'k of n chosen, and the order does not matter: C(n, k).'}[right]
    q = f"Which count fits {sit}?"
    s = f"{why} Answer: <strong>{{L}}</strong>"
    return choice(q, s, 'Ask: does the order matter? Can a symbol repeat? Are all the objects used?', 1, texts, right,
                  keep_order=True)


# =====================================================================================================================
# 5p_combinations
# =====================================================================================================================

@practice_kind('K467')
def cb6_choose(tier):
    n, k = random.randint(7, 15), random.choice((2, 3, 4, 5))
    what = random.choice(('a team', 'a committee', 'a group'))
    q = rf"In how many ways can {what} of \({k}\) be chosen from \({n}\) people?"
    v = C(n, k)
    s = rf"The order does not matter: \({_binom(n, k)} = {v}\)."
    record('m67_s6_choose', n=n, k=k)
    return _num(v, 'Choosing without order: C(n, k) (nCr on the calculator).', 1, [(P(n, k), 'k67.comb_order_counted')], q, s)


@practice_kind('K468')
def cb6_must_in(tier):
    if tier == F_:
        n, k = random.randint(8, 14), random.choice((3, 4, 5))
        v = C(n - 1, k - 1)
        q = rf"A team of \({k}\) is chosen from \({n}\) players, and the captain must be in it. How many teams are possible?"
        s = rf"The captain is in; choose the other \({k - 1}\) from the \({n - 1}\) left: \({_binom(n - 1, k - 1)} = {v}\)."
        record('m67_s6_must_in', form='must', n=n, k=k)
        slips = [(C(n, k), 'k67.must_in_ignored')]
    elif tier == I_:
        n, k = random.randint(6, 10), random.choice((3, 4))
        v = C(n, k) * math.factorial(k)
        q = rf"\({k}\) of \({n}\) books are chosen and put in a row on a shelf. In how many ways can this be done?"
        s = rf"Choose the books, \({_binom(n, k)}\), then arrange them, \({k}!\): \({_binom(n, k)}\times {k}! = {v}\)."
        record('m67_s6_must_in', form='arrange', n=n, k=k)
        slips = [(C(n, k), 'k67.choose_not_arranged')]
    else:
        p, r = random.randint(3, 6), random.randint(2, 5)
        v = C(p + r, p)
        q = (rf"On a grid, how many shortest routes go \({p}\) steps East and \({r}\) steps North (in any order)?")
        s = rf"A route is a choice of which \({p}\) of the \({p + r}\) steps go East: \({_binom(p + r, p)} = {v}\)."
        record('m67_s6_must_in', form='grid', p=p, r=r)
        slips = [(2 ** (p + r), 'k67.grid_each_step')]
    return _num(v, 'Deal with the condition first, then count the rest.', 2, slips, q, s)


@practice_kind('K469')
def cb6_equation(tier):
    n = random.randint(5, 15)
    k = 2 if tier == I_ else random.choice((2, 3))
    N = C(n, k)
    q = rf"Find the natural number \(n\) such that \({_binom('n', k)} = {N}\)."
    if k == 2:
        s = (rf"\({_binom('n', 2)} = \dfrac{{n(n-1)}}{{2}} = {N}\), so \(n^2-n-{2 * N} = 0\): \(n = {n}\) or \(n = {1 - n}\). "
             rf"Keep the natural number: \(n = {n}\).")
        slips = [(1 - n, 'k67.factorial_negative_root')]
    else:
        s = (rf"\({_binom('n', 3)} = \dfrac{{n(n-1)(n-2)}}{{6}} = {N}\), so \(n(n-1)(n-2) = {6 * N}\) "
             rf"\(= {n}\times {n - 1}\times {n - 2}\): \(n = {n}\).")
        slips = []
    record('m67_s6_comb_eq', k=k, N=N, derived=('k',))
    return _num(n, 'Write the combination as a fraction with the product on top, then solve.', 2, slips, q, s)


@practice_kind('K470')
def cb6_groups(tier):
    if tier != D_:
        a, b = random.randint(5, 9), random.randint(4, 8)
        i, j = random.randint(1, 3), random.randint(1, 3)
        v = C(a, i) * C(b, j)
        q = (rf"A committee has \({i}\) teachers and \({j}\) pupils, chosen from \({a}\) teachers and \({b}\) pupils. How many "
             rf"committees are possible?")
        s = rf"Choose from each group and multiply: \({_binom(a, i)}\times {_binom(b, j)} = {C(a, i)}\times {C(b, j)} = {v}\)."
        record('m67_s6_groups', form='two', a=a, b=b, i=i, j=j)
        slips = [(C(a, i) + C(b, j), 'k67.groups_add')]
    else:
        g1, g2 = random.randint(2, 4), random.randint(2, 4)
        n = g1 + g2 + random.randint(2, 4)
        g3 = n - g1 - g2
        v = C(n, g1) * C(n - g1, g2)
        q = (rf"\({n}\) pupils are split into three labelled groups: group A of \({g1}\), group B of \({g2}\) and group C of "
             rf"\({g3}\). In how many ways can this be done?")
        s = rf"Choose A, then B from the rest (C is what is left): \({_binom(n, g1)}\times {_binom(n - g1, g2)} = {v}\)."
        record('m67_s6_groups', form='split', n=n, g1=g1, g2=g2, g3=g3, derived=('g3',))
        slips = [(C(n, g1) * C(n, g2), 'k67.groups_not_left')]
    return _num(v, 'Choose from each group (or each part in turn) and multiply.', 2, slips, q, s)


@practice_kind('K471')
def cb6_at_least(tier):
    m, w = random.randint(4, 8), random.randint(3, 7)
    k = random.choice((3, 4))
    if tier != D_:
        v = C(m + w, k) - C(m, k)
        q = (rf"A committee of \({k}\) is chosen from \({m}\) men and \({w}\) women. How many committees have at least one "
             rf"woman?")
        s = rf"All committees minus those with no woman: \({_binom(m + w, k)}-{_binom(m, k)} = {C(m + w, k)}-{C(m, k)} = {v}\)."
        record('m67_s6_at_least', form='one', m=m, w=w, k=k)
        slips = [(C(m, k), 'k67.count_complement_missed'), (C(w, 1) * C(m + w - 1, k - 1), 'k67.at_least_double_count')]
    else:
        v = C(m + w, k) - C(m, k) - C(w, 1) * C(m, k - 1)
        q = (rf"A committee of \({k}\) is chosen from \({m}\) men and \({w}\) women. How many committees have at least two "
             rf"women?")
        s = (rf"All minus “no woman” minus “exactly one woman”: \({_binom(m + w, k)}-{_binom(m, k)}-{_binom(w, 1)}{_binom(m, k - 1)} = {v}\).")
        record('m67_s6_at_least', form='two', m=m, w=w, k=k)
        slips = [(C(m + w, k) - C(m, k), 'k67.at_least_one_case')]
    return _num(v, 'Count all, then subtract the cases you do not want (or add the cases you want).', 2, slips, q, s)


@practice_kind('K472')
def cb6_repetition(tier):
    if random.random() < 0.5:
        n, k = random.randint(3, 8), random.randint(2, 4)
        q = rf"An ice-cream shop has \({n}\) flavours. A cup holds \({k}\) scoops, and a flavour can be chosen more than once. How many different cups are possible?"
        what = 'scoops'
    else:
        n, k = random.choice((3, 4)), random.randint(5, 12)
        vars_ = ('x', 'y', 'z', 'w')[:n]
        q = rf"How many solutions in natural numbers (0 allowed) does \({'+'.join(vars_)} = {k}\) have?"
        what = 'units'
    v = C(n + k - 1, k)
    s = (rf"A row of \({k}\) stars ({what}) and \({n - 1}\) bars between the types: \({_binom(n + k - 1, k)} = {v}\).")
    record('m67_s6_repetition', n=n, k=k, derived=('n',))
    return _num(v, 'Stars and bars: k stars and n − 1 bars, C(n + k − 1, k).', 2, [(C(n + k, k), 'k67.repetition_bars')], q, s)


_CHOOSE_SIT = (
    ('a 3-digit lock code where digits may repeat', 'nᵏ'),
    ('a podium (first, second, third) among 12 runners', 'ⁿPₖ'),
    ('a hand of 5 cards from 52', 'C(n, k)'),
    ('3 scoops from 6 flavours, a flavour may repeat, the order does not matter', 'C(n + k − 1, k)'),
    ('a team of 4 from 15 players', 'C(n, k)'),
    ('5 pastries chosen from 4 kinds, any number of each kind', 'C(n + k − 1, k)'),
    ('a 6-letter password where letters may repeat', 'nᵏ'),
    ('a chair and a vice-chair from 9 members', 'ⁿPₖ'),
)


@practice_kind('K473', concept=True)
def cb6_which_count(tier):
    sit, right = random.choice(_CHOOSE_SIT)
    texts = ['nᵏ', 'ⁿPₖ', 'C(n, k)', 'C(n + k − 1, k)']
    why = {'nᵏ': 'The order matters and repeats are allowed.', 'ⁿPₖ': 'The order matters and there are no repeats.',
           'C(n, k)': 'The order does not matter and there are no repeats.',
           'C(n + k − 1, k)': 'The order does not matter and repeats are allowed.'}[right]
    q = f"Which formula counts {sit}?"
    s = f"{why} Answer: <strong>{{L}}</strong>"
    return choice(q, s, 'Two questions: does the order matter, and may an object be chosen more than once?', 1, texts, right,
                  keep_order=True)


# =====================================================================================================================
# 5p_binomial_theorem
# =====================================================================================================================

@practice_kind('K475')
def bt6_pascal(tier):
    n = random.randint(5, 8)
    k = random.randint(2, n - 1)
    row = ' '.join(str(C(n, j)) for j in range(n + 1))
    v = C(n + 1, k)
    q = (rf"Row \({n}\) of Pascal's triangle is {row}. Use Pascal's rule to find \({_binom(n + 1, k)}\).")
    s = (rf"Pascal's rule: \({_binom(n + 1, k)} = {_binom(n, k - 1)}+{_binom(n, k)} = {C(n, k - 1)}+{C(n, k)} = {v}\): add the two "
         rf"neighbours in row \({n}\).")
    record('m67_s6_pascal', n=n, k=k)
    return _num(v, 'Each number is the sum of the two numbers just above it.', 1, [(C(n, k), 'k67.pascal_one_term')], q, s)


# the steps of two proofs: each candidate is (TeX, the function of (n, k) it equals)
def _cands_kc():
    f = math.factorial
    return [
        (r"\dfrac{n!}{(k-1)!\,(n-k)!}", lambda n, k: F(f(n), f(k - 1) * f(n - k)), True),
        (r"\dfrac{n!}{(k+1)!\,(n-k)!}", lambda n, k: F(f(n), f(k + 1) * f(n - k)), False),
        (r"\dfrac{(n-1)!}{(k-1)!\,(n-k)!}", lambda n, k: F(f(n - 1), f(k - 1) * f(n - k)), False),
        (r"\dfrac{n!}{k!\,(n-k-1)!}", lambda n, k: F(f(n), f(k) * f(n - k - 1)), False),
    ]


@mcq_kind('K476')
def bt6_factorial_proof(tier):
    cands = _cands_kc()
    texts = [rf"\({t}\)" for t, _, _ in cands]
    right = texts[0]
    order = list(range(4))
    random.shuffle(order)
    shown = [texts[i] for i in order]
    o, letter = _fixed_options(shown, right, {t: 'k67.factorial_step' for t in shown})
    q = (r"Complete the proof that \(k\binom{n}{k} = n\binom{n-1}{k-1}\): "
         r"\(k\binom{n}{k} = k\cdot\dfrac{n!}{k!\,(n-k)!}\) \(= \;?\;\) \(= n\cdot\dfrac{(n-1)!}{(k-1)!\,(n-k)!}\) "
         r"\(= n\binom{n-1}{k-1}\). "
         r"Which expression goes in the gap?")
    s = (r"\(\dfrac{k}{k!} = \dfrac{1}{(k-1)!}\), so \(k\cdot\dfrac{n!}{k!\,(n-k)!} = \dfrac{n!}{(k-1)!\,(n-k)!}\), and "
         r"\(n! = n\,(n-1)!\) gives the next step. " + f"Answer: <strong>{letter}</strong>")
    record('m67_s6_factorial_proof', form='kc')
    return q, s, 'k/k! = 1/(k − 1)! and n! = n·(n − 1)!: check each step with numbers, say n = 5 and k = 2.', 2, o, letter


_STORIES = (
    ('Choose a committee of k from n people, then its chair from the k members; or choose the chair from the n people, '
     'then the other k − 1 members from the n − 1 left.', True),
    ('Choose a committee of k from n people; or choose the n − k people who are not on it.', False),
    ('Each of the n people is either on the committee or not, so there are 2ⁿ ways in all.', False),
    ('Choose k people in order, then divide by the k! orders of the same committee.', False),
)


@practice_kind('K477', concept=True)
def bt6_counting_proof(tier):
    texts = [t for t, _ in _STORIES]
    right = _STORIES[0][0]
    q = r"Which counting story proves \(k\binom{n}{k} = n\binom{n-1}{k-1}\)?"
    s = (r"Both sides count the committees of \(k\) with a chair: committee first then chair gives \(k\binom{n}{k}\); chair "
         r"first then the others gives \(n\binom{n-1}{k-1}\). Answer: <strong>{L}</strong>")
    return choice(q, s, 'Describe one group of things counted in two ways: one way gives the left side, the other the '
                  'right side.', 2, texts, right)


@practice_kind('K478')
def bt6_coefficient(tier):
    n = random.randint(4, 7) if tier != F_ else random.randint(3, 5)
    a = random.choice((1, 2, 3)) if tier != D_ else random.choice((2, 3, -2))
    b = random.choice((1, 2, -1, 3, -3)) if tier != F_ else random.choice((1, 2, 3))
    r = random.randint(1, n - 1)
    v = C(n, r) * a ** r * b ** (n - r)
    brk = rf"({'' if a == 1 else a}x{b:+d})^{{{n}}}"
    q = rf"Find the coefficient of \(x^{{{r}}}\) in the expansion of \({brk}\)."
    s = (rf"The term in \(x^{{{r}}}\) is \({_binom(n, r)}({'' if a == 1 else a}x)^{{{r}}}({b})^{{{n - r}}}\), so the coefficient is "
         rf"\({C(n, r)}\times {a ** r}\times {b ** (n - r) if b ** (n - r) >= 0 else '(' + str(b ** (n - r)) + ')'} = {v}\).")
    record('m67_s6_coefficient', n=n, a=a, b=b, r=r)
    slips = [(C(n, r), 'k67.binom_coeff_only'), (C(n, r) * a ** r, 'k67.binom_powers_missed') if b ** (n - r) != 1 else (None, '')]
    return _num(v, 'The term in xʳ is C(n, r)(ax)ʳbⁿ⁻ʳ: work out every factor.', 2, [sl for sl in slips if sl[0] is not None],
                q, s)


@practice_kind('K479')
def bt6_sigma(tier):
    if tier == F_:
        a, b, m = random.choice((2, 3, 4, 5)), random.randint(-3, 5), random.randint(4, 8)
        v = sum(a * k + b for k in range(1, m + 1))
        q = rf"Find the value of \(\displaystyle\sum_{{k=1}}^{{{m}}}({a}k{b:+d})\).".replace('+0)', ')')
        s = rf"Add the terms for \(k = 1\) to \({m}\): \({_terms([a * k + b for k in range(1, m + 1)])} = {v}\)."
        record('m67_s6_sigma', form='lin', a=a, b=b, m=m)
        slips = [(sum(a * k + b for k in range(1, m)), 'k67.sigma_terms_count')]
    elif tier == I_:
        m = random.randint(4, 7)
        c = random.randint(-3, 3)
        v = sum(k * k + c for k in range(0, m + 1))
        q = rf"Find the value of \(\displaystyle\sum_{{k=0}}^{{{m}}}(k^2{c:+d})\).".replace('+0)', ')')
        s = rf"Add the \({m + 1}\) terms for \(k = 0\) to \({m}\): \({_terms([k * k + c for k in range(0, m + 1)])} = {v}\)."
        record('m67_s6_sigma', form='sq', c=c, m=m)
        slips = [(sum(k * k + c for k in range(1, m + 1)), 'k67.sigma_start_index')]
    else:
        c, r = random.choice((2, 3, 4, 6)), random.choice((F(1, 2), F(1, 3), F(-1, 2), F(2, 3), F(1, 4)))
        v = c / (1 - r)
        q = rf"Find the value of \(\displaystyle\sum_{{k=0}}^{{\infty}}{c}\left({frac_tex(r)}\right)^k\)."
        s = rf"A geometric sum with first term \({c}\) and ratio \({frac_tex(r)}\), \(-1<{frac_tex(r)}<1\): \(\dfrac{{{c}}}{{1-({frac_tex(r)})}} = {frac_tex(v)}\)."
        record('m67_s6_sigma', form='geo', c=c, r=frac_key(r), derived=('r',))
        slips = [(c * r / (1 - r), 'k67.sigma_start_index')]
    return _num(v, 'Σ means add: write the terms for each value of k from the bottom value to the top value.', 2, slips, q, s)


@practice_kind('K480')
def bt6_general_term(tier):
    while True:
        n = random.choice((4, 5, 6, 7, 8))
        a, b = random.choice((1, 2, 3)), random.choice((1, 2, -1, -2))
        ask_const = n % 2 == 0 and random.random() < 0.6
        r = 0 if ask_const else n - 2 * random.randint(0, (n - 1) // 2) - (0 if n % 2 else 2)
        if (n - r) % 2 == 0 and 1 <= (n - r) // 2 <= n - 1 and r != (n - r) // 2:
            break
    k = (n - r) // 2
    v = C(n, k) * a ** (n - k) * b ** k
    brk = rf"\left({'' if a == 1 else a}x{'+' if b > 0 else '-'}\dfrac{{{abs(b)}}}{{x}}\right)^{{{n}}}"
    what = 'the constant term' if r == 0 else rf"the coefficient of \(x^{{{r}}}\)"
    q = rf"Find {what} in the expansion of \({brk}\)."
    s = (rf"The general term is \({_binom(n, 'k')}({'' if a == 1 else a}x)^{{{n}-k}}\left(\dfrac{{{b}}}{{x}}\right)^k\), with "
         rf"\(x^{{{n}-2k}}\). \({n}-2k = {r}\) gives \(k = {k}\): \({_binom(n, k)}\times {a ** (n - k)}\times {b ** k if b ** k >= 0 else '(' + str(b ** k) + ')'} = {v}\).")
    record('m67_s6_general_term', n=n, a=a, b=b, r=r, derived=('r',) if r == 0 else ())
    slip = C(n, r) * a ** (n - r) * b ** r if 0 < r <= n and r != k else None
    return _num(v, 'Write the general term, simplify the power of x, and solve for k.', 3,
                [(slip, 'k67.general_term_k')] if slip is not None else [], q, s)


@practice_kind('K481')
def bt6_use(tier):
    n = random.randint(4, 9)
    x = random.choice((1, -1, 2, 3)) if tier == D_ else random.choice((1, 2, 3))
    v = (1 + x) ** n
    term = (r'\binom{%d}{k}' % n) + ('' if x == 1 else (r'(-1)^k' if x == -1 else f'{x}^k'))
    q = rf"Find the value of \(\displaystyle\sum_{{k=0}}^{{{n}}}{term}\)."
    s = rf"Compare with \((1+x)^{{{n}}} = \sum_{{k=0}}^{{{n}}}\binom{{{n}}}{{k}}x^k\) and put \(x = {x}\): the sum is \((1{x:+d})^{{{n}}} = {v}\)."
    record('m67_s6_binom_use', n=n, x=x)
    return _num(v, 'Match the sum with the expansion of (1 + x)ⁿ and choose x.', 2,
                [(2 ** n, 'k67.binomial_sum_x')] if x != 1 else [], q, s)


# =====================================================================================================================
# 5p_probability
# =====================================================================================================================

@practice_kind('K482')
def pb6_equally_likely(tier):
    if tier == F_:
        total = random.randint(4, 10)
        cnt = sum(1 for i in range(1, 7) for j in range(1, 7) if i + j == total)
        v = F(cnt, 36)
        q = rf"Two fair dice are thrown. Find the probability that the sum of the scores is \({total}\)."
        s = rf"36 equally likely outcomes; \({cnt}\) of them give the sum \({total}\): \({_eq_frac(cnt, 36)}\)."
        record('m67_s6_equally', form='dice', total=total)
        slips = [(F(1, 11), 'k67.prob_sums_equally_likely')]
    else:
        b, g, k = random.randint(4, 8), random.randint(3, 7), random.choice((2, 3))
        v = F(C(g, k), C(b + g, k))
        q = rf"A group of \({k}\) is chosen at random from \({b}\) boys and \({g}\) girls. Find the probability that all of them are girls."
        s = rf"\(\dfrac{{{_binom(g, k)}}}{{{_binom(b + g, k)}}} = {_eq_frac(C(g, k), C(b + g, k))}\)."
        record('m67_s6_equally', form='group', b=b, g=g, k=k)
        slips = [(F(g, b + g) * k if F(g, b + g) * k <= 1 else None, 'k67.prob_multiply_k')]
    return _num(v, 'Probability = (number of outcomes in the event)/(total number of equally likely outcomes).', 1,
                [sl for sl in slips if sl[0] is not None], q, s)


@practice_kind('K483')
def pb6_addition(tier):
    pa, pb = F(random.randint(3, 7), 10), F(random.randint(2, 6), 10)
    pab = F(random.randint(1, int(min(pa, pb) * 10) - 1), 10) if min(pa, pb) > F(1, 10) else F(1, 20)
    if tier == F_:
        v = 1 - pa
        q = rf"\(P(A) = {_dec(pa)}\). Find \(P(\overline{{A}})\), the probability that \(A\) does not happen."
        s = rf"\(P(\overline{{A}}) = 1-P(A) = 1-{_dec(pa)} = {_dec(v)}\)."
        record('m67_s6_addition', form='not', pa=_num_key(pa))
        slips = []
    elif tier == I_:
        v = pa + pb - pab
        q = rf"\(P(A) = {_dec(pa)}\), \(P(B) = {_dec(pb)}\) and \(P(A\cap B) = {_dec(pab)}\). Find \(P(A\cup B)\)."
        s = rf"\(P(A\cup B) = P(A)+P(B)-P(A\cap B)\) \(= {_dec(pa)}+{_dec(pb)}-{_dec(pab)}\) \(= {_dec(v)}\)."
        record('m67_s6_addition', form='or', pa=_num_key(pa), pb=_num_key(pb), pab=_num_key(pab))
        slips = [(pa + pb if pa + pb <= 1 else None, 'k67.addition_overlap')]
    else:
        which = random.choice(('only', 'neither'))
        v = pa - pab if which == 'only' else 1 - (pa + pb - pab)
        ask = r'\(A\) happens but not \(B\)' if which == 'only' else r'neither \(A\) nor \(B\) happens'
        q = rf"\(P(A) = {_dec(pa)}\), \(P(B) = {_dec(pb)}\) and \(P(A\cap B) = {_dec(pab)}\). Find the probability that {ask}."
        s = (rf"Use a Venn diagram: the overlap is \({_dec(pab)}\), only \(A\) is \({_dec(pa)}-{_dec(pab)} = {_dec(pa - pab)}\), only "
             rf"\(B\) is \({_dec(pb - pab)}\), and outside both is \({_dec(1 - pa - pb + pab)}\). The answer is \({_dec(v)}\).")
        record('m67_s6_addition', form=which, pa=_num_key(pa), pb=_num_key(pb), pab=_num_key(pab))
        slips = [(pa, 'k67.venn_overlap_kept')] if which == 'only' else [(1 - pa - pb if pa + pb < 1 else None, 'k67.addition_overlap')]
    return _num(v, 'P(not A) = 1 − P(A); P(A or B) = P(A) + P(B) − P(A and B).', 1, [sl for sl in slips if sl[0] is not None],
                q, s)


@practice_kind('K484')
def pb6_conditional(tier):
    if tier == D_ and random.random() < 0.5:
        pab, pb = F(random.randint(1, 4), 10), F(random.randint(5, 8), 10)
        v = pab / pb
        q = rf"\(P(A\cap B) = {_dec(pab)}\) and \(P(B) = {_dec(pb)}\). Find \(P(A\,|\,B)\)."
        s = rf"\(P(A\,|\,B) = \dfrac{{P(A\cap B)}}{{P(B)}} = \dfrac{{{_dec(pab)}}}{{{_dec(pb)}}} = {frac_tex(v)}\)."
        record('m67_s6_conditional', form='prob', pab=_num_key(pab), pb=_num_key(pb))
        slips = [(pab * pb, 'k67.conditional_product')]
    else:
        a, b, c, d = (random.randint(5, 40) for _ in range(4))
        rows = [['', 'Likes sport', 'Does not', 'Total'], ['Girls', str(a), str(b), str(a + b)],
                ['Boys', str(c), str(d), str(c + d)], ['Total', str(a + c), str(b + d), str(a + b + c + d)]]
        given = random.choice(('girl', 'sport'))
        if given == 'girl':
            v = F(a, a + b)
            q = f"A pupil is chosen at random from this table. Find the probability that the pupil likes sport, given that the pupil is a girl.{table_html(rows)}"
            s = rf"Only the girls count: \({_eq_frac(a, a + b)}\)."
            slips = [(F(a, a + b + c + d), 'k67.conditional_total'), (F(a, a + c), 'k67.conditional_reversed')]
        else:
            v = F(a, a + c)
            q = f"A pupil is chosen at random from this table. Find the probability that the pupil is a girl, given that the pupil likes sport.{table_html(rows)}"
            s = rf"Only the pupils who like sport count: \({_eq_frac(a, a + c)}\)."
            slips = [(F(a, a + b + c + d), 'k67.conditional_total'), (F(a, a + b), 'k67.conditional_reversed')]
        record('m67_s6_conditional', form='table', a=a, b=b, c=c, d=d, given_word=given)
    return _num(v, 'Only the outcomes of the event after the bar count: divide by its total.', 2, slips, q, s)


_IND_WORDS = ('Independent', 'Not independent', 'You cannot tell from this information')


@mcq_kind('K485')
def pb6_independent(tier):
    pa, pb = F(random.randint(2, 8), 10), F(random.randint(2, 8), 10)
    indep = random.random() < 0.5
    pab = pa * pb if indep else pa * pb + random.choice((F(1, 10), F(-1, 20), F(1, 20)))
    if pab <= 0 or pab > min(pa, pb):
        pab = pa * pb
        indep = True
    right = _IND_WORDS[0] if indep else _IND_WORDS[1]
    o, letter = _fixed_options(list(_IND_WORDS), right, {_IND_WORDS[1] if indep else _IND_WORDS[0]: 'k67.independent_product'})
    q = rf"\(P(A) = {_dec(pa)}\), \(P(B) = {_dec(pb)}\) and \(P(A\cap B) = {_dec(pab)}\). Are \(A\) and \(B\) independent?"
    s = (rf"\(P(A)\times P(B) = {_dec(pa)}\times {_dec(pb)} = {_dec(pa * pb)}\), which is {'equal to' if indep else 'not equal to'} "
         rf"\(P(A\cap B) = {_dec(pab)}\). So: {right.lower()}. Answer: <strong>{letter}</strong>")
    record('m67_s6_independent', pa=_num_key(pa), pb=_num_key(pb), pab=_num_key(pab))
    return q, s, 'Compare P(A and B) with P(A) × P(B).', 1, o, letter


@practice_kind('K486')
def pb6_total(tier):
    m = F(random.randint(3, 7), 10)
    d1, d2 = F(random.randint(1, 9), 100), F(random.randint(1, 9), 100)
    v = m * d1 + (1 - m) * d2
    q = (rf"Machine M makes \({_dec(m * 100)}\%\) of the items in a factory and machine N the rest. \({_dec(d1 * 100)}\%\) of M's items "
         rf"and \({_dec(d2 * 100)}\%\) of N's items are defective. Find the probability that an item chosen at random is defective.")
    s = (rf"Add the two paths of the tree that end in “defective”: \({_dec(m)}\times {_dec(d1)}+{_dec(1 - m)}\times {_dec(d2)} = "
         rf"{_dec(v)}\).")
    record('m67_s6_total', m=_num_key(m * 100), d1=_num_key(d1 * 100), d2=_num_key(d2 * 100))
    return _num(v, 'Multiply along each path that ends in the event, then add the paths.', 2,
                [(m * d1, 'k67.total_one_path')], q, s)


@practice_kind('K487')
def pb6_bayes(tier):
    m = F(random.randint(3, 7), 10)
    d1, d2 = F(random.randint(1, 9), 100), F(random.randint(1, 9), 100)
    pd = m * d1 + (1 - m) * d2
    v = m * d1 / pd
    q = (rf"Machine M makes \({_dec(m * 100)}\%\) of the items in a factory and machine N the rest. \({_dec(d1 * 100)}\%\) of M's items "
         rf"and \({_dec(d2 * 100)}\%\) of N's items are defective. An item is defective. Find the probability that M made it. "
         rf"Give an exact fraction.")
    s = (rf"\(P(D) = {_dec(m)}\times {_dec(d1)}+{_dec(1 - m)}\times {_dec(d2)} = {_dec(pd)}\). "
         rf"\(P(M\,|\,D) = \dfrac{{{_dec(m)}\times {_dec(d1)}}}{{{_dec(pd)}}} = {frac_tex(v)}\).")
    record('m67_s6_bayes', m=_num_key(m * 100), d1=_num_key(d1 * 100), d2=_num_key(d2 * 100))
    return _num(v, "Bayes: the path M then D, divided by all the paths that end in D.", 3, [(d1, 'k67.bayes_reversed')], q, s)


# =====================================================================================================================
# 5p_random_variables
# =====================================================================================================================

def _dist(n_vals=4, lo=0):
    xs = sorted(random.sample(range(lo, lo + 8), n_vals))
    while True:
        cuts = sorted(random.sample(range(1, 20), n_vals - 1))
        ps = [F(b - a, 20) for a, b in zip([0] + cuts, cuts + [20])]
        if all(p > 0 for p in ps):
            return xs, ps


def _dist_table(xs, ps, hide=None, name='X'):
    top = [f'\\({name} = x\\)'] + [f'\\({x}\\)' for x in xs]
    bot = ['\\(P(X = x)\\)'] + [('\\(p\\)' if i == hide else f'\\({_dec(p)}\\)') for i, p in enumerate(ps)]
    return table_html([top, bot])


@practice_kind('K489')
def rv6_missing(tier):
    xs, ps = _dist(random.choice((4, 5)))
    h = random.randrange(len(xs))
    q = f"The table gives the probability distribution of \\(X\\). Find \\(p\\).{_dist_table(xs, ps, hide=h)}"
    s = rf"The probabilities add up to 1: \(p = 1-({'+'.join(_dec(p) for i, p in enumerate(ps) if i != h)}) = {_dec(ps[h])}\)."
    rec = {f'p{i}': _num_key(p) for i, p in enumerate(ps) if i != h}
    record('m67_s6_missing', **rec)
    return _num(ps[h], 'The probabilities of a distribution add up to 1.', 1, [], q, s)


@practice_kind('K490')
def rv6_two_dice(tier):
    if tier == D_ and random.random() < 0.5:
        n = random.choice((3, 4, 5))
        tot = sum(range(1, n + 1))
        q = rf"\(X\) takes the values \(1, 2, \dots, {n}\) with \(P(X = x) = kx\). Find \(k\)."
        s = rf"The probabilities add up to 1: \(k(1+2+\dots+{n}) = {tot}k = 1\), so \(k = {frac_tex(F(1, tot))}\)."
        record('m67_s6_two_dice', form='kx', n=n)
        return _num(F(1, tot), 'Add all the probabilities and set the sum equal to 1.', 2, [(F(1, n), 'k67.k_equal_shares')], q, s)
    form = random.choice(('sum', 'diff', 'max')) if tier != F_ else 'sum'
    if form == 'sum':
        x = random.randint(2, 12)
        cnt = sum(1 for i in range(1, 7) for j in range(1, 7) if i + j == x)
        what = 'the sum of the two scores'
    elif form == 'diff':
        x = random.randint(0, 5)
        cnt = sum(1 for i in range(1, 7) for j in range(1, 7) if abs(i - j) == x)
        what = 'the difference between the larger and the smaller score'
    else:
        x = random.randint(1, 6)
        cnt = sum(1 for i in range(1, 7) for j in range(1, 7) if max(i, j) == x)
        what = 'the larger of the two scores'
    v = F(cnt, 36)
    q = rf"Two fair dice are thrown, and \(X\) is {what}. Find \(P(X = {x})\)."
    s = rf"Count the cells of the 6 × 6 table: \({cnt}\) of the 36 give \(X = {x}\), so \(P(X = {x}) = {frac_tex(v)}\)."
    record('m67_s6_two_dice', form=form, x=x)
    slips = [(F(1, 11), 'k67.prob_sums_equally_likely')] if form == 'sum' else []
    return _num(v, 'Make the 6 × 6 table of the 36 equally likely outcomes and count.', 2, slips, q, s)


@practice_kind('K491')
def rv6_cdf(tier):
    xs, ps = _dist(random.choice((4, 5)))
    if tier == F_ or random.random() < 0.5:
        j = random.randrange(1, len(xs) - 1)
        x = xs[j]
        label = str(x)
    else:
        j = random.randrange(0, len(xs) - 1)
        x = F(2 * xs[j] + 1, 2) if xs[j + 1] - xs[j] > 1 else F(xs[j])
        label = _num_tex(x)
    v = sum(p for xi, p in zip(xs, ps) if xi <= x)
    q = f"The table gives the distribution of \\(X\\). Find \\(F({label}) = P(X\\leq {label})\\).{_dist_table(xs, ps)}"
    s = rf"Add the probabilities of every value up to \({label}\): \(F({label}) = {_dec(v)}\)."
    rec = {f'x{i}': x_ for i, x_ in enumerate(xs)}
    rec.update({f'p{i}': _num_key(p) for i, p in enumerate(ps)})
    record('m67_s6_cdf', at=_num_key(F(x)), **rec, derived=('at',))
    point = next((p for xi, p in zip(xs, ps) if xi == x), None)
    return _num(v, 'F(x) = P(X ≤ x): add the probabilities of all the values up to x.', 1,
                [(point, 'k67.cdf_point')] if point is not None else [], q, s)


@practice_kind('K492')
def rv6_from_cdf(tier):
    xs, ps = _dist(random.choice((4, 5)))
    Fs, run = [], F(0)
    for p in ps:
        run += p
        Fs.append(run)
    j = random.randrange(1, len(xs))
    rows = [['\\(x\\)'] + [f'\\({x}\\)' for x in xs], ['\\(F(x)\\)'] + [f'\\({_dec(f)}\\)' for f in Fs]]
    q = f"The table gives the values of the cumulative distribution function \\(F\\) of \\(X\\) at the values of \\(X\\). Find \\(P(X = {xs[j]})\\).{table_html(rows)}"
    s = rf"The height of the jump at \({xs[j]}\): \(F({xs[j]})-F({xs[j - 1]}) = {_dec(Fs[j])}-{_dec(Fs[j - 1])} = {_dec(ps[j])}\)."
    rec = {f'x{i}': x_ for i, x_ in enumerate(xs)}
    rec.update({f'F{i}': _num_key(f) for i, f in enumerate(Fs)})
    record('m67_s6_from_cdf', at=xs[j], **rec)
    return _num(ps[j], 'P(X = x) is the jump of F at x: F(x) minus F at the value before.', 2, [(Fs[j], 'k67.cdf_not_jump')],
                q, s)


@practice_kind('K493')
def rv6_expectation(tier):
    xs, ps = _dist(random.choice((3, 4)) if tier == F_ else random.choice((4, 5)), lo=random.choice((0, 1, -2)))
    v = sum(x * p for x, p in zip(xs, ps))
    q = f"The table gives the distribution of \\(X\\). Find \\(E(X)\\).{_dist_table(xs, ps)}"
    terms = [rf"{x}\times {_dec(p)}" for x, p in zip(xs, ps)]
    s = (rf"\(E(X) = \sum x\,P(X = x)\) \(= {terms[0]}\) " + ' '.join(rf"\(+\,{t}\)".replace(r'+\,-', r'-\,') for t in terms[1:])
         + rf" \(= {_dec(v)}\).")
    rec = {f'x{i}': x_ for i, x_ in enumerate(xs)}
    rec.update({f'p{i}': _num_key(p) for i, p in enumerate(ps)})
    record('m67_s6_expectation', **rec)
    return _num(v, 'Multiply each value by its probability and add.', 1, [(F(sum(xs), len(xs)), 'k67.expectation_mean_values')],
                q, s)


@practice_kind('K494')
def rv6_fair_game(tier):
    prizes = sorted(random.sample((0, 1, 2, 5, 10, 20), 3))
    while True:
        a, b = random.randint(1, 18), random.randint(1, 18)
        if a + b < 20:
            break
    ps = [F(20 - a - b, 20), F(a, 20), F(b, 20)]
    ex = sum(x * p for x, p in zip(prizes, ps))
    rows = [['prize (€)'] + [str(x) for x in prizes], ['probability'] + [_dec(p) for p in ps]]
    if tier == F_:
        v = ex
        q = f"In a game, the prize \\(X\\) (in euros) has this distribution. What stake makes the game fair?{table_html(rows)}"
        s = rf"A fair stake equals the expected prize: \(E(X) = {_dec(ex)}\) euros."
        slips = []
        stake = None
    else:
        stake = random.choice((1, 2, 3, 5))
        v = ex - stake
        q = (f"In a game you pay \\({stake}\\) euros to play, and the prize \\(X\\) (in euros) has this distribution. Find the "
             f"expected gain of a player (it may be negative).{table_html(rows)}")
        s = rf"The gain is \(G = X-{stake}\), so \(E(G) = E(X)-{stake} = {_dec(ex)}-{stake} = {_dec(v)}\) euros."
        slips = [(ex, 'k67.gain_stake_missed')]
    rec = {f'x{i}': x_ for i, x_ in enumerate(prizes)}
    rec.update({f'p{i}': _num_key(p) for i, p in enumerate(ps)})
    if stake is not None:
        rec['stake'] = stake
    record('m67_s6_fair_game', **rec)
    return _num(v, 'The fair stake is E(X); the expected gain is E(X) minus the stake.', 2, slips, q, s)


@practice_kind('K495')
def rv6_variance(tier):
    xs, ps = _dist(random.choice((3, 4)))
    ex = sum(x * p for x, p in zip(xs, ps))
    ex2 = sum(x * x * p for x, p in zip(xs, ps))
    v = ex2 - ex * ex
    q = f"The table gives the distribution of \\(X\\). Find \\(\\mathrm{{Var}}(X)\\).{_dist_table(xs, ps)}"
    s = (rf"\(E(X) = {_dec(ex)}\) and \(E(X^2) = {_dec(ex2)}\), so \(\mathrm{{Var}}(X) = E(X^2)-E(X)^2\) \(= {_dec(ex2)}-{_dec(ex)}^2\) "
         rf"\(= {_dec(v)}\).")
    rec = {f'x{i}': x_ for i, x_ in enumerate(xs)}
    rec.update({f'p{i}': _num_key(p) for i, p in enumerate(ps)})
    record('m67_s6_variance', **rec)
    return _num(v, 'Var(X) = E(X²) − E(X)²: square each value, multiply by its probability and add, then subtract.', 2,
                [(ex2, 'k67.variance_mean_square'), (ex2 - ex, 'k67.variance_square_missed')], q, s)


# =====================================================================================================================
# 5p_binomial
# =====================================================================================================================

_BIN_SIT = (
    ('A coin is tossed 10 times and X is the number of heads.', True),
    ('A die is thrown 12 times and X is the number of sixes.', True),
    ('Cards are drawn one by one from a pack, without putting them back, until an ace appears; X is the number of draws.',
     False),
    ('Five sweets are taken without replacement from a bag of 3 red and 4 green sweets; X is the number of red sweets.',
     False),
    ('A pupil answers 20 multiple-choice questions at random, 4 options each; X is the number of right answers.', True),
    ('The heights of 30 pupils are measured; X is their mean height.', False),
)


@practice_kind('K498', concept=True)
def bn6_is_binomial(tier):
    yes = [t for t, b in _BIN_SIT if b]
    no = [t for t, b in _BIN_SIT if not b]
    right = random.choice(yes)
    texts = [right] + random.sample(no, 3)
    random.shuffle(texts)
    q = "Which situation gives a binomial random variable X?"
    s = ("A binomial X needs a fixed number of independent trials, each with two outcomes and the same probability of "
         "success. Drawing without replacement changes the probability, and a waiting time or a mean has no fixed number of "
         "successes. Answer: <strong>{L}</strong>")
    return choice(q, s, 'Check the four conditions: fixed n, two outcomes, the same p, independent trials.', 1, texts, right,
                  keep_order=True)


def _bp(n, p, k):
    return C(n, k) * p ** k * (1 - p) ** (n - k)


_PS = (F(1, 2), F(1, 4), F(3, 10), F(2, 5), F(1, 5), F(3, 5), F(7, 10), F(1, 10), F(1, 3), F(1, 6))


def _p_tex(p):
    return frac_tex(p) if p.denominator in (3, 6) else _dec(p)


@practice_kind('K499')
def bn6_exact(tier):
    n = random.randint(5, 10) if tier == F_ else random.randint(8, 20)
    p = random.choice(_PS)
    centre = round(float(n * p))
    k = min(n - 1, max(1, centre + random.randint(-2, 2)))
    v = _bp(n, p, k)
    q = (rf"\(X\sim B({n},\,{_p_tex(p)})\). Find \(P(X = {k})\), to 3 significant figures.")
    s = (rf"\(P(X = {k}) = {_binom(n, k)}\left({_p_tex(p)}\right)^{{{k}}}\left({_p_tex(1 - p)}\right)^{{{n - k}}} \approx {sig3(v)}\) "
         r"(binomial pdf on the GDC).")
    record('m67_s6_bin_exact', n=n, p=frac_key(p), k=k, derived=('p',))
    wrong = p ** k * (1 - p) ** (n - k)
    return practice(q, s, 'P(X = k) = C(n, k)pᵏ(1 − p)ⁿ⁻ᵏ: do not forget the number of paths C(n, k).', 2,
                    rounded_key(sig3(v)), atype='rounded', fmt='e.g. 0.215',
                    answer_slips=_slips((rounded_key(sig3(wrong)), 'k67.binom_coeff_missed')))


@practice_kind('K500')
def bn6_cumulative(tier):
    n = random.randint(10, 25)
    p = random.choice(_PS)
    form = random.choice(('le', 'ge')) if tier != D_ else random.choice(('ge', 'between'))
    centre = round(float(n * p))
    if form == 'le':
        k = min(n - 2, max(1, centre + random.randint(-2, 2)))
        v = sum(_bp(n, p, j) for j in range(0, k + 1))
        what = rf"P(X\leq {k})"
        how = rf"binomial cdf with \(n = {n}\), \(p = {_p_tex(p)}\), up to \({k}\)"
        slip = None
        rec = {'k': k}
    elif form == 'ge':
        k = min(n - 1, max(2, centre + random.randint(-2, 2)))
        v = 1 - sum(_bp(n, p, j) for j in range(0, k))
        what = rf"P(X\geq {k})"
        how = rf"\(1-P(X\leq {k - 1})\)"
        slip = 1 - sum(_bp(n, p, j) for j in range(0, k + 1))
        rec = {'k': k}
    else:
        a = max(1, centre - random.randint(1, 3))
        b = min(n - 1, centre + random.randint(1, 3))
        v = sum(_bp(n, p, j) for j in range(a, b + 1))
        what = rf"P({a}\leq X\leq {b})"
        how = rf"\(P(X\leq {b})-P(X\leq {a - 1})\)"
        slip = sum(_bp(n, p, j) for j in range(a + 1, b + 1))
        rec = {'a': a, 'b': b}
    q = rf"\(X\sim B({n},\,{_p_tex(p)})\). Use your GDC to find \({what}\), to 3 significant figures."
    s = rf"\({what}\) = {how} \(\approx {sig3(v)}\)."
    record('m67_s6_bin_cum', form=form, n=n, p=frac_key(p), **rec, derived=('p',))
    slips = [(rounded_key(sig3(slip)), 'k67.binom_at_least_off_by_one')] if slip is not None else []
    return practice(q, s, 'Write it with ≤ only: P(X ≥ k) = 1 − P(X ≤ k − 1).', 2, rounded_key(sig3(v)), atype='rounded',
                    fmt='e.g. 0.215', answer_slips=_slips(*slips))


@practice_kind('K501')
def bn6_at_least_one(tier):
    while True:
        p = random.choice((F(1, 10), F(1, 20), F(1, 6), F(1, 4), F(3, 100), F(1, 5), F(2, 25)))
        c = random.choice((F(9, 10), F(95, 100), F(99, 100), F(3, 4)))
        n = math.ceil(math.log(1 - float(c)) / math.log(1 - float(p)))
        exact = 1 - (1 - p) ** n
        if exact >= c and 1 - (1 - p) ** (n - 1) < c:
            break
    q = (rf"Each trial succeeds with probability \({_p_tex(p)}\). Find the smallest number \(n\) of trials such that the "
         rf"probability of at least one success is at least \({_dec(c)}\).")
    s = (rf"\(1-(1-{_p_tex(p)})^n\geq {_dec(c)}\), so \(({_p_tex(1 - p)})^n\leq {_dec(1 - c)}\). Take ln and divide by "
         rf"\(\ln {_p_tex(1 - p)}<0\) (the sign turns round): \(n\geq {rounded(math.log(1 - float(c)) / math.log(1 - float(p)), 2)}\), "
         rf"so \(n = {n}\).")
    record('m67_s6_at_least_one', p=frac_key(p), c=_num_key(c), derived=('p',))
    return _num(n, 'P(at least one) = 1 − (1 − p)ⁿ; solve with ln and round n up.', 3, [(n - 1, 'k67.at_least_round_down')],
                q, s)


@practice_kind('K502')
def bn6_mean_var(tier):
    n = random.choice((10, 20, 25, 30, 40, 50, 60, 100))
    p = random.choice((F(1, 2), F(1, 4), F(1, 5), F(3, 10), F(2, 5), F(1, 10)))
    ask = 'mean' if tier == F_ else random.choice(('var', 'mean'))
    if ask == 'mean':
        v = n * p
        q = rf"\(X\sim B({n},\,{_dec(p)})\). Find \(E(X)\)."
        s = rf"\(E(X) = np = {n}\times {_dec(p)} = {_dec(v)}\)."
        slips = []
    else:
        v = n * p * (1 - p)
        q = rf"\(X\sim B({n},\,{_dec(p)})\). Find \(\mathrm{{Var}}(X)\)."
        s = rf"\(\mathrm{{Var}}(X) = np(1-p) = {n}\times {_dec(p)}\times {_dec(1 - p)} = {_dec(v)}\)."
        slips = [(n * p, 'k67.binom_var_mean')]
    record('m67_s6_bin_mean', ask=ask, n=n, p=_num_key(p))
    return _num(v, 'For X ~ B(n, p): E(X) = np and Var(X) = np(1 − p).', 1, slips, q, s)


@practice_kind('K503')
def bn6_mode(tier):
    while True:
        n = random.randint(8, 30)
        p = random.choice((F(1, 4), F(3, 10), F(2, 5), F(1, 5), F(7, 20), F(3, 20), F(1, 3), F(1, 6)))
        t = (n + 1) * p
        if t.denominator != 1:
            mode = math.floor(t)
            near = round(float(n * p))
            break
    q = rf"\(X\sim B({n},\,{_p_tex(p)})\). Find the most likely value of \(X\)."
    s = (rf"\((n+1)p = {_num_tex(t)}\) is not a whole number, so the most likely value is the whole number just below it, "
         rf"\({mode}\) (check with the GDC table of \(P(X = k)\) next to \(np = {_num_tex(n * p)}\)).")
    record('m67_s6_bin_mode', n=n, p=frac_key(p), derived=('p',))
    return _num(mode, 'Look at the GDC table of P(X = k) for the whole numbers next to np, and take the largest.', 2,
                [(near, 'k67.mode_rounded_np')] if near != mode else [], q, s)


@practice_kind('K504')
def bn6_poisson(tier):
    n = random.choice((100, 200, 250, 400, 500, 1000))
    p = random.choice((F(1, 100), F(1, 200), F(1, 50), F(3, 1000), F(1, 250), F(1, 125)))
    lam = n * p
    k = random.randint(0, 5)
    v = math.exp(-float(lam)) * float(lam) ** k / math.factorial(k)
    q = (rf"\(X\sim B({n},\,{_dec(p)})\). Use the Poisson approximation to find \(P(X = {k})\), to 3 significant figures.")
    s = (rf"\(n\) is large and \(p\) small: \(\lambda = np = {_num_tex(lam)}\). \(P(X = {k})\approx e^{{-\lambda}}\dfrac{{\lambda^{{{k}}}}}{{{k}!}} "
         rf"\approx {sig3(v)}\).")
    record('m67_s6_poisson', n=n, p=_num_key(p), k=k)
    slips = [(rounded_key(sig3(math.exp(-float(lam)) * float(lam) ** k)), 'k67.poisson_factorial')] if k > 1 else []
    return practice(q, s, 'λ = np; then P(X = k) ≈ e^(−λ)λᵏ/k! (Poisson pdf on the GDC).', 2, rounded_key(sig3(v)),
                    atype='rounded', fmt='e.g. 0.180', answer_slips=_slips(*slips))


# =====================================================================================================================
# Phase 4b: the second wave (K466 K474 K488 K496 K497 K505)
# =====================================================================================================================

def _digit_numbers(digits, k, cond, repeat=False):
    """The k-digit numbers made from the digits (no first 0) that meet the condition, counted one by one."""
    from itertools import permutations, product
    pool = product(digits, repeat=k) if repeat else permutations(digits, k)
    test = {'even': lambda n: n % 2 == 0, 'odd': lambda n: n % 2 == 1, 'gt500': lambda n: n > 500,
            'gt5000': lambda n: n > 5000}[cond]
    return sum(1 for t in pool if t[0] != 0 and test(int(''.join(map(str, t)))))


@practice_kind('K466')
def co6_digits(tier):
    if tier == I_:
        digits = sorted(random.sample(range(1, 10), random.choice((5, 6))))
        k = 3
        cond = random.choice(('even', 'odd'))
        if not any(d % 2 == (0 if cond == 'even' else 1) for d in digits):
            digits[0] = 2 if cond == 'even' else 1
            digits = sorted(set(digits))
    else:
        digits = sorted([0] + random.sample(range(1, 10), random.choice((4, 5))))
        k = random.choice((3, 4))
        cond = 'gt500' if k == 3 else 'gt5000'
        if max(digits) < 5:
            digits[-1] = random.choice((5, 7, 8))
            digits = sorted(set(digits))
    v = _digit_numbers(digits, k, cond)
    words = {'even': 'even', 'odd': 'odd', 'gt500': 'greater than 500', 'gt5000': 'greater than 5000'}[cond]
    d_tex = ', '.join(str(d) for d in digits)
    q = (rf"How many \({k}\)-digit numbers that are {words} can be made from the digits \({d_tex}\), if no digit is used "
         r"twice?")
    if cond in ('even', 'odd'):
        good = [d for d in digits if d % 2 == (0 if cond == 'even' else 1)]
        s = (rf"Fill the last place first: \({len(good)}\) {cond} digits. Then the first place: \({len(digits) - 1}\) digits "
             rf"left, then \({len(digits) - 2}\) for the middle. \({len(good)}\times {len(digits) - 1}\times "
             rf"{len(digits) - 2} = {v}\).")
    else:
        big = [d for d in digits if d >= 5]
        s = (rf"Fill the first place first: it must be \(5\) or more, \({len(big)}\) choices. The other "
             rf"\({k - 1}\) places take the other digits in order: "
             rf"\({len(big)}\times {_perm(len(digits) - 1, k - 1)} = {v}\).")
    record('m67_s6_digits', digits=','.join(map(str, digits)), k=k, cond=cond)
    slips = [(_digit_numbers(digits, k, cond, repeat=True), 'k67.count_repeats_allowed'),
             (P(len(digits), k) - (P(len(digits) - 1, k - 1) if 0 in digits else 0), 'k67.count_condition_ignored')]
    return _num(v, 'Fill the place with the condition first (the last digit, or the first), then the others.', 2,
                [(sl, n) for sl, n in slips if sl != v], q, s)


@practice_kind('K474')
def cb6_cards(tier):
    if random.random() < 0.5:
        m, w, k = random.randint(5, 8), random.randint(4, 7), random.choice((4, 5))
        r = 2
        v = sum(C(w, j) * C(m, k - j) for j in range(r, k))
        q = (rf"A committee of \({k}\) is chosen from \({m}\) men and \({w}\) women. How many committees have at least "
             rf"\({r}\) women and at least one man?")
        cases = r'\) \(+\,'.join(rf"{_binom(w, j)}{_binom(m, k - j)}" for j in range(r, k))
        s = (rf"Split into cases by the number of women, from \({r}\) to \({k - 1}\) (at least one man): "
             rf"\({cases}\) \(= {v}\).")
        record('m67_s6_cards', form='committee', m=m, w=w, k=k, r=r)
        slips = [(C(w, r) * C(m, k - r), 'k67.cases_one_case'), (C(w, r) * C(m + w - r, k - r), 'k67.at_least_overcount')]
    else:
        n, a = 5, random.choice((1, 2))
        v = sum(C(4, a) * C(4, j) * C(44, n - a - j) for j in range(1, n - a + 1) if j <= 4)
        q = (rf"A hand of \({n}\) cards is dealt from a pack of \(52\). How many hands contain exactly \({a}\) "
             rf"{'ace' if a == 1 else 'aces'} and at least one king?")
        cases = r'\) \(+\,'.join(rf"{_binom(4, a)}{_binom(4, j)}{_binom(44, n - a - j)}" for j in range(1, n - a + 1)
                                  if j <= 4)
        s = (rf"Split into cases by the number of kings (1, 2, …); the other cards come from the \(44\) that are neither "
             rf"aces nor kings: \({cases}\) \(= {v}\).")
        record('m67_s6_cards', form='cards', n=n, a=a)
        slips = [(C(4, a) * C(4, 1) * C(44, n - a - 1), 'k67.cases_one_case'),
                 (C(4, a) * C(4, 1) * C(47, n - a - 1), 'k67.at_least_overcount')]
    return _num(v, 'Split “at least” into separate cases (exactly 1, exactly 2, …), count each, and add.', 3, slips, q, s)


@practice_kind('K488')
def pb6_independent_value(tier):
    while True:
        pa = F(random.randint(1, 9), 10)
        pb = F(random.choice((1, 2, 3, 4, 5, 6, 7, 8, 9)), 10) if tier == I_ else F(random.randint(1, 19), 20)
        if pa != pb:
            break
    if tier == I_:
        pab = pa * pb
        q = (rf"\(P(A) = {_dec(pa)}\) and \(P(A\cap B) = {_dec(pab)}\). Find \(P(B)\) so that \(A\) and \(B\) are "
             rf"independent.")
        s = rf"Independent: \(P(A\cap B) = P(A)\,P(B)\), so \(P(B) = \dfrac{{{_dec(pab)}}}{{{_dec(pa)}}} = {_dec(pb)}\)."
        record('m67_s6_independent_value', form='inter', pa=_num_key(pa), pab=_num_key(pab))
        slips = [(pab * pa, 'k67.independent_multiply')]
    else:
        pu = pa + pb - pa * pb
        q = (rf"\(P(A) = {_dec(pa)}\) and \(P(A\cup B) = {_dec(pu)}\). Find \(P(B)\) so that \(A\) and \(B\) are "
             rf"independent.")
        s = (rf"\(P(A\cup B) = P(A)+P(B)-P(A)\,P(B)\) when they are independent: \({_dec(pu)} = {_dec(pa)}+P(B)"
             rf"(1-{_dec(pa)})\), so \(P(B) = \dfrac{{{_dec(pu - pa)}}}{{{_dec(1 - pa)}}} = {_dec(pb)}\).")
        record('m67_s6_independent_value', form='union', pa=_num_key(pa), pu=_num_key(pu))
        slips = [(pu - pa, 'k67.independent_union_no_overlap')]
    return _num(pb, 'Independent means P(A ∩ B) = P(A) × P(B): write the equation and solve for P(B).', 2, slips, q, s)


@practice_kind('K496')
def rv6_sd(tier):
    import sympy as sp
    from generators.eursc.maths67_kinds_tools import key, tex
    while True:
        xs, ps = _dist(random.choice((3, 4)), lo=random.choice((0, 1)))
        ex = sum(x * p for x, p in zip(xs, ps))
        ex2 = sum(x * x * p for x, p in zip(xs, ps))
        var = ex2 - ex * ex
        sd = sp.sqrt(sp.Rational(var.numerator, var.denominator))
        if not sd.is_Rational and var > 0:
            break
    q = (f"The table gives the distribution of \\(X\\). Find the standard deviation \\(\\sigma(X)\\). Give the exact "
         f"value.{_dist_table(xs, ps)}")
    s = (rf"\(E(X) = {_dec(ex)}\) and \(E(X^2) = {_dec(ex2)}\), so \(\mathrm{{Var}}(X) = {_dec(ex2)}-{_dec(ex)}^2 = "
         rf"{frac_tex(var)}\) and \(\sigma(X) = \sqrt{{\mathrm{{Var}}(X)}} = {tex(sd)}\).")
    rec = {f'x{i}': x_ for i, x_ in enumerate(xs)}
    rec.update({f'p{i}': _num_key(p) for i, p in enumerate(ps)})
    record('m67_s6_sd', **rec)
    return practice(q, s, 'σ(X) is the square root of Var(X) = E(X²) − E(X)².', 2, key(sd), atype='exact_value',
                    fmt='e.g. √21/5', answer_slips=_slips((_num_key(var), 'k67.sd_is_variance'),
                                                         (key(sp.sqrt(sp.Rational(ex2.numerator, ex2.denominator))),
                                                          'k67.sd_mean_square')))


@practice_kind('K497')
def rv6_linear(tier):
    a = random.choice((2, 3, -2, -3, 4, 5))
    b = random.choice((1, -4, 5, 10, -3, 7))
    given = random.choice(('var', 'sd'))
    if given == 'var':
        var = F(random.randint(5, 60), random.choice((1, 2, 4, 5, 10)))
        v = a * a * var
        q = rf"\(\mathrm{{Var}}(X) = {_dec(var)}\). Find \(\mathrm{{Var}}({a}X{b:+d})\)."
        s = (rf"Adding \({b}\) moves every value and does not change the spread; multiplying by \({a}\) multiplies the "
             rf"variance by \({a}^2 = {a * a}\): \(\mathrm{{Var}}({a}X{b:+d}) = {a * a}\times {_dec(var)} = {_dec(v)}\).")
        slips = [(a * var, 'k67.var_linear_a_not_squared'), (a * a * var + b, 'k67.var_linear_b_added')]
        record('m67_s6_var_linear', given=given, a=a, b=b, value=_num_key(var))
    else:
        sd = F(random.randint(2, 40), random.choice((1, 2, 5, 10)))
        v = abs(a) * sd
        q = rf"\(\sigma(X) = {_dec(sd)}\). Find \(\sigma({a}X{b:+d})\)."
        s = (rf"Adding \({b}\) does not change the spread; multiplying by \({a}\) multiplies the standard deviation by "
             rf"\(|{a}| = {abs(a)}\): \(\sigma({a}X{b:+d}) = {abs(a)}\times {_dec(sd)} = {_dec(v)}\).")
        slips = [(a * a * sd, 'k67.sd_linear_squared'), (abs(a) * sd + b, 'k67.var_linear_b_added')]
        if a < 0:
            slips.append((a * sd, 'k67.sd_linear_negative'))
        record('m67_s6_var_linear', given=given, a=a, b=b, value=_num_key(sd))
    return _num(v, 'Var(aX + b) = a²Var(X) and σ(aX + b) = |a|σ(X): the + b does not change the spread.', 2, slips, q,
                s)


@practice_kind('K505')
def bn6_find_n_p(tier):
    while True:
        p = random.choice((F(1, 5), F(1, 4), F(2, 5), F(1, 2), F(3, 5), F(3, 4), F(4, 5), F(1, 10)))
        n = random.choice((10, 12, 15, 16, 20, 24, 25, 30, 40, 50, 60, 80, 100))
        mean, var = n * p, n * p * (1 - p)
        if mean.denominator in (1, 2, 4, 5, 10) and var.denominator in (1, 2, 4, 5, 10, 20, 25, 50, 100):
            break
    ask = random.choice(('n', 'p'))
    q = rf"\(X\sim B(n,\,p)\) with \(E(X) = {_dec(mean)}\) and \(\mathrm{{Var}}(X) = {_dec(var)}\). Find \({ask}\)."
    s = (rf"\(\dfrac{{\mathrm{{Var}}(X)}}{{E(X)}} = \dfrac{{np(1-p)}}{{np}} = 1-p = {_dec(var / mean)}\), so "
         rf"\(p = {_dec(p)}\)" + (rf" and \(n = \dfrac{{E(X)}}{{p}} = \dfrac{{{_dec(mean)}}}{{{_dec(p)}}} = {n}\)."
                                  if ask == 'n' else '.'))
    record('m67_s6_find_n_p', ask=ask, mean=_num_key(mean), var=_num_key(var))
    q_ = var / mean
    if ask == 'n':
        slips = [(mean / q_ if q_ else None, 'k67.find_np_q_for_p')]
        v = n
    else:
        slips = [(q_, 'k67.find_np_q_for_p')]
        v = p
    return _num(v, 'Divide Var(X) by E(X): np(1 − p)/np = 1 − p.', 3, [(sl, nt) for sl, nt in slips if sl is not None], q,
                s)
