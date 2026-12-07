"""European School maths S7 5P, analysis: the first-wave kinds (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 2a).

Every computed kind records the numbers its question shows with ``record('m67_...')``;
``scripts/gcse_verify/solvers_eursc67_analysis.py`` works the answer and every named slip out again from them.
"""
from __future__ import annotations

import math
import random
import re
from fractions import Fraction as F

import sympy as sp

from generators.eursc.maths67_kinds import mcq_kind, practice_kind
from generators.eursc.maths67_kinds_tools import (
    chain,
    D_, F_, I_, NONUNIT, SPECIAL, X, angle_key, angle_tex, frac_key, frac_tex, fx, ivl, ivl_tex, key, par, rounded,
    rounded_key, set_key, set_tex, solve_set, tex, union, union_tex,
)
from generators.eursc.maths_kinds_common import choice, frac, practice, sopts, table_html, tex_frac
from generators.shared import option_notes
from generators.shared.verify_hook import record

PI = sp.pi
OO = sp.oo


def _slips(*pairs):
    """[[value, note], ...] without repeats (pairs whose value is None are dropped); maths67 drops any the key's
    checker accepts."""
    out, seen = [], set()
    for value, note in pairs:
        if value is None or value in seen:
            continue
        seen.add(value)
        out.append([value, note])
    return out


def _lin(a, b, var='x'):
    """ax + b in TeX, the lessons' way: 2x-3, -x+5, x."""
    head = ('' if a == 1 else '-' if a == -1 else str(a)) + var
    return head + (f'{b:+d}' if b else '')


def _fixed_options(texts, correct, notes=None):
    """Options in a natural order (A, B, C...) with the key's letter; notes {text: note id} on wrong ones."""
    letters = 'ABCDEF'
    options = [f'{letters[i]}  {t}' for i, t in enumerate(texts)]
    option_notes.register({t: n for t, n in (notes or {}).items() if t != correct and t in texts})
    return options, letters[texts.index(correct)]


# =====================================================================================================================
# 5p_trig_functions
# =====================================================================================================================

@practice_kind('K56')
def tr_period(tier):
    fn = random.choice(('sin', 'cos'))
    if tier == D_:
        # a sum of two waves: the period is the first common multiple of the two periods
        while True:
            p, q_ = random.sample((1, 2, 3, 4, 6, F(1, 2), F(1, 3)), 2)
            p, q_ = F(p), F(q_)
            T1, T2 = F(2) / p, F(2) / q_
            k = 1
            while (k * T1 / T2).denominator != 1:
                k += 1
            period = k * T1
            if period <= 12 and T1 != T2:
                break

        def wave(fn_, a):
            arg = ('x' if a == 1 else f'{a.numerator}x') if a.denominator == 1 else rf'\frac{{x}}{{{a.denominator}}}'
            return rf"\{fn_}\left({arg}\right)"
        q = (rf"Find the period of \(f(x) = {wave('sin', p)}+{wave('cos', q_)}\). Give it as a multiple of \(\pi\).")
        s = (rf"The two waves have the periods \({tex_frac(T1)}\pi\) and \({tex_frac(T2)}\pi\). The sum repeats when both "
             rf"have done whole numbers of waves: the first common multiple is \({tex_frac(period)}\pi\).")
        record('m67_trig_period', form='sum', p=frac(p), q=frac(q_))
        return practice(q, s, 'Find each period, then the smallest length that is a whole number of both.', 1, frac(period),
                        atype='pi_multiple', fmt='e.g. 2/3', answer_slips=_slips((frac(max(T1, T2)), 'k67.period_sum_one_wave'),
                                                                             (frac(T1 * T2), 'k67.period_sum_product')))
    if tier == F_:
        a = F(random.choice((2, 3, 4, 6)))
    else:
        a = F(random.choice((1, 2, 3)), random.choice((2, 3, 4))) * random.choice((1, -1))
        if a.denominator == 1:
            a = F(a.numerator, 2)
    lam = random.choice((1, 2, 3, 5)) * (random.choice((1, -1)) if tier == I_ else 1)
    c = random.choice((0, 1, -1, 2, -3))
    shift = '' if tier == F_ else random.choice((r'+\frac{\pi}{4}', r'-\frac{\pi}{3}', '+1', '-2'))
    lam_tex = '' if lam == 1 else ('-' if lam == -1 else str(lam))
    top = 'x' if abs(a.numerator) == 1 else f'{abs(a.numerator)}x'
    a_tex = ('-' if a < 0 else '') + (rf'\frac{{{top}}}{{{a.denominator}}}' if a.denominator != 1 else
                                      ('' if abs(a) == 1 else str(abs(a.numerator))) + 'x')
    c_tex = '' if c == 0 else f'{c:+d}'
    period = F(2) / abs(a)
    q = (rf"Find the period of \(f(x) = {lam_tex}\{fn}\left({a_tex}{shift}\right){c_tex}\). "
         rf"Give it as a multiple of \(\pi\).")
    s = (rf"The period of \(\{fn}(ax+b)\) is \(\dfrac{{2\pi}}{{|a|}}\); here \(|a| = {tex_frac(abs(a))}\), so the period is "
         rf"\({tex_frac(period)}\pi\). The factor in front and the number added do not change it.")
    record('m67_trig_period', a=frac(a))
    slips = [[frac(2 * abs(a)), 'k67.period_times'], [frac(1 / abs(a)), 'k67.period_half_turn']]
    slips = [sl for sl in slips if sl[0] != frac(period)]
    return practice(q, s, 'One full turn is 2π: divide it by the number in front of x.', 1, frac(period),
                    atype='pi_multiple', fmt='e.g. 2/3', answer_slips=slips)


# =====================================================================================================================
# 5p_functions_review
# =====================================================================================================================

@practice_kind('K39')
def fr_domain(tier):
    if tier == F_:
        form = random.choice(('root', 'frac', 'ln'))
    elif tier == I_:
        form = random.choice(('root_frac', 'ln_frac'))
    else:
        form = random.choice(('ln_square', 'root_product'))
    slip = None
    if form in ('root', 'ln'):
        a, b = random.choice((1, 2, 3, -1, -2)), random.randint(-9, 9)
        inner = _lin(a, b)
        f_tex = rf"\sqrt{{{inner}}}" if form == 'root' else rf"\ln({inner})"
        cond = (a * X + b >= 0) if form == 'root' else (a * X + b > 0)
        dom = solve_set(cond)
        rel_tex = r'\geq' if form == 'root' else '>'
        why = rf"\({inner}{rel_tex} 0\)"
        record('m67_domain', form=form, a=a, b=b)
        if form == 'root':
            slip = set_key(solve_set(a * X + b > 0))
            slip_note = 'k67.domain_root_closed'
        else:
            slip = set_key(solve_set(a * X + b >= 0))
            slip_note = 'k67.domain_closed'
    elif form == 'frac':
        c, k = random.randint(-8, 8), random.choice(NONUNIT)
        f_tex = rf"\dfrac{{{k}}}{{{_lin(1, -c)}}}"
        dom = sp.Complement(sp.S.Reals, sp.FiniteSet(c))
        why = rf"\({_lin(1, -c)}\neq 0\)"
        record('m67_domain', form=form, c=c, k=k)
    elif form == 'root_frac':
        b = random.randint(-3, 9)
        c = b - random.randint(1, 6)
        f_tex = rf"\sqrt{{{b}-x}}+\dfrac{{1}}{{{_lin(1, -c)}}}" if b else rf"\sqrt{{-x}}+\dfrac{{1}}{{{_lin(1, -c)}}}"
        dom = sp.Union(sp.Interval.open(-OO, c), sp.Interval.Lopen(c, b))
        why = rf"\({f'{b}-x' if b else '-x'}\geq 0\) and \({_lin(1, -c)}\neq 0\)"
        record('m67_domain', form=form, b=b, c=c)
        slip, slip_note = ivl(-OO, b, False, True), 'k67.domain_one_condition'
    elif form == 'ln_frac':
        p_ = random.randint(-5, 5)
        c = p_ + random.randint(1, 6)
        f_tex = rf"\ln({_lin(1, -p_)})+\dfrac{{1}}{{{_lin(1, -c)}}}"
        dom = sp.Union(sp.Interval.open(p_, c), sp.Interval.open(c, OO))
        why = rf"\({_lin(1, -p_)}>0\) and \({_lin(1, -c)}\neq 0\)"
        record('m67_domain', form=form, p=p_, c=c)
        slip, slip_note = ivl(p_, OO), 'k67.domain_one_condition'
    elif form == 'ln_square':
        k = random.randint(2, 7)
        f_tex = rf"\ln(x^2-{k * k})"
        dom = sp.Union(sp.Interval.open(-OO, -k), sp.Interval.open(k, OO))
        why = rf"\(x^2-{k * k}>0\), so \(x<-{k}\) or \(x>{k}\)"
        record('m67_domain', form=form, k=k, derived=('k',))
        slip, slip_note = ivl(k, OO), 'k67.domain_one_side'
    else:
        p_ = random.randint(-6, 3)
        q_ = p_ + random.randint(1, 6)
        f_tex = rf"\sqrt{{({_lin(1, -p_)})({_lin(1, -q_)})}}"
        dom = sp.Union(sp.Interval(-OO, p_, True, False), sp.Interval(q_, OO, False, True))
        why = rf"\(({_lin(1, -p_)})({_lin(1, -q_)})\geq 0\): a sign table gives \(x\leq {p_}\) or \(x\geq {q_}\)"
        record('m67_domain', form=form, p=p_, q=q_)
        slip, slip_note = ivl(p_, q_, True, True), 'k67.domain_inside'
    q = rf"Find the domain of \(f(x) = {f_tex}\). Write it as an interval or a union of intervals."
    s = f"The condition is {why}. The domain is \\({set_tex(dom)}\\)."
    slips = _slips((slip, slip_note)) if slip else []
    return practice(q, s, 'Write the condition for each part: a root needs ≥ 0, ln needs > 0, a fraction needs ≠ 0.', 1,
                    set_key(dom), atype='interval', fmt='e.g. ]−∞, 1[ ∪ ]1, 4]', answer_slips=slips)


@practice_kind('K40')
def fr_range(tier):
    form = random.choice(('trig',) if tier == F_ else ('parab', 'exp') if tier == I_ else ('parab_on',))
    slips = []
    if form == 'parab_on':
        # a parabola on a closed interval that holds its vertex: the vertex gives one end, an end of the interval the other
        while True:
            a, h, k = random.choice((1, 2, -1, -2)), random.randint(-3, 3), random.randint(-6, 6)
            p, q_ = h - random.randint(1, 3), h + random.randint(1, 4)
            fp, fq = a * (p - h) ** 2 + k, a * (q_ - h) ** 2 + k
            if fp != fq:
                break
        f_tex = rf"{'' if a == 1 else '-' if a == -1 else a}({_lin(1, -h)})^2" + (f'{k:+d}' if k else '') if h else \
            rf"{'' if a == 1 else '-' if a == -1 else a}x^2" + (f'{k:+d}' if k else '')
        far = max(fp, fq) if a > 0 else min(fp, fq)
        rng = sp.Interval(k, far) if a > 0 else sp.Interval(far, k)
        q = rf"Find the range of \(f(x) = {f_tex}\), \(x\in[{p},\,{q_}]\). Write it as an interval."
        s = (rf"The vertex \(x = {h}\) is in \([{p},\,{q_}]\), so the {'least' if a > 0 else 'greatest'} value is \(f({h}) = {k}\). "
             rf"At the ends \(f({p}) = {fp}\) and \(f({q_}) = {fq}\): the {'greatest' if a > 0 else 'least'} value is \({far}\). "
             rf"The range is \({set_tex(rng)}\).")
        record('m67_range', form=form, a=a, h=h, k=k, p=p, q=q_, derived=('h', 'k'))
        ends = sp.Interval(min(fp, fq), max(fp, fq))
        return practice(q, s, 'Check whether the vertex is inside the interval, then compare the values at the ends.', 1,
                        set_key(rng), atype='interval', fmt='e.g. [−2, 6]',
                        answer_slips=_slips((set_key(ends), 'k67.range_endpoints_only')))
    if form in ('trig', 'trig_neg'):
        lam = random.randint(1, 5) * (1 if form == 'trig' else -1)
        c = random.randint(-4, 5)
        fn = random.choice(('sin', 'cos'))
        lam_tex = '' if lam == 1 else ('-' if lam == -1 else str(lam))
        f_tex = rf"{lam_tex}\{fn} x" + (f'{c:+d}' if c else '')
        rng = sp.Interval(c - abs(lam), c + abs(lam))
        why = (rf"\(-1\leq\{fn} x\leq 1\)" + (rf"; multiply by \({lam}\)" if lam != 1 else '')
               + (" (a negative factor turns the inequalities round)" if lam < 0 else '')
               + (rf", then add \({c}\)" if c else ''))
        record('m67_range', form=form, fn=fn, lam=lam, c=c)
        if c:
            slips = _slips((ivl(-abs(lam), abs(lam), True, True), 'k67.range_forgot_shift'))
    elif form == 'parab':
        a, h, k = random.choice((1, 2, 3, -1, -2)), random.randint(-4, 4), random.randint(-6, 6)
        f_tex = rf"{'' if a == 1 else '-' if a == -1 else a}({_lin(1, -h)})^2" + (f'{k:+d}' if k else '') if h else \
            rf"{'' if a == 1 else '-' if a == -1 else a}x^2" + (f'{k:+d}' if k else '')
        rng = sp.Interval(k, OO) if a > 0 else sp.Interval(-OO, k)
        why = (rf"The square is \(\geq 0\) and equals 0 at \(x = {h}\), so \(f(x)\{'geq' if a > 0 else 'leq'} {k}\), "
               rf"and \(f({h}) = {k}\)")
        record('m67_range', form=form, a=a, h=h, k=k)
        slips = _slips((ivl(-OO, k, False, True) if a > 0 else ivl(k, OO, True, False), 'k67.range_parabola_direction'))
    else:
        lam, c = random.choice((1, 2, 3, -1, -2)), random.randint(-5, 5)
        f_tex = rf"{'' if lam == 1 else '-' if lam == -1 else lam}e^{{x}}" + (f'{c:+d}' if c else '')
        rng = sp.Interval.open(c, OO) if lam > 0 else sp.Interval.open(-OO, c)
        lam_e = 'e^x' if lam == 1 else ('-e^x' if lam == -1 else f'{lam}e^x')
        why = (rf"\(e^x\) takes every positive value, so \({lam_e}\) takes every "
               rf"{'positive' if lam > 0 else 'negative'} value" + (rf"; then add \({c}\)" if c else ''))
        record('m67_range', form=form, lam=lam, c=c)
        slips = _slips((ivl(c, OO, True) if lam > 0 else ivl(-OO, c, False, True), 'k67.range_exp_closed'))
    q = rf"Find the range of \(f(x) = {f_tex}\), \(x\in\mathbb{{R}}\). Write it as an interval."
    s = f"{why}. The range is \\({set_tex(rng)}\\)."
    return practice(q, s, 'Start from the range of the basic function and build up one step at a time.', 1,
                    set_key(rng), atype='interval', fmt='e.g. [−2, 6]', answer_slips=slips)


_PARITY_TEXTS = ('Even', 'Odd', 'Neither')


def _parity_pool(tier):
    a, b, c = random.randint(2, 5), random.randint(1, 6), random.randint(1, 9)
    # each tier its own pool: polynomials, then products with sin and cos, then exponentials and quotients
    if tier == F_:
        return [
            ('odd', f'{a}*x^3-{b}*x', rf'{a}x^3-{b}x', None),
            ('even', f'{a}*x^4-{b}*x^2+{c}', rf'{a}x^4-{b}x^2+{c}', None),
            ('neither', f'x^2+{b}*x', rf'x^2+{b}x', 'k67.parity_mixed'),
            ('neither', f'{a}*x^3+{c}', rf'{a}x^3+{c}', 'k67.parity_constant'),
        ]
    pool = []
    if tier == I_:
        pool += [
            ('odd', f'x^2*sin({a}*x)', rf'x^2\sin({a}x)', 'k67.parity_product'),
            ('even', f'x*sin({a}*x)', rf'x\sin({a}x)', 'k67.parity_product'),
            ('odd', f'{a}*x*cos(x)', rf'{a}x\cos x', 'k67.parity_product'),
            ('neither', f'sin(x)+{c}', rf'\sin x+{c}', 'k67.parity_constant'),
        ]
    if tier == D_:
        pool += [
            ('even', f'e^({a}*x)+e^(-{a}*x)', rf'e^{{{a}x}}+e^{{-{a}x}}', None),
            ('odd', f'e^({a}*x)-e^(-{a}*x)', rf'e^{{{a}x}}-e^{{-{a}x}}', None),
            ('odd', f'{a}*x/(x^2+{c})', rf'\dfrac{{{a}x}}{{x^2+{c}}}', None),
            ('even', f'ln(x^2+{c})', rf'\ln(x^2+{c})', None),
            ('neither', f'e^({a}*x)', rf'e^{{{a}x}}', None),
        ]
    return pool


@mcq_kind('K41')
def fr_parity(tier):
    parity, f_key, f_tex, note = random.choice(_parity_pool(tier))
    right = {'even': 'Even', 'odd': 'Odd', 'neither': 'Neither'}[parity]
    slip_text = {'k67.parity_product': 'Even' if parity == 'odd' else 'Odd', 'k67.parity_constant': 'Odd',
                 'k67.parity_mixed': 'Even'}.get(note)
    o, letter = _fixed_options(list(_PARITY_TEXTS), right, {slip_text: note} if note else {})
    q = rf"Is \(f(x) = {f_tex}\) even, odd or neither?"
    f = fx(f_key)
    g = sp.expand(f.subs(X, -X)) if f.is_polynomial(X) else f.subs(X, -X)
    verdict = {'even': r'= f(x)', 'odd': r'= -f(x)', 'neither': r'\neq f(x)\) and \(f(-x)\neq -f(x)'}[parity]
    swapped = re.sub(r'(\\[A-Za-z]+)|x', lambda m: m.group(1) or '(-x)', f_tex)      # every x written as (−x)
    s = (rf"Replace \(x\) by \(-x\): \(f(-x) = {swapped}\) \(= {tex(g)}\), so \(f(-x) {verdict}\). \(f\) is "
         rf"{right.lower()}. Answer: <strong>{letter}</strong>")
    record('m67_parity', fn=f_key)
    return q, s, 'Work out f(−x): f(−x) = f(x) means even, f(−x) = −f(x) means odd.', 1, o, letter


_REL = {'>': lambda e: e > 0, '<': lambda e: e < 0, '>=': lambda e: e >= 0, '<=': lambda e: e <= 0}
_REL_TEX = {'>': '>', '<': '<', '>=': r'\geq', '<=': r'\leq'}
_REL_FLIP = {'>': '<', '<': '>', '>=': '<=', '<=': '>='}


@practice_kind('K42')
def fr_sign_solve(tier):
    rel = random.choice(('>', '<', '>=', '<='))
    p_ = random.randint(-6, 4)
    q_ = p_ + random.randint(1, 6)
    if tier == F_:
        expr = (X - p_) * (X - q_)
        e_tex = rf"({_lin(1, -p_)})({_lin(1, -q_)})"
        form, pole = 'product', None
    elif tier == I_:
        if random.random() < 0.5:
            p_, q_ = q_, p_
        expr = (X - p_) / (X - q_)
        e_tex = rf"\dfrac{{{_lin(1, -p_)}}}{{{_lin(1, -q_)}}}"
        form, pole = 'quotient', q_
    else:
        r_ = q_ + random.randint(1, 5)
        order = [p_, q_, r_]
        random.shuffle(order)
        p_, q_, r_ = order
        expr = (X - p_) * (X - q_) / (X - r_)
        e_tex = rf"\dfrac{{({_lin(1, -p_)})({_lin(1, -q_)})}}{{{_lin(1, -r_)}}}"
        form, pole = 'quotient3', r_
    sol = solve_set(_REL[rel](expr))
    q = rf"Solve \({e_tex}{_REL_TEX[rel]} 0\). Write the solution as an interval or a union of intervals."
    zeros = sorted({p_, q_} | ({r_} if form == 'quotient3' else set()))
    s = (rf"Make a sign table with the values where a factor is 0: "
         + ', '.join(rf"\(x = {v}\)" for v in zeros) + '. '
         + (rf"\(x = {pole}\) is never a solution (it makes the bottom 0). " if pole is not None else '')
         + rf"The solution is \({set_tex(sol)}\).")
    rec = {'p': p_, 'q': q_}
    if form == 'quotient3':
        rec['r'] = r_
    record('m67_sign_solve', form=form, rel=rel, **rec)
    slips = [(set_key(solve_set(_REL[_REL_FLIP[rel]](expr))), 'k67.sign_reversed')]
    if pole is not None and rel in ('>=', '<='):
        slips.append((set_key(sp.Union(sol, sp.FiniteSet(pole))), 'k67.sign_pole_included'))
    slips = _slips(*slips)
    return practice(q, s, 'Find where each factor is 0, make a sign table, and leave out the values that make the bottom 0.',
                    1, set_key(sol), atype='interval', fmt='e.g. ]−∞, 1] ∪ ]3, +∞[', answer_slips=slips)


def _cubic(p_, q_):
    return lambda v: v ** 3 + p_ * v + q_


@practice_kind('K44')
def fr_bisection_step(tier):
    while True:
        p_, q_ = random.choice((-2, -3, -4, 1, 2, -1)), random.randint(-9, 4)
        f = _cubic(F(p_), F(q_))
        a = random.randint(0, 3)
        if f(F(a)) * f(F(a + 1)) < 0 and f(F(a)) != 0:
            break
    steps = {F_: 1, I_: 2, D_: 3}[tier]
    lo, hi = F(a), F(a + 1)
    mids, said = [], []
    for _ in range(steps):
        m = (lo + hi) / 2
        mids.append(m)
        if f(m) == 0:
            break
        if f(lo) * f(m) < 0:
            last_other = (m, hi)
            hi = m
        else:
            last_other = (lo, m)
            lo = m
        said.append(rf"\(f({_dec(m)})\approx {_dec3(f(m))}\), {'negative' if f(m) < 0 else 'positive'}: keep "
                    rf"\([{_dec(lo)},\,{_dec(hi)}]\)")
    if any(f(m) == 0 for m in mids):
        return fr_bisection_step(tier)
    if any(abs(f(v)) < F(1, 200) for v in mids):
        return fr_bisection_step(tier)
    xs = sorted([F(a), F(a + 1)] + mids)
    table = table_html([('\\(x\\)',) + tuple(_dec(v) for v in xs), ('\\(f(x)\\)',) + tuple(_dec3(f(v)) for v in xs)])
    poly = rf"x^3{'+' if p_ > 0 else '-'}{'' if abs(p_) == 1 else abs(p_)}x{q_:+d}" if q_ else \
        rf"x^3{'+' if p_ > 0 else '-'}{'' if abs(p_) == 1 else abs(p_)}x"
    q = (rf"\(f(x) = {poly}\) is continuous, and \(f({a})\) and \(f({a + 1})\) have opposite signs. Use the table "
         rf"(values rounded to 3 decimal places) to do {steps} step{'s' if steps > 1 else ''} of the bisection method on "
         rf"\([{a},\,{a + 1}]\). Give the interval you keep, in the form \([a,\,b]\).{table}")
    s = ("At each step keep the half where the sign of \\(f\\) changes. " + '; '.join(said)
         + rf". The interval is \([{_dec(lo)},\,{_dec(hi)}]\).")
    record('m67_bisection', p=p_, q=q_, a=a, steps=steps)
    slips = _slips((f'[{_dec(last_other[0])}, {_dec(last_other[1])}]', 'k67.bisection_wrong_half'))
    return practice(q, s, 'Look at the sign of f at the midpoint: keep the half where the sign changes.', 1,
                    f'[{_dec(lo)}, {_dec(hi)}]', atype='interval', fmt='e.g. [2, 2.5]', answer_slips=slips)


def _dec(v):
    """A Fraction with a terminating decimal, as the decimal: 2.25, -1.375."""
    v = F(v)
    from decimal import Decimal
    d = Decimal(v.numerator) / Decimal(v.denominator)
    return format(d.normalize(), 'f')


def _dec3(v):
    """A value to 3 decimal places without trailing zeros: 13.396, -2.125, 4."""
    from decimal import Decimal, ROUND_HALF_UP
    v = F(v)
    d = (Decimal(v.numerator) / Decimal(v.denominator)).quantize(Decimal('0.001'), rounding=ROUND_HALF_UP)
    text = format(d.normalize(), 'f')
    return '0' if text in ('-0', '0') else text


# =====================================================================================================================
# 5p_composite_inverse
# =====================================================================================================================

