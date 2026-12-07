"""Solvers for the S6 5P counting and probability kinds (counting, combinations, the binomial theorem, probability,
random variables, the binomial distribution), from the recorded inputs only.

See ``solvers_eursc_maths67`` for the rules and the atoms. Every function here is written from the maths and imports
nothing from the generators. Counts are worked out by listing or by brute force where that is small enough (the
arrangements of a word, the cells of two dice, committees), probabilities with Fractions.
"""
from __future__ import annotations

import itertools
import math
import re
from fractions import Fraction

import sympy

from . import core
from .registry import fr, solver
from .solvers_eursc_maths67 import approx_sf, read_value, typed_slip

F = Fraction
C = math.comb


def P(n, k):
    return math.perm(n, k)


# ---------------------------------------------------------------------------------------------------------------------
# 5p_counting
# ---------------------------------------------------------------------------------------------------------------------

def _digits_count(n, rep, first_zero=False):
    """n-digit numbers from 0-9 (first digit not 0 unless first_zero), with or without repeats: by stages."""
    total = 1
    used = 0
    for pos in range(n):
        choices = 10 - (used if not rep else 0)
        if pos == 0 and not first_zero:
            choices -= 1
        total *= choices
        used += 1
    return total


@solver('m67_s6_stages')
def _stages(form, a=None, b=None, c=None, n=None, rep=None):
    if form == 'menu':
        return [F(len(list(itertools.product(range(int(a)), range(int(b)), range(int(c))))))]
    return [F(_digits_count(int(n), bool(int(rep))))]


@typed_slip('k67.count_add_stages', 'm67_s6_stages')
def _slip_add_stages(i):
    return [fr(i['a']) + fr(i['b']) + fr(i['c'])] if i['form'] == 'menu' else []


@typed_slip('k67.count_first_digit', 'm67_s6_stages')
def _slip_first_digit(i):
    return [F(_digits_count(int(i['n']), bool(int(i['rep'])), True))] if i['form'] == 'digits' else []


def _restriction(i, complement=False):
    form = i['form']
    if form == 'digit':
        k, d = int(i['k']), int(i['d'])
        codes = list(itertools.product(range(10), repeat=k))
        none = sum(1 for c in codes if d not in c)
        return none if complement else len(codes) - none
    if form == 'officers':
        m, w, k = int(i['m']), int(i['w']), int(i['k'])
        none = P(m, k)
        return none if complement else P(m + w, k) - none
    n, k = int(i['n']), int(i['k'])
    none = P(n - 1, k)
    return none if complement else P(n, k) - none


@solver('m67_s6_restriction')
def _restriction_solver(**i):
    return [F(_restriction(i))]


@typed_slip('k67.count_complement_missed', 'm67_s6_restriction')
def _slip_restriction(i):
    return [F(_restriction(i, True))]


@solver('m67_s6_cases')
def _cases(p, r, d, form=None, e=None):
    base = int(p) * int(d) + int(r) * int(d)
    return [F(base * (int(e) + 1))] if form == 'optional' else [F(base)]


@typed_slip('k67.count_or_multiply', 'm67_s6_cases')
def _slip_cases(i):
    extra = int(i['e']) + 1 if i.get('form') == 'optional' else 1
    return [F(int(i['p']) * int(i['r']) * int(i['d']) * extra)]


@typed_slip('k67.count_option_none', 'm67_s6_cases')
def _slip_cases_none(i):
    if i.get('form') != 'optional':
        return []
    return [F((int(i['p']) + int(i['r'])) * int(i['d']) * int(i['e']))]


@solver('m67_s6_factorial')
def _factorial(form, n=None, k=None, N=None):
    if form == 'value':
        return [F(math.factorial(int(n)), math.factorial(int(n) - int(k)))]
    m = sympy.Symbol('m')
    sols = [s for s in sympy.solve(m * (m - 1) - int(N), m) if s.is_integer and s >= 2]
    if len(sols) != 1:
        raise core.Cannot('no natural solution')
    return [F(int(sols[0]))]


@typed_slip('k67.factorial_subtract', 'm67_s6_factorial')
def _slip_fact_sub(i):
    return [F(math.factorial(int(i['n']) - (int(i['n']) - int(i['k']))))] if i['form'] == 'value' else []


@typed_slip('k67.factorial_negative_root', 'm67_s6_factorial')
def _slip_fact_neg(i):
    if i['form'] != 'solve':
        return []
    m = sympy.Symbol('m')
    return [F(int(s)) for s in sympy.solve(m * (m - 1) - int(i['N']), m) if s < 0]


@solver('m67_s6_perm')
def _perm(form, n, k):
    n, k = int(n), int(k)
    if form == 'fixed':
        return [F(P(n - 1, k - 1))]
    return [F(len(list(itertools.permutations(range(n), k))))]


@typed_slip('k67.perm_combination', 'm67_s6_perm')
def _slip_perm_comb(i):
    return [F(C(int(i['n']), int(i['k'])))]


@typed_slip('k67.perm_condition_ignored', 'm67_s6_perm')
def _slip_perm_cond(i):
    return [F(P(int(i['n']), int(i['k'])))]


def _blocks(n, m, apart):
    people = range(n)
    together = 0
    for perm in itertools.permutations(people):
        pos = [perm.index(j) for j in range(m)]
        if max(pos) - min(pos) == m - 1:
            together += 1
    return math.factorial(n) - together if apart else together


