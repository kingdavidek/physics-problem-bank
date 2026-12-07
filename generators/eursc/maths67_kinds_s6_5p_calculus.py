"""European School maths S6 5P, calculus: the first-wave kinds (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 4a).

5p_limits (K356-K362), 5p_derivative (K364-K368), 5p_differentiation_rules (K371-K376), 5p_derivative_applications
(K379-K386), 5p_exp_log (K389-K396) and 5p_exp_log_methods (K399-K404). Every computed kind records the numbers its
question shows with ``record('m67_s6_...')``; ``scripts/gcse_verify/solvers_eursc67_s6_calculus.py`` works the answer
and every named slip out again from them.
"""
from __future__ import annotations

import math
import random
import re
from fractions import Fraction as F

import sympy as sp

from generators.eursc.maths67_kinds import mcq_kind, practice_kind
from generators.eursc.maths67_kinds_s6_tools import graph_svg, panels_svg, sample
from generators.eursc.maths67_kinds_s7_3p_analysis import _num_key, _num_tex
from generators.eursc.maths67_kinds_s7_5p_analysis import _fixed_options, _lin, _slips
from generators.eursc.maths67_kinds_tools import (
    D_, F_, I_, NONUNIT, X, frac_key, frac_tex, fx, ivl, ivl_tex, key, rounded, rounded_key, set_key, set_tex, sig3,
    tex as _tex,
)
from generators.eursc.maths_kinds_common import practice, table_html
from generators.shared.verify_hook import record

_LIM_FMT = 'a number, +oo or −oo'


def tex(e):
    """TeX with sin x, cos(2x + 1) as the lessons write them (SymPy gives \\sin{\\left(x \\right)})."""
    t = _tex(e)
    t = re.sub(r'\\(sin|cos|tan)\{\\left\(x \\right\)\}', r'\\\1 x', t)
    t = re.sub(r'\\(sin|cos|tan)\{\\left\((.*?) \\right\)\}', r'\\\1(\2)', t)
    t = re.sub(r'\\ln\{\\left\(x \\right\)\}', r'\\ln x', t)
    t = re.sub(r'\\ln\{\\left\((.*?) \\right\)\}', r'\\ln(\1)', t)
    return t


def _lim(v):
    """A limit as (key, TeX): a number, or +∞ / −∞."""
    if v == sp.oo:
        return 'oo', r'+\infty'
    if v == -sp.oo:
        return '-oo', r'-\infty'
    v = sp.nsimplify(v)
    return key(v), tex(v)


def _q(v):
    v = F(v)
    return sp.Rational(v.numerator, v.denominator)


def _shuffled(items):
    items = list(items)
    random.shuffle(items)
    return items


def _at(a, side=''):
    a_tex = {sp.oo: r'+\infty', -sp.oo: r'-\infty'}.get(a, None) or str(a)
    return rf"\lim\limits_{{x\to {a_tex}{('^' + side) if side else ''}}}"


# =====================================================================================================================
# 5p_limits
# =====================================================================================================================

@practice_kind('K356')
def lm6_substitute(tier):
    if tier == F_:
        p2, p1, p0, a = random.choice((1, 2, -1, 3)), random.randint(-6, 6), random.randint(-9, 9), random.randint(-4, 4)
        f = p2 * X ** 2 + p1 * X + p0
        rec = {'form': 'poly', 'p2': p2, 'p1': p1, 'p0': p0, 'a': a}
    else:
        while True:
            p, q_, a = random.randint(-9, 9), random.randint(-6, 6), random.randint(-4, 4)
            if a + q_ != 0:
                break
        f = (X ** 2 + p) / (X + q_)
        rec = {'form': 'frac', 'p': p, 'q': q_, 'a': a}
    v = f.subs(X, a)
    k_, t_ = _lim(v)
    q = rf"Find \({_at(a)}\left({tex(f)}\right)\)."
    s = rf"Put \(x = {a}\) into the function: the bottom is not 0, so the limit is the value, \({t_}\)."
    if rec['form'] == 'poly':
        s = rf"Put \(x = {a}\) into the polynomial: the limit is \({t_}\)."
    record('m67_s6_lim_sub', **rec)
    return practice(q, s, 'First put the value of x into the function: if you get a number, that is the limit.', 1, k_,
                    atype='limit', fmt=_LIM_FMT)


@practice_kind('K357')
def lm6_factor(tier):
    if tier == F_:
        a = random.choice([v for v in range(-6, 7) if v])
        top, bot, rec = X ** 2 - a * a, X - a, {'form': 'sq', 'a': a}
        why = rf"\(x^2-{a * a} = ({_lin(1, -a)})({_lin(1, a)})\): cancel \(({_lin(1, -a)})\) and put \(x = {a}\) into \({_lin(1, a)}\)"
    elif tier == I_:
        a, r = random.sample([v for v in range(-6, 7)], 2)
        top, bot, rec = sp.expand((X - a) * (X - r)), X - a, {'form': 'quad', 'a': a, 'b': int(-(a + r)), 'c': a * r}
        why = (rf"\(x = {a}\) gives \(\frac{{0}}{{0}}\). \({tex(top)} = ({_lin(1, -a)})({_lin(1, -r)})\): cancel "
               rf"\(({_lin(1, -a)})\) and put \(x = {a}\) into \({_lin(1, -r)}\)")
    else:
        form = random.choice(('quad2', 'root'))
        if form == 'quad2':
            while True:
                a, r, s_ = random.sample(range(-5, 6), 3)
                if s_ != a and r != a:
                    break
            top, bot = sp.expand((X - a) * (X - r)), sp.expand((X - a) * (X - s_))
            rec = {'form': 'quad2', 'a': a, 'b': int(-(a + r)), 'c': a * r, 'd': int(-(a + s_)), 'e': a * s_}
            why = (rf"Both are 0 at \(x = {a}\): \(\dfrac{{({_lin(1, -a)})({_lin(1, -r)})}}{{({_lin(1, -a)})({_lin(1, -s_)})}}\); "
                   rf"cancel \(({_lin(1, -a)})\) and put \(x = {a}\) in")
        else:
            m = random.choice((1, 2, 3, 4, 5))
            a = m * m
            top, bot, rec = sp.sqrt(X) - m, X - a, {'form': 'root', 'a': a}
            why = (rf"\(x-{a} = (\sqrt{{x}}-{m})(\sqrt{{x}}+{m})\): cancel \((\sqrt{{x}}-{m})\) and put \(x = {a}\) into "
                   rf"\(\dfrac{{1}}{{\sqrt{{x}}+{m}}}\)")
    v = sp.limit(top / bot, X, a)
    k_, t_ = _lim(v)
    q = rf"Find \({_at(a)}\dfrac{{{tex(top)}}}{{{tex(bot)}}}\)."
    s = rf"{why}. The limit is \({t_}\)."
    record('m67_s6_lim_factor', **rec)
    slips = _slips(('0', 'k67.limit_00_is_0')) if k_ != '0' else []
    return practice(q, s, 'Putting the value in gives 0/0: factorise the top and the bottom, cancel, then put it in again.',
                    2, k_, atype='limit', fmt=_LIM_FMT, answer_slips=slips)


@practice_kind('K358')
def lm6_one_sided(tier):
    if tier == D_:
        return _one_sided_fraction()
    if tier == I_:
        return _one_sided_find_k()
    while True:
        a = random.randint(-3, 3)
        m1, c1, m2, c2 = random.choice(NONUNIT), random.randint(-6, 6), random.choice(NONUNIT), random.randint(-6, 6)
        sq = tier != F_
        left = X ** 2 + c1 if sq else m1 * X + c1
        right = m2 * X + c2
        lv, rv = left.subs(X, a), right.subs(X, a)
        if lv != rv:
            break
    side = random.choice(('-', '+'))
    want, other = (lv, rv) if side == '-' else (rv, lv)
    q = (rf"\(f(x) = \begin{{cases}} {tex(left)} & \text{{if }} x < {a}\\ {tex(right)} & \text{{if }} x\geq {a}\end{{cases}}\). "
         rf"Find \({_at(a, side)} f(x)\).")
    s = (rf"From the {'left' if side == '-' else 'right'}, \(x\) is {'less' if side == '-' else 'more'} than \({a}\), so use "
         rf"\(f(x) = {tex(left if side == '-' else right)}\) and put \(x = {a}\) in: the limit is \({tex(want)}\). "
         rf"(From the other side the limit is \({tex(other)}\), so the limit at \({a}\) itself does not exist.)")
    rec = {'a': a, 'c1': c1, 'm2': m2, 'c2': c2, 'side': side, 'sq': int(sq)}
    if not sq:
        rec['m1'] = m1
    record('m67_s6_lim_side', **rec, derived=('sq',))
    return practice(q, s, 'A limit from the left uses the formula for x < a; from the right, the one for x ≥ a.', 1,
                    key(want), atype='limit', fmt=_LIM_FMT, answer_slips=_slips((key(other), 'k67.limit_wrong_piece')))


def _one_sided_find_k():
    """Backwards: the number k in the right-hand piece that makes the two one-sided limits equal."""
    while True:
        a = random.randint(-3, 3)
        c1, m2 = random.randint(-6, 6), random.choice(NONUNIT)
        lv = a * a + c1
        k = lv - m2 * a
        if k and k != lv:
            break
    q = (rf"\(f(x) = \begin{{cases}} {tex(X ** 2 + c1)} & \text{{if }} x < {a}\\ {tex(m2 * X)}+k & \text{{if }} "
         rf"x\geq {a}\end{{cases}}\), where \(k\) is a number. Find \(k\) so that \(\lim\limits_{{x\to {a}}} f(x)\) "
         rf"exists.")
    rt = 'k' if m2 * a == 0 else f'{m2 * a}+k'
    s = (rf"From the left: \({_at(a, '-')} f(x) = {par_(a)}^2{c1:+d} = {lv}\). From the right: "
         rf"\({_at(a, '+')} f(x) = {m2}\times {par_(a)}+k = {rt}\). The limit exists when the two are equal: "
         rf"\({rt} = {lv}\), so \(k = {k}\).").replace('+0 =', ' =')
    record('m67_s6_lim_side', form='k', a=a, c1=c1, m2=m2)
    return practice(q, s, 'Work out the limit from each side (with k in one of them), then make them equal.', 2,
                    key(sp.Integer(k)), atype='limit', fmt=_LIM_FMT,
                    answer_slips=_slips((key(sp.Integer(lv)), 'k67.limit_k_term_dropped')))


def _one_sided_fraction():
    """The piece on the left is a fraction that gives 0/0 at a: factorise and cancel before putting x = a in."""
    while True:
        a = random.randint(-3, 3)
        r = random.choice([v for v in range(-4, 5) if v != a])
        m2, c2 = random.choice(NONUNIT), random.randint(-6, 6)
        lv, rv = a - r, m2 * a + c2
        if lv != rv and lv != 1:
            break
    top = sp.expand((X - a) * (X - r))
    right = m2 * X + c2
    q = (rf"\(f(x) = \begin{{cases}} \dfrac{{{tex(top)}}}{{{tex(X - a)}}} & \text{{if }} x < {a}\\ {tex(right)} & "
         rf"\text{{if }} x\geq {a}\end{{cases}}\). Find \({_at(a, '-')} f(x)\).")
    s = (rf"From the left, \(x < {a}\), so use the fraction. Putting \(x = {a}\) in gives \(\dfrac{{0}}{{0}}\), so "
         rf"factorise the top first: \({tex(top)} = ({tex(X - a)})({tex(X - r)})\). Cancel \({tex(X - a)}\): for "
         rf"\(x < {a}\), \(f(x) = {tex(X - r)}\). Put \(x = {a}\) in: the limit is \({lv}\). "
         rf"(From the right the limit is \({tex(right.subs(X, a))}\), so the limit at \({a}\) itself does not exist.)")
    record('m67_s6_lim_side', form='frac', a=a, r=r, m2=m2, c2=c2, side='-', derived=('r',))
    return practice(q, s, 'From the left, use the formula for x < a. If it gives 0/0, factorise and cancel first.', 2,
                    key(sp.Integer(lv)), atype='limit', fmt=_LIM_FMT,
                    answer_slips=_slips((key(sp.Integer(rv)), 'k67.limit_wrong_piece'), ('1', 'k67.zero_over_zero_one')))


@practice_kind('K359')
def lm6_infinite(tier):
    a = random.randint(-4, 4)
    side = random.choice(('-', '+'))
    if tier == F_:
        k = random.choice(NONUNIT)
        f, rec = k / (X - a), {'form': 'k', 'k': k, 'a': a}
    elif tier == I_:
        while True:
            p, q_ = random.choice(NONUNIT), random.randint(-8, 8)
            if p * a + q_:
                break
        f, rec = (p * X + q_) / (X - a), {'form': 'lin', 'p': p, 'q': q_, 'a': a}
    else:
        if random.random() < 0.5:
            k = random.choice(NONUNIT)
            f, rec = k / (X - a) ** 2, {'form': 'sq', 'k': k, 'a': a}
        else:
            while True:
                p, q_, b = random.choice(NONUNIT), random.randint(-8, 8), random.randint(-4, 4)
                if b != a and p * a + q_:
                    break
            f, rec = (p * X + q_) / ((X - a) * (X - b)), {'form': 'two', 'p': p, 'q': q_, 'a': a, 'b': b}
    v = sp.limit(f, X, a, dir=side)
    k_, t_ = _lim(v)
    top = sp.fraction(sp.together(f))[0].subs(X, a)
    f_tex = tex(f) if not tex(f).startswith('-') else rf"\left({tex(f)}\right)"
    q = (rf"Find \({_at(a, side)}{f_tex}\). Write +∞ or −∞.")
    s = (rf"The top tends to \({top}\) and the bottom tends to 0. Just to the {'left' if side == '-' else 'right'} of "
         rf"\({a}\) (try \(x = {a - 0.01 if side == '-' else a + 0.01:g}\)) the bottom is "
         rf"{'positive' if (v == sp.oo) == (top > 0) else 'negative'}, so the limit is \({t_}\).")
    record('m67_s6_lim_inf', side=side, **rec)
    return practice(q, s, 'Find the sign of the top, and the sign of the bottom on this side of the value.', 2, k_,
                    atype='limit', fmt=_LIM_FMT, answer_slips=_slips(('-oo' if k_ == 'oo' else 'oo', 'k67.limit_side')))


@practice_kind('K360')
def lm6_infinity(tier):
    end = sp.oo
    if tier == F_:
        while True:
            a, b, c, d = random.choice(NONUNIT), random.randint(-9, 9), random.choice((1, 2, 3, 4)), random.randint(1, 9)
            if F(a, c) != F(b, d):
                break
        f, rec = (a * X + b) / (c * X + d), {'form': 'lin', 'a': a, 'b': b, 'c': c, 'd': d}
        slips = [(frac_key(F(b, d)), 'k67.limit_constant_ratio')]
    elif tier == I_:
        end = random.choice((sp.oo, -sp.oo))
        a, b, c, d = random.choice(NONUNIT), random.randint(-9, 9), random.choice((1, 2, 3)), random.randint(1, 9)
        if random.random() < 0.5:
            f, rec = (a * X + b) / (c * X ** 2 + d), {'form': 'low', 'a': a, 'b': b, 'c': c, 'd': d}
            slips = [(frac_key(F(a, c)), 'k67.limit_degree_ratio')]
        else:
            while F(a, c) == F(b, d):
                b = random.randint(-9, 9)
            f, rec = (a * X ** 2 + b) / (c * X ** 2 + d), {'form': 'equal', 'a': a, 'b': b, 'c': c, 'd': d}
            slips = [(frac_key(F(b, d)) if b else None, 'k67.limit_constant_ratio')]
    else:
        end = -sp.oo
        a, b, c, d = random.choice(NONUNIT), random.randint(-9, 9), random.choice((1, 2, 3, -1, -2)), random.randint(1, 9)
        f, rec = (a * X ** 3 + b) / (c * X ** 2 + d), {'form': 'high', 'a': a, 'b': b, 'c': c, 'd': d}
        slips = []
    v = sp.limit(f, X, end)
    k_, t_ = _lim(v)
    if rec['form'] == 'high':
        slips = [('-oo' if k_ == 'oo' else 'oo', 'k67.limit_sign_minus_inf')]
    q = rf"Find \({_at(end)}{tex(f)}\). Write +∞ or −∞ if it grows without bound."
    s = (rf"Divide the top and the bottom by the highest power of \(x\) in the bottom; every term like \(\dfrac{{1}}{{x}}\) "
         rf"tends to 0, and the highest powers decide. The limit is \({t_}\).")
    record('m67_s6_lim_infinity', end='+' if end == sp.oo else '-', **rec)
    return practice(q, s, 'Divide the top and the bottom by the highest power of x in the bottom.', 2, k_, atype='limit',
                    fmt=_LIM_FMT, answer_slips=_slips(*[(v_, n) for v_, n in slips if v_ != k_]))