def _fn_pool(tier):
    a, b, c = random.choice((2, 3, -2, 4)), random.randint(-6, 6), random.randint(1, 5)
    lin = (f'{a}*x{b:+d}' if b else f'{a}*x', _lin(a, b))
    quad = (f'x^2+{c}', rf'x^2+{c}')
    if tier == F_:
        return [lin, quad]
    pool = [lin, quad, ('e^x', 'e^x'), ('sqrt(x)', r'\sqrt{x}'), ('ln(x)', r'\ln x'), ('1/x', r'\dfrac{1}{x}')]
    while True:
        pair = random.sample(pool, 2)
        # e^(ln x) = ln(e^x) = x hides the composition; √(1/x) = 1/√x either way, so the order is not tested
        if {pair[0][0], pair[1][0]} not in ({'e^x', 'ln(x)'}, {'sqrt(x)', '1/x'}):
            return pair


@practice_kind('K47')
def ci_formula(tier):
    (f_key, f_tex), (g_key, g_tex) = _fn_pool(tier)
    order = random.choice(('fg', 'gf'))
    f, g = fx(f_key), fx(g_key)
    inner, outer = (g, f) if order == 'fg' else (f, g)
    comp = sp.expand(outer.subs(X, inner)) if outer.is_polynomial(X) and inner.is_polynomial(X) else outer.subs(X, inner)
    other = (f.subs(X, g) if order == 'gf' else g.subs(X, f))
    other = sp.expand(other) if other.is_polynomial(X) else other
    shown = r'(f\circ g)(x)' if order == 'fg' else r'(g\circ f)(x)'
    if tier == D_:
        # f∘f for a quotient: a fraction inside a fraction to simplify
        while True:
            a, b, c = random.choice((1, 2, 3, -1)), random.choice((1, 2, -1, -3, 4)), random.choice((1, 2, -1, -2, 3))
            if a * c - b != 0 and a + c != 0:
                break
        f = (a * X + b) / (X + c)
        comp = sp.factor(sp.cancel(f.subs(X, f)))
        f_key = str(f).replace('**', '^')
        f_tex = rf"\dfrac{{{tex(a * X + b)}}}{{{tex(X + c)}}}"
        q = rf"\(f(x) = {f_tex}\). Find \((f\circ f)(x)\) as a single fraction in \(x\)."
        top, bot = sp.expand(a * (a * X + b) + b * (X + c)), sp.expand((a * X + b) + c * (X + c))
        s = (rf"\((f\circ f)(x) = \dfrac{{{a if a != 1 else ''}f(x){b:+d}}}{{f(x){c:+d}}}\). Multiply the top and the bottom by "
             rf"\({tex(X + c)}\): \(\dfrac{{{tex(top)}}}{{{tex(bot)}}} = {tex(comp)}\).").replace('{-1f(x)', '{-f(x)')
        record('m67_compose', f=f_key, g=f_key, order='fg')
        return practice(q, s, 'Put f(x) into f, then multiply the top and the bottom by the inner denominator.', 1, key(comp),
                        atype='expression', fmt='e.g. (3x + 1)/(x − 2)',
                        answer_slips=_slips((key(sp.cancel(f * f)), 'k67.compose_product')))
    q = rf"\(f(x) = {f_tex}\) and \(g(x) = {g_tex}\). Find \({shown}\) as an expression in \(x\)."
    s = (rf"\({shown}\) applies \({'g' if order == 'fg' else 'f'}\) first: replace \(x\) in "
         rf"\({'f' if order == 'fg' else 'g'}(x)\) by \({tex(inner)}\). So \({shown} = {tex(comp)}\).")
    record('m67_compose', f=f_key, g=g_key, order=order)
    slips = _slips((key(other) if not sp.simplify(other - comp) == 0 else None, 'k67.compose_order'),
                   (key(sp.expand(f * g)), 'k67.compose_product'))
    return practice(q, s, 'The inner function acts first: put it into the outer function.', 1, key(comp),
                    atype='expression', fmt='e.g. 3x² + 5', answer_slips=slips)


@practice_kind('K48')
def ci_domain(tier):
    # intermediate: one inner condition; difficult: two conditions in a row, or exp against ln
    forms = ['ln_k2_minus_x2', 'ln_x2_minus_k2', 'sqrt_ln'] if tier == I_ else ['sqrt_ln_shift', 'recip_exp', 'ln_exp']
    form = random.choice(forms)
    k = random.randint(2, 6)
    slip = None
    if form == 'ln_k2_minus_x2':
        f_tex, dom = rf"\ln({k * k}-x^2)", sp.Interval.open(-k, k)
        why = rf"\({k * k}-x^2>0\), so \(-{k} < x < {k}\)"
        slip = (ivl(-OO, k), 'k67.domain_one_side')
    elif form == 'ln_x2_minus_k2':
        f_tex, dom = rf"\ln(x^2-{k * k})", sp.Union(sp.Interval.open(-OO, -k), sp.Interval.open(k, OO))
        why = rf"\(x^2-{k * k}>0\), so \(x<-{k}\) or \(x>{k}\)"
        slip = (ivl(k, OO), 'k67.domain_one_side')
    elif form == 'sqrt_ln':
        f_tex, dom = r"\sqrt{\ln x}", sp.Interval(1, OO)
        why = r"\(x>0\) for \(\ln x\), and \(\ln x\geq 0\) for the root, so \(x\geq 1\)"
        slip = (ivl(0, OO), 'k67.domain_one_condition')
    elif form == 'sqrt_ln_shift':
        f_tex, dom = rf"\sqrt{{\ln(x-{k})}}", sp.Interval(k + 1, OO)
        why = rf"\(x-{k}>0\) for ln, and \(\ln(x-{k})\geq 0\), so \(x-{k}\geq 1\), \(x\geq {k + 1}\)"
        slip = (ivl(k, OO), 'k67.domain_one_condition')
    elif form == 'recip_exp':
        f_tex, dom = rf"\dfrac{{1}}{{e^x-{k}}}", sp.Complement(sp.S.Reals, sp.FiniteSet(sp.log(k)))
        why = rf"\(e^x-{k}\neq 0\), so \(x\neq\ln {k}\)"
    else:
        f_tex, dom = rf"\ln(e^x-{k})", sp.Interval.open(sp.log(k), OO)
        why = rf"\(e^x-{k}>0\), so \(e^x>{k}\), \(x>\ln {k}\)"
        slip = (ivl(sp.log(k), OO, True), 'k67.domain_closed')
    q = rf"Find the domain of \(h(x) = {f_tex}\). Write it as an interval or a union of intervals."
    s = f"Write the condition for the inner function, then for the outer one: {why}. The domain is \\({set_tex(dom)}\\)."
    if form == 'sqrt_ln':
        record('m67_comp_domain', form=form)
    elif form in ('ln_k2_minus_x2', 'ln_x2_minus_k2'):
        record('m67_comp_domain', form=form, k=k, derived=('k',))      # shown as k²
    else:
        record('m67_comp_domain', form=form, k=k)
    return practice(q, s, 'Inner function first, then what the outer function needs.', 1, set_key(dom),
                    atype='interval', fmt='e.g. ]−3, 3[', answer_slips=_slips(slip) if slip else [])


def _chain_pool(tier):
    a, b, n = random.choice((2, 3, 4, 5)), random.choice((-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6)), random.randint(2, 5)
    c = random.randint(1, 9)
    if tier == F_:
        return random.choice([(f'({a}*x{b:+d})^{n}', rf'({_lin(a, b)})^{{{n}}}', f'{n}*u^{n - 1}'),
                              (f'e^({a}*x{b:+d})', rf'e^{{{_lin(a, b)}}}', 'e^u')])
    if tier == I_:
        return random.choice([(f'ln({abs(a)}*x^2+{c})', rf'\ln({abs(a)}x^2+{c})', '1/u'),
                              (f'sqrt({abs(a)}*x^2+{c})', rf'\sqrt{{{abs(a)}x^2+{c}}}', '1/(2*sqrt(u))'),
                              (f'e^({a}*x^2)', rf'e^{{{a}x^2}}', 'e^u')])
    return random.choice([(f'(x^2{b:+d}*x+{c})^{n}', rf'(x^2{b:+d}x+{c})^{{{n}}}', f'{n}*u^{n - 1}'),
                          (f'ln(e^x+{c})', rf'\ln(e^x+{c})', '1/u'),
                          (f'e^(sqrt(x))', r'e^{\sqrt{x}}', 'e^u')])


@practice_kind('K49')
def ci_chain(tier):
    f_key, f_tex, _outer = _chain_pool(tier)
    f = fx(f_key)
    d = f.diff(X)
    inner = _inner_of(f)
    forgot = (d / inner.diff(X)) if inner is not None and inner.diff(X) != 0 else None
    q = rf"Differentiate \(h(x) = {f_tex}\)."
    s = (rf"The inner function is \(u = {tex(inner)}\), with \(u^{{\prime}} = {tex(inner.diff(X))}\). Differentiate the "
         rf"outer function, keep \(u\) inside, and multiply by \(u^{{\prime}}\): \(h^{{\prime}}(x) = {tex(d)}\).")
    record('m67_chain', fn=f_key)
    slips = _slips((key(sp.simplify(forgot)) if forgot is not None and sp.simplify(forgot - d) != 0 else None,
                    'k67.chain_forgot_inner'))
    return practice(q, s, 'Chain rule: derivative of the outer function at u, times u′.', 1, key(d),
                    atype='expression', fmt="e.g. 6x/(2x²+3)", answer_slips=slips)


def _inner_of(f):
    """The inner function of a composite such as (ax+b)^n, e^u, ln u, sqrt(u)."""
    if isinstance(f, sp.Pow):
        return f.args[0] if not f.args[0] == sp.E else f.args[1]
    if isinstance(f, (sp.exp, sp.log)):
        return f.args[0]
    return None


@practice_kind('K50')
def ci_inverse_point(tier):
    a, b = random.choice(NONUNIT + (7, 8, 0)), random.choice(NONUNIT + (9, 10))
    if a == b:
        a = -a
    q = rf"The point \(({a},\,{b})\) is on the graph of \(f\), which has an inverse. Which point is on the graph of \(f^{{-1}}\)?"
    s = rf"\(f\) takes \({a}\) to \({b}\), so \(f^{{-1}}\) takes \({b}\) back to \({a}\): the point \(({b},\,{a})\)."
    record('m67_inverse_point', a=a, b=b)
    return practice(q, s, 'f takes a to b; what does f⁻¹ do to b?', 1, f'({b}, {a})',
                    atype='point', fmt='e.g. (4, −1)', answer_slips=_slips((f'({a}, {b})', 'k67.inverse_point_same')))


@practice_kind('K52')
def ci_inverse_formula(tier):
    a, b = random.choice((2, 3, 4, 5, -2)), random.randint(-8, 8)
    if tier == F_:
        f_key, f_tex = (f'{a}*x{b:+d}' if b else f'{a}*x'), _lin(a, b)
        form = 'lin'
    elif tier == I_:
        c, d = random.randint(1, 5), random.randint(-4, 4)
        form = random.choice(('exp', 'ln'))
        if form == 'exp':
            f_key, f_tex = f'e^(x-{c})' + (f'{d:+d}' if d else ''), rf'e^{{x-{c}}}' + (f'{d:+d}' if d else '')
        else:
            a = abs(a)
            f_key, f_tex = f'ln({a}*x{b:+d})' if b else f'ln({a}*x)', rf'\ln({_lin(a, b)})'
    else:
        form = 'homog'
        d = random.choice([v for v in range(-5, 6) if v and v * a != b and v != -a])   # d = −a: f is its own inverse
        f_key, f_tex = f'({a}*x{b:+d})/(x{d:+d})', rf'\dfrac{{{_lin(a, b)}}}{{{_lin(1, d)}}}'
    f = fx(f_key)
    y = sp.Symbol('y', real=True)
    inv = sp.solve(sp.Eq(f.subs(X, y), X), y)
    inv = sp.simplify(inv[0])
    if form == 'homog':
        inv = sp.cancel(inv)
    q = rf"\(f(x) = {f_tex}\) has an inverse. Find \(f^{{-1}}(x)\)."
    s = (rf"Write \(y = {f_tex}\) and solve for \(x\), then swap the letters: \(f^{{-1}}(x) = {tex(inv)}\).")
    record('m67_inverse_formula', fn=f_key)
    slips = _slips((key(sp.simplify(1 / f)), 'k67.inverse_reciprocal'))
    return practice(q, s, 'Solve y = f(x) for x, then swap x and y.', 1, key(inv), atype='expression',
                    fmt='e.g. (x − 3)/2', answer_slips=slips)


@practice_kind('K53')
def ci_meet(tier):
    k = random.randint(2, 6)
    c = k * k - k
    form = random.choice(('square', 'root')) if tier == I_ else 'shifted'
    if form == 'square':
        f_tex, dom_tex, other = rf"x^2-{c}", r"x\geq 0", 1 - k
        work = (rf"solve \(x^2-{c} = x\), that is \(x^2-x-{c} = 0\): \(x = {k}\) or \(x = {other}\). Only \({k}\) is in "
                rf"the domain \({dom_tex}\)")
    elif form == 'root':
        f_tex, dom_tex, other = rf"\sqrt{{x+{c}}}", rf"x\geq -{c}", 1 - k
        work = (rf"solve \(\sqrt{{x+{c}}} = x\). Squaring gives \(x^2-x-{c} = 0\): \(x = {k}\) or \(x = {other}\). A "
                rf"square root is never negative, so \(x\geq 0\) and only \({k}\) works")
    else:
        k = random.randint(4, 6)
        c = k * (3 - k)
        other = 3 - k
        f_tex, dom_tex = rf"x^2-2x{c:+d}", r"x\geq 1"
        work = (rf"solve \(x^2-2x{c:+d} = x\), that is \(x^2-3x{c:+d} = 0\): \(x = {k}\) or \(x = {other}\). Only "
                rf"\({k}\) is in the domain \({dom_tex}\)")
    q = (rf"\(f(x) = {f_tex}\), for \({dom_tex}\), is strictly increasing. Find the \(x\)-coordinate of the point where "
         rf"the graphs of \(f\) and \(f^{{-1}}\) meet.")
    s = rf"An increasing \(f\) meets \(f^{{-1}}\) on the line \(y = x\): {work}. So \(x = {k}\)."
    record('m67_meet', form=form, c=c)
    return practice(q, s, 'f and f⁻¹ meet on the line y = x: solve f(x) = x and check each solution.', 1,
                    str(k), atype='number', answer_slips=_slips((str(other), 'k67.meet_check')))


_METHODS = {
    'value': 'Work from the inside out: find the inner value first, then put it into the outer function',
    'domain': 'Write the condition for the inner function, then the condition for the outer one',
    'derivative': 'Use the chain rule: multiply by the derivative of the inner function',
    'inverse': 'Solve y = f(x) for x, then swap the letters',
    'exists': 'Use the horizontal line test (is f strictly increasing or decreasing?)',
}


@mcq_kind('K54')
def ci_method(tier):
    task = random.choice(tuple(_METHODS))
    a, k = random.randint(2, 5), random.randint(2, 6)
    text = {
        'value': rf"\(f(x) = {a}x-1\) and \(g(x) = x^2+{k}\). Find \((f\circ g)({a})\).",
        'domain': rf"Find the domain of \(\ln(x^2-{k * k})\).",
        'derivative': rf"Differentiate \(e^{{{a}x^2}}\).",
        'inverse': rf"Find \(f^{{-1}}(x)\) for \(f(x) = e^{{x-{k}}}\).",
        'exists': rf"Does \(f(x) = (x-{k})^2\), \(x\in\mathbb{{R}}\), have an inverse?",
    }[task]
    others = random.sample([m for t, m in _METHODS.items() if t != task], 3)
    texts = [_METHODS[task]] + others
    random.shuffle(texts)
    letter = 'ABCD'[texts.index(_METHODS[task])]
    o = [f'{"ABCD"[i]}  {t}' for i, t in enumerate(texts)]
    q = f"Which key idea do you use first for this question? {text}"
    s = f"{_METHODS[task]}. Answer: <strong>{letter}</strong>"
    record('m67_method_composite', task=task)
    return q, s, 'Name the task first: a value, a domain, a derivative, an inverse, or whether an inverse exists.', 1, o, letter


# =====================================================================================================================
# 5p_trig_functions (K56 above)
# =====================================================================================================================

