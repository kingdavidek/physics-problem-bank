"""European School maths S6 5P, algebra: the first-wave kinds (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 4a).

5p_complex_numbers_intro (K297 K298 K299 K300 K301) and 5p_sequences (K305 K306 K307 K308). Every computed kind records
the numbers its question shows with ``record('m67_s6_...')``; ``scripts/gcse_verify/solvers_eursc67_s6_algebra.py``
works the answer and every named slip out again from them.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as F

import sympy as sp

from generators.eursc.maths67_kinds import mcq_kind, practice_kind
from generators.eursc.maths67_kinds_s7_3p_analysis import _num_key, _num_tex
from generators.eursc.maths67_kinds_s7_5p_analysis import _fixed_options, _slips
from generators.eursc.maths67_kinds_tools import (
    D_, F_, I_, NONUNIT, X, cx, frac_key, frac_tex, key, par, rounded_key, sig3, tex,
)
from generators.eursc.maths_kinds_common import practice
from generators.shared.verify_hook import record

I = sp.I


def cxf_key(re_, im):
    """a + bi with rational a and b as a key: 3/5-4/5*i, -1/2+i, 2i, 3."""
    re_, im = F(re_), F(im)
    out = frac_key(re_) if re_ else ''
    if im:
        a = abs(im)
        coef = '' if a == 1 else (f'{a.numerator}' if a.denominator == 1 else f'{frac_key(a)}*')
        out += ('-' if im < 0 else ('+' if out else '')) + f'{coef}i'
    return out or '0'


def cxf_tex(re_, im):
    """a + bi with rational a and b in TeX, the lessons' way: \\frac{3}{5}-\\frac{4}{5}i."""
    re_, im = F(re_), F(im)
    out = frac_tex(re_) if re_ else ''
    if im:
        a = abs(im)
        coef = '' if a == 1 else frac_tex(a)
        out += ('-' if im < 0 else ('+' if out else '')) + f'{coef}i'
    return out or '0'


def _combo(*pairs):
    """A sum of terms c·v in TeX, the lessons' way: 2x-y, x+8y, -3y (a 0 term is left out)."""
    out = ''
    for c, v in pairs:
        if not c:
            continue
        body = ('' if abs(c) == 1 else str(abs(c))) + v
        out += ('-' if c < 0 else ('+' if out else '')) + body
    return out or '0'


def _parts(z):
    """(Re, Im) of an exact SymPy complex number with rational parts, as Fractions."""
    z = sp.nsimplify(sp.expand(z))
    re_, im = sp.re(z), sp.im(z)
    return F(int(sp.fraction(re_)[0]), int(sp.fraction(re_)[1])), F(int(sp.fraction(im)[0]), int(sp.fraction(im)[1]))


# =====================================================================================================================
# 5p_complex_numbers_intro
# =====================================================================================================================

_POW = {0: (1, 0), 1: (0, 1), 2: (-1, 0), 3: (0, -1)}
_POW_TEX = {0: '1', 1: 'i', 2: '-1', 3: '-i'}


def _pow_slip(n):
    """i^n with the slip of the remainder 2 or 3: i² read as 1, or i³ read as i."""
    r = n % 4
    if r == 2:
        return (1, 0), 'k67.pow_i_square'
    if r == 3:
        return (0, 1), 'k67.pow_i_cube'
    return None, None


@practice_kind('K297')
def ci6_power_i(tier):
    if tier == F_:
        n = random.randint(9, 99)
        while n % 4 == 1 and random.random() < 0.6:
            n = random.randint(9, 99)
        r = n % 4
        re_, im = _POW[r]
        q = rf"Simplify \(i^{{{n}}}\). Give your answer as \(1\), \(-1\), \(i\) or \(-i\)."
        s = (rf"Divide the power by 4: \({n} = 4\times {n // 4}+{r}\). So \(i^{{{n}}} = i^{{{r}}} = {_POW_TEX[r]}\).")
        record('m67_s6_power_i', n=n)
        slip, note = _pow_slip(n)
        slips = _slips((cx(*slip), note)) if slip and slip != (re_, im) else []
        return practice(q, s, 'Divide the power by 4 and use the remainder: i⁰ = 1, i¹ = i, i² = −1, i³ = −i.', 1,
                        cx(re_, im), atype='complex', fmt='e.g. −i', answer_slips=slips)
    while True:
        a, b = random.choice(NONUNIT), random.choice(NONUNIT)
        n, m = random.randint(10, 60), random.randint(10, 60)
        if n == m or {n % 4, m % 4} <= {0, 2} or {n % 4, m % 4} <= {1, 3}:
            continue
        ra, ia = _POW[n % 4]
        rb, ib = _POW[m % 4]
        re_, im = a * ra + b * rb, a * ia + b * ib
        if re_ and im:
            break
    shown = rf"{a}i^{{{n}}}{'+' if b > 0 else '-'}{abs(b)}i^{{{m}}}"
    q = rf"Write \({shown}\) in the form \(a+bi\)."
    s = (rf"\({n} = 4\times {n // 4}+{n % 4}\), so \(i^{{{n}}} = {_POW_TEX[n % 4]}\); "
         rf"\({m} = 4\times {m // 4}+{m % 4}\), so \(i^{{{m}}} = {_POW_TEX[m % 4]}\). "
         rf"So \({shown}\) \(= {a}\times({_POW_TEX[n % 4]}){'+' if b > 0 else '-'}{abs(b)}\times({_POW_TEX[m % 4]})\) \(= {cx(re_, im)}\).")
    record('m67_s6_power_i', n=n, m=m, a=a, b=b)
    slips = []
    for note in ('k67.pow_i_square', 'k67.pow_i_cube'):
        vals = []
        for p in (n, m):
            sl, nt = _pow_slip(p)
            vals.append(sl if nt == note else _POW[p % 4])
        wrong = (a * vals[0][0] + b * vals[1][0], a * vals[0][1] + b * vals[1][1])
        if wrong != (re_, im) and any(_pow_slip(p)[1] == note for p in (n, m)):
            slips.append((cx(*wrong), note))
    return practice(q, s, 'Simplify each power of i first: divide the power by 4 and use the remainder.', 2,
                    cx(re_, im), atype='complex', fmt='e.g. 3 − 4i', answer_slips=_slips(*slips))