@practice_kind('K361')
def lm6_endpoint(tier):
    c = random.randint(-4, 4)
    form = random.choice(('inv', 'root')) if tier == I_ else 'quot'
    if form == 'inv':
        k = random.choice(NONUNIT)
        f, side, rec = k / sp.sqrt(X - c), '+', {'form': form, 'k': k, 'c': c}
        dom = rf"x>{c}"
    elif form == 'quot':
        while True:
            p = random.randint(-6, 6)
            if c + p:
                break
        f, side, rec = (X + p) / sp.sqrt(c - X), '-', {'form': form, 'p': p, 'c': c}
        dom = rf"x<{c}"
    else:
        p, q_ = random.randint(-5, 5), random.randint(-6, 6)
        f, side, rec = (X + p) * sp.sqrt(X - c) + q_, '+', {'form': form, 'p': p, 'q': q_, 'c': c}
        dom = rf"x\geq {c}"
    v = sp.limit(f, X, c, dir=side)
    k_, t_ = _lim(v)
    q = (rf"\(f(x) = {tex(f)}\) is defined for \({dom}\). Find the limit of \(f\) at the end point of its domain, "
         rf"\({_at(c, side)} f(x)\).")
    start = (rf"The domain stops at \(x = {c}\) (where the root is 0), so approach \({c}\) from inside the domain "
             rf"only, from the {'right' if side == '+' else 'left'}. ")
    if form == 'inv':
        s = start + (rf"The root tends to 0 and stays positive, so \({k}\) is divided by a small positive number: "
                     rf"the limit is \({t_}\).")
    elif form == 'root':
        s = start + (rf"Nothing is divided by the root here, so put \(x = {c}\) in: the root is 0, and the limit is "
                     rf"\(({c}{p:+d})\times 0{q_:+d} = {t_}\).").replace('+0 =', ' =')
    else:
        top = c + p
        s = start + (rf"The top tends to \({c}{p:+d} = {top}\), which is {'negative' if top < 0 else 'positive'}. "
                     rf"The bottom \(\sqrt{{{tex(c - X)}}}\) tends to 0 and stays positive. A "
                     rf"{'negative' if top < 0 else 'positive'} number divided by a small positive number: the limit "
                     rf"is \({t_}\).")
    record('m67_s6_lim_end', **rec)
    slips = [('-oo' if k_ == 'oo' else 'oo', 'k67.limit_side')] if k_ in ('oo', '-oo') else []
    return practice(q, s, 'Approach the end point from inside the domain: the root tends to 0 and stays positive.', 2, k_,
                    atype='limit', fmt=_LIM_FMT, answer_slips=_slips(*slips))


_METHODS = ('Put the value in', 'Factorise and cancel', 'Check the sign of the bottom on each side',
            'Divide by the highest power of x')


@mcq_kind('K362')
def lm6_method(tier):
    form = random.choice(('sub', 'factor') if tier == F_ else ('sign', 'inf', 'factor_tri'))
    a = random.choice([v for v in range(-5, 6) if v])
    if form == 'factor_tri':
        r = random.choice([v for v in range(-5, 6) if v not in (a, -a)])
        top, bot, at = sp.expand((X - a) * (X - r)), X - a, a
        form = 'factor'
    elif form == 'sub':
        while True:
            p, q_ = random.randint(-9, 9), random.randint(-6, 6)
            if a + q_:
                break
        top, bot, at = X ** 2 + p, X + q_, a
    elif form == 'factor':
        top, bot, at = X ** 2 - a * a, X - a, a
    elif form == 'sign':
        p = random.randint(-6, 6)
        if p == -a:
            p += 1
        top, bot, at = X + p, X - a, a
    else:
        top, bot, at = random.choice(NONUNIT) * X ** 2 + random.randint(1, 9), random.choice((1, 2, 3)) * X ** 2 + random.randint(1, 9), sp.oo
    right = _METHODS[('sub', 'factor', 'sign', 'inf').index(form)]
    o, letter = _fixed_options(list(_METHODS), right, {m: 'k67.limit_method_check' for m in _METHODS})
    q = rf"Which method finds \({_at(at)}\dfrac{{{tex(top)}}}{{{tex(bot)}}}\)?"
    why = {'sub': rf"Putting \(x = {a}\) in gives a number (the bottom is not 0).",
           'factor': rf"Putting \(x = {a}\) in gives \(\frac{{0}}{{0}}\).",
           'sign': rf"Putting \(x = {a}\) in gives a number that is not 0, divided by 0.",
           'inf': r"\(x\) tends to \(+\infty\)."}[form]
    s = f"{why} So: {right.lower()}. Answer: <strong>{letter}</strong>"
    tp, bp = sp.Poly(top, X).all_coeffs(), sp.Poly(bot, X).all_coeffs()
    tp, bp = [0] * (3 - len(tp)) + [int(v) for v in tp], [0] * (3 - len(bp)) + [int(v) for v in bp]
    record('m67_s6_lim_method', at='oo' if at == sp.oo else str(at), t2=tp[0], t1=tp[1], t0=tp[2], b2=bp[0], b1=bp[1],
           b0=bp[2], derived=('t2', 't1', 't0', 'b2', 'b1', 'b0'))
    return q, s, 'Put the value in first: what you get tells you which method you need.', 1, o, letter


# =====================================================================================================================
# 5p_derivative
# =====================================================================================================================

@practice_kind('K364')
def dv6_average_rate(tier):
    p, q_, r = random.choice((1, 2, -1, 3, -2)), random.randint(-6, 6), random.randint(-9, 9)
    a = random.randint(-3, 4)
    h = F(random.choice((1, 2, 3))) if tier == F_ else random.choice((F(1, 2), F(1, 10), F(1, 5)))
    f = p * X ** 2 + q_ * X + r
    fa, fb = f.subs(X, a), f.subs(X, _q(a + h))
    rate = F(int(sp.nsimplify((fb - fa) / _q(h)).p), int(sp.nsimplify((fb - fa) / _q(h)).q))
    b = F(a) + h
    q = (rf"\(f(x) = {tex(f)}\). Find the average rate of change of \(f\) from \(x = {a}\) to \(x = {_num_tex(b)}\) "
         rf"(the slope of the chord between these two points of the graph).")
    s = (rf"\(f({a}) = {_num_tex(F(int(fa)))}\) and \(f({_num_tex(b)}) = {_num_tex(F(int(sp.fraction(fb)[0]), int(sp.fraction(fb)[1])))}\). "
         rf"The slope is \(\dfrac{{f({_num_tex(b)})-f({a})}}{{{_num_tex(b)}-{par_(a)}}} = {_num_tex(rate)}\).")
    record('m67_s6_avg_rate', p=p, q=q_, r=r, a=a, b=_num_key(b), derived=('b',))
    diff_ = rate * h
    slips = _slips((_num_key(diff_), 'k67.rate_not_divided')) if h != 1 else []
    return practice(q, s, 'Slope = (change in y)/(change in x) = (f(b) − f(a))/(b − a).', 2, _num_key(rate),
                    atype='fraction', answer_slips=slips)


def par_(v):
    return str(v) if v >= 0 else f'({v})'


@practice_kind('K365')
def dv6_first_principles(tier):
    h = sp.Symbol('h')
    if tier == I_:
        a, b, c = random.choice((1, 2, 3, -1, -2)), random.choice(NONUNIT), random.randint(-9, 9)
        f = a * X ** 2 + b * X + c
        diff_ = sp.expand(f.subs(X, X + h) - f)
        over = sp.expand(diff_ / h)
        record('m67_s6_first_principles', form='quad', a=a, b=b, c=c)
        slips = _slips((str(b), 'k67.fp_square_expand'))
    else:
        a = random.choice(NONUNIT)
        f = a / X
        diff_ = sp.factor(sp.together(f.subs(X, X + h) - f))
        over = sp.factor(diff_ / h)
        record('m67_s6_first_principles', form='recip', a=a)
        slips = _slips((key(a / X ** 2), 'k67.fp_reciprocal_sign'))
    fp = sp.diff(f, X)
    q = (rf"Find \(f'(x)\) from first principles, \(f'(x) = \lim\limits_{{h\to 0}}\dfrac{{f(x+h)-f(x)}}{{h}}\), "
         rf"for \(f(x) = {tex(f)}\).")
    s = (rf"Step 1: \(f(x+h)-f(x) = {tex(diff_)}\). Step 2: divide by \(h\): \({tex(over)}\). Step 3: let \(h\) tend to 0: "
         rf"\(f'(x) = {tex(fp)}\).")
    return practice(q, s, 'Write f(x + h) − f(x), simplify, divide by h, then let h tend to 0.', 3, key(fp),
                    atype='expression', fmt='e.g. 6x − 1', answer_slips=slips)


@practice_kind('K366')
def dv6_tangent(tier):
    while True:
        a = random.randint(-3, 3)
        if tier == F_:
            f = random.choice((1, 2, -1)) * X ** 2 + random.randint(-6, 6) * X + random.randint(-9, 9)
        elif tier == I_:
            f = X ** 3 + random.randint(-4, 4) * X ** 2 + random.randint(-6, 6) * X + random.randint(-5, 5)
        else:
            if random.random() < 0.5:
                k = random.choice(NONUNIT)
                f = k / X
                a = random.choice((-2, -1, 1, 2, 3))
            else:
                k = random.choice((2, 4, 6))
                f = k * sp.sqrt(X)
                a = random.choice((1, 4, 9))
        fa, m = f.subs(X, a), sp.diff(f, X).subs(X, a)
        if fa != 0 or tier == D_:
            break
    t = sp.expand(m * (X - a) + fa)
    q = rf"Find the equation of the tangent to the graph of \(f(x) = {tex(f)}\) at \(x = {a}\). Give it as \(y = mx+p\)."
    s = (rf"\(f({a}) = {tex(fa)}\). \(f'(x) = {tex(sp.diff(f, X))}\), so the slope is \(f'({a}) = {tex(m)}\). "
         rf"\(y = f'(a)(x-a)+f(a) = {tex(m)}({_lin(1, -a)}){'+' if fa >= 0 else '-'}{tex(abs(fa))}\), so \(y = {tex(t)}\).")
    record('m67_s6_tangent', fn=key(f), a=a)
    slips = _slips((key(sp.expand(m * (X - a))) if fa != 0 else None, 'k67.tangent_point_forgotten'))
    return practice(q, s, 'The tangent at x = a passes through (a, f(a)) with slope f′(a): y = f′(a)(x − a) + f(a).', 3,
                    key(t), atype='expression', fmt='e.g. y = 3x − 2', answer_slips=slips)


@mcq_kind('K367')
def dv6_read_fprime(tier):
    k = random.choice((1, -1))
    line = tier == F_                       # foundational: f is a parabola, so f′ is a straight line
    r = random.randint(-2, 2) if line else random.randint(-3, 1)
    s_ = None if line else r + random.randint(2, 3)
    fp = k * (X - r) if line else k * (X - r) * (X - s_)
    f = sp.integrate(fp, X)
    f = f - (f.subs(X, 0)) + random.choice((-1, 0, 1))
    shift = k * (X - r - 1) if line else k * (X - r - 1) * (X - s_ - 1)
    cands = {'fp': fp, 'neg': -fp, 'shift': shift, 'f': f}
    order = _shuffled(list(cands))
    panels = [[sample(sp.lambdify(X, cands[n]), -4, 4, 160)] for n in order]
    fy = [y for _, y in sample(sp.lambdify(X, f), r - 2.5 if line else r - 1.2, r + 2.5 if line else s_ + 1.2, 160)]
    lo, hi = max(math.floor(min(fy)) - 1, -12), min(math.ceil(max(fy)) + 1, 12)
    step = 1 if hi - lo <= 12 else 2
    lo, hi = lo - lo % step, hi + (-hi) % step
    svg = graph_svg([sample(sp.lambdify(X, f), -4, 4, 200)], -4, 4, lo, hi, y_step=step, aria='The graph of f')
    opts_svg = panels_svg(panels, -4, 4, -6, 6, y_step=2, aria="Four graphs numbered 1 to 4, one of them the graph of f′")
    labels = [f'Graph {n}' for n in '1234']
    right = labels[order.index('fp')]
    notes = {labels[order.index('neg')]: 'k67.fprime_sign', labels[order.index('shift')]: 'k67.fprime_zeros',
             labels[order.index('f')]: 'k67.fprime_is_f'}
    o, letter = _fixed_options(labels, right, notes)
    q = f"The graph of \\(f\\) is drawn first. Which of the graphs 1 to 4 is the graph of \\(f'\\)?{svg}{opts_svg}"
    if line:
        way = ('decreases and then increases', 'negative before', 'positive after', 'up') if k > 0 else \
            ('increases and then decreases', 'positive before', 'negative after', 'down')
        s = (rf"\(f\) turns once, at \(x = {r}\), so \(f'({r}) = 0\). \(f\) {way[0]}, so \(f'\) is {way[1]} "
             rf"\(x = {r}\) and {way[2]} it: a straight line going {way[3]} through \(({r},\,0)\). That is {right}. "
             f"Answer: <strong>{letter}</strong>")
    elif k < 0:
        s = (rf"\(f\) turns at \(x = {r}\) and \(x = {s_}\), so \(f'\) is 0 there. \(f\) increases between them, so \(f'\) is "
             rf"positive there, and negative outside. That is {right}. Answer: <strong>{letter}</strong>")
    else:
        s = (rf"\(f\) turns at \(x = {r}\) and \(x = {s_}\), so \(f'\) is 0 there. \(f\) decreases between them, so \(f'\) is "
             rf"negative there, and positive outside. That is {right}. Answer: <strong>{letter}</strong>")
    rec = {'k': k, 'r': r, 'c': int(f.subs(X, 0))}
    if not line:
        rec['s'] = s_
    rec.update({f'p{i}': key(cands[n]) for i, n in enumerate(order)})
    record('m67_s6_read_fprime', **rec, derived=tuple(rec))
    return q, s, "f′ is 0 where f turns, positive where f increases and negative where f decreases.", 1, o, letter


