"""
Phase 4 of docs/GCSE_MATHS_VARIETY.md: new procedural multiple-choice kinds for the GCSE maths topics that use a
fixed MCQ bank, so every band reaches at least eight kinds (decision V4).

Each generator computes its answer, records its inputs for the verification test (``record``), and builds its
wrong options from computed slips; most slips carry a note (``_letter_opts_tagged`` / ``_string_opts_tagged``) that
``scripts/gcse_verify/mcq_notes.py`` recomputes from the recorded inputs. The generators join the topic's
procedural list in ``maths_bank_procedural_mcq`` (``register`` below): the difficult band serves all of them, and
``FOUNDATIONAL`` / ``INTERMEDIATE`` place the ones whose content fits those bands, read as a maths teacher would.
"""
import math
import random
from fractions import Fraction

from generators.shared.rounding import fmt_dp
from generators.shared.utils import bracket_neg
from generators.shared.verify_hook import record, verifies


def _opts(correct, tagged, fmt=str):
    from generators.gcse.maths_bank_procedural_mcq import _letter_opts_tagged
    return _letter_opts_tagged(correct, tagged, fmt)


def _sopts(correct, tagged):
    from generators.gcse.maths_bank_procedural_mcq import _string_opts_tagged
    return _string_opts_tagged(correct, tagged)


def _deg(x):
    return f"{fmt_dp(x, 1)}°"


def _dp1(x):
    return fmt_dp(x, 1)


def _frac(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def _col(x, y):
    return f"({x}, {y})"


def _nz(lo, hi):
    while True:
        v = random.randint(lo, hi)
        if v:
            return v


def _term(k, v):
    """k v as written: x, -x, 3x."""
    return v if k == 1 else f"-{v}" if k == -1 else f"{k}{v}"


# ══════════════════════════════════════════════════════════════════════════════
# TRIGONOMETRY
# ══════════════════════════════════════════════════════════════════════════════

_SIDE_WORD = {'opp': 'opposite', 'adj': 'adjacent', 'hyp': 'hypotenuse'}
_NEXT_TO = {'opp': 'opposite', 'adj': 'adjacent to'}          # "the side opposite θ", "the side adjacent to θ"


def _trig_g_find_angle():
    """An angle from two sides with the inverse ratio (F, I)."""
    pair = random.choice([('opp', 'adj'), ('opp', 'hyp'), ('adj', 'hyp')])
    if pair == ('opp', 'adj'):
        a, b = random.choice([(3, 7), (5, 8), (4, 9), (7, 10), (6, 11), (9, 4), (11, 6), (8, 5)])
        ratio, fn = a / b, 'tan'
        theta = math.degrees(math.atan(ratio))
    else:
        a, b = random.choice([(3, 8), (5, 9), (4, 7), (7, 12), (6, 11), (5, 13), (9, 14), (2, 5)])
        ratio = a / b
        fn = 'sin' if pair[0] == 'opp' else 'cos'
        theta = math.degrees(math.asin(ratio) if fn == 'sin' else math.acos(ratio))
    other = [math.degrees(g(ratio)) for name, g in (('sin', math.asin), ('cos', math.acos), ('tan', math.atan))
             if name != fn and (name == 'tan' or ratio <= 1)]
    wrongs = [(90 - theta, 'mcq.trig_other_angle')] + [(w, 'mcq.trig_wrong_inverse') for w in other]
    opts, letter = _opts(theta, wrongs, fmt=_deg)
    q = (rf"In a right-angled triangle, the side {_NEXT_TO[pair[0]]} angle \(\theta\) is <strong>{a} cm</strong> "
         rf"and the {_SIDE_WORD[pair[1]]}{' side' if pair[1] != 'hyp' else ''} is <strong>{b} cm</strong>. "
         rf"Find \(\theta\) to 1 decimal place.")
    sol = (rf"The two sides are the {_SIDE_WORD[pair[0]]} and the {_SIDE_WORD[pair[1]]}, so use {fn}: "
           rf"\(\{fn}\theta = \frac{{{a}}}{{{b}}}\), \(\theta = \{fn}^{{-1}}\left(\frac{{{a}}}{{{b}}}\right) = {_dp1(theta)}°\). "
           rf"Answer: <strong>{letter}</strong>")
    record('trig_angle', **{pair[0]: a, pair[1]: b})
    return q, sol, "Pick the ratio from the two sides you know, then use the inverse (shift) key.", 3, opts, letter


def _trig_g_side_sin_cos():
    """A side from the hypotenuse with sin or cos (F)."""
    angle = random.choice([25, 32, 38, 42, 48, 55, 63, 70])
    hyp = random.choice([8, 10, 12, 14, 15, 20])
    find = random.choice(['opp', 'adj'])
    right = math.sin if find == 'opp' else math.cos
    other = math.cos if find == 'opp' else math.sin
    r = math.radians(angle)
    side = hyp * right(r)
    wrongs = [(hyp * other(r), 'trig.wrong_ratio'), (hyp / right(r), 'mcq.trig_divided'), hyp * math.tan(r)]
    opts, letter = _opts(side, wrongs, fmt=_dp1)
    fn = 'sin' if find == 'opp' else 'cos'
    q = (rf"A right-angled triangle has hypotenuse <strong>{hyp} cm</strong> and an angle of <strong>{angle}°</strong>. "
         rf"Find the side {_NEXT_TO[find]} the {angle}° angle, in cm, to 1 decimal place.")
    sol = (rf"Hypotenuse known, {_SIDE_WORD[find]} wanted: use {fn}. "
           rf"\({hyp} \times \{fn} {angle}° = {_dp1(side)}\). Answer: <strong>{letter}</strong>")
    record('trig_side', angle=angle, known=hyp, known_kind='hyp', find_kind=find)
    return q, sol, "Label the sides first: opposite, adjacent, hypotenuse. Then choose SOH or CAH.", 3, opts, letter


def _trig_g_hyp():
    """The hypotenuse from a shorter side: divide by the ratio (F, I)."""
    angle = random.choice([22, 28, 35, 41, 47, 53, 58, 64])
    known = random.choice([5, 6, 7, 8, 9, 12])
    kind = random.choice(['opp', 'adj'])
    ratio = (math.sin if kind == 'opp' else math.cos)(math.radians(angle))
    hyp = known / ratio
    other = (math.cos if kind == 'opp' else math.sin)(math.radians(angle))
    wrongs = [(known * ratio, 'mcq.trig_multiplied'), (known / other, 'trig.wrong_ratio'), known + ratio * 10]
    opts, letter = _opts(hyp, wrongs, fmt=_dp1)
    fn = 'sin' if kind == 'opp' else 'cos'
    q = (rf"In a right-angled triangle, the side {_NEXT_TO[kind]} an angle of <strong>{angle}°</strong> is "
         rf"<strong>{known} cm</strong>. Find the hypotenuse, in cm, to 1 decimal place.")
    sol = (rf"\(\{fn} {angle}° = \frac{{{known}}}{{h}}\), so \(h = \frac{{{known}}}{{\{fn} {angle}°}} = {_dp1(hyp)}\). "
           rf"Answer: <strong>{letter}</strong>")
    record('trig_side', angle=angle, known=known, known_kind=kind, find_kind='hyp')
    return q, sol, "The hypotenuse is the longest side, so the answer must be bigger than the side you know.", 3, opts, letter


def _trig_g_elevation():
    """Angle of elevation in context (I)."""
    h = random.choice([12, 15, 18, 20, 24, 30, 35])
    d = random.choice([25, 30, 40, 45, 50, 60])
    what = random.choice(['tree', 'tower', 'flagpole', 'lamp post'])
    theta = math.degrees(math.atan(h / d))
    wrongs = [(90 - theta, 'mcq.trig_other_angle')]
    if h < d:
        wrongs.append((math.degrees(math.asin(h / d)), 'mcq.trig_wrong_inverse'))
        wrongs.append((math.degrees(math.acos(h / d)), 'mcq.trig_wrong_inverse'))
    wrongs.append(theta + 10)
    opts, letter = _opts(theta, wrongs, fmt=_deg)
    q = (rf"A {what} is <strong>{h} m</strong> tall. From a point on level ground <strong>{d} m</strong> from its base, "
         rf"find the angle of elevation of the top, to 1 decimal place.")
    sol = (rf"Opposite {h}, adjacent {d}: \(\tan\theta = \frac{{{h}}}{{{d}}}\), "
           rf"\(\theta = \tan^{{-1}}\left(\frac{{{h}}}{{{d}}}\right) = {_dp1(theta)}°\). Answer: <strong>{letter}</strong>")
    record('trig_angle', opp=h, adj=d)
    return q, sol, "Draw the right-angled triangle: the height is opposite the angle, the ground distance is adjacent.", 3, opts, letter


def _trig_g_exact_calc():
    """A calculation with exact values (I)."""
    a, b = random.randint(2, 9), random.randint(2, 9)
    half = random.choice(['sin 30°', 'cos 60°'])
    expr = f"{a} {half} + {b} tan 45°"
    correct = Fraction(a, 2) + b
    wrongs = [(a + Fraction(b, 2), 'mcq.trig_exact_value'), (Fraction(a + b, 2), 'mcq.trig_exact_value'),
              (a + b, 'mcq.trig_exact_value')]
    opts, letter = _opts(correct, wrongs, fmt=_frac)
    q = rf"Work out the exact value of \({a}\{half.split()[0]} {half.split()[1].rstrip('°')}° + {b}\tan 45°\)."
    sol = (rf"\(\{half.split()[0]} {half.split()[1].rstrip('°')}° = \frac{{1}}{{2}}\) and \(\tan 45° = 1\), so "
           rf"\({a} \times \frac{{1}}{{2}} + {b} \times 1 = {_frac(correct)}\). Answer: <strong>{letter}</strong>")
    record('trig_exact_expr', expr=expr)
    return q, sol, "Use the exact values: sin 30° = cos 60° = 1/2, and tan 45° = 1.", 2, opts, letter


# ══════════════════════════════════════════════════════════════════════════════
# PYTHAGORAS
# ══════════════════════════════════════════════════════════════════════════════

def _len_fmt(exact):
    """Whole lengths as whole numbers when the key is exact; otherwise every option to 1 decimal place."""
    if exact:
        return lambda v: str(int(v)) if float(v) == int(float(v)) else _dp1(v)
    return _dp1


def _is_square(n):
    return n >= 0 and math.isqrt(int(n)) ** 2 == n


def _py_g_coord_distance():
    """The distance between two points from their coordinates (F, I)."""
    while True:
        x1, y1 = _nz(-4, 6), _nz(-4, 6)
        dx, dy = random.choice([-1, 1]) * random.randint(2, 8), random.choice([-1, 1]) * random.randint(2, 8)
        if abs(dx) != abs(dy):
            break
    x2, y2 = x1 + dx, y1 + dy
    sq = dx * dx + dy * dy
    exact = _is_square(sq)
    d = math.sqrt(sq)
    fmt = _len_fmt(exact)
    wrongs = [(abs(dx) + abs(dy), 'pyth.sides_not_squares'), (sq, 'gen.squared'),
              (math.sqrt(abs(dx * dx - dy * dy)), 'pyth.subtracted_for_hyp')]
    opts, letter = _opts(d, wrongs, fmt=fmt)
    acc = "" if exact else " Give your answer to 1 decimal place."
    q = (rf"Find the distance between the points \(A({x1}, {y1})\) and \(B({x2}, {y2})\).{acc}")
    sol = (rf"Across: \({x2} - {bracket_neg(x1)} = {dx}\). Up: \({y2} - {bracket_neg(y1)} = {dy}\). "
           rf"\(AB = \sqrt{{{bracket_neg(dx)}^2 + {bracket_neg(dy)}^2}} = \sqrt{{{sq}}} = {fmt(d)}\). Answer: <strong>{letter}</strong>")
    record('pyth_dist', x1=x1, y1=y1, x2=x2, y2=y2)
    return q, sol, "Sketch the right-angled triangle: its sides are the distance across and the distance up.", 3, opts, letter


def _py_g_ladder():
    """How far up a wall a ladder reaches (F)."""
    while True:
        ladder = random.randint(5, 13)
        foot = random.randint(1, ladder - 2)
        if ladder * ladder - foot * foot > 0:
            break
    sq = ladder * ladder - foot * foot
    exact = _is_square(sq)
    h = math.sqrt(sq)
    fmt = _len_fmt(exact)
    wrongs = [(math.sqrt(ladder * ladder + foot * foot), 'pyth.added_for_short'), (ladder - foot, 'pyth.sides_not_squares'),
              (sq, 'gen.squared')]
    opts, letter = _opts(h, wrongs, fmt=fmt)
    acc = "" if exact else ", to 1 decimal place"
    q = (rf"A ladder <strong>{ladder} m</strong> long leans against a vertical wall. Its foot is <strong>{foot} m</strong> "
         rf"from the wall on level ground. How far up the wall does it reach{acc}?")
    sol = (rf"The ladder is the hypotenuse: \(h^2 = {ladder}^2 - {foot}^2 = {sq}\), so \(h = {fmt(h)}\) m. "
           rf"Answer: <strong>{letter}</strong>")
    record('pyth_leg', c=ladder, a=foot)
    return q, sol, "The ladder is the longest side. To find a shorter side, subtract the squares.", 3, opts, letter


_RIGHT_SETS = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (7, 24, 25), (12, 16, 20), (15, 20, 25)]


