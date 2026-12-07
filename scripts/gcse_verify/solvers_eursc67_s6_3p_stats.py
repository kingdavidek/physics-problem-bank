"""Solvers for the S6 3P counting, probability and model kinds of Phase 5 that do not serve an S6 5P generator, from
the recorded inputs only.

See ``solvers_eursc_maths67`` for the rules and the atoms. Every function here is written from the maths and imports
nothing from the generators: counts by listing (codes, draws from a bag, grid routes), probabilities with Fractions,
binomial probabilities by summing the formula, regressions from the normal equations, model types from the
differences, ratios and products of the table.
"""
from __future__ import annotations

import itertools
import math
from fractions import Fraction

from . import core
from .registry import fr, solver
from .solvers_eursc_maths67 import approx_sf, typed_slip

F = Fraction
C = math.comb


def _word(want):
    def n(t):
        return core.norm_text(str(t).replace('−', '-'))
    return core.Pick(lambda t, w=want: n(t) == n(w), want)


def _ints(text):
    return [int(v) for v in str(text).split(',')]


def _fracs(text):
    return [F(v) for v in str(text).split(',')]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_counting
# ---------------------------------------------------------------------------------------------------------------------

def _codes(n, k, repeat=True):
    pool = itertools.product(range(n), repeat=k) if repeat else itertools.permutations(range(n), k)
    return sum(1 for _ in pool)


@solver('m67_s63_cases')
def _cases(form, n, k1=None, k2=None, m=None):
    n = int(n)
    if form == 'lengths':
        return [F(_codes(n, int(k1)) + _codes(n, int(k2)))]
    if form == 'letters_digits':
        return [F(_codes(n, int(k1)) + _codes(int(m), int(k2)))]
    return [F(sum(_codes(n, k, repeat=False) for k in (1, 2, 3)))]


@typed_slip('k67.count_or_multiply', 'm67_s63_cases')
def _slip_cases_times(i):
    n = int(i['n'])
    if i['form'] == 'lengths':
        return [F(n ** int(i['k1']) * n ** int(i['k2']))]
    if i['form'] == 'letters_digits':
        return [F(n ** int(i['k1']) * int(i['m']) ** int(i['k2']))]
    return []


@typed_slip('k67.count_symbols_repeat', 'm67_s63_cases')
def _slip_cases_rep(i):
    n = int(i['n'])
    return [F(n + n * n + n ** 3)] if i['form'] == 'no_repeat' else []


@typed_slip('k67.cases_some_missed', 'm67_s63_cases')
def _slip_cases_some(i):
    return [F(math.perm(int(i['n']), 3))] if i['form'] == 'no_repeat' else []


def _rep_parts(i):
    form = i['form']
    if form == 'pin':
        return [10] * int(i['k'])
    if form == 'plate':
        return [26] * int(i['a']) + [10] * int(i['b'])
    return [int(i['n'])] * int(i['k'])


@solver('m67_s63_repetition')
def _repetition(**i):
    total = math.prod(_rep_parts(i))
    if i['form'] == 'repeat_some':
        total -= math.perm(int(i['n']), int(i['k']))
    return [F(total)]


@typed_slip('k67.count_no_repeat_assumed', 'm67_s63_repetition')
def _slip_rep_norep(i):
    if i['form'] == 'repeat_some':
        return []
    if i['form'] == 'pin':
        return [F(math.perm(10, int(i['k'])))]
    return [F(math.perm(26, int(i['a'])) * math.perm(10, int(i['b'])))]


@typed_slip('k67.power_swapped', 'm67_s63_repetition')
def _slip_rep_swapped(i):
    if i['form'] != 'pin':
        return []
    return [F(int(i['k']) ** 10)]


@typed_slip('k67.count_complement_missed', 'm67_s63_repetition')
def _slip_rep_complement(i):
    return [F(math.perm(int(i['n']), int(i['k'])))] if i['form'] == 'repeat_some' else []


@typed_slip('k67.count_total_not_subtracted', 'm67_s63_repetition')
def _slip_rep_total(i):
    return [F(int(i['n']) ** int(i['k']))] if i['form'] == 'repeat_some' else []