@practice_kind('K298')
def ci6_arith(tier):
    op = {F_: random.choice(('add', 'sub')), I_: random.choice(('mul', 'mul', 'sq')),
          D_: random.choice(('mulconj', 'sqplus'))}[tier]
    while True:
        a, b, c, d = (random.choice(NONUNIT) for _ in range(4))
        if op == 'add':
            re_, im, slip = a + c, b + d, None
        elif op == 'sub':
            re_, im, slip = a - c, b - d, ((a - c, b + d), 'k67.cplx_sign')
        elif op == 'mul':
            re_, im, slip = a * c - b * d, a * d + b * c, ((a * c + b * d, a * d + b * c), 'k67.cplx_i2')
        elif op == 'mulconj':
            re_, im, slip = a * c + b * d, b * c - a * d, ((a * c - b * d, a * d + b * c), 'k67.conj_skipped')
        elif op == 'sqplus':
            re_, im, slip = a * a - b * b + c, 2 * a * b + d, ((a * a - b * b + c, d), 'k67.square_no_middle')
        else:
            re_, im, slip = a * a - b * b, 2 * a * b, ((a * a - b * b, 0), 'k67.square_no_middle')
        if re_ and im and (slip is None or slip[0] != (re_, im)):
            break
    if op == 'sq':
        q = rf"Let \(z = {cx(a, b)}\). Calculate \(z^2\). Give your answer in the form \(a+bi\)."
        s = (rf"Expand the square: \(({cx(a, b)})^2 = {a * a}{2 * a * b:+d}i+{b * b}i^2\). Replace \(i^2\) by \(-1\): "
             rf"\(z^2 = {a * a}{-b * b:+d}{2 * a * b:+d}i = {cx(re_, im)}\).")
        hint = 'Expand (a + bi)² = a² + 2abi + b²i², then replace i² by −1.'
        record('m67_s6_cplx_arith', a=a, b=b, op=op)
    elif op in ('mulconj', 'sqplus'):
        shown = r'z\bar{w}' if op == 'mulconj' else 'z^2+w'
        q = (rf"Let \(z = {cx(a, b)}\) and \(w = {cx(c, d)}\). Calculate \({shown}\). "
             rf"Give your answer in the form \(a+bi\).")
        if op == 'mulconj':
            s = (rf"First the conjugate: \(\bar{{w}} = {cx(c, -d)}\). Expand the brackets: "
                 rf"\(({cx(a, b)})({cx(c, -d)}) = {a * c}{-a * d:+d}i{b * c:+d}i{-b * d:+d}i^2\). "
                 rf"Replace \(i^2\) by \(-1\) and collect: \(z\bar{{w}} = {cx(re_, im)}\).")
            hint = 'Write w̄ first (change the sign of the imaginary part of w), then expand and use i² = −1.'
        else:
            s = (rf"Square first: \(z^2 = {a * a}{2 * a * b:+d}i+{b * b}i^2 = {cx(a * a - b * b, 2 * a * b)}\). "
                 rf"Then add \(w\): \(z^2+w = ({cx(a * a - b * b, 2 * a * b)})+({cx(c, d)}) = {cx(re_, im)}\).")
            hint = 'Work out z² first (i² = −1), then add the real parts and the imaginary parts of w.'
        record('m67_s6_cplx_arith', a=a, b=b, c=c, d=d, op=op)
    else:
        shown = {'add': 'z+w', 'sub': 'z-w', 'mul': 'zw'}[op]
        q = (rf"Let \(z = {cx(a, b)}\) and \(w = {cx(c, d)}\). Calculate \({shown}\). "
             rf"Give your answer in the form \(a+bi\).")
        if op == 'mul':
            s = (rf"Expand the brackets: \(({cx(a, b)})({cx(c, d)}) = {a * c}{a * d:+d}i{b * c:+d}i{b * d:+d}i^2\). "
                 rf"Replace \(i^2\) by \(-1\) and collect: \(zw = {cx(re_, im)}\).")
            hint = 'Expand the brackets, replace i² by −1, then collect the real and the imaginary parts.'
        else:
            sign = '+' if op == 'add' else '-'
            s = (rf"Real parts: \({a}{sign}{par(c)} = {re_}\). Imaginary parts: \({b}{sign}{par(d)} = {im}\). "
                 rf"So \({shown} = {cx(re_, im)}\).")
            hint = ('Add' if op == 'add' else 'Subtract') + ' the real parts, then the imaginary parts.'
        record('m67_s6_cplx_arith', a=a, b=b, c=c, d=d, op=op)
    slips = _slips((cx(*slip[0]), slip[1])) if slip else []
    marks = 1 if op in ('add', 'sub') else (2 if op in ('mul', 'sq') else 3)
    return practice(q, s, hint, marks, f'{cx(re_, im)}|alg', atype='complex',
                    fmt='e.g. 3 − 4i', answer_slips=slips)


_NICE_BOTTOM = ((1, 1), (1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2), (3, 4), (4, 3))


@practice_kind('K299')
def ci6_divide(tier):
    form = {F_: 'inv', I_: 'quot', D_: 'solve'}[tier]
    while True:
        c, d = random.choice(_NICE_BOTTOM)
        c, d = c * random.choice((1, -1)), d * random.choice((1, -1))
        w = c + d * I
        if form == 'inv':
            a, b = 1, 0
        else:
            a, b = random.choice(NONUNIT), random.choice(NONUNIT)
        re_, im = _parts((a + b * I) / w)
        if not im or not (abs(re_.numerator) < 40 and abs(im.numerator) < 40):
            continue
        if form == 'solve':
            e, f = random.choice(NONUNIT), random.choice(NONUNIT)
            g, h = a + e, b + f
            if not g or not h or _parts((g + h * I) / w) == (re_, im):
                continue
        break
    n = c * c + d * d
    if form == 'inv':
        q = rf"Let \(z = {cx(c, d)}\). Write the inverse \(\dfrac{{1}}{{z}}\) in the form \(a+bi\)."
        top = cx(c, -d)
        s = (rf"Multiply the top and the bottom by the conjugate \({cx(c, -d)}\): "
             rf"\(\dfrac{{1}}{{{cx(c, d)}}} = \dfrac{{{top}}}{{({cx(c, d)})({cx(c, -d)})}} = \dfrac{{{top}}}{{{n}}}\) "
             rf"\(= {cxf_tex(re_, im)}\).")
        record('m67_s6_divide', form=form, c=c, d=d)
        slips = [(cxf_key(F(1, c), F(-1, d)), 'k67.inverse_parts')]
    elif form == 'solve':
        q = (rf"Solve the equation \(({cx(c, d)})\,z+({cx(e, f)}) = {cx(g, h)}\). "
             rf"Give \(z\) in the form \(a+bi\).")
        top_re, top_im = _parts((a + b * I) * (c - d * I))
        s = (rf"Subtract \({cx(e, f)}\) from both sides: \(({cx(c, d)})\,z = {cx(g, h)}-({cx(e, f)}) = {cx(a, b)}\). "
             rf"Divide: \(z = \dfrac{{{cx(a, b)}}}{{{cx(c, d)}}}\). Multiply the top and the bottom by "
             rf"\({cx(c, -d)}\): bottom \({c * c}+{d * d} = {n}\), top "
             rf"\(({cx(a, b)})({cx(c, -d)}) = {cx(int(top_re), int(top_im))}\). "
             rf"So \(z = \dfrac{{{cx(int(top_re), int(top_im))}}}{{{n}}} = {cxf_tex(re_, im)}\).")
        record('m67_s6_divide', form=form, c=c, d=d, e=e, f=f, g=g, h=h)
        g_re, g_im = _parts((g + h * I) / w)
        slips = [(cxf_key(g_re, g_im), 'k67.solve_term_not_moved')]
        if c * c != d * d:
            slips.append((cxf_key(F(int(top_re), c * c - d * d), F(int(top_im), c * c - d * d)),
                          'k67.conj_denominator_minus'))
    else:
        q = rf"Write \(\dfrac{{{cx(a, b)}}}{{{cx(c, d)}}}\) in the form \(a+bi\)."
        top_re, top_im = _parts((a + b * I) * (c - d * I))
        s = (rf"Multiply the top and the bottom by the conjugate of the bottom, \({cx(c, -d)}\). "
             rf"Bottom: \(({cx(c, d)})({cx(c, -d)}) = {c * c}+{d * d} = {n}\). "
             rf"Top: \(({cx(a, b)})({cx(c, -d)}) = {cx(int(top_re), int(top_im))}\). "
             rf"So the quotient is \(\dfrac{{{cx(int(top_re), int(top_im))}}}{{{n}}} = {cxf_tex(re_, im)}\).")
        record('m67_s6_divide', form=form, a=a, b=b, c=c, d=d)
        slips = [(cxf_key(F(a, c), F(b, d)), 'k67.div_parts')]
        if c * c != d * d:
            slips.append((cxf_key(F(int(top_re), c * c - d * d), F(int(top_im), c * c - d * d)),
                          'k67.conj_denominator_minus'))
    slips = _slips(*[(v, nt) for v, nt in slips if v != cxf_key(re_, im)])
    hint = 'Multiply the top and the bottom by the conjugate of the bottom: the bottom becomes real.'
    if form == 'solve':
        hint = 'Move the added number to the other side first, then divide. ' + hint
    return practice(q, s, hint, 3 if form == 'solve' else 2,
                    f'{cxf_key(re_, im)}|alg', atype='complex', fmt='e.g. 3/5 − 4/5 i', answer_slips=slips)