@practice_kind('K368')
def dv6_power_rule(tier):
    if tier == F_:
        a, b, c, d = random.choice(NONUNIT), random.randint(-6, 6), random.randint(-9, 9), random.choice(NONUNIT + (7, 8))
        f = a * X ** 3 + b * X ** 2 + c * X + d
        f_tex = tex(f)
        slips = [(key(sp.diff(f, X) + d), 'k67.constant_derivative')]
        rewrite = ''
    elif tier == I_:
        a, b, c = random.choice(NONUNIT), random.choice(NONUNIT), random.choice(NONUNIT)
        f = a * X ** 2 + b / X + c / X ** 2
        f_tex = rf"{a}x^2{'+' if b > 0 else '-'}\dfrac{{{abs(b)}}}{{x}}{'+' if c > 0 else '-'}\dfrac{{{abs(c)}}}{{x^2}}"
        rewrite = rf"Write the fractions as powers: \(f(x) = {a}x^2{b:+d}x^{{-1}}{c:+d}x^{{-2}}\). "
        slips = [(key(2 * a * X - b - 2 * c / X), 'k67.power_negative_index')]
    else:
        a, b, c = random.choice((2, 4, 6, -4)), random.choice(NONUNIT), random.randint(-9, 9)
        f = a * sp.sqrt(X) + b / X ** 2 + c
        f_tex = rf"{a}\sqrt{{x}}{'+' if b > 0 else '-'}\dfrac{{{abs(b)}}}{{x^2}}{c:+d}" if c else \
            rf"{a}\sqrt{{x}}{'+' if b > 0 else '-'}\dfrac{{{abs(b)}}}{{x^2}}"
        rewrite = rf"Write the root and the fraction as powers: \(f(x) = {a}x^{{\frac{{1}}{{2}}}}{b:+d}x^{{-2}}{f'{c:+d}' if c else ''}\). "
        slips = [(key(a / (2 * sp.sqrt(X)) - 2 * b / X), 'k67.power_negative_index')]
    fp = sp.diff(f, X)
    q = rf"Differentiate \(f(x) = {f_tex}\)."
    s = rewrite + rf"Use \((x^n)' = nx^{{n-1}}\) on each term (a number alone gives 0): \(f'(x) = {tex(fp)}\)."
    record('m67_s6_power_rule', fn=key(f))
    return practice(q, s, 'Write every term as a power of x, then use (xⁿ)′ = nxⁿ⁻¹ on each term.', 2, key(fp),
                    atype='expression', fmt='e.g. 6x − 2/x³', answer_slips=_slips(*slips))


# =====================================================================================================================
# 5p_differentiation_rules
# =====================================================================================================================

def _deriv_practice(q, s, hint, marks, fp, slips, fmt='e.g. 6x² + 2x'):
    return practice(q, s, hint, marks, key(fp), atype='expression', fmt=fmt, answer_slips=_slips(*slips))


@practice_kind('K371')
def dr6_product(tier):
    if tier == F_:
        a, b, c, d = random.choice(NONUNIT), random.randint(-6, 6), random.choice(NONUNIT), random.randint(-6, 6)
        u, v = a * X + b, c * X ** 2 + d
    elif tier == I_:
        a, b, c = random.randint(-5, 5), random.choice(NONUNIT), random.randint(-6, 6)
        u, v = X ** 2 + a, b * X ** 3 + c
    else:
        n = random.choice((1, 2, 3))
        u, v = X ** n, random.choice((sp.sin, sp.cos))(X)
    fp = sp.diff(u, X) * v + u * sp.diff(v, X)
    f_tex = rf"({tex(u)})({tex(v)})" if tier != D_ else tex(u * v)
    q = rf"Differentiate \(f(x) = {f_tex}\) with the product rule."
    uv_ = rf"\left({tex(sp.diff(u, X))}\right)\left({tex(v)}\right)+\left({tex(u)}\right)\left({tex(sp.diff(v, X))}\right)"
    simple = tex(sp.expand(fp)) if tier != D_ else tex(fp)
    s = (rf"\(u = {tex(u)}\), \(u' = {tex(sp.diff(u, X))}\); \(v = {tex(v)}\), \(v' = {tex(sp.diff(v, X))}\). "
         rf"\(f'(x) = u'v+uv'\) \(= {uv_}\) \(= {simple}\).")
    record('m67_s6_product', u=key(u), v=key(v))
    slips = [(key(sp.expand(sp.diff(u, X) * sp.diff(v, X))), 'k67.product_rule_one_term')]
    return _deriv_practice(q, s, '(uv)′ = u′v + uv′.', 2, fp, slips)


@practice_kind('K372')
def dr6_quotient(tier):
    while True:
        if tier == F_:
            a, b, c, d = random.choice(NONUNIT), random.randint(-6, 6), random.choice((1, 2, 3)), random.randint(-6, 6)
            u, v = a * X + b, c * X + d
            ok = a * d - b * c != 0
        elif tier == I_:
            a, b = random.randint(-6, 6), random.choice([v for v in range(-5, 6) if v])
            u, v = X ** 2 + a, X + b
            ok = True
        else:
            if random.random() < 0.5:
                a = random.randint(1, 9)
                u, v = X, X ** 2 + a
            else:
                u, v = random.choice((sp.sin, sp.cos))(X), X
            ok = True
        if ok:
            break
    fp = (sp.diff(u, X) * v - u * sp.diff(v, X)) / v ** 2
    top = sp.expand(sp.diff(u, X) * v - u * sp.diff(v, X))
    q = rf"Differentiate \(f(x) = \dfrac{{{tex(u)}}}{{{tex(v)}}}\) with the quotient rule."
    s = (rf"\(u = {tex(u)}\), \(u' = {tex(sp.diff(u, X))}\); \(v = {tex(v)}\), \(v' = {tex(sp.diff(v, X))}\). "
         rf"\(f'(x) = \dfrac{{u'v-uv'}}{{v^2}} = \dfrac{{{tex(top)}}}{{({tex(v)})^2}}\)"
         + (rf" \(= {tex(sp.factor(sp.cancel(fp)))}\)." if tier == F_ and sp.gcd(sp.Poly(top, X).content(),
                                                                                   sp.Poly(v, X).content() ** 2) != 1
            else "."))
    record('m67_s6_quotient', u=key(u), v=key(v))
    slips = [(key((u * sp.diff(v, X) - sp.diff(u, X) * v) / v ** 2), 'k67.quotient_rule_sign')]
    return _deriv_practice(q, s, '(u/v)′ = (u′v − uv′)/v²: the derivative of the top comes first.', 2, fp, slips,
                           fmt='e.g. (2x + 1)/(x − 3)²')


@practice_kind('K373')
def dr6_chain(tier):
    if tier == F_:
        a, b, n = random.choice((2, 3, 4, 5, 6)), random.choice(NONUNIT), random.choice((2, 3, 4, 5))
        inner, outer = a * X + b, 'pow'
    elif tier == I_:
        a, b, n = random.choice((1, 2, 3)), random.choice(NONUNIT), random.choice((3, 4, 5))
        inner, outer = a * X ** 2 + b, 'pow'
    else:
        a, b, n = random.choice((1, 2, 3)), random.choice((1, 2, 4, 5, 9)), None
        inner, outer = a * X ** 2 + b, 'root'
    f = inner ** n if outer == 'pow' else sp.sqrt(inner)
    fp = sp.diff(f, X)
    du = sp.diff(inner, X)
    q = rf"Differentiate \(f(x) = {tex(f)}\) with the chain rule."
    if outer == 'pow':
        s = (rf"The inside is \(u = {tex(inner)}\), with \(u' = {tex(du)}\). \(f'(x) = {n}u^{{{n - 1}}}\times u' = "
             rf"{tex(fp)}\).")
        slip = n * inner ** (n - 1)
    else:
        s = (rf"The inside is \(u = {tex(inner)}\), with \(u' = {tex(du)}\). \(f'(x) = \dfrac{{1}}{{2\sqrt{{u}}}}\times u' = "
             rf"{tex(fp)}\).")
        slip = 1 / (2 * sp.sqrt(inner))
    record('m67_s6_chain', fn=key(f))
    return _deriv_practice(q, s, 'Differentiate the outside function, keep the inside as it is, then multiply by the '
                           'derivative of the inside.', 2, fp, [(key(slip), 'k67.chain_forgot_inner')],
                           fmt='e.g. 15(3x + 1)⁴')


@practice_kind('K374')
def dr6_trig(tier):
    k = random.choice(NONUNIT)
    if tier == F_:
        m = random.choice(NONUNIT)
        f = k * sp.sin(X) + m * sp.cos(X)
        slips = [(key(k * sp.cos(X) + m * sp.sin(X)), 'k67.trig_cos_sign')]
    else:
        a, b = random.choice((2, 3, 4, 5, 6)), random.randint(-4, 4)
        fn = sp.sin if tier == I_ else sp.cos
        f = k * fn(a * X + b)
        slips = [(key(sp.diff(k * fn(X), X).subs(X, a * X + b)), 'k67.chain_forgot_inner')]
        if fn == sp.cos:
            slips.append((key(k * a * sp.sin(a * X + b)), 'k67.trig_cos_sign'))
    fp = sp.diff(f, X)
    q = rf"Differentiate \(f(x) = {tex(f)}\) (\(x\) in radians)."
    s = (r"\((\sin x)' = \cos x\) and \((\cos x)' = -\sin x\); for a bracket \(ax+b\), multiply by \(a\) (the chain rule). "
         rf"\(f'(x) = {tex(fp)}\).")
    record('m67_s6_trig_deriv', fn=key(f))
    return _deriv_practice(q, s, '(sin x)′ = cos x, (cos x)′ = −sin x, and multiply by the derivative of the inside.', 1,
                           fp, slips, fmt='e.g. 6cos(2x + 1)')


_RULES = ('The product rule', 'The quotient rule', 'The chain rule', 'Differentiate term by term (a sum)')


def _rule_pool():
    a, b, c, n = random.choice((2, 3, 4)), random.randint(1, 7), random.choice((2, 3, 5)), random.choice((3, 4, 5))
    return [
        ('product', f'x^{n}*sin(x)', rf'x^{n}\sin x'), ('product', f'({a}*x+{b})*(x^2-{c})', rf'({a}x+{b})(x^2-{c})'),
        ('product', f'x^2*cos({a}*x)', rf'x^2\cos({a}x)'),
        ('quotient', f'({a}*x+{b})/(x-{c})', rf'\dfrac{{{a}x+{b}}}{{x-{c}}}'),
        ('quotient', f'sin(x)/x^{a}', rf'\dfrac{{\sin x}}{{x^{a}}}'),
        ('chain', f'({a}*x^2+{b})^{n}', rf'({a}x^2+{b})^{n}'), ('chain', f'sqrt({a}*x+{b})', rf'\sqrt{{{a}x+{b}}}'),
        ('chain', f'sin({a}*x+{b})', rf'\sin({a}x+{b})'),
        ('sum', f'x^{n}+sin(x)', rf'x^{n}+\sin x'), ('sum', f'{a}*x^2-cos(x)+{b}', rf'{a}x^2-\cos x+{b}'),
    ]


def _rule_pool_hidden():
    """A second rule hides inside (x·sin(2x), sin(2x)/(x + b), (x² + sin x)ⁿ, xⁿ sin x + ax²): only the last step
    counts."""
    a, b, n = random.choice((2, 3, 4)), random.randint(1, 7), random.choice((2, 3, 4))
    return [
        ('product', f'x*sin({a}*x)', rf'x\sin({a}x)'), ('product', f'x*(x^2+{b})^{n}', rf'x(x^2+{b})^{n}'),
        ('quotient', f'sin({a}*x)/(x+{b})', rf'\dfrac{{\sin({a}x)}}{{x+{b}}}'),
        ('quotient', f'cos(x)/(x^2+{b})', rf'\dfrac{{\cos x}}{{x^2+{b}}}'),
        ('chain', f'sin(x)^{n}', rf'\sin^{n}x'), ('chain', f'(x^2+sin(x))^{n}', rf'(x^2+\sin x)^{n}'),
        ('chain', f'cos(x^2+{b})', rf'\cos(x^2+{b})'),
        ('sum', f'x^{n}*sin(x)+{a}*x^2', rf'x^{n}\sin x+{a}x^2'), ('sum', f'sin({a}*x)+x^2', rf'\sin({a}x)+x^2'),
    ]


@mcq_kind('K375')
def dr6_which_rule(tier):
    form, f_key, f_tex = random.choice(_rule_pool() if tier == F_ else _rule_pool_hidden())
    right = _RULES[('product', 'quotient', 'chain', 'sum').index(form)]
    o, letter = _fixed_options(list(_RULES), right, {r_: 'k67.rule_last_operation' for r_ in _RULES})
    last = {'product': 'multiplying two functions', 'quotient': 'dividing one function by another',
            'chain': 'applying a function to a bracket (a function of a function)', 'sum': 'adding the terms'}[form]
    q = rf"Which rule do you use first to differentiate \(f(x) = {f_tex}\)?"
    s = f"The last step in working out f(x) for a number x is {last}. So: {right.lower()}. Answer: <strong>{letter}</strong>"
    record('m67_s6_which_rule', fn=f_key)
    return q, s, 'Ask what you would do last to work out f(x) for a number x.', 1, o, letter


@practice_kind('K376')
def dr6_second(tier):
    if tier == F_:
        f = random.choice((1, 2, -1)) * X ** 3 + random.randint(-6, 6) * X ** 2 + random.randint(-9, 9) * X + random.randint(-5, 5)
        a, var = random.randint(-3, 3), 'x'
        q = rf"\(f(x) = {tex(f)}\). Find \(f''({a})\)."
    elif tier == I_:
        b, c = random.choice(NONUNIT), random.randint(-5, 5)
        f = X ** 2 * (b * X + c)
        a, var = random.randint(-3, 3), 'x'
        q = rf"\(f(x) = x^2({_lin(b, c)})\). Find \(f''({a})\)."
    else:
        f = random.choice((1, 2)) * X ** 3 + random.randint(-9, -3) * X ** 2 + random.randint(1, 12) * X
        a, var = random.randint(1, 5), 't'
        q = (rf"An object moves on a line; its position at time \(t\) seconds is \(s(t) = {tex(f).replace('x', 't')}\) metres. "
             rf"Find its acceleration at \(t = {a}\).")
    f1, f2 = sp.diff(f, X), sp.diff(f, X, 2)
    val = int(f2.subs(X, a))
    name = 's' if var == 't' else 'f'
    s = (rf"\({name}'({var}) = {tex(f1).replace('x', var)}\) and \({name}''({var}) = {tex(f2).replace('x', var)}\), so "
         rf"\({name}''({a}) = {val}\)" + (r" m/s²." if var == 't' else '.'))
    record('m67_s6_second', fn=key(f), a=a)
    return practice(q, s, 'Differentiate twice, then put the value in.', 2, str(val), atype='number',
                    answer_slips=_slips((str(int(f1.subs(X, a))), 'k67.second_is_first')))


# =====================================================================================================================
# 5p_derivative_applications
# =====================================================================================================================

def _cubic(k, r, s_, c):
    """A cubic with whole coefficients whose derivative is 6k(x − r)(x − s): k(2x³ − 3(r + s)x² + 6rsx) + c."""
    return k * (2 * X ** 3 - 3 * (r + s_) * X ** 2 + 6 * r * s_ * X) + c


def _coeffs(f):
    cs = [int(v) for v in sp.Poly(f, X).all_coeffs()]
    cs = [0] * (4 - len(cs)) + cs
    return dict(zip(('p3', 'p2', 'p1', 'p0'), cs))


def _ivl_tex(lo, hi):
    left = r'\left]-\infty' if lo is None else rf'\left[{lo}'
    right = r'+\infty\right[' if hi is None else rf'{hi}\right]'
    return rf"{left},\,{right}"


def _ivl_key(lo, hi):
    return f"{']-oo' if lo is None else '[' + str(lo)}, {'+oo[' if hi is None else str(hi) + ']'}"


@practice_kind('K379')
def da6_monotone(tier):
    want = random.choice(('increases', 'decreases'))
    if tier == F_:
        a, h, c = random.choice((1, -1, 2, -2)), random.randint(-5, 5), random.randint(-6, 6)
        f = sp.expand(a * (X - h) ** 2 + c)
        up_right = a > 0
        parts = [(h, None)] if (want == 'increases') == up_right else [(None, h)]
        other = [(None, h)] if parts == [(h, None)] else [(h, None)]
        why = rf"\(f'(x) = {tex(sp.diff(f, X))}\), which is 0 at \(x = {h}\)"
    else:
        k = random.choice((1, -1)) if tier == D_ else 1
        r = random.randint(-4, 2)
        s_ = r + random.randint(1, 4)
        f = _cubic(k, r, s_, random.randint(-5, 5))
        outer = [(None, r), (s_, None)]
        inner = [(r, s_)]
        pos = outer if k > 0 else inner
        neg = inner if k > 0 else outer
        parts, other = (pos, neg) if want == 'increases' else (neg, pos)
        why = rf"\(f'(x) = {tex(sp.factor(sp.diff(f, X)))}\), which is 0 at \(x = {r}\) and \(x = {s_}\)"
    key_ = ' U '.join(_ivl_key(*p) for p in parts)
    q = (rf"\(f(x) = {tex(f)}\). Find the intervals on which \(f\) {want}: write one interval, or two intervals joined "
         rf"by U.")
    rel_tex = r'\geq' if want == 'increases' else r'\leq'
    s = (rf"{why}. A sign table of \(f'\) shows that \(f'(x){rel_tex} 0\) on "
         + r'\(' + r'\cup '.join(_ivl_tex(*p) for p in parts) + r'\)' + f": \\(f\\) {want} on "
         + (r"each of these intervals (separately, not across the gap between them)." if len(parts) > 1 else
            r"this interval."))
    record('m67_s6_monotone_f', want_word=want, **_coeffs(f))
    slips = _slips((' U '.join(_ivl_key(*p) for p in other), 'k67.monotone_sign_swapped'))
    return practice(q, s, 'f increases where f′(x) ≥ 0 and decreases where f′(x) ≤ 0: make a sign table of f′.', 2,
                    key_, atype='interval', fmt='e.g. ]−∞, −1] U [3, +∞[', answer_slips=slips)


