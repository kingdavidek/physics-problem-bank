"""European School maths S7 3P, analysis: the first-wave kinds (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 3a).

The 3P course works with the GDC and gives values to 3 significant figures unless a question says otherwise. Every
computed kind records the numbers its question shows with ``record('m67_...')``;
``scripts/gcse_verify/solvers_eursc67_3p_analysis.py`` (and, where the maths is the same as in 5P,
``solvers_eursc67_analysis.py``) works the answer and every named slip out again from them. Where a 3P line asks for
the same calculation as a 5P one (a definite integral of a polynomial, combining integrals, an area split at a zero),
the 3P kind serves the 5P generator.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as F

import sympy as sp

from generators.eursc import maths67_kinds_s7_5p_analysis as P5
from generators.eursc.maths67_kinds import mcq_kind, practice_kind
from generators.eursc.maths67_kinds_s7_5p_analysis import (_coeffs, _cubic_rs, _dec, _fac, _poly_tex, _slips, outside_text,
                                                        typed_extreme)
from generators.eursc.maths67_kinds_tools import (
    D_, F_, I_, X, chain, frac_key, frac_tex, key, par, rounded, rounded_key, set_key, set_tex, sig3, tex,
)
from generators.eursc.maths_kinds_common import practice, table_html
from generators.shared.verify_hook import record

OO = sp.oo
T_ = sp.Symbol('t', real=True)


def _R(v):
    v = F(v)
    return sp.Rational(v.numerator, v.denominator)


def _F(v):
    """A SymPy rational as a Fraction."""
    return F(str(sp.nsimplify(v)))


def _terminates(v):
    d = F(v).denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1


def _num_key(v):
    """An exact number as the lessons write it: a decimal when it ends (2.25), else a fraction (7/3)."""
    v = F(v)
    return _dec(v) if _terminates(v) and len(_dec(v)) <= 8 else frac_key(v)


def _num_tex(v):
    v = F(v)
    return _dec(v) if _terminates(v) and len(_dec(v)) <= 8 else frac_tex(v)


def _gdc(value):
    """A GDC value to 3 significant figures: (key, text)."""
    t = sig3(value)
    return rounded_key(t), t


def _tex(v):
    """``tex`` with ln written \\ln\\left(...\\right) rather than SymPy's \\ln{\\left(... \\right)}."""
    import re
    return re.sub(r'\\ln\{\\left\((.*?) \\right\)\}', r'\\ln\\left(\1\\right)', tex(v))


def _ln_tex(v):
    """ln of a positive rational in TeX: \\ln 5, \\ln\\left(\\frac{5}{2}\\right)."""
    v = F(v)
    return rf"\ln {v.numerator}" if v.denominator == 1 else rf"\ln\left({frac_tex(v)}\right)"


# ---------------------------------------------------------------------------------------------------------------------
# Drawn graphs (decision G8): a function or a velocity-time graph on a grid, as SVG
# ---------------------------------------------------------------------------------------------------------------------

def _tick(v):
    v = F(v).limit_denominator(1000)
    return str(v.numerator) if v.denominator == 1 else _dec(v)


def _plot_svg(pts, x_lo, x_hi, y_lo, y_hi, *, x_step=1, y_step=1, hline=None, ends=True, labels=('x', 'y'),
              aria='A graph'):
    """``pts``: [(x, y), ...] along the curve (floats). A grid every step, the numbers on the axes, the end points
    as dots, and a dashed line y = ``hline`` if given."""
    W, H, PL, PR, PT, PB = 420, 340, 44, 40, 16, 36

    def sx(x):
        return PL + (x - x_lo) / (x_hi - x_lo) * (W - PL - PR)

    def sy(y):
        return H - PB - (y - y_lo) / (y_hi - y_lo) * (H - PT - PB)
    out = []
    xs = [x_lo + i * x_step for i in range(int(round((x_hi - x_lo) / x_step)) + 1)]
    ys = [y_lo + i * y_step for i in range(int(round((y_hi - y_lo) / y_step)) + 1)]
    for x in xs:
        out.append(f'<line x1="{sx(x):.1f}" y1="{PT}" x2="{sx(x):.1f}" y2="{H - PB}" stroke="#ddd"/>')
    for y in ys:
        out.append(f'<line x1="{PL}" y1="{sy(y):.1f}" x2="{W - PR}" y2="{sy(y):.1f}" stroke="#ddd"/>')
    ax_y = sy(0) if y_lo <= 0 <= y_hi else H - PB
    ax_x = sx(0) if x_lo <= 0 <= x_hi else PL
    out.append(f'<line x1="{PL}" y1="{ax_y:.1f}" x2="{W - PR}" y2="{ax_y:.1f}" stroke="#333" stroke-width="1.3"/>')
    out.append(f'<line x1="{ax_x:.1f}" y1="{PT}" x2="{ax_x:.1f}" y2="{H - PB}" stroke="#333" stroke-width="1.3"/>')
    for x in xs:
        if x != 0:
            out.append(f'<text x="{sx(x):.1f}" y="{min(ax_y + 14, H - 4):.1f}" font-size="11" text-anchor="middle" '
                       f'fill="#333">{_tick(x)}</text>')
    for y in ys:
        if y != 0:
            out.append(f'<text x="{ax_x - 5:.1f}" y="{sy(y) + 4:.1f}" font-size="11" text-anchor="end" fill="#333">'
                       f'{_tick(y)}</text>')
    out.append(f'<text x="{ax_x - 5:.1f}" y="{ax_y + 14:.1f}" font-size="11" text-anchor="end" fill="#333">0</text>')
    out.append(f'<text x="{W - PR + 6}" y="{ax_y + 4:.1f}" font-size="12" fill="#333" '
               f'font-style="italic">{labels[0]}</text>')
    out.append(f'<text x="{ax_x + 6:.1f}" y="{PT + 10}" font-size="12" fill="#333" font-style="italic">{labels[1]}</text>')
    if hline is not None:
        out.append(f'<line x1="{PL}" y1="{sy(hline):.1f}" x2="{W - PR}" y2="{sy(hline):.1f}" stroke="#a13544" '
                   f'stroke-width="1.6" stroke-dasharray="6,4"/>')
    path = ' '.join(f'{sx(x):.1f},{sy(y):.1f}' for x, y in pts)
    out.append(f'<polyline points="{path}" fill="none" stroke="#01696f" stroke-width="2.4"/>')
    if ends:
        for x, y in (pts[0], pts[-1]):
            out.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="4" fill="#01696f"/>')
    return (f'<div style="text-align:center;margin:10px 0;"><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'style="background:#f9f8f5;border-radius:8px;display:block;margin:0 auto;max-width:100%;" role="img" '
            f'aria-label="{aria}">{"".join(out)}</svg></div>')


def _curve(f, x_lo, x_hi, n=160):
    fn = sp.lambdify(X, f)
    return [(x_lo + (x_hi - x_lo) * i / n, float(fn(x_lo + (x_hi - x_lo) * i / n))) for i in range(n + 1)]


def _cubic_drawn(m=None):
    """A cubic whose graph turns at r and s = r + 2, at the heights d + 2m and d − 2m (or the other way round), and is
    at height d at x = r + 1: every value at a whole x near the turns is a whole number. (f, r, s, m, d, sign)"""
    r = random.randint(-3, 1)
    s_ = r + 2
    m = m or random.choice((1, 2))
    d = random.randint(-2, 2)
    sign = random.choice((1, -1))
    g = X ** 3 - 3 * (r + 1) * X ** 2 + 3 * r * s_ * X          # g′ = 3(x − r)(x − s), g(r) − g(r + 1) = 2
    f = sp.expand(sign * m * (g - g.subs(X, r + 1)) + d)
    return f, r, s_, m, d, sign


def _y_window(values):
    lo, hi = min(min(values), 0), max(max(values), 0)
    return int(math.floor(lo)) - 1, int(math.ceil(hi)) + 1


def _roots_in(f, lo, hi):
    return sorted({float(v) for v in sp.real_roots(sp.Poly(f, X)) if lo - 1e-12 <= float(v) <= hi + 1e-12})


# =====================================================================================================================
# 3p_functions_review
# =====================================================================================================================

@practice_kind('K201')
def fr3_read_graph(tier):
    if tier == F_:
        a = random.choice((1, -1))
        h = random.randint(-2, 2)
        k = random.randint(-3, 1) if a > 0 else random.randint(-1, 3)
        x_lo, x_hi = h - random.choice((1, 2, 3)), h + random.choice((1, 2, 3))
        f = sp.expand(a * (X - h) ** 2 + k)
        form, want = 'quadratic', 'range'
        values = [f.subs(X, x_lo), f.subs(X, x_hi), sp.Integer(k)]
        turns = [h]
    else:
        f, r, s_, m, d, sign = _cubic_drawn(1)
        x_lo, x_hi = r - 1, s_ + 1
        form = 'cubic'
        want = random.choice(('range', 'increasing', 'decreasing'))
        values = [f.subs(X, v) for v in (x_lo, r, s_, x_hi)]
        turns = [r, s_]
    lo_v, hi_v = min(values), max(values)
    y_lo, y_hi = _y_window([lo_v, hi_v])
    svg = _plot_svg(_curve(f, x_lo, x_hi), x_lo, x_hi, y_lo, y_hi, y_step=1 if y_hi - y_lo <= 14 else 2,
                    aria='The graph of a function on a closed interval')
    if want == 'range':
        ans = sp.Interval(lo_v, hi_v)
        slip = (set_key(sp.Interval(x_lo, x_hi)), 'k67.range_domain_swapped')
        q = f"Here is the graph of a function \\(f\\), drawn for all of its domain. Give the range of \\(f\\).{svg}"
        s = (rf"The lowest point of the graph has \(y = {lo_v}\) and the highest has \(y = {hi_v}\), so the range is "
             rf"\({set_tex(ans)}\).")
        hint = "The range is read on the y-axis: from the lowest to the highest point of the graph."
    else:
        r, s_ = turns
        middle = sp.Interval(r, s_)
        outside = sp.Union(sp.Interval(x_lo, r), sp.Interval(s_, x_hi))
        up_in_middle = sign < 0
        ans = middle if (want == 'increasing') == up_in_middle else outside
        other = outside if ans == middle else middle
        slip = (set_key(other), 'k67.graph_up_down_swapped')
        q = (f"Here is the graph of a function \\(f\\), drawn for all of its domain. Where is \\(f\\) {want}? Give an "
             f"interval or a union of intervals, with closed brackets and the ends read on the \\(x\\)-axis.{svg}")
        s = (rf"The graph turns at \(x = {r}\) and \(x = {s_}\). It goes {'up' if want == 'increasing' else 'down'} on "
             rf"\({set_tex(ans)}\).")
        hint = "Read the x-values where the graph turns, and follow it from left to right."
    record('m67_fr3_read_graph', form=form, want=want, lo=x_lo, hi=x_hi, **_coeffs(f),
           derived=tuple(_coeffs(f)) + ('lo', 'hi'))
    return practice(q, s, hint, 1, set_key(ans), atype='interval', fmt='e.g. [−2, 3]', answer_slips=_slips(slip))


@practice_kind('K202')
def fr3_solutions_graph(tier):
    while True:
        f, r, s_, m, d, sign = _cubic_drawn()
        x_lo, x_hi = random.choice(((r - 1, r + 1), (r - 1, s_), (r - 1, s_ + 1), (r, s_ + 1), (r + 1, s_ + 1)))
        special = {d - 2 * m, d + 2 * m, d}
        if tier == I_:
            # k at a turning value: the line touches the graph there, which counts once
            k = random.choice(sorted(v for v in (d - 2 * m, d + 2 * m) if any(
                abs(float(f.subs(X, z)) - v) < 1e-9 for z in (r, s_) if x_lo < z < x_hi)) or [None])
            if k is None:
                continue
        else:
            k = random.choice([v for v in range(d - 2 * m - 1, d + 2 * m + 2) if v not in special])
        n = len(_roots_in(f - k, x_lo, x_hi))
        zeros = len(_roots_in(f, x_lo, x_hi))
        if n > 0 or random.random() < 0.2:
            break
    values = [f.subs(X, v) for v in range(x_lo, x_hi + 1)] + [k]
    y_lo, y_hi = _y_window(values)
    svg = _plot_svg(_curve(f, x_lo, x_hi), x_lo, x_hi, y_lo, y_hi, hline=k if tier == F_ else None,
                    aria='The graph of a function on a closed interval')
    line = f" The dashed line is \\(y = {k}\\)." if tier == F_ else ''
    q = (f"Here is the graph of a function \\(f\\), drawn for all of its domain.{line} How many solutions does the "
         f"equation \\(f(x) = {k}\\) have?{svg}")
    s = (rf"Draw the horizontal line \(y = {k}\) and count the points where it meets the graph: there "
         rf"{'is' if n == 1 else 'are'} {n}.")
    record('m67_fr3_solutions_graph', k=k, lo=x_lo, hi=x_hi, **_coeffs(f), derived=tuple(_coeffs(f)) + ('lo', 'hi'))
    return practice(q, s, "Count the points where the horizontal line y = k meets the graph.", 1, str(n),
                    atype='number', answer_slips=_slips((str(zeros) if zeros != n else None, 'k67.graph_count_zeros')))


