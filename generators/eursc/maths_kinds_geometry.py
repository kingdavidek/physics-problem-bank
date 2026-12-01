"""European School kinds, geometry (docs/EURSC_MATHS_S4_S5_PLAN.md, Phase 2).

N31 the right-angled triangle (the median to the hypotenuse, the circumcircle, complementary angles), N32 the
intercept theorem with two transversals and its converse, N33 coordinates in a frame (O, I, J), N57 tan x = sin x /
cos x, N58 what an enlargement keeps, N69 equal vectors (AB = CD gives D = C + B - A), N70 the image of a vector
under a translation, a half turn or an enlargement.

Every computed kind records its inputs for ``scripts/gcse_verify/solvers_eursc_maths.py``; the wrong options of a
multiple-choice kind are computed slips whose notes ``scripts/gcse_verify/mcq_notes.py`` re-derives.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as F

from generators.eursc.maths_drawings import intercept_figure
from generators.eursc.maths_kinds import mcq_kind, practice_kind
from generators.eursc.maths_kinds_common import choice, fixed, frac, minus, num, nz, opts, practice, sopts, tex_frac
from generators.shared.verify_hook import record

F_, I_, D_ = 'foundational', 'intermediate', 'difficult'
_TRIPLES = ((3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (12, 16, 20), (7, 24, 25), (15, 20, 25))


def _deg(v):
    return f'{num(v, 1)}°'


def _cm(v):
    return f'{num(v)} cm'


def _pt(p):
    return f'({minus(num(p[0]))}, {minus(num(p[1]))})'


def _vec_raw(v):
    return f'{num(v[0])}|{num(v[1])}'


def _col(v):
    return rf"\begin{{pmatrix}} {num(v[0])} \\ {num(v[1])} \end{{pmatrix}}"


def _br_n(v):
    return f'({minus(num(v))})' if v < 0 else num(v)


# ══════════════════════════════════════════════════════════════════════════════
# N31 the right-angled triangle and its circumcircle (6P)
# ══════════════════════════════════════════════════════════════════════════════

def _triple(tier):
    return random.choice(_TRIPLES[:2] if tier == F_ else _TRIPLES)


@practice_kind('N31', 'right_angled_triangles', 'fi')
def n31_median(tier):
    """The median to the hypotenuse is half the hypotenuse (the midpoint of the hypotenuse is the circumcentre)."""
    a, b, c = _triple(tier)
    if tier == F_:
        q = (f"In triangle ABC the angle at C is a right angle and the hypotenuse AB is <strong>{c} cm</strong>. "
             f"M is the midpoint of AB. How long is CM, in cm?")
        record('es_median_hyp', hyp=c)
        s = f"M is the centre of the circle through A, B and C, so MA = MB = MC: CM is half of AB, {num(F(c, 2))} cm."
    else:
        q = (f"In triangle ABC the angle at C is a right angle, AC = <strong>{a} cm</strong> and BC = <strong>{b} cm</strong>. "
             f"M is the midpoint of AB. How long is CM, in cm?")
        record('es_median_legs', a=a, b=b)
        s = (rf"By Pythagoras \(AB = \sqrt{{{a}^2 + {b}^2}} = {c}\) cm. M is the centre of the circle through A, B and C, "
             rf"so CM = MA = {num(F(c, 2))} cm.")
    return practice(q, s, 'The midpoint of the hypotenuse is the same distance from all three corners.', 2, num(F(c, 2)))


@mcq_kind('N31', 'right_angled_triangles', 'fid')
def n31_m_median(tier):
    while True:
        a, b, c = _triple(tier)
        tagged = [(c, 'mcq.es_median_whole'), (F(a + b, 2), 'mcq.es_median_legs_mean'), (F(b, 2), 'mcq.es_median_half_leg')]
        if len({num(v) for v, _ in tagged} | {num(F(c, 2))}) == 4:
            break
    o, letter = opts(F(c, 2), tagged, fmt=_cm)
    q = (f"Triangle ABC has a right angle at C, AC = {a} cm and BC = {b} cm. M is the midpoint of AB. How long is CM?")
    s = f"AB = {c} cm (Pythagoras), and CM is half of AB: {num(F(c, 2))} cm. Answer: <strong>{letter}</strong>"
    record('es_median_legs', a=a, b=b)
    return q, s, 'The midpoint of the hypotenuse is the same distance from all three corners.', 2, o, letter


@practice_kind('N31', 'right_angled_triangles', 'f')
def n31_complementary(tier):
    angle = random.randint(12, 78)
    q = f"In triangle ABC the angle at C is a right angle and angle A is <strong>{angle}°</strong>. Find angle B, in degrees."
    s = f"The other two angles of a right-angled triangle add up to 90°, so angle B = 90° − {angle}° = {90 - angle}°."
    record('es_complementary', angle=angle)
    return practice(q, s, 'The angles of a triangle add up to 180°, and one of them is 90°.', 1, 90 - angle)


@practice_kind('N31', 'circles', 'fid')
def n31_circle_radius(tier):
    """The circle through the corners of a right-angled triangle has the hypotenuse as a diameter."""
    a, b, c = _triple(tier)
    ask = 'circumference' if tier == D_ else 'radius'
    start = (f"The three corners of a right-angled triangle lie on a circle. The two shorter sides of the triangle are "
             f"<strong>{a} cm</strong> and <strong>{b} cm</strong>. ")
    if ask == 'radius':
        q = start + "Find the radius of the circle, in cm."
        raw = num(F(c, 2))
        s = (rf"The hypotenuse is a diameter of the circle: \(\sqrt{{{a}^2 + {b}^2}} = {c}\) cm. The radius is half of it, "
             rf"{raw} cm.")
    else:
        q = start + "Find the circumference of the circle, in cm, to 1 decimal place."
        raw = fixed(math.pi * c, 1)
        s = rf"The hypotenuse, {c} cm, is a diameter. The circumference is \(\pi \times {c} = {raw}\) cm (1 d.p.)."
    record('es_circumcircle', a=a, b=b, ask=ask)
    return practice(q, s, 'An angle in a semicircle is a right angle, so the hypotenuse is a diameter.', 2, raw)


@mcq_kind('N31', 'circles', 'fid')
def n31_m_circle_radius(tier):
    while True:
        a, b, c = _triple(tier)
        tagged = [(c, 'mcq.es_diameter_for_radius'), (F(a + b, 2), 'mcq.es_median_legs_mean'), (F(b, 2), 'mcq.es_median_half_leg')]
        if len({num(v) for v, _ in tagged} | {num(F(c, 2))}) == 4:
            break
    o, letter = opts(F(c, 2), tagged, fmt=_cm)
    q = (f"The corners of a right-angled triangle lie on a circle. The two shorter sides are {a} cm and {b} cm. "
         f"What is the radius of the circle?")
    s = f"The hypotenuse, {c} cm, is a diameter, so the radius is {num(F(c, 2))} cm. Answer: <strong>{letter}</strong>"
    record('es_circumcircle', a=a, b=b, ask='radius')
    return q, s, 'An angle in a semicircle is a right angle, so the hypotenuse is a diameter.', 2, o, letter


@practice_kind('N31', 'circles', 'fid')
def n31_thales_angle(tier):
    angle = random.randint(18, 72)
    if tier == D_:
        q = (f"AB is a diameter of a circle with centre O, and C is another point on the circle. Angle CAB = "
             f"<strong>{angle}°</strong>. Find angle OCB, in degrees.")
        s = (f"Angle ACB = 90° (angle in a semicircle), so angle CBA = 90° − {angle}° = {90 - angle}°. OB = OC (radii), "
             f"so triangle OBC is isosceles and angle OCB = angle OBC = {90 - angle}°.")
        ask = 'OCB'
    else:
        q = (f"AB is a diameter of a circle and C is another point on the circle. Angle CAB = <strong>{angle}°</strong>. "
             f"Find angle CBA, in degrees.")
        s = f"Angle ACB = 90° (angle in a semicircle), so angle CBA = 180° − 90° − {angle}° = {90 - angle}°."
        ask = 'CBA'
    record('es_thales', angle=angle, ask=ask)
    return practice(q, s, 'The angle at C stands on a diameter. What size is it?', 2, 90 - angle)


@mcq_kind('N31', 'circles', 'fid')
def n31_m_thales(tier):
    while True:
        angle = random.randint(20, 70)
        tagged = [(angle, 'mcq.es_thales_isosceles'), (180 - angle, 'mcq.es_thales_straight'),
                  (180 - 2 * angle, 'mcq.es_thales_right_missed')]
        if len({v for v, _ in tagged} | {90 - angle}) == 4:
            break
    o, letter = opts(90 - angle, tagged, fmt=_deg)
    q = f"AB is a diameter of a circle and C is another point on the circle. Angle CAB = {angle}°. What is angle CBA?"
    s = f"Angle ACB = 90°, so angle CBA = 180° − 90° − {angle}° = {90 - angle}°. Answer: <strong>{letter}</strong>"
    record('es_thales', angle=angle, ask='CBA')
    return q, s, 'The angle at C stands on a diameter. What size is it?', 2, o, letter


@mcq_kind('N31', 'circles', 'id')
def n31_m_hyp_diameter(tier):
    while True:
        a, b, c = random.choice(_TRIPLES)
        if random.random() < 0.5:
            a, b = b, a
        tagged = [(c - a, 'mcq.es_sides_subtracted'), (b * b, 'mcq.es_root_not_taken'), (F(c, 2), 'mcq.es_radius_for_side')]
        if len({num(v) for v, _ in tagged} | {num(b)}) == 4:
            break
    o, letter = opts(b, tagged, fmt=_cm)
    q = (f"The corners of a right-angled triangle lie on a circle of diameter {c} cm. One of the two shorter sides is "
         f"{a} cm. How long is the third side?")
    s = (rf"The hypotenuse is the diameter, {c} cm. The third side is \(\sqrt{{{c}^2 - {a}^2}} = {b}\) cm. "
         rf"Answer: <strong>{letter}</strong>")
    record('es_hyp_diameter', diameter=c, leg=a)
    return q, s, 'The diameter is the hypotenuse. Then use Pythagoras for a shorter side.', 2, o, letter


@mcq_kind('N31', 'circles', 'd')
def n31_m_circumference(tier):
    a, b, c = random.choice(_TRIPLES)
    key = math.pi * c
    tagged = [(math.pi * c / 2, 'mcq.es_circ_radius_only'), (2 * math.pi * c, 'mcq.es_circ_diameter_doubled'),
              (math.pi * (c / 2) ** 2, 'mcq.es_circ_area')]
    o, letter = opts(key, tagged, fmt=lambda v: f'{fixed(v, 1)} cm')
    q = (f"The corners of a right-angled triangle lie on a circle. The two shorter sides are {a} cm and {b} cm. "
         f"What is the circumference of the circle, to 1 decimal place?")
    s = (rf"The hypotenuse, {c} cm, is a diameter, so the circumference is \(\pi \times {c} = {fixed(key, 1)}\) cm. "
         rf"Answer: <strong>{letter}</strong>")
    record('es_circumcircle', a=a, b=b, ask='circumference')
    return q, s, 'The hypotenuse is a diameter. The circumference is pi times the diameter.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N57 tan x = sin x / cos x
# ══════════════════════════════════════════════════════════════════════════════

def _tan_setup(tier):
    a, b, c = random.choice(_TRIPLES[:2] if tier == F_ else _TRIPLES[2:])
    if random.random() < 0.5:
        a, b = b, a
    return a, b, c


@practice_kind('N57', 'right_angled_triangles', 'fid')
def n57_tan(tier):
    o_, a_, h = _tan_setup(tier)
    sn, cs = F(o_, h), F(a_, h)
    if tier == D_:
        # Pythagoras, not sin² x + cos² x = 1: the identity is 6P S5 (6p.s5.G03), this is S4 for both courses
        q = (rf"x is an acute angle in a right-angled triangle with \(\sin x = {tex_frac(sn)}\). Draw a triangle with "
             rf"these sides, find the adjacent side with Pythagoras' theorem, and give tan x as a fraction.")
        s = (rf"Take the opposite side {sn.numerator} and the hypotenuse {sn.denominator}: the adjacent side is "
             rf"\(\sqrt{{{sn.denominator}^2 - {sn.numerator}^2}} = {(cs * sn.denominator)}\), so "
             rf"\(\cos x = {tex_frac(cs)}\) and \(\tan x = {tex_frac(sn)} \div {tex_frac(cs)} = {tex_frac(sn / cs)}\).")
        record('es_tan_from_sin', num=sn.numerator, den=sn.denominator)
    else:
        q = (rf"In a right-angled triangle, \(\sin x = {tex_frac(sn)}\) and \(\cos x = {tex_frac(cs)}\). "
             rf"Use \(\tan x = \frac{{\sin x}}{{\cos x}}\) to find tan x as a fraction in its simplest form.")
        s = (rf"\(\tan x = {tex_frac(sn)} \div {tex_frac(cs)} = {tex_frac(sn)} \times {tex_frac(1 / cs)} = {tex_frac(sn / cs)}\): "
             rf"the opposite side over the adjacent side.")
        record('es_tan_quotient', sin_num=sn.numerator, sin_den=sn.denominator, cos_num=cs.numerator, cos_den=cs.denominator)
    return practice(q, s, 'Divide sin x by cos x: the hypotenuses cancel, leaving opposite over adjacent.', 2, frac(sn / cs),
                    'fraction', answer_form='simplified')


@mcq_kind('N57', 'right_angled_triangles', 'fid')
def n57_m_tan(tier):
    while True:
        o_, a_, h = _tan_setup(tier)
        sn, cs = F(o_, h), F(a_, h)
        tagged = [(cs / sn, 'mcq.es_tan_inverted'), (sn * cs, 'mcq.es_tan_multiplied'), (sn, 'mcq.es_tan_is_sin')]
        if len({frac(v) for v, _ in tagged} | {frac(sn / cs)}) == 4:
            break
    o, letter = opts(sn / cs, tagged, fmt=frac)
    if tier == D_:
        q = rf"x is an acute angle with \(\sin x = {tex_frac(sn)}\). What is tan x?"
        record('es_tan_from_sin', num=sn.numerator, den=sn.denominator)
    else:
        q = rf"In a right-angled triangle, \(\sin x = {tex_frac(sn)}\) and \(\cos x = {tex_frac(cs)}\). What is tan x?"
        record('es_tan_quotient', sin_num=sn.numerator, sin_den=sn.denominator, cos_num=cs.numerator, cos_den=cs.denominator)
    s = (rf"\(\cos x = {tex_frac(cs)}\) and \(\tan x = \frac{{\sin x}}{{\cos x}} = {tex_frac(sn / cs)}\). "
         rf"Answer: <strong>{letter}</strong>")
    return q, s, 'tan x is sin x divided by cos x, not the other way round.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N58 what an enlargement keeps
# ══════════════════════════════════════════════════════════════════════════════

def _factor(tier):
    return F(random.choice([2, 3, 4])) if tier == F_ else F(random.choice([F(3, 2), F(5, 2), F(1, 2), 3, F(5, 4), F(3, 4)]))


def _exact(*vals):
    """Every value has at most two decimal places (so an option never shows a rounded value)."""
    return all((F(v) * 100).denominator == 1 for v in vals)


@practice_kind('N58', 'enlargement', 'fid')
def n58_angle(tier):
    k = _factor(tier)
    if tier == D_:          # two angles kept, the third from the angle sum (Phase 6: 4P S4 difficult had 3 slots)
        p_, q_ = random.randint(30, 80), random.randint(30, 80)
        q = (f"Triangle PQR is enlarged with scale factor <strong>{num(k)}</strong> to make triangle P'Q'R'. "
             f"Angle P = <strong>{p_}°</strong> and angle Q = <strong>{q_}°</strong>. Find angle R', in degrees.")
        s = (f"An enlargement keeps every angle, so P' = {p_}° and Q' = {q_}°; the angles of a triangle add up to 180°, "
             f"so R' = 180° − {p_}° − {q_}° = {180 - p_ - q_}°.")
        record('es_enl_third_angle', p=p_, q=q_, k=k)
        return practice(q, s, 'The angles do not change. What do the three angles of a triangle add up to?', 2, 180 - p_ - q_)
    angle = random.randint(25, 115)
    side = random.randint(4, 12)
    q = (f"Triangle PQR is enlarged with scale factor <strong>{num(k)}</strong> to make triangle P'Q'R'. "
         f"Angle P = <strong>{angle}°</strong> and PQ = {side} cm. Find angle P', in degrees.")
    s = f"An enlargement keeps every angle (it only changes lengths), so angle P' = {angle}°."
    record('es_enl_angle', angle=angle, k=k)
    return practice(q, s, 'An enlargement changes lengths. Does it change angles?', 1, angle)


def _ratio_setup(tier):
    while True:
        k = _factor(tier)
        ab, bc = random.sample(range(3, 13), 2)
        if (k * ab).denominator == 1 and (k * bc).denominator == 1 and k * ab != bc:
            return k, ab, bc


@practice_kind('N58', 'enlargement', 'fid')
def n58_ratio(tier):
    k, ab, bc = _ratio_setup(tier)
    q = (f"Triangle ABC is enlarged to triangle A'B'C'. AB = <strong>{ab} cm</strong>, BC = <strong>{bc} cm</strong> "
         f"and A'B' = <strong>{num(k * ab)} cm</strong>. Find B'C', in cm.")
    s = (f"An enlargement keeps ratios: B'C' : A'B' = BC : AB. The scale factor is {num(k * ab)} ÷ {ab} = {num(k)}, "
         f"so B'C' = {bc} × {num(k)} = {num(k * bc)} cm.")
    record('es_enl_ratio', ab=ab, bc=bc, ab2=k * ab)
    return practice(q, s, 'Find the scale factor from the pair of sides you know, then use it on the other side.', 2,
                    num(k * bc))


@mcq_kind('N58', 'enlargement', 'fid')
def n58_m_ratio(tier):
    while True:
        k, ab, bc = _ratio_setup(tier)
        ab2 = k * ab
        tagged = [(bc + ab2 - ab, 'mcq.es_enl_added'), (F(bc * ab) / ab2, 'mcq.es_enl_ratio_inverted'),
                  (k * k * bc, 'mcq.es_enl_area_factor')]
        shown = [num(v) for v, _ in tagged]
        if len(set(shown) | {num(k * bc)}) == 4 and all(v > 0 for v, _ in tagged) and _exact(*(v for v, _ in tagged)):
            break
    o, letter = opts(k * bc, tagged, fmt=_cm)
    q = f"Triangle ABC is enlarged to triangle A'B'C'. AB = {ab} cm, BC = {bc} cm and A'B' = {num(ab2)} cm. How long is B'C'?"
    s = (f"The scale factor is {num(ab2)} ÷ {ab} = {num(k)}, so B'C' = {bc} × {num(k)} = {num(k * bc)} cm. "
         f"Answer: <strong>{letter}</strong>")
    record('es_enl_ratio', ab=ab, bc=bc, ab2=ab2)
    return q, s, 'Find the scale factor from the pair of sides you know. An enlargement multiplies, it never adds.', 2, o, letter


@practice_kind('N58', 'enlargement', 'fid')
def n58_perimeter(tier):
    k = _factor(tier)
    while True:
        per = random.randint(12, 48)
        if (k * per).denominator == 1:
            break
    q = (f"A shape with a perimeter of <strong>{per} cm</strong> is enlarged with scale factor <strong>{num(k)}</strong>. "
         f"Find the perimeter of the image, in cm.")
    s = f"Every length is multiplied by {num(k)}, so the perimeter is {per} × {num(k)} = {num(k * per)} cm."
    record('es_enl_perimeter', perimeter=per, k=k)
    return practice(q, s, 'A perimeter is a length. What does an enlargement do to every length?', 1, num(k * per))


@mcq_kind('N58', 'enlargement', 'fid')
def n58_m_perimeter(tier):
    while True:
        k = _factor(tier)
        per = random.randint(12, 48)
        if (k * per).denominator != 1:
            continue
        tagged = [(k * k * per, 'mcq.es_enl_area_factor'), (per + k, 'mcq.es_enl_added_factor'), (per / k, 'mcq.es_enl_divided')]
        shown = [num(v) for v, _ in tagged]
        if len(set(shown) | {num(k * per)}) == 4 and _exact(*(v for v, _ in tagged)):
            break
    o, letter = opts(k * per, tagged, fmt=_cm)
    q = f"A shape with a perimeter of {per} cm is enlarged with scale factor {num(k)}. What is the perimeter of the image?"
    s = f"Every length is multiplied by {num(k)}: {per} × {num(k)} = {num(k * per)} cm. Answer: <strong>{letter}</strong>"
    record('es_enl_perimeter', perimeter=per, k=k)
    return q, s, 'A perimeter is a length, so it is multiplied by the scale factor once.', 1, o, letter


@mcq_kind('N58', 'enlargement', 'fid')
def n58_m_angle(tier):
    k = random.choice([2, 3, 4])
    angle = random.choice([v for v in range(24, 85) if v % k == 0])
    tagged = [(k * angle, 'mcq.es_enl_angle_scaled'), (F(angle, k), 'mcq.es_enl_angle_scaled'),
              (180 - angle, 'mcq.es_angle_supplement')]
    o, letter = opts(angle, tagged, fmt=_deg)
    q = f"Triangle PQR is enlarged with scale factor {k} to make triangle P'Q'R'. Angle Q = {angle}°. What is angle Q'?"
    s = f"An enlargement keeps every angle, so angle Q' = {angle}°. Answer: <strong>{letter}</strong>"
    record('es_enl_angle', angle=angle, k=k)
    return q, s, 'An enlargement changes lengths. Does it change angles?', 1, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N32 the intercept theorem with two transversals, and its converse
# ══════════════════════════════════════════════════════════════════════════════

def _intercept_setup(tier):
    """OA, AB on one line and OA', A'B' on the other, cut by parallel lines AA' and BB' (whole or one-place values)."""
    while True:
        oa, ab = random.randint(2, 9), random.randint(2, 10)
        k = F(random.choice([2, 3, 4] if tier == F_ else [F(3, 2), F(5, 2), F(4, 3), F(5, 4), 2, 3, F(2, 3)]))
        oa2, ab2 = k * oa, k * ab
        if oa2 * 10 % 1 == 0 and ab2 * 10 % 1 == 0 and oa != ab:
            return oa, ab, oa2, ab2