@practice_kind('K380')
def da6_extremum_value(tier):
    if tier == F_:
        a, h, c = random.choice((1, -1, 2, -2)), random.randint(-5, 5), random.randint(-9, 9)
        f = sp.expand(a * (X - h) ** 2 + c)
        kind, xe = ('minimum' if a > 0 else 'maximum'), h
        why = rf"\(f'(x) = {tex(sp.diff(f, X))} = 0\) at \(x = {h}\)"
    else:
        k = random.choice((1, -1))
        r = random.randint(-3, 2)
        s_ = r + random.randint(1, 3)
        f = _cubic(k, r, s_, random.randint(-6, 6))
        kind = random.choice(('maximum', 'minimum'))
        xe = (r if k > 0 else s_) if kind == 'maximum' else (s_ if k > 0 else r)
        why = rf"\(f'(x) = {tex(sp.factor(sp.diff(f, X)))}\) is 0 at \(x = {r}\) and \(x = {s_}\); the sign table shows the local {kind} at \(x = {xe}\)"
    val = int(f.subs(X, xe))
    if tier == D_:
        # backwards: the local extremum value is given, and the constant term k is unknown
        c0 = int(f.subs(X, 0))
        g = f - c0
        other = s_ if xe == r else r
        q = (rf"\(f(x) = {tex(g)}+k\), where \(k\) is a number. The local {kind} value of \(f\) is \({val}\). "
             rf"Find \(k\).")
        s = (rf"{why}. So \(f({xe}) = {int(g.subs(X, xe))}+k = {val}\), which gives \(k = {c0}\).")
        rec = _coeffs(g)
        rec.pop('p0')
        record('m67_s6_extremum', kind_word=kind, form='k', V=val, **rec)
        return practice(q, s, 'Find where f has its local ' + kind + ', then write f there = the value and solve for k.',
                        3, str(c0), atype='number',
                        answer_slips=_slips((str(val - int(g.subs(X, other))), 'k67.extremum_k_other_point')))
    q = rf"\(f(x) = {tex(f)}\). Find the local {kind} value of \(f\)."
    s = rf"{why}. The local {kind} value is \(f({xe}) = {val}\)."
    record('m67_s6_extremum', kind_word=kind, **_coeffs(f))
    return practice(q, s, "Solve f′(x) = 0, decide the nature with a sign table, then work out f there.", 2, str(val),
                    atype='number', answer_slips=_slips((str(xe), 'k67.extremum_x_not_value')))


_NATURE = ('A local maximum', 'A local minimum', 'Neither a maximum nor a minimum')


@mcq_kind('K381')
def da6_nature(tier):
    c = random.randint(-3, 3)
    a = random.choice((1, 2, -1, -2))
    d = random.randint(-5, 5)
    if tier == F_:
        form = 'quad'
    elif tier == I_:
        form = 'cube_turn'
    else:
        form = random.choice(('cube_flat', 'quart'))
    if form == 'quad':
        f = sp.expand(a * (X - c) ** 2 + d)
    elif form == 'cube_turn':
        other = c + random.choice((-3, -2, 2, 3))
        f = sp.expand(a * (2 * X ** 3 - 3 * (c + other) * X ** 2 + 6 * c * other * X) + d)
    elif form == 'cube_flat':
        f = sp.expand(a * (X - c) ** 3 + d)
    else:
        f = sp.expand(a * (X - c) ** 4 + d)
    f2 = sp.diff(f, X, 2).subs(X, c)
    left, right_ = sp.diff(f, X).subs(X, c - sp.Rational(1, 10)), sp.diff(f, X).subs(X, c + sp.Rational(1, 10))
    right = _NATURE[0] if left > 0 > right_ else _NATURE[1] if left < 0 < right_ else _NATURE[2]
    notes = {}
    if f2 != 0:
        notes[_NATURE[1] if right == _NATURE[0] else _NATURE[0]] = 'k67.nature_fpp_sign'
    else:
        notes[_NATURE[2] if right != _NATURE[2] else _NATURE[0]] = 'k67.nature_fpp_zero'
    o, letter = _fixed_options(list(_NATURE), right, notes)
    q = (rf"\(f(x) = {tex(f)}\) has a stationary point at \(x = {c}\). Is it a local maximum, a local minimum or neither?")
    if f2 != 0:
        s = (rf"\(f''(x) = {tex(sp.diff(f, X, 2))}\), so \(f''({c}) = {f2}\), which is "
             rf"{'positive: a local minimum' if f2 > 0 else 'negative: a local maximum'}.")
    else:
        s = (rf"\(f''({c}) = 0\), so the second-derivative test tells you nothing. The signs of \(f'\) just before and just "
             rf"after \(x = {c}\) are {'+' if left > 0 else '−'} and {'+' if right_ > 0 else '−'}: "
             + {_NATURE[0]: 'a local maximum.', _NATURE[1]: 'a local minimum.',
                _NATURE[2]: 'the same sign on both sides, so neither (the graph only flattens out).'}[right])
    s += f" Answer: <strong>{letter}</strong>"
    record('m67_s6_nature', fn=key(f), c=c)
    return q, s, 'Use the signs of f′ just before and just after the point (or the sign of f″ when it is not 0).', 2, o, \
        letter


@practice_kind('K382')
def da6_inflexion(tier):
    if tier == D_:
        # difficult: f in factored form a(x − p)²(x − q): expand (or use the product rule) first
        while True:
            a = random.choice((1, -1, 2))
            p, q0 = random.randint(-3, 3), random.randint(-4, 4)
            if p != q0 and (2 * p + q0) % 3 == 0:
                break
        f = sp.expand(a * (X - p) ** 2 * (X - q0))
        x0 = (2 * p + q0) // 3
        y0 = int(f.subs(X, x0))
        shown = ('' if a == 1 else '-' if a == -1 else str(a)) + rf"({tex(X - p)})^2({tex(X - q0)})"
        q = rf"Find the point of inflexion of the graph of \(f(x) = {shown}\)."
        s = (rf"Expand first: \(f(x) = {tex(f)}\). Then \(f''(x) = {tex(sp.diff(f, X, 2))}\), which is 0 at "
             rf"\(x = {x0}\) and changes sign there. \(f({x0}) = {y0}\), so the point of inflexion is \(({x0},\,{y0})\).")
        rec = _coeffs(f)
        record('m67_s6_inflexion', **rec, derived=tuple(rec))
        return practice(q, s, "Expand f first; then solve f″(x) = 0, check that f″ changes sign, and work out f there.",
                        3, f'({x0}, {y0})', atype='point', fmt='e.g. (1, −3)')
    a = random.choice((1, -1, 2))
    x0 = random.randint(-3, 3)
    b = -3 * a * x0
    c, d = random.randint(-9, 9), random.randint(-9, 9)
    f = a * X ** 3 + b * X ** 2 + c * X + d
    y0 = int(f.subs(X, x0))
    q = rf"Find the point of inflexion of the graph of \(f(x) = {tex(f)}\)."
    s = (rf"\(f''(x) = {tex(sp.diff(f, X, 2))}\), which is 0 at \(x = {x0}\) and changes sign there. "
         rf"\(f({x0}) = {y0}\), so the point of inflexion is \(({x0},\,{y0})\).")
    record('m67_s6_inflexion', **_coeffs(f))
    return practice(q, s, "Solve f″(x) = 0, check that f″ changes sign, then work out f there.", 2, f'({x0}, {y0})',
                    atype='point', fmt='e.g. (1, −3)')


@mcq_kind('K383')
def da6_from_fprime(tier):
    k = random.choice((1, -1))
    r = random.randint(-3, 0)
    s_ = r + random.choice((2, 4))
    m = (r + s_) // 2
    ask = 'maximum' if tier == F_ else random.choice(('maximum', 'minimum'))
    fp = k * (X - r) * (X - s_)
    xmax = r if k > 0 else s_
    want = xmax if ask == 'maximum' else (s_ if xmax == r else r)
    other = r if want == s_ else s_
    texts = [rf"\(x = {r}\)", rf"\(x = {m}\)", rf"\(x = {s_}\)", f"\\(f\\) has no local {ask}"]
    right = rf"\(x = {want}\)"
    notes = {rf"\(x = {other}\)": 'k67.fprime_max_min_swapped', rf"\(x = {m}\)": 'k67.fprime_turning_is_inflexion'}
    o, letter = _fixed_options(texts, right, notes)
    pts = sample(sp.lambdify(X, fp), -5, 5, 200)
    svg = graph_svg([pts], -5, 5, -6, 6, y_step=2, labels=('x', 'y = f′(x)'), aria="The graph of f′")
    q = f"The graph of \\(f'\\), the derivative of \\(f\\), is drawn below. Where does \\(f\\) have a local {ask}?{svg}"
    s = (rf"\(f'\) is 0 at \(x = {r}\) and \(x = {s_}\). At \(x = {want}\) the graph of \(f'\) crosses the \(x\)-axis "
         rf"from {'above to below' if ask == 'maximum' else 'below to above'} (\(f\) {'stops increasing' if ask == 'maximum' else 'stops decreasing'}): "
         rf"a local {ask} of \(f\). Where \(f'\) itself turns (\(x = {m}\)), \(f\) has a point of inflexion. "
         f"Answer: <strong>{letter}</strong>")
    record('m67_s6_from_fprime', ask_word=ask, k=k, r=r, s=s_, derived=('k', 'r', 's'))
    return q, s, "f has a local maximum where f′ changes from + to −, and a local minimum where it changes from − to +.", \
        1, o, letter


@practice_kind('K384')
def da6_optimise(tier):
    form = 'fence' if tier == I_ and random.random() < 0.5 else random.choice(('product', 'sheet')) if tier == D_ else 'product'
    if form == 'fence':
        L = 4 * random.randint(5, 25)
        q = (rf"A farmer has \({L}\) m of fence to make three sides of a rectangular pen against a long wall. The two sides "
             rf"at right angles to the wall are \(x\) m long. Find the largest possible area of the pen, in m².")
        xm, best = F(L, 4), F(L * L, 8)
        s = (rf"The area is \(A(x) = x({L}-2x)\), for \(0 < x < {L // 2}\). \(A'(x) = {L}-4x = 0\) at \(x = {_num_tex(xm)}\), "
             rf"where \(A'\) changes from + to −: a maximum. The largest area is \(A({_num_tex(xm)}) = {_num_tex(best)}\) m².")
        rec = {'form': form, 'L': L}
    elif form == 'product':
        S = 3 * random.randint(3, 10)
        q = (rf"Two positive numbers \(x\) and \(y\) add up to \({S}\). Find the largest possible value of \(xy^2\).")
        xm, best = F(S, 3), F(4 * S ** 3, 27)
        s = (rf"\(y = {S}-x\), so \(P(x) = x({S}-x)^2\) \(= x^3-{2 * S}x^2+{S * S}x\) for \(0 < x < {S}\). "
             rf"\(P'(x) = 3x^2-{4 * S}x+{S * S}\) \(= ({S}-x)({S}-3x) = 0\) at \(x = {S // 3}\) "
             rf"(the other root, \(x = {S}\), is not in the domain), where \(P'\) changes from + to −. The largest value is "
             rf"\(P({S // 3}) = {S // 3}\times {2 * S // 3}^2 = {_num_tex(best)}\).")
        rec = {'form': form, 'S': S}
    else:
        a = 6 * random.randint(2, 5)
        q = (rf"Squares of side \(x\) cm are cut from the corners of a square sheet of card of side \({a}\) cm, and the sides "
             rf"are folded up to make an open box. Find the largest possible volume of the box, in cm³.")
        xm, best = F(a, 6), F(2 * a ** 3, 27)
        s = (rf"\(V(x) = x({a}-2x)^2\) \(= 4x^3-{4 * a}x^2+{a * a}x\) for \(0 < x < {a // 2}\). "
             rf"\(V'(x) = 12x^2-{8 * a}x+{a * a}\) \(= ({a}-2x)({a}-6x) = 0\) at \(x = {a // 6}\) (the other "
             rf"root is not in the domain), where \(V'\) changes from + to −. The largest volume is "
             rf"\(V({a // 6}) = {a // 6}\times {a - a // 3}^2 = {_num_tex(best)}\) cm³.")
        rec = {'form': form, 'a': a}
    record('m67_s6_optimise', **rec)
    return practice(q, s, 'Write the quantity with x only, find where its derivative is 0, and check it is a maximum.', 4,
                    _num_key(best), atype='fraction', answer_slips=_slips((_num_key(xm), 'k67.extremum_x_not_value')))


@practice_kind('K385')
def da6_motion(tier):
    p = random.randint(1, 3)
    q0 = p + random.randint(1, 3)
    c = random.randint(0, 10)
    st = 2 * X ** 3 - 3 * (p + q0) * X ** 2 + 6 * p * q0 * X + c
    v, acc = sp.diff(st, X), sp.diff(st, X, 2)
    s_tex = tex(st).replace('x', 't')
    lead = rf"An object moves on a line; its position at time \(t\) seconds is \(s(t) = {s_tex}\) metres. "
    if tier == F_:
        t0 = random.randint(0, 5)
        val, slip = int(v.subs(X, t0)), int(st.subs(X, t0))
        q = lead + rf"Find its velocity at \(t = {t0}\)."
        s = rf"\(v(t) = s'(t) = {tex(v).replace('x', 't')}\), so \(v({t0}) = {val}\) m/s."
        note, ask = 'k67.motion_position', 'v'
    elif tier == I_:
        t0 = random.randint(0, 5)
        val, slip = int(acc.subs(X, t0)), int(v.subs(X, t0))
        q = lead + rf"Find its acceleration at \(t = {t0}\)."
        s = rf"\(v(t) = {tex(v).replace('x', 't')}\) and \(a(t) = v'(t) = {tex(acc).replace('x', 't')}\), so \(a({t0}) = {val}\) m/s²."
        note, ask = 'k67.second_is_first', 'a'
    else:
        t0 = None
        val, slip = p, F(p + q0, 2)
        q = lead + r"At what time does it first turn round?"
        s = (rf"\(v(t) = {tex(v).replace('x', 't')} = 6(t-{p})(t-{q0})\). \(v\) changes sign at \(t = {p}\) (from + to −): "
             rf"the object turns round for the first time at \(t = {p}\) s.")
        note, ask = 'k67.motion_accel_zero', 'turn'
    rec = {'ask': ask, **{k_: v_ for k_, v_ in _coeffs(st).items()}}
    if t0 is not None:
        rec['t'] = t0
    record('m67_s6_motion', **rec)
    return practice(q, s, 'Velocity v = s′(t), acceleration a = v′(t); the object turns round where v changes sign.', 2,
                    _num_key(F(val)), atype='fraction', answer_slips=_slips((_num_key(F(slip)), note)))


