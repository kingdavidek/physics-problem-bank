"""European School maths S7 3P, statistics and probability: the first-wave kinds (generators plan, Phase 3a).

The 3P lessons write a normal distribution as N(μ, σ²) with σ² shown as a square, N(170, 8²); give GDC values to 3
significant figures; write the five steps of a test with "accept H₀" or "reject H₀"; and call the correlation strong
for |r| > 0.8, moderate for 0.5 to 0.8 and weak below 0.5. Every computed kind records the numbers its question shows
with ``record('m67_...')``; ``scripts/gcse_verify/solvers_eursc67_3p_stats.py`` (and, where the maths is the same as
in 5P, ``solvers_eursc67_stats.py``) works the answer and every named slip out again from them.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as F
from statistics import NormalDist

import sympy as sp

from generators.eursc import maths67_kinds_s7_5p_stats as S5
from generators.eursc.maths67_kinds import mcq_kind, practice_kind
from generators.eursc.maths67_kinds_s7_5p_stats import _dec, _pts_str, _scatter_svg, _slips
from generators.eursc.maths67_kinds_tools import D_, F_, I_, X, frac_key, frac_tex, key, rounded, rounded_key, sig3, tex
from generators.eursc.maths_kinds_common import choice, practice, table_html
from generators.shared import option_notes
from generators.shared.verify_hook import record


LT = r'\lt'          # '<' in a question before HTML would read as the start of a tag in plain text


def _gdc(value):
    t = sig3(value)
    return rounded_key(t), t


def _phi(z):
    return 0.5 * (1 + math.erf(float(z) / math.sqrt(2)))


def _fixed(texts, correct, notes):
    """Options in the given order with the key's letter; notes {text: id} on the wrong ones."""
    letters = 'ABCDEF'
    option_notes.register({t: n for t, n in notes.items() if t != correct and t in texts})
    return [f'{letters[i]}  {t}' for i, t in enumerate(texts)], letters[texts.index(correct)]


def _nd_tex(mu, sd):
    """N(μ, σ²) the 3P way: N(170, 8^2)."""
    return rf"N\left({_dec(F(mu))},\,{_dec(F(sd))}^{{2}}\right)"


# =====================================================================================================================
# 3p_bivariate_statistics
# =====================================================================================================================

def _r_of(pts):
    n = len(pts)
    gx, gy = sum(x for x, _ in pts) / n, sum(y for _, y in pts) / n
    sxy = sum((x - gx) * (y - gy) for x, y in pts)
    sxx = sum((x - gx) ** 2 for x, _ in pts)
    syy = sum((y - gy) ** 2 for _, y in pts)
    return sxy / math.sqrt(sxx * syy)


def _strength(r):
    a = abs(r)
    return 'strong' if a > 0.8 else ('moderate' if a >= 0.5 else 'weak')


def _corr_text(strength, direction):
    return f'{strength.capitalize()} {direction} correlation'


def _corr_options(strength, direction, extra=None):
    """The key, the other direction (same strength) and the other strengths (same direction), with notes."""
    right = _corr_text(strength, direction)
    other_dir = 'negative' if direction == 'positive' else 'positive'
    notes = {_corr_text(strength, other_dir): 'k67.correlation_direction'}
    for s_ in ('strong', 'moderate', 'weak'):
        if s_ != strength:
            notes[_corr_text(s_, direction)] = 'k67.correlation_strength'
    if extra:
        notes.update(extra)
    texts = [right] + list(notes)
    order = {'Strong': 0, 'Moderate': 1, 'Weak': 2}
    texts.sort(key=lambda t: (t.split()[1], order[t.split()[0]]))
    return _fixed(texts, right, notes)


_BANDS = {'strong': (0.88, 0.97), 'moderate': (0.55, 0.7), 'weak': (0.15, 0.4)}      # clear of the 0.5 and 0.8 edges


@mcq_kind('K262')
def b3_describe(tier):
    direction = random.choice(('positive', 'negative'))
    strength = random.choice(('strong', 'moderate')) if tier == F_ else random.choice(('strong', 'moderate', 'weak'))
    lo, hi = _BANDS[strength]
    noise = {'strong': 2.5, 'moderate': 7.0, 'weak': 11.0}[strength]
    while True:
        n = random.randint(10, 14)
        xs = random.sample(range(1, 21), n)
        m = random.choice((1.5, 2.0, 2.5)) * (1 if direction == 'positive' else -1)
        base = 4 if direction == 'positive' else 50
        pts = [(x, min(max(int(round(base + m * x + random.gauss(0, noise))), 1), 55)) for x in xs]
        r = _r_of(pts)
        if lo <= abs(r) <= hi and (r > 0) == (direction == 'positive'):
            break
    svg = _scatter_svg(sorted(pts), [])
    o, letter = _corr_options(strength, direction)
    q = f"Describe the correlation shown by this scatter diagram.{svg}"
    s = (f"The points {'rise' if direction == 'positive' else 'fall'} from left to right, so the correlation is "
         f"{direction}; they lie {'close to' if strength == 'strong' else ('fairly close to' if strength == 'moderate' else 'far from')} "
         f"a straight line, so it is {strength} (here \\(r\\approx {r:.2f}\\)). Answer: <strong>{letter}</strong>")
    record('m67_b3_describe', pts=_pts_str(pts))
    return q, s, 'Direction: do the points rise or fall? Strength: how close are they to a straight line?', 1, o, letter


@practice_kind('K263')
def b3_mean_point(tier):
    r = S5.bv_mean_point(tier)
    if '/' in r['extra']['correct_answer_raw']:
        # 3P answers are 3 s.f. by default: say that the key is exact
        r['q'] += ' Give exact values (fractions where needed).'
    return r


@mcq_kind('K264')
def b3_describe_r(tier):
    if tier == D_:
        r2 = F(random.choice(('0.49', '0.36', '0.72', '0.3', '0.42', '0.75')))
        sign = random.choice((1, -1))
        r = sign * math.sqrt(float(r2))
        direction = 'positive' if sign > 0 else 'negative'
        strength = _strength(r)
        slip_text = _corr_text(_strength(float(r2)), direction)
        o, letter = _corr_options(strength, direction, {slip_text: 'k67.r_squared_as_r'})
        q = (rf"The regression line of \(y\) on \(x\) has a {'positive' if sign > 0 else 'negative'} slope and "
             rf"\(r^2 = {_dec(r2)}\). Describe the correlation.")
        s = (rf"\(r\) has the sign of the slope: \(r = {'-' if sign < 0 else ''}\sqrt{{{_dec(r2)}}}\approx {r:.2f}\). So the "
             rf"correlation is {strength} and {direction}. Answer: <strong>{letter}</strong>")
        record('m67_b3_describe_r', r2=_dec(r2), sign=sign)
    else:
        if tier == F_:
            a = random.choice((F(random.randint(88, 98), 100), F(random.randint(10, 30), 100), F(random.randint(60, 70), 100)))
        else:
            a = random.choice((F(random.randint(52, 58), 100), F(random.randint(72, 78), 100), F(random.randint(82, 87), 100),
                               F(random.randint(42, 48), 100)))
        sign = random.choice((1, -1))
        r = sign * a
        direction = 'positive' if sign > 0 else 'negative'
        strength = _strength(float(r))
        o, letter = _corr_options(strength, direction)
        q = rf"The correlation coefficient of two variables is \(r = {_dec(r)}\). Describe the correlation."
        s = (rf"The sign of \(r\) gives the direction ({direction}); \(|r| = {_dec(a)}\) is "
             + {'strong': r"above 0.8: strong", 'moderate': r"between 0.5 and 0.8: moderate",
                'weak': r"below 0.5: weak"}[strength] + rf". Answer: <strong>{letter}</strong>")
        record('m67_b3_describe_r', r=_dec(r))
    return q, s, 'The sign of r gives the direction; |r| > 0.8 strong, 0.5 to 0.8 moderate, below 0.5 weak.', 1, o, letter


@practice_kind('K265')
def b3_line_through_g(tier):
    m = F(random.choice((1, 2, 3, 4, -1, -2, -3)))
    gx, gy = F(random.randint(2, 12)), F(random.randint(10, 40))
    p = gy - m * gx
    line = sp.Rational(m.numerator, m.denominator) * X + sp.Rational(p.numerator, p.denominator)
    m_tex = _dec(m) if m >= 0 else '(' + _dec(m) + ')'
    if tier == I_:
        # the mean point from the sums first
        n = random.choice((5, 8, 10))
        q = (rf"For \(n = {n}\) pairs of data, \(\sum x = {_dec(n * gx)}\) and \(\sum y = {_dec(n * gy)}\). The regression line of "
             rf"\(y\) on \(x\) has slope \({_dec(m)}\). Find its equation \(y = mx+p\).")
        s = (rf"The line passes through the mean point: \(\bar x = \dfrac{{{_dec(n * gx)}}}{{{n}}} = {_dec(gx)}\) and "
             rf"\(\bar y = \dfrac{{{_dec(n * gy)}}}{{{n}}} = {_dec(gy)}\). \(p = \bar y-m\bar x = {_dec(gy)}-{m_tex}\times {_dec(gx)} = "
             rf"{_dec(p)}\), so \(y = {_line_tex(m, p)}\).")
        record('m67_b3_line_g', m=_dec(m), gx=_dec(gx), gy=_dec(gy), derived=('gx', 'gy'))
    else:
        q = (rf"The regression line of \(y\) on \(x\) has slope \({_dec(m)}\) and passes through the mean point "
             rf"\(G\left({_dec(gx)},\,{_dec(gy)}\right)\). Find its equation \(y = mx+p\).")
        s = (rf"\(p = \bar y-m\bar x = {_dec(gy)}-{m_tex}\times {_dec(gx)} = {_dec(p)}\), so "
             rf"\(y = {_line_tex(m, p)}\).")
        record('m67_b3_line_g', m=_dec(m), gx=_dec(gx), gy=_dec(gy))
    slip = sp.Rational(m.numerator, m.denominator) * X + sp.Rational((gy + m * gx).numerator, (gy + m * gx).denominator)
    return practice(q, s, "The line passes through G: p = ȳ − m·x̄.", 1, key(line), atype='expression',
                    fmt='e.g. y = 2x + 13', answer_slips=_slips((key(slip), 'k67.lsq_intercept_sign')))