def _is_right(t):
    a, b, c = sorted(t)
    return a * a + b * b == c * c


def _py_g_right_set():
    """Which three lengths make a right-angled triangle (F)."""
    a, b, c = random.choice(_RIGHT_SETS)
    cands = [((a, b, a + b), 'mcq.pyth_sum_test'), ((a, b, a * a + b * b), 'mcq.pyth_not_rooted'),
             ((a, b + 1, c), None), ((a + 1, b + 1, c + 1), None), ((a, b, c + 1), None)]
    tagged = []
    for t, note in cands:
        if not _is_right(t) and t != (a, b, c):
            text = ', '.join(f"{v} cm" for v in t)
            tagged.append((text, note) if note else text)
    correct = ', '.join(f"{v} cm" for v in (a, b, c))
    opts, letter = _sopts(correct, tagged)
    q = r"Which set of side lengths makes a right-angled triangle?"
    sol = (rf"Test \(a^2 + b^2 = c^2\) with the longest side as \(c\): \({a}^2 + {b}^2 = {a * a + b * b} = {c}^2\). "
           rf"Answer: <strong>{letter}</strong>")
    record('pyth_right_set', derived=('a', 'b'), a=a, b=b)               # a and b are printed in the options
    return q, sol, "Square the two shorter sides and add. Compare with the longest side squared.", 2, opts, letter