# ---------------------------------------------------------------------------------------------------------------------
# 3p_combinations
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_s63_comb_prob')
def _comb_prob(n, w, k, j):
    n, w, k, j = int(n), int(w), int(k), int(j)
    return [F(C(w, j) * C(n - w, k - j), C(n, k))]       # choose from the winning part and from the rest


@typed_slip('k67.hand_other_part_missed', 'm67_s63_comb_prob')
def _slip_comb_prob(i):
    n, w, k, j = (int(i[x]) for x in ('n', 'w', 'k', 'j'))
    return [F(C(w, j), C(n, k))]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_probability_rules
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_s63_frequency')
def _frequency(form, n, a=None, p=None):
    if form == 'rel':
        return [F(int(a), int(n))]
    return [int(n) * fr(p)]


@typed_slip('k67.relfreq_other_count', 'm67_s63_frequency')
def _slip_freq_other(i):
    return [F(int(i['a']), int(i['n']) - int(i['a']))] if i['form'] == 'rel' else []


@typed_slip('k67.expected_complement', 'm67_s63_frequency')
def _slip_freq_comp(i):
    return [int(i['n']) * (1 - fr(i['p']))] if i['form'] == 'expected' else []


def _venn_regions(i):
    if i['form'] == 'diagram':
        a0, ab, b0, nn = (int(i[x]) for x in ('a0', 'ab', 'b0', 'nn'))
    else:
        N, A, B, ab = (int(i[x]) for x in ('N', 'A', 'B', 'ab'))
        a0, b0 = A - ab, B - ab
        nn = N - a0 - b0 - ab
    return a0, ab, b0, nn


@solver('m67_s63_venn')
def _venn(**i):
    a0, ab, b0, nn = _venn_regions(i)
    N = a0 + ab + b0 + nn
    cnt = {'both': ab, 'a_only': a0, 'neither': nn, 'one': a0 + b0, 'either': a0 + ab + b0}[i['ask']]
    return [F(cnt, N)]


@typed_slip('k67.venn_both_twice', 'm67_s63_venn')
def _slip_venn_twice(i):
    a0, ab, b0, nn = _venn_regions(i)
    N, A, B = a0 + ab + b0 + nn, a0 + ab, b0 + ab
    v = {'neither': F(N - A - B, N), 'either': F(A + B, N), 'one': F(A + B, N)}.get(i['ask'])
    return [v] if v is not None and 0 <= v <= 1 else []


@typed_slip('k67.venn_only_includes_both', 'm67_s63_venn')
def _slip_venn_only(i):
    a0, ab, b0, nn = _venn_regions(i)
    return [F(a0 + ab, a0 + ab + b0 + nn)] if i['ask'] == 'a_only' else []


def _draws(r, g, repl):
    bag = ['r'] * r + ['g'] * g
    if repl:
        pairs = list(itertools.product(bag, repeat=2))
    else:
        pairs = [(bag[x], bag[y]) for x in range(len(bag)) for y in range(len(bag)) if x != y]
    return pairs


def _tree_value(r, g, repl, ask):
    pairs = _draws(r, g, repl)
    good = {'two_red': lambda p: p == ('r', 'r'), 'one_each': lambda p: set(p) == {'r', 'g'},
            'same': lambda p: p[0] == p[1], 'at_least_one': lambda p: 'r' in p}[ask]
    return F(sum(1 for p in pairs if good(p)), len(pairs))


@solver('m67_s63_tree')
def _tree(r, g, repl, ask):
    return [_tree_value(int(r), int(g), int(repl), ask)]


@typed_slip('k67.tree_replacement', 'm67_s63_tree')
def _slip_tree_repl(i):
    return [_tree_value(int(i['r']), int(i['g']), 1, i['ask'])] if not int(i['repl']) else []


@typed_slip('k67.at_least_one_only_both', 'm67_s63_tree')
def _slip_tree_alo(i):
    return [_tree_value(int(i['r']), int(i['g']), int(i['repl']), 'two_red')] if i['ask'] == 'at_least_one' else []