@practice_kind('K386')
def da6_count_solutions(tier):
    k = 1
    r = random.randint(-3, 1)
    s_ = r + random.randint(1, 3)
    f = _cubic(k, r, s_, random.randint(-4, 4))
    M, m = int(f.subs(X, r)), int(f.subs(X, s_))
    K = random.choice((M, m, random.randint(m + 1, M - 1) if M - m > 1 else M, M + random.randint(1, 6),
                       m - random.randint(1, 6)))
    count = 3 if m < K < M else 2 if K in (M, m) else 1
    rows = [['\\(x\\)', '\\(-\\infty\\)', '', f'\\({r}\\)', '', f'\\({s_}\\)', '', '\\(+\\infty\\)'],
            ["\\(f(x)\\)", '\\(-\\infty\\)', '↗', f'\\({M}\\)', '↘', f'\\({m}\\)', '↗', '\\(+\\infty\\)']]
    if tier == D_:
        # from the formula: the pupil builds the table of variations first
        q = rf"\(f(x) = {tex(f)}\). How many solutions does the equation \(f(x) = {K}\) have?"
        first = (rf"\(f'(x) = {tex(sp.factor(sp.diff(f, X)))}\) is 0 at \(x = {r}\) and \(x = {s_}\): \(f\) increases, "
                 rf"then decreases, then increases, with \(f({r}) = {M}\) and \(f({s_}) = {m}\). ")
    else:
        q = (rf"The table of variations of a function \(f\) defined on \(\mathbb{{R}}\) is shown. How many solutions "
             rf"does the equation \(f(x) = {K}\) have?"
             + table_html(rows).replace('padding:4px 12px;', 'padding:4px 7px;'))      # eight columns fit 390 px
        first = ''
    s = first + (rf"Check each part where \(f\) only increases or only decreases: \(]-\infty,\,{r}]\) (from \(-\infty\) to \({M}\)), "
         rf"\([{r},\,{s_}]\) (from \({M}\) down to \({m}\)) and \([{s_},\,+\infty[\) (from \({m}\) to \(+\infty\)). "
         rf"\({K}\) is reached {count} time{'s' if count > 1 else ''}"
         + ((rf" (\({K}\) is the local maximum, reached at \(x = {r}\), and once more on \([{s_},\,+\infty[\))" if K == M else
             rf" (\({K}\) is the local minimum, reached at \(x = {s_}\), and once more on \(]-\infty,\,{r}]\))")
            if count == 2 else '')
         + f", so there {'is' if count == 1 else 'are'} {count} solution{'s' if count > 1 else ''}.")
    if tier == D_:
        record('m67_s6_count', form='formula', K=K, **_coeffs(f))
        return practice(q, s, "Make the table of variations from f′ first. Then, in each part where f only increases or "
                        "only decreases, check whether the number is between the values at its two ends.", 3,
                        str(count), atype='number', answer_slips=_slips(('2', 'k67.count_turning_points')) if count != 2
                        else [])
    record('m67_s6_count', r=r, s=s_, M=M, m=m, K=K)
    return practice(q, s, 'In each part where f only increases or only decreases, check whether k is between the values '
                    'at its two ends.', 2, str(count), atype='number')


# =====================================================================================================================
# 5p_exp_log
# =====================================================================================================================

_BASE_TEX = {'2': '2', '3': '3', 'e': 'e', '1/2': r'\left(\frac{1}{2}\right)', '1/3': r'\left(\frac{1}{3}\right)'}
_BASE_VAL = {'2': sp.Integer(2), '3': sp.Integer(3), 'e': sp.E, '1/2': sp.Rational(1, 2), '1/3': sp.Rational(1, 3)}


def _exp_tex(b, k):
    return rf"y = {_BASE_TEX[b]}^x" + (f'{k:+d}' if k else '')


@mcq_kind('K389')
def el6_exp_graph(tier):
    b = random.choice(('2', '3', 'e', '1/2', '1/3'))
    k = random.choice((-2, -1, 1, 2)) if tier == I_ else 0         # intermediate: the asymptote is moved
    flip = {'2': '1/2', '3': '1/3', 'e': '1/2', '1/2': '2', '1/3': '3'}[b]
    other = {'2': '3', '3': '2', 'e': '2', '1/2': '1/3', '1/3': '1/2'}[b]   # e against 2, not 3: 2.72 is far from 2
    right = rf"\({_exp_tex(b, k)}\)"
    wrong = {rf"\({_exp_tex(flip, k)}\)": 'k67.exp_increasing', rf"\({_exp_tex(other, k)}\)": 'k67.exp_point_1',
             rf"\({_exp_tex(b, -k if k else random.choice((-1, 1)))}\)": 'k67.exp_asymptote'}
    texts = _shuffled([right] + list(wrong))
    o, letter = _fixed_options(texts, right, wrong)
    base = _BASE_VAL[b]
    fn = sp.lambdify(X, base ** X + k)
    svg = graph_svg([sample(fn, -4, 4, 200)], -4, 4, -3, 8, dashed=[('h', k)] if k else [],
                    dots=[(0, 1 + k, True), (1, float(base + k), True)], aria='The graph of an exponential function')
    q = f"Which equation matches the graph drawn below?{svg}"
    s = (rf"The graph {'rises' if base > 1 else 'falls'} from left to right, so the base is "
         rf"{'more than 1' if base > 1 else 'between 0 and 1'}. Its asymptote is \(y = {k}\) and it passes through "
         rf"\((0,\,{1 + k})\) and \(\left(1,\,{tex(base + k)}\right)\). So it is {right}. Answer: <strong>{letter}</strong>")
    record('m67_s6_exp_graph', base=b, k=k, derived=('k',))
    return q, s, 'Read whether the graph rises or falls, its asymptote, and the points at x = 0 and x = 1.', 1, o, letter


@practice_kind('K390')
def el6_ln_solve(tier):
    form = 'exp' if tier == F_ else random.choice(('exp', 'ln')) if tier == I_ else random.choice(('ln', 'expk'))
    if form == 'exp':
        a, b = random.choice(NONUNIT), random.choice((2, 3, 5, 6, 7, 10))
        x = sp.log(b) / a
        q = rf"Solve \(e^{{{a}x}} = {b}\). Give the exact value."
        s = rf"Take ln of both sides: \({a}x = \ln {b}\), so \(x = {tex(x)}\)."
        rec = {'form': form, 'a': a, 'b': b}
        slips = [(key(a * sp.log(b)), 'k67.ln_coefficient')]
    elif form == 'ln':
        a, b = random.randint(-6, 6), random.choice((1, 2, 3, -1))
        x = a + sp.exp(b)
        q = rf"Solve \(\ln(x{-a:+d}) = {b}\). Give the exact value.".replace('x+0', 'x')
        s = (rf"Raise \(e\) to the power of both sides: \(x{-a:+d} = e^{{{b}}}\), so \(x = {tex(x)}\) "
             rf"(and \(x{-a:+d}>0\), so it is in the domain).").replace('x+0', 'x')
        rec = {'form': form, 'a': a, 'b': b}
        slips = [(key(a + sp.log(b)) if b > 0 else None, 'k67.ln_exp_swapped')]
    else:
        while True:
            k, a, m = random.choice((2, 3, 4, -2)), random.choice(NONUNIT), random.randint(-6, 6)
            n = m + k * random.choice((2, 3, 5, 6))
            if (n - m) * k > 0:
                break
        x = sp.log(sp.Rational(n - m, k)) / a
        q = rf"Solve \({k}e^{{{a}x}}{m:+d} = {n}\). Give the exact value.".replace('+0 =', ' =')
        s = (rf"\(e^{{{a}x}} = \dfrac{{{n}{-m:+d}}}{{{k}}} = {sp.Rational(n - m, k)}\). Take ln: \({a}x = \ln {sp.Rational(n - m, k)}\), "
             rf"so \(x = {tex(x)}\).").replace('+0}', '}')
        rec = {'form': form, 'k': k, 'a': a, 'm': m, 'n': n}
        slips = [(key(a * sp.log(sp.Rational(n - m, k))), 'k67.ln_coefficient')]
    record('m67_s6_ln_solve', **rec)
    return practice(q, s, 'ln and e undo each other: take ln of both sides, or raise e to the power of both sides.', 2,
                    key(x), atype='exact_value', fmt='e.g. ln(5)/2', answer_slips=_slips(*slips))


@practice_kind('K391')
def el6_log_value(tier):
    base = '10' if tier == F_ else '2'
    n = random.choice((-3, -2, -1, 2, 3, 4, 5)) if base == '10' else random.choice((-4, -3, -2, -1, 3, 4, 5, 6))
    if base == '10':
        x_tex = str(10 ** n) if n > 0 else '0.' + '0' * (-n - 1) + '1'
        q = rf"Find \(\log {x_tex}\) without a calculator."
        s = rf"\({x_tex} = 10^{{{n}}}\), so \(\log {x_tex} = {n}\)."
    else:
        x_tex = str(2 ** n) if n > 0 else rf"\frac{{1}}{{{2 ** -n}}}"
        q = rf"Find \(\log_2 {x_tex}\) without a calculator."
        s = rf"\({x_tex} = 2^{{{n}}}\), so \(\log_2 {x_tex} = {n}\)."
    record('m67_s6_log_value', base=base, x=frac_key(F(int(base)) ** n), derived=('x', 'base'))
    return practice(q, s, 'log x is the power of 10 that gives x; log₂ x is the power of 2 that gives x.', 1, str(n),
                    atype='number', answer_slips=_slips((str(-n), 'k67.log_negative_power') if n < 0 else (None, None)))


@practice_kind('K392')
def el6_log_laws(tier):
    while True:
        if tier == F_:
            a, b, c = random.randint(2, 9), random.randint(2, 9), random.choice((2, 3, 4, 6))
            ka, kb, kc = 1, 1, 1
        elif tier == I_:
            a, b, c = random.choice((2, 3, 5)), random.randint(2, 9), random.choice((2, 3, 4, 6))
            ka, kb, kc = random.choice((2, 3)), 1, 1
        else:
            a, b, c = random.choice((2, 3, 5)), random.choice((4, 9, 16, 25)), random.choice((2, 3, 6))
            ka, kb, kc = random.choice((2, 3)), F(1, 2), random.choice((1, 2))
        val = F(a) ** ka * F(int(round(b ** float(kb)))) / F(c) ** kc
        if val != 1 and val.numerator < 1000 and len({a, b, c}) == 3:
            break
    res = sp.log(_q(val))
    kb_tex = '' if kb == 1 else (r'\frac{1}{2}' if kb == F(1, 2) else kb)
    terms = rf"{'' if ka == 1 else ka}\ln {a}+{kb_tex}\ln {b}-{'' if kc == 1 else kc}\ln {c}"
    q = rf"Write \({terms}\) as a single logarithm \(\ln q\), with \(q\) a number. Give \(\ln q\)."
    s = (r"Bring the numbers in front inside as powers (\(k\ln u = \ln u^k\)), then \(\ln u+\ln v = \ln(uv)\) and "
         rf"\(\ln u-\ln v = \ln\dfrac{{u}}{{v}}\): \({terms} = \ln {_num_tex(val) if val.denominator == 1 else frac_tex(val)}\).")
    record('m67_s6_log_laws', a=a, b=b, c=c, ka=ka, kb=frac_key(F(kb)), kc=kc, derived=('kb',))
    slip_val = F(ka * a) * (F(b) / 2 if kb == F(1, 2) else F(b)) / F(kc * c)
    return practice(q, s, 'k ln u = ln uᵏ; ln u + ln v = ln(uv); ln u − ln v = ln(u/v).', 2, key(res), atype='exact_value',
                    fmt='e.g. ln(6)', answer_slips=_slips((key(sp.log(_q(slip_val))) if slip_val != val and slip_val > 0
                                                           else None, 'k67.log_power_times')))


@practice_kind('K393')
def el6_log_equation(tier):
    if tier == D_:
        return _log_equation_power()
    while True:
        a, b = random.randint(-5, 6), random.randint(-5, 6)
        r1, r2 = random.sample(range(-8, 9), 2)
        if a + b != -(r1 + r2):
            continue
        c = a * b - r1 * r2
        if c <= 0 or a == b:
            continue
        ok1, ok2 = r1 + a > 0 and r1 + b > 0, r2 + a > 0 and r2 + b > 0
        if tier == I_ and ok1 != ok2:
            break
        if tier == D_ and (ok1 or ok2):
            break
    good = [r for r, ok in ((r1, ok1), (r2, ok2)) if ok]
    q = (rf"Solve \(\ln(x{a:+d})+\ln(x{b:+d}) = \ln {c}\). Give every solution, separated by commas.").replace('x+0', 'x')
    s = (rf"Domain: \(x{a:+d}>0\) and \(x{b:+d}>0\), so \(x>{max(-a, -b)}\). Then \(\ln\big((x{a:+d})(x{b:+d})\big) = \ln {c}\), so "
         rf"\((x{a:+d})(x{b:+d}) = {c}\): \(x^2{a + b:+d}x{a * b - c:+d} = 0\), \(x = {r1}\) or \(x = {r2}\). "
         + (rf"Reject \(x = {[r for r in (r1, r2) if r not in good][0]}\) (outside the domain). " if len(good) == 1 else '')
         + "The solution" + (" is " if len(good) == 1 else "s are ") + ', '.join(rf"\(x = {r}\)" for r in good) + '.')
    s = s.replace('x+0', 'x').replace('+0x', '').replace('+0 =', ' =')
    record('m67_s6_log_equation', a=a, b=b, c=c)
    slips = _slips((f'{r1}, {r2}', 'k67.log_domain_reject')) if len(good) == 1 else []
    return practice(q, s, 'Find the domain first; combine the logs, solve, and reject the solutions outside the domain.', 3,
                    ', '.join(str(r) for r in good), atype='exact_list', fmt='e.g. 3 or 2, 5', answer_slips=slips)


def _log_equation_power():
    """2 ln(x + a) = ln(bx + c): the power rule first; the root with x + a < 0 solves the square but not the logs."""
    while True:
        a = random.randint(-4, 4)
        r1, r2 = random.sample(range(-6, 7), 2)
        b, c = 2 * a + r1 + r2, a * a - r1 * r2
        if not 1 <= b <= 6 or not c or r1 + a == 0 or r2 + a == 0:
            continue
        good = [r for r in (r1, r2) if r + a > 0]
        if good and (len(good) == 1 or random.random() < 0.3):
            break
    bad = [r for r in (r1, r2) if r not in good]
    lin_a, lin_b = _lin(1, a), _lin(b, c)
    q = rf"Solve \(2\ln({lin_a}) = \ln({lin_b})\). Give every solution, separated by commas."
    quad = sp.expand((X + a) ** 2 - (b * X + c))
    s = (rf"Domain: \({lin_a}>0\) and \({lin_b}>0\). Write \(2\ln({lin_a}) = \ln\big(({lin_a})^2\big)\), so "
         rf"\(({lin_a})^2 = {lin_b}\): \({tex(quad)} = 0\), \(x = {r1}\) or \(x = {r2}\). "
         + (rf"Reject \(x = {bad[0]}\): there \({lin_a} = {bad[0] + a}<0\), so \(\ln({lin_a})\) is not defined. "
            if bad else '')
         + "The solution" + (" is " if len(good) == 1 else "s are ") + ', '.join(rf"\(x = {r}\)" for r in good) + '.')
    record('m67_s6_log_equation', form='power', a=a, b=b, c=c)
    slips = _slips((f'{r1}, {r2}', 'k67.log_domain_reject')) if bad else []
    return practice(q, s, 'Use 2 ln u = ln(u²) only where u > 0: find the domain first, then solve and check each root.',
                    3, ', '.join(str(r) for r in good), atype='exact_list', fmt='e.g. 3 or 2, 5', answer_slips=slips)