@practice_kind('K203')
def fr3_average_rate(tier):
    if tier == F_:
        a, b = random.choice((1, 2, 3, 5)), random.randint(0, 6)
        f = a * X ** 2 + b * X
        t1, t2 = sorted(random.sample(range(0, 9), 2))
        name, var, unit = 's', 't', ' m/s'
        q = (rf"A car has travelled \(s(t) = {tex(f.subs(X, T_))}\) metres after \(t\) seconds. Find its average speed "
             rf"from \(t = {t1}\) to \(t = {t2}\), in m/s.")
    elif tier == D_:
        # backwards: the end of the interval from the average rate
        while True:
            al, be, ga = random.choice((1, 2, -1, 3)), random.randint(-5, 5), random.randint(-5, 5)
            a0, b0 = random.randint(-2, 2), random.randint(1, 6)
            if b0 > a0:
                break
        f = al * X ** 2 + be * X + ga
        R = al * (a0 + b0) + be
        q = (rf"For \(f(x) = {_poly_tex(f)}\), the average rate of change from \(x = {a0}\) to \(x = b\) (with \(b>{a0}\)) is "
             rf"\({R}\). Find \(b\).")
        s = (rf"\(\dfrac{{f(b)-f({a0})}}{{b-{par(a0)}}} = {R}\). For this quadratic, \(f(b)-f({a0}) = (b{-a0:+d})"
             rf"\left({al if al != 1 else ''}(b{a0:+d}){be:+d}\right)\), so \({al if al != 1 else ''}(b{a0:+d}){be:+d} = {R}\) and "
             rf"\(b = {b0}\).").replace('+0)', ')').replace('{-1}(', '-(')
        record('m67_fr3_average_rate', form='find_b', a=a0, r=R, fn=key(f), derived=('fn',))
        return practice(q, s, "Write the average rate with b in it and solve for b.", 1, str(b0), atype='fraction',
                        answer_slips=_slips((str(R) if R != b0 else None, 'k67.rate_value_for_end')))
    else:
        lead = random.choice((1, -1, 2))
        f = sp.expand(lead * X ** 3 + random.randint(-4, 4) * X ** 2 + random.randint(-5, 5) * X + random.randint(-5, 5))
        t1, t2 = sorted(random.sample(range(-3, 5), 2))
        name, var, unit = 'f', 'x', ''
        q = rf"Find the average rate of change of \(f(x) = {_poly_tex(f)}\) from \(x = {t1}\) to \(x = {t2}\)."
    v1, v2 = _F(f.subs(X, t1)), _F(f.subs(X, t2))
    rate = (v2 - v1) / (t2 - t1)
    s = chain(rf"\dfrac{{{name}({t2})-{name}({t1})}}{{{t2}-{par(t1)}}}",
              rf"\dfrac{{{frac_tex(v2)}-{frac_tex(v1) if v1 >= 0 else '(' + frac_tex(v1) + ')'}}}{{{t2 - t1}}}",
              _num_tex(rate)) + f"{unit}."
    record('m67_fr3_average_rate', t1=t1, t2=t2, fn=key(f))
    slip = (_num_key(v2 - v1) if t2 - t1 != 1 else None, 'k67.rate_not_divided')
    return practice(q, s, f"Divide the change in {name} by the change in {var}.", 1, _num_key(rate), atype='fraction',
                    answer_slips=_slips(slip))


@practice_kind('K205')
def fr3_differentiate(tier):
    if tier == F_:
        f = random.choice((2, 3, 4, -1, 5)) * X ** 2 + random.choice([v for v in range(-9, 10) if v]) * X
    elif tier == I_:
        f = (random.choice((1, 2, -2, 4)) * X ** 3 + random.choice([v for v in range(-6, 7) if v]) * X ** 2
             + random.randint(-9, 9) * X)
    else:
        # a product to expand first
        p_, q_, r_, s_ = random.choice((1, 2, 3)), random.choice((1, -2, 3, -4)), random.choice((1, -1, 2)), random.choice((2, -3, 5))
        f = sp.expand((p_ * X + q_) * (r_ * X ** 2 + s_))
    c = random.choice([v for v in range(-9, 10) if v]) if tier != D_ else 0
    f = sp.expand(f + c)
    d = sp.expand(f.diff(X))
    if tier == D_:
        q = rf"Differentiate \(f(x) = ({P5._lin(p_, q_)})({'' if r_ == 1 else '-' if r_ == -1 else r_}x^2{s_:+d})\)."
        s = (rf"Expand first: \(f(x) = {_poly_tex(f)}\). Then term by term: \(f^{{\prime}}(x) = {_poly_tex(d)}\).")
        record('m67_fr3_differentiate', fn=key(f), derived=('fn',))
        wrong = sp.expand(p_ * 2 * r_ * X)                   # the derivatives of the two brackets multiplied
        return practice(q, s, "Expand the brackets first, then differentiate term by term.", 1, key(d),
                        atype='expression', fmt='e.g. 6x − 4', answer_slips=_slips((key(wrong), 'k67.derivative_product_of_derivatives')))
    q = rf"Differentiate \(f(x) = {_poly_tex(f)}\)."
    s = (rf"Term by term, with \(\left(ax^n\right)^{{\prime}} = anx^{{n-1}}\) and a constant giving 0: "
         rf"\(f^{{\prime}}(x) = {_poly_tex(d)}\).")
    record('m67_fr3_differentiate', fn=key(f))
    return practice(q, s, "Multiply by the power, then lower the power by 1; a constant gives 0.", 1, key(d),
                    atype='expression', fmt='e.g. 6x − 4',
                    answer_slips=_slips((key(d + c), 'k67.derivative_constant_kept')))


@practice_kind('K207')
def fr3_decreasing(tier):
    Iv = sp.Interval
    if tier == F_:
        a, h = random.choice((1, 2, -1, -2)), random.randint(-4, 5)
        f = sp.expand(a * (X - h) ** 2 + random.randint(-5, 5))
        down = Iv(-OO, h, True, False) if a > 0 else Iv(h, OO, False, True)
        up = Iv(h, OO, False, True) if a > 0 else Iv(-OO, h, True, False)
        work = (rf"\(f^{{\prime}}(x) = {_poly_tex(f.diff(X))}\) is 0 at \(x = {h}\) and negative "
                rf"{'before' if a > 0 else 'after'} it")
    else:
        lead = 1 if tier == I_ else random.choice((1, -1, 2))
        f, r, s_, _c = _cubic_rs(lead)
        middle, outside = Iv(r, s_), sp.Union(Iv(-OO, r, True, False), Iv(s_, OO, False, True))
        down, up = (middle, outside) if lead > 0 else (outside, middle)
        work = (rf"\(f^{{\prime}}(x) = {_poly_tex(f.diff(X))} = {3 * lead}{_fac(r)}{_fac(s_)}\) is negative "
                + (rf"between \({r}\) and \({s_}\)" if lead > 0 else rf"before \({r}\) and after \({s_}\)"))
    q = (rf"Where does \(f(x) = {_poly_tex(f)}\) decrease? Write an interval or a union of intervals, with closed "
         rf"brackets at the values where \(f^{{\prime}}(x) = 0\).")
    s = rf"{work}. So \(f\) decreases on \({set_tex(down)}\)."
    record('m67_fs_monotone', form='cubic', want='decreases', **_coeffs(f))
    return practice(q, s, "f decreases where f′(x) is negative: factorise f′ and make a sign table.", 1, set_key(down),
                    atype='interval', fmt='e.g. [−1, 3]', answer_slips=_slips((set_key(up), 'k67.sign_reversed')))


@practice_kind('K209')
def fr3_interval_max(tier):
    while True:
        lead = 1 if tier == I_ else random.choice((1, -1))
        f, r, s_, _c = _cubic_rs(lead)
        lo, hi = random.randint(r - 3, r), random.randint(s_, s_ + 3)
        want = random.choice(('greatest', 'least'))
        inside = [v for v in (r, s_) if lo < v < hi]
        cands = {v: f.subs(X, v) for v in [lo, hi] + inside}
        best = max(cands.values()) if want == 'greatest' else min(cands.values())
        typed = typed_extreme(f, (r, s_), lo, hi, want == 'greatest')
        local_best = (max(typed) if want == 'greatest' else min(typed)) if typed else None
        if hi - lo >= 3 and (tier == I_ or (local_best is not None and local_best != best)) and max(
                abs(v) for v in cands.values()) <= 200:
            break
    q = rf"Find the {want} value of \(f(x) = {_poly_tex(f)}\) on the interval \([{lo},\,{hi}]\)."
    s = (rf"\(f^{{\prime}}(x) = {_poly_tex(f.diff(X))}\) is 0 at \(x = {r}\) and \(x = {s_}\){outside_text((r, s_), lo, hi)}. "
         rf"Compare \(f\) at these points inside the interval and at the ends: "
         + ', '.join(rf"\(f({v}) = {cands[v]}\)" for v in sorted(cands)) + rf". The {want} value is \({best}\).")
    record('m67_op_global', want='maximum' if want == 'greatest' else 'minimum', lo=lo, hi=hi, **_coeffs(f))
    slip = (str(local_best) if local_best is not None and local_best != best else None, 'k67.global_ends_forgotten')
    return practice(q, s, "Compare f at the stationary points inside the interval and at both ends.", 1, str(best),
                    atype='number', answer_slips=_slips(slip))