@solver('m67_s6_blocks')
def _blocks_solver(n, m, apart):
    n, m = int(n), int(m)
    if n > 8:
        raise core.Cannot('too many to list')
    return [F(_blocks(n, m, bool(int(apart))))]


@typed_slip('k67.block_inner_order', 'm67_s6_blocks')
def _slip_block_inner(i):
    n, m = int(i['n']), int(i['m'])
    return [F(_blocks(n, m, False), math.factorial(m))]


@typed_slip('k67.count_complement_missed', 'm67_s6_blocks')
def _slip_block_comp(i):
    return [F(_blocks(int(i['n']), int(i['m']), False))]


def _arrangements(word):
    total = math.factorial(len(word))
    for ch in set(word):
        total //= math.factorial(word.count(ch))
    return total


@solver('m67_s6_identical')
def _identical(form, word_word=None, p=None, r=None):
    if form == 'grid':
        return [F(_arrangements('R' * int(p) + 'U' * int(r)))]
    if len(word_word) <= 8:
        return [F(len(set(itertools.permutations(word_word))))]
    return [F(_arrangements(word_word))]


@typed_slip('k67.identical_ignored', 'm67_s6_identical')
def _slip_identical(i):
    n = int(i['p']) + int(i['r']) if i['form'] == 'grid' else len(i['word_word'])
    return [F(math.factorial(n))]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_combinations
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_s6_choose')
def _choose(n, k):
    return [F(len(list(itertools.combinations(range(int(n)), int(k)))))]


@typed_slip('k67.comb_order_counted', 'm67_s6_choose')
def _slip_choose(i):
    return [F(P(int(i['n']), int(i['k'])))]


@solver('m67_s6_must_in')
def _must_in(form, n=None, k=None, p=None, r=None):
    if form == 'must':
        n, k = int(n), int(k)
        return [F(sum(1 for c in itertools.combinations(range(n), k) if 0 in c))]
    if form == 'arrange':
        return [F(P(int(n), int(k)))]
    return [F(C(int(p) + int(r), int(p)))]


@typed_slip('k67.must_in_ignored', 'm67_s6_must_in')
def _slip_must(i):
    return [F(C(int(i['n']), int(i['k'])))] if i['form'] == 'must' else []


@typed_slip('k67.choose_not_arranged', 'm67_s6_must_in')
def _slip_not_arranged(i):
    return [F(C(int(i['n']), int(i['k'])))] if i['form'] == 'arrange' else []


@typed_slip('k67.grid_each_step', 'm67_s6_must_in')
def _slip_grid(i):
    return [F(2 ** (int(i['p']) + int(i['r'])))] if i['form'] == 'grid' else []


@solver('m67_s6_comb_eq')
def _comb_eq(k, N):
    k, N = int(k), int(N)
    sols = [n for n in range(k, 200) if C(n, k) == N]
    if len(sols) != 1:
        raise core.Cannot('not one n')
    return [F(sols[0])]


@typed_slip('k67.factorial_negative_root', 'm67_s6_comb_eq')
def _slip_comb_neg(i):
    m = sympy.Symbol('m')
    return [F(int(s)) for s in sympy.solve(m * (m - 1) / 2 - int(i['N']), m) if s < 0] if int(i['k']) == 2 else []


@solver('m67_s6_groups')
def _groups(form, **i):
    if form == 'two':
        return [F(C(int(i['a']), int(i['i'])) * C(int(i['b']), int(i['j'])))]
    n, g1, g2 = int(i['n']), int(i['g1']), int(i['g2'])
    return [F(math.factorial(n), math.factorial(g1) * math.factorial(g2) * math.factorial(n - g1 - g2))]


@typed_slip('k67.groups_add', 'm67_s6_groups')
def _slip_groups_add(i):
    return [F(C(int(i['a']), int(i['i'])) + C(int(i['b']), int(i['j'])))] if i['form'] == 'two' else []


@typed_slip('k67.groups_k_not_split', 'm67_s6_groups')
def _slip_groups_k(i):
    if i['form'] != 'two':
        return []
    return [F(C(int(i['a']), int(i['i'])) * C(int(i['b']), int(i['i']) + int(i['j'])))]


@typed_slip('k67.groups_not_left', 'm67_s6_groups')
def _slip_groups_left(i):
    return [F(C(int(i['n']), int(i['g1'])) * C(int(i['n']), int(i['g2'])))] if i['form'] == 'split' else []


def _at_least(i, at_least):
    m, w, k = int(i['m']), int(i['w']), int(i['k'])
    people = ['m'] * m + ['w'] * w
    return sum(1 for c in itertools.combinations(range(m + w), k) if sum(people[j] == 'w' for j in c) >= at_least)


@solver('m67_s6_at_least')
def _at_least_solver(form, m, w, k):
    i = {'m': m, 'w': w, 'k': k}
    if form == 'most1':                         # at most one woman: all minus at least two
        return [F(C(int(m) + int(w), int(k)) - _at_least(i, 2))]
    return [F(_at_least(i, 1 if form == 'one' else 2))]


@typed_slip('k67.at_most_missing_case', 'm67_s6_at_least')
def _slip_atm_missing(i):
    return [F(int(i['w']) * C(int(i['m']), int(i['k']) - 1))] if i['form'] == 'most1' else []


