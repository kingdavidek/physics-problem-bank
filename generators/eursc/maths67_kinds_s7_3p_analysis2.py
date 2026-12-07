"""European School maths S7 3P, analysis: the second-wave kinds (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 3b).

As in the first wave, the 3P course works with the GDC and gives values to 3 significant figures unless a question says
otherwise. Every computed kind records the numbers its question shows with ``record('m67_...')``;
``scripts/gcse_verify/solvers_eursc67_3p_analysis2.py`` works the answer, every named slip and every option out again
from them.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as F

import sympy as sp

from generators.eursc import maths67_kinds_s7_5p_analysis as P5
from generators.eursc.maths67_kinds import mcq_kind, practice_kind
from generators.eursc.maths67_kinds_s7_3p_analysis import T_, _F, _R, _gdc, _num_key, _num_tex, _tex
from generators.eursc.maths67_kinds_s7_5p_analysis import _coeffs, _cubic_rs, _dec, _fixed_options, _poly_tex, _slips
from generators.eursc.maths67_kinds_tools import D_, F_, I_, X, chain, key, sig3, tex
from generators.eursc.maths_kinds_common import practice, table_html
from generators.shared.verify_hook import record

LT = r'\lt'          # '<' in a question before HTML would read as the start of a tag in plain text


def _shuffled(right, notes):
    """The key and the wrong options in a random order, with their notes registered."""
    texts = [right] + [t for t in notes if t != right]
    texts = list(dict.fromkeys(texts))
    random.shuffle(texts)
    return _fixed_options(texts, right, notes)


def _coef(v):
    """A coefficient in TeX before a bracket: nothing for 1, a minus for −1."""
    return '' if v == 1 else ('-' if v == -1 else tex(v))


def _t(f):
    """An expression in x written in t."""
    return tex(f.subs(X, T_))


# =====================================================================================================================
# 3p_functions_review
# =====================================================================================================================

@practice_kind('K204')
def fr3_rate_at_point(tier):
    if tier == I_:
        # backwards: the moment at which the speed has a given value
        a, b = random.choice((1, 2, 3, 4, 5)), random.randint(0, 8)
        t0 = random.randint(1, 8)
        v = 2 * a * t0 + b
        f = a * X ** 2 + b * X
        q = (rf"A stone has fallen \(s(t) = {_t(f)}\) metres after \(t\) seconds. At which moment \(t\) is its speed "
             rf"\({v}\) m/s?")
        s = (rf"The speed is the derivative: \(s^{{\prime}}(t) = {_t(sp.diff(f, X))}\). Solve \({_t(sp.diff(f, X))} = {v}\): "
             rf"\(t = {t0}\) s.")
        record('m67_fr3_rate_point', form='when', fn=key(f), v=v)
        return practice(q, s, "The speed is s′(t): set it equal to the value and solve for t.", 1, str(t0), atype='number',
                        answer_slips=_slips((_num_key(F(v, 2 * a)) if F(v, 2 * a) != t0 else None, 'k67.speed_constant_dropped')))
    if tier == F_:
        a, b = random.choice((1, 2, 3, 4, 5)), random.randint(0, 8)
        f = a * X ** 2 + b * X
        t0 = random.randint(1, 8)
        q = (rf"A stone has fallen \(s(t) = {_t(f)}\) metres after \(t\) seconds. Find its speed at the moment "
             rf"\(t = {t0}\), in m/s.")
        name, var, unit = 's', 't', ' m/s'
        d_tex = _t(sp.diff(f, X))
    else:
        lead = random.choice((1, -1, 2))
        f = sp.expand(lead * X ** 3 + random.randint(-4, 4) * X ** 2 + random.choice([v for v in range(-6, 7) if v]) * X
                      + random.randint(-5, 5))
        t0 = random.choice([v for v in range(-3, 5) if v])
        q = rf"Find the rate of change of \(f(x) = {_poly_tex(f)}\) at \(x = {t0}\)."
        name, var, unit = 'f', 'x', ''
        d_tex = _poly_tex(sp.diff(f, X))
    rate = sp.diff(f, X).subs(X, t0)
    value = f.subs(X, t0)
    s = (rf"The rate of change at a point is the slope of the tangent there, the derivative: "
         rf"\({name}^{{\prime}}({var}) = {d_tex}\), so \({name}^{{\prime}}({t0}) = {rate}\){unit}.")
    record('m67_fr3_rate_point', fn=key(f), a=t0)
    avg = (value - f.subs(X, 0)) / t0
    slips = [(str(value) if value != rate else None, 'k67.rate_is_value'),
             (_num_key(_F(avg)) if avg != rate else None, 'k67.rate_average_for_instant')]
    return practice(q, s, "The rate of change at a point is the derivative there.", 1, str(rate), atype='number',
                    answer_slips=_slips(*slips))


@practice_kind('K206')
def fr3_tangent(tier):
    if tier == D_:
        # the tangent parallel to a line: its point of contact first, from f′(x) = m
        while True:
            b, c = random.randint(-6, 6), random.randint(-5, 5)
            a0 = random.randint(-3, 3)
            m = 2 * a0 + b
            if m != 0:
                break
        f = X ** 2 + b * X + c
        y0 = f.subs(X, a0)
        tangent = sp.expand(m * (X - a0) + y0)
        k = random.choice([v for v in range(-6, 7) if v != tangent.subs(X, 0)])
        q = (rf"The tangent to the graph of \(f(x) = {_poly_tex(f)}\) is parallel to the line \(y = {_poly_tex(m * X + k)}\). "
             rf"Find the equation of this tangent. Write it as \(y = mx+p\).")
        s = (rf"Parallel lines have the same slope, \({m}\). \(f^{{\prime}}(x) = {_poly_tex(sp.diff(f, X))} = {m}\) gives \(x = {a0}\), "
             rf"and \(f({a0}) = {y0}\). So \(y = {m}\left({P5._lin(1, -a0)}\right){'+' if y0 >= 0 else '-'}{abs(y0)} = {tex(tangent)}\)."
             ).replace(r'\left(x\right)', 'x')
        record('m67_fr3_tangent', form='parallel', fn=key(f), m=m, k=k)
        return practice(q, s, "Find where f′(x) equals the slope of the line, then the tangent there.", 1, key(tangent),
                        atype='expression', fmt='e.g. y = 4x − 3', answer_slips=_slips((key(m * X + k), 'k67.tangent_is_the_line')))
    while True:
        if tier == F_:
            f = X ** 2 + random.randint(-6, 6) * X + random.randint(-5, 5)
            a0 = random.randint(-3, 3)
        elif tier == I_:
            f = X ** 3 + random.randint(-3, 3) * X ** 2 + random.randint(-5, 5) * X + random.randint(-4, 4)
            a0 = random.randint(-2, 2)
        else:
            f = (_R(F(random.choice((1, -1, 3)), 2)) * X ** 3 + random.choice((2, -2, 1)) * X ** 2
                 + random.randint(-4, 4) * X + random.randint(-3, 3))
            a0 = random.choice((-2, -1, 1, 2, 3))
        f = sp.expand(f)
        m, y0 = sp.diff(f, X).subs(X, a0), f.subs(X, a0)
        if m != 0:
            break
    tangent = sp.expand(m * (X - a0) + y0)
    q = (rf"Find the equation of the tangent to the graph of \(f(x) = {_poly_tex(f)}\) at the point where \(x = {a0}\). "
         rf"Write it as \(y = mx+p\).")
    s = (rf"\(f^{{\prime}}(x) = {_poly_tex(sp.diff(f, X))}\), so the slope is \(m = f^{{\prime}}({a0}) = {tex(m)}\), and the "
         rf"point is \(\left({a0},\,{tex(y0)}\right)\). "
         + (chain(r"y", rf"{_coef(m)}\left({P5._lin(1, -a0)}\right)" + rf"{'+' if y0 >= 0 else '-'}{tex(abs(y0))}",
                  tex(tangent)) if a0 else rf"\(y = {tex(tangent)}\)") + '.')       # at a = 0 the line is already y = mx + p
    record('m67_fr3_tangent', fn=key(f), a=a0)
    return practice(q, s, "y = f′(a)(x − a) + f(a).", 1, key(tangent), atype='expression', fmt='e.g. y = 4x − 3',
                    answer_slips=_slips((key(sp.expand(m * (X - a0))) if y0 != 0 else None, 'k67.tangent_point_forgotten')))


@practice_kind('K208')
def fr3_extremum(tier):
    if tier == D_:
        # a quartic: three stationary points, the two minima at the same height
        a, c = random.choice((1, 2)), random.randint(-6, 12)
        f = X ** 4 - 2 * a * a * X ** 2 + c
        value = c - a ** 4
        q = rf"Find the local minimum value of \(f(x) = {_poly_tex(f)}\)."
        s = (rf"\(f^{{\prime}}(x) = 4x^3-{4 * a * a}x = 4x(x-{a})(x+{a})\) is 0 at \(x = -{a}\), \(0\) and \({a}\), with signs "
             rf"\(-\), \(+\), \(-\), \(+\): local minima at \(x = \pm {a}\) and a local maximum at \(x = 0\). The local minimum value "
             rf"is \(f({a}) = f(-{a}) = {value}\).")
        record('m67_fr3_extremum', form='quartic', want='minimum', a=a, c=c, derived=('a',))
        return practice(q, s, "Solve f′(x) = 0, decide the nature with the signs of f′, then work out f there.", 1, str(value),
                        atype='number', answer_slips=_slips((str(c), 'k67.extremum_max_min'), (str(a), 'k67.extremum_x_not_value')))
    while True:
        lead = 1 if tier == F_ else random.choice((1, -1))
        f, r, s_, _c = _cubic_rs(lead)
        want = random.choice(('maximum', 'minimum'))
        x_max, x_min = (r, s_) if lead > 0 else (s_, r)
        xw, xo = (x_max, x_min) if want == 'maximum' else (x_min, x_max)
        value, other = f.subs(X, xw), f.subs(X, xo)
        if abs(value) <= 150 and value != xw:
            break
    signs = r"\(+\), \(-\), \(+\)" if lead > 0 else r"\(-\), \(+\), \(-\)"
    q = rf"Find the local {want} value of \(f(x) = {_poly_tex(f)}\)."
    s = (rf"\(f^{{\prime}}(x) = {_poly_tex(sp.diff(f, X))} = {3 * lead}{P5._fac(r)}{P5._fac(s_)}\) is 0 at \(x = {r}\) and "
         rf"\(x = {s_}\), with signs {signs}: a local maximum at \(x = {x_max}\) and a local minimum at \(x = {x_min}\). "
         rf"The local {want} value is \(f({xw}) = {value}\).")
    record('m67_fr3_extremum', want=want, **_coeffs(f))
    return practice(q, s, "Solve f′(x) = 0, decide the nature with the signs of f′, then work out f there.", 1, str(value),
                    atype='number', answer_slips=_slips((str(xw), 'k67.extremum_x_not_value'),
                                                        (str(other), 'k67.extremum_max_min')))


# =====================================================================================================================
# 3p_exponential_function
# =====================================================================================================================

_GROW = (F('1.05'), F('1.2'), F('1.5'), F(2), F(3), F('1.08'))
_DECAY = (F('0.5'), F('0.8'), F('0.9'), F('0.95'), F('0.75'), F('0.6'))


def _pow_tex(C, A, neg=False):
    head = '' if C == 1 else rf"{_dec(C)}\times "
    return rf"\(y = {head}{_dec(A)}^{{{'-' if neg else ''}x}}\)"


def _e_tex(K, a):
    head = '' if K == 1 else _dec(K)
    return rf"\(y = {head}e^{{{_dec(a)}x}}\)"


@mcq_kind('K212')
def ex3_growth_decay(tier):
    ask = random.choice(('growth', 'decay'))
    same, other = (_GROW, _DECAY) if ask == 'growth' else (_DECAY, _GROW)
    plain_c = (2, 3, 5, 10, 20, 50)
    trap_c = (F('0.2'), F('0.5'), F('0.8')) if ask == 'decay' else (F(200), F(500), F(1000))
    notes = {}
    if tier == F_:
        right = _pow_tex(F(random.choice(plain_c)), random.choice(same))
        for A in random.sample(other, 2):
            notes[_pow_tex(F(random.choice(plain_c)), A)] = 'k67.growth_decay_base'
        notes[_pow_tex(random.choice(trap_c), random.choice(other))] = 'k67.growth_decay_coefficient'
    else:
        a_same = F(random.choice(('0.2', '0.3', '0.05', '0.5'))) * (1 if ask == 'growth' else -1)
        if random.random() < 0.5:
            right = _e_tex(F(random.choice(plain_c)), a_same)
        else:
            right = _pow_tex(F(random.choice(plain_c)), random.choice(other), neg=True)
        notes[_e_tex(F(random.choice(plain_c)), -a_same)] = 'k67.growth_decay_base'
        notes[_pow_tex(F(random.choice(plain_c)), random.choice(same), neg=True)] = 'k67.growth_negative_exponent'
        notes[_pow_tex(random.choice(trap_c), random.choice(other))] = 'k67.growth_decay_coefficient'
    if len(set(notes) | {right}) < 4:
        return ex3_growth_decay(tier)
    o, letter = _shuffled(right, notes)
    q = f"Which of these models shows exponential {ask}?"
    s = (rf"Look at the factor for each step of 1 in \(x\): \(A\) in \(y = C\times A^{{x}}\), \(\dfrac{{1}}{{A}}\) when the "
         rf"exponent is \(-x\), and \(e^{{a}}\) in \(y = Ke^{{ax}}\). It is {'above' if ask == 'growth' else 'below'} 1 "
         rf"only for {right}; the number in front only sets the start value. Answer: <strong>{letter}</strong>")
    record('m67_ex3_growth_decay', ask=ask)
    return q, s, 'Growth: the factor per step is above 1. Decay: it is between 0 and 1.', 1, o, letter


@practice_kind('K216')
def ex3_gradient(tier):
    while True:
        K = F(random.choice((2, 3, 5, 10, -2, 4)))
        a = F(random.choice(('0.5', '2', '-1', '0.2', '3', '-0.5', '1.5')))
        b = F(0) if tier == F_ else F(random.choice((1, -2, 3, -1)))
        x0 = F(random.choice(('1', '2', '-1', '3', '0.5', '4')))
        grad = float(K * a) * math.exp(float(a * x0 + b))
        if 0.05 < abs(grad) < 5000:
            break
    inner = rf"{_dec(a)}x" if b == 0 else rf"{_dec(a)}x{'+' if b > 0 else '-'}{_dec(abs(b))}"
    inner = inner.replace('1x', 'x') if a in (1, -1) else inner
    f_tex = rf"{_dec(K)}e^{{{inner}}}"
    k_, text = _gdc(grad)
    aK = a * K
    aK_tex = '' if aK == 1 else ('-' if aK == -1 else _dec(aK))
    q = rf"Find the gradient of the graph of \(f(x) = {f_tex}\) at \(x = {_dec(x0)}\), to 3 significant figures."
    s = (rf"\(f^{{\prime}}(x) = {_dec(a)}\times {_dec(K)}e^{{{inner}}} = {aK_tex}e^{{{inner}}}\), so "
         rf"\(f^{{\prime}}({_dec(x0)}) = {aK_tex}e^{{{_dec(a * x0 + b)}}}\approx {text}\).")
    record('m67_ex3_gradient', K=_dec(K), a=_dec(a), b=_dec(b), x=_dec(x0))
    value = float(K) * math.exp(float(a * x0 + b))
    return practice(q, s, "(K·e^(ax + b))′ = aK·e^(ax + b): work it out at the point.", 1, k_, atype='rounded',
                    fmt='e.g. 14.8', answer_slips=_slips((_gdc(value)[0] if a != 1 else None, 'k67.chain_forgot_inner')))


def _crossings(n):
    """The two positive solutions of eˣ = xⁿ (x = n ln x), by bisection."""
    h = lambda x: x - n * math.log(x)                 # noqa: E731
    out = []
    for lo, hi in ((1.0, float(n)), (float(n), 60.0)):
        for _ in range(200):
            mid = (lo + hi) / 2
            if (h(lo) > 0) == (h(mid) > 0):
                lo = mid
            else:
                hi = mid
        out.append((lo + hi) / 2)
    return out


@mcq_kind('K219')
def ex3_compare_growth(tier):
    n = random.choice((3, 4, 5))
    x1, x2 = (sig3(v) for v in _crossings(n))
    E, P = r"e^{x}", rf"x^{{{n}}}"
    right = rf"\({E} > {P}\) for \(x > {x2}\)"
    notes = {rf"\({P} > {E}\) for \(x > {x2}\)": 'k67.power_beats_exp',
             rf"\({E} > {P}\) for \({x1}{LT} x{LT} {x2}\)": 'k67.between_crossings',
             rf"\({P} > {E}\) for all \(x > {x1}\)": 'k67.power_beats_exp'}
    o, letter = _shuffled(right, notes)
    q = (rf"The GDC shows that, for \(x > 0\), the graphs of \(y = {E}\) and \(y = {P}\) meet at \(x\approx {x1}\) and "
         rf"\(x\approx {x2}\). Which statement is right?")
    s = (rf"Between the two meeting points \({P}\) is above \({E}\); after \(x\approx {x2}\) the exponential is above for "
         rf"good: \(e^{{x}}\) grows faster than any power of \(x\) in the long run. Answer: <strong>{letter}</strong>")
    record('m67_ex3_compare', n=n, x1=x1, x2=x2)
    return q, s, 'Test one value of x between the two meeting points, and one beyond the second.', 1, o, letter


# =====================================================================================================================
# 3p_natural_logarithm
# =====================================================================================================================

@mcq_kind('K221')
def ln3_domain_sign(tier):
    a = 0 if tier == F_ else random.choice((1, 2, 3, -1, -2))
    want = random.choice(('negative', 'positive'))
    b = a + 1
    fn = r"\ln x" if a == 0 else rf"\ln({P5._lin(1, -a)})"
    if want == 'negative':
        right = rf"\({a}{LT} x{LT} {b}\)"
        notes = {rf"\(x{LT} {b}\)": 'k67.ln_domain_forgotten', rf"\(x{LT} {a}\)": 'k67.ln_negative_input',
                 rf"\(x > {b}\)": 'k67.ln_sign_reversed'}
        why = rf"\(0{LT} {'x' if a == 0 else P5._lin(1, -a)}{LT} 1\)"
    else:
        right = rf"\(x > {b}\)"
        notes = {rf"\(x > {a}\)": 'k67.ln_whole_domain', rf"\(x\geq {b}\)": 'k67.ln_one_zero',
                 rf"\({a}{LT} x{LT} {b}\)": 'k67.ln_sign_reversed'}
        why = rf"\({'x' if a == 0 else P5._lin(1, -a)} > 1\)"
    o, letter = _shuffled(right, notes)
    q = rf"For which values of \(x\) is \({fn}\) {want}?"
    that = '' if a == 0 else f", that is {right}"
    s = (rf"ln is defined only for a positive number, and \(\ln u\) is negative for \(0{LT} u{LT} 1\), 0 at \(u = 1\) and "
         rf"positive for \(u > 1\). So \({fn}\) is {want} when {why}{that}. Answer: <strong>{letter}</strong>")
    record('m67_ln3_sign', a=a, want=want)
    return q, s, 'ln u < 0 for 0 < u < 1, ln 1 = 0, and ln u > 0 for u > 1.', 1, o, letter


@practice_kind('K225')
def ln3_tangent(tier):
    k = random.choice((1, 2, 3, 4, -2, 5))
    a_val = random.choice((sp.Integer(1), sp.E)) if tier == I_ else random.choice((sp.Integer(2), sp.Integer(3), sp.E ** 2,
                                                                                  sp.Integer(4)))
    m = sp.Integer(k) / a_val
    y0 = k * sp.log(a_val)
    tangent = sp.expand(m * (X - a_val) + y0, log=False)
    k_tex = '' if k == 1 else ('-' if k == -1 else str(k))
    a_tex = tex(a_val)
    q = (rf"Find the equation of the tangent to the graph of \(f(x) = {k_tex}\ln x\) at \(x = {a_tex}\). Give exact "
         rf"values.")
    s = (rf"\(f^{{\prime}}(x) = \dfrac{{{k}}}{{x}}\), so the slope is \(f^{{\prime}}({a_tex}) = {tex(m)}\), and the point is "
         rf"\(\left({a_tex},\,{_tex(y0)}\right)\). So \(y = {tex(m)}\left(x-{a_tex}\right)+{_tex(y0)}\)"
         rf", that is \(y = {_tex(tangent)}\).").replace('+-', '-').replace(r'+0\)', r'\)')
    record('m67_ln3_tangent', k=k, a=key(a_val))
    return practice(q, s, "y = f′(a)(x − a) + f(a), with (k ln x)′ = k/x.", 1, key(tangent), atype='expression',
                    fmt='e.g. y = 3x/2 − 3 + 3ln(2)',
                    answer_slips=_slips((key(sp.expand(m * (X - a_val))) if y0 != 0 else None,
                                         'k67.tangent_point_forgotten')))


@practice_kind('K226')
def ln3_convert(tier):
    C = random.choice((50, 120, 200, 500, 1000))
    if tier == I_:
        A, k = F(random.choice(('1.05', '1.08', '1.12', '1.2', '1.5', '2', '3'))), 1
    elif random.random() < 0.5:
        A, k = F(random.choice(('0.8', '0.9', '0.95', '0.75', '0.6'))), 1
    else:
        A, k = F(random.choice(('1.05', '1.1', '1.2', '0.9', '0.8'))), random.choice((2, 3))
    a = k * math.log(float(A))
    k_, text = _gdc(a)
    expo = 'x' if k == 1 else f'{k}x'
    q = (rf"Write \(y = {C}\times {_dec(A)}^{{{expo}}}\) in the form \(y = {C}e^{{ax}}\). Find \(a\), to 3 significant "
         rf"figures.")
    s = (rf"\({_dec(A)} = e^{{\ln {_dec(A)}}}\), so \({_dec(A)}^{{{expo}}} = e^{{{'' if k == 1 else k}x\ln {_dec(A)}}}\) and "
         rf"\(a = {'' if k == 1 else str(k)}\ln {_dec(A)}\approx {text}\)" + (" (negative: a decay)." if a < 0 else "."))
    record('m67_ln3_convert', C=C, A=_dec(A), k=k)
    slips = [(_gdc(float(k * (A - 1)))[0], 'k67.convert_a_minus_one'),
             (_gdc(math.log(float(A)))[0] if k != 1 else None, 'k67.convert_power_forgotten')]
    return practice(q, s, "A = e^(ln A), so A^x = e^(x ln A).", 1, k_, atype='rounded', fmt='e.g. 0.182',
                    answer_slips=_slips(*slips))


# =====================================================================================================================
# 3p_exp_log_models
# =====================================================================================================================

def _num_txt(v):
    """A number as text: a decimal when it ends, else a fraction 1/3."""
    v = F(v)
    d = v.denominator
    for p_ in (2, 5):
        while d % p_ == 0:
            d //= p_
    return _dec(v) if d == 1 else f'{v.numerator}/{v.denominator}'


def _shift_text(b):
    return f"A shift of {_dec(abs(b))} to the {'left' if b > 0 else 'right'}"


def _vshift_text(v):
    return f"A shift of {_dec(abs(v))} {'upwards' if v > 0 else 'downwards'}"


def _param_tex(base, k, a, b):
    """k·e^(a(x + b)) or k·ln(a(x + b)) with one of k, a, b changed, written simply."""
    if a != 1:
        inner = ('-x' if a == -1 else f'{_dec(a)}x')
    else:
        inner = P5._lin(1, int(b)) if b == int(b) else f'x{"+" if b > 0 else "-"}{_dec(abs(b))}'
    k_tex = '' if k == 1 else ('-' if k == -1 else _dec(k))
    if base == 'exp':
        return rf"y = {k_tex}e^{{{inner}}}"
    return rf"y = {k_tex}\ln x" if inner == 'x' else rf"y = {k_tex}\ln({inner})"


@mcq_kind('K229')
def em3_parameters(tier):
    base = random.choice(('exp', 'ln'))
    k, a, b = F(1), F(1), F(0)
    which = random.choice({F_: ('k', 'b'), I_: ('b', 'reflect_k'), D_: ('a', 'reflect_a')}[tier])
    if which == 'k':
        k = F(random.choice((2, 3, 4, 5)))
        right = f"A vertical stretch by {_dec(k)}"
        notes = {f"A horizontal stretch by {_dec(k)}": 'k67.stretch_axis', _vshift_text(k): 'k67.stretch_as_shift',
                 f"A horizontal stretch by {_num_txt(1 / k)}": 'k67.stretch_axis'}
    elif which == 'b':
        b = F(random.choice((1, 2, 3, 4, -1, -2, -3)))
        right = _shift_text(b)
        notes = {_shift_text(-b): 'k67.shift_direction', _vshift_text(b): 'k67.shift_axis',
                 _vshift_text(-b): 'k67.shift_axis'}
    elif which == 'reflect_k':
        k = F(-1)
        right = "A reflection in the x-axis"
        notes = {"A reflection in the y-axis": 'k67.reflection_axis', _vshift_text(F(-1)): 'k67.reflection_as_shift'}
    elif which == 'a':
        a = F(random.choice(('2', '4', '0.5', '0.25', '5')))
        right = f"A horizontal stretch by {_dec(1 / a)}"
        notes = {f"A horizontal stretch by {_dec(a)}": 'k67.stretch_factor_inverse',
                 f"A vertical stretch by {_dec(a)}": 'k67.stretch_axis', _shift_text(a): 'k67.stretch_as_shift'}
    else:
        a = F(-1)
        right = "A reflection in the y-axis"
        notes = {"A reflection in the x-axis": 'k67.reflection_axis', _shift_text(F(-1)): 'k67.reflection_as_shift'}
    o, letter = _shuffled(right, notes)
    g = r"y = e^{x}" if base == 'exp' else r"y = \ln x"
    q = rf"How is the graph of \({_param_tex(base, k, a, b)}\) obtained from the graph of \({g}\)?"
    why = {'k': rf"the factor \({_dec(k)}\) in front multiplies every \(y\)-value: a vertical stretch by \({_dec(k)}\)",
           'b': rf"\(x\) is replaced by \(x{'+' if b > 0 else '-'}{_dec(abs(b))}\): the graph moves \({_dec(abs(b))}\) to the "
                rf"{'left' if b > 0 else 'right'}",
           'reflect_k': r"the minus in front changes the sign of every \(y\)-value: a reflection in the \(x\)-axis",
           'a': rf"\(x\) is multiplied by \({_dec(a)}\): a horizontal stretch by \(\dfrac{{1}}{{{_dec(a)}}} = {_dec(1 / a)}\)",
           'reflect_a': r"\(x\) is replaced by \(-x\): a reflection in the \(y\)-axis"}[which]
    s = f"Here {why}. Answer: <strong>{letter}</strong>"
    record('m67_em3_params', base=base, k=_dec(k), a=_dec(a), b=_dec(b))
    return q, s, 'k in front: vertical. a and b inside: horizontal (stretch by 1/a, shift b to the left).', 1, o, letter


@practice_kind('K231')
def em3_growth_factor(tier):
    K = random.choice((500, 1200, 2500, 4000, 800))
    a = F(random.choice(('0.02', '0.035', '0.05', '0.08', '-0.04', '-0.1', '0.12', '-0.06')))
    want = 'percent' if tier == I_ else random.choice(('factor_n', 'percent_n'))
    n = 1 if want == 'percent' else random.choice((5, 10, 20))
    factor = math.exp(float(a) * n)
    model = rf"P(t) = {K}e^{{{_dec(a)}t}}"
    if want == 'factor_n':
        value = factor
        q = (rf"A population is \({model}\) after \(t\) years. By what factor is it multiplied every {n} years? Give the "
             rf"factor to 3 significant figures.")
        s = (rf"\(P(t+{n}) = {K}e^{{{_dec(a)}(t+{n})}} = P(t)\times e^{{{_dec(a * n)}}}\): the factor is "
             rf"\(e^{{{_dec(a * n)}}}\approx {sig3(value)}\).")
        slip = (_gdc(math.exp(float(a)))[0], 'k67.factor_one_period')
    else:
        value = (factor - 1) * 100
        span = 'each year' if n == 1 else f'every {n} years'
        q = (rf"A population is \({model}\) after \(t\) years. By what percentage does it change {span}? Give a negative "
             rf"answer for a decrease, to 3 significant figures.")
        s = (rf"{'Each year' if n == 1 else f'Every {n} years'} multiplies \(P\) by \(e^{{{_dec(a * n)}}}\approx "
             rf"{factor:.4f}\): a change of \(\left(e^{{{_dec(a * n)}}}-1\right)\times 100\approx {sig3(value)}\) %.")
        slip = ((_gdc(float(a) * 100)[0], 'k67.rate_as_factor') if n == 1 else
                (_gdc(n * (math.exp(float(a)) - 1) * 100)[0], 'k67.percent_added'))
    k_, _ = _gdc(value)
    record('m67_em3_factor', K=K, a=_dec(a), want=want, n=n)
    return practice(q, s, "Over n units of time, K·e^(at) is multiplied by e^(an).", 1, k_, atype='rounded',
                    fmt='e.g. 1.49', answer_slips=_slips(slip))


def _model_opt(C_tex, m, var='t'):
    return rf"\(y = {C_tex}\times e^{{{_dec(m)}{var}}}\)"


@mcq_kind('K235')
def em3_log_scale(tier):
    m = F(random.choice(('0.2', '0.3', '0.5', '-0.2', '0.15', '0.4', '-0.3')))
    p = F(random.choice(('1.5', '2', '2.5', '3', '0.8', '1.2')))
    if tier == I_:
        given = rf"lie close to the straight line \(\ln y = {_dec(m)}t+{_dec(p)}\)"
        rec = {'m': _dec(m), 'p': _dec(p)}
        how = ''
    else:
        t1, t2 = 0, random.choice((2, 4, 5, 10))
        l1, l2 = p, p + m * t2
        given = (rf"lie close to a straight line through \(({t1},\,{_dec(l1)})\) and \(({t2},\,{_dec(l2)})\)")
        rec = {'t1': t1, 'l1': _dec(l1), 't2': t2, 'l2': _dec(l2)}
        how = (rf"The slope is \(\dfrac{{{_dec(l2)}-{_dec(l1)}}}{{{t2}}} = {_dec(m)}\) and the line crosses the vertical "
               rf"axis at \({_dec(p)}\), so \(\ln y = {_dec(m)}t+{_dec(p)}\). ").replace('+-', '-')
    right = _model_opt(rf"e^{{{_dec(p)}}}", m)
    notes = {rf"\(y = {_dec(m)}t+{_dec(p)}\)".replace('+-', '-'): 'k67.log_scale_linear',
             _model_opt(_dec(p), m): 'k67.log_intercept_not_exp',
             _model_opt(rf"e^{{{_dec(m)}}}", p): 'k67.log_slope_intercept_swapped'}
    o, letter = _shuffled(right, notes)
    q = (rf"For a set of data \((t,\,y)\), the points \((t,\,\ln y)\) {given}. Which model fits the data?").replace('+-', '-')
    s = (rf"{how}Then \(y = e^{{{_dec(m)}t+{_dec(p)}}} = e^{{{_dec(p)}}}\times e^{{{_dec(m)}t}}\): a straight line for "
         rf"\(\ln y\) means exponential growth or decay for \(y\). Answer: <strong>{letter}</strong>").replace('+-', '-')
    record('m67_em3_log_scale', **rec)
    return q, s, 'ln y = mt + p gives y = e^(mt + p) = e^p · e^(mt).', 1, o, letter


_CHANGE = ('It increases faster and faster', 'It increases more and more slowly', 'It decreases faster and faster',
           'It decreases more and more slowly')


@mcq_kind('K236')
def em3_change_rate(tier):
    form = random.choice(('exp_growth', 'exp_decay', 'limited', 'logistic', 'logistic'))
    a = F(random.choice(('0.2', '0.3', '0.5', '0.8', '0.1')))
    if form == 'exp_growth':
        K = random.choice((50, 200, 1000))
        model, right = rf"N(t) = {K}e^{{{_dec(a)}t}}", _CHANGE[0]
        rec = {'K': K, 'a': _dec(a)}
        why = r"\(N^{\prime}(t)\) is positive and grows: the graph gets steeper and steeper, bending up"
    elif form == 'exp_decay':
        K = random.choice((80, 200, 500))
        model, right = rf"N(t) = {K}e^{{-{_dec(a)}t}}", _CHANGE[3]
        rec = {'K': K, 'a': _dec(-a)}
        why = r"\(N^{\prime}(t)\) is negative and gets closer to 0: the graph goes down and flattens out"
    elif form == 'limited':
        L = random.choice((100, 500, 80))
        C = random.choice([v for v in (40, 60, 70, 300, 400) if v < L])
        model, right = rf"N(t) = {L}-{C}e^{{-{_dec(a)}t}}", _CHANGE[1]
        rec = {'L': L, 'C': C, 'a': _dec(a)}
        why = rf"\(N^{{\prime}}(t)\) is positive and gets closer to 0: the graph rises and levels off at {L}"
    else:
        L = random.choice((500, 1000, 2000))
        c = random.choice((9, 19, 24, 49, 4))
        t_star = sig3(math.log(c) / float(a))
        model = rf"N(t) = \dfrac{{{L}}}{{1+{c}e^{{-{_dec(a)}t}}}}"
        right = f"It increases faster and faster until t ≈ {t_star}, then more and more slowly"
        notes = {"It increases faster and faster for all t ≥ 0": 'k67.logistic_switch',
                 "It increases more and more slowly for all t ≥ 0": 'k67.logistic_switch',
                 f"It increases more and more slowly until t ≈ {t_star}, then faster and faster": 'k67.change_speed'}
        rec = {'L': L, 'c': c, 'a': _dec(a), 'ts': t_star}
        why = (rf"it grows almost exponentially at first, then more and more slowly as it nears {L}; the change is "
               rf"fastest at \(t = \dfrac{{\ln {c}}}{{{_dec(a)}}}\approx {t_star}\), where \(N = {L // 2}\)")
    if form != 'logistic':
        up = right.split()[1] == 'increases'
        notes = {}
        for t in _CHANGE:
            if t == right:
                continue
            notes[t] = 'k67.change_speed' if (t.split()[1] == 'increases') == up else 'k67.change_direction'
        o, letter = _fixed_options(list(_CHANGE), right, notes)
    else:
        o, letter = _shuffled(right, notes)
    q = rf"A quantity is \({model}\) at time \(t\geq 0\). Which statement describes how it changes?"
    s = f"Here {why}. Answer: <strong>{letter}</strong>"
    record('m67_em3_change', form=form, **rec, derived=('ts',) if form == 'logistic' else ())
    return q, s, 'Up or down: the sign of N′. Faster or slower: is the graph getting steeper or flatter?', 1, o, letter


# =====================================================================================================================
# 3p_area_approximation
# =====================================================================================================================

_OU_FUNCS = {                                  # intervals of length 6, so that n × h = 6 with whole n and h
    'sq1': (X ** 2 + 1, 0, 6, True), 'cube': (X ** 3, 0, 6, True), 'sq2x': (X ** 2 + 2 * X, 0, 6, True),
    'forty_minus': (40 - X ** 2, 0, 6, False), 'recip': (12 / X, 1, 7, False), 'fifty_minus': (50 - X ** 2, 0, 6, False),
}
_OU = ('Too small; with a smaller h it gets closer to the area', 'Too big; with a smaller h it gets closer to the area',
       'Too small; with a smaller h it gets further from the area', 'Too big; with a smaller h it gets further from the area')


@mcq_kind('K240')
def aa_over_under(tier):
    name = random.choice(tuple(_OU_FUNCS))
    f, a, b, up = _OU_FUNCS[name]
    rule = 'left' if tier == F_ else 'right'
    n = random.choice((2, 3, 6))
    h = F(b - a, n)
    big = (not up) if rule == 'left' else up
    right = _OU[1] if big else _OU[0]
    notes = {t: ('k67.narrower_strips' if t.startswith('Too big' if big else 'Too small') else 'k67.rect_side')
             for t in _OU if t != right}
    o, letter = _fixed_options(list(_OU), right, notes)
    q = (rf"The area under the graph of \(f(x) = {tex(f)}\) from \(x = {a}\) to \(x = {b}\) is estimated with "
         rf"{rule} rectangles of width \(h = {_num_tex(h)}\). Is the estimate too big or too small, and what happens when "
         rf"\(h\) is made smaller?")
    s = (f"\\(f\\) is {'increasing' if up else 'decreasing'} on \\([{a},\\,{b}]\\), so each {rule} rectangle is "
         f"{'above' if big else 'below'} the curve: the estimate is too {'big' if big else 'small'}. Narrower strips "
         f"follow the curve more closely, so a smaller \\(h\\) brings the estimate closer to the area. "
         f"Answer: <strong>{letter}</strong>")
    record('m67_aa_over_under', fn=key(f), a=a, b=b, rule=rule, n=n, derived=('n',))
    return q, s, 'Increasing f: left rectangles are below the curve, right ones above (the other way round when f decreases).', \
        1, o, letter


_TABLE_CONTEXTS = (
    ('Water flows into a tank. The rate of flow \\(r\\), in litres per minute, is measured every {h} minutes.',
     '\\(t\\) (min)', '\\(r\\) (L/min)', 'the volume of water that flows in', 'litres'),
    ('A power station is switched on. Its power \\(P\\), in megawatts, is measured every {h} hours.',
     '\\(t\\) (h)', '\\(P\\) (MW)', 'the energy it produces, in MWh,', 'MWh'),
    ('Rain falls on a field. The rate of rainfall \\(r\\), in mm per hour, is measured every {h} hours.',
     '\\(t\\) (h)', '\\(r\\) (mm/h)', 'the total rainfall', 'mm'),
)


@practice_kind('K242')
def aa_table(tier):
    intro, t_head, r_head, what, unit = random.choice(_TABLE_CONTEXTS)
    h = random.choice((2, 5, 10)) if tier == I_ else random.choice((2, 4, 5))
    n = random.choice((4, 5, 6))
    vs = [random.randint(2, 8)]
    for _ in range(n):
        vs.append(max(0, vs[-1] + random.randint(-2, 6)))
    rule = 'left' if tier == I_ else 'trapezium'
    times = [i * h for i in range(n + 1)]
    table = table_html([(t_head,) + tuple(times), (r_head,) + tuple(vs)])
    if rule == 'left':
        value = F(h * sum(vs[:-1]))
        how = 'left rectangles'
        s = (rf"Each strip is {h} wide and as high as the value at its start, so the last value is not used: "
             + chain(rf"{h}\times\left({' + '.join(str(v) for v in vs[:-1])}\right)", str(value)) + f" {unit}.")
        slips = [(_num_key(F(h * sum(vs))), 'k67.left_last_included'), (_num_key(F(sum(vs[:-1]))), 'k67.strip_width_forgotten')]
    else:
        value = F(h, 2) * (vs[0] + 2 * sum(vs[1:-1]) + vs[-1])
        how = 'the trapezium rule'
        s = (rf"With strips of width {h}: "
             + chain(rf"\dfrac{{{h}}}{{2}}\left({vs[0]}+2\times({' + '.join(str(v) for v in vs[1:-1])})+{vs[-1]}\right)",
                     _num_tex(value)) + f" {unit}.")
        slips = [(_num_key(F(h * sum(vs))), 'k67.trapezium_ends_doubled'),
                 (_num_key(2 * value), 'k67.trapezium_no_half')]
    q = f"{intro.format(h=h)} Estimate {what} over the first {n * h} {t_head.rsplit('(', 1)[1].rstrip(')')}, with {how}.{table}"
    record('m67_aa_table', h=h, vs=','.join(map(str, vs)), rule=rule)
    hint = ("The total is the area under the rate graph: width × heights." if rule == 'left' else
            "The total is the area under the rate graph: h/2 × (first + 2 × the inner values + last).")
    return practice(q, s, hint, 1, _num_key(value), atype='fraction', answer_slips=_slips(*slips))


# =====================================================================================================================
# 3p_integration
# =====================================================================================================================

@practice_kind('K247')
def in3_primitive_point(tier):
    while True:
        if tier == I_:
            f = (random.choice((3, 6, -3, 2)) * X ** 2 + random.choice((2, 4, -2, -6)) * X + random.choice((1, -5, 3, 4)))
            x0 = random.choice((1, 2, -1))
            form, f_tex = 'poly', None
        elif random.random() < 0.5:
            a = random.choice((2, 3, -2))
            k = a * random.choice((1, 2, 3))
            f, x0, form = k * sp.exp(a * X), 0, 'exp'
            f_tex = rf"{k}e^{{{P5._lin(a, 0)}}}"
        else:
            a, x0 = random.choice(((2, 0), (2, -1), (2, 1), (3, 0), (3, 1), (2, -2), (3, -1)))
            b = 1 - a * x0                                  # a·x0 + b = 1: ln 1 = 0 at the point
            k = a * random.choice((1, 2, 3))
            f, form = k / (a * X + b), 'recip'
            f_tex = rf"\dfrac{{{k}}}{{{tex(a * X + b)}}}"
        G = sp.integrate(f.subs(X, T_), T_).subs(T_, X)
        g0 = G.subs(X, x0)
        y0 = random.choice([v for v in range(-6, 9) if v != g0 and v != 0])
        if g0.is_rational:
            break
    f_tex = f_tex or tex(f)
    C = y0 - g0
    Fx = sp.expand(G + C)
    q = rf"Find the primitive \(F\) of \(f(x) = {f_tex}\) whose graph passes through the point \(({x0},\,{y0})\)."
    s = (rf"The primitives are \(F(x) = {_tex(G)}+C\). \(F({x0}) = {y0}\) gives \({tex(g0)}+C = {y0}\), so \(C = {tex(C)}\) "
         rf"and \(F(x) = {_tex(Fx)}\).").replace('+-', '-')
    record('m67_in3_prim_point', form=form, fn=key(f), x0=x0, y0=y0)
    return practice(q, s, "Write the primitives with + C, then put in the point to find C.", 1, key(Fx), atype='expression',
                    fmt='e.g. x³ − 2x + 5',
                    answer_slips=_slips((key(G), 'k67.primitive_no_constant'),
                                        (key(sp.expand(G + y0)) if g0 != 0 else None, 'k67.primitive_point_value')))


@practice_kind('K251')
def in3_area_between(tier):
    while True:
        r1 = random.randint(-3, 2)
        r2 = r1 + random.choice((2, 3, 4))
        a = random.choice((1, 1, 2))
        m, c = random.randint(-2, 3), random.randint(-3, 4)
        g = m * X + c
        parab_top = random.choice((True, False))
        f = sp.expand(g - a * (X - r1) * (X - r2)) if parab_top else sp.expand(g + a * (X - r1) * (X - r2))
        if sp.Poly(f, X).degree() == 2:
            break
    area = F(a * (r2 - r1) ** 3, 6)
    top, bottom = (f, g) if parab_top else (g, f)
    diff = sp.expand(top - bottom)
    q = rf"Find the area of the region enclosed by the parabola \(y = {tex(f)}\) and the line \(y = {tex(g)}\)."
    s = (rf"They meet where \({tex(f)} = {tex(g)}\), that is \({tex(sp.expand(f - g))} = 0\): at \(x = {r1}\) and "
         rf"\(x = {r2}\). Between them the {'parabola' if parab_top else 'line'} is on top, so the area is "
         rf"\(\displaystyle\int_{{{r1}}}^{{{r2}}}\left({tex(diff)}\right)dx = {_num_tex(area)}\).")
    record('m67_in3_between', fn=key(f), gn=key(g))
    wrong_ends = _F(sp.integrate(diff, (X, 0, r2))) if r1 < 0 < r2 else None
    return practice(q, s, "Solve f(x) = g(x) for the ends, then integrate top minus bottom.", 1, _num_key(area),
                    atype='fraction', answer_slips=_slips((_num_key(-area), 'k67.area_between_order'),
                                                          (_num_key(wrong_ends) if wrong_ends not in (None, area) else None,
                                                           'k67.area_wrong_ends')))


def _int_opt(lo, hi, body):
    return rf"\(\displaystyle\int_{{{lo}}}^{{{hi}}}{body}\,dx\)"


ABS_F, F_X = r"\left|f(x)\right|", r"f(x)"
ABS_FG, FG = r"\left|f(x)-g(x)\right|", r"\left(f(x)-g(x)\right)"


def _num_int(h, lo, hi):
    """The integral of a polynomial or of its absolute value, exactly: split at the real roots inside ]lo, hi[."""
    p, absolute = (h.args[0], True) if isinstance(h, sp.Abs) else (h, False)
    if not absolute:
        return float(sp.integrate(p, (X, lo, hi)))
    cuts = sorted({float(r) for r in sp.Poly(p, X).real_roots() if lo < r < hi})
    edges = [sp.nsimplify(lo)] + [sp.nsimplify(c) for c in cuts] + [sp.nsimplify(hi)]
    return float(sum(abs(sp.integrate(p, (X, a, b))) for a, b in zip(edges, edges[1:])))


@mcq_kind('K252')
def in3_gdc_setup(tier):
    while True:
        if tier == F_:
            c = random.choice((1, 4, 9))
            r = int(math.isqrt(c))
            lo, hi = 0, r + random.choice((1, 2))
            f, g = X ** 2 - c, None
            area = _num_int(sp.Abs(f), lo, hi)
            opts = {_int_opt(lo, hi, ABS_F): area, _int_opt(lo, hi, F_X): _num_int(f, lo, hi),
                    _int_opt(-r, r, ABS_F): _num_int(sp.Abs(f), -r, r), _int_opt(lo, r, F_X): _num_int(f, lo, r)}
            notes = {_int_opt(lo, hi, F_X): 'k67.area_signed', _int_opt(-r, r, ABS_F): 'k67.area_given_ends',
                     _int_opt(lo, r, F_X): 'k67.area_part_missed'}
            right = _int_opt(lo, hi, ABS_F)
            where = rf"the graph of \(f(x) = {tex(f)}\) and the \(x\)-axis, from \(x = {lo}\) to \(x = {hi}\)"
            rec = {'fn': key(f), 'lo': lo, 'hi': hi}
        elif tier == I_:
            x1, x2 = sorted(random.sample(range(-3, 4), 2))
            if x2 - x1 < 2 or not x1 < 0 < x2:
                continue
            f = X ** 2
            g = sp.expand((x1 + x2) * X - x1 * x2)
            h = f - g
            area = _num_int(sp.Abs(h), x1, x2)
            right = _int_opt(x1, x2, ABS_FG)
            notes = {_int_opt(x1, x2, ABS_F): 'k67.area_one_graph', _int_opt(0, x2, ABS_FG): 'k67.area_wrong_ends',
                     _int_opt(x1, x2, FG): 'k67.area_between_order'}
            opts = {right: area, _int_opt(x1, x2, ABS_F): _num_int(sp.Abs(f), x1, x2),
                    _int_opt(0, x2, ABS_FG): _num_int(sp.Abs(h), 0, x2), _int_opt(x1, x2, FG): _num_int(h, x1, x2)}
            where = (rf"the graphs of \(f(x) = {tex(f)}\) and \(g(x) = {tex(g)}\), which meet at \(x = {x1}\) and "
                     rf"\(x = {x2}\)")
            rec = {'fn': key(f), 'gn': key(g)}
        else:
            x1, x2, x3 = sorted(random.sample(range(-3, 4), 3))
            f = sp.expand((X - x1) * (X - x2) * (X - x3))
            k = random.randint(-2, 2)
            f, g = sp.expand(f + k * X), k * X
            h = f - g
            area = _num_int(sp.Abs(h), x1, x3)
            right = _int_opt(x1, x3, ABS_FG)
            notes = {_int_opt(x1, x3, FG): 'k67.area_between_order', _int_opt(x1, x2, ABS_FG): 'k67.area_part_missed',
                     _int_opt(x1, x3, ABS_F): 'k67.area_one_graph'}
            opts = {right: area, _int_opt(x1, x3, FG): _num_int(h, x1, x3), _int_opt(x1, x2, ABS_FG): _num_int(sp.Abs(h), x1, x2),
                    _int_opt(x1, x3, ABS_F): _num_int(sp.Abs(f), x1, x3)}
            where = (rf"the graphs of \(f(x) = {tex(f)}\) and \(g(x) = {tex(g)}\), which meet at \(x = {x1}\), \(x = {x2}\) "
                     rf"and \(x = {x3}\)")
            rec = {'fn': key(f), 'gn': key(g)}
        values = list(opts.values())
        if all(abs(v - w) > 1e-6 for i_, v in enumerate(values) for w in values[i_ + 1:]):
            break
    o, letter = _shuffled(right, notes)
    q = f"Which integral, worked out with the GDC, gives the area of the region between {where}?"
    s = (r"An area counts every part as positive, so integrate the absolute value of the gap between the two boundaries, "
         r"over the whole region from one end to the other: " + right + f". Answer: <strong>{letter}</strong>")
    record('m67_in3_gdc_setup', **rec)
    return q, s, 'Area: the integral of |f(x)| (or |f(x) − g(x)|) between the ends of the region.', 1, o, letter


# =====================================================================================================================
# 3p_integration_applications
# =====================================================================================================================

@practice_kind('K256')
def ia_average_speed(tier):
    if tier == I_:
        if random.random() < 0.5:
            p_, q_ = random.choice((1, 2, 3, 6)), random.randint(1, 8)
            v = p_ * X ** 2 + q_
        else:
            v = random.choice((2, 4, 6)) * X + random.randint(1, 10)
        T = random.choice((2, 3, 4, 6))
        dist = _F(sp.integrate(v, (X, 0, T)))
        avg = dist / T
        s = (rf"\(v\) is positive, so the distance is \(\displaystyle\int_0^{{{T}}}\left({_t(v)}\right)dt = "
             rf"{_num_tex(dist)}\) m, and the average speed is \(\dfrac{{{_num_tex(dist)}}}{{{T}}} = {_num_tex(avg)}\) m/s.")
        ends = (_F(v.subs(X, 0)) + _F(v.subs(X, T))) / 2
        slips = [(_num_key(dist), 'k67.average_not_divided'),
                 (_num_key(ends) if ends != avg else None, 'k67.average_of_ends')]
    else:
        p_ = random.choice((1, 2, 3, 4))
        t0 = random.choice((2, 3, 4))
        T = t0 + random.choice((1, 2, 3))
        v = p_ * t0 - p_ * X
        one, two = _F(sp.integrate(v, (X, 0, t0))), _F(sp.integrate(v, (X, t0, T)))
        dist = one - two
        avg = dist / T
        s = (rf"\(v\) changes sign at \(t = {t0}\): the particle goes forward \({_num_tex(one)}\) m, then back "
             rf"\({_num_tex(-two)}\) m. The distance is \({_num_tex(dist)}\) m, so the average speed is "
             rf"\(\dfrac{{{_num_tex(dist)}}}{{{T}}} = {_num_tex(avg)}\) m/s.")
        slips = [(_num_key((one + two) / T), 'k67.average_velocity_for_speed'), (_num_key(dist), 'k67.average_not_divided')]
    q = (rf"A particle moves along a line with velocity \(v(t) = {_t(v)}\) m/s. Find its average speed from \(t = 0\) to "
         rf"\(t = {T}\) seconds.")
    record('m67_ia_average', fn=key(v), T=T)
    return practice(q, s, "Average speed = distance ÷ time, with the distance the integral of |v|.", 1, _num_key(avg),
                    atype='fraction', answer_slips=_slips(*slips))


_ARC_FUNCS = (
    (X ** 2, r"x^2", 0, (1, 2, 3)), (X ** 2 / 2, r"\dfrac{x^2}{2}", 0, (2, 3, 4)), (X ** 3 / 3, r"\dfrac{x^3}{3}", 0, (1, 2)),
    (sp.exp(X), r"e^{x}", 0, (1, 2)), (sp.log(X), r"\ln x", 1, (3, 4, 5)), (sp.sqrt(X) ** 3, r"x^{1.5}", 0, (2, 4)),
)


@practice_kind('K261')
def ia_arc_gdc(tier):
    f, f_tex, a, his = random.choice(_ARC_FUNCS)
    b = random.choice(his)
    d = sp.diff(f, X)
    L = float(sp.Integral(sp.sqrt(1 + d ** 2), (X, a, b)).evalf(30))
    k_, text = _gdc(L)
    q = (rf"Use \(L = \displaystyle\int_a^b\sqrt{{1+f^{{\prime}}(x)^2}}\,dx\) to find the length of the graph of "
         rf"\(f(x) = {f_tex}\) from \(x = {a}\) to \(x = {b}\), to 3 significant figures.")
    s = (rf"\(f^{{\prime}}(x) = {tex(d)}\), so \(L = \displaystyle\int_{{{a}}}^{{{b}}}\sqrt{{1+\left({tex(d)}\right)^2}}\,dx"
         rf"\approx {text}\) with the GDC.")
    record('m67_ia_arc_gdc', fn=key(f), a=a, b=b)
    no_one = abs(float(f.subs(X, b) - f.subs(X, a)))
    no_sq = float(sp.Integral(sp.sqrt(1 + d), (X, a, b)).evalf(30))
    return practice(q, s, "L = ∫ √(1 + f′(x)²) dx from a to b.", 1, k_, atype='rounded', fmt='e.g. 4.65',
                    answer_slips=_slips((_gdc(no_one)[0], 'k67.arc_one_forgotten'), (_gdc(no_sq)[0], 'k67.arc_not_squared')))