@typed_slip('k67.tree_one_path', 'm67_s63_tree')
def _slip_tree_one(i):
    return [_tree_value(int(i['r']), int(i['g']), int(i['repl']), i['ask']) / 2] if i['ask'] == 'one_each' else []


@solver('m67_s63_at_least_one')
def _at_least_one(form, k, p=None, r=None, g=None):
    k = int(k)
    if form == 'indep':
        return [1 - (1 - fr(p)) ** k]
    bag = ['r'] * int(r) + ['g'] * int(g)
    hands = list(itertools.combinations(range(len(bag)), k))
    return [F(sum(1 for h in hands if any(bag[x] == 'r' for x in h)), len(hands))]


@typed_slip('k67.at_least_one_added', 'm67_s63_at_least_one')
def _slip_alo_added(i):
    return [int(i['k']) * fr(i['p'])] if i['form'] == 'indep' else []


@typed_slip('k67.complement_wrong_event', 'm67_s63_at_least_one')
def _slip_alo_wrong(i):
    return [1 - fr(i['p']) ** int(i['k'])] if i['form'] == 'indep' else []


@typed_slip('k67.tree_replacement', 'm67_s63_at_least_one')
def _slip_alo_repl(i):
    if i['form'] != 'draw':
        return []
    r, g, k = int(i['r']), int(i['g']), int(i['k'])
    return [1 - F(g, r + g) ** k]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_conditional_probability
# ---------------------------------------------------------------------------------------------------------------------

def _test(i):
    tp, fn, fp, tn = (int(i[x]) for x in ('tp', 'fn', 'fp', 'tn'))
    ill, well, pos, neg = tp + fn, fp + tn, tp + fp, fn + tn
    return tp, fn, fp, tn, ill, well, pos, neg


@solver('m67_s63_test')
def _test_solver(tp, fn, fp, tn, ask):
    tp, fn, fp, tn, ill, well, pos, neg = _test({'tp': tp, 'fn': fn, 'fp': fp, 'tn': tn})
    return [{'sens': F(tp, ill), 'spec': F(tn, well), 'acc': F(tp + tn, ill + well), 'ppv': F(tp, pos)}[ask]]


@typed_slip('k67.test_given_swapped', 'm67_s63_test')
def _slip_test_swapped(i):
    tp, fn, fp, tn, ill, well, pos, neg = _test(i)
    return {'sens': [F(tp, pos)], 'ppv': [F(tp, ill)], 'spec': [F(tn, neg)]}.get(i['ask'], [])


@typed_slip('k67.test_accuracy_half', 'm67_s63_test')
def _slip_test_acc(i):
    tp, fn, fp, tn, ill, well, pos, neg = _test(i)
    return [F(tp, ill + well)] if i['ask'] == 'acc' else []


@solver('m67_s63_and_indep')
def _and_indep(pa, pb):
    return [fr(pa) * fr(pb)]


@typed_slip('k67.and_added', 'm67_s63_and_indep')
def _slip_and_added(i):
    return [fr(i['pa']) + fr(i['pb'])]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_random_variables
# ---------------------------------------------------------------------------------------------------------------------

def _cells(i):
    """The probability cells as (coefficient of k, number): 'k' -> (1, 0), '2k' -> (2, 0), '0.3' -> (0, 3/10)."""
    out = []
    for c in str(i['cells']).split(','):
        c = c.strip()
        out.append((int(c[:-1] or 1), F(0)) if c.endswith('k') else (0, F(c)))
    return out


def _k_value(i):
    cells = _cells(i)
    coef, known = sum(a for a, _ in cells), sum(b for _, b in cells)
    return (1 - known) / coef


def _xs(i, prefix='x'):
    out, n = [], 0
    while f'{prefix}{n}' in i:
        out.append(fr(i[f'{prefix}{n}']))
        n += 1
    return out


@solver('m67_s63_unknown')
def _unknown(**i):
    k = _k_value(i)
    if i['form'] == 'k':
        return [k]
    probs = [a * k + b for a, b in _cells(i)]
    return [sum(p for x, p in zip(_xs(i), probs) if x >= fr(i['t']))]