@typed_slip('k67.at_most_as_at_least', 'm67_s6_at_least')
def _slip_atm_as_atl(i):
    return [F(_at_least(i, 1))] if i['form'] == 'most1' else []


@typed_slip('k67.count_complement_missed', 'm67_s6_at_least')
def _slip_atl_comp(i):
    return [F(C(int(i['m']), int(i['k'])))] if i['form'] == 'one' else []


@typed_slip('k67.at_least_double_count', 'm67_s6_at_least')
def _slip_atl_double(i):
    return [F(int(i['w']) * C(int(i['m']) + int(i['w']) - 1, int(i['k']) - 1))] if i['form'] == 'one' else []


@typed_slip('k67.at_least_one_case', 'm67_s6_at_least')
def _slip_atl_one(i):
    return [F(_at_least(i, 1))] if i['form'] == 'two' else []


@solver('m67_s6_repetition')
def _repetition(n, k, form=None):
    n, k = int(n), int(k)
    if form == 'pos':                           # every unknown at least 1: count the solutions directly
        return [F(sum(1 for c in itertools.product(range(1, k + 1), repeat=n) if sum(c) == k))]
    return [F(len(list(itertools.combinations_with_replacement(range(n), k))))]


@typed_slip('k67.repetition_bars', 'm67_s6_repetition')
def _slip_bars(i):
    if i.get('form') == 'pos':
        return []
    return [F(C(int(i['n']) + int(i['k']), int(i['k'])))]


@typed_slip('k67.repetition_at_least_one', 'm67_s6_repetition')
def _slip_rep_pos(i):
    return [F(C(int(i['n']) + int(i['k']) - 1, int(i['k'])))] if i.get('form') == 'pos' else []


# ---------------------------------------------------------------------------------------------------------------------
# 5p_binomial_theorem
# ---------------------------------------------------------------------------------------------------------------------

def _pascal_row(n):
    row = [1]
    for _ in range(n):
        row = [1] + [a + b for a, b in zip(row, row[1:])] + [1]
    return row


@solver('m67_s6_pascal')
def _pascal(n, k, rows=1):
    return [F(_pascal_row(int(n) + int(rows))[int(k)])]


@typed_slip('k67.pascal_one_term', 'm67_s6_pascal')
def _slip_pascal(i):
    return [F(_pascal_row(int(i['n']))[int(i['k'])])] if int(i.get('rows', 1)) == 1 else []


@typed_slip('k67.pascal_one_row', 'm67_s6_pascal')
def _slip_pascal_row(i):
    return [F(_pascal_row(int(i['n']) + 1)[int(i['k'])])] if int(i.get('rows', 1)) == 2 else []


_FACT = re.compile(r'\(([^()]*)\)!|(\d+)!')


def factorial_value(text, n, k):
    """The value of a factorial expression such as (n!)/((k-1)! (n-k)!) at whole numbers n and k."""
    from .latex import plain
    t = plain(str(text)).replace('\\', '').replace('n', str(n)).replace('k', str(k))
    while True:
        m = _FACT.search(t)
        if not m:
            break
        inner = m.group(1) if m.group(1) is not None else m.group(2)
        v = read_value(inner)
        if not v.is_Integer or v < 0:
            raise core.Cannot('not a factorial of a natural number')
        t = t[:m.start()] + f'({math.factorial(int(v))})' + t[m.end():]
    t = re.sub(r'\)\s+\(', ')*(', t)
    return read_value(t)


_TESTS = ((5, 2), (7, 3), (6, 1), (8, 3))


def gap_ok(text):
    """True when the option equals k·C(n, k) at the test values (the gap of the proof)."""
    try:
        return all(factorial_value(text, n, k) == k * C(n, k) for n, k in _TESTS)
    except (core.Cannot, TypeError, ValueError, ZeroDivisionError):
        return False


@solver('m67_s6_factorial_proof')
def _factorial_proof(form):
    return [core.Pick(gap_ok, 'the missing step')]


@solver('m67_s6_coefficient')
def _coefficient(n, a, b, r):
    x = sympy.Symbol('x')
    poly = sympy.expand((int(a) * x + int(b)) ** int(n))
    return [F(int(poly.coeff(x, int(r))))]


@typed_slip('k67.binom_coeff_only', 'm67_s6_coefficient')
def _slip_coeff_only(i):
    return [F(C(int(i['n']), int(i['r'])))]


@typed_slip('k67.binom_powers_missed', 'm67_s6_coefficient')
def _slip_coeff_powers(i):
    return [F(C(int(i['n']), int(i['r'])) * int(i['a']) ** int(i['r']))]


@solver('m67_s6_sigma')
def _sigma(form, **i):
    k = sympy.Symbol('k', integer=True)
    if form == 'lin':
        v = sympy.summation(int(i['a']) * k + int(i['b']), (k, 1, int(i['m'])))
    elif form == 'sq':
        v = sympy.summation(k ** 2 + int(i['c']), (k, 0, int(i['m'])))
    else:
        r = fr(i['r'])
        v = sympy.summation(int(i['c']) * sympy.Rational(r.numerator, r.denominator) ** k, (k, 0, sympy.oo))
    return [F(int(sympy.nsimplify(v).p), int(sympy.nsimplify(v).q))]


