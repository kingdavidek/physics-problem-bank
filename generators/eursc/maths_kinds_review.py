"""European School kinds added by the Phase 6 review (docs/EURSC_MATHS_S4_S5_PLAN.md, section 17).

The independent review found mandatory objectives that no question served. These kinds close those gaps:
- N27, the c of y = a·sin(b(x + c)) + d: where the shifted wave crosses or peaks, and which way it moves;
- N26, the graph of y = tan x: its asymptotes and its period;
- N38 and N37 (6P), radians on ℝ: equations with a shifted argument, how many solutions an interval holds, and a
  quadratic in sin x reached through sin² x + cos² x = 1;
- N7 (6P), any rational index m/n, not only the 4P set;
- N52 (6P), the phases of the statistical enquiry cycle;
- N72 (new), exhaustive events;
- N8, y = k/x near x = 0 and for large x;
- N31 (6P), a tangent or a secant from the distance to the centre.

As before, every kind records what the pupil is shown for ``scripts/gcse_verify/solvers_eursc_maths.py``, and the
wrong options of a multiple-choice kind carry notes that ``scripts/gcse_verify/mcq_notes.py`` re-derives.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as F

from generators.eursc.maths_kinds import mcq_kind, practice_kind
from generators.eursc.maths_kinds_algebra_s5 import _power_tex, _rational_value
from generators.eursc.maths_kinds_common import choice, frac, num, opts, practice, sopts, tex_frac
from generators.shared.verify_hook import record

F_, I_, D_ = 'foundational', 'intermediate', 'difficult'


# ══════════════════════════════════════════════════════════════════════════════
# N27 the horizontal shift c, N26 the graph of tan x
# ══════════════════════════════════════════════════════════════════════════════

_SHIFTS = (20, 30, 40, 45, 50, 60, 75, 80)


def _shift_tex(fn, b, s):
    inner = rf'x - {s}^\circ'
    return rf'y = \{fn}({inner if b == 1 else f"{b}({inner})"})'


def _plain_tex(fn, b):
    return rf'y = \{fn}({"x" if b == 1 else f"{b}x"})'


@practice_kind('N27', 'periodic_models', 'id')
def n27_shift(tier):
    fn = random.choice(['sin', 'cos'])
    b = 1 if tier == I_ else random.choice([2, 3])
    s = random.choice(_SHIFTS)
    period = 360 // b
    what = 'cross the x-axis going up' if fn == 'sin' else 'take its greatest value'
    q = (rf"The graph of \({_shift_tex(fn, b, s)}\) is the graph of \({_plain_tex(fn, b)}\) moved sideways. "
         rf"At which x, with \(0^\circ \le x \lt {period}^\circ\), does it {what}?")
    feature = 'crosses the x-axis going up' if fn == 'sin' else 'has its greatest value'
    s_ = (rf"\({_plain_tex(fn, b)}\) {feature} at x = 0°. Taking {s}° away inside the bracket moves the graph {s}° to the "
          rf"right, so the new graph does it at x = {s}°.")
    record('es_wave_shift', fn=fn, b=b, s=s)
    return practice(q, s_, 'x − c inside the bracket moves the graph c to the right. Where does the plain graph do it?',
                    2, s)


@mcq_kind('N27', 'periodic_models', 'd')
def n27_m_shift(tier):
    fn = random.choice(['sin', 'cos'])
    b = random.choice([2, 3])
    s = random.choice(_SHIFTS)
    key = f'moved {s}° to the right'
    tagged = [(f'moved {s}° to the left', 'mcq.es_shift_wrong_way'), (f'moved {s} units down', 'mcq.es_shift_vertical'),
              (f'moved {b * s}° to the right', 'mcq.es_shift_times_b')]
    o, letter = sopts(key, tagged)
    q = rf"Compared with the graph of \({_plain_tex(fn, b)}\), how is the graph of \({_shift_tex(fn, b, s)}\) placed?"
    s_ = (rf"Inside the bracket x is replaced by x − {s}°, so every point moves {s}° to the right; the {b} only changes the "
          rf"period. Answer: <strong>{letter}</strong>")
    record('es_wave_shift_m', fn=fn, b=b, s=s)
    return q, s_, 'x − c inside the bracket moves the graph c to the right, whatever multiplies the bracket.', 2, o, letter


@practice_kind('N26', 'periodic_models', 'id')
def n26_tan_asymptote(tier):
    b = 1 if tier == I_ else random.choice([2, 3])
    q = (rf"The graph of \({_plain_tex('tan', b)}\) has vertical asymptotes, lines it gets closer and closer to but never "
         rf"meets. Where is the first one for x &gt; 0°? Give x in degrees.")
    s = (rf"\(\tan\) is \(\frac{{\sin}}{{\cos}}\), and it has no value where cos is 0: {'x' if b == 1 else f'{b}x'} = 90°, "
         rf"so x = {num(F(90, b))}°.")
    record('es_tan_asymptote', b=b)
    return practice(q, s, 'tan x = sin x ÷ cos x. Where is cos equal to 0?', 2, num(F(90, b)))


@mcq_kind('N26', 'periodic_models', 'd')
def n26_m_tan_period(tier):
    b = random.choice([3, 4])
    period = F(180, b)
    tagged = [(F(360, b), 'mcq.es_tan_period_sin'), (F(90, b), 'mcq.es_tan_period_asymptote'), (F(180), 'mcq.es_tan_period_b')]
    o, letter = opts(period, tagged, fmt=lambda v: f'{num(v)}°')
    q = rf"What is the period of \(y = \tan({b}x)\)?"
    s = (rf"\(y = \tan x\) repeats every 180°; with {b}x it repeats {b} times as often: 180° ÷ {b} = {num(period)}°. "
         rf"Answer: <strong>{letter}</strong>")
    record('es_tan_period', b=b)
    return q, s, 'tan repeats every 180°, not every 360°. Then divide by the number in front of x.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N38, N37 (6P) radians on ℝ
# ══════════════════════════════════════════════════════════════════════════════

# values in twelfths of π: the first angle whose sin (or cos) is the value
_VALUES = {'half': (r'\frac{1}{2}', 2, 4), 'r2': (r'\frac{\sqrt{2}}{2}', 3, 3), 'r3': (r'\frac{\sqrt{3}}{2}', 4, 2),
           'mhalf': (r'-\frac{1}{2}', -2, 8)}
_SHIFT_PI = {2: r'\frac{\pi}{6}', 3: r'\frac{\pi}{4}', 4: r'\frac{\pi}{3}'}


def _pi_tex(twelfths):
    v = F(twelfths, 12)
    if v.numerator == 1:
        return rf'\frac{{\pi}}{{{v.denominator}}}' if v.denominator > 1 else r'\pi'
    return rf'\frac{{{v.numerator}\pi}}{{{v.denominator}}}' if v.denominator > 1 else rf'{v.numerator}\pi'


def _roots_twelfths(fn, key):
    """The solutions in [0, 2π) of fn(θ) = value, in twelfths of π."""
    _tex, s_first, c_first = _VALUES[key]
    if fn == 'sin':
        return sorted({s_first % 24, (12 - s_first) % 24})
    return sorted({c_first % 24, (-c_first) % 24})


@practice_kind('N38', 'unit_circle_trigonometry', 'id', courses=('6p',))
def n38_shifted(tier):
    while True:
        fn = random.choice(['sin', 'cos'])
        key = random.choice(list(_VALUES))
        c = random.choice(list(_SHIFT_PI)) * (1 if tier == I_ else random.choice([1, -1]))
        xs = sorted((t - c) % 24 for t in _roots_twelfths(fn, key))
        if 0 not in xs:
            break
    sign = '+' if c > 0 else '-'
    q = (rf"Solve \(\{fn}\left(x {sign} {_SHIFT_PI[abs(c)]}\right) = {_VALUES[key][0]}\). Give the smallest positive "
         rf"solution, as a multiple of π.")
    first = xs[0]
    thetas = ' or '.join(rf'\(\theta = {_pi_tex(t)}\)' for t in _roots_twelfths(fn, key))
    back = '-' if c > 0 else '+'
    s = (rf"Put \(\theta = x {sign} {_SHIFT_PI[abs(c)]}\): \(\{fn}\theta = {_VALUES[key][0]}\) gives {thetas}, plus whole "
         rf"turns of \(2\pi\). Then \(x = \theta {back} {_SHIFT_PI[abs(c)]}\), and the smallest positive value is "
         rf"\(x = {_pi_tex(first)}\).")
    record('es_shifted_eq', derived=('c',), fn=fn, value=key, c=c)
    return practice(q, s, 'Solve for the whole bracket first, then move the answers by the number added to x.', 3,
                    frac(F(first, 12)), 'pi_multiple', 'Enter the multiple of π')


@practice_kind('N38', 'unit_circle_trigonometry', 'id', courses=('6p',))
def n38_count(tier):
    fn = random.choice(['sin', 'cos'])
    key = random.choice(list(_VALUES))
    lo, hi = (0, random.choice([2, 4])) if tier == I_ else random.choice([(-2, 2), (-1, 3), (0, 6), (-3, 1)])
    roots = [t + 24 * k for t in _roots_twelfths(fn, key) for k in range(-4, 5)]
    count = sum(1 for r in roots if 12 * lo <= r <= 12 * hi)
    lo_t = '0' if lo == 0 else (r'-\pi' if lo == -1 else rf'{lo}\pi')
    hi_t = r'\pi' if hi == 1 else rf'{hi}\pi'
    q = rf"How many solutions does \(\{fn} x = {_VALUES[key][0]}\) have with \({lo_t} \le x \le {hi_t}\)?"
    one_turn = ' and '.join(rf'\({_pi_tex(t)}\)' for t in _roots_twelfths(fn, key))
    s = (rf"In one turn, \(0 \le x \lt 2\pi\), there are two: {one_turn}. They repeat every \(2\pi\); from "
         rf"\({lo_t}\) to \({hi_t}\) there are {count}.")
    record('es_count_solutions', fn=fn, value=key, lo=lo, hi=hi)
    return practice(q, s, 'Find the two solutions in one turn, then add or take away whole turns of 2π.', 2, count)


def _signed(c, first=False):
    """A coefficient with its sign for a sum of terms: '+ 3', '- 2' (or '3', '-2' first)."""
    if first:
        return str(c)
    return f'+ {c}' if c >= 0 else f'- {-c}'


@practice_kind('N37', 'unit_circle_trigonometry', 'd', courses=('6p',))
def n37_quadratic(tier):
    while True:
        s1, s2 = random.sample([F(-1), F(-1, 2), F(0), F(1, 2), F(1), F(2)], 2)
        # s² = 1 − cos² x: −cos² x − (s1 + s2) sin x + (1 + s1 s2) = 0, times −1
        A, B, C = F(1), s1 + s2, -(1 + s1 * s2)
        scale = math.lcm(A.denominator, B.denominator, C.denominator)
        A, B, C = (int(v * scale) for v in (A, B, C))
        g = math.gcd(math.gcd(A, B), C)
        A, B, C = A // g, B // g, C // g
        if B != 0 and C != 0:
            break
    count = sum(2 if -1 < s < 1 else (1 if abs(s) == 1 else 0) for s in (s1, s2))
    lhs = f"{'' if A == 1 else A}\\cos^2 x {_signed(B)}\\sin x {_signed(C)}".replace('+ 1\\sin', '+ \\sin').replace('- 1\\sin', '- \\sin')
    q = (rf"Use \(\cos^2 x = 1 - \sin^2 x\) to write \({lhs} = 0\) as a quadratic in sin x. How many solutions does it "
         rf"have with \(0^\circ \le x \lt 360^\circ\)?")
    roots = ' and '.join(f'sin x = {frac(s)}' for s in sorted((s1, s2)))
    s = (f"It becomes a quadratic in sin x with roots {roots}. sin x = ±1 gives one angle, a value between −1 and 1 two "
         f"angles, and a value beyond ±1 none: {count} solutions in all.")
    record('es_trig_identity_quad', A=A, B=B, C=C)
    return practice(q, s, 'Replace cos² x by 1 − sin² x, solve for sin x, then count the angles for each value.', 3, count)


# ══════════════════════════════════════════════════════════════════════════════
# N7 (6P) any rational index
# ══════════════════════════════════════════════════════════════════════════════

_BASES = {4: (16, 81, 625), 5: (32, 243), 2: (25, 49, 64), 3: (8, 27, 125)}


@practice_kind('N7', 'rational_indices', 'id', courses=('6p',))
def n7_general(tier):
    q_ = random.choice([4, 5] if tier == D_ else [2, 3, 4])
    p = random.choice([m for m in (-3, -2, -1, 1, 2, 3) if math.gcd(abs(m), q_) == 1])
    if tier == I_:
        p = abs(p)
    base = F(random.choice(_BASES[q_]))
    v = _rational_value(base, p, q_)
    q = rf"Without a calculator, find \({_power_tex(base, p, q_)}\)."
    s = (rf"The denominator {q_} of the index is a root and the numerator {abs(p)} a power"
         rf"{'; the minus sign means one over' if p < 0 else ''}: \({_power_tex(base, p, q_)} = {tex_frac(v)}\).")
    record('es_rational_power', base_num=base.numerator, base_den=base.denominator, p=p, q=q_)
    return practice(q, s, 'Take the root first (the denominator), then the power (the numerator); a minus sign is one over.',
                    2, frac(v), 'fraction')


# ══════════════════════════════════════════════════════════════════════════════
# N52 (6P) the statistical enquiry cycle
# ══════════════════════════════════════════════════════════════════════════════

_PHASES = ('Problem', 'Plan', 'Data', 'Analysis', 'Conclusion')
_ENQUIRY_STEPS = (
    ('Decide on the question: do S5 pupils sleep less than S3 pupils?', 'Problem'),
    ('Choose to ask 30 pupils picked at random in each year how long they slept last night.', 'Plan'),
    ('Decide which measurements to take, and how to avoid a biased sample.', 'Plan'),
    ('Collect the answers and remove the ones that are impossible, such as 30 hours.', 'Data'),
    ('Put the answers into a frequency table.', 'Data'),
    ('Work out the median and the interquartile range for each year and draw two box plots.', 'Analysis'),
    ('Compare the two box plots.', 'Analysis'),
    ('Answer the question, say how sure you can be, and suggest a new question.', 'Conclusion'),
)


@practice_kind('N52', 'sampling_inference', 'fi', courses=('6p',))
def n52_enquiry_phase(tier):
    step, phase = random.choice(_ENQUIRY_STEPS)
    if tier == F_:
        nxt = _PHASES[(_PHASES.index(phase) + 1) % len(_PHASES)]
        q = (f"A statistical enquiry runs through the phases Problem, Plan, Data, Analysis and Conclusion. One step is: "
             f"<em>{step}</em> Which phase comes after the phase this step belongs to?")
        s = f"The step belongs to the {phase} phase; the next phase is {nxt}. Answer: {{L}}"
        record('es_enquiry_phase', step=step, ask='next')
        return choice(q, s, 'Find the phase of the step first. The cycle goes Problem, Plan, Data, Analysis, Conclusion.',
                      1, list(_PHASES), nxt, keep_order=True)
    q = f"In the statistical enquiry cycle, which phase does this step belong to? <em>{step}</em>"
    s = f"It belongs to the {phase} phase. Answer: {{L}}"
    record('es_enquiry_phase', step=step, ask='phase')
    return choice(q, s, 'Problem: the question. Plan: how to collect. Data: collect and tidy. Analysis: work it out. '
                        'Conclusion: answer the question.', 1, list(_PHASES), phase, keep_order=True)


# ══════════════════════════════════════════════════════════════════════════════
# N72 exhaustive events, N8 y = k/x near 0 and far away, N31 (6P) tangent or secant
# ══════════════════════════════════════════════════════════════════════════════

_DIE_EVENTS = (('an even number', {2, 4, 6}), ('an odd number', {1, 3, 5}), ('a number less than 4', {1, 2, 3}),
               ('a number greater than 2', {3, 4, 5, 6}), ('a six', {6}), ('at most 5', {1, 2, 3, 4, 5}),
               ('a prime number', {2, 3, 5}), ('a multiple of 3', {3, 6}), ('a number greater than 4', {5, 6}),
               ('at least 2', {2, 3, 4, 5, 6}))
_EVENT_KINDS = ('exhaustive and mutually exclusive', 'exhaustive but not mutually exclusive',
                'mutually exclusive but not exhaustive', 'neither exhaustive nor mutually exclusive')


def _set_tex(s):
    return r'\{' + ', '.join(str(v) for v in sorted(s)) + r'\}'


@practice_kind('N72', 'probability', 'fid')
def n72_exhaustive(tier):
    (da, a), (db, b) = random.sample(_DIE_EVENTS, 2)
    exhaustive, exclusive = a | b == set(range(1, 7)), not (a & b)
    correct = _EVENT_KINDS[{(True, True): 0, (True, False): 1, (False, True): 2, (False, False): 3}[(exhaustive, exclusive)]]
    q = (rf"A die is rolled. A is {da}, \(A = {_set_tex(a)}\), and B is {db}, \(B = {_set_tex(b)}\). The events A and B "
         rf"are…")
    s = (rf"Together A and B {'cover' if exhaustive else 'do not cover'} all of \(\Omega = \{{1, 2, 3, 4, 5, 6\}}\), and "
         rf"they {'share no outcome' if exclusive else 'share ' + _set_tex(a & b).replace(chr(92), '')}. Answer: {{L}}")
    record('es_event_kinds', a=tuple(sorted(a)), b=tuple(sorted(b)))
    return choice(q, s, 'Exhaustive: together they cover every outcome. Mutually exclusive: they have no outcome in common.',
                  1, list(_EVENT_KINDS), correct)


_BEHAVIOUR = ('y gets larger and larger', 'y gets closer and closer to 0', 'y gets closer and closer to k',
              'y stays the same')


@practice_kind('N8', 'proportionality', 'fi')
def n8_inverse_behaviour(tier):
    k = random.choice([6, 12, 20, 24, 36])
    where = random.choice(['zero', 'large'])
    words = ('x gets closer and closer to 0 (x stays positive)' if where == 'zero'
             else 'x gets larger and larger')
    correct = _BEHAVIOUR[0] if where == 'zero' else _BEHAVIOUR[1]
    q = rf"y is inversely proportional to x: \(y = \frac{{{k}}}{{x}}\). What happens to y as {words}?"
    if where == 'zero':
        s = rf"Dividing {k} by smaller and smaller numbers gives larger and larger results: x = 0.1 gives {k * 10}, x = 0.01 gives {k * 100}. Answer: {{L}}"
    else:
        s = rf"Dividing {k} by larger and larger numbers gives results closer and closer to 0: x = 100 gives {num(F(k, 100))}. Answer: {{L}}"
    record('es_inverse_behaviour', k=k, where=where)
    texts = [t.replace(' k', f' {k}') for t in _BEHAVIOUR]
    return choice(q, s, 'Try a few values of x in the formula.', 1, texts, correct.replace(' k', f' {k}'))


_LINE_CIRCLE = ('a tangent', 'a secant', 'neither: it misses the circle')


@practice_kind('N31', 'circles', 'fi', courses=('6p',))
def n31_line_circle(tier):
    r = random.randint(3, 12)
    d = random.choice([r, r - random.randint(1, r - 1), r + random.randint(1, 5)])
    if tier == I_ and random.random() < 0.5:
        d = F(r) + F(random.choice([-1, 1]), 2)
    correct = _LINE_CIRCLE[0] if d == r else (_LINE_CIRCLE[1] if d < r else _LINE_CIRCLE[2])
    q = (f"A circle has radius {r} cm. A straight line is {num(F(d))} cm from the centre of the circle. "
         f"Is the line a tangent, a secant or neither?")
    s = (f"A line meets the circle twice when it is closer to the centre than the radius, once (a tangent) when it is "
         f"exactly the radius away, and not at all when it is further. Here {num(F(d))} cm against {r} cm. Answer: {{L}}")
    record('es_line_circle', r=r, d=str(d))
    return choice(q, s, 'Compare the distance from the centre with the radius.', 1, list(_LINE_CIRCLE), correct)