@typed_slip('k67.k_equal_shares', 'm67_s63_unknown')
def _slip_unknown_equal(i):
    return [F(1, len(_cells(i)))] if i['form'] == 'k' and all(b == 0 for _, b in _cells(i)) else []


@typed_slip('k67.k_coefficients_missed', 'm67_s63_unknown')
def _slip_unknown_coef(i):
    cells = _cells(i)
    return [1 - sum(b for _, b in cells)] if i['form'] == 'k' and any(b for _, b in cells) else []


@typed_slip('k67.inequality_strict', 'm67_s63_unknown')
def _slip_unknown_strict(i):
    if i['form'] != 'at_least':
        return []
    k = _k_value(i)
    probs = [a * k + b for a, b in _cells(i)]
    return [sum(p for x, p in zip(_xs(i), probs) if x > fr(i['t']))]


def _dist(i, xp='x', pp='p'):
    return _xs(i, xp), _xs(i, pp)


def _mom(xs, ps):
    ex = sum(x * p for x, p in zip(xs, ps))
    return ex, sum((x - ex) ** 2 * p for x, p in zip(xs, ps))


@solver('m67_s63_sd')
def _sd(**i):
    xs, ps = _dist(i)
    if sum(ps) != 1:
        raise core.Cannot('the probabilities do not add up to 1')
    return [approx_sf(math.sqrt(_mom(xs, ps)[1]), 3)]


@typed_slip('k67.sd_is_variance', 'm67_s63_sd')
def _slip_sd_var(i):
    return [float(_mom(*_dist(i))[1])]


@typed_slip('k67.sd_mean_square', 'm67_s63_sd')
def _slip_sd_ex2(i):
    xs, ps = _dist(i)
    return [math.sqrt(sum(x * x * p for x, p in zip(xs, ps)))]


def compare_answer(i, by=None):
    ea, va = _mom(*_dist(i, 'a', 'pa'))
    eb, vb = _mom(*_dist(i, 'b', 'pb'))
    by = by or ('mean' if i['ask'] == 'better' else 'spread')
    if by == 'mean':
        return 'They are the same' if ea == eb else ('Game 1' if ea > eb else 'Game 2')
    return 'They are the same' if va == vb else ('Game 1' if va < vb else 'Game 2')


@solver('m67_s63_compare')
def _compare(**i):
    return [_word(compare_answer(i))]


# ---------------------------------------------------------------------------------------------------------------------
# 3p_binomial
# ---------------------------------------------------------------------------------------------------------------------

@solver('m67_s63_mean_sd')
def _mean_sd(ask, n, p):
    n, p = int(n), fr(p)
    return [approx_sf(float(n * p) if ask == 'mean' else math.sqrt(n * p * (1 - p)), 3)]


@typed_slip('k67.binom_mean_q', 'm67_s63_mean_sd')
def _slip_mean_q(i):
    return [float(int(i['n']) * (1 - fr(i['p'])))] if i['ask'] == 'mean' else []


@typed_slip('k67.sd_is_variance', 'm67_s63_mean_sd')
def _slip_mean_sd_var(i):
    n, p = int(i['n']), fr(i['p'])
    return [float(n * p * (1 - p))] if i['ask'] == 'sd' else []


def _routes(a, b):
    ways = [[1] * (b + 1) for _ in range(a + 1)]           # routes to (x, y), built square by square
    for x in range(1, a + 1):
        for y in range(1, b + 1):
            ways[x][y] = ways[x - 1][y] + ways[x][y - 1]
    return ways[a][b]


@solver('m67_s63_grid')
def _grid(a, b, p=None, r=None):
    a, b = int(a), int(b)
    if p is not None:                           # through (p, r)
        p, r = int(p), int(r)
        return [F(_routes(p, r) * _routes(a - p, b - r))]
    return [F(_routes(a, b))]