@typed_slip('k67.sigma_terms_count', 'm67_s6_sigma')
def _slip_sigma_terms(i):
    return [F(sum(int(i['a']) * k + int(i['b']) for k in range(1, int(i['m']))))] if i['form'] == 'lin' else []


@typed_slip('k67.sigma_start_index', 'm67_s6_sigma')
def _slip_sigma_start(i):
    if i['form'] == 'sq':
        return [F(sum(k * k + int(i['c']) for k in range(1, int(i['m']) + 1)))]
    if i['form'] == 'geo':
        r = fr(i['r'])
        return [int(i['c']) * r / (1 - r)]
    return []


@solver('m67_s6_general_term')
def _general_term(n, a, b, r):
    x = sympy.Symbol('x', positive=True)
    e = sympy.expand((int(a) * x + int(b) / x) ** int(n))
    return [F(int(e.coeff(x, int(r))))]


@typed_slip('k67.general_term_k', 'm67_s6_general_term')
def _slip_general(i):
    n, a, b, r = (int(i[v]) for v in ('n', 'a', 'b', 'r'))
    return [F(C(n, r) * a ** (n - r) * b ** r)] if 0 < r <= n else []


@solver('m67_s6_binom_use')
def _binom_use(n, x=None, a=None, b=None):
    n = int(n)
    if a is not None:                           # Σ C(n, k) a^(n−k) b^k
        return [F(sum(C(n, k) * int(a) ** (n - k) * int(b) ** k for k in range(n + 1)))]
    x = int(x)
    return [F(sum(C(n, k) * x ** k for k in range(n + 1)))]


@typed_slip('k67.binomial_sum_x', 'm67_s6_binom_use')
def _slip_binom_use(i):
    if 'a' in i:
        return [F((1 + int(i['b'])) ** int(i['n']))]
    return [F(2 ** int(i['n']))]


@typed_slip('k67.binomial_sign_lost', 'm67_s6_binom_use')
def _slip_binom_sign(i):
    if 'a' not in i or int(i['b']) >= 0:
        return []
    return [F((int(i['a']) - int(i['b'])) ** int(i['n']))]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_probability
# ---------------------------------------------------------------------------------------------------------------------

_DICE = [(i, j) for i in range(1, 7) for j in range(1, 7)]


@solver('m67_s6_equally')
def _equally(form, total=None, b=None, g=None, k=None):
    if form == 'dice':
        return [F(sum(1 for i, j in _DICE if i + j == int(total)), 36)]
    b, g, k = int(b), int(g), int(k)
    groups = list(itertools.combinations(range(b + g), k))
    return [F(sum(1 for c in groups if all(j >= b for j in c)), len(groups))]


@typed_slip('k67.prob_sums_equally_likely', 'm67_s6_equally')
def _slip_eq_sums(i):
    return [F(1, 11)] if i['form'] == 'dice' else []


@typed_slip('k67.prob_multiply_k', 'm67_s6_equally')
def _slip_eq_k(i):
    return [F(int(i['g']), int(i['b']) + int(i['g'])) ** int(i['k'])] if i['form'] == 'group' else []


def _probs(i):
    return [fr(i.get(n)) if i.get(n) is not None else None for n in ('pa', 'pb', 'pab')]


@solver('m67_s6_addition')
def _addition(form, pa, pb=None, pab=None):
    pa = fr(pa)
    if form == 'not':
        return [1 - pa]
    pb, pab = fr(pb), fr(pab)
    union = pa + pb - pab
    return [{'or': union, 'only': pa - pab, 'neither': 1 - union}[form]]


@typed_slip('k67.addition_overlap', 'm67_s6_addition')
def _slip_add(i):
    pa, pb, _pab = _probs(i)
    if i['form'] == 'or':
        return [pa + pb]
    if i['form'] == 'neither':
        return [1 - pa - pb]
    return []


@typed_slip('k67.venn_overlap_kept', 'm67_s6_addition')
def _slip_venn(i):
    return [fr(i['pa'])] if i['form'] == 'only' else []


@solver('m67_s6_conditional')
def _conditional(form, **i):
    if form == 'prob':
        return [fr(i['pab']) / fr(i['pb'])]
    if form == 'union':
        return [(fr(i['pa']) + fr(i['pb']) - fr(i['pu'])) / fr(i['pb'])]
    a, b, c, d = (int(i[n]) for n in 'abcd')
    if i['given_word'] == 'girl':
        return [F(a, a + b)]
    return [F(a, a + c)]


@typed_slip('k67.conditional_product', 'm67_s6_conditional')
def _slip_cond_prod(i):
    return [fr(i['pab']) * fr(i['pb'])] if i['form'] == 'prob' else []


@typed_slip('k67.conditional_union_not_intersection', 'm67_s6_conditional')
def _slip_cond_union(i):
    return [fr(i['pu']) / fr(i['pb'])] if i['form'] == 'union' else []


@typed_slip('k67.conditional_total', 'm67_s6_conditional')
def _slip_cond_total(i):
    if i['form'] != 'table':
        return []
    a, b, c, d = (int(i[n]) for n in 'abcd')
    return [F(a, a + b + c + d)]


@typed_slip('k67.conditional_reversed', 'm67_s6_conditional')
def _slip_cond_rev(i):
    if i['form'] != 'table':
        return []
    a, b, c, d = (int(i[n]) for n in 'abcd')
    return [F(a, a + c)] if i['given_word'] == 'girl' else [F(a, a + b)]