_TRIG = {'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan}


@practice_kind('K55')
def tr_exact(tier):
    while True:
        fn = random.choice(('sin', 'cos', 'tan'))
        if tier == F_:
            t = random.choice((F(1, 6), F(1, 4), F(1, 3), F(1, 2)))
        elif tier == I_:
            t = random.choice([F(k, d) for d, top in ((6, 12), (4, 8), (3, 6)) for k in range(1, top) if F(k, d) <= 2])
        else:
            # a negative angle or one past a full turn: bring it into [0, 2π] first
            t = random.choice([F(k, d) for d in (6, 4, 3) for k in range(-2 * d, 4 * d) if k % d and not 0 <= F(k, d) <= 2])
        value = sp.nsimplify(_TRIG[fn](t * PI))
        if value.is_finite and value != sp.zoo:
            break
    a = angle_tex(t)
    arg = rf'\left({a}\right)'
    q = rf"Give the exact value of \(\{fn}{arg}\)."
    turn = t % 2
    ref = min(turn % 1, 1 - turn % 1)
    if ref == 0 or ref == F(1, 2):
        px, py = sp.cos(t * PI), sp.sin(t * PI)
        where = (rf"\({a}\) is on an axis: its point on the unit circle is \(\left({tex(px)},\,{tex(py)}\right)\) "
                 rf"(cos is the first coordinate, sin the second)")
    else:
        where = (rf"\({a}\) is in quadrant {1 + int(turn * 2)} of the unit circle, with related angle "
                 rf"\({angle_tex(ref)}\); the quadrant gives the sign")
    s = rf"{where}. \(\{fn}{arg} = {tex(value)}\)."
    record('m67_trig_exact', fn=fn, t=frac_key(t))
    swap = {'sin': 'cos', 'cos': 'sin'}.get(fn)
    slips = [(key(-value) if value != 0 else None, 'k67.exact_sign')]
    if swap:
        other = sp.nsimplify(_TRIG[swap](t * PI))
        slips.append((key(other) if other != value else None, 'k67.exact_sin_cos'))
    return practice(q, s, 'Use the unit circle: the related angle gives the size, the quadrant gives the sign.', 1,
                    key(value), atype='exact_value', fmt='e.g. −√3/2', answer_slips=_slips(*slips))


@practice_kind('K58')
def tr_tan_asymptote(tier):
    m = random.choice((0, 1)) if tier == F_ else random.randint(-2, 3)
    lo, hi = F(4 * m - 1, 4), F(4 * m + 3, 4)
    asym = F(2 * m + 1, 2)
    if tier == I_:
        # tan(2x): the asymptotes are where 2x = π/2 + kπ, so they come twice as often
        asym = F(2 * m + 1, 4)
        lo, hi = asym - F(1, 8), asym + F(3, 8)
        q = (rf"Find the vertical asymptote of \(y = \tan(2x)\) between \(x = {angle_tex(lo)}\) and \(x = {angle_tex(hi)}\). "
             rf"Give it as a multiple of \(\pi\).")
        s = (rf"\(\tan(2x)\) has an asymptote where \(\cos(2x) = 0\): \(2x = \dfrac{{\pi}}{{2}}+k\pi\), so "
             rf"\(x = \dfrac{{\pi}}{{4}}+\dfrac{{k\pi}}{{2}}\). Between the two values that is \(x = {angle_tex(asym)}\).")
        record('m67_tan_asymptote', b=2, lo=frac_key(lo), hi=frac_key(hi))
        not_halved = F(2 * m + 1, 2)
        return practice(q, s, 'Solve 2x = π/2 + kπ for x, then pick the value in the interval.', 1, frac_key(asym),
                        atype='pi_multiple', fmt='e.g. 3/4',
                        answer_slips=_slips((frac_key(not_halved), 'k67.tan_asymptote_not_halved')))
    q = (rf"Find the vertical asymptote of \(y = \tan x\) between \(x = {angle_tex(lo)}\) and \(x = {angle_tex(hi)}\). "
         rf"Give it as a multiple of \(\pi\).")
    s = (rf"\(\tan x = \dfrac{{\sin x}}{{\cos x}}\) has an asymptote where \(\cos x = 0\): at \(x = \dfrac{{\pi}}{{2}}+k\pi\). "
         rf"Between the two values that is \(x = {angle_tex(asym)}\).")
    record('m67_tan_asymptote', lo=frac_key(lo), hi=frac_key(hi))
    return practice(q, s, 'tan x = sin x / cos x: look for cos x = 0.', 1, frac_key(asym), atype='pi_multiple',
                    fmt='e.g. 3/2', answer_slips=_slips((frac_key(F(m)), 'k67.tan_zero_not_asymptote')))


_SPECIAL_M = (('0', 0), ('1/2', sp.Rational(1, 2)), ('-1/2', -sp.Rational(1, 2)), ('sqrt(2)/2', sp.sqrt(2) / 2),
              ('-sqrt(3)/2', -sp.sqrt(3) / 2), ('sqrt(3)/2', sp.sqrt(3) / 2), ('1', 1), ('-1', -1))


def _count_solutions(fn, a, m):
    sols = sp.solveset(_TRIG[fn](a * X) - m, X, sp.Interval(0, 2 * PI))
    return len(sols)


@practice_kind('K59')
def tr_equation_count(tier):
    fn = random.choice(('sin', 'cos'))
    if tier == F_:
        a, choices = 1, _SPECIAL_M[1:6]
    elif tier == I_:
        a, choices = random.choice((2, 3)), _SPECIAL_M[1:6]
    else:
        a, choices = random.choice((2, 3, 4)), [c for c in _SPECIAL_M if c not in _SPECIAL_M[1:6]]   # the edge values ±1, 0
    m_key, m = random.choice(choices)
    n = _count_solutions(fn, a, m)
    a_tex = '' if a == 1 else str(a)
    lhs = rf"\{fn} x" if a == 1 else rf"\{fn}({a}x)"
    q = rf"How many solutions does \({lhs} = {tex(sp.nsimplify(m))}\) have for \(x\) in \([0,\,2\pi]\)?"
    if a == 1:
        s = (rf"On the unit circle, over one full turn \([0,\,2\pi]\), \({lhs} = {tex(sp.nsimplify(m))}\) has {n} "
             rf"solution{'s' if n != 1 else ''}.")
    else:
        s = (rf"Put \(u = {a}x\): \(u\) runs over \([0,\,{2 * a}\pi]\), that is {a} full turns. Count the solutions "
             rf"of \(\{fn} u = {tex(sp.nsimplify(m))}\) there: there are {n}"
             + (" (both ends of the interval count: a solution at u = 0 also comes back at the end)" if n % a else "")
             + ".")
    record('m67_trig_count', fn=fn, a=a, m=m_key)
    slips = _slips((str(_count_solutions(fn, 1, m)) if a > 1 else None, 'k67.count_forgot_a'))
    hint = 'Use the unit circle over one full turn.' if a == 1 else \
        f'Put u = {a}x and count the solutions of the basic equation over the whole range of u.'
    return practice(q, s, hint, 1,
                    str(n), atype='number', answer_slips=slips)


@practice_kind('K61')
def tr_derivative(tier):
    if tier != F_:
        # intermediate: a power of sin or cos (two chain steps); difficult: x times sin or cos (the product rule)
        fn = random.choice(('sin', 'cos'))
        lam, a = random.choice((1, 2, 3, -2)), random.choice((1, 2, 3))
        u_tex = rf"\{fn}({_lin(a, 0)})" if a != 1 else rf"\{fn} x"
        other = 'cos' if fn == 'sin' else 'sin'
        if tier == I_:
            n = random.choice((2, 3))
            f = lam * _TRIG[fn](a * X) ** n
            d = sp.diff(f, X)
            lam_tex = '' if lam == 1 else ('-' if lam == -1 else str(lam))
            q = rf"Differentiate \(f(x) = {lam_tex}\{fn}^{{{n}}}({_lin(a, 0)})\)."
            s = (rf"\(f = {lam_tex}u^{{{n}}}\) with \(u = {u_tex}\): \(f^{{\prime}} = {lam * n}u^{{{n - 1}}}u^{{\prime}}\), and "
                 rf"\(u^{{\prime}} = {'' if fn == 'sin' else '-'}{a if a != 1 else ''}\{other}({_lin(a, 0)})\) (the chain rule again). "
                 rf"So \(f^{{\prime}}(x) = {tex(d)}\).")
            record('m67_trig_derivative', form='power', fn=fn, lam=lam, a=a, n=n)
            forgot = sp.diff(lam * _TRIG[fn](a * X) ** n, X) / a
            slips = [(key(forgot) if a != 1 else None, 'k67.chain_forgot_inner'),
                     (key(lam * n * _TRIG[fn](a * X) ** (n - 1)), 'k67.chain_power_only')]
        else:
            f = lam * X * _TRIG[fn](a * X)
            d = sp.diff(f, X)
            lam_tex = '' if lam == 1 else ('-' if lam == -1 else str(lam))
            q = rf"Differentiate \(f(x) = {lam_tex}x\{fn}({_lin(a, 0)})\)."
            du = tex(sp.diff(_TRIG[fn](a * X), X))
            s = (rf"Product rule with \(u = {lam_tex if lam_tex not in ('', '-') else ''}{'-' if lam == -1 else ''}x\) and "
                 rf"\(v = {u_tex}\): \(u^{{\prime}} = {lam}\), \(v^{{\prime}} = {du}\) (chain rule). "
                 rf"\(f^{{\prime}}(x) = u^{{\prime}}v+uv^{{\prime}} = {tex(d)}\).")
            record('m67_trig_derivative', form='product', fn=fn, lam=lam, a=a)
            slips = [(key(lam * sp.diff(_TRIG[fn](a * X), X)), 'k67.product_rule_missing')]
        return practice(q, s, 'sin′ = cos and cos′ = −sin; multiply by the derivative of the inside, and use the product rule '
                              'for a product.', 1, key(d), atype='expression', fmt='e.g. 6sin(2x)cos(2x)',
                        answer_slips=_slips(*slips))
    fn = random.choice(('sin', 'cos')) if tier != D_ else random.choice(('sin', 'cos', 'tan'))
    lam, a = random.choice((1, 2, 3, 4, 5, -2)), random.choice((2, 3, 4, 5))
    b = 0 if tier == F_ else random.choice((1, 2, -1, -3, 5))
    if tier == D_:
        a = random.choice((2, 3, -2, -4))
    f_key = f'{lam}*{fn}({a}*x{b:+d})' if b else f'{lam}*{fn}({a}*x)'
    f = fx(f_key)
    d = f.diff(X)
    if fn == 'tan':                                   # written 1/cos², the lessons' form
        d = lam * a / sp.cos(a * X + b) ** 2
    lam_tex = '' if lam == 1 else ('-' if lam == -1 else str(lam))
    q = rf"Differentiate \(f(x) = {lam_tex}\{fn}({_lin(a, b)})\)."
    s = (rf"Chain rule with \(u = {_lin(a, b)}\), \(u^{{\prime}} = {a}\): \(f^{{\prime}}(x) = {tex(d)}\).")
    record('m67_trig_derivative', fn=fn, lam=lam, a=a, b=b)
    forgot = sp.simplify(d / a)
    slips = [(key(forgot), 'k67.chain_forgot_inner')]
    if fn == 'cos':
        slips.append((key(-d), 'k67.cos_derivative_sign'))
    return practice(q, s, 'sin′ = cos, cos′ = −sin, tan′ = 1/cos²; then multiply by the derivative of the inside.', 1,
                    key(d), atype='expression', fmt='e.g. 6cos(2x + 1)', answer_slips=_slips(*slips))


@practice_kind('K62')
def tr_limit(tier):
    while True:
        a, b = random.randint(1, 9), random.randint(1, 9)
        if a != b:
            break
    form = random.choice(('sin', 'tan')) if tier == I_ else random.choice(('flip', 'two'))
    ax, bx = _lin(a, 0), _lin(b, 0)
    if form == 'two':
        # two standard limits at once: sin(ax)/sin(bx) = (sin ax / ax)·(bx / sin bx)·(a/b)
        top = random.choice(('sin', 'tan'))
        e_tex, value = rf"\dfrac{{\{top} {ax}}}{{\sin {bx}}}", F(a, b)
        work = (rf"\dfrac{{\{top} {ax}}}{{\sin {bx}}} = \dfrac{{\{top} {ax}}}{{{ax}}}\times\dfrac{{{bx}}}{{\sin {bx}}}\times"
                rf"\dfrac{{{a}}}{{{b}}}")
        q = rf"Find \(\displaystyle\lim_{{x\to 0}}{e_tex}\)."
        s = rf"\({work}\); the first two factors tend to 1. The limit is \({frac_tex(value)}\)."
        record('m67_trig_limit', form='two', a=a, b=b)
        return practice(q, s, 'Multiply and divide so that each sine (or tangent) sits over its own inside.', 1,
                        frac_key(value), atype='fraction', fmt='e.g. 4/3',
                        answer_slips=_slips((frac_key(1 / value), 'k67.limit_ratio_flipped'), ('1', 'k67.limit_sinx_x_1')))
    if form == 'flip':
        e_tex, value = rf"\dfrac{{{bx}}}{{\sin {ax}}}", F(b, a)
        work = rf"\dfrac{{{bx}}}{{\sin {ax}}} = \dfrac{{{b}}}{{{a}}}\times\dfrac{{{ax}}}{{\sin {ax}}}"
        fn = 'sin'
    else:
        e_tex, value = rf"\dfrac{{\{form} {ax}}}{{{bx}}}", F(a, b)
        work = rf"\dfrac{{\{form} {ax}}}{{{bx}}} = \dfrac{{{a}}}{{{b}}}\times\dfrac{{\{form} {ax}}}{{{ax}}}"
        fn = form
    q = rf"Find \(\displaystyle\lim_{{x\to 0}}{e_tex}\)."
    s = (rf"\({work}\), and \(\dfrac{{\{fn} u}}{{u}}\to 1\) as \(u = {ax}\to 0\). The limit is "
         rf"\({frac_tex(value)}\).")
    record('m67_trig_limit', form=form, a=a, b=b)
    slips = _slips((frac_key(1 / value), 'k67.limit_ratio_flipped'), ('1', 'k67.limit_sinx_x_1'))
    hint = {'sin': 'Make the bottom match the inside of sin: sin u / u tends to 1.',
            'tan': 'Make the bottom match the inside of tan: tan u / u tends to 1.',
            'flip': 'Make the top match the inside of sin: u / sin u tends to 1.'}[form]
    return practice(q, s, hint, 1, frac_key(value),
                    atype='fraction', fmt='e.g. 4/3', answer_slips=slips)


# =====================================================================================================================
# 5p_exp_log_functions
# =====================================================================================================================

@practice_kind('K63')
def el_simplify(tier):
    a, b, c = random.randint(2, 5), random.randint(2, 4), random.choice((-7, -5, -3, -1, 1, 2, 4))
    if tier == I_:                                 # a power of a power and a product: two rules (foundational: add and subtract)
        k = a * b + c
        e_tex = rf"\left(e^{{{a}x}}\right)^{{{b}}}e^{{{_lin(c, 0)}}}"
        slip = a + b + c
        form = 'power'
    else:
        d = random.randint(2, 6)
        k = a + b - d
        e_tex = rf"\dfrac{{e^{{{a}x}}\,e^{{{b}x}}}}{{e^{{{d}x}}}}"
        slip = None
        form = 'quotient'
        c = d
    if k == 0:
        return el_simplify(tier)
    q = rf"Simplify \({e_tex}\). Give your answer as one power of \(e\)."
    if form == 'power':
        s = (rf"A power of a power multiplies the exponents: \(\left(e^{{{a}x}}\right)^{{{b}}} = e^{{{a * b}x}}\). A product "
             rf"adds them: \({a * b}x{'+' if c > 0 else '-'}{_lin(abs(c), 0)} = {_lin(k, 0)}\). So \(e^{{{_lin(k, 0)}}}\).")
    else:
        s = (rf"Add the exponents on top and subtract the one below: \({a}x+{b}x-{c}x = {_lin(k, 0)}\). "
             rf"So \(e^{{{_lin(k, 0)}}}\).")
    record('m67_exp_simplify', form=form, a=a, b=b, c=c)
    slips = _slips((f'e^({slip}*x)' if slip is not None and slip != k else None, 'k67.power_of_power_add'))
    return practice(q, s, 'A power of a power multiplies the exponents; a product adds them; a quotient subtracts.', 1,
                    key(sp.exp(k * X)), atype='expression', fmt='e.g. e^(5x)', answer_slips=slips)


@practice_kind('K64')
def el_ln_single(tier):
    if tier == F_:
        a, b = random.randint(2, 9), random.randint(2, 9)
        n_value = F(a * b)
        e_tex = rf"\ln {a}+\ln {b}"
        slip = (f'ln({a + b})', 'k67.ln_sum_not_product')
        record('m67_ln_single', form='sum', a=a, b=b)
    elif tier == I_:
        k, a, b = random.choice((2, 3)), random.randint(2, 6), random.randint(2, 9)
        n_value = F(a ** k, b)
        e_tex = rf"{k}\ln {a}-\ln {b}"
        slip = (f'ln({frac_key(F(k * a, b))})', 'k67.ln_power_as_factor')
        record('m67_ln_single', form='power_diff', k=k, a=a, b=b)
    else:
        a, b, c = random.choice((4, 9, 16, 25)), random.randint(2, 9), random.randint(2, 4)
        n_value = F(math.isqrt(a) * b, c * c)
        e_tex = rf"\tfrac{{1}}{{2}}\ln {a}+\ln {b}-2\ln {c}"
        slip = (f'ln({frac_key(F(a, 2) * b / (2 * c))})', 'k67.ln_power_as_factor')
        record('m67_ln_single', form='mixed', a=a, b=b, c=c)
    if n_value == 1:
        return el_ln_single(tier)
    q = rf"Write \({e_tex}\) as a single logarithm \(\ln N\)."
    n_tex = rf"\ln {frac_tex(n_value)}" if n_value.denominator == 1 else rf"\ln\left({frac_tex(n_value)}\right)"
    if tier == F_:
        s = rf"\(\ln a+\ln b = \ln ab\): \(\ln {a}+\ln {b} = \ln({a}\times {b}) = {n_tex}\)."
    elif tier == I_:
        s = (rf"\(k\ln a = \ln a^k\) first: \({k}\ln {a} = \ln {a ** k}\). Then \(\ln a-\ln b = \ln\dfrac{{a}}{{b}}\): "
             rf"\(\ln\dfrac{{{a ** k}}}{{{b}}} = {n_tex}\).")
    else:
        s = (rf"\(k\ln a = \ln a^k\) first: \(\tfrac{{1}}{{2}}\ln {a} = \ln {math.isqrt(a)}\) and \(2\ln {c} = \ln {c * c}\). "
             rf"Then \(\ln\dfrac{{{math.isqrt(a)}\times {b}}}{{{c * c}}} = {n_tex}\).")
    hint = ('ln a + ln b = ln(ab).' if tier == F_ else
            'Bring the numbers in front up as powers first, then combine: ln a + ln b = ln(ab), ln a − ln b = ln(a/b).')
    return practice(q, s, hint, 1, f'ln({frac_key(n_value)})',
                    atype='exact_value', fmt='e.g. ln(3/2)', answer_slips=_slips(slip))


@practice_kind('K65')
def el_exp_equation(tier):
    if tier == F_:
        a, b, c, e = 1, random.choice((1, 2, 3)), 0, 0
        d = random.choice((2, 3, 5, 6, 7, 10))
    elif tier == I_:
        a, b, c, e = random.choice((2, 3, 4, 5)), random.choice((1, 2, 3, -2)), 0, 0
        d = a * random.choice((2, 3, 5, 7))
    else:
        a, b, c = random.choice((2, 3, 4)), random.choice((2, 3, -2)), random.choice((1, -1, 2, -3))
        e = random.choice((1, -2, 3, 5))
        d = a * random.choice((2, 3, 5, 7)) + e
    x = (sp.log(sp.Rational(d - e, a)) - c) / b
    lhs = ('' if a == 1 else str(a)) + rf"e^{{{_lin(b, c)}}}" + (f'{e:+d}' if e else '')
    q = rf"Solve \({lhs} = {d}\). Give the exact value of \(x\)."
    s = (rf"Get the power of \(e\) on its own: \(e^{{{_lin(b, c)}}} = {frac_tex(F(d - e, a))}\). Take ln of both sides: "
         rf"\({_lin(b, c)} = \ln {frac_tex(F(d - e, a))}\), so \(x = {tex(sp.simplify(x))}\).")
    record('m67_exp_equation', a=a, b=b, c=c, d=d, e=e)
    slips = _slips((key(sp.log(sp.Rational(d - e, a)) - c) if b != 1 else None, 'k67.exp_eq_forgot_b'))
    return practice(q, s, 'Get e^(...) alone, then take ln of both sides.', 1, key(sp.simplify(x)),
                    atype='exact_value', fmt='e.g. ln(3)/2', answer_slips=slips)


@practice_kind('K68')
def el_inequality(tier):
    k = random.choice((1, 2, 3, -1))
    if tier == F_:
        form = random.choice(('ln_x', 'exp_x'))
        if form == 'ln_x':
            e_tex, sol = rf"\ln x>{k}", solve_set(sp.log(X) > k)
            slip = None
        else:
            kk = random.choice((2, 3, 5, 7))
            e_tex, sol, k = rf"e^x<{kk}", solve_set(sp.exp(X) < kk), kk
            slip = None
    elif tier == I_:
        form = random.choice(('ln_shift', 'exp_lin'))
        c = random.randint(-4, 5)
        if form == 'ln_shift':
            e_tex, sol = rf"\ln({_lin(1, -c)})<{k}", solve_set(sp.log(X - c) < k)
            slip = ivl(-OO, c + sp.exp(k))
        else:
            a, kk = random.choice((2, 3)), random.choice((3, 5, 7))
            e_tex, sol = rf"e^{{{_lin(a, c)}}}>{kk}", solve_set(sp.exp(a * X + c) > kk)
            slip, k = None, kk
    else:
        form = random.choice(('ln_reflect', 'ln_le'))
        c = random.randint(2, 8)
        if form == 'ln_reflect':
            e_tex, sol = rf"\ln({c}-x)>0", solve_set(sp.log(c - X) > 0)
            slip = ivl(c - 1, OO)
            k = 0
        else:
            a = random.choice((2, 3))
            e_tex, sol = rf"\ln({_lin(a, -c)})\leq {k}", solve_set(sp.log(a * X - c) <= k)
            slip = ivl(-OO, (sp.exp(k) + c) / a, False, True)
    q = rf"Solve \({e_tex}\). Write the solution as an interval."
    if form == 'ln_x':
        work = rf"The domain is \(x>0\). \(\ln\) is increasing, so \(\ln x>{k}\) gives \(x>e^{{{k}}}\)"
    elif form == 'exp_x':
        work = rf"\(e^x\) is increasing, so taking ln keeps the direction: \(x<\ln {k}\)"
    elif form == 'ln_shift':
        work = (rf"The domain is \({_lin(1, -c)}>0\), \(x>{c}\). Then \({_lin(1, -c)} < e^{{{k}}}\), so "
                rf"\(x<{c}+e^{{{k}}}\) (inside the domain)")
    elif form == 'exp_lin':
        work = rf"Take ln (increasing): \({_lin(a, c)}>\ln {k}\), so \(x>{tex((sp.log(k) - c) / a)}\)"
    elif form == 'ln_reflect':
        work = (rf"The domain is \({c}-x>0\). \(\ln({c}-x)>0 = \ln 1\) gives \({c}-x>1\), so \(x<{c - 1}\) "
                rf"(inside the domain)")
    else:
        work = (rf"The domain is \({_lin(a, -c)}>0\), \(x>{frac_tex(F(c, a))}\). Then \({_lin(a, -c)}\leq e^{{{k}}}\), so "
                rf"\(x\leq {tex((sp.exp(k) + c) / a)}\)")
    s = rf"{work}. The solution is \({set_tex(sol)}\)."
    rec = {'form': form, 'k': k}
    if form in ('ln_shift', 'exp_lin', 'ln_reflect', 'ln_le'):
        rec['c'] = c
    if form in ('exp_lin', 'ln_le'):
        rec['a'] = a
    if form == 'ln_reflect':
        del rec['k']
    record('m67_exp_ln_inequality', **rec)
    slips = _slips((slip if slip and slip != set_key(sol) else None, 'k67.ln_ineq_domain' if form != 'ln_reflect' else 'k67.ln_ineq_direction'))
    return practice(q, s, 'Domain first; then ln and e keep the direction of the inequality.', 1, set_key(sol),
                    atype='interval', fmt='e.g. ]2, 2 + e[', answer_slips=slips)


@practice_kind('K69')
def el_derivative(tier):
    a, b = random.choice((2, 3, 4, -2)), random.choice((1, -1, 3, -5, 2))
    if tier == F_:
        form = random.choice(('ln_lin', 'k_exp'))
        f_key = {'ln_lin': f'ln({abs(a)}*x{b:+d})', 'k_exp': f'{b}*e^({a}*x)'}[form]
        f_tex = {'ln_lin': rf'\ln({_lin(abs(a), b)})', 'k_exp': rf'{b if b not in (1, -1) else ("" if b == 1 else "-")}e^{{{a}x}}'}[form]
    elif tier == I_:
        form = random.choice(('lin_exp', 'x_ln'))
        f_key = {'lin_exp': f'({a}*x{b:+d})*e^x', 'x_ln': f'{abs(a)}*x*ln(x)'}[form]
        f_tex = {'lin_exp': rf'({_lin(a, b)})e^x', 'x_ln': rf'{abs(a)}x\ln x'}[form]
    else:
        form = random.choice(('ln_over_x', 'x2_exp'))
        f_key = {'ln_over_x': 'ln(x)/x', 'x2_exp': f'x^2*e^({a}*x)'}[form]
        f_tex = {'ln_over_x': r'\dfrac{\ln x}{x}', 'x2_exp': rf'x^2e^{{{a}x}}'}[form]
    f = fx(f_key)
    d = sp.factor(sp.simplify(f.diff(X))) if form in ('lin_exp', 'x2_exp') else sp.simplify(f.diff(X))
    q = rf"Differentiate \(f(x) = {f_tex}\)."
    rule = {'ln_lin': r"\((\ln u)^{\prime} = \dfrac{u^{\prime}}{u}\)",
            'k_exp': r"\((e^u)^{\prime} = u^{\prime}e^u\)",
            'lin_exp': r"the product rule \((uv)^{\prime} = u^{\prime}v+uv^{\prime}\) with \(v = e^x\)",
            'x_ln': r"the product rule \((uv)^{\prime} = u^{\prime}v+uv^{\prime}\) with \(v = \ln x\)",
            'ln_over_x': r"the quotient rule \(\left(\dfrac{u}{v}\right)^{\prime} = \dfrac{u^{\prime}v-uv^{\prime}}{v^2}\)",
            'x2_exp': r"the product rule \((uv)^{\prime} = u^{\prime}v+uv^{\prime}\) with \(v = e^{" + str(a) + r"x}\)"}[form]
    shown = sp.factor(d)                                  # keep (x + 2)² factorised, not x² + 4x + 4
    s = rf"Use {rule}: \(f^{{\prime}}(x) = {tex(shown)}\)."
    record('m67_exp_ln_derivative', fn=f_key)
    slips = []
    if form in ('lin_exp', 'x_ln', 'x2_exp'):
        if form == 'x_ln':
            u, v = abs(a) * X, sp.log(X)
        elif form == 'x2_exp':
            u, v = X ** 2, sp.exp(a * X)
        else:
            u, v = a * X + b, sp.exp(X)
        slips.append((key(sp.simplify(u.diff(X) * v.diff(X))), 'k67.product_rule_one_term'))
    return practice(q, s, '(uv)′ = u′v + uv′; (ln u)′ = u′/u; (e^u)′ = u′e^u.', 1, key(d), atype='expression',
                    fmt='e.g. (2x + 3)e^x', answer_slips=_slips(*slips))


@practice_kind('K70')
def el_cosh_like(tier):
    lam, a = random.randint(1, 6), random.randint(1, 4)
    c = 0 if tier == I_ else random.choice((1, -2, 3, -5))
    if tier == D_:
        # unequal factors: the least value is not at x = 0, so f′(x) = 0 has to be solved
        while True:
            p, r = random.choice((1, 4, 9, 16)), random.choice((1, 4, 9))
            if p != r:
                break
        a_tex = '' if a == 1 else str(a)
        f_tex = (rf"{'' if p == 1 else p}e^{{{a_tex}x}}+{'' if r == 1 else r}e^{{-{a_tex}x}}" + (f'{c:+d}' if c else ''))
        least = 2 * math.isqrt(p * r) + c
        x0 = sp.log(sp.Rational(r, p)) / (2 * a)
        q = rf"Find the least value of \(f(x) = {f_tex}\)."
        s = (rf"\(f^{{\prime}}(x) = {p * a}e^{{{a_tex}x}}-{r * a}e^{{-{a_tex}x}}\) is 0 when \(e^{{{2 * a if a != 1 else 2}x}} = "
             rf"\dfrac{{{r}}}{{{p}}}\), that is \(x = {tex(x0)}\); \(f^{{\prime}}\) is negative before and positive after. There "
             rf"\(e^{{{a_tex}x}} = {tex(sp.sqrt(sp.Rational(r, p)))}\), so \(f = {p}\times {tex(sp.sqrt(sp.Rational(r, p)))}+"
             rf"{r}\times {tex(sp.sqrt(sp.Rational(p, r)))}{f'{c:+d}' if c else ''} = {least}\).")
        record('m67_cosh_min', form='unequal', p=p, r=r, a=a, c=c)
        return practice(q, s, 'Solve f′(x) = 0, check the sign of f′ around it, then work out f there.', 1, str(least),
                        atype='number', answer_slips=_slips((str(p + r + c), 'k67.cosh_min_at_zero')))
    a_tex = '' if a == 1 else str(a)
    pair = rf"e^{{{a_tex}x}}+e^{{-{a_tex}x}}"
    f_tex = (pair if lam == 1 else rf"{lam}\left({pair}\right)") + (f'{c:+d}' if c else '')
    q = rf"Find the least value of \(f(x) = {f_tex}\)."
    lam_a = lam * a
    d_tex = (rf"{'' if lam_a == 1 else lam_a}\left(e^{{{a_tex}x}}-e^{{-{a_tex}x}}\right)")
    lam_times = '' if lam == 1 else rf"{lam}\times "
    s = (rf"\(f^{{\prime}}(x) = {d_tex}\) is negative for \(x<0\), 0 at \(x = 0\) and positive for \(x>0\), so the least "
         rf"value is \(f(0) = {lam_times}2{f'{c:+d}' if c else ''} = {2 * lam + c}\).")
    record('m67_cosh_min', lam=lam, a=a, c=c)
    return practice(q, s, 'Study the sign of f′(x) to find where f is smallest.', 1, str(2 * lam + c), atype='number',
                    answer_slips=_slips((str(lam + c), 'k67.cosh_min_lambda')))


_EL_METHODS = {
    'exp_alone': 'Get the e term on its own, then take ln of both sides',
    'substitute': 'Put X = eˣ and keep only the positive values of X',
    'domain': 'Find the domain first, and check the solutions against it at the end',
    'factorise': 'Take out the common factor eˣ (eˣ > 0, so it is never 0)',
}


@mcq_kind('K71')
def el_method(tier):
    form = random.choice(tuple(_EL_METHODS))
    a, b, c = random.randint(2, 5), random.randint(2, 6), random.randint(2, 9)
    text = {
        'exp_alone': rf"\({a}e^{{{b}x}}-{c} = {a * c}\)",
        'substitute': rf"\(e^{{2x}}-{b + 1}e^x+{b} = 0\)",
        'domain': rf"\(\ln(x+{a})+\ln(x-1) = \ln {c}\)",
        'factorise': rf"\(xe^x-{a}e^x>0\)",
    }[form]
    texts = list(_EL_METHODS.values())
    random.shuffle(texts)
    letter = 'ABCD'[texts.index(_EL_METHODS[form])]
    o = [f'{"ABCD"[i]}  {t}' for i, t in enumerate(texts)]
    q = f"You must solve {text}. What do you do first?"
    s = f"{_EL_METHODS[form]}. Answer: <strong>{letter}</strong>"
    record('m67_method_exp_ln', form=form)
    return q, s, 'Find the row of the method table that matches the question.', 1, o, letter


# =====================================================================================================================
# 5p_limits_growth
# =====================================================================================================================

def _lim(point, side=''):
    """\\displaystyle\\lim_{x\\to 3^{+}} (point: a number, '+oo' or '-oo'; side '+', '-' or '')."""
    target = {'+oo': r'+\infty', '-oo': r'-\infty'}.get(str(point), str(point))
    return rf"\displaystyle\lim_{{x\to {target}{ {'+': '^{+}', '-': '^{-}'}.get(side, '') }}}"


def _inf_key(sign):
    return 'oo' if sign > 0 else '-oo'


def _inf_tex(sign):
    return r'+\infty' if sign > 0 else r'-\infty'


def _side_tex(sign):
    return '0^{+}' if sign > 0 else '0^{-}'


def _lim_key(v):
    """A limit as a key: a Fraction, or ±∞ as 'oo' / '-oo' (v = ('inf', sign))."""
    if isinstance(v, tuple):
        return _inf_key(v[1])
    return frac_key(v)


def _lim_tex(v):
    if isinstance(v, tuple):
        return _inf_tex(v[1])
    return frac_tex(v)


def _poly_tex(expr):
    return tex(sp.expand(expr))


def _wrap(e_tex):
    """A sum after \\lim goes in brackets; a single fraction or product does not."""
    body = e_tex[1:]
    if e_tex.startswith(r'\dfrac') and e_tex.count(r'\dfrac') == 1 and e_tex.endswith('}'):
        return e_tex
    if '+' in body or '-' in body.replace('e^{-', 'e^{'):
        return rf"\left({e_tex}\right)"
    return e_tex


def _ratio_tex(a, c):
    """a/c written once when it is already in lowest terms with a positive bottom, else a/c = value."""
    value = F(a, c)
    if c > 0 and value.denominator == c:
        return frac_tex(value)
    return rf"\dfrac{{{a}}}{{{c}}} = {frac_tex(value)}"


@practice_kind('K72')
def lim_known(tier):
    slips = []
    if tier == F_:
        form = random.choice(('pole', 'sub'))
    else:
        form = random.choice(('exp_pole', 'ln_over_x', 'exp_left'))
    if form == 'pole':
        while True:
            a, c = random.choice([v for v in range(-6, 7) if v]), random.randint(-5, 5)
            if c + a:
                break
        side = random.choice((1, -1))
        top = c + a
        sign = (1 if top > 0 else -1) * side
        bottom = 'x' if c == 0 else _lin(1, -c)
        e_tex, point = rf"\dfrac{{{_lin(1, a)}}}{{{bottom}}}", c
        s = (rf"At \(x = {c}\) the top is \({top}\), and the bottom \({bottom}\) tends to \({_side_tex(side)}\) "
             rf"(it is {'positive' if side > 0 else 'negative'} just to the {'right' if side > 0 else 'left'} of \({c}\)). "
             rf"So the limit is \(\dfrac{{{top}}}{{{_side_tex(side)}}} = {_inf_tex(sign)}\).")
        value = ('inf', sign)
        slips = [(_inf_key(-sign), 'k67.limit_side')]
        record('m67_lim_known', form=form, a=a, c=c, side=side)
    elif form == 'sub':
        while True:
            a, b, c = random.randint(-6, 9), random.randint(-5, 5), random.randint(-4, 4)
            if c + b and b and c:
                break
        value = F(c * c + a, c + b)
        e_tex, point, side = rf"\dfrac{{x^2{a:+d}}}{{{_lin(1, b)}}}" if a else rf"\dfrac{{x^2}}{{{_lin(1, b)}}}", c, 0
        s = (rf"Put \(x = {c}\) in: the bottom is \({c + b}\), not 0, so there is no indeterminate form. The limit is "
             rf"\({_ratio_tex(c * c + a, c + b)}\).")
        record('m67_lim_known', form=form, a=a, b=b, c=c)
    elif form == 'exp_pole':
        a = random.choice((1, 2, 3, -2, -3, -4))
        side = random.choice((1, -1))
        top = 1 + a
        sign = (1 if top > 0 else -1) * side
        e_tex, point = rf"\dfrac{{e^x{a:+d}}}{{x}}", 0
        s = (rf"The top tends to \(e^0{a:+d} = {top}\) and the bottom to \({_side_tex(side)}\). So the limit is "
             rf"\(\dfrac{{{top}}}{{{_side_tex(side)}}} = {_inf_tex(sign)}\).")
        value = ('inf', sign)
        slips = [(_inf_key(-sign), 'k67.limit_side')]
        record('m67_lim_known', form=form, a=a, side=side)
    elif form == 'ln_over_x':
        a = random.choice((1, 2, 3, 4, 5))
        side = 1
        e_tex, point = rf"\dfrac{{\ln x}}{{{_lin(a, 0)}}}", 0
        s = (r"The top tends to \(-\infty\) and the bottom to \(0^{+}\): \(\dfrac{-\infty}{0^{+}}\) is \(-\infty\times(+\infty)\) "
             r"by the sign rule, so the limit is \(-\infty\).")
        value = ('inf', -1)
        slips = [('0', 'k67.limit_ln_zero')]
        record('m67_lim_known', form=form, a=a)
    else:
        a, b = random.choice([v for v in range(-6, 7) if v]), random.choice((2, 3, 4, -2, -5))
        e_tex, point, side = rf"{a}{b:+d}e^x", '-oo', 0
        value = F(a)
        s = rf"As \(x\to-\infty\), \(e^x\to 0\), so the limit is \({a}{b:+d}\times 0 = {a}\)."
        slips = [(_inf_key(-1 if b > 0 else 1), 'k67.limit_exp_left')]
        record('m67_lim_known', form=form, a=a, b=b)
    side_c = {1: '+', -1: '-'}.get(side, '')
    q = rf"Find \({_lim(point, side_c)}{_wrap(e_tex)}\)."
    return practice(q, s, 'Find the limit of each piece first, then use the known results.', 1, _lim_key(value),
                    atype='limit', fmt='a number, +oo or -oo', answer_slips=_slips(*slips))


def _rational_tex(top, bottom):
    return rf"\dfrac{{{_poly_tex(top)}}}{{{_poly_tex(bottom)}}}"


@practice_kind('K74')
def lim_infinity(tier):
    end = random.choice(('+oo', '-oo'))
    slips = []
    if tier == F_:
        while True:
            a, c = random.choice([v for v in range(-6, 7) if v]), random.choice([v for v in range(-5, 6) if v])
            b, d = random.randint(-9, 9), random.choice([v for v in range(-9, 10) if v])
            if a * d != b * c and F(a, c) not in (1, -1):
                break
        top, bottom = a * X + b, c * X + d
        if random.random() < 0.5:                                            # written d - cx: the trap of the lesson
            bottom_tex = rf"{d}{'-' if c < 0 else '+'}{_lin(abs(c), 0)}"
        else:
            bottom_tex = _lin(c, d)
        e_tex = rf"\dfrac{{{_lin(a, b)}}}{{{bottom_tex}}}"
        value = F(a, c)
        s = (rf"Equal degrees: the limit is the ratio of the leading coefficients, \({a}\) and \({c}\): "
             rf"\({_ratio_tex(a, c)}\).")
        if value < 0:
            slips.append((frac_key(-value), 'k67.limit_sign_leading'))
        record('m67_lim_infinity', form='lin', end=end, a=a, b=b, c=c, d=d)
    elif tier == I_:
        form = random.choice(('lower', 'quad'))
        a, c = random.choice([v for v in range(-6, 7) if v]), random.choice((1, 2, 3, 4, -2))
        b, d = random.randint(-9, 9), random.choice((1, 2, 3, 5, 7, -3))
        if form == 'lower':
            top, bottom = a * X + b, c * X ** 2 + d
            value = F(0)
            s = r"The top degree (1) is less than the bottom degree (2), so the limit is \(0\)."
            slips.append((frac_key(F(a, c)), 'k67.limit_degree_ratio'))
        else:
            e = random.choice((1, 2, 3, -4, 5))
            top, bottom = a * X ** 2 + b * X + e, c * X ** 2 + d
            value = F(a, c)
            s = rf"Equal degrees: the limit is the ratio of the leading coefficients: \({_ratio_tex(a, c)}\)."
            slips.append((frac_key(F(e, d)), 'k67.limit_constant_ratio'))
        e_tex = _rational_tex(top, bottom)
        if form == 'quad':
            record('m67_lim_infinity', form=form, end=end, a=a, b=b, c=c, d=d, e=e)
        else:
            record('m67_lim_infinity', form=form, end=end, a=a, b=b, c=c, d=d)
    else:
        end = '-oo'
        form = random.choice(('higher', 'poly'))
        if form == 'higher':
            a, c = random.choice([v for v in range(-5, 6) if v]), random.choice((1, 2, 3, -1, -2))
            b, d = random.randint(1, 9), random.choice((1, 2, 3, -4))
            top, bottom = a * X ** 2 + b, c * X + d
            e_tex = _rational_tex(top, bottom)
            sign = (1 if a * c > 0 else -1) * -1
            s = (rf"The top degree (2) is one more than the bottom degree (1): the limit is infinite. Its sign is the sign of "
                 rf"\(\dfrac{{{_lin(a, 0)}^2}}{{{_lin(c, 0)}}} = {tex(sp.Rational(a, c) * X)}\) as \(x\to-\infty\), so the limit is \({_inf_tex(sign)}\).")
            record('m67_lim_infinity', form=form, end=end, a=a, b=b, c=c, d=d)
        else:
            a, n = random.choice((1, 2, 3, 4)), random.choice((3, 5))
            b, m = random.choice((-1, -2, -3, 2, 3)), n - 1
            top, bottom = b * X ** m - a * X ** n, sp.Integer(1)
            e_tex = _poly_tex(top)
            sign = (-a) * (-1) ** n
            sign = 1 if sign > 0 else -1
            s = (rf"Take out \(x^{{{n}}}\): \({e_tex} = x^{{{n}}}\left({_frac_over(b, 'x')}-{a}\right)\). The bracket tends to "
                 rf"\({-a}\), and \(x^{{{n}}}\to-\infty\) (an odd power), so the limit is \({_inf_tex(sign)}\).")
            record('m67_lim_infinity', form=form, end=end, a=a, b=b, n=n)
        value = ('inf', sign)
        slips.append((_inf_key(-sign), 'k67.limit_sign_minus_inf'))
    q = rf"Find \({_lim(end)}{_wrap(e_tex)}\)."
    hint = ('Take out the highest power of x: it decides the limit.' if r'\dfrac' not in q else
            'Compare the highest powers of x on the top and on the bottom.')
    return practice(q, s, hint, 1, _lim_key(value),
                    atype='limit', fmt='a number, +oo or -oo', answer_slips=_slips(*slips))


def _frac_over(k, var):
    return rf"\dfrac{{{k}}}{{{var}}}" if k > 0 else rf"-\dfrac{{{-k}}}{{{var}}}"


@practice_kind('K75')
def lim_zero_over_zero(tier):
    slips = []
    if tier in (F_, I_):
        while True:
            r, s_, t = random.randint(-6, 6), random.randint(-6, 6), random.randint(-6, 6)
            if len({r, s_, t}) == 3:
                break
        if tier == F_:
            top, bottom = (X - r) * (X - s_), X - r
            value = F(r - s_)
            work = rf"\({_poly_tex(top)} = ({_lin(1, -r)})({_lin(1, -s_)})\), so the fraction is \({_lin(1, -s_)}\) for \(x\neq {r}\)"
            record('m67_zero_over_zero', form='one', r=r, s=s_, derived=('r', 's'))
        else:
            top, bottom = (X - r) * (X - s_), (X - r) * (X - t)
            value = F(r - s_, r - t)
            work = (rf"\(\dfrac{{({_lin(1, -r)})({_lin(1, -s_)})}}{{({_lin(1, -r)})({_lin(1, -t)})}} = "
                    rf"\dfrac{{{_lin(1, -s_)}}}{{{_lin(1, -t)}}}\) for \(x\neq {r}\)")
            record('m67_zero_over_zero', form='two', r=r, s=s_, t=t, derived=('r', 's', 't'))
        e_tex, point = _rational_tex(top, bottom), r
        s = (rf"Putting \(x = {r}\) in gives \(\dfrac{{0}}{{0}}\). Factorise and cancel: {work}. Put \(x = {r}\) in again: "
             rf"the limit is \({frac_tex(value)}\).")
        slips.append(('1', 'k67.zero_over_zero_one'))
    else:
        form = random.choice(('conj', 'slope'))
        if form == 'conj':
            m = random.choice((2, 3, 4, 5))
            point = random.randint(-3, 5)
            c = m * m - point
            e_tex = rf"\dfrac{{\sqrt{{x{c:+d}}}-{m}}}{{{'x' if point == 0 else _lin(1, -point)}}}"
            value = F(1, 2 * m)
            s = (rf"Putting \(x = {point}\) in gives \(\dfrac{{0}}{{0}}\). Multiply the top and the bottom by the conjugate "
                 rf"\(\sqrt{{x{c:+d}}}+{m}\): the top becomes \(x{c:+d}-{m * m} = {'x' if point == 0 else _lin(1, -point)}\), "
                 rf"which cancels. The limit is \(\dfrac{{1}}{{\sqrt{{{point + c}}}+{m}}} = {frac_tex(value)}\).")
            slips.append((frac_key(F(1, m)), 'k67.conjugate_forgot_2'))
            record('m67_zero_over_zero', form='conj', m=m, a=point, c=c)
        else:
            k = random.choice((2, 3, 4, 5, -2, -3))
            point = 0
            e_tex = rf"\dfrac{{e^{{{_lin(k, 0)}}}-1}}{{x}}"
            value = F(k)
            s = (rf"It is \(\dfrac{{f(x)-f(0)}}{{x-0}}\) with \(f(x) = e^{{{_lin(k, 0)}}}\), so the limit is "
                 rf"\(f^{{\prime}}(0) = {k}e^0 = {k}\).")
            slips.append(('1', 'k67.chain_forgot_inner'))
            record('m67_zero_over_zero', form='slope', k=k)
    q = rf"Find \({_lim(point)}{e_tex}\)."
    return practice(q, s, 'Put the number in first: 0/0 means rewrite (factorise, use the conjugate, or a derivative).', 1,
                    frac_key(value), atype='fraction', fmt='e.g. 2/3', answer_slips=_slips(*slips))


@practice_kind('K76')
def lim_growth(tier):
    a, n = random.choice((1, 2, 3, 5, -2, -3)), random.choice((1, 2, 3, 4))
    a_tex = '' if a == 1 else ('-' if a == -1 else str(a))
    xn = 'x' if n == 1 else f'x^{{{n}}}'
    a_abs = '' if abs(a) == 1 else str(abs(a))
    if tier == I_:
        form = random.choice(('xn_exp_neg', 'exp_over_xn', 'ln_over_xn', 'xn_ln'))
    else:
        form = random.choice(('x_minus_ln', 'exp_minus_xn', 'xn_exp_left'))
    if form == 'xn_exp_neg':
        e_tex, point, value = rf"{a_tex}{xn}e^{{-x}}", '+oo', F(0)
        why = rf"\(e^x\) grows faster than \({xn}\), so \({xn}e^{{-x}} = \dfrac{{{xn}}}{{e^x}}\to 0\)"
        slip = _inf_key(a)
    elif form == 'exp_over_xn':
        e_tex, point, value = rf"\dfrac{{{a_tex}e^x}}{{{xn}}}", '+oo', ('inf', 1 if a > 0 else -1)
        why = rf"\(e^x\) grows faster than \({xn}\), so \(\dfrac{{e^x}}{{{xn}}}\to+\infty\); multiply by \({a}\)"
        slip = '0'
    elif form == 'ln_over_xn':
        e_tex, point, value = rf"\dfrac{{{a_tex}\ln x}}{{{xn}}}", '+oo', F(0)
        why = rf"\({xn}\) grows faster than \(\ln x\), so \(\dfrac{{\ln x}}{{{xn}}}\to 0\)"
        slip = _inf_key(a)
    elif form == 'xn_ln':
        e_tex, point, value = rf"{a_tex}{xn}\ln x", '0+', F(0)
        why = rf"as \(x\to 0^{{+}}\), \({xn}\) tends to 0 faster than \(\ln x\) tends to \(-\infty\): \({xn}\ln x\to 0\)"
        slip = _inf_key(-a)
    elif form == 'x_minus_ln':
        a = abs(a)
        e_tex, point, value = rf"x-{a_abs}\ln x", '+oo', ('inf', 1)
        why = (rf"take out \(x\), which grows faster: \(x-{a_abs}\ln x = x\left(1-\dfrac{{{a_abs}\ln x}}{{x}}\right)\); "
               r"the bracket tends to 1")
        slip = '0'
    elif form == 'exp_minus_xn':
        a = abs(a)
        e_tex, point, value = rf"e^x-{a_abs}{xn}", '+oo', ('inf', 1)
        why = (rf"take out \(e^x\), which grows faster: \(e^x\left(1-\dfrac{{{a_abs}{xn}}}{{e^x}}\right)\); the bracket tends "
               r"to 1")
        slip = '-oo'
    else:
        e_tex, point, value = rf"{a_tex}{xn}e^x", '-oo', F(0)
        why = (rf"put \(X = -x\to+\infty\): \({xn}e^x = {'' if n % 2 == 0 else '-'}\dfrac{{X^{{{n}}}}}{{e^X}}\to 0\), "
               rf"because \(e^X\) grows faster than \(X^{{{n}}}\)")
        slip = _inf_key(a * (-1) ** n)
    side = '+' if point == '0+' else ''
    q = rf"Find \({_lim('0' if point == '0+' else point, side)}{_wrap(e_tex)}\)."
    s = f"Compared growth: {why}. The limit is \\({_lim_tex(value)}\\)."
    if form == 'x_minus_ln':
        record('m67_lim_growth', form=form, a=a)
    else:
        record('m67_lim_growth', form=form, a=a, n=n)
    note = 'k67.inf_minus_inf_zero' if form in ('x_minus_ln',) else 'k67.growth_power_wins'
    return practice(q, s, 'eˣ grows faster than any power of x, and any power of x grows faster than ln x.', 1,
                    _lim_key(value), atype='limit', fmt='a number, +oo or -oo', answer_slips=_slips((slip, note)))


@practice_kind('K77')
def lim_conjugate(tier):
    while True:
        a = random.choice([v for v in range(-8, 9) if v])
        b = random.randint(0, 9)
        c = random.choice((0, 0, 1, -1, 2, -3))
        if a != 2 * c:
            break
    inner = 'x^2' + (f'{a:+d}x' if abs(a) != 1 else ('+x' if a > 0 else '-x')) + (f'{b:+d}' if b else '')
    rest = 'x' if c == 0 else rf"({_lin(1, c)})"
    value = F(a, 2) - c
    q = rf"Find \({_lim('+oo')}\left(\sqrt{{{inner}}}-{rest}\right)\)."
    s = (rf"This is \(\infty-\infty\). Multiply and divide by the conjugate \(\sqrt{{{inner}}}+{rest}\): the top becomes "
         rf"\(({inner})-{rest}^2\), of degree 1, and the bottom behaves like \(2x\). The limit is "
         rf"\(\dfrac{{{a}{'' if c == 0 else f'{-2 * c:+d}'}}}{{2}} = {frac_tex(value)}\).")
    record('m67_lim_conjugate', a=a, b=b, c=c)
    return practice(q, s, 'Multiply and divide by the conjugate (the same expression with + instead of −).', 1,
                    frac_key(value), atype='fraction', fmt='e.g. 5/2',
                    answer_slips=_slips(('0', 'k67.inf_minus_inf_zero'), (frac_key(a - 2 * c), 'k67.conjugate_forgot_2')))


# =====================================================================================================================
# 5p_asymptotes
# =====================================================================================================================

@practice_kind('K80')
def as_vertical_limit(tier):
    while True:
        a, b, c = random.choice((1, 2, 3, -1, -2, 4)), random.randint(-8, 8), random.randint(-5, 6)
        if a * c + b:
            break
    side = random.choice((1, -1))
    top = a * c + b
    form = 'over_lin' if tier == F_ else random.choice(('over_rev', 'over_square'))
    if form == 'over_lin':
        bottom_tex, bottom_sign = _lin(1, -c) if c else 'x', side
    elif form == 'over_rev':
        bottom_tex, bottom_sign = (f'{c}-x' if c else '-x'), -side
    else:
        bottom_tex, bottom_sign = (rf"({_lin(1, -c)})^2" if c else 'x^2'), 1
    sign = (1 if top > 0 else -1) * bottom_sign
    q = (rf"\(f(x) = \dfrac{{{_lin(a, b)}}}{{{bottom_tex}}}\). Find "
         rf"\(\displaystyle\lim_{{x\to {c}^{{{'+' if side > 0 else '-'}}}}}f(x)\).")
    where = 'right' if side > 0 else 'left'
    s = (rf"Step 1: at \(x = {c}\) the top is \({top}\). Step 2: just to the {where} of \({c}\), the bottom \({bottom_tex}\) is "
         rf"{'positive' if bottom_sign > 0 else 'negative'}, so it tends to \({_side_tex(bottom_sign)}\). Step 3: "
         rf"\(\dfrac{{{top}}}{{{_side_tex(bottom_sign)}}} = {_inf_tex(sign)}\).")
    record('m67_vertical_limit', form=form, a=a, b=b, c=c, side=side)
    note = 'k67.limit_square_sign' if form == 'over_square' else 'k67.limit_side'
    return practice(q, s, 'Find the value of the top, then the sign of the bottom on that side.', 1, _inf_key(sign),
                    atype='limit', fmt='+oo or -oo', answer_slips=_slips((_inf_key(-sign), note)))


@practice_kind('K82')
def as_horizontal(tier):
    end = random.choice(('+oo', '-oo'))
    slips = []
    if tier == F_:
        while True:
            a, c = random.choice([v for v in range(-6, 7) if v]), random.choice((1, 2, 3, 4, -2))
            b, d = random.randint(-9, 9), random.choice([v for v in range(-6, 7) if v])
            if a * d != b * c:
                break
        e_tex, value = rf"\dfrac{{{_lin(a, b)}}}{{{_lin(c, d)}}}", F(a, c)
        s = rf"Equal degrees: \(y = \) the ratio of the leading coefficients, \({_ratio_tex(a, c)}\)."
        slips.append((frac_key(F(b, d)), 'k67.asymptote_constant_ratio'))
        record('m67_horizontal', form='lin', a=a, b=b, c=c, d=d)
        end_text = ''
    elif tier == I_:
        a, c = random.choice([v for v in range(-6, 7) if v]), random.choice((1, 2, 3, 4, -2))
        b, d = random.randint(-9, 9), random.choice((1, 2, 3, 5, -3))
        form = random.choice(('quad', 'lower'))
        if form == 'quad':
            e = random.choice((1, 2, -3, 4, 7))
            e_tex, value = _rational_tex(a * X ** 2 + b * X + e, c * X ** 2 + d), F(a, c)
            s = rf"Equal degrees: \(y = \) the ratio of the leading coefficients, \({_ratio_tex(a, c)}\)."
            slips.append((frac_key(F(e, d)), 'k67.asymptote_constant_ratio'))
            record('m67_horizontal', form=form, a=a, b=b, c=c, d=d, e=e)
        else:
            e_tex, value = _rational_tex(a * X + b, c * X ** 2 + d), F(0)
            s = r"The top degree (1) is less than the bottom degree (2), so the horizontal asymptote is \(y = 0\)."
            slips.append((frac_key(F(a, c)), 'k67.limit_degree_ratio'))
            record('m67_horizontal', form=form, a=a, b=b, c=c, d=d)
        end_text = ''
    else:
        a, b, c = random.choice((1, 2, 3, -2, 5)), random.choice((1, 2, -3, 4, 6)), random.choice((1, 2, 3, 4))
        if a * c == b:
            b += 1
        e_tex = rf"\dfrac{{{'' if a == 1 else a}e^x{b:+d}}}{{e^x+{c}}}"
        if end == '-oo':
            value = F(b, c)
            s = rf"As \(x\to-\infty\), \(e^x\to 0\), so \(f(x)\to {_ratio_tex(b, c)}\)."
            slips.append((frac_key(F(a)), 'k67.asymptote_wrong_end'))
        else:
            value = F(a)
            s = (rf"As \(x\to+\infty\), divide the top and the bottom by \(e^x\): "
                 rf"\(\dfrac{{{a}{'+' if b > 0 else '-'}{abs(b) if abs(b) != 1 else ''}e^{{-x}}}}"
                 rf"{{1+{c if c != 1 else ''}e^{{-x}}}}\to {a}\).")
            slips.append((frac_key(F(b, c)), 'k67.asymptote_wrong_end'))
        record('m67_horizontal', form='exp', end=end, a=a, b=b, c=c)
        end_text = rf" as \(x\to{_inf_tex(1 if end == '+oo' else -1)}\)"
    q = rf"Find the horizontal asymptote \(y = L\) of the graph of \(f(x) = {e_tex}\){end_text}. Give \(L\)."
    return practice(q, s, 'Compare the highest powers (or the terms that grow fastest) on the top and on the bottom.', 1,
                    frac_key(value), atype='fraction', fmt='e.g. 3/2', answer_slips=_slips(*slips))


@practice_kind('K84')
def as_oblique_division(tier):
    while True:
        a = 1 if tier == F_ else random.choice((2, 3, -2, 4))
        e = random.choice((2, 3)) if tier == D_ else 1
        b, c, d = random.randint(-6, 6), random.randint(-9, 9), random.choice([v for v in range(-5, 6) if v])
        top, bottom = a * X ** 2 + b * X + c, e * X + d
        quo, rem = sp.div(sp.Poly(top, X), sp.Poly(bottom, X))
        if rem.as_expr() != 0 and quo.as_expr().coeff(X, 0) != 0:
            break
    line = quo.as_expr()
    q = (rf"Find the oblique asymptote of the graph of \(f(x) = {_rational_tex(top, bottom)}\). "
         rf"Give it in the form \(y = ax+b\).")
    r_ = rem.as_expr()
    r_term = (rf"+{tex(r_)}" if r_ > 0 else tex(r_))
    r_abs = F(int(sp.Abs(r_).p), int(sp.Abs(r_).q))
    over = _poly_tex(bottom) if r_abs.denominator == 1 else rf"{r_abs.denominator}({_poly_tex(bottom)})"
    r_frac = rf"{'+' if r_ > 0 else '-'}\dfrac{{{r_abs.numerator}}}{{{over}}}"
    s = (rf"Divide the top by the bottom: \({_poly_tex(top)} = ({_poly_tex(bottom)})\left({tex(line)}\right){r_term}\). "
         rf"So \(f(x) = {tex(line)}{r_frac}\), and the last term tends to 0: the oblique asymptote is \(y = {tex(line)}\).")
    record('m67_oblique_division', a=a, b=b, c=c, d=d, e=e)
    slip = sp.expand((a * X ** 2 + b * X) / (e * X))
    return practice(q, s, 'Divide the top by the whole bottom; the line is the quotient.', 1, key(line),
                    atype='expression', fmt='e.g. y = 2x − 5', answer_slips=_slips((key(slip), 'k67.oblique_no_division')))


@practice_kind('K85')
def as_oblique_limits(tier):
    a, b, c = random.choice((1, 2, 3, -1, -2)), random.choice([v for v in range(-6, 7) if v]), random.choice((1, 2, 3, -1, -4))
    if tier == I_:
        form = random.choice(('frac_x', 'exp_decay'))
    else:
        form = random.choice(('ln_over_x', 'exp_left', 'sqrt'))
    end = '-oo' if form == 'exp_left' else '+oo'
    coef = '' if abs(c) == 1 else str(abs(c))
    sign = '+' if c > 0 else '-'
    if form == 'sqrt':
        k = random.choice((1, 2, 3, -1, -2))
        r = random.choice([v for v in (1, 2, 3, 5) if v != k * k])      # r = k² makes f(x) = |x + k|, the asymptote itself
        f_tex = rf"\sqrt{{x^2{2 * k:+d}x+{r}}}"
        m, p = 1, k
        s = (rf"Step 1: \(\dfrac{{f(x)}}{{x}} = \sqrt{{1{'+' if k > 0 else ''}{_frac_over(2 * k, 'x')}+{_frac_over(r, 'x^2')}}}"
             rf"\to 1\), so \(a = 1\). "
             rf"Step 2: with the conjugate, \(f(x)-x = \dfrac{{{_lin(2 * k, r)}}}{{\sqrt{{x^2{2 * k:+d}x+{r}}}+x}}"
             rf"\to\dfrac{{{2 * k}}}{{2}} = {k}\), so \(b = {k}\). The asymptote is \(y = {tex(X + k)}\).")
        record('m67_oblique_limits', form=form, k=k, r=r, derived=('k',))
    else:
        if form == 'frac_x':
            f_tex = _rational_tex(a * X ** 2 + b * X + c, X)
            extra = rf"\dfrac{{{abs(c)}}}{{x}}"
        elif form == 'exp_decay':
            extra = rf"{coef}e^{{-x}}"
            f_tex = _lin(a, b) + sign + extra
        elif form == 'ln_over_x':
            extra = rf"\dfrac{{{coef}\ln x}}{{x}}"
            f_tex = _lin(a, b) + sign + extra
        else:
            extra = rf"{coef}e^{{x}}"
            f_tex = _lin(a, b) + sign + extra
        m, p = a, b
        minus_mx = rf"-{_lin(m, 0)}" if m > 0 else rf"+{_lin(-m, 0)}"
        s = (rf"Step 1: \(a = \lim\dfrac{{f(x)}}{{x}} = {m}\). Step 2: \(b = \lim\big(f(x){minus_mx}\big) = {p}\), "
             rf"because \({'-' if c < 0 else ''}{extra}\to 0\). The asymptote is \(y = {tex(m * X + p)}\).")
        record('m67_oblique_limits', form=form, a=a, b=b, c=c)
    line = m * X + p
    q = (rf"Find the oblique asymptote of the graph of \(f(x) = {f_tex}\) as \(x\to{_inf_tex(1 if end == '+oo' else -1)}\). "
         rf"Give it in the form \(y = ax+b\).")
    return practice(q, s, 'a is the limit of f(x)/x; b is the limit of f(x) − ax.', 1, key(line), atype='expression',
                    fmt='e.g. y = 2x + 1', answer_slips=_slips((key(m * X), 'k67.oblique_m_only')))


def _asym_text(items):
    """Asymptotes as option text: \\(x = 2\\), \\(y = x+3\\)."""
    out = []
    for kind_, v in items:
        out.append(rf"\(x = {v}\)" if kind_ == 'x' else rf"\(y = {tex(v)}\)")
    return ', '.join(out)


@mcq_kind('K86')
def as_all(tier):
    forms = ('oblique', 'two_va') if tier == I_ else ('hole',)      # difficult: a factor that cancels hides an asymptote
    form = random.choice(forms)
    notes = {}
    if form == 'hole':
        while True:
            h, u, v = random.randint(-5, 5), random.randint(-5, 5), random.choice([w for w in range(-5, 6) if w])
            if len({h, v}) == 2 and u != -v and u != -h and h != -v:
                break
        top, bottom = sp.expand((X - h) * (X + u)), sp.expand((X - h) * (X - v))
        right = [('x', v), ('y', sp.Integer(1))]
        wrong = {_asym_text([('x', h), ('x', v), ('y', sp.Integer(1))] if h < v else
                            [('x', v), ('x', h), ('y', sp.Integer(1))]): 'k67.asymptote_hole_kept',
                 _asym_text([('x', -v), ('y', sp.Integer(1))]): 'k67.asymptote_sign',
                 _asym_text([('x', v), ('y', sp.Integer(0))]): 'k67.asymptote_equal_degrees'}
        fh = 'x' if h == 0 else rf"({_lin(1, -h)})"
        fu = 'x' if u == 0 else rf"({_lin(1, u)})"
        s = (rf"The bottom is \({fh}({_lin(1, -v)})\) and the top is \({fh}{fu}\): the factor \({fh}\) cancels, so "
             rf"\(x = {h}\) gives a hole, not an asymptote. The vertical asymptote is \(x = {v}\), and equal degrees give "
             rf"\(y = 1\).")
        record('m67_asymptotes_all', form=form, h=h, u=u, v=v, derived=('h', 'u', 'v'))
    elif form == 'oblique':
        while True:
            c, b, e = random.choice([w for w in range(-5, 6) if w]), random.randint(-4, 4), random.randint(-6, 6)
            if c * c + b * c + e != 0:
                break
        top, bottom = X ** 2 + b * X + e, X - c
        line = X + b + c
        right = [('x', c), ('y', line)]
        wrong = {_asym_text([('x', c)]): 'k67.asymptote_oblique_missed',
                 _asym_text([('x', c), ('y', sp.Integer(1))]): 'k67.asymptote_horizontal_for_oblique',
                 _asym_text([('x', -c), ('y', line)]): 'k67.asymptote_sign'}
        s = (rf"The bottom is 0 at \(x = {c}\) and the top is \({c * c + b * c + e}\) there: vertical asymptote \(x = {c}\). "
             rf"The top degree is one more than the bottom degree, so divide: \(f(x) = {tex(line)}+"
             rf"\dfrac{{{c * c + b * c + e}}}{{{_lin(1, -c)}}}\), and the oblique asymptote is \(y = {tex(line)}\).")
        s = s.replace('+\\dfrac{-', '-\\dfrac{')
        record('m67_asymptotes_all', form=form, b=b, c=c, e=e)
    else:
        while True:
            p_, q_ = sorted(random.sample([w for w in range(-5, 6) if w], 2))
            a, b = random.choice((1, 2, 3, -2)), random.randint(-6, 6)
            if a * p_ + b and a * q_ + b and p_ != -q_:
                break
        top, bottom = a * X + b, sp.expand((X - p_) * (X - q_))
        right = [('x', p_), ('x', q_), ('y', sp.Integer(0))]
        wrong = {_asym_text([('x', p_), ('x', q_), ('y', sp.Integer(a))]): 'k67.limit_degree_ratio',
                 _asym_text([('x', -q_), ('x', -p_), ('y', sp.Integer(0))]): 'k67.asymptote_sign',
                 _asym_text([('x', p_), ('y', sp.Integer(0))]): 'k67.asymptote_one_missed'}
        s = (rf"The bottom is \(({_lin(1, -p_)})({_lin(1, -q_)})\), 0 at \(x = {p_}\) and \(x = {q_}\), where the top is "
             rf"not 0: two vertical asymptotes. The top degree is less than the bottom degree, so \(y = 0\).")
        record('m67_asymptotes_all', form=form, a=a, b=b, p=p_, q=q_, derived=('p', 'q'))
    texts = [_asym_text(right)] + [t for t in wrong if t != _asym_text(right)]
    texts = list(dict.fromkeys(texts))[:4]
    random.shuffle(texts)
    o, letter = _fixed_options(texts, _asym_text(right), wrong)
    q = rf"Which list gives all the asymptotes of the graph of \(f(x) = {_rational_tex(top, bottom)}\)?"
    s = s + rf" Answer: <strong>{letter}</strong>"
    return q, s, 'Vertical: where the bottom is 0 and the top is not. Then compare the degrees at ±∞.', 1, o, letter


# =====================================================================================================================
# 5p_function_study
# =====================================================================================================================

def _cubic_rs(lead=1, spread=(1, 6)):
    """A cubic lead·(x³ − 3(r+s)/2·x² + 3rs·x) + c with f′ = 3·lead·(x − r)(x − s), r < s, r + s even."""
    while True:
        r = random.randint(-4, 3)
        s_ = r + random.choice([v for v in range(spread[0], spread[1] + 1) if v % 2 == 0])
        c = random.randint(-6, 6)
        f = lead * (X ** 3 - sp.Rational(3 * (r + s_), 2) * X ** 2 + 3 * r * s_ * X) + c
        if all(v.is_integer for v in sp.Poly(f, X).all_coeffs()):
            return f, r, s_, c


def _fac(v):
    """The factor x − v in TeX: x alone when v = 0, else in brackets."""
    return 'x' if v == 0 else rf"({_lin(1, -v)})"


def _coeffs(f):
    """The coefficients of a polynomial from x³ down, as ints (for the record)."""
    cs = [int(v) for v in sp.Poly(f, X).all_coeffs()]
    return dict(zip(('p3', 'p2', 'p1', 'p0')[-len(cs):], cs))


@practice_kind('K87')
def fs_derivative(tier):
    a, b, c = random.choice((1, 2, 3, -1, 4)), random.choice([v for v in range(-6, 7) if v]), random.choice((1, 2, 3, -2, -4))
    slips = []
    if tier == F_:
        if a * c == b:
            b += 1
        form, f_key = 'quotient', f'({a}*x{b:+d})/(x{c:+d})'
        f_tex = rf"\dfrac{{{_lin(a, b)}}}{{{_lin(1, c)}}}"
        rule = r"the quotient rule \(\left(\dfrac{u}{v}\right)^{\prime} = \dfrac{u^{\prime}v-uv^{\prime}}{v^2}\)"
        wrong = sp.together((a * (X + c) + (a * X + b)) / (X + c) ** 2)
        slips.append((key(wrong), 'k67.quotient_rule_sign'))
    elif tier == I_:
        form = random.choice(('x2_ln', 'quad_exp'))
        if form == 'x2_ln':
            f_key, f_tex = (f'{a}*x^2*ln(x)', rf"{'' if a == 1 else ('-' if a == -1 else a)}x^2\ln x")
            u, v = a * X ** 2, sp.log(X)
        else:
            f_key, f_tex = f'(x^2{b:+d})*e^x', rf"(x^2{b:+d})e^x"
            u, v = X ** 2 + b, sp.exp(X)
        rule = r"the product rule \((uv)^{\prime} = u^{\prime}v+uv^{\prime}\)"
        slips.append((key(sp.simplify(u.diff(X) * v.diff(X))), 'k67.product_rule_one_term'))
    else:
        form = random.choice(('exp_over_lin', 'ln_over_x2'))
        if form == 'exp_over_lin':
            f_key, f_tex = f'e^x/(x{c:+d})', rf"\dfrac{{e^x}}{{{_lin(1, c)}}}"
            wrong = sp.together((sp.exp(X) * (X + c) + sp.exp(X)) / (X + c) ** 2)
        else:
            f_key, f_tex = 'ln(x)/x^2', r"\dfrac{\ln x}{x^2}"
            wrong = sp.together((X + 2 * X * sp.log(X)) / X ** 4)
        rule = r"the quotient rule \(\left(\dfrac{u}{v}\right)^{\prime} = \dfrac{u^{\prime}v-uv^{\prime}}{v^2}\)"
        slips.append((key(sp.simplify(wrong)), 'k67.quotient_rule_sign'))
    f = fx(f_key)
    d = sp.factor(sp.simplify(f.diff(X))) if form in ('x2_ln', 'quad_exp') else sp.simplify(f.diff(X))
    q = rf"Differentiate \(f(x) = {f_tex}\), and simplify."
    s = rf"Use {rule}: \(f^{{\prime}}(x) = {tex(sp.factor(d))}\)."
    record('m67_fs_derivative', fn=f_key)
    return practice(q, s, 'Product rule for uv, quotient rule for u/v; then simplify and factorise.', 1, key(d),
                    atype='expression', fmt='e.g. (x + 2)e^x', answer_slips=_slips(*slips))


@practice_kind('K89')
def fs_increasing(tier):
    Iv = sp.Interval
    if tier == F_:
        f, r, s_, c = _cubic_rs()
        f_tex, want = _poly_tex(f), 'decreases'
        up, down = sp.Union(Iv(-OO, r, True, False), Iv(s_, OO, False, True)), Iv(r, s_)
        work = (rf"\(f^{{\prime}}(x) = {_poly_tex(f.diff(X))} = 3{_fac(r)}{_fac(s_)}\), negative between its roots "
                rf"\({r}\) and \({s_}\)")
        record('m67_fs_monotone', form='cubic', want=want, **_coeffs(f))
    elif tier == I_:
        form = random.choice(('lin_exp', 'x_minus_kln'))
        want = random.choice(('increases', 'decreases'))
        if form == 'lin_exp':
            b, sgn = random.choice([v for v in range(-5, 6) if v]), random.choice((1, -1))
            e_tex = 'e^{x}' if sgn > 0 else 'e^{-x}'
            f_tex = rf"({_lin(1, b)}){e_tex}"
            turn = -b - sgn                                  # f′(x) = (1 + sgn(x + b))e^{sgn x} is 0 there
            up = Iv(turn, OO, False, True) if sgn > 0 else Iv(-OO, turn, True, False)
            down = Iv(-OO, turn, True, False) if sgn > 0 else Iv(turn, OO, False, True)
            factor = _lin(sgn, sgn * b + 1)
            work = (rf"\(f^{{\prime}}(x) = ({factor}){e_tex}\), and \({e_tex}>0\): the sign is the sign of \({factor}\), "
                    rf"which is 0 at \(x = {turn}\)")
            record('m67_fs_monotone', form=form, want=want, b=b, sgn=sgn)
        else:
            k = random.choice((2, 3, 4, 5))
            f_tex = rf"x-{k}\ln x"
            up, down = Iv(k, OO, False, True), Iv(0, k, True, False)
            work = rf"For \(x>0\), \(f^{{\prime}}(x) = 1-\dfrac{{{k}}}{{x}} = \dfrac{{x-{k}}}{{x}}\), which is 0 at \(x = {k}\)"
            record('m67_fs_monotone', form=form, want=want, k=k)
    else:
        form = random.choice(('x2_exp', 'x_ln', 'ln_over_x'))
        want = random.choice(('increases', 'decreases'))
        if form == 'x2_exp':
            f_tex, want = r"x^2e^x", 'decreases'
            up, down = sp.Union(Iv(-OO, -2, True, False), Iv(0, OO, False, True)), Iv(-2, 0)
            work = r"\(f^{\prime}(x) = (x^2+2x)e^x = x(x+2)e^x\), negative between \(-2\) and \(0\)"
        elif form == 'x_ln':
            f_tex = r"x\ln x"
            up, down = Iv(sp.exp(-1), OO, False, True), Iv(0, sp.exp(-1), True, False)
            work = r"For \(x>0\), \(f^{\prime}(x) = \ln x+1\), which is 0 at \(x = e^{-1}\)"
        else:
            f_tex = r"\dfrac{\ln x}{x}"
            up, down = Iv(0, sp.E, True, False), Iv(sp.E, OO, False, True)
            work = r"For \(x>0\), \(f^{\prime}(x) = \dfrac{1-\ln x}{x^2}\), which is 0 at \(x = e\)"
        record('m67_fs_monotone', form=form, want=want)
    ans, other = (up, down) if want == 'increases' else (down, up)
    q = (rf"On which interval does \(f(x) = {f_tex}\) {want[:-1]}? Use closed brackets at the values where "
         rf"\(f^{{\prime}}(x) = 0\).")
    s = rf"{work}. So \(f\) {want} on \({set_tex(ans)}\)."
    return practice(q, s, "Find f′(x), factorise it, and make its sign table.", 1, set_key(ans), atype='interval',
                    fmt='e.g. [−1, 3]', answer_slips=_slips((set_key(other), 'k67.sign_reversed')))


@practice_kind('K90')
def fs_local_extremum(tier):
    slips = []
    if tier == D_:
        # a parameter fixed by the position of the extremum: f′(x₀) = 0 first, then check the sign change
        while True:
            x0, c, d = random.choice((1, 2, -1, 3)), random.choice((9, 12, 15, 24, 3, -9)), random.randint(-5, 5)
            k = F(-(3 * x0 * x0 + c), 2 * x0)
            other = F(-(2 * k), 3) - x0                   # f′ = 3x² + 2kx + c has roots x₀ and this
            if k.denominator == 1 and other != x0:
                break
        k = int(k)
        kind = 'maximum' if x0 < other else 'minimum'     # f′ = 3(x − x₀)(x − other): + then − at the smaller root
        q = (rf"\(f(x) = x^3+kx^2{c:+d}x{d:+d}\) has a local {kind} at \(x = {x0}\). Find \(k\).").replace('+0x', '').replace('+0', '')
        s = (rf"\(f^{{\prime}}(x) = 3x^2+2kx{c:+d}\), and \(f^{{\prime}}({x0}) = 0\): \({3 * x0 * x0}{2 * x0:+d}k{c:+d} = 0\), so "
             rf"\(k = {k}\). Check: \(f^{{\prime}}(x) = 3x^2{2 * k:+d}x{c:+d}\) is 0 at \(x = {x0}\) and \(x = {frac_tex(other)}\), "
             rf"so \(x = {x0}\) is the local {kind}.")
        record('m67_fs_extremum_k', x0=x0, c=c, d=d, kind=kind)
        return practice(q, s, "A local extremum at x₀ means f′(x₀) = 0: solve for k, then check the sign change.", 1, str(k),
                        atype='number', answer_slips=_slips((str(-k), 'k67.extremum_k_sign')))
    if tier == F_:
        lead = 1
        f, r, s_, c = _cubic_rs(lead)
        want = 'maximum'
        at_max = r if lead > 0 else s_                 # signs + 0 − at the maximum
        at = at_max if want == 'maximum' else (s_ if lead > 0 else r)
        other = s_ if at == r else r
        value = f.subs(X, at)
        q = rf"Find the local {want} value of \(f(x) = {_poly_tex(f)}\)."
        s = (rf"\(f^{{\prime}}(x) = {_poly_tex(f.diff(X))} = {3 * lead}{_fac(r)}{_fac(s_)}\). The signs of \(f^{{\prime}}\) change "
             rf"from {'+ to −' if want == 'maximum' else '− to +'} at \(x = {at}\), so the local {want} is "
             rf"\(f({at}) = {value}\).")
        slips += [(str(f.subs(X, other)), 'k67.extremum_max_min'), (str(at), 'k67.extremum_x_not_value')]
        record('m67_fs_extremum', want=want, **_coeffs(f))
        ans = str(value)
        atype = 'number'
    else:
        # the product rule first: (x + b)e^{ax}
        a, b = random.choice((2, 3, 4, -2, -3, -1, 1)), random.choice([v for v in range(-5, 6) if v])
        f_tex = rf"({_lin(1, b)})e^{{{_lin(a, 0)}}}"
        at = F(-1, a) - b
        q = rf"Find the \(x\)-coordinate of the local extremum of \(f(x) = {f_tex}\)."
        coef = '+' if a == 1 else ('-' if a == -1 else '+' + par(a))
        s = (chain(r"f^{\prime}(x)", rf"e^{{{_lin(a, 0)}}}{coef}({_lin(1, b)})e^{{{_lin(a, 0)}}}",
                   rf"({_lin(a, a * b + 1)})e^{{{_lin(a, 0)}}}") + r". The exponential is positive, so \(f^{\prime}(x) = 0\) when "
             rf"\({_lin(a, a * b + 1)} = 0\): \(x = {frac_tex(at)}\), where the sign of \(f^{{\prime}}\) changes.")
        slips.append((str(-b), 'k67.extremum_zero_of_f'))
        record('m67_fs_extremum_x', a=a, b=b)
        ans, atype = frac_key(at), 'fraction'
    return practice(q, s, "Solve f′(x) = 0 and check that the sign of f′ changes there.", 1, ans, atype=atype,
                    answer_slips=_slips(*slips))


@practice_kind('K92')
def fs_inflexion(tier):
    slips = []
    if tier == D_:
        # a parameter fixed by the position of the inflexion: f″(x₀) = 0
        a, x0 = random.choice((1, 2, -1, 3)), random.choice((1, 2, -1, -2, 3))
        c, d = random.randint(-9, 9), random.randint(-6, 6)
        k = -3 * a * x0
        a_tex = '' if a == 1 else ('-' if a == -1 else str(a))
        q = (rf"\(f(x) = {a_tex}x^3+kx^2{c:+d}x{d:+d}\) has a point of inflexion at \(x = {x0}\). Find \(k\).").replace('+0x', '').replace('+0\\)', '\\)')
        s = (rf"\(f^{{\prime\prime}}(x) = {6 * a}x+2k\) (linear, so it changes sign at its zero). \(f^{{\prime\prime}}({x0}) = 0\): "
             rf"\({6 * a * x0}+2k = 0\), so \(k = {k}\).")
        record('m67_fs_inflexion_k', a=a, x0=x0, c=c, d=d)
        return practice(q, s, "At a point of inflexion f″ = 0: write f″, put x₀ in and solve for k.", 1, str(k),
                        atype='fraction',
                        answer_slips=_slips((frac_key(F(-(3 * a * x0 * x0 + c), 2 * x0)), 'k67.inflexion_from_f_prime')))
    if tier == F_:
        while True:
            a = 1
            b = random.choice((-9, -6, -3, 3, 6, 9)) if tier == F_ else random.choice([v for v in range(-8, 9) if v])
            c, d = random.randint(-9, 9), random.randint(-6, 6)
            x0 = F(-b, 3 * a)
            if x0 != 0 and F(-b, 2 * a) != x0:
                break
        f = a * X ** 3 + b * X ** 2 + c * X + d
        q = rf"Find the \(x\)-coordinate of the point of inflexion of \(f(x) = {_poly_tex(f)}\)."
        s = (rf"\(f^{{\prime\prime}}(x) = {_poly_tex(f.diff(X, 2))}\), which is 0 at \(x = {frac_tex(x0)}\) and changes sign "
             rf"there (it is linear).")
        slips.append((frac_key(F(-b, 2 * a)), 'k67.inflexion_vertex'))
        record('m67_fs_inflexion', a=a, b=b, c=c, d=d)
    else:
        # an exponential: f″ needs the product rule twice
        a = random.choice((1, 2, -1, -2, 3))
        x0 = F(-2, a)
        q = rf"Find the \(x\)-coordinate of the point of inflexion of \(f(x) = xe^{{{_lin(a, 0)}}}\)."
        s = (rf"\(f^{{\prime}}(x) = ({_lin(a, 1)})e^{{{_lin(a, 0)}}}\) and \(f^{{\prime\prime}}(x) = "
             rf"({_lin(a * a, 2 * a)})e^{{{_lin(a, 0)}}}\), which is 0 at \(x = {frac_tex(x0)}\) and changes sign there.")
        slips.append((frac_key(F(-1, a)), 'k67.inflexion_from_f_prime'))
        record('m67_fs_inflexion_exp', a=a)
    return practice(q, s, "A point of inflexion is where f″ changes sign.", 1, frac_key(x0), atype='fraction',
                    answer_slips=_slips(*slips))


@practice_kind('K93')
def fs_sign(tier):
    Iv = sp.Interval
    if tier == I_:
        a, sgn = random.choice([v for v in range(-5, 6) if v]), random.choice((1, -1))
        form = random.choice(('a_minus_x', 'x_minus_a'))
        e_tex = 'e^{x}' if sgn > 0 else 'e^{-x}'
        if form == 'a_minus_x':
            f_tex, pos, neg = rf"({a}-x){e_tex}", Iv(-OO, a, True, True), Iv(a, OO, True, True)
            work = rf"\({e_tex}>0\), so the sign is the sign of \({a}-x\), positive for \(x<{a}\)"
        else:
            f_tex, pos, neg = rf"({_lin(1, -a)}){e_tex}", Iv(a, OO, True, True), Iv(-OO, a, True, True)
            work = rf"\({e_tex}>0\), so the sign is the sign of \({_lin(1, -a)}\), positive for \(x>{a}\)"
        record('m67_fs_sign', form=form, a=a, sgn=sgn)
        slip, note = neg, 'k67.sign_reversed'
    else:
        a = random.choice((2, 3, 4, 5, F(1, 2), F(1, 3)))
        a_tex = frac_tex(a)
        if a > 1:
            pos, gap = sp.Union(Iv(0, 1, True, True), Iv(sp.Rational(a), OO, True, True)), (1, a)
        else:
            pos, gap = sp.Union(Iv(0, sp.Rational(a), True, True), Iv(1, OO, True, True)), (a, 1)
        f_tex = rf"\left(x-{a_tex}\right)\ln x"
        work = (rf"For \(x>0\): \(x-{a_tex}\) changes sign at \({a_tex}\) and \(\ln x\) at \(1\). The sign table gives a "
                rf"negative product only between \({frac_tex(gap[0])}\) and \({frac_tex(gap[1])}\)")
        record('m67_fs_sign', form='x_minus_a_ln', a=frac_key(a))
        slip, note = Iv(sp.Rational(a), OO, True, True), 'k67.sign_ln_factor'
    q = rf"Solve \(f(x)>0\) for \(f(x) = {f_tex}\). Write the solution as an interval or a union of intervals."
    s = rf"{work}. So \(f(x)>0\) on \({set_tex(pos)}\)."
    return practice(q, s, "e to any power is positive; ln x is negative on ]0, 1[ and positive on ]1, +∞[.", 1,
                    set_key(pos), atype='interval', fmt='e.g. ]0, 1[ ∪ ]3, +∞[', answer_slips=_slips((set_key(slip), note)))


def _variation_table(xs, fs):
    """A table of variations: xs (4 texts) and the f row (7 cells: value, arrow, value, ...)."""
    cell = 'padding:4px 10px;border:1px solid currentColor;text-align:center;'
    x_cells = [xs[0], '', xs[1], '', xs[2], '', xs[3]]
    rows = [('\\(x\\)', x_cells), ('\\(f(x)\\)', fs)]
    body = ''.join('<tr>' + f'<th style="{cell}font-weight:600;">{h}</th>'
                   + ''.join(f'<td style="{cell}">{c}</td>' for c in cells) + '</tr>' for h, cells in rows)
    return f'<table style="border-collapse:collapse;margin:8px 0;opacity:.95;">{body}</table>'


@practice_kind('K94')
def fs_solutions_count(tier):
    if tier == F_:
        x1, x2 = sorted(random.sample(range(-4, 5), 2))
        m_ = random.randint(-6, 2)
        M = m_ + random.randint(2, 8)
        k = random.choice((M + random.randint(1, 3), M, random.randint(m_ + 1, M - 1) if M - m_ > 1 else m_ - 1,
                           m_, m_ - random.randint(1, 3)))
        table = _variation_table([r'\(-\infty\)', str(x1), str(x2), r'\(+\infty\)'],
                                 [r'\(-\infty\)', '↗', str(M), '↘', str(m_), '↗', r'\(+\infty\)'])
        n = (1 if k <= M else 0) + (1 if m_ < k < M else 0) + (1 if k >= m_ else 0)
        q = (rf"Here is the table of variations of a continuous function \(f\) on \(\mathbb{{R}}\). How many solutions does "
             rf"\(f(x) = {k}\) have?{table}")
        s = (rf"Count the parts of the table where \({k}\) lies between the end values (a value reached at an end "
             rf"counts once): there {'is' if n == 1 else 'are'} {n}.")
        if k == M:
            s = (rf"\({k}\) is the local maximum, reached at \(x = {x1}\) only (that point ends two parts of the table: "
                 rf"count it once). On \([{x2},+\infty[\), \(f\) goes from \({m_}\) to \(+\infty\) and reaches \({k}\) once "
                 rf"more: there are 2.")
        elif k == m_:
            s = (rf"\({k}\) is the local minimum, reached at \(x = {x2}\) only (that point ends two parts of the table: "
                 rf"count it once). On \(]-\infty,{x1}]\), \(f\) goes from \(-\infty\) to \({M}\) and reaches \({k}\) once "
                 rf"more: there are 2.")
        touch = k in (M, m_)
        record('m67_fs_count', form='table', x1=x1, x2=x2, M=M, m=m_, k=k)
    elif tier == I_:
        c = random.randint(-4, 4)
        f = X ** 3 - 3 * X + c
        M, m_ = 2 + c, -2 + c
        k = random.choice((M + random.randint(1, 3), M, random.randint(m_ + 1, M - 1), m_, m_ - random.randint(1, 3)))
        n = (1 if k <= M else 0) + (1 if m_ < k < M else 0) + (1 if k >= m_ else 0)
        q = rf"Let \(f(x) = {_poly_tex(f)}\). How many solutions does \(f(x) = {k}\) have?"
        s = (rf"\(f^{{\prime}}(x) = 3x^2-3 = 3(x+1)(x-1)\): \(f\) increases to the local maximum \(f(-1) = {M}\), decreases to "
             rf"the local minimum \(f(1) = {m_}\), then increases; the limits are \(-\infty\) and \(+\infty\). ")
        if k == M:
            s += (rf"\({k}\) is the local maximum, reached at \(x = -1\) only; on \([1,+\infty[\), \(f\) goes from \({m_}\) "
                  rf"to \(+\infty\) and reaches \({k}\) once more: 2 solutions.")
        elif k == m_:
            s += (rf"\({k}\) is the local minimum, reached at \(x = 1\) only; on \(]-\infty,-1]\), \(f\) goes from "
                  rf"\(-\infty\) to \({M}\) and reaches \({k}\) once more: 2 solutions.")
        else:
            s += rf"Count the parts where \({k}\) is between the end values: {n}."
        touch = k in (M, m_)
        record('m67_fs_count', form='cubic', c=c, k=k)
    else:
        sgn = random.choice((1, -1))
        ks = (F(1, 5), F(1, 4), F(1, 3)) if sgn > 0 else (F(-1, 5), F(-1, 4), F(-1, 3))
        k = random.choice(ks + (F(1, 2) * sgn, F(-1, 2) * sgn, F(0)))
        e_inv = math.exp(-1)                       # f = ±x e^{-x}: extreme value ±1/e at x = 1, limit 0 at +∞
        if sgn > 0:
            f_tex = r"xe^{-x}"
            n = 2 if 0 < k < e_inv else (1 if k <= 0 or abs(float(k) - e_inv) < 1e-12 else 0)
            parts = r"\(f\) increases from \(-\infty\) to \(f(1) = e^{-1}\approx 0.368\), then decreases towards 0 (never reached)"
        else:
            f_tex = r"-xe^{-x}"
            n = 2 if -e_inv < k < 0 else (1 if k >= 0 else 0)
            parts = (r"\(f\) decreases from \(+\infty\) to \(f(1) = -e^{-1}\approx -0.368\), then increases towards 0 "
                     r"(never reached)")
        q = rf"Let \(f(x) = {f_tex}\). How many solutions does \(f(x) = {frac_tex(k)}\) have?"
        s = rf"{parts}. A limit that is never reached gives no solution. So there {'is' if n == 1 else 'are'} {n}."
        record('m67_fs_count', form='x_exp', sgn=sgn, k=frac_key(k))
        touch = False
    parts = 2 if tier == D_ else 3
    slips = (_slips((str(parts), 'k67.count_turning_twice' if touch else 'k67.count_every_part')) if n != parts
             else [])
    return practice(q, s, "Make the table of variations and count the parts where k lies between the end values.", 1,
                    str(n), atype='number', answer_slips=slips)


@practice_kind('K95')
def fs_range(tier):
    Iv = sp.Interval
    form = random.choice(('x_exp', 'exp_minus_kx') if tier == I_ else ('ln_minus_kx', 'x_ln'))
    k = random.choice((1, 2, 3)) if form != 'x_ln' else 1
    if form == 'x_exp':
        k = random.choice((1, 2, 3))
        f_tex = rf"xe^{{{_lin(-k, 0)}}}"
        top = 1 / (k * sp.E)
        rng, slip = Iv(-OO, top, True, False), Iv(-OO, top, True, True)
        work = (rf"\(f^{{\prime}}(x) = ({_lin(-k, 1)})e^{{{_lin(-k, 0)}}}\): \(f\) increases then decreases, with maximum "
                rf"\(f\left({frac_tex(F(1, k))}\right) = {tex(top)}\). The limits are \(-\infty\) at \(-\infty\) and 0 at "
                rf"\(+\infty\)")
        record('m67_fs_range', form=form, k=k)
    elif form == 'exp_minus_kx':
        f_tex = rf"e^x-{_lin(k, 0)}"
        low = k - k * sp.log(k)
        rng, slip = Iv(low, OO, False, True), Iv(low, OO, True, True)
        work = (rf"\(f^{{\prime}}(x) = e^x-{k}\), 0 at \(x = \ln {k}\): \(f\) decreases then increases, with minimum "
                rf"\({tex(low)}\). The limits at \(\pm\infty\) are both \(+\infty\)")
        if k == 1:
            work = work.replace(r"\(x = \ln 1\)", r"\(x = 0\)")
        record('m67_fs_range', form=form, k=k)
    elif form == 'ln_minus_kx':
        f_tex = rf"\ln x-{_lin(k, 0)}"
        top = -sp.log(k) - 1
        rng, slip = Iv(-OO, top, True, False), Iv(-OO, top, True, True)
        work = (rf"For \(x>0\), \(f^{{\prime}}(x) = \dfrac{{1}}{{x}}-{k}\), 0 at \(x = {frac_tex(F(1, k))}\): \(f\) increases then "
                rf"decreases, with maximum \({tex(top)}\). The limits are \(-\infty\) at \(0^{{+}}\) and at \(+\infty\)")
        record('m67_fs_range', form=form, k=k)
    else:
        f_tex = r"x\ln x"
        low = -sp.exp(-1)
        rng, slip = Iv(low, OO, False, True), Iv(low, OO, True, True)
        work = (r"For \(x>0\), \(f^{\prime}(x) = \ln x+1\), 0 at \(x = e^{-1}\): minimum \(-e^{-1}\). The limits are 0 at "
                r"\(0^{+}\) and \(+\infty\) at \(+\infty\)")
        record('m67_fs_range', form=form)
    q = rf"Find the range of \(f(x) = {f_tex}\) on its domain. Write it as an interval."
    s = rf"{work}. The range is \({set_tex(rng)}\)."
    return practice(q, s, "Read the range from the table of variations: the extreme value and the limits at the ends.", 1,
                    set_key(rng), atype='interval', fmt='e.g. ]−∞, 2]', answer_slips=_slips((set_key(slip), 'k67.range_extreme_open')))


# =====================================================================================================================
# 5p_optimisation
# =====================================================================================================================

def typed_extreme(f, pts, lo, hi, want_max):
    """The values of f at the stationary points pts in [lo, hi] (ends included) of the asked nature (local maxima for a
    greatest value): a pupil who forgets the ends answers the best of these."""
    d2 = f.diff(X, 2)
    return [f.subs(X, v) for v in pts if lo <= v <= hi and (d2.subs(X, v) < 0) == want_max]


def outside_text(pts, lo, hi):
    out = [v for v in pts if not lo <= v <= hi]
    return (rf" (\(x = {out[0]}\) is outside the interval)" if len(out) == 1 else
            rf" (\(x = {out[0]}\) and \(x = {out[1]}\) are outside the interval)" if out else '')


@practice_kind('K96')
def op_global(tier):
    lead = 1 if tier == F_ else random.choice((1, -1))
    while True:
        f, r, s_, c = _cubic_rs(lead)
        lo = random.randint(r - 3, r)
        hi = random.randint(s_ - 1, s_ + 3) if tier != F_ else random.randint(s_, s_ + 3)
        if hi - lo < 2:
            continue
        want = random.choice(('maximum', 'minimum'))
        inside = [v for v in (r, s_) if lo < v < hi]
        cands = {v: f.subs(X, v) for v in [lo, hi] + inside}
        best = max(cands.values()) if want == 'maximum' else min(cands.values())
        typed = typed_extreme(f, (r, s_), lo, hi, want == 'maximum')
        local_best = (max(typed) if want == 'maximum' else min(typed)) if typed else None
        trap = local_best is not None and local_best != best
        if (tier == D_) == trap:              # difficult: the ends decide (the trap); otherwise they do not
            break
    q = rf"Find the global {want} of \(f(x) = {_poly_tex(f)}\) on \([{lo},\,{hi}]\)."
    s = (rf"\(f^{{\prime}}(x) = {_poly_tex(f.diff(X))}\) is 0 at \(x = {r}\) and \(x = {s_}\){outside_text((r, s_), lo, hi)}. "
         rf"Compare \(f\) at the values in the interval and at its ends: "
         + ', '.join(rf"\(f({v}) = {cands[v]}\)" for v in sorted(cands)) + rf". The global {want} is \({best}\).")
    record('m67_op_global', want=want, lo=lo, hi=hi, **_coeffs(f))
    slips = [(str(local_best), 'k67.global_ends_forgotten')] if trap else []
    return practice(q, s, "Compare f at the stationary points inside the interval and at the two ends.", 1, str(best),
                    atype='number', answer_slips=_slips(*slips))


@practice_kind('K97')
def op_build(tier):
    form = random.choice(('rect_perimeter', 'rect_area') if tier == F_ else ('box_open', 'fence_wall', 'rect_perimeter'))
    if form == 'rect_perimeter':
        A = random.choice((24, 36, 48, 50, 60, 72, 100))
        q = (rf"A rectangle has area \({A}\) cm² and width \(x\) cm. Write its perimeter \(P\) in terms of \(x\).")
        expr, slip = 2 * X + 2 * sp.Integer(A) / X, X + sp.Integer(A) / X
        s = rf"The length is \(\dfrac{{{A}}}{{x}}\), so \(P = 2x+2\times\dfrac{{{A}}}{{x}} = {tex(expr)}\)."
        record('m67_op_build', form=form, A=A)
        note = 'k67.perimeter_half'
    elif form == 'rect_area':
        p_ = random.choice((20, 24, 30, 36, 40, 50))
        q = rf"A rectangle has perimeter \({p_}\) cm and width \(x\) cm. Write its area \(A\) in terms of \(x\)."
        expr, slip = X * (sp.Rational(p_, 2) - X), X * (p_ - X)
        s = rf"The length is \({p_ // 2}-x\) (half the perimeter minus the width), so \(A = x({p_ // 2}-x)\)."
        record('m67_op_build', form=form, p=p_)
        note = 'k67.perimeter_half'
    elif form == 'box_open':
        a = random.choice((12, 18, 20, 24, 30))
        q = (rf"Squares of side \(x\) cm are cut from the corners of a square sheet of side \({a}\) cm, and the sides are "
             rf"folded up to make an open box. Write its volume \(V\) in terms of \(x\).")
        expr, slip = X * (a - 2 * X) ** 2, X * (a - X) ** 2
        s = rf"The base is a square of side \({a}-2x\) and the height is \(x\), so \(V = x({a}-2x)^2\)."
        record('m67_op_build', form=form, a=a)
        note = 'k67.box_cut_once'
    else:
        L = random.choice((40, 60, 80, 100, 120))
        q = (rf"A rectangular pen is built against a wall with \({L}\) m of fence for the other three sides. The two sides "
             rf"at right angles to the wall are \(x\) m long. Write the area \(A\) in terms of \(x\).")
        expr, slip = X * (L - 2 * X), X * (L - X)
        s = rf"The side parallel to the wall is \({L}-2x\), so \(A = x({L}-2x)\)."
        record('m67_op_build', form=form, L=L)
        note = 'k67.fence_two_sides'
    return practice(q, s, "Name the other length with x, then write the quantity.", 1, key(sp.expand(expr)),
                    atype='expression', fmt='e.g. 2x + 72/x', answer_slips=_slips((key(sp.expand(slip)), note)))


@practice_kind('K98')
def op_ax_b_over_x(tier):
    if tier == D_:
        # the function is built first: a rectangle of a given area with the least perimeter
        A = random.choice((16, 25, 36, 49, 64, 81, 100, 144))
        side = math.isqrt(A)
        q = rf"A rectangle has area \({A}\) cm². Find its least possible perimeter, in cm."
        s = (rf"With width \(x\) the length is \(\dfrac{{{A}}}{{x}}\), so \(P(x) = 2x+\dfrac{{{2 * A}}}{{x}}\) for \(x>0\). "
             rf"\(P^{{\prime}}(x) = 2-\dfrac{{{2 * A}}}{{x^2}} = 0\) gives \(x = {side}\) (signs − then +: a minimum). The least "
             rf"perimeter is \(P({side}) = {4 * side}\).")
        record('m67_op_ax_b', form='perimeter', area=A)
        return practice(q, s, "Write the perimeter in terms of the width x, then minimise it.", 1, str(4 * side),
                        atype='number', answer_slips=_slips((str(side), 'k67.extremum_x_not_value'),
                                                            (str(2 * side), 'k67.perimeter_half')))
    while True:
        a = 1 if tier == F_ else random.choice((2, 3, 4, 5, 8, 9))
        b = random.choice((4, 9, 16, 25, 36)) if tier == F_ else random.choice((2, 3, 8, 12, 18, 20, 27, 50))
        if math.isqrt(a * b) ** 2 == a * b:
            break
    c = 0
    x0 = sp.sqrt(sp.Rational(b, a))
    least = 2 * math.isqrt(a * b) + c
    f_tex = rf"{_lin(a, 0)}+\dfrac{{{b}}}{{x}}" + (f'{c:+d}' if c else '')
    q = rf"Find the least value of \(f(x) = {f_tex}\) for \(x>0\)."
    s = (rf"\(f^{{\prime}}(x) = {a}-\dfrac{{{b}}}{{x^2}}\), which is 0 for \(x^2 = {frac_tex(F(b, a))}\), \(x = {tex(x0)}\) "
         rf"(with signs − then +: a minimum). The least value is \(f({tex(x0)}) = {least}\).")
    record('m67_op_ax_b', a=a, b=b, c=c)
    slips = _slips((key(x0), 'k67.extremum_x_not_value')) if x0.is_rational else []
    return practice(q, s, "Solve f′(x) = 0 for x > 0, then work out f there.", 1, str(least), atype='number',
                    answer_slips=slips)


@practice_kind('K100')
def op_rectangle_under(tier):
    if tier == D_:
        # a rectangle in a semicircle: the height comes from Pythagoras, under a square root
        r = random.choice((2, 3, 4, 5, 6))
        q = (rf"A rectangle has two corners on the diameter of a semicircle of radius \({r}\) and the other two on the arc. Find "
             rf"its largest possible area.")
        s = (rf"Put the centre at O; with corners at \(x = \pm t\) the height is \(\sqrt{{{r * r}-t^2}}\), so "
             rf"\(A(t) = 2t\sqrt{{{r * r}-t^2}}\). \(A^{{\prime}}(t) = \dfrac{{2({r * r}-2t^2)}}{{\sqrt{{{r * r}-t^2}}}} = 0\) gives "
             rf"\(t = \dfrac{{{r}}}{{\sqrt{{2}}}}\) (a maximum), and \(A = 2\times\dfrac{{{r}}}{{\sqrt{{2}}}}\times\dfrac{{{r}}}{{\sqrt{{2}}}} = "
             rf"{r * r}\).")
        record('m67_op_rectangle', form='semicircle', r=r)
        return practice(q, s, "Write the height with Pythagoras, then the area A(t) = 2t × height, and maximise it.", 1,
                        str(r * r), atype='exact_value', fmt='e.g. 8√2',
                        answer_slips=_slips((key(sp.Rational(r * r, 2)), 'k67.rectangle_half_width')))
    k = 1
    n = random.choice((1, 2, 3, 5))
    a = 3 * k * n
    area = 4 * k * n * sp.sqrt(n)
    k_tex = '' if k == 1 else str(k)
    q = (rf"A rectangle has two corners on the \(x\)-axis and the other two on the curve \(y = {a}-{k_tex}x^2\), symmetric "
         rf"about the \(y\)-axis. Find its largest possible area, as an exact value.")
    s = (rf"With corners at \(x = \pm t\), the area is \(A(t) = 2t({a}-{k_tex}t^2) = {2 * a}t-{2 * k}t^3\). "
         rf"\(A^{{\prime}}(t) = {2 * a}-{6 * k}t^2 = 0\) gives \(t = {tex(sp.sqrt(n))}\) (a maximum: signs + then −). "
         rf"The largest area is \(A({tex(sp.sqrt(n))}) = {tex(area)}\).")
    record('m67_op_rectangle', a=a, k=k)
    return practice(q, s, "The width is 2t and the height is the y-value at t.", 1, key(area), atype='exact_value',
                    fmt='e.g. 8√2', answer_slips=_slips((key(area / 2), 'k67.rectangle_half_width')))


@practice_kind('K102')
def op_closest(tier):
    if tier == I_:
        while True:
            m, c = random.choice((1, 2, -1, -2, 3)), random.randint(-4, 4)
            p_, q_ = random.randint(-4, 6), random.randint(-4, 6)
            if q_ != m * p_ + c:
                break
        x0 = F(p_ + m * (q_ - c), 1 + m * m)
        line = _lin(m, c)
        q = (rf"Find the \(x\)-coordinate of the point \(P\) on the line \(y = {line}\) that is closest to \(A({p_},\,{q_})\).")
        dx, dy = (_lin(1, -p_) if p_ else 'x'), (_lin(m, c - q_) if (m, c - q_) != (0, 0) else '0')
        s = (rf"Take \(P(x,\,{line})\): \(AP^2 = D(x) = ({dx})^2+({dy})^2\). "
             rf"\(D^{{\prime}}(x) = 2({dx})+{2 * m}({dy}) = 0\) gives \(x = {frac_tex(x0)}\) (a minimum).")
        s = s.replace('+-', '-')
        record('m67_op_closest_line', m=m, c=c, p=p_, q=q_)
        ans, slips = frac_key(x0), _slips((str(p_), 'k67.closest_vertical'))
    else:
        a = random.choice((2, 3, 4, 5, 6))
        x0, least = F(2 * a - 1, 2), F(4 * a - 1, 4)
        q = rf"\(P\) is a point on the curve \(y = \sqrt{{x}}\) and \(A({a},\,0)\). Find the least value of \(AP^2\)."
        s = (rf"Take \(P(x,\,\sqrt{{x}})\): \(AP^2 = D(x) = (x-{a})^2+x\). \(D^{{\prime}}(x) = 2(x-{a})+1 = 0\) gives "
             rf"\(x = {frac_tex(x0)}\) (a minimum), and \(D\left({frac_tex(x0)}\right) = {frac_tex(least)}\).")
        record('m67_op_closest_root', a=a)
        ans, slips = frac_key(least), _slips((frac_key(x0), 'k67.extremum_x_not_value'))
    return practice(q, s, "Write AP² as a function of x and find its smallest value.", 1, ans, atype='fraction',
                    answer_slips=slips)


@practice_kind('K103')
def op_area_a(tier):
    h = random.choice((1, 2, 3))
    b = random.choice([v for v in range(-6, 7) if v and (v - h) != 0])
    c = random.randint(1, 9) + (b * b) // 4
    a0 = F(b - h, 2)
    q = (rf"For \(a\) a number, \(A(a) = \displaystyle\int_a^{{a+{h}}}\left(x^2{-b:+d}x+{c}\right)dx\). Find the value of "
         rf"\(a\) that makes \(A(a)\) smallest.")
    q = q.replace('+-', '-')
    s = (rf"\(A^{{\prime}}(a) = f(a+{h})-f(a)\) with \(f(x) = x^2{-b:+d}x+{c}\): \(A^{{\prime}}(a) = {2 * h}a+{h * h - b * h}\), "
         rf"which is 0 at \(a = {frac_tex(a0)}\) (signs − then +). The strip is then centred on the vertex \(x = {frac_tex(F(b, 2))}\).")
    s = s.replace('+-', '-')
    record('m67_op_area_a', b=b, c=c, h=h)
    return practice(q, s, "A′(a) = f(a + h) − f(a): solve A′(a) = 0.", 1, frac_key(a0), atype='fraction',
                    answer_slips=_slips((frac_key(F(b, 2)), 'k67.strip_start_at_vertex')))


# =====================================================================================================================
# 5p_primitives
# =====================================================================================================================

@practice_kind('K104')
def pr_polynomial(tier):
    if tier == F_:
        p_, q_ = random.choice((2, 4, 6, -2)), random.randint(-5, 5)
        f = p_ * X + q_
        a = 0
    elif tier == I_:
        p_, q_, r_ = random.choice((3, 6, -3, 9)), random.choice((2, 4, -2, -6)), random.randint(-5, 5)
        f = p_ * X ** 2 + q_ * X + r_
        a = random.choice((1, -1, 2))
    else:
        # a product to expand before the primitives can be read off
        p_, q_, r_, s_ = random.choice((2, 3, -1)), random.choice((1, -2, 3)), random.choice((1, 2, -3)), random.choice((-1, 2, 4))
        f = sp.expand((p_ * X + q_) * (r_ * X + s_))
        a = random.choice((1, 2, -1))
    b = random.randint(-6, 8)
    t = sp.Symbol('t', real=True)
    F0 = sp.integrate(f.subs(X, t), (t, 0, X))
    C = b - F0.subs(X, a)
    Fx = sp.expand(F0 + C)
    f_shown = _poly_tex(f) if tier != D_ else rf"({_lin(p_, q_)})({_lin(r_, s_)})"
    q = rf"Find the primitive \(F\) of \(f(x) = {f_shown}\) with \(F({a}) = {b}\)."
    s = ((rf"Expand first: \(f(x) = {_poly_tex(f)}\). " if tier == D_ else '')
         + rf"A primitive is \({_poly_tex(F0)}+C\). \(F({a}) = {F0.subs(X, a)}+C = {b}\) gives \(C = {C}\). So "
         rf"\(F(x) = {_poly_tex(Fx)}\).")
    coeffs = _coeffs(f)
    record('m67_pr_polynomial', a=a, b=b, **coeffs, **({'derived': tuple(coeffs)} if tier == D_ else {}))
    return practice(q, s, "Find a primitive of each term, add C, then use F(a) = b to find C.", 1, key(Fx),
                    atype='expression', fmt='e.g. x³ − 2x + 5', answer_slips=_slips((key(sp.expand(F0)), 'k67.primitive_no_constant')))


def _prim_table(tier):
    a = random.choice((2, 3, 4, -2, 5))
    if tier == F_:
        form = random.choice(('exp', 'sin', 'cos'))
        b, n = 0, None
    elif tier == I_:
        form = random.choice(('power', 'recip'))
        b, n = random.choice((1, 2, 3)), random.choice((2, 3, 4))
        a = abs(a)
    else:
        # sin or cos with a negative factor and a shift, or a square root (the power 1/2)
        form = random.choice(('sin', 'cos', 'sqrt'))
        b, n = random.choice((1, 2, 3, 4)), None
        a = -abs(a) if form != 'sqrt' else abs(a)
    u = a * X + b
    if form == 'power':
        f = u ** n
    elif form == 'recip':
        f = 1 / u
    elif form == 'sqrt':
        f = sp.sqrt(u)
    else:
        f = {'exp': sp.exp(a * X), 'sin': sp.sin(u), 'cos': sp.cos(u), 'exp_shift': sp.exp(u)}[form]
    return form, a, b, n, f


@practice_kind('K106')
def pr_table(tier):
    form, a, b, n, f = _prim_table(tier)
    u = a * X + b
    if form in ('exp', 'exp_shift'):
        G = sp.exp(u) / a
    elif form == 'sin':
        G = -sp.cos(u) / a
    elif form == 'cos':
        G = sp.sin(u) / a
    elif form == 'power':
        G = u ** (n + 1) / (a * (n + 1))
    elif form == 'sqrt':
        G = 2 * u ** sp.Rational(3, 2) / (3 * a)
    else:
        G = sp.log(u) / a
    Fx = G - G.subs(X, 0)
    f_tex = {'exp': rf"e^{{{_lin(a, 0)}}}", 'sin': rf"\sin({_lin(a, b)})", 'cos': rf"\cos({_lin(a, b)})",
             'exp_shift': rf"e^{{{_lin(a, b)}}}", 'power': rf"({_lin(a, b)})^{{{n}}}",
             'recip': rf"\dfrac{{1}}{{{_lin(a, b)}}}", 'sqrt': rf"\sqrt{{{_lin(a, b)}}}"}[form]
    dom = r", for \(x>" + frac_tex(F(-b, a)) + r"\)" if form in ('recip', 'sqrt') or (form == 'power' and n < 0) else ''
    q = rf"Find the primitive \(F\) of \(f(x) = {f_tex}\){dom}{',' if dom else ''} with \(F(0) = 0\)."
    s = (rf"From the table (the chain rule undone, so divide by \({a}\)): a primitive is \({tex(G)}\). Subtract its value at 0: "
         rf"\(F(x) = {tex(Fx)}\).")
    rec = {'form': form, 'a': a}
    if b:
        rec['b'] = b
    if form == 'power':
        rec['n'] = n
    record('m67_pr_table', **rec)
    return practice(q, s, "Use the table with ax + b inside: divide by a.", 1, key(Fx), atype='expression',
                    fmt='e.g. (e^(2x) − 1)/2', answer_slips=_slips((key(a * a * Fx), 'k67.primitive_times_a')))


@practice_kind('K107')
def pr_reverse_chain(tier):
    k, c, n = random.choice((1, 2, 3, 4, 6)), random.choice((1, 2, 3, 4)), random.choice((2, 3, 4))
    form = random.choice(('power', 'recip')) if tier == I_ else 'exp'       # each tier its own forms
    if form == 'power':
        f_tex = rf"{'' if k == 1 else k}x(x^2+{c})^{{{n}}}"
        G = k * (X ** 2 + c) ** (n + 1) / (2 * (n + 1))
        why = rf"\(u = x^2+{c}\), \(u^{{\prime}} = 2x\): \(f = \dfrac{{{k}}}{{2}}u^{{\prime}}u^{{{n}}}\)"
    elif form == 'recip':
        f_tex = rf"\dfrac{{{'' if k == 1 else k}x}}{{x^2+{c}}}"
        G = sp.Rational(k, 2) * sp.log(X ** 2 + c)
        why = rf"\(u = x^2+{c}\), \(u^{{\prime}} = 2x\): \(f = \dfrac{{{k}}}{{2}}\dfrac{{u^{{\prime}}}}{{u}}\)"
    else:
        f_tex = rf"{'' if k == 1 else k}xe^{{x^2}}"
        G = sp.Rational(k, 2) * sp.exp(X ** 2)
        why = rf"\(u = x^2\), \(u^{{\prime}} = 2x\): \(f = \dfrac{{{k}}}{{2}}u^{{\prime}}e^u\)"
    Fx = G - G.subs(X, 0)
    q = rf"Find the primitive \(F\) of \(f(x) = {f_tex}\) with \(F(0) = 0\)."
    s = rf"{why}. A primitive is \({tex(G)}\), and subtracting its value at 0 gives \(F(x) = {tex(Fx)}\)."
    if form == 'power':
        record('m67_pr_reverse_chain', form=form, k=k, c=c, n=n)
    elif form == 'recip':
        record('m67_pr_reverse_chain', form=form, k=k, c=c)
    else:
        record('m67_pr_reverse_chain', form=form, k=k)
    return practice(q, s, "Spot u and u′: a number times u′ times a function of u.", 1, key(Fx), atype='expression',
                    fmt='e.g. (x² + 1)⁴/8 − 1/8', answer_slips=_slips((key(sp.expand(2 * Fx)), 'k67.reverse_chain_factor')))


@practice_kind('K109')
def pr_linear_over_linear(tier):
    while True:
        a, b, c = random.choice((1, 2, 3, -1, 2)), random.randint(-6, 6), random.choice([v for v in range(-4, 5) if v])
        k = b - a * c
        if k and b:
            break
    x0 = 1 - c
    Fx = a * X + k * sp.log(X + c) - a * x0
    q = (rf"Find the primitive \(F\) of \(f(x) = \dfrac{{{_lin(a, b)}}}{{{_lin(1, c)}}}\), for \(x>{-c}\), with "
         rf"\(F({x0}) = 0\).")
    s = (rf"Write the top as \({a}({_lin(1, c)}){k:+d}\): \(f(x) = {a}+\dfrac{{{k}}}{{{_lin(1, c)}}}\). A primitive is "
         rf"\({_lin(a, 0)}{k:+d}\ln({_lin(1, c)})\); at \(x = {x0}\) it is \({a * x0}\) (as \(\ln 1 = 0\)), so "
         rf"\(F(x) = {tex(Fx)}\).")
    s = s.replace('+-', '-')
    record('m67_pr_linear_over_linear', a=a, b=b, c=c)
    slip = a * X + b * sp.log(X + c) - a * x0
    return practice(q, s, "Write the top as a(x + c) + k first.", 1, key(Fx), atype='expression',
                    fmt='e.g. 2x + 3ln(x + 1) − 2', answer_slips=_slips((key(slip), 'k67.split_wrong_k')))


@practice_kind('K110')
def pr_motion(tier):
    T = random.choice((2, 3, 4, 5))
    v0, s0 = random.randint(-4, 6), 0
    if tier == F_:
        acc_tex, acc = str(random.choice((2, 3, 4, -2, 6))), None
        acc = sp.Integer(int(acc_tex))
        want = 'v'
    elif tier == I_:
        # v from a, then the first time it is 0: one more step after the primitive
        while True:
            t1, t2 = random.randint(1, 6), random.randint(-4, 9)
            if t2 != t1 and t2 != 0:
                break
        p_, q_ = 2, -(t1 + t2)
        v0 = t1 * t2
        first = min(v for v in (t1, t2) if v > 0)
        q = (rf"An object moves with acceleration \(a(t) = {_lin(p_, q_).replace('x', 't')}\) m/s², with \(v(0) = {v0}\) m/s. "
             rf"Find the first time \(t>0\), in seconds, at which its velocity is 0.")
        s = (rf"\(v(t) = t^2{q_:+d}t{v0:+d}\) (a primitive of \(a\) with \(v(0) = {v0}\)). \(v(t) = 0\): "
             rf"\((t-{t1})(t{-t2:+d}) = 0\), so \(t = {t1}\) or \(t = {t2}\); the first positive one is \(t = {first}\).")
        s = s.replace('+0t', '').replace('+0)', ')').replace('-0', '')
        record('m67_pr_motion', form='rest', p=p_, q=q_, v0=v0, want='rest', T=0, s0=0, derived=('T', 's0'))
        other = max(v for v in (t1, t2) if v > 0) if t2 > 0 else None
        return practice(q, s, "v is a primitive of a (use v(0)); then solve v(t) = 0 and keep the first positive time.", 1,
                        str(first), atype='fraction',
                        answer_slips=_slips((str(other) if other and other != first else None, 'k67.motion_second_time')))
    else:
        p_, q_ = random.choice((3, 6, -3)), random.choice((2, -2, 4))
        acc = p_ * X ** 2 + q_
        acc_tex = rf"{p_}t^2{q_:+d}"
        want = 's'
        s0 = random.randint(-5, 5)
    t = sp.Symbol('t', real=True)
    v = v0 + sp.integrate(acc.subs(X, t), (t, 0, X))
    pos = s0 + sp.integrate(v.subs(X, t), (t, 0, X))
    value = (v if want == 'v' else pos).subs(X, T)
    start = rf"\(v(0) = {v0}\) m/s" + (rf" and \(s(0) = {s0}\) m" if want == 's' else '')
    q = (rf"An object moves with acceleration \(a(t) = {acc_tex}\) m/s², with {start}. Find "
         rf"{'its velocity' if want == 'v' else 'its position'} \({want}({T})\).")
    v_tex = tex(sp.expand(v)).replace('x', 't')
    s_tex = tex(sp.expand(pos)).replace('x', 't')
    s = (rf"\(v(t) = {v_tex}\) (a primitive of \(a\) with \(v(0) = {v0}\))"
         + (rf", and \(s(t) = {s_tex}\) (a primitive of \(v\) with \(s(0) = {s0}\))" if want == 's' else '')
         + rf". So \({want}({T}) = {frac_tex(F(int(sp.Rational(value).p), int(sp.Rational(value).q)))}\).")
    rec = {'want': want, 'T': T, 'v0': v0, 's0': s0}
    rec.update({'p': p_, 'q': q_} if tier != F_ else {'acc': int(acc_tex)})
    rec['form'] = {F_: 'const', I_: 'linear', D_: 'square'}[tier]
    record('m67_pr_motion', **rec)
    if want == 's':
        slip = (pos - v0 * X).subs(X, T)
        note = 'k67.motion_forgot_v0'
    else:
        slip = (v - v0).subs(X, T)
        note = 'k67.motion_forgot_v0'
    value = sp.Rational(value)
    return practice(q, s, "v is a primitive of a and s a primitive of v; use the starting values for the constants.", 1,
                    frac_key(F(int(value.p), int(value.q))), atype='fraction',
                    answer_slips=_slips((frac_key(F(int(sp.Rational(slip).p), int(sp.Rational(slip).q))), note)))


# =====================================================================================================================
# 5p_definite_integral
# =====================================================================================================================

def _int_tex(lo, hi, body):
    return rf"\displaystyle\int_{{{lo}}}^{{{hi}}}\left({body}\right)dx"


@practice_kind('K112')
def di_polynomial(tier):
    if tier == F_:
        f = random.choice((2, 4, 6, -2)) * X + random.randint(-5, 5)
        lo, hi = 0, random.choice((1, 2, 3))
    elif tier == I_:
        f = random.choice((3, 6, -3)) * X ** 2 + random.choice((2, -4, 4)) * X + random.randint(-5, 5)
        lo, hi = random.choice((-1, 0, 1)), random.choice((2, 3))
    else:
        # a product or a square to expand first
        p_, q_, r_, s_ = random.choice((1, 2, 3)), random.choice((1, -2, 3)), random.choice((1, -1, 2)), random.choice((-1, 2, 4))
        f = sp.expand((p_ * X + q_) * (r_ * X + s_))
        lo, hi = random.choice((-2, -1, 0)), random.choice((1, 2))
    t = sp.Symbol('t', real=True)
    G = sp.integrate(f.subs(X, t), (t, 0, X))
    value = G.subs(X, hi) - G.subs(X, lo)
    q = rf"Calculate \({_int_tex(lo, hi, _poly_tex(f) if tier != D_ else rf'({_lin(p_, q_)})({_lin(r_, s_)})')}\)."
    Fh, Fl = F(str(G.subs(X, hi))), F(str(G.subs(X, lo)))
    Fl_tex = rf"\left({frac_tex(Fl)}\right)" if Fl < 0 else frac_tex(Fl)
    s = ((rf"Expand first: \({_poly_tex(f)}\). " if tier == D_ else '') +
         rf"A primitive is \(F(x) = {_poly_tex(G)}\). The integral is \(F({hi})-F({lo}) = {frac_tex(Fh)}-{Fl_tex} = "
         rf"{frac_tex(F(str(value)))}\).")
    coeffs = _coeffs(f)
    record('m67_di_polynomial', lo=lo, hi=hi, **coeffs, **({'derived': tuple(coeffs)} if tier == D_ else {}))
    return practice(q, s, "F(b) − F(a), with F a primitive.", 1, frac_key(F(str(value))), atype='fraction',
                    answer_slips=_slips((frac_key(-F(str(value))), 'k67.integral_order')))


@practice_kind('K114')
def di_combine(tier):
    a, b, c = sorted(random.sample(range(-3, 8), 3))
    P, Q, R = random.randint(-9, 12), random.randint(-9, 12), random.randint(-6, 9)
    if tier == F_:
        form = random.choice(('join', 'swap'))
    elif tier == I_:
        form = random.choice(('linear', 'join_back'))
    else:
        form = 'mixed'
    I_ab, I_bc = rf"\int_{{{a}}}^{{{b}}}f(x)\,dx = {P}", rf"\int_{{{b}}}^{{{c}}}f(x)\,dx = {Q}"
    if form == 'join':
        given, ask, value, slip = [I_ab, I_bc], rf"\int_{{{a}}}^{{{c}}}f(x)\,dx", P + Q, P - Q
        why = rf"Join the ends: \({P}+{par(Q)} = {P + Q}\)"
    elif form == 'swap':
        given, ask, value, slip = [I_ab], rf"\int_{{{b}}}^{{{a}}}f(x)\,dx", -P, P
        why = (rf"Swapping the ends changes the sign: \(-{par(P)} = {-P}\)" if P < 0 else
               rf"Swapping the ends changes the sign: the answer is \({-P}\)")
    elif form == 'linear':
        k, m = random.choice((2, 3, -2)), random.choice((2, 4, -1, 5))
        given = [I_ab, rf"\int_{{{a}}}^{{{b}}}g(x)\,dx = {R}"]
        ask = rf"\int_{{{a}}}^{{{b}}}\big({k}f(x){m:+d}g(x)\big)dx".replace('+1g', '+g').replace('-1g', '-g')
        value, slip = k * P + m * R, k * P + R
        why = rf"Linearity: \({k}\times{par(P)}{m:+d}\times{par(R)} = {value}\)"
    elif form == 'join_back':
        T = P + Q
        given = [rf"\int_{{{a}}}^{{{c}}}f(x)\,dx = {T}", I_ab]
        ask, value, slip = rf"\int_{{{b}}}^{{{c}}}f(x)\,dx", Q, T + P
        why = rf"\(\int_{{{a}}}^{{{c}}} = \int_{{{a}}}^{{{b}}}+\int_{{{b}}}^{{{c}}}\), so it is \({T}-{par(P)} = {Q}\)"
    else:
        k = random.choice((2, 3, -2))
        given = [I_ab, I_bc]
        ask = rf"\int_{{{c}}}^{{{a}}}\left({k}f(x)\right)dx"
        value, slip = -k * (P + Q), k * (P + Q)
        why = rf"Join the ends, swap them (a minus) and take the number out: \(-{k}\times({P}+{par(Q)}) = {value}\)"
    q = "You are given " + ' and '.join(rf"\(\displaystyle{g}\)" for g in given) + rf". Find \(\displaystyle{ask}\)."
    s = f"{why}."
    rec = {'form': form, 'P': P}
    if form in ('join', 'mixed'):
        rec['Q'] = Q
    if form == 'join_back':
        rec['T'] = P + Q
    if form == 'linear':
        rec.update(R=R, k=k, m=m)
    if form == 'mixed':
        rec['k'] = k
    record('m67_di_combine', **rec)
    note = 'k67.integral_swap_sign' if form in ('swap', 'mixed') else ('k67.linearity_factor' if form == 'linear' else
                                                                        'k67.join_ends')
    return practice(q, s, "Take numbers out, join the ends, and swapping the ends changes the sign.", 1, str(value),
                    atype='number', answer_slips=_slips((str(slip), note)))


@mcq_kind('K116')
def di_bounds(tier):
    form = random.choice(('recip', 'root')) if tier == I_ else 'parab'
    if form == 'parab':
        # not monotonic: the least value is at the vertex, the greatest at an end
        while True:
            h, k = random.randint(1, 4), random.randint(1, 5)
            a, b = h - random.randint(1, 2), h + random.randint(1, 3)
            fa, fb = (a - h) ** 2 + k, (b - h) ** 2 + k
            if fa != fb:
                break
        f_tex = _poly_tex(sp.expand((X - h) ** 2 + k))
        m, M = F(k), F(max(fa, fb))
        why = (rf"\(f(x) = (x-{h})^2+{k}\): its least value on \([{a},\,{b}]\) is \(f({h}) = {k}\) at the vertex, and its "
               rf"greatest is at an end, \({max(fa, fb)}\), so \({k}\leq f(x)\leq {max(fa, fb)}\)")
        w = b - a
        pair = lambda lo, hi: rf"between \({frac_tex(lo)}\) and \({frac_tex(hi)}\)"   # noqa: E731
        right = pair(m * w, M * w)
        wrong = {pair(F(min(fa, fb)) * w, M * w): 'k67.bounds_ends_only', pair(m, M): 'k67.bounds_width'}
        texts = list(dict.fromkeys([right] + [t for t in wrong if t != right]))
        if len(texts) < 3:
            return di_bounds(tier)
        random.shuffle(texts)
        o, letter = _fixed_options(texts, right, wrong)
        q = (rf"\(f(x) = {f_tex}\). Between which two numbers does \(\displaystyle\int_{{{a}}}^{{{b}}}f(x)\,dx\) lie?")
        s = (rf"{why}. Integrate from \({a}\) to \({b}\) (width \({w}\)): the integral is between \({k}\times {w}\) and "
             rf"\({max(fa, fb)}\times {w}\). Answer: <strong>{letter}</strong>")
        record('m67_di_bounds', form='parab', a=a, b=b, h=h, k=k, derived=('h', 'k'))
        return q, s, 'Find the least and greatest values of f on [a, b] (check the vertex), then multiply by b − a.', 1, o, letter
    if form == 'recip':
        c = random.randint(0, 3)
        a = random.randint(1, 3)
        b = a + random.choice((2, 3, 4))
        f_tex = rf"\dfrac{{1}}{{{_lin(1, c)}}}" if c else r"\dfrac{1}{x}"
        m, M = F(1, b + c), F(1, a + c)              # f decreasing
        why = rf"\(f\) decreases on \([{a},\,{b}]\), so \({frac_tex(m)}\leq f(x)\leq {frac_tex(M)}\)"
    else:
        lo_r, hi_r = random.choice(((1, 2), (1, 3), (2, 3), (2, 4), (1, 4)))
        c = random.choice([v for v in range(-2, 3) if lo_r * lo_r - v > 0])      # a > 0: the width b − a is not b
        a, b = lo_r * lo_r - c, hi_r * hi_r - c
        f_tex = rf"\sqrt{{{_lin(1, c)}}}" if c else r"\sqrt{x}"
        m, M = F(lo_r), F(hi_r)                     # f increasing
        why = rf"\(f\) increases on \([{a},\,{b}]\), so \({frac_tex(m)}\leq f(x)\leq {frac_tex(M)}\)"
    w = b - a
    pair = lambda lo, hi: rf"between \({frac_tex(lo)}\) and \({frac_tex(hi)}\)"   # noqa: E731
    right = pair(m * w, M * w)
    wrong = {pair(m, M): 'k67.bounds_width', pair(m * b, M * b): 'k67.bounds_width_b'}
    texts = list(dict.fromkeys([right] + [t for t in wrong if t != right]))
    if len(texts) < 3:
        return di_bounds(tier)
    random.shuffle(texts)
    o, letter = _fixed_options(texts, right, wrong)
    q = (rf"\(f(x) = {f_tex}\). Between which two numbers does \(\displaystyle\int_{{{a}}}^{{{b}}}f(x)\,dx\) lie?")
    s = (rf"{why}. Integrate from \({a}\) to \({b}\) (width \({w}\)): the integral is between \({frac_tex(m)}\times {w}\) and "
         rf"\({frac_tex(M)}\times {w}\). Answer: <strong>{letter}</strong>")
    record('m67_di_bounds', form=form, a=a, b=b, c=c)
    return q, s, 'If m ≤ f(x) ≤ M on [a, b], then m(b − a) ≤ ∫ f ≤ M(b − a).', 1, o, letter


@practice_kind('K117')
def di_area_sign(tier):
    if tier == F_:
        z = random.randint(-2, 3)
        m = random.choice((1, 2, -1, -2))
        a, b = z - random.choice((1, 2, 3)), z + random.choice((1, 2, 3))
        f = m * (X - z)
        form = 'line'
    elif tier == I_:
        k = random.choice((1, 2, 3))
        a, b = 0, k + random.choice((1, 2, 3))
        f = X ** 2 - k * k
        form = 'square'
    else:
        p_ = random.choice((1, 2, 3))
        a, b = -random.choice((1, 2)), p_ + random.choice((1, 2))     # two sign changes inside: three pieces
        f = X * (X - p_)
        form = 'product'
    zeros = sorted(z for z in sp.solve(f, X) if a < z < b)
    pieces, edges = [], [a] + zeros + [b]
    t = sp.Symbol('t', real=True)
    for lo, hi in zip(edges, edges[1:]):
        pieces.append(sp.integrate(f.subs(X, t), (t, lo, hi)))
    area = sum(abs(p) for p in pieces)
    signed = sum(pieces)
    q = rf"Find the area between the graph of \(f(x) = {_poly_tex(f)}\) and the \(x\)-axis, from \(x = {a}\) to \(x = {b}\)."
    s = (rf"\(f\) changes sign at \(x = {', '.join(str(z) for z in zeros)}\). Split the integral there: the pieces are "
         + ', '.join(rf"\({frac_tex(F(str(p)))}\)" for p in pieces)
         + rf". The area adds their sizes: \({frac_tex(F(str(area)))}\).")
    rec = {'form': form, 'a': a, 'b': b}
    if form == 'line':
        rec.update(m=m, z=z)
    elif form == 'square':
        rec['k'] = k
    else:
        rec['p'] = p_
    record('m67_di_area_sign', **rec, derived={'line': ('z',), 'square': ('k',), 'product': ()}[form])
    return practice(q, s, "Find where f changes sign, split the integral there, and add the sizes of the pieces.", 1,
                    frac_key(F(str(area))), atype='fraction',
                    answer_slips=_slips((frac_key(F(str(signed))), 'k67.area_signed')))


@practice_kind('K118')
def di_area_between(tier):
    r, s_ = sorted(random.sample(range(-3, 5), 2))
    form = 'line_parab' if tier == I_ else random.choice(('line_parab', 'two_parab'))
    if form == 'line_parab':
        c = random.randint(-3, 3)
        top = (r + s_) * X - r * s_ + c          # the line
        bottom = X ** 2 + c                      # the parabola, below the line between r and s
        g_tex, h_tex = _poly_tex(bottom), _poly_tex(top)
        q = (rf"Find the area enclosed by the parabola \(y = {g_tex}\) and the line \(y = {h_tex}\).")
    else:
        d = random.randint(-3, 3)
        top = sp.expand(-(X - r) * (X - s_) + d)
        bottom = sp.expand((X - r) * (X - s_) + d)
        g_tex, h_tex = _poly_tex(bottom), _poly_tex(top)
        q = rf"Find the area enclosed by the parabolas \(y = {g_tex}\) and \(y = {h_tex}\)."
    t = sp.Symbol('t', real=True)
    area = sp.integrate((top - bottom).subs(X, t), (t, r, s_))
    s = (rf"The graphs meet where \({h_tex} = {g_tex}\): at \(x = {r}\) and \(x = {s_}\). Between them \(y = {h_tex}\) is on "
         rf"top, so the area is " + chain(rf"\displaystyle\int_{{{r}}}^{{{s_}}}\left({_poly_tex(top - bottom)}\right)dx",
                                          frac_tex(F(str(area)))) + '.')
    record('m67_di_area_between', form=form, **{f'g{k}': v for k, v in _coeffs(bottom).items()},
           **{f'h{k}': v for k, v in _coeffs(top).items()})
    return practice(q, s, "Find where the graphs meet, then integrate top minus bottom between those values.", 1,
                    frac_key(F(str(area))), atype='fraction',
                    answer_slips=_slips((frac_key(-F(str(area))), 'k67.area_top_bottom')))


# =====================================================================================================================
# 5p_integration_techniques
# =====================================================================================================================

def _exact_int(expr, lo, hi):
    return sp.integrate(expr, (X, lo, hi))


@practice_kind('K120')
def it_substitution(tier):
    n = random.choice((2, 3, 4))
    if tier == F_:
        form = 'poly'
        body, lo, hi = 2 * X * (X ** 2 + 1) ** n, 0, 1
        f_tex, sub = rf"2x(x^2+1)^{{{n}}}", r"u = x^2+1"
        u_lo, u_hi, g = 1, 2, sp.Symbol('u') ** n
        slip_val = sp.Rational(1, n + 1)                       # bounds 0 and 1 kept
    elif tier == I_:
        form = 'ln'
        body, lo, hi = sp.log(X) ** n / X, 1, sp.E
        f_tex, sub = rf"\dfrac{{(\ln x)^{{{n}}}}}{{x}}", r"u = \ln x"
        u_lo, u_hi, g = 0, 1, sp.Symbol('u') ** n
        slip_val = (sp.E ** (n + 1) - 1) / (n + 1)
    else:
        form = random.choice(('sin', 'exp'))
        if form == 'sin':
            body, lo, hi = sp.cos(X) * sp.sin(X) ** n, 0, PI / 2
            f_tex, sub = rf"\cos x\,\sin^{{{n}}}x", r"u = \sin x"
            u_lo, u_hi, g = 0, 1, sp.Symbol('u') ** n
            slip_val = (PI / 2) ** (n + 1) / (n + 1)
        else:
            body, lo, hi = X * sp.exp(X ** 2), 0, 1
            f_tex, sub = r"xe^{x^2}", r"u = x^2"
            u_lo, u_hi, g = 0, 1, sp.exp(sp.Symbol('u')) / 2
            slip_val = None
    value = _exact_int(body, lo, hi)
    lo_tex, hi_tex = tex(lo), tex(hi)
    q = rf"Calculate \(\displaystyle\int_{{{lo_tex}}}^{{{hi_tex}}}{f_tex}\,dx\) with the substitution \({sub}\)."
    du = {'poly': r"du = 2x\,dx", 'ln': r"du = \dfrac{1}{x}\,dx", 'sin': r"du = \cos x\,dx",
          'exp': r"du = 2x\,dx"}[form]
    s = (rf"With \({sub}\), \({du}\) and the ends become \(u = {u_lo}\) and \(u = {u_hi}\): the integral is "
         rf"\(\displaystyle\int_{{{u_lo}}}^{{{u_hi}}}{tex(g)}\,du = {tex(value)}\).")
    if form == 'exp':
        record('m67_it_substitution', form=form)
    else:
        record('m67_it_substitution', form=form, n=n)
    slips = _slips((key(slip_val), 'k67.sub_bounds_unchanged')) if slip_val is not None else []
    return practice(q, s, "Change dx and the ends to u, then integrate in u.", 1, key(value), atype='exact_value',
                    fmt='e.g. 31/5', answer_slips=slips)


@practice_kind('K121')
def it_sub_root(tier):
    p_, q_ = random.choice(((1, 2), (1, 3), (2, 3), (2, 4), (1, 4), (3, 4)))
    a, hi = p_ * p_, q_ * q_ - p_ * p_
    # intermediate: the substitution is given; difficult: x times the root, and the pupil chooses u
    form = 'over_root' if tier == I_ else 'times_root'
    u_sym = sp.Symbol('u', positive=True)
    if form == 'over_root':
        body, f_tex = X / sp.sqrt(X + a), rf"\dfrac{{x}}{{\sqrt{{x+{a}}}}}"
        g_tex = rf"\dfrac{{u-{a}}}{{\sqrt{{u}}}} = u^{{1/2}}-{'' if a == 1 else a}u^{{-1/2}}"
        g = (u_sym - a) / sp.sqrt(u_sym)
    else:
        body, f_tex = X * sp.sqrt(X + a), rf"x\sqrt{{x+{a}}}"
        g_tex = rf"(u-{a})\sqrt{{u}} = u^{{3/2}}-{'' if a == 1 else a}u^{{1/2}}"
        g = (u_sym - a) * sp.sqrt(u_sym)
    value = _exact_int(body, 0, hi)
    unchanged = sp.integrate(g, (u_sym, 0, hi))
    how = rf" with \(u = x+{a}\)" if tier == I_ else ' with a substitution'
    q = rf"Calculate \(\displaystyle\int_{{0}}^{{{hi}}}{f_tex}\,dx\){how}."
    s = ((rf"Take \(u = x+{a}\), the expression under the root. " if tier == D_ else '') +
         rf"\(x = u-{a}\), \(dx = du\), and the ends become \({a}\) and \({hi + a}\): integrate \({g_tex}\) from \({a}\) to "
         rf"\({hi + a}\). The result is \({frac_tex(F(str(value)))}\).")
    record('m67_it_sub_root', form=form, a=a, hi=hi)
    return practice(q, s, "Write x in terms of u, change the ends, then use powers of u.", 1, frac_key(F(str(value))),
                    atype='fraction', fmt='e.g. 8/3',
                    answer_slips=_slips((frac_key(F(str(unchanged))) if unchanged.is_rational and unchanged != value else None,
                                         'k67.sub_bounds_unchanged')))


@practice_kind('K122')
def it_parts(tier):
    if tier == F_:
        a, b = random.choice((1, 2, 3)), random.randint(-3, 4)
        body, lo, hi = (a * X + b) * sp.exp(X), 0, 1
        f_tex, form = (rf"({_lin(a, b)})" if b else _lin(a, 0) + r"\,") + "e^x", 'lin_exp'
        record('m67_it_parts', form=form, a=a, b=b)
        uv = rf"u = {_lin(a, b)}, v^{{\prime}} = e^x"
    elif tier == I_:
        a, b, c = random.choice((1, 2)), random.randint(-2, 3), random.choice((2, -1))
        body, lo, hi = (a * X + b) * sp.exp(c * X), 0, 1
        f_tex, form = (rf"({_lin(a, b)})" if b else _lin(a, 0) + r"\,") + rf"e^{{{_lin(c, 0)}}}", 'lin_exp_c'
        record('m67_it_parts', form=form, a=a, b=b, c=c)
        uv = rf"u = {_lin(a, b)}, v^{{\prime}} = e^{{{_lin(c, 0)}}}"
    else:
        form = random.choice(('x_sin', 'x_cos'))
        k = random.choice((1, 2))
        if form == 'x_sin':
            body, lo, hi = X * sp.sin(k * X), 0, PI / k
            f_tex, uv = rf"x\sin({_lin(k, 0)})" if k > 1 else r"x\sin x", rf"u = x, v^{{\prime}} = \sin({_lin(k, 0)})"
        else:
            body, lo, hi = X * sp.cos(k * X), 0, PI / (2 * k)
            f_tex, uv = rf"x\cos({_lin(k, 0)})" if k > 1 else r"x\cos x", rf"u = x, v^{{\prime}} = \cos({_lin(k, 0)})"
        record('m67_it_parts', form=form, k=k)
    value = _exact_int(body, lo, hi)
    # the slip: uv + ∫u′v (the minus made plus)
    if form in ('lin_exp', 'lin_exp_c'):
        uu, vv = (a * X + b), sp.integrate(body / (a * X + b), X)
    else:
        uu, vv = X, sp.integrate(body / X, X)
    slip = sp.simplify((uu * vv).subs(X, hi) - (uu * vv).subs(X, lo) + sp.integrate(sp.diff(uu, X) * vv, (X, lo, hi)))
    q = rf"Calculate \(\displaystyle\int_{{{tex(lo)}}}^{{{tex(hi)}}}\,{f_tex}\,dx\) by parts. Give the exact value."
    uvpart = sp.simplify((uu * vv).subs(X, hi) - (uu * vv).subs(X, lo))
    second = sp.simplify(sp.integrate(sp.diff(uu, X) * vv, (X, lo, hi)))
    s = (rf"By parts with \({uv}\), so \(u^{{\prime}} = {tex(sp.diff(uu, X))}\) and \(v = {tex(vv)}\): "
         rf"\(\displaystyle\int uv^{{\prime}} = \big[uv\big]-\int u^{{\prime}}v\). Here \(\big[{tex(uu * vv)}\big]_{{{tex(lo)}}}^{{{tex(hi)}}}"
         rf" = {tex(uvpart)}\) and \(\displaystyle\int_{{{tex(lo)}}}^{{{tex(hi)}}}{tex(sp.diff(uu, X) * vv)}\,dx = {tex(second)}\), "
         rf"so the integral is \({tex(uvpart)}-\left({tex(second)}\right) = {tex(value)}\).")
    return practice(q, s, "Choose u to differentiate (the polynomial) and v′ to integrate.", 1, key(value),
                    atype='exact_value', fmt='e.g. e − 2', answer_slips=_slips((key(slip) if slip != value else None,
                                                                              'k67.parts_sign')))


@practice_kind('K124')
def it_parts_ln(tier):
    if tier == I_:
        n = random.choice((1, 2, 3))
        body, hi = X ** n * sp.log(X), sp.E
        f_tex = rf"{'x' if n == 1 else f'x^{{{n}}}'}\ln x"
        record('m67_it_parts_ln', form='xn_ln', n=n)
        how = rf"u = \ln x, v^{{\prime}} = {'x' if n == 1 else f'x^{{{n}}}'}"
        slip = sp.simplify(sp.E ** (n + 1) / (n + 1) + (sp.E ** (n + 1) - 1) / (n + 1) ** 2)
    else:
        hi = random.choice((2, 3, sp.E, 4))
        body, f_tex = sp.log(X), r"\ln x"
        record('m67_it_parts_ln', form='ln', hi=key(hi))
        how = r"u = \ln x, v^{\prime} = 1"
        slip = hi * sp.log(hi) + hi - 1
    value = _exact_int(body, 1, hi)
    q = rf"Calculate \(\displaystyle\int_{{1}}^{{{tex(hi)}}}\,{f_tex}\,dx\) by parts. Give the exact value."
    vv = sp.integrate(body / sp.log(X), X)
    uvpart = sp.simplify((sp.log(X) * vv).subs(X, hi) - (sp.log(X) * vv).subs(X, 1))
    second = sp.simplify(sp.integrate(vv / X, (X, 1, hi)))
    s = (rf"By parts with \({how}\), so \(u^{{\prime}} = \dfrac{{1}}{{x}}\) and \(v = {tex(vv)}\): "
         rf"\(\big[{tex(vv)}\ln x\big]_{{1}}^{{{tex(hi)}}} = {tex(uvpart)}\) and \(\displaystyle\int_{{1}}^{{{tex(hi)}}}"
         rf"{tex(sp.simplify(vv / X))}\,dx = {tex(second)}\), so the integral is \({tex(uvpart)}-\left({tex(second)}\right) = "
         rf"{tex(value)}\).")
    return practice(q, s, "With ln x, take u = ln x: its derivative 1/x is simpler.", 1, key(value), atype='exact_value',
                    fmt='e.g. (e² + 1)/4', answer_slips=_slips((key(slip) if slip != value else None, 'k67.parts_sign')))


@practice_kind('K125')
def it_linear_over_linear(tier):
    while True:
        a, b, c = random.choice((1, 2, 3)), random.randint(-4, 6), random.choice((1, 2, 3))
        k = b - a * c
        if k:
            break
    hi = random.choice((1, 2, 3))
    if tier == D_:
        # a quadratic over a linear: divide first, the quotient is now a line
        p_, r_ = random.choice((1, 2)), random.randint(-3, 3)
        k = random.choice((1, 2, 3, -1, -2, 4))
        top = sp.expand((X + c) * (p_ * X + r_) + k)
        value = sp.Rational(p_ * hi * hi, 2) + r_ * hi + k * sp.log(sp.Rational(hi + c, c))
        q = rf"Calculate \(\displaystyle\int_{{0}}^{{{hi}}}\dfrac{{{_poly_tex(top)}}}{{x+{c}}}\,dx\). Give the exact value."
        s = (rf"Divide: \({_poly_tex(top)} = (x+{c})({_lin(p_, r_)}){k:+d}\), so the integrand is \({_lin(p_, r_)}"
             rf"{'+' if k > 0 else '-'}\dfrac{{{abs(k)}}}{{x+{c}}}\). A primitive is \({tex(sp.Rational(p_, 2) * X ** 2 + r_ * X)}"
             rf"{k:+d}\ln(x+{c})\), so the integral is \({tex(value)}\).").replace('+0x', '')
        record('m67_it_lol', form='quad', p=p_, r=r_, k=k, c=c, hi=hi, derived=('p', 'r', 'k'))
        slip = sp.Rational(p_ * hi * hi, 2) + r_ * hi
        return practice(q, s, "Divide the top by x + c first: a polynomial plus k/(x + c).", 1, key(value),
                        atype='exact_value', fmt='e.g. 2 + 3ln(2)', answer_slips=_slips((key(slip), 'k67.division_remainder_dropped')))
    value = a * hi + k * sp.log(sp.Rational(hi + c, c))
    q = rf"Calculate \(\displaystyle\int_{{0}}^{{{hi}}}\dfrac{{{_lin(a, b)}}}{{x+{c}}}\,dx\). Give the exact value."
    frac_part = rf"+\dfrac{{{k}}}{{x+{c}}}" if k > 0 else rf"-\dfrac{{{-k}}}{{x+{c}}}"
    s = (rf"Write the top as \({a}(x+{c}){k:+d}\): the integrand is \({a}{frac_part}\). A primitive is "
         rf"\({_lin(a, 0)}{k:+d}\ln(x+{c})\), so the integral is \({tex(value)}\).")
    record('m67_it_lol', a=a, b=b, c=c, hi=hi)
    slip = a * hi + b * sp.log(sp.Rational(hi + c, c))
    return practice(q, s, "Write the top as a(x + c) + k first.", 1, key(value), atype='exact_value',
                    fmt='e.g. 2 + 3ln(2)', answer_slips=_slips((key(slip), 'k67.split_wrong_k')))


_IT_METHODS = {
    'substitution': 'A substitution u = (the inside expression)',
    'parts': 'By parts',
    'rewrite': 'Rewrite first (split the fraction)',
    'table': 'Directly from the table of primitives',
}


@mcq_kind('K126')
def it_method(tier):
    a, b, c = random.randint(2, 5), random.randint(1, 6), random.randint(1, 4)
    task = random.choice(tuple(_IT_METHODS))      # the forms of the foundational and difficult tiers differ (map: fd)
    text = {
        'substitution': rf"\displaystyle\int x(x^2+{b})^{{{a}}}\,dx" if tier != D_ else rf"\displaystyle\int\dfrac{{\ln x}}{{x}}\,dx",
        'parts': rf"\displaystyle\int xe^{{{a}x}}\,dx" if tier != D_ else rf"\displaystyle\int x^{{{a}}}\ln x\,dx",
        'rewrite': (rf"\displaystyle\int\dfrac{{x^2+{b}}}{{x+{c}}}\,dx" if tier == D_ else
                    rf"\displaystyle\int\dfrac{{x+{b}}}{{x+{c}}}\,dx" if b != c else rf"\displaystyle\int\dfrac{{2x+{b}}}{{x+{c}}}\,dx"),
        # a sum of table rows: a substitution or a rewrite is no help here, so only one method fits
        'table': (rf"\displaystyle\int\left({a}e^{{x}}+\dfrac{{{b}}}{{x}}\right)dx" if tier != D_ else
                  rf"\displaystyle\int\left(\cos x+x^{{{a}}}\right)dx"),
    }[task]
    texts = list(_IT_METHODS.values())
    random.shuffle(texts)
    letter = 'ABCD'[texts.index(_IT_METHODS[task])]
    o = [f'{"ABCD"[i]}  {t}' for i, t in enumerate(texts)]
    q = rf"Which method starts \({text}\)?"
    s = f"{_IT_METHODS[task]}. Answer: <strong>{letter}</strong>"
    record('m67_it_method', task=task)
    return q, s, 'Look at the form: u′ times a function of u, a product to split, a fraction to rewrite, or a table row.', 1, o, letter


# =====================================================================================================================
# 5p_improper_volumes
# =====================================================================================================================

@practice_kind('K127')
def iv_infinite_end(tier):
    if tier == F_:
        p_, a = random.choice((2, 3)), 1
        body, form = X ** -p_, 'power'
        f_tex = rf"\dfrac{{1}}{{x^{{{p_}}}}}"
    elif tier == I_:
        form = random.choice(('power', 'exp'))
        if form == 'power':
            p_, a = random.choice((2, 3, 4)), random.choice((1, 2))
            body, f_tex = X ** -p_, rf"\dfrac{{1}}{{x^{{{p_}}}}}"
        else:
            p_, a = random.choice((1, 2, 3, 4)), 0
            body, f_tex = sp.exp(-p_ * X), rf"e^{{{_lin(-p_, 0)}}}"
    else:
        # by parts first: x e^{−px}, then the limit
        form = 'xexp'
        p_, a = random.choice((1, 2, 3)), 0
        body, f_tex = X * sp.exp(-p_ * X), rf"xe^{{{_lin(-p_, 0)}}}"
    value = sp.simplify(sp.integrate(body, (X, a, OO)))
    bb = sp.Symbol('b', positive=True)
    G = sp.simplify(sp.integrate(body, X))
    up_to = sp.expand(sp.integrate(body, (X, a, bb)))
    q = rf"Calculate \(\displaystyle\int_{{{a}}}^{{+\infty}}{f_tex}\,dx\). Give the exact value."
    s = ((r"By parts with \(u = x\): " if form == 'xexp' else '') +
         rf"a primitive is \({tex(G)}\), so \(\displaystyle\int_{{{a}}}^{{b}}{f_tex}\,dx = {tex(up_to)}\). As \(b\to+\infty\) the "
         rf"terms with \(b\) tend to 0, and the integral is \({tex(value)}\).")
    record('m67_iv_infinite_end', form=form, p=p_, a=a, **({'derived': ('a',)} if form == 'xexp' else {}))
    return practice(q, s, "Integrate up to b, then let b tend to +∞.", 1, key(value), atype='exact_value',
                    fmt='e.g. 1/2', answer_slips=_slips((key(-value), 'k67.improper_sign')))


@practice_kind('K130')
def iv_volume(tier):
    if tier == I_:                          # intermediate: a line, squared and expanded
        m, c = random.choice((1, 2, 3)), random.randint(0, 3)
        lo, hi = 0, random.choice((1, 2, 3))
        f, f_tex, form = m * X + c, _lin(m, c), 'line'
        record('m67_iv_volume', form=form, m=m, c=c, lo=lo, hi=hi)
    elif tier == F_:                        # foundational: a root, whose square is linear
        # the ends of the root are perfect squares, so the slip "√ not squared" is a fraction too
        while True:
            b, top = random.choice((0, 1, 4)), random.choice((1, 4, 9, 16, 25))
            hi = random.choice((1, 2, 3, 4))
            if top > b and (top - b) % hi == 0:
                break
        a, lo = (top - b) // hi, 0
        f, f_tex, form = sp.sqrt(a * X + b), rf"\sqrt{{{_lin(a, b)}}}", 'root'
        record('m67_iv_volume', form=form, a=a, b=b, lo=lo, hi=hi)
    else:
        # a parabola with a constant: the square has three terms to integrate
        k, c = random.choice((1, 2)), random.choice((1, 2, 3, -1))
        lo, hi = 0, random.choice((1, 2))
        f, f_tex, form = k * X ** 2 + c, rf"{'' if k == 1 else k}x^2{c:+d}", 'parab_c'
        record('m67_iv_volume', form=form, k=k, c=c, lo=lo, hi=hi)
    vol = sp.integrate(f ** 2, (X, lo, hi))           # in units of π
    not_sq = sp.integrate(f, (X, lo, hi))
    q = (rf"The part of the graph of \(y = {f_tex}\) from \(x = {lo}\) to \(x = {hi}\) turns about the \(x\)-axis. Find the "
         rf"volume of the solid, as a multiple of \(\pi\).")
    s = chain(rf"V", rf"\pi\displaystyle\int_{{{lo}}}^{{{hi}}}y^2\,dx",
              rf"\pi\displaystyle\int_{{{lo}}}^{{{hi}}}\left({tex(sp.expand(f ** 2))}\right)dx", rf"{tex(vol)}\pi") + '.'
    return practice(q, s, "V = π ∫ y² dx: square y first.", 1, frac_key(F(str(vol))), atype='pi_multiple',
                    fmt='e.g. 13/3 (for 13π/3)',
                    answer_slips=_slips((frac_key(F(str(not_sq))) if not_sq.is_rational else None, 'k67.volume_not_squared'),
                                        (frac_key(F(str(sp.integrate(k * k * X ** 4 + c * c, (X, lo, hi)))))
                                         if form == 'parab_c' else None, 'k67.volume_square_terms')))


@practice_kind('K132')
def iv_trapezium(tier):
    n = random.choice((2, 4)) if tier == F_ else 4
    if tier == F_:
        while True:                         # no value exactly halfway at the 2nd decimal place (a rounding tie)
            ys = [F(random.randint(5, 40), 10) for _ in range(n + 1)]
            a, h = 0, F(random.choice((1, 2, 5)), 10) * 5
            value = h / 2 * (ys[0] + ys[-1] + 2 * sum(ys[1:-1]))
            if (value * 100).denominator != 2:
                break
        xs = [a + h * i for i in range(n + 1)]
        table = table_html([('\\(x\\)',) + tuple(_dec(v) for v in xs), ('\\(f(x)\\)',) + tuple(_dec(v) for v in ys)])
        q = (rf"Use the trapezium rule with the {n} strips of the table to estimate \(\displaystyle\int_{{{_dec(xs[0])}}}^"
             rf"{{{_dec(xs[-1])}}}f(x)\,dx\). Give your answer to 2 decimal places.{table}")
        slip = h / 2 * (sum(ys) * 2)
        record('m67_iv_trapezium', form='table', h=_dec(h), ys=','.join(_dec(v) for v in ys))
        f_desc = None
    else:
        form = random.choice(('recip', 'exp_sq')) if tier == I_ else random.choice(('root_cube', 'ln'))
        a, b = 0, 1
        if form == 'recip':
            f, f_tex = 1 / (1 + X ** 2), r"\dfrac{1}{1+x^2}"
        elif form == 'exp_sq':
            f, f_tex = sp.exp(-X ** 2), r"e^{-x^2}"
        elif form == 'root_cube':
            f, f_tex = sp.sqrt(1 + X ** 3), r"\sqrt{1+x^3}"
        else:
            a, b = 1, 3
            f, f_tex = sp.log(X), r"\ln x"
        h = sp.Rational(b - a, n)
        ys = [f.subs(X, a + h * i) for i in range(n + 1)]
        value = h / 2 * (ys[0] + ys[-1] + 2 * sum(ys[1:-1]))
        slip = h / 2 * (2 * sum(ys))
        q = (rf"Use the trapezium rule with {n} strips to estimate \(\displaystyle\int_{{{a}}}^{{{b}}}{f_tex}\,dx\). Give your "
             rf"answer to 2 decimal places.")
        record('m67_iv_trapezium', form=form, n=n)
    text = rounded(value, 2)
    s = (rf"\(h = {_dec(h) if isinstance(h, F) else tex(h)}\). The trapezium rule gives \(\dfrac{{h}}{{2}}\big(y_0+y_{{{n}}}+"
         rf"2(y_1+\dots+y_{{{n - 1}}})\big)\approx {text}\).")
    s = s.replace('2(y_1+\\dots+y_{1})', '2y_1').replace('y_1+\\dots+y_{1}', 'y_1')
    return practice(q, s, "h/2 × (first + last + 2 × the others).", 1, rounded_key(text), atype='rounded',
                    fmt='e.g. 0.78', answer_slips=_slips((rounded_key(rounded(slip, 2)), 'k67.trapezium_ends_doubled')))