@practice_kind('K210')
def fr3_optimise(tier):
    form = random.choice(('fence', 'profit')) if tier == I_ else 'box'      # the box: V(x) is built and factorised first
    if form == 'fence':
        p_ = random.choice((20, 24, 32, 36, 40, 48, 60, 80))
        best_x, best = F(p_, 4), F(p_ * p_, 16)
        q = (rf"A rectangle has a perimeter of \({p_}\) m. Its width is \(x\) m, so its length is \({p_ // 2}-x\) m. Find "
             rf"the largest possible area of the rectangle, in m².")
        s = (rf"\(A(x) = x({p_ // 2}-x)\) and \(A^{{\prime}}(x) = {p_ // 2}-2x\), which is 0 at \(x = {_num_tex(best_x)}\) "
             rf"(signs \(+\) then \(-\): a maximum). The largest area is \(A\left({_num_tex(best_x)}\right) = "
             rf"{_num_tex(best)}\) m².")
        record('m67_fr3_optimise', form=form, p=p_)
    elif form == 'box':
        a = random.choice((6, 12, 18, 24, 30))
        best_x = F(a, 6)
        best = best_x * (a - 2 * best_x) ** 2
        q = (rf"Squares of side \(x\) cm are cut from the corners of a square card of side \({a}\) cm, and the sides are "
             rf"folded up to make an open box. Find the largest possible volume of the box, in cm³.")
        s = (rf"\(V(x) = x({a}-2x)^2\) \(= 4x^3-{4 * a}x^2+{a * a}x\) for \(0 < x < {_num_tex(F(a, 2))}\), and "
             rf"\(V^{{\prime}}(x) = 12x^2-{8 * a}x+{a * a}\) \(= ({a}-2x)({a}-6x)\), "
             rf"which is 0 at \(x = {_num_tex(best_x)}\) inside (signs \(+\) then \(-\)). The largest volume is "
             rf"\(V\left({_num_tex(best_x)}\right) = {_num_tex(best)}\) cm³.")
        record('m67_fr3_optimise', form=form, a=a)
    else:
        a = random.choice((1, 2, 3, 5))
        best_x = random.choice((10, 15, 20, 25, 30, 40))
        b = 2 * a * best_x
        # a fixed cost below the best revenue, so that the largest profit is positive
        c = random.choice([v for v in (100, 200, 300, 500) if v < a * best_x ** 2 - 50] or [a * best_x ** 2 // 2])
        best = a * best_x ** 2 - c
        a_tex = '' if a == 1 else str(a)
        q = (rf"A firm's profit, in euros, from making \(x\) items is \(P(x) = -{a_tex}x^2+{b}x-{c}\). Find the largest "
             rf"possible profit.")
        s = (rf"\(P^{{\prime}}(x) = -{2 * a}x+{b}\), which is 0 at \(x = {best_x}\) (signs \(+\) then \(-\): a maximum). "
             rf"The largest profit is \(P({best_x}) = {best}\) euros.")
        record('m67_fr3_optimise', form=form, a=a, b=b, c=c)
    return practice(q, s, "Write the quantity as a function of x, solve f′(x) = 0, then give the value asked for.", 1,
                    _num_key(best), atype='fraction', answer_slips=_slips((_num_key(best_x), 'k67.extremum_x_not_value')))


_FR3_METHODS = {
    'read': 'Solve h(t) = 4: read it on the graph, or use the GDC',
    'average': 'Work out the average rate of change',
    'tangent': "Work out h′(2), the slope of the tangent",
    'sign': "Find where h′(t) is negative",
}
_FR3_TASKS = {
    'read': 'At what times is the {h} at a height of 4 m?',
    'average': 'What is the average rate of change of the height of the {h} from \\(t = 0\\) to \\(t = 3\\)?',
    'tangent': 'How fast is the {h} rising at the moment \\(t = 2\\)?',
    'sign': 'During which times is the {h} going down?',
}


@mcq_kind('K211')
def fr3_method(tier):
    task = random.choice(tuple(_FR3_METHODS))
    thing = random.choice(('lift', 'balloon', 'ball', 'drone'))
    texts = list(_FR3_METHODS.values())
    random.shuffle(texts)
    letter = 'ABCD'[texts.index(_FR3_METHODS[task])]
    o = [f'{"ABCD"[i]}  {t}' for i, t in enumerate(texts)]
    q = (f"The height of a {thing} after \\(t\\) seconds is \\(h(t)\\) metres. Which method answers this question? "
         f"<em>{_FR3_TASKS[task].format(h=thing)}</em>")
    s = (f"{_FR3_METHODS[task]}: a value is read or solved for, a change over an interval is an average rate, a rate at "
         f"one moment is a derivative, and going down means \\(h^{{\\prime}}(t) < 0\\). Answer: <strong>{letter}</strong>")
    record('m67_fr3_method', task=task)
    return q, s, 'A time for a value: solve. Over an interval: average rate. At one moment: the derivative.', 1, o, letter


# =====================================================================================================================
# 3p_exponential_function
# =====================================================================================================================

@practice_kind('K213')
def ex3_percentage(tier):
    C = random.choice((50, 120, 200, 500, 800, 1500))
    if tier == F_:
        A = F(random.choice(('1.02', '1.035', '1.05', '1.08', '1.12', '1.25', '1.5')))
        form, ans, slip = 'growth', (A - 1) * 100, A * 100
        q = (rf"A quantity grows as \(y = {C}\times {_dec(A)}^{{x}}\). By what percentage does \(y\) increase each time "
             rf"\(x\) increases by 1?")
        s = (rf"Each step multiplies \(y\) by \({_dec(A)} = 1+{_dec(A - 1)}\), so \(y\) increases by "
             rf"\({_dec(A - 1)}\times 100 = {_dec(ans)}\) %.")
    elif tier == I_:
        A = F(random.choice(('0.98', '0.95', '0.92', '0.9', '0.85', '0.8', '0.75', '0.6')))
        form, ans, slip = 'decay', (1 - A) * 100, A * 100
        q = (rf"A quantity decreases as \(y = {C}\times {_dec(A)}^{{x}}\). By what percentage does \(y\) decrease each "
             rf"time \(x\) increases by 1?")
        s = (rf"Each step multiplies \(y\) by \({_dec(A)} = 1-{_dec(1 - A)}\), so \(y\) decreases by "
             rf"\({_dec(1 - A)}\times 100 = {_dec(ans)}\) %.")
    else:
        A = F(random.choice(('1.1', '1.2', '1.5', '0.9', '0.8', '0.5')))
        form, ans, slip = 'square', (A * A - 1) * 100, (A - 1) * 100
        q = (rf"\(y = {C}\times {_dec(A)}^{{2x}}\). By what percentage does \(y\) change each time \(x\) increases by 1? "
             rf"Give a negative answer for a decrease.")
        s = (rf"\({_dec(A)}^{{2x}} = \left({_dec(A)}^2\right)^x = {_dec(A * A)}^{{x}}\): each step multiplies \(y\) by "
             rf"\({_dec(A * A)}\), a change of \(({_dec(A * A)}-1)\times 100 = {_dec(ans)}\) %.")
    record('m67_ex3_percentage', form=form, C=C, A=_dec(A))
    note = 'k67.factor_power_step' if form == 'square' else 'k67.factor_as_percent'
    return practice(q, s, "y = C·Aˣ: each step multiplies by A, and A = 1 + p/100 for growth, 1 − p/100 for decay.", 1,
                    _dec(ans), atype='number', fmt='e.g. 3.5 (for 3.5 %)', answer_slips=_slips((_dec(slip), note)))


def _e_tex(K, a):
    """K·e^a in TeX, a a SymPy number: 2e^{3}, e, -e^{-1}, 6 (a = ln 3, K = 2)."""
    return tex(K * sp.exp(a))


@practice_kind('K214')
def ex3_tangent_e(tier):
    if tier == I_:
        K, a, b = random.choice((1, 2, 3, 4, -2)), sp.Integer(random.choice((1, 2, -1, 3))), 1
    else:
        # e^{bx}: the chain rule puts the factor b into the slope
        K, b = random.choice((1, 2, 3)), random.choice((2, 3, -1, -2))
        a = random.choice((sp.Integer(1), sp.Integer(-1), sp.Integer(2), sp.Integer(0)))
    bx = 'x' if b == 1 else ('-x' if b == -1 else f'{b}x')
    f_tex = rf'e^{{{bx}}}' if K == 1 else rf'{K}e^{{{bx}}}'
    y0 = K * sp.exp(b * a)
    m = b * y0
    tangent = sp.expand(m * (X - a) + y0)
    a_tex = _tex(a)
    q = (rf"Find the equation of the tangent to the graph of \(f(x) = {f_tex}\) at \(x = {a_tex}\). Give exact "
         rf"values.")
    fp_tex = tex(K * b * sp.exp(b * X))
    s = (rf"\(f^{{\prime}}(x) = {fp_tex}\), so the slope is \(f^{{\prime}}({a_tex}) = {tex(m)}\) and the point is "
         rf"\(\left({a_tex},\,{tex(y0)}\right)\). " + chain(r"y", rf"{tex(m)}\left({_tex(X - a)}\right)+{tex(y0)}".replace('+-', '-'),
                                                       tex(tangent)) + '.')
    record('m67_ex3_tangent', K=K, a=key(a), **({'b': b} if b != 1 else {}))
    return practice(q, s, "y = f′(a)(x − a) + f(a), with (Keᵇˣ)′ = bKeᵇˣ.", 1, key(tangent), atype='expression',
                    fmt='e.g. y = 2e^(3)x − 4e^(3)',
                    answer_slips=_slips((key(sp.expand(m * (X - a))) if y0 != 0 else None, 'k67.tangent_point_forgotten'),
                                        (key(sp.expand(y0 * (X - a) + y0)) if b != 1 else None, 'k67.chain_forgot_inner')))


@practice_kind('K215')
def ex3_derivative(tier):
    K = random.choice((2, 3, 5, -4, 10, -1))
    a = random.choice((2, 3, -2, 5, -1, 4))
    b = 0 if tier == F_ else random.choice((1, -1, 2, -3, 4))
    c = random.choice((2, 3, -1, 5)) if tier == D_ else 0
    inner = a * X + b
    f = K * sp.exp(inner) + c * X ** 2
    d = sp.diff(f, X)
    slip = K * sp.exp(inner) + 2 * c * X
    inner_tex = tex(inner)
    K_tex = '' if K == 1 else ('-' if K == -1 else str(K))
    f_tex = rf"{K_tex}e^{{{inner_tex}}}" + (rf"{'+' if c > 0 else '-'}{abs(c) if abs(c) != 1 else ''}x^2" if c else '')
    q = rf"Differentiate \(f(x) = {f_tex}\)."
    s = (rf"\(\left(e^{{u}}\right)^{{\prime}} = u^{{\prime}}e^{{u}}\) with \(u = {inner_tex}\), \(u^{{\prime}} = {a}\)"
         + (rf", and \(\left({c}x^2\right)^{{\prime}} = {2 * c}x\)" if c else '') + rf": \(f^{{\prime}}(x) = {tex(d)}\).")
    record('m67_ex3_derivative', K=K, a=a, b=b, c=c)
    return practice(q, s, "Chain rule: (K·e^(ax + b))′ = aK·e^(ax + b).", 1, key(d), atype='expression',
                    fmt='e.g. 6e^(2x + 1)', answer_slips=_slips((key(slip), 'k67.chain_forgot_inner')))


@practice_kind('K217')
def ex3_growth_factor(tier):
    K = random.choice((100, 250, 400, 1200, 5000))
    if tier == I_:
        a = F(random.choice(('0.2', '0.3', '0.4', '0.5', '-0.2', '-0.3', '0.15', '0.25', '-0.4')))
        value = math.exp(float(a))
        k, text = _gdc(value)
        q = (rf"Write \(y = {K}e^{{{_dec(a)}x}}\) in the form \(y = {K}\times A^{{x}}\). Find \(A\), to 3 significant "
             rf"figures.")
        s = rf"\(e^{{{_dec(a)}x}} = \left(e^{{{_dec(a)}}}\right)^{{x}}\), so \(A = e^{{{_dec(a)}}}\approx {text}\)."
        form, slip = 'factor', 1 + a
    else:
        a = F(random.choice(('0.05', '0.08', '0.12', '-0.05', '-0.1', '0.03', '0.25', '-0.15')))
        value = (math.exp(float(a)) - 1) * 100
        k, text = _gdc(value)
        q = (rf"A quantity is \(y = {K}e^{{{_dec(a)}t}}\) after \(t\) years. By what percentage does it change each "
             rf"year? Give a negative answer for a decrease, to 3 significant figures.")
        s = (rf"Each year multiplies \(y\) by \(e^{{{_dec(a)}}}\approx {math.exp(float(a)):.4f}\): a change of "
             rf"\(\left(e^{{{_dec(a)}}}-1\right)\times 100\approx {text}\) %.")
        form, slip = 'percent', a * 100
    record('m67_ex3_growth_factor', form=form, K=K, a=_dec(a))
    return practice(q, s, "K·e^(ax) = K·(e^a)^x: the factor per unit is e^a.", 1, k, atype='rounded',
                    fmt='e.g. 1.22' if form == 'factor' else 'e.g. 8.33 (for 8.33 %)',
                    answer_slips=_slips((_gdc(float(slip))[0], 'k67.rate_as_factor')))


@practice_kind('K218')
def ex3_gdc_solve(tier):
    K = random.choice((200, 500, 800, 1200, 2000))
    if tier == F_:
        a = F(random.choice(('0.05', '0.08', '0.12', '0.2', '0.3', '0.04')))
        c = K * random.choice((2, 3, 4, 5, 10)) // 1
        d = 0
        q = (rf"A population is \(P(t) = {K}e^{{{_dec(a)}t}}\) after \(t\) years. When does it reach \({c}\)? Give "
             rf"\(t\) to 3 significant figures.")
    elif tier == I_:
        a = -F(random.choice(('0.05', '0.08', '0.1', '0.2', '0.15', '0.03')))
        c = K * random.choice((1, 2, 3)) // random.choice((4, 5, 10))
        d = 0
        q = (rf"The mass of a substance is \(m(t) = {K}e^{{{_dec(a)}t}}\) grams after \(t\) days. When is it \({c}\) "
             rf"grams? Give \(t\) to 3 significant figures.")
    else:
        a = -F(random.choice(('0.05', '0.08', '0.1', '0.04')))
        d = random.choice((15, 18, 20, 22))
        K = random.choice((60, 70, 75, 80))
        c = d + random.choice((10, 15, 20, 25, 30))
        q = (rf"The temperature of a drink is \(T(t) = {d}+{K}e^{{{_dec(a)}t}}\) °C after \(t\) minutes. When is it "
             rf"\({c}\) °C? Give \(t\) to 3 significant figures.")
    value = math.log((c - d) / K) / float(a)
    k, text = _gdc(value)
    lhs = rf"{K}e^{{{_dec(a)}t}}" if not d else rf"{d}+{K}e^{{{_dec(a)}t}}"
    s = (rf"With the GDC, the graphs of \(y = {lhs}\) and \(y = {c}\) meet at \(t\approx {text}\). (By hand: "
         rf"\(e^{{{_dec(a)}t}} = \dfrac{{{c - d}}}{{{K}}}\), so \(t = \dfrac{{{_ln_tex(F(c - d, K))}}}{{{_dec(a)}}}\).)")
    record('m67_ex3_when', K=K, a=_dec(a), c=c, **({'d': d} if d else {}))
    if d:
        slip = (_gdc(math.log(c / K) / float(a))[0], 'k67.exp_constant_forgotten')
    else:
        t_slip = math.log(c) / float(a)
        slip = (_gdc(t_slip)[0] if t_slip > 0 else None, 'k67.exp_divide_first')
    return practice(q, s, "Intersect the graph with the horizontal line, or divide and take ln.", 1, k, atype='rounded',
                    fmt='e.g. 13.7', answer_slips=_slips(slip))


# =====================================================================================================================
# 3p_natural_logarithm
# =====================================================================================================================

@practice_kind('K220')
def ln3_exact_value(tier):
    k = random.choice((2, 3, 4, 5, 7))
    slip, note, derived = None, None, ()
    form = random.choice({F_: ('ln_e_k', 'e_ln_k'), I_: ('ln_recip', 'ln_root', 'ln_product'),
                          D_: ('e_2ln', 'e_minus_ln', 'ln_quotient')}[tier])
    rec = {'form': form, 'k': k}
    if form == 'ln_e_k':
        k = random.choice((2, 3, 5, 7, -2, -3, 10))
        rec['k'] = k
        what, ans, why = rf"\ln\left(e^{{{k}}}\right)", F(k), rf"ln undoes \(e\): \(\ln\left(e^{{k}}\right) = k\)"
    elif form == 'e_ln_k':
        what, ans, why = rf"e^{{\ln {k}}}", F(k), rf"\(e\) undoes ln: \(e^{{\ln k}} = k\)"
    elif form == 'ln_recip':
        what, ans = rf"\ln\left(\dfrac{{1}}{{e^{{{k}}}}}\right)", F(-k)
        why = rf"\(\dfrac{{1}}{{e^{{{k}}}}} = e^{{-{k}}}\)"
        slip, note = F(k), 'k67.ln_reciprocal_sign'
    elif form == 'ln_root':
        n = random.choice((2, 3, 4))
        rec['n'] = n
        derived = ('n', 'k')
        root = r"\sqrt{e}" if n == 2 else rf"\sqrt[{n}]{{e}}"
        what, ans, why = rf"\ln {root}", F(1, n), rf"\({root} = e^{{\frac{{1}}{{{n}}}}}\)"
    elif form == 'ln_product':
        a, b = random.choice((2, 3, 4)), random.choice((3, 5, -1))
        rec.update(a=a, b=b)
        derived = ('k',)
        what, ans = rf"\ln\left(e^{{{a}}}\times e^{{{b}}}\right)", F(a + b)
        why = rf"\(e^{{{a}}}\times e^{{{b}}} = e^{{{a + b}}}\)"
        slip, note = F(a * b), 'k67.ln_product_powers'
    elif form == 'e_2ln':
        m = random.choice((2, 3))
        rec['m'] = m
        what, ans = rf"e^{{{m}\ln {k}}}", F(k ** m)
        why = rf"\({m}\ln {k} = \ln\left({k}^{{{m}}}\right)\)"
        slip, note = F(m * k), 'k67.exp_ln_power'
    elif form == 'e_minus_ln':
        what, ans = rf"e^{{-\ln {k}}}", F(1, k)
        why = rf"\(-\ln {k} = \ln\left(\dfrac{{1}}{{{k}}}\right)\)"
        slip, note = F(-k), 'k67.exp_ln_minus'
    else:
        a, b = random.choice((5, 6, 7)), random.choice((2, 3, 4))
        rec.update(a=a, b=b)
        derived = ('k',)
        what, ans = rf"\ln\left(\dfrac{{e^{{{a}}}}}{{e^{{{b}}}}}\right)", F(a - b)
        why = rf"\(\dfrac{{e^{{{a}}}}}{{e^{{{b}}}}} = e^{{{a - b}}}\)"
        slip, note = F(a, b), 'k67.ln_product_powers'
    q = rf"Find the exact value of \({what}\), without a calculator."
    s = rf"{why}, so \({what} = {frac_tex(ans)}\)."
    record('m67_ln3_exact', **rec, derived=derived)
    return practice(q, s, "ln and e undo each other: ln(eᵏ) = k and e^(ln k) = k.", 1, frac_key(ans), atype='fraction',
                    answer_slips=_slips((frac_key(slip) if slip is not None else None, note)))


@practice_kind('K222')
def ln3_solve_exact(tier):
    b = random.choice((2, 3, 5)) if tier == F_ else random.choice((2, 3, -2, 4))
    if tier == F_:
        a, d = 1, 0
        c = random.choice((2, 3, 5, 7, 10, 11))
    elif tier == I_:
        a, d = random.choice((2, 3, 4, 5)), 0
        c = random.choice([v for v in range(a + 2, 30) if v % a])
    else:
        a, d = random.choice((2, 3, 4)), random.choice((1, 2, 5, -3))
        c = random.choice([v for v in range(d + a + 1, d + 30) if (v - d) % a and v > 0 and v != d + a])
    ratio = F(c - d, a)
    x = sp.log(_R(ratio)) / b
    a_tex = '' if a == 1 else str(a)
    lhs = rf"{a_tex}e^{{{b}x}}" + (f'{d:+d}' if d else '')
    q = rf"Solve \({lhs} = {c}\). Give the exact value of \(x\)."
    x_tex = ('-' if b < 0 else '') + rf"\dfrac{{{_ln_tex(ratio)}}}{{{abs(b)}}}"
    steps = [rf"e^{{{b}x}} = {frac_tex(ratio)}", rf"{b}x = {_ln_tex(ratio)}", rf"x = {x_tex}"]
    s = r"\(" + r"\), so \(".join(steps) + r"\)."
    record('m67_ln3_solve_exact', a=a, b=b, c=c, d=d)
    if tier == F_:
        slip = (key(sp.log(_R(ratio))), 'k67.exp_eq_forgot_b')
    elif tier == I_:
        slip = (key(sp.log(c - a) / b), 'k67.exp_divide_first')
    else:
        slip = (key(sp.log(_R(F(c, a))) / b) if c > 0 else None, 'k67.exp_constant_forgotten')
    return practice(q, s, "Get e^(bx) alone, take ln of both sides, then divide by b.", 1, key(x), atype='exact_value',
                    fmt='e.g. ln(5/2)/3', answer_slips=_slips(slip))


@practice_kind('K223')
def ln3_solve_gdc(tier):
    a = random.choice((2, 3, 5, 10, 20))
    if tier == F_:
        b = F(random.choice(('1.5', '2', '3', '1.2', '1.08', '1.25')))
        c = a * random.choice((3, 5, 7, 10, 12))
    else:
        b = F(random.choice(('0.9', '0.8', '0.75', '0.5', '0.95', '0.6')))
        c = F(a * random.choice((1, 2, 3)), random.choice((5, 10, 4)))
    value = math.log(float(F(c) / a)) / math.log(float(b))
    k, text = _gdc(value)
    q = (rf"Solve \({a}\times {_dec(b)}^{{x}} = {_num_tex(F(c))}\). Give \(x\) to 3 significant figures.")
    s = (rf"With the GDC, \(y = {a}\times {_dec(b)}^{{x}}\) meets \(y = {_num_tex(F(c))}\) at \(x\approx {text}\). (By "
         rf"hand: \({_dec(b)}^{{x}} = {_num_tex(F(c) / a)}\), so \(x = \dfrac{{{_ln_tex(F(c) / a)}}}{{\ln {_dec(b)}}}\).)")
    record('m67_ln3_gdc', a=a, b=_dec(b), c=_num_key(F(c)))
    slip = _gdc(math.log(float(c)) / math.log(float(a * b)))[0] if a * b != 1 else None
    return practice(q, s, "Divide by the number in front first, then take ln (or intersect on the GDC).", 1, k,
                    atype='rounded', fmt='e.g. 2.71', answer_slips=_slips((slip, 'k67.power_base_times_a')))


@practice_kind('K224')
def ln3_derivative(tier):
    k = random.choice((2, 3, 4, 5, -2, 6))
    if tier == F_:
        a, b, p1, p2 = 1, 0, random.choice((1, 2, 3, -4, 5)), 0
    elif tier == I_:
        a, b, p1, p2 = random.choice((2, 3, 4, 5)), random.choice((1, -1, 3, 5, -2)), 0, 0
    else:
        a, b, p1, p2 = random.choice((2, 3, 5)), random.choice((1, 3, -1, 4)), 0, random.choice((1, -1, 2, 3))
    inner = a * X + b
    f = k * sp.log(inner) + p1 * X + p2 * X ** 2
    d = sp.diff(f, X)
    k_tex = '' if k == 1 else ('-' if k == -1 else str(k))
    ln_tex = rf"{k_tex}\ln x" if a == 1 and b == 0 else rf"{k_tex}\ln({tex(inner)})"
    extra = _poly_tex(p1 * X + p2 * X ** 2) if p1 or p2 else ''
    f_tex = (extra + ('+' if k > 0 else '') + ln_tex) if extra else ln_tex
    q = rf"Differentiate \(f(x) = {f_tex}\)."
    if a == 1 and b == 0:
        s = rf"\(\left(\ln x\right)^{{\prime}} = \dfrac{{1}}{{x}}\), so \(f^{{\prime}}(x) = {tex(d)}\)."
        # the size of k dropped, its sign kept: 2x − 2 ln x gives 2 − 1/x
        slip = (key(sp.diff(sp.sign(k) * sp.log(X) + p1 * X, X)) if abs(k) != 1 else None, 'k67.derivative_factor_dropped')
    else:
        s = (rf"\(\left(\ln u\right)^{{\prime}} = \dfrac{{u^{{\prime}}}}{{u}}\) with \(u = {tex(inner)}\), "
             rf"\(u^{{\prime}} = {a}\): \(f^{{\prime}}(x) = {tex(sp.together(d)) if not p2 else tex(d)}\).")
        slip = (key(k / inner + 2 * p2 * X + p1), 'k67.chain_forgot_inner')
    record('m67_ln3_derivative', k=k, a=a, b=b, p1=p1, p2=p2)
    return practice(q, s, "(ln u)′ = u′/u.", 1, key(d), atype='expression', fmt='e.g. 6/(2x + 1)',
                    answer_slips=_slips(slip))


@practice_kind('K227')
def ln3_doubling(tier):
    C = random.choice((50, 200, 500, 1000, 3000))
    if tier == F_:
        A, r = F(random.choice(('1.05', '1.08', '1.1', '1.15', '1.2', '1.25', '1.5'))), F(2)
        what = 'double'
    elif tier == I_:
        A, r = F(random.choice(('0.95', '0.9', '0.85', '0.8', '0.75', '0.6'))), F(1, 2)
        what = 'halve'
    else:
        if random.random() < 0.5:
            A, r = F(random.choice(('1.06', '1.1', '1.2', '1.04'))), F(random.choice((3, 5, 10)))
        else:
            A, r = F(random.choice(('0.9', '0.8', '0.7', '0.95'))), F(1, random.choice((4, 5, 10)))
        what = None
    value = math.log(float(r)) / math.log(float(A))
    k, text = _gdc(value)
    model = rf"N(t) = {C}\times {_dec(A)}^{{t}}"
    if what == 'double':
        ask = r"How long does it take to double?"
    elif what == 'halve':
        ask = r"How long does it take to halve?"
    elif r > 1:
        ask = rf"How long does it take to become \({r}\) times as large?"
    else:
        ask = rf"How long does it take to fall to \({_dec(r * 100)}\) % of its starting value?"
    q = rf"A quantity is \({model}\) after \(t\) years. {ask} Give the time in years, to 3 significant figures."
    ln_r = _ln_tex(r) if r > 1 else r'\ln ' + _num_tex(r)
    s = (rf"Whatever the start value, solve \({_dec(A)}^{{t}} = {_num_tex(r)}\): \(t = \dfrac{{{ln_r}}}"
         rf"{{\ln {_dec(A)}}}\approx {text}\) years.")
    record('m67_ln3_doubling', C=C, A=_dec(A), r=_num_key(r), derived=('r',))
    t_slip = math.log(float(r * C)) / math.log(float(A))
    slip = _gdc(t_slip)[0] if t_slip > 0 else None
    return practice(q, s, "Compare with the start: C·Aᵗ = rC gives Aᵗ = r, then t = ln r / ln A.", 1, k,
                    atype='rounded', fmt='e.g. 8.04', answer_slips=_slips((slip, 'k67.double_the_start')))


# =====================================================================================================================
# 3p_exp_log_models
# =====================================================================================================================

@practice_kind('K228')
def em3_domain(tier):
    k = random.choice((1, 2, 3, -2, 5, -1))
    a = random.choice((1, 2, 3)) if tier == F_ else random.choice((-1, -2, -3))
    b = random.choice([v for v in range(-6, 7) if v])
    k_tex = '' if k == 1 else ('-' if k == -1 else str(k))
    a_tex = '' if a == 1 else ('-' if a == -1 else str(a))
    inner_tex = P5._lin(1, b) if a == 1 else rf"{a_tex}\left({P5._lin(1, b)}\right)"
    q = rf"Find the domain of \(f(x) = {k_tex}\ln\left({inner_tex}\right)\)."
    if a > 0:
        dom = sp.Interval(-b, OO, True, True)
        gives = '' if a == 1 else rf" gives \({P5._lin(1, b)} > 0\)"
        s = (rf"ln needs a positive number: \({inner_tex} > 0\){gives}, so \(x > {-b}\). The domain is "
             rf"\({set_tex(dom)}\).")
        slips = _slips((set_key(sp.Interval(b, OO, True, True)), 'k67.domain_shift_sign'),
                       (set_key(sp.Interval(-b, OO, False, True)), 'k67.domain_closed'))
    else:
        dom = sp.Interval(-OO, -b, True, True)
        s = (rf"ln needs a positive number: \({inner_tex} > 0\). Dividing by \({a}\) turns the inequality round: "
             rf"\({P5._lin(1, b)} < 0\), so \(x < {-b}\). The domain is \({set_tex(dom)}\).")
        slips = _slips((set_key(sp.Interval(-b, OO, True, True)), 'k67.domain_negative_a'))
    record('m67_em3_domain', k=k, a=a, b=b)
    return practice(q, s, "Solve a(x + b) > 0; dividing by a negative number turns the inequality round.", 1,
                    set_key(dom), atype='interval', fmt='e.g. ]−3, +∞[', answer_slips=slips)


@practice_kind('K230')
def em3_half_life(tier):
    K = random.choice((20, 50, 80, 100, 400))
    if tier == F_:
        a = F(random.choice(('0.02', '0.05', '0.08', '0.1', '0.12', '0.035', '0.25')))
        form, value = 'doubling', math.log(2) / float(a)
        q = (rf"A colony of bacteria has \(N(t) = {K}e^{{{_dec(a)}t}}\) cells (in thousands) after \(t\) hours. Find the "
             rf"time it takes to double, to 3 significant figures.")
        s = (rf"\({K}e^{{{_dec(a)}t}} = 2\times {K}\) gives \(e^{{{_dec(a)}t}} = 2\), so \(t = \dfrac{{\ln 2}}{{{_dec(a)}}}"
             rf"\approx {sig3(value)}\) hours.")
        slip = 1 / a
    elif tier == I_:
        a = -F(random.choice(('0.02', '0.05', '0.08', '0.1', '0.12', '0.035', '0.25')))
        form, value = 'half_life', math.log(2) / float(-a)
        q = (rf"A radioactive sample has a mass of \(m(t) = {K}e^{{{_dec(a)}t}}\) grams after \(t\) years. Find its "
             rf"half-life, to 3 significant figures.")
        s = (rf"\({K}e^{{{_dec(a)}t}} = \dfrac{{{K}}}{{2}}\) gives \(e^{{{_dec(a)}t}} = \dfrac{{1}}{{2}}\), so "
             rf"\(t = \dfrac{{\ln\frac{{1}}{{2}}}}{{{_dec(a)}}} = \dfrac{{\ln 2}}{{{_dec(-a)}}}\approx {sig3(value)}\) years.")
        slip = F(1, 2) / -a
    else:
        T = random.choice((5, 8, 12, 20, 30, 1600, 5730))
        form, value = 'rate', -math.log(2) / T
        a = None
        q = (rf"A substance decays as \(m(t) = {K}e^{{at}}\), with \(t\) in years, and its half-life is \({T}\) years. Find "
             rf"\(a\), to 3 significant figures.")
        s = (rf"\(e^{{{T}a}} = \dfrac{{1}}{{2}}\), so \({T}a = \ln\dfrac{{1}}{{2}} = -\ln 2\) and \(a = -\dfrac{{\ln 2}}{{{T}}}"
             rf"\approx {sig3(value)}\).")
        slip = None
    k, text = _gdc(value)
    if form == 'rate':
        record('m67_em3_half_life', form=form, K=K, T=T)
        slips = _slips((_gdc(-value)[0], 'k67.decay_rate_sign'))
    else:
        record('m67_em3_half_life', form=form, K=K, a=_dec(a))
        slips = _slips((_gdc(float(slip))[0], 'k67.growth_not_linear'))
    return practice(q, s, "Compare with the start: K·e^(at) = 2K (or K/2) gives e^(at) = 2 (or ½).", 1, k,
                    atype='rounded', fmt='e.g. 13.9', answer_slips=slips)


@practice_kind('K232')
def em3_percentage_value(tier):
    if tier == F_:
        C = random.choice((500, 1200, 2000, 5000, 800))
        p_ = F(random.choice(('1.5', '2', '2.5', '3', '4', '3.5')))
        n = random.randint(3, 15)
        form = 'growth'
        value = C * (1 + p_ / 100) ** n
        slip = C * (1 + n * p_ / 100)
        q = (rf"\({C}\) euros are saved at \({_dec(p_)}\) % compound interest a year. How much is in the account after "
             rf"\({n}\) years? Give the amount to 2 decimal places.")
        s = chain(rf"{C}\times\left(1+\dfrac{{{_dec(p_)}}}{{100}}\right)^{{{n}}}", rf"{C}\times {_dec(1 + p_ / 100)}^{{{n}}}",
                  rf"{rounded(value, 2)}") + " euros."
        note = 'k67.simple_for_compound'
    else:
        C = random.choice((12000, 18000, 25000, 9000))
        p_ = F(random.choice((8, 10, 12, 15, 20)))
        n = random.choice([v for v in range(3, 9) if v * p_ < 100])
        form = 'decay'
        value = C * (1 - p_ / 100) ** n
        slip = C * (1 - n * p_ / 100)
        q = (rf"A car bought for \({C}\) euros loses \({_dec(p_)}\) % of its value each year. What is it worth after "
             rf"\({n}\) years? Give the value to 2 decimal places.")
        s = chain(rf"{C}\times\left(1-\dfrac{{{_dec(p_)}}}{{100}}\right)^{{{n}}}", rf"{C}\times {_dec(1 - p_ / 100)}^{{{n}}}",
                  rf"{rounded(value, 2)}") + " euros."
        note = 'k67.decay_linear'
    text = rounded(value, 2)
    record('m67_em3_percentage', form=form, C=C, p=_dec(p_), n=n)
    return practice(q, s, "Each year multiplies by 1 + p/100 (or 1 − p/100): after n years, C(1 ± p/100)ⁿ.", 1,
                    rounded_key(text), atype='rounded', fmt='e.g. 2318.55',
                    answer_slips=_slips((rounded_key(rounded(slip, 2)), note)))


@practice_kind('K233')
def em3_gdc_when(tier):
    if tier == F_:
        P0 = random.choice((120, 500, 2000, 800))
        A = F(random.choice(('1.03', '1.05', '1.08', '1.12', '1.2')))
        c = P0 * random.choice((2, 3, 5)) + random.choice((0, 50, 100))
        value = math.log(c / P0) / math.log(float(A))
        q = (rf"A town has \(P(t) = {P0}\times {_dec(A)}^{{t}}\) inhabitants \(t\) years from now. When does it first "
             rf"reach \({c}\) inhabitants? Give \(t\) to 3 significant figures.")
        model = rf"{P0}\times {_dec(A)}^{{t}}"
        record('m67_em3_when', form='power', P0=P0, A=_dec(A), c=c)
        slip = (_gdc(math.log(c) / math.log(P0 * float(A)))[0], 'k67.power_base_times_a')
    elif tier == I_:
        L = random.choice((40, 60, 80, 100, 120))
        b = F(random.choice(('0.1', '0.2', '0.25', '0.3', '0.5', '0.05')))
        c = L * random.choice((1, 2, 3, 4)) // 5
        value = -math.log(1 - c / L) / float(b)
        q = (rf"The charge of a battery is \(C(t) = {L}\left(1-e^{{-{_dec(b)}t}}\right)\) units after \(t\) minutes. When "
             rf"does it first reach \({c}\) units? Give \(t\) to 3 significant figures.")
        model = rf"{L}\left(1-e^{{-{_dec(b)}t}}\right)"
        record('m67_em3_when', form='limit', L=L, b=_dec(b), c=c)
        slip = (_gdc(-math.log(c / L) / float(b))[0], 'k67.limit_model_complement')
    else:
        L = random.choice((500, 1000, 2000, 1200))
        a = random.choice((9, 19, 24, 49, 4))
        b = F(random.choice(('0.2', '0.3', '0.5', '0.8', '0.4')))
        c = L * random.choice((1, 2, 3, 4)) // 5
        if c <= L / (1 + a):
            c = L * 4 // 5
        value = math.log(a * c / (L - c)) / float(b)
        q = (rf"A rumour has reached \(N(t) = \dfrac{{{L}}}{{1+{a}e^{{-{_dec(b)}t}}}}\) people after \(t\) days. When does "
             rf"it first reach \({c}\) people? Give \(t\) to 3 significant figures.")
        model = rf"\dfrac{{{L}}}{{1+{a}e^{{-{_dec(b)}t}}}}"
        record('m67_em3_when', form='logistic', L=L, a=a, b=_dec(b), c=c)
        slip = (None, None)
    k, text = _gdc(value)
    s = (rf"With the GDC, draw \(y = {model}\) and \(y = {c}\): they meet at \(t\approx {text}\), and the model is below "
         rf"\({c}\) before that.")
    return practice(q, s, "Intersect the model with the horizontal line y = c on the GDC.", 1, k, atype='rounded',
                    fmt='e.g. 14.2', answer_slips=_slips(slip))


@practice_kind('K234')
def em3_logistic(tier):
    L = random.choice((100, 200, 300, 500, 1000, 1200, 2000))
    a = random.choice([v for v in (2, 4, 5, 8, 10, 20, 25, 50) if L % v == 0]) - 1
    b = F(random.choice(('0.2', '0.3', '0.5', '0.8', '1.2')))
    model = rf"N(t) = \dfrac{{{L}}}{{1+{a if a != 1 else ''}e^{{-{_dec(b)}t}}}}"
    N0 = F(L, 1 + a)
    if tier == F_:
        q = rf"A population grows as \({model}\). What value does it level off at as \(t\) grows?"
        s = (rf"As \(t\to+\infty\), \(e^{{-{_dec(b)}t}}\to 0\), so the bottom tends to 1 and \(N(t)\) levels off at "
             rf"\({L}\).")
        ans, slip, note = F(L), N0, 'k67.logistic_start_for_limit'
        record('m67_em3_logistic', want='limit', L=L, a=a, b=_dec(b))
    elif tier == I_:
        q = rf"A population grows as \({model}\). What is it at \(t = 0\)?"
        s = rf"\(e^{{0}} = 1\), so \(N(0) = \dfrac{{{L}}}{{1+{a}}} = {_num_tex(N0)}\)."
        ans, slip, note = N0, F(L), 'k67.exp_zero_is_one'
        record('m67_em3_logistic', want='start', L=L, a=a, b=_dec(b))
    else:
        q = (rf"A population grows as \(N(t) = \dfrac{{{L}}}{{1+ae^{{-{_dec(b)}t}}}}\) and \(N(0) = {_num_tex(N0)}\). "
             rf"Find \(a\).")
        s = (rf"\(N(0) = \dfrac{{{L}}}{{1+a}} = {_num_tex(N0)}\), so \(1+a = \dfrac{{{L}}}{{{_num_tex(N0)}}} = {1 + a}\) and "
             rf"\(a = {a}\).")
        ans, slip, note = F(a), F(1 + a), 'k67.logistic_minus_one'
        record('m67_em3_logistic', want='a', L=L, N0=_num_key(N0), b=_dec(b))
    return practice(q, s, "e^(−bt) tends to 0 as t grows, and e⁰ = 1.", 1, _num_key(ans), atype='fraction',
                    answer_slips=_slips((_num_key(slip), note)))


# =====================================================================================================================
# 3p_area_approximation
# =====================================================================================================================

def _pts_key(pts):
    return ';'.join(f'{x},{y}' for x, y in pts)


@practice_kind('K237')
def aa_distance_graph(tier):
    if tier == F_:
        v = random.choice((4, 6, 8, 10, 12))
        t1 = random.choice((1, 2, 3))
        t2 = t1 + random.choice((2, 3, 4))
        t3 = t2 + random.choice((1, 2, 3))
        pts = [(0, 0), (t1, v), (t2, v), (t3, 0)]
    else:
        v0 = random.choice((2, 4, 6))
        v1 = v0 + random.choice((2, 4, 6))
        t1 = random.choice((1, 2, 3))
        t2 = t1 + random.choice((1, 2, 3))
        v2 = random.choice([w for w in (2, 4, 6, 8) if w != v1])
        t3 = t2 + random.choice((1, 2))
        t4 = t3 + random.choice((1, 2, 3))
        pts = [(0, v0), (t1, v1), (t2, v1), (t3, v2), (t4, 0)]
    dist = sum((F(y0 + y1) * (x1 - x0)) / 2 for (x0, y0), (x1, y1) in zip(pts, pts[1:]))
    v_max = max(y for _, y in pts)
    t_end = pts[-1][0]
    svg = _plot_svg([(float(x), float(y)) for x, y in pts], 0, t_end, 0, v_max + 2 - v_max % 2, y_step=2, ends=False,
                    labels=('t (s)', 'v (m/s)'), aria='A speed-time graph made of straight pieces')
    q = (f"The graph shows the speed \\(v\\), in m/s, of a cyclist \\(t\\) seconds after the timing starts. How far does "
         f"the cyclist travel in the first {t_end} seconds?{svg}")
    pieces = [F(y0 + y1) * (x1 - x0) / 2 for (x0, y0), (x1, y1) in zip(pts, pts[1:])]
    s = ("The distance is the area under the graph. Split it at the corners into triangles, rectangles and trapezia: "
         + ' + '.join(rf"\({_num_tex(p)}\)" for p in pieces) + rf" \(= {_num_tex(dist)}\) m.")
    record('m67_aa_distance', pts=_pts_key(pts))
    return practice(q, s, "Distance = area under the speed-time graph: add the areas of the pieces.", 1, _num_key(dist),
                    atype='fraction',
                    answer_slips=_slips((_num_key(F(v_max * t_end)), 'k67.distance_max_times_time')))


def _sum_rule(f, a, h, n, rule):
    """The rectangle or trapezium sum of f from a with n strips of width h (h a Fraction)."""
    xs = [a + i * h for i in range(n + 1)]
    ys = [_F(f.subs(X, _R(x))) for x in xs]
    if rule == 'left':
        return h * sum(ys[:-1])
    if rule == 'right':
        return h * sum(ys[1:])
    if rule == 'trapezium':
        return h / 2 * (ys[0] + 2 * sum(ys[1:-1]) + ys[-1])
    mids = [_F(f.subs(X, _R(a + (i + F(1, 2)) * h))) for i in range(n)]
    return h * sum(mids)


def _heights(f, xs):
    return [_F(f.subs(X, _R(x))) for x in xs]


@practice_kind('K238')
def aa_left_unit(tier):
    if tier == F_:
        f = X ** 2 + random.randint(0, 4)
        a = random.choice((0, 1, 2))
    elif tier == I_:
        f = X ** 2 - 2 * X + random.randint(2, 5)
        a = random.choice((-1, 0, 1))
    else:
        f = random.choice((6, 12, 24, 60)) / X
        a = random.choice((1, 2))
    n, h = 3, F(1)
    left, right = _sum_rule(f, a, h, n, 'left'), _sum_rule(f, a, h, n, 'right')
    ys = _heights(f, [a, a + 1, a + 2])
    q = (rf"Estimate the area under the graph of \(f(x) = {tex(f)}\) from \(x = {a}\) to \(x = {a + 3}\) with 3 "
         rf"rectangles of width 1, each as high as \(f\) at the left end of its strip.")
    s = (rf"The heights are \(f({a})\), \(f({a + 1})\) and \(f({a + 2})\): "
         + chain(rf"1\times\left({' + '.join(_num_tex(y) for y in ys)}\right)", _num_tex(left)) + '.')
    record('m67_aa_sum', rule='left', fn=key(f), a=a, h=1, n=n)
    return practice(q, s, "Left rectangles: the heights f(a), f(a + 1), f(a + 2), each times the width 1.", 1,
                    _num_key(left), atype='fraction', answer_slips=_slips((_num_key(right), 'k67.left_right_swapped')))


@practice_kind('K239')
def aa_left_h(tier):
    # the syllabus keeps n × h = 6 with whole n and h: strips of width 1, 2 or 3 on an interval of length 6
    if tier == F_:
        f, a, h, rule = X ** 2 + random.randint(0, 3), 0, F(1), 'left'
    elif tier == I_:
        f, a, h, rule = random.choice((X ** 2 + random.randint(1, 4), 52 - X ** 2)), random.choice((0, 1)), F(2), 'right'
    else:
        # the gap between the right and the left estimates: every height but the two end ones cancels
        f = random.choice((X ** 2 + random.randint(1, 4), X ** 2 + X, 2 * X ** 2 + 1))
        a, h = random.choice((0, 1)), F(random.choice((1, 2, 3)))
        n = int(6 / h)
        b = a + 6
        fa, fb = f.subs(X, a), f.subs(X, b)
        gap = h * (fb - fa)
        q = (rf"The area under the graph of \(f(x) = {tex(f)}\) from \(x = {a}\) to \(x = {b}\) is estimated with {n} "
             rf"rectangles of width \({_dec(h)}\), once with the heights at the left ends and once with the heights at the right "
             rf"ends. How much bigger is the right estimate than the left one?")
        s = (rf"The two sums share every height except \(f({a})\) (only in the left sum) and \(f({b})\) (only in the right sum). "
             rf"The gap is \({_dec(h)}\times\left(f({b})-f({a})\right) = {_dec(h)}\times({fb}-{par(fa)}) = {gap}\).")
        record('m67_aa_sum', rule='gap', fn=key(f), a=a, h=_dec(h), n=n, derived=('n',))
        return practice(q, s, "Write both sums: the common heights cancel, and h × (f(b) − f(a)) is left.", 1, str(gap),
                        atype='fraction', answer_slips=_slips((str(fb - fa) if h != 1 else None, 'k67.strip_width_forgotten')))
    n = int(6 / h)
    b = a + n * h
    value = _sum_rule(f, a, h, n, rule)
    xs = [a + i * h for i in (range(n) if rule == 'left' else range(1, n + 1))]
    ys = _heights(f, xs)
    end = 'left' if rule == 'left' else 'right'
    q = (rf"Estimate the area under the graph of \(f(x) = {tex(f)}\) from \(x = {a}\) to \(x = {_num_tex(F(b))}\) with "
         rf"rectangles of width \({_dec(h)}\), each as high as \(f\) at the {end} end of its strip.")
    s = (rf"The strips start at \(x = {', '.join(_num_tex(F(v)) for v in [a + i * h for i in range(n)])}\). With the "
         rf"heights at the {end} ends: " + chain(rf"{_dec(h)}\times\left({' + '.join(_num_tex(y) for y in ys)}\right)",
                                                _num_tex(value)) + '.')
    record('m67_aa_sum', rule=rule, fn=key(f), a=a, h=_dec(h), n=n, derived=('n',))
    return practice(q, s, "Add the heights and multiply by the width h of a strip.", 1, _num_key(value), atype='fraction',
                    answer_slips=_slips((_num_key(value / h), 'k67.strip_width_forgotten')))


@practice_kind('K241')
def aa_trapezium(tier):
    if tier == D_ and random.random() < 0.35:
        L = F(random.randint(40, 160), 4)
        R = L + F(random.randint(4, 40), 4)
        q = (rf"For the area under a graph, the left-rectangle sum is \(L = {_num_tex(L)}\) and the right-rectangle sum "
             rf"is \(R = {_num_tex(R)}\), with the same strips. Find the trapezium estimate \(T\).")
        s = rf"The trapezium sum is the mean of the two: " + chain(rf"T", rf"\dfrac{{L+R}}{{2}}", _num_tex((L + R) / 2)) + '.'
        record('m67_aa_sum', rule='mean', L=_num_key(L), R=_num_key(R))
        return practice(q, s, "T = (L + R)/2.", 1, _num_key((L + R) / 2), atype='fraction',
                        answer_slips=_slips((_num_key(L + R), 'k67.trapezium_mean_not_halved')))
    rule = 'trapezium' if tier == I_ else 'middle'
    f = random.choice((X ** 2 + random.randint(0, 3), X ** 3 + 1, 2 * X ** 2 - X)) if tier == D_ else \
        random.choice((X ** 2 + random.randint(0, 3), X ** 3, 2 * X ** 2 + 1))
    a = random.choice((0, 1))
    h = random.choice((F(1), F(1, 2)))
    n = 4
    value = _sum_rule(f, a, h, n, rule)
    b = a + n * h
    body = rf"\left({tex(f)}\right)" if f.is_Add else tex(f)            # no brackets round a single term
    if rule == 'trapezium':
        ys = _heights(f, [a + i * h for i in range(n + 1)])
        q = (rf"Use the trapezium rule with 4 strips to estimate \(\displaystyle\int_{{{a}}}^{{{_num_tex(F(b))}}}"
             rf"{body}\,dx\).")
        s = (rf"\(h = {_dec(h)}\) and the values are " + ', '.join(rf"\({_num_tex(y)}\)" for y in ys) + ". "
             + chain(rf"T", rf"\dfrac{{{_dec(h)}}}{{2}}\left({_num_tex(ys[0])}+2\times({' + '.join(_num_tex(y) for y in ys[1:-1])})+{_num_tex(ys[-1])}\right)",
                     _num_tex(value)) + '.')
        slip = (_num_key(h * sum(ys)), 'k67.trapezium_ends_doubled')
    else:
        mids = [a + (i + F(1, 2)) * h for i in range(n)]
        ys = _heights(f, mids)
        q = (rf"Estimate \(\displaystyle\int_{{{a}}}^{{{_num_tex(F(b))}}}{body}\,dx\) with 4 centred "
             rf"rectangles: each as high as the function \({tex(f)}\) at the middle of its strip.")
        s = (rf"\(h = {_dec(h)}\) and the middles are " + ', '.join(rf"\({_num_tex(F(m))}\)" for m in mids) + ". "
             + chain(rf"{_dec(h)}\times\left({' + '.join(_num_tex(y) for y in ys)}\right)", _num_tex(value)) + '.')
        slip = (_num_key(_sum_rule(f, a, h, n, 'left')), 'k67.middle_at_left_end')
    record('m67_aa_sum', rule=rule, fn=key(f), a=a, h=_dec(h), n=n, derived=('h',))
    return practice(q, s, "Trapezia: h/2 × (first + 2 × inner + last). Centred: h × the heights at the middles.", 1,
                    _num_key(value), atype='fraction', answer_slips=_slips(slip))


@practice_kind('K243')
def aa_exact_line(tier):
    if tier == F_:
        m, c, a = F(random.choice((1, 2, 3))), random.randint(1, 5), 0
        b = random.randint(2, 6)
    elif tier == I_:
        m = F(random.choice((-1, -2)))
        a = random.choice((1, 2))
        b = a + random.choice((2, 3, 4))
        c = int(-m * b) + random.randint(1, 4)
    else:
        m = F(random.choice((1, 3, -1)), 2)
        a = random.choice((0, 1, 2))
        b = a + random.choice((3, 4, 5))
        c = random.randint(1, 4) + (int(-m * b) + 1 if m < 0 else 0)
    f = _R(m) * X + c
    ya, yb = m * a + c, m * b + c
    area = (b - a) * (ya + yb) / 2
    q = (rf"Write the area between the line \(y = {tex(f)}\), the \(x\)-axis and the lines \(x = {a}\) and \(x = {b}\) as "
         rf"an integral, and find its exact value.")
    s = (rf"The line is above the \(x\)-axis from \(x = {a}\) to \(x = {b}\), so the area is "
         rf"\(\displaystyle\int_{{{a}}}^{{{b}}}\left({tex(f)}\right)dx\). "
         + (rf"It is a trapezium with parallel sides \(f({a}) = {_num_tex(ya)}\) and \(f({b}) = {_num_tex(yb)}\) and width "
            rf"\({b - a}\): " if ya != 0 and yb != 0 else
            rf"It is a triangle with base \({b - a}\) and height \({_num_tex(ya if ya else yb)}\): ")
         + chain(rf"\dfrac{{{_num_tex(ya)}+{_num_tex(yb)}}}{{2}}\times {b - a}", _num_tex(area)) + '.')
    record('m67_aa_exact_line', m=frac_key(m), c=c, a=a, b=b)
    return practice(q, s, "The area under a line is a trapezium: the mean of the parallel sides times the width.", 1,
                    _num_key(area), atype='fraction',
                    answer_slips=_slips((_num_key(area * 2), 'k67.trapezium_no_half')))


# =====================================================================================================================
# 3p_integration
# =====================================================================================================================

def _exp_term_tex(c, a):
    """c·e^{ax} in TeX: 2e^{3x}, -e^{-2x}, \\frac{1}{2}e^{2x}."""
    c = F(c)
    lead = '' if c == 1 else ('-' if c == -1 else frac_tex(c))
    return rf"{lead}e^{{{P5._lin(a, 0)}}}"


def _terms_tex(terms):
    """[(coefficient, power), ...] in TeX with the number in front: \\frac{3}{2}x^{3}-6x^{2}+x."""
    out = ''
    for c, n in terms:
        if c == 0:
            continue
        body = '' if n == 0 else ('x' if n == 1 else f'x^{{{n}}}')
        mag = frac_tex(abs(c))
        mag = '' if mag == '1' and n else mag
        out += ('-' if c < 0 else ('+' if out else '')) + mag + body
    return out or '0'


def _plus(term_tex):
    return term_tex if term_tex.startswith('-') else '+' + term_tex


@mcq_kind('K244')
def in3_which_primitive(tier):
    if tier == F_:
        p_, q_, r = random.choice((3, 6, 9, -3)), random.choice((2, 4, -6, 8)), random.randint(1, 6)
        f = p_ * X ** 2 + q_ * X + r
        wrong = {_terms_tex(((F(2 * p_), 1), (F(q_), 0))): 'k67.primitive_derivative',
                 _terms_tex(((F(p_), 3), (F(q_), 2), (F(r), 1))): 'k67.primitive_not_divided',
                 _terms_tex(((F(p_, 2), 3), (F(q_), 2), (F(r), 1))): 'k67.primitive_old_power'}
        f_tex, right_tex = tex(f), _terms_tex(((F(p_, 3), 3), (F(q_, 2), 2), (F(r), 1)))
        record('m67_in3_which', form='poly', p2=p_, p1=q_, p0=r)
    else:
        a = random.choice((2, 3, -2, 4))
        j = random.choice((1, 2, 3, -1))
        k, m = a * j, random.choice((1, 2, 5, -3))
        f_tex = _exp_term_tex(k, a) + f'{m:+d}'
        right_tex = _exp_term_tex(j, a) + _plus(P5._lin(m, 0))
        wrong = {_exp_term_tex(k * a, a) + _plus(P5._lin(m, 0)): 'k67.primitive_times_a',
                 _exp_term_tex(k, a) + _plus(P5._lin(m, 0)): 'k67.primitive_factor_missing',
                 _exp_term_tex(k * a, a): 'k67.primitive_derivative'}
        record('m67_in3_which', form='exp', k=k, a=a, m=m)
    texts = [rf"\({right_tex}\)"] + [rf"\({t}\)" for t in wrong if t != right_tex]
    texts = list(dict.fromkeys(texts))
    notes = {rf"\({t}\)": n for t, n in wrong.items() if t != right_tex}
    random.shuffle(texts)
    o, letter = P5._fixed_options(texts, rf"\({right_tex}\)", notes)
    q = rf"Which function is a primitive of \(f(x) = {f_tex}\)?"
    s = (rf"A primitive \(F\) has \(F^{{\prime}}(x) = f(x)\): differentiate \({right_tex}\) to check that it gives "
         rf"\({f_tex}\). Answer: <strong>{letter}</strong>")
    return q, s, 'Differentiate each option: the primitive gives f back.', 1, o, letter


@practice_kind('K245')
def in3_area_function(tier):
    if tier == F_:
        f = random.choice((2, 3, 4, 6)) * X ** 2 + random.choice((1, 2, 5, -1)) * X + random.randint(1, 6)
        A = sp.integrate(f, (X, 0, X))
        q = (rf"\(A(x)\) is the area under the graph of \(f(t) = {tex(f.subs(X, T_))}\) from \(t = 0\) to \(t = x\). "
             rf"Find \(A^{{\prime}}(x)\).")
        s = rf"The derivative of the area function is the function itself: \(A^{{\prime}}(x) = f(x) = {tex(f)}\)."
        ans, slip, note, form = f, A, 'k67.area_function_primitive', 'f_given'
        record('m67_in3_area_function', form=form, fn=key(f))
    else:
        A = random.choice((1, 2, 3)) * X ** 3 + random.choice((1, 3, 5, -1)) * X ** 2 + random.choice((2, 4, 7)) * X
        f = sp.diff(A, X)
        q = rf"\(A(x) = {tex(A)}\) is the area under the graph of a function \(f\) from 0 to \(x\). Find \(f(x)\)."
        s = rf"\(A^{{\prime}}(x) = f(x)\), so \(f(x) = {tex(f)}\)."
        ans, slip, note, form = f, sp.integrate(A, (X, 0, X)), 'k67.area_function_integrated', 'A_given'
        record('m67_in3_area_function', form=form, fn=key(A))
    return practice(q, s, "A′(x) = f(x): the derivative of the area function is f.", 1, key(sp.expand(ans)),
                    atype='expression', fmt='e.g. 3x² + 5', answer_slips=_slips((key(sp.expand(slip)), note)))


@practice_kind('K246')
def in3_primitive(tier):
    if tier == F_:
        f = random.choice((3, 6, -3)) * X ** 2 + random.choice((2, 4, -2)) * X + random.choice((1, -5, 3))
        x0 = random.choice((1, 2, -1))
        form = 'poly'
        f_tex = tex(f)
    elif tier == I_:
        a = random.choice((2, 3, -2, 4))
        k = a * random.choice((1, 2, 3, -1))
        f, x0, form = k * sp.exp(a * X), 0, 'exp'
        f_tex = _exp_term_tex(k, a)
    else:
        a = random.choice((2, 3))
        b = random.choice([v for v in (1, 3, -1) if v % a])     # no common factor: 3/(3x + 3) is really 1/(x + 1)
        k = a * random.choice((1, 2, 3))
        x0 = random.choice([v for v in (1, 2, 3) if a * v + b > 1])
        f, form = k / (a * X + b), 'recip'
        f_tex = rf"\dfrac{{{k}}}{{{tex(a * X + b)}}}"
    dom = rf", for \(x>{_num_tex(F(-b, a))}\)" if form == 'recip' else ''     # where ln(ax + b) is defined
    t = T_
    G = sp.integrate(f.subs(X, t), t).subs(t, X)
    Fx = sp.expand(G - G.subs(X, x0))
    q = rf"Find the primitive \(F\) of \(f(x) = {f_tex}\){dom} with \(F({x0}) = 0\)."
    s = (rf"The primitives are \({_tex(G)}+C\). \(F({x0}) = 0\) gives \(C = {_tex(-G.subs(X, x0))}\), so "
         rf"\(F(x) = {_tex(Fx)}\).")
    record('m67_in3_primitive', form=form, fn=key(f), x0=x0)
    return practice(q, s, "Write the primitives with + C, then use F(a) = 0 to find C.", 1, key(Fx), atype='expression',
                    fmt='e.g. x³ − 2x + 5', answer_slips=_slips((key(G) if G.subs(X, x0) != 0 else None,
                                                                 'k67.primitive_no_constant')))


@practice_kind('K248')
def in3_definite(tier):
    return P5.di_polynomial(tier)


@practice_kind('K249')
def in3_properties(tier):
    return P5.di_combine(tier)


@practice_kind('K250')
def in3_area_sign(tier):
    return P5.di_area_sign(tier)


def _bisect(h, lo, hi):
    for _ in range(80):
        mid = (lo + hi) / 2
        if (h(lo) < 0) == (h(mid) < 0):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _meets(h, lo=-8.0, hi=8.0, step=0.01):
    out, x = [], lo
    while x < hi:
        if h(x) == 0:
            out.append(x)
        elif h(x) * h(x + step) < 0:
            out.append(_bisect(h, x, x + step))
        x += step
    return out


@practice_kind('K253')
def in3_gdc_area(tier):
    import mpmath
    if tier == I_:
        c = random.choice((3, 4, 5, 6))
        b = F(random.choice(('0.5', '1')))
        f, g = c - X ** 2, sp.exp(_R(b) * X)
        f_tex, g_tex = tex(f), (r"e^{x}" if b == 1 else rf"e^{{{_dec(b)}x}}")
        form = 'parab_exp'
        rec = {'c': c, 'b': _dec(b)}
    else:
        k = random.choice((2, 3, 4))
        f, g = X + k, sp.exp(X)
        f_tex, g_tex = tex(f), r"e^{x}"
        form = 'exp_line'
        rec = {'k': k}
    h = sp.lambdify(X, f - g)
    meet = _meets(lambda v: float(h(v)))
    x1, x2 = meet[0], meet[-1]
    area = float(mpmath.quad(lambda v: abs(float(h(float(v)))), [x1, x2]))
    k_, text = _gdc(area)
    q = (rf"The graphs of \(f(x) = {f_tex}\) and \(g(x) = {g_tex}\) meet at two points. Find the area of the region "
         rf"between them, to 3 significant figures.")
    s = (rf"With the GDC, the graphs meet at \(x\approx {sig3(x1)}\) and \(x\approx {sig3(x2)}\). Between them \(f\) is "
         rf"above \(g\), so the area is \(\displaystyle\int_{{{sig3(x1)}}}^{{{sig3(x2)}}}\left|f(x)-g(x)\right|dx\approx "
         rf"{text}\) (keep the meeting points in the GDC's memory, not rounded).")
    record('m67_in3_gdc_area', form=form, **rec)
    if form == 'parab_exp':
        r = math.sqrt(c)
        wrong = float(mpmath.quad(lambda v: abs(float(h(float(v)))), [-r, r]))
        slip = (_gdc(wrong)[0], 'k67.area_wrong_ends')
    else:
        slip = (_gdc(-area)[0], 'k67.area_between_order')
    return practice(q, s, "Find where the graphs meet, then integrate |f(x) − g(x)| between those x-values.", 1, k_,
                    atype='rounded', fmt='e.g. 6.42', answer_slips=_slips(slip))


# =====================================================================================================================
# 3p_integration_applications
# =====================================================================================================================

@practice_kind('K254')
def ia_displacement(tier):
    if tier in (F_, I_):
        q_ = random.choice((1, 2, 3, 4))
        t0 = random.choice((2, 3, 4, 5))
        p_ = q_ * t0
        T = t0 + random.choice((1, 2, 3))
        v = p_ - q_ * X
        want = 'displacement' if tier == F_ else 'distance'
    else:
        p_ = random.choice((2, 3, 4))
        T = p_ + random.choice((1, 2))
        v = X ** 2 - p_ * X
        t0 = p_
        want = 'distance'
    pieces = [sp.integrate(v, (X, 0, t0)), sp.integrate(v, (X, t0, T))]
    disp, dist = _F(sum(pieces)), _F(sum(abs(p) for p in pieces))
    v_tex = tex(v.subs(X, T_))
    q = (rf"A particle moves along a line with velocity \(v(t) = {v_tex}\) m/s. Find the {want} it covers from \(t = 0\) "
         rf"to \(t = {T}\) seconds." if want == 'distance' else
         rf"A particle moves along a line with velocity \(v(t) = {v_tex}\) m/s. Find its displacement from \(t = 0\) to "
         rf"\(t = {T}\) seconds.")
    s = (rf"\(v\) changes sign at \(t = {t0}\). The integrals from 0 to {t0} and from {t0} to {T} are "
         rf"\({_num_tex(_F(pieces[0]))}\) and \({_num_tex(_F(pieces[1]))}\). ")
    if want == 'displacement':
        s += rf"The displacement is their sum, \({_num_tex(disp)}\) m (motion backwards counts as negative)."
        ans, slip, note = disp, dist, 'k67.displacement_not_distance'
    else:
        s += rf"The distance adds their sizes: \({_num_tex(dist)}\) m."
        ans, slip, note = dist, disp, 'k67.area_signed'
    record('m67_ia_motion', want=want, fn=key(v), T=T)
    return practice(q, s, "Displacement: the integral of v. Distance: the integral of |v|, split where v changes sign.", 1,
                    _num_key(ans), atype='fraction', answer_slips=_slips((_num_key(slip), note)))


@practice_kind('K255')
def ia_table(tier):
    h = 2 if tier == F_ else random.choice((5, 10))
    n = random.choice((4, 5, 6))
    vs = [random.randint(0, 3)]
    for _ in range(n):
        vs.append(vs[-1] + random.randint(1, 5))
    times = [i * h for i in range(n + 1)]
    value = h * sum(vs[:-1])
    q = (f"A car's speed is measured every {h} seconds. Estimate the distance it covers during these {n * h} seconds with left "
         f"rectangles, in metres." + table_html([('\\(t\\) (s)',) + tuple(times), ('\\(v\\) (m/s)',) + tuple(vs)]))
    s = (rf"Each strip is {h} s wide and as high as the speed at its start, so the last speed is not used: "
         + chain(rf"{h}\times\left({' + '.join(str(v) for v in vs[:-1])}\right)", str(value)) + " m.")
    record('m67_ia_table', h=h, vs=','.join(map(str, vs)))
    return practice(q, s, "Left rectangles: width × each speed except the last.", 1, str(value), atype='number',
                    answer_slips=_slips((str(h * sum(vs)), 'k67.left_last_included'),
                                        (str(sum(vs[:-1])), 'k67.strip_width_forgotten')))


@practice_kind('K257')
def ia_acceleration(tier):
    if tier == F_:
        v0 = random.choice((5, 8, 10, 12, 15))
        a = F(random.choice(('2', '3', '1.5', '0.5', '4')))
        t = random.randint(2, 10)
        ans, slip, note = v0 + a * t, a * t, 'k67.motion_forgot_v0'
        q = (rf"A car moving at \({v0}\) m/s speeds up with a constant acceleration of \({_dec(a)}\) m/s². What is its "
             rf"speed after \({t}\) seconds, in m/s?")
        s = (rf"\(v(t) = \displaystyle\int {_dec(a)}\,dt = {_dec(a)}t+C\) with \(v(0) = {v0}\), so \(C = {v0}\) and "
             rf"\(v({t}) = {_dec(a)}\times {t}+{v0} = {_num_tex(ans)}\) m/s.")
        record('m67_ia_accel', form='speed', v0=v0, a=_dec(a), t=t)
    elif tier == I_:
        v0 = random.choice((10, 12, 15, 20, 24, 30))
        d = random.choice((2, 3, 4, 5, 6, 8))
        ans, slip, note = F(v0 * v0, 2 * d), F(v0 * v0, d), 'k67.stopping_half_missing'
        q = (rf"A car moving at \({v0}\) m/s brakes with a constant deceleration of \({d}\) m/s². How far does it travel "
             rf"before it stops, in metres?")
        s = (rf"\(v(t) = {v0}-{d}t\), which is 0 at \(t = {_num_tex(F(v0, d))}\). The distance is "
             rf"\(\displaystyle\int_{{0}}^{{{_num_tex(F(v0, d))}}}({v0}-{d}t)\,dt = {_num_tex(ans)}\) m (the area of a "
             rf"triangle under the speed-time graph).")
        record('m67_ia_accel', form='stop', v0=v0, d=d)
    else:
        k = random.choice((1, 2, 3, 6))
        v0 = random.choice((2, 5, 10))
        T = random.choice((2, 3, 4))
        ans = F(v0 * T) + F(k * T ** 3, 6)
        slip, note = F(k * T ** 3, 6), 'k67.motion_forgot_v0'
        k_tex = '' if k == 1 else str(k)
        q = (rf"A particle has acceleration \(a(t) = {k_tex}t\) m/s², with \(v(0) = {v0}\) m/s and \(s(0) = 0\). Find "
             rf"\(s({T})\), in metres.")
        c2, c3 = F(k, 2), F(k, 6)
        c2_tex, c3_tex = ('' if c2 == 1 else frac_tex(c2)), ('' if c3 == 1 else frac_tex(c3))
        s = (rf"\(v(t) = {c2_tex}t^2+{v0}\) (using \(v(0) = {v0}\)) and \(s(t) = {c3_tex}t^3+{v0}t\) "
             rf"(using \(s(0) = 0\)), so \(s({T}) = {_num_tex(ans)}\) m.")
        record('m67_ia_accel', form='linear', v0=v0, k=k, t=T)
    return practice(q, s, "Integrate a to get v, then v to get s, using the starting values for the constants.", 1,
                    _num_key(ans), atype='fraction', answer_slips=_slips((_num_key(slip), note)))


@practice_kind('K258')
def ia_total_rate(tier):
    V0 = random.choice((50, 100, 120, 200, 500))
    if tier == F_:
        p_, q_ = 0, random.choice((2, 3, 4, 6))
        T = random.choice((5, 10, 12, 15, 20))
    elif tier == I_:
        p_, q_ = random.choice((5, 10, 20)), random.choice((1, 2, 4))
        T = random.choice((5, 6, 10, 12))
    else:
        q_ = random.choice((1, 2, 3, 5))
        p_ = q_ * random.choice((4, 6, 8, 10))
        T = p_ // q_
        q_ = -q_
    rate = p_ + q_ * X
    added = _F(sp.integrate(rate, (X, 0, T)))
    rate_tex = tex(rate.subs(X, T_))
    if tier == D_:
        q = (rf"A tank contains \({V0}\) litres of water at \(t = 0\). Water flows in at \(r(t) = {rate_tex}\) litres per "
             rf"minute until the flow stops. How much water does the tank contain then?")
        s = (rf"The flow stops when \(r(t) = 0\), at \(t = {T}\). The water added is "
             rf"\(\displaystyle\int_{{0}}^{{{T}}}\left({rate_tex}\right)dt = {_num_tex(added)}\) litres, so the tank holds "
             rf"\({V0}+{_num_tex(added)} = {_num_tex(V0 + added)}\) litres.")
    else:
        q = (rf"A tank contains \({V0}\) litres of water at \(t = 0\). Water flows in at \(r(t) = {rate_tex}\) litres per "
             rf"minute. How much water does the tank contain after \({T}\) minutes?")
        s = (rf"The water added is \(\displaystyle\int_{{0}}^{{{T}}}\left({rate_tex}\right)dt = {_num_tex(added)}\) litres, so the tank "
             rf"holds \({V0}+{_num_tex(added)} = {_num_tex(V0 + added)}\) litres.")
    record('m67_ia_total', V0=V0, p=p_, q=q_, T=T, derived=('T',) if tier == D_ else ())
    return practice(q, s, "The integral of the rate gives the change: add the amount at the start.", 1,
                    _num_key(V0 + added), atype='fraction', answer_slips=_slips((_num_key(added), 'k67.total_start_forgotten')))


@practice_kind('K259')
def ia_volume(tier):
    lo = random.choice((0, 1)) if tier == I_ else 0
    hi = lo + random.choice((2, 3, 4, 5))
    if tier == I_:
        m, c = 0, random.choice((2, 3, 4, 5))
        shape = 'a cylinder'
    else:
        m, c = random.choice((1, 2, 3)), random.choice((0, 1, 2))
        shape = 'a cone' if c == 0 else 'a frustum (a cone with its top cut off)'
    f = m * X + c
    vol = _F(sp.integrate(f ** 2, (X, lo, hi)))
    q = (rf"Use \(V = \pi\displaystyle\int_a^b y^2\,dx\). The segment of the line \(y = {tex(f)}\) from \(x = {lo}\) to "
         rf"\(x = {hi}\) is rotated about the \(x\)-axis and makes {shape}. Find its volume, as a multiple of \(\pi\).")
    body = rf"\left({tex(sp.expand(f ** 2))}\right)" if m else str(c * c)
    s = chain(r"V", rf"\pi\displaystyle\int_{{{lo}}}^{{{hi}}}y^2\,dx", rf"\pi\displaystyle\int_{{{lo}}}^{{{hi}}}{body}\,dx",
              rf"{frac_tex(vol)}\pi") + '.'
    record('m67_iv_volume', form='line', m=m, c=c, lo=lo, hi=hi)
    return practice(q, s, "V = π ∫ y² dx: square y first.", 1, frac_key(vol), atype='pi_multiple',
                    fmt='e.g. 45 (for 45π)',
                    answer_slips=_slips((frac_key(_F(sp.integrate(f, (X, lo, hi)))), 'k67.volume_not_squared')))


@practice_kind('K260')
def ia_arc_line(tier):
    if tier == F_:
        m = F(random.choice((1, 2, 3, -2, -1)))
    else:
        m = F(*random.choice(((3, 4), (4, 3), (5, 12), (1, 2), (-3, 4), (-1, 2))))
    c = random.randint(-3, 4)
    a = random.choice((0, 1, -1))
    b = a + random.choice((2, 3, 4, 6))
    L = (b - a) * sp.sqrt(1 + _R(m) ** 2)
    f = _R(m) * X + c
    q = (rf"Use \(L = \displaystyle\int_{{a}}^{{b}}\sqrt{{1+f^{{\prime}}(x)^2}}\,dx\) to find the length of the line "
         rf"\(y = {tex(f)}\) from \(x = {a}\) to \(x = {b}\). Give the exact value.")
    m_tex = frac_tex(m) if m > 0 and m.denominator == 1 else r'\left(' + frac_tex(m) + r'\right)'
    rise = abs(m) * (b - a)
    rise_tex = _num_tex(rise) if rise.denominator == 1 else '(' + _num_tex(rise) + ')'
    s = (rf"\(f^{{\prime}}(x) = {frac_tex(m)}\), so "
         + chain(*[rf"L", rf"\displaystyle\int_{{{a}}}^{{{b}}}\sqrt{{1+{m_tex}^2}}\,dx",
                   rf"{b - a}\sqrt{{{frac_tex(1 + m * m)}}}"]
                 + ([tex(L)] if (1 + m * m).denominator != 1 or sp.sqrt(_R(1 + m * m)).is_rational else []))
         + rf". Check with Pythagoras: across \({b - a}\) and up or down \({_num_tex(rise)}\), and "
           rf"\(\sqrt{{{b - a}^2+{rise_tex}^2}} = {tex(L)}\).")
    record('m67_ia_arc', m=frac_key(m), c=c, a=a, b=b)
    return practice(q, s, "f′(x) = m is constant, so L = (b − a)√(1 + m²).", 1, key(L), atype='exact_value',
                    fmt='e.g. 3√5', answer_slips=_slips((_num_key(abs(m) * (b - a)), 'k67.arc_one_forgotten')))