def independent_word(i):
    pa, pb, pab = _probs(i)
    if i.get('form') == 'union':                # P(A ∩ B) from P(A ∪ B) first
        pab = pa + pb - fr(i['pu'])
    return 'Independent' if pa * pb == pab else 'Not independent'


@solver('m67_s6_independent')
def _independent(pa, pb, pab=None, form=None, pu=None):
    want = independent_word({'pa': pa, 'pb': pb, 'pab': pab, 'form': form, 'pu': pu})
    return [core.Pick(lambda t, w=want: core.norm_text(t) == core.norm_text(w), want)]


def _tree(i):
    m, d1, d2 = fr(i['m']) / 100, fr(i['d1']) / 100, fr(i['d2']) / 100
    return m, d1, d2, m * d1 + (1 - m) * d2


def _tree3(i):
    ms = [fr(i['m']) / 100, fr(i['m2']) / 100]
    ms.append(1 - ms[0] - ms[1])
    ds = [fr(i[n]) / 100 for n in ('d1', 'd2', 'd3')]
    return ms, ds, sum(m * d for m, d in zip(ms, ds))


@solver('m67_s6_total')
def _total(**i):
    if i.get('form') == 'three':
        return [_tree3(i)[2]]
    if i.get('form') == 'back':                 # N's rate in %, from m·d1 + (1 − m)·p = P(D)
        m, d1, pd = fr(i['m']) / 100, fr(i['d1']) / 100, fr(i['pd']) / 100
        return [(pd - m * d1) / (1 - m) * 100]
    return [_tree(i)[3]]


@typed_slip('k67.total_one_path', 'm67_s6_total')
def _slip_total(i):
    if i.get('form') in ('three', 'back'):
        return []
    m, d1, _d2, _pd = _tree(i)
    return [m * d1]


@typed_slip('k67.total_average_rates', 'm67_s6_total')
def _slip_total_average(i):
    return [sum(_tree3(i)[1]) / 3] if i.get('form') == 'three' else []


@typed_slip('k67.total_back_not_divided', 'm67_s6_total')
def _slip_total_back(i):
    if i.get('form') != 'back':
        return []
    m, d1, pd = fr(i['m']) / 100, fr(i['d1']) / 100, fr(i['pd']) / 100
    return [(pd - m * d1) * 100]


@solver('m67_s6_bayes')
def _bayes(**i):
    if i.get('form') == 'three':
        ms, ds, pd = _tree3(i)
        return [ms[0] * ds[0] / pd]
    mm, a, _b, pd = _tree(i)
    return [mm * a / pd]


@typed_slip('k67.bayes_reversed', 'm67_s6_bayes')
def _slip_bayes(i):
    return [fr(i['d1']) / 100]


@typed_slip('k67.bayes_path_missing', 'm67_s6_bayes')
def _slip_bayes_path(i):
    if i.get('form') != 'three':
        return []
    ms, ds, _pd = _tree3(i)
    return [ms[0] * ds[0] / (ms[0] * ds[0] + ms[1] * ds[1])]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_random_variables
# ---------------------------------------------------------------------------------------------------------------------

def _table(i, pkey='p'):
    xs, ps = [], []
    n = 0
    while f'x{n}' in i or f'{pkey}{n}' in i:
        xs.append(fr(i[f'x{n}']) if f'x{n}' in i else None)
        ps.append(fr(i[f'{pkey}{n}']) if f'{pkey}{n}' in i else None)
        n += 1
    if pkey == 'p' and ps.count(None) == 1 and None not in xs:     # one probability left out: they add up to 1
        ps[ps.index(None)] = 1 - sum(p for p in ps if p is not None)
    return xs, ps


@solver('m67_s6_missing')
def _missing(form=None, k=None, **i):
    rest = 1 - sum(fr(v) for v in i.values())
    if form == 'mult':                          # p + kp = what is left
        return [rest / (1 + int(k))]
    return [rest]


@typed_slip('k67.missing_kp_ignored', 'm67_s6_missing')
def _slip_missing_kp(i):
    return [1 - sum(fr(v) for n, v in i.items() if n.startswith('p'))] if i.get('form') == 'mult' else []


@typed_slip('k67.missing_kp_as_p', 'm67_s6_missing')
def _slip_missing_kp_p(i):
    return [(1 - sum(fr(v) for n, v in i.items() if n.startswith('p'))) / 2] if i.get('form') == 'mult' else []


@solver('m67_s6_two_dice')
def _two_dice(form, x=None, n=None):
    if form == 'kx':
        k = sympy.Symbol('k')
        return [F(str(sympy.solve(k * sum(range(1, int(n) + 1)) - 1, k)[0]))]
    f = {'sum': lambda a, b: a + b, 'diff': lambda a, b: abs(a - b), 'max': max}[form]
    return [F(sum(1 for a, b in _DICE if f(a, b) == int(x)), 36)]


@typed_slip('k67.prob_sums_equally_likely', 'm67_s6_two_dice')
def _slip_dice(i):
    return [F(1, 11)] if i['form'] == 'sum' else []


@typed_slip('k67.k_equal_shares', 'm67_s6_two_dice')
def _slip_dice_k(i):
    return [F(1, int(i['n']))] if i['form'] == 'kx' else []