_INTERCEPT = "Two lines meet at O. A and B are on one line, A' and B' on the other, and AA' is parallel to BB'."


@practice_kind('N32', 'similar_triangles', 'fid')
def n32_intercept(tier):
    oa, ab, oa2, ab2 = _intercept_setup(tier)
    ob, ob2 = oa + ab, oa2 + ab2
    if tier == F_:
        labels = {'OA': _cm(oa), 'AB': _cm(ab), "OA'": _cm(oa2)}
        q_ask, ans = "Find OB', in cm.", ob2
        rec = dict(oa=oa, ab=ab, oa2=oa2, ask='ob2')
        s = (f"By the intercept theorem OB' : OA' = OB : OA. OB = {oa} + {ab} = {ob} cm, so OB' = {num(oa2)} × {ob} ÷ {oa} = "
             f"{num(ob2)} cm.")
    elif tier == I_:
        labels = {'OA': _cm(oa), 'AB': _cm(ab), "OA'": _cm(oa2), "A'B'": '?'}
        q_ask, ans = "Find A'B', in cm.", ab2
        rec = dict(oa=oa, ab=ab, oa2=oa2, ask='ab2')
        s = f"By the intercept theorem A'B' : OA' = AB : OA, so A'B' = {num(oa2)} × {ab} ÷ {oa} = {num(ab2)} cm."
    else:
        labels = {'OA': '?', 'AB': _cm(ab), "OA'": _cm(oa2), "A'B'": _cm(ab2)}
        q_ask, ans = "Find OA, in cm.", oa
        rec = dict(ab=ab, oa2=oa2, ab2=ab2, ask='oa')
        s = f"By the intercept theorem OA : AB = OA' : A'B', so OA = {ab} × {num(oa2)} ÷ {num(ab2)} = {num(oa)} cm."
    known = ', '.join(f"{k} = {v}" for k, v in labels.items() if v != '?')
    q = f"{_INTERCEPT} {known}.{intercept_figure(F(oa, oa + ab), labels)}{q_ask}"
    record('es_intercept', **rec)
    return practice(q, s, 'The two lines are cut in the same ratio: write the ratio on each line and set them equal.', 2,
                    num(ans))