def _line_tex(m, p):
    head = ('' if m == 1 else '-' if m == -1 else _dec(m)) + 'x'
    return head + ('' if p == 0 else (f'+{_dec(p)}' if p > 0 else f'-{_dec(-p)}'))


_CONTEXTS = (
    # (x quantity, x unit, one x unit, y quantity, y unit, the slope's sign)
    ('the age of a puppy', 'weeks', 'week', 'its mass', 'kg', 1),
    ('the time spent revising', 'hours', 'hour', 'the test score', 'points', 1),
    ('the length of a taxi ride', 'km', 'km', 'the fare', 'euros', 1),
    ('the price of a cake', 'euros', 'euro', 'the number sold in a day', 'cakes', -1),
    ('the age of a car', 'years', 'year', 'its value', 'thousand euros', -1),
)


def _slope_text(Y, amount, yu, xu1, up):
    return f"{Y[0].upper() + Y[1:]} goes {'up' if up else 'down'} by about {amount} {yu} for each extra {xu1}"


def _value_text(Y, amount, yu, Xq, xu):
    return f"{Y[0].upper() + Y[1:]} is about {amount} {yu} when {Xq} is 0 {xu}"


@mcq_kind('K267')
def b3_interpret(tier):
    Xq, xu, xu1, Y, yu, sgn = random.choice(_CONTEXTS)
    # slopes and intercepts (in tenths) that make sense for each story: no 2.5 cakes a day at a price of 0
    ms, ps = {'weeks': ((4, 6, 8, 12, 15), (15, 25, 40, 55)), 'hours': ((40, 60, 80, 120, 150), (250, 300, 400, 550)),
              'km': ((8, 12, 15, 25), (25, 35, 40, 55)), 'euros': ((40, 60, 80, 120, 150), (400, 550, 800, 1200)),
              'years': ((8, 12, 15, 25, 35), (120, 150, 180))}[xu]
    m = F(random.choice(ms), 10) * sgn
    p = F(random.choice(ps), 10)
    want = 'slope' if tier == F_ else random.choice(('slope', 'intercept'))
    a_m, a_p = _dec(abs(m)), _dec(p)
    if want == 'slope':
        right = _slope_text(Y, a_m, yu, xu1, m > 0)
        notes = {_slope_text(Y, a_m, yu, xu1, m < 0): 'k67.slope_direction',
                 _slope_text(Y, a_m, xu, yu if not yu.endswith('s') else yu[:-1], m > 0): 'k67.slope_units_swapped',
                 _value_text(Y, a_m, yu, Xq, xu): 'k67.slope_as_intercept'}
        ask = _dec(m)
    else:
        right = _value_text(Y, a_p, yu, Xq, xu)
        notes = {_slope_text(Y, a_p, yu, xu1, True): 'k67.intercept_as_slope',
                 _value_text(Xq, a_p, xu, Y, yu): 'k67.intercept_axes_swapped',
                 _slope_text(Y, a_p, yu, xu1, False): 'k67.intercept_as_slope'}
        ask = a_p
    texts = [right] + [t for t in notes if t != right]
    random.shuffle(texts)
    o, letter = _fixed(texts, right, notes)
    q = (rf"\(x\) is {Xq} (in {xu}) and \(y\) is {Y} (in {yu}). The regression line of \(y\) on \(x\) is "
         rf"\(y = {_line_tex(m, p)}\). What does the number \({ask}\) mean?")
    s = ((rf"The slope is the change in \(y\) for each extra unit of \(x\): {right[0].lower() + right[1:]}." if want == 'slope'
          else rf"The intercept is the value of \(y\) when \(x = 0\): {right[0].lower() + right[1:]}.")
         + f" Answer: <strong>{letter}</strong>")
    record('m67_b3_interpret', want=want, m=_dec(m), p=_dec(p), yu=yu, xu=xu, xu1=xu1)
    return q, s, 'Slope: the change in y for each extra unit of x. Intercept: y when x = 0.', 1, o, letter


@practice_kind('K268')
def b3_predict(tier):
    m = F(random.randint(5, 40), 10) * random.choice((1, -1))
    p = F(random.randint(100, 400), 10)
    x0 = random.choice((3, 4, 5, 6, 8, 12, 15))
    if tier == F_:
        m = F(random.choice((2, 3, 4, 5)))
    y0 = m * x0 + p
    if tier == I_:
        # a context: x is counted in years from a start year
        base = random.choice((2010, 2015, 2018))
        if y0 <= 0:
            return b3_predict(tier)
        q = (rf"\(x\) is the number of years after {base} and \(y\) the yearly number of visitors to a park, in thousands. The "
             rf"regression line of \(y\) on \(x\) is \(y = {_line_tex(m, p)}\). Estimate the number of visitors in {base + x0}, "
             rf"in thousands.")
        s = (rf"{base + x0} is {x0} years after {base}, so \(x = {x0}\): \(y = {_dec(m)}\times {x0}+{_dec(p)} = {_dec(y0)}\).")
        record('m67_bv_predict', m=_dec(m), p=_dec(p), x=_dec(x0), year=base + x0, derived=('x',))
        return practice(q, s, "Find x from the year first, then put it into the equation of the line.", 1, _dec(y0),
                        atype='number', answer_slips=_slips((_dec(m * x0), 'k67.predict_forgot_p'),
                                                            (_dec(m * (base + x0) + p), 'k67.predict_year_not_x')))
    if tier == D_:
        # the line from its slope and the mean point: p first
        gx = F(random.randint(2, 10))
        gy = m * gx + p
        q = (rf"The regression line of \(y\) on \(x\) has slope \({_dec(m)}\) and passes through the mean point "
             rf"\(G\left({_dec(gx)},\,{_dec(gy)}\right)\). Use it to estimate \(y\) when \(x = {x0}\).")
        s = (rf"\(p = \bar y-m\bar x = {_dec(p)}\), so the line is \(y = {_line_tex(m, p)}\) and \(y = {_dec(m)}\times {x0}+"
             rf"{_dec(p)} = {_dec(y0)}\).").replace('+-', '-')
        record('m67_bv_predict', form='g', m=_dec(m), gx=_dec(gx), gy=_dec(gy), x=_dec(x0))
        return practice(q, s, "Find p from G first (p = ȳ − m·x̄), then put x into the line.", 1, _dec(y0), atype='number',
                        answer_slips=_slips((_dec(m * x0 + gy), 'k67.predict_g_as_intercept')))
    q = rf"The regression line of \(y\) on \(x\) is \(y = {_line_tex(m, p)}\). Use it to estimate \(y\) when \(x = {_dec(x0)}\)."
    s = rf"\(y = {_dec(m)}\times {_dec(x0)}+{_dec(p)} = {_dec(y0)}\)."
    record('m67_bv_predict', m=_dec(m), p=_dec(p), x=_dec(x0))
    return practice(q, s, "Put the value of x into the equation of the line.", 1, _dec(y0), atype='number',
                    answer_slips=_slips((_dec(m * x0), 'k67.predict_forgot_p')))


# =====================================================================================================================
# 3p_continuous_distributions
# =====================================================================================================================

@practice_kind('K271')
def c3_find_k(tier):
    if tier == F_:
        a = random.randint(0, 6)
        b = a + random.choice((2, 4, 5, 8, 10))
        form, k = 'const', F(1, b - a)
        f_tex, area = 'k', rf"{b - a}k"
        why = rf"the area of a rectangle of width \({b - a}\) and height \(k\)"
    elif tier == I_:
        a, b = 0, random.choice((1, 2, 3, 4, 5, 10))
        form, k = 'kx', F(2, b * b)
        f_tex, area = 'kx', rf"\dfrac{{{b * b}}}{{2}}k"
        why = rf"\(\displaystyle\int_0^{{{b}}}kx\,dx = \dfrac{{{b}^2}}{{2}}k\)"
    else:
        a = random.choice((1, 2, 3))
        b = a + random.choice((1, 2, 3))
        form, k = 'kx', F(2, b * b - a * a)
        f_tex, area = 'kx', rf"\dfrac{{{b * b - a * a}}}{{2}}k"
        why = rf"\(\displaystyle\int_{{{a}}}^{{{b}}}kx\,dx = \dfrac{{{b}^2-{a}^2}}{{2}}k\)"
    q = (rf"\(f(x) = {f_tex}\) for \({a}\leq x\leq {b}\) (and 0 elsewhere) is a probability density function. Find the "
         rf"constant \(k\).")
    s = rf"The total area under \(f\) is 1. It is {why}, so \({area} = 1\) and \(k = {frac_tex(k)}\)."
    record('m67_c3_find_k', form=form, a=a, b=b)
    return practice(q, s, "The area under a density is 1.", 1, frac_key(k), atype='fraction',
                    answer_slips=_slips((frac_key(1 / k) if k != 1 else None, 'k67.density_k_reciprocal')))


@practice_kind('K273')
def c3_binomial_normal(tier):
    # the 5P kind asks for an exact surd; 3P gives sigma to 3 significant figures
    lead = ''
    if tier == F_:
        n, p = random.choice(((100, F(1, 2)), (400, F(1, 2)), (64, F(1, 2)), (100, F(1, 5)), (225, F(1, 5))))
        p_tex = _dec(p)
        q = (rf"\(X\sim B({n},\,{p_tex})\) is approximated by a normal distribution. Find its standard deviation \(\sigma\), "
             rf"to 3 significant figures.")
    else:
        # a context: n and p read from the situation first
        n, p, what = random.choice(((120, F(1, 6), 'A fair die is rolled 120 times; \\(X\\) is the number of sixes.'),
                                    (90, F(1, 6), 'A fair die is rolled 90 times; \\(X\\) is the number of sixes.'),
                                    (80, F(1, 4), 'A pupil guesses all 80 answers of a test with 4 choices per question; '
                                                  '\\(X\\) is the number of right answers.'),
                                    (150, F(1, 5), 'A pupil guesses all 150 answers of a test with 5 choices per question; '
                                                   '\\(X\\) is the number of right answers.')))
        p_tex = frac_tex(p)
        lead = rf"\(X\sim B({n},\,{p_tex})\). "
        q = rf"{what} \(X\) is approximated by a normal distribution. Find its standard deviation \(\sigma\), to 3 significant figures."
    var = n * p * (1 - p)
    k_, text = _gdc(math.sqrt(var))
    whole = var.denominator == 1 and math.isqrt(var.numerator) ** 2 == var.numerator
    var_tex = _dec(var) if var.denominator in (1, 2, 4, 5, 10) else frac_tex(var)
    s = lead + (rf"\(\mu = np = {_dec(n * p) if (n * p).denominator == 1 else frac_tex(n * p)}\) and \(\sigma^2 = np(1-p) = {var_tex}\), so \(\sigma = \sqrt{{{var_tex}}}"
                + (rf" = {math.isqrt(var.numerator)}\)." if whole else rf"\approx {text}\)."))
    record('m67_c3_binom_sd', n=n, p=frac_key(p), **({'derived': ('p',)} if tier != F_ else {}))
    return practice(q, s, "μ = np and σ = √(np(1 − p)).", 1, k_, atype='rounded', fmt='e.g. 4.24',
                    answer_slips=_slips((_gdc(float(var))[0], 'k67.sd_no_root')))