@solver('m67_s6_cdf')
def _cdf(at, form=None, **i):
    xs, ps = _table(i)
    if form == 'gt':
        return [sum(p for x, p in zip(xs, ps) if x > fr(at))]
    return [sum(p for x, p in zip(xs, ps) if x <= fr(at))]


@typed_slip('k67.gt_includes_value', 'm67_s6_cdf')
def _slip_cdf_ge(i):
    xs, ps = _table(i)
    return [sum(p for x, p in zip(xs, ps) if x >= fr(i['at']))] if i.get('form') == 'gt' else []


@typed_slip('k67.cdf_complement_not_taken', 'm67_s6_cdf')
def _slip_cdf_not_comp(i):
    xs, ps = _table(i)
    return [sum(p for x, p in zip(xs, ps) if x <= fr(i['at']))] if i.get('form') == 'gt' else []


@typed_slip('k67.cdf_point', 'm67_s6_cdf')
def _slip_cdf(i):
    if i.get('form') == 'gt':
        return []
    xs, ps = _table(i)
    return [p for x, p in zip(xs, ps) if x == fr(i['at'])]


@solver('m67_s6_from_cdf')
def _from_cdf(at, form=None, **i):
    xs, Fs = _table(i, 'F')
    j = xs.index(fr(at))
    if form == 'ge':                            # P(X ≥ x) = 1 − F(the value before x)
        return [1 - (Fs[j - 1] if j else 0)]
    return [Fs[j] - (Fs[j - 1] if j else 0)]


@typed_slip('k67.cdf_not_jump', 'm67_s6_from_cdf')
def _slip_from_cdf(i):
    if i.get('form') == 'ge':
        return []
    xs, Fs = _table(i, 'F')
    return [Fs[xs.index(fr(i['at']))]]


@typed_slip('k67.ge_excludes_value', 'm67_s6_from_cdf')
def _slip_from_cdf_ge(i):
    if i.get('form') != 'ge':
        return []
    xs, Fs = _table(i, 'F')
    return [1 - Fs[xs.index(fr(i['at']))]]


@solver('m67_s6_expectation')
def _expectation(**i):
    xs, ps = _table(i)
    return [sum(x * p for x, p in zip(xs, ps))]


@typed_slip('k67.expectation_mean_values', 'm67_s6_expectation')
def _slip_expect(i):
    xs, _ps = _table(i)
    return [sum(xs) / len(xs)]


@typed_slip('k67.expectation_missing_p', 'm67_s6_expectation')
def _slip_expect_missing(i):
    n = 0
    while f'x{n}' in i:
        n += 1
    if all(f'p{j}' in i for j in range(n)):
        return []
    return [sum(fr(i[f'x{j}']) * fr(i[f'p{j}']) for j in range(n) if f'p{j}' in i)]


@solver('m67_s6_fair_game')
def _fair_game(stake=None, form=None, **i):
    if form == 'prize':                         # the top prize a with E(X) = stake
        p0, p1, p2 = (fr(i[f'p{j}']) for j in range(3))
        return [(fr(stake) - fr(i['x0']) * p0 - fr(i['x1']) * p1) / p2]
    xs, ps = _table(i)
    ex = sum(x * p for x, p in zip(xs, ps))
    return [ex if stake is None else ex - fr(stake)]


@typed_slip('k67.gain_stake_missed', 'm67_s6_fair_game')
def _slip_gain(i):
    if i.get('form') == 'prize':
        return []
    xs, ps = _table(i)
    return [sum(x * p for x, p in zip(xs, ps))]


@typed_slip('k67.fair_prize_others_missed', 'm67_s6_fair_game')
def _slip_fair_prize(i):
    return [fr(i['stake']) / fr(i['p2'])] if i.get('form') == 'prize' else []


def _moments(i):
    xs, ps = _table(i)
    ex = sum(x * p for x, p in zip(xs, ps))
    return ex, sum(x * x * p for x, p in zip(xs, ps))


@solver('m67_s6_variance')
def _variance(**i):
    xs, ps = _table(i)
    ex = sum(x * p for x, p in zip(xs, ps))
    return [sum((x - ex) ** 2 * p for x, p in zip(xs, ps))]


@typed_slip('k67.variance_mean_square', 'm67_s6_variance')
def _slip_var_ex2(i):
    return [_moments(i)[1]]


@typed_slip('k67.variance_square_missed', 'm67_s6_variance')
def _slip_var_sq(i):
    ex, ex2 = _moments(i)
    return [ex2 - ex]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_binomial
# ---------------------------------------------------------------------------------------------------------------------

def _pmf(n, p, k):
    return C(n, k) * p ** k * (1 - p) ** (n - k)


@solver('m67_s6_bin_exact')
def _bin_exact(n, p, k):
    return [approx_sf(sympy.Rational(str(_pmf(int(n), fr(p), int(k)))), 3)]


@typed_slip('k67.binom_coeff_missed', 'm67_s6_bin_exact')
def _slip_bin_coeff(i):
    p, n, k = fr(i['p']), int(i['n']), int(i['k'])
    return [sympy.Rational(str(p ** k * (1 - p) ** (n - k)))]


@typed_slip('k67.binom_fail_count', 'm67_s6_bin_exact')
def _slip_bin_fail(i):
    p, n, k = fr(i['p']), int(i['n']), int(i['k'])
    return [sympy.Rational(str(_pmf(n, p, n - k)))]