@mcq_kind('N32', 'similar_triangles', 'fid')
def n32_m_part(tier):
    while True:
        oa, ab, oa2, ab2 = _intercept_setup(tier)
        tagged = [(oa2 + ab2, 'mcq.es_intercept_whole_part'), (ab + oa2 - oa, 'mcq.es_intercept_added'),
                  (F(ab) * oa / oa2, 'mcq.es_intercept_inverted')]
        shown = [num(v) for v, _ in tagged]
        if len(set(shown) | {num(ab2)}) == 4 and all(v > 0 for v, _ in tagged) and _exact(*(v for v, _ in tagged)):
            break
    labels = {'OA': _cm(oa), 'AB': _cm(ab), "OA'": _cm(oa2), "A'B'": '?'}
    o, letter = opts(ab2, tagged, fmt=_cm)
    q = (f"{_INTERCEPT} OA = {oa} cm, AB = {ab} cm and OA' = {num(oa2)} cm.{intercept_figure(F(oa, oa + ab), labels)}"
         f"How long is A'B'?")
    s = f"A'B' : OA' = AB : OA, so A'B' = {num(oa2)} × {ab} ÷ {oa} = {num(ab2)} cm. Answer: <strong>{letter}</strong>"
    record('es_intercept', oa=oa, ab=ab, oa2=oa2, ask='ab2')
    return q, s, 'The two lines are cut in the same ratio. Multiply by the scale factor, do not add.', 2, o, letter


