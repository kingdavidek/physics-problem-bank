"""European School kinds, S5 geometry and trigonometry (docs/EURSC_MATHS_S4_S5_PLAN.md, Phase 3).

N26 period, amplitude and midline from a graph, N27 what a, b and d do in y = a·sin(bx) + d (both in degrees),
N34 degrees and radians, N35 exact values of the special angles, N64 lengths in a cone, a pyramid and a cuboid from
a plane section (and, for 4P only, the surface area of a pyramid: 6P has no surface areas in S5).

As in Phase 2: every computed kind records its inputs for ``scripts/gcse_verify/solvers_eursc_maths.py``, and the
wrong options of a multiple-choice kind are computed slips whose notes ``scripts/gcse_verify/mcq_notes.py``
re-derives.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as F

from generators.eursc.maths_drawings import periodic_graph
from generators.eursc.maths_kinds import mcq_kind, practice_kind
from generators.eursc.maths_kinds_common import fixed, frac, minus, notes_kept, num, opts, practice, sopts, tex_frac
from generators.shared.verify_hook import record

F_, I_, D_ = 'foundational', 'intermediate', 'difficult'


def _deg(v):
    return f'{num(v)}°'


# ══════════════════════════════════════════════════════════════════════════════
# N26 a periodic graph, N27 y = a·sin(bx) + d
# ══════════════════════════════════════════════════════════════════════════════

def _wave(tier, positive_mid=False):
    a = random.randint(1, 3) if tier == F_ else random.randint(1, 5)
    b = 1 if tier == F_ else random.choice([1, 2, 3])
    d = random.randint(1, 4) if positive_mid else (random.randint(0, 3) if tier == F_ else random.randint(-2, 4))
    fn = random.choice(['sin', 'cos'])
    return a, b, d, fn


def _graph_q(a, b, d, fn, ask):
    return f"The graph shows a periodic function of x (x in degrees).{periodic_graph(a, b, d, fn=fn)}{ask}"


def _wave_record(a, b, d, ask):
    record('es_wave_graph', top=d + a, bottom=d - a, period=360 // b, ask=ask)


@practice_kind('N26', 'periodic_models', 'fid')
def n26_amplitude(tier):
    a, b, d, fn = _wave(tier)
    q = _graph_q(a, b, d, fn, 'What is its amplitude?')
    s = f"The graph goes from {minus(d - a)} up to {minus(d + a)}. The amplitude is half of that height: ({minus(d + a)} − {_br(d - a)}) ÷ 2 = {a}."
    _wave_record(a, b, d, 'amplitude')
    return practice(q, s, 'The amplitude is half the distance from the lowest point to the highest point.', 1, a)


def _br(v):
    return f'({minus(v)})' if v < 0 else str(v)


@practice_kind('N26', 'periodic_models', 'fid')
def n26_period(tier):
    a, b, d, fn = _wave(tier)
    q = _graph_q(a, b, d, fn, 'What is its period, in degrees?')
    s = f"The graph repeats every {360 // b}°: that is the period (one full wave)."
    _wave_record(a, b, d, 'period')
    return practice(q, s, 'The period is the length of one full wave, from a point to the next point where the graph repeats.',
                    1, 360 // b)


@practice_kind('N26', 'periodic_models', 'fi')
def n26_midline(tier):
    a, b, d, fn = _wave(tier)
    q = _graph_q(a, b, d, fn, 'Its midline is the line y = d. What is d?')
    s = f"The midline is halfway between the highest value {minus(d + a)} and the lowest value {minus(d - a)}: y = {minus(d)}."
    _wave_record(a, b, d, 'midline')
    return practice(q, s, 'The midline is halfway between the top and the bottom of the wave.', 1, d)


@mcq_kind('N26', 'periodic_models', 'fid')
def n26_m_amplitude(tier):
    while True:
        a, b, d, fn = _wave(tier, positive_mid=True)
        tagged = [(2 * a, 'mcq.es_amp_full_height'), (d + a, 'mcq.es_amp_max'), (d, 'mcq.es_amp_midline')]
        if len({v for v, _ in tagged} | {a}) == 4:
            break
    o, letter = opts(a, tagged)
    q = _graph_q(a, b, d, fn, 'What is its amplitude?')
    s = f"The height from the lowest to the highest point is {2 * a}; the amplitude is half of it, {a}. Answer: <strong>{letter}</strong>"
    _wave_record(a, b, d, 'amplitude')
    return q, s, 'The amplitude is half the distance from the lowest point to the highest point.', 1, o, letter


@mcq_kind('N26', 'periodic_models', 'fid')
def n26_m_period(tier):
    while True:
        a, b, d, fn = _wave(tier)
        period = 360 // b
        tagged = [(F(period, 2), 'mcq.es_period_half'), (2 * period, 'mcq.es_period_double'), (b, 'mcq.es_period_b')]
        if len({num(v) for v, _ in tagged} | {num(period)}) == 4:
            break
    o, letter = opts(period, tagged, fmt=_deg)
    q = _graph_q(a, b, d, fn, 'What is its period?')
    s = f"One full wave is {period}° long. Answer: <strong>{letter}</strong>"
    _wave_record(a, b, d, 'period')
    return q, s, 'The period is the length of one full wave.', 1, o, letter


def _eq_tex(a, b, d, fn):
    bx = 'x' if b == 1 else f'{b}x'
    head = '' if a == 1 else f'{a}'
    tail = '' if d == 0 else f" {'+' if d > 0 else '-'} {abs(d)}"
    return rf"y = {head}\{fn}({bx}){tail}"


def _eq_record(a, b, d, ask):
    record('es_wave_equation', a=a, b=b, d=d, ask=ask)


@practice_kind('N27', 'periodic_models', 'fid')
def n27_max(tier):
    a, b, d, fn = _wave(tier)
    q = rf"What is the greatest value of \({_eq_tex(a, b, d, fn)}\)?"
    s = rf"\(\{fn}\) takes every value from −1 to 1, so y goes from {minus(d - a)} to {minus(d + a)}: the greatest value is {minus(d + a)}."
    _eq_record(a, b, d, 'max')
    return practice(q, s, 'sin and cos are never more than 1. What is y when the sin or cos part is 1?', 1, d + a)


@practice_kind('N27', 'periodic_models', 'id')
def n27_min(tier):
    a, b, d, fn = _wave(tier)
    q = rf"What is the least value of \({_eq_tex(a, b, d, fn)}\)?"
    s = rf"\(\{fn}\) is never less than −1, so the least value of y is {minus(d)} − {a} = {minus(d - a)}."
    _eq_record(a, b, d, 'min')
    return practice(q, s, 'sin and cos are never less than −1. What is y then?', 1, d - a)


@practice_kind('N27', 'periodic_models', 'fid')
def n27_period(tier):
    a, b, d, fn = _wave(tier)
    b = b if tier == F_ else random.choice([2, 3, 4, 5, 6])
    q = rf"What is the period of \({_eq_tex(a, b, d, fn)}\), in degrees?"
    s = (rf"\(\{fn}(x)\) has period 360°; with {b}x it repeats {b} times as often: 360° ÷ {b} = {num(F(360, b))}°."
         if b != 1 else rf"\(\{fn}(x)\) has period 360°, and b = 1 leaves it unchanged.")
    _eq_record(a, b, d, 'period')
    return practice(q, s, 'The number in front of x squeezes the graph: how many times does it repeat in 360°?', 1, num(F(360, b)))


@mcq_kind('N27', 'periodic_models', 'fid')
def n27_m_max(tier):
    while True:
        a, b, d, fn = _wave(tier, positive_mid=True)
        tagged = [(a, 'mcq.es_max_a_only'), (d - a, 'mcq.es_max_min'), (d * a, 'mcq.es_max_times')]
        if len({v for v, _ in tagged} | {d + a}) == 4 and d - a != 0:
            break
    o, letter = opts(d + a, tagged, fmt=lambda v: minus(v))
    q = rf"What is the greatest value of \({_eq_tex(a, b, d, fn)}\)?"
    s = rf"The greatest value of \(\{fn}\) is 1, so y is at most {d} + {a} = {d + a}. Answer: <strong>{letter}</strong>"
    _eq_record(a, b, d, 'max')
    return q, s, 'sin and cos are never more than 1.', 1, o, letter


@mcq_kind('N27', 'periodic_models', 'fid')
def n27_m_period(tier):
    while True:
        a, _b, d, fn = _wave(tier)
        b = random.choice([2, 3, 4, 5, 6])
        period = F(360, b)
        tagged = [(360 * b, 'mcq.es_period_times_b'), (b, 'mcq.es_period_b'), (F(180, b), 'mcq.es_period_half')]
        if len({num(v) for v, _ in tagged} | {num(period)}) == 4 and _exact(period, F(180, b)):
            break
    o, letter = opts(period, tagged, fmt=_deg)
    q = rf"What is the period of \({_eq_tex(a, b, d, fn)}\)?"
    s = rf"360° ÷ {b} = {num(period)}°. Answer: <strong>{letter}</strong>"
    _eq_record(a, b, d, 'period')
    return q, s, 'The number in front of x squeezes the graph: how many times does it repeat in 360°?', 1, o, letter


def _exact(*vals):
    return all((F(v) * 100).denominator == 1 for v in vals)


# ══════════════════════════════════════════════════════════════════════════════
# N34 degrees and radians, N35 exact values
# ══════════════════════════════════════════════════════════════════════════════

_DEGREES = {F_: (30, 45, 60, 90, 180), I_: (120, 135, 150, 270, 360), D_: (210, 225, 300, 315, 20, 75)}


def _pi_text(k):
    """k·π as a pupil writes it: π, 2π, π/3, 2π/3."""
    k = F(k)
    top = 'π' if k.numerator == 1 else f'{k.numerator}π'
    return top if k.denominator == 1 else f'{top}/{k.denominator}'


def _pi_tex(k):
    k = F(k)
    top = r'\pi' if k.numerator == 1 else rf'{k.numerator}\pi'
    return top if k.denominator == 1 else rf'\frac{{{top}}}{{{k.denominator}}}'


@practice_kind('N34', 'angles_radians', 'fid')
def n34_deg_to_rad(tier):
    deg = random.choice(_DEGREES[tier])
    k = F(deg, 180)
    q = rf"Write <strong>{deg}°</strong> in radians, as a multiple of π."
    s = rf"180° = π radians, so {deg}° = \(\frac{{{deg}}}{{180}}\pi = {_pi_tex(k)}\)."
    record('es_deg_to_rad', deg=deg)
    return practice(q, s, '180 degrees is π radians.', 1, frac(k), 'pi_multiple', 'Enter the multiple of π')


@practice_kind('N34', 'angles_radians', 'fid')
def n34_rad_to_deg(tier):
    deg = random.choice(_DEGREES[tier])
    k = F(deg, 180)
    q = rf"Write \({_pi_tex(k)}\) radians in degrees."
    s = rf"π radians = 180°, so \({_pi_tex(k)} = {tex_frac(k)} \times 180°\) = {deg}°."
    record('es_rad_to_deg', num=k.numerator, den=k.denominator)
    return practice(q, s, 'Replace π by 180 degrees.', 1, deg)


@mcq_kind('N34', 'angles_radians', 'fid')
def n34_m_deg_to_rad(tier):
    while True:
        deg = random.choice(_DEGREES[tier])
        k = F(deg, 180)
        tagged = [(_pi_text(F(180, deg)), 'mcq.es_rad_inverted'), (_pi_text(deg), 'mcq.es_rad_not_divided'),
                  (_pi_text(F(deg, 360)), 'mcq.es_rad_full_turn')]
        if len({t for t, _ in tagged} | {_pi_text(k)}) == 4:
            break
    o, letter = sopts(_pi_text(k), tagged)
    q = f"Write {deg}° in radians."
    s = rf"{deg}° = \(\frac{{{deg}}}{{180}}\pi = {_pi_tex(k)}\). Answer: <strong>{letter}</strong>"
    record('es_deg_to_rad', deg=deg)
    return q, s, '180 degrees is π radians.', 1, o, letter


@mcq_kind('N34', 'angles_radians', 'fid')
def n34_m_rad_to_deg(tier):
    while True:
        deg = random.choice(_DEGREES[tier])
        k = F(deg, 180)
        tagged = [(k * 360, 'mcq.es_deg_full_turn'), (k, 'mcq.es_deg_pi_dropped'), (F(180) / k, 'mcq.es_deg_inverted')]
        if len({num(v) for v, _ in tagged} | {num(deg)}) == 4 and _exact(*(v for v, _ in tagged)):
            break
    o, letter = opts(F(deg), tagged, fmt=_deg)
    q = rf"Write \({_pi_tex(k)}\) radians in degrees."
    s = rf"Replace π by 180°: {num(k)} × 180° = {deg}°. Answer: <strong>{letter}</strong>"
    record('es_rad_to_deg', num=k.numerator, den=k.denominator)
    return q, s, 'Replace π by 180 degrees.', 1, o, letter


# exact values as (k, r, d): k·√r / d
_EXACT = {
    ('sin', 0): (0, 1, 1), ('sin', 30): (1, 1, 2), ('sin', 45): (1, 2, 2), ('sin', 60): (1, 3, 2), ('sin', 90): (1, 1, 1),
    ('cos', 0): (1, 1, 1), ('cos', 30): (1, 3, 2), ('cos', 45): (1, 2, 2), ('cos', 60): (1, 1, 2), ('cos', 90): (0, 1, 1),
    ('tan', 0): (0, 1, 1), ('tan', 30): (1, 3, 3), ('tan', 45): (1, 1, 1), ('tan', 60): (1, 3, 1),
}


def _exact_text(v):
    k, r, d = v
    if k == 0:
        return '0'
    top = (str(k) if k != 1 else '1') if r == 1 else (f'√{r}' if k == 1 else f'{k}√{r}')
    return top if d == 1 else f'{top}/{d}'


def _angle_tex(deg, radians):
    return _pi_tex(F(deg, 180)) if radians and deg else f'{deg}°'


def _angle_record(deg, radians):
    if radians and deg:
        k = F(deg, 180)
        return dict(rad_num=k.numerator, rad_den=k.denominator)
    return dict(deg=deg)


@practice_kind('N35', 'angles_radians', 'fid')
def n35_exact(tier):
    rational = [(fn, a) for (fn, a), v in _EXACT.items() if v[1] == 1]
    fn, deg = random.choice(rational)
    radians = tier != F_
    v = _EXACT[(fn, deg)]
    angle = _angle_tex(deg, radians)
    q = rf"Without a calculator, give the exact value of \(\{fn}({angle})\)."
    s = rf"\(\{fn}({angle}) = {_exact_text(v)}\) (from the special triangles, or the unit circle)."
    record('es_exact_trig', fn=fn, **_angle_record(deg, radians))
    return practice(q, s, 'Draw the half square or the half equilateral triangle, or use the unit circle.', 1,
                    frac(F(v[0], v[2])), 'fraction')


@practice_kind('N35', 'angles_radians', 'fid')
def n35_angle(tier):
    fn, deg = random.choice([(f, a) for (f, a), v in _EXACT.items() if 0 < a < 90])
    k, r, d = _EXACT[(fn, deg)]
    value = rf"\frac{{\sqrt{{{r}}}}}{{{d}}}" if r > 1 and d > 1 else (rf"\sqrt{{{r}}}" if r > 1 else tex_frac(F(k, d)))
    q = rf"x is an acute angle and \(\{fn} x = {value}\). Find x, in degrees."
    s = rf"\(\{fn}({deg}°) = {_exact_text((k, r, d))}\), and x is acute, so x = {deg}°."
    record('es_trig_angle', fn=fn, k=k, rad=r, den=d)
    return practice(q, s, 'Which of 30°, 45° and 60° has that value of the ratio?', 1, deg)


@mcq_kind('N35', 'angles_radians', 'fid')
def n35_m_exact(tier):
    # no redraw loop: the verification harness walks a table such as these pairs row by row, so the distractors are
    # taken in order from the slips until three differ from the key and from each other
    fn, deg = random.choice([(f, a) for (f, a), v in _EXACT.items() if 0 < a < 90])
    v = _EXACT[(fn, deg)]
    others = [f for f in ('sin', 'cos', 'tan') if f != fn]
    angles = [a for a in (30, 45, 60) if a != deg]
    ratio_note = {f: 'mcq.es_exact_tan' if f == 'tan' else 'mcq.es_exact_other_ratio' for f in others}
    cands = [(_EXACT[(others[0], deg)], ratio_note[others[0]]), (_EXACT[(fn, angles[0])], 'mcq.es_exact_other_angle'),
             (_EXACT[(others[1], deg)], ratio_note[others[1]]), (_EXACT[(fn, angles[1])], 'mcq.es_exact_other_angle')]
    tagged, seen = [], {_exact_text(v)}
    for c, note in cands:
        if _exact_text(c) not in seen and len(tagged) < 3:
            seen.add(_exact_text(c))
            tagged.append((_exact_text(c), note))
    radians = tier != F_
    angle = _angle_tex(deg, radians)
    o, letter = sopts(_exact_text(v), tagged)
    q = rf"What is the exact value of \(\{fn}({angle})\)?"
    s = rf"\(\{fn}({angle}) = {_exact_text(v)}\). Answer: <strong>{letter}</strong>"
    record('es_exact_trig', fn=fn, **_angle_record(deg, radians))
    return q, s, 'Draw the half square or the half equilateral triangle, and label its sides.', 1, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N64 lengths in a cone, a pyramid and a cuboid
# ══════════════════════════════════════════════════════════════════════════════

_TRIPLES = ((3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (7, 24, 25), (12, 16, 20))
_QUADS = ((1, 2, 2, 3), (2, 3, 6, 7), (1, 4, 8, 9), (4, 4, 7, 9), (2, 6, 9, 11), (6, 6, 7, 11), (3, 4, 12, 13), (2, 10, 11, 15))


def _cm(v):
    return f'{num(v)} cm'


def _triple(tier):
    a, b, c = random.choice(_TRIPLES[:2] if tier == F_ else _TRIPLES)
    return (a, b, c) if random.random() < 0.5 else (b, a, c)


@practice_kind('N64', 'solid_geometry', 'fid')
def n64_cone_slant(tier):
    r, h, l = _triple(tier)
    q = (f"A cone has base radius <strong>{r} cm</strong> and height <strong>{h} cm</strong>. Find its slant height, in cm. "
         f"(Cut the cone through its apex and the centre of its base.)")
    s = rf"The cut is a triangle with the height, the radius and the slant height: \(l = \sqrt{{{h}^2 + {r}^2}} = {l}\) cm."
    record('es_cone_slant', r=r, h=h)
    return practice(q, s, 'The height, the radius and the slant height make a right-angled triangle.', 2, l)


@practice_kind('N64', 'solid_geometry', 'fid')
def n64_cone_height(tier):
    r, h, l = _triple(tier)
    q = f"A cone has base radius <strong>{r} cm</strong> and slant height <strong>{l} cm</strong>. Find its height, in cm."
    s = rf"The slant height is the hypotenuse: \(h = \sqrt{{{l}^2 - {r}^2}} = {h}\) cm."
    record('es_cone_height', r=r, l=l)
    return practice(q, s, 'The slant height is the longest side of the right-angled triangle.', 2, h)


def _pyramid(tier):
    half, h, a = random.choice(_TRIPLES[:2] if tier == F_ else _TRIPLES)
    if random.random() < 0.5:
        half, h = h, half
    return 2 * half, h, a


@practice_kind('N64', 'solid_geometry', 'fid')
def n64_pyramid_height(tier):
    side, h, a = _pyramid(tier)
    q = (f"A pyramid has a square base of side <strong>{side} cm</strong>. The slant height of each triangular face (from the "
         f"middle of a base edge to the apex) is <strong>{a} cm</strong>. Find the height of the pyramid, in cm.")
    s = (rf"Cut through the apex and the midpoints of two opposite base edges: a right-angled triangle with sides "
         rf"{num(F(side, 2))} (half the base), the height and {a}. \(h = \sqrt{{{a}^2 - {num(F(side, 2))}^2}} = {h}\) cm.")
    record('es_pyramid_height', side=side, slant=a)
    return practice(q, s, 'The height meets the base at its centre, half a side from the middle of an edge.', 2, h)


@practice_kind('N64', 'solid_geometry', 'fid')
def n64_cuboid_diagonal(tier):
    a, b, c, d = random.choice(_QUADS)
    q = f"A cuboid measures <strong>{a} cm</strong> by <strong>{b} cm</strong> by <strong>{c} cm</strong>. Find the length of a diagonal through its inside, in cm."
    s = rf"\(\sqrt{{{a}^2 + {b}^2 + {c}^2}} = \sqrt{{{a * a + b * b + c * c}}} = {d}\) cm (Pythagoras twice: the face diagonal, then the height)."
    record('es_cuboid_diagonal', a=a, b=b, c=c)
    return practice(q, s, 'Find the diagonal of the base first, then use it with the height.', 2, d)


def _section(tier):
    while True:
        H = random.choice([10, 12, 15, 20, 24])
        R = random.choice([4, 5, 6, 8, 9, 10, 12])
        h = random.randint(2, H - 2)
        r = F(R * h, H)
        if (r * 10).denominator == 1 and (tier != F_ or r.denominator == 1):
            return R, H, h, r


@practice_kind('N64', 'solid_geometry', 'fid')
def n64_section(tier):
    R, H, h, r = _section(tier)
    q = (f"A cone has height <strong>{H} cm</strong> and base radius <strong>{R} cm</strong>. It is cut by a plane parallel to "
         f"its base, <strong>{h} cm</strong> from the apex. Find the radius of the circular cut, in cm.")
    s = rf"By the intercept theorem the radius grows in proportion to the distance from the apex: \(r = {R} \times \frac{{{h}}}{{{H}}} = {num(r)}\) cm."
    record('es_cone_section', R=R, H=H, h=h)
    return practice(q, s, 'Distances from the apex and radii are in the same ratio.', 2, num(r))


@practice_kind('N64', 'solid_geometry', 'id', courses=('4p',))
def n64_pyramid_surface(tier):
    side, _h, a = _pyramid(tier)
    area = side * side + 2 * side * a
    q = (f"A pyramid has a square base of side <strong>{side} cm</strong>, and each triangular face has a slant height of "
         f"<strong>{a} cm</strong>. Find the total surface area of the pyramid, in cm².")
    s = rf"Base \({side}^2 = {side * side}\); four triangles \(4 \times \frac{{1}}{{2}} \times {side} \times {a} = {2 * side * a}\). Total {area} cm²."
    record('es_pyramid_surface', side=side, slant=a)
    return practice(q, s, 'Add the square base and the four triangles, each half base times slant height.', 3, area)


@mcq_kind('N64', 'solid_geometry', 'fid')
def n64_m_cone_slant(tier):
    while True:
        r, h, l = _triple(tier)
        tagged = [(r + h, 'mcq.es_sides_added'), (r * r + h * h, 'mcq.es_root_not_taken'), (abs(h - r), 'mcq.es_sides_subtracted')]
        if len({v for v, _ in tagged} | {l}) == 4 and abs(h - r) > 0:
            break
    o, letter = opts(l, tagged, fmt=_cm)
    q = f"A cone has base radius {r} cm and height {h} cm. How long is its slant height?"
    s = rf"\(\sqrt{{{h}^2 + {r}^2}} = {l}\) cm. Answer: <strong>{letter}</strong>"
    record('es_cone_slant', r=r, h=h)
    return q, s, 'The height, the radius and the slant height make a right-angled triangle.', 2, o, letter


@mcq_kind('N64', 'solid_geometry', 'fid')
def n64_m_pyramid_height(tier):
    while True:
        side, h, a = _pyramid(tier)
        half = F(side, 2)
        tagged = [(a - half, 'mcq.es_sides_subtracted'), (a * a - half * half, 'mcq.es_root_not_taken'), (a, 'mcq.es_pyramid_slant')]
        if len({num(v) for v, _ in tagged} | {num(h)}) == 4:
            break
    o, letter = opts(h, tagged, fmt=_cm)
    q = (f"A pyramid has a square base of side {side} cm, and each triangular face has a slant height of {a} cm. "
         f"How high is the pyramid?")
    s = rf"\(\sqrt{{{a}^2 - {num(half)}^2}} = {h}\) cm. Answer: <strong>{letter}</strong>"
    record('es_pyramid_height', side=side, slant=a)
    return q, s, 'The height meets the base at its centre, half a side from the middle of an edge.', 2, o, letter


@mcq_kind('N64', 'solid_geometry', 'fid')
def n64_m_diagonal(tier):
    while True:
        a, b, c, d = random.choice(_QUADS)
        tagged = [(F(math.sqrt(a * a + b * b)), 'mcq.es_diag_face_only'), (a + b + c, 'mcq.es_sides_added'),
                  (a * a + b * b + c * c, 'mcq.es_root_not_taken')]
        if len({fixed(v, 1) for v, _ in tagged} | {fixed(F(d), 1)}) == 4:
            break
    o, letter = opts(F(d), tagged, fmt=lambda v: f'{fixed(v, 1)} cm')
    q = f"A cuboid measures {a} cm by {b} cm by {c} cm. How long is a diagonal through its inside, to 1 decimal place?"
    s = rf"\(\sqrt{{{a}^2 + {b}^2 + {c}^2}} = {d}\) cm. Answer: <strong>{letter}</strong>"
    record('es_cuboid_diagonal', a=a, b=b, c=c)
    return q, s, 'Find the diagonal of the base first, then use it with the height.', 2, o, letter


@mcq_kind('N64', 'solid_geometry', 'fid')
def n64_m_section(tier):
    while True:
        R, H, h, r = _section(tier)
        tagged = [(F(R * H, h), 'mcq.es_intercept_inverted'), (F(R - (H - h)), 'mcq.es_intercept_added'),
                  (F(R * (H - h), H), 'mcq.es_section_from_base')]
        if (len({num(v) for v, _ in tagged} | {num(r)}) == 4 and _exact(*(v for v, _ in tagged))
                and all(v > 0 for v, _ in tagged) and notes_kept(r, [v for v, _ in tagged], num)):
            break
    o, letter = opts(r, tagged, fmt=_cm)
    q = (f"A cone has height {H} cm and base radius {R} cm. It is cut parallel to its base, {h} cm from the apex. "
         f"What is the radius of the cut?")
    s = rf"\(r = {R} \times \frac{{{h}}}{{{H}}} = {num(r)}\) cm. Answer: <strong>{letter}</strong>"
    record('es_cone_section', R=R, H=H, h=h)
    return q, s, 'Distances from the apex and radii are in the same ratio.', 2, o, letter