_RULE = {1: F(68, 100), 2: F(95, 100), 3: F(997, 1000)}


def _ks(k):
    return r'\sigma' if k == 1 else rf'{k}\sigma'


@practice_kind('K275')
def c3_empirical(tier):
    mu = random.choice((20, 50, 64, 100, 170, 250))
    sd = random.choice((2, 4, 5, 8, 10, 15))
    k = random.choice((1, 2, 3))
    slip = None
    if tier == F_:
        lo, hi, ans = mu - k * sd, mu + k * sd, _RULE[k]
        what = rf"P({lo}\leq X\leq {hi})"
        why = rf"\({lo}\) and \({hi}\) are \(\mu\pm {_ks(k)}\), which holds about {_dec(_RULE[k] * 100)} % of the values"
    elif tier == I_:
        form = random.choice(('upper', 'lower', 'half'))
        if form == 'upper':
            lo, hi, ans, slip = mu + k * sd, None, (1 - _RULE[k]) / 2, 1 - _RULE[k]
            what = rf"P(X\geq {lo})"
            why = (rf"Outside \(\mu\pm {_ks(k)}\) lies \(1-{_dec(_RULE[k])} = {_dec(1 - _RULE[k])}\); by symmetry half of it is "
                   rf"above \({lo}\)")
        elif form == 'lower':
            lo, hi, ans, slip = None, mu - k * sd, (1 - _RULE[k]) / 2, 1 - _RULE[k]
            what = rf"P(X\leq {hi})"
            why = (rf"Outside \(\mu\pm {_ks(k)}\) lies \(1-{_dec(_RULE[k])} = {_dec(1 - _RULE[k])}\); by symmetry half of it is "
                   rf"below \({hi}\)")
        else:
            lo, hi, ans, slip = mu, mu + k * sd, _RULE[k] / 2, _RULE[k]
            what = rf"P({lo}\leq X\leq {hi})"
            why = rf"Between \(\mu-{_ks(k)}\) and \(\mu+{_ks(k)}\) lies {_dec(_RULE[k])}; by symmetry half of it is above \(\mu\)"
    else:
        j, k = random.sample((1, 2, 3), 2)
        if random.random() < 0.5:
            lo, hi = mu - j * sd, mu + k * sd
            ans = (_RULE[j] + _RULE[k]) / 2
            why = (rf"From \(\mu-{_ks(j)}\) to \(\mu\) lies \({_dec(_RULE[j] / 2)}\) and from \(\mu\) to \(\mu+{_ks(k)}\) lies "
                   rf"\({_dec(_RULE[k] / 2)}\): \({_dec(_RULE[j] / 2)}+{_dec(_RULE[k] / 2)} = {_dec(ans)}\)")
            slip = _RULE[j] + _RULE[k] if _RULE[j] + _RULE[k] < 1 else None
        else:
            j, k = sorted((j, k))
            lo, hi = mu + j * sd, mu + k * sd
            ans = (_RULE[k] - _RULE[j]) / 2
            why = (rf"From \(\mu\) to \(\mu+{_ks(k)}\) lies \({_dec(_RULE[k] / 2)}\) and from \(\mu\) to \(\mu+{_ks(j)}\) lies "
                   rf"\({_dec(_RULE[j] / 2)}\): \({_dec(_RULE[k] / 2)}-{_dec(_RULE[j] / 2)} = {_dec(ans)}\)")
            slip = _RULE[k] - _RULE[j]
        what = rf"P({lo}\leq X\leq {hi})"
    q = (rf"\(X\sim {_nd_tex(mu, sd)}\). Use the empirical rule (68 %, 95 % and 99.7 % within 1, 2 and 3 standard "
         rf"deviations of the mean) to estimate \({what}\). Give the value the rule gives, without rounding.")
    s = rf"{why}. So \({what}\approx {_dec(ans)}\)."
    rec = {'mu': mu, 'sd': sd}
    if lo is not None:
        rec['lo'] = lo
    if hi is not None:
        rec['hi'] = hi
    record('m67_c3_empirical', **rec)
    return practice(q, s, "68 %, 95 %, 99.7 % lie within 1, 2, 3 σ of μ, split evenly on the two sides.", 1, _dec(ans),
                    atype='number', fmt='e.g. 0.815',
                    answer_slips=_slips((_dec(slip) if slip is not None else None, 'k67.empirical_not_halved')))


@practice_kind('K276')
def c3_gdc_prob(tier):
    mu = random.choice((20, 50, 75, 100, 150, 170))
    sd = random.choice((2, 3, 4, 5, 8, 10, 12))
    form = {F_: random.choice(('ge', 'le')), I_: 'between', D_: 'outside'}[tier]
    if form == 'outside':
        # the two tails together: 1 minus the middle
        a = mu - random.choice((1, 2)) * sd + random.choice((0, 1))
        b = mu + random.choice((1, 2)) * sd - random.choice((0, 1))
        mid = _phi((b - mu) / sd) - _phi((a - mu) / sd)
        p = 1 - mid
        what = rf"P(X\lt {a}\text{{ or }}X>{b})"
        slip = (_gdc(mid)[0], 'k67.normal_middle_for_tails')
    elif form == 'between':
        a = mu - random.choice((1, 2)) * sd + random.choice((0, 1))
        b = mu + random.choice((1, 2)) * sd - random.choice((0, 1))
        p = _phi((b - mu) / sd) - _phi((a - mu) / sd)
        what = rf"P({a}\leq X\leq {b})"
        slip = (_gdc(_phi((b - mu) / sd))[0], 'k67.cdf_one_end')
    else:
        b = mu + random.choice([v for v in range(-2 * sd, 2 * sd + 1) if v])
        p = _phi((b - mu) / sd) if form == 'le' else 1 - _phi((b - mu) / sd)
        what = rf"P(X\leq {b})" if form == 'le' else rf"P(X\geq {b})"
        slip = (_gdc(1 - p)[0], 'k67.normal_wrong_tail')
    k, text = _gdc(p)
    q = rf"\(X\sim {_nd_tex(mu, sd)}\). Find \({what}\), to 3 significant figures."
    s = (rf"With the normal cumulative distribution of the GDC (mean \({mu}\), standard deviation \({sd}\)): "
         rf"\({what}\approx {text}\).")
    if form == 'outside':
        s = (rf"The two tails are what the middle leaves: with the normal cumulative distribution of the GDC (mean \({mu}\), "
             rf"standard deviation \({sd}\)), \(P({a}\leq X\leq {b})\approx {_gdc(mid)[1]}\), so \({what}\approx 1-{_gdc(mid)[1]}"
             rf"\approx {text}\).")
    record('m67_nd_probability', form=form, mu=mu, var=sd * sd, **({'a': a} if form in ('between', 'outside') else {}), b=b,
           derived=('var',))
    return practice(q, s, "Enter the lower and upper ends, μ and σ in the normal cumulative distribution (for no lower end "
                    "use a very large negative number such as −10⁹⁹, for no upper end a very large positive one).", 1, k,
                    atype='rounded', fmt='e.g. 0.841', answer_slips=_slips(slip))


_INV = NormalDist()


@practice_kind('K278')
def c3_inverse(tier):
    mu = random.choice((50, 64, 100, 170, 250, 500))
    sd = random.choice((4, 5, 8, 10, 12, 15, 20))
    pct = random.choice((5, 10, 15, 20, 25, 30, 2, 1))
    side = 'above' if tier == I_ else random.choice(('above', 'below'))
    if side == 'above':
        x = mu + sd * _INV.inv_cdf(1 - pct / 100)
        wrong = mu + sd * _INV.inv_cdf(pct / 100)
        q = (rf"\(X\sim {_nd_tex(mu, sd)}\). Find the value that {pct} % of the values of \(X\) exceed, to 3 significant "
             rf"figures.")
        s = (rf"The area below the value is \(1-{_dec(F(pct, 100))} = {_dec(1 - F(pct, 100))}\). With the inverse normal of "
             rf"the GDC (area \({_dec(1 - F(pct, 100))}\), mean \({mu}\), standard deviation \({sd}\)): "
             rf"\(x\approx {sig3(x)}\).")
    else:
        x = mu + sd * _INV.inv_cdf(pct / 100)
        wrong = mu + sd * _INV.inv_cdf(1 - pct / 100)
        q = (rf"\(X\sim {_nd_tex(mu, sd)}\). Find the value below which the lowest {pct} % of the values of \(X\) lie, to 3 "
             rf"significant figures.")
        s = (rf"The area below the value is \({_dec(F(pct, 100))}\). With the inverse normal of the GDC (area "
             rf"\({_dec(F(pct, 100))}\), mean \({mu}\), standard deviation \({sd}\)): \(x\approx {sig3(x)}\).")
    k, _ = _gdc(x)
    record('m67_c3_inverse', mu=mu, sd=sd, pct=pct, side=side)
    return practice(q, s, "The GDC's inverse normal takes the area to the LEFT of the value.", 1, k, atype='rounded',
                    fmt='e.g. 180', answer_slips=_slips((_gdc(wrong)[0], 'k67.inverse_area_above')))