@mcq_kind('N32', 'similar_triangles', 'fid')
def n32_m_whole(tier):
    while True:
        oa, ab, oa2, ab2 = _intercept_setup(tier)
        ob, ob2 = oa + ab, oa2 + ab2
        tagged = [(ab2, 'mcq.es_intercept_part_whole'), (oa2 + ab, 'mcq.es_intercept_added'),
                  (F(ob) * oa / oa2, 'mcq.es_intercept_inverted')]
        shown = [num(v) for v, _ in tagged]
        if len(set(shown) | {num(ob2)}) == 4 and _exact(*(v for v, _ in tagged)):
            break
    labels = {'OA': _cm(oa), 'AB': _cm(ab), "OA'": _cm(oa2)}
    o, letter = opts(ob2, tagged, fmt=_cm)
    q = (f"{_INTERCEPT} OA = {oa} cm, AB = {ab} cm and OA' = {num(oa2)} cm.{intercept_figure(F(oa, oa + ab), labels)}"
         f"How long is OB'?")
    s = (f"OB = {ob} cm, and OB' : OA' = OB : OA, so OB' = {num(oa2)} × {ob} ÷ {oa} = {num(ob2)} cm. "
         f"Answer: <strong>{letter}</strong>")
    record('es_intercept', oa=oa, ab=ab, oa2=oa2, ask='ob2')
    return q, s, "OB' is the whole length from O, not the part between the parallel lines.", 2, o, letter