def _py_g_isosceles_height():
    """The perpendicular height of an isosceles triangle (I)."""
    while True:
        base = random.choice([6, 8, 10, 12, 14, 16])
        side = random.randint(base // 2 + 2, base + 4)
        if side != base:
            break
    sq = side * side - (base // 2) ** 2
    exact = _is_square(sq)
    h = math.sqrt(sq)
    fmt = _len_fmt(exact)
    wrongs = [(math.sqrt(side * side + (base // 2) ** 2), 'pyth.added_for_short'), (sq, 'gen.squared')]
    if side > base:
        wrongs.insert(0, (math.sqrt(side * side - base * base), 'pyth.base_not_halved'))
    wrongs.append(side - base // 2)
    opts, letter = _opts(h, wrongs, fmt=fmt)
    acc = "" if exact else " Give your answer to 1 decimal place."
    q = (rf"An isosceles triangle has two equal sides of <strong>{side} cm</strong> and a base of "
         rf"<strong>{base} cm</strong>. Find its perpendicular height, in cm.{acc}")
    sol = (rf"The height cuts the base in half: \(h^2 = {side}^2 - {base // 2}^2 = {sq}\), so \(h = {fmt(h)}\). "
           rf"Answer: <strong>{letter}</strong>")
    record('pyth_isosceles_height', base=base, side=side)
    return q, sol, "The height splits the triangle into two right-angled triangles, each with half the base.", 3, opts, letter


# ══════════════════════════════════════════════════════════════════════════════
# VECTORS
# ══════════════════════════════════════════════════════════════════════════════

def _pm(x, y):
    return rf"\begin{{pmatrix}} {x} \\ {y} \end{{pmatrix}}"


def _vec_g_subtract():
    """a − b as a column (F, I)."""
    while True:
        ax, ay, bx, by = _nz(-4, 7), _nz(-4, 7), _nz(-4, 6), _nz(-4, 6)
        if (ax, ay) != (bx, by) and (ax, ay) != (-bx, -by):
            break
    correct = _col(ax - bx, ay - by)
    opts, letter = _sopts(correct, [(_col(ax + bx, ay + by), 'mcq.vec_added'), (_col(bx - ax, by - ay), 'mcq.vec_order_swapped'),
                                    _col(ax - bx, ay + by)])
    q = (rf"\(\mathbf{{a}} = {_pm(ax, ay)}\) and \(\mathbf{{b}} = {_pm(bx, by)}\). "
         rf"Find \(\mathbf{{a}} - \mathbf{{b}}\).")
    sol = (rf"Top: \({ax} - {bracket_neg(bx)} = {ax - bx}\). Bottom: \({ay} - {bracket_neg(by)} = {ay - by}\). "
           rf"<strong>{correct}</strong>. Answer: <strong>{letter}</strong>")
    record('vec_sub_options', ax=ax, ay=ay, bx=bx, by=by)
    return q, sol, "Take away the top numbers, then the bottom numbers. Watch the signs.", 2, opts, letter


def _vec_g_points():
    """The column vector from A to B, from their coordinates (F)."""
    while True:
        ax, ay, bx, by = _nz(-3, 7), _nz(-3, 7), random.randint(-3, 7), random.randint(-3, 7)
        dx, dy = bx - ax, by - ay
        if dx and dy and abs(dx) != abs(dy) and (ax + bx, ay + by) != (dx, dy):
            break
    correct = _col(dx, dy)
    opts, letter = _sopts(correct, [(_col(-dx, -dy), 'mcq.vec_order'), (_col(ax + bx, ay + by), 'mcq.vec_points_added'),
                                    (_col(dy, dx), 'mcq.vec_components_swapped')])
    q = (rf"The point \(A\) is \(({ax}, {ay})\) and the point \(B\) is \(({bx}, {by})\). "
         rf"Write \(\overrightarrow{{AB}}\) as a column vector.")
    sol = (rf"From \(A\) to \(B\): across \({bx} - {bracket_neg(ax)} = {dx}\), up \({by} - {bracket_neg(ay)} = {dy}\). "
           rf"<strong>{correct}</strong>. Answer: <strong>{letter}</strong>")
    record('vec_ab_options', ax=ax, ay=ay, bx=bx, by=by)
    return q, sol, "Work out how far you move across, then how far up, to go from A to B.", 2, opts, letter


def _vec_g_translate():
    """The image of a point after a translation by a column vector (F)."""
    while True:
        px, py, vx, vy = random.randint(-4, 6), random.randint(-4, 6), _nz(-5, 5), _nz(-5, 5)
        if abs(vx) != abs(vy) and (px, py) != (0, 0):
            break
    correct = _col(px + vx, py + vy)
    opts, letter = _sopts(correct, [(_col(px - vx, py - vy), 'mcq.vec_translate_back'),
                                    (_col(px + vy, py + vx), 'mcq.vec_components_swapped'), (_col(vx, vy), 'mcq.vec_point_ignored')])
    q = (rf"The point \(P({px}, {py})\) is translated by the vector \({_pm(vx, vy)}\). "
         rf"What are the coordinates of its image?")
    sol = (rf"Add the top number to \(x\) and the bottom number to \(y\): \(({px} + {bracket_neg(vx)}, {py} + {bracket_neg(vy)})\) "
           rf"= <strong>{correct}</strong>. Answer: <strong>{letter}</strong>")
    record('vec_translate_options', px=px, py=py, vx=vx, vy=vy)
    return q, sol, "The top number moves the point across. The bottom number moves it up or down.", 2, opts, letter


def _vec_g_combo():
    """m a + n b with whole numbers in front (I)."""
    while True:
        ax, ay, bx, by = _nz(-4, 5), _nz(-4, 5), _nz(-4, 5), _nz(-4, 5)
        m, n = random.randint(2, 4), random.choice([-3, -2, 2, 3])
        if ax * by != ay * bx:                      # a and b not parallel, so no combination cancels to zero
            break
    key = (m * ax + n * bx, m * ay + n * by)
    sgn = 1 if n > 0 else -1
    wrongs = [(_col(ax + n * bx, ay + n * by), 'mcq.vec_scalar_missed'), (_col(m * ax + sgn * bx, m * ay + sgn * by), 'mcq.vec_scalar_missed')]
    if n < 0:
        wrongs.append((_col(m * ax - n * bx, m * ay - n * by), 'mcq.vec_added'))
    else:
        wrongs.append(_col(m * ax + n * bx, m * ay - n * by))
    correct = _col(*key)
    opts, letter = _sopts(correct, wrongs)
    term = rf"{m}\mathbf{{a}} {'+' if n > 0 else '-'} {abs(n)}\mathbf{{b}}"
    q = rf"\(\mathbf{{a}} = {_pm(ax, ay)}\) and \(\mathbf{{b}} = {_pm(bx, by)}\). Find \({term}\)."
    sol = (rf"\({m}\mathbf{{a}} = {_pm(m * ax, m * ay)}\) and \({n}\mathbf{{b}} = {_pm(n * bx, n * by)}\). "
           rf"Add them: <strong>{correct}</strong>. Answer: <strong>{letter}</strong>")
    record('vec_combo_options', m=m, ax=ax, ay=ay, n=n, bx=bx, by=by)
    return q, sol, "Multiply each vector by its number first, then add the columns.", 3, opts, letter


# ══════════════════════════════════════════════════════════════════════════════
# SIMULTANEOUS EQUATIONS
# ══════════════════════════════════════════════════════════════════════════════

def _lin(a, letter, first=False):
    """A term such as 3x, x, −y for an equation, with its sign (no leading + on the first term)."""
    coef = '' if abs(a) == 1 else str(abs(a))
    if first:
        return f"{'-' if a < 0 else ''}{coef}{letter}"
    return f"{'-' if a < 0 else '+'} {coef}{letter}"


def _sim_g_add_to_eliminate():
    """Add the equations to remove y, then find y (F, I)."""
    while True:
        x, y = random.randint(1, 7), random.randint(1, 8)
        a1, a2 = random.randint(1, 4), random.randint(1, 4)
        if x != y and a2 * x - y != 0:
            break
    c1, c2 = a1 * x + y, a2 * x - y
    wrongs = [(x, 'mcq.sim_other_unknown'), (-y, 'alg.sign_moved'), y + 2]
    opts, letter = _opts(y, wrongs)
    q = (rf"Solve the simultaneous equations \({_lin(a1, 'x', True)} + y = {c1}\) and \({_lin(a2, 'x', True)} - y = {c2}\). "
         rf"What is <strong>\(y\)</strong>?")
    sol = (rf"Add the equations to remove \(y\): \({a1 + a2}x = {c1 + c2}\), so \(x = {x}\). "
           rf"Then \({a1 if a1 > 1 else ''}({x}) + y = {c1}\) gives \(y = {y}\). Answer: <strong>{letter}</strong>")
    record('sim_solve2', a1=a1, b1=1, c1=c1, a2=a2, b2=-1, c2=c2, ask='y')
    return q, sol, "The y terms have opposite signs, so adding the equations removes them.", 3, opts, letter


_BASKETS = [('pen', 'pens', 'ruler', 'rulers'), ('apple', 'apples', 'banana', 'bananas'), ('cup of tea', 'cups of tea', 'biscuit', 'biscuits'),
            ('notebook', 'notebooks', 'pencil', 'pencils')]


def _sim_g_costs():
    """Two shopping bills with the same number of one item: find the price of the other (F, I)."""
    one, many, one2, many2 = random.choice(_BASKETS)
    while True:
        p, q_ = random.choice(range(20, 95, 5)), random.choice(range(15, 80, 5))
        a1, a2 = random.randint(3, 6), random.randint(1, 2)
        b = random.randint(1, 3)
        if p != q_ and a1 - a2 >= 2:
            break
    c1, c2 = a1 * p + b * q_, a2 * p + b * q_
    wrongs = [(q_, 'mcq.sim_other_unknown'), (c1 - c2, 'mcq.sim_not_divided'), p + 5]
    opts, letter = _opts(p, wrongs)
    w = lambda k, s, pl: f"{k} {s if k == 1 else pl}"
    q = (rf"{w(a1, one, many).capitalize()} and {w(b, one2, many2)} cost <strong>£{c1 / 100:.2f}</strong>. "
         rf"{w(a2, one, many).capitalize()} and {w(b, one2, many2)} cost <strong>£{c2 / 100:.2f}</strong>. "
         rf"How much does one {one} cost, in pence?")
    sol = (rf"The second bill has the same number of {many2}, so take it away: "
           rf"\({a1 - a2}\) {many if a1 - a2 > 1 else one} cost \({c1} - {c2} = {c1 - c2}\)p, so one {one} costs "
           rf"\({c1 - c2} \div {a1 - a2} = {p}\)p. Answer: <strong>{letter}</strong>")
    record('sim_solve2', derived=('c1', 'c2'), a1=a1, b1=b, c1=c1, a2=a2, b2=b, c2=c2, ask='x')   # the bills in pence, printed in pounds
    return q, sol, "Compare the two bills. What is different between them, and what does that difference cost?", 3, opts, letter


def _sim_g_sum_difference():
    """Two numbers from their sum and their difference (F)."""
    big = random.randint(12, 40)
    small = random.randint(3, big - 3)
    s, d = big + small, big - small
    ask = random.choice(['larger', 'smaller'])
    key, other = (big, small) if ask == 'larger' else (small, big)
    twice = s + d if ask == 'larger' else s - d
    wrongs = [(other, 'mcq.sim_other_unknown'), (twice, 'mcq.sim_not_halved'), d]
    opts, letter = _opts(key, wrongs)
    q = (rf"Two numbers add up to <strong>{s}</strong>. Their difference is <strong>{d}</strong>. "
         rf"What is the {ask} number?")
    sol = (rf"Call them \(x\) and \(y\): \(x + y = {s}\) and \(x - y = {d}\). Adding gives \(2x = {s + d}\), so \(x = {big}\), "
           rf"and \(y = {s} - {big} = {small}\). The {ask} number is <strong>{key}</strong>. Answer: <strong>{letter}</strong>")
    record('sim_sum_diff', s=s, d=d, ask=ask)
    return q, sol, "Write two equations, one for the sum and one for the difference, then add them.", 2, opts, letter


def _sim_g_multiply_one():
    """Multiply one equation to match a coefficient, then eliminate (I)."""
    while True:
        x, y = random.randint(1, 6), random.randint(1, 6)
        b1 = random.randint(2, 4)
        a1, a2 = random.randint(2, 7), random.randint(1, 3)
        if a1 != b1 * a2 and x != y:
            break
    c1, c2 = a1 * x + b1 * y, a2 * x + y
    ask = random.choice(['x', 'y'])
    key, other = (x, y) if ask == 'x' else (y, x)
    wrongs = [(other, 'mcq.sim_other_unknown')]
    if ask == 'x' and (c1 - c2) % (a1 - b1 * a2) == 0:
        wrongs.append(((c1 - c2) // (a1 - b1 * a2), 'mcq.sim_rhs_not_multiplied'))
    wrongs += [key + 1, key + 2]
    opts, letter = _opts(key, wrongs)
    q = (rf"Solve the simultaneous equations \({_lin(a1, 'x', True)} {_lin(b1, 'y')} = {c1}\) and "
         rf"\({_lin(a2, 'x', True)} + y = {c2}\). What is <strong>\({ask}\)</strong>?")
    sol = (rf"Multiply the second equation by {b1}: \({a2 * b1}x + {b1}y = {c2 * b1}\). Take it away from the first: "
           rf"\({_term(a1 - a2 * b1, 'x')} = {c1 - c2 * b1}\), so \(x = {x}\), and \(y = {c2} - {a2 * x} = {y}\). "
           rf"Answer: <strong>{letter}</strong>")
    record('sim_solve2', a1=a1, b1=b1, c1=c1, a2=a2, b2=1, c2=c2, ask=ask)
    return q, sol, "Make the y terms match first: multiply every term of one equation by the same number.", 4, opts, letter


# ══════════════════════════════════════════════════════════════════════════════
# EQUATIONS & INEQUALITIES
# ══════════════════════════════════════════════════════════════════════════════

def _eq_g_divide_two_step():
    """x / a + b = c (F, I)."""
    a, k, b = random.randint(2, 6), random.randint(2, 9), random.randint(1, 9)
    c = k + b
    key = a * k
    wrongs = [(Fraction(c - b, a), 'alg.lin_wrong_inverse'), (a * (c + b), 'alg.lin_sign_moved'), (a * c - b, 'eq.think_undo_order')]
    opts, letter = _opts(key, wrongs, fmt=_frac)
    q = rf"Solve \(\frac{{x}}{{{a}}} + {b} = {c}\)."
    sol = (rf"Take away {b}: \(\frac{{x}}{{{a}}} = {k}\). Multiply by {a}: \(x = {key}\). Answer: <strong>{letter}</strong>")
    record('eq_div_two_step', a=a, b=b, c=c)
    return q, sol, "Undo the adding first, then undo the dividing.", 2, opts, letter


def _eq_g_bracket_both():
    """k(x + p) = c x + d, the unknown on both sides (I)."""
    while True:
        k, c = random.randint(2, 5), random.randint(1, 4)
        x, p = random.randint(1, 9), random.randint(1, 6)
        if c < k:
            break
    d = k * (x + p) - c * x
    wrongs = []
    if (d - p) % (k - c) == 0:
        wrongs.append(((d - p) // (k - c), 'alg.lin_bracket_partial'))
    if (d - k * p) % (k + c) == 0:
        wrongs.append(((d - k * p) // (k + c), 'alg.lin_sign_moved'))
    if (d + k * p) % (k - c) == 0:
        wrongs.append(((d + k * p) // (k - c), 'alg.lin_sign_moved'))
    wrongs += [x + 1, x + 2]
    opts, letter = _opts(x, wrongs)
    cx = 'x' if c == 1 else f'{c}x'
    q = rf"Solve \({k}(x + {p}) = {cx} + {d}\)."
    sol = (rf"Expand: \({k}x + {k * p} = {cx} + {d}\). Take away \({cx}\) and {k * p}: \({_term(k - c, 'x')} = {d - k * p}\), "
           rf"so \(x = {x}\). Answer: <strong>{letter}</strong>")
    record('eq_bracket_both', k=k, p=p, c=c, d=d)
    return q, sol, "Expand the bracket, then collect the x terms on one side.", 3, opts, letter


_THINK = {
    ('*', '+'): "I think of a number. I multiply it by {m} and then add {a}. The answer is {r}.",
    ('*', '-'): "I think of a number. I multiply it by {m} and then take away {a}. The answer is {r}.",
    ('+', '*'): "I think of a number. I add {a} to it and then multiply the result by {m}. The answer is {r}.",
    ('-', '*'): "I think of a number. I take {a} away from it and then multiply the result by {m}. The answer is {r}.",
}
_UNDO = {'+': lambda v, n: v - n, '-': lambda v, n: v + n, '*': lambda v, n: v / n}
_SAME = {'+': lambda v, n: v + n, '-': lambda v, n: v - n, '*': lambda v, n: v * n}


def _eq_g_think_number():
    """Think of a number: work backwards (F)."""
    shape = random.choice(list(_THINK))
    steps = []
    while True:
        m, a, n = random.randint(2, 6), random.randint(1, 12), random.randint(2, 15)
        steps = [[shape[0], m if shape[0] == '*' else a], [shape[1], m if shape[1] == '*' else a]]
        r = Fraction(n)
        for op, k in steps:
            r = _SAME[op](r, Fraction(k))
        if r > 0 and (shape[0] != '-' or n > a):
            break
    # slips: undo in the wrong order; undo the adding or taking away with the same operation
    order = Fraction(r)
    for op, k in steps:
        order = _UNDO[op](order, Fraction(k))
    inverse = Fraction(r)
    for op, k in reversed(steps):
        inverse = (_SAME[op] if op in '+-' else _UNDO[op])(inverse, Fraction(k))
    wrongs = []
    for v, note in ((order, 'eq.think_undo_order'), (inverse, 'eq.think_wrong_inverse')):
        if v.denominator == 1 and v > 0:
            wrongs.append((int(v), note))
    wrongs += [(int(r), 'mcq.think_result_given'), n + 1, n + 2]
    opts, letter = _opts(n, wrongs)
    q = _THINK[shape].format(m=m, a=a, r=int(r)) + " What was my number?"
    sol = (rf"Work backwards with the opposite steps, last step first: "
           + ' then '.join({'+': f'take away {a}', '-': f'add {a}', '*': f'divide by {m}'}[op] for op, _ in reversed(steps))
           + rf". The number was <strong>{n}</strong>. Answer: <strong>{letter}</strong>")
    record('eq_think', steps=steps, result=int(r))
    return q, sol, "Undo the last step first, and use the opposite of each step.", 2, opts, letter


_FLIP = {'<': '>', '>': '<', '≤': '≥', '≥': '≤'}
_TEX_OP = {'<': '<', '>': '>', '≤': r'\le', '≥': r'\ge'}


def _eq_g_inequality():
    """Solve a x + b < c with a positive coefficient (F)."""
    a, k, b = random.randint(2, 6), random.randint(-3, 9), random.randint(1, 12)
    op = random.choice(list(_FLIP))
    c = a * k + b
    ineq = lambda o, v: f"x {o} {_frac(v)}"
    wrongs = [(ineq(_FLIP[op], k), 'mcq.ineq_flipped'), (ineq(op, c - b), 'mcq.eq_not_divided')]
    if (c + b) % a == 0:
        wrongs.append((ineq(op, (c + b) // a), 'alg.lin_sign_moved'))
    wrongs.append(ineq(op, k + 1))
    correct = ineq(op, k)
    opts, letter = _sopts(correct, wrongs)
    q = rf"Solve \({a}x + {b} {_TEX_OP[op]} {c}\)."
    sol = (rf"Take away {b}: \({a}x {_TEX_OP[op]} {c - b}\). Divide by {a}: \(x {_TEX_OP[op]} {k}\). The sign stays the "
           rf"same because {a} is positive. Answer: <strong>{letter}</strong>")
    record('ineq_linear_options', a=a, b=b, c=c, op=op)
    return q, sol, "Solve it like an equation. Keep the inequality sign the same way round.", 2, opts, letter


# ══════════════════════════════════════════════════════════════════════════════
# ALGEBRA
# ══════════════════════════════════════════════════════════════════════════════

def _expr_text(coefs):
    """[(k, letter), ...] as "4a + 7b" (k of 1 shown as the letter alone, zero terms left out)."""
    out = ''
    for k, v in coefs:
        if k == 0:
            continue
        body = v if abs(k) == 1 else f"{abs(k)}{v}"
        if not out:
            out = ('-' if k < 0 else '') + body
        else:
            out += f" {'-' if k < 0 else '+'} {body}"
    return out or '0'


def _alg_g_collect():
    """Collect like terms in two letters (F)."""
    u, v = random.choice([('a', 'b'), ('x', 'y'), ('m', 'n'), ('p', 'q')])
    p1, q1 = random.randint(3, 8), random.randint(1, 6)
    p2, q2 = random.randint(1, p1 - 1), random.randint(1, 6)
    terms = [[p1, u], [q1, v], [-p2, u], [q2, v]]
    correct = _expr_text([(p1 - p2, u), (q1 + q2, v)])
    wrongs = [(_expr_text([(p1 + p2, u), (q1 + q2, v)]), 'mcq.alg_sign_ignored'),
              (f"{p1 - p2 + q1 + q2}{u}{v}", 'mcq.alg_unlike_added'),
              _expr_text([(p1 - p2, u), (q1 - q2, v)]) if q1 != q2 else _expr_text([(p1 - p2 + 1, u), (q1 + q2, v)])]
    opts, letter = _sopts(correct, wrongs)
    expr = f"{_expr_text([(p1, u)])} + {_expr_text([(q1, v)])} - {_expr_text([(p2, u)])} + {_expr_text([(q2, v)])}"
    q = rf"Simplify \({expr}\)."
    sol = (rf"Collect the {u} terms: \({p1} - {p2} = {p1 - p2}\). Collect the {v} terms: \({q1} + {q2} = {q1 + q2}\). "
           rf"<strong>{correct}</strong>. Answer: <strong>{letter}</strong>")
    record('alg_collect_options', terms=terms)
    return q, sol, "Group the terms with the same letter. Each sign belongs to the term after it.", 2, opts, letter


def _alg_g_substitute():
    """Substitute into a x² + b y (F)."""
    a, x = random.randint(2, 5), random.randint(2, 5)
    b, y = random.choice([-1, 1]) * random.randint(2, 6), random.randint(1, 6)
    key = a * x * x + b * y
    wrongs = [((a * x) ** 2 + b * y, 'mcq.sub_square_whole'), (a * x * 2 + b * y, 'bidmas.power_multiplied'),
              a * x * x - b * y if a * x * x - b * y > 0 else key + a]
    opts, letter = _opts(key, wrongs)
    term = f"{'+' if b > 0 else '-'} {abs(b)}y"
    q = rf"Work out the value of \({a}x^2 {term}\) when \(x = {x}\) and \(y = {y}\)."
    sol = (rf"\(x^2 = {x * x}\), so \({a}x^2 = {a * x * x}\), and \({b}y = {b * y}\). "
           rf"\({a * x * x} {'+' if b > 0 else '-'} {abs(b * y)} = {key}\). Answer: <strong>{letter}</strong>")
    record('alg_subst_sq', a=a, x=x, b=b, y=y)
    return q, sol, "Square x first, then multiply by the number in front.", 2, opts, letter


# ══════════════════════════════════════════════════════════════════════════════
# BIDMAS
# ══════════════════════════════════════════════════════════════════════════════

def _bid_g_power_term():
    """a + b × c² (I)."""
    a, b, c = random.randint(2, 9), random.randint(2, 5), random.randint(2, 5)
    key = a + b * c * c
    wrongs = [((a + b) * c * c, 'bidmas.left_to_right'), (a + (b * c) ** 2, 'mcq.bid_power_first'),
              (a + 2 * b * c, 'bidmas.power_multiplied')]
    opts, letter = _opts(key, wrongs)
    q = rf"Work out \({a} + {b} \times {c}^2\)."
    sol = (rf"Power first: \({c}^2 = {c * c}\). Then multiply: \({b} \times {c * c} = {b * c * c}\). "
           rf"Then add: \({a} + {b * c * c} = {key}\). Answer: <strong>{letter}</strong>")
    record('bid_power_term', a=a, b=b, c=c)
    return q, sol, "Powers first, then multiply, then add.", 2, opts, letter


def _bid_g_sub_div():
    """a − b ÷ c, with the division done first (I)."""
    c, k, t = random.randint(2, 9), random.randint(2, 9), random.randint(1, 5)
    b = c * k
    a = b + c * t
    key = a - k
    wrongs = [(t, 'bidmas.left_to_right'), (a - b, 'mcq.bid_division_skipped'), key + c]
    opts, letter = _opts(key, wrongs)
    q = rf"Work out \({a} - {b} \div {c}\)."
    sol = (rf"Divide first: \({b} \div {c} = {k}\). Then take away: \({a} - {k} = {key}\). Answer: <strong>{letter}</strong>")
    record('bid_sub_div', a=a, b=b, c=c)
    return q, sol, "Divide before you take away.", 2, opts, letter


# ══════════════════════════════════════════════════════════════════════════════
# BEARINGS
# ══════════════════════════════════════════════════════════════════════════════

def _brg3(v):
    return f"{int(v) % 360:03d}°"


def _brg_g_compass():
    """A compass direction such as S 40° E as a three-figure bearing (F)."""
    ns, ew = random.choice([('N', 'E'), ('S', 'E'), ('S', 'W'), ('N', 'W')])
    x = random.choice([15, 20, 25, 30, 35, 40, 50, 55, 60, 65, 70, 75])
    table = {('N', 'E'): x, ('S', 'E'): 180 - x, ('S', 'W'): 180 + x, ('N', 'W'): 360 - x}
    key = table[(ns, ew)]
    wrongs = [] if (ns, ew) == ('N', 'E') else [(x, 'brg.angle_only')]
    wrongs += [(v, 'brg.quadrant') for k, v in table.items() if k != (ns, ew) and v != x]
    opts, letter = _opts(key, wrongs, fmt=_brg3)
    q = rf"Write the direction <strong>{ns} {x}° {ew}</strong> as a three-figure bearing."
    sol = (rf"Start facing {'north' if ns == 'N' else 'south'} and turn {x}° towards the {'east' if ew == 'E' else 'west'}. "
           rf"Measured clockwise from north, that is <strong>{_brg3(key)}</strong>. Answer: <strong>{letter}</strong>")
    record('brg_compass', ns=ns, x=x, ew=ew)
    return q, sol, "Sketch the north line. A bearing is the clockwise turn from north.", 2, opts, letter


def _brg_g_angle_between():
    """The angle between two paths from their bearings (F)."""
    while True:
        b1 = random.randint(1, 30) * 5
        b2 = b1 + random.randint(6, 34) * 5
        if b2 < 360 and b2 - b1 < 180 and b1 + b2 < 360:
            break
    key = b2 - b1
    wrongs = [(b1 + b2, 'brg.added'), (360 - key, 'brg.reflex'), 180 - key]
    opts, letter = _opts(key, wrongs, fmt=lambda v: f"{int(v)}°")
    q = (rf"Two paths leave a gate, one on a bearing of <strong>{_brg3(b1)}</strong> and the other on a bearing of "
         rf"<strong>{_brg3(b2)}</strong>. What is the angle between the two paths?")
    sol = (rf"Both are measured clockwise from the same north line, so the angle between them is "
           rf"\({b2} - {b1} = {key}°\). Answer: <strong>{letter}</strong>")
    record('brg_angle_between', b1=b1, b2=b2)
    return q, sol, "Both bearings start from the same north line. How much further round is one than the other?", 2, opts, letter


# ══════════════════════════════════════════════════════════════════════════════
# GEOMETRY & ANGLES
# ══════════════════════════════════════════════════════════════════════════════

def _geom_g_isosceles():
    """Isosceles triangle: the apex from a base angle, or a base angle from the apex (F, I)."""
    if random.random() < 0.5:
        base = random.choice(range(35, 86, 5))
        key = 180 - 2 * base
        wrongs = [(180 - base, 'ang.isos_one_base'), (2 * base, 'ang.isos_bases_added'), (180 - base) // 2 if base % 2 == 0 else key + 10]
        opts, letter = _opts(key, wrongs, fmt=lambda v: f"{_frac(v)}°")
        q = (rf"An isosceles triangle has a base angle of <strong>{base}°</strong>. The two base angles are equal. "
             rf"Find the angle at the top (the apex).")
        sol = (rf"Both base angles are {base}°: \(180 - 2 \times {base} = {key}°\). Answer: <strong>{letter}</strong>")
        record('ang_isos_apex', base=base)
    else:
        apex = random.choice(range(20, 141, 10))
        key = Fraction(180 - apex, 2)
        wrongs = [(180 - apex, 'mcq.isos_not_halved'), apex, 90 - apex if apex < 90 else Fraction(apex, 2)]
        opts, letter = _opts(key, wrongs, fmt=lambda v: f"{_frac(v) if Fraction(v).denominator == 1 else fmt_dp(float(v), 1)}°")
        q = (rf"The angle at the top of an isosceles triangle is <strong>{apex}°</strong>. Find one of the two equal base angles.")
        sol = (rf"The base angles share what is left: \((180 - {apex}) \div 2 = {_frac(key) if key.denominator == 1 else fmt_dp(float(key), 1)}°\). "
               rf"Answer: <strong>{letter}</strong>")
        record('ang_isos_base', apex=apex)
    return q, sol, "The angles in a triangle add up to 180°, and the two base angles are equal.", 2, opts, letter


# ══════════════════════════════════════════════════════════════════════════════
# MENSURATION
# ══════════════════════════════════════════════════════════════════════════════

def _num(v):
    """An exact value with no trailing zeros: 12, 12.5, 0.035."""
    v = Fraction(v)
    if v.denominator == 1:
        return str(v.numerator)
    s = f"{float(v):.6f}".rstrip('0').rstrip('.')
    return s


def _mens_g_triangle_area():
    """Area of a triangle with a sloping side printed too (F)."""
    b = random.choice([4, 6, 8, 10, 12, 14])
    h = random.randint(3, 11)
    slant = h + random.randint(1, 3)
    key = Fraction(b * h, 2)
    wrongs = [(b * h, 'mens.full_rectangle'), (Fraction(b * slant, 2), 'mcq.mens_slant_height'), (b + h + slant, 'mcq.mens_lengths_added')]
    opts, letter = _opts(key, wrongs, fmt=_num)
    q = (rf"A triangle has a base of <strong>{b} cm</strong>, a perpendicular height of <strong>{h} cm</strong> and a "
         rf"sloping side of <strong>{slant} cm</strong>. Find its area, in cm².")
    sol = (rf"Area \(= \frac{{1}}{{2}} \times \text{{base}} \times \text{{height}} = \frac{{1}}{{2}} \times {b} \times {h} = {_num(key)}\). "
           rf"The sloping side is not needed. Answer: <strong>{letter}</strong>")
    record('mens_tri_area_slant', b=b, h=h, slant=slant)
    return q, sol, "Use the height that meets the base at a right angle.", 2, opts, letter


def _mens_g_front_elevation():
    """Plans and elevations: the squares in the front elevation of a solid made of cubes, from its plan with the height
    of each stack (F, I; P1 gap row of the plan)."""
    from generators.gcse.maths_variety_c import _svg_table
    while True:
        rows = random.choice([2, 3])
        grid = [[random.randint(1, 3) for _ in range(3)] for _ in range(rows)]
        front = sum(max(grid[r][c] for r in range(rows)) for c in range(3))
        side = sum(max(row) for row in grid)
        total = sum(map(sum, grid))
        if len({front, side, total, rows * 3}) == 4:
            break
    names = ['Back', 'Front'] if rows == 2 else ['Back', 'Middle', 'Front']
    svg = _svg_table(['Left', 'Centre', 'Right'], [[n] + [str(v) for v in row] for n, row in zip(names, grid)],
                     title='Plan view', desc='The plan of a solid made of cubes. Each number is the height of that stack.')
    wrongs = [(total, 'mcq.elev_all_cubes'), (side, 'mcq.elev_side_view'), (rows * 3, 'mcq.elev_plan_area')]
    opts, letter = _opts(front, wrongs)
    q = (rf"A solid is made from cubes. The plan view below shows how many cubes are stacked in each place.<br>{svg}<br>"
         rf"How many squares does the <strong>front elevation</strong> of the solid have?")
    tallest = [max(grid[r][c] for r in range(rows)) for c in range(3)]
    sol = (rf"From the front you see each column at its tallest stack: {', '.join(map(str, tallest))}. "
           rf"\({' + '.join(map(str, tallest))} = {front}\) squares. Answer: <strong>{letter}</strong>")
    record('mens_front_elevation', grid=grid)
    return q, sol, "Look along each column from the front. You see the tallest stack in that column.", 2, opts, letter


# ══════════════════════════════════════════════════════════════════════════════
# COMPOUND MEASURES
# ══════════════════════════════════════════════════════════════════════════════

def _cm_g_distance_minutes():
    """Distance from a speed in km/h and a time in minutes (F)."""
    while True:
        s = random.choice([30, 36, 40, 45, 48, 50, 54, 60, 72, 80])
        mins = random.choice([10, 12, 15, 20, 25, 30, 40, 45, 50])
        if (s * mins) % 30 == 0:
            break
    key = Fraction(s * mins, 60)
    wrongs = [(Fraction(s * mins, 100), 'cm.minutes_decimal'), (s * mins, 'cm.minutes_not_converted'), Fraction(s * 60, mins)]
    opts, letter = _opts(key, wrongs, fmt=_num)
    q = rf"A car travels at <strong>{s} km/h</strong> for <strong>{mins} minutes</strong>. How far does it go, in km?"
    sol = (rf"{mins} minutes is \(\frac{{{mins}}}{{60}}\) of an hour, so the distance is "
           rf"\({s} \times \frac{{{mins}}}{{60}} = {_num(key)}\) km. Answer: <strong>{letter}</strong>")
    record('cm_dist_mins', s=s, mins=mins)
    return q, sol, "The speed is per hour, so change the minutes into a fraction of an hour first.", 2, opts, letter


def _cm_g_density_mass():
    """Mass from density and volume (F)."""
    d = random.choice([Fraction(4, 5), Fraction(6, 5), Fraction(5, 2), Fraction(27, 10), Fraction(39, 5), Fraction(89, 10), Fraction(19, 2)])
    v = random.choice([20, 40, 50, 60, 80, 120, 150])
    key = d * v
    wrongs = [(Fraction(v) / d, 'mcq.cm_formula_upside'), (d / v, 'mcq.cm_formula_upside'), d + v]
    fmt = lambda x: _num(x) if Fraction(x).denominator in (1, 2, 4, 5, 10, 20, 25, 50, 100) else fmt_dp(float(x), 2)
    opts, letter = _opts(key, wrongs, fmt=fmt)
    q = (rf"A block has a density of <strong>{_num(d)} g/cm³</strong> and a volume of <strong>{v} cm³</strong>. "
         rf"Find its mass, in grams.")
    sol = rf"Mass \(=\) density \(\times\) volume \(= {_num(d)} \times {v} = {_num(key)}\) g. Answer: <strong>{letter}</strong>"
    record('cm_mass_from_density', density=d, volume=v)
    return q, sol, "Density is mass per cm³. Think about how many cm³ there are.", 2, opts, letter


def _cm_g_kmh_to_ms():
    """A speed in km/h changed to m/s (I)."""
    kmh = random.choice([18, 36, 54, 72, 90, 108, 126, 144])
    key = Fraction(kmh * 1000, 3600)
    wrongs = [(Fraction(kmh * 18, 5), 'cm.speed_direction'), (kmh * 1000, 'cm.speed_one_unit'), (Fraction(kmh, 3600), 'cm.speed_one_unit')]
    opts, letter = _opts(key, wrongs, fmt=_num)
    q = rf"Change <strong>{kmh} km/h</strong> into metres per second."
    sol = (rf"{kmh} km in an hour is \({kmh} \times 1000 = {kmh * 1000}\) m in 3600 seconds: "
           rf"\({kmh * 1000} \div 3600 = {_num(key)}\) m/s. Answer: <strong>{letter}</strong>")
    record('cm_kmh_to_ms', kmh=kmh)
    return q, sol, "Change both units: kilometres into metres, and hours into seconds.", 3, opts, letter


# ══════════════════════════════════════════════════════════════════════════════
# CONSTRUCTIONS & LOCI
# ══════════════════════════════════════════════════════════════════════════════

def _cl_g_map_scale():
    """A real distance from a map with a scale "1 cm represents n km" (F, I)."""
    per = random.choice([2, 4, 5, 10, 20, 25])
    unit = random.choice(['km', 'm'])
    if unit == 'm':
        per *= 10
    cm = random.choice([Fraction(3), Fraction(7, 2), Fraction(9, 2), Fraction(6), Fraction(15, 2), Fraction(8)])
    key = cm * per
    wrongs = [(cm / per, 'ratio.scale_direction'), (cm + per, 'ratio.additive'), key * 10]
    opts, letter = _opts(key, wrongs, fmt=_num)
    q = (rf"On a map, <strong>1 cm represents {per} {unit}</strong>. Two places are <strong>{_num(cm)} cm</strong> apart on the "
         rf"map. How far apart are they in real life, in {unit}?")
    sol = rf"Each cm is {per} {unit}: \({_num(cm)} \times {per} = {_num(key)}\) {unit}. Answer: <strong>{letter}</strong>"
    record('loci_map_real', cm_per=per, unit=unit, map_cm=cm)
    return q, sol, "Every centimetre on the map stands for the same real distance.", 2, opts, letter


_GOAT = {360: "to a post in the middle of a large field", 180: "to a point on a long straight wall, on one side of it",
         90: "to the corner of a square field, inside it", 270: "to the outside corner of a square barn in a field"}


def _cl_g_goat():
    """The area a tethered goat can reach: a fraction of a circle (F)."""
    angle = random.choice(list(_GOAT))
    r = random.randint(3, 12)
    key = angle / 360 * math.pi * r * r
    if angle != 360:
        wrongs = [(math.pi * r * r, 'mens.whole_circle'), (angle / 360 * 2 * math.pi * r, 'mens.arc_formula'), angle / 360 * math.pi * r]
    else:
        wrongs = [(2 * math.pi * r, 'mens.arc_formula'), math.pi * r, math.pi * (2 * r) ** 2]
    opts, letter = _opts(key, wrongs, fmt=_dp1)
    q = (rf"A goat is tied {_GOAT[angle]} by a rope <strong>{r} m</strong> long. "
         rf"What area of grass can it reach, in m², to 1 decimal place?")
    part = {360: 'a whole circle', 180: 'half a circle', 90: 'a quarter of a circle', 270: 'three quarters of a circle'}[angle]
    sol = (rf"It can reach {part} of radius {r} m: \(\frac{{{angle}}}{{360}} \times \pi \times {r}^2 = {_dp1(key)}\). "
           rf"Answer: <strong>{letter}</strong>")
    record('loci_graze', derived=('angle',), angle=angle, radius=r)      # the angle is described in words
    return q, sol, "Sketch where the goat can go. The rope is the radius, and walls block part of the circle.", 3, opts, letter


def _cl_g_points_within():
    """Which point is less than r from A (F)."""
    ax, ay = random.randint(-2, 4), random.randint(-2, 4)
    r, (ex, ey) = random.choice([(5, (3, 4)), (5, (4, 3)), (10, (6, 8)), (10, (8, 6)), (13, (5, 12))])
    sx, sy = random.choice([-1, 1]), random.choice([-1, 1])
    edge = (ax + sx * ex, ay + sy * ey)                                      # exactly r away
    s = r - 1
    corner = (ax + random.choice([-1, 1]) * s, ay + random.choice([-1, 1]) * s)   # within r across and up, too far
    while True:
        dx, dy = random.randint(-(r - 2), r - 2), random.randint(-(r - 2), r - 2)
        if dx and dy and dx * dx + dy * dy < (r - 1) ** 2 and (abs(dx), abs(dy)) != (ex, ey):
            break
    near = (ax + dx, ay + dy)
    far = (ax + sx * (r + 2), ay)
    pts = [near, edge, corner, far]
    correct = _col(*near)
    opts, letter = _sopts(correct, [(_col(*edge), 'mcq.loci_on_edge'), (_col(*corner), 'mcq.loci_square'), _col(*far)])
    q = rf"Which of these points is <strong>less than {r} units</strong> from the point \(A({ax}, {ay})\)?"
    sol = (rf"Use Pythagoras for each point. \({_col(*near)}\) is \(\sqrt{{{bracket_neg(dx)}^2 + {bracket_neg(dy)}^2}} = \sqrt{{{dx * dx + dy * dy}}}\) away, "
           rf"which is less than {r}. Answer: <strong>{letter}</strong>")
    record('loci_within_options', derived=('pts',), ax=ax, ay=ay, r=r, pts=[list(p) for p in pts])   # the offered points
    return q, sol, "The points less than that distance away are inside a circle centred on A.", 3, opts, letter


# ══════════════════════════════════════════════════════════════════════════════
# CIRCLE THEOREMS
# ══════════════════════════════════════════════════════════════════════════════

def _ct_g_centre_isosceles():
    """Angle at the circumference, then the isosceles triangle at the centre (D)."""
    acb = random.choice(range(20, 86, 4))
    key = 90 - acb
    wrongs = [(2 * acb, 'mcq.circ_stopped_at_centre'), (180 - 2 * acb, 'mcq.circ_isos_not_halved'), acb]
    opts, letter = _opts(key, wrongs, fmt=lambda v: f"{int(v)}°")
    q = (rf"A, B and C lie on a circle with centre O. C is on the major arc and angle ACB = <strong>{acb}°</strong>. "
         rf"Find angle OAB.")
    sol = (rf"The angle at the centre is double: AOB = {2 * acb}°. OA = OB (radii), so triangle AOB is isosceles: "
           rf"\(OAB = (180 - {2 * acb}) \div 2 = {key}°\). Answer: <strong>{letter}</strong>")
    record('circ_centre_isos', acb=acb)
    return q, sol, "Find the angle at the centre first. Then look for two radii.", 3, opts, letter


def _ct_g_tangent_oab():
    """Two tangents from a point: the angle between a radius and the chord (D)."""
    p = random.choice(range(30, 141, 10))
    key = Fraction(p, 2)
    wrongs = [(Fraction(180 - p, 2), 'mcq.circ_tangent_angle_only'), (180 - p, 'mcq.circ_centre_for_oab'), 90 - Fraction(p, 2) + 10]
    opts, letter = _opts(key, wrongs, fmt=lambda v: f"{_frac(v)}°")
    q = (rf"PA and PB are tangents from P to a circle with centre O, touching it at A and B. Angle APB = "
         rf"<strong>{p}°</strong>. Find angle OAB.")
    sol = (rf"PA = PB, so triangle PAB is isosceles: \(PAB = (180 - {p}) \div 2 = {_frac(Fraction(180 - p, 2))}°\). "
           rf"The radius OA meets the tangent at 90°, so \(OAB = 90 - {_frac(Fraction(180 - p, 2))} = {_frac(key)}°\). "
           rf"Answer: <strong>{letter}</strong>")
    record('circ_tangent_oab', p=p)
    return q, sol, "Two tangents from one point are equal. A tangent meets the radius at a right angle.", 4, opts, letter


def _ct_g_reflex_centre():
    """The reflex angle at the centre from an angle at the circumference (D)."""
    arc = random.choice(range(25, 86, 5))
    key = 360 - 2 * arc
    wrongs = [(2 * arc, 'circ.reflex_missed'), (360 - arc, 'mcq.circ_not_doubled'), 180 - arc]
    opts, letter = _opts(key, wrongs, fmt=lambda v: f"{int(v)}°")
    q = (rf"A, B and C lie on a circle with centre O. C is on the major arc and angle ACB = <strong>{arc}°</strong>. "
         rf"Find the reflex angle AOB.")
    sol = (rf"The angle at the centre is double: AOB = {2 * arc}°. The reflex angle is \(360 - {2 * arc} = {key}°\). "
           rf"Answer: <strong>{letter}</strong>")
    record('circ_reflex', arc=arc)
    return q, sol, "Double the angle at the circumference, then use the angles round a point.", 3, opts, letter


# ══════════════════════════════════════════════════════════════════════════════
# SIMILARITY & CONGRUENCE
# ══════════════════════════════════════════════════════════════════════════════

def _sc_g_missing_side():
    """A missing side of similar triangles from two matching sides (F, I)."""
    while True:
        small = random.randint(2, 8)
        k = random.choice([Fraction(3, 2), Fraction(2), Fraction(5, 2), Fraction(3)])
        big = small * k
        other = random.randint(3, 9)
        if big.denominator == 1 and (other * k).denominator in (1, 2) and other != small:
            break
    key = other * k
    wrongs = [(Fraction(other) / k, 'sim.direction'), (other + big - small, 'ratio.additive'), big * other / 2]
    opts, letter = _opts(key, wrongs, fmt=_num)
    q = (rf"Triangles ABC and PQR are similar. AB = <strong>{small} cm</strong> matches PQ = <strong>{_num(big)} cm</strong>, "
         rf"and BC = <strong>{other} cm</strong>. Find QR, in cm.")
    sol = (rf"Scale factor \(= {_num(big)} \div {small} = {_num(k)}\). \(QR = {other} \times {_num(k)} = {_num(key)}\). "
           rf"Answer: <strong>{letter}</strong>")
    record('sim_missing_side', small=small, big=big, other=other)
    return q, sol, "Find the scale factor from the pair of matching sides, then multiply.", 3, opts, letter


def _sc_g_model():
    """A real length from a scale model, in metres (F)."""
    scale = random.choice([10, 20, 25, 40, 50, 100])
    model = random.choice([6, 8, 12, 15, 18, 24, 30, 36])
    key = Fraction(model * scale, 100)
    wrongs = [(model * scale, 'unit.not_converted'), (Fraction(model, scale), 'sim.direction'), (model + scale, 'ratio.additive')]
    opts, letter = _opts(key, wrongs, fmt=_num)
    q = (rf"A model is made to a scale of <strong>1 : {scale}</strong>. The model is <strong>{model} cm</strong> long. "
         rf"How long is the real object, in metres?")
    sol = (rf"Real length \(= {model} \times {scale} = {model * scale}\) cm \(= {_num(key)}\) m. Answer: <strong>{letter}</strong>")
    record('sim_model_length', scale=scale, model_cm=model)
    return q, sol, "Every length on the real object is the scale number times the model length.", 2, opts, letter


# ══════════════════════════════════════════════════════════════════════════════
# SURDS
# ══════════════════════════════════════════════════════════════════════════════

def _surd_g_square():
    """(k√r)² (F)."""
    k, r = random.randint(2, 6), random.choice([2, 3, 5, 6, 7, 10])
    key = k * k * r
    wrongs = [(k * r, 'surd.square_coefficient_missed'), (2 * k * r, 'bidmas.power_multiplied'), (k * k * r * r, 'mcq.surd_square_of_root')]
    opts, letter = _opts(key, wrongs)
    q = rf"Work out \(({k}\sqrt{{{r}}})^2\)."
    sol = (rf"\(({k}\sqrt{{{r}}})^2 = {k}^2 \times (\sqrt{{{r}}})^2 = {k * k} \times {r} = {key}\). Answer: <strong>{letter}</strong>")
    record('surds_square', k=k, r=r)
    return q, sol, "Square the number in front and square the root. A square root squared gives the number inside.", 2, opts, letter


# ══════════════════════════════════════════════════════════════════════════════
# TRANSFORMATIONS
# ══════════════════════════════════════════════════════════════════════════════

def _rot(x, y, quarters):
    for _ in range(quarters % 4):
        x, y = y, -x
    return x, y


def _trans_g_rotate():
    """A point rotated about the origin (F, I)."""
    while True:
        x, y = _nz(-5, 6), _nz(-5, 6)
        if abs(x) != abs(y):
            break
    turn = random.choice(['90 clockwise', '90 anticlockwise', '180'])
    q_ = {'90 clockwise': 1, '180': 2, '90 anticlockwise': 3}[turn]
    key = _rot(x, y, q_)
    if turn == '180':
        wrongs = [(_col(-x, y), 'mcq.trans_one_sign'), (_col(x, -y), 'mcq.trans_one_sign'), _col(y, x)]
    else:
        wrongs = [(_col(*_rot(x, y, 4 - q_)), 'mcq.trans_turn_direction'), (_col(y, x), 'mcq.trans_swapped_only'), _col(-x, -y)]
    correct = _col(*key)
    opts, letter = _sopts(correct, wrongs)
    words = {'90 clockwise': '90° clockwise', '90 anticlockwise': '90° anticlockwise', '180': '180°'}[turn]
    q = rf"The point \(P({x}, {y})\) is rotated <strong>{words}</strong> about the origin. Where is its image?"
    sol = (rf"Turn the line from the origin to P {words}: the image is <strong>{correct}</strong>. "
           rf"Answer: <strong>{letter}</strong>")
    record('trans_rotate_point', px=x, py=y, turn=turn)
    return q, sol, "Use tracing paper, or turn the axes: draw the line from the origin to the point and turn it.", 3, opts, letter


def _trans_g_enlarge():
    """A point enlarged from a centre (F)."""
    while True:
        cx, cy = random.randint(-2, 3), random.randint(-2, 3)
        px, py = random.randint(-1, 5), random.randint(-1, 5)
        k = random.randint(2, 3)
        if (cx, cy) != (0, 0) and (px, py) != (cx, cy) and px != cx and py != cy:
            break
    key = (cx + k * (px - cx), cy + k * (py - cy))
    wrongs = [(_col(k * px, k * py), 'mcq.trans_centre_ignored'), (_col(px + k * (px - cx), py + k * (py - cy)), 'mcq.trans_from_point'),
              _col(px + k, py + k)]
    correct = _col(*key)
    opts, letter = _sopts(correct, wrongs)
    q = (rf"The point \(P({px}, {py})\) is enlarged by scale factor <strong>{k}</strong> with centre \(({cx}, {cy})\). "
         rf"Where is its image?")
    sol = (rf"From the centre to P is \({_pm(px - cx, py - cy)}\). Multiply by {k}: \({_pm(k * (px - cx), k * (py - cy))}\). "
           rf"Add it to the centre: <strong>{correct}</strong>. Answer: <strong>{letter}</strong>")
    record('trans_enlarge_point', px=px, py=py, k=k, cx=cx, cy=cy)
    return q, sol, "Measure from the centre of enlargement to the point, then multiply that distance.", 3, opts, letter


# ══════════════════════════════════════════════════════════════════════════════
# DECIMALS AND SEQUENCES (one more foundational kind each)
# ══════════════════════════════════════════════════════════════════════════════

def _dec_g_whole_minus():
    """A decimal taken away from a whole number (F)."""
    w = random.choice([5, 8, 10, 12, 20])
    whole, hund = random.randint(1, w - 2), random.randint(11, 89)
    if hund % 10 == 0:
        hund += 1
    d = Fraction(whole) + Fraction(hund, 100)
    key = w - d
    wrongs = [((w - whole) + Fraction(hund, 100), 'dec.whole_minus_decimal'), key + 1, key - Fraction(1, 10)]
    opts, letter = _opts(key, wrongs, fmt=lambda v: fmt_dp(float(v), 2))
    q = rf"Work out <strong>{w} − {fmt_dp(float(d), 2)}</strong>."
    sol = (rf"Write {w} as {w}.00 and line up the decimal points: \({w}.00 - {fmt_dp(float(d), 2)} = {fmt_dp(float(key), 2)}\). "
           rf"Answer: <strong>{letter}</strong>")
    record('dec_whole_minus', w=w, d=d)
    return q, sol, "Write the whole number with a decimal point and zeros, then subtract column by column.", 2, opts, letter


def _seq_g_position():
    """Which term of a linear sequence has a given value (F)."""
    a, b, n = random.randint(2, 7), random.randint(1, 9), random.randint(6, 25)
    term = a * n + b
    wrongs = [(a * term + b, 'mcq.seq_term_for_position'), (term - b, 'mcq.seq_not_divided')]
    if (term + b) % a == 0:
        wrongs.append(((term + b) // a, 'alg.lin_sign_moved'))
    wrongs += [n + 1, n - 1]
    opts, letter = _opts(n, wrongs)
    q = rf"The \(n\)th term of a sequence is \({a}n + {b}\). Which term is equal to <strong>{term}</strong>?"
    sol = (rf"Solve \({a}n + {b} = {term}\): \({a}n = {term - b}\), so \(n = {n}\). It is term {n}. "
           rf"Answer: <strong>{letter}</strong>")
    record('seq_position', a=a, b=b, term=term)
    return q, sol, "This time the term is known. Set the nth term equal to it and solve for n.", 2, opts, letter


# ══════════════════════════════════════════════════════════════════════════════
# DIRECT TOPICS (placed in the topic's own band lists, not in maths_bank_procedural_mcq)
# ══════════════════════════════════════════════════════════════════════════════

def _lin_tex(m, c):
    """m x + c as written: 2x + 3, x - 4, -x + 1, 3x."""
    body = _term(m, 'x')
    return body if c == 0 else f"{body} {'+' if c > 0 else '-'} {abs(c)}"


def fn_mcq_solve_composite():
    """Solve fg(x) = k for linear f and g (functions, D)."""
    while True:
        a, b = random.randint(2, 4), random.choice([-5, -3, -1, 1, 2, 4, 6])
        c, d = random.randint(1, 3), random.choice([-4, -2, 1, 3, 5])
        x = random.randint(-3, 8)
        k = a * (c * x + d) + b
        gf = Fraction(Fraction(k - d, c) - b, a)               # g(f(x)) = k solved instead
        inner = Fraction(k - b, a)                             # f(x) = k solved, g left out
        if x and gf != x and inner != x:
            break
    wrongs = [(gf, 'fn.composite_order'), (inner, 'mcq.fn_inner_missed'), x + 2]
    opts, letter = _opts(x, wrongs, fmt=_frac)
    q = rf"\(f(x) = {_lin_tex(a, b)}\) and \(g(x) = {_lin_tex(c, d)}\). Solve \(fg(x) = {k}\)."
    sol = (rf"\(fg(x) = f(g(x)) = {a}({_lin_tex(c, d)}) {'+' if b > 0 else '-'} {abs(b)} = {_lin_tex(a * c, a * d + b)}\). "
           rf"Solve \({_lin_tex(a * c, a * d + b)} = {k}\): \(x = {x}\). Answer: <strong>{letter}</strong>")
    record('fn_solve_fg', a=a, b=b, c=c, d=d, k=k)
    return q, sol, "fg(x) means g first, then f. Write fg(x) as one expression, then solve.", 4, opts, letter


def _line_eq(m, c):
    return rf"\(y = {_lin_tex(m, c)}\)"


def gsim_mcq_point_on_both():
    """Which point lies on both lines: the solution of the pair (graphical simultaneous equations, F)."""
    while True:
        ix, iy = random.randint(-2, 5), random.randint(-2, 7)
        m1, m2 = random.sample([-2, -1, 1, 2, 3], 2)
        c1, c2 = iy - m1 * ix, iy - m2 * ix
        if c1 and c2 and ix and iy:
            break
    on1 = (ix + 1, iy + m1)                                   # on the first line only
    on2 = (ix - 1, iy - m2)                                   # on the second line only
    off = (iy, ix) if (iy, ix) != (ix, iy) else (ix + 2, iy)
    pts = [(ix, iy), on1, on2, off]
    correct = _col(ix, iy)
    tagged = [(_col(*on1), 'mcq.sim_point_one_graph'), (_col(*on2), 'mcq.sim_point_one_graph'), _col(*off)]
    opts, letter = _sopts(correct, tagged)
    q = rf"Which point lies on both {_line_eq(m1, c1)} and {_line_eq(m2, c2)}?"
    sol = (rf"Substitute \(x = {ix}\): both lines give \(y = {iy}\), so <strong>{correct}</strong> is on both. "
           rf"Answer: <strong>{letter}</strong>")
    record('gsim_point_both_options', derived=('pts',), m1=m1, c1=c1, m2=m2, c2=c2, pts=[list(p) for p in pts])
    return q, sol, "Put the x-coordinate into each equation. The point must fit both.", 2, opts, letter


def gsim_mcq_cross_horizontal():
    """Where a sloping line crosses a horizontal line y = k (graphical simultaneous equations, F)."""
    while True:
        m = random.choice([2, 3, 4, -2])
        c = random.choice([-5, -3, -1, 1, 2, 4])
        x = random.randint(1, 6)
        k = m * x + c
        if k and k != x:
            break
    wrongs = [(k, 'mcq.gsim_y_for_x')]
    if (k + c) % m == 0 and (k + c) // m != x:
        wrongs.append(((k + c) // m, 'alg.sign_moved'))
    wrongs += [x + 1, x - 1]
    opts, letter = _opts(x, wrongs)
    q = rf"The lines {_line_eq(m, c)} and \(y = {k}\) cross at one point. What is its \(x\)-coordinate?"
    sol = (rf"At the crossing both give the same \(y\): \({_lin_tex(m, c)} = {k}\), so \({_term(m, 'x')} = {k - c}\) and "
           rf"\(x = {x}\). Answer: <strong>{letter}</strong>")
    record('gsim_cross_horizontal', m=m, c=c, k=k)
    return q, sol, "At the crossing point the two y values are equal. Set them equal and solve for x.", 2, opts, letter


def _quad_zero(p, q):
    """x² + p x + q = 0 as written."""
    out = "x^2"
    if p:
        out += f" {'+' if p > 0 else '-'} {'' if abs(p) == 1 else abs(p)}x"
    if q:
        out += f" {'+' if q > 0 else '-'} {abs(q)}"
    return rf"\({out} = 0\)"


def qsim_mcq_rearrange():
    """Substitute a line into y = x² + c and rearrange to a quadratic equal to zero (quadratic simultaneous, F)."""
    while True:
        c, m, k = random.randint(-4, 5), random.choice([-3, -2, -1, 1, 2, 3, 4]), random.randint(-5, 6)
        if c != k and c and k and abs(c - k) != abs(c + k):
            break
    correct = _quad_zero(-m, c - k)
    tagged = [(_quad_zero(m, c - k), 'alg.sign_moved'), (_quad_zero(-m, c + k), 'alg.sign_moved'), _quad_zero(-m, k - c)]
    opts, letter = _sopts(correct, tagged)
    curve = "x^2" + (f" {'+' if c > 0 else '-'} {abs(c)}" if c else "")
    q = (rf"The line \(y = {_lin_tex(m, k)}\) meets the curve \(y = {curve}\). Substituting for \(y\) gives "
         rf"\({curve} = {_lin_tex(m, k)}\). Which equation is this rearranged to equal zero?")
    sol = (rf"Take \({_lin_tex(m, k)}\) from both sides, changing the sign of each term that moves: "
           rf"<strong>{correct}</strong>. Answer: <strong>{letter}</strong>")
    record('qsim_rearrange_options', c=c, m=m, k=k)
    return q, sol, "Move every term to the left-hand side. A term changes sign when it crosses the equals sign.", 2, opts, letter


DIRECT = {
    'functions': [fn_mcq_solve_composite],
    'graphical_simultaneous_equations': [gsim_mcq_point_on_both, gsim_mcq_cross_horizontal],
    'quadratic_simultaneous_equations': [qsim_mcq_rearrange],
}


# ══════════════════════════════════════════════════════════════════════════════
# REGISTRY
# ══════════════════════════════════════════════════════════════════════════════

NEW = {
    'trigonometry': [_trig_g_find_angle, _trig_g_side_sin_cos, _trig_g_hyp, _trig_g_elevation, _trig_g_exact_calc],
    'pythagoras': [_py_g_coord_distance, _py_g_ladder, _py_g_right_set, _py_g_isosceles_height],
    'vectors': [_vec_g_subtract, _vec_g_points, _vec_g_translate, _vec_g_combo],
    'simultaneous_equations': [_sim_g_add_to_eliminate, _sim_g_costs, _sim_g_sum_difference, _sim_g_multiply_one],
    'equations_inequalities': [_eq_g_divide_two_step, _eq_g_bracket_both, _eq_g_think_number, _eq_g_inequality],
    'algebra': [_alg_g_collect, _alg_g_substitute],
    'bidmas': [_bid_g_power_term, _bid_g_sub_div],
    'bearings': [_brg_g_compass, _brg_g_angle_between],
    'geometry_angles': [_geom_g_isosceles],
    'mensuration': [_mens_g_triangle_area, _mens_g_front_elevation],
    'compound_measures': [_cm_g_distance_minutes, _cm_g_density_mass, _cm_g_kmh_to_ms],
    'constructions_loci': [_cl_g_map_scale, _cl_g_goat, _cl_g_points_within],
    'circle_theorems': [_ct_g_centre_isosceles, _ct_g_tangent_oab, _ct_g_reflex_centre],
    'similarity_congruence': [_sc_g_missing_side, _sc_g_model],
    'surds': [_surd_g_square],
    'transformations': [_trans_g_rotate, _trans_g_enlarge],
    'decimals': [_dec_g_whole_minus],
    'sequences': [_seq_g_position],
}
FOUNDATIONAL = {
    'trigonometry': [_trig_g_find_angle, _trig_g_side_sin_cos, _trig_g_hyp],
    'pythagoras': [_py_g_coord_distance, _py_g_ladder, _py_g_right_set],
    'vectors': [_vec_g_subtract, _vec_g_points, _vec_g_translate],
    'simultaneous_equations': [_sim_g_add_to_eliminate, _sim_g_costs, _sim_g_sum_difference],
    'equations_inequalities': [_eq_g_divide_two_step, _eq_g_think_number, _eq_g_inequality],
    'algebra': [_alg_g_collect, _alg_g_substitute],
    'bearings': [_brg_g_compass, _brg_g_angle_between],
    'geometry_angles': [_geom_g_isosceles],
    'mensuration': [_mens_g_triangle_area, _mens_g_front_elevation],
    'compound_measures': [_cm_g_distance_minutes, _cm_g_density_mass],
    'constructions_loci': [_cl_g_map_scale, _cl_g_goat, _cl_g_points_within],
    'similarity_congruence': [_sc_g_missing_side, _sc_g_model],
    'surds': [_surd_g_square],
    'transformations': [_trans_g_rotate, _trans_g_enlarge],
    'decimals': [_dec_g_whole_minus],
    'sequences': [_seq_g_position],
}
INTERMEDIATE = {
    'trigonometry': [_trig_g_find_angle, _trig_g_elevation, _trig_g_exact_calc],
    'pythagoras': [_py_g_isosceles_height],
    'vectors': [_vec_g_subtract, _vec_g_combo],
    'simultaneous_equations': [_sim_g_costs, _sim_g_multiply_one],
    'equations_inequalities': [_eq_g_divide_two_step, _eq_g_bracket_both],
    'bidmas': [_bid_g_power_term, _bid_g_sub_div],
    'geometry_angles': [_geom_g_isosceles],
    'mensuration': [_mens_g_front_elevation],
    'compound_measures': [_cm_g_kmh_to_ms],
    'constructions_loci': [_cl_g_map_scale, _cl_g_goat, _cl_g_points_within],     # the band's other kinds are definitions
    'similarity_congruence': [_sc_g_missing_side],
    'transformations': [_trans_g_rotate],
}
# Generators that already existed and now also serve a lower band (by name, in maths_bank_procedural_mcq).
PLACED = {
    'foundational': {'surds': ['_surd_proc_simplify']},
}

ALL = [(slug, fn) for slug, fns in NEW.items() for fn in fns] + [(slug, fn) for slug, fns in DIRECT.items() for fn in fns]


def phase4_direct():
    """(slug, label, function) for every Phase 4 kind written in a direct topic's own module, with no notes of their own
    unless stated (the notes smoke counts their distractors in the Phase 4 share)."""
    from generators.gcse import algebraic_fractions as af, algebraic_proof as ap, changing_the_subject as cts
    from generators.gcse import functions as fn, maths_num_stats_prob_rat as nsp
    out = [('changing_the_subject', f.__name__, f) for f in (cts._cts_mcq_perimeter, cts._cts_mcq_over_number, cts._cts_mcq_bracket,
                                                            cts._cts_mcq_both_sides, cts._cts_mcq_fraction_both)]
    out += [('algebraic_fractions', f.__name__, f) for f in (af._af_mcq_quadratic_over_square, af._af_mcq_solve_cross)]
    out += [('functions', fn._fn_mcq_ff.__name__, fn._fn_mcq_ff), ('algebraic_proof', ap._ap_mcq_sum_two_evens.__name__, ap._ap_mcq_sum_two_evens)]
    out += [('number', f'number_mcq_{k}', lambda k=k: nsp.number_mcq(k)) for k in range(19, 24)]
    out += [('ratio_proportion', f'ratio_mcq_{k}', lambda k=k: nsp.ratio_proportion_mcq(k)) for k in range(13, 16)]
    out += [('probability', 'probability_mcq_8', lambda: nsp.probability_mcq(8)),               # the P1 gap rows
            ('statistics', 'statistics_mcq_13', lambda: nsp.statistics_mcq(13, 'foundational'))]
    return out


def register(procedural, foundational, intermediate):
    """Add the Phase 4 generators to the topic lists of ``maths_bank_procedural_mcq`` (appended: the existing
    generators keep their places)."""
    for slug, fns in NEW.items():
        procedural.setdefault(slug, []).extend(fns)
    for table, extra in ((foundational, FOUNDATIONAL), (intermediate, INTERMEDIATE)):
        for slug, fns in extra.items():
            table.setdefault(slug, []).extend(fns)
    for band, table in (('foundational', foundational), ('intermediate', intermediate)):
        for slug, names in PLACED.get(band, {}).items():
            by_name = {fn.__name__: fn for fn in procedural.get(slug, [])}
            table.setdefault(slug, []).extend(by_name[n] for n in names)