@practice_kind('K279')
def c3_middle(tier):
    mu = random.choice((50, 64, 100, 170, 250, 500))
    sd = random.choice((4, 5, 8, 10, 12, 15, 20))
    pct = random.choice((50, 60, 80, 90, 95, 98))
    area = F(100 + pct, 200)
    x = mu + sd * _INV.inv_cdf(float(area))
    k, text = _gdc(x)
    q = (rf"\(X\sim {_nd_tex(mu, sd)}\). The middle {pct} % of the values of \(X\) lie in an interval symmetric about the "
         rf"mean. Find the upper end of this interval, to 3 significant figures.")
    s = (rf"Outside the middle {pct} % lie \({100 - pct}\) %, half of it on each side, so the area below the upper end is "
         rf"\({_dec(F(pct, 100))}+{_dec(F(100 - pct, 200))} = {_dec(area)}\). With the inverse normal of the GDC: "
         rf"\(x\approx {text}\).")
    record('m67_c3_middle', mu=mu, sd=sd, pct=pct)
    slip = mu + sd * _INV.inv_cdf(pct / 100)
    return practice(q, s, "Below the upper end lies the middle p % plus half of what is left.", 1, k, atype='rounded',
                    fmt='e.g. 186', answer_slips=_slips((_gdc(slip)[0], 'k67.middle_not_halved')))


# =====================================================================================================================
# 3p_hypothesis_testing and 3p_test_errors
# =====================================================================================================================

_PROPORTIONS = (
    ('of customers ordered a dessert', 'a manager', F(3, 10)),
    ('of the seeds of a kind germinated', 'a gardener', F(7, 10)),
    ('of the emails a firm got were spam', 'the IT team', F(1, 4)),
    ('of the bulbs from a factory were faulty', 'an inspector', F(1, 10)),
    ('of pupils walked to school', 'a teacher', F(1, 5)),
    ('of patients recovered with a treatment', 'a doctor', F(2, 5)),
)
# what a sample shows, by context: (the things counted, the verb for several, the verb for one)
_SAMPLE_WORDS = {'a manager': ('customers', 'ordered a dessert', 'ordered a dessert'),
                 'a gardener': ('seeds', 'germinated', 'germinated'),
                 'the IT team': ('emails', 'were spam', 'was spam'),
                 'an inspector': ('bulbs', 'were faulty', 'was faulty'),
                 'a teacher': ('pupils', 'walked to school', 'walked to school'),
                 'a doctor': ('patients', 'recovered', 'recovered')}


def _in_sample(who, n, k):
    noun, many, one = _SAMPLE_WORDS[who]
    return rf"In a sample of \({n}\) {noun}, \({k}\) {one if k == 1 else many}."


def _b_ge(n, p, k):
    """P(X ≥ k) for X ~ B(n, p), exactly."""
    return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(max(k, 0), n + 1))


def _b_le(n, p, k):
    return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(0, min(k, n) + 1))


def _pct(p):
    return _dec(p * 100)


def _hyp_tex(p0, rel):
    return rf"H_0: p = {_dec(p0)},\ H_1: p {rel} {_dec(p0)}"


@mcq_kind('K281')
def h3_hypotheses(tier):
    what, who, p0 = random.choice(_PROPORTIONS)
    claim = {F_: 'higher', I_: 'lower', D_: 'changed'}[tier]
    rel = {'higher': '>', 'lower': '<', 'changed': r'\neq'}[claim]
    think = {'higher': 'is now higher', 'lower': 'is now lower', 'changed': 'has changed'}[claim]
    right = rf"\({_hyp_tex(p0, rel)}\)"
    notes = {rf"\(H_0: p {rel} {_dec(p0)},\ H_1: p = {_dec(p0)}\)": 'k67.hypotheses_swapped'}
    if claim == 'changed':
        notes[rf"\({_hyp_tex(p0, '>')}\)"] = 'k67.h1_one_tailed'
        notes[rf"\({_hyp_tex(p0, '<')}\)"] = 'k67.h1_one_tailed'
    else:
        notes[rf"\({_hyp_tex(p0, '<' if claim == 'higher' else '>')}\)"] = 'k67.h1_direction'
        notes[rf"\({_hyp_tex(p0, chr(92) + 'neq')}\)"] = 'k67.h1_two_tailed'
    texts = [right] + list(notes)
    random.shuffle(texts)
    o, letter = _fixed(texts, right, notes)
    q = (f"In the past, {_pct(p0)} % {what}. {who[0].upper() + who[1:]} thinks this proportion {think}, and tests it "
         f"on a sample. Which hypotheses should be used (\\(p\\) is the proportion)?")
    s = (rf"\(H_0\) keeps the old value, \(p = {_dec(p0)}\); \(H_1\) says what is suspected: \(p {rel} {_dec(p0)}\)"
         + (" (two-tailed: a change either way)." if claim == 'changed' else " (one-tailed).")
         + f" Answer: <strong>{letter}</strong>")
    record('m67_h3_hypotheses', pct=_pct(p0), claim=claim)
    return q, s, 'H₀: p = the old value. H₁: what is suspected (>, < or ≠).', 1, o, letter


def _sample(p0, tail, n=None):
    """n and an observed count k in the tail, with a p-value between 0.002 and 0.3."""
    while True:
        n = n or random.choice((10, 12, 15, 20, 25, 30))
        mean = n * p0
        if tail == 'upper':
            k = random.randint(int(mean) + 1, min(n, int(mean) + 1 + max(3, int(2.5 * math.sqrt(mean * (1 - p0))))))
            pv = _b_ge(n, p0, k)
        else:
            k = random.randint(max(1, int(mean) - 1 - max(3, int(2.5 * math.sqrt(mean * (1 - p0))))), max(1, math.ceil(mean) - 1))
            pv = _b_le(n, p0, k)
        if 0.002 <= float(pv) <= 0.3:
            return n, k, pv
        n = None


@practice_kind('K282')
def h3_p_value(tier):
    what, who, p0 = random.choice(_PROPORTIONS)
    tail = 'upper' if tier != I_ else 'lower'
    n, k, pv = _sample(p0, tail)
    sym = r'\geq' if tail == 'upper' else r'\leq'
    if tier == F_:
        q = (rf"Under \(H_0\), \(X\), the number of successes in a sample of \({n}\), has the distribution "
             rf"\(B({n},\,{_dec(p0)})\). In the sample \(X = {k}\). "
             rf"Find the p-value \(P(X\geq {k})\), to 3 significant figures.")
    else:
        word = 'higher' if tail == 'upper' else 'lower'
        q = (rf"In the past, {_pct(p0)} % {what}. {who[0].upper() + who[1:]} thinks the proportion is now {word}. "
             + _in_sample(who, n, k) + " Find the p-value of the test, to 3 significant figures.")
    k_, text = _gdc(pv)
    s = (rf"Under \(H_0\), \(X\sim B({n},\,{_dec(p0)})\). The p-value is the probability of a result at least as far in the "
         rf"direction of \(H_1\): \(P(X{sym} {k})\approx {text}\)"
         + (rf" (with the GDC: \(1-P(X\leq {k - 1})\))." if tail == 'upper' else " (the binomial cumulative distribution)."))
    record('m67_h3_p_value', n=n, k=k, tail=tail, **({'p0': _dec(p0)} if tier == F_ else {'pct': _pct(p0)}))
    wrong = _b_ge(n, p0, k + 1) if tail == 'upper' else _b_le(n, p0, k - 1)
    return practice(q, s, "p-value: P(X ≥ k) for H₁: p > p₀, P(X ≤ k) for H₁: p < p₀, under B(n, p₀).", 1, k_,
                    atype='rounded', fmt='e.g. 0.0479',
                    answer_slips=_slips((_gdc(wrong)[0] if wrong > 0 else None, 'k67.tail_k_excluded')))


def _critical(n, p0, level, tail):
    """The critical value c: the smallest c with P(X ≥ c) ≤ level (upper), or the largest with P(X ≤ c) ≤ level."""
    if tail == 'upper':
        return min(c for c in range(n + 2) if _b_ge(n, p0, c) <= level)       # n + 1: no region
    return max(c for c in range(-1, n + 1) if c < 0 or _b_le(n, p0, c) <= level)


@practice_kind('K284')
def h3_critical_value(tier):
    while True:
        what, who, p0 = random.choice(_PROPORTIONS)
        n = random.choice((10, 12, 15, 20, 25, 30))
        tail = 'upper' if tier == F_ else ('lower' if tier == I_ else random.choice(('upper', 'lower')))
        level = F(5, 100) if tier != D_ else random.choice((F(1, 100), F(10, 100)))
        c = _critical(n, p0, level, tail)
        if not (1 <= c <= n - 1):
            continue
        cs = list(range(c - 2, c + 2)) if tail == 'upper' else list(range(c - 1, c + 3))
        if min(cs) < 0 or max(cs) > n:
            continue
        probs = [_b_ge(n, p0, v) if tail == 'upper' else _b_le(n, p0, v) for v in cs]
        if all(abs(float(pr - level)) > 0.0006 for pr in probs):
            break
    sym = r'\geq' if tail == 'upper' else r'\leq'
    head = f'\\(P(X{sym} c)\\)'
    table = table_html([('\\(c\\)',) + tuple(cs), (head,) + tuple(f'{float(pr):.4f}' for pr in probs)])
    q = (rf"For a test of \(H_0: p = {_dec(p0)}\) against \(H_1: p {'>' if tail == 'upper' else LT} {_dec(p0)}\) at the "
         rf"\({_pct(level)}\) % level, \(X\sim B({n},\,{_dec(p0)})\) under \(H_0\). Use the table to find the critical value "
         rf"of \(X\).{table}")
    other = c - 1 if tail == 'upper' else c + 1
    s = ((rf"The critical region is \(X\geq c\) with the smallest \(c\) such that \(P(X\geq c)\leq {_dec(level)}\): "
          rf"\(P(X\geq {c})\approx {float(_b_ge(n, p0, c)):.4f}\) is below it but \(P(X\geq {other})\approx "
          rf"{float(_b_ge(n, p0, other)):.4f}\) is not. The critical value is \({c}\).") if tail == 'upper' else
         (rf"The critical region is \(X\leq c\) with the largest \(c\) such that \(P(X\leq c)\leq {_dec(level)}\): "
          rf"\(P(X\leq {c})\approx {float(_b_le(n, p0, c)):.4f}\) is below it but \(P(X\leq {other})\approx "
          rf"{float(_b_le(n, p0, other)):.4f}\) is not. The critical value is \({c}\)."))
    record('m67_h3_critical', n=n, p0=_dec(p0), level=_pct(level), tail=tail, cs=','.join(map(str, cs)))
    hint = ("Upper tail: the first c with P(X ≥ c) at or below the level." if tail == 'upper' else
            "Lower tail: the last c with P(X ≤ c) at or below the level.")
    return practice(q, s, hint, 1, str(c), atype='number',
                    answer_slips=_slips((str(other), 'k67.critical_first_above')))