@mcq_kind('N32', 'similar_triangles', 'd')
def n32_m_scale(tier):
    while True:
        oa, ab = random.randint(2, 9), random.randint(2, 10)
        key = F(oa + ab, oa)
        tagged = [(F(oa, oa + ab), 'mcq.es_enl_ratio_inverted'), (F(ab, oa), 'mcq.es_intercept_part_whole'),
                  (ab, 'mcq.es_enl_added')]
        shown = [num(v) for v, _ in tagged]
        if len(set(shown) | {num(key)}) == 4 and _exact(key, *(v for v, _ in tagged)):
            break
    o, letter = opts(key, tagged, fmt=num)
    q = (f"Two lines meet at O. A and B are on one line with OA = {oa} cm and AB = {ab} cm (B beyond A). The enlargement "
         f"with centre O that maps A onto B has which scale factor?")
    s = (f"OB = {oa} + {ab} = {oa + ab} cm, so the scale factor is OB ÷ OA = {oa + ab} ÷ {oa} = {num(key)}. "
         f"Answer: <strong>{letter}</strong>")
    record('es_enl_centre_factor', oa=oa, ab=ab)
    return q, s, 'A scale factor from O compares distances from O: image distance over original distance.', 2, o, letter


_PARALLEL_YES, _PARALLEL_NO = "yes: OA : AB = OA' : A'B'", "no: OA : AB is not equal to OA' : A'B'"