def _cum(i, shift=0):
    n, p = int(i['n']), fr(i['p'])
    form = i['form']
    if form == 'le':
        ks = range(0, int(i['k']) + 1)
    elif form == 'ge':
        ks = range(int(i['k']) + shift, n + 1)
    elif form == 'gt':
        ks = range(int(i['k']) + 1 - shift, n + 1)
    else:
        ks = range(int(i['a']) + shift, int(i['b']) + 1)
    return sum(_pmf(n, p, k) for k in ks)


@solver('m67_s6_bin_cum')
def _bin_cum(**i):
    return [approx_sf(sympy.Rational(str(_cum(i))), 3)]


@typed_slip('k67.binom_at_least_off_by_one', 'm67_s6_bin_cum')
def _slip_bin_cum(i):
    return [sympy.Rational(str(_cum(i, 1)))] if i['form'] == 'ge' else []


@typed_slip('k67.binom_gt_off_by_one', 'm67_s6_bin_cum')
def _slip_bin_gt(i):
    return [sympy.Rational(str(_cum(i, 1)))] if i['form'] == 'gt' else []


@typed_slip('k67.binom_between_lower', 'm67_s6_bin_cum')
def _slip_bin_between(i):
    return [sympy.Rational(str(_cum(i, 1)))] if i['form'] == 'between' else []


def _smallest_n(p, c):
    n = 1
    while 1 - (1 - p) ** n < c:
        n += 1
    return n


@solver('m67_s6_at_least_one')
def _at_least_one(p, c):
    return [F(_smallest_n(fr(p), fr(c)))]


@typed_slip('k67.at_least_round_down', 'm67_s6_at_least_one')
def _slip_atl1(i):
    return [F(_smallest_n(fr(i['p']), fr(i['c'])) - 1)]


@solver('m67_s6_bin_mean')
def _bin_mean(ask, n, p):
    n, p = int(n), fr(p)
    ex = sum(k * _pmf(n, p, k) for k in range(n + 1))
    if ask == 'mean':
        return [ex]
    return [sum((k - ex) ** 2 * _pmf(n, p, k) for k in range(n + 1))]


@typed_slip('k67.binom_var_mean', 'm67_s6_bin_mean')
def _slip_bin_var(i):
    return [int(i['n']) * fr(i['p'])]


@solver('m67_s6_bin_mode')
def _bin_mode(n, p):
    n, p = int(n), fr(p)
    probs = [_pmf(n, p, k) for k in range(n + 1)]
    best = max(probs)
    modes = [k for k, q in enumerate(probs) if q == best]
    if len(modes) != 1:
        raise core.Cannot('two most likely values')
    return [F(modes[0])]


@typed_slip('k67.mode_rounded_np', 'm67_s6_bin_mode')
def _slip_mode(i):
    return [F(round(float(int(i['n']) * fr(i['p']))))]


@solver('m67_s6_poisson')
def _poisson(n, p, k, form=None):
    lam = sympy.Rational(str(int(n) * fr(p)))
    if form == 'le':
        return [approx_sf(sum(sympy.exp(-lam) * lam ** j / sympy.factorial(j) for j in range(int(k) + 1)), 3)]
    return [approx_sf(sympy.exp(-lam) * lam ** int(k) / sympy.factorial(int(k)), 3)]


@typed_slip('k67.poisson_factorial', 'm67_s6_poisson')
def _slip_poisson(i):
    if i.get('form') == 'le':
        return []
    lam = sympy.Rational(str(int(i['n']) * fr(i['p'])))
    return [sympy.exp(-lam) * lam ** int(i['k'])]


@typed_slip('k67.poisson_cum_one_term', 'm67_s6_poisson')
def _slip_poisson_one(i):
    if i.get('form') != 'le':
        return []
    lam = sympy.Rational(str(int(i['n']) * fr(i['p'])))
    return [sympy.exp(-lam) * lam ** int(i['k']) / sympy.factorial(int(i['k']))]


# =====================================================================================================================
# Phase 4b: the second wave
# =====================================================================================================================

_DIGIT_TESTS = {'even': lambda n: n % 2 == 0, 'odd': lambda n: n % 2 == 1, 'gt500': lambda n: n > 500,
                'gt5000': lambda n: n > 5000}


def _digit_count(digits, k, cond, repeat=False):
    ds = [int(d) for d in str(digits).split(',')]
    k = int(k)
    pool = itertools.product(ds, repeat=k) if repeat else itertools.permutations(ds, k)
    return sum(1 for t in pool if t[0] != 0 and _DIGIT_TESTS[cond](int(''.join(map(str, t)))))


@solver('m67_s6_digits')
def _digits(digits, k, cond):
    return [F(_digit_count(digits, k, cond))]


@typed_slip('k67.count_repeats_allowed', 'm67_s6_digits')
def _slip_digits_repeat(i):
    return [F(_digit_count(i['digits'], i['k'], i['cond'], repeat=True))]


@typed_slip('k67.count_condition_ignored', 'm67_s6_digits')
def _slip_digits_ignored(i):
    ds = [int(d) for d in str(i['digits']).split(',')]
    k = int(i['k'])
    return [F(sum(1 for t in itertools.permutations(ds, k) if t[0] != 0))]