@practice_kind('K394')
def el6_derivative(tier):
    a, b = random.choice(NONUNIT), random.choice(NONUNIT)
    if tier == F_:
        form = random.choice(('exp', 'ln'))
        f = b * sp.exp(a * X) if form == 'exp' else sp.log(abs(a) * X + abs(b))
        slip = (b * sp.exp(a * X), 'k67.chain_forgot_inner') if form == 'exp' else \
            (1 / (abs(a) * X + abs(b)), 'k67.chain_forgot_inner')
    elif tier == I_:
        form = random.choice(('x2ex', 'xlnx'))
        n = random.choice((1, 2, 3))
        u, v = X ** n, (sp.exp(X) if form == 'x2ex' else sp.log(X))
        f = u * v
        slip = (sp.diff(u, X) * sp.diff(v, X), 'k67.product_rule_one_term')
    else:
        form = random.choice(('quot', 'lnchain'))
        if form == 'quot':
            u, v = sp.exp(abs(a) * X), X
            f = u / v
            slip = ((u * sp.diff(v, X) - sp.diff(u, X) * v) / v ** 2, 'k67.quotient_rule_sign')
        else:
            f = sp.log(X ** 2 + abs(b))
            slip = (1 / (X ** 2 + abs(b)), 'k67.chain_forgot_inner')
    fp = sp.diff(f, X)
    q = rf"Differentiate \(f(x) = {tex(f)}\)."
    end = rf"\(f'(x) = {tex(sp.simplify(fp))}\)."
    if form == 'exp':
        s = (rf"Chain rule: \(\big(e^{{u}}\big)' = u'e^{{u}}\) with \(u = {tex(a * X)}\), \(u' = {a}\). "
             rf"So \(f'(x) = {b}\times {par(a)}e^{{{tex(a * X)}}}\): " + end)
    elif form == 'ln':
        inner = abs(a) * X + abs(b)
        s = (rf"Chain rule: \((\ln u)' = \dfrac{{u'}}{{u}}\) with \(u = {tex(inner)}\), \(u' = {abs(a)}\): " + end)
    elif form in ('x2ex', 'xlnx'):
        s = (rf"Product rule \((uv)' = u'v+uv'\) with \(u = {tex(u)}\), \(v = {tex(v)}\): \(u' = {tex(sp.diff(u, X))}\), "
             rf"\(v' = {tex(sp.diff(v, X))}\). So \(f'(x) = {tex(sp.diff(u, X) * v)}+{tex(u * sp.diff(v, X))}\), that is "
             + end)
    elif form == 'quot':
        s = (rf"Quotient rule \(\left(\dfrac{{u}}{{v}}\right)' = \dfrac{{u'v-uv'}}{{v^2}}\) with \(u = {tex(u)}\), "
             rf"\(v = x\): \(u' = {tex(sp.diff(u, X))}\), \(v' = 1\). So "
             rf"\(f'(x) = \dfrac{{{tex(sp.diff(u, X) * v)}-{tex(u)}}}{{x^2}}\), that is " + end)
    else:
        inner = X ** 2 + abs(b)
        s = (rf"Chain rule: \((\ln u)' = \dfrac{{u'}}{{u}}\) with \(u = {tex(inner)}\), \(u' = 2x\): " + end)
    record('m67_s6_explog_deriv', fn=key(f))
    return practice(q, s, '(eᵘ)′ = u′eᵘ and (ln u)′ = u′/u; use the product or quotient rule where needed.', 2, key(fp),
                    atype='expression', fmt='e.g. 2xeˣ + x²eˣ', answer_slips=_slips((key(slip[0]), slip[1])))


@practice_kind('K395')
def el6_model(tier):
    n0 = random.choice((50, 80, 120, 200, 250, 500, 1000))
    k = random.choice(('0.05', '0.1', '0.12', '0.2', '0.25', '0.3', '0.04'))
    sign = random.choice((1, -1))
    t = random.randint(2, 15)
    v = n0 * sp.exp(sign * sp.Rational(F(k).numerator, F(k).denominator) * t)
    words = ('grows' if sign > 0 else 'decays')
    if tier == I_:
        return _model_change(n0, k, sign, words)
    q = (rf"A quantity {words} as \(N(t) = {n0}e^{{{'' if sign > 0 else '-'}{k}t}}\), with \(t\) in hours. Find \(N({t})\), "
         rf"rounded to 1 decimal place.")
    s = rf"\(N({t}) = {n0}e^{{{'' if sign > 0 else '-'}{k}\times {t}}} \approx {rounded(v, 1)}\)."
    record('m67_s6_exp_model', n0=n0, k=k, sign=sign, t=t, derived=('sign',))
    wrong = n0 * sp.exp(-sign * sp.Rational(F(k).numerator, F(k).denominator) * t)
    return practice(q, s, 'Put the value of t into the formula; e^(…) is on the calculator.', 1, rounded_key(rounded(v, 1)),
                    atype='rounded', fmt='e.g. 245.8', answer_slips=_slips((rounded_key(rounded(wrong, 1)), 'k67.model_sign_k')))


def _model_change(n0, k, sign, words):
    """The change of N between two times: two values of the model, then the difference."""
    t1 = random.randint(1, 8)
    t2 = t1 + random.randint(2, 6)
    kq = sp.Rational(F(k).numerator, F(k).denominator)
    v1, v2 = n0 * sp.exp(sign * kq * t1), n0 * sp.exp(sign * kq * t2)
    ch = abs(v2 - v1)
    way = 'increase' if sign > 0 else 'decrease'
    e_ = '' if sign > 0 else '-'
    q = (rf"A quantity {words} as \(N(t) = {n0}e^{{{e_}{k}t}}\), with \(t\) in hours. By how much does it {way} between "
         rf"\(t = {t1}\) and \(t = {t2}\)? Give your answer rounded to 1 decimal place.")
    s = (rf"\(N({t1}) = {n0}e^{{{e_}{k}\times {t1}}} \approx {rounded(v1, 3)}\) and "
         rf"\(N({t2}) = {n0}e^{{{e_}{k}\times {t2}}} \approx {rounded(v2, 3)}\). The {way} is "
         rf"\({'N(' + str(t2) + ')-N(' + str(t1) + ')' if sign > 0 else 'N(' + str(t1) + ')-N(' + str(t2) + ')'} "
         rf"\approx {rounded(ch, 1)}\) (round only at the end).")
    record('m67_s6_exp_model', form='change', n0=n0, k=k, sign=sign, t1=t1, t2=t2, derived=('sign',))
    wrong = abs(n0 * sp.exp(sign * kq * (t2 - t1)) - n0)
    return practice(q, s, 'Work out N at both times, then subtract the smaller from the larger.', 2,
                    rounded_key(rounded(ch, 1)), atype='rounded', fmt='e.g. 245.8',
                    answer_slips=_slips((rounded_key(rounded(wrong, 1)), 'k67.model_time_difference')))


@practice_kind('K396')
def el6_find_k(tier):
    n0 = random.choice((100, 200, 400, 500, 800))
    decay = tier == D_
    while True:
        n1 = random.choice((150, 250, 300, 600, 700, 900, 1200, 1500)) if not decay else random.choice((50, 80, 120, 150, 300, 350))
        t1 = random.randint(2, 6)
        if (n1 > n0) != decay and n1 != n0:
            break
    ratio = sp.Rational(n1, n0) if not decay else sp.Rational(n0, n1)
    kv = sp.log(ratio) / t1
    form = rf"N(t) = {n0}e^{{{'-' if decay else ''}kt}}"
    q = (rf"A population follows \({form}\), with \(t\) in years. After \({t1}\) years it is \({n1}\). Find \(k\) exactly.")
    s = (rf"\({n0}e^{{{'-' if decay else ''}{t1}k}} = {n1}\), so \(e^{{{'-' if decay else ''}{t1}k}} = {tex(sp.Rational(n1, n0))}\). "
         rf"Take ln: \({'-' if decay else ''}{t1}k = \ln {tex(sp.Rational(n1, n0))}\), so \(k = {tex(kv)}\).")
    record('m67_s6_find_k', n0=n0, n1=n1, t1=t1, decay=int(decay), derived=('decay',))
    return practice(q, s, 'Divide by N₀, take ln of both sides, then divide by the time.', 2, key(kv), atype='exact_value',
                    fmt='e.g. ln(3)/2', answer_slips=_slips((key(ratio / t1), 'k67.find_k_no_ln')))


# =====================================================================================================================
# 5p_exp_log_methods
# =====================================================================================================================

@practice_kind('K399')
def em6_own_derivative(tier):
    c = random.choice((2, 3, 4, 5))
    if tier == F_:
        a = random.choice((-2, -1, 1, 2, 3))
        val = c * sp.exp(a)
        q = rf"Find the slope of the graph of \(y = {c}e^x\) at \(x = {a}\). Give the exact value."
        s = rf"\(({c}e^x)' = {c}e^x\): the slope equals the height. At \(x = {a}\) the slope is \({tex(val)}\)."
        record('m67_s6_own_deriv', form='slope', c=c, a=a)
        slip = sp.exp(a)
    else:
        m = random.choice((6, 10, 12, 15, 20))
        val = sp.log(sp.Rational(m, c))
        q = rf"At which \(x\) does the graph of \(y = {c}e^x\) have slope \({m}\)? Give the exact value."
        s = (rf"The slope of \({c}e^x\) is \({c}e^x\) (it equals the height). \({c}e^x = {m}\) gives "
             rf"\(e^x = {tex(sp.Rational(m, c))}\), so \(x = {tex(val)}\).")
        record('m67_s6_own_deriv', form='where', c=c, m=m)
        slip = sp.log(m)
    return practice(q, s, 'The slope of k·eˣ at any point is k·eˣ: the slope equals the height.', 1, key(val),
                    atype='exact_value', fmt='e.g. 3e² or ln(2)', answer_slips=_slips((key(slip), 'k67.slope_factor_missed')))


@practice_kind('K400')
def em6_euler(tier):
    h = {F_: random.choice(('0.5', '0.25')), I_: random.choice(('0.2', '0.25', '0.1')), D_: random.choice(('0.1', '0.05'))}[tier]
    a = random.choice((1, 2)) if tier != D_ else random.choice((1, F(3, 2)))
    n = int(F(a) / F(h))
    val = (1 + F(h)) ** n
    a_tex = _num_tex(F(a))
    q = (rf"Use Euler's method with step \(h = {h}\) for \(y' = y\), \(y(0) = 1\), to estimate \(y({a_tex})\) "
         rf"(an estimate of \(e^{{{a_tex}}}\)). Give your answer to 4 decimal places.")
    s = (rf"Each step multiplies \(y\) by \(1+h = {_num_tex(1 + F(h))}\). From \(x = 0\) to \(x = {a_tex}\) there are "
         rf"\({n}\) steps, so \(y({a_tex})\approx {_num_tex(1 + F(h))}^{{{n}}}\approx {rounded(val, 4)}\).")
    record('m67_s6_euler', h=h, a=frac_key(F(a)), derived=('a',))
    return practice(q, s, 'Each step: y(n+1) = (1 + h)·y(n). Count the steps from 0 to the x asked.', 2,
                    rounded_key(rounded(val, 4)), atype='rounded', fmt='e.g. 2.4414',
                    answer_slips=_slips((rounded_key(rounded((1 + F(h)) ** (n - 1), 4)), 'k67.euler_one_step_short')))


@practice_kind('K401')
def em6_newton(tier):
    if tier == F_:
        k = random.choice((2, 3, 5, 6, 7, 10))
        f, x0, steps = X ** 2 - k, random.choice((1, 2, 3)), 1
        while x0 * x0 == k:
            x0 += 1
    elif tier == I_:
        k = random.choice((2, 3, 5, 7))
        f, x0, steps = X ** 2 - k, 2, 2
    else:
        c = random.choice((1, 3, 5))
        f, x0, steps = X ** 3 + X - c if c != 1 else X ** 3 - X - 1, random.choice((1, 2)), 2
    fp = sp.diff(f, X)
    xs = [sp.Rational(x0)]
    for _ in range(steps):
        xs.append(xs[-1] - f.subs(X, xs[-1]) / fp.subs(X, xs[-1]))
    wrong = sp.Rational(x0) + f.subs(X, x0) / fp.subs(X, x0)
    q = (rf"Use Newton's method \(x_{{n+1}} = x_n-\dfrac{{f(x_n)}}{{f'(x_n)}}\) for \(f(x) = {tex(f)}\), starting at "
         rf"\(x_0 = {x0}\). Find \(x_{{{steps}}}\), to 4 decimal places.")
    def _eq(v):
        """'= 2.25' for a value with a short exact decimal, '≈ 2.236068' otherwise."""
        v = sp.Rational(v)
        short = rounded(v, 6).rstrip('0').rstrip('.')
        return ('= ' if sp.Rational(short) == v else r'\approx ') + short

    parts = []
    for i in range(steps):
        xi = xs[i]
        name = rf"x_{{{i}}}"
        if i == 0:
            parts.append(rf"\(f({x0}) = {f.subs(X, x0)}\) and \(f'({x0}) = {fp.subs(X, x0)}\), so "
                         rf"\(x_1 = {x0}-\dfrac{{{f.subs(X, x0)}}}{{{fp.subs(X, x0)}}} {_eq(xs[1])}\)")
        else:
            parts.append(rf"\(f({name}) {_eq(f.subs(X, xi))}\) and \(f'({name}) {_eq(fp.subs(X, xi))}\), so "
                         rf"\(x_{{{i + 1}}} {_eq(xs[i + 1])}\)")
    s = (rf"\(f'(x) = {tex(fp)}\). " + '. Then '.join(parts)
         + rf". To 4 decimal places, \(x_{{{steps}}}\approx {rounded(xs[-1], 4)}\).")
    record('m67_s6_newton', fn=key(f), x0=x0, steps=steps)
    slips = [(rounded_key(rounded(wrong, 4)), 'k67.newton_plus')] if steps == 1 else []
    return practice(q, s, 'Work out f(xₙ) and f′(xₙ), then xₙ₊₁ = xₙ − f(xₙ)/f′(xₙ); repeat.', 2,
                    rounded_key(rounded(xs[-1], 4)), atype='rounded', fmt='e.g. 1.4142', answer_slips=_slips(*slips))


def _growth_pool(tier):
    n = random.choice((2, 3, 4))
    a = random.choice((2, 3))
    pool = {
        F_: [(f'e^x/x^{n}', sp.exp(X) / X ** n, sp.oo, 'k67.power_beats_exp', '0'),
             (f'x^{n}*e^(-x)', X ** n * sp.exp(-X), sp.oo, 'k67.power_beats_exp', 'oo'),
             ('ln(x)/x', sp.log(X) / X, sp.oo, 'k67.ln_beats_power', 'oo')],
        I_: [('x*ln(x)', X * sp.log(X), 0, 'k67.ln_beats_power', '-oo'),
             ('x*e^x', X * sp.exp(X), -sp.oo, 'k67.power_beats_exp', '-oo'),
             ('x-ln(x)', X - sp.log(X), sp.oo, 'k67.ln_beats_power', '-oo'),
             (f'ln(x)/x^{n}', sp.log(X) / X ** n, sp.oo, 'k67.ln_beats_power', 'oo')],
        D_: [(f'e^x-x^{n}', sp.exp(X) - X ** n, sp.oo, 'k67.power_beats_exp', '-oo'),
             (f'x^2*ln(x)', X ** 2 * sp.log(X), 0, 'k67.ln_beats_power', '-oo'),
             (f'{a}+x*e^(-x)', a + X * sp.exp(-X), sp.oo, 'k67.power_beats_exp', 'oo'),
             (f'({a}*e^x+x)/(e^x+1)', (a * sp.exp(X) + X) / (sp.exp(X) + 1), sp.oo, 'k67.power_beats_exp', 'oo')],
    }[tier]
    return random.choice(pool)