@practice_kind('N32', 'similar_triangles', 'id')
def n32_converse(tier):
    oa, ab, oa2, ab2 = _intercept_setup(tier)
    if random.random() < 0.5:
        ab2 += random.choice([d for d in (F(-2), F(-1), F(-1, 2), F(1, 2), F(1), F(2)) if ab2 + d >= 1])
    labels = {'OA': _cm(oa), 'AB': _cm(ab), "OA'": _cm(oa2), "A'B'": _cm(ab2)}
    same = F(oa, ab) == F(oa2) / F(ab2)
    correct = _PARALLEL_YES if same else _PARALLEL_NO
    q = (f"Two lines meet at O. A and B are on one line, A' and B' on the other. OA = {oa} cm, AB = {ab} cm, "
         f"OA' = {num(oa2)} cm and A'B' = {num(ab2)} cm.{intercept_figure(F(oa, oa + ab), labels)}Is AA' parallel to BB'?")
    s = (f"OA ÷ AB = {oa} ÷ {ab} = {num(F(oa, ab), 3)} and OA' ÷ A'B' = {num(oa2)} ÷ {num(ab2)} = {num(F(oa2) / F(ab2), 3)}. "
         f"By the converse of the intercept theorem, the lines are parallel exactly when these ratios are equal. Answer: {{L}}")
    record('es_intercept_converse', oa=oa, ab=ab, oa2=oa2, ab2=ab2)
    return choice(q, s, 'Compare the ratios on the two lines. A drawing that looks parallel proves nothing.', 2,
                  [_PARALLEL_YES, _PARALLEL_NO], correct)


