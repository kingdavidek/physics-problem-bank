"""European School maths S7 5P, statistics and probability: the first-wave kinds (generators plan, Phase 2a).

Every computed kind records the numbers its question shows with ``record('m67_...')``;
``scripts/gcse_verify/solvers_eursc67_stats.py`` works the answer and every named slip out again from them.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as F

import sympy as sp

from generators.eursc.maths67_kinds import mcq_kind, practice_kind
from generators.eursc.maths67_kinds_tools import D_, F_, I_, frac_key, frac_tex, key, rounded, rounded_key, tex
from generators.eursc.maths_kinds_common import choice, practice, sopts
from generators.shared.verify_hook import record


# =====================================================================================================================
# 5p_continuous_distributions
# =====================================================================================================================

_MEASURED = ('The time a runner takes to finish a race', 'The mass of a newborn baby', 'The height of a tree',
             'The temperature at noon', 'The length of a phone call', 'The volume of water in a bottle')
_COUNTED = ('The number of goals in a football match', 'The number of children in a family',
            'The score shown by a dice', 'The number of cars in a car park', 'The number of emails received in a day',
            'The number of heads in 10 tosses of a coin')


@practice_kind('K182', concept=True)
def cd_which_continuous(tier):
    right = random.choice(_MEASURED)
    texts = [right] + random.sample(_COUNTED, 3)
    q = 'Which of these quantities is a continuous random variable?'
    s = (f'{right} is measured: it can take any value in an interval, so it is continuous. The others are counts, '
         'which take separate values, so they are discrete. Answer: <strong>{L}</strong>')
    return choice(q, s, 'Ask whether you measure it or count it.', 1, texts, right)


from generators.eursc.maths67_kinds_tools import sig3, unit_of  # noqa: E402
from generators.eursc.maths_kinds_common import table_html  # noqa: E402
from generators.shared import option_notes  # noqa: E402


def _slips(*pairs):
    out, seen = [], set()
    for value, note in pairs:
        if value is None or value in seen:
            continue
        seen.add(value)
        out.append([value, note])
    return out


def _dec(v):
    """A Fraction with a terminating decimal, as the decimal: 2.25, -1.375."""
    from decimal import Decimal
    v = F(v)
    d = Decimal(v.numerator) / Decimal(v.denominator)
    return format(d.normalize(), 'f')


def _pts_str(pts):
    return ';'.join(f'{_dec(x)}:{_dec(y)}' for x, y in pts)


# =====================================================================================================================
# 5p_bivariate_statistics
# =====================================================================================================================

@practice_kind('K173')
def bv_mean_point(tier):
    n = {F_: 4, I_: random.choice((5, 6)), D_: random.choice((7, 8))}[tier]
    while True:
        xs = sorted(random.sample(range(1, 21), n))
        ys = [random.randint(2, 40) for _ in range(n)]
        if tier != F_ or (sum(xs) % n == 0 and sum(ys) % n == 0):
            break
    G = (F(sum(xs), n), F(sum(ys), n))
    table = table_html([('\\(x\\)',) + tuple(xs), ('\\(y\\)',) + tuple(ys)])
    q = f"Find the mean point \\(G\\) of these {n} points.{table}"
    def _mean(total):
        v = F(total, n)
        return rf"\dfrac{{{total}}}{{{n}}}" + ('' if v.denominator == n else rf" = {frac_tex(v)}")
    s = (rf"\(\bar x = {_mean(sum(xs))}\) and \(\bar y = {_mean(sum(ys))}\), so "
         rf"\(G\left({frac_tex(G[0])},\,{frac_tex(G[1])}\right)\).")
    record('m67_bv_mean_point', pts=_pts_str(zip(xs, ys)), n=n)
    return practice(q, s, "G has the mean of the x-values and the mean of the y-values as coordinates.", 1,
                    f'({frac_key(G[0])}, {frac_key(G[1])})', atype='point', fmt='e.g. (6, 13/2)',
                    answer_slips=_slips((f'({sum(xs)}, {sum(ys)})', 'k67.mean_not_divided')))


def _scatter_svg(pts, lines):
    """A scatter diagram with candidate lines labelled 1, 2, 3, ... (pts and lines in data units)."""
    W, H, PL, PR, PT, PB = 440, 340, 48, 40, 18, 40
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x_lo, x_hi = 0, max(xs) + 2
    y_lo, y_hi = 0, max(ys) + 6
    sx = lambda x: PL + (float(x) - x_lo) / (x_hi - x_lo) * (W - PL - PR)          # noqa: E731
    sy = lambda y: H - PB - (float(y) - y_lo) / (y_hi - y_lo) * (H - PT - PB)      # noqa: E731
    grid = ''.join(f'<line x1="{sx(x):.0f}" y1="{PT}" x2="{sx(x):.0f}" y2="{H - PB}" stroke="#ddd"/>'
                   for x in range(0, int(x_hi) + 1, 2))
    grid += ''.join(f'<line x1="{PL}" y1="{sy(y):.0f}" x2="{W - PR}" y2="{sy(y):.0f}" stroke="#ddd"/>'
                    for y in range(0, int(y_hi) + 1, 5))
    axes = (f'<line x1="{PL}" y1="{H - PB}" x2="{W - PR}" y2="{H - PB}" stroke="#333"/>'
            f'<line x1="{PL}" y1="{PT}" x2="{PL}" y2="{H - PB}" stroke="#333"/>')
    ticks = ''.join(f'<text x="{sx(x):.0f}" y="{H - PB + 16}" font-size="11" text-anchor="middle" fill="#333">{x}</text>'
                    for x in range(0, int(x_hi) + 1, 2))
    ticks += ''.join(f'<text x="{PL - 6}" y="{sy(y) + 4:.0f}" font-size="11" text-anchor="end" fill="#333">{y}</text>'
                     for y in range(0, int(y_hi) + 1, 5))
    dots = ''.join(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="4.5" fill="#01696f"/>' for x, y in pts)
    colours = ('#a13544', '#3b5bdb', '#b7791f', '#6b46c1')
    dashes = ('', '6,4', '2,3', '10,3,2,3')
    lines_svg = ''
    for k, (m, p) in enumerate(lines):
        x1, x2 = x_lo, x_hi
        y1, y2 = m * x1 + p, m * x2 + p
        # clip to the frame
        if y1 < y_lo:
            x1, y1 = (y_lo - p) / m, y_lo
        if y1 > y_hi:
            x1, y1 = (y_hi - p) / m, y_hi
        if y2 > y_hi:
            x2, y2 = (y_hi - p) / m, y_hi
        if y2 < y_lo:
            x2, y2 = (y_lo - p) / m, y_lo
        dash = f' stroke-dasharray="{dashes[k]}"' if dashes[k] else ''
        lines_svg += (f'<line x1="{sx(x1):.1f}" y1="{sy(y1):.1f}" x2="{sx(x2):.1f}" y2="{sy(y2):.1f}" '
                      f'stroke="{colours[k]}" stroke-width="2"{dash}/>'
                      f'<text x="{sx(x2) + 4:.0f}" y="{sy(y2) + 4:.0f}" font-size="13" font-weight="bold" '
                      f'fill="{colours[k]}">{k + 1}</text>')
    return (f'<div style="text-align:center;margin:10px 0;"><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'style="background:#f9f8f5;border-radius:8px;display:block;margin:0 auto;max-width:100%;" role="img" '
            f'aria-label="A scatter diagram with {len(lines)} numbered lines">{grid}{axes}{ticks}{dots}{lines_svg}</svg></div>')


@mcq_kind('K174')
def bv_line_by_eye(tier):
    n = 8
    while True:
        m0 = F(random.choice((1, 2, 3)), 2) * random.choice((1, 1, -1))
        p0 = random.randint(8, 14) if m0 > 0 else random.randint(24, 30)
        xs = sorted(random.sample(range(1, 15), n))
        ys = [max(1, int(m0 * x + p0 + random.choice((-3, -2, -1, 1, 2, 3)))) for x in xs]
        gx, gy = F(sum(xs), n), F(sum(ys), n)
        sxy = sum((x - gx) * (y - gy) for x, y in zip(xs, ys))
        sxx = sum((x - gx) ** 2 for x in xs)
        m = sxy / sxx
        if abs(m - m0) <= F(1, 4) and abs(m) >= F(1, 4):
            break
    p = gy - m * gx
    lines = {'good': (m, p), 'shifted': (m, p + 6 if m > 0 else p - 6), 'steep': (2 * m + (1 if m > 0 else -1), gy - (2 * m + (1 if m > 0 else -1)) * gx),
             'flat': (F(0) if tier == F_ else -m, gy if tier == F_ else gy + m * gx)}
    order = random.sample(tuple(lines), 4)
    svg = _scatter_svg(list(zip(xs, ys)), [lines[k] for k in order])
    texts = [f'Line {i + 1}' for i in range(4)]
    right = texts[order.index('good')]
    notes = {texts[order.index('shifted')]: 'k67.eye_line_not_through_g',
             texts[order.index('steep')]: 'k67.eye_line_slope', texts[order.index('flat')]: 'k67.eye_line_slope'}
    option_notes.register({t: n_ for t, n_ in notes.items()})
    letters = 'ABCD'
    o = [f'{letters[i]}  {t}' for i, t in enumerate(texts)]
    letter = letters[texts.index(right)]
    q = f"Which numbered line is a good line of best fit for this scatter diagram?{svg}"
    s = (rf"The mean point is \(G\left({frac_tex(gx)},\,{frac_tex(gy)}\right)\). A good line passes through \(G\), follows the "
         rf"direction of the points and leaves about as many points above it as below: that is {right.lower()}. "
         rf"Answer: <strong>{letter}</strong>")
    rec = {'pts': _pts_str(zip(xs, ys))}
    for i, k in enumerate(order):
        rec[f'line{i + 1}'] = f'{frac_key(lines[k][0])},{frac_key(lines[k][1])}'
    record('m67_bv_line_by_eye', **rec)
    return q, s, 'Find G first: a good line passes through it and follows the trend.', 1, o, letter


def _R(v):
    v = F(v)
    return sp.Rational(v.numerator, v.denominator)


@practice_kind('K175')
def bv_least_squares(tier):
    while True:
        xb, yb = F(random.choice((4, 5, 6, 8, 10))), random.choice((20, 24, 30, 35, 42))
        sxx = F(random.choice((2, 4, 5, 8, 10))) if tier != D_ else F(random.choice((F(5, 2), F(9, 4), 4, 6)))
        m = F(random.choice((1, 2, 3, -1, -2, 5)), random.choice((1, 2)))
        if tier == D_:
            xb = F(random.choice((7, 9, 11)), 2)
        sxy = m * sxx
        p = yb - m * xb
        if p != 0 and abs(m) != 1:
            break
    X = sp.Symbol('x', real=True)
    line = _R(m) * X + _R(p)
    q = (rf"For a set of data, \(\bar x = {frac_tex(xb)}\), \(\bar y = {yb}\), \(s_{{xy}} = {frac_tex(sxy)}\) and "
         rf"\(s_x^2 = {frac_tex(sxx)}\). Find the least squares line of \(y\) on \(x\), in the form \(y = mx+p\).")
    s = (rf"\(m = \dfrac{{s_{{xy}}}}{{s_x^2}} = {frac_tex(m)}\), and the line passes through \(G\): "
         rf"\(p = \bar y-m\bar x = {frac_tex(p)}\). So \(y = {tex(line)}\).")
    record('m67_bv_least_squares', xb=frac_key(xb), yb=yb, sxy=frac_key(sxy), sxx=frac_key(sxx))
    flipped = sxx / sxy
    slips = [(key(_R(flipped) * X + _R(yb - flipped * xb)), 'k67.lsq_slope_flipped'),
             (key(_R(m) * X + _R(yb + m * xb)), 'k67.lsq_intercept_sign')]
    return practice(q, s, "m = s_xy / s_x², and the line passes through G(x̄, ȳ).", 1, key(line), atype='expression',
                    fmt='e.g. y = 2x + 13', answer_slips=_slips(*slips))


@practice_kind('K177')
def bv_r_squared(tier):
    r = F(random.choice((60, 65, 70, 75, 80, 85, 90, 95)), 100) * (1 if tier == F_ else random.choice((1, -1)))
    if tier == D_:
        r2 = r * r
        slope = random.choice(('increasing', 'decreasing'))
        r = abs(r) if slope == 'increasing' else -abs(r)
        q = (rf"The least squares line of a data set is {slope} and its coefficient of determination is \(r^2 = {_dec(r2)}\). "
             rf"Find Pearson's \(r\).")
        s = rf"\(r = \pm\sqrt{{{_dec(r2)}}} = \pm {_dec(abs(r))}\), and \(r\) has the sign of the slope: \(r = {_dec(r)}\)."
        record('m67_bv_r_squared', form='r_from_r2', r2=_dec(r2), slope=slope)
        return practice(q, s, "r² is the square of r; r has the sign of the slope.", 1, _dec(r), atype='number',
                        answer_slips=_slips((_dec(-r), 'k67.r_sign_from_slope')))
    q = (rf"Pearson's correlation coefficient of a data set is \(r = {_dec(r)}\). What percentage of the variation in \(y\) does "
         rf"the least squares line explain?")
    pct = r * r * 100
    s = rf"The coefficient of determination is \(r^2 = {_dec(r * r)}\), so the line explains \({_dec(pct)}\,\%\)."
    record('m67_bv_r_squared', form='percent', r=_dec(r))
    return practice(q, s, "The coefficient of determination r² is the share of the variation the line explains.", 1,
                    _dec(pct), atype='number', answer_slips=_slips((_dec(abs(r) * 100), 'k67.r_not_squared')))


@practice_kind('K179')
def bv_exp_model(tier):
    m = F(random.randint(5, 40), 100) * random.choice((1, -1))
    p = F(random.randint(5, 35), 10)
    C = sp.exp(sp.Rational(p.numerator, p.denominator))
    text = rounded(C, 2)
    q = (rf"The least squares line of \(\ln y\) on \(x\) is \(\ln y = {_dec(m)}x+{_dec(p)}\). Write the model as "
         rf"\(y = Ce^{{mx}}\) and find \(C\), to 2 decimal places.").replace('+-', '-')
    s = (rf"\(y = e^{{{_dec(m)}x+{_dec(p)}}} = e^{{{_dec(p)}}}\,e^{{{_dec(m)}x}}\), so \(C = e^{{{_dec(p)}}}\approx {text}\).")
    record('m67_bv_exp_model', m=_dec(m), p=_dec(p))
    return practice(q, s, "e^(mx + p) = e^p · e^(mx).", 1, rounded_key(text), atype='rounded', fmt='e.g. 7.39',
                    answer_slips=_slips((rounded_key(rounded(_R(p), 2)), 'k67.c_is_p')))


@practice_kind('K180')
def bv_predict(tier):
    m = F(random.randint(5, 40), 10) * random.choice((1, -1))
    p = F(random.randint(10, 300), 10)
    x0 = random.choice((3, 4, 5, 6, 7, 8, 12, 15)) if tier != D_ else F(random.choice((25, 35, 45, 75)), 10)
    y0 = m * x0 + p
    q = (rf"The least squares line of \(y\) on \(x\) is \(y = {_dec(m)}x+{_dec(p)}\). Estimate \(y\) for \(x = {_dec(x0)}\).")
    s = rf"\(y = {_dec(m)}\times {_dec(x0)}+{_dec(p)} = {_dec(y0)}\)."
    record('m67_bv_predict', m=_dec(m), p=_dec(p), x=_dec(x0))
    return practice(q, s, "Put the value of x into the equation of the line.", 1, _dec(y0), atype='number',
                    answer_slips=_slips((_dec(m * x0), 'k67.predict_forgot_p')))


# =====================================================================================================================
# 5p_continuous_distributions (K182 above)
# =====================================================================================================================

def _density(form, a, k=None, c=None):
    """(f(x) without k as a SymPy expression, its TeX with k)."""
    X = sp.Symbol('x', real=True)
    return {
        'const': (sp.Integer(1), 'k'),
        'kx': (X, 'kx'),
        'kx2': (X ** 2, 'kx^2'),
        'k_a_minus_x': (a - X, f'k({a}-x)'),
        'k_x2_plus_c': (X ** 2 + (c or 0), f'k(x^2+{c})'),
    }[form]


def _k_for(form, a, c=None):
    X = sp.Symbol('x', real=True)
    g, _ = _density(form, a, c=c)
    return 1 / sp.integrate(g, (X, 0, a))


@practice_kind('K183')
def cd_find_k(tier):
    form = {F_: random.choice(('const', 'kx')), I_: random.choice(('kx2', 'k_a_minus_x')),
            D_: 'k_x2_plus_c'}[tier]
    a = random.choice((1, 2, 3, 4, 5, 6)) if tier != D_ else random.choice((1, 2, 3))
    c = random.choice((1, 2, 3)) if form == 'k_x2_plus_c' else None
    k = _k_for(form, a, c)
    g, f_tex = _density(form, a, c=c)
    X = sp.Symbol('x', real=True)
    area = sp.integrate(g, (X, 0, a))
    q = (rf"\(f(x) = {f_tex}\) on \([0,\,{a}]\) (and 0 elsewhere) is a probability density function. Find the constant "
         rf"\(k\).")
    s = (rf"The total area is 1: \(\displaystyle\int_0^{{{a}}}{f_tex}\,dx = {tex(area)}k = 1\), so \(k = {tex(k)}\).")
    s = s.replace(r"= 1k = 1", r"= k = 1")
    record('m67_cd_find_k', form=form, a=a, **({'c': c} if c else {}))
    return practice(q, s, "Set the integral of f over the whole interval equal to 1.", 1, key(k), atype='fraction',
                    answer_slips=_slips((key(1 / k) if k != 1 else None, 'k67.density_k_reciprocal')))


def _random_density(tier):
    form = random.choice(('kx', 'kx2', 'k_a_minus_x')) if tier != F_ else random.choice(('const', 'kx'))
    a = random.choice((2, 3, 4))
    k = _k_for(form, a)
    g, _ = _density(form, a)
    f = sp.expand(k * g)
    return form, a, f


def _f_tex(f, a):
    return rf"\(f(x) = {tex(f)}\) on \([0,\,{a}]\) (and 0 elsewhere)"


@practice_kind('K184')
def cd_probability(tier):
    form, a, f = _random_density(tier)
    X = sp.Symbol('x', real=True)
    while True:
        c, d = sorted(random.sample([F(i, 2) for i in range(0, 2 * a + 1)], 2))
        if tier == F_:
            c = F(0)
        if (c, d) != (0, a):
            break
    prob = sp.integrate(f, (X, _R(c), _R(d)))
    q = rf"\(X\) has the density {_f_tex(f, a)}. Find \(P({frac_tex(c)}\leq X\leq {frac_tex(d)})\)."
    s = (rf"\(P = \displaystyle\int_{{{frac_tex(c)}}}^{{{frac_tex(d)}}}\left({tex(f)}\right)dx = {tex(prob)}\).")
    record('m67_cd_probability', form=form, a=a, c=frac_key(c), d=frac_key(d))
    slip = f.subs(X, _R(d)) - f.subs(X, _R(c))
    return practice(q, s, "A probability is an area: integrate the density from c to d.", 1, key(prob), atype='fraction',
                    answer_slips=_slips((key(slip) if slip != prob and form != 'const' else None,
                                         'k67.density_not_integrated')))


@practice_kind('K185')
def cd_cdf(tier):
    a = random.choice((2, 3, 4, 5))
    n = 2 if tier == F_ else random.choice((2, 3))
    X = sp.Symbol('x', real=True)
    Fx = X ** n / a ** n
    c, d = sorted(random.sample(range(0, a + 1), 2))
    if tier == D_:
        c, d = sorted(random.sample([F(i, 2) for i in range(0, 2 * a + 1)], 2))
    prob = Fx.subs(X, _R(d)) - Fx.subs(X, _R(c))
    q = (rf"The cumulative distribution function of \(X\) is \(F(x) = {tex(Fx)}\) for \(0\leq x\leq {a}\). Find "
         rf"\(P({frac_tex(F(c))}\leq X\leq {frac_tex(F(d))})\).")
    s = rf"\(P = F({frac_tex(F(d))})-F({frac_tex(F(c))}) = {tex(prob)}\)."
    record('m67_cd_cdf', a=a, n=n, c=frac_key(F(c)), d=frac_key(F(d)))
    return practice(q, s, "P(c ≤ X ≤ d) = F(d) − F(c).", 1, key(prob), atype='fraction',
                    answer_slips=_slips((key(Fx.subs(X, _R(d))) if c != 0 else None, 'k67.cdf_one_end')))


@practice_kind('K188')
def cd_expectation(tier):
    form, a, f = _random_density(tier)
    X = sp.Symbol('x', real=True)
    E = sp.integrate(X * f, (X, 0, a))
    q = rf"\(X\) has the density {_f_tex(f, a)}. Find \(E(X)\)."
    s = rf"\(E(X) = \displaystyle\int_0^{{{a}}}x\,f(x)\,dx = {tex(E)}\)."
    record('m67_cd_expectation', form=form, a=a)
    mid = sp.Rational(a, 2)
    return practice(q, s, "E(X) is the integral of x f(x).", 1, key(E), atype='fraction',
                    answer_slips=_slips((key(mid) if mid != E else None, 'k67.expectation_midpoint')))


@practice_kind('K189')
def cd_variance(tier):
    X = sp.Symbol('x', real=True)
    if tier == I_:
        E = F(random.randint(2, 9), random.choice((1, 2, 4)))
        E2 = E * E + F(random.randint(1, 12), random.choice((1, 4, 8)))
        var = E2 - E * E
        q = rf"For a continuous random variable, \(E(X) = {frac_tex(E)}\) and \(E(X^2) = {frac_tex(E2)}\). Find \(\text{{Var}}(X)\)."
        s = rf"\(\text{{Var}}(X) = E(X^2)-E(X)^2 = {frac_tex(E2)}-\left({frac_tex(E)}\right)^2 = {frac_tex(var)}\)."
        record('m67_cd_variance', form='given', E=frac_key(E), E2=frac_key(E2))
        slip = E2 - E
        return practice(q, s, "Var(X) = E(X²) − E(X)².", 1, frac_key(var), atype='fraction',
                        answer_slips=_slips((frac_key(slip), 'k67.variance_not_squared')))
    form, a, f = _random_density(I_)
    E = sp.integrate(X * f, (X, 0, a))
    E2 = sp.integrate(X ** 2 * f, (X, 0, a))
    var = E2 - E ** 2
    q = rf"\(X\) has the density {_f_tex(f, a)}. Find \(\text{{Var}}(X)\)."
    s = (rf"\(E(X) = {tex(E)}\) and \(E(X^2) = \displaystyle\int_0^{{{a}}}x^2f(x)\,dx = {tex(E2)}\), so "
         rf"\(\text{{Var}}(X) = {tex(E2)}-\left({tex(E)}\right)^2 = {tex(var)}\).")
    record('m67_cd_variance', form=form, a=a)
    return practice(q, s, "Var(X) = E(X²) − E(X)².", 1, key(var), atype='fraction',
                    answer_slips=_slips((key(E2 - E), 'k67.variance_not_squared')))


# =====================================================================================================================
# 5p_normal_distribution
# =====================================================================================================================

def _phi(z):
    return 0.5 * (1 + math.erf(float(z) / math.sqrt(2)))


def _sig3_key(v):
    t = sig3(v)
    return rounded_key(t), t


@practice_kind('K191')
def nd_gdc_probability(tier):
    mu = random.choice((20, 50, 75, 100, 150, 170))
    sd = random.choice((2, 3, 4, 5, 8, 10, 12))
    form = {F_: 'le', I_: random.choice(('ge', 'le')), D_: 'between'}[tier]
    if form == 'between':
        a = mu - random.choice((1, 2)) * sd + random.choice((0, 1))
        b = mu + random.choice((1, 2)) * sd - random.choice((0, 1))
        p = _phi((b - mu) / sd) - _phi((a - mu) / sd)
        what = rf"P({a}\leq X\leq {b})"
        slip_p = _phi((b - mu) / sd ** 2) - _phi((a - mu) / sd ** 2)
    else:
        b = mu + random.choice([v for v in range(-2 * sd, 2 * sd + 1) if v])
        p = _phi((b - mu) / sd) if form == 'le' else 1 - _phi((b - mu) / sd)
        what = rf"P(X\leq {b})" if form == 'le' else rf"P(X\geq {b})"
        slip_p = 1 - p
    k, text = _sig3_key(p)
    q = (rf"\(X\sim N({mu},\,{sd * sd})\). Find \({what}\), to 3 significant figures.")
    s = (rf"Here \(\sigma = \sqrt{{{sd * sd}}} = {sd}\). With the normal cumulative distribution of the calculator "
         rf"(mean \({mu}\), standard deviation \({sd}\)): \({what}\approx {text}\).")
    record('m67_nd_probability', form=form, mu=mu, var=sd * sd, **({'a': a} if form == 'between' else {}), b=b)
    note = 'k67.normal_variance_as_sd' if form == 'between' else 'k67.normal_wrong_tail'
    return practice(q, s, "N(μ, σ²) gives the variance: σ is its square root.", 1, k, atype='rounded', fmt='e.g. 0.841',
                    answer_slips=_slips((_sig3_key(slip_p)[0], note)))


@practice_kind('K193')
def nd_standardise(tier):
    mu = random.choice((20, 50, 64, 100, 150, 170))
    sd = random.choice((2, 4, 5, 8, 10)) if tier != D_ else random.choice((F(5, 2), F(3, 2), 12, 15))
    z = F(random.randint(-25, 25), 4) if tier != F_ else F(random.randint(-6, 6), 2)
    if z == 0:
        z = F(3, 2)
    x = mu + z * F(sd)
    q = rf"\(X\sim N({mu},\,{_dec(F(sd) ** 2)})\). Standardise \(x = {_dec(x)}\): find \(z\)."
    s = (rf"\(\sigma = {_dec(F(sd))}\), so \(z = \dfrac{{x-\mu}}{{\sigma}} = \dfrac{{{_dec(x)}-{mu}}}{{{_dec(F(sd))}}} = {_dec(z)}\).")
    record('m67_nd_standardise', mu=mu, var=frac_key(F(sd) ** 2), x=_dec(x))
    slip = (x - mu) / (F(sd) ** 2)
    return practice(q, s, "z = (x − μ)/σ, with σ the square root of the variance.", 1, _dec(z) if F(z).denominator in (1, 2, 4, 5, 10, 20, 25, 50, 100) else frac_key(z),
                    atype='number', answer_slips=_slips((frac_key(slip), 'k67.normal_variance_as_sd')))


_ZS = ((F(128, 100), F(90, 100)), (F(1645, 1000), F(95, 100)), (F(84, 100), F(80, 100)), (F(2326, 1000), F(99, 100)),
       (F(675, 1000), F(75, 100)), (F(196, 100), F(975, 1000)))


@practice_kind('K194')
def nd_find_mean_sd(tier):
    z, p = random.choice(_ZS)
    want = 'mu' if tier == I_ else random.choice(('mu', 'sigma'))
    side = random.choice(('le', 'gt'))
    if want == 'mu':
        sd = random.choice((2, 4, 5, 8, 10, 20))
        x = random.choice((60, 75, 100, 120, 250))
        zz = z if side == 'le' else z           # P(X ≤ x) = p, or P(X > x) = 1 − p: both give x above the mean
        mu = x - zz * sd
        cond = rf"P(X\leq {x}) = {_dec(p)}" if side == 'le' else rf"P(X>{x}) = {_dec(1 - p)}"
        q = (rf"\(X\sim N(\mu,\,{sd * sd})\) and \({cond}\). Given \(\Phi({_dec(z)}) = {_dec(p)}\), find \(\mu\).")
        s = (rf"\(\dfrac{{{x}-\mu}}{{{sd}}} = {_dec(z)}\), so \(\mu = {x}-{_dec(z)}\times {sd} = {_dec(mu)}\).")
        record('m67_nd_find', want=want, side=side, z=_dec(z), p=_dec(p), x=x, var=sd * sd)
        ans, slip = mu, x + z * sd
    else:
        mu = random.choice((40, 50, 60, 100))
        sd = F(random.choice((2, 4, 5, 8, 10)))
        x = mu + z * sd
        cond = rf"P(X\leq {_dec(x)}) = {_dec(p)}" if side == 'le' else rf"P(X>{_dec(x)}) = {_dec(1 - p)}"
        q = (rf"\(X\sim N({mu},\,\sigma^2)\) and \({cond}\). Given \(\Phi({_dec(z)}) = {_dec(p)}\), find \(\sigma\).")
        s = rf"\(\dfrac{{{_dec(x)}-{mu}}}{{\sigma}} = {_dec(z)}\), so \(\sigma = \dfrac{{{_dec(x - mu)}}}{{{_dec(z)}}} = {_dec(sd)}\)."
        record('m67_nd_find', want=want, side=side, z=_dec(z), p=_dec(p), x=_dec(x), mu=mu)
        ans, slip = sd, (x - mu) * z
    return practice(q, s, "Write x = μ + zσ and solve for the unknown.", 1, _dec(ans), atype='number',
                    answer_slips=_slips((_dec(slip), 'k67.normal_z_sign' if want == 'mu' else 'k67.normal_z_times')))


@practice_kind('K196')
def nd_approx_params(tier):
    if tier == F_:
        n, p = random.choice(((100, F(1, 2)), (400, F(1, 2)), (64, F(1, 2)), (100, F(1, 5)), (225, F(1, 5))))
    else:
        n, p = random.choice(((50, F(1, 5)), (90, F(1, 10)), (200, F(1, 4)), (120, F(1, 3)), (75, F(2, 5))))
    var = n * p * (1 - p)
    sd = sp.sqrt(_R(var))
    q = rf"\(X\sim B({n},\,{_dec(p) if F(p).denominator in (2, 4, 5, 10) else frac_tex(p)})\) is approximated by a normal distribution. Find its standard deviation \(\sigma\), as an exact value."
    s = (rf"\(\mu = np = {_dec(n * p)}\) and \(\sigma^2 = np(1-p) = {_dec(var) if var.denominator in (1, 2, 4, 5, 10) else frac_tex(var)}\), "
         rf"so \(\sigma = {tex(sd)}\).")
    record('m67_nd_approx', n=n, p=frac_key(p))
    return practice(q, s, "μ = np and σ = √(np(1 − p)).", 1, key(sd), atype='exact_value', fmt='e.g. 2√6',
                    answer_slips=_slips((frac_key(var), 'k67.sd_no_root')))


@practice_kind('K198')
def nd_exponential(tier):
    lam = random.choice((F(1, 2), F(1, 3), F(1, 4), F(1, 5), F(2), F(3)))
    lam_tex = frac_tex(lam)
    form = {F_: 'gt', I_: random.choice(('le', 'gt')), D_: random.choice(('median', 'between'))}[tier]
    if form in ('gt', 'le'):
        a = random.choice([v for v in (1, 2, 3, 4, 5, 6, 8, 10, 12, 15) if (lam * v).denominator == 1 and lam * v <= 3])
        tail = sp.exp(-_R(lam * a))
        value = tail if form == 'gt' else 1 - tail
        what = rf"P(X>{a})" if form == 'gt' else rf"P(X\leq {a})"
        slip = 1 - value
        s = rf"\(P(X>t) = e^{{-\lambda t}}\): \({what} = {tex(value)}\)."
        record('m67_nd_exponential', form=form, lam=frac_key(lam), a=a)
    elif form == 'between':
        a, b = sorted(random.sample([v for v in (1, 2, 3, 4, 5, 6, 8, 10, 12, 15) if (lam * v).denominator == 1
                                     and lam * v <= 6], 2))
        value = sp.exp(-_R(lam * a)) - sp.exp(-_R(lam * b))
        what = rf"P({a} < X < {b})"
        slip = 1 - value
        s = rf"\({what} = P(X>{a})-P(X>{b}) = {tex(value)}\)."
        record('m67_nd_exponential', form=form, lam=frac_key(lam), a=a, b=b)
    else:
        value = sp.log(2) / _R(lam)
        what = None
        slip = 1 / _R(lam)
        s = rf"\(F(m) = 1-e^{{-\lambda m}} = \tfrac12\) gives \(m = \dfrac{{\ln 2}}{{\lambda}} = {tex(value)}\)."
        record('m67_nd_exponential', form=form, lam=frac_key(lam))
    ask = rf"\({what}\)" if what else r"the median \(m\)"
    q = rf"\(X\) follows the exponential distribution with rate \(\lambda = {lam_tex}\). Find {ask}, as an exact value."
    note = 'k67.exp_median_mean' if form == 'median' else 'k67.exp_tail_complement'
    return practice(q, s, "P(X > t) = e^(−λt) and P(X ≤ t) = 1 − e^(−λt).", 1, key(value), atype='exact_value',
                    fmt='e.g. e^(−2)', answer_slips=_slips((key(slip), note)))


@practice_kind('K199')
def nd_fit_data(tier):
    xbar = random.choice((F(25, 100), F(172), F(68), F(45), F(31)))
    s_ = {F(25, 100): F(4, 100), F(172): F(7), F(68): F(5), F(45): F(6), F(31): F(4)}[xbar]
    unit = {F(25, 100): ('reaction times', 's'), F(172): ('heights', 'cm'), F(68): ('masses', 'kg'),
            F(45): ('journey times', 'min'), F(31): ('waiting times', 'min')}[xbar]
    k = random.choice((F(3, 2), F(1), F(2), F(-1), F(5, 4)))
    c = xbar + k * s_
    above = random.choice((True, False)) if tier == D_ else True
    p = 1 - _phi(k) if above else _phi(k)
    key_, text = _sig3_key(p)
    q = (rf"A data set of {random.choice((40, 50, 80, 200))} {unit[0]} has mean \(\bar x = {_dec(xbar)}\) {unit[1]} and "
         rf"standard deviation \(s = {_dec(s_)}\) {unit[1]}, and its histogram is roughly symmetric with one peak. With a normal "
         rf"model, estimate the proportion of values {'above' if above else 'below'} {_dec(c)} {unit[1]}, to 3 significant "
         rf"figures.")
    s = (rf"Use \(N({_dec(xbar)},\,{_dec(s_)}^2)\): \(P(X{'>' if above else '<'}{_dec(c)})\approx {text}\) "
         rf"(\(z = {_dec(k)}\)).")
    record('m67_nd_fit', xbar=_dec(xbar), s=_dec(s_), c=_dec(c), above=int(above))
    return practice(q, s, "Model the data with N(x̄, s²) and use the normal cumulative distribution.", 1, key_,
                    atype='rounded', fmt='e.g. 0.0668', answer_slips=_slips((_sig3_key(1 - p)[0], 'k67.normal_wrong_tail')))