@practice_kind('K402')
def em6_limits(tier):
    f_key, f, end, note, slip = _growth_pool(tier)
    v = sp.limit(f, X, end, dir='+') if end == 0 else sp.limit(f, X, end)
    k_, t_ = _lim(v)
    at = _at(end, '+') if end == 0 else _at(end)
    f_tex = rf"\left({tex(f)}\right)" if isinstance(f, sp.Add) else tex(f)
    q = rf"Find \({at}{f_tex}\). Write +∞ or −∞ if it grows without bound."
    if end == 0:
        why = r"As \(x\to 0^+\), \(\ln x\to -\infty\) but more slowly than any power of \(x\) tends to 0: \(x^n\ln x\to 0\)."
    elif end == sp.oo:
        why = (r"As \(x\to +\infty\), \(e^x\) grows faster than any power of \(x\), and any power of \(x\) grows faster "
               r"than \(\ln x\): the faster one decides.")
    else:
        why = r"As \(x\to -\infty\), \(e^x\to 0\) faster than any power of \(x\) grows: \(x^ne^x\to 0\)."
    s = rf"{why} The limit is \({t_}\)."
    record('m67_s6_growth_limit', fn=f_key, end={sp.oo: '+oo', -sp.oo: '-oo'}.get(end, '0+'))
    return practice(q, s, 'eˣ beats any power of x; any power of x beats ln x.', 2, k_, atype='limit', fmt=_LIM_FMT,
                    answer_slips=_slips((slip if slip != k_ else None, note)))


def _extremum_pool():
    a = random.choice((1, 2, 3))
    k = random.choice((1, 2))
    return [(f'{a}*ln(x)/x', a * sp.log(X) / X, 'maximum'), (f'x*e^(-{k}*x)', X * sp.exp(-k * X), 'maximum'),
            ('x*ln(x)', X * sp.log(X), 'minimum'), (f'e^x/x', sp.exp(X) / X, 'minimum'),
            ('x^2*e^(-x)', X ** 2 * sp.exp(-X), 'maximum'), ('ln(x)/x^2', sp.log(X) / X ** 2, 'maximum'),
            ('x^2*ln(x)', X ** 2 * sp.log(X), 'minimum')]


@practice_kind('K403')
def em6_extremum(tier):
    pool = _extremum_pool()
    f_key, f, kind = random.choice(pool[:4] if tier == I_ else pool[4:])
    fp = sp.diff(f, X)
    crit = [c for c in sp.solve(sp.Eq(fp, 0), X) if c.is_positive]
    xe = crit[0]
    val = sp.simplify(f.subs(X, xe))
    q = rf"\(f(x) = {tex(f)}\) for \(x>0\). Find the exact value of the local {kind} of \(f\)."
    s = (rf"\(f'(x) = {tex(sp.factor(fp))}\), which is 0 at \(x = {tex(xe)}\) and changes sign there (a local {kind}). "
         rf"\(f({tex(xe)}) = {tex(val)}\).")
    record('m67_s6_extremum_el', fn=f_key, kind_word=kind)
    return practice(q, s, "Solve f′(x) = 0" + (" (a factor eˣ is never 0)" if 'ln' not in f_key else '')
                    + ", check the sign change, then work out f there.", 3,
                    key(val), atype='exact_value', fmt='e.g. 1/e', answer_slips=_slips((key(xe), 'k67.extremum_x_not_value')))


@practice_kind('K404')
def em6_model(tier):
    if tier == I_:
        a, b = random.choice((20, 30, 40, 50)), random.choice(('0.5', '0.25', '0.2', '0.4'))
        bq = _q(F(b))
        c = a * X * sp.exp(-bq * X)
        tmax = 1 / bq
        val = c.subs(X, tmax)
        q = (rf"The concentration of a drug in the blood is \(C(t) = {a}te^{{-{b}t}}\) mg/L, \(t\) hours after it is taken. "
             rf"Find the highest concentration, to 2 decimal places.")
        s = (rf"\(C'(t) = {a}e^{{-{b}t}}(1-{b}t)\), which is 0 at \(t = {_num_tex(F(1) / F(b))}\) and changes from + to −. "
             rf"The highest concentration is \(C({_num_tex(F(1) / F(b))}) \approx {rounded(val, 2)}\) mg/L.")
        record('m67_s6_model_el', form='drug', a=a, b=b)
        slips = [(rounded_key(rounded(tmax, 2)), 'k67.extremum_x_not_value')]
    else:
        R, D, k = random.choice((18, 20, 22)), random.choice((60, 70, 75, 80)), random.choice(('0.05', '0.1', '0.08'))
        V = R + random.choice((10, 15, 20, 25, 30))
        kq = _q(F(k))
        t = sp.log(sp.Rational(D, V - R)) / kq
        q = (rf"A drink cools as \(T(t) = {R}+{D}e^{{-{k}t}}\) °C, \(t\) minutes after it is poured. When does it reach "
             rf"\({V}\) °C? Give \(t\) to 2 decimal places.")
        s = (rf"\({R}+{D}e^{{-{k}t}} = {V}\), so \(e^{{-{k}t}} = \dfrac{{{V - R}}}{{{D}}}\) and "
             rf"\(t = \dfrac{{\ln({D}/{V - R})}}{{{k}}}\approx {rounded(t, 2)}\) minutes.")
        record('m67_s6_model_el', form='cool', R=R, D=D, k=k, V=V)
        slips = [(rounded_key(rounded(sp.log(sp.Rational(D, V)) / kq, 2)), 'k67.model_room_temp_missed')]
    key_ = rounded_key(rounded(val if tier == I_ else t, 2))
    return practice(q, s, 'Translate the question: the highest value is where the derivative is 0; reaching a value is '
                    'an equation to solve.', 3, key_, atype='rounded', fmt='e.g. 36.79',
                    answer_slips=_slips(*[(v_, n) for v_, n in slips if v_ != key_]))


# =====================================================================================================================
# Phase 4b: the second wave (K363 K369 K370 K377 K378 K387 K388 K397 K398 K405 K406)
# =====================================================================================================================

def _small(*pairs):
    return tuple(n for n, v in pairs if v in (0, 1, -1))


def _cases(left, cond_l, right, cond_r):
    return (rf"f(x) = \begin{{cases}} {left} & \text{{if }} {cond_l}\\ {right} & \text{{if }} {cond_r}"
            rf"\end{{cases}}")


@practice_kind('K363')
def lm6_continuity_k(tier):
    a = random.choice((-3, -2, -1, 1, 2, 3, 4))
    if tier == I_:
        p, q_ = random.choice(NONUNIT), random.randint(-6, 6)
        k = p * a + q_ - a * a
        f_tex = _cases(_lin(p, q_), f'x < {a}', 'x^2+k', rf'x\geq {a}')
        q = rf"\({f_tex}\) Find the value of \(k\) that makes \(f\) continuous at \(x = {a}\)."
        s = (rf"The two pieces must meet at \(x = {a}\): \({p}\times {par(a)}{q_:+d} = {par(a)}^2+k\), so "
             rf"\({p * a + q_} = {a * a}+k\) and \(k = {k}\).")
        record('m67_s6_continuity', form='lin_sq', p=p, q=q_, a=a, derived=_small(('q', q_)))
        slips = [(str(p * a + q_), 'k67.continuity_one_piece')]
    else:
        r = random.choice([v for v in range(-5, 6) if v != a])
        m, n = -(a + r), a * r
        k = a - r
        top = tex(X ** 2 + m * X + n)
        f_tex = _cases(rf"\dfrac{{{top}}}{{{_lin(1, -a)}}}", rf"x\neq {a}", 'k', f'x = {a}')
        q = rf"\({f_tex}\) Find the value of \(k\) that makes \(f\) continuous at \(x = {a}\)."
        s = (rf"At \(x = {a}\) the fraction is \(\frac{{0}}{{0}}\): factorise, \(\dfrac{{{_fac(a)}{_fac(r)}}}{{{_lin(1, -a)}}} "
             rf"= {_lin(1, -r)}\) for \(x\neq {a}\). Its limit at \({a}\) is \({a}{-r:+d} = {k}\), so \(k = {k}\).")
        record('m67_s6_continuity', form='hole', m=m, n=n, a=a, derived=_small(('m', m), ('n', n)))
        slips = [('0', 'k67.continuity_zero_over_zero')] if k != 0 else []
    return practice(q, s, 'Continuous at a: the limit from the left, the limit from the right and f(a) are all equal.', 2,
                    str(k), atype='number', answer_slips=_slips(*[(v, nt) for v, nt in slips if v != str(k)]))


def _fac(r):
    return 'x' if r == 0 else rf"({_lin(1, -r)})"


def par(v):
    return str(v) if v >= 0 else f'({v})'


@practice_kind('K369')
def dv6_value(tier):
    while True:
        a = random.randint(-3, 3)
        if tier == F_:
            f = random.choice((1, 2, -1, 3)) * X ** 3 * random.choice((0, 1)) + random.choice((1, 2, -3)) * X ** 2 \
                + random.randint(-6, 6) * X + random.randint(-9, 9)
        else:
            form = random.choice(('recip', 'root', 'neg_power'))
            if form == 'recip':
                f = random.choice(NONUNIT) / X
                a = random.choice((-2, -1, 1, 2, 3, 4))
            elif form == 'root':
                f = random.choice((2, 4, 6)) * sp.sqrt(X)
                a = random.choice((1, 4, 9, 16))
            else:
                f = random.choice((1, 2, 3)) / X ** 2 + random.randint(-4, 4) * X
                a = random.choice((-2, -1, 1, 2))
        fp = sp.diff(f, X)
        val, fa = fp.subs(X, a), f.subs(X, a)
        if val != fa and val.is_rational:
            break
    q = rf"\(f(x) = {tex(f)}\). Find the slope of the tangent to the graph at \(x = {a}\)."
    s = (rf"The slope of the tangent is \(f'({a})\). \(f'(x) = {tex(fp)}\), so \(f'({a}) = {_num_tex(F(int(val.p), int(val.q)))}\).")
    record('m67_s6_value', fn=key(f), a=a)
    slips = [(_num_key(F(int(fa.p), int(fa.q))) if fa.is_rational else None, 'k67.value_f_not_fprime')]
    return practice(q, s, 'Differentiate first, then put x = a into f′(x).', 1, _num_key(F(int(val.p), int(val.q))),
                    atype='fraction', answer_slips=_slips(*slips))


@practice_kind('K370')
def dv6_given_slope(tier):
    if tier == I_:
        a = random.choice((1, -1, 2, -2))
        b, c = random.randint(-6, 6), random.randint(-8, 8)
        x0 = random.randint(-4, 4)
        m = 2 * a * x0 + b
        f = a * X ** 2 + b * X + c
        q = rf"\(f(x) = {tex(f)}\). Find the point on the graph where the tangent has slope \({m}\)."
        s = (rf"\(f'(x) = {tex(sp.diff(f, X))} = {m}\) gives \(x = {x0}\). The point is \(({x0},\,f({x0})) = "
             rf"({x0},\,{f.subs(X, x0)})\).")
        record('m67_s6_given_slope', form='quad', a=a, b=b, c=c, m=m, derived=_small(('a', a), ('b', b), ('c', c)))
    else:
        while True:
            p, c = random.randint(-9, 6), random.randint(-8, 8)
            x0 = random.choice((1, 2, 3))
            m = 3 * x0 * x0 + p
            if m != p:
                break
        f = X ** 3 + p * X + c
        q = (rf"\(f(x) = {tex(f)}\). Find the point with \(x > 0\) on the graph where the tangent has slope \({m}\).")
        s = (rf"\(f'(x) = {tex(sp.diff(f, X))} = {m}\) gives \(x^2 = {x0 * x0}\), so \(x = \pm {x0}\); with \(x > 0\), "
             rf"\(x = {x0}\). The point is \(({x0},\,{f.subs(X, x0)})\).")
        record('m67_s6_given_slope', form='cubic', p=p, c=c, m=m, derived=_small(('p', p), ('c', c)))
    y0 = f.subs(X, x0)
    return practice(q, s, 'Solve f′(x) = the slope for x, then work out y = f(x).', 2, f'({x0}, {y0})', atype='point',
                    fmt='e.g. (2, −3)', answer_slips=_slips((f'({x0}, {m})' if m != y0 else None, 'k67.slope_as_y')))


@practice_kind('K377')
def dr6_combined(tier):
    form = random.choice(('x_pow', 'x2_sin', 'sin_over_x', 'x_root'))
    a = random.choice((2, 3, 4))
    b = random.choice((1, -1, 2, -3, 5))
    n = random.choice((2, 3, 4))
    if form == 'x_pow':
        f = X * (a * X + b) ** n
        forgot = (a * X + b) ** n + n * X * (a * X + b) ** (n - 1)
        rules, slip_note = 'the product rule, then the chain rule for the bracket', 'k67.chain_forgot_inner'
        rec = {'a': a, 'b': b, 'n': n}
    elif form == 'x2_sin':
        f = X ** 2 * sp.sin(a * X)
        forgot = 2 * X * sp.sin(a * X) + X ** 2 * sp.cos(a * X)
        rules, slip_note = r'the product rule, then the chain rule for \(\sin(ax)\)', 'k67.chain_forgot_inner'
        rec = {'a': a}
    elif form == 'sin_over_x':
        f = sp.sin(a * X) / X
        forgot = (sp.sin(a * X) - a * X * sp.cos(a * X)) / X ** 2
        rules, slip_note = r'the quotient rule, and the chain rule for \(\sin(ax)\)', 'k67.quotient_rule_sign'
        rec = {'a': a}
    else:
        f = X * sp.sqrt(a * X + abs(b))
        forgot = sp.sqrt(a * X + abs(b)) + X / (2 * sp.sqrt(a * X + abs(b)))
        rules, slip_note = 'the product rule, then the chain rule for the root', 'k67.chain_forgot_inner'
        rec = {'a': a, 'b': abs(b)}
    fp = sp.diff(f, X)
    shown = rf"x({tex(a * X + b)})^{{{n}}}" if form == 'x_pow' else tex(f)
    q = rf"Differentiate \(f(x) = {shown}\)."
    s = rf"Use {rules}: \(f'(x) = {tex(fp)}\)."
    record('m67_s6_combined_rules', form=form, fn=key(f), derived=_small(*[(k_, v) for k_, v in rec.items()]), **rec)
    return _deriv_practice(q, s, 'A product (or quotient) whose factors need the chain rule: use both rules.', 3, fp,
                           [(key(forgot), slip_note)], fmt='e.g. (2x + 1)³ + 6x(2x + 1)²')


@practice_kind('K378')
def dr6_slope_value(tier):
    while True:
        a = random.randint(-2, 3)
        form = random.choice(('product', 'chain')) if tier == F_ else 'quotient'
        if form == 'product':
            p, q_, r = random.choice(NONUNIT), random.randint(-5, 5), random.randint(-6, 6)
            u, v = X + q_, p * X ** 2 + r
            f = u * v
            f_tex = rf"({tex(u)})({tex(v)})"
            wrong = (sp.diff(u, X) * sp.diff(v, X)).subs(X, a)
            note = 'k67.product_rule_one_term'
            rec = {'form': form, 'p': p, 'q': q_, 'r': r}
        elif form == 'quotient':
            p, q_, r = random.choice(NONUNIT), random.randint(-6, 6), random.choice([v for v in range(-5, 6) if v])
            u, v = p * X + q_, X + r
            f = u / v
            f_tex = rf"\dfrac{{{tex(u)}}}{{{tex(v)}}}"
            wrong = ((u * sp.diff(v, X) - sp.diff(u, X) * v) / v ** 2).subs(X, a) if v.subs(X, a) != 0 else None
            note = 'k67.quotient_rule_sign'
            rec = {'form': form, 'p': p, 'q': q_, 'r': r}
        else:
            p, q_, n = random.choice((2, 3, -2)), random.choice(NONUNIT), random.choice((2, 3, 4))
            u = p * X + q_
            f = u ** n
            f_tex = rf"({tex(u)})^{{{n}}}"
            wrong = (n * u ** (n - 1)).subs(X, a)
            note = 'k67.chain_forgot_inner'
            rec = {'form': form, 'p': p, 'q': q_, 'n': n}
        if form == 'quotient' and (a + r == 0 or p * r == q_):
            continue
        fp = sp.diff(f, X)
        val = sp.nsimplify(fp.subs(X, a))
        if wrong is not None and val != wrong and abs(val) < 2000:
            break
    q = rf"Find the slope of the graph of \(f(x) = {f_tex}\) at \(x = {a}\)."
    s = rf"\(f'(x) = {tex(sp.factor(fp) if form != 'product' else sp.expand(fp))}\), so the slope is \(f'({a}) = {_num_tex(F(int(val.p), int(val.q)))}\)."
    record('m67_s6_slope_value', a=a, derived=_small(*[(k_, v_) for k_, v_ in rec.items() if k_ != 'form']), **rec)
    return practice(q, s, 'Differentiate with the rule the function needs, then put x = a in.', 2,
                    _num_key(F(int(val.p), int(val.q))), atype='fraction',
                    answer_slips=_slips((_num_key(F(int(wrong.p), int(wrong.q))), note)))


