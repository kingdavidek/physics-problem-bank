"""European School maths S7 5P, analysis: the second-wave kinds (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 2b).

The other kinds of the twelve 5P analysis lessons, beside the first wave in ``maths67_kinds_s7_5p_analysis.py``.
Every computed kind records the numbers its question shows with ``record('m67_...')``;
``scripts/gcse_verify/solvers_eursc67_analysis2.py`` works the answer and every named slip out again from them.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as F

import sympy as sp

from generators.eursc import maths67_kinds_s7_5p_analysis as P5
from generators.eursc.maths67_kinds import mcq_kind, practice_kind
from generators.eursc.maths67_kinds_s7_5p_analysis import _dec, _fixed_options, _lin, _poly_tex, _slips
from generators.eursc.maths67_kinds_tools import (
    D_, F_, I_, X, angle_key, angle_tex, chain, frac_key, frac_tex, key, par, rounded, rounded_key, tex,
)
from generators.eursc.maths_kinds_common import practice
from generators.shared.verify_hook import record

PI = sp.pi
OO = sp.oo


def _tex(v):
    """``tex`` with ln written \\ln\\left(...\\right), and \\ln x for ln of x alone."""
    import re
    out = re.sub(r'\\ln\{\\left\((.*?) \\right\)\}', r'\\ln\\left(\1\\right)', tex(v))
    return out.replace(r'\ln\left(x\right)', r'\ln x')


def _F(v):
    return F(str(sp.nsimplify(v)))


def _num_key(v):
    # exact values stay exact: 15/8, not 1.875 (Phase 7: these items ask for a fraction)
    return frac_key(F(v))


def _num_tex(v):
    return frac_tex(F(v))


def _shuffled(texts):
    texts = list(dict.fromkeys(texts))
    random.shuffle(texts)
    return texts


# =====================================================================================================================
# 5p_functions_review (K43, K45)
# =====================================================================================================================

@practice_kind('K43')
def fr_zeros(tier):
    if tier == F_:
        a = random.choice((1, 2, -1, 3, -2))
        roots = sorted(random.sample([v for v in range(-6, 7) if v], 3))
        f_tex = ('' if a == 1 else '-' if a == -1 else str(a)) + ''.join(rf"\left({_lin(1, -r)}\right)" for r in roots)
        ans = [sp.Integer(r) for r in roots]
        slip = (', '.join(str(-r) for r in roots), 'k67.zero_sign')
        why = r"A product is 0 when one of its factors is 0: " + ', '.join(rf"\({_lin(1, -r)} = 0\)" for r in roots)
        record('m67_fr_zeros', form='poly', a=a, r1=roots[0], r2=roots[1], r3=roots[2])
    else:
        form = random.choice(('exp', 'ln'))
        p_ = random.choice([v for v in range(-4, 6) if v])
        if form == 'exp':
            c = random.choice((2, 3, 5, 7))
            f_tex = rf"\left({_lin(1, -p_)}\right)\left(e^{{x}}-{c}\right)"
            ans = [sp.Integer(p_), sp.log(c)]
            slip = (f'{p_}, {c}', 'k67.exp_zero_ln')
            why = rf"\({_lin(1, -p_)} = 0\) gives \(x = {p_}\), and \(e^{{x}} = {c}\) gives \(x = \ln {c}\)"
            record('m67_fr_zeros', form='exp', p=p_, c=c)
        else:
            q_ = random.choice((1, 2, 3, 4))
            f_tex = rf"\left(x+{q_}\right)\ln x"
            ans = [sp.Integer(1)]
            slip = (f'{-q_}, 1', 'k67.zero_outside_domain')
            why = (rf"\(\ln x\) is defined for \(x > 0\). \(\ln x = 0\) gives \(x = 1\); \(x+{q_} = 0\) gives \(x = {-q_}\), "
                   rf"which is outside the domain")
            record('m67_fr_zeros', form='ln', q=q_)
    q = rf"Find all the \(x\)-intercepts of the graph of \(f(x) = {f_tex}\). Give exact values, separated by commas."
    s = f"{why}. The \\(x\\)-intercepts are at \\(x = " + r",\ ".join(_tex(v) for v in ans) + "\\)."
    return practice(q, s, "A product is zero when one factor is zero; check each value is in the domain.", 1,
                    ', '.join(key(v) for v in ans), atype='exact_list', fmt='e.g. −2, ln(3)', answer_slips=_slips(slip))


@practice_kind('K45')
def fr_bisection_count(tier):
    while True:
        a = random.randint(0, 3)
        w = F(random.choice((1, 2, 4)))
        eps = F(random.choice((1, 5)), random.choice((10, 100, 1000)))
        n = 0
        while w / 2 ** n >= eps:
            n += 1
        if 3 <= n <= 14 and w / 2 ** (n - 1) != eps:
            break
    b = a + w
    q = (rf"A function has a zero in \([{a},\,{_dec(b)}]\). The bisection method halves the interval at each step. After how "
         rf"many steps is the interval first shorter than \({_dec(eps)}\)?")
    s = (rf"After \(n\) steps the interval has length \(\dfrac{{{_dec(w)}}}{{2^n}}\). \(\dfrac{{{_dec(w)}}}{{2^{{{n - 1}}}}} = "
         rf"{_dec(w / 2 ** (n - 1))}\) is not shorter than \({_dec(eps)}\), but \(\dfrac{{{_dec(w)}}}{{2^{{{n}}}}} = "
         rf"{_dec(w / 2 ** n)}\) is: \(n = {n}\).")
    record('m67_bisection_count', a=a, b=_dec(b), eps=_dec(eps))
    return practice(q, s, "After n steps the length is (b − a)/2ⁿ: find the first n that makes it small enough.", 1,
                    str(n), atype='number', answer_slips=_slips((str(n - 1), 'k67.threshold_not_rounded_up')))


# =====================================================================================================================
# 5p_composite_inverse (K46, K51)
# =====================================================================================================================

def _fg_pool(tier):
    a, b = random.choice((2, 3, -2, 4)), random.randint(-5, 5)
    c = random.randint(-4, 4)
    if tier == F_:
        f = a * X + b
        g = X ** 2 + c
    else:
        f = X ** 2 - random.randint(1, 4) * X
        g = 1 / (X + random.choice((1, 2, 3)))
    return f, g


@practice_kind('K46')
def ci_value(tier):
    while True:
        f, g = _fg_pool(tier)
        a = random.randint(-3, 4)
        order = random.choice(('fg', 'gf'))
        inner, outer = (g, f) if order == 'fg' else (f, g)
        try:
            mid = inner.subs(X, a)
            val = outer.subs(X, mid)
            swapped = (g.subs(X, f.subs(X, a)) if order == 'fg' else f.subs(X, g.subs(X, a)))
        except ZeroDivisionError:
            continue
        if all(v.is_finite for v in (mid, val, swapped)) and val != swapped:
            break
    name = r'f\circ g' if order == 'fg' else r'g\circ f'
    first, second = ('g', 'f') if order == 'fg' else ('f', 'g')
    q = (rf"\(f(x) = {_tex(f)}\) and \(g(x) = {_tex(g)}\). Find \(({name})({a})\).")
    s = (rf"\(({name})({a}) = {second}\left({first}({a})\right)\): first \({first}({a}) = {_tex(mid)}\), then "
         rf"\({second}\left({_tex(mid)}\right) = {_tex(val)}\).")
    record('m67_ci_value', f=key(f), g=key(g), a=a, order=order)
    return practice(q, s, "f∘g applies g first, then f.", 1, frac_key(_F(val)), atype='fraction',
                    answer_slips=_slips((frac_key(_F(swapped)), 'k67.compose_order')))


@mcq_kind('K51')
def ci_inverse_exists(tier):
    while True:
        if tier == F_:
            h = random.randint(-3, 4)
            f = sp.expand((X - h) ** 2 + random.randint(-5, 5))
            turns = [h]
        else:
            f, r, s_, _c = P5._cubic_rs(1)
            turns = [r, s_]
        good_lo = random.choice(turns)
        if random.random() < 0.5:
            good = (good_lo, good_lo + random.randint(2, 4)) if good_lo == max(turns) else \
                (good_lo - random.randint(2, 4), good_lo) if good_lo == min(turns) else (min(turns), max(turns))
        else:
            good = (good_lo - random.randint(2, 4), good_lo) if good_lo == min(turns) else \
                (good_lo, good_lo + random.randint(2, 4)) if good_lo == max(turns) else (min(turns), max(turns))
        bad = set()
        while len(bad) < 3:
            t0 = random.choice(turns)
            lo, hi = t0 - random.randint(1, 3), t0 + random.randint(1, 3)
            if (lo, hi) != good:
                bad.add((lo, hi))
        ivs = [good] + sorted(bad)
        if len(set(ivs)) == 4:
            break
    txt = lambda iv: rf"\([{iv[0]},\,{iv[1]}]\)"           # noqa: E731
    texts = _shuffled([txt(iv) for iv in ivs])
    o, letter = _fixed_options(texts, txt(good), {txt(iv): 'k67.inverse_not_monotonic' for iv in ivs[1:]})
    q = rf"\(f(x) = {_poly_tex(f)}\). On which interval does \(f\) have an inverse function?"
    s = (rf"\(f\) has an inverse on an interval where it is strictly monotonic. \(f^{{\prime}}(x) = {_poly_tex(f.diff(X))}\) "
         rf"is 0 at \(x = {', '.join(str(t) for t in turns)}\): \(f\) turns there. Only \([{good[0]},\,{good[1]}]\) has no "
         rf"turning point inside. Answer: <strong>{letter}</strong>")
    record('m67_ci_inverse_exists', fn=key(f))
    return q, s, 'An inverse needs f strictly increasing or strictly decreasing on the whole interval.', 1, o, letter


# =====================================================================================================================
# 5p_trig_functions (K57, K60)
# =====================================================================================================================

def _wave_svg(lam, fn, a, c):
    W, H, PL, PR, PT, PB = 420, 300, 40, 16, 14, 30
    y_lo, y_hi = c - abs(lam) - 1, c + abs(lam) + 1
    y_lo, y_hi = min(y_lo, -1), max(y_hi, 1)

    def sx(x):
        return PL + x / (2 * math.pi) * (W - PL - PR)

    def sy(y):
        return H - PB - (y - y_lo) / (y_hi - y_lo) * (H - PT - PB)
    out = []
    for k in range(9):
        x = k * math.pi / 4
        out.append(f'<line x1="{sx(x):.1f}" y1="{PT}" x2="{sx(x):.1f}" y2="{H - PB}" stroke="#ddd"/>')
    for y in range(int(math.floor(y_lo)), int(math.ceil(y_hi)) + 1):
        out.append(f'<line x1="{PL}" y1="{sy(y):.1f}" x2="{W - PR}" y2="{sy(y):.1f}" stroke="#ddd"/>')
        if y != 0:
            out.append(f'<text x="{PL - 5}" y="{sy(y) + 4:.1f}" font-size="11" text-anchor="end" fill="#333">{y}</text>')
    out.append(f'<line x1="{PL}" y1="{sy(0):.1f}" x2="{W - PR}" y2="{sy(0):.1f}" stroke="#333" stroke-width="1.3"/>')
    out.append(f'<line x1="{PL}" y1="{PT}" x2="{PL}" y2="{H - PB}" stroke="#333" stroke-width="1.3"/>')
    labels = {2: 'π/2', 4: 'π', 6: '3π/2', 8: '2π'}
    for k, lab in labels.items():
        out.append(f'<text x="{sx(k * math.pi / 4):.1f}" y="{sy(0) + 14:.1f}" font-size="11" text-anchor="middle" '
                   f'fill="#333">{lab}</text>')
    f = math.sin if fn == 'sin' else math.cos
    pts = ' '.join(f'{sx(2 * math.pi * i / 240):.1f},{sy(lam * f(a * 2 * math.pi * i / 240) + c):.1f}' for i in range(241))
    out.append(f'<polyline points="{pts}" fill="none" stroke="#01696f" stroke-width="2.4"/>')
    return (f'<div style="text-align:center;margin:10px 0;"><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'style="background:#f9f8f5;border-radius:8px;display:block;margin:0 auto;max-width:100%;" role="img" '
            f'aria-label="The graph of a sine or cosine function on [0, 2π]">{"".join(out)}</svg></div>')


def _wave_tex(lam, fn, a, c):
    lam_tex = '' if lam == 1 else ('-' if lam == -1 else str(lam))
    arg = 'x' if a == 1 else f'{a}x'
    return rf"y = {lam_tex}\{fn}({arg})" + (f'{c:+d}' if c else '')


@mcq_kind('K57')
def tr_graph_match(tier):
    while True:
        fn = 'sin' if tier != D_ else random.choice(('sin', 'cos'))
        lam = random.choice((2, 3)) * (random.choice((1, -1)) if tier == D_ else 1)
        a = 1 if tier == F_ else random.choice((2, 3))
        c = random.choice((-1, 0, 1, 2)) if tier != I_ else random.choice((0, 1))
        right = rf"\({_wave_tex(lam, fn, a, c)}\)"
        wrong = {rf"\({_wave_tex(2 * lam, fn, a, c)}\)": 'k67.graph_amplitude',
                 rf"\({_wave_tex(lam, fn, a, -c)}\)" if c else rf"\({_wave_tex(lam, fn, a, abs(lam))}\)": 'k67.graph_midline'}
        if a == 1:
            wrong[rf"\({_wave_tex(lam, fn, 2, c)}\)"] = 'k67.graph_period'
        else:
            wrong[rf"\({_wave_tex(lam, fn, a + 1, c)}\)"] = 'k67.graph_period'
            wrong[rf"\({_wave_tex(lam, fn, 1, c)}\)"] = 'k67.graph_period'
        sign = rf"\({_wave_tex(-lam, fn, a, c)}\)"
        if tier == D_:
            wrong[sign] = 'k67.graph_sign'          # the cos / −cos (sin / −sin) choice is tested at this tier
        if len(set(wrong) | {right}) == len(wrong) + 1:
            break
    others = [t for t in wrong if t != sign]
    random.shuffle(others)
    texts = [right] + ([sign] if tier == D_ else []) + others
    texts = texts[:4]
    random.shuffle(texts)
    o, letter = _fixed_options(texts, right, wrong)
    svg = _wave_svg(lam, fn, a, c)
    q = f"Which equation matches this graph?{svg}"
    s = (rf"The middle line is \(y = {c}\), the graph goes \({abs(lam)}\) above and below it (amplitude \({abs(lam)}\)), and "
         rf"one full wave takes \({angle_tex(F(2, a))}\), so \(a = {a}\)"
         + ("; it starts at its highest point (cosine)" if fn == 'cos' and lam > 0 else
            "; it starts at its lowest point (−cosine)" if fn == 'cos' else
            "; it starts on the middle line going down" if lam < 0 else "; it starts on the middle line going up")
         + f". Answer: <strong>{letter}</strong>")
    record('m67_tr_graph_match', fn=fn, lam=lam, a=a, c=c, derived=('lam', 'a', 'c'))
    return q, s, 'Read the middle line, the amplitude and the length of one wave (the period 2π/a).', 1, o, letter


_TRIG_VALUES = {
    'sin': (('1/2', sp.Rational(1, 2)), ('-1/2', -sp.Rational(1, 2)), ('sqrt(2)/2', sp.sqrt(2) / 2),
            ('-sqrt(2)/2', -sp.sqrt(2) / 2), ('sqrt(3)/2', sp.sqrt(3) / 2), ('-sqrt(3)/2', -sp.sqrt(3) / 2)),
    'cos': (('1/2', sp.Rational(1, 2)), ('-1/2', -sp.Rational(1, 2)), ('sqrt(2)/2', sp.sqrt(2) / 2),
            ('-sqrt(2)/2', -sp.sqrt(2) / 2), ('sqrt(3)/2', sp.sqrt(3) / 2), ('-sqrt(3)/2', -sp.sqrt(3) / 2)),
    'tan': (('1', sp.Integer(1)), ('-1', sp.Integer(-1)), ('sqrt(3)', sp.sqrt(3)), ('-sqrt(3)', -sp.sqrt(3)),
            ('sqrt(3)/3', sp.sqrt(3) / 3)),
}


@practice_kind('K60')
def tr_equation_solve(tier):
    fn = {F_: 'sin', I_: random.choice(('cos', 'tan')), D_: random.choice(('sin', 'cos'))}[tier]
    pool = [v for v in _TRIG_VALUES[fn] if (tier != F_ or v[1] > 0)]
    m_key, m = random.choice(pool)
    if tier == D_:
        # a double angle: u = 2x runs over [0, 4π], so the circle is used twice
        pool = [v for v in pool if abs(v[1]) != 1]
        m_key, m = random.choice(pool)
        sols = sorted(sp.solveset(P5._TRIG[fn](2 * X) - m, X, sp.Interval(0, 2 * PI)), key=float)
        ts = [_F(v / PI) for v in sols]
        q = (rf"Solve \(\{fn}(2x) = {tex(m)}\) for \(x\) in \([0,\,2\pi]\). Give the solutions as multiples of \(\pi\), "
             rf"separated by commas.")
        base = sorted(sp.solveset(P5._TRIG[fn](X) - m, X, sp.Interval(0, 2 * PI)), key=float)
        us = sorted(set(list(base) + [b + 2 * PI for b in base]), key=float)
        s = (rf"Put \(u = 2x\): \(u\) runs over \([0,\,4\pi]\), so take the solutions of \(\{fn} u = {tex(m)}\) in two full "
             rf"turns: \(u = " + r",\ ".join(angle_tex(_F(u / PI)) for u in us) + r"\). Halve them: \(x = "
             + r",\ ".join(angle_tex(t) for t in ts) + r"\).")
        record('m67_tr_equation_solve', form='double', fn=fn, m=m_key)
        half = [t for t in ts if t <= 1]
        return practice(q, s, "Solve for u = 2x over two full turns, then divide by 2.", 1,
                        ', '.join(angle_key(t) for t in ts), atype='exact_list', fmt='e.g. π/12, 5π/12',
                        answer_slips=_slips((', '.join(angle_key(t) for t in half), 'k67.trig_double_one_turn')))
    sols = sorted(sp.solveset(P5._TRIG[fn](X) - m, X, sp.Interval(0, 2 * PI)), key=float)
    ts = [_F(v / PI) for v in sols]
    q = rf"Solve \(\{fn} x = {tex(m)}\) for \(x\) in \([0,\,2\pi]\). Give the solutions as multiples of \(\pi\), separated by commas."
    other = {'sin': r"\(\pi-\alpha\)", 'cos': r"\(2\pi-\alpha\)", 'tan': r"\(\alpha+\pi\)"}[fn]
    s = (rf"On the unit circle there are two angles with \(\{fn} x = {tex(m)}\) in a full turn: one angle \(\alpha\) and "
         rf"{other}, brought into \([0,\,2\pi]\). The solutions are \(" + r",\ ".join(angle_tex(t) for t in ts) + r"\).")
    record('m67_tr_equation_solve', fn=fn, m=m_key)
    return practice(q, s, "Find one angle with the unit circle, then the other one in the full turn.", 1,
                    ', '.join(angle_key(t) for t in ts), atype='exact_list', fmt='e.g. π/6, 5π/6',
                    answer_slips=_slips((angle_key(ts[0]), 'k67.trig_one_solution')))


# =====================================================================================================================
# 5p_exp_log_functions (K66, K67)
# =====================================================================================================================

@practice_kind('K66')
def el_quadratic_in_ex(tier):
    while True:
        if tier == D_:
            # one value of X is negative and has to be rejected: the edge case comes at the upper tier
            r1, r2 = random.choice((2, 3, 4, 5, 6)), -random.choice((1, 2, 3, 4))
        else:
            r1, r2 = random.sample((2, 3, 4, 5, 6, 7), 2)
        b, c = -(r1 + r2), r1 * r2
        if b != 0:
            break
    pos = sorted(v for v in (r1, r2) if v > 0)
    ans = [sp.log(v) for v in pos]
    q = rf"Solve \(e^{{2x}}{'+' if b > 0 else '-'}{abs(b) if abs(b) != 1 else ''}e^{{x}}{c:+d} = 0\). Give exact values, separated by commas."
    s = (rf"Put \(X = e^{{x}}\): \(X^2{'+' if b > 0 else '-'}{abs(b) if abs(b) != 1 else ''}X{c:+d} = 0\), so \(X = {r1}\) or "
         rf"\(X = {r2}\). " + ''.join(rf"\(e^{{x}} = {v}\) gives \(x = \ln {v}\). " for v in pos)
         + (rf"\(e^{{x}} = {min(r1, r2)}\) has no solution, since \(e^{{x}} > 0\)." if min(r1, r2) < 0 else ''))
    record('m67_el_quad', b=b, c=c)
    return practice(q, s, "Put X = eˣ, solve the quadratic, then go back with x = ln X (X > 0 only).", 1,
                    ', '.join(key(v) for v in ans), atype='exact_list', fmt='e.g. ln(2), ln(3)',
                    answer_slips=_slips((', '.join(str(v) for v in pos), 'k67.ex_substitution_back')))


@practice_kind('K67')
def el_ln_equation(tier):
    if tier == I_:
        a, b = random.choice((1, 2, 3, -1)), random.randint(-5, 5)
        k = random.choice((1, 2, 3, -1))
        x = (sp.exp(k) - b) / a
        lhs = rf"\ln\left({_lin(a, b)}\right)"
        q = rf"Solve \({lhs} = {k}\). Give the exact value of \(x\)."
        s = rf"Undo ln with \(e\): \({_lin(a, b)} = e^{{{k}}}\), so \(x = {_tex(x)}\)."
        record('m67_el_ln_eq', form='single', a=a, b=b, k=k)
        slip = (key(sp.Rational(k - b, a)), 'k67.ln_undo_with_exp')
    else:
        while True:
            p_, q_ = random.sample(range(-4, 6), 2)
            x0 = random.randint(max(-p_, -q_) + 1, max(-p_, -q_) + 5)
            c = (x0 + p_) * (x0 + q_)
            other = -(p_ + q_) - x0                         # the two roots of (x + p)(x + q) = c add up to −(p + q)
            if other + p_ <= 0 or other + q_ <= 0:
                break
        x = sp.Integer(x0)
        lhs = rf"\ln\left({_lin(1, p_)}\right)+\ln\left({_lin(1, q_)}\right)"
        q = rf"Solve \({lhs} = \ln {c}\)."
        s = (rf"The domain needs \({_lin(1, p_)} > 0\) and \({_lin(1, q_)} > 0\), so \(x > {max(-p_, -q_)}\). Then "
             rf"\(\left({_lin(1, p_)}\right)\left({_lin(1, q_)}\right) = {c}\) gives \(x = {x0}\) or \(x = {other}\); "
             rf"only \(x = {x0}\) is in the domain.")
        record('m67_el_ln_eq', form='sum', p=p_, q=q_, c=c)
        slip = (str(other), 'k67.ln_outsider_kept')
    return practice(q, s, "Use the rules of ln, undo ln with e, and check the domain.", 1, key(x), atype='exact_value',
                    fmt='e.g. (e² − 3)/2', answer_slips=_slips(slip))


# =====================================================================================================================
# 5p_limits_growth (K73, K78)
# =====================================================================================================================

def _limit_tex(point, body):
    to = {'+oo': r'+\infty', '-oo': r'-\infty'}.get(point, str(point))
    return rf"\displaystyle\lim_{{x\to {to}}}{body}"


def _flat(t):
    """Single-digit powers without braces (x^2), so that a fraction reads as one in plain text."""
    import re
    return re.sub(r'\^\{(-?\s?\w)\}', lambda m: '^' + m.group(1).replace(' ', '') if len(m.group(1).replace(' ', '')) == 1
                  else '^{' + m.group(1) + '}', t)


def _limit_option(kind, point, top, bottom):
    if kind == 'q':
        body = r'\dfrac{' + _flat(_poly_tex(top)) + '}{' + _flat(_poly_tex(bottom)) + '}'
    else:
        # a product as it is written by hand: 2x², (x + 4)e^{−x}
        first = _flat(_tex(top)) if top.is_Number else r'\left(' + _flat(_tex(top)) + r'\right)'
        body = first + _flat(_tex(bottom))
    return r'\(' + _limit_tex(point, body) + r'\)'


@mcq_kind('K73')
def lim_indeterminate(tier):
    r = random.randint(1, 4)
    k = random.randint(1, 5)
    indeterminate = [
        ('q', '+oo', X ** 2 + k, r * X + k + 1),                     # ∞/∞
        ('q', str(r), X ** 2 - r * r, X - r),                         # 0/0
        ('p', '+oo', X + k, sp.exp(-X)),                              # ∞ × 0
    ]
    definite = [
        ('q', '+oo', sp.Integer(k), X ** 2 + 1),                      # k/∞ → 0
        ('q', '+oo', X ** 2 + k, sp.Integer(r + 1)),                 # ∞/number
        ('p', '+oo', X + k, sp.exp(X)),                              # ∞ × ∞
        ('q', '0', X + k, X ** 2 + r),                                # a number over a number
        ('p', '+oo', sp.Integer(k + 1), X ** 2),                     # number × ∞
    ]
    # foundational: a quotient (∞/∞ or 0/0); intermediate: the product 0 × ∞, the form a quotient test misses
    indeterminate = indeterminate[:2] if tier == F_ else indeterminate[2:]
    right = random.choice(indeterminate)
    others = random.sample(definite, 3)
    options = [_limit_option(o_[0], o_[1], o_[2], o_[3]) for o_ in [right] + others]
    texts = _shuffled(options)
    o, letter = _fixed_options(texts, options[0], {t: 'k67.not_indeterminate' for t in options[1:]})
    q = "Which of these limits is an indeterminate form, before any working?"
    s = (r"Work out the limit of each part. In " + options[0] + " the parts give "
         + {('q', True): r"\(\dfrac{\infty}{\infty}\)", ('q', False): r"\(\dfrac{0}{0}\)", ('p', True): r"\(\infty\times 0\)"}
         [(right[0], right[1] == '+oo')]
         + r", which says nothing about the limit. The others give a number or \(\pm\infty\) at once. Answer: "
         + f"<strong>{letter}</strong>")
    record('m67_lim_indeterminate', kind=right[0], point=right[1], top=key(right[2]), bottom=key(right[3]),
           derived=('point',))
    return q, s, 'Find the limits of the top and the bottom (or of the two factors): ∞/∞, 0/0 and 0 × ∞ need more work.', \
        1, o, letter


_LIM_METHODS = {
    'powers': 'Divide by the highest power of x (or keep the leading terms)',
    'factorise': 'Factorise and cancel the common factor (x − a) of the top and the bottom',
    'growth': 'Use compared growth: eˣ beats every power of x',
    'conjugate': 'Multiply by the conjugate expression',
}


@mcq_kind('K78')
def lim_method(tier):
    method = random.choice(tuple(_LIM_METHODS))
    r, k = random.randint(1, 4), random.randint(2, 6)
    if method == 'powers':
        top, bottom, point = 3 * X ** 2 + k * X, random.randint(1, 5) * X ** 2 - 1, '+oo'
        body = rf"\dfrac{{{_poly_tex(top)}}}{{{_poly_tex(bottom)}}}"
        expr = top / bottom
    elif method == 'factorise':
        top, bottom, point = sp.expand((X - r) * (X + k)), sp.expand((X - r) * (X + 1)), str(r)
        body = rf"\dfrac{{{_poly_tex(top)}}}{{{_poly_tex(bottom)}}}"
        expr = top / bottom
    elif method == 'growth':
        n = random.choice((2, 3, 5))
        expr, point = X ** n / sp.exp(X), '+oo'
        body = rf"\dfrac{{x^{{{n}}}}}{{e^{{x}}}}"
    else:
        expr, point = sp.sqrt(X + k) - sp.sqrt(X), '+oo'
        body = rf"\left(\sqrt{{x+{k}}}-\sqrt{{x}}\right)"
    texts = list(_LIM_METHODS.values())
    random.shuffle(texts)
    letter = 'ABCD'[texts.index(_LIM_METHODS[method])]
    o = [f'{"ABCD"[i]}  {t}' for i, t in enumerate(texts)]
    q = rf"Which method finds \({_limit_tex(point, body)}\)?"
    why = {'powers': 'It is a quotient of polynomials as x → ∞: the highest powers decide',
           'factorise': f'The top and the bottom are both 0 at x = {r}: the common factor (x − {r}) cancels',
           'growth': 'It is a power of x against eˣ: compared growth decides',
           'conjugate': 'It is a difference of square roots that both tend to ∞: the conjugate turns it into a quotient'}[method]
    s = f"{why}. Answer: <strong>{letter}</strong>"
    record('m67_lim_method', expr=key(expr), point=point)
    return q, s, 'Look at the kind of expression and where x goes.', 1, o, letter


# =====================================================================================================================
# 5p_asymptotes (K79, K81, K83)
# =====================================================================================================================

@practice_kind('K79')
def as_vertical_x(tier):
    while True:
        p_, c, q_ = random.sample([v for v in range(-6, 7) if v], 3)
        top = sp.expand((X - p_) * (X + q_))
        bottom = sp.expand((X - p_) * (X - c))
        if -q_ != c:
            break
    q = rf"Find the vertical asymptote of \(f(x) = \dfrac{{{_poly_tex(top)}}}{{{_poly_tex(bottom)}}}\). Give the value \(c\) in \(x = c\)."
    s = (rf"Factorise: \(f(x) = \dfrac{{{P5._fac(p_)}{P5._fac(-q_)}}}{{{P5._fac(p_)}{P5._fac(c)}}} = "
         rf"\dfrac{{{_lin(1, q_)}}}{{{_lin(1, -c)}}}\) for \(x\neq {p_}\). At \(x = {p_}\) the bracket cancels (a hole); at "
         rf"\(x = {c}\) the bottom is 0 and the top is not: the asymptote is \(x = {c}\).")
    record('m67_as_vertical', p=p_, c=c, q=q_, derived=('p', 'c', 'q'))
    return practice(q, s, "Cancel the common factor first: only a zero of the bottom that is left gives an asymptote.", 1,
                    str(c), atype='number', answer_slips=_slips((str(p_), 'k67.asymptote_hole_kept')))


@mcq_kind('K81')
def as_hole_or_asymptote(tier):
    p_, c = random.sample([v for v in range(-5, 6) if v], 2)
    k = random.choice([v for v in range(-4, 5) if v not in (-p_, -c)])
    kind = random.choice(('hole', 'asymptote'))
    a = p_ if kind == 'hole' else c
    top = sp.expand((X - p_) * (X + k))
    bottom = sp.expand((X - p_) * (X - c))
    texts = [f'A hole: f(x) has a finite limit at x = {a}', f'A vertical asymptote x = {a}',
             f'Neither: f is defined at x = {a}']
    right = texts[0] if kind == 'hole' else texts[1]
    notes = {texts[0]: 'k67.hole_vs_asymptote', texts[1]: 'k67.asymptote_hole_kept',
             texts[2]: 'k67.denominator_zero_undefined'}
    o, letter = _fixed_options(texts, right, notes)
    q = (rf"\(f(x) = \dfrac{{{_poly_tex(top)}}}{{{_poly_tex(bottom)}}}\). The bottom is 0 at \(x = {a}\). What does the graph "
         rf"have there?")
    if kind == 'hole':
        lim = sp.Rational(p_ + k, p_ - c)
        s = (rf"\(x-{par(p_)}\) is a factor of the top and of the bottom; it cancels: \(f(x) = \dfrac{{{_lin(1, k)}}}"
             rf"{{{_lin(1, -c)}}}\) for \(x\neq {p_}\), which tends to \({tex(lim)}\). A hole. Answer: <strong>{letter}</strong>")
    else:
        s = (rf"At \(x = {c}\) the bottom is 0 but the top is \({tex(top.subs(X, c))}\neq 0\): \(f\) tends to \(\pm\infty\). "
             rf"An asymptote. Answer: <strong>{letter}</strong>")
    record('m67_as_hole', top=key(top), bottom=key(bottom), a=a)
    return q, s, 'If the top is 0 too, the factor cancels (a hole); if not, there is an asymptote.', 1, o, letter


@mcq_kind('K83')
def as_position(tier):
    a, c = random.choice((1, 2, 3, -2)), random.choice((1, 2, 3))
    b, d = random.randint(-6, 6), random.choice([v for v in range(-6, 7) if v])
    if tier == I_:                                 # difficult: an oblique asymptote, found by division first
        top, bottom = a * X + b, c * X + d
        asym = sp.Rational(a, c)
        asym_tex = rf"y = {tex(asym)}"
        form = 'horizontal'
    else:
        m, p_ = random.choice((1, 2, -1)), random.randint(-3, 3)
        r = random.choice([v for v in range(-5, 6) if v])
        top, bottom = sp.expand((m * X + p_) * (X - d) + r), X - d
        asym = m * X + p_
        asym_tex = rf"y = {_poly_tex(asym)}"
        form = 'oblique'
    gap = sp.simplify(top / bottom - asym)
    sign = sp.sign(sp.limit(gap * X, X, OO))
    if sign == 0:
        return as_position(tier)
    texts = ['Above the asymptote', 'Below the asymptote', 'On the asymptote']
    right = texts[0] if sign > 0 else texts[1]
    o, letter = _fixed_options(texts, right, {texts[0]: 'k67.position_sign', texts[1]: 'k67.position_sign',
                                              texts[2]: 'k67.position_sign'})
    q = (rf"\(f(x) = \dfrac{{{_poly_tex(top)}}}{{{_poly_tex(bottom)}}}\) has the asymptote \({asym_tex}\) as "
         rf"\(x\to+\infty\). For large \(x\), where is the curve?")
    s = (rf"\(f(x)-\left({_poly_tex(asym)}\right) = {_tex(sp.together(gap))}\), which is "
         rf"{'positive' if sign > 0 else 'negative'} for large \(x\): the curve is {'above' if sign > 0 else 'below'} the "
         rf"asymptote. Answer: <strong>{letter}</strong>")
    record('m67_as_position', top=key(top), bottom=key(bottom), form=form)
    return q, s, 'Look at the sign of f(x) minus the asymptote for large x.', 1, o, letter


# =====================================================================================================================
# 5p_function_study (K88, K91)
# =====================================================================================================================

@practice_kind('K88')
def fs_tangent(tier):
    if tier == F_:
        while True:
            f = random.choice((1, 2, -1)) * X ** 2 + random.randint(-5, 5) * X + random.randint(-5, 5)
            a = sp.Integer(random.randint(-3, 3))
            if sp.diff(f, X).subs(X, a) != 0:
                break
    elif tier == I_:
        k = random.choice((2, 3, -1, 1))
        f = sp.exp(k * X)
        a = sp.Integer(random.choice((0, 1)))
    else:
        k = random.choice((1, 2, 3))
        f = k * sp.log(X)
        a = random.choice((sp.Integer(1), sp.E, sp.Integer(2)))
    m = sp.diff(f, X).subs(X, a)
    y0 = f.subs(X, a)
    line = sp.expand(m * (X - a) + y0)
    q = rf"Find the equation of the tangent to the graph of \(f(x) = {_tex(f)}\) at \(x = {_tex(a)}\)."
    m_tex = '' if m == 1 else ('-' if m == -1 else _tex(m))
    s = (rf"\(f^{{\prime}}(x) = {_tex(sp.diff(f, X))}\), so the slope is \(m = {_tex(m)}\), and \(f({_tex(a)}) = {_tex(y0)}\). "
         + chain('y', rf"{m_tex}\left({_tex(X - a)}\right)+{_tex(y0)}".replace('+-', '-'), _tex(line)) + '.')
    record('m67_fs_tangent', fn=key(f), a=key(a))
    return practice(q, s, "y = f′(a)(x − a) + f(a).", 1, key(line), atype='expression', fmt='e.g. y = 2x − 5',
                    answer_slips=_slips((key(sp.expand(m * (X - a))) if y0 != 0 else None, 'k67.tangent_point_forgotten')))


@practice_kind('K91')
def fs_global_interval(tier):
    while True:
        form = 'x2exp' if tier == D_ else random.choice(('xexp', 'xlnx'))     # x²eˣ: two stationary points to compare
        if form == 'xexp':
            k = random.choice((1, 2))
            f = X * sp.exp(-X / k) if k != 1 else X * sp.exp(-X)
            lo, hi = 0, random.choice((2, 3, 4)) * k
            want = 'greatest'
        elif form == 'xlnx':
            k = random.choice((1, 2))
            f = X - k * sp.log(X)
            lo, hi = sp.Integer(1), random.choice((sp.E, sp.E ** 2, sp.Integer(4)))
            want = 'least'
        else:
            k = 1
            f = X ** 2 * sp.exp(X)
            lo, hi = random.choice((-4, -3)), random.choice((0, 1))
            want = random.choice(('greatest', 'least'))
        crit = [c_ for c_ in sp.solve(sp.diff(f, X), X) if c_.is_real and lo < c_ < hi]
        cands = [lo, hi] + crit
        vals = {c_: sp.simplify(f.subs(X, c_)) for c_ in cands}
        pick = max if want == 'greatest' else min
        best_x = pick(cands, key=lambda c_: float(vals[c_]))
        if crit and len({float(v) for v in vals.values()}) == len(vals):
            break
    best = vals[best_x]
    q = rf"Find the {want} value of \(f(x) = {_tex(f)}\) on \(\left[{_tex(lo)},\,{_tex(hi)}\right]\). Give the exact value."
    s = (rf"\(f^{{\prime}}(x) = {_tex(sp.factor(sp.diff(f, X)))}\), which is 0 at \(x = "
         + ', '.join(_tex(c_) for c_ in crit) + r"\) inside the interval. Compare: "
         + ', '.join(rf"\(f\left({_tex(c_)}\right) = {_tex(vals[c_])}\)" for c_ in cands)
         + rf". The {want} value is \({_tex(best)}\).")
    record('m67_fs_global', fn=key(f), lo=key(lo), hi=key(hi), want=want)
    # the stationary points of the asked nature, an end included: forgetting the ends gives the best of these
    stat = [c_ for c_ in sp.solve(sp.diff(f, X), X) if c_.is_real and lo <= c_ <= hi]
    d2 = sp.diff(f, X, 2)
    local = [sp.simplify(f.subs(X, c_)) for c_ in stat if (d2.subs(X, c_) < 0) == (want == 'greatest')]
    local_best = pick(local, key=float) if local else best
    return practice(q, s, "Compare f at the stationary points inside the interval and at the two ends.", 1, key(best),
                    atype='exact_value', fmt='e.g. 1/e',
                    answer_slips=_slips((key(local_best) if local_best != best else None, 'k67.global_ends_forgotten')))


# =====================================================================================================================
# 5p_optimisation (K99, K101)
# =====================================================================================================================

_BOX_SHEETS = ((8, 5), (16, 10), (24, 15), (9, 24), (32, 20), (18, 48))


@practice_kind('K99')
def op_box(tier):
    if tier == I_:
        a = random.choice((6, 12, 18, 24, 30, 36))
        b = a
    else:
        a, b = random.choice(_BOX_SHEETS)
    V = X * (a - 2 * X) * (b - 2 * X)
    crit = [c_ for c_ in sp.solve(sp.diff(V, X), X) if 0 < c_ < F(min(a, b), 2)]
    x0 = crit[0]
    best = V.subs(X, x0)
    sheet = rf"a square sheet of side \({a}\) cm" if a == b else rf"a rectangular sheet \({a}\) cm by \({b}\) cm"
    q = (rf"Squares of side \(x\) cm are cut from the corners of {sheet}, and the sides are folded up to make an open box. "
         rf"Find the largest possible volume of the box, in cm³.")
    s = (rf"\(V(x) = x({a}-2x)({b}-2x)\) for \(0 < x < {_num_tex(F(min(a, b), 2))}\). \(V^{{\prime}}(x) = "
         rf"{_poly_tex(sp.expand(sp.diff(V, X)))}\) is 0 at \(x = {_tex(x0)}\) in that interval (signs \(+\) then \(-\)). The "
         rf"largest volume is \(V\left({_tex(x0)}\right) = {_tex(best)}\) cm³.")
    record('m67_op_box', a=a, b=b)
    return practice(q, s, "V(x) = x(a − 2x)(b − 2x): solve V′(x) = 0 inside the possible values of x.", 1,
                    _num_key(_F(best)), atype='fraction', answer_slips=_slips((_num_key(_F(x0)), 'k67.extremum_x_not_value')))


@practice_kind('K101')
def op_tangent_triangle(tier):
    c = random.choice((4, 9, 12, 16))
    t = random.choice([v for v in (1, 2, 3) if v * v < c])
    y0 = c + t * t                          # where the tangent meets the y-axis
    x0 = F(c + t * t, 2 * t)                # and the x-axis
    area = F(1, 2) * x0 * y0
    q = (rf"The tangent to \(y = {c}-x^2\) at \(x = {t}\) cuts the two axes. Find the area of the triangle it makes with "
         rf"the axes.")
    s = (rf"The slope is \(-2\times {t} = {-2 * t}\) and the point is \(({t},\,{c - t * t})\), so the tangent is "
         rf"\(y = {_poly_tex(sp.expand(-2 * t * (X - t) + c - t * t))}\). It meets the \(y\)-axis at \({y0}\) and the "
         rf"\(x\)-axis at \({frac_tex(x0)}\): the area is \(\dfrac{{1}}{{2}}\times {frac_tex(x0)}\times {y0} = {frac_tex(area)}\).")
    record('m67_op_tangent_triangle', c=c, t=t)
    return practice(q, s, "Write the tangent, find where it meets each axis, then use ½ × base × height.", 1,
                    frac_key(area), atype='fraction', fmt='e.g. 169/4',
                    answer_slips=_slips((frac_key(2 * area), 'k67.triangle_half_area')))


# =====================================================================================================================
# 5p_primitives (K105, K108, K111)
# =====================================================================================================================

def _trig_term(c, fn, a):
    c = F(c)
    lead = '' if c == 1 else ('-' if c == -1 else frac_tex(c))
    return rf"{lead}\{fn}({'' if a == 1 else a}x)"


@mcq_kind('K105')
def pr_check(tier):
    a = random.choice((2, 3, 4, 5))
    if tier == F_:
        fn = random.choice(('cos', 'sin', 'exp'))
    else:
        fn = 'power'
    if fn == 'cos':
        f_tex = rf"\cos({a}x)"
        right = _trig_term(F(1, a), 'sin', a)
        wrong = {_trig_term(-a, 'sin', a): 'k67.primitive_derivative', _trig_term(1, 'sin', a): 'k67.primitive_factor_missing',
                 _trig_term(a, 'sin', a): 'k67.primitive_times_a'}
        rec = {'form': 'cos', 'a': a}
    elif fn == 'sin':
        f_tex = rf"\sin({a}x)"
        right = _trig_term(F(-1, a), 'cos', a)
        wrong = {_trig_term(a, 'cos', a): 'k67.primitive_derivative', _trig_term(-1, 'cos', a): 'k67.primitive_factor_missing',
                 _trig_term(-a, 'cos', a): 'k67.primitive_times_a'}
        rec = {'form': 'sin', 'a': a}
    elif fn == 'exp':
        f_tex = rf"e^{{{a}x}}"
        right = rf"\frac{{1}}{{{a}}}e^{{{a}x}}"
        wrong = {rf"{a}e^{{{a}x}}": 'k67.primitive_times_a', rf"e^{{{a}x}}": 'k67.primitive_factor_missing',
                 rf"\frac{{1}}{{{a + 1}}}e^{{{a + 1}x}}": 'k67.primitive_power_rule'}
        rec = {'form': 'exp', 'a': a}
    else:
        b, n = random.choice((1, -1, 3, 5)), random.choice((2, 3, 4))
        inner = _lin(a, b)
        f_tex = rf"({inner})^{{{n}}}"
        right = rf"\frac{{1}}{{{a * (n + 1)}}}({inner})^{{{n + 1}}}"
        wrong = {rf"\frac{{1}}{{{n + 1}}}({inner})^{{{n + 1}}}": 'k67.primitive_factor_missing',
                 (rf"{n * a}({inner})^{{{n - 1}}}" if n > 2 else rf"{n * a}({inner})"): 'k67.primitive_derivative',
                 (('' if F(a, n + 1) == 1 else frac_tex(F(a, n + 1))) + rf"({inner})^{{{n + 1}}}"): 'k67.primitive_times_a'}
        rec = {'form': 'power', 'a': a, 'b': b, 'n': n}
    texts = _shuffled([rf"\({right}\)"] + [rf"\({t_}\)" for t_ in wrong])
    o, letter = _fixed_options(texts, rf"\({right}\)", {rf"\({t_}\)": n_ for t_, n_ in wrong.items()})
    q = rf"Which function is a primitive of \(f(x) = {f_tex}\)?"
    if fn == 'power':
        why = (rf"the chain rule brings out the factors \({n + 1}\) and \({a}\), which the \(\frac{{1}}{{{a * (n + 1)}}}\) "
               rf"cancels")
    else:
        why = rf"the chain rule brings out the factor \({a}\), which the \(\frac{{1}}{{{a}}}\) cancels"
    s = rf"Differentiate \({right}\): {why}, and it gives back \({f_tex}\). Answer: <strong>{letter}</strong>"
    record('m67_pr_check', **rec)
    return q, s, 'Differentiate each option: the primitive gives f back exactly.', 1, o, letter


@practice_kind('K108')
def pr_reverse_chain_value(tier):
    n = random.choice((2, 3, 4, 5))
    if tier == I_:
        k, form = 1, 'x'
        f = X * (X ** 2 + 1) ** n
        f_tex = rf"x(x^2+1)^{{{n}}}"
        G = ((X ** 2 + 1) ** (n + 1)) / (2 * (n + 1))
        slipG = ((X ** 2 + 1) ** (n + 1)) / (n + 1)
    else:
        k = random.choice((1, 2, 3))
        form = random.choice(('x', 'x2'))
        if form == 'x':
            f = X * (X ** 2 + k) ** n
            f_tex = rf"x(x^2+{k})^{{{n}}}"
            G = ((X ** 2 + k) ** (n + 1)) / (2 * (n + 1))
            slipG = ((X ** 2 + k) ** (n + 1)) / (n + 1)
        else:
            f = X ** 2 * (X ** 3 + k) ** n
            f_tex = rf"x^2(x^3+{k})^{{{n}}}"
            G = ((X ** 3 + k) ** (n + 1)) / (3 * (n + 1))
            slipG = ((X ** 3 + k) ** (n + 1)) / (n + 1)
    value = _F(G.subs(X, 1) - G.subs(X, 0))
    slip = _F(slipG.subs(X, 1) - slipG.subs(X, 0))
    q = rf"\(F\) is the primitive of \(f(x) = {f_tex}\) with \(F(0) = 0\). Find \(F(1)\)."
    u = 'x^2' if form == 'x' else 'x^3'
    s = (rf"With \(u = {u}+{k}\), \(f\) is \(\dfrac{{1}}{{{2 if form == 'x' else 3}}}u^{{\prime}}u^{{{n}}}\), so the primitives "
         rf"are \({_tex(sp.factor(G))}+C\). \(F(0) = 0\) fixes \(C\), and \(F(1) = {_num_tex(value)}\).")
    record('m67_pr_reverse', form=form, n=n, k=k)
    return practice(q, s, "Spot u′·uⁿ: the primitive is uⁿ⁺¹/(n + 1), with a factor for the missing part of u′.", 1,
                    _num_key(value), atype='fraction',
                    answer_slips=_slips((_num_key(slip), 'k67.reverse_chain_factor' if form == 'x' else
                                         'k67.reverse_chain_factor_n')))


@practice_kind('K111')
def pr_find_k(tier):
    if tier == I_:
        m = random.choice([v for v in range(-5, 7) if v not in (0, 1)])     # (x)e^x would print oddly
        a, b, c = 1, 1, m
        F_tex, f_tex = r"(x+k)e^{x}", rf"({_lin(1, m)})e^{{x}}"
    else:
        a, b = random.choice((1, 2, 3)), random.choice((2, 3, -1, -2))
        k0 = random.choice([v for v in range(-4, 5) if v])
        c = a + b * k0
        F_tex = rf"({_lin(a, 0)}+k)e^{{{_lin(b, 0)}}}"
        f_tex = rf"({_lin(a * b, c)})e^{{{_lin(b, 0)}}}"
    k = F(c - a, b)
    q = rf"For which value of \(k\) is \(F(x) = {F_tex}\) a primitive of \(f(x) = {f_tex}\)?"
    def _c(v):
        return '' if v == 1 else ('-' if v == -1 else str(v))

    def _pm(v):
        return ('+' if v > 0 else '-') + _c(abs(v))
    e_tex = rf"e^{{{_lin(b, 0)}}}"
    s = (rf"\(F^{{\prime}}(x) = {_c(a)}{e_tex}{_pm(b)}({_lin(a, 0)}+k){e_tex}\) "
         rf"\(= ({_lin(a * b, 0)}+{a}{_pm(b)}k){e_tex}\). Comparing with \(f\): \({a}{_pm(b)}k = {c}\), so "
         rf"\(k = {_num_tex(k)}\).").replace('+-', '-')
    record('m67_pr_find_k', a=a, b=b, c=c, derived=('a', 'b'))
    return practice(q, s, "Differentiate F with the product rule and compare it with f.", 1, _num_key(k), atype='fraction',
                    answer_slips=_slips((_num_key(F(c, b)), 'k67.product_rule_term_missing')))


# =====================================================================================================================
# 5p_definite_integral (K113, K115, K119)
# =====================================================================================================================

@practice_kind('K113')
def di_exact(tier):
    form = 'uprime' if tier == D_ else random.choice(('exp', 'recip', 'cos'))      # u′/u needs the form spotted first
    a = random.choice((2, 3))
    if form == 'exp':
        f, lo, hi = sp.exp(a * X), 0, random.choice((1, 2))
        f_tex = rf"e^{{{a}x}}"
        slip_f = a * a * sp.exp(a * X)                       # the integral of a·e^{ax}·a: times a, not divided
    elif form == 'recip':
        b = random.choice((1, 3, 5))
        f, lo, hi = 1 / (a * X + b), 0, random.choice((1, 2))
        f_tex = rf"\dfrac{{1}}{{{_lin(a, b)}}}"
        slip_f = a * a / (a * X + b)
    elif form == 'cos':
        f, lo, hi = sp.cos(a * X), 0, PI / (2 * a) if random.random() < 0.5 else PI / (3 * a)
        f_tex = rf"\cos({a}x)"
        slip_f = a * a * sp.cos(a * X)
    else:
        a, b = 2, random.choice((1, 2, 3))                  # u = x² + b, u′ = 2x: the 2 shown is the a recorded
        f, lo, hi = 2 * X / (X ** 2 + b), 0, random.choice((1, 2))
        f_tex = rf"\dfrac{{2x}}{{x^2+{b}}}"
        slip_f = None
    value = sp.simplify(sp.integrate(f, (X, lo, hi)))
    q = rf"Calculate \(\displaystyle\int_{{{_tex(lo)}}}^{{{_tex(hi)}}}{f_tex}\,dx\). Give the exact value."
    G = sp.integrate(f, X)
    g_lo = sp.simplify(G.subs(X, lo))
    lo_part = '' if g_lo == 0 else (rf"-\left({_tex(g_lo)}\right)" if (g_lo.is_Add or g_lo.could_extract_minus_sign())
                                    else rf"-{_tex(g_lo)}")
    s = (rf"A primitive is \(F(x) = {_tex(G)}\). The integral is \(F\left({_tex(hi)}\right)-F\left({_tex(lo)}\right) = "
         rf"{_tex(G.subs(X, hi))}{lo_part} = {_tex(value)}\).")
    record('m67_di_exact', form=form, a=a, b=(b if form in ('recip', 'uprime') else 0), lo=key(lo), hi=key(hi))
    slip = sp.simplify(sp.integrate(slip_f, (X, lo, hi))) if slip_f is not None else None
    hint = ("The top is the derivative of the bottom: a primitive of u′/u is ln u; then F(b) − F(a)." if form == 'uprime'
            else "Find a primitive (divide by the factor a of the inside), then F(b) − F(a).")
    return practice(q, s, hint, 1, key(value),
                    atype='exact_value', fmt='e.g. (e² − 1)/2',
                    answer_slips=_slips((key(slip) if slip is not None else None, 'k67.primitive_times_a')))


@practice_kind('K115')
def di_odd(tier):
    a = random.choice((1, 2, 3))
    form = random.choice(('cubic', 'linear_cubic'))
    k = random.choice((1, 4, 9))
    f = X ** 3 - k * X if form == 'cubic' else random.choice((2, 3)) * X ** 3
    if tier == F_:
        value = sp.integrate(f, (X, -a, a))
        q = rf"Calculate \(\displaystyle\int_{{-{a}}}^{{{a}}}\left({_poly_tex(f)}\right)dx\)."
        s = (rf"\(f(-x) = -f(x)\): \(f\) is odd, so the parts on \([-{a},\,0]\) and \([0,\,{a}]\) cancel. The integral is "
             rf"\({value}\).")
        slip = 2 * sp.integrate(f, (X, 0, a))
        note = 'k67.odd_doubled'
        want = 'integral'
    else:
        zeros = [z for z in sorted(sp.solve(f, X), key=float) if 0 < z < a]
        edges = [0] + zeros + [a]
        value = 2 * sum(abs(sp.integrate(f, (X, lo_, hi_))) for lo_, hi_ in zip(edges, edges[1:]))
        q = rf"Find the area between the graph of \(f(x) = {_poly_tex(f)}\) and the \(x\)-axis from \(x = -{a}\) to \(x = {a}\)."
        pieces = [sp.integrate(f, (X, lo_, hi_)) for lo_, hi_ in zip(edges, edges[1:])]
        half = sum(abs(v) for v in pieces)
        split = ('' if not zeros else
                 rf" \(f\) changes sign at \(x = {zeros[0]}\), so split there: \(\displaystyle\int_0^{{{zeros[0]}}}f = "
                 rf"{_num_tex(_F(pieces[0]))}\) and \(\displaystyle\int_{{{zeros[0]}}}^{{{a}}}f = {_num_tex(_F(pieces[1]))}\), "
                 rf"an area of \({_num_tex(_F(abs(pieces[0])))}+{_num_tex(_F(abs(pieces[1])))} = {_num_tex(_F(half))}\).")
        s = (rf"\(f\) is odd: its graph has a centre of symmetry at O, so the area is twice the area from 0 to {a}."
             + (split if zeros else rf" From 0 to {a}, \(f\) keeps one sign: an area of \({_num_tex(_F(half))}\).")
             + rf" The area is \(2\times {_num_tex(_F(half))} = {_num_tex(_F(value))}\).")
        slip = sp.Integer(0)
        note = 'k67.area_signed'
        want = 'area'
    record('m67_di_odd', fn=key(f), a=a, want=want)
    return practice(q, s, "For an odd function the integral from −a to a is 0; an area counts both halves as positive.",
                    1, _num_key(_F(value)), atype='fraction', answer_slips=_slips((_num_key(_F(slip)), note)))


@practice_kind('K119')
def di_unknown_end(tier):
    while True:
        p_, b = random.choice((2, 4, 6, 1, 3)), random.randint(2, 6)
        c = random.randint(-3, 4)
        f = p_ * X + c
        k = sp.integrate(f, (X, 0, b))
        roots = sp.solve(sp.integrate(f, (X, 0, sp.Symbol('t'))) - k, sp.Symbol('t'))
        other = [r for r in roots if r != b]
        if k > 0 and other and other[0] < 0:
            break
    q = rf"Find the number \(b > 0\) for which \(\displaystyle\int_{{0}}^{{b}}\left({_poly_tex(f)}\right)dx = {_num_tex(_F(k))}\)."
    G = sp.integrate(f, X)
    s = (rf"\(\displaystyle\int_{{0}}^{{b}}\left({_poly_tex(f)}\right)dx = {_poly_tex(G.subs(X, sp.Symbol('b')))}\). Setting "
         rf"it equal to \({_num_tex(_F(k))}\) gives \(b = {b}\) or \(b = {_tex(other[0])}\); only \(b = {b}\) is positive.")
    record('m67_di_unknown_end', p=p_, c=c, k=_num_key(_F(k)))
    return practice(q, s, "Integrate with b as the upper end, set it equal to the value, solve, and keep b > 0.", 1,
                    str(b), atype='number', answer_slips=_slips((_num_key(_F(other[0])), 'k67.unknown_end_negative')))


# =====================================================================================================================
# 5p_integration_techniques (K123)
# =====================================================================================================================

@practice_kind('K123')
def it_parts_twice(tier):
    form = random.choice(('plus', 'minus'))
    c = random.choice((1, 2))
    f = X ** 2 * sp.exp(X) if form == 'plus' else X ** 2 * sp.exp(-X)
    value = sp.simplify(sp.integrate(f, (X, 0, c)))
    G = sp.integrate(f, X)
    f_tex = r"x^2e^{x}" if form == 'plus' else r"x^2e^{-x}"
    q = rf"Calculate \(\displaystyle\int_{{0}}^{{{c}}}{f_tex}\,dx\) by parts. Give the exact value."
    s = (rf"By parts twice (\(u = x^2\), then \(u = 2x\)): a primitive is \({_tex(sp.factor(G))}\). The integral is "
         rf"\({_tex(value)}\).")
    record('m67_it_parts2', form=form, c=c)
    if form == 'plus':
        wrongG = (X ** 2 + 2 * X + 2) * sp.exp(X)           # the second part added, not subtracted
    else:
        wrongG = (X ** 2 - 2 * X + 2) * -sp.exp(-X)
    slip = sp.simplify(wrongG.subs(X, c) - wrongG.subs(X, 0))
    return practice(q, s, "∫uv′ = uv − ∫u′v, twice: the second integral is subtracted each time.", 1, key(value),
                    atype='exact_value', fmt='e.g. e − 2',
                    answer_slips=_slips((key(slip) if sp.simplify(slip - value) != 0 else None, 'k67.parts_sign')))


# =====================================================================================================================
# 5p_improper_volumes (K128, K129, K131, K133, K134)
# =====================================================================================================================

def _conv_text(v):
    return 'It diverges to +∞' if v is None else rf"It converges to \({frac_tex(v)}\)"


@mcq_kind('K128')
def iv_converges(tier):
    end = random.choice(('inf', 'zero'))
    p_ = random.choice((F(-2), F(-3), F(-3, 2), F(-1, 2), F(2), F(-5, 2), F(-1, 3), F(1, 2)) if end == 'inf' else
                       (F(-2), F(-3), F(-3, 2), F(-1, 2), F(-5, 2), F(-1, 3)))     # p ≥ 0 on [0, 1] is not improper
    if end == 'inf':
        conv = p_ < -1
        value = F(-1) / (p_ + 1) if conv else None
        wrong_value = F(1) / (p_ + 1) if conv else F(-1) / (p_ + 1)
        integral = r"\displaystyle\int_{1}^{+\infty}"
    else:
        conv = p_ > -1
        value = F(1) / (p_ + 1) if conv else None
        wrong_value = -F(1) / (p_ + 1) if conv else F(1) / (p_ + 1)
        integral = r"\displaystyle\int_{0}^{1}"
    right = _conv_text(value)
    if conv:
        notes = {_conv_text(None): 'k67.improper_other_end', _conv_text(wrong_value): 'k67.improper_sign'}
    else:
        notes = {_conv_text(wrong_value): 'k67.improper_dropped_infinity'}
        if wrong_value > 0:
            notes[_conv_text(-wrong_value)] = 'k67.improper_dropped_infinity'
        else:
            notes[_conv_text(-wrong_value)] = 'k67.improper_dropped_infinity'
    texts = _shuffled([right] + [t_ for t_ in notes if t_ != right])
    if len(texts) < 3:
        return iv_converges(tier)
    o, letter = _fixed_options(texts, right, notes)
    p_tex = frac_tex(p_)
    q = rf"What happens to \({integral}x^{{{p_tex}}}\,dx\)?"
    prim = rf"\dfrac{{x^{{{frac_tex(p_ + 1)}}}}}{{{frac_tex(p_ + 1)}}}"
    s = (rf"A primitive is \({prim}\). "
         + (rf"As \(x\to+\infty\), \(x^{{{frac_tex(p_ + 1)}}}\) " if end == 'inf' else rf"As \(x\to 0^+\), \(x^{{{frac_tex(p_ + 1)}}}\) ")
         + ("tends to 0, so the integral converges" if conv else r"tends to \(+\infty\), so the integral diverges")
         + (rf", to \({frac_tex(value)}\)" if conv else '') + f". Answer: <strong>{letter}</strong>")
    record('m67_iv_converges', p=frac_key(p_), end=end)
    return q, s, 'At +∞, xᵖ needs p < −1; at 0, it needs p > −1.', 1, o, letter


@practice_kind('K129')
def iv_asymptote_end(tier):
    form = 'third' if tier == D_ else 'half'         # the cube root needs the fractional power 1/3: one more step
    if form == 'half':
        r = random.choice((1, 2, 3, 4, 5))
        a, p_ = r * r, F(-1, 2)
        value = 2 * r
        f_tex = r"\dfrac{1}{\sqrt{x}}"
    else:
        r = random.choice((1, 2, 3))
        a, p_ = r ** 3, F(-2, 3)
        value = 3 * r
        f_tex = r"\dfrac{1}{\sqrt[3]{x^2}}"
    q = (rf"\(f(x) = {f_tex}\) has an asymptote at \(x = 0\). Calculate \(\displaystyle\int_{{0}}^{{{a}}}f(x)\,dx\).")
    s = (rf"\(f(x) = x^{{{frac_tex(p_)}}}\) has the primitive \(\dfrac{{x^{{{frac_tex(p_ + 1)}}}}}{{{frac_tex(p_ + 1)}}}\). "
         rf"Integrate from \(t\) to \({a}\) and let \(t\to 0^+\): \(t^{{{frac_tex(p_ + 1)}}}\to 0\), so the integral is "
         rf"\({value}\).")
    record('m67_iv_asym_end', p=frac_key(p_), a=a)
    slip = F(r) / p_                                   # a^(p+1) divided by the old power p
    return practice(q, s, "Integrate from t to a, then let t tend to 0.", 1, str(value), atype='number',
                    answer_slips=_slips((_num_key(slip), 'k67.primitive_old_power')))


@practice_kind('K131')
def iv_solid(tier):
    form = random.choice(('cone', 'sphere')) if tier == I_ else random.choice(('sphere', 'cap'))
    if form == 'cone':
        r, h = random.choice((2, 3, 4, 6)), random.choice((3, 4, 5, 6, 9))
        f, lo, hi = sp.Rational(r, h) * X, 0, h
        q = (rf"The line \(y = {_tex(f)}\) from \(x = 0\) to \(x = {h}\) turns about the \(x\)-axis and makes a cone. Find "
             rf"its volume by integration, as a multiple of \(\pi\).")
        rec = {'form': form, 'r': r, 'h': h}
    elif form == 'sphere':
        R = random.choice((1, 2, 3, 4, 5, 6))
        f, lo, hi = sp.sqrt(R * R - X ** 2), -R, R
        q = (rf"The semicircle \(y = \sqrt{{{R * R}-x^2}}\) turns about the \(x\)-axis and makes a sphere. Find its volume "
             rf"by integration, as a multiple of \(\pi\).")
        rec = {'form': form, 'R': R}
    else:
        R = random.choice((3, 4, 5, 6))
        a = random.randint(1, R - 1)
        f, lo, hi = sp.sqrt(R * R - X ** 2), a, R
        q = (rf"The part of \(y = \sqrt{{{R * R}-x^2}}\) from \(x = {a}\) to \(x = {R}\) turns about the \(x\)-axis and makes "
             rf"a cap of a sphere. Find its volume, as a multiple of \(\pi\).")
        rec = {'form': form, 'R': R, 'a': a}
    vol = sp.integrate(sp.expand(f ** 2), (X, lo, hi))
    s = chain('V', rf"\pi\displaystyle\int_{{{lo}}}^{{{hi}}}y^2\,dx", rf"\pi\displaystyle\int_{{{lo}}}^{{{hi}}}"
              rf"\left({_poly_tex(sp.expand(f ** 2))}\right)dx", rf"{frac_tex(_F(vol))}\pi") + '.'
    record('m67_iv_solid', **rec, derived=('r', 'R'))
    slip = None
    if form == 'cone':
        slip = _F(sp.integrate(f, (X, lo, hi)))
    return practice(q, s, "V = π ∫ y² dx between the ends.", 1, frac_key(_F(vol)), atype='pi_multiple',
                    fmt='e.g. 36 (for 36π)', answer_slips=_slips((frac_key(slip) if slip is not None else None,
                                                                   'k67.volume_not_squared')))


_RECT_FUNCS = {'recip': (1 / (1 + X ** 2), r"\dfrac{1}{1+x^2}", 0, 1), 'exp_sq': (sp.exp(-X ** 2), r"e^{-x^2}", 0, 1),
               'root_cube': (sp.sqrt(1 + X ** 3), r"\sqrt{1+x^3}", 0, 1), 'ln': (sp.log(X), r"\ln x", 1, 3)}


@practice_kind('K133')
def iv_rectangles(tier):
    form = random.choice(tuple(_RECT_FUNCS))
    f, f_tex, a, b = _RECT_FUNCS[form]
    n = 4 if tier == F_ else random.choice((4, 5))
    side = random.choice(('left', 'right'))
    h = sp.Rational(b - a, n)
    xs = [a + h * k for k in (range(n) if side == 'left' else range(1, n + 1))]
    value = h * sum(f.subs(X, x_) for x_ in xs)
    other_xs = [a + h * k for k in (range(1, n + 1) if side == 'left' else range(n))]
    other = h * sum(f.subs(X, x_) for x_ in other_xs)
    text = rounded(value, 3)
    q = (rf"Estimate \(\displaystyle\int_{{{a}}}^{{{b}}}{f_tex}\,dx\) with {n} rectangles of equal width, each as high as "
         rf"the function at the {side} end of its strip. Give the answer to 3 decimal places.")
    s = (rf"\(h = {_tex(h)}\); the heights are \(f\) at \(x = " + ', '.join(_tex(x_) for x_ in xs)
         + rf"\). The estimate is \(h\) times their sum \(\approx {text}\).")
    record('m67_iv_rect', form=form, n=n, side=side)
    return practice(q, s, "h × (the sum of the heights at the chosen ends).", 1, rounded_key(text), atype='rounded',
                    fmt='e.g. 0.845', answer_slips=_slips((rounded_key(rounded(other, 3)), 'k67.rect_wrong_ends')))


@mcq_kind('K134')
def iv_over_under(tier):
    rule = random.choice(('left', 'right')) if tier == I_ else random.choice(('trapezium', 'middle'))   # concavity, not slope
    fn = random.choice(('exp', 'exp_neg', 'sqrt', 'recip', 'square'))
    f, f_tex, a, b = {'exp': (sp.exp(X), r"e^{x}", 0, 2), 'exp_neg': (sp.exp(-X), r"e^{-x}", 0, 2),
                      'sqrt': (sp.sqrt(X), r"\sqrt{x}", 1, 4), 'recip': (1 / X, r"\dfrac{1}{x}", 1, 3),
                      'square': (X ** 2, r"x^2", 0, 3)}[fn]
    up = sp.diff(f, X).subs(X, (a + b) / 2) > 0
    convex = sp.diff(f, X, 2).subs(X, (a + b) / 2) > 0
    if rule == 'left':
        big = not up
        why = f"f is {'increasing' if up else 'decreasing'}, so each left rectangle is {'below' if up else 'above'} the curve"
    elif rule == 'right':
        big = up
        why = f"f is {'increasing' if up else 'decreasing'}, so each right rectangle is {'above' if up else 'below'} the curve"
    elif rule == 'trapezium':
        big = convex
        why = f"f is {'convex' if convex else 'concave'}, so each chord is {'above' if convex else 'below'} the curve"
    else:
        big = not convex
        why = (f"f is {'convex' if convex else 'concave'}, so each centred rectangle is "
               f"{'below' if convex else 'above'} the curve on the whole (the tangent at the middle lies under a convex "
               f"curve)")
    texts = ['It is too big', 'It is too small', 'It is exact']
    right = texts[0] if big else texts[1]
    o, letter = _fixed_options(texts, right, {texts[0]: 'k67.estimate_side', texts[1]: 'k67.estimate_side',
                                              texts[2]: 'k67.estimate_side'})
    name = {'left': 'left rectangles', 'right': 'right rectangles', 'trapezium': 'the trapezium rule',
            'middle': 'centred rectangles'}[rule]
    q = rf"\(\displaystyle\int_{{{a}}}^{{{b}}}{f_tex}\,dx\) is estimated with {name}. Is the estimate too big or too small?"
    s = f"On \\([{a},\\,{b}]\\), {why}: the estimate is too {'big' if big else 'small'}. Answer: <strong>{letter}</strong>"
    record('m67_iv_over_under', fn=key(f), a=a, b=b, rule=rule)
    return q, s, 'Rectangles: look at whether f rises or falls. Trapezia and centred rectangles: convex or concave.', \
        1, o, letter
