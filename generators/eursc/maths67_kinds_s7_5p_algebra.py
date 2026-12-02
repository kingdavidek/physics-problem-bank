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
    op = random.choice(('add', 'sub') if tier == F_ else ('add', 'sub', 'mul'))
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
    while True:
        if tier == F_:
            a, b = random.choice(_PYTHAGOREAN)
            if random.random() < 0.5:
                a, b = b, a
        elif tier == I_:
            a, b = random.randint(1, 6), random.randint(1, 6)
        else:
            g = random.randint(2, 4)
            a, b = g * random.randint(1, 4), g * random.randint(1, 4)
        a, b = a * random.choice((1, -1)), b * random.choice((1, -1))
        n = a * a + b * b
        k, t = _root_text(n)
        whole = math.isqrt(n) ** 2 == n
        if (tier == F_) == whole and (tier != D_ or '*' in k):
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
    if tier == F_:
        r, t = random.choice((2, 3, 4)), random.choice((F(0), F(1, 2), F(1), F(-1, 2), F(1, 3), F(1, 6)))
    elif tier == I_:
        r, t = random.randint(1, 4), random.choice([a for a in SPECIAL if a not in (0, 1)])
    else:
        r = random.choice((sp.sqrt(2), 2 * sp.sqrt(2), sp.sqrt(3), 2 * sp.sqrt(3)))
        t = random.choice([F(k, d) for d, ks in ((4, (-3, -1, 1, 3)), (6, (-5, -1, 1, 5)), (3, (-2, -1, 1, 2)))
                           for k in ks])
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
    while True:
        if tier == I_:
            r, t = random.randint(1, 4), random.choice([a for a in SPECIAL if a != 0])
        else:
            r = random.choice((sp.sqrt(2), 2 * sp.sqrt(2), 2 * sp.sqrt(3), 4, 6))
            t = random.choice([a for a in SPECIAL if a != 0])
        z = _z(r, t)
        re_, im = sp.re(z), sp.im(z)
        if re_ != 0 or tier == D_:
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
    n = random.randint(3, 6) if tier == I_ else random.randint(6, 12)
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
    top = {F_: 3, I_: 5, D_: 7}[tier]
    x = random.randint(1, top)
    y = random.choice([v for v in range(-top, top + 1) if v])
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
        n = random.choice((2, 3, 4))
        R = random.choice([v for v in (2, 3, 5, 6, 4, 8, 12) if round(v ** (1 / n)) ** n != v])
        t = random.choice([a for a in SPECIAL if a != 0])
        a_tex, a_key = exp_tex(R, t), key(_z(R, t))
    root = sp.root(R, n)
    q = rf"Find the modulus of the solutions of \(z^{{{n}}} = {a_tex}\). Give the exact value."
    s = (rf"\(|z|^{{{n}}} = |{a_tex}| = {R}\), so every solution has modulus \(\sqrt[{n}]{{{R}}} = {tex(root)}\).")
    record('m67_root_modulus', n=n, a=a_key)
    slips = _slips((frac_key(F(R, n)), 'k67.root_mod_divide'), (str(R), 'k67.root_mod_unchanged'))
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
    while True:
        p, steps = random.randint(2, 6), random.randint(3, 6)
        d = F(random.choice(NONUNIT)) if tier == I_ else F(random.choice((1, 3, 5, -1, -3)), random.choice((2, 4)))
        up = random.randint(-10, 30)
        uq = up + steps * d
        n = p + steps + random.randint(4, 15)
        value = up + (n - p) * d
        if uq.denominator == 1 and value.denominator == 1 or tier == D_:
            break
    qi = p + steps
    q = (rf"An arithmetic sequence has \(u_{{{p}}} = {up}\) and \(u_{{{qi}}} = {frac_tex(uq)}\). Find \(u_{{{n}}}\).")
    s = (rf"From \(u_{{{p}}}\) to \(u_{{{qi}}}\) there are {steps} steps: \(d = \dfrac{{{frac_tex(uq)}-({up})}}{{{steps}}}"
         rf" = {frac_tex(d)}\). Then \(u_{{{n}}} = u_{{{p}}}+{n - p}d = {frac_tex(value)}\).")
    record('m67_arith_two', p=p, up=up, q=qi, uq=frac_key(uq), n=n)
    wrong_d = (uq - up) / (steps + 1)
    slips = _slips((frac_key(up + (n - p) * wrong_d), 'k67.arith_steps'))
    return practice(q, s, 'Count the steps between the two terms to find d.', 1, frac_key(value),
                    atype='fraction' if tier == D_ else 'number', fmt='e.g. 17 or 35/2' if tier == D_ else None,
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
        p, steps = random.randint(1, 4), random.choice((2, 3))
        qr = F(random.choice((2, 3))) if tier == I_ else random.choice((F(1, 2), F(2, 3), F(3, 2), F(1, 3)))
        up = F(random.choice((2, 3, 4, 5, 6, 8, 9, 12, 16, 27, 54, 81, 162)))
        uq = up * qr ** steps
        n = p + steps + random.randint(1, 3)
        value = up * qr ** (n - p)
        if uq.denominator == 1 and up.denominator == 1 and (tier == D_ or value.denominator == 1) and uq <= 2000:
            break
    qi = p + steps
    q = (rf"A geometric sequence of positive terms has \(u_{{{p}}} = {up}\) and \(u_{{{qi}}} = {uq}\). "
         rf"Find \(u_{{{n}}}\).")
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
    form = random.choice(('small', 'arith') if tier == F_ else ('small', 'big') if tier == I_ else ('neg', 'big'))
    a = random.randint(-6, 9)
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
    return practice(q, s, 'Decide what qⁿ does: it tends to 0 if −1 < q < 1, and to +∞ if q > 1.', 1, limit,
                    atype='limit', fmt='e.g. 5 or +∞', answer_slips=slips)


_TENDS = {'0': 'It tends to 0', 'oo': 'It tends to +∞', '-oo': 'It tends to −∞'}


@mcq_kind('K25')
def seq_compared_growth(tier):
    form = random.choice(('lin_over_geo', 'geo_over_lin') if tier == I_ else
                         ('lin_over_geo', 'geo_over_lin', 'lin_times_small_geo'))
    p, r = random.randint(2, 9), random.randint(1, 12)
    if form == 'lin_times_small_geo':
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
    return q, s, 'A geometric sequence with q > 1 grows faster than any arithmetic one.', 1, o, letter


@practice_kind('K26')
def seq_interest(tier):
    c0 = random.choice((500, 800, 1000, 1500, 2000, 2500, 3000, 5000))
    t = F(random.choice((2, 3, 4, 5))) if tier == F_ else F(random.choice(('1.5', '2.5', '3.5', '4.2', '1.8')))
    n = random.randint(3, 15)
    kind = random.choice(('simple', 'compound')) if tier == F_ else ('compound' if tier == I_ else 'difference')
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


_DECAY = (('A medicine in the blood', 'mg', 'hour'), ('The value of a car', '€', 'year'),
          ('A radioactive sample', 'g', 'day'), ('The mass of a melting block of ice', 'kg', 'hour'))


@practice_kind('K28')
def seq_decay(tier):
    what, unit, period = random.choice(_DECAY)
    a0 = random.choice((200, 300, 500, 800, 1200, 2000))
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
        q = rf"How many terms does the sum \({a}+{a + d}+{a + 2 * d}+\cdots+{last}\) have?"
        s = rf"The terms go up by {d}: \({a}+(n-1)\times {d} = {last}\) gives \(n-1 = {n - 1}\), so \(n = {n}\)."
        record('m67_count_list', derived=('d',), a=a, d=d, last=last)
        value, slip = n, n - 1
    return practice(q, s, 'Last minus first, then add 1.', 1, str(value), atype='number',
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
    q = rf"Find the limit of the sums \({a}{'+' if t2 > 0 else '-'}{frac_tex(abs(t2))}{'+' if t3 > 0 else '-'}{frac_tex(abs(t3))}+\cdots\)"
    s = (rf"The terms form a geometric sequence with first term \({a}\) and \(q = {frac_tex(qr)}\), between −1 and 1. "
         rf"The limit is \(\dfrac{{{a}}}{{1-\left({frac_tex(qr)}\right)}} = {frac_tex(value)}\).")
    q += '.'
    record('m67_geom_sum_limit', a=str(a), t2=frac_key(t2), t3=frac_key(t3))
    slips = _slips((frac_key(a / (1 + qr)), 'k67.sum_limit_sign'))
    return practice(q, s, 'Find q from two terms; if −1 < q < 1 the limit is first term ÷ (1 − q).', 1,
                    frac_key(value), atype='fraction', fmt='e.g. 18 or 27/2', answer_slips=slips)


@practice_kind('K36')
def sum_total(tier):
    kind = random.choice(('amount', 'percent'))
    s0 = random.choice((1800, 2000, 2200, 2500, 3000))
    n = random.randint(6, 12) if tier == I_ else random.randint(12, 24)
    if kind == 'amount':
        step = random.choice((20, 25, 40, 50, 60))
        value = F(n * s0) + F(step * n * (n - 1), 2)
        q = (rf"A monthly wage starts at {s0} € and rises by {step} € each month. Find the total paid over the first "
             rf"{n} months, in euros to 2 decimal places.")
        last = s0 + (n - 1) * step
        s = (rf"The wages form an arithmetic sequence from {s0} to \({s0}+{n - 1}\times {step} = {last}\): the total is "
             rf"\(\dfrac{{{n}\,({s0}+{last})}}{{2}} = {rounded(value, 2)}\) €.")
        record('m67_total_amount', s0=s0, step=step, n=n)
        wrong = F(n * s0) + F(step * n * (n + 1), 2)
        slips = _slips((rounded_key(rounded(wrong, 2)), 'k67.count_off_by_one'))
    else:
        t = F(random.choice(('1', '1.5', '2', '0.5', '2.5')))
        qf = 1 + t / 100
        value = s0 * (qf ** n - 1) / (qf - 1)
        t_txt = rounded(t, 1).rstrip('0').rstrip('.')
        q = (rf"A monthly wage starts at {s0} € and rises by {t_txt} % each month. Find the total paid over the first "
             rf"{n} months, in euros to 2 decimal places.")
        s = (rf"The wages form a geometric sequence with first term {s0} and \(q = {rounded(qf, 4).rstrip('0')}\): the total "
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