def _cards_cases(i, only_first=False):
    if i['form'] == 'committee':
        m, w, k, r = (int(i[n]) for n in ('m', 'w', 'k', 'r'))
        js = [r] if only_first else range(r, k)            # at least r women and at least one man
        return sum(C(w, j) * C(m, k - j) for j in js)
    n, a = int(i['n']), int(i['a'])
    js = [1] if only_first else range(1, min(4, n - a) + 1)
    return sum(C(4, a) * C(4, j) * C(44, n - a - j) for j in js)


@solver('m67_s6_cards')
def _cards(**i):
    return [F(_cards_cases(i))]


@typed_slip('k67.cases_one_case', 'm67_s6_cards')
def _slip_cards_one(i):
    return [F(_cards_cases(i, only_first=True))]


@typed_slip('k67.at_least_overcount', 'm67_s6_cards')
def _slip_cards_over(i):
    if i['form'] == 'committee':
        m, w, k, r = (int(i[n]) for n in ('m', 'w', 'k', 'r'))
        return [F(C(w, r) * C(m + w - r, k - r))]
    n, a = int(i['n']), int(i['a'])
    return [F(C(4, a) * C(4, 1) * C(47, n - a - 1))]


@solver('m67_s6_independent_value')
def _independent_value(form, pa, pab=None, pu=None):
    pa = fr(pa)
    b = sympy.Symbol('b')
    if form == 'inter':
        sol = sympy.solve(sympy.Eq(sympy.Rational(pa.numerator, pa.denominator) * b,
                                   sympy.Rational(fr(pab).numerator, fr(pab).denominator)), b)
    else:
        a_, u = sympy.Rational(pa.numerator, pa.denominator), sympy.Rational(fr(pu).numerator, fr(pu).denominator)
        sol = sympy.solve(sympy.Eq(a_ + b - a_ * b, u), b)
    if len(sol) != 1:
        raise core.Cannot('no single P(B)')
    return [F(int(sol[0].p), int(sol[0].q))]


@typed_slip('k67.independent_multiply', 'm67_s6_independent_value')
def _slip_ind_multiply(i):
    return [fr(i['pab']) * fr(i['pa'])] if i['form'] == 'inter' else []


@typed_slip('k67.independent_union_no_overlap', 'm67_s6_independent_value')
def _slip_ind_union(i):
    return [fr(i['pu']) - fr(i['pa'])] if i['form'] == 'union' else []


@solver('m67_s6_sd')
def _sd(**i):
    xs, ps = _table(i)
    ex = sum(x * p for x, p in zip(xs, ps))
    var = sum((x - ex) ** 2 * p for x, p in zip(xs, ps))
    sd = sympy.sqrt(sympy.Rational(var.numerator, var.denominator))
    from .solvers_eursc_maths67 import value_pick
    return [value_pick(sd, 'σ(X)')]


@typed_slip('k67.sd_is_variance', 'm67_s6_sd')
def _slip_sd_var(i):
    ex, ex2 = _moments(i)
    return [ex2 - ex * ex]


@typed_slip('k67.sd_mean_square', 'm67_s6_sd')
def _slip_sd_ex2(i):
    ex2 = _moments(i)[1]
    return [sympy.sqrt(sympy.Rational(ex2.numerator, ex2.denominator))]


@solver('m67_s6_var_linear')
def _var_linear(given, a, b, value):
    a, v = fr(a), fr(value)
    return [a * a * v if given == 'var' else abs(a) * v]


@typed_slip('k67.var_linear_a_not_squared', 'm67_s6_var_linear')
def _slip_var_a(i):
    return [fr(i['a']) * fr(i['value'])] if i['given'] == 'var' else []


@typed_slip('k67.var_linear_b_added', 'm67_s6_var_linear')
def _slip_var_b(i):
    a, b, v = fr(i['a']), fr(i['b']), fr(i['value'])
    return [(a * a * v if i['given'] == 'var' else abs(a) * v) + b]


@typed_slip('k67.sd_linear_squared', 'm67_s6_var_linear')
def _slip_sd_sq(i):
    return [fr(i['a']) ** 2 * fr(i['value'])] if i['given'] == 'sd' else []


@typed_slip('k67.sd_linear_negative', 'm67_s6_var_linear')
def _slip_sd_neg(i):
    return [fr(i['a']) * fr(i['value'])] if i['given'] == 'sd' and fr(i['a']) < 0 else []


def _np(i):
    mean, var = fr(i['mean']), fr(i['var'])
    n, p = sympy.symbols('n p', positive=True)
    sol = sympy.solve([sympy.Eq(n * p, sympy.Rational(mean.numerator, mean.denominator)),
                       sympy.Eq(n * p * (1 - p), sympy.Rational(var.numerator, var.denominator))], [n, p], dict=True)
    if len(sol) != 1:
        raise core.Cannot('no single (n, p)')
    return sol[0][n], sol[0][p]


@solver('m67_s6_find_n_p')
def _find_n_p(ask, mean, var):
    n, p = _np({'mean': mean, 'var': var})
    v = n if ask == 'n' else p
    return [F(int(v.p), int(v.q))]


@typed_slip('k67.find_np_q_for_p', 'm67_s6_find_n_p')
def _slip_find_np(i):
    mean, var = fr(i['mean']), fr(i['var'])
    q = var / mean
    return [mean / q] if i['ask'] == 'n' else [q]
