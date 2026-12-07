"""European School maths S7 5P, algebra: the first-wave kinds (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 2a).

5p_complex_numbers (K1 K3 K5 K6 K7 K10), 5p_complex_roots (K11 K14 K15 K18), 5p_arithmetic_geometric_sequences (K20 K22
K24 K25 K26 K28) and 5p_sums_of_terms (K30 K32 K33 K34 K36 K37). Every computed kind records the numbers its question
shows with ``record('m67_...')``; ``scripts/gcse_verify/solvers_eursc67_algebra.py`` works the answer and every named
slip out again from them.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as F

import sympy as sp

from generators.eursc.maths67_kinds import mcq_kind, practice_kind
from generators.eursc.maths67_kinds_tools import (
    chain,
    D_, F_, I_, NONUNIT, ORDINAL, SPECIAL, angle_key, angle_tex, cx, exp_key, exp_tex, frac_key, frac_tex, key, par,
    reduce_angle, rounded, rounded_key, tex,
)
from generators.eursc.maths_kinds_common import practice, sopts
from generators.shared.verify_hook import record

PI = sp.pi
I = sp.I


def _z(r, t):
    """r(cos tπ + i sin tπ) as an exact a + bi."""
    return sp.expand(r * sp.cos(t * PI) + I * r * sp.sin(t * PI))


def _slips(*pairs):
    """[[value, note], ...] without repeats and without any equal to the key (pairs whose value is None are dropped)."""
    out, seen = [], set()
    for value, note in pairs:
        if value is None or value in seen:
            continue
        seen.add(value)
        out.append([value, note])
    return out


# =====================================================================================================================
# 5p_complex_numbers
# =====================================================================================================================

@practice_kind('K1')
def cplx_arith(tier):
    op = random.choice(('add', 'sub')) if tier == F_ else 'mul'      # the product needs i² = −1: one more step
    while True:
        a, c = random.choice(NONUNIT), random.choice(NONUNIT)
        b, d = random.choice(NONUNIT), random.choice(NONUNIT)
        if op == 'add':
            re_, im, slip = a + c, b + d, None
        elif op == 'sub':
            re_, im, slip = a - c, b - d, ((a - c, b + d), 'k67.cplx_sign')
        else:
            re_, im, slip = a * c - b * d, a * d + b * c, ((a * c + b * d, a * d + b * c), 'k67.cplx_i2')
        if re_ and im and (slip is None or slip[0] != (re_, im)):
            break
    shown = {'add': 'z_1+z_2', 'sub': 'z_1-z_2', 'mul': 'z_1z_2'}[op]
    q = (rf"Let \(z_1 = {cx(a, b)}\) and \(z_2 = {cx(c, d)}\). Calculate \({shown}\). "
         rf"Give your answer in the form \(a+bi\).")
    if op == 'mul':
        s = (rf"Expand the brackets: \(({cx(a, b)})({cx(c, d)}) = {a * c}{b * d:+d}i^2{a * d + b * c:+d}i\). "
             rf"Since \(i^2 = -1\), this is \({cx(re_, im)}\).")
        hint = 'Expand the brackets, then replace i² by −1.'
    else:
        word = 'Add' if op == 'add' else 'Subtract'
        s = (rf"{word} the real parts and the imaginary parts: real part \({a}{'+' if op == 'add' else '-'}{par(c)} = {re_}\), "
             rf"imaginary part \({b}{'+' if op == 'add' else '-'}{par(d)} = {im}\). So \({shown} = {cx(re_, im)}\).")
        hint = f'{word} the real parts, then the imaginary parts.'
    record('m67_cplx_arith', a=a, b=b, c=c, d=d, op=op)
    slips = [[cx(*slip[0]), slip[1]]] if slip else []
    return practice(q, s, hint, 1, f'{cx(re_, im)}|alg', atype='complex', fmt='e.g. 3 − 4i', answer_slips=slips)


_PYTHAGOREAN = ((3, 4), (5, 12), (6, 8), (8, 15), (9, 12), (12, 16))


def _root_text(n):
    """√n simplified: (key text, TeX), a whole number when n is a square."""
    v = sp.sqrt(n)
    return key(v), tex(v)


@practice_kind('K3')
def cplx_modulus(tier):
    if tier == D_:
        # the rules |zⁿ| = |z|ⁿ and |z₁/z₂| = |z₁|/|z₂|, rather than working the number out
        if random.random() < 0.5:
            a, b = random.choice(((1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (1, 1)))
            a, b = a * random.choice((1, -1)), b * random.choice((1, -1))
            n = random.choice((3, 4, 5))
            m2 = a * a + b * b
            value = sp.sqrt(m2) ** n
            q = rf"Find the modulus of \(z = \left({cx(a, b)}\right)^{{{n}}}\). Give the exact value."
            s = (rf"\(|z^n| = |z|^n\). Here \(|{cx(a, b)}| = \sqrt{{{m2}}}\), so the modulus is "
                 rf"\(\left(\sqrt{{{m2}}}\right)^{{{n}}} = {tex(value)}\).")
            record('m67_cplx_modulus', form='power', a=a, b=b, n=n)
            slips = _slips((key(n * sp.sqrt(m2)), 'k67.mod_power_times'))
        else:
            while True:
                a, b = random.choice(NONUNIT), random.choice(NONUNIT)
                c, d = random.choice((1, 2, 3, -1, -2)), random.choice((1, 2, -1, -2, 3))
                if (a * a + b * b) != (c * c + d * d):
                    break
            m1, m2 = a * a + b * b, c * c + d * d
            value = sp.sqrt(sp.Rational(m1, m2))
            q = rf"Find the modulus of \(z = \dfrac{{{cx(a, b)}}}{{{cx(c, d)}}}\). Give the exact value."
            s = (rf"\(\left|\dfrac{{z_1}}{{z_2}}\right| = \dfrac{{|z_1|}}{{|z_2|}} = \dfrac{{\sqrt{{{m1}}}}}{{\sqrt{{{m2}}}}} = "
                 rf"\sqrt{{\dfrac{{{m1}}}{{{m2}}}}} = {tex(value)}\).")
            record('m67_cplx_modulus', form='quotient', a=a, b=b, c=c, d=d)
            slips = _slips((key(sp.sqrt(m1) * sp.sqrt(m2)), 'k67.mod_quotient_times'))
        return practice(q, s, 'Use |zⁿ| = |z|ⁿ and |z₁/z₂| = |z₁|/|z₂|.', 1, key(value), atype='exact_value',
                        fmt='e.g. 5√5', answer_slips=slips)
    while True:
        if tier == F_:
            a, b = random.choice(_PYTHAGOREAN)
            if random.random() < 0.5:
                a, b = b, a
        else:
            g = random.randint(2, 4)                 # a surd to simplify: one more step than a whole modulus
            a, b = g * random.randint(1, 4), g * random.randint(1, 4)
        a, b = a * random.choice((1, -1)), b * random.choice((1, -1))
        n = a * a + b * b
        k, t = _root_text(n)
        whole = math.isqrt(n) ** 2 == n
        if (tier == F_) == whole and (tier == F_ or '*' in k):
            break
    q = rf"Find the modulus of \(z = {cx(a, b)}\). Give the exact value."
    sq = lambda v: f'{v}^2' if v >= 0 else f'({v})^2'          # noqa: E731
    parts = [r'|z|', r'\sqrt{a^2+b^2}', rf'\sqrt{{{sq(a)}+{sq(b)}}}', rf'\sqrt{{{n}}}'] + ([t] if whole or '*' in k else [])
    s = chain(*parts) + '.'
    record('m67_cplx_modulus', a=a, b=b)
    slips = _slips((str(abs(a) + abs(b)), 'k67.mod_sum'), (str(n), 'k67.mod_no_root'))
    return practice(q, s, 'The modulus is the distance from O to the point (a, b): use Pythagoras.', 1, k,
                    atype='exact_value', fmt='e.g. 2√5', answer_slips=slips)


def _trig_tex(r, t):
    a = angle_tex(t)
    a = rf'\left({a}\right)' if (t < 0 or F(t).denominator != 1) else a
    lead = '' if r == 1 else tex(r)
    return rf'{lead}\left(\cos{a}+i\sin{a}\right)'


@practice_kind('K5')
def cplx_trig_to_alg(tier):
    if tier == D_:
        # a product in exponential form: combine first, then convert
        while True:
            r1, r2 = random.randint(2, 4), random.choice((1, 2, 3))
            t1, t2 = random.choice([v for v in SPECIAL if v]), random.choice([v for v in SPECIAL if v])
            t = reduce_angle(t1 + t2)
            if t1 + t2 != 0 and t in SPECIAL:
                break
        r = r1 * r2
        z = _z(r, t)
        q = (rf"Let \(z_1 = {exp_tex(r1, t1)}\) and \(z_2 = {exp_tex(r2, t2)}\). Write \(z_1z_2\) in the form \(a+bi\).")
        s = (rf"\(z_1z_2 = {exp_tex(r, t1 + t2)}\)" + (rf" \(= {exp_tex(r, t)}\)" if t != t1 + t2 else '') +
             rf". Then \(a = {r}\cos\left({angle_tex(t)}\right) = {tex(sp.re(z))}\) and \(b = {r}\sin\left({angle_tex(t)}\right) = "
             rf"{tex(sp.im(z))}\), so \(z_1z_2 = {tex(z)}\).")
        record('m67_cplx_trig_alg', form='product', r1=r1, t1=frac_key(t1), r2=r2, t2=frac_key(t2))
        slips = _slips((key(_z(r1 + r2, t)) if r1 + r2 != r else None, 'k67.exp_mod_add'))
        return practice(q, s, 'Multiply the moduli and add the arguments; then a = r cos θ and b = r sin θ.', 1,
                        f'{key(z)}|alg', atype='complex', fmt='e.g. 1 + √3i', answer_slips=slips)
    if tier == F_:
        r, t = random.choice((2, 3, 4)), random.choice((F(0), F(1, 2), F(1), F(-1, 2), F(1, 3), F(1, 6)))
    else:
        r, t = random.randint(1, 4), random.choice([a for a in SPECIAL if a not in (0, 1)])
    z = _z(r, t)
    re_, im = sp.re(z), sp.im(z)
    q = rf"Write \(z = {_trig_tex(r, t)}\) in the form \(a+bi\)."
    s = (rf"\(a = r\cos\theta = {tex(re_)}\) and \(b = r\sin\theta = {tex(im)}\), so \(z = {tex(z)}\).")
    record('m67_cplx_trig_alg', r=key(r), theta=frac_key(t))
    swap = sp.expand(r * sp.sin(t * PI) + I * r * sp.cos(t * PI))
    plain = sp.expand(sp.cos(t * PI) + I * sp.sin(t * PI))
    slips = _slips((key(swap) if swap != z else None, 'k67.cplx_cos_sin_swap'),
                   (key(plain) if (r != 1 and plain != z) else None, 'k67.cplx_forgot_r'))
    return practice(q, s, 'The real part is r cos θ and the imaginary part is r sin θ.', 1, f'{key(z)}|alg',
                    atype='complex', fmt='e.g. 1 + √3i', answer_slips=slips)


@practice_kind('K6')
def cplx_alg_to_exp(tier):
    if tier == D_:
        # a minus sign in front of the trigonometric form: −1 = e^{iπ} turns the argument
        r = random.randint(2, 5)
        t0 = random.choice([v for v in SPECIAL if v not in (0, 1)])
        t = reduce_angle(t0 + 1)
        q = (rf"Write \(z = -{_trig_tex(r, t0)}\) in exponential form \(re^{{i\theta}}\), with \(\theta\) in \(]-\pi,\,\pi]\).")
        s = (rf"A modulus is never negative: \(-1 = e^{{i\pi}}\), so \(z = {r}e^{{i\pi}}e^{{i\left({angle_tex(t0)}\right)}} = "
             rf"{exp_tex(r, t0 + 1)}\)" + (rf" \(= {exp_tex(r, t)}\)" if t != t0 + 1 else '') + ".")
        record('m67_cplx_alg_exp', form='neg_trig', r=r, theta=frac_key(t0))
        return practice(q, s, 'Write −1 as e^(iπ): add π to the argument, then bring it into ]−π, π].', 1,
                        f'{exp_key(r, t)}|exp', atype='complex', fmt='e.g. 2e^(iπ/3)',
                        answer_slips=_slips((exp_key(r, t0), 'k67.exp_negative_modulus')))
    while True:
        r, t = random.choice((1, 2, 3, 4, sp.sqrt(2), 2 * sp.sqrt(2))), random.choice([a for a in SPECIAL if a != 0])
        z = _z(r, t)
        re_, im = sp.re(z), sp.im(z)
        if re_ != 0:
            break
    q = (rf"Write \(z = {tex(z)}\) in exponential form \(re^{{i\theta}}\), with \(\theta\) in \(]-\pi,\,\pi]\).")
    s = (rf"\(r = |z| = {tex(r)}\). The point \(({tex(re_)},\,{tex(im)})\) gives \(\theta = {angle_tex(t)}\) "
         rf"(check the quadrant from the signs). So \(z = {exp_tex(r, t)}\).")
    record('m67_cplx_alg_exp', a=key(re_), b=key(im))
    slip = None
    if re_ < 0:
        wrong = reduce_angle(t - 1) if t > 0 else reduce_angle(t + 1)
        slip = exp_key(r, wrong)
    slips = _slips((slip, 'k67.arg_quadrant'))
    return practice(q, s, 'Find r with Pythagoras, then θ: sketch the point to see the quadrant.', 1,
                    f'{exp_key(r, t)}|exp', atype='complex', fmt='e.g. 2e^(iπ/3)', answer_slips=slips)


@practice_kind('K7')
def cplx_product_exp(tier):
    while True:
        op = 'mul' if tier == F_ else random.choice(('mul', 'div'))
        r1, r2 = random.randint(2, 5), random.randint(2, 4)
        t1, t2 = random.choice(SPECIAL), random.choice(SPECIAL)
        if tier == D_ and op == 'mul':
            op = 'div'
        raw_t = t1 + t2 if op == 'mul' else t1 - t2
        t = reduce_angle(raw_t)
        r = F(r1 * r2) if op == 'mul' else F(r1, r2)
        wraps = raw_t != t
        if t1 == 0 or t2 == 0 or t == 0:
            continue
        if tier == F_ and wraps:
            continue
        if tier == D_ and (r.denominator == 1 or not wraps):
            continue
        break
    rr = sp.Rational(r.numerator, r.denominator)
    shown = 'z_1z_2' if op == 'mul' else r'\dfrac{z_1}{z_2}'
    q = (rf"Let \(z_1 = {exp_tex(r1, t1)}\) and \(z_2 = {exp_tex(r2, t2)}\). Find \({shown}\) in exponential form "
         rf"\(re^{{i\theta}}\), with \(\theta\) in \(]-\pi,\,\pi]\).")
    if op == 'mul':
        plus_t2 = '+' + angle_tex(t2) if t2 > 0 else r'+\left(' + angle_tex(t2) + r'\right)'
        s = (rf"Multiply the moduli and add the arguments: \(r = {r1}\times {r2} = {r1 * r2}\), "
             rf"\(\theta = {angle_tex(t1)}{plus_t2} = {angle_tex(raw_t)}\)")
    else:
        minus_t2 = '-' + angle_tex(t2) if t2 > 0 else r'-\left(' + angle_tex(t2) + r'\right)'
        s = (rf"Divide the moduli and subtract the arguments: \(r = \dfrac{{{r1}}}{{{r2}}}\), "
             rf"\(\theta = {angle_tex(t1)}{minus_t2} = {angle_tex(raw_t)}\)")
    s += (rf", which is \({angle_tex(t)}\) in \(]-\pi,\,\pi]\)" if wraps else '') + rf". So \({shown} = {exp_tex(rr, t)}\)."
    record('m67_cplx_prodquot', r1=r1, t1=frac_key(t1), r2=r2, t2=frac_key(t2), op=op)
    if op == 'mul':
        slips = _slips((exp_key(r1 + r2, t), 'k67.exp_mod_add'))
    else:
        added = reduce_angle(t1 + t2)
        slips = _slips((exp_key(rr, added) if added != t else None, 'k67.exp_quot_add'))
    return practice(q, s, 'Multiplying: moduli multiply, arguments add. Dividing: moduli divide, arguments subtract.',
                    1, f'{exp_key(rr, t)}|exp', atype='complex', fmt='e.g. 6e^(iπ/2)', answer_slips=slips)


_BASES = ((1, 1), (1, -1), (-1, 1), (-1, -1), (sp.sqrt(3), 1), (1, sp.sqrt(3)), (sp.sqrt(3), -1), (-1, sp.sqrt(3)))


@practice_kind('K10')
def cplx_power(tier):
    a, b = random.choice(_BASES)
    n = random.randint(3, 6)
    if tier == D_:
        # a power of a quotient: the quotient in exponential form first
        while True:
            (a, b), (c, d) = random.sample(_BASES, 2)
            w1, w2 = a + b * I, c + d * I
            r = sp.simplify(sp.Abs(w1) / sp.Abs(w2))
            t1, t2 = (F(str(sp.nsimplify(sp.arg(v) / PI))) for v in (w1, w2))
            t = reduce_angle(t1 - t2)
            if t != 0 and t != 1:
                break
        z = sp.expand(sp.simplify(r ** n) * _z(1, reduce_angle(n * t)))
        q = (rf"Calculate \(\left(\dfrac{{{tex(w1)}}}{{{tex(w2)}}}\right)^{{{n}}}\). Give your answer in the form \(a+bi\).")
        s = (rf"\({tex(w1)} = {exp_tex(sp.Abs(w1), t1)}\) and \({tex(w2)} = {exp_tex(sp.Abs(w2), t2)}\), so the quotient is "
             rf"\({exp_tex(r, t)}\) and its power is \({exp_tex(sp.simplify(r ** n), n * t)} = {tex(z)}\).")
        record('m67_cplx_power', form='quot', a=key(a), b=key(b), c=key(c), d=key(d), n=n)
        no_arg = sp.expand(sp.simplify(r ** n) * _z(1, t))
        return practice(q, s, 'Write the quotient as re^(iθ) first: its nth power is rⁿe^(inθ).', 1, f'{key(z)}|alg',
                        atype='complex', fmt='e.g. −8i',
                        answer_slips=_slips((key(no_arg) if no_arg != z else None, 'k67.power_arg_not_multiplied')))
    w = a + b * I
    z = sp.expand(w ** n)
    r, t = sp.Abs(w), sp.arg(w)
    tf = F(int(sp.fraction(t / PI)[0]), int(sp.fraction(t / PI)[1]))
    q = rf"Calculate \(\left({tex(w)}\right)^{{{n}}}\). Give your answer in the form \(a+bi\)."
    s = (rf"\({tex(w)} = {exp_tex(r, tf)}\), so \(\left({tex(w)}\right)^{{{n}}} = {exp_tex(sp.simplify(r ** n), n * tf)}"
         rf" = {tex(z)}\).")
    record('m67_cplx_power', a=key(a), b=key(b), n=n)
    no_arg = sp.expand(sp.expand_complex(r ** n * sp.exp(I * t)))
    no_mod = sp.expand(sp.expand_complex(r * sp.exp(I * n * t)))
    slips = _slips((key(no_arg) if no_arg != z else None, 'k67.power_arg_not_multiplied'),
                   (key(no_mod) if no_mod != z else None, 'k67.power_mod_not_powered'))
    return practice(q, s, 'Write the number as re^(iθ): the nth power is rⁿe^(inθ).', 1, f'{key(z)}|alg',
                    atype='complex', fmt='e.g. −8i', answer_slips=slips)


# =====================================================================================================================
# 5p_complex_roots
# =====================================================================================================================

@practice_kind('K11')
def croot_square_alg(tier):
    if tier == D_:
        # a quadratic with complex coefficients: the square root of the discriminant first
        while True:
            r1 = random.randint(-3, 3) + random.randint(-3, 3) * I
            r2 = random.randint(-3, 3) + random.randint(-3, 3) * I
            if sp.re(r1) != sp.re(r2) and sp.im(r1 - r2) != 0 and sp.re(r1 - r2) != 0:
                break
        pc, qc = sp.expand(-(r1 + r2)), sp.expand(r1 * r2)
        if pc == 0 or qc == 0:
            return croot_square_alg(tier)
        best, other = (r1, r2) if sp.re(r1) > sp.re(r2) else (r2, r1)
        disc = sp.expand(pc ** 2 - 4 * qc)
        root = sp.expand(best - other)
        Z = sp.Symbol('z')
        def term(c, var=''):                         # +(a + bi)z, or a single term without brackets
            if sp.re(c) == 0 or sp.im(c) == 0:
                return '+' + tex(sp.expand(c * sp.Symbol('z'))) if var else '+' + tex(c)
            return rf"+\left({tex(c)}\right){var}"
        q = (rf"Solve \(z^2{term(pc, 'z')}{term(qc)} = 0\). Give the solution with the larger real "
             rf"part, in the form "
             rf"\(a+bi\).")
        s = (rf"\(\Delta = b^2-4ac = {tex(disc)}\). A square root of \(\Delta\) is \(\delta = {tex(root)}\) (check: "
             rf"\(\delta^2 = {tex(sp.expand(root ** 2))}\)). So \(z = \dfrac{{-b\pm\delta}}{{2}}\): \({tex(best)}\) and "
             rf"\({tex(other)}\). The larger real part: \(z = {tex(best)}\).")
        record('m67_sqroot_alg', form='quadratic', pa=int(sp.re(pc)), pb=int(sp.im(pc)), qa=int(sp.re(qc)),
               qb=int(sp.im(qc)), derived=('pa', 'pb', 'qa', 'qb'))
        return practice(q, s, 'Find Δ, then a square root δ of it (z = x + yi, compare parts); z = (−b ± δ)/2.', 1,
                        f'{key(best)}|alg', atype='complex', fmt='e.g. 3 − 2i',
                        answer_slips=_slips((key(other), 'k67.quadratic_other_root')))
    top = {F_: 3, I_: 5}[tier]
    x = random.randint(1, top)
    y = random.choice([v for v in range(-top, top + 1) if v])
    if tier == F_:
        y = x * random.choice((1, -1))               # z² is purely imaginary: x² − y² = 0
    p, q_ = x * x - y * y, 2 * x * y
    q = rf"Solve \(z^2 = {cx(p, q_)}\). Give the solution with a positive real part, in the form \(a+bi\)."
    m = x * x + y * y
    s = (rf"Write \(z = x+yi\): \(x^2-y^2 = {p}\) and \(2xy = {q_}\). Also \(x^2+y^2 = |z^2| = "
         rf"\sqrt{{({p})^2+({q_})^2}} = {m}\). Adding gives \(x^2 = {x * x}\), so \(x = {x}\) and \(y = {y}\): "
         rf"\(z = {cx(x, y)}\) (the other solution is \({cx(-x, -y)}\)).")
    record('m67_sqroot_alg', p=p, q=q_)
    slips = _slips((cx(x, -y), 'k67.sqroot_conj'), (cx(-x, -y), 'k67.sqroot_other'))
    return practice(q, s, 'Write z = x + yi, square, and compare real and imaginary parts.', 1, f'{cx(x, y)}|alg',
                    atype='complex', fmt='e.g. 3 − 2i', answer_slips=slips)


@practice_kind('K14')
def croot_unity_kth(tier):
    n = random.choice((4, 6) if tier == F_ else (3, 4, 6))
    k = random.randint(1, n - 1)
    z = _z(1, F(2 * k, n))
    if tier == I_:
        # a product of two roots: add the arguments first
        j = random.choice([v for v in range(1, n) if v != k])     # two different roots: not z₂z₂
        t = reduce_angle(F(2 * (j + k), n))
        z = _z(1, t)
        q = (rf"The {ORDINAL[n]} roots of unity are \(z_k = e^{{\frac{{2k\pi i}}{{{n}}}}}\), for \(k = 0\) to \({n - 1}\). "
             rf"Write \(z_{{{j}}}z_{{{k}}}\) in the form \(a+bi\).")
        s = (rf"\(z_{{{j}}}z_{{{k}}} = e^{{i{angle_tex(F(2 * j, n))}}}e^{{i{angle_tex(F(2 * k, n))}}} = "
             rf"e^{{i{angle_tex(F(2 * (j + k), n))}}}\)" + (rf" \(= e^{{i{angle_tex(t)}}}\)" if t != F(2 * (j + k), n) else '')
             + rf" \(= {tex(z)}\).").replace('e^{i0}', '1')
        record('m67_unity_root', form='product', n=n, j=j, k=k)
        wrong = _z(1, F(2 * j * k, n))
        return practice(q, s, 'Multiplying adds the arguments: e^(ia)e^(ib) = e^(i(a + b)).', 1, f'{key(z)}|alg',
                        atype='complex', fmt='e.g. −1/2 + (√3/2)i',
                        answer_slips=_slips((key(wrong) if wrong != z else None, 'k67.unity_args_multiplied')))
    q = (rf"The {ORDINAL[n]} roots of unity are \(z_k = e^{{\frac{{2k\pi i}}{{{n}}}}}\), for \(k = 0\) to \({n - 1}\). "
         rf"Write \(z_{{{k}}}\) in the form \(a+bi\).")
    s = (rf"\(z_{{{k}}} = e^{{i{angle_tex(F(2 * k, n))}}} = \cos{angle_tex(F(2 * k, n))}+i\sin{angle_tex(F(2 * k, n))} "
         rf"= {tex(z)}\).")
    record('m67_unity_root', n=n, k=k)
    half = _z(1, F(k, n))
    slips = _slips((key(half) if half != z else None, 'k67.unity_forgot_2'))
    return practice(q, s, 'e^(iθ) = cos θ + i sin θ, with θ = 2kπ/n.', 1, f'{key(z)}|alg', atype='complex',
                    fmt='e.g. −1/2 + (√3/2)i', answer_slips=slips)


_ALG_A = ((-8, 3), (8, 3), (-27, 3), (16, 4), (-16, 4), (81, 4), (32, 5), (-1, 3), (64, 6), (9, 2), (-4, 2))


@practice_kind('K15')
def croot_modulus(tier):
    if tier == F_:
        n = random.choice((2, 3, 4))
        rho = random.randint(2, 3)
        R, t = rho ** n, random.choice([a for a in SPECIAL if a != 0])
        a_tex, a_key = exp_tex(R, t), key(_z(R, t))
    elif tier == I_:
        choice = random.choice(('real', 'imag', 'mixed'))
        if choice == 'mixed':
            n = random.choice((2, 3))
            rho = 2
            R = rho ** n
            t = random.choice((F(1, 3), F(2, 3), F(-1, 3), F(-2, 3)))
        else:
            n = random.choice((2, 3, 4))
            rho = random.randint(2, 3)
            R = rho ** n
            t = random.choice((F(1, 2), F(-1, 2))) if choice == 'imag' else random.choice((F(0), F(1)))
        z = _z(R, t)
        a_tex, a_key = tex(z), key(z)
    else:
        # the right-hand side in algebraic form, with a modulus that is a surd
        n = random.choice((2, 3, 4))
        a0, b0 = random.choice(((1, 1), (2, 2), (1, -1), (-2, 2), (1, 2), (2, -1), (1, 3)))
        if a0 * a0 + b0 * b0 == 8:
            n = random.choice((2, 3))                # 2^(3/8) is past what the answer checker reads
        z = a0 + b0 * I
        R = sp.sqrt(a0 * a0 + b0 * b0)
        a_tex, a_key = tex(z), key(z)
    root = sp.root(R, n)
    q = rf"Find the modulus of the solutions of \(z^{{{n}}} = {a_tex}\). Give the exact value."
    s = (rf"\(|z|^{{{n}}} = |{a_tex}| = {tex(R)}\), so every solution has modulus \(\sqrt[{n}]{{{tex(R)}}} = {tex(root)}\).")
    record('m67_root_modulus', n=n, a=a_key)
    slips = _slips((key(R / n), 'k67.root_mod_divide'), (key(R), 'k67.root_mod_unchanged'))
    return practice(q, s, 'Take moduli: |z|ⁿ = |a|.', 1, key(root), atype='exact_value', fmt='e.g. 2 or 2^(1/3)',
                    answer_slips=slips)


@practice_kind('K18')
def croot_polygon(tier):
    n = random.choice((3, 4, 6))
    rho = random.randint(1, 3) if tier == I_ else random.randint(2, 4)
    R = rho ** n
    t = random.choice([a for a in SPECIAL if a != 0])
    ask = random.choice(('radius', 'side')) if tier == I_ else random.choice(('side', 'area'))
    side = sp.nsimplify(2 * rho * sp.sin(PI / n))
    area = sp.nsimplify(sp.Rational(n, 2) * rho ** 2 * sp.sin(2 * PI / n))
    value = {'radius': sp.Integer(rho), 'side': side, 'area': area}[ask]
    what = {'radius': 'the radius of the circle they lie on', 'side': 'the length of a side of the polygon',
            'area': 'the area of the polygon'}[ask]
    q = (rf"The solutions of \(z^{{{n}}} = {exp_tex(R, t)}\) are the vertices of a regular polygon. Find {what}. "
         rf"Give the exact value.")
    s = (rf"The solutions have modulus \(\sqrt[{n}]{{{R}}} = {rho}\): they lie on the circle of radius {rho}, "
         rf"\(\dfrac{{2\pi}}{{{n}}}\) apart. ")
    if ask == 'side':
        s += rf"A side is \(2\times {rho}\sin\dfrac{{\pi}}{{{n}}} = {tex(side)}\)."
    elif ask == 'area':
        s += (rf"The polygon is {n} triangles at O, each of area \(\dfrac12\times {rho}^2\sin\dfrac{{2\pi}}{{{n}}}\): "
              rf"the area is \({tex(area)}\).")
    else:
        s += rf"The radius is \({rho}\)."
    record('m67_root_polygon', n=n, R=R, ask=ask)
    slips = []
    if ask == 'side' and n != 6:
        slips = _slips((str(rho), 'k67.polygon_side_radius'))
    if ask == 'area':
        slips = _slips((key(sp.nsimplify(2 * area)), 'k67.polygon_area_half'))
    return practice(q, s, 'The roots lie on a circle of radius ⁿ√|a|, 2π/n apart.', 1, key(value),
                    atype='exact_value', fmt='e.g. 2√3', answer_slips=slips)


# =====================================================================================================================
# 5p_arithmetic_geometric_sequences
# =====================================================================================================================

def _q_tex(q):
    q = F(q)
    return frac_tex(q) if q.denominator != 1 else str(q.numerator)


@practice_kind('K20')
def seq_arith_term(tier):
    if tier == F_:
        start = random.choice((0, 1))
        u, d, n = random.randint(-10, 20), random.choice(NONUNIT + (7, 8, -7)), random.randint(10, 40)
        value = u + (n - start) * d
        q = (rf"An arithmetic sequence has \(u_{start} = {u}\) and common difference \(d = {d}\). Find \(u_{{{n}}}\).")
        s = (rf"\(u_n = u_{start}+{'n' if start == 0 else '(n-1)'}d\), so \(u_{{{n}}} = {u}+{n - start}\times({d}) = "
             rf"{value}\).")
        record('m67_arith_term', start=start, u=u, d=d, n=n)
        wrong = u + (n - start + 1) * d if start == 1 else u + (n - 1) * d
        slips = _slips((str(wrong), 'k67.arith_steps'))
        return practice(q, s, 'Count the steps from the first term to the one you want.', 1, str(value),
                        atype='number', answer_slips=slips)
    if tier == D_:
        # two conditions on the terms: a pair of equations in u₁ and d
        while True:
            u1, d = random.randint(-12, 15), random.choice(NONUNIT)
            a, b, c = random.sample(range(2, 12), 3)
            n = random.randint(15, 30)
            if a < b:
                break
        S, T = 2 * u1 + (a + b - 2) * d, u1 + (c - 1) * d
        value = u1 + (n - 1) * d
        q = (rf"An arithmetic sequence has \(u_{{{a}}}+u_{{{b}}} = {S}\) and \(u_{{{c}}} = {T}\). Find \(u_{{{n}}}\).")
        s = (rf"With \(u_n = u_1+(n-1)d\): \(2u_1+{a + b - 2}d = {S}\) and \(u_1+{c - 1}d = {T}\). Doubling the second and "
             rf"subtracting: \({2 * (c - 1) - (a + b - 2)}d = {2 * T - S}\), so \(d = {d}\) and \(u_1 = {u1}\). Then "
             rf"\(u_{{{n}}} = {u1}+{n - 1}\times({d}) = {value}\).").replace('+-', '-')
        record('m67_arith_two', form='system', a=a, b=b, s=S, c=c, t=T, n=n)
        if 2 * (c - 1) == a + b - 2:
            return seq_arith_term(tier)
        return practice(q, s, 'Write each term as u₁ + (n − 1)d: two equations in u₁ and d.', 1, str(value), atype='number',
                        answer_slips=_slips((str(u1 + n * d), 'k67.arith_steps')))
    while True:
        p, steps = random.randint(2, 6), random.randint(3, 6)
        d = F(random.choice(NONUNIT))
        up = random.randint(-10, 30)
        uq = up + steps * d
        n = p + steps + random.randint(4, 15)
        value = up + (n - p) * d
        if uq.denominator == 1 and value.denominator == 1:
            break
    qi = p + steps
    q = (rf"An arithmetic sequence has \(u_{{{p}}} = {up}\) and \(u_{{{qi}}} = {frac_tex(uq)}\). Find \(u_{{{n}}}\).")
    s = (rf"From \(u_{{{p}}}\) to \(u_{{{qi}}}\) there are {steps} steps: \(d = \dfrac{{{frac_tex(uq)}-({up})}}{{{steps}}}"
         rf" = {frac_tex(d)}\). Then \(u_{{{n}}} = u_{{{p}}}+{n - p}d = {frac_tex(value)}\).")
    record('m67_arith_two', p=p, up=up, q=qi, uq=frac_key(uq), n=n)
    wrong_d = (uq - up) / (steps + 1)
    slips = _slips((frac_key(up + (n - p) * wrong_d), 'k67.arith_steps'))
    return practice(q, s, 'Count the steps between the two terms to find d.', 1, frac_key(value), atype='number',
                    answer_slips=slips)


@practice_kind('K22')
def seq_geom_term(tier):
    if tier == F_:
        start = random.choice((0, 1))
        u, qr, n = random.randint(1, 6), random.choice((2, 3, -2)), random.randint(4, 8)
        value = u * qr ** (n - start)
        q = rf"A geometric sequence has \(u_{start} = {u}\) and common ratio \(q = {qr}\). Find \(u_{{{n}}}\)."
        s = rf"\(u_n = u_{start}\,q^{{{'n' if start == 0 else 'n-1'}}}\), so \(u_{{{n}}} = {u}\times({qr})^{{{n - start}}} = {value}\)."
        record('m67_geom_term', start=start, u=u, q=str(qr), n=n)
        wrong_power = n if start == 1 else n - 1
        slips = _slips((str(u * qr ** wrong_power), 'k67.geom_steps'), (str(u + (n - start) * qr), 'k67.geom_as_arith'))
        return practice(q, s, 'Count the steps: each one multiplies by q.', 1, str(value), atype='number',
                        answer_slips=slips)
    while True:
        p = random.randint(1, 4)
        # difficult: three steps and a ratio that may be negative or a fraction: q³ has one real root
        steps = random.choice((2, 3)) if tier == I_ else 3
        qr = F(random.choice((2, 3))) if tier == I_ else random.choice((F(-2), F(-3), F(1, 2), F(-1, 2), F(2, 3), F(-2, 3)))
        up = F(random.choice((2, 3, 4, 5, 6, 8, 9, 12, 16, 27, 54, 81, 162)))
        uq = up * qr ** steps
        n = p + steps + random.randint(1, 3)
        value = up * qr ** (n - p)
        if uq.denominator == 1 and up.denominator == 1 and (tier == D_ or value.denominator == 1) and abs(uq) <= 2000:
            break
    qi = p + steps
    q = (rf"A geometric sequence {'of positive terms ' if tier == I_ else ''}has \(u_{{{p}}} = {up}\) and "
         rf"\(u_{{{qi}}} = {uq}\). Find \(u_{{{n}}}\).")
    s = (rf"From \(u_{{{p}}}\) to \(u_{{{qi}}}\) there are {steps} steps: \(q^{{{steps}}} = \dfrac{{{uq}}}{{{up}}} = "
         rf"{frac_tex(qr ** steps)}\), so \(q = {frac_tex(qr)}\). Then \(u_{{{n}}} = u_{{{p}}}\,q^{{{n - p}}} = "
         rf"{frac_tex(value)}\).")
    record('m67_geom_two', p=p, up=str(up), q=qi, uq=str(uq), n=n)
    slips = _slips((frac_key(up + (n - p) * qr), 'k67.geom_as_arith'))
    return practice(q, s, 'Divide the two terms: the result is q to the power of the number of steps.', 1,
                    frac_key(value), atype='fraction' if tier == D_ else 'number',
                    fmt='e.g. 32/9' if tier == D_ else None, answer_slips=slips)


@practice_kind('K24')
def seq_limit(tier):
    form = random.choice(('small', 'arith') if tier == F_ else ('big', 'neg') if tier == I_ else ('ratio',))
    a = random.randint(-6, 9)
    if form == 'ratio':
        # a quotient of two geometric expressions: divide top and bottom by qⁿ first
        qv = random.choice(('2', '3', '1.5'))
        c = random.choice((1, 2, 3))
        a = c * random.choice((2, 3, -1, 4, -2))
        b, e = random.choice((1, -1, 5, 7)), random.choice((1, 3, 4, -1))
        limit = str(a // c)
        den = (rf"{qv}^n" if c == 1 else rf"{c}\times {qv}^n") + f"{e:+d}"
        expr = rf"\dfrac{{{a}\times {qv}^n{b:+d}}}{{{den}}}"
        why = (rf"Divide the top and the bottom by \({qv}^n\): \(\dfrac{{{a}{b:+d}\times\left(\frac{{1}}{{{qv}}}\right)^n}}"
               rf"{{{c}{e:+d}\times\left(\frac{{1}}{{{qv}}}\right)^n}}\), and \(\left(\frac{{1}}{{{qv}}}\right)^n\) tends to 0.")
        record('m67_seq_limit', form=form, a=a, b=b, c=c, e=e, q=qv)
        slips = _slips((str(F(b, e)) if F(b, e).denominator == 1 and F(b, e) != F(a, c) else None, 'k67.limit_ratio_constants'),
                       ('oo', 'k67.limit_ratio_infinite'))
        q = rf"Find the limit of \(u_n = {expr}\) as \(n\) tends to \(+\infty\). Write +∞ or −∞ if it grows without bound."
        return practice(q, f"{why} The limit is \\({limit}\\).", 'Divide the top and the bottom by the fastest-growing term.',
                        1, limit, atype='limit', fmt='e.g. 5 or +∞', answer_slips=slips)
    if form == 'arith':
        d = random.choice(NONUNIT)
        expr, limit = rf"{a}{d:+d}n", ('oo' if d > 0 else '-oo')
        why = rf"An arithmetic sequence with \(d = {d}\) tends to \({'+' if d > 0 else '-'}\infty\)."
        record('m67_seq_limit', form=form, a=a, d=d)
        slips = []
    else:
        b = random.choice(NONUNIT)
        qv = {'small': random.choice(('0.5', '0.8', '0.4', '0.9')), 'neg': random.choice(('-0.5', '-0.8', '-0.6')),
              'big': random.choice(('2', '1.5', '3', '1.2'))}[form]
        q_shown = qv if not qv.startswith('-') else f'({qv})'
        expr = rf"{a}{'+' if b > 0 else '-'}{abs(b)}\times {q_shown}^n" if a else rf"{b}\times {q_shown}^n"
        if form == 'big':
            limit = 'oo' if b > 0 else '-oo'
            why = rf"\({qv}^n\) tends to \(+\infty\), and it is multiplied by \({b}\)."
            slips = _slips((str(a), 'k67.limit_qn_to_0'))
        else:
            limit = str(a)
            why = rf"\(-1<{qv}<1\), so \({q_shown}^n\) tends to 0 and \(u_n\) tends to \({a}\)."
            slips = _slips((str(a + b), 'k67.limit_qn_to_1'))
        record('m67_seq_limit', form=form, a=a, b=b, q=qv)
    q = rf"Find the limit of \(u_n = {expr}\) as \(n\) tends to \(+\infty\). Write +∞ or −∞ if it grows without bound."
    shown = {'oo': r'+\infty', '-oo': r'-\infty'}.get(limit, limit)
    s = f"{why} The limit is \\({shown}\\)."
    hint = ('An arithmetic sequence tends to +∞ if d > 0 and to −∞ if d < 0.' if form == 'arith' else
            'Decide what qⁿ does: it tends to 0 if −1 < q < 1, and to +∞ if q > 1.')
    return practice(q, s, hint, 1, limit,
                    atype='limit', fmt='e.g. 5 or +∞', answer_slips=slips)


_TENDS = {'0': 'It tends to 0', 'oo': 'It tends to +∞', '-oo': 'It tends to −∞'}


@mcq_kind('K25')
def seq_compared_growth(tier):
    form = random.choice(('lin_over_geo', 'geo_over_lin') if tier == I_ else ('lin_times_small_geo', 'quad_over_geo'))
    p, r = random.randint(2, 9), random.randint(1, 12)
    if form == 'quad_over_geo':
        # a square against a geometric sequence: the geometric one still wins
        qv = random.choice(('2', '3', '1.5'))
        expr = rf"\dfrac{{{p}n^2+{r}}}{{{qv}^n}}"
        limit, slip = '0', 'oo'
        why = (rf"\({qv}^n\) grows faster than any power of \(n\), even \(n^2\), so the quotient tends to 0.")
    elif form == 'lin_times_small_geo':
        qv = random.choice(('0.5', '0.8', '0.9'))
        expr = rf"({p}n+{r})\times {qv}^n"
        limit, slip = '0', 'oo'
        why = rf"\({qv}^n\) tends to 0 faster than \({p}n+{r}\) grows, so the product tends to 0."
    else:
        qv = random.choice(('2', '3', '1.5', '1.2'))
        if form == 'lin_over_geo':
            expr = rf"\dfrac{{{p}n+{r}}}{{{qv}^n}}"
            limit, slip = '0', 'oo'
            why = rf"\({qv}^n\) grows faster than \({p}n+{r}\), so the quotient tends to 0."
        else:
            expr = rf"\dfrac{{{qv}^n}}{{{p}n+{r}}}"
            limit, slip = 'oo', '0'
            why = rf"\({qv}^n\) grows faster than \({p}n+{r}\), so the quotient tends to \(+\infty\)."
    filler = f'It tends to {p}'
    tagged = [(_TENDS[slip], 'k67.growth_linear_wins'), _TENDS['-oo'], filler]
    o, letter = sopts(_TENDS[limit], tagged)
    q = rf"What happens to \({expr}\) as \(n\) grows?"
    s = f"{why} Answer: <strong>{letter}</strong>"
    record('m67_compared_growth', form=form, p=p, r=r, q=qv)
    hint = ('qⁿ with 0 < q < 1 tends to 0 faster than any arithmetic sequence grows.' if form == 'lin_times_small_geo' else
            'A geometric sequence with q > 1 grows faster than any arithmetic one.')
    return q, s, hint, 1, o, letter


@practice_kind('K26')
def seq_interest(tier):
    c0 = random.choice((500, 800, 1000, 1500, 2000, 2500, 3000, 5000))
    t = F(random.choice((2, 3, 4, 5))) if tier == F_ else F(random.choice(('1.5', '2.5', '3.5', '4.2', '1.8')))
    n = random.randint(3, 15)
    kind = {F_: 'simple', I_: 'compound', D_: 'difference'}[tier]       # one formula, a power, then both
    qf = 1 + t / 100
    simple, compound = c0 * (1 + n * t / 100), c0 * qf ** n
    value = {'simple': simple, 'compound': compound, 'difference': compound - simple}[kind]
    t_txt = rounded(t, 1).rstrip('0').rstrip('.')
    if kind == 'difference':
        q = (rf"{c0} € is invested for {n} years at {t_txt} % a year. How much more does compound interest give than "
             rf"simple interest after {n} years? Give your answer in euros to 2 decimal places.")
        s = (rf"Compound: \(C_{{{n}}} = {c0}\times {rounded(qf, 4).rstrip('0')}^{{{n}}} \approx {rounded(compound, 2)}\). "
             rf"Simple: \(C_{{{n}}} = {c0}+{n}\times {rounded(c0 * t / 100, 2)} = {rounded(simple, 2)}\). "
             rf"The difference is {rounded(value, 2)} €.")
        slips = []
    else:
        q = (rf"{c0} € is invested at {t_txt} % a year, {kind} interest. Find the capital after {n} years, in euros to "
             rf"2 decimal places.")
        if kind == 'simple':
            s = (rf"Simple interest adds the same {rounded(c0 * t / 100, 2)} € each year: \(C_{{{n}}} = {c0}+{n}\times "
                 rf"{rounded(c0 * t / 100, 2)} = {rounded(simple, 2)}\) €.")
            slips = _slips((rounded_key(rounded(compound, 2)), 'k67.compound_for_simple'))
        else:
            s = (rf"Compound interest multiplies by \(q = 1+\dfrac{{{t_txt}}}{{100}} = {rounded(qf, 4).rstrip('0')}\) "
                 rf"each year: \(C_{{{n}}} = {c0}\times {rounded(qf, 4).rstrip('0')}^{{{n}}} \approx {rounded(compound, 2)}\) €.")
            slips = _slips((rounded_key(rounded(simple, 2)), 'k67.simple_for_compound'))
    record('m67_interest', c0=c0, t=t_txt, n=n, kind=kind)
    return practice(q, s, 'Simple interest adds the same amount each year; compound interest multiplies by q.', 1,
                    rounded_key(rounded(value, 2)), atype='rounded', fmt='e.g. 1159.27', answer_slips=slips)


_DECAY = (('A medicine in the blood', 'mg', 'hour', (200, 300, 500, 800)),
          ('The value of a car', '€', 'year', (8000, 12000, 15000, 20000)),
          ('A radioactive sample', 'g', 'day', (200, 500, 800, 1200)),
          ('The mass of a melting block of ice', 'kg', 'hour', (20, 50, 80, 120)))


@practice_kind('K28')
def seq_decay(tier):
    what, unit, period, starts = random.choice(_DECAY)
    a0 = random.choice(starts)
    if tier == I_:
        # backwards: the percentage from the start and a later amount
        t = F(random.choice((4, 6, 8, 12, 15, 18, 22)))
        n = random.randint(3, 6)
        an = F(rounded(a0 * (1 - t / 100) ** n, 2))
        qn = float(an / a0) ** (1 / n)
        pct = rounded(100 * (1 - qn), 1)
        q = (rf"{what} starts at {a0} {unit} and falls by the same percentage each {period}. After {n} {period}s it is "
             rf"{rounded(an, 2)} {unit}. Find the percentage it falls by each {period}, to 1 decimal place.")
        s = (rf"\({a0}\,q^{{{n}}} = {rounded(an, 2)}\), so \(q = \sqrt[{n}]{{\dfrac{{{rounded(an, 2)}}}{{{a0}}}}}\approx "
             rf"{qn:.4f}\). A factor of \(q\) is a fall of \((1-q)\times 100\approx {pct}\) %.")
        record('m67_decay', form='rate', a0=a0, an=rounded(an, 2), n=n)
        return practice(q, s, 'Find the factor q from a₀qⁿ = aₙ, then the fall is (1 − q) × 100 %.', 1, rounded_key(pct),
                        atype='rounded', fmt='e.g. 12.5',
                        answer_slips=_slips((rounded_key(rounded(100 * qn, 1)), 'k67.decay_factor_as_rate')))
    t = F(random.choice((10, 15, 20, 25))) if tier == F_ else F(random.choice(('3', '4.5', '8', '12', '6.5')))
    n = random.randint(2, 10)
    qf = 1 - t / 100
    value = a0 * qf ** n
    t_txt = rounded(t, 1).rstrip('0').rstrip('.')
    q = (rf"{what} starts at {a0} {unit} and falls by {t_txt} % each {period}. Find the amount after {n} {period}s, to "
         rf"2 decimal places.")
    s = (rf"Each {period} multiplies the amount by \(q = 1-\dfrac{{{t_txt}}}{{100}} = {rounded(qf, 4).rstrip('0')}\), so "
         rf"after {n} {period}s it is \({a0}\times {rounded(qf, 4).rstrip('0')}^{{{n}}} \approx {rounded(value, 2)}\) {unit}.")
    record('m67_decay', a0=a0, t=t_txt, n=n)
    linear = a0 * (1 - n * t / 100)
    slips = _slips((rounded_key(rounded(linear, 2)) if linear > 0 else None, 'k67.decay_linear'),
                   (rounded_key(rounded(a0 * (t / 100) ** n, 2)) if a0 * (t / 100) ** n >= F(1, 100) else None,
                    'k67.decay_rate_as_factor'))
    return practice(q, s, 'A fall of t % multiplies by 1 − t/100 each time.', 1, rounded_key(rounded(value, 2)),
                    atype='rounded', fmt='e.g. 245.76', answer_slips=slips)


# =====================================================================================================================
# 5p_sums_of_terms
# =====================================================================================================================

def _sigma(p, m, body):
    return rf"\displaystyle\sum_{{k={p}}}^{{{m}}}\,{body}"


@practice_kind('K30')
def sum_count_terms(tier):
    if tier == F_ or random.random() < 0.5:
        p = random.choice((0, 1)) if tier == F_ else random.randint(2, 15)
        m = p + random.randint(8, 40)
        body = random.choice((r'u_k', r'(2k+1)', r'3^k', r'k^2'))
        q = rf"How many terms does \({_sigma(p, m, body)}\) have?"
        s = rf"From \(k = {p}\) to \(k = {m}\) there are \({m}-{p}+1 = {m - p + 1}\) terms."
        record('m67_count_sigma', p=p, m=m)
        value, slip = m - p + 1, m - p
    else:
        a, d = random.randint(-5, 9), random.randint(2, 7)
        n = random.randint(8, 30)
        last = a + (n - 1) * d
        first3 = ''.join((str(v) if j == 0 or v < 0 else f'+{v}') for j, v in enumerate((a, a + d, a + 2 * d)))
        q = rf"How many terms does the sum \({first3}+\cdots+{last}\) have?"
        s = rf"The terms go up by {d}: \({a}+(n-1)\times {d} = {last}\) gives \(n-1 = {n - 1}\), so \(n = {n}\)."
        record('m67_count_list', derived=('d',), a=a, d=d, last=last)
        value, slip = n, n - 1
    hint = ('Last minus first, then add 1.' if 'sum_' in q else
            'Count the steps of d from the first term to the last, then add 1 for the terms.')
    return practice(q, s, hint, 1, str(value), atype='number',
                    answer_slips=_slips((str(slip), 'k67.count_off_by_one')))


@practice_kind('K32')
def sum_arith(tier):
    if tier == F_:
        a, d, n = random.randint(-5, 12), random.choice((2, 3, 4, 5, -2)), random.randint(10, 30)
        last = a + (n - 1) * d
        value = F(n * (a + last), 2)
        q = (rf"Find the sum of the first {n} terms of the arithmetic sequence with \(u_1 = {a}\) and \(d = {d}\).")
        s = (rf"The last term is \(u_{{{n}}} = {a}+{n - 1}\times{par(d)} = {last}\). The sum is "
             rf"\(\dfrac{{{n}\,({a}+{par(last)})}}{{2}} = {value}\).")
        record('m67_arith_sum_n', a=a, d=d, n=n)
    elif tier == I_:
        a, d, n = random.randint(1, 9), random.randint(2, 6), random.randint(10, 30)
        last = a + (n - 1) * d
        value = F(n * (a + last), 2)
        q = rf"Find \({a}+{a + d}+{a + 2 * d}+\cdots+{last}\)."
        s = (rf"\(d = {d}\) and \({a}+(n-1)\times {d} = {last}\) gives \(n = {n}\) terms. The sum is "
             rf"\(\dfrac{{{n}\,({a}+{last})}}{{2}} = {value}\).")
        record('m67_arith_sum_list', derived=('d',), a=a, d=d, last=last)
    else:
        alpha, beta = random.choice(NONUNIT), random.randint(-9, 9)
        p, m = random.randint(1, 6), random.randint(15, 40)
        n = m - p + 1
        first, last = alpha * p + beta, alpha * m + beta
        a, d = first, alpha
        value = F(n * (first + last), 2)
        body = rf"({alpha}k{beta:+d})" if beta else rf"{alpha}k"
        q = rf"Find \({_sigma(p, m, body)}\)."
        s = (rf"The terms form an arithmetic sequence from \({first}\) to \({last}\), with \({m}-{p}+1 = {n}\) terms. "
             rf"The sum is \(\dfrac{{{n}\,({first}+{par(last)})}}{{2}} = {value}\).")
        record('m67_arith_sum_sigma', alpha=alpha, beta=beta, p=p, m=m)
    last = a + (n - 1) * d
    slips = _slips((frac_key(n * (a + last)), 'k67.sum_arith_no_half'),
                   (frac_key(F((n - 1) * (a + a + (n - 2) * d), 2)), 'k67.count_off_by_one'))
    return practice(q, s, 'Number of terms × (first + last) ÷ 2.', 1, frac_key(value), atype='number',
                    answer_slips=slips)


@practice_kind('K33')
def sum_geom(tier):
    if tier == F_:
        a, qr, n = random.randint(1, 5), random.choice((2, 3)), random.randint(4, 7)
        value = F(a * (qr ** n - 1), qr - 1)
        q = rf"Find the sum of the first {n} terms of the geometric sequence with \(u_1 = {a}\) and \(q = {qr}\)."
        record('m67_geom_sum_n', a=a, q=str(qr), n=n)
    elif tier == I_:
        a, qr, m = random.randint(1, 5), random.choice((2, 3)), random.randint(4, 7)
        n = m + 1
        value = F(a * (qr ** n - 1), qr - 1)
        q = rf"Find \({a}+{a * qr}+{a * qr * qr}+\cdots+{a}\times {qr}^{{{m}}}\)."
        record('m67_geom_sum_list', a=a, q=str(qr), m=m)
    else:
        a = random.choice((64, 81, 48, 96, 32, 27))
        qr = random.choice((F(1, 2), F(-1, 2), F(2, 3), F(1, 3), F(-2)))
        p = random.choice((0, 1))
        m = random.randint(3, 6)
        n = m - p + 1
        value = a * (1 - qr ** n) / (1 - qr)
        body = (rf'{a}\times\left({frac_tex(qr)}\right)^{{k{-p:+d}}}' if p else
                rf'{a}\times\left({frac_tex(qr)}\right)^k')
        q = rf"Find \({_sigma(p, m, body)}\)."
        record('m67_geom_sum_sigma', a=a, q=frac_key(qr), p=p, m=m)
    qr = F(qr)
    s = (rf"There are {n} terms, the first is \({a}\) and \(q = {frac_tex(qr)}\): the sum is "
         rf"\({a}\times\dfrac{{1-\left({frac_tex(qr)}\right)^{{{n}}}}}{{1-\left({frac_tex(qr)}\right)}} = {frac_tex(value)}\).")
    wrong = a * (1 - qr ** (n - 1)) / (1 - qr)
    slips = _slips((frac_key(wrong), 'k67.count_off_by_one'))
    return practice(q, s, 'First term × (1 − qⁿ) ÷ (1 − q), with n the number of terms.', 1, frac_key(value),
                    atype='fraction' if tier == D_ else 'number', fmt='e.g. 127 or 255/2' if tier == D_ else None,
                    answer_slips=slips)


@practice_kind('K34')
def sum_limit(tier):
    if tier == D_ and random.random() < 0.5:
        digit = random.randint(1, 8)
        value = F(digit, 9)
        q = rf"Write \(0.{digit}{digit}{digit}\ldots\) as a fraction, as the limit of a geometric sum."
        s = (rf"\(0.{digit}{digit}{digit}\ldots = 0.{digit}+0.0{digit}+\cdots\): first term \(\dfrac{{{digit}}}{{10}}\), "
             rf"\(q = \dfrac{{1}}{{10}}\). The limit is \(\dfrac{{{digit}/10}}{{1-1/10}} = {frac_tex(value)}\).")
        record('m67_recurring', derived=('digit',), digit=digit)
        slips = _slips((frac_key(F(digit, 10) / (1 + F(1, 10))), 'k67.sum_limit_sign'))
        return practice(q, s, 'Find the first term and q, then use first term ÷ (1 − q).', 1, frac_key(value),
                        atype='fraction', fmt='e.g. 7/9', answer_slips=slips)
    while True:
        qr = random.choice((F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4))) if tier == I_ else \
            random.choice((F(-1, 2), F(-1, 3), F(-2, 3), F(2, 5), F(-1, 4)))
        a = F(random.choice((12, 18, 24, 27, 36, 48, 54, 60, 81)))
        t2, t3 = a * qr, a * qr * qr
        if t2.denominator <= 9 and t3.denominator <= 27:
            break
    value = a / (1 - qr)
    q = rf"Find the sum to infinity of \({a}{'+' if t2 > 0 else '-'}{frac_tex(abs(t2))}{'+' if t3 > 0 else '-'}{frac_tex(abs(t3))}+\cdots\)"
    s = (rf"The terms form a geometric sequence with first term \({a}\) and \(q = {frac_tex(qr)}\), between −1 and 1. "
         rf"The sum to infinity is \(\dfrac{{{a}}}{{1-\left({frac_tex(qr)}\right)}} = {frac_tex(value)}\).")
    q += '.'
    record('m67_geom_sum_limit', a=str(a), t2=frac_key(t2), t3=frac_key(t3))
    slips = _slips((frac_key(a / (1 + qr)), 'k67.sum_limit_sign'))
    return practice(q, s, 'Find q from two terms; if −1 < q < 1 the limit is first term ÷ (1 − q).', 1,
                    frac_key(value), atype='fraction', fmt='e.g. 18 or 27/2', answer_slips=slips)


@practice_kind('K36')
def sum_total(tier):
    kind = random.choice(('amount', 'percent'))
    s0 = random.choice((24000, 26000, 28000, 30000, 32000))           # a yearly salary, rising each year
    n = random.randint(5, 10) if tier == I_ else random.randint(10, 20)
    if tier == D_:
        # a window of years: the first term of the sum is the salary of year a
        a = random.randint(3, n - 3)
        m = n - a + 1

        def nth(k):
            return f"{k}{'th' if 10 <= k % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th')}"
        if kind == 'amount':
            step = random.choice((400, 500, 600, 800, 1000))
            first, last = s0 + (a - 1) * step, s0 + (n - 1) * step
            value = F(m * (first + last), 2)
            whole = F(n * s0) + F(step * n * (n - 1), 2)
            rise = rf"{step} € each year"
            s = (rf"The {nth(a)} year pays \({s0}+{a - 1}\times {step} = {first}\) € and the {nth(n)} pays \({last}\) €: {m} terms of an "
                 rf"arithmetic sequence. The total is \(\dfrac{{{m}\,({first}+{last})}}{{2}} = {rounded(value, 2)}\) €.")
            record('m67_total_amount', form='window', s0=s0, step=step, a=a, n=n)
        else:
            t = F(random.choice(('1', '1.5', '2', '0.5', '2.5')))
            qf = 1 + t / 100
            first = s0 * qf ** (a - 1)
            value = first * (qf ** m - 1) / (qf - 1)
            whole = s0 * (qf ** n - 1) / (qf - 1)
            t_txt = rounded(t, 1).rstrip('0').rstrip('.')
            qt = rounded(qf, 4).rstrip('0')
            rise = rf"{t_txt} % each year"
            s = (rf"The {nth(a)} year pays \({s0}\times {qt}^{{{a - 1}}}\approx {rounded(first, 2)}\) €; from there {m} salaries form a "
                 rf"geometric sequence with \(q = {qt}\). The total is \({s0}\times {qt}^{{{a - 1}}}\times\dfrac{{{qt}^{{{m}}}-1}}"
                 rf"{{{qt}-1}}\approx {rounded(value, 2)}\) €.")
            record('m67_total_percent', form='window', s0=s0, t=t_txt, a=a, n=n)
        q = (rf"A yearly salary starts at {s0} € and rises by {rise}. Find the total paid from the {nth(a)} year to the "
             rf"{nth(n)} year (both included), in euros to 2 decimal places.")
        return practice(q, s, 'Find the salary of the first year in the window, count the years, then use the sum formula.',
                        1, rounded_key(rounded(value, 2)), atype='rounded', fmt='e.g. 27300.00',
                        answer_slips=_slips((rounded_key(rounded(whole, 2)), 'k67.window_from_start')))
    if kind == 'amount':
        step = random.choice((400, 500, 600, 800, 1000))
        value = F(n * s0) + F(step * n * (n - 1), 2)
        q = (rf"A yearly salary starts at {s0} € and rises by {step} € each year. Find the total paid over the first "
             rf"{n} years, in euros to 2 decimal places.")
        last = s0 + (n - 1) * step
        s = (rf"The salaries form an arithmetic sequence from {s0} to \({s0}+{n - 1}\times {step} = {last}\): the total is "
             rf"\(\dfrac{{{n}\,({s0}+{last})}}{{2}} = {rounded(value, 2)}\) €.")
        record('m67_total_amount', s0=s0, step=step, n=n)
        wrong = F(n * s0) + F(step * n * (n + 1), 2)
        slips = _slips((rounded_key(rounded(wrong, 2)), 'k67.rise_first_year'))
    else:
        t = F(random.choice(('1', '1.5', '2', '0.5', '2.5')))
        qf = 1 + t / 100
        value = s0 * (qf ** n - 1) / (qf - 1)
        t_txt = rounded(t, 1).rstrip('0').rstrip('.')
        q = (rf"A yearly salary starts at {s0} € and rises by {t_txt} % each year. Find the total paid over the first "
             rf"{n} years, in euros to 2 decimal places.")
        s = (rf"The salaries form a geometric sequence with first term {s0} and \(q = {rounded(qf, 4).rstrip('0')}\): the total "
             rf"is \({s0}\times\dfrac{{{rounded(qf, 4).rstrip('0')}^{{{n}}}-1}}{{{rounded(qf, 4).rstrip('0')}-1}} "
             rf"\approx {rounded(value, 2)}\) €.")
        record('m67_total_percent', s0=s0, t=t_txt, n=n)
        slips = _slips((rounded_key(rounded(n * s0 * qf ** (n - 1), 2)), 'k67.total_last_only'))
    return practice(q, s, 'The same amount each month: arithmetic sum. The same percentage: geometric sum.', 1,
                    rounded_key(rounded(value, 2)), atype='rounded', fmt='e.g. 27300.00', answer_slips=slips)


@practice_kind('K37')
def sum_savings(tier):
    p = random.choice((50, 100, 200, 500, 1000))
    t = F(random.choice((2, 3, 4, 5))) if tier == I_ else F(random.choice(('1.5', '2.5', '3.2', '4.5')))
    n = random.randint(3, 8) if tier == I_ else random.randint(10, 25)
    qf = 1 + t / 100
    if tier == D_:
        # backwards: the yearly deposit that reaches a target
        target = random.choice((5000, 8000, 10000, 15000, 20000))
        factor = qf * (qf ** n - 1) / (qf - 1)
        dep = target / factor
        t_txt = rounded(t, 1).rstrip('0').rstrip('.')
        qt = rounded(qf, 4).rstrip('0')
        q = (rf"The same amount is deposited at the start of each year in an account paying {t_txt} % a year. How much must "
             rf"each deposit be to have {target} € after {n} years? Give your answer in euros to 2 decimal places.")
        s = (rf"With a deposit \(p\), the total is \(p\times {qt}\times\dfrac{{{qt}^{{{n}}}-1}}{{{qt}-1}}\approx "
             rf"{rounded(factor, 4)}\,p\). So \(p = \dfrac{{{target}}}{{{rounded(factor, 4)}}}\approx {rounded(dep, 2)}\) €.")
        record('m67_savings', form='deposit', target=target, t=t_txt, n=n)
        end = target * (qf - 1) / (qf ** n - 1)
        return practice(q, s, 'Write the total for a deposit p as a geometric sum, set it equal to the target and solve for p.',
                        1, rounded_key(rounded(dep, 2)), atype='rounded', fmt='e.g. 623.23',
                        answer_slips=_slips((rounded_key(rounded(end, 2)), 'k67.savings_end_of_year'),
                                            (rounded_key(rounded(F(target, n), 2)), 'k67.savings_no_interest')))
    value = p * qf * (qf ** n - 1) / (qf - 1)
    t_txt = rounded(t, 1).rstrip('0').rstrip('.')
    qt = rounded(qf, 4).rstrip('0')
    q = (rf"{p} € is deposited at the start of each year in an account paying {t_txt} % a year. Find the total in the "
         rf"account after {n} years, in euros to 2 decimal places.")
    s = (rf"The last deposit is worth \({p}\times {qt}\), the first \({p}\times {qt}^{{{n}}}\): a geometric sum of {n} "
         rf"terms with first term \({p}\times {qt}\). Total \(= {p}\times {qt}\times\dfrac{{{qt}^{{{n}}}-1}}{{{qt}-1}} "
         rf"\approx {rounded(value, 2)}\) €.")
    record('m67_savings', p=p, t=t_txt, n=n)
    end = p * (qf ** n - 1) / (qf - 1)
    slips = _slips((rounded_key(rounded(end, 2)), 'k67.savings_end_of_year'),
                   (rounded_key(rounded(F(n * p), 2)), 'k67.savings_no_interest'))
    return practice(q, s, 'Each deposit earns interest for the years it stays: it is a geometric sum.', 1,
                    rounded_key(rounded(value, 2)), atype='rounded', fmt='e.g. 1623.23', answer_slips=slips)


# =====================================================================================================================
# Second wave (Phase 2b): 5p_complex_numbers K2 K4 K8 K9, 5p_complex_roots K12 K13 K16 K17 K19,
# 5p_arithmetic_geometric_sequences K21 K23 K27 K29, 5p_sums_of_terms K31 K35 K38
# =====================================================================================================================

from generators.eursc.maths_kinds_common import table_html  # noqa: E402
from generators.shared import option_notes  # noqa: E402


def _fixed(texts, correct, notes):
    letters = 'ABCDEF'
    option_notes.register({t: n for t, n in notes.items() if t != correct and t in texts})
    return [f'{letters[i]}  {t}' for i, t in enumerate(texts)], letters[texts.index(correct)]


def _argand_svg(marked, letters):
    """An Argand diagram from −6 to 6: ``marked`` {name: (x, y)} as filled dots, ``letters`` {letter: (x, y)} as open
    dots."""
    S, P = 340, 26
    sc = (S - 2 * P) / 12

    def px(x):
        return P + (x + 6) * sc

    def py(y):
        return S - P - (y + 6) * sc
    out = []
    for v in range(-6, 7):
        out.append(f'<line x1="{px(v):.1f}" y1="{py(-6):.1f}" x2="{px(v):.1f}" y2="{py(6):.1f}" stroke="#ddd"/>')
        out.append(f'<line x1="{px(-6):.1f}" y1="{py(v):.1f}" x2="{px(6):.1f}" y2="{py(v):.1f}" stroke="#ddd"/>')
    out.append(f'<line x1="{px(-6):.1f}" y1="{py(0):.1f}" x2="{px(6):.1f}" y2="{py(0):.1f}" stroke="#333" stroke-width="1.3"/>')
    out.append(f'<line x1="{px(0):.1f}" y1="{py(-6):.1f}" x2="{px(0):.1f}" y2="{py(6):.1f}" stroke="#333" stroke-width="1.3"/>')
    for v in (-6, -4, -2, 2, 4, 6):
        out.append(f'<text x="{px(v):.1f}" y="{py(0) + 13:.1f}" font-size="10" text-anchor="middle" fill="#333">{v}</text>')
        out.append(f'<text x="{px(0) - 4:.1f}" y="{py(v) + 4:.1f}" font-size="10" text-anchor="end" fill="#333">{v}</text>')
    out.append(f'<text x="{px(6) - 2:.1f}" y="{py(0) - 5:.1f}" font-size="11" text-anchor="end" fill="#333">Re</text>')
    out.append(f'<text x="{px(0) + 5:.1f}" y="{py(6) + 10:.1f}" font-size="11" fill="#333">Im</text>')
    for name, (x, y) in marked.items():
        out.append(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="5" fill="#01696f"/>'
                   f'<text x="{px(x) + 7:.1f}" y="{py(y) - 6:.1f}" font-size="13" font-style="italic" '
                   f'fill="#01696f">{name}</text>')
    for name, (x, y) in letters.items():
        out.append(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="5" fill="#fff" stroke="#a13544" stroke-width="2"/>'
                   f'<text x="{px(x) + 7:.1f}" y="{py(y) - 6:.1f}" font-size="13" font-weight="bold" '
                   f'fill="#a13544">{name}</text>')
    return (f'<div style="text-align:center;margin:10px 0;"><svg width="{S}" height="{S}" viewBox="0 0 {S} {S}" '
            f'style="background:#f9f8f5;border-radius:8px;display:block;margin:0 auto;max-width:100%;" role="img" '
            f'aria-label="An Argand diagram with marked points">{"".join(out)}</svg></div>')


@mcq_kind('K2')
def cplx_point(tier):
    while True:
        a, b = random.choice([v for v in range(-5, 6) if v]), random.choice([v for v in range(-5, 6) if v])
        if abs(a) == abs(b):
            continue
        if tier == F_ or random.random() < 0.4:
            ask = random.choice(('conj', 'neg')) if tier == F_ else 'iz'     # a reflection, then a quarter-turn or a sum
            cands = {'conj': (a, -b), 'neg': (-a, -b), 'iz': (-b, a), 'negconj': (-a, b)}
            marked = {'z': (a, b)}
            c = d = None
        else:
            ask = 'sum'
            c, d = random.choice([v for v in range(-4, 5) if v]), random.choice([v for v in range(-4, 5) if v])
            cands = {'sum': (a + c, b + d), 'zminusw': (a - c, b - d), 'wminusz': (c - a, d - b), 'negsum': (-a - c, -b - d)}
            marked = {'z': (a, b), 'w': (c, d)}
        pts = list(cands.values())
        if len(set(pts)) == 4 and all(max(abs(x), abs(y)) <= 6 for x, y in pts) and \
                all(p not in marked.values() for p in pts):
            break
    names = ['P', 'Q', 'R', 'S']
    random.shuffle(names)
    letters = dict(zip(names, cands.values()))
    label_of = dict(zip(cands, names))
    svg = _argand_svg(marked, dict(sorted(letters.items())))
    what = {'conj': r'\(\bar z\)', 'neg': r'\(-z\)', 'iz': r'\(iz\)', 'sum': r'\(z+w\)'}[ask]
    notes_by = {'conj': 'k67.point_conj_slip', 'neg': 'k67.point_neg_slip', 'iz': 'k67.point_iz_slip',
                'negconj': 'k67.point_negconj_slip', 'zminusw': 'k67.point_difference_slip',
                'wminusz': 'k67.point_difference_slip', 'negsum': 'k67.point_neg_sum_slip'}
    right = label_of[ask]
    texts = sorted(names)
    notes = {label_of[k]: notes_by[k] for k in cands if k != ask}
    o, letter = _fixed(texts, right, notes)
    q = f"Which marked point is {what}?{svg}"
    x, y = cands[ask]
    why = {'conj': r"\(\bar z = a-bi\): the reflection of \(z\) in the real axis",
           'neg': r"\(-z = -a-bi\): the half-turn of \(z\) about O",
           'iz': r"\(iz = i(a+bi) = -b+ai\): \(z\) turned a quarter-turn anticlockwise about O",
           'sum': r"\(z+w\): add the real parts and the imaginary parts"}[ask]
    s = f"{why}, the point \\(({x},\\,{y})\\), marked {right}. Answer: <strong>{letter}</strong>"
    rec = {'ask': ask, 'a': a, 'b': b, 'pts': ';'.join(f'{n}:{px},{py}' for n, (px, py) in sorted(letters.items()))}
    if ask == 'sum':
        rec.update(c=c, d=d)
    record('m67_cplx_point', **rec, derived=('a', 'b', 'c', 'd'))
    return q, s, ('Conjugate: reflect in the real axis. −z: half-turn. iz: quarter-turn anticlockwise. z + w and z − w: add or '
                  'subtract the coordinates.'), 1, o, letter


@practice_kind('K4')
def cplx_argument(tier):
    if tier == D_:
        # the argument of a quotient: both arguments first, then subtract and bring into ]−π, π]
        while True:
            t1, t2 = random.choice([v for v in SPECIAL if v]), random.choice([v for v in SPECIAL if v not in (0, 1)])
            t = reduce_angle(t1 - t2)
            if t != 0 and t1 != t2:
                break
        def pick(tt):
            r = 2 if F(tt).denominator in (3, 6) else (sp.sqrt(2) if F(tt).denominator == 4 else random.randint(1, 3))
            return sp.expand(_z(r, tt))
        z1, z2 = pick(t1), pick(t2)
        q = (rf"Find the argument \(\theta\) of \(z = \dfrac{{{tex(z1)}}}{{{tex(z2)}}}\), in \(]-\pi,\,\pi]\), as a multiple of "
             rf"\(\pi\).")
        s = (rf"\(\arg({tex(z1)}) = {angle_tex(t1)}\) and \(\arg({tex(z2)}) = {angle_tex(t2)}\). For a quotient subtract: "
             rf"\({angle_tex(t1)}-\left({angle_tex(t2)}\right) = {angle_tex(t1 - t2)}\)" +
             (rf", which is \({angle_tex(t)}\) in \(]-\pi,\,\pi]\)." if t != t1 - t2 else '.'))
        record('m67_cplx_argument', form='quotient', a=key(sp.re(z1)), b=key(sp.im(z1)), c=key(sp.re(z2)), d=key(sp.im(z2)))
        added = reduce_angle(t1 + t2)
        return practice(q, s, 'arg(z₁/z₂) = arg z₁ − arg z₂: find each argument, subtract, then bring the result into ]−π, π].',
                        1, frac_key(t), atype='pi_multiple', fmt='e.g. −3/4 (for −3π/4)',
                        answer_slips=_slips((frac_key(added) if added != t else None, 'k67.exp_quot_add'),
                                            (frac_key(t1 - t2) if t1 - t2 != t else None, 'k67.arg_not_reduced')))
    if tier == F_:
        t = random.choice((F(0), F(1, 2), F(1), F(-1, 2), F(1, 6), F(1, 4), F(1, 3)))
        r = {F(1, 6): 2, F(1, 3): 2, F(1, 4): 1}.get(t, random.randint(1, 5))
        z = _z(r, t) if t != F(1, 4) else sp.Integer(random.randint(1, 4)) * (1 + I)
    elif tier == I_:
        t = random.choice([v for v in SPECIAL if v not in (0, 1, F(1, 2), F(-1, 2)) and not (0 < v < F(1, 2))])
        r = 2 if F(t).denominator in (3, 6) else 1
        z = _z(r, t) if F(t).denominator != 4 else sp.Integer(random.randint(1, 4)) * _z(sp.sqrt(2), t)
    else:
        t = random.choice([v for v in SPECIAL if v not in (0, 1, F(1, 2), F(-1, 2))])
        r = random.choice((2, 4, 6)) * (sp.sqrt(3) if F(t).denominator == 4 else 1) * (sp.sqrt(2) if F(t).denominator == 4 else 1)
        z = sp.expand(_z(r, t))
    z = sp.expand(z)
    re_, im = sp.re(z), sp.im(z)
    q = rf"Find the argument \(\theta\) of \(z = {tex(z)}\), in \(]-\pi,\,\pi]\), as a multiple of \(\pi\)."
    where = ('on the positive real axis' if t == 0 else 'on the negative real axis' if t == 1 else
             'on the imaginary axis' if abs(t) == F(1, 2) else
             {(True, True): 'in the first quadrant', (False, True): 'in the second quadrant',
              (False, False): 'in the third quadrant', (True, False): 'in the fourth quadrant'}[(re_ > 0, im > 0)])
    s = (rf"The point \(\left({tex(re_)},\,{tex(im)}\right)\) is {where}, and \(\cos\theta = \dfrac{{a}}{{|z|}}\), "
         rf"\(\sin\theta = \dfrac{{b}}{{|z|}}\) give \(\theta = {angle_tex(t)}\).")
    record('m67_cplx_argument', a=key(re_), b=key(im))
    slips = []
    if re_ < 0 and im != 0:
        slips.append((frac_key(F(str(sp.nsimplify(sp.atan(im / re_) / PI)))), 'k67.arg_quadrant'))
    if t < 0:
        slips.append((frac_key(t + 2), 'k67.arg_range'))
    return practice(q, s, 'Place the point to see its quadrant, then use cos θ = a/|z| and sin θ = b/|z|.', 1,
                    frac_key(t), atype='pi_multiple', fmt='e.g. −3/4 (for −3π/4)', answer_slips=_slips(*slips))


@practice_kind('K8')
def cplx_quotient_alg(tier):
    while True:
        c, d = random.choice(NONUNIT + (1, -1)), random.choice(NONUNIT + (1, -1))
        if tier == I_ and random.random() < 0.5:
            a, b, form = 1, 0, 'inverse'
        elif tier == I_:
            p, q_ = random.randint(-4, 4), random.choice([v for v in range(-4, 5) if v])
            w = sp.expand((p + q_ * I) * (c + d * I))
            a, b, form = int(sp.re(w)), int(sp.im(w)), 'quotient'
        else:
            a, b, form = random.choice(NONUNIT), random.choice(NONUNIT), 'quotient'
        if abs(c) != abs(d) and (a, b) != (c, d):
            break
    z = sp.expand(sp.simplify((a + b * I) / (c + d * I)))
    m2 = c * c + d * d
    top = sp.expand((a + b * I) * (c - d * I))
    shown = rf"\dfrac{{1}}{{{cx(c, d)}}}" if form == 'inverse' else rf"\dfrac{{{cx(a, b)}}}{{{cx(c, d)}}}"
    q = rf"Write \({shown}\) in the form \(a+bi\)."
    s = (rf"Multiply the top and the bottom by the conjugate \({cx(c, -d)}\): the bottom becomes "
         rf"\({par(c)}^2+{par(d)}^2 = {m2}\) and the top \({tex(top)}\). So the number is \({tex(z)}\).")
    record('m67_cplx_quotient', a=a, b=b, c=c, d=d)
    slips = [(key(sp.expand(top / (c * c - d * d))), 'k67.conj_denominator_minus')]
    if form == 'quotient':
        slips.append((key(sp.Rational(a, c) + sp.Rational(b, d) * I), 'k67.quotient_parts'))
    return practice(q, s, 'Multiply the top and the bottom by the conjugate of the bottom.', 1, f'{key(z)}|alg',
                    atype='complex', fmt='e.g. 3/5 − (4/5)i', answer_slips=_slips(*slips))


@practice_kind('K9')
def cplx_arg_product(tier):
    while True:
        t1, t2 = random.choice([v for v in SPECIAL if v != 0]), random.choice([v for v in SPECIAL if v != 0])
        op = random.choice(('mul', 'div')) if tier == I_ else random.choice(('mul', 'div', 'pow'))
        n = random.randint(2, 5) if op == 'pow' else None
        raw = {'mul': t1 + t2, 'div': t1 - t2, 'inv': -t1, 'conj': -t1, 'pow': (n or 1) * t1}[op]
        t = reduce_angle(raw)
        if t == 0:
            continue
        if tier == D_ and op in ('mul', 'div', 'pow') and raw == t:
            continue
        if tier == I_ and raw != t and random.random() < 0.5:
            continue
        break
    given = rf"\(\arg z_1 = {angle_tex(t1)}\)" + (rf" and \(\arg z_2 = {angle_tex(t2)}\)" if op in ('mul', 'div') else '')
    what = {'mul': r'z_1z_2', 'div': r'\dfrac{z_1}{z_2}', 'inv': r'\dfrac{1}{z_1}', 'conj': r'\overline{z_1}',
            'pow': rf'z_1^{{{n}}}'}[op]
    q = rf"{given}. Find \(\arg\left({what}\right)\) in \(]-\pi,\,\pi]\), as a multiple of \(\pi\)."
    rule = {'mul': 'add the arguments', 'div': 'subtract the argument of the bottom', 'inv': 'change the sign',
            'conj': 'change the sign', 'pow': f'multiply the argument by {n}'}[op]
    def _a(v):
        return angle_tex(v) if v >= 0 else r'\left(' + angle_tex(v) + r'\right)'
    calc = {'mul': f'{angle_tex(t1)}+{_a(t2)}', 'div': f'{angle_tex(t1)}-{_a(t2)}', 'inv': f'-{_a(t1)}',
            'conj': f'-{_a(t1)}', 'pow': f'{n}\\times {_a(t1)}'}[op]
    s = (rf"For \({what}\), {rule}: \({calc}" + ('' if calc == angle_tex(raw) else rf" = {angle_tex(raw)}") + r"\)"
         + (rf", which is \({angle_tex(t)}\) in \(]-\pi,\,\pi]\)." if raw != t else '.'))
    record('m67_cplx_arg_rule', op=op, t1=frac_key(t1), **({'t2': frac_key(t2)} if op in ('mul', 'div') else {}),
           **({'n': n} if n else {}), derived=('t1', 't2'))
    slips = []
    if raw != t and op in ('mul', 'pow'):
        slips.append((frac_key(raw), 'k67.arg_not_reduced'))
    if op == 'div':
        slips.append((frac_key(reduce_angle(t1 + t2)), 'k67.exp_quot_add'))
    if op in ('inv', 'conj'):
        slips.append((frac_key(reduce_angle(t1)), 'k67.arg_sign_kept'))
    if op == 'pow':
        slips.append((frac_key(reduce_angle(t1)), 'k67.power_arg_not_multiplied'))
    return practice(q, s, 'Products add arguments, quotients subtract them, powers multiply them; then bring the '
                          'result into ]−π, π].', 1, frac_key(t), atype='pi_multiple', fmt='e.g. −3/4 (for −3π/4)',
                    answer_slips=_slips(*slips))


@practice_kind('K12')
def croot_square_exp(tier):
    rho = random.randint(2, 5)
    R = rho * rho
    t = random.choice([v for v in SPECIAL if v != 0])
    half = F(t, 2)
    root = sp.sqrt(R)
    w_tex = exp_tex(R, t)
    lead = ''
    if tier == I_:
        # the number is given in algebraic form: its exponential form first
        w_tex = tex(sp.expand(_z(R, t)))
        lead = rf"\({w_tex} = {exp_tex(R, t)}\) (modulus \({R}\), argument \({angle_tex(t)}\)). "
    q = (rf"Find the square root of \({w_tex}\) whose argument lies in \(\left]-\dfrac{{\pi}}{{2}},\,"
         rf"\dfrac{{\pi}}{{2}}\right]\), in exponential form.")
    s = lead + (rf"\(\left(re^{{i\varphi}}\right)^2 = r^2e^{{2i\varphi}}\), so \(r = \sqrt{{{R}}} = {tex(root)}\) and "
         rf"\(\varphi = \dfrac{{1}}{{2}}\times {angle_tex(t) if t > 0 else chr(92) + 'left(' + angle_tex(t) + chr(92) + 'right)'} = {angle_tex(half)}\) (the other root, with "
         rf"\(\varphi+\pi\), is outside the interval). The root is \({exp_tex(root, half)}\).")
    record('m67_sqroot_exp', R=R, t=frac_key(t), derived=('t', 'R') if tier == I_ else ('t',))
    slips = _slips((exp_key(root, t), 'k67.sqroot_arg_not_halved'),
                   (exp_key(sp.Rational(R, 2), half), 'k67.sqroot_mod_halved'))
    return practice(q, s, 'Take the square root of the modulus and halve the argument.', 1, f'{exp_key(root, half)}|exp',
                    atype='complex', fmt='e.g. 3e^(iπ/6)', answer_slips=slips)


def _exp_opt(r, t):
    return rf"\({exp_tex(r, t)}\)"


@mcq_kind('K13')
def croot_unity_which(tier):
    while True:
        n = random.choice((3, 4, 6) if tier == F_ else (5, 6, 8))
        k = random.choice([v for v in range(1, n) if v % 2])
        t = reduce_angle(F(2 * k, n))
        forgot = reduce_angle(F(k, n))
        wrong_n = reduce_angle(F(2 * k, n + 1))
        texts = {_exp_opt(1, t): None, _exp_opt(1, forgot): 'k67.unity_forgot_2',
                 _exp_opt(1, wrong_n): 'k67.unity_wrong_n', _exp_opt(2, t): 'k67.unity_modulus'}
        if len(texts) == 4 and (forgot * n) % 2 != 0 and (wrong_n * n) % 2 != 0:
            break
    right = _exp_opt(1, t)
    order = list(texts)
    random.shuffle(order)
    o, letter = _fixed(order, right, {k_: v for k_, v in texts.items() if v})
    q = rf"Which of these numbers is a solution of \(z^{{{n}}} = 1\)?"
    s = (rf"The solutions are \(e^{{\frac{{2k\pi i}}{{{n}}}}}\): modulus 1 and argument a multiple of "
         rf"\(\dfrac{{2\pi}}{{{n}}}\). \({exp_tex(1, t)}\) has argument \({angle_tex(t)}\), and "
         rf"\({n}\times {angle_tex(t)}\) is a multiple of \(2\pi\). Answer: <strong>{letter}</strong>")
    record('m67_unity_which', n=n, k=k, derived=('k',))
    return q, s, 'zⁿ = 1 needs modulus 1 and n × the argument a multiple of 2π.', 1, o, letter


@practice_kind('K16')
def croot_solve(tier):
    while True:
        n = random.choice((2, 3)) if tier == I_ else random.choice((3, 4, 6))
        rho = random.randint(1, 3)
        R = rho ** n
        theta0 = F(random.randint(-11, 12), 12)          # the solutions stay on multiples of π/12
        phi = reduce_angle(n * theta0)
        if phi == 0:
            continue
        args = [reduce_angle((phi + 2 * j) / n) for j in range(n)]
        k = random.randint(1, n - 1)
        target = args[k]
        lo = F(math.floor(target * 4), 4)             # a quarter-turn window in units of π
        hi = lo + F(1, 2) if n <= 3 else lo + F(1, 4)
        inside = [a for a in args if lo <= a < hi]
        if len(inside) == 1 and lo >= -1 and hi <= 1:
            break
    w_tex = exp_tex(R, phi) if tier == I_ else tex(sp.expand(_z(R, phi)))      # difficult: convert the number first
    q = (rf"Solve \(z^{{{n}}} = {w_tex}\). Give the solution whose argument lies in "
         rf"\(\left[{angle_tex(lo)},\,{angle_tex(hi)}\right[\), in exponential form.")
    root_tex = rf"\sqrt{{{R}}}" if n == 2 else rf"\sqrt[{n}]{{{R}}}"
    s = ('' if tier == I_ else rf"\({w_tex} = {exp_tex(R, phi)}\). ") + (rf"The solutions are \(re^{{i\frac{{\varphi+2k\pi}}{{n}}}}\) with \(r = {root_tex} = {rho}\), "
         rf"\(\varphi = {angle_tex(phi)}\) and \(k = 0\) to \({n - 1}\); their arguments in \(]-\pi,\,\pi]\) are "
         + ', '.join(rf"\({angle_tex(a)}\)" for a in sorted(args)) + rf". Only \({angle_tex(target)}\) is in the interval: "
         rf"\(z = {exp_tex(rho, target)}\).")
    record('m67_root_solve', n=n, R=R, phi=frac_key(phi), lo=frac_key(lo), hi=frac_key(hi),
           derived=('phi', 'lo', 'hi') + (('R',) if tier == D_ else ()))
    slips = _slips((exp_key(R, target) if R != rho else None, 'k67.root_mod_unchanged'),
                   (exp_key(rho, args[0]) if args[0] != target else None, 'k67.root_first_solution'))
    return practice(q, s, 'Modulus: the nth root of |a|. Arguments: (φ + 2kπ)/n for k = 0, 1, ..., n − 1.', 1,
                    f'{exp_key(rho, target)}|exp', atype='complex', fmt='e.g. 2e^(i3π/4)', answer_slips=slips)


@practice_kind('K17')
def croot_angle(tier):
    n = random.choice((3, 4, 5, 6, 8))
    phi = random.choice([v for v in SPECIAL if v != 0])
    R = random.choice((1, 8, 16, 27, 32))
    ask = random.choice(('gap', 'first')) if tier == F_ else 'kth'
    if ask == 'kth':
        # a later solution: (φ + 2kπ)/n, brought into ]−π, π]
        while True:
            k = random.randint(1, n - 1)
            raw = (phi + 2 * k) / F(n)
            if reduce_angle(raw) != raw or random.random() < 0.4:
                break
        ans = reduce_angle(raw)
        slip = (frac_key(raw) if raw != ans else None, 'k67.arg_not_reduced')
        q = (rf"Find the argument, in \(]-\pi,\,\pi]\), of the solution of \(z^{{{n}}} = {exp_tex(R, phi)}\) given by "
             rf"\(k = {k}\) in \(z_k = re^{{i\frac{{\varphi+2k\pi}}{{n}}}}\), as a multiple of \(\pi\).")
        s = (rf"For \(k = {k}\) the argument is \(\dfrac{{\varphi+{2 * k}\pi}}{{{n}}} = \dfrac{{{angle_tex(phi + 2 * k)}}}{{{n}}} = "
             rf"{angle_tex(raw)}\)" + (rf", which is \({angle_tex(ans)}\) in \(]-\pi,\,\pi]\)." if raw != ans else '.'))
        record('m67_root_angle', n=n, R=R, phi=frac_key(phi), ask=ask, k=k, derived=('phi',))
        return practice(q, s, 'The arguments are (φ + 2kπ)/n; bring the result into ]−π, π].', 1, frac_key(ans),
                        atype='pi_multiple', fmt='e.g. 2/5 (for 2π/5)', answer_slips=_slips(slip))
    if ask == 'gap':
        ans, slip = F(2, n), (frac_key(F(1, n)), 'k67.unity_forgot_2')
        q = (rf"The solutions of \(z^{{{n}}} = {exp_tex(R, phi)}\) are drawn in the complex plane. Find the angle between "
             rf"two consecutive solutions, seen from O, as a multiple of \(\pi\).")
        s = (rf"The \({n}\) solutions are spread evenly round a circle: the angle between neighbours is "
             rf"\(\dfrac{{2\pi}}{{{n}}} = {angle_tex(F(2, n))}\).")
    else:
        ans, slip = F(phi, n), (frac_key(phi), 'k67.root_arg_not_divided')
        q = (rf"Find the argument of the solution of \(z^{{{n}}} = {exp_tex(R, phi)}\) given by \(k = 0\) in "
             rf"\(z_k = re^{{i\frac{{\varphi+2k\pi}}{{n}}}}\), as a multiple of \(\pi\).")
        s = rf"For \(k = 0\) the argument is \(\dfrac{{\varphi}}{{n}} = \dfrac{{{angle_tex(phi)}}}{{{n}}} = {angle_tex(ans)}\)."
    record('m67_root_angle', n=n, R=R, phi=frac_key(phi), ask=ask, derived=('phi',))
    return practice(q, s, 'The arguments are (φ + 2kπ)/n: they start at φ/n and go up by 2π/n.', 1, frac_key(ans),
                    atype='pi_multiple', fmt='e.g. 2/5 (for 2π/5)', answer_slips=_slips(slip))


@practice_kind('K19')
def croot_shifted(tier):
    while True:
        n = random.choice((3, 4, 6))
        rho = random.choice((1, 2))
        R = rho ** n
        phi = random.choice((F(0), F(1), F(1, 2), F(-1, 2)))
        if F(phi, n).denominator not in (1, 2, 3, 4, 6, 12):
            continue
        c = random.randint(-3, 3) + random.randint(-3, 3) * I
        ws = [sp.expand(_z(rho, reduce_angle((phi + 2 * j) / n))) for j in range(n)]
        zs = [sp.expand(c + w) for w in ws]
        best = max(zs, key=lambda v: float(sp.re(v)))
        if sum(1 for v in zs if abs(float(sp.re(v - best))) < 1e-9) == 1 and c != 0:
            break
    a_tex = exp_tex(R, phi) if phi not in (0, 1) else tex(_z(R, phi))
    zc = tex(sp.Symbol('z') - c)                     # z − c written out: z − 3 − i, z + 2 + 2i
    q = (rf"Solve \(\left({zc}\right)^{{{n}}} = {tex(sp.expand(_z(R, phi)))}\) and give the solution "
         rf"with the largest real part, in the form \(a+bi\).")
    w_best = sp.expand(best - c)
    s = (rf"Put \(w = {zc}\): \(w^{{{n}}} = {a_tex}\) has the solutions \({rho}e^{{i\frac{{\varphi+2k\pi}}"
         rf"{{{n}}}}}\), the vertices of a regular polygon centred at O. Then \(z = {tex(c)}+w\): the polygon moves to "
         rf"the centre \({tex(c)}\). The largest real part comes from \(w = {tex(w_best)}\): \(z = {tex(c)}+\left({tex(w_best)}\right) = "
         rf"{tex(best)}\).")
    record('m67_root_shift', n=n, R=R, phi=frac_key(phi), c=key(c), derived=('phi',))
    return practice(q, s, 'Solve for w = z − c first, then add c to every solution.', 1, f'{key(best)}|alg',
                    atype='complex', fmt='e.g. 3 + i', answer_slips=_slips((key(w_best), 'k67.shift_forgotten')))


@practice_kind('K21')
def seq_arith_rank(tier):
    while True:
        d = random.choice(NONUNIT + (7, 8, 9, -7))
        n = random.randint(12, 60)
        if tier == I_:
            u1 = random.randint(-20, 30)
            value = u1 + (n - 1) * d
            q = (rf"An arithmetic sequence has \(u_1 = {u1}\) and common difference \(d = {d}\). Which term is equal to "
                 rf"\({value}\)? Give its position \(n\) in the sequence.")
            s = (rf"\(u_n = {u1}+(n-1)\times {par(d)} = {value}\) gives \(n-1 = \dfrac{{{value}-{par(u1)}}}{{{d}}} = {n - 1}\), "
                 rf"so \(n = {n}\).")
            record('m67_arith_rank', u1=u1, d=d, value=value)
            break
        p = random.randint(2, 6)
        steps = random.randint(3, 8)
        up = random.randint(-20, 30)
        uq = up + steps * d
        u1 = up - (p - 1) * d
        value = u1 + (n - 1) * d
        if n > p + steps:
            q = (rf"An arithmetic sequence has \(u_{{{p}}} = {up}\) and \(u_{{{p + steps}}} = {uq}\). Which term is equal "
                 rf"to \({value}\)? Give its position \(n\) in the sequence.")
            s = (rf"\(d = \dfrac{{{uq}-{par(up)}}}{{{steps}}} = {d}\). From \(u_{{{p}}}\): \(n-{p} = "
                 rf"\dfrac{{{value}-{par(up)}}}{{{d}}} = {n - p}\), so \(n = {n}\).")
            record('m67_arith_rank', p=p, up=up, q=p + steps, uq=uq, value=value)
            break
    return practice(q, s, 'Solve uₙ = the value for n: count the steps from a known term.', 1, str(n), atype='number',
                    answer_slips=_slips((str(n - 1), 'k67.arith_steps')))


def P_lin(a, b):
    head = ('' if a == 1 else '-' if a == -1 else str(a)) + 'n'
    return head + (f'{b:+d}' if b else '')


@mcq_kind('K23')
def seq_type(tier):
    kind = random.choice(('arith', 'geom', 'neither'))
    a = random.choice((2, 3, 4, 5, -3, 7))
    b = random.randint(-9, 9)
    q0 = random.choice((2, 3, -2, F(1, 2)))
    if tier == F_:
        u0 = random.randint(1, 9)
        if kind == 'arith':
            terms = [u0 + j * a for j in range(5)]
        elif kind == 'geom':
            terms = [u0 * q0 ** j for j in range(5)]
        else:
            terms = random.choice(([j * j + u0 for j in range(1, 6)], [u0 + j * (j + 1) // 2 for j in range(5)],
                                   [u0 * j + j * j for j in range(1, 6)]))
        shown = ', '.join(frac_tex(F(t_)) for t_ in terms) + r', \ldots'
        q = rf"A sequence starts \({shown}\). Is it arithmetic, geometric or neither?"
        record('m67_seq_type', terms=','.join(frac_key(F(t_)) for t_ in terms))
    else:
        if kind == 'arith':
            u_tex, terms = rf"u_n = {P_lin(a, b)}", [a * n + b for n in range(1, 6)]
            rec = {'form': 'lin', 'a': a, 'b': b}
        elif kind == 'geom':
            c = random.choice((2, 3, 5))
            q_tex = frac_tex(F(q0)) if F(q0) > 0 and F(q0).denominator == 1 else r'\left(' + frac_tex(F(q0)) + r'\right)'
            u_tex, terms = rf"u_n = {c}\times {q_tex}^{{n}}", [c * F(q0) ** n for n in range(1, 6)]
            rec = {'form': 'geo', 'c': c, 'q': frac_key(q0)}
        else:
            if random.random() < 0.5:
                c = random.choice((1, 2, 3))
                u_tex, terms = rf"u_n = {'' if c == 1 else c}n^2{b:+d}" if b else rf"u_n = {'' if c == 1 else c}n^2", \
                    [c * n * n + b for n in range(1, 6)]
                rec = {'form': 'square', 'c': c, 'b': b}
            else:
                u_tex, terms = rf"u_n = 2^{{n}}{b:+d}" if b else r"u_n = 2^{n}+1", \
                    [2 ** n + (b or 1) for n in range(1, 6)]
                rec = {'form': 'power_plus', 'b': b or 1}
        q = rf"The sequence is given by \({u_tex}\) for \(n\geq 1\). Is it arithmetic, geometric or neither?"
        record('m67_seq_type', **rec, derived=tuple(k for k in rec if k not in ('form',)))
    right = {'arith': 'Arithmetic', 'geom': 'Geometric', 'neither': 'Neither'}[kind]
    texts = ['Arithmetic', 'Geometric', 'Neither']
    notes = {'Arithmetic': 'k67.seq_check_difference', 'Geometric': 'k67.seq_check_ratio',
             'Neither': 'k67.seq_check_both'}
    o, letter = _fixed(texts, right, notes)
    diffs = [F(terms[j + 1]) - F(terms[j]) for j in range(3)]
    s = ("The differences are " + ', '.join(rf"\({frac_tex(v)}\)" for v in diffs)
         + (" (all the same)" if len(set(diffs)) == 1 else " (not all the same)"))
    if all(F(t_) != 0 for t_ in terms[:4]):
        ratios = [F(terms[j + 1]) / F(terms[j]) for j in range(3)]
        s += "; the ratios are " + ', '.join(rf"\({frac_tex(v)}\)" for v in ratios) + (
            " (all the same)" if len(set(ratios)) == 1 else " (not all the same)")
    s += f". So it is {right.lower()}. Answer: <strong>{letter}</strong>"
    return q, s, 'Arithmetic: the same difference each time. Geometric: the same ratio each time.', 1, o, letter


@practice_kind('K27')
def seq_threshold(tier):
    c0 = random.choice((1000, 2000, 5000, 800, 1500))
    if tier == D_ and random.random() < 0.6:
        # two investments: when does the faster-growing one first overtake the other
        while True:
            ca, ta = random.choice((1000, 2000, 3000)), F(random.choice(('4', '5', '6', '3.5')))
            cb, tb = ca + random.choice((500, 1000, 1500)), F(random.choice(('1', '1.5', '2', '2.5')))
            qa, qb = 1 + ta / 100, 1 + tb / 100
            n, va, vb = 0, F(ca), F(cb)
            while va <= vb:
                n, va, vb = n + 1, va * qa, vb * qb
            exact_n = math.log(cb / ca) / math.log(float(qa / qb))
            if 3 <= n <= 60 and abs(exact_n - round(exact_n)) > 0.02:
                break
        q = (rf"Account A starts at \({ca}\) € and earns \({_dec(ta)}\) % compound interest a year; account B starts at "
             rf"\({cb}\) € and earns \({_dec(tb)}\) % a year. After how many whole years is A first worth more than B?")
        s = (rf"Solve \({ca}\times {_dec(qa)}^{{n}} > {cb}\times {_dec(qb)}^{{n}}\): \(\left(\dfrac{{{_dec(qa)}}}{{{_dec(qb)}}}\right)^n"
             rf" > \dfrac{{{cb}}}{{{ca}}}\), so \(n > \dfrac{{\ln({cb}/{ca})}}{{\ln({_dec(qa)}/{_dec(qb)})}}\approx "
             rf"{rounded(exact_n, 2)}\). The first whole number is \(n = {n}\).")
        record('m67_seq_threshold', kind='overtake', c0=ca, t=_dec(ta), cb=cb, tb=_dec(tb))
        slip = math.floor(exact_n)
        return practice(q, s, 'Write both values after n years, make A bigger than B, and solve with ln.', 1, str(n),
                        atype='number', answer_slips=_slips((str(slip) if slip != n else None, 'k67.threshold_not_rounded_up')))
    if tier == I_:
        t = F(random.choice(('2', '2.5', '3', '4', '5', '6', '1.5')))
        mult = random.choice((2, 3))
        target = c0 * mult
        qf = 1 + t / 100
        n = 0
        while c0 * qf ** n < target:
            n += 1
        q = (rf"\({c0}\) € is invested at \({_dec(t)}\) % compound interest a year. After how many whole years is the capital "
             rf"first at least {'double' if mult == 2 else 'three times'} its starting value?")
        s = (rf"Solve \({c0}\times {_dec(qf)}^{{n}}\geq {target}\): \(n\geq\dfrac{{\ln {mult}}}{{\ln {_dec(qf)}}}\approx "
             rf"{rounded(math.log(mult) / math.log(float(qf)), 2)}\), so the first whole number is \(n = {n}\).")
        record('m67_seq_threshold', kind='grow', c0=c0, t=_dec(t), target=target, derived=('target',))
        exact_n = math.log(mult) / math.log(float(qf))
    else:
        t = F(random.choice((5, 8, 10, 12, 15, 20)))
        level = random.choice((F(1, 2), F(1, 4), F(1, 10), F(1, 5)))
        target = c0 * level
        qf = 1 - t / 100
        n = 0
        while c0 * qf ** n >= target:
            n += 1
        q = (rf"A machine bought for \({c0}\) € loses \({_dec(t)}\) % of its value each year. After how many whole years is "
             rf"its value first below \({_dec(target)}\) €?")
        s = (rf"Solve \({c0}\times {_dec(qf)}^{{n}} < {_dec(target)}\): since \(\ln {_dec(qf)} < 0\), "
             rf"\(n > \dfrac{{\ln {_dec(level)}}}{{\ln {_dec(qf)}}}\approx {rounded(math.log(float(level)) / math.log(float(qf)), 2)}\), "
             rf"so the first whole number is \(n = {n}\).")
        record('m67_seq_threshold', kind='decay', c0=c0, t=_dec(t), target=_dec(target))
        exact_n = math.log(float(level)) / math.log(float(qf))
    slip = math.floor(exact_n)
    return practice(q, s, 'Solve with ln, then take the first whole number that passes the level.', 1, str(n),
                    atype='number', answer_slips=_slips((str(slip) if slip != n else None, 'k67.threshold_not_rounded_up')))


def _dec(v):
    from decimal import Decimal
    v = F(v)
    return format((Decimal(v.numerator) / Decimal(v.denominator)).normalize(), 'f')


@mcq_kind('K29')
def seq_simple_or_compound(tier):
    c0 = random.choice((1000, 2000, 5000, 4000))
    t = F(random.choice((2, 3, 4, 5, 10)))
    kind = random.choice(('simple', 'compound'))
    years = list(range(0, 5))
    vals = [c0 * (1 + n * t / 100) if kind == 'simple' else c0 * (1 + t / 100) ** n for n in years]
    shown = [rounded(v, 2) for v in vals]
    table = table_html([('Year',) + tuple(years), ('Value (€)',) + tuple(shown)])
    texts = ['Simple interest: the same amount is added each year',
             'Compound interest: the value is multiplied by the same number each year',
             'Neither: the yearly changes follow no rule']
    right = texts[0] if kind == 'simple' else texts[1]
    notes = {texts[0]: 'k67.seq_check_difference', texts[1]: 'k67.seq_check_ratio', texts[2]: 'k67.seq_check_both'}
    o, letter = _fixed(texts, right, notes)
    q = f"The table shows the value of an account at the end of each year. Which kind of interest does it earn?{table}"
    if kind == 'simple':
        s = (rf"Each year adds the same amount, \({rounded(vals[1] - vals[0], 2)}\) €: simple interest at "
             rf"\({_dec(t)}\) %. Answer: <strong>{letter}</strong>")
    else:
        s = (rf"The amount added grows each year, but each value is the one before times \({_dec(1 + t / 100)}\): compound "
             rf"interest at \({_dec(t)}\) %. Answer: <strong>{letter}</strong>")
    record('m67_simple_compound', values=','.join(_dec(v) for v in vals))
    return q, s, 'Subtract consecutive values (the same: simple) or divide them (the same: compound).', 1, o, letter


def _lin_k(a, b):
    head = ('' if a == 1 else '-' if a == -1 else str(a)) + 'k'
    return f'({head}{b:+d})' if b else f'({head})'


@mcq_kind('K31')
def sum_sigma_read(tier):
    while True:
        if tier == F_:
            a, b = random.choice((2, 3, 4, 5, 7)), random.randint(-4, 6)
            p = random.choice((0, 1))
            m = p + random.randint(6, 12)
            term = lambda k, a=a, b=b: a * k + b          # noqa: E731
            body = lambda sh=0, a=a, b=b: _lin_k(a, b + a * sh)     # noqa: E731
            form = ('lin', a, b)
        else:
            c, qq = random.choice((1, 2, 3, 5)), random.choice((2, 3))
            p = 0
            m = random.randint(4, 7)
            term = lambda k, c=c, qq=qq: c * qq ** k      # noqa: E731
            body = lambda sh=0, c=c, qq=qq: (rf"{c * qq ** sh}\cdot {qq}^{{k}}" if c * qq ** sh != 1 else rf"{qq}^{{k}}")  # noqa: E731
            form = ('geo', c, qq)
        terms = [term(k) for k in range(p, m + 1)]
        right = rf"\({_sigma(p, m, body())}\)"
        opts = {right: None, rf"\({_sigma(p, m - 1, body())}\)": 'k67.count_off_by_one',
                rf"\({_sigma(p, m + 1, body())}\)": 'k67.count_off_by_one',
                rf"\({_sigma(p, m, body(1))}\)": 'k67.sigma_term_shift'}
        if len(opts) == 4:
            break
    shown = '+'.join(str(t_) for t_ in terms[:3]) + r'+\cdots+' + str(terms[-1])
    order = list(opts)
    random.shuffle(order)
    o, letter = _fixed(order, right, {k_: v for k_, v in opts.items() if v})
    q = rf"Which expression is equal to the sum \({shown}\)?"
    s = (rf"Check the first term (put \(k = {p}\)), the last term (put \(k = {m}\)) and the step: \({_sigma(p, m, body())}\) "
         rf"gives exactly these {len(terms)} terms. Answer: <strong>{letter}</strong>")
    record('m67_sigma_read', terms=','.join(map(str, terms)))
    return q, s, 'Put the first and the last value of k into the general term, and count the terms.', 1, o, letter


def _kind_text(kind, first, step):
    if kind == 'arith':
        return f'An arithmetic sum: first term {_dec(F(first))}, difference {_dec(F(step))}'
    return f'A geometric sum: first term {_dec(F(first))}, ratio {_dec(F(step))}'


@mcq_kind('K35')
def sum_which_kind(tier):
    u1 = random.choice((24000, 30000, 18000, 36000, 42000))          # a yearly salary
    n = random.randint(5, 15)
    form = 'fixed' if tier == F_ else 'percent'       # a percentage rise needs the ratio 1 + p/100: one more step
    if form == 'fixed':
        step = random.choice((500, 600, 1200, 1500, 100, 50))
        while step >= u1:
            step //= 10
        q = (rf"A salary is \({u1}\) € in the first year and rises by \({step}\) € each year. Which sum gives the total paid "
             rf"over \({n}\) years?")
        right = _kind_text('arith', u1, step)
        notes = {_kind_text('geom', u1, step): 'k67.sum_kind_fixed', _kind_text('arith', u1 + step, step): 'k67.sum_first_term'}
        s = rf"The same amount is added each year: an arithmetic sum with first term \({u1}\) and difference \({step}\)."
    else:
        p_ = F(random.choice(('2', '2.5', '3', '4', '1.5')))
        step = 1 + p_ / 100
        q = (rf"A salary is \({u1}\) € in the first year and rises by \({_dec(p_)}\) % each year. Which sum gives the total "
             rf"paid over \({n}\) years?")
        right = _kind_text('geom', u1, step)
        notes = {_kind_text('geom', u1, p_): 'k67.percent_as_ratio', _kind_text('arith', u1, p_): 'k67.sum_kind_percent',
                 _kind_text('geom', u1, p_ / 100): 'k67.percent_as_ratio'}
        s = (rf"Each year multiplies the salary by \(1+\dfrac{{{_dec(p_)}}}{{100}} = {_dec(step)}\): a geometric sum with "
             rf"first term \({u1}\) and ratio \({_dec(step)}\).")
    texts = [right] + [t_ for t_ in notes if t_ != right]
    random.shuffle(texts)
    o, letter = _fixed(texts, right, notes)
    record('m67_sum_kind', form=form, u1=u1, n=n, **({'p': _dec(p_)} if form == 'percent' else {'step': step}))
    return q, s + f" Answer: <strong>{letter}</strong>", 'A fixed rise: arithmetic. A percentage rise: geometric, ratio 1 + p/100.', 1, o, letter


@practice_kind('K38')
def sum_find_n(tier):
    if random.random() < 0.5:
        a, d = random.randint(2, 20), random.randint(2, 9)
        target = random.randint(200, 2000)
        n, total = 0, 0
        while total <= target:
            n += 1
            total += a + (n - 1) * d
        q = (rf"\(S_n\) is the sum of the first \(n\) terms of the arithmetic sequence with \(u_1 = {a}\) and \(d = {d}\). "
             rf"Find the smallest \(n\) for which \(S_n > {target}\).")
        s = (rf"\(S_n = \dfrac{{n}}{{2}}\left(2\times {a}+(n-1)\times {d}\right)\). Then \(S_{{{n - 1}}} = "
             rf"{total - (a + (n - 1) * d)}\leq {target}\) and \(S_{{{n}}} = {total} > {target}\), so \(n = {n}\).")
        record('m67_sum_find_n', kind='arith', a=a, d=d, target=target)
    else:
        a, qq = random.randint(1, 5), random.choice((2, 3, F(3, 2)))
        target = random.choice((500, 1000, 2000, 10000))
        n, total = 0, F(0)
        while total <= target:
            n += 1
            total += a * F(qq) ** (n - 1)
        prev = total - a * F(qq) ** (n - 1)
        q = (rf"\(S_n\) is the sum of the first \(n\) terms of the geometric sequence with \(u_1 = {a}\) and "
             rf"\(q = {frac_tex(F(qq))}\). Find the smallest \(n\) for which \(S_n > {target}\).")
        q_par = frac_tex(F(qq)) if F(qq).denominator == 1 else r'\left(' + frac_tex(F(qq)) + r'\right)'
        s = (rf"\(S_n = {a}\times\dfrac{{{q_par}^{{n}}-1}}{{{frac_tex(F(qq))}-1}}\). Then \(S_{{{n - 1}}}\approx "
             rf"{rounded(prev, 2)}\leq {target}\) and \(S_{{{n}}}\approx {rounded(total, 2)} > {target}\), so \(n = {n}\).")
        record('m67_sum_find_n', kind='geom', a=a, q=frac_key(F(qq)), target=target)
    return practice(q, s, 'Work out S_n for successive n (or solve with the formula) and take the first n that passes.',
                    1, str(n), atype='number', answer_slips=_slips((str(n - 1), 'k67.threshold_not_rounded_up')))