def _poly_z(a, b, c):
    """az² + bz + c in TeX."""
    head = ('' if a == 1 else str(a)) + 'z^2'
    mid = '' if not b else ('+' if b > 0 else '-') + ('' if abs(b) == 1 else str(abs(b))) + 'z'
    return head + mid + (f'{c:+d}' if c else '')


@practice_kind('K300')
def ci6_quadratic(tier):
    while True:
        if tier == F_:
            a, p, q_ = 1, random.randint(-5, 5), random.randint(1, 6)
            b, c = -2 * p, p * p + q_ * q_
        elif tier == I_:
            a, b = 1, random.choice((-6, -4, -2, 2, 4, 6))
            c = random.randint(b * b // 4 + 1, b * b // 4 + 9)
        else:
            a, b = random.choice((2, 3, 4)), random.choice(NONUNIT)
            c = random.randint(1, 9)
        disc = b * b - 4 * a * c
        if disc >= 0:
            continue
        root = sp.sqrt(-disc)
        if tier == I_ and root.is_Integer:
            continue
        if tier == D_ and (root.is_Integer or math.gcd(math.gcd(a, b), c) != 1):
            continue
        break
    z1 = sp.nsimplify(sp.Rational(-b, 2 * a) + root / (2 * a) * I)
    z2 = sp.conjugate(z1)
    q = rf"Solve \({_poly_z(a, b, c)} = 0\) in \(\mathbb{{C}}\). Give both roots, separated by a comma."
    s = (rf"\(\Delta = b^2-4ac = {par(b)}^2-4\times {a}\times {c} = {disc}\), which is negative. "
         + (rf"\(\sqrt{{{-disc}}} = {tex(root)}\), so" if tex(root) != rf"\sqrt{{{-disc}}}" else "So")
         + rf" \(z = \dfrac{{{-b}\pm {tex(root)}i}}{{{2 * a}}}\): "
         rf"\(z_1 = {tex(z1)}\) and \(z_2 = {tex(z2)}\) (conjugates).")
    record('m67_s6_quadratic', a=a, b=b, c=c)
    slips = []
    if b:
        w1 = sp.nsimplify(sp.Rational(b, 2 * a) + root / (2 * a) * I)
        slips.append((f'{key(w1)}, {key(sp.conjugate(w1))}|cplx', 'k67.quad_minus_b'))
    return practice(q, s, 'Work out Δ = b² − 4ac; for Δ < 0 use √(−Δ) with an i in front of it in the formula.', 2,
                    f'{key(z1)}, {key(z2)}|cplx', atype='exact_list', fmt='e.g. 2 + 3i, 2 − 3i',
                    answer_slips=_slips(*slips))


@practice_kind('K301')
def ci6_conj_equation(tier):
    while True:
        x, y = random.randint(-6, 6), random.choice(NONUNIT)
        if tier == I_:
            a, b = random.choice((2, 3, 4, 5)), random.choice(NONUNIT)
            p, qc = a, 0
        else:
            p, qc, b = random.choice(NONUNIT), random.choice((1, -1, 2, -2, 3)), random.choice(NONUNIT)
            a = None
        if (p + b) == 0 or (p - b) == 0 or p * p - b * b + qc * qc == 0:
            continue
        lhs = sp.expand((p + qc * I) * (x + y * I) + b * (x - y * I))
        R, Im = (int(v) for v in _parts(lhs))
        if R == 0 or Im == 0:
            continue
        break
    coef = str(p) if not qc else f'({cx(p, qc)})'
    coef = '' if coef == '1' else ('-' if coef == '-1' else coef)
    bz = ('+' if b > 0 else '-') + ('' if abs(b) == 1 else str(abs(b))) + r'\bar{z}'
    q = rf"Solve \({coef}z{bz} = {cx(R, Im)}\) for the complex number \(z\). Give \(z\) in the form \(a+bi\)."
    if not qc:
        s = (rf"Put \(z = x+yi\) and \(\bar{{z}} = x-yi\): \({p}(x+yi){'+' if b > 0 else '-'}{abs(b)}(x-yi) "
             rf"= {_combo((p + b, 'x'), (p - b, 'yi'))}\) (collecting). "
             rf"Real parts: \({_combo((p + b, 'x'))} = {R}\)" + (rf", so \(x = {x}\). " if p + b != 1 else ". ")
             + rf"Imaginary parts: \({_combo((p - b, 'y'))} = {Im}\)" + (rf", so \(y = {y}\). " if p - b != 1 else ". ")
             + rf"So \(z = {cx(x, y)}\).")
        record('m67_s6_conj_eq', p=p, q=0, b=b, re=R, im=Im)
    else:
        s = (rf"Put \(z = x+yi\) and \(\bar{{z}} = x-yi\) and expand: the left side is "
             rf"\(({_combo((p + b, 'x'), (-qc, 'y'))})+({_combo((qc, 'x'), (p - b, 'y'))})i\). "
             rf"Real parts: \({_combo((p + b, 'x'), (-qc, 'y'))} = {R}\). "
             rf"Imaginary parts: \({_combo((qc, 'x'), (p - b, 'y'))} = {Im}\). "
             rf"Solving the two equations gives \(x = {x}\) and \(y = {y}\), so \(z = {cx(x, y)}\).")
        record('m67_s6_conj_eq', p=p, q=qc, b=b, re=R, im=Im)
    wrong = _parts((R + Im * I) / (p + b + qc * I))
    slips = _slips((cxf_key(*wrong), 'k67.conj_as_z')) if wrong != (x, y) else []
    return practice(q, s, 'Put z = x + yi and z̄ = x − yi, then set the real parts equal and the imaginary parts equal.',
                    3, f'{cx(x, y)}|alg', atype='complex', fmt='e.g. 3 − 2i', answer_slips=slips)


# =====================================================================================================================
# 5p_sequences
# =====================================================================================================================

def _poly_n(p2, p1, p0):
    """p2 n² + p1 n + p0 in TeX."""
    terms = []
    for coef, var in ((p2, 'n^2'), (p1, 'n'), (p0, '')):
        if not coef:
            continue
        if var:
            body = ('' if abs(coef) == 1 else str(abs(coef))) + var
        else:
            body = str(abs(coef))
        terms.append(('-' if coef < 0 else '+') + body)
    out = ''.join(terms)
    return out[1:] if out.startswith('+') else out


def _rec_terms(a, b, c, first, start, upto):
    """u_start = first, u_{n+1} = a·u_n + b·n + c, as Fractions up to index ``upto``."""
    u, n, out = F(first), start, {start: F(first)}
    while n < upto:
        u = a * u + b * n + c
        n += 1
        out[n] = u
    return out


def _rule_tex(a, b, c):
    """a·u_n + b·n + c in TeX (the right side of a recursive rule)."""
    head = ('' if a == 1 else '-' if a == -1 else _num_tex(a)) + 'u_n'
    rest = ''
    if b:
        rest += ('+' if b > 0 else '-') + ('' if abs(b) == 1 else str(abs(b))) + 'n'
    if c:
        rest += f'{c:+d}'
    return head + rest


@practice_kind('K305')
def sq6_term(tier):
    if tier == F_:
        p2, p1, p0 = random.choice((1, 2, 3, -1, -1, -1)), random.randint(-6, 6), random.randint(-9, 9)
        n = random.randint(3, 12)
        val = p2 * n * n + p1 * n + p0
        q = rf"A sequence is given by \(u_n = {_poly_n(p2, p1, p0)}\). Find \(u_{{{n}}}\)."
        s = rf"Put \(n = {n}\) into the formula: \(u_{{{n}}} = {_poly_n(p2, p1, p0).replace('n', '(' + str(n) + ')')} = {val}\)."
        record('m67_s6_seq_term', form='explicit', p2=p2, p1=p1, p0=p0, n=n)
        slips = _slips((str(n * n + p1 * n + p0), 'k67.minus_square')) if p2 == -1 else []
        return practice(q, s, 'Replace n by its value in the formula.', 1, str(val), atype='number', answer_slips=slips)
    while True:
        start = random.choice((0, 1))
        first = random.randint(-4, 6)
        if tier == I_:
            a, b, c = random.choice((2, 3, -2, F(1, 2))), 0, random.randint(-5, 5)
            if a == F(1, 2):
                first = random.choice((8, 16, 32, -8))
        else:
            a, b, c = random.choice((1, 2, -1)), random.choice((1, 2, 3, -2)), random.randint(-3, 3)
        steps = random.choice((3, 4))
        n = start + steps
        terms = _rec_terms(a, b, c, first, start, n + 1)
        val = terms[n]
        if val.denominator == 1 and abs(val) < 400 and val != terms[n - 1] and val != terms[n + 1]:
            break
    q = (rf"A sequence is given by \(u_{{{start}}} = {first}\) and \(u_{{n+1}} = {_rule_tex(a, b, c)}\). "
         rf"Find \(u_{{{n}}}\).")
    chain_ = ', '.join(rf"\(u_{{{k}}} = {_num_tex(terms[k])}\)" for k in range(start, n + 1))
    s = (rf"Start from \(u_{{{start}}}\) and use the rule {steps} times"
         + (r" (put the value of \(n\) of the term you start from into the rule)" if b else '')
         + f": {chain_}.")
    record('m67_s6_seq_term', form='recursive', a=str(a), b=b, c=c, first=first, start=start, n=n,
           derived=('a',) if a == F(1, 2) else ())
    slips = _slips((_num_key(terms[n - 1]), 'k67.seq_index_shift'))
    return practice(q, s, 'Start from the first term and apply the rule once for each step until you reach the term asked.',
                    2, _num_key(val), atype='number', answer_slips=slips)


_MONO = ('Increasing', 'Decreasing', 'Neither increasing nor decreasing')


def _mono_terms(form, p, q_, start, upto=40):
    """The terms u_start .. u_upto of each form, as Fractions."""
    out = []
    for n in range(start, upto + 1):
        if form == 'lin':
            out.append(F(p * n + q_))
        elif form == 'minus_frac':
            out.append(F(q_) - F(p, n + 1))
        elif form == 'plus_frac':
            out.append(F(q_) + F(p, n + 1))
        elif form == 'quad':
            out.append(F(n * n - p * n))
        elif form == 'n_over_q':
            out.append(F(n, p ** n))
        else:                       # q_over_n
            out.append(F(p ** n, n))
    return out


@mcq_kind('K306')
def sq6_monotone(tier):
    form = random.choice({F_: ('lin',), I_: ('minus_frac', 'plus_frac'),
                          D_: ('quad', 'n_over_q', 'q_over_n')}[tier])
    start, note = 1, None
    if form == 'lin':
        p, q_ = random.choice(NONUNIT), random.randint(-9, 9)
        f_tex = _poly_n(0, p, q_)
        diff = rf"u_{{n+1}}-u_n = {p}"
    elif form in ('minus_frac', 'plus_frac'):
        p, q_ = random.randint(2, 9), random.randint(1, 9)
        sign = '-' if form == 'minus_frac' else '+'
        f_tex = rf"{q_}{sign}\dfrac{{{p}}}{{n+1}}"
        start = 0
        diff = rf"u_{{n+1}}-u_n = {'' if sign == '-' else '-'}\dfrac{{{p}}}{{(n+1)(n+2)}}"
        note = 'k67.mono_minus_fraction' if form == 'minus_frac' else 'k67.mono_plus_fraction'
    elif form == 'quad':
        p = random.randint(4, 8)
        start = random.choice((1, 1, (p + 1) // 2 + 1))
        q_ = 0
        f_tex = rf"n^2-{p}n"
        diff = rf"u_{{n+1}}-u_n = 2n+1-{p} = 2n{1 - p:+d}"
        note = 'k67.mono_every_n' if start == 1 else None
    else:
        p, q_ = random.choice((2, 3)), 0
        start = 2 if p == 2 else 1          # with base 2, u1 = u2: start at n = 2 so that the terms change strictly
        f_tex = rf"\dfrac{{n}}{{{p}^n}}" if form == 'n_over_q' else rf"\dfrac{{{p}^n}}{{n}}"
        diff = (rf"\dfrac{{u_{{n+1}}}}{{u_n}} = \dfrac{{n+1}}{{{p}n}}" if form == 'n_over_q'
                else rf"\dfrac{{u_{{n+1}}}}{{u_n}} = \dfrac{{{p}n}}{{n+1}}")
        note = 'k67.mono_ratio'
    terms = _mono_terms(form, p, q_, start)
    steps = [b - a for a, b in zip(terms, terms[1:])]
    right = _MONO[0] if all(v >= 0 for v in steps) else _MONO[1] if all(v <= 0 for v in steps) else _MONO[2]
    slip_text = {'k67.mono_minus_fraction': _MONO[1], 'k67.mono_plus_fraction': _MONO[0], 'k67.mono_every_n': _MONO[0],
                 'k67.mono_ratio': _MONO[0] if right == _MONO[1] else _MONO[1]}.get(note)
    o, letter = _fixed_options(list(_MONO), right, {slip_text: note} if note else {})
    q = rf"The sequence \((u_n)\) is given by \(u_n = {f_tex}\) for \(n\geq {start}\). Is it increasing, decreasing or neither?"
    if form in ('n_over_q', 'q_over_n'):
        why = (rf"All the terms are positive, so compare the ratio with 1: \({diff}\), which is "
               + (rf"less than 1 for every \(n\geq {start}\)" if right == _MONO[1] else
                  rf"greater than 1 for every \(n\geq {start}\)") + '.')
    elif form == 'quad':
        why = (rf"\({diff}\), which is " + (rf"positive for every \(n\geq {start}\)." if right == _MONO[0] else
                                            rf"negative for \(n = 1\) and positive for large \(n\)."))
    elif form == 'lin':
        why = rf"\({diff}\), which is {'positive' if p > 0 else 'negative'} for every \(n\)."
    else:
        why = (rf"\({diff}\), which is {'positive' if form == 'minus_frac' else 'negative'} for every \(n\): the fraction "
               rf"gets smaller as \(n\) grows, and it is {'subtracted' if form == 'minus_frac' else 'added'}.")
    s = f"{why} So the sequence is {right.lower()}. Answer: <strong>{letter}</strong>"
    record('m67_s6_monotone', form=form, p=p, q=q_, start=start, derived=('p', 'q', 'start'))
    return q, s, 'Work out u(n+1) − u(n) and decide its sign for every n (or compare u(n+1)/u(n) with 1).', 2, o, letter


def _lim_tex(v):
    return {'oo': r'+\infty', '-oo': r'-\infty'}.get(v, v)


@practice_kind('K307')
def sq6_limit(tier):
    if tier == F_:
        while True:
            a, b, c, d = random.choice(NONUNIT), random.choice(NONUNIT), random.choice((1, 2, 3, 4, 5)), random.randint(1, 9)
            if F(a, c) != F(b, d):
                break
        e_tex = rf"\dfrac{{{_poly_n(0, a, b)}}}{{{_poly_n(0, c, d)}}}"
        value, form = F(a, c), 'lin'
        why = (rf"Divide the top and the bottom by \(n\): \(u_n = \dfrac{{{a}{'+' if b >= 0 else '-'}\frac{{{abs(b)}}}{{n}}}}"
               rf"{{{c}+\frac{{{d}}}{{n}}}}\), and \(\dfrac{{1}}{{n}}\to 0\).")
        record('m67_s6_seq_limit', form=form, a=a, b=b, c=c, d=d)
        slips = [(frac_key(F(b, d)), 'k67.seqlim_constants')]
    elif tier == I_:
        top_deg = random.choice((1, 2))
        a, b, c = random.choice(NONUNIT), random.randint(-9, 9), random.randint(-9, 9)
        d, e = random.choice((1, 2, 3, 4)), random.randint(1, 9)
        top = _poly_n(a, b, c) if top_deg == 2 else _poly_n(0, a, c)
        e_tex = rf"\dfrac{{{top}}}{{{_poly_n(d, 0, e)}}}"
        value, form = (F(a, d), 'quad') if top_deg == 2 else (F(0), 'quad_low')
        why = r"Divide the top and the bottom by \(n^2\), the highest power in the bottom: every other term tends to 0."
        record('m67_s6_seq_limit', form=form, a=a, b=b if top_deg == 2 else 0, c=c, d=d, e=e)
        slips = [(frac_key(F(a, d)), 'k67.seqlim_degrees')] if top_deg == 1 else \
            [(frac_key(F(c, e)), 'k67.seqlim_constants')]
    else:
        form = random.choice(('up', 'geo'))
        if form == 'up':
            a, b, c, d = random.choice(NONUNIT), random.randint(-9, 9), random.choice((1, 2, 3, -1, -2)), random.randint(1, 9)
            e_tex = rf"\dfrac{{{_poly_n(a, 0, b)}}}{{{_poly_n(0, c, d)}}}"
            value = 'oo' if a * c > 0 else '-oo'
            why = (rf"Divide the top and the bottom by \(n\): the top \({a}n{'+' if b >= 0 else '-'}\frac{{{abs(b)}}}{{n}}\) tends to "
                   rf"\({'+' if a > 0 else '-'}\infty\) and the bottom tends to \({c}\).")
            record('m67_s6_seq_limit', form=form, a=a, b=b, c=c, d=d)
            slips = [(frac_key(F(a, c)), 'k67.seqlim_degrees_inf')]
        else:
            qn = random.choice((2, 3, 5))
            a, b, c, d = random.choice(NONUNIT), random.randint(1, 9), random.choice((1, 2, 3, 4)), random.randint(1, 9)
            c_tex = '' if c == 1 else str(c) + r'\times '
            e_tex = rf"\dfrac{{{a}\times {qn}^n+{b}}}{{{c_tex}{qn}^n+{d}}}"
            value = F(a, c)
            why = (rf"Divide the top and the bottom by \({qn}^n\): \(\dfrac{{1}}{{{qn}^n}} = \left(\dfrac{{1}}{{{qn}}}\right)^n\) "
                   r"tends to 0.")
            record('m67_s6_seq_limit', form=form, a=a, b=b, c=c, d=d, qn=qn)
            slips = [(frac_key(F(b, d)), 'k67.seqlim_constants')]
    key_ = value if isinstance(value, str) else frac_key(value)
    shown = value if isinstance(value, str) else frac_tex(value)
    q = rf"Find \(\lim\limits_{{n\to+\infty}} u_n\) for \(u_n = {e_tex}\). Write +∞ or −∞ if the terms grow without bound."
    s = f"{why} The limit is \\({_lim_tex(shown)}\\)."
    slips = _slips(*[(v, nt) for v, nt in slips if v != key_])
    hint = ('Divide the top and the bottom by the biggest term qⁿ; (1/q)ⁿ tends to 0 when q > 1.' if '^n' in e_tex else
            'Divide the top and the bottom by the highest power of n in the bottom; terms like 1/n tend to 0.')
    return practice(q, s, hint, 2, key_, atype='limit', fmt='e.g. 3/2 or +∞', answer_slips=slips)


@practice_kind('K308')
def sq6_recursive_gdc(tier):
    if tier == I_:
        while True:
            a = random.choice(('0.5', '0.6', '0.7', '0.8', '0.9', '1.1', '1.2'))
            b, first, start = random.randint(1, 12), random.randint(0, 20), random.choice((0, 1))
            n = start + random.randint(8, 12)
            af = F(a)
            terms = _rec_terms(af, 0, b, first, start, n + 1)
            if abs(terms[n]) > 0.5 and sig3(terms[n]) != sig3(terms[n - 1]):
                break
        q = (rf"A sequence is given by \(u_{{{start}}} = {first}\) and \(u_{{n+1}} = {a}u_n+{b}\). "
             rf"Use your GDC to find \(u_{{{n}}}\). Give your answer to 3 significant figures.")
        s = (rf"Enter \(u_{{{start}}} = {first}\) and the rule in the GDC (or press {first}, then Ans \(\times {a}+{b}\) "
             rf"repeatedly), and read \(u_{{{n}}}\) in the table: \(u_{{{n}}} \approx {sig3(terms[n])}\).")
        record('m67_s6_seq_gdc', form='term', a=a, b=b, first=first, start=start, n=n)
        slips = _slips((rounded_key(sig3(terms[n - 1])), 'k67.seq_index_shift'))
        return practice(q, s, 'Use the sequence mode of the GDC, or the Ans key, and count the terms from the first one.',
                        2, rounded_key(sig3(terms[n])), atype='rounded', fmt='e.g. 4.62', answer_slips=slips)
    form = random.choice(('root', 'recip', 'lin'))
    k = random.choice((2, 3, 5, 6, 7, 10, 11)) if form != 'lin' else None
    first = random.randint(1, 5)
    if form == 'root':
        rule, L = rf"\sqrt{{u_n+{k}}}", (1 + sp.sqrt(1 + 4 * k)) / 2
        fixed = rf"L = \sqrt{{L+{k}}}\), so \(L^2-L-{k} = 0"
    elif form == 'recip':
        rule, L = rf"1+\dfrac{{{k}}}{{u_n}}", (1 + sp.sqrt(1 + 4 * k)) / 2
        fixed = rf"L = 1+\dfrac{{{k}}}{{L}}\), so \(L^2-L-{k} = 0"
    else:
        a = random.choice(('0.3', '0.4', '0.6', '0.7', '0.8'))
        b = random.randint(1, 9)
        rule, L = rf"{a}u_n+{b}", sp.Rational(b) / (1 - sp.Rational(F(a).numerator, F(a).denominator))
        fixed = rf"L = {a}L+{b}\), so \(L = \dfrac{{{b}}}{{1-{a}}}"
    q = (rf"A sequence is given by \(u_0 = {first}\) and \(u_{{n+1}} = {rule}\). Use your GDC to explore the terms: they "
         rf"approach a number \(L\). Find \(L\) to 3 significant figures.")
    s = (rf"The GDC table shows the terms settling near \({sig3(L)}\). Check: if the terms approach \(L\), then \({fixed}\), "
         + (rf"which gives \(L \approx {sig3(L)}\)." if form == 'lin' else rf"whose positive solution is \(L \approx {sig3(L)}\)."))
    rec = {'form': form, 'first': first}
    if form == 'lin':
        rec.update(a=a, b=b)
    else:
        rec.update(k=k)
    record('m67_s6_seq_gdc', **rec)
    slips = []
    if form != 'lin':
        other = (1 - sp.sqrt(1 + 4 * k)) / 2
        slips.append((rounded_key(sig3(other)), 'k67.seq_limit_negative_root'))
    return practice(q, s, 'Make a table of the terms with the GDC; then check that the number satisfies L = f(L).', 2,
                    rounded_key(sig3(L)), atype='rounded', fmt='e.g. 2.79', answer_slips=_slips(*slips))


# =====================================================================================================================
# Phase 4b: the second wave (K302 K303 K304 K309 K310 K311)
# =====================================================================================================================

@practice_kind('K302')
def ci6_parts(tier):
    while True:
        a, b = random.choice(NONUNIT), random.choice(NONUNIT)
        part = random.choice(('Re', 'Im'))
        if tier == F_:
            p, q_ = random.choice((2, 3, 4)), random.choice((1, 2, -1, -2, 3))
            if p == q_:
                continue
            re_, im = (p + q_) * a, (p - q_) * b
            q_tex = rf"{p}z{'+' if q_ > 0 else '-'}{'' if abs(q_) == 1 else abs(q_)}\bar{{z}}"
            form = 'lin'
        else:
            p = q_ = 0
            re_, im = a * a - b * b, 2 * a * b
            q_tex = 'z^2'
            form = 'sq'
        want = re_ if part == 'Re' else im
        other = im if part == 'Re' else re_
        if want and want != other:
            break
    name = r'\mathrm{Re}' if part == 'Re' else r'\mathrm{Im}'
    q = rf"Let \(z = {cx(a, b)}\). Find \({name}({q_tex})\)."
    s = rf"\({q_tex} = {cx(re_, im)}\), so \({name}({q_tex}) = {want}\)" + (
        r" (a real number: the \(i\) is not part of it)." if part == 'Im' else '.')
    if form == 'lin':
        record('m67_s6_parts', form=form, part=part, a=a, b=b, p=p, q=q_, derived=('q',) if abs(q_) == 1 else ())
    else:
        record('m67_s6_parts', form=form, part=part, a=a, b=b)
    slips = [(str(other), 'k67.re_im_swapped')] + ([(cx(0, want), 'k67.im_with_i')] if part == 'Im' else [])
    return practice(q, s, 'Write the expression as a + bi: the real part is a, the imaginary part is the real number b.', 1,
                    f'{want}|alg', atype='complex', fmt='e.g. −6', answer_slips=_slips(*slips))


@mcq_kind('K303')
def ci6_conjugate_mcq(tier):
    while True:
        a, b = random.choice(NONUNIT), random.choice(NONUNIT)
        if tier == F_:
            right = rf"\({cx(a, -b)}\)"
            wrong = {rf"\({cx(-a, b)}\)": 'k67.conj_real_negated', rf"\({cx(-a, -b)}\)": 'k67.conj_both_negated',
                     rf"\({cx(b, a)}\)": 'k67.conj_swapped'}
        else:
            n = a * a + b * b
            right = rf"\({cxf_tex(F(a, n), F(-b, n))}\)"
            wrong = {rf"\({cxf_tex(F(1, a), F(-1, b))}\)": 'k67.inverse_parts',
                     rf"\({cx(a, -b)}\)": 'k67.inverse_no_division',
                     rf"\({cxf_tex(F(a, n), F(b, n))}\)": 'k67.inverse_conj_sign'}
        if len(set(wrong) | {right}) == 4:
            break
    if tier == F_:
        q = rf"Which number is the conjugate \(\bar{{z}}\) of \(z = {cx(a, b)}\)?"
        s = rf"Change the sign of the imaginary part only: \(\bar{{z}} = {cx(a, -b)}\)."
        record('m67_s6_conj_mcq', form='conj', a=a, b=b)
    else:
        q = rf"Which number is the inverse \(\dfrac{{1}}{{z}}\) of \(z = {cx(a, b)}\)?"
        s = (rf"\(\dfrac{{1}}{{z}} = \dfrac{{\bar{{z}}}}{{z\bar{{z}}}} = \dfrac{{{cx(a, -b)}}}{{{n}}} "
             rf"= {cxf_tex(F(a, n), F(-b, n))}\).")
        record('m67_s6_conj_mcq', form='inv', a=a, b=b)
    texts = [right] + list(wrong)
    o, letter = _fixed_options(texts, right, wrong)
    return q, s + f" Answer: <strong>{letter}</strong>", 'The conjugate of a + bi is a − bi; 1/z = z̄/(zz̄).', 1, o, letter


@practice_kind('K304')
def ci6_from_roots(tier):
    p, q_ = random.randint(-5, 5), random.randint(1, 6)
    b, c = -2 * p, p * p + q_ * q_
    e = X ** 2 + b * X + c
    q = (rf"Find a quadratic \(x^2+bx+c\), with real \(b\) and \(c\), that has the root \({cx(p, q_)}\). "
         rf"Give the expression \(x^2+bx+c\).")
    sq = 'x' if p == 0 else rf"(x{-p:+d})"
    s = (rf"The other root is the conjugate \({cx(p, -q_)}\). Multiply the factors: "
         rf"\((x-({cx(p, q_)}))(x-({cx(p, -q_)}))\) \(= {sq}^2+{q_ * q_}\) \(= {tex(e)}\).")
    record('m67_s6_from_roots', p=p, q=q_, derived=tuple(k for k, v in (('p', p), ('q', q_)) if v in (0, 1)))
    slips = _slips((key(X ** 2 - b * X + c), 'k67.from_roots_sign')) if b else []
    return practice(q, s, 'The conjugate is the other root: multiply out (x − z₁)(x − z₂).', 2, key(e), atype='expression',
                    fmt='e.g. x² − 4x + 13', answer_slips=slips)


# ---- sequences: which rule gives these terms -----------------------------------------------------------------------

def _seqrule_tex(rule):
    """A rule as TeX: ('lin', a, b): u_n = an + b; ('geo', b, r, sh): u_n = b × r^(n+sh); ('sq', c): u_n = n² + c;
    ('rec', s, u0, a, b): u_s = u0, u_{n+1} = a u_n + b."""
    if rule[0] == 'lin':
        return rf"u_n = {_poly_n(0, rule[1], rule[2])}"
    if rule[0] == 'sq':
        return rf"u_n = {_poly_n(1, 0, rule[1])}"
    if rule[0] == 'geo':
        _, b, r, sh = rule
        power = 'n' if not sh else f'n{sh:+d}'
        lead = '' if b == 1 else ('-' if b == -1 else rf"{b}\times ")
        return rf"u_n = {lead}{r}^{{{power}}}"
    _, st, u0, a, b = rule
    step = ('' if a == 1 else ('-' if a == -1 else str(a))) + 'u_n' + (f'{b:+d}' if b else '')
    return rf"u_{{{st}}} = {u0},\ u_{{n+1}} = {step}"


def _seqrule_value(rule, n):
    if rule[0] == 'lin':
        return F(rule[1] * n + rule[2])
    if rule[0] == 'sq':
        return F(n * n + rule[1])
    if rule[0] == 'geo':
        _, b, r, sh = rule
        return F(b) * F(r) ** (n + sh)
    _, st, u, a, b = rule
    u = F(u)
    for _ in range(n - st):
        u = a * u + b
    return u


def _right_rule(tier, start):
    if tier == F_:
        kind = random.choice(('lin', 'geo', 'sq'))
        if kind == 'lin':
            return ('lin', random.choice((2, 3, 4, 5, -2, -3)), random.randint(-5, 6))
        if kind == 'geo':
            return ('geo', random.choice((1, 2, 3, 5)), random.choice((2, 3)), 0)
        return ('sq', random.randint(-3, 5))
    kind = random.choice(('ari', 'geo', 'aff'))
    if kind == 'ari':
        return ('rec', start, random.randint(-4, 6), 1, random.choice((2, 3, 4, 5, -2, -3)))
    if kind == 'geo':
        return ('rec', start, random.choice((1, 2, 3, -2)), random.choice((2, 3, -2)), 0)
    return ('rec', start, random.choice((1, 2, 3, -1)), random.choice((2, 3)), random.choice((1, -1, 2, -3)))


def _rule_pick(tier, start, count):
    """A right rule, its first ``count`` terms from n = ``start``, and wrong rules with their notes: each wrong rule
    gives the first term (most give the first two) and then goes wrong, or gives the right terms one index out."""
    ns = range(start, start + count)
    while True:
        right = _right_rule(tier, start)
        t = [_seqrule_value(right, n) for n in ns]
        if t[0] == 0 or t[0] == t[1] or any(abs(v) > 60 for v in t):
            continue
        d = t[1] - t[0]
        first = [('lin', d, t[0] - d * start), ('sq', t[0] - start * start), ('lin', d + 1, t[0] - (d + 1) * start)]
        index = []
        if tier == F_:
            if start == 0:
                first.append(('geo', int(t[0]), 2, 0))
            if right[0] == 'lin':
                index.append(('lin', d, t[0] - d * (start - 1)))       # u_n = u_start + d·n with the wrong start
            if right[0] == 'geo' and start == 1:
                index.append(('geo', int(t[0]), right[2], 0))           # u_n = u_1 × rⁿ
        else:
            for k in (2, 3, -1):
                first.append(('rec', start, t[0], k, int(t[1] - k * t[0])))
            if t[1] % t[0] == 0:
                first.append(('rec', start, t[0], int(t[1] / t[0]), 0))
        wrong, seen = [], {_seqrule_tex(right)}
        for c, note in [(c, 'k67.seq_rule_index') for c in index] + [(c, 'k67.seq_rule_first_terms') for c in first]:
            if [_seqrule_value(c, n) for n in ns] != t and _seqrule_tex(c) not in seen:
                seen.add(_seqrule_tex(c))
                wrong.append((c, note))
        if len(wrong) >= 3:
            return right, t, wrong[:3]


@mcq_kind('K309')
def sq6_find_rule(tier):
    start = random.choice((0, 1))
    right, t, wrong = _rule_pick(tier, start, 4)
    r_tex = rf"\({_seqrule_tex(right)}\)"
    notes = {rf"\({_seqrule_tex(c)}\)": note for c, note in wrong}
    texts = [r_tex] + list(notes)
    random.shuffle(texts)
    o, letter = _fixed_options(texts, r_tex, notes)
    shown = ', '.join(rf"\(u_{{{n}}} = {_num_tex(v)}\)" for n, v in zip(range(start, start + 4), t))
    q = f"The first terms of a sequence are {shown}. Which rule gives them?"
    s = (f"Check each rule on every term given, not only the first: only {r_tex} gives "
         rf"\({', '.join(_num_tex(v) for v in t)}\). Answer: <strong>{letter}</strong>")
    record('m67_s6_find_rule', start=start, t0=t[0], t1=t[1], t2=t[2], t3=t[3])
    return q, s, 'Put n = the first index, the next, … into each rule and compare with every term given.', 1, o, letter


@mcq_kind('K310')
def sq6_graph(tier):
    from generators.eursc.maths67_kinds_s6_tools import panels_svg
    while True:
        right, t, wrong = _rule_pick(tier, 0, 5)
        if all(-8 <= v <= 18 for c in [right] + [c for c, _ in wrong] for v in (_seqrule_value(c, n) for n in range(5))):
            break
    rules = [right] + [c for c, _ in wrong]
    order = list(range(4))
    random.shuffle(order)                       # order[k]: the rule drawn in graph k + 1
    pts = [[(n, int(_seqrule_value(rules[order[k]], n))) for n in range(5)] for k in range(4)]
    texts = [f'Graph {k + 1}' for k in range(4)]
    right_text = texts[order.index(0)]
    notes = {texts[order.index(j + 1)]: note for j, (_, note) in enumerate(wrong)}
    o, letter = _fixed_options(texts, right_text, notes)
    svg = panels_svg([[], [], [], []], -1, 5, -8, 18, y_step=2, dots=pts,
                     aria='Four graphs numbered 1 to 4, each showing five points (n, u_n) for n = 0 to 4')
    rule = _seqrule_tex(right)
    q = rf"Which graph shows the points \((n,\,u_n)\), \(n = 0\) to \(4\), of the sequence \({rule}\)?{svg}"
    s = (rf"Work out the terms: \(u_0 = {t[0]}\), \(u_1 = {t[1]}\), \(u_2 = {t[2]}\), \(u_3 = {t[3]}\), "
         rf"\(u_4 = {t[4]}\). Only {right_text} has all five points. Answer: <strong>{letter}</strong>")
    rec = {f'p{k}': ','.join(str(y) for _, y in pts[k]) for k in range(4)}
    if right[0] == 'rec':
        record('m67_s6_seq_graph', kind='rec', u0=right[2], a=right[3], b=right[4], **rec,
               derived=tuple(n for n, v in (('a', right[3]), ('b', right[4])) if v in (0, 1, -1)))
    elif right[0] == 'geo':
        record('m67_s6_seq_graph', kind='geo', b=right[1], r=right[2], **rec, derived=('b',) if right[1] in (1, -1) else ())
    elif right[0] == 'lin':
        record('m67_s6_seq_graph', kind='lin', a=right[1], b=right[2], **rec, derived=('b',) if right[2] == 0 else ())
    else:
        record('m67_s6_seq_graph', kind='sq', c=right[1], **rec, derived=('c',) if right[1] == 0 else ())
    return q, s, 'Work out u₀ to u₄ from the rule and find the graph with all five points.', 1, o, letter


# ---- sequences: oscillating ----------------------------------------------------------------------------------------

_OSC_WORDS = {'none': 'It has no limit', 'oo': 'It tends to +∞'}


def osc_word(v):
    return _OSC_WORDS.get(v) or f'It converges to {v}'


@mcq_kind('K311')
def sq6_oscillating(tier):
    a, c = random.randint(2, 5), random.randint(1, 4)
    forms = {'alt': (r'(-1)^n', 'none'), 'alt_over_n': (r'\dfrac{(-1)^n}{n}', '0'),
             'c_recip': (rf'{c}+\dfrac{{1}}{{n}}', str(c)), 'c_alt_over_n': (rf'{c}+\dfrac{{(-1)^n}}{{n}}', str(c)),
             'a_alt': (rf'{a}(-1)^n', 'none'), 'alt_n': (r'(-1)^n\,n', 'none'),
             'alt_over_sq': (rf'{c}-\dfrac{{(-1)^n}}{{n^2}}', str(c)),
             'frac': (rf'\dfrac{{{a}n+1}}{{n+{c}}}', str(a))}
    form = random.choice(('alt', 'a_alt', 'c_recip', 'frac') if tier == I_ else
                         ('alt_over_n', 'c_alt_over_n', 'alt_over_sq', 'alt_n'))
    f_tex, lim = forms[form]
    right = osc_word(lim)
    if lim == 'none':
        wrong = {osc_word('0'): 'k67.oscillate_converges', osc_word('1'): 'k67.oscillate_converges',
                 osc_word('oo'): None}
    else:
        wrong = {osc_word('none'): 'k67.oscillate_shrinks' if 'alt' in form else None,
                 osc_word('0' if lim != '0' else '1'): None, osc_word('oo'): None}
        if form == 'frac':
            wrong = {osc_word('none'): None, osc_word(str(F(1, c))): 'k67.seqlim_constants',
                     osc_word('oo'): None}
    texts = [right] + list(wrong)
    o, letter = _fixed_options(texts, right, {w: n for w, n in wrong.items() if n})
    q = rf"Does the sequence \(u_n = {f_tex}\) (\(n\geq 1\)) have a limit? If so, what is it?"
    if lim == 'none':
        why = ("The even terms and the odd terms do not get closer to one number (they keep jumping), so the "
               "sequence has no limit.")
    else:
        why = (rf"The \((-1)^n\) only changes the sign of a part that shrinks to \(0\): the even and the odd terms "
               rf"both get closer and closer to \({lim}\), so the sequence converges to \({lim}\)."
               if 'alt' in form else (rf"\(\dfrac{{1}}{{n}}\to 0\), so the sequence converges to \({lim}\)."
                                      if form == 'c_recip' else
                                      rf"Divide the top and the bottom by \(n\): \(\dfrac{{{a}+\frac{{1}}{{n}}}}"
                                      rf"{{1+\frac{{{c}}}{{n}}}}\to {a}\), so the sequence converges to \({a}\)."))
    s = f"{why} Answer: <strong>{letter}</strong>"
    if form == 'frac':
        record('m67_s6_oscillating', form=form, a=a, c=c)
    elif form == 'a_alt':
        record('m67_s6_oscillating', form=form, a=a)
    elif form.startswith('c_') or form == 'alt_over_sq':
        record('m67_s6_oscillating', form=form, c=c)
    else:
        record('m67_s6_oscillating', form=form)
    hint = ('Look at the even and the odd terms separately: do they approach the same number?' if '(-1)' in f_tex else
            'What do the terms approach as n grows? In a fraction, divide the top and the bottom by n.')
    return q, s, hint, 1, o, letter