# ══════════════════════════════════════════════════════════════════════════════
# N33 coordinates in a frame (O, I, J) (6P)
# ══════════════════════════════════════════════════════════════════════════════

def _frame(tier):
    while True:
        oi = (random.randint(1, 3), random.randint(-1, 2)) if tier == F_ else (nz(-3, 3), nz(-3, 3))
        oj = (random.randint(-1, 2), random.randint(1, 3)) if tier == F_ else (nz(-3, 3), nz(-3, 3))
        if oi[0] * oj[1] - oi[1] * oj[0] != 0 and oi != (1, 0) and oj != (0, 1):
            x, y = nz(-4, 4), nz(-4, 4)
            if tier == F_:
                x, y = abs(x), abs(y)
            return oi, oj, (x, y)


def _frame_q(oi, oj):
    return rf"In the frame (O, I, J), \(\vec{{OI}} = {_col(oi)}\) and \(\vec{{OJ}} = {_col(oj)}\) in the usual coordinates. "


@practice_kind('N33', 'coordinates_vectors', 'fid')
def n33_frame(tier):
    oi, oj, (x, y) = _frame(tier)
    m = (x * oi[0] + y * oj[0], x * oi[1] + y * oj[1])
    if tier == D_:
        q = _frame_q(oi, oj) + f"A point M has usual coordinates {_pt(m)}. Find its coordinates (x, y) in the frame (O, I, J)."
        s = (rf"Solve \(x{_col(oi)} + y{_col(oj)} = {_col(m)}\): x = {minus(x)} and y = {minus(y)}. Check: "
             rf"\({_br_n(x)}{_col(oi)} + {_br_n(y)}{_col(oj)} = {_col(m)}\).")
        record('es_frame_inverse', oi=oi, oj=oj, m=m)
        ans = (x, y)
    else:
        q = _frame_q(oi, oj) + f"M has coordinates ({minus(x)}, {minus(y)}) in this frame. Find the usual coordinates of M."
        s = (rf"\(\vec{{OM}} = {_br_n(x)}\vec{{OI}} + {_br_n(y)}\vec{{OJ}} = {_col((x * oi[0], x * oi[1]))} + "
             rf"{_col((y * oj[0], y * oj[1]))} = {_col(m)}\), so M = {_pt(m)}.")
        record('es_frame', oi=oi, oj=oj, x=x, y=y)
        ans = m
    return practice(q, s, 'Coordinates (x, y) in the frame mean OM = x OI + y OJ.', 2, _vec_raw(ans), 'vector',
                    'Enter the coordinates, e.g. (3, 4)')


@mcq_kind('N33', 'coordinates_vectors', 'fid')
def n33_m_frame(tier):
    while True:
        oi, oj, (x, y) = _frame(tier)
        m = (x * oi[0] + y * oj[0], x * oi[1] + y * oj[1])
        tagged = [(_pt((y * oi[0] + x * oj[0], y * oi[1] + x * oj[1])), 'mcq.es_frame_swapped'),
                  (_pt((x * oi[0] + y * oi[1], x * oj[0] + y * oj[1])), 'mcq.es_frame_transposed'),
                  (_pt((x, y)), 'mcq.es_frame_ordinary')]
        if len({t for t, _ in tagged} | {_pt(m)}) == 4:
            break
    o, letter = sopts(_pt(m), tagged)
    q = _frame_q(oi, oj) + f"M has coordinates ({minus(x)}, {minus(y)}) in this frame. What are the usual coordinates of M?"
    s = rf"\(\vec{{OM}} = {_br_n(x)}\vec{{OI}} + {_br_n(y)}\vec{{OJ}} = {_col(m)}\). Answer: <strong>{letter}</strong>"
    record('es_frame', oi=oi, oj=oj, x=x, y=y)
    return q, s, 'Coordinates (x, y) in the frame mean OM = x OI + y OJ.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N69 equal vectors (6P), N70 images of a vector (6P)
# ══════════════════════════════════════════════════════════════════════════════

def _points(tier):
    lo, hi = (0, 8) if tier == F_ else (-6, 8)
    while True:
        A, B, C = [(random.randint(lo, hi), random.randint(lo, hi)) for _ in range(3)]
        if len({A, B, C}) == 3 and A != (0, 0):
            return A, B, C


@practice_kind('N69', 'coordinates_vectors', 'fid')
def n69_fourth(tier):
    A, B, C = _points(tier)
    D = (C[0] + B[0] - A[0], C[1] + B[1] - A[1])
    ab = (B[0] - A[0], B[1] - A[1])
    q = rf"A = {_pt(A)}, B = {_pt(B)} and C = {_pt(C)}. Find the point D such that \(\vec{{AB}} = \vec{{CD}}\)."
    s = (rf"\(\vec{{AB}} = {_col(ab)}\). D is C moved by the same vector: D = {_pt(C)} + {_pt(ab)} = {_pt(D)}. "
         rf"ABDC is then a parallelogram.")
    record('es_equal_vectors', A=A, B=B, C=C)
    return practice(q, s, 'Equal vectors have the same components. Find AB, then add it to C.', 2, _vec_raw(D), 'vector',
                    'Enter the coordinates of D, e.g. (3, 4)')