@typed_slip('k67.grid_all_paths', 'm67_s63_grid')
def _slip_grid_all(i):
    return [F(2 ** (int(i['a']) + int(i['b'])))] if 'p' not in i else []


@typed_slip('k67.grid_product', 'm67_s63_grid')
def _slip_grid_prod(i):
    return [F(int(i['a']) * int(i['b']))] if 'p' not in i else []


@typed_slip('k67.grid_via_added', 'm67_s63_grid')
def _slip_grid_via_add(i):
    if 'p' not in i:
        return []
    a, b, p, r = (int(i[n]) for n in ('a', 'b', 'p', 'r'))
    return [F(_routes(p, r) + _routes(a - p, b - r))]


@typed_slip('k67.grid_via_ignored', 'm67_s63_grid')
def _slip_grid_via_ign(i):
    return [F(_routes(int(i['a']), int(i['b'])))] if 'p' in i else []


def _pmf(n, p):
    return [C(n, j) * p ** j * (1 - p) ** (n - j) for j in range(n + 1)]


@solver('m67_s63_sample_prob')
def _sample_prob(ask, n, pct, k):
    n, k, p = int(n), int(k), fr(pct) / 100
    pm = _pmf(n, p)
    v = {'eq': pm[k], 'le': sum(pm[:k + 1]), 'ge': sum(pm[k:])}[ask]
    return [approx_sf(float(v), 3)]


@typed_slip('k67.binom_cdf_point', 'm67_s63_sample_prob')
def _slip_sample_point(i):
    n, k, p = int(i['n']), int(i['k']), fr(i['pct']) / 100
    return [float(_pmf(n, p)[k])] if i['ask'] == 'le' else []


@typed_slip('k67.binom_at_least_off_by_one', 'm67_s63_sample_prob')
def _slip_sample_ge(i):
    n, k, p = int(i['n']), int(i['k']), fr(i['pct']) / 100
    return [float(1 - sum(_pmf(n, p)[:k + 1]))] if i['ask'] == 'ge' else []


# ---------------------------------------------------------------------------------------------------------------------
# 3p_models_overview (and the table of K527)
# ---------------------------------------------------------------------------------------------------------------------

MODEL_WORDS = {'lin': 'Linear: equal differences', 'quad': 'Quadratic: equal second differences',
               'exp': 'Exponential: equal ratios', 'inv': 'Inverse proportion: equal products x·y',
               'per': 'Periodic: a repeating pattern'}