@practice_kind('K286')
def h3_actual_level(tier):
    while True:
        what, who, p0 = random.choice(_PROPORTIONS)
        n = random.choice((10, 12, 15, 20, 25, 30))
        tail = 'upper' if tier == I_ else random.choice(('upper', 'lower'))
        level = F(5, 100)
        c = _critical(n, p0, level, tail)
        if 0 <= c <= n:
            break
    actual = _b_ge(n, p0, c) if tail == 'upper' else _b_le(n, p0, c)
    k_, text = _gdc(actual)
    region = rf"X\geq {c}" if tail == 'upper' else rf"X\leq {c}"
    q = (rf"A test of \(H_0: p = {_dec(p0)}\) against \(H_1: p {'>' if tail == 'upper' else LT} {_dec(p0)}\) at the 5 % level "
         rf"uses a sample of \({n}\). Its critical region is \({region}\). Find the actual significance level of the test, "
         rf"to 3 significant figures.")
    s = (rf"The actual level is the probability of the critical region when \(H_0\) is true: with \(X\sim B({n},\,"
         rf"{_dec(p0)})\), \(P({region})\approx {text}\), below 5 %.")
    record('m67_h3_actual', n=n, p0=_dec(p0), c=c, tail=tail, level=_dec(level), derived=('level',))
    return practice(q, s, "The actual level is P(X in the critical region) under H₀.", 1, k_, atype='rounded',
                    fmt='e.g. 0.0479', answer_slips=_slips((_gdc(float(level))[0], 'k67.actual_level_nominal')))


@practice_kind('K287')
def h3_two_tailed(tier):
    while True:
        what, who, p0 = random.choice(_PROPORTIONS)
        tail = 'upper' if tier == I_ else 'lower'       # difficult: a result on the low side, the tail below the mean
        n, k, one = _sample(p0, tail)
        if 2 * one <= 1:
            break
    pv = 2 * one
    k_, text = _gdc(pv)
    sym = r'\geq' if tail == 'upper' else r'\leq'
    q = (rf"In the past, {_pct(p0)} % {what}. {who[0].upper() + who[1:]} thinks the proportion has changed. "
         + _in_sample(who, n, k) + " Find the p-value of the two-tailed test, to 3 significant figures.")
    s = (rf"Under \(H_0\), \(X\sim B({n},\,{_dec(p0)})\) with mean \({_dec(n * p0)}\). \({k}\) is on the "
         rf"{'high' if tail == 'upper' else 'low'} side, so the p-value is twice that tail: "
         rf"\(2\times P(X{sym} {k})\approx 2\times {float(one):.4g}\approx {text}\) (compare it with the level, or compare the tail "
         rf"with half the level).")
    record('m67_h3_two_tailed', n=n, pct=_pct(p0), k=k)
    return practice(q, s, "Two-tailed: double the probability of the tail the result lies in.", 1, k_, atype='rounded',
                    fmt='e.g. 0.0958', answer_slips=_slips((_gdc(one)[0], 'k67.two_tailed_not_doubled')))


def _conclusion_text(decision, level, word, p0):
    if decision == 'reject':
        return f"Reject H₀: at the {level} % level there is evidence that the proportion is {word} than {p0}"
    return f"Accept H₀: at the {level} % level there is not enough evidence that the proportion is {word} than {p0}"