@mcq_kind('N69', 'coordinates_vectors', 'fid')
def n69_m_fourth(tier):
    while True:
        A, B, C = _points(tier)
        D = (C[0] + B[0] - A[0], C[1] + B[1] - A[1])
        tagged = [(_pt((B[0] - A[0], B[1] - A[1])), 'mcq.vec_point_ignored'),
                  (_pt((C[0] + A[0] - B[0], C[1] + A[1] - B[1])), 'mcq.es_vec_reversed'),
                  (_pt((A[0] + B[0] - C[0], A[1] + B[1] - C[1])), 'mcq.es_vec_wrong_point')]
        if len({t for t, _ in tagged} | {_pt(D)}) == 4:
            break
    o, letter = sopts(_pt(D), tagged)
    q = rf"A = {_pt(A)}, B = {_pt(B)} and C = {_pt(C)}. Which point D makes \(\vec{{AB}} = \vec{{CD}}\)?"
    s = rf"\(\vec{{AB}} = {_col((B[0] - A[0], B[1] - A[1]))}\), so D = C + AB = {_pt(D)}. Answer: <strong>{letter}</strong>"
    record('es_equal_vectors', A=A, B=B, C=C)
    return q, s, 'Find the vector AB, then move C by that vector.', 2, o, letter


def _image_setup():
    u = (nz(-6, 6), nz(-6, 6))
    kind = random.choice(['translation', 'half_turn', 'enlargement'])
    if kind == 'translation':
        t = (nz(-5, 5), nz(-5, 5))
        return u, kind, t, rf"the translation by \({_col(t)}\)"
    c = (random.randint(-3, 4), random.randint(-3, 4))
    if kind == 'half_turn':
        return u, kind, c, f"the half turn about the point {_pt(c)}"
    k = F(random.choice([2, 3, -2, F(1, 2)]))
    return u, kind, k, f"the enlargement with centre {_pt(c)} and scale factor {minus(num(k))}"


def _image_record(u, kind, extra):
    return {'translation': dict(u=u, kind=kind, t=extra), 'half_turn': dict(u=u, kind=kind),
            'enlargement': dict(u=u, kind=kind, k=extra)}[kind]


def _image(u, kind, extra):
    if kind == 'translation':
        return u
    if kind == 'half_turn':
        return (-u[0], -u[1])
    return (extra * u[0], extra * u[1])


@practice_kind('N70', 'coordinates_vectors', 'id')
def n70_image(tier):
    u, kind, extra, words = _image_setup()
    img = _image(u, kind, extra)
    q = rf"The vector \(\vec{{PQ}} = {_col(u)}\). P and Q are mapped by {words} to P' and Q'. Find the vector \(\vec{{P'Q'}}\)."
    if kind == 'translation':
        why = 'A translation moves P and Q by the same vector, so the vector between them does not change.'
    elif kind == 'half_turn':
        why = 'A half turn reverses every vector.'
    else:
        why = f'An enlargement multiplies every vector by the scale factor {minus(num(extra))}.'
    s = rf"{why} \(\vec{{P'Q'}} = {_col(img)}\)."
    record('es_vector_image', **_image_record(u, kind, extra))
    return practice(q, s, 'Think about what the transformation does to the vector between two points, not to the points.', 2,
                    _vec_raw(img), 'vector', 'Enter the column vector (e.g. (3, 4))')


@mcq_kind('N70', 'coordinates_vectors', 'id')
def n70_m_image(tier):
    while True:
        u, kind, extra, words = _image_setup()
        img = _image(u, kind, extra)
        if kind == 'translation':
            tagged = [((u[0] + extra[0], u[1] + extra[1]), 'mcq.es_vec_translated'), ((-u[0], -u[1]), 'mcq.es_vec_reversed_image'),
                      (extra, 'mcq.es_vec_translation_itself')]
        elif kind == 'half_turn':
            tagged = [(u, 'mcq.es_vec_half_turn_kept'), ((-u[0], u[1]), 'mcq.es_vec_one_sign'), ((u[0], -u[1]), 'mcq.es_vec_one_sign')]
        else:
            tagged = [(u, 'mcq.es_vec_enl_kept'), ((u[0] + extra, u[1] + extra), 'mcq.es_vec_enl_added'),
                      ((extra * u[0], u[1]), 'mcq.es_vec_enl_one')]
        texts = [_pt(v) for v, _ in tagged]
        if len(set(texts) | {_pt(img)}) == 4:
            break
    o, letter = sopts(_pt(img), [(_pt(v), n) for v, n in tagged])
    q = rf"The vector \(\vec{{PQ}} = {_col(u)}\). P and Q are mapped by {words} to P' and Q'. What is \(\vec{{P'Q'}}\)?"
    s = rf"\(\vec{{P'Q'}} = {_col(img)}\). Answer: <strong>{letter}</strong>"
    record('es_vector_image', **_image_record(u, kind, extra))
    return q, s, 'Think about what the transformation does to the vector between two points, not to the points.', 2, o, letter
