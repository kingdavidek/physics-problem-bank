"""European School kinds, 6P-only S5 geometry and trigonometry (docs/EURSC_MATHS_S4_S5_PLAN.md, Phase 4).

N36 oriented and associated angles on the unit circle, N37 sin² x + cos² x = 1, N38 sin x = a, cos x = a, tan x = a
on [0°, 360°) (and a quadratic in sin or cos), N39 the addition and double-angle formulas with numbers; N40 bases and
linear dependence, N41 the scalar product, N42 orthogonality and the angle between two vectors; N71 the proofs of the
area formula, the sine rule and the cosine rule, steps in order, and N71b their one-step use.

As in Phases 2 and 3: every computed kind records its inputs for ``scripts/gcse_verify/solvers_eursc_maths.py``, and
the wrong options of a multiple-choice kind are computed slips whose notes ``scripts/gcse_verify/mcq_notes.py``
re-derives. No redraw loop draws from a table of tuples (the verification harness walks such a table row by row).
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as F

from generators.eursc.maths_kinds import mcq_kind, practice_kind
from generators.eursc.maths_kinds_common import (
    choice,
    fixed,
    frac,
    minus,
    notes_kept,
    num,
    nz,
    opts,
    practice,
    sopts,
    tex_frac,
)
from generators.shared.utils import proof_steps_answer, proof_steps_problem_extra
from generators.shared.verify_hook import record

F_, I_, D_ = 'foundational', 'intermediate', 'difficult'
_TRIG = {'sin': math.sin, 'cos': math.cos, 'tan': math.tan}
_TRIPLES = ((3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25))


def _deg(v):
    return f'{minus(num(v))}°'


def _value3(fn, x):
    """fn(x°) to three places, halves up, as text."""
    return fixed(F(repr(_TRIG[fn](math.radians(x)))), 3)


# ══════════════════════════════════════════════════════════════════════════════
# N36 oriented and associated angles
# ══════════════════════════════════════════════════════════════════════════════

_COTERMINAL = {F_: (-30, -45, -60, -90, -120, -150, -210, 390, 405, 420, 450, 480, 540),
               I_: (-240, -300, -330, 600, 690, 750, -390, -480, 810)}


@practice_kind('N36', 'unit_circle_trigonometry', 'fi')
def n36_coterminal(tier):
    deg = random.choice(_COTERMINAL[tier])
    v = deg % 360
    q = (f"On the unit circle, the oriented angle <strong>{minus(deg)}°</strong> ends at the same point as an angle from 0° "
         f"up to 360°. Which angle?")
    turns = (v - deg) // 360
    s = (f"Adding or taking away whole turns of 360° gives the same point: {minus(deg)}° "
         f"{'+' if turns > 0 else '−'} {abs(turns) * 360}° = {v}°.")
    record('es_coterminal', deg=deg)
    return practice(q, s, 'Add or take away 360° until the angle is between 0° and 360°.', 1, v)


# (asked function, angle as a function of x, given function); the sign comes from the unit circle
_ASSOC = {
    F_: (('sin', lambda x: 180 - x, 'sin'), ('cos', lambda x: -x, 'cos'), ('cos', lambda x: 90 - x, 'sin'),
         ('sin', lambda x: 90 - x, 'cos')),
    I_: (('cos', lambda x: 180 - x, 'cos'), ('sin', lambda x: 180 + x, 'sin'), ('sin', lambda x: -x, 'sin'),
         ('cos', lambda x: 360 - x, 'cos')),
    D_: (('cos', lambda x: 180 + x, 'cos'), ('tan', lambda x: 180 + x, 'tan'), ('tan', lambda x: 180 - x, 'tan'),
         ('sin', lambda x: 360 - x, 'sin')),
}


def _angle_tex(fn, a):
    return rf"\{fn}({a}°)" if a < 0 else rf"\{fn} {a}°"


def _assoc(tier):
    fn, rel, given = random.choice(_ASSOC[tier])
    x = random.choice([20, 35, 40, 50, 55, 70])
    angle = rel(x)
    v = _value3(given, x)
    sign = 1 if _TRIG[fn](math.radians(angle)) * _TRIG[given](math.radians(x)) > 0 else -1
    return fn, angle, given, x, v, sign


@practice_kind('N36', 'unit_circle_trigonometry', 'fid')
def n36_associated(tier):
    fn, angle, given, x, v, sign = _assoc(tier)
    key = F(v) * sign
    q = (rf"\({_angle_tex(given, x)} \approx {v}\). Without a calculator, give \({_angle_tex(fn, angle)}\). "
         f"(The answer may be negative.)")
    s = (rf"On the unit circle the angles {x}° and {minus(angle)}° are symmetric, so \({_angle_tex(fn, angle)}\) is "
         rf"{'the same as' if sign > 0 else 'the opposite of'} \({_angle_tex(given, x)}\): {minus(num(key, 3))}.")
    record('es_associated', fn=fn, deg=angle, given_fn=given, x=x, value_word=v)
    return practice(q, s, 'Draw both angles on the unit circle and compare the coordinates of their points.', 2, num(key, 3))


@mcq_kind('N36', 'unit_circle_trigonometry', 'fid')
def n36_m_associated(tier):
    # the table rows with tan are left out by filtering, not by redrawing (the harness walks the table row by row)
    fn, rel, given = random.choice([row for row in _ASSOC[tier] if 'tan' not in (row[0], row[2])])
    x = random.choice([20, 35, 40, 50, 55, 70])
    angle = rel(x)
    v = _value3(given, x)
    sign = 1 if _TRIG[fn](math.radians(angle)) * _TRIG[given](math.radians(x)) > 0 else -1
    key = F(v) * sign
    other = F(_value3('cos' if given == 'sin' else 'sin', x))
    tagged = [(-key, 'mcq.es_assoc_sign'), (other, 'mcq.es_assoc_other_ratio'), (-other, 'mcq.es_assoc_other_ratio')]
    o, letter = opts(key, tagged, fmt=lambda c: minus(fixed(c, 3)))
    q = (rf"\({_angle_tex(given, x)} \approx {v}\). Without a calculator, what is \({_angle_tex(fn, angle)}\)? "
         f"(The answer may be negative.)")
    s = (rf"\({_angle_tex(fn, angle)}\) is {'the same as' if sign > 0 else 'the opposite of'} \({_angle_tex(given, x)}\). "
         rf"Answer: <strong>{letter}</strong>")
    record('es_associated', fn=fn, deg=angle, given_fn=given, x=x, value_word=v)
    return q, s, 'Draw both angles on the unit circle and compare the coordinates of their points.', 2, o, letter


@mcq_kind('N36', 'unit_circle_trigonometry', 'fid')
def n36_m_same(tier):
    fn = random.choice(['sin', 'cos'])
    x = random.choice([10, 20, 25, 35, 40, 50, 55, 65, 70, 80])
    if fn == 'sin':
        key, tagged = 180 - x, [(180 + x, 'mcq.es_assoc_half_turn'), (360 - x, 'mcq.es_assoc_cos_pair'),
                                (90 - x, 'mcq.es_assoc_complement')]
    else:
        key, tagged = 360 - x, [(180 + x, 'mcq.es_assoc_half_turn'), (180 - x, 'mcq.es_assoc_sin_pair'),
                                (90 - x, 'mcq.es_assoc_complement')]
    o, letter = opts(key, tagged, fmt=_deg)
    word = 'sine' if fn == 'sin' else 'cosine'
    q = f"Which other angle from 0° up to 360° has the same {word} as {x}°?"
    why = ('Points symmetric in the vertical axis have the same y-coordinate' if fn == 'sin'
           else 'Points symmetric in the horizontal axis have the same x-coordinate')
    s = f"{why}: {key}°. Answer: <strong>{letter}</strong>"
    record('es_same_ratio', fn=fn, deg=x)
    return q, s, 'On the unit circle, sine is the y-coordinate and cosine the x-coordinate of the point.', 1, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N37 sin² x + cos² x = 1
# ══════════════════════════════════════════════════════════════════════════════

_QUADRANTS = {F_: ((0, 90),), I_: ((90, 180), (0, 90)), D_: ((180, 270), (270, 360), (90, 180))}


def _pyth_setup(tier):
    a, b, c = random.choice(_TRIPLES)
    top = random.choice([a, b])
    given = random.choice(['sin', 'cos'])
    lo, hi = random.choice(_QUADRANTS[tier])
    mid = math.radians((lo + hi) / 2)
    other = 'cos' if given == 'sin' else 'sin'
    gv = F(top, c) * (1 if _TRIG[given](mid) > 0 else -1)
    ov = F(math.isqrt(c * c - top * top), c) * (1 if _TRIG[other](mid) > 0 else -1)
    return given, gv, other, ov, lo, hi


def _range_tex(lo, hi):
    return rf"{lo}° \lt x \lt {hi}°"


@practice_kind('N37', 'unit_circle_trigonometry', 'fid')
def n37_find(tier):
    given, gv, other, ov, lo, hi = _pyth_setup(tier)
    ask = 'tan' if tier == D_ and random.random() < 0.5 else other
    key = (gv / ov if given == 'sin' else ov / gv) if ask == 'tan' else ov
    q = rf"\({_range_tex(lo, hi)}\) and \(\{given} x = {tex_frac(gv)}\). Find the exact value of \(\{ask} x\)."
    s = (rf"\(\sin^2 x + \cos^2 x = 1\) gives \(\{other}^2 x = 1 - \left({tex_frac(gv)}\right)^2 = {tex_frac(ov * ov)}\), "
         rf"so \(\{other} x = \pm{tex_frac(abs(ov))}\); for \({_range_tex(lo, hi)}\) it is {minus(frac(ov))}."
         + (rf" Then \(\tan x = \frac{{\sin x}}{{\cos x}} = {tex_frac(key)}\)." if ask == 'tan' else ''))
    record('es_pyth_identity', given=given, num=gv.numerator, den=gv.denominator, lo=lo, hi=hi, ask=ask)
    return practice(q, s, 'Use sin² x + cos² x = 1, then choose the sign from where x is on the unit circle.', 2,
                    frac(key), 'fraction')


@mcq_kind('N37', 'unit_circle_trigonometry', 'fid')
def n37_m_find(tier):
    given, gv, other, ov, lo, hi = _pyth_setup(tier)
    g = abs(gv)
    cands = []
    if ov < 0:
        cands.append((-ov, 'mcq.es_pythid_quadrant'))
    cands += [(1 - g, 'mcq.es_pythid_unsquared'), (1 - g * g, 'mcq.es_pythid_root_missed'), (g / abs(ov), 'mcq.es_pythid_ratio')]
    tagged, seen = [], {frac(ov)}
    for v, note in cands:
        if frac(v) not in seen and len(tagged) < 3:
            seen.add(frac(v))
            tagged.append((v, note))
    o, letter = opts(ov, tagged, fmt=lambda v: minus(frac(v)))
    q = rf"\({_range_tex(lo, hi)}\) and \(\{given} x = {tex_frac(gv)}\). What is \(\{other} x\)?"
    s = (rf"\(\{other}^2 x = 1 - \left({tex_frac(gv)}\right)^2 = {tex_frac(ov * ov)}\), and the sign follows from "
         rf"\({_range_tex(lo, hi)}\): {minus(frac(ov))}. Answer: <strong>{letter}</strong>")
    record('es_pyth_identity', given=given, num=gv.numerator, den=gv.denominator, lo=lo, hi=hi, ask=other)
    return q, s, 'Use sin² x + cos² x = 1, then choose the sign from where x is on the unit circle.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N38 trigonometric equations
# ══════════════════════════════════════════════════════════════════════════════

# exact values k·√r/d
_VALUES = {'sin': ((1, 1, 2), (1, 2, 2), (1, 3, 2)), 'cos': ((1, 1, 2), (1, 2, 2), (1, 3, 2)),
           'tan': ((1, 1, 1), (1, 3, 1), (1, 3, 3))}


def _value_tex(k, r, d):
    top = str(abs(k)) if r == 1 else (rf'\sqrt{{{r}}}' if abs(k) == 1 else rf'{abs(k)}\sqrt{{{r}}}')
    body = top if d == 1 else rf'\frac{{{top}}}{{{d}}}'
    return ('-' if k < 0 else '') + body


def _solutions(fn, k, r, d):
    value = k * math.sqrt(r) / d
    return [x for x in range(360) if not (fn == 'tan' and x % 180 == 90)
            and abs(_TRIG[fn](math.radians(x)) - value) < 1e-9]


@practice_kind('N38', 'unit_circle_trigonometry', 'fid')
def n38_solve(tier):
    fn = random.choice(['sin', 'cos'] if tier == F_ else ['sin', 'cos', 'tan'])
    k, r, d = random.choice(_VALUES[fn])
    if tier == D_ or (tier == I_ and random.random() < 0.5):
        k = -k
    x1, x2 = _solutions(fn, k, r, d)
    q = rf"Solve \(\{fn} x = {_value_tex(k, r, d)}\) for \(0° \le x \lt 360°\). Give both solutions, in degrees."
    rule = {'sin': 'sine is the same at x and at 180° − x',
            'cos': 'cosine is the same at x and at 360° − x',
            'tan': 'tangent is the same at x and at x + 180°'}[fn]
    s = rf"From the exact values and the unit circle ({rule}): x = {x1}° and x = {x2}°."
    record('es_trig_eq', fn=fn, k=k, rad=r, den=d)
    return practice(q, s, 'Find one angle from the exact values, then the second from the symmetry of the unit circle.', 2,
                    f'{x1}|{x2}', 'number_pair', 'Enter both solutions in degrees', answer_labels=['smaller x', 'larger x'],
                    answer_pair_sep='and')


def _set_text(angles):
    angles = sorted(a % 360 for a in angles)
    return f'{angles[0]}° only' if len(angles) == 1 else ' and '.join(f'{a}°' for a in angles)


@mcq_kind('N38', 'unit_circle_trigonometry', 'fid')
def n38_m_solve(tier):
    fn = random.choice(['sin', 'cos'] if tier == F_ else ['sin', 'cos', 'tan'])
    k, r, d = random.choice(_VALUES[fn])
    x1 = _solutions(fn, k, r, d)[0]
    pairs = {'sin': [x1, 180 - x1], 'cos': [x1, 360 - x1], 'tan': [x1, 180 + x1]}
    notes = {'sin': 'mcq.es_trigeq_sin_pair', 'cos': 'mcq.es_trigeq_cos_pair', 'tan': 'mcq.es_trigeq_half_turn'}
    tagged = [(_set_text(pairs[f]), notes[f]) for f in ('sin', 'cos', 'tan') if f != fn]
    tagged.append((_set_text([x1]), 'mcq.es_trigeq_one_solution'))
    o, letter = sopts(_set_text(pairs[fn]), tagged)
    q = rf"Solve \(\{fn} x = {_value_tex(k, r, d)}\) for \(0° \le x \lt 360°\)."
    s = (rf"x = {x1}° from the exact values, and the symmetry of the unit circle gives the second solution: "
         rf"{_set_text(pairs[fn])}. Answer: <strong>{letter}</strong>")
    record('es_trig_eq', fn=fn, k=k, rad=r, den=d)
    return q, s, 'Find one angle from the exact values, then the second from the symmetry of the unit circle.', 2, o, letter


_ROOTS = (F(1), F(-1), F(1, 2), F(-1, 2), F(0))


@practice_kind('N38', 'unit_circle_trigonometry', 'd')
def n38_count(tier):
    fn = random.choice(['sin', 'cos'])
    r1, r2 = random.sample(_ROOTS, 2)
    q1, p1, q2, p2 = r1.denominator, r1.numerator, r2.denominator, r2.numerator
    a, b, c = q1 * q2, -(q1 * p2 + q2 * p1), p1 * p2
    n1, n2 = (len(_solutions(fn, rt.numerator, 1, rt.denominator)) for rt in (r1, r2))
    s_tex = rf'\{fn}'
    text = []
    for co, t in ((a, rf'{s_tex}^2 x'), (b, rf'{s_tex} x'), (c, '')):
        if co == 0:
            continue
        body = (str(abs(co)) if (abs(co) != 1 or not t) else '') + t
        text.append(('-' if co < 0 else '') + body if not text else f"{'-' if co < 0 else '+'} {body}")
    q = rf"How many solutions does \({' '.join(text)} = 0\) have for \(0° \le x \lt 360°\)?"
    s = (rf"Put s = \({s_tex} x\): the quadratic in s has the roots {minus(frac(r1))} and {minus(frac(r2))}. They give "
         rf"{n1} and {n2} angles in [0°, 360°): {n1 + n2} solutions.")
    record('es_trig_quadratic', fn=fn, a=a, b=b, c=c)
    return practice(q, s, 'Solve the quadratic in sin x (or cos x) first; then count the angles for each value.', 3, n1 + n2)


# ══════════════════════════════════════════════════════════════════════════════
# N39 the addition and double-angle formulas
# ══════════════════════════════════════════════════════════════════════════════

def _double_setup(tier):
    a, b, c = random.choice(_TRIPLES)
    s = F(random.choice([a, b]), c)
    lo, hi = (0, 90) if tier == F_ else random.choice(((0, 90), (90, 180)))
    co = F(math.isqrt(c * c - s.numerator ** 2), c) * (1 if hi <= 90 else -1)
    return s, co, lo, hi


@practice_kind('N39', 'unit_circle_trigonometry', 'fid')
def n39_double(tier):
    s, co, lo, hi = _double_setup(tier)
    ask = 'sin' if tier == F_ else random.choice(['sin', 'cos'])
    key = 2 * s * co if ask == 'sin' else co * co - s * s
    q = rf"\({_range_tex(lo, hi)}\) and \(\sin x = {tex_frac(s)}\). Find the exact value of \(\{ask} 2x\)."
    sol = (rf"First \(\cos x = {tex_frac(co)}\) (from \(\sin^2 x + \cos^2 x = 1\), with the sign for "
           rf"\({_range_tex(lo, hi)}\)). Then "
           + (rf"\(\sin 2x = 2\sin x\cos x = {tex_frac(key)}\)." if ask == 'sin'
              else rf"\(\cos 2x = \cos^2 x - \sin^2 x = {tex_frac(key)}\)."))
    record('es_double_angle', s_num=s.numerator, s_den=s.denominator, lo=lo, hi=hi, ask=ask)
    return practice(q, sol, 'Find cos x first; then use sin 2x = 2 sin x cos x, or cos 2x = cos² x − sin² x.', 3, frac(key),
                    'fraction')


@mcq_kind('N39', 'unit_circle_trigonometry', 'fid')
def n39_m_double(tier):
    s, co, lo, hi = _double_setup(tier)
    key = 2 * s * co
    tagged = [(2 * s, 'mcq.es_double_twice'), (2 * s * s, 'mcq.es_double_sin_squared'), (s * co, 'mcq.es_double_two_missed')]
    o, letter = opts(key, tagged, fmt=lambda v: minus(frac(v)))
    q = rf"\({_range_tex(lo, hi)}\) and \(\sin x = {tex_frac(s)}\). What is \(\sin 2x\)?"
    sol = rf"\(\cos x = {tex_frac(co)}\), so \(\sin 2x = 2\sin x\cos x = {tex_frac(key)}\). Answer: <strong>{letter}</strong>"
    record('es_double_angle', s_num=s.numerator, s_den=s.denominator, lo=lo, hi=hi, ask='sin')
    return q, sol, 'sin 2x is not 2 sin x: use sin 2x = 2 sin x cos x.', 2, o, letter


@practice_kind('N39', 'unit_circle_trigonometry', 'id')
def n39_compound(tier):
    (a1, b1, c1), (a2, b2, c2) = random.sample(_TRIPLES, 2)
    sa, cb = F(random.choice([a1, b1]), c1), F(random.choice([a2, b2]), c2)
    ca = F(math.isqrt(c1 * c1 - sa.numerator ** 2), c1)
    sb = F(math.isqrt(c2 * c2 - cb.numerator ** 2), c2)
    ask = random.choice(['sin+', 'sin-', 'cos+', 'cos-'])
    key = {'sin+': sa * cb + ca * sb, 'sin-': sa * cb - ca * sb, 'cos+': ca * cb - sa * sb, 'cos-': ca * cb + sa * sb}[ask]
    fn, op = ask[:3], ask[3]
    q = (rf"A and B are acute angles with \(\sin A = {tex_frac(sa)}\) and \(\cos B = {tex_frac(cb)}\). Find the exact value "
         rf"of \(\{fn}(A {op} B)\).")
    formula = {'sin+': r'\sin A\cos B + \cos A\sin B', 'sin-': r'\sin A\cos B - \cos A\sin B',
               'cos+': r'\cos A\cos B - \sin A\sin B', 'cos-': r'\cos A\cos B + \sin A\sin B'}[ask]
    sol = (rf"\(\cos A = {tex_frac(ca)}\) and \(\sin B = {tex_frac(sb)}\) (both positive, the angles are acute). "
           rf"\(\{fn}(A {op} B) = {formula} = {tex_frac(key)}\).")
    record('es_compound_angle', sa_num=sa.numerator, sa_den=sa.denominator, cb_num=cb.numerator, cb_den=cb.denominator,
           ask=ask)
    return practice(q, sol, 'Find cos A and sin B with sin² + cos² = 1, then use the addition formula.', 3, frac(key), 'fraction')


# exact values as ({radicand: coefficient}, denominator), for the compound angles 15°, 75° and 105°
_SPECIAL = {('sin', 30): ({1: 1}, 2), ('cos', 30): ({3: 1}, 2), ('sin', 45): ({2: 1}, 2), ('cos', 45): ({2: 1}, 2),
            ('sin', 60): ({3: 1}, 2), ('cos', 60): ({1: 1}, 2)}
_SPLIT = {15: (45, 30, '-'), 75: (45, 30, '+'), 105: (60, 45, '+')}


def _mul(u, v):
    (tu, du), (tv, dv) = u, v
    out = {}
    for r1, c1 in tu.items():
        for r2, c2 in tv.items():
            r, k = r1 * r2, 1
            for j in range(2, 10):
                while r % (j * j) == 0:
                    r, k = r // (j * j), k * j
            out[r] = out.get(r, 0) + c1 * c2 * k
    return out, du * dv


def _add(u, v, sign=1):
    (tu, du), (tv, dv) = u, v
    out = dict(tu)
    for r, c in tv.items():
        out[r] = out.get(r, 0) + sign * c
    return {r: c for r, c in out.items() if c}, du


def _surd_text(v):
    terms, d = v
    parts = []
    for r, c in terms.items():
        body = str(abs(c)) if r == 1 else ('√' + str(r) if abs(c) == 1 else f'{abs(c)}√{r}')
        parts.append(('−' if c < 0 else '') + body if not parts else f"{'−' if c < 0 else '+'} {body}")
    top = ' '.join(parts)
    return f'({top})/{d}' if len(parts) > 1 else f'{top}/{d}'


def _compound(fn, deg, flip=False):
    a, b, op = _SPLIT[deg]
    sg = 1 if op == '+' else -1
    if fn == 'sin':
        first, second, s2 = _mul(_SPECIAL[('sin', a)], _SPECIAL[('cos', b)]), _mul(_SPECIAL[('cos', a)], _SPECIAL[('sin', b)]), sg
    else:
        first, second, s2 = _mul(_SPECIAL[('cos', a)], _SPECIAL[('cos', b)]), _mul(_SPECIAL[('sin', a)], _SPECIAL[('sin', b)]), -sg
    return _add(first, second, -s2 if flip else s2)


@mcq_kind('N39', 'unit_circle_trigonometry', 'id')
def n39_m_exact(tier):
    fn = random.choice(['sin', 'cos'])
    deg = random.choice([15, 75, 105])
    a, b, op = _SPLIT[deg]
    key = _surd_text(_compound(fn, deg))
    added = _add(_SPECIAL[(fn, a)], _SPECIAL[(fn, b)], 1 if op == '+' else -1)
    product = _mul(_SPECIAL[(fn, a)], _SPECIAL[(fn, b)])
    tagged = [(_surd_text(_compound(fn, deg, flip=True)), 'mcq.es_compound_sign'),
              (_surd_text(added), 'mcq.es_compound_added'), (_surd_text(product), 'mcq.es_compound_product')]
    o, letter = sopts(key, tagged)
    q = rf"Use \({deg}° = {a}° {op} {b}°\) to find the exact value of \(\{fn} {deg}°\)."
    formula = (rf"\sin {a}°\cos {b}° {op} \cos {a}°\sin {b}°" if fn == 'sin'
               else rf"\cos {a}°\cos {b}° {'-' if op == '+' else '+'} \sin {a}°\sin {b}°")
    s = rf"\(\{fn}({a}° {op} {b}°) = {formula}\) = {key}. Answer: <strong>{letter}</strong>"
    record('es_compound_exact', fn=fn, deg=deg, a=a, b=b)
    return q, s, 'Use the addition formula with the exact values of 30°, 45° and 60°.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N40 bases and linear dependence, N41 the scalar product, N42 orthogonality and angles
# ══════════════════════════════════════════════════════════════════════════════

def _vec(v):
    return rf"\begin{{pmatrix}} {v[0]} \\ {v[1]} \end{{pmatrix}}"


def _small_vec():
    while True:
        v = (nz(-6, 6), nz(-6, 6))
        if v[0] != v[1]:
            return v


_DEP, _INDEP = 'dependent: one is a multiple of the other', 'independent: neither is a multiple of the other'


@practice_kind('N40', 'vectors_2d', 'fid')
def n40_dependent(tier):
    u = _small_vec()
    m = random.choice([2, 3, -2] if tier == F_ else [2, 3, -2, -1, -3])
    v = (u[0] * m, u[1] * m)
    if random.random() < 0.5:
        v = (v[0], v[1] + random.choice([-1, 1]))
    det = u[0] * v[1] - u[1] * v[0]
    q = rf"Are \(\vec u = {_vec(u)}\) and \(\vec v = {_vec(v)}\) linearly dependent?"
    s = (rf"They are dependent exactly when \(u_1v_2 - u_2v_1 = 0\); here it is {minus(det)}, so "
         rf"{'one vector is a multiple of the other' if det == 0 else 'neither is a multiple of the other'}. Answer: {{L}}")
    record('es_vec_dependent', u=u, v=v)
    return choice(q, s, 'Is one vector a number times the other? Compare the ratios of their components.', 1, [_DEP, _INDEP],
                  _DEP if det == 0 else _INDEP)


def _k_setup():
    while True:
        p, k0, m = random.randint(1, 5), random.randint(1, 6), random.choice([2, 3, 4])
        q, r = m * p, m * k0
        tagged = [(r * m, 'mcq.es_vec_ratio_inverted'), (r - (q - p), 'mcq.es_vec_added'), (r, 'mcq.es_vec_copied')]
        if len({v for v, _ in tagged} | {k0}) == 4 and all(v > 0 for v, _ in tagged):
            return p, q, r, k0, tagged


@practice_kind('N40', 'vectors_2d', 'fid')
def n40_k(tier):
    p, q, r, k0, _tagged = _k_setup()
    qs = rf"\(\vec u = \begin{{pmatrix}} {p} \\ k \end{{pmatrix}}\) and \(\vec v = {_vec((q, r))}\) are linearly dependent. Find k."
    s = rf"Dependent: \(\vec v = {q // p}\vec u\) (compare the first components), so {r} = {q // p}k and k = {k0}."
    record('es_vec_k', p=p, v=(q, r))
    return practice(qs, s, 'Find the number that turns the first component of u into that of v.', 2, k0)


@mcq_kind('N40', 'vectors_2d', 'fid')
def n40_m_k(tier):
    p, q, r, k0, tagged = _k_setup()
    o, letter = opts(k0, tagged)
    qs = rf"\(\vec u = \begin{{pmatrix}} {p} \\ k \end{{pmatrix}}\) and \(\vec v = {_vec((q, r))}\) are linearly dependent. What is k?"
    s = rf"\(\vec v = {q // p}\vec u\), so k = {r} ÷ {q // p} = {k0}. Answer: <strong>{letter}</strong>"
    record('es_vec_k', p=p, v=(q, r))
    return qs, s, 'Find the number that turns the first component of u into that of v.', 2, o, letter


def _two_terms(p, q):
    """p·a + q·b as written: 3a - b, -2a + 5b."""
    head = ('-' if p < 0 else '') + ('' if abs(p) == 1 else str(abs(p))) + 'a'
    return f"{head} {'-' if q < 0 else '+'} {'' if abs(q) == 1 else abs(q)}b"


@practice_kind('N40', 'vectors_2d', 'id')
def n40_combination(tier):
    while True:
        u, v = _small_vec(), _small_vec()
        if u[0] * v[1] - u[1] * v[0] != 0:
            break
    a, b = nz(-4, 4), nz(-4, 4)
    w = (a * u[0] + b * v[0], a * u[1] + b * v[1])
    q = (rf"\(\vec u = {_vec(u)}\) and \(\vec v = {_vec(v)}\) form a basis. Write \(\vec w = {_vec(w)}\) as "
         rf"\(\vec w = a\vec u + b\vec v\). Give a and b.")
    eq = [_two_terms(u[j], v[j]) for j in (0, 1)]
    s = (rf"One equation for each component: \({eq[0]} = {w[0]}\) and \({eq[1]} = {w[1]}\). "
         rf"Solving: a = {minus(a)}, b = {minus(b)}.")
    record('es_vec_combination', u=u, v=v, w=w)
    return practice(q, s, 'Write one equation for each component and solve the pair.', 3, f'{a}|{b}', 'number_pair',
                    'Enter a and b', answer_labels=['a', 'b'], answer_pair_sep='and')


def _dot_setup():
    while True:
        u, v = _small_vec(), _small_vec()
        if min(u + v) < -1:                    # a printed "−2" or less: negative options are expected
            return u, v


@practice_kind('N41', 'vectors_2d', 'fid')
def n41_dot(tier):
    u, v = _dot_setup()
    d = u[0] * v[0] + u[1] * v[1]
    q = rf"\(\vec u = {_vec(u)}\) and \(\vec v = {_vec(v)}\). Work out the scalar product \(\vec u \cdot \vec v\)."
    s = rf"\(\vec u \cdot \vec v = u_1v_1 + u_2v_2 = ({u[0]})({v[0]}) + ({u[1]})({v[1]}) = {d}\)."
    record('es_dot', u=u, v=v)
    return practice(q, s, 'Multiply the first components, multiply the second components, and add.', 2, d)


@mcq_kind('N41', 'vectors_2d', 'fid')
def n41_m_dot(tier):
    while True:
        u, v = _dot_setup()
        d = u[0] * v[0] + u[1] * v[1]
        tagged = [(u[0] * v[1] + u[1] * v[0], 'mcq.es_dot_crossed'), (u[0] * v[0] - u[1] * v[1], 'mcq.es_dot_subtracted'),
                  ((u[0] + u[1]) * (v[0] + v[1]), 'mcq.es_dot_sums')]
        if len({x for x, _ in tagged} | {d}) == 4:
            break
    o, letter = opts(d, tagged, fmt=lambda x: minus(x))
    q = rf"\(\vec u = {_vec(u)}\) and \(\vec v = {_vec(v)}\). What is \(\vec u \cdot \vec v\)?"
    s = rf"\(u_1v_1 + u_2v_2 = {d}\). Answer: <strong>{letter}</strong>"
    record('es_dot', u=u, v=v)
    return q, s, 'Multiply the first components, multiply the second components, and add.', 2, o, letter


@practice_kind('N41', 'vectors_2d', 'id')
def n41_dot_angle(tier):
    deg = random.choice([60, 120, 90, 180] if tier == D_ else [60, 120])
    while True:
        mu, mv = random.randint(2, 9), random.randint(2, 9)
        if (mu * mv) % 2 == 0:
            break
    key = {60: F(mu * mv, 2), 120: F(-mu * mv, 2), 90: F(0), 180: F(-mu * mv)}[deg]
    q = (rf"\(|\vec u| = {mu}\), \(|\vec v| = {mv}\) and the angle between \(\vec u\) and \(\vec v\) is {deg}°. Work out "
         rf"\(\vec u \cdot \vec v\).")
    s = rf"\(\vec u \cdot \vec v = |\vec u||\vec v|\cos\theta = {mu} \times {mv} \times \cos {deg}° = {num(key)}\)."
    record('es_dot_angle', mu=mu, mv=mv, deg=deg)
    return practice(q, s, 'Use u · v = |u| |v| cos θ, with the exact value of cos θ.', 2, num(key))


def _perp_setup():
    while True:
        a, b, c = nz(-6, 6), nz(-6, 6), nz(-6, 6)
        if (a * b) % c or (a * c) % b:
            continue
        key = -a * b // c
        tagged = [(a * b // c, 'mcq.es_perp_sign'), (a * c // b, 'mcq.es_perp_parallel'), (-a * b * c, 'mcq.es_perp_multiplied')]
        if len({v for v, _ in tagged} | {key}) == 4 and min(a, b, c) < -1:
            return a, b, c, key, tagged


@practice_kind('N42', 'vectors_2d', 'fid')
def n42_perp_k(tier):
    a, b, c, key, _tagged = _perp_setup()
    q = rf"\(\vec u = \begin{{pmatrix}} {a} \\ k \end{{pmatrix}}\) and \(\vec v = {_vec((b, c))}\) are perpendicular. Find k."
    s = rf"Perpendicular means \(\vec u \cdot \vec v = 0\): \(({a})({b}) + ({c})k = 0\), so k = {minus(key)}."
    record('es_perp_k', a=a, v=(b, c))
    return practice(q, s, 'Two vectors are perpendicular when their scalar product is zero.', 2, key)


@mcq_kind('N42', 'vectors_2d', 'fid')
def n42_m_perp_k(tier):
    a, b, c, key, tagged = _perp_setup()
    o, letter = opts(key, tagged, fmt=lambda x: minus(x))
    q = rf"\(\vec u = \begin{{pmatrix}} {a} \\ k \end{{pmatrix}}\) and \(\vec v = {_vec((b, c))}\) are perpendicular. What is k?"
    s = rf"\(\vec u \cdot \vec v = 0\) gives \({a * b} + ({c})k = 0\), so k = {minus(key)}. Answer: <strong>{letter}</strong>"
    record('es_perp_k', a=a, v=(b, c))
    return q, s, 'Two vectors are perpendicular when their scalar product is zero.', 2, o, letter


def _angle_setup():
    while True:
        u, v = _small_vec(), _small_vec()
        d = u[0] * v[0] + u[1] * v[1]
        cos = d / math.sqrt((u[0] ** 2 + u[1] ** 2) * (v[0] ** 2 + v[1] ** 2))
        if abs(cos) < 0.97 and d and min(u + v) < -1 and abs(round(cos * 2) - cos * 2) > 0.02:
            return u, v, math.degrees(math.acos(cos)), cos


def _angle_fmt(v):
    """An angle in degrees to 1 place with its unit; a small value (radians, a cosine) to 2 places."""
    return f'{fixed(v, 1)}°' if abs(v) > 3.5 else minus(fixed(v, 2))


@practice_kind('N42', 'vectors_2d', 'id')
def n42_angle(tier):
    u, v, theta, cos = _angle_setup()
    d = u[0] * v[0] + u[1] * v[1]
    q = rf"Find the angle between \(\vec u = {_vec(u)}\) and \(\vec v = {_vec(v)}\), in degrees, to 1 decimal place."
    s = (rf"\(\cos\theta = \frac{{\vec u \cdot \vec v}}{{|\vec u||\vec v|}} = \frac{{{d}}}{{\sqrt{{{u[0] ** 2 + u[1] ** 2}}}"
         rf"\sqrt{{{v[0] ** 2 + v[1] ** 2}}}}} \approx {cos:.4f}\), so θ ≈ {theta:.1f}°.")
    record('es_vec_angle', u=u, v=v)
    return practice(q, s, 'cos θ is the scalar product divided by the product of the lengths.', 3, fixed(F(repr(theta)), 1))


@mcq_kind('N42', 'vectors_2d', 'id')
def n42_m_angle(tier):
    while True:
        u, v, theta, cos = _angle_setup()
        tagged = [(F(repr(180 - theta)), 'mcq.es_vecangle_supplement'), (F(repr(math.radians(theta))), 'mcq.es_vecangle_radians'),
                  (F(repr(cos)), 'mcq.es_vecangle_cos')]
        texts = {_angle_fmt(t) for t, _ in tagged} | {_angle_fmt(F(repr(theta)))}
        if len(texts) == 4 and abs(theta - 90) > 2:
            break
    o, letter = opts(F(repr(theta)), tagged, fmt=_angle_fmt)
    q = rf"What is the angle between \(\vec u = {_vec(u)}\) and \(\vec v = {_vec(v)}\), to 1 decimal place?"
    s = (rf"\(\cos\theta = \frac{{\vec u \cdot \vec v}}{{|\vec u||\vec v|}} \approx {cos:.4f}\), so θ ≈ {theta:.1f}°. "
         rf"Answer: <strong>{letter}</strong>")
    record('es_vec_angle', u=u, v=v)
    return q, s, 'cos θ is the scalar product divided by the product of the lengths. Then take the inverse cosine.', 2, o, letter


_ORTHO = ('orthonormal: perpendicular unit vectors', 'orthogonal, but not both of length 1', 'not orthogonal')


def _frac_vec(v):
    return rf"\begin{{pmatrix}} {tex_frac(v[0])} \\ {tex_frac(v[1])} \end{{pmatrix}}"


@practice_kind('N42', 'vectors_2d', 'd')
def n42_orthonormal(tier):
    a, b, c = random.choice(_TRIPLES)
    kind = random.choice(['ortho', 'ortho', 'scaled', 'not'])
    u = (F(a, c), F(b, c))
    if kind == 'ortho':
        v = (F(-b, c), F(a, c))
    elif kind == 'scaled':
        u, v = (F(a), F(b)), (F(-b), F(a))
    else:
        v = (F(b, c), F(a, c))
    dot = u[0] * v[0] + u[1] * v[1]
    unit = u[0] ** 2 + u[1] ** 2 == 1 and v[0] ** 2 + v[1] ** 2 == 1
    correct = _ORTHO[2] if dot else (_ORTHO[0] if unit else _ORTHO[1])
    q = rf"Is the basis \(\vec u = {_frac_vec(u)}\), \(\vec v = {_frac_vec(v)}\) orthonormal?"
    s = (rf"\(\vec u \cdot \vec v = {tex_frac(dot)}\), and the squared lengths are {frac(u[0] ** 2 + u[1] ** 2)} and "
         rf"{frac(v[0] ** 2 + v[1] ** 2)}. Answer: {{L}}")
    record('es_orthonormal', u=tuple((x.numerator, x.denominator) for x in u), v=tuple((x.numerator, x.denominator) for x in v))
    return choice(q, s, 'Orthonormal: the scalar product is 0 and each vector has length 1.', 2, list(_ORTHO), correct)


# ══════════════════════════════════════════════════════════════════════════════
# N71 the proofs, steps in order
# ══════════════════════════════════════════════════════════════════════════════

_PROOFS = {
    'area': ('the area formula, area = ½ab sin C',
             ('Draw the height h from A to the line BC.',
              'In the right-angled triangle with hypotenuse AC, sin C = h/b.',
              'So h = b sin C.',
              'The area is ½ × base × height = ½ × a × h.',
              'So the area is ½ab sin C.'),
             ('So h = b cos C.', 'The area is a × h.', 'In the right-angled triangle with hypotenuse AC, cos C = h/b.')),
    'sine': ('the sine rule, a/sin A = b/sin B',
             ('Draw the height h from C to the line AB.',
              'In the right-angled triangle that contains A, sin A = h/b, so h = b sin A.',
              'In the right-angled triangle that contains B, sin B = h/a, so h = a sin B.',
              'So b sin A = a sin B.',
              'Divide both sides by sin A sin B: a/sin A = b/sin B.'),
             ('In the right-angled triangle that contains A, cos A = h/b, so h = b cos A.', 'So a sin A = b sin B.',
              'Divide both sides by sin A sin B: sin A/a = b/sin B.')),
    'cosine': ('the cosine rule, a² = b² + c² − 2bc cos A',
               ('Draw the height CH from C to AB; write AH = x, so HB = c − x.',
                'In triangle AHC: CH² = b² − x².',
                'In triangle BHC: CH² = a² − (c − x)².',
                'So b² − x² = a² − (c − x)², which gives a² = b² + c² − 2cx.',
                'In triangle AHC, x = b cos A.',
                'So a² = b² + c² − 2bc cos A.'),
               ('So a² = b² + c² + 2bc cos A.', 'In triangle AHC, x = b sin A.', 'In triangle BHC: CH² = a² + (c − x)².')),
}
_PROOF_FOR = {F_: 'area', I_: 'sine', D_: 'cosine'}
# The steps a step needs first (1-based positions; a position not listed needs the one before it): two steps that do
# not depend on each other may come in either order (Phase 6 review: the strict chain marked valid orders wrong).
_PROOF_AFTER = {'area': {4: (1,), 5: (3, 4)}, 'sine': {3: (1,), 4: (2, 3)},
                'cosine': {3: (1,), 4: (2, 3), 5: (1,), 6: (4, 5)}}


def _proof_needs(proof, i):
    """The 0-based steps that step ``i`` (0-based) of ``proof`` needs first."""
    pos = i + 1
    return tuple(p - 1 for p in _PROOF_AFTER[proof].get(pos, (pos - 1,) if pos > 1 else ()))


def _proof_available(proof, i, done):
    """True when step ``i`` can come next once the first ``done`` steps are shown."""
    return i >= done and all(n < done for n in _proof_needs(proof, i))
_PROOF_NOTE = ('In triangle ABC, a = BC, b = CA and c = AB, and the angles at A, B and C are called A, B and C. '
               'The angles A, B and C are acute.')


@practice_kind('N71', 'sine_cosine_rules', 'fid')
def n71_order(tier):
    proof = _PROOF_FOR[tier]
    title, steps, wrong = _PROOFS[proof]
    bank = [{'id': f's{i + 1}', 'text': t} for i, t in enumerate(steps)]
    bank += [{'id': f'd{j + 1}', 'text': t} for j, t in enumerate(wrong[:2])]
    random.shuffle(bank)
    q = f"{_PROOF_NOTE} Put the steps of the proof of {title} in order. Two of the steps are not true; leave them out."
    s = 'The proof: ' + ' '.join(f'({i + 1}) {t}' for i, t in enumerate(steps))
    record('es_proof_order', proof=proof)
    extra = proof_steps_problem_extra(proof_steps_answer([f's{i + 1}' for i in range(len(steps))], bank,
                                                         format_hint='Put the proof steps in order',
                                                         after=_PROOF_AFTER[proof]))
    return {'q': q, 's': s, 'hint': 'Start with the height; then use sin or cos in the right-angled triangles.',
            'marks': 3, 'extra': extra}


@mcq_kind('N71', 'sine_cosine_rules', 'fid')
def n71_m_next(tier):
    proof = random.choice(['area', 'sine'] if tier == F_ else ['area', 'sine', 'cosine'])
    title, steps, wrong = _PROOFS[proof]
    done = random.randint(1, len(steps) - 2)
    key = steps[done]
    # a later step only when it cannot come next yet: one that needs only the steps shown is a second right answer
    ahead = [steps[j] for j in range(done + 1, len(steps)) if not _proof_available(proof, j, done)]
    tagged = [(ahead[0], 'mcq.es_proof_step_ahead') if ahead else (wrong[2], 'mcq.es_proof_false_step'),
              (wrong[0], 'mcq.es_proof_false_step'),
              (steps[done - 1], 'mcq.es_proof_step_repeated') if done >= 2 else (wrong[1], 'mcq.es_proof_false_step')]
    o, letter = sopts(key, tagged)
    so_far = ' '.join(f'({i + 1}) {t}' for i, t in enumerate(steps[:done]))
    q = f"{_PROOF_NOTE} A proof of {title} begins: {so_far} Which step comes next?"
    s = f"The next step is: {key} Answer: <strong>{letter}</strong>"
    record('es_proof_next', proof=proof, done=done)
    return q, s, 'Each step uses only what the earlier steps have shown.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N71b the rules used once
# ══════════════════════════════════════════════════════════════════════════════

_TRI = 'In triangle ABC, a = BC, b = CA and c = AB.'


def _whole_cos_cases():
    """(a, b, C, c): c² = a² + b² − 2ab cos C with C = 60° or 120° and c whole."""
    out = []
    for a in range(2, 17):
        for b in range(a + 1, 17):
            for C, t in ((60, -1), (120, 1)):
                c2 = a * a + b * b + t * a * b
                c = math.isqrt(c2)
                if c * c == c2:
                    out.append((a, b, C, c))
    return out


@practice_kind('N71b', 'sine_cosine_rules', 'fid')
def n71b_area(tier):
    a, b = random.randint(3, 12), random.randint(3, 12)
    if tier == F_:
        C = random.choice([30, 150])
        while (a * b) % 4:
            a += 1
        key = num(F(a * b, 4))
        q = f"{_TRI} a = {a} cm, b = {b} cm and the angle C = {C}°. Find the area of the triangle, in cm²."
    else:
        C = random.choice([35, 48, 62, 75, 110, 125])
        key = fixed(F(repr(0.5 * a * b * math.sin(math.radians(C)))), 1)
        q = (f"{_TRI} a = {a} cm, b = {b} cm and the angle C = {C}°. Find the area of the triangle, in cm², to 1 "
             f"decimal place.")
    s = f"Area = ½ab sin C = ½ × {a} × {b} × sin {C}° = {key} cm²."
    record('es_tri_area', a=a, b=b, C=C)
    return practice(q, s, 'The area is half of a times b times the sine of the angle between them.', 2, key)


@practice_kind('N71b', 'sine_cosine_rules', 'fi')
def n71b_cos_side(tier):
    if tier == F_:
        a, b, C, c = random.choice(_whole_cos_cases())
        q = f"{_TRI} a = {a}, b = {b} and the angle C = {C}°. Use the cosine rule to find c."
        key = str(c)
    else:
        a, b, C = random.randint(4, 15), random.randint(4, 15), random.choice([38, 52, 67, 81, 104, 118])
        key = fixed(F(repr(math.sqrt(a * a + b * b - 2 * a * b * math.cos(math.radians(C))))), 1)
        q = f"{_TRI} a = {a}, b = {b} and the angle C = {C}°. Use the cosine rule to find c, to 1 decimal place."
    s = rf"\(c^2 = a^2 + b^2 - 2ab\cos C = {a}^2 + {b}^2 - 2 \times {a} \times {b} \times \cos {C}°\), so c = {key}."
    record('es_cos_rule_side', a=a, b=b, C=C)
    return practice(q, s, 'c² = a² + b² − 2ab cos C, then take the square root.', 2, key)


def _sine_setup():
    a = random.randint(5, 15)
    A, B = random.sample([35, 42, 50, 58, 64, 71, 80], 2)
    b = a * math.sin(math.radians(B)) / math.sin(math.radians(A))
    return a, A, B, b


@practice_kind('N71b', 'sine_cosine_rules', 'fi')
def n71b_sin_side(tier):
    a, A, B, b = _sine_setup()
    key = fixed(F(repr(b)), 1)
    q = f"{_TRI} a = {a} cm, the angle A = {A}° and the angle B = {B}°. Use the sine rule to find b, to 1 decimal place."
    s = rf"\(\frac{{b}}{{\sin B}} = \frac{{a}}{{\sin A}}\), so \(b = \frac{{{a}\sin {B}°}}{{\sin {A}°}} \approx {b:.3f}\): b = {key} cm."
    record('es_sin_rule_side', a=a, A=A, B=B)
    return practice(q, s, 'a over sin A equals b over sin B: multiply both sides by sin B.', 2, key)


@practice_kind('N71b', 'sine_cosine_rules', 'id')
def n71b_cos_angle(tier):
    a, b, C, c = random.choice(_whole_cos_cases())
    q = f"{_TRI} a = {a}, b = {b} and c = {c}. Find the angle C, in degrees."
    s = (rf"\(\cos C = \frac{{a^2 + b^2 - c^2}}{{2ab}} = \frac{{{a * a + b * b - c * c}}}{{{2 * a * b}}} = "
         rf"{tex_frac(F(a * a + b * b - c * c, 2 * a * b))}\), so C = {C}°.")
    record('es_cos_rule_angle', a=a, b=b, c=c)
    return practice(q, s, 'Rearrange the cosine rule for cos C, then use the exact values.', 2, C)


@mcq_kind('N71b', 'sine_cosine_rules', 'fid')
def n71b_m_area(tier):
    while True:
        a, b = random.randint(3, 12), random.randint(3, 12)
        # foundational: sin C = ½ (30° or 150°), no calculator, as the practice kind (plan section 15)
        C = 30 if tier == F_ else random.choice([35, 48, 55, 62, 75])
        r = math.radians(C)
        area = F(a * b, 4) if tier == F_ else F(repr(0.5 * a * b * math.sin(r)))
        tagged = [(F(repr(0.5 * a * b * math.cos(r))), 'mcq.es_area_cos')]
        if tier == F_:
            tagged += [(F(a * b, 2), 'mcq.es_area_sin_missed'), (F(a * b), 'mcq.es_area_ab')]
        else:
            tagged += [(F(repr(a * b * math.sin(r))), 'mcq.es_area_half_missed'), (F(a * b, 2), 'mcq.es_area_sin_missed')]
        shown = {fixed(v, 1) for v, _ in tagged} | {fixed(area, 1)}
        if len(shown) == 4 and notes_kept(area, [v for v, _ in tagged], lambda v: fixed(v, 1)):
            break
    o, letter = opts(area, tagged, fmt=lambda v: fixed(v, 1))
    q = f"{_TRI} a = {a} cm, b = {b} cm and the angle C = {C}°. What is the area of the triangle in cm², to 1 decimal place?"
    if tier == F_:
        q = (f"{_TRI} a = {a} cm, b = {b} cm and the angle C = {C}°, so sin C = ½. What is the area of the triangle in "
             f"cm², to 1 decimal place?")
    s = f"Area = ½ab sin C = ½ × {a} × {b} × sin {C}° ≈ {fixed(area, 1)} cm². Answer: <strong>{letter}</strong>"
    if tier == F_:
        s = f"Area = ½ab sin C = ½ × {a} × {b} × ½ = {fixed(area, 1)} cm². Answer: <strong>{letter}</strong>"
    record('es_tri_area', a=a, b=b, C=C)
    return q, s, 'The area is half of a times b times the sine of the angle between them.', 2, o, letter


@mcq_kind('N71b', 'sine_cosine_rules', 'fid')
def n71b_m_cos_side(tier):
    while True:
        if tier == F_:                      # a whole-number triangle with 60° or 120°, as the practice kind
            a, b, C, _c = random.choice(_whole_cos_cases())
        else:
            a, b, C = random.randint(4, 15), random.randint(4, 15), random.choice([38, 52, 67, 81])
        r = math.radians(C)
        c2 = a * a + b * b - 2 * a * b * math.cos(r)
        c = F(repr(math.sqrt(c2))) if tier != F_ else F(_c)
        tagged = [(F(repr(math.sqrt(a * a + b * b + 2 * a * b * math.cos(r)))), 'mcq.es_cosrule_sign'),
                  (F(repr(c2)), 'mcq.es_root_not_taken'), (F(repr(math.sqrt(a * a + b * b))), 'mcq.es_cosrule_pythagoras')]
        shown = {fixed(v, 1) for v, _ in tagged} | {fixed(c, 1)}
        if len(shown) == 4 and notes_kept(c, [v for v, _ in tagged], lambda v: fixed(v, 1)):
            break
    o, letter = opts(c, tagged, fmt=lambda v: fixed(v, 1))
    q = f"{_TRI} a = {a}, b = {b} and the angle C = {C}°. What is c, to 1 decimal place?"
    s = rf"\(c^2 = {a}^2 + {b}^2 - 2 \times {a} \times {b} \times \cos {C}°\), so c ≈ {fixed(c, 1)}. Answer: <strong>{letter}</strong>"
    record('es_cos_rule_side', a=a, b=b, C=C)
    return q, s, 'c² = a² + b² − 2ab cos C, then take the square root.', 2, o, letter


@mcq_kind('N71b', 'sine_cosine_rules', 'fid')
def n71b_m_sin_side(tier):
    while True:
        a, A, B, b = _sine_setup()
        bf = F(repr(b))
        tagged = [(F(repr(a * math.sin(math.radians(A)) / math.sin(math.radians(B)))), 'mcq.es_sinrule_inverted'),
                  (F(a * B, A), 'mcq.es_sinrule_angles'),
                  (F(repr(a * math.cos(math.radians(B)) / math.cos(math.radians(A)))), 'mcq.es_sinrule_cos')]
        shown = {fixed(v, 1) for v, _ in tagged} | {fixed(bf, 1)}
        if len(shown) == 4 and notes_kept(bf, [v for v, _ in tagged], lambda v: fixed(v, 1)):
            break
    o, letter = opts(bf, tagged, fmt=lambda v: f'{fixed(v, 1)} cm')
    q = f"{_TRI} a = {a} cm, the angle A = {A}° and the angle B = {B}°. What is b, to 1 decimal place?"
    s = rf"\(b = \frac{{{a}\sin {B}°}}{{\sin {A}°}} \approx {fixed(bf, 1)}\) cm. Answer: <strong>{letter}</strong>"
    record('es_sin_rule_side', a=a, A=A, B=B)
    return q, s, 'a over sin A equals b over sin B: multiply both sides by sin B.', 2, o, letter