@mcq_kind('K288')
def h3_conclusion(tier):
    what, who, p0 = random.choice(_PROPORTIONS)
    tail = random.choice(('higher', 'lower'))
    level = random.choice((5, 1, 10)) if tier == D_ else 5
    if tier == F_:
        pv = random.choice((F(random.randint(1, 15), 1000), F(random.randint(150, 400), 1000)))
    else:
        pv = F(level * 10 + random.choice((-6, -4, -3, -2, 2, 3, 4, 6)) * (level if level > 1 else 1) // 2, 1000) \
            if level != 1 else F(random.choice((4, 6, 7, 8, 12, 14, 15)), 1000)
    decision = 'reject' if pv < F(level, 100) else 'accept'
    other = 'lower' if tail == 'higher' else 'higher'
    right = _conclusion_text(decision, level, tail, _dec(p0))
    notes = {_conclusion_text('accept' if decision == 'reject' else 'reject', level, tail, _dec(p0)): 'k67.decision_reversed',
             f"Accept H₀: this shows that the proportion is still {_dec(p0)}": 'k67.h0_proved_true',
             _conclusion_text(decision, level, other, _dec(p0)): 'k67.conclusion_direction'}
    texts = [right] + list(notes)
    random.shuffle(texts)
    o, letter = _fixed(texts, right, notes)
    q = (rf"In the past, {_pct(p0)} % {what}. {who[0].upper() + who[1:]} tests \(H_0: p = {_dec(p0)}\) against "
         rf"\(H_1: p {'>' if tail == 'higher' else LT} {_dec(p0)}\) at the {level} % level, and finds a p-value of "
         rf"\({_dec(pv)}\). Which conclusion is right?")
    cmp = 'below' if decision == 'reject' else 'not below'
    s = (rf"The p-value \({_dec(pv)}\) is {cmp} \({_dec(F(level, 100))}\), so {decision} \(H_0\). "
         + ("There is evidence for \\(H_1\\), in its direction." if decision == 'reject' else
            "That does not show \\(H_0\\) is true: there is just not enough evidence against it.")
         + f" Answer: <strong>{letter}</strong>")
    record('m67_h3_conclusion', pv=_dec(pv), level=level, tail=tail, p0=_dec(p0))
    return q, s, 'p-value below the level: reject H₀ (evidence for H₁). Otherwise accept H₀, which proves nothing.', 1, o, letter


@practice_kind('K290')
def te_type1(tier):
    while True:
        what, who, p0 = random.choice(_PROPORTIONS)
        n = random.choice((10, 12, 15, 20, 25, 30))
        if tier == D_:
            lo = _critical(n, p0, F(25, 1000), 'lower')
            hi = _critical(n, p0, F(25, 1000), 'upper')
            if 0 <= lo and hi <= n:
                break
        else:
            tail = 'lower' if tier == F_ else 'upper'      # the upper tail needs the complement: intermediate
            c = _critical(n, p0, F(5, 100), tail)
            if 1 <= c <= n - 1:
                break
    if tier == D_:
        p_lo, p_hi = _b_le(n, p0, lo), _b_ge(n, p0, hi)
        prob = p_lo + p_hi
        region = rf"X\leq {lo}\text{{ or }}X\geq {hi}"
        h1 = r'\neq'
        s = (rf"A type I error rejects a true \(H_0\): with \(X\sim B({n},\,{_dec(p0)})\), "
             rf"\(P(X\leq {lo})+P(X\geq {hi})\) \(\approx {sig3(p_lo)}+{sig3(p_hi)}\) \(\approx {sig3(prob)}\).")
        record('m67_te_type1', n=n, p0=_dec(p0), form='two', lo=lo, hi=hi)
        slip = (_gdc(max(p_lo, p_hi))[0], 'k67.type1_one_tail')
    else:
        prob = _b_ge(n, p0, c) if tail == 'upper' else _b_le(n, p0, c)
        region = rf"X\geq {c}" if tail == 'upper' else rf"X\leq {c}"
        h1 = '>' if tail == 'upper' else LT
        s = (rf"A type I error rejects a true \(H_0\): the result falls in the critical region although \(p = {_dec(p0)}\). "
             rf"With \(X\sim B({n},\,{_dec(p0)})\), \(P({region})\approx {sig3(prob)}\).")
        record('m67_te_type1', n=n, p0=_dec(p0), form=tail, c=c)
        wrong = _b_ge(n, p0, c + 1) if tail == 'upper' else _b_le(n, p0, c - 1)
        slip = (_gdc(wrong)[0] if wrong > 0 else None, 'k67.tail_k_excluded')
    k_, text = _gdc(prob)
    q = (rf"A test of \(H_0: p = {_dec(p0)}\) against \(H_1: p {h1} {_dec(p0)}\) uses a sample of \({n}\) and rejects "
         rf"\(H_0\) when \({region}\). Find the probability of a type I error, to 3 significant figures.")
    return practice(q, s, "Type I error: H₀ is true but rejected. Find P(critical region) under H₀.", 1, k_,
                    atype='rounded', fmt='e.g. 0.0473', answer_slips=_slips(slip))


# intermediate: the type I error, which follows the level directly; difficult: the type II error, which moves the
# other way when the level changes and also depends on the sample and on how far the true p is from p₀
_EFFECTS_I = (
    ('lowering the significance level from 5 % to 1 %', 'a type I error', 'It becomes smaller',
     'The type I error is rejecting a true H₀; its probability is about the level, so a lower level makes it smaller.'),
    ('raising the significance level from 1 % to 5 %', 'a type I error', 'It becomes larger',
     'The probability of a type I error is about the level: a higher level makes it larger.'),
    ('raising the significance level from 5 % to 10 %', 'a type I error', 'It becomes larger',
     'The probability of a type I error is about the level: a higher level makes it larger.'),
)
_EFFECTS_D = (
    ('lowering the significance level from 5 % to 1 %', 'a type II error', 'It becomes larger',
     'A lower level makes the critical region smaller, so a false H₀ is accepted more often: the type II error grows.'),
    ('raising the significance level from 5 % to 10 %', 'a type II error', 'It becomes smaller',
     'A higher level makes the critical region larger, so a false H₀ is rejected more often: the type II error shrinks.'),
    ('taking a larger sample (at the same level)', 'a type II error', 'It becomes smaller',
     'A larger sample tells the true p apart from p₀ more clearly, so a false H₀ is accepted less often.'),
    ('taking a smaller sample (at the same level)', 'a type II error', 'It becomes larger',
     'A smaller sample tells the true p apart from p₀ less clearly, so a false H₀ is accepted more often.'),
    ('a true p further away from p₀ (the same test)', 'a type II error', 'It becomes smaller',
     'The further the true p is from p₀, the more often the result lands in the critical region: H₀ is rejected more often.'),
)


@practice_kind('K292', concept=True)
def te_effects(tier):
    change, error, right, why = random.choice(_EFFECTS_I if tier == I_ else _EFFECTS_D)
    texts = ['It becomes smaller', 'It becomes larger', 'It stays the same', 'It becomes 0']
    q = f"What does {change} do to the probability of {error}?"
    s = f"{why} Answer: <strong>{{L}}</strong>"
    return choice(q, s, 'Type I: reject a true H₀ (about the level). Type II: accept a false H₀.', 1, texts, right,
                  keep_order=True)


@practice_kind('K293')
def te_mean_p_value(tier):
    mu0 = random.choice((50, 64, 100, 250, 500))
    sd = F(random.choice((8, 12, 15, 20, 25, 30)), 10)
    tail = {F_: 'upper', I_: 'lower', D_: 'two'}[tier]
    shift = F(random.randint(10, 26), 10) * sd
    direction = 1 if tail == 'upper' else (-1 if tail == 'lower' else random.choice((1, -1)))
    m = mu0 + direction * F(round(float(shift), 1)).limit_denominator(10)
    z = float((m - mu0) / sd)
    one = 1 - _phi(z) if direction > 0 else _phi(z)
    pv = 2 * one if tail == 'two' else one
    k_, text = _gdc(pv)
    h1 = {'upper': '>', 'lower': LT, 'two': r'\neq'}[tail]
    q = (rf"A test of \(H_0: \mu = {mu0}\) against \(H_1: \mu {h1} {mu0}\) uses the mean \(M\) of a sample, with "
         rf"\(M\sim {_nd_tex(mu0, sd)}\) under \(H_0\). The sample mean is \({_dec(m)}\). Find the p-value, to 3 significant "
         rf"figures.")
    sym = r'\geq' if direction > 0 else r'\leq'
    s = rf"Under \(H_0\), \(P(M{sym} {_dec(m)})\approx {sig3(one)}\)" + (
        rf"; the test is two-tailed, so the p-value is \(2\times {float(one):.4g}\approx {text}\)." if tail == 'two' else '.')
    record('m67_te_mean_p', mu0=mu0, sd=_dec(sd), m=_dec(m), tail=tail)
    slip = (_gdc(one)[0], 'k67.two_tailed_not_doubled') if tail == 'two' else (_gdc(1 - one)[0], 'k67.normal_wrong_tail')
    return practice(q, s, "The p-value is the probability, under H₀, of a mean at least as far in the direction of H₁.", 1,
                    k_, atype='rounded', fmt='e.g. 0.0228', answer_slips=_slips(slip))


@practice_kind('K295')
def te_mean_critical(tier):
    mu0 = random.choice((50, 64, 100, 250, 500))
    sd = F(random.choice((8, 12, 15, 20, 25, 30)), 10)
    tail = 'upper' if tier == I_ else random.choice(('upper', 'lower'))
    level = 5 if tier == I_ else random.choice((1, 5, 10))
    z = _INV.inv_cdf(1 - level / 100)
    c = mu0 + z * float(sd) if tail == 'upper' else mu0 - z * float(sd)
    wrong = mu0 - z * float(sd) if tail == 'upper' else mu0 + z * float(sd)
    text = rounded(c, 2)
    h1 = '>' if tail == 'upper' else LT
    q = (rf"A test of \(H_0: \mu = {mu0}\) against \(H_1: \mu {h1} {mu0}\) at the {level} % level uses the mean \(M\) of a "
         rf"sample, with \(M\sim {_nd_tex(mu0, sd)}\) under \(H_0\). Find the critical value, to 2 decimal places.")
    area = _dec(1 - F(level, 100)) if tail == 'upper' else _dec(F(level, 100))
    sym = r'\geq' if tail == 'upper' else r'\leq'
    s = (rf"The critical value \(c\) has \(P(M{sym} c) = {_dec(F(level, 100))}\), so the area to its left is \({area}\). "
         rf"With the inverse normal of the GDC (mean \({mu0}\), standard deviation \({_dec(sd)}\)): \(c\approx {text}\).")
    record('m67_te_mean_crit', mu0=mu0, sd=_dec(sd), level=level, tail=tail)
    return practice(q, s, "Inverse normal with the area to the left of c: 1 − level for an upper tail, the level for a "
                          "lower one.", 1, rounded_key(text), atype='rounded', fmt='e.g. 51.97',
                    answer_slips=_slips((rounded_key(rounded(wrong, 2)), 'k67.inverse_area_above')))


# =====================================================================================================================
# Phase 3b: the second-wave kinds of the 3P statistics lessons
# =====================================================================================================================

@practice_kind('K266')
def b3_gdc_line(tier):
    return S5.bv_gdc_line(tier)


@mcq_kind('K269')
def b3_extrapolation(tier):
    return S5.bv_inter_extra(tier)


@practice_kind('K270')
def b3_transformed(tier):
    form = random.choice(('lny', 'lny', 'lnx'))
    m = F(random.choice(('0.25', '0.15', '0.4', '-0.2', '0.35', '0.12')))
    p = F(random.choice(('1.6', '2', '0.8', '2.5', '1.2', '3')))
    if form == 'lny':
        x0 = random.choice((2, 3, 5, 6, 8, 10))
        value = math.exp(float(m * x0 + p))
        q = (rf"For a set of data, the regression line of \(\ln y\) on \(x\) is \(\ln y = {_dec(m)}x+{_dec(p)}\). Use it to "
             rf"estimate \(y\) when \(x = {x0}\), to 3 significant figures.").replace('+-', '-')
        s = (rf"\(\ln y = {_dec(m)}\times {x0}+{_dec(p)} = {_dec(m * x0 + p)}\), so \(y = e^{{{_dec(m * x0 + p)}}}\approx "
             rf"{sig3(value)}\) (the model is \(y = e^{{{_dec(p)}}}e^{{{_dec(m)}x}}\)).").replace('+-', '-')
        slip = (_gdc(float(m * x0 + p))[0], 'k67.transformed_ln_value')
    else:
        m = F(random.choice((2, 3, 5, -4, 12, 8)))
        p = F(random.choice((4, 10, 25, 60, 7)))
        x0 = random.choice((5, 8, 20, 50, 100))
        value = float(m) * math.log(x0) + float(p)
        q = (rf"For a set of data, the regression line of \(y\) on \(\ln x\) is \(y = {_dec(m)}\ln x+{_dec(p)}\). Use it to "
             rf"estimate \(y\) when \(x = {x0}\), to 3 significant figures.").replace('+-', '-')
        s = (rf"Put \(\ln {x0}\) in the line: \(y = {_dec(m)}\ln {x0}+{_dec(p)}\approx {sig3(value)}\).").replace('+-', '-')
        slip = (_gdc(float(m * x0 + p))[0], 'k67.transformed_x_not_logged')
    k_, _ = _gdc(value)
    record('m67_b3_transformed', form=form, m=_dec(m), p=_dec(p), x=x0)
    hint = ("Put x into the line to get ln y, then y = e to that power." if form == 'lny' else
            "The line uses ln x: work out ln of the given x first, then put it in the line.")
    return practice(q, s, hint, 1, k_, atype='rounded',
                    fmt='e.g. 27.1', answer_slips=_slips(slip))


@practice_kind('K272')
def c3_probability(tier):
    a = random.choice((2, 4, 5, 8, 10)) if tier == F_ else random.choice((2, 4, 5))
    form = 'const' if tier == F_ else 'kx'
    grid = [F(v, 2) for v in range(0, 2 * a + 1)] if tier == I_ else [F(v) for v in range(0, a + 1)]
    while True:
        c, d = sorted(random.sample(grid, 2))
        if (c, d) != (0, a):
            break
    X_ = sp.Symbol('x', real=True)
    if form == 'const':
        f_tex = frac_tex(F(1, a))
        prob = (d - c) / a
        s = (rf"The region under \(f\) from \({_dec(c)}\) to \({_dec(d)}\) is a rectangle: "
             rf"\(({_dec(d)}-{_dec(c)})\times {frac_tex(F(1, a))} = {frac_tex(prob)}\).")
        slip = (frac_key(d - c), 'k67.area_height_missed')
    else:
        f_tex = tex(sp.Rational(2, a * a) * X_)
        fc, fd = F(2, a * a) * c, F(2, a * a) * d
        prob = (fc + fd) / 2 * (d - c)
        if c == 0:
            s = (rf"The region under \(f\) from \(0\) to \({_dec(d)}\) is a triangle with base \({_dec(d)}\) and height "
                 rf"\(f({_dec(d)}) = {frac_tex(fd)}\): \(\dfrac{{1}}{{2}}\times {_dec(d)}\times {frac_tex(fd)} = {frac_tex(prob)}\).")
        else:
            s = (rf"The region under \(f\) from \({_dec(c)}\) to \({_dec(d)}\) is a trapezium with parallel sides "
                 rf"\(f({_dec(c)}) = {frac_tex(fc)}\) and \(f({_dec(d)}) = {frac_tex(fd)}\): "
                 rf"\(\dfrac{{{frac_tex(fc)}+{frac_tex(fd)}}}{{2}}\times {_dec(d - c)} = {frac_tex(prob)}\).")
        slip = (frac_key(fd - fc), 'k67.density_not_integrated')
    q = (rf"\(X\) has the density \(f(x) = {f_tex}\) for \(0\leq x\leq {a}\) (and 0 elsewhere). Find "
         rf"\(P({_dec(c)}\leq X\leq {_dec(d)})\) as an area.")
    record('m67_cd_probability', form=form, a=a, c=frac_key(c), d=frac_key(d))
    return practice(q, s, "A probability is the area under f between the two values.", 1, frac_key(prob),
                    atype='fraction', answer_slips=_slips(slip))


def _b_tex(n, p):
    return rf"\(B({n},\,{_dec(p)})\)"


_FIT_PASS = ((40, '0.3'), (50, '0.2'), (30, '0.5'), (60, '0.25'), (100, '0.1'), (25, '0.4'), (80, '0.15'), (45, '0.6'))
_FIT_NP = ((20, '0.1'), (50, '0.06'), (8, '0.5'), (12, '0.3'), (100, '0.02'), (30, '0.1'))
_FIT_NQ = ((20, '0.9'), (50, '0.95'), (10, '0.7'), (40, '0.9'), (100, '0.98'), (15, '0.8'))


@mcq_kind('K274')
def c3_binomial_fits(tier):
    n, p = random.choice(_FIT_PASS)
    right = _b_tex(n, F(p))
    wrong = random.sample(_FIT_NP, 2 if tier == I_ else 1) + random.sample(_FIT_NQ, 1 if tier == I_ else 2)
    notes = {}
    for n_, p_ in wrong:
        notes[_b_tex(n_, F(p_))] = 'k67.normal_fit_np' if n_ * F(p_) < 5 else 'k67.normal_fit_nq'
    texts = [right] + list(notes)
    random.shuffle(texts)
    o, letter = _fixed(texts, right, notes)
    q = (r"Which binomial distribution is close enough to a normal curve, by the rule \(np\geq 5\) and "
         r"\(n(1-p)\geq 5\)?")
    s = (rf"For {right}: \(np = {_dec(n * F(p))}\) and \(n(1-p) = {_dec(n * (1 - F(p)))}\), both at least 5. Each of the "
         rf"others has \(np\) or \(n(1-p)\) below 5, so its bar chart is too lopsided for a normal curve. "
         rf"Answer: <strong>{letter}</strong>")
    record('m67_c3_fits', rule=5)
    return q, s, 'Work out np and n(1 − p): both must be at least 5.', 1, o, letter


_COUNT_CONTEXTS = (
    ('apples', 'masses', 'g', 'weigh', (150, 12)), ('pupils', 'heights', 'cm', 'are', (165, 8)),
    ('bulbs', 'lifetimes', 'hours', 'last', (1200, 150)), ('bottles', 'volumes', 'ml', 'hold', (500, 4)),
)


@practice_kind('K277')
def c3_counts(tier):
    things, what, unit, verb, (mu, sd) = random.choice(_COUNT_CONTEXTS)
    n = random.choice((200, 400, 500, 800, 1000))
    form = random.choice(('gt', 'lt')) if tier == I_ else 'between'
    if form == 'between':
        a = mu - random.choice((1, 2)) * sd + random.choice((0, sd // 2))
        b = mu + random.choice((1, 2)) * sd - random.choice((0, sd // 4))
        p = _phi((b - mu) / sd) - _phi((a - mu) / sd)
        cond = rf"between {a} and {b} {unit}"
        what_p = rf"P({a}\leq X\leq {b})"
        slip = (_gdc(n * _phi((b - mu) / sd))[0], 'k67.cdf_one_end')
    else:
        a = mu + random.choice((-2, -1.5, -1, 1, 1.5, 2)) * sd
        a = int(a)
        p = 1 - _phi((a - mu) / sd) if form == 'gt' else _phi((a - mu) / sd)
        cond = rf"{'more' if form == 'gt' else 'less'} than {a} {unit}"
        what_p = rf"P(X>{a})" if form == 'gt' else rf"P(X{LT} {a})"
        slip = (_gdc(n * (1 - p))[0], 'k67.normal_wrong_tail')
        b = None
    value = n * p
    k_, text = _gdc(value)
    if verb == 'are':
        ask = rf"How many of {n} {things} are expected to be {cond.replace('more than', 'taller than').replace('less than', 'shorter than')}"
    else:
        ask = rf"How many of {n} {things} are expected to {verb} {cond}"
    q = (rf"The {what} of {things} are modelled by \(X\sim {_nd_tex(mu, sd)}\), in {unit}. {ask}? Give your answer to 3 "
         rf"significant figures.")
    s = (rf"With the normal cdf of the GDC, \({what_p}\approx {sig3(p)}\). The expected number is "
         rf"\({n}\times {sig3(p)}\approx {text}\) (keep the unrounded probability).")
    record('m67_c3_counts', n=n, mu=mu, sd=sd, form=form, a=a, **({'b': b} if b is not None else {}))
    return practice(q, s, "Expected number = n × probability.", 1, k_, atype='rounded', fmt='e.g. 47.6',
                    answer_slips=_slips(slip, (_gdc(p)[0], 'k67.count_probability_only')))


@mcq_kind('K280')
def c3_inverse_areas(tier):
    form = random.choice(('below', 'above')) if tier == F_ else random.choice(('above', 'middle'))
    mu, sd = random.choice(((50, 4), (170, 8), (100, 15), (500, 20)))
    if form == 'middle':
        pct = random.choice((80, 90, 95, 60, 70))
        p = F(pct, 100)
        right_v = (1 + p) / 2
        vals = {p: 'k67.middle_not_halved', (1 - p) / 2: 'k67.middle_lower_end', 1 - p: 'k67.middle_area_outside'}
        task = (rf"find the upper end of the interval, symmetric about the mean, that holds the middle {pct} % of the "
                rf"values")
        why = rf"below the upper end lie the middle {pct} % and half of the other {100 - pct} %"
        rec = {'pct': pct}
    else:
        p = F(random.choice(('0.05', '0.1', '0.15', '0.2', '0.25', '0.3', '0.35')))
        if form == 'below':
            right_v = p
            vals = {1 - p: 'k67.inverse_area_left', p / 2: 'k67.area_halved', (1 + p) / 2: 'k67.area_halved'}
            task = rf"find \(a\) with \(P(X{LT} a) = {_dec(p)}\)"
            why = rf"\(P(X{LT} a)\) is already the area to the left of \(a\)"
        else:
            right_v = 1 - p
            vals = {p: 'k67.inverse_area_above', p / 2: 'k67.area_halved', 1 - p / 2: 'k67.area_halved'}
            task = rf"find \(a\) with \(P(X > a) = {_dec(p)}\)"
            why = rf"the area to the right of \(a\) is \({_dec(p)}\), so the area to its left is \(1-{_dec(p)}\)"
        rec = {'p': _dec(p)}
    texts = [_dec(right_v)] + [_dec(v) for v in vals]
    notes = {_dec(v): n_ for v, n_ in vals.items()}
    if len(set(texts)) < 4:
        return c3_inverse_areas(tier)
    texts = sorted(texts, key=float)
    o, letter = _fixed(texts, _dec(right_v), notes)
    q = (rf"\(X\sim {_nd_tex(mu, sd)}\). To {task} with the inverse normal of the GDC, which area do you enter?")
    s = rf"The inverse normal takes the area to the LEFT of the value: {why}. Enter \({_dec(right_v)}\). Answer: <strong>{letter}</strong>"
    record('m67_c3_inverse_area', form=form, **rec)
    return q, s, 'Enter the area to the left of the value you want.', 1, o, letter


_DEC_TEXTS = {
    ('reject', False): 'Reject H₀: the p-value is below the significance level',
    ('accept', False): 'Accept H₀: the p-value is not below the significance level',
    ('accept', True): 'Accept H₀: this proves that H₀ is true',
    ('reject', True): 'Reject H₀: this proves that H₀ is false',
}


@mcq_kind('K283')
def h3_decision(tier):
    level = random.choice((5, 1, 10)) if tier == I_ else 5
    tail = 'one' if tier == F_ else 'two'
    L = F(level, 100)
    if tail == 'one':
        pv = random.choice((F(random.randint(2, 45), 1000), F(random.randint(60, 300), 1000)))
        decision = 'reject' if pv < L else 'accept'
        given = rf"The p-value of the test is \({_dec(pv)}\)"
        why = rf"\({_dec(pv)}\) is {'below' if pv < L else 'not below'} \({_dec(L)}\)"
        slip_decision = None
    else:
        pv = random.choice((L * F(random.randint(55, 95), 100), L * F(random.randint(15, 45), 100)))
        decision = 'reject' if 2 * pv < L else 'accept'
        given = (rf"The test is two-tailed, and the probability of the tail the result lies in is \({_dec(pv)}\)")
        why = (rf"the p-value is \(2\times {_dec(pv)} = {_dec(2 * pv)}\), {'below' if 2 * pv < L else 'not below'} "
               rf"\({_dec(L)}\)")
        slip_decision = 'reject' if pv < L else 'accept'
    right = _DEC_TEXTS[(decision, False)]
    other = 'accept' if decision == 'reject' else 'reject'
    notes = {_DEC_TEXTS[(other, False)]: ('k67.two_tailed_not_doubled' if slip_decision == other else 'k67.decision_reversed'),
             _DEC_TEXTS[('accept', True)]: 'k67.h0_proved_true', _DEC_TEXTS[('reject', True)]: 'k67.test_proves'}
    o, letter = _fixed([_DEC_TEXTS[k] for k in (('reject', False), ('accept', False), ('accept', True), ('reject', True))],
                       right, notes)
    q = rf"A hypothesis test is carried out at the {level} % level. {given}. Which decision is right?"
    s = (rf"Here {why}, so {decision} \(H_0\). A test gives evidence, never proof. Answer: <strong>{letter}</strong>")
    record('m67_h3_decision', pv=_dec(pv), level=level, tail=tail)
    return q, s, 'Reject H₀ when the p-value is below the level. Two-tailed: double the tail first.', 1, o, letter


@practice_kind('K285')
def h3_critical_gdc(tier):
    while True:
        what, who, p0 = random.choice(_PROPORTIONS)
        n = random.choice((15, 20, 25, 30, 40, 50))
        tail = random.choice(('upper', 'lower'))
        level = random.choice((F(5, 100), F(1, 100)))
        c = _critical(n, p0, level, tail)
        if not (1 <= c <= n - 1):
            continue
        near = [_b_ge(n, p0, v) if tail == 'upper' else _b_le(n, p0, v) for v in (c - 1, c, c + 1)]
        if all(abs(float(pr - level)) > 0.0006 for pr in near):
            break
    sym = r'\geq' if tail == 'upper' else r'\leq'
    other = c - 1 if tail == 'upper' else c + 1
    q = (rf"A test of \(H_0: p = {_dec(p0)}\) against \(H_1: p {'>' if tail == 'upper' else LT} {_dec(p0)}\) at the "
         rf"\({_pct(level)}\) % level uses \(X\sim B({n},\,{_dec(p0)})\) under \(H_0\). Use the binomial cumulative "
         rf"distribution of the GDC to find the critical value of \(X\).")
    pr = (lambda v: _b_ge(n, p0, v)) if tail == 'upper' else (lambda v: _b_le(n, p0, v))
    s = (rf"The critical region is \(X{sym} c\) with the {'smallest' if tail == 'upper' else 'largest'} \(c\) such that "
         rf"\(P(X{sym} c)\leq {_dec(level)}\). With the GDC: \(P(X{sym} {c})\)"
         + (rf" \(= 1-P(X\leq {c - 1})\)" if tail == 'upper' else '')
         + rf" \(\approx {float(pr(c)):.4f}\), but \(P(X{sym} {other})\approx {float(pr(other)):.4f}\). The critical value "
           rf"is \({c}\).")
    record('m67_h3_critical_gdc', n=n, p0=_dec(p0), level=_pct(level), tail=tail)
    return practice(q, s, "Upper tail: the first c with P(X ≥ c) at or below the level (lower tail: the last c with "
                          "P(X ≤ c) at or below it).", 1, str(c), atype='number',
                    answer_slips=_slips((str(other), 'k67.critical_first_above')))


_ERR_TEXTS = ('A type I error', 'A type II error', 'No error: the decision is right')


@mcq_kind('K289')
def te_which_error(tier):
    what, who, p0 = random.choice(_PROPORTIONS)
    truth = random.choice(('true', 'false'))
    decision = random.choice(('reject', 'accept'))
    word = random.choice(('higher', 'lower'))
    kind = 1 if (truth, decision) == ('true', 'reject') else (2 if (truth, decision) == ('false', 'accept') else 0)
    conj = 'and' if kind == 0 else 'but'
    if tier == F_:
        p_true = p0 if truth == 'true' else (p0 + F(1, 10) if word == 'higher' else p0 - F(1, 20))
        fact = (r"In fact \(H_0\) is true" if truth == 'true' else rf"In fact \(H_0\) is false (\(p = {_dec(p_true)}\))")
        act = "the test rejects \\(H_0\\)" if decision == 'reject' else "the test accepts \\(H_0\\)"
        q = (rf"{who[0].upper() + who[1:]} tests \(H_0: p = {_dec(p0)}\) against \(H_1: p "
             rf"{'>' if word == 'higher' else LT} {_dec(p0)}\). {fact}, {conj} {act}. Which is this?")
    else:
        fact = (f"In fact the proportion is still {_pct(p0)} %" if truth == 'true' else
                f"In fact the proportion is now {word}")
        act = (f"the test concludes that it is {word}" if decision == 'reject' else
               f"the test does not find enough evidence that it is {word}")
        q = (rf"In the past, {_pct(p0)} % {what}. {who[0].upper() + who[1:]} tests whether the proportion is now {word}. "
             rf"{fact}, {conj} {act}. Which is this?")
    right = _ERR_TEXTS[kind - 1] if kind else _ERR_TEXTS[2]
    notes = {}
    for t in _ERR_TEXTS:
        if t == right:
            continue
        if kind == 0:
            notes[t] = 'k67.error_when_right'
        elif t == _ERR_TEXTS[2]:
            notes[t] = 'k67.error_missed'
        else:
            notes[t] = 'k67.error_types_swapped'
    o, letter = _fixed(list(_ERR_TEXTS), right, notes)
    s = ("A type I error rejects a true \\(H_0\\); a type II error accepts a false one. Here \\(H_0\\) is "
         f"{truth} and it is {'rejected' if decision == 'reject' else 'accepted'}: "
         + ((right[0].lower() + right[1:]) if kind else "the decision matches the truth, so no error is made")
         + f". Answer: <strong>{letter}</strong>")
    record('m67_te_which', truth=truth, decision=decision)
    return q, s, 'Type I: reject a true H₀. Type II: accept a false H₀.', 1, o, letter


@practice_kind('K291')
def te_type2(tier):
    while True:
        what, who, p0 = random.choice(_PROPORTIONS)
        n = random.choice((15, 20, 25, 30))
        tail = 'upper' if tier == I_ else random.choice(('upper', 'lower'))
        c = _critical(n, p0, F(5, 100), tail)
        if not (1 <= c <= n - 1):
            continue
        p1 = p0 + random.choice((F(1, 10), F(15, 100), F(2, 10))) if tail == 'upper' else \
            p0 - random.choice((F(1, 10), F(5, 100)))
        if 0 < p1 < 1:
            break
    if tail == 'upper':
        beta = _b_le(n, p1, c - 1)
        region, keep = rf"X\geq {c}", rf"X\leq {c - 1}"
        power = _b_ge(n, p1, c)
        boundary = _b_le(n, p1, c)
    else:
        beta = _b_ge(n, p1, c + 1)
        region, keep = rf"X\leq {c}", rf"X\geq {c + 1}"
        power = _b_le(n, p1, c)
        boundary = _b_ge(n, p1, c)
    k_, text = _gdc(beta)
    h1 = '>' if tail == 'upper' else LT
    q = (rf"A test of \(H_0: p = {_dec(p0)}\) against \(H_1: p {h1} {_dec(p0)}\) uses a sample of \({n}\) and rejects "
         rf"\(H_0\) when \({region}\). In fact \(p = {_dec(p1)}\). Find the probability of a type II error, to 3 "
         rf"significant figures.")
    s = (rf"A type II error accepts \(H_0\) although it is false: the result falls outside the critical region, "
         rf"\({keep}\), with the true \(p\). With \(X\sim B({n},\,{_dec(p1)})\): \(P({keep})\approx {text}\).")
    record('m67_te_type2', n=n, p0=_dec(p0), p1=_dec(p1), c=c, tail=tail)
    under_h0 = _b_le(n, p0, c - 1) if tail == 'upper' else _b_ge(n, p0, c + 1)
    return practice(q, s, "Type II error: P(not in the critical region), with the true p.", 1, k_, atype='rounded',
                    fmt='e.g. 0.352', answer_slips=_slips((_gdc(power)[0], 'k67.type2_power'),
                                                          (_gdc(under_h0)[0], 'k67.type2_under_h0'),
                                                          (_gdc(boundary)[0], 'k67.type2_boundary')))


def _mean_concl(decision, level, word, mu0):
    if decision == 'reject':
        return f"Reject H₀: at the {level} % level there is evidence that the mean is {word} than {mu0}"
    return f"Accept H₀: at the {level} % level there is not enough evidence that the mean is {word} than {mu0}"


@mcq_kind('K294')
def te_mean_decision(tier):
    mu0 = random.choice((50, 64, 100, 250, 500))
    sd = F(random.choice((8, 12, 15, 20, 25, 30)), 10)
    tail = random.choice(('upper', 'lower'))
    level = 5 if tier == F_ else random.choice((1, 5, 10))
    z = _INV.inv_cdf(1 - level / 100)
    c = round(mu0 + z * float(sd), 2) if tail == 'upper' else round(mu0 - z * float(sd), 2)
    inside = random.choice((True, False))
    c_f = F(str(c))
    while True:
        gap = F(random.randint(1, 15), 10) * sd / 2
        m = (c_f + gap if inside else c_f - gap) if tail == 'upper' else (c_f - gap if inside else c_f + gap)
        m = F(round(float(m), 1)).limit_denominator(10)
        if m != c_f:
            break
    reject = (m >= c_f) if tail == 'upper' else (m <= c_f)
    word = 'higher' if tail == 'upper' else 'lower'
    other = 'lower' if word == 'higher' else 'higher'
    decision = 'reject' if reject else 'accept'
    right = _mean_concl(decision, level, word, mu0)
    notes = {_mean_concl('accept' if reject else 'reject', level, word, mu0): 'k67.decision_reversed',
             f"Accept H₀: this shows that the mean is still {mu0}": 'k67.h0_proved_true',
             _mean_concl(decision, level, other, mu0): 'k67.conclusion_direction'}
    texts = [right] + list(notes)
    random.shuffle(texts)
    o, letter = _fixed(texts, right, notes)
    sym = r'\geq' if tail == 'upper' else r'\leq'
    q = (rf"A test of \(H_0: \mu = {mu0}\) against \(H_1: \mu {'>' if tail == 'upper' else LT} {mu0}\) at the {level} % "
         rf"level has the critical region \(M{sym} {_dec(c_f)}\), where \(M\) is the sample mean. The sample mean is "
         rf"\({_dec(m)}\). Which conclusion is right?")
    s = (rf"\({_dec(m)}\) is {'in' if reject else 'not in'} the critical region \(M{sym} {_dec(c_f)}\), so {decision} "
         rf"\(H_0\). " + ("There is evidence for \\(H_1\\), in its direction." if reject else
                          "That does not show \\(H_0\\) is true: there is just not enough evidence against it.")
         + f" Answer: <strong>{letter}</strong>")
    record('m67_te_mean_decision', mu0=mu0, c=_dec(c_f), m=_dec(m), tail=tail, level=level)
    return q, s, 'In the critical region: reject H₀ (evidence for H₁). Otherwise accept H₀, which proves nothing.', 1, o, letter


@practice_kind('K296')
def te_two_tailed_mean(tier):
    mu0 = random.choice((50, 64, 100, 250, 500))
    sd = F(random.choice((8, 12, 15, 20, 25, 30)), 10)
    level = random.choice((5, 1, 10))
    z = _INV.inv_cdf(1 - level / 200)
    c = mu0 + z * float(sd)
    text = rounded(c, 2)
    q = (rf"A test of \(H_0: \mu = {mu0}\) against \(H_1: \mu\neq {mu0}\) at the {level} % level uses the mean \(M\) of a "
         rf"sample, with \(M\sim {_nd_tex(mu0, sd)}\) under \(H_0\). Find the upper critical value, to 2 decimal places.")
    half = _dec(F(level, 200))
    s = (rf"Two-tailed: each tail holds half the level, \({half}\). The upper critical value \(c\) has "
         rf"\(P(M\geq c) = {half}\), so the area to its left is \({_dec(1 - F(level, 200))}\). With the inverse normal of "
         rf"the GDC (mean \({mu0}\), standard deviation \({_dec(sd)}\)): \(c\approx {text}\).")
    record('m67_te_mean_crit2', mu0=mu0, sd=_dec(sd), level=level)
    not_halved = mu0 + _INV.inv_cdf(1 - level / 100) * float(sd)
    lower = mu0 - z * float(sd)
    return practice(q, s, "Two-tailed: the area to the left of the upper critical value is 1 − level/2.", 1,
                    rounded_key(text), atype='rounded', fmt='e.g. 52.35',
                    answer_slips=_slips((rounded_key(rounded(not_halved, 2)), 'k67.two_tailed_half_level'),
                                        (rounded_key(rounded(lower, 2)), 'k67.inverse_area_above')))