def model_of(xs, ys):
    """The one model a table fits, from its differences, ratios, products and repeats (None when it fits several)."""
    xs, ys = [F(x) for x in xs], [F(y) for y in ys]
    steps = {b - a for a, b in zip(xs, xs[1:])}
    found = []
    slopes = [(y2 - y1) / (x2 - x1) for x1, x2, y1, y2 in zip(xs, xs[1:], ys, ys[1:])]
    if len(set(slopes)) == 1:
        found.append('lin')
    if len(steps) == 1 and len(set(slopes)) > 1 and len({b - a for a, b in zip(slopes, slopes[1:])}) == 1:
        found.append('quad')
    if len(steps) == 1 and all(ys) and len({b / a for a, b in zip(ys, ys[1:])}) == 1 and len(set(ys)) > 1:
        found.append('exp')
    if len({x * y for x, y in zip(xs, ys)}) == 1:
        found.append('inv')
    for p in range(2, len(ys) // 2 + 1):
        if all(ys[t] == ys[t + p] for t in range(len(ys) - p)) and len(set(ys)) > 1:
            found.append('per')
            break
    return found[0] if len(found) == 1 else None


@solver('m67_s63_model_table')
def _model_table(xs, ys):
    kind = model_of(_ints(xs), _ints(ys))
    if kind is None:
        raise core.Cannot('the table fits no single model')
    return [_word(MODEL_WORDS[kind])]


def _fit(xs, ys):
    """The least-squares line y = m x + c, from the normal equations."""
    n = len(xs)
    sx, sy = sum(xs), sum(ys)
    sxx, sxy = sum(x * x for x in xs), sum(x * y for x, y in zip(xs, ys))
    m = (n * sxy - sx * sy) / (n * sxx - sx * sx)
    return m, (sy - m * sx) / n


def _gdc_fit(i):
    xs = [1, 2, 3, 4, 5]
    ys = [float(v) for v in str(i['ys']).split(',')]
    if i['form'] == 'lin':
        return _fit(xs, ys)
    m, c = _fit(xs, [math.log(y) for y in ys])
    return math.exp(m), math.exp(c)                          # (b, a)


@solver('m67_s63_gdc_fit')
def _gdc_fit_solver(form, ask, ys):
    first, second = _gdc_fit({'form': form, 'ys': ys})       # lin: (a, b); exp: (b, a)
    want = {('lin', 'a'): first, ('lin', 'b'): second, ('exp', 'a'): second, ('exp', 'b'): first}[(form, ask)]
    return [approx_sf(want, 3)]


@typed_slip('k67.fit_a_b_swapped', 'm67_s63_gdc_fit')
def _slip_fit_swapped(i):
    first, second = _gdc_fit(i)
    other = {('lin', 'a'): second, ('lin', 'b'): first, ('exp', 'a'): first, ('exp', 'b'): second}[(i['form'], i['ask'])]
    return [other]


def meaning_answer(i):
    """What the number asked for means: the start (the value at 0), the rate per unit, or the factor per unit."""
    what, unit, xunit, xname = i['what'], i['unit'], i['xunit'], i['xname']
    if i['which'] == 'p0':
        return f'The {what} when {xname} = 0' + (f', in {unit}' if unit else '')
    if i['form'] == 'lin':
        return f'The change in the {what} per {xunit}' + (f', in {unit} per {xunit}' if unit else '')
    return f"Each {xunit} the {what} is multiplied by {i['p1']}"


@solver('m67_s63_meaning')
def _meaning(**i):
    return [_word(meaning_answer(i))]


def _model_value(i, x):
    form = i['form']
    if form == 'lin':
        return fr(i['a']) * x + fr(i['b'])
    if form == 'quad':
        return fr(i['a']) * x * x + fr(i['c'])
    return fr(i['a']) * fr(i['r']) ** x


@solver('m67_s63_error')
def _error(**i):
    return [fr(i['y']) - _model_value(i, int(i['at']))]


@typed_slip('k67.error_sign', 'm67_s63_error')
def _slip_error(i):
    return [_model_value(i, int(i['at'])) - fr(i['y'])]


def better_answer(i, signed=False):
    xs = [1, 2, 3, 4]
    ys = _ints(i['ys'])
    ea = [y - (fr(i['ma']) * x + fr(i['ca'])) for x, y in zip(xs, ys)]
    eb = [y - (fr(i['mb']) * x + fr(i['cb'])) for x, y in zip(xs, ys)]
    sa, sb = (abs(sum(ea)), abs(sum(eb))) if signed else (sum(e * e for e in ea), sum(e * e for e in eb))
    return 'They fit equally well' if sa == sb else ('Model P' if sa < sb else 'Model Q')


@solver('m67_s63_better')
def _better(**i):
    return [_word(better_answer(i))]


@solver('m67_s63_virus')
def _virus(ask, n0, R, n):
    n0, R, n = fr(n0), fr(R), int(n)
    gens = [n0]
    for _ in range(n):
        gens.append(gens[-1] * R)
    return [gens[-1] if ask == 'gen' else sum(gens)]


@typed_slip('k67.virus_linear', 'm67_s63_virus')
def _slip_virus_lin(i):
    return [fr(i['n0']) * fr(i['R']) * int(i['n'])] if i['ask'] == 'gen' else []


@typed_slip('k67.virus_index', 'm67_s63_virus')
def _slip_virus_index(i):
    return [fr(i['n0']) * fr(i['R']) ** (int(i['n']) - 1)] if i['ask'] == 'gen' else []


@typed_slip('k67.virus_total_last', 'm67_s63_virus')
def _slip_virus_last(i):
    return [fr(i['n0']) * fr(i['R']) ** int(i['n'])] if i['ask'] == 'total' else []