@practice_kind('K387')
def da6_convex(tier):
    if tier == I_:
        while True:
            p3, p2 = random.choice((1, -1, 2)), random.randint(-6, 6)
            p1, p0 = random.randint(-6, 6), random.randint(-5, 5)
            x0 = F(-2 * p2, 6 * p3)
            if x0.denominator <= 3:
                break
        f = p3 * X ** 3 + p2 * X ** 2 + p1 * X + p0
        fpp = sp.diff(f, X, 2)
        conv = sp.Interval.open(_q(x0), sp.oo) if p3 > 0 else sp.Interval.open(-sp.oo, _q(x0))
        conc = sp.Interval.open(-sp.oo, _q(x0)) if p3 > 0 else sp.Interval.open(_q(x0), sp.oo)
        why = rf"\(f''(x) = {tex(fpp)}\), which is 0 at \(x = {frac_tex(x0)}\) and positive to its {'right' if p3 > 0 else 'left'}"
        rec = {'p3': p3, 'p2': p2, 'p1': p1, 'p0': p0}
    else:
        r = random.randint(-3, 1)
        s_ = r + random.randint(1, 4)
        p1, p0 = random.randint(-6, 6), random.randint(-5, 5)
        f = X ** 4 - 2 * (r + s_) * X ** 3 + 6 * r * s_ * X ** 2 + p1 * X + p0
        fpp = sp.diff(f, X, 2)
        conv = sp.Union(sp.Interval.open(-sp.oo, r), sp.Interval.open(s_, sp.oo))
        conc = sp.Interval.open(r, s_)
        why = (rf"\(f''(x) = {tex(fpp)}\) \(= {tex(sp.factor(fpp))}\), which is 0 at \(x = {r}\) and \(x = {s_}\); a "
               rf"sign table shows it is positive outside them")
        rec = {'p4': 1, 'p3': int(-2 * (r + s_)), 'p2': 6 * r * s_, 'p1': p1, 'p0': p0}
    q = (rf"\(f(x) = {tex(f)}\). Find where \(f''(x) > 0\), that is, where the graph of \(f\) is convex. Write the "
         r"interval, or two intervals joined by U.")
    s = rf"{why}: the graph is convex on \({set_tex(conv)}\)."
    record('m67_s6_convex', derived=_small(*rec.items()), **rec)
    return practice(q, s, 'Convex where f″(x) > 0: find f″, its zeros, and its sign on each side.', 2, set_key(conv),
                    atype='interval', fmt='e.g. ]−∞, 1[ U ]3, +∞[',
                    answer_slips=_slips((set_key(conc), 'k67.convex_concave_swapped')))


@practice_kind('K388')
def da6_optimise_two(tier):
    form = random.choice(('x2y', 'xy_2', 'xy_23', 'x3y'))
    if form == 'x2y':
        S = 3 * random.randint(3, 10)
        cond, expr, xm, ym = rf"x+y = {S}", 'x^2y', F(2 * S, 3), F(S, 3)
        sub = rf"y = {S}-x\), so \(P(x) = x^2({S}-x) = {S}x^2-x^3"
        dP = rf"P'(x) = {2 * S}x-3x^2 = x({2 * S}-3x)"
    elif form == 'xy_2':
        S = 4 * random.randint(3, 10)
        cond, expr, xm, ym = rf"x+2y = {S}", 'xy', F(S, 2), F(S, 4)
        sub = rf"y = \dfrac{{{S}-x}}{{2}}\), so \(P(x) = \dfrac{{x({S}-x)}}{{2}}"
        dP = rf"P'(x) = \dfrac{{{S}-2x}}{{2}}"
    elif form == 'xy_23':
        S = 12 * random.randint(2, 6)
        cond, expr, xm, ym = rf"2x+3y = {S}", 'xy', F(S, 4), F(S, 6)
        sub = rf"y = \dfrac{{{S}-2x}}{{3}}\), so \(P(x) = \dfrac{{x({S}-2x)}}{{3}}"
        dP = rf"P'(x) = \dfrac{{{S}-4x}}{{3}}"
    else:
        S = 4 * random.randint(2, 5)
        cond, expr, xm, ym = rf"x+y = {S}", 'x^3y', F(3 * S, 4), F(S, 4)
        sub = rf"y = {S}-x\), so \(P(x) = x^3({S}-x) = {S}x^3-x^4"
        dP = rf"P'(x) = {3 * S}x^2-4x^3 = x^2({3 * S}-4x)"
    powers = {'x2y': (2, 1), 'xy_2': (1, 1), 'xy_23': (1, 1), 'x3y': (3, 1)}[form]
    best = xm ** powers[0] * ym ** powers[1]
    q = (rf"Two positive numbers \(x\) and \(y\) satisfy \({cond}\). Find the largest possible value of \({expr}\).")
    x_top = F(S, 2) if form == 'xy_23' else F(S)        # y > 0 needs x below this
    s = (rf"\({sub}\), for \(0 < x < {_num_tex(x_top)}\) (so that \(x\) and \(y\) are positive). \({dP} = 0\) at "
         rf"\(x = {_num_tex(xm)}\), where "
         rf"\(P'\) changes from + to −: a maximum. Then \(y = {_num_tex(ym)}\) and the largest value is "
         rf"\({_num_tex(best)}\).")
    record('m67_s6_optimise_two', form=form, S=S)
    return practice(q, s, 'Use the condition to write y with x, then find where the derivative of the expression is 0.', 4,
                    _num_key(best), atype='fraction', answer_slips=_slips((_num_key(xm), 'k67.extremum_x_not_value')))


@practice_kind('K397')
def el6_when(tier):
    while True:
        n0 = random.choice((50, 80, 120, 200, 250, 500, 1000))
        k = random.choice(('0.05', '0.1', '0.12', '0.2', '0.25', '0.3', '0.04'))
        sign = 1 if tier == I_ else random.choice((1, -1))
        target = n0 * random.choice((2, 3, 5, 10)) if sign > 0 else F(n0, random.choice((2, 4, 5, 10)))
        if F(target).denominator == 1:
            target = int(target)
            break
    kf = F(k)
    t = sp.log(sp.Rational(target, n0)) / (sign * sp.Rational(kf.numerator, kf.denominator))
    words = 'grows' if sign > 0 else 'decays'
    e_tex = rf"{n0}e^{{{'' if sign > 0 else '-'}{k}t}}"
    q = (rf"A quantity {words} as \(N(t) = {e_tex}\), with \(t\) in hours. When does it reach \({target}\)? Give "
         r"\(t\) to 3 significant figures.")
    s = (rf"\({e_tex} = {target}\), so \(e^{{{'' if sign > 0 else '-'}{k}t}} = {tex(sp.Rational(target, n0))}\). Take ln: "
         rf"\({'' if sign > 0 else '-'}{k}t = \ln {tex(sp.Rational(target, n0))}\), so \(t\approx {sig3(t)}\) hours.")
    record('m67_s6_when', n0=n0, k=k, sign=sign, target=target, derived=('sign',))
    no_ln = sp.Rational(target, n0) / (sign * sp.Rational(kf.numerator, kf.denominator))
    log10 = sp.log(sp.Rational(target, n0), 10) / (sign * sp.Rational(kf.numerator, kf.denominator))
    return practice(q, s, 'Divide by N₀, take ln of both sides, then divide by k.', 2, rounded_key(sig3(t)),
                    atype='rounded', fmt='e.g. 13.9',
                    answer_slips=_slips((rounded_key(sig3(no_ln)), 'k67.when_no_ln'),
                                        (rounded_key(sig3(log10)), 'k67.when_log10')))


@practice_kind('K398')
def el6_inequality(tier):
    form = random.choice(('exp', 'ln'))
    rel = random.choice(('>', '<', '>=', '<='))
    rel_tex = {'>': '>', '<': '<', '>=': r'\geq', '<=': r'\leq'}[rel]
    if form == 'exp':
        a, b, c = random.choice((2, 3, -1, -2)), random.choice((1, -1, 2, -3)), random.choice((2, 3, 5, 7))
        q = rf"Solve \(e^{{{_lin(a, b)}}} {rel_tex} {c}\)."
        bound = (sp.log(c) - b) / a
        up = (rel in ('>', '>=')) == (a > 0)          # x > bound
        closed = rel in ('>=', '<=')
        ans = sp.Interval(bound, sp.oo, not closed, True) if up else sp.Interval(-sp.oo, bound, True, not closed)
        flip = sp.Interval(-sp.oo, bound, True, not closed) if up else sp.Interval(bound, sp.oo, not closed, True)
        s = (rf"Take ln of both sides (ln is increasing, so the sign stays): \({_lin(a, b)} {rel_tex} \ln {c}\). "
             + (rf"Divide by \({a}\), which is negative, so the sign turns round" if a < 0 else rf"Solve for \(x\)")
             + rf": the solution is \({set_tex(ans)}\).")
        slips = [(set_key(flip), 'k67.ineq_not_flipped')] if a < 0 else []
        record('m67_s6_exp_ineq', form=form, a=a, b=b, c=c, rel=rel, derived=_small(('a', a), ('b', b)))
    else:
        a, b, c = random.choice((1, 2)), random.randint(-4, 4), random.choice((1, 2, -1))
        rel = random.choice(('<', '<='))
        rel_tex = {'<': '<', '<=': r'\leq'}[rel]
        q = rf"Solve \(\ln({_lin(a, b)}) {rel_tex} {c}\)."
        lo, hi = sp.Rational(-b, a), (sp.exp(c) - b) / a
        ans = sp.Interval(lo, hi, True, rel == '<')
        s = (rf"First the domain: \({_lin(a, b)} > 0\), so \(x > {tex(lo)}\). Then apply \(e^x\), which is increasing: "
             rf"\({_lin(a, b)} {rel_tex} {tex(sp.exp(c))}\), so \(x {rel_tex} {tex(hi)}\). Together: \({set_tex(ans)}\).")
        slips = [(set_key(sp.Interval(-sp.oo, hi, True, rel == '<')), 'k67.ineq_domain_forgotten')]
        record('m67_s6_exp_ineq', form=form, a=a, b=b, c=c, rel=rel, derived=_small(('a', a), ('b', b), ('c', c)))
    return practice(q, s, 'Apply ln or e to both sides (both are increasing), and with ln check the domain first.', 3,
                    set_key(ans), atype='interval', fmt='e.g. ]2, 2 + e²[', answer_slips=_slips(*slips))


@practice_kind('K405')
def em6_domain(tier):
    if tier == F_:
        h = random.randint(-4, 4)
        c = h + random.randint(1, 4)
        f_tex = rf"\dfrac{{\ln({_lin(1, -h)})}}{{{_lin(1, -c)}}}"
        dom = sp.Union(sp.Interval.open(h, c), sp.Interval.open(c, sp.oo))
        s = (rf"\(\ln\) needs \({_lin(1, -h)} > 0\), so \(x > {h}\); the bottom cannot be 0, so \(x\neq {c}\). "
             rf"The domain is \({set_tex(dom)}\).")
        record('m67_s6_ln_domain', form='ln_over', h=h, c=c, derived=_small(('h', h), ('c', c)))
        slips = [(set_key(sp.Interval.open(h, sp.oo)), 'k67.domain_pole_kept'),
                 (set_key(sp.Union(sp.Interval.Ropen(h, c), sp.Interval.open(c, sp.oo))), 'k67.domain_ln_closed')]
    elif random.random() < 0.5:
        a, b = sorted(random.sample(range(-5, 6), 2))
        top, bot = random.choice(((a, b), (b, a)))
        f_tex = rf"\ln\left(\dfrac{{{_lin(1, -top)}}}{{{_lin(1, -bot)}}}\right)"
        dom = sp.Union(sp.Interval.open(-sp.oo, a), sp.Interval.open(b, sp.oo))
        s = (rf"\(\ln\) needs \(\dfrac{{{_lin(1, -top)}}}{{{_lin(1, -bot)}}} > 0\): a sign table with the critical "
             rf"values \({a}\) and \({b}\) gives \({set_tex(dom)}\).")
        record('m67_s6_ln_domain', form='ln_frac', top=top, bot=bot, derived=_small(('top', top), ('bot', bot)))
        slips = [(set_key(sp.Interval.open(a, b)), 'k67.sign_reversed')]
    else:
        h = random.randint(-4, 4)
        f_tex = rf"\dfrac{{1}}{{\ln({_lin(1, -h)})}}"
        dom = sp.Union(sp.Interval.open(h, h + 1), sp.Interval.open(h + 1, sp.oo))
        s = (rf"\(\ln\) needs \(x > {h}\), and the bottom \(\ln({_lin(1, -h)})\) is 0 when \({_lin(1, -h)} = 1\), that is "
             rf"\(x = {h + 1}\). The domain is \({set_tex(dom)}\).")
        record('m67_s6_ln_domain', form='recip_ln', h=h, derived=_small(('h', h)))
        slips = [(set_key(sp.Interval.open(h, sp.oo)), 'k67.domain_ln_zero_kept')]
    q = rf"Find the domain of \(f(x) = {f_tex}\)."
    return practice(q, s, 'ln needs a positive number inside; a bottom cannot be 0.', 2, set_key(dom), atype='interval',
                    fmt=r'e.g. ]1, 3[ U ]3, +∞[', answer_slips=_slips(*slips))


@practice_kind('K406')
def em6_euler_error(tier):
    a = random.choice((1, 2))
    h1 = random.choice(('0.2', '0.25', '0.5')) if a == 2 else random.choice(('0.2', '0.25'))
    h2 = str(F(h1) / 2).replace('1/10', '0.1').replace('1/8', '0.125').replace('1/4', '0.25')
    h2 = {'0.1': '0.1', '1/10': '0.1', '0.125': '0.125', '0.25': '0.25'}.get(h2, h2)
    which = random.choice(('h1', 'h2'))
    est = {hh: (1 + F(hh)) ** int(F(a) / F(hh)) for hh in (h1, h2)}
    err = {hh: sp.exp(a) - sp.Rational(est[hh].numerator, est[hh].denominator) for hh in (h1, h2)}
    asked = h1 if which == 'h1' else h2
    other = h2 if which == 'h1' else h1
    q = (rf"Euler's method for \(y' = y\), \(y(0) = 1\), estimates \(e^{{{a}}}\). Work out the estimates of \(y({a})\) "
         rf"with step \(h = {h1}\) and with step \(h = {h2}\). Find the error \(e^{{{a}}}-\text{{estimate}}\) for "
         rf"\(h = {asked}\), to 3 significant figures.")
    s = (rf"Each step multiplies by \(1+h\): with \(h = {h1}\), \(y({a})\approx {_num_tex(1 + F(h1))}^{{{int(F(a) / F(h1))}}}"
         rf"\approx {rounded(est[h1], 4)}\); with \(h = {h2}\), \(y({a})\approx {_num_tex(1 + F(h2))}^{{{int(F(a) / F(h2))}}}"
         rf"\approx {rounded(est[h2], 4)}\). \(e^{{{a}}}\approx {rounded(sp.exp(a), 4)}\), so the error for \(h = {asked}\) "
         rf"is about \({sig3(err[asked])}\). Halving \(h\) roughly halves the error.")
    record('m67_s6_euler_error', a=a, h1=h1, h2=h2, which=which)
    return practice(q, s, 'Estimate = (1 + h)^(a/h); error = eᵃ − estimate.', 3, rounded_key(sig3(err[asked])),
                    atype='rounded', fmt='e.g. 0.125',
                    answer_slips=_slips((rounded_key(sig3(err[other])), 'k67.euler_error_other_h'),
                                        (rounded_key(sig3(est[asked])), 'k67.euler_estimate_not_error')))
