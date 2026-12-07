"""European School maths S6 3P, functions and calculus: the kinds of Phase 5 (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md).

3p_functions_from_graphs (K506-K513), 3p_quadratic_functions (K514-K521), 3p_linear_inverse_exponential (K522-K528),
3p_rate_of_change (K529-K537), 3p_derivative (K538-K543), 3p_derivative_applications (K544-K552) and
3p_periodic_models (K553-K560). Where a 3P line asks for the same calculation as an S6 5P one, the 3P kind serves the
5P generator; the others record the numbers their question shows with ``record('m67_s63_...')`` for
``scripts/gcse_verify/solvers_eursc67_s6_3p_analysis.py``. Drawn functions are polylines through grid points, so every
value, zero and turning point can be read exactly.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as F

import sympy as sp

from generators.eursc import maths67_kinds_s6_5p_calculus as C6
from generators.eursc import maths67_kinds_s6_5p_functions as FN6
from generators.eursc import maths67_kinds_s6_3p_stats as S63
from generators.eursc.maths67_kinds import mcq_kind, practice_kind
from generators.eursc.maths67_kinds_s6_tools import graph_svg, panels_svg, sample
from generators.eursc.maths67_kinds_s7_3p_analysis import _num_key, _num_tex
from generators.eursc.maths67_kinds_s7_5p_analysis import _fixed_options, _slips
from generators.eursc.maths67_kinds_tools import (
    D_, F_, I_, NONUNIT, X, exact_note, frac_key, frac_tex, ivl, ivl_tex, key, rounded_key, set_key, set_tex, sig3,
)
from generators.eursc.maths_kinds_common import practice, table_html
from generators.shared.verify_hook import record

tex = C6.tex


def _dec(v):
    return _num_tex(F(v))


def _small(*pairs):
    return tuple(n for n, v in pairs if v in (0, 1, -1))


def _num(v, hint, marks, slips, q, s):
    v = F(v)
    return practice(q, s, hint, marks, _num_key(v), atype='number' if v.denominator == 1 else 'fraction',
                    answer_slips=_slips(*[(_num_key(F(sl)), n) for sl, n in slips if sl is not None and F(sl) != v]))


def _gdc(v, hint, marks, slips, q, s, fmt='e.g. 2.37'):
    k = rounded_key(sig3(v))
    return practice(q, s, hint, marks, k, atype='rounded', fmt=fmt,
                    answer_slips=_slips(*[(rounded_key(sig3(sl)), n) for sl, n in slips
                                          if sl is not None and rounded_key(sig3(sl)) != k]))


def _shuffled(items):
    items = list(items)
    random.shuffle(items)
    return items


# =====================================================================================================================
# 3p_functions_from_graphs: functions drawn as polylines through grid points
# =====================================================================================================================

def _poly_value(pts, x):
    x = F(x)
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if x1 <= x <= x2:
            return F(y1) + (F(y2) - y1) * (x - x1) / (x2 - x1)
    raise ValueError('outside the domain')


def _polyline(tier, zeros=False):
    """Grid points (x, y) of a drawn function on [x0, xn]: whole numbers, no flat piece, turns at some points; with
    ``zeros`` the sign changes only at points where y = 0."""
    while True:
        n = random.choice((5, 6))
        xs = sorted(random.sample(range(-5, 6), n))
        ys = [random.randint(-4, 5) for _ in xs]
        if any(a == b for a, b in zip(ys, ys[1:])):
            continue
        if zeros:
            if any(a * b < 0 for a, b in zip(ys, ys[1:])) or not any(y > 0 for y in ys) or not any(y < 0 for y in ys):
                continue
            if any(b == 0 and a * c >= 0 for a, b, c in zip(ys, ys[1:], ys[2:])):     # a zero only where f changes sign
                continue
        turns = sum(1 for a, b, c in zip(ys, ys[1:], ys[2:]) if (b - a) * (c - b) < 0)
        if turns >= 1 and xs[-1] - xs[0] >= 6:
            return list(zip(xs, ys))


def _pts_key(pts):
    return ','.join(f'{x}:{y}' for x, y in pts)


def _poly_svg(pts, aria='The graph of y = f(x)', dashed=()):
    lo = min(min(y for _, y in pts) - 1, -1)
    hi = max(max(y for _, y in pts) + 1, 1)
    dots = [(pts[0][0], pts[0][1], True), (pts[-1][0], pts[-1][1], True)]
    return graph_svg([pts], -6, 6, lo, hi, dots=dots, dashed=dashed, aria=aria)


def _runs(pts, up):
    """The x-intervals where the polyline goes up (or down), adjacent pieces joined: [(a, b), ...]."""
    out = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if (y2 > y1) == up:
            if out and out[-1][1] == x1:
                out[-1] = (out[-1][0], x2)
            else:
                out.append((x1, x2))
    return out


@practice_kind('K506')
def fg6_read_value(tier):
    pts = _polyline(tier)
    if tier == F_:
        x0, y0 = random.choice(pts[1:-1])
        q = f"The graph of \\(y = f(x)\\) is drawn. Find \\(f({x0})\\).{_poly_svg(pts)}"
        s = rf"Go up (or down) from \(x = {x0}\) to the graph and read the height: \(f({x0}) = {y0}\)."
        record('m67_s63_read_value', ask='value', at=x0, pts=_pts_key(pts))
        return _num(y0, 'f(a) is the height of the graph above x = a.', 1, [(x0 if x0 != y0 else None,
                                                                             'k67.read_value_axes')], q, s)
    while True:
        pts = _polyline(tier)
        k = random.choice([y for _, y in pts[1:-1]])
        sols = [x for x, y in pts if y == k]
        crossings = sum(1 for (x1, y1), (x2, y2) in zip(pts, pts[1:]) if min(y1, y2) < k < max(y1, y2))
        if len(sols) == 1 and crossings == 0 and pts[0][1] != k and pts[-1][1] != k:
            break
    x0 = sols[0]
    q = f"The graph of \\(y = f(x)\\) is drawn. Find the \\(x\\) with \\(f(x) = {k}\\).{_poly_svg(pts)}"
    s = rf"Go across from \(y = {k}\) to the graph, then down to the \(x\)-axis: \(x = {x0}\)."
    record('m67_s63_read_value', ask='solve', k=k, pts=_pts_key(pts))
    return _num(x0, 'f(x) = k: find the point of the graph at height k and read its x.', 1,
                [(_poly_value(pts, k) if pts[0][0] <= k <= pts[-1][0] else None, 'k67.read_value_axes')], q, s)


@practice_kind('K507')
def fg6_domain_range(tier):
    return FN6.fd6_domain_graph(tier)


def _union_key(parts, closed=True):
    return ' U '.join(ivl(a, b, closed, closed) for a, b in parts)


def _union_tex(parts, closed=True):
    return r'\cup '.join(ivl_tex(a, b, closed, closed) for a, b in parts)


@practice_kind('K508')
def fg6_monotone(tier):
    while True:
        pts = _polyline(tier)
        want = random.choice(('increases', 'decreases'))
        parts = _runs(pts, want == 'increases')
        other = _runs(pts, want != 'increases')
        if (tier == F_) == (len(parts) == 1) or (tier == D_ and len(parts) >= 2):
            break
    q = (f"The graph of \\(y = f(x)\\) is drawn for \\({pts[0][0]}\\leq x\\leq {pts[-1][0]}\\). Where does \\(f\\) "
         f"{want[:-1]}? Write an interval, or intervals joined by U.{_poly_svg(pts)}")
    s = (rf"Follow the graph from left to right: it {'goes up' if want == 'increases' else 'goes down'} on "
         rf"\({_union_tex(parts)}\). The ends of the pieces are the turning points (and the ends of the graph).")
    record('m67_s63_monotone', want=want, pts=_pts_key(pts))
    return practice(q, s, 'Read the x-values where the graph turns: increasing pieces go up from left to right.', 2,
                    _union_key(parts), atype='interval', fmt='e.g. [−3, 1] U [4, 6]',
                    answer_slips=_slips((_union_key(other), 'k67.graph_up_down_swapped')))


def _sign_set(pts, positive):
    """{x : f(x) > 0} (or < 0) for a polyline whose sign changes only at grid points with y = 0, as intervals with
    their open or closed ends."""
    parts = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        good = (y1 > 0 or y2 > 0) if positive else (y1 < 0 or y2 < 0)
        if good:
            if parts and parts[-1][1] == x1 and _poly_value(pts, x1) != 0:
                parts[-1] = (parts[-1][0], x2)
            else:
                parts.append((x1, x2))
    out = []
    for a, b in parts:
        lc = _poly_value(pts, a) != 0
        rc = _poly_value(pts, b) != 0
        out.append((a, b, lc, rc))
    return out


def _sign_key(parts):
    return ' U '.join(ivl(a, b, lc, rc) for a, b, lc, rc in parts)


def _sign_tex(parts):
    return r'\cup '.join(ivl_tex(a, b, lc, rc) for a, b, lc, rc in parts)


@practice_kind('K509')
def fg6_sign(tier):
    while True:
        pts = _polyline(tier, zeros=True)
        if all(y != 0 for y in (pts[0][1], pts[-1][1])):
            break
    if tier == D_:
        return _positive_and_increasing()
    want = random.choice(('positive', 'negative'))
    parts = _sign_set(pts, want == 'positive')
    other = _sign_set(pts, want != 'positive')
    if tier == I_:
        # intermediate: f(x) ≥ 0 or f(x) ≤ 0, the zeros included (closed brackets at the zeros)
        rel = r'\geq' if want == 'positive' else r'\leq'
        closed = ' U '.join(ivl(a, b, True, True) for a, b, _, _ in parts)
        closed_tex = r'\cup '.join(ivl_tex(a, b, True, True) for a, b, _, _ in parts)
        q = (f"The graph of \\(y = f(x)\\) is drawn for \\({pts[0][0]}\\leq x\\leq {pts[-1][0]}\\). Solve "
             f"\\(f(x) {rel} 0\\) (where \\(f(x)\\) is {want} or zero). Write an interval, or intervals joined by U."
             f"{_poly_svg(pts)}")
        s = (rf"\(f(x) {rel} 0\) where the graph is {'above' if want == 'positive' else 'below'} the \(x\)-axis or on "
             rf"it: \({closed_tex}\). The zeros count here (closed brackets).")
        record('m67_s63_sign', want_word=want, form='or_zero', pts=_pts_key(pts))
        slips = [(_sign_key(parts), 'k67.sign_zero_excluded'),
                 (' U '.join(ivl(a, b, True, True) for a, b, _, _ in other), 'k67.sign_reversed')]
        return practice(q, s, '≥ 0: above the x-axis or on it, so the zeros are included.', 2, closed,
                        atype='interval', fmt='e.g. [−2, 3] U [5, 6]',
                        answer_slips=_slips(*[sl for sl in slips if sl[0] != closed]))
    q = (f"The graph of \\(y = f(x)\\) is drawn for \\({pts[0][0]}\\leq x\\leq {pts[-1][0]}\\). Where is \\(f(x)\\) "
         f"{want} (strictly)? Write an interval, or intervals joined by U.{_poly_svg(pts)}")
    s = (rf"\(f(x)\) is {want} where the graph is {'above' if want == 'positive' else 'below'} the \(x\)-axis: "
         rf"\({_sign_tex(parts)}\). The zeros themselves are left out (open brackets).")
    record('m67_s63_sign', want_word=want, pts=_pts_key(pts))
    closed = ' U '.join(ivl(a, b, True, True) for a, b, _, _ in parts)
    slips = [(_sign_key(other), 'k67.sign_reversed')]
    if closed != _sign_key(parts):
        slips.append((closed, 'k67.sign_zero_included'))
    return practice(q, s, 'Positive: above the x-axis; negative: below it. A zero is neither.', 2, _sign_key(parts),
                    atype='interval', fmt='e.g. ]−2, 3[ U ]5, 6]', answer_slips=_slips(*slips))


def _count(pts, k):
    """How many x have f(x) = k (k at no grid point's height)."""
    return sum(1 for (x1, y1), (x2, y2) in zip(pts, pts[1:]) if min(y1, y2) < k < max(y1, y2))


@practice_kind('K510')
def fg6_count(tier):
    while True:
        pts = _polyline(tier)
        k = random.randint(-3, 4)
        if k not in [y for _, y in pts] and _count(pts, k) >= (1 if tier == F_ else 2):
            break
    n = _count(pts, k)
    q = (f"The graph of \\(y = f(x)\\) is drawn. How many solutions does the equation \\(f(x) = {k}\\) have?"
         f"{_poly_svg(pts, dashed=[('h', k)] if tier == F_ else [])}")
    s = rf"Draw the line \(y = {k}\) across the graph: it meets the graph \({n}\) {'time' if n == 1 else 'times'}."
    record('m67_s63_count', k=k, pts=_pts_key(pts))
    return _num(n, 'Draw the horizontal line y = k and count the points where it meets the graph.', 1, [], q, s)


@practice_kind('K511')
def fg6_abs(tier):
    while True:
        a, b = random.choice((1, 2, 3, -2)), random.randint(-6, 6)
        k = random.randint(1, 7)
        m = random.randint(-3, 3) if tier == D_ else 0
        r1, r2 = F(k - m - b, a), F(-(k - m) - b, a)
        if k - m > 0 and b and all(-6 <= r <= 6 for r in (r1, r2)) and (tier != D_ or m):
            break
    inner = FN6._lin(a, b)
    lhs = rf"|{inner}|" + (f'{m:+d}' if m else '')
    # framed with the graph (AN01: the graph of |f|): the V of y = |ax + b| (+ m) and the line y = k
    pts = sample(lambda x: abs(a * x + b) + m, -6, 6, 240)
    y_lo, y_hi = min(-1, m - 1), max(k + 2, 4)
    svg = graph_svg([pts], -6, 6, y_lo, y_hi, y_step=1 if y_hi - y_lo <= 12 else 2, dashed=[('h', k)],
                    aria=f'The graph of y = |{inner}|' + (f'{m:+d}' if m else '') + f' and the line y = {k}')
    q = (rf"The graph of \(y = {lhs}\) and the line \(y = {k}\) are drawn. Solve \({lhs} = {k}\): the "
         rf"\(x\)-values where they meet.{svg}")
    pre = rf"First \(|{inner}| = {k - m}\). " if m else ''
    s = (pre + rf"The line meets both arms of the V. The inside is \({k - m}\) or \({-(k - m)}\): \({inner} = {k - m}\) "
         rf"gives \(x = {frac_tex(r1)}\), and \({inner} = {-(k - m)}\) gives \(x = {frac_tex(r2)}\).")
    record('m67_s63_abs', a=a, b=b, m=m, k=k, derived=_small(('a', a), ('m', m)))
    sols = sorted((r1, r2))
    return practice(q, s, '|u| = c (c > 0) means u = c or u = −c: two equations.', 2,
                    ', '.join(_num_key(v) for v in sols), atype='exact_list', fmt='e.g. −2, 5',
                    answer_slips=_slips((_num_key(r1), 'k67.abs_one_case')))


@practice_kind('K512')
def fg6_inequality(tier):
    while True:
        pts = _polyline(tier)
        k = random.randint(-2, 3)
        cuts = [_cross(p1, p2, k) for p1, p2 in zip(pts, pts[1:]) if min(p1[1], p2[1]) < k < max(p1[1], p2[1])]
        if k in [y for _, y in pts] or not cuts or any(c.denominator > 2 for c in cuts):
            continue
        parts = _above(pts, k)
        if parts:
            break
    if tier == D_:
        return _between_levels()
    q = (f"The graph of \\(y = f(x)\\) is drawn for \\({pts[0][0]}\\leq x\\leq {pts[-1][0]}\\). Solve \\(f(x) > {k}\\). "
         f"Write an interval, or intervals joined by U.{_poly_svg(pts, dashed=[('h', k)])}")
    key_ = ' U '.join(ivl(a, b, lc, rc) for a, b, lc, rc in parts)
    shown = r'\cup '.join(ivl_tex(a, b, lc, rc) for a, b, lc, rc in parts)
    s = (rf"The graph is above the line \(y = {k}\) on \({shown}\) "
         rf"(the points where it crosses the line are left out).")
    record('m67_s63_above', k=k, pts=_pts_key(pts))
    below = _above(pts, k, below=True)
    return practice(q, s, 'f(x) > k where the graph is above the horizontal line y = k.', 2, key_, atype='interval',
                    fmt='e.g. ]−2, 1.5[ U ]4, 6]',
                    answer_slips=_slips((' U '.join(ivl(a, b, lc, rc) for a, b, lc, rc in below) if below else None,
                                         'k67.sign_reversed')))


def _cross(p1, p2, k):
    (x1, y1), (x2, y2) = p1, p2
    return F(x1) + (F(k) - y1) * (x2 - x1) / (y2 - y1)


def _as_set(parts):
    """(a, b, left closed, right closed) pieces as a SymPy set."""
    out = sp.EmptySet
    for a, b, lc, rc in parts:
        out = sp.Union(out, sp.Interval(sp.Rational(str(a)), sp.Rational(str(b)), not lc, not rc))
    return out


def _has_points(s):
    """True when the set has an isolated point (a reading nobody would write)."""
    return isinstance(s, sp.FiniteSet) or (isinstance(s, sp.Union) and any(isinstance(a, sp.FiniteSet) for a in s.args))


def _positive_and_increasing():
    """Difficult: where f is positive and increasing at once, from the graph (two readings joined)."""
    while True:
        pts = _polyline(D_, zeros=True)
        if any(y == 0 for y in (pts[0][1], pts[-1][1])):
            continue
        pos = _as_set(_sign_set(pts, True))
        up = sp.Union(*[sp.Interval(sp.Rational(str(a)), sp.Rational(str(b))) for a, b in _runs(pts, True)])
        both = sp.simplify(sp.Intersection(pos, up))
        if both != sp.EmptySet and not _has_points(both) and both != pos and both != up:
            break
    q = (f"The graph of \\(y = f(x)\\) is drawn for \\({pts[0][0]}\\leq x\\leq {pts[-1][0]}\\). Where is \\(f(x)\\) "
         f"positive and \\(f\\) increasing, both at once? Write an interval, or intervals joined by U.{_poly_svg(pts)}")
    s = (rf"\(f(x)>0\) (above the \(x\)-axis) on \({set_tex(pos)}\); \(f\) increases on \({set_tex(up)}\). Keep the "
         rf"\(x\)-values in both: \({set_tex(both)}\).")
    record('m67_s63_sign', want_word='positive', form='and_up', pts=_pts_key(pts))
    return practice(q, s, 'Read the two sets from the graph (above the axis; going up), then keep the overlap.', 3,
                    set_key(both), atype='interval', fmt='e.g. ]−2, 3[ U ]5, 6]',
                    answer_slips=_slips((set_key(pos) if pos != both else None, 'k67.both_only_positive'),
                                        (set_key(up) if up != both else None, 'k67.both_only_increasing')))


def _between_levels():
    """Difficult: k₁ < f(x) < k₂ from the graph: above one line and below the other."""
    while True:
        pts = _polyline(D_)
        k1 = random.randint(-3, 1)
        k2 = k1 + random.randint(2, 3)
        ys = [y for _, y in pts]
        cuts = [_cross(p1, p2, k) for k in (k1, k2) for p1, p2 in zip(pts, pts[1:])
                if min(p1[1], p2[1]) < k < max(p1[1], p2[1])]
        if k1 in ys or k2 in ys or not cuts or any(c.denominator > 2 for c in cuts):
            continue
        hi = _as_set(_above(pts, k1))
        lo = _as_set(_above(pts, k2, below=True))
        both = sp.simplify(sp.Intersection(hi, lo))
        if both != sp.EmptySet and not _has_points(both) and both != hi and both != lo:
            break
    q = (f"The graph of \\(y = f(x)\\) is drawn for \\({pts[0][0]}\\leq x\\leq {pts[-1][0]}\\). Solve "
         f"\\({k1}\\lt f(x)\\lt {k2}\\). Write an interval, or intervals joined by U."
         f"{_poly_svg(pts, dashed=[('h', k1), ('h', k2)])}")
    s = (rf"The graph is above \(y = {k1}\) on \({set_tex(hi)}\) and below \(y = {k2}\) on \({set_tex(lo)}\). Both at "
         rf"once: \({set_tex(both)}\) (the crossing points are left out).")
    record('m67_s63_above', form='between', k=k1, k2=k2, pts=_pts_key(pts))
    return practice(q, s, 'Read where the graph is between the two lines: above the lower one and below the upper one.',
                    3, set_key(both), atype='interval', fmt='e.g. ]−2, 1.5[ U ]4, 6]',
                    answer_slips=_slips((set_key(hi), 'k67.between_one_line')))


def _above(pts, k, below=False):
    """{x : f(x) > k} (or < k) on the drawn domain, as (a, b, left closed, right closed)."""
    marks = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if min(y1, y2) < k < max(y1, y2):
            marks.append(_cross((x1, y1), (x2, y2), k))
    edges = [F(pts[0][0])] + marks + [F(pts[-1][0])]
    out = []
    for a, b in zip(edges, edges[1:]):
        mid = (a + b) / 2
        v = _poly_value(pts, mid)
        if (v < k) if below else (v > k):
            out.append((a, b, a == pts[0][0], b == pts[-1][0]))
    return out


def _abs_panels(base):
    f = base
    return {'abs': sp.Abs(f), 'inside': f.subs(X, sp.Abs(X)), 'neg_abs': -sp.Abs(f), 'neg': -f}


@mcq_kind('K513')
def fg6_abs_graph(tier):
    while True:
        if tier == F_:
            a, b = random.choice((1, 2, -1, F(1, 2))), random.randint(-3, 3)
            base = sp.Rational(F(a).numerator, F(a).denominator) * X + b
        else:
            h, k = random.randint(-2, 2), random.choice((-4, -3, -2))
            base = (X - h) ** 2 / 2 + k
        if base.subs(X, 0) != 0 and any(base.subs(X, t) < 0 for t in range(-4, 5)) and \
                any(base.subs(X, t) > 0 for t in range(-4, 5)):
            break
    cands = _abs_panels(base)
    order = _shuffled(['abs', 'inside', 'neg_abs', 'neg'])
    texts = [f'Graph {j + 1}' for j in range(4)]
    right = texts[order.index('abs')]
    notes = {texts[order.index('inside')]: 'k67.abs_inside', texts[order.index('neg_abs')]: 'k67.abs_negated',
             texts[order.index('neg')]: 'k67.abs_reflect_all'}
    o, letter = _fixed_options(texts, right, notes)
    f = sp.lambdify(X, base, 'math')
    base_svg = graph_svg([sample(f, -5, 5)], -5, 5, -5, 5, aria='The graph of y = f(x)', size=(300, 260))
    panels = [[sample(sp.lambdify(X, cands[c], 'math'), -5, 5)] for c in order]
    svg = panels_svg(panels, -5, 5, -5, 5, aria='Four graphs numbered 1 to 4')
    q = f"The graph of \\(y = f(x)\\) is drawn below.{base_svg}Which graph is \\(y = |f(x)|\\)?{svg}"
    s = (r"\(|f(x)|\) keeps the parts of the graph above the \(x\)-axis and reflects the parts below it in the "
         rf"\(x\)-axis, so the graph is never below the axis. That is {right}. Answer: <strong>{letter}</strong>")
    record('m67_s63_abs_graph', base=key(base), **{f'p{j}': c for j, c in enumerate(order)})
    return q, s, '|f(x)| is never negative: reflect the parts below the x-axis upwards.', 1, o, letter


# =====================================================================================================================
# 3p_quadratic_functions
# =====================================================================================================================

@practice_kind('K514')
def qf6_value(tier):
    a, b, c = random.choice((1, 2, -1, 3, -2)), random.randint(-6, 6), random.randint(-9, 9)
    f = a * X ** 2 + b * X + c
    if tier == F_ and random.random() < 0.3:
        q = rf"Find the \(y\)-intercept of the graph of \(y = {tex(f)}\)."
        s = rf"On the \(y\)-axis \(x = 0\): \(y = {c}\), the constant term."
        record('m67_s63_quad_value', ask='intercept', a=a, b=b, c=c, derived=_small(('a', a), ('b', b), ('c', c)))
        return _num(c, 'The y-intercept is the value at x = 0: the constant term c.', 1, [(a if a != c else None,
                                                                                           'k67.intercept_leading')], q, s)
    t = random.choice((-3, -2, -1, 2, 3, 4))
    v = a * t * t + b * t + c
    q = rf"\(y = {tex(f)}\). Find \(y\) when \(x = {t}\)."
    s = rf"Put \(x = ({t})\) in, with brackets: \(y = {tex(f).replace('x', f'({t})')} = {v}\)."
    record('m67_s63_quad_value', ask='value', a=a, b=b, c=c, t=t, derived=_small(('a', a), ('b', b), ('c', c)))
    return _num(v, 'Put the x-value in, in brackets, and work out the square first.', 1,
                [(-a * t * t + b * t + c if t < 0 else None, 'k67.square_negative')], q, s)


@practice_kind('K515')
def qf6_vertex_form(tier):
    a, h, k = random.choice((1, 2, -1, 3, -2)), random.choice([v for v in range(-6, 7) if v]), random.randint(-9, 9)
    lead = '' if a == 1 else ('-' if a == -1 else str(a))
    form = rf"{lead}(x{-h:+d})^2{k:+d}".replace('+0', '') if k else rf"{lead}(x{-h:+d})^2"
    q = rf"Give the vertex of the parabola \(y = {form}\)."
    s = (rf"\(y = a(x-h)^2+k\) has vertex \((h,\,k)\): here the bracket is \((x{-h:+d})\), so \(h = {h}\), and "
         rf"\(k = {k}\). The vertex is \(({h},\,{k})\).")
    record('m67_s63_vertex_form', a=a, h=h, k=k, derived=_small(('a', a), ('k', k)))
    return practice(q, s, 'y = a(x − h)² + k has its vertex at (h, k): the sign in the bracket changes.', 1,
                    f'({h}, {k})', atype='point', fmt='e.g. (3, −2)',
                    answer_slips=_slips((f'({-h}, {k})', 'k67.vertex_h_sign')))


@practice_kind('K516')
def qf6_vertex(tier):
    # the 5P kind asks to complete the square; 3P finds the vertex with x = −b/(2a) (either way is accepted)
    r = FN6.gt6_vertex_form(tier)
    r['q'] = r['q'].replace('The parabola ', 'Find the vertex of the parabola ').replace(
        r" is \(y = x^2\) transformed. Find its vertex, by completing the square.", ".")
    r['s'] = r['s'].replace('Complete the square: ', 'Complete the square (or use \\(x = -\\dfrac{b}{2a}\\) and put it in): ')
    r['hint'] = 'The vertex is at x = −b/(2a); put that x in to find y (or complete the square).'
    return r


@practice_kind('K517')
def qf6_intercepts(tier):
    if tier == D_:
        while True:
            a, b, c = random.choice((1, 2, -1)), random.randint(-7, 7), random.randint(-9, 9)
            d = b * b - 4 * a * c
            if d > 0 and math.isqrt(d) ** 2 != d:
                break
        f = a * X ** 2 + b * X + c
        roots = sorted(sp.solve(f, X), key=float)
        q = rf"Find the \(x\)-intercepts of \(y = {tex(f)}\). Give exact values."
        s = (rf"\(\Delta = b^2-4ac = {d}\), so \(x = \dfrac{{{-b}\pm\sqrt{{{d}}}}}{{{2 * a}}}\): \(x = {tex(roots[0])}\) "
             rf"or \(x = {tex(roots[1])}\).")
        record('m67_s63_intercepts', a=a, b=b, c=c, derived=_small(('a', a), ('b', b), ('c', c)))
        wrong = sorted(sp.solve(a * X ** 2 - b * X + c, X), key=float)
        return practice(q, s, 'Use the quadratic formula x = (−b ± √Δ)/(2a).', 3, ', '.join(key(r) for r in roots),
                        atype='exact_list', fmt='e.g. 1 + √3, 1 − √3',
                        answer_slips=_slips((', '.join(key(r) for r in wrong), 'k67.formula_minus_b')))
    while True:
        r, t = random.randint(-6, 6), random.randint(-6, 6)
        a = 1 if tier == F_ else random.choice((1, 2, -1, 3))
        if r != t:
            break
    f = sp.expand(a * (X - r) * (X - t))
    if tier == F_ and random.random() < 0.5:
        shown = (('' if a == 1 else str(a)) + ('x' if r == 0 else rf"(x{-r:+d})") + ('x' if t == 0 else rf"(x{-t:+d})"))
        form = 'factorised'
    else:
        shown = tex(f)
        form = 'expanded'
    q = rf"Find the \(x\)-intercepts of \(y = {shown}\)."
    fac = ('' if a == 1 else str(a)) + ('x' if r == 0 else rf"(x{-r:+d})") + ('x' if t == 0 else rf"(x{-t:+d})")
    s = rf"\(y = 0\) when \({fac} = 0\): a product is 0 when a factor is 0, so \(x = {min(r, t)}\) or \(x = {max(r, t)}\)."
    if form == 'factorised':
        record('m67_s63_intercepts', a=a, r=r, t=t, derived=_small(('a', a), ('r', r), ('t', t)))
    else:
        coef = sp.Poly(f, X).all_coeffs()
        record('m67_s63_intercepts', a=int(coef[0]), b=int(coef[1]), c=int(coef[2]),
               derived=_small(('a', int(coef[0])), ('b', int(coef[1])), ('c', int(coef[2]))))
    return practice(q, s, 'Factorise (or use the formula); each factor that is 0 gives an x-intercept.', 2,
                    f'{min(r, t)}, {max(r, t)}', atype='exact_list', fmt='e.g. −2, 5',
                    answer_slips=_slips((f'{min(-r, -t)}, {max(-r, -t)}', 'k67.solve_value_sign')))


@practice_kind('K518')
def qf6_inequality(tier):
    while True:
        r, t = sorted(random.sample(range(-6, 7), 2))
        a = random.choice((1, -1, 2)) if tier == D_ else 1
        rel = random.choice(('>', '<', '>=', '<='))
        break
    f = sp.expand(a * (X - r) * (X - t))
    rel_tex = {'>': '>', '<': '<', '>=': r'\geq', '<=': r'\leq'}[rel]
    pos = rel in ('>', '>=')
    closed = rel in ('>=', '<=')
    outside = pos == (a > 0)
    if outside:
        ans = ivl(-sp.oo, r, False, closed) + ' U ' + ivl(t, sp.oo, closed, False)
        other = ivl(r, t, closed, closed)
        where = 'outside the two zeros'
    else:
        ans = ivl(r, t, closed, closed)
        other = ivl(-sp.oo, r, False, closed) + ' U ' + ivl(t, sp.oo, closed, False)
        where = 'between the two zeros'
    q = rf"Solve \({tex(f)} {rel_tex} 0\). Write an interval, or two intervals joined by U."
    s = (rf"The zeros are \(x = {r}\) and \(x = {t}\). The parabola opens {'upwards' if a > 0 else 'downwards'}, so it is "
         rf"{'above' if pos else 'below'} the \(x\)-axis {where}"
         + (' (the zeros included).' if closed else ' (the zeros left out).'))
    coef = [int(v) for v in sp.Poly(f, X).all_coeffs()]
    record('m67_s63_quad_ineq', a=coef[0], b=coef[1], c=coef[2], rel=rel,
           derived=_small(('a', coef[0]), ('b', coef[1]), ('c', coef[2])))
    return practice(q, s, 'Find the zeros, sketch the parabola, and read where it is above or below the x-axis.', 3, ans,
                    atype='interval', fmt='e.g. ]−∞, −2[ U ]3, +∞[', answer_slips=_slips((other, 'k67.sign_reversed')))


@practice_kind('K519')
def qf6_model(tier):
    if tier == D_:
        while True:
            r, s_ = F(random.randint(2, 6)), F(random.choice((1, 2, 3)), random.choice((2, 5)))
            g = 5
            b, c = g * (r - s_), g * r * s_
            if c > 0 and b > 0 and c.denominator == 1 and (b * 10).denominator == 1:
                break
        h = -g * X ** 2 + sp.Rational(b.numerator, b.denominator) * X + int(c)
        ht = tex(h).replace('x', 't')
        q = rf"A ball is thrown so that its height is \(h(t) = {ht}\) metres after \(t\) seconds. When does it land?"
        sol = (rf"It lands when \(h(t) = 0\): \({ht} = 0\) gives \(t = {_dec(r)}\) or \(t = {_dec(-s_)}\); a time "
               rf"is not negative, so it lands after \({_dec(r)}\) s.")
        record('m67_s63_quad_model', ask='land', b=_num_key(b), c=int(c), derived=('b',))
        return _num(r, 'It lands when the height is 0: solve h(t) = 0 and keep the positive time.', 2,
                    [(-s_, 'k67.model_negative_time')], q, sol)
    v0 = random.choice((10, 15, 20, 25, 30))
    h0 = random.choice((0, 1, 2, 5))
    h = -5 * X ** 2 + v0 * X + h0
    ht = tex(h).replace('x', 't')
    tmax = F(v0, 10)
    hmax = -5 * tmax ** 2 + v0 * tmax + h0
    if tier == I_:                          # intermediate: the greatest height (the time first, then h there)
        q = rf"A ball's height is \(h(t) = {ht}\) metres after \(t\) seconds. Find its greatest height." + exact_note(hmax)
        sol = (rf"The vertex is at \(t = -\dfrac{{b}}{{2a}} = \dfrac{{{v0}}}{{10}} = {_dec(tmax)}\) s; the greatest height is "
               rf"\(h({_dec(tmax)}) = {_dec(hmax)}\) m.")
        record('m67_s63_quad_model', ask='height', v0=v0, h0=h0, derived=_small(('h0', h0)))
        return _num(hmax, 'The greatest height is at the vertex: t = −b/(2a), then h(t).', 2,
                    [(tmax, 'k67.extremum_x_not_value')], q, sol)
    q = rf"A ball's height is \(h(t) = {ht}\) metres after \(t\) seconds. When does it reach its greatest height?"
    sol = rf"At the vertex: \(t = -\dfrac{{b}}{{2a}} = -\dfrac{{{v0}}}{{2\times(-5)}} = {_dec(tmax)}\) s."
    record('m67_s63_quad_model', ask='time', v0=v0, h0=h0, derived=_small(('h0', h0)))
    return _num(tmax, 'The greatest height is at the vertex: t = −b/(2a).', 1, [(hmax, 'k67.model_time_not_height')], q,
                sol)


@practice_kind('K520')
def qf6_line_meets(tier):
    while True:
        r, t = sorted(random.sample(range(-5, 6), 2))
        m, p = random.choice((1, -1, 2, -2, 3)), random.randint(-5, 5)
        a = 1 if tier == I_ else random.choice((2, -1))
        par_ = sp.expand(a * (X - r) * (X - t) + m * X + p)
        break
    q = rf"Find the \(x\)-coordinates of the points where the line \(y = {tex(m * X + p)}\) meets the parabola \(y = {tex(par_)}\)."
    s = (rf"Set them equal: \({tex(par_)} = {tex(m * X + p)}\), so \({tex(sp.expand(par_ - m * X - p))} = 0\), which "
         rf"factorises with zeros \(x = {r}\) and \(x = {t}\).")
    cf = [int(v) for v in sp.Poly(par_, X).all_coeffs()]
    record('m67_s63_line_meets', a=cf[0], b=cf[1], c=cf[2], m=m, p=p,
           derived=_small(('a', cf[0]), ('b', cf[1]), ('c', cf[2]), ('m', m), ('p', p)))
    return practice(q, s, 'Set the two expressions equal, bring everything to one side and solve the quadratic.', 3,
                    f'{r}, {t}', atype='exact_list', fmt='e.g. −1, 4',
                    answer_slips=_slips((f'{-t}, {-r}', 'k67.solve_value_sign')))


@practice_kind('K521')
def qf6_discriminant(tier):
    if tier == I_:
        # backwards: the c that makes the graph touch the x-axis (Δ = 0)
        a, b = random.choice((1, 2, -1, 3, 4)), random.choice([v for v in range(-8, 9) if v])
        c = F(b * b, 4 * a)
        q = (rf"For which value of \(c\) does the graph of \(y = {tex(a * X ** 2 + b * X)}+c\) touch the \(x\)-axis "
             rf"(exactly one \(x\)-intercept)?")
        s = (rf"One intercept when \(\Delta = 0\): \({par_s(b)}^2-4\times {par_s(a)}\times c = 0\), so \({b * b}-{4 * a}c = 0\) "
             rf"and \(c = \dfrac{{{b * b}}}{{{4 * a}}} = {frac_tex(c)}\).").replace('-' + '-', '+')
        record('m67_s63_discriminant', form='touch', a=a, b=b, derived=_small(('a', a), ('b', b)))
        return _num(c, 'Exactly one x-intercept: Δ = b² − 4ac = 0. Solve it for c.', 2,
                    [(F(b * b, 4) if a != 1 else None, 'k67.touch_c_forgot_a'), (-c, 'k67.discriminant_sign')], q, s)
    case = random.choice((0, 1, 2))
    while True:
        a, b = random.choice((1, 2, -1, 3)), random.randint(-8, 8)
        if case == 1:
            if b % 2 or (b * b) % (4 * a):
                continue
            c = b * b // (4 * a)
        else:
            c = random.randint(-9, 9)
        d = b * b - 4 * a * c
        if (case == 2 and d > 0) or (case == 0 and d < 0) or (case == 1 and d == 0):
            break
    f = a * X ** 2 + b * X + c
    n = 2 if d > 0 else 1 if d == 0 else 0
    q = rf"How many \(x\)-intercepts does the graph of \(y = {tex(f)}\) have?"
    s = (rf"\(\Delta = b^2-4ac = {par_s(b)}^2-4\times {par_s(a)}\times {par_s(c)} = {d}\), which is "
         + ('positive: two' if d > 0 else 'zero: one (the vertex is on the axis)' if d == 0 else 'negative: no')
         + ' \\(x\\)-intercept' + ('s.' if n != 1 else '.'))
    record('m67_s63_discriminant', a=a, b=b, c=c, derived=_small(('a', a), ('b', b), ('c', c)))
    d2 = b * b + 4 * a * c
    wrong = 2 if d2 > 0 else 1 if d2 == 0 else 0
    return _num(n, 'Δ = b² − 4ac: positive, two intercepts; zero, one; negative, none.', 1,
                [(wrong if wrong != n else None, 'k67.discriminant_sign')], q, s)


def par_s(v):
    return str(v) if v >= 0 else f'({v})'


# =====================================================================================================================
# 3p_linear_inverse_exponential
# =====================================================================================================================

_LINEAR_CONTEXTS = (('height', 'of a plant', 'cm', 'week', (1, 2, 3, 5)),
                    ('volume', 'of water in a tank', 'litres', 'minute', (-2, -3, -4, -5, 2, 4, 6)),
                    ('balance', 'of a savings account', 'euros', 'month', (5, 10, 15, -5, -10, 20)))


def _per(n, unit):
    return f"{unit}" if n == 1 else f"{unit}s"


@practice_kind('K522')
def li6_linear(tier):
    noun, of, unit, period, slopes = random.choice(_LINEAR_CONTEXTS)
    while True:
        x1, x2 = sorted(random.sample(range(1, 12), 2))
        sl = random.choice(slopes)
        m = F(sl, random.choice((1, 1, 2)) if abs(sl) < 5 else 1)
        c = random.randint(1, 60) if unit != 'cm' else random.randint(1, 20)
        y1, y2 = m * x1 + c, m * x2 + c
        x3 = random.choice([v for v in range(1, 16) if v not in (x1, x2)])
        # every value the question shows or asks for is positive (no negative heights, volumes or balances)
        if y1.denominator == 1 and y2.denominator == 1 and min(y1, y2, m * x3 + c) > 0:
            break
    q0 = (rf"The {noun} {of} is \({y1}\) {unit} after \({x1}\) {_per(x1, period)} and \({y2}\) {unit} after "
          rf"\({x2}\) {_per(x2, period)}, and it changes at a constant rate. ")
    record_kw = {'x1': x1, 'y1': int(y1), 'x2': x2, 'y2': int(y2)}
    if tier == F_:
        q = q0 + rf"Find the rate of change, in {unit} per {period}."
        s = rf"Rate \(= \dfrac{{{y2}-{y1}}}{{{x2}-{x1}}} = {_dec(m)}\) {unit} per {period}."
        record('m67_s63_linear', ask='slope', **record_kw)
        return _num(m, 'Rate = change in y ÷ change in x.', 1, [(F(x2 - x1, y2 - y1) if y2 != y1 else None,
                                                                'k67.slope_inverted')], q, s)
    v = m * x3 + c
    q = q0 + rf"Find the {noun} after \({x3}\) {_per(x3, period)}."
    step = rf"{y1}+{_dec(m)}\times({x3}-{x1})" if m > 0 else rf"{y1}+({_dec(m)})\times({x3}-{x1})"
    s = (rf"Rate \(= \dfrac{{{y2}-{y1}}}{{{x2}-{x1}}} = {_dec(m)}\) {unit} per {period}; after \({x3}\) {_per(x3, period)}: "
         rf"\({step} = {_dec(v)}\) {unit}.")
    record('m67_s63_linear', ask='value', x3=x3, **record_kw)
    return _num(v, 'Find the rate first, then go from a known point: y = y₁ + m(x − x₁).', 2,
                [(m * x3, 'k67.linear_start_missed')], q, s)


@practice_kind('K523')
def li6_inverse(tier):
    while True:
        k = random.choice((12, 24, 36, 48, 60, 72, 120))
        x1, x2 = random.sample([d for d in range(1, 13) if k % d == 0], 2)
        break
    y1, y2 = k // x1, F(k, x2)
    what = random.choice((('workers', 'days'), ('taps', 'minutes'), ('pupils', 'sweets each')))
    q = (rf"\(y\) is inversely proportional to \(x\): with \(x = {x1}\) {what[0]}, \(y = {y1}\) {what[1]}. Find \(y\) "
         rf"when \(x = {x2}\).")
    s = rf"\(x\cdot y\) stays the same: \(k = {x1}\times {y1} = {k}\), so \(y = \dfrac{{{k}}}{{{x2}}} = {_dec(y2)}\)."
    record('m67_s63_inverse', x1=x1, y1=y1, x2=x2)
    return _num(y2, 'Inverse proportion: x·y stays the same, y = k/x.', 1, [(F(y1 * x2, x1), 'k67.inverse_as_direct')],
                q, s)


@practice_kind('K524')
def li6_exponential(tier):
    p = random.choice((2, 3, 4, 5, 8, 10, 12, 15, 20, 25))
    if tier == F_:
        up = random.choice((True, False))
        q = (rf"A quantity {'increases' if up else 'decreases'} by \({p}\%\) each year. By which factor \(b\) is it "
             rf"multiplied each year?")
        v = 1 + F(p, 100) if up else 1 - F(p, 100)
        s = rf"\(b = 1{'+' if up else '-'}\dfrac{{{p}}}{{100}} = {_dec(v)}\)."
        record('m67_s63_exponential', ask='factor', p=p, up=int(up), derived=('up',))
        # the factor is exact (at most 3 significant figures); the answer box is the rounded one of the value form
        return _gdc(float(v), 'Up by p%: × (1 + p/100); down by p%: × (1 − p/100).', 1,
                    [(float(F(p, 100)), 'k67.factor_percent_only'),
                     (float(1 - F(p, 100) if up else 1 + F(p, 100)), 'k67.factor_sign')], q, s, fmt='e.g. 1.05')
    while True:                                 # no value exactly halfway at 3 significant figures (a tie)
        a = random.choice((100, 200, 500, 1000, 2000))
        n = random.choice((2, 3))
        up = random.choice((True, False))
        b = 1 + F(p, 100) if up else 1 - F(p, 100)
        v = a * b ** n
        e = math.floor(math.log10(float(v))) - 2
        scaled = v / F(10) ** e
        if scaled - math.floor(scaled) != F(1, 2):
            break
    if tier == D_:
        # backwards: the value after n years is given, the starting value asked
        q = (rf"A quantity {'increases' if up else 'decreases'} by \({p}\%\) each year. After \({n}\) years it is "
             rf"\({_dec(v)}\). What was it at the start?")
        s = (rf"\(y = a\times {_dec(b)}^x\), so \(a\times {_dec(b)}^{{{n}}} = {_dec(v)}\) and "
             rf"\(a = \dfrac{{{_dec(v)}}}{{{_dec(b ** n)}}} = {a}\).")
        record('m67_s63_exponential', ask='start', v=_num_key(v), p=p, up=int(up), n=n, derived=('up',))
        return _gdc(float(a), 'Write y = a·bⁿ with the value you know, then divide to find a.', 3,
                    [(float(v * b ** n), 'k67.start_multiplied'),
                     (float(v / (1 + (1 if up else -1) * F(p, 100) * n)), 'k67.exp_as_linear')], q, s, fmt='e.g. 1160')
    q = (rf"A quantity is \({a}\) now and {'increases' if up else 'decreases'} by \({p}\%\) each year. Find its value "
         rf"after \({n}\) years, to 3 significant figures.")
    s = (rf"\(y = {a}\times {_dec(b)}^x\); after \({n}\) years, \(y = {a}\times {_dec(b)}^{{{n}}} = {_dec(v)}"
         + (r"\)." if rounded_key(sig3(v)).split('|')[0] == _dec(v) else rf"\approx {sig3(v)}\)."))
    record('m67_s63_exponential', ask='value', a=a, p=p, up=int(up), n=n, derived=('up',))
    # 3P answers to 3 s.f.: the linear slip is dropped when it rounds to the same value as the key
    return _gdc(float(v), 'y = a·bˣ with b = 1 ± p/100.', 2,
                [(float(a + (1 if up else -1) * a * F(p, 100) * n), 'k67.exp_as_linear')], q, s, fmt='e.g. 1160')


@practice_kind('K525')
def li6_overtake(tier):
    while True:
        a, b = random.choice((1, 2, 5, 10)), random.choice((F(3, 2), F(2), F(6, 5), F(5, 4)))
        c, m = random.choice((20, 50, 100)), random.choice((5, 10, 20))
        xs = [x for x in range(0, 40) if a * b ** x > c + m * x]
        if xs and 3 <= xs[0] <= 25:
            break
    x0 = xs[0]
    q = (rf"Model A is \(y = {a}\times {_dec(b)}^x\) and model B is \(y = {c}+{m}x\). Find the first whole number \(x\) for "
         rf"which model A is greater than model B.")
    s = (rf"Use a table (or the GDC): at \(x = {x0 - 1}\), A \(= {sig3(float(a * b ** (x0 - 1)))}\) and B \(= {c + m * (x0 - 1)}\); "
         rf"at \(x = {x0}\), A \(= {sig3(float(a * b ** x0))}\) and B \(= {c + m * x0}\). The first is \(x = {x0}\).")
    record('m67_s63_overtake', a=a, b=frac_key(b), c=c, m=m, derived=('a',) if a == 1 else ())
    return _num(x0, 'Make a table of both models for x = 0, 1, 2, … and find where A passes B.', 2,
                [(x0 - 1, 'k67.overtake_off_by_one')], q, s)


@practice_kind('K526')
def li6_solve(tier):
    a = random.choice((2, 5, 10, 50, 100, 200)) if tier != F_ else 1
    b = random.choice((F(6, 5), F(3, 2), F(2), F(11, 10), F(4, 5), F(9, 10)))
    mult = random.choice((F(3), F(5), F(10), F(1, 2), F(1, 4)))
    if (b > 1) != (mult > 1):
        mult = 1 / mult
    c = a * mult
    d = random.choice((5, 10, 20, -10)) * (1 if a < 50 else 10) if tier == D_ else 0     # difficult: + d first
    if c + d <= 0:
        d = -d
    v = math.log(float(mult)) / math.log(float(b))
    gdc = (rf"With the GDC, intersect \(y = {_dec(b)}^x\) with \(y = {_dec(mult)}\) (or use a table): "
           rf"\(x\approx {sig3(v)}\).")
    if tier == F_:
        q = rf"Solve \({_dec(b)}^x = {_dec(mult)}\), to 3 significant figures."
        s = gdc
        record('m67_s63_exp_solve', a=1, b=frac_key(b), c=_num_key(mult), derived=('a',))
        return _gdc(v, 'Use the GDC: intersect y = bˣ with the horizontal line (or use a table).', 1, [], q, s)
    lhs = rf"{a}\times {_dec(b)}^x" + (f'{d:+d}' if d else '')
    q = rf"Solve \({lhs} = {_dec(c + d)}\), to 3 significant figures."
    s = ((rf"Subtract \({d}\): \({a}\times {_dec(b)}^x = {_dec(c)}\). " if d > 0 else
          rf"Add \({-d}\): \({a}\times {_dec(b)}^x = {_dec(c)}\). " if d < 0 else '')
         + rf"Divide by \({a}\): \({_dec(b)}^x = {_dec(mult)}\). " + gdc)
    record('m67_s63_exp_solve', a=a, b=frac_key(b), c=_num_key(c + d), **({'d': d} if d else {}))
    slips = [(float(c) / (a * float(b)), 'k67.exp_solve_divide')]
    if d:
        wrong = float(c + d) / a
        if wrong > 0:
            slips.append((math.log(wrong) / math.log(float(b)), 'k67.exp_solve_order'))
    return _gdc(v, 'Undo the steps in reverse order: first the added number, then the factor a; then use the GDC.',
                2 if not d else 3, slips, q, s)


@mcq_kind('K527')
def li6_which_model(tier):
    pool = ['lin', 'quad', 'exp', 'inv']
    kind, xs, ys, o, letter = S63._model_mcq(tier, pool, 'k67.model_ratios',
                                             want=('lin', 'exp') if tier == F_ else ('quad', 'inv'))
    rows = [['\\(x\\)'] + [f'\\({x}\\)' for x in xs], ['\\(y\\)'] + [f'\\({y}\\)' for y in ys]]
    q = f"Which model fits this table?{table_html(rows)}"
    s = f"{S63._model_solution(kind, xs, ys)} Answer: <strong>{letter}</strong>"
    record('m67_s63_model_table', xs=','.join(map(str, xs)), ys=','.join(map(str, ys)))
    return q, s, 'Check the differences, the second differences, the ratios and the products x·y.', 1, o, letter


@practice_kind('K528')
def li6_two_points(tier):
    a = random.choice((2, 3, 5, 10, 20))
    b = random.choice((F(2), F(3), F(3, 2), F(1, 2), F(5, 2)))
    x1, x2 = sorted(random.sample(range(1, 5), 2))
    y1, y2 = a * b ** x1, a * b ** x2
    ask = random.choice(('a', 'b'))
    q = (rf"The graph of \(y = a\cdot b^x\) passes through \(({x1},\,{_dec(y1)})\) and \(({x2},\,{_dec(y2)})\). Find "
         rf"\({ask}\).")
    s = (rf"Divide: \(\dfrac{{a b^{{{x2}}}}}{{a b^{{{x1}}}}} = b^{{{x2 - x1}}} = \dfrac{{{_dec(y2)}}}{{{_dec(y1)}}} = "
         rf"{_dec(b ** (x2 - x1))}\), so \(b = {_dec(b)}\). Then \(a = \dfrac{{{_dec(y1)}}}{{{_dec(b)}^{{{x1}}}}} = {a}\).")
    record('m67_s63_two_points', x1=x1, y1=_num_key(y1), x2=x2, y2=_num_key(y2), ask=ask)
    lin = (y2 - y1) / (x2 - x1)
    return _num(b if ask == 'b' else a, 'Divide the two equations to find b, then put b back to find a.', 3,
                [(lin if ask == 'b' else None, 'k67.two_points_linear')], q, s)


# =====================================================================================================================
# 3p_rate_of_change
# =====================================================================================================================

def _R(v):
    v = F(v)
    return sp.Rational(v.numerator, v.denominator)


def _quad(tier):
    a, b, c = random.choice((1, 2, -1, 3)), random.randint(-6, 6), random.randint(-9, 9)
    return a, b, c, a * X ** 2 + b * X + c


@practice_kind('K529')
def rc6_average(tier):
    return C6.dv6_average_rate(tier)


@practice_kind('K530')
def rc6_secant(tier):
    while True:
        if tier == F_:
            a_, b_, c_, f = _quad(tier)
            rec = {'p3': 0, 'p2': a_, 'p1': b_, 'p0': c_}
        else:
            p3, p1, p0 = random.choice((1, -1)), random.randint(-5, 5), random.randint(-6, 6)
            f = p3 * X ** 3 + p1 * X + p0
            rec = {'p3': p3, 'p2': 0, 'p1': p1, 'p0': p0}
        x1, x2 = sorted(random.sample(range(-3, 5), 2))
        y1, y2 = f.subs(X, x1), f.subs(X, x2)
        m = F(int(y2 - y1), x2 - x1)
        line = _R(m) * (X - x1) + y1
        if line.subs(X, 0) != 0 and m != 0:
            break
    q = (rf"Find the equation \(y = mx+p\) of the secant through the points of the graph of \(f(x) = {tex(f)}\) at "
         rf"\(x = {x1}\) and \(x = {x2}\).")
    s = (rf"The points are \(({x1},\,{y1})\) and \(({x2},\,{y2})\). Slope \(m = \dfrac{{{y2}-({y1})}}{{{x2}-({x1})}} = "
         rf"{frac_tex(m)}\). Through \(({x1},\,{y1})\): \(y = {tex(sp.expand(line))}\).")
    record('m67_s63_secant', x1=x1, x2=x2, derived=_small(*rec.items()), **rec)
    return practice(q, s, 'Work out the two points, the slope between them, then p from one point.', 3,
                    key(sp.expand(line)), atype='expression', fmt='e.g. y = 3x − 2',
                    answer_slips=_slips((key(_R(m) * X), 'k67.secant_point_missed')))


@practice_kind('K531')
def rc6_estimate(tier):
    a_, b_, c_, f = _quad(tier)
    x0 = random.randint(-3, 4)
    hs = [F(1, 10), F(1, 100), F(1, 1000)]
    slopes = [(f.subs(X, _R(x0 + h)) - f.subs(X, x0)) / _R(h) for h in hs]
    rows = [['\\(h\\)'] + [f'\\({_dec(h)}\\)' for h in hs],
            ['slope of \\(PQ\\)'] + [f'\\({_dec(F(str(sp.Rational(m))))}\\)' for m in slopes]]
    fp = 2 * a_ * x0 + b_
    q = (rf"\(P\) is the point of the graph of \(f(x) = {tex(f)}\) at \(x = {x0}\), and \(Q\) the point at \(x = {x0}+h\). "
         rf"The table gives the slope of \(PQ\) as \(Q\) gets closer to \(P\). Estimate \(f'({x0})\).{table_html(rows)}")
    s = rf"The slopes get closer and closer to \({fp}\) as \(h\) gets smaller, so \(f'({x0})\approx {fp}\)."
    record('m67_s63_estimate', a=a_, b=b_, c=c_, at=x0, derived=_small(('a', a_), ('b', b_), ('c', c_)))
    return _num(fp, 'Look at the value the slopes approach as h gets smaller.', 1,
                [(F(str(sp.Rational(slopes[0]))), 'k67.estimate_first_value')], q, s)


@practice_kind('K532')
def rc6_slope_h(tier):
    if tier == I_:
        a_, b_, c_, f = _quad(tier)
        rec = {'p3': 0, 'p2': a_, 'p1': b_, 'p0': c_}
    else:
        p3, p2 = random.choice((1, 2)), random.randint(-3, 3)
        f = p3 * X ** 3 + p2 * X ** 2
        rec = {'p3': p3, 'p2': p2, 'p1': 0, 'p0': 0}
    x0 = random.randint(-2, 3)
    h = sp.Symbol('h')
    expr = sp.expand(sp.cancel((f.subs(X, x0 + h) - f.subs(X, x0)) / h))
    fp = expr.subs(h, 0)
    q = (rf"For \(f(x) = {tex(f)}\), the slope of \(PQ\) from \(x = {x0}\) to \(x = {x0}+h\) is \(m(h) = {sp.latex(expr)}\). "
         rf"Find \(f'({x0})\), the value \(m(h)\) approaches as \(h\to 0\).")
    s = rf"As \(h\to 0\), every term with \(h\) goes to 0: \(f'({x0}) = {fp}\)."
    record('m67_s63_slope_h', at=x0, derived=_small(*rec.items()) + ('p1', 'p0'), **rec)
    return _num(fp, 'Let h go to 0 in the expression: the terms with h vanish.', 2,
                [(expr.subs(h, 1), 'k67.limit_h_one')], q, s)


@practice_kind('K533')
def rc6_tangent(tier):
    if tier == F_:
        a = random.randint(-3, 4)
        fa, m = random.randint(-6, 8), random.choice((2, 3, -1, -2, 4, F(1, 2)))
        q = (rf"The graph of \(f\) passes through \(({a},\,{fa})\), and \(f'({a}) = {_dec(m)}\). Find the equation of the "
             rf"tangent at \(x = {a}\).")
        rec = {'form': 'given', 'a': a, 'fa': fa, 'm': frac_key(F(m))}
    else:
        a_, b_, c_, f = _quad(tier) if tier == I_ else (None, None, None, random.choice((1, -1)) * X ** 3 +
                                                         random.randint(-4, 4) * X + random.randint(-5, 5))
        a = random.randint(-2, 3)
        fa, m = int(f.subs(X, a)), F(int(sp.diff(f, X).subs(X, a)))
        q = (rf"\(f(x) = {tex(f)}\) and \(f'(x) = {tex(sp.diff(f, X))}\). Find the equation of the tangent to the graph at "
             rf"\(x = {a}\).")
        rec = {'form': 'formula', 'a': a, 'fn': key(f)}
    t = _R(m) * (X - a) + fa
    s = rf"Through \(({a},\,{fa})\) with slope \({_dec(m)}\): \(y = {_dec(m)}(x{-a:+d}){fa:+d}\), so \(y = {tex(sp.expand(t))}\)."
    record('m67_s63_tangent', **rec)
    return practice(q, s, 'The tangent at x = a: y = f′(a)(x − a) + f(a).', 2, key(sp.expand(t)), atype='expression',
                    fmt='e.g. y = 3x − 2',
                    answer_slips=_slips((key(_R(m) * X + fa) if a else None, 'k67.tangent_a_missed')))


@practice_kind('K534')
def rc6_read_tangent(tier):
    while True:
        c = random.choice((1, 2))
        h, k = random.randint(-2, 2), random.randint(-4, 1)
        x0 = h + random.choice((-2, -1, 1, 2)) * c
        f = (X - h) ** 2 / (2 * c) + k
        m = F(x0 - h, c)
        y0 = F(str(f.subs(X, x0)))
        run = m.denominator * (2 if abs(m) < 1 else 1)
        p1 = (x0 - run, y0 - m * run)
        p2 = (x0 + run, y0 + m * run)
        if all(v.denominator == 1 for v in (y0, p1[1], p2[1])) and all(-5 <= v <= 5 for v in (p1[0], p2[0])) and \
                all(-5 <= v <= 6 for v in (p1[1], p2[1])) and m != 0:
            break
    curve = sample(sp.lambdify(X, f, 'math'), -5, 5)
    line = sample(lambda x: float(y0) + float(m) * (x - float(x0)), -5, 5)
    svg = graph_svg([curve, line], -5, 5, -5, 6, dots=[(p1[0], p1[1], True), (p2[0], p2[1], True)],
                    aria='A curve and its tangent line, with two grid points marked on the tangent')
    q = (f"The tangent to the graph of \\(f\\) at \\(x = {x0}\\) is drawn, with two grid points marked on it. Find "
         f"\\(f'({x0})\\).{svg}")
    s = (rf"The slope of the tangent is \(f'({x0})\): between \(({p1[0]},\,{p1[1]})\) and \(({p2[0]},\,{p2[1]})\) it is "
         rf"\(\dfrac{{{p2[1]}-({p1[1]})}}{{{p2[0]}-({p1[0]})}} = {_dec(m)}\).")
    record('m67_s63_read_tangent', x1=int(p1[0]), y1=int(p1[1]), x2=int(p2[0]), y2=int(p2[1]),
           derived=('x1', 'y1', 'x2', 'y2'))
    return _num(m, "f′(a) is the slope of the tangent: rise ÷ run between two points on it.", 1,
                [(1 / m, 'k67.slope_inverted')], q, s)


_RATE_CTX = (
    ('V(t)', 'the volume of water in a tank, in litres, t minutes after a tap is opened', 'volume', 'litres', 'minute',
     't'),
    ('h(t)', 'the height of a balloon, in metres, t seconds after it is let go', 'height', 'metres', 'second', 't'),
    ('C(n)', 'the cost, in euros, of making n chairs', 'cost', 'euros', 'chair', 'n'),
    ('T(t)', 'the temperature of a drink, in °C, t minutes after it is poured', 'temperature', '°C', 'minute', 't'),
)


def rate_texts(what, unit, xunit, xname, at, val):
    """The options for what f′(a) = val means: right first, then the wrong ones with their notes."""
    word = 'increasing' if val > 0 else 'decreasing'
    right = f'At {xname} = {at}, the {what} is {word} at {abs(val)} {unit} per {xunit}'
    return [(right, None),
            (f'At {xname} = {at}, the {what} is {abs(val)} {unit}', 'k67.rate_as_value'),
            (f"At {xname} = {at}, the {what} is {'decreasing' if val > 0 else 'increasing'} at {abs(val)} {unit} per "
             f"{xunit}", 'k67.rate_sign'),
            (f'It takes {abs(val)} {xunit}s for the {what} to change by one unit', None)]


def _rate_mcq(fname_desc, at, val, extra=''):
    fname, desc, what, unit, xunit, xname = fname_desc
    opts_ = rate_texts(what, unit, xunit, xname, at, val)
    right = opts_[0][0]
    texts = _shuffled([t for t, _ in opts_])
    o, letter = _fixed_options(texts, right, {t: n for t, n in opts_[1:] if n})
    d = fname[0]
    q = rf"\({fname}\) is {desc}. {extra}\({d}'({at}) = {val}\). What does this mean?"
    s = (rf"The derivative is the rate of change: {abs(val)} {unit} per {xunit} at that moment, "
         rf"{'up' if val > 0 else 'down'} because it is {'positive' if val > 0 else 'negative'}. Answer: <strong>{letter}</strong>")
    record('m67_s63_rate_meaning', what=what, unit=unit, xunit=xunit, xname=xname, at=at, val=val)
    return q, s, "f′(a) is a rate: units of f per unit of x; its sign says up or down.", 1, o, letter


@mcq_kind('K535')
def rc6_context(tier):
    ctx = random.choice(_RATE_CTX)
    at = random.choice((2, 5, 10, 20))
    # the sign fits the story: a tank filling, a balloon rising, a cost growing; a hot drink cooling
    val = random.choice((3, 4, 12, 15, 2)) * (-1 if ctx[2] == 'temperature' else 1)
    return _rate_mcq(ctx, at, val)


@practice_kind('K536')
def rc6_table(tier):
    a_, b_, c_, f = _quad(tier)
    f = a_ * X ** 2 + b_ * X + c_ + 20
    h = random.choice((1, 2)) if tier == I_ else random.choice((F(1, 2), 1))
    t0 = random.randint(2, 6)
    ts = [t0 - 2 * h, t0 - h, t0, t0 + h, t0 + 2 * h]
    vals = [F(str(f.subs(X, _R(t)))) for t in ts]
    rows = [['\\(t\\)'] + [f'\\({_dec(t)}\\)' for t in ts], ['\\(y\\)'] + [f'\\({_dec(v)}\\)' for v in vals]]
    v = (vals[3] - vals[1]) / (2 * h)
    q = (rf"The table gives a quantity \(y\) at some times \(t\). Estimate its rate of change at \(t = {t0}\), using the "
         rf"values just before and just after.{table_html(rows)}")
    s = rf"\(\dfrac{{y({_dec(t0 + h)})-y({_dec(t0 - h)})}}{{{_dec(2 * h)}}} = \dfrac{{{_dec(vals[3])}-{_dec(vals[1])}}}{{{_dec(2 * h)}}} = {_dec(v)}\)."
    record('m67_s63_rate_table', t0=t0, h=frac_key(F(h)), before=_num_key(vals[1]), mid=_num_key(vals[2]),
           after=_num_key(vals[3]), derived=('h',))
    return _num(v, 'Use the values on each side of t: (y(t + h) − y(t − h)) ÷ 2h.', 2,
                [((vals[3] - vals[2]) / h, 'k67.rate_one_side'), (vals[3] - vals[1], 'k67.rate_not_divided')], q, s)


@practice_kind('K537')
def rc6_tangent_estimate(tier):
    a = random.randint(1, 6)
    fa, m = random.randint(-5, 20), random.choice((F(3), F(-2), F(1, 2), F(5), F(-4), F(3, 2)))
    d = random.choice((F(1, 10), F(2, 10), F(-1, 10), F(1, 20), F(3, 10)))
    v = fa + m * d
    q = (rf"\(f({a}) = {fa}\) and \(f'({a}) = {_dec(m)}\). Use the tangent at \(x = {a}\) to estimate \(f({_dec(a + d)})\)."
         + exact_note(v, ' Give the value of the estimate without rounding.'))
    s = (rf"Along the tangent, \(f({_dec(a + d)})\approx f({a})+f'({a})\times {_dec(d)}\) \(= {fa}+{_dec(m)}\times {_dec(d)}\) "
         rf"\(= {_dec(v)}\).")
    record('m67_s63_tangent_estimate', a=a, fa=fa, m=frac_key(m), x=_num_key(a + d), derived=('a',) if a == 1 else ())
    return _num(v, 'f(a + d) ≈ f(a) + f′(a)·d: move along the tangent.', 2, [(m * d, 'k67.tangent_estimate_change_only')],
                q, s)


# =====================================================================================================================
# 3p_derivative
# =====================================================================================================================

def _poly3(tier):
    if tier == F_:
        return random.choice((1, 2, -1, 3)) * X ** 2 + random.randint(-6, 6) * X + random.randint(-9, 9)
    return random.choice((1, -1, 2)) * X ** 3 + random.randint(-4, 4) * X ** 2 + random.randint(-6, 6) * X + \
        random.randint(-5, 5)


def _pcoef(f):
    cs = [int(v) for v in sp.Poly(f, X).all_coeffs()]
    cs = [0] * (4 - len(cs)) + cs
    return dict(zip(('p3', 'p2', 'p1', 'p0'), cs))


@practice_kind('K538')
def de6_gradient(tier):
    while True:
        f = _poly3(tier)
        a = random.randint(-3, 3)
        v, fa = sp.diff(f, X).subs(X, a), f.subs(X, a)
        if v != fa:
            break
    q = rf"Find the gradient of the graph of \(f(x) = {tex(f)}\) at \(x = {a}\)."
    s = rf"\(f'(x) = {tex(sp.diff(f, X))}\), so the gradient is \(f'({a}) = {v}\)."
    rec = _pcoef(f)
    record('m67_s63_gradient', at=a, derived=_small(*rec.items()), **rec)
    return _num(v, 'Differentiate first, then put x = a into f′(x).', 1, [(fa, 'k67.value_f_not_fprime')], q, s)


@practice_kind('K539')
def de6_power(tier):
    if tier == F_:
        if random.random() < 0.2:
            c = random.randint(2, 30)
            f = sp.Integer(c)
            slips = [(key(sp.Integer(c)), 'k67.derivative_constant_kept')]
        else:
            a, n = random.choice((2, 3, 4, 5, -2, -3, 7)), random.randint(2, 6)
            f = a * X ** n
            slips = [(key(n * a * X ** n), 'k67.power_rule_exponent')]
    else:
        a, n, b, c = random.choice((2, 3, -1, 4, 5)), random.randint(2, 5), random.choice((2, 5, -3, 7)), random.randint(1, 9)
        f = a * X ** n + b * X + c
        slips = [(key(sp.diff(f, X) + c), 'k67.derivative_constant_kept'),
                 (key(n * a * X ** n + b), 'k67.power_rule_exponent')]
    fp = sp.diff(f, X)
    q = rf"Differentiate \(f(x) = {tex(f)}\)."
    s = rf"\((ax^n)' = nax^{{n-1}}\), and a constant has derivative \(0\): \(f'(x) = {tex(fp)}\)."
    record('m67_s63_power', fn=key(f))
    return practice(q, s, 'Bring the power down in front, lower it by one; a constant gives 0.', 1, key(fp),
                    atype='expression', fmt='e.g. 6x² + 2', answer_slips=_slips(*slips))


@practice_kind('K540')
def de6_polynomial(tier):
    form = 'split' if tier == F_ else 'expand'     # f: split a fraction; i: expand two brackets; d: a square or three
    if tier == F_ and form == 'split':
        d = random.choice((2, 3, 4, 5))
        a, n, b = random.choice((1, 2, 3)), random.choice((2, 3, 4)), random.choice((1, -2, 3))
        f_tex = rf"\dfrac{{{tex(a * X ** n + b * X)}}}{{{d}}}"
        f = (a * X ** n + b * X) / d
        slips = []
        rec = {'form': 'split', 'fn': key(f)}
    elif tier == D_:
        p, q_ = random.choice((1, 2, 3)), random.choice([v for v in range(-5, 6) if v])
        f = (p * X + q_) ** 2 if random.random() < 0.5 else X * (X - q_) * (X + p)
        f_tex = rf"({tex(p * X + q_)})^2" if f.is_Pow else rf"x({tex(X - q_)})({tex(X + p)})"
        slips = []
        rec = {'form': 'expand', 'fn': key(f)}
    else:
        p, q_ = random.randint(-5, 5), random.randint(-5, 5)
        f = (X + p) * (X + q_)
        f_tex = rf"({tex(X + p)})({tex(X + q_)})"
        slips = [(key(sp.Integer(1)), 'k67.product_not_derivative')]
        rec = {'form': 'expand', 'fn': key(f)}
    fp = sp.expand(sp.diff(f, X))
    q = rf"Differentiate \(f(x) = {f_tex}\)."
    if rec['form'] == 'split':
        s = rf"Split the fraction: \(f(x) = {tex(sp.expand(f))}\), then \(f'(x) = {tex(fp)}\)."
    else:
        s = rf"Expand first: \(f(x) = {tex(sp.expand(f))}\), then \(f'(x) = {tex(fp)}\)."
    record('m67_s63_polynomial', **rec)
    return practice(q, s, 'Write f as a sum of powers of x first (expand, or split the fraction), then differentiate.', 2,
                    key(fp), atype='expression', fmt='e.g. 4x + 6', answer_slips=_slips(*slips))


@mcq_kind('K541')
def de6_sketch_fprime(tier):
    return C6.dv6_read_fprime(tier)


@practice_kind('K542')
def de6_read_fprime(tier):
    while True:
        if tier == I_:
            m, r = random.choice((1, -1, 2, -2, F(1, 2))), random.randint(-3, 3)
            fp = _R(m) * (X - r)
        else:
            k = random.choice((F(1, 2), F(-1, 2), F(1), F(-1)))
            r = random.randint(-4, 0)
            s_ = r + random.choice((2, 3, 4))
            fp = _R(k) * (X - r) * (X - s_)
        if all(-5 <= fp.subs(X, t) <= 6 for t in range(-4, 5)) or tier == I_:
            break
    want = random.choice(('increases', 'decreases'))
    parts = _where(fp, want == 'increases')
    other = _where(fp, want != 'increases')
    curve = sample(sp.lambdify(X, fp, 'math'), -5, 5)
    svg = graph_svg([curve], -5, 5, -5, 6, labels=('x', "y = f′(x)"), aria="The graph of the derivative f′")
    q = (f"The graph of the derivative \\(f'\\) is drawn (not the graph of \\(f\\)). Where does \\(f\\) {want[:-1]}? Write an "
         f"interval, or two intervals joined by U.{svg}")
    s = (rf"\(f\) {want} where \(f'(x)\) is {'positive' if want == 'increases' else 'negative'} (the graph of \(f'\) "
         rf"{'above' if want == 'increases' else 'below'} the \(x\)-axis): \({_where_tex(parts)}\).")
    record('m67_s63_read_fprime', want=want, fprime=key(fp))
    return practice(q, s, "f increases where f′ ≥ 0 (above the axis) and decreases where f′ ≤ 0.", 2, _where_key(parts),
                    atype='interval', fmt='e.g. ]−∞, −1] U [3, +∞[',
                    answer_slips=_slips((_where_key(other), 'k67.sign_reversed')))


def _where(fp, positive):
    """The x where fp ≥ 0 (or ≤ 0), as closed-at-zeros intervals (lo, hi) with ±∞ ends."""
    zs = sorted({z for z in sp.solve(fp, X) if z.is_real}, key=float)
    edges = [-sp.oo] + zs + [sp.oo]
    out = []
    for lo, hi in zip(edges, edges[1:]):
        probe = (hi - 1) if lo == -sp.oo else (lo + 1) if hi == sp.oo else (lo + hi) / 2
        if lo == -sp.oo and hi == sp.oo:
            probe = 0
        v = fp.subs(X, probe)
        if (v > 0) == positive and v != 0:
            if out and out[-1][1] == lo:
                out[-1] = (out[-1][0], hi)
            else:
                out.append((lo, hi))
    return out


def _where_key(parts):
    return ' U '.join(ivl(lo, hi, True, True) for lo, hi in parts)


def _where_tex(parts):
    return r'\cup '.join(ivl_tex(lo, hi, True, True) for lo, hi in parts)


@practice_kind('K543')
def de6_motion(tier):
    return C6.da6_motion(tier)


# =====================================================================================================================
# 3p_derivative_applications
# =====================================================================================================================

@practice_kind('K544')
def ap6_tangent(tier):
    return C6.dv6_tangent(F_ if tier == F_ else I_)


@practice_kind('K545')
def ap6_monotone(tier):
    return C6.da6_monotone(tier)


@practice_kind('K546')
def ap6_extremum(tier):
    k = 1 if tier == F_ else random.choice((1, -1))
    r = random.randint(-3, 1)
    s_ = r + random.randint(1, 3)
    c = random.randint(-5, 5)
    f = C6._cubic(k, r, s_, c)
    ask = random.choice(('maximum', 'minimum'))
    xmax, xmin = (r, s_) if k > 0 else (s_, r)
    x0 = xmax if ask == 'maximum' else xmin
    x1 = xmin if ask == 'maximum' else xmax
    y0, y1 = f.subs(X, x0), f.subs(X, x1)
    q = rf"Find the local {ask} point of the graph of \(f(x) = {tex(f)}\)."
    s = (rf"\(f'(x) = {tex(sp.diff(f, X))}\) \(= {tex(sp.factor(sp.diff(f, X)))}\) is 0 at \(x = {r}\) and \(x = {s_}\). "
         rf"The sign of \(f'\) changes from {'+ to −' if ask == 'maximum' else '− to +'} at \(x = {x0}\): the local {ask} "
         rf"point is \(({x0},\,{y0})\).")
    record('m67_s63_extremum', ask=ask, **_pcoef(f), derived=_small(*_pcoef(f).items()))
    return practice(q, s, "Solve f′(x) = 0, then check the sign of f′ on each side; y comes from f.", 3, f'({x0}, {y0})',
                    atype='point', fmt='e.g. (1, 5)', answer_slips=_slips((f'({x1}, {y1})', 'k67.extremum_other_point')))


@practice_kind('K547')
def ap6_interval(tier):
    while True:
        k = random.choice((1, -1))
        r = random.randint(-2, 1)
        s_ = r + random.randint(1, 3)
        c = random.randint(-5, 5)
        f = C6._cubic(k, r, s_, c)
        lo, hi = r - random.randint(1, 2), s_ + random.randint(1, 2)
        ask = random.choice(('greatest', 'least'))
        cands = {x: f.subs(X, x) for x in (lo, r, s_, hi)}
        best = max(cands.values()) if ask == 'greatest' else min(cands.values())
        local = cands[r if (k > 0) == (ask == 'greatest') else s_]
        if best != local:
            break
    q = rf"Find the {ask} value of \(f(x) = {tex(f)}\) for \({lo}\leq x\leq {hi}\)."
    s = (rf"\(f'(x) = 0\) at \(x = {r}\) and \(x = {s_}\). Compare \(f\) there and at the ends: "
         + ', '.join(rf"\(f({x}) = {v}\)" for x, v in cands.items()) + rf". The {ask} is \({best}\).")
    record('m67_s63_interval', ask=ask, lo=lo, hi=hi, **_pcoef(f), derived=_small(*_pcoef(f).items()))
    return _num(best, 'Compare f at the stationary points and at the two ends of the interval.', 3,
                [(local, 'k67.interval_ends_missed')], q, s)


@practice_kind('K548')
def ap6_optimise(tier):
    return C6.da6_optimise(tier)


_MODEL_CTX = (
    ('C(x)', 'the cost, in euros, of making x bikes', 'cost', 'euros', 'bike', 'x'),
    ('P(t)', 'the population of a town t years after 2020', 'population', 'people', 'year', 't'),
    ('h(t)', 'the height of a plant, in cm, t days after it is planted', 'height', 'cm', 'day', 't'),
    ('V(t)', 'the value of a painting, in euros, t years after it was bought', 'value', 'euros', 'year', 't'),
)


@mcq_kind('K549')
def ap6_meaning(tier):
    ctx = random.choice(_MODEL_CTX)
    at = random.choice((3, 5, 10, 50))
    # costs and plants only grow; a population or a painting's value may also fall
    ups, downs = (4, 8, 25, 120), (-3, -15, -40)
    val = random.choice(ups if ctx[2] in ('cost', 'height') else ups + downs)
    return _rate_mcq(ctx, at, val)


@practice_kind('K550')
def ap6_steepest(tier):
    if tier == I_:
        a, b = random.choice((F(-1, 200), F(-1, 100), F(1, 400))), random.choice((F(1, 5), F(1, 10), F(3, 10)))
        x0 = random.choice((10, 20, 30))
        f = _R(a) * X ** 2 + _R(b) * X
        v = (2 * a * x0 + b) * 100
        q = (rf"The height of a road is \(h(x) = {tex(f)}\) metres, \(x\) metres along it. Find its "
             rf"gradient at \(x = {x0}\) as a percentage.")
        s = rf"\(h'(x) = {tex(sp.diff(f, X))}\), so \(h'({x0}) = {_dec(v / 100)}\): a gradient of \({_dec(v)}\%\)."
        if v == 0:
            return ap6_steepest(tier)
        record('m67_s63_steepest', form='percent', a=frac_key(a), b=frac_key(b), at=x0, derived=('a', 'b'))
        return _num(v, 'The gradient is h′(x); as a percentage, multiply by 100.', 2, [(v / 100, 'k67.percent_not_100')], q, s)
    while True:
        p = random.randint(-2, 3)
        q0 = random.randint(-5, 5)
        if 3 * p * p + q0 > 0:          # the greatest gradient f'(p) is positive: the graph does go up there
            break
    f = -X ** 3 + 3 * p * X ** 2 + q0 * X
    q = rf"At which \(x\) is the graph of \(f(x) = {tex(f)}\) steepest going up (where \(f'\) is greatest)?"
    fp = sp.diff(f, X)
    s = (rf"\(f'(x) = {tex(fp)}\) is a parabola that opens downwards; it is greatest at its vertex, "
         rf"\(x = -\dfrac{{b}}{{2a}} = -\dfrac{{{6 * p}}}{{2\times(-3)}} = {p}\) (there \(f'({p}) = {3 * p * p + q0} > 0\)).")
    record('m67_s63_steepest', form='steepest', p2=3 * p, p1=q0, derived=_small(('p2', 3 * p), ('p1', q0)))
    zs = [z for z in sp.solve(fp, X) if z.is_real and z.is_rational]
    top = max(zs) if zs else None
    return _num(p, "Steepest going up: where f′ is greatest, at the vertex of the parabola y = f′(x).", 3,
                [(top, 'k67.steepest_highest')], q, s)


_METHODS = {'tangent': 'The tangent: y = f′(a)(x − a) + f(a)', 'sign': 'The sign of f′(x)',
            'extrema': 'Solve f′(x) = 0 and check the sign of f′ on each side',
            'ends': 'Compare f at the stationary points and at the ends of the interval'}
_METHOD_Q = (
    ('Find the equation of the line that touches the graph at x = 2.', 'tangent'),
    ('Find the x-values for which the function is increasing.', 'sign'),
    ('Find the local maximum and minimum points of the graph.', 'extrema'),
    ('Find the greatest value of the function for 0 ≤ x ≤ 5.', 'ends'),
    ('Estimate f(2.1) from f(2) and f′(2).', 'tangent'),
    ('Is the profit going down after 3 months?', 'sign'),
    ('Find the turning points of the path of a ball.', 'extrema'),
    ('Find the lowest temperature between 6 a.m. and 6 p.m.', 'ends'),
)


@mcq_kind('K551')
def ap6_method(tier):
    qtext, right = random.choice(_METHOD_Q)
    notes = {}
    if right == 'ends':
        notes[_METHODS['extrema']] = 'k67.method_ends_missed'
    if right == 'extrema':
        notes[_METHODS['ends']] = None
    o, letter = _fixed_options(list(_METHODS.values()), _METHODS[right], {k: v for k, v in notes.items() if v})
    q = f"Which method answers this question? <em>{qtext}</em>"
    why = {'tangent': 'A line that touches the graph, or an estimate near a point: the tangent.',
           'sign': 'Increasing or decreasing: the sign of the derivative.',
           'extrema': 'Turning points: where f′(x) = 0, with the change of sign.',
           'ends': 'The greatest or least value on an interval: the stationary points and the two ends.'}[right]
    s = f"{why} Answer: <strong>{letter}</strong>"
    record('m67_s63_method', qtype=right)
    return q, s, 'Match the words of the question: touches, increasing, turning points, on an interval.', 1, o, letter


@practice_kind('K552')
def ap6_given_slope(tier):
    return C6.dv6_given_slope(tier)


# =====================================================================================================================
# 3p_periodic_models
# =====================================================================================================================

_KEY_F = ((0, 1), (1, 6), (1, 4), (1, 3), (1, 2), (1, 1), (3, 2), (2, 1))
_KEY_I = ((2, 3), (3, 4), (5, 6), (7, 6), (4, 3), (5, 4), (5, 3), (7, 4), (11, 6))


@practice_kind('K553')
def pm6_key_values(tier):
    fn = 'sin' if tier == F_ else random.choice(('sin', 'cos'))
    p, qd = random.choice(_KEY_F if tier == F_ else _KEY_I)
    ang = sp.pi * sp.Rational(p, qd)
    v = sp.simplify({'sin': sp.sin, 'cos': sp.cos}[fn](ang))
    other = sp.simplify({'sin': sp.cos, 'cos': sp.sin}[fn](ang))
    q = rf"Find the exact value of \(\{fn}\left({sp.latex(ang)}\right)\)."
    s = (rf"On the unit circle, \({sp.latex(ang)}\) is a key angle"
         + ('' if tier == F_ else ' in another quadrant: use the reference angle and the sign of that quadrant')
         + rf": \(\{fn}\left({sp.latex(ang)}\right) = {sp.latex(v)}\).")
    record('m67_s63_key_values', fn=fn, p=p, q=qd, derived=('p', 'q'))
    slips = []
    if tier != F_ and v != 0:
        slips.append((key(-v), 'k67.trig_sign_quadrant'))   # first: when |sin| = |cos| the sign is the likely slip
    slips.append((key(other), 'k67.sin_cos_swapped'))
    return practice(q, s, 'Use the unit circle: sin is the height, cos the across, with the sign of the quadrant.', 1,
                    key(v), atype='exact_value', fmt='e.g. √3/2', answer_slips=_slips(*[(k_, n) for k_, n in slips
                                                                                     if k_ != key(v)]))


@practice_kind('K554')
def pm6_amplitude(tier):
    a = random.choice((2, 3, 4, 5, -2, -3)) if tier == I_ else random.choice((2, 3, 4, 5))
    d = random.choice([v for v in (1, 2, -1, 3, 5, -2) if v != abs(a)])     # d = |a| would hide the swap slip
    b = random.choice((1, 2, 3)) if tier == I_ else 1
    fn = random.choice(('sin', 'cos'))
    arg = 'x' if b == 1 else f'{b}x'
    ask = random.choice(('amplitude', 'midline'))
    q = rf"For \(y = {a}\{fn} {arg}{d:+d}\), find the {'amplitude' if ask == 'amplitude' else 'value d of the midline y = d'}."
    if ask == 'amplitude':
        v = abs(a)
        s = rf"The amplitude is the size of the number in front: \(|{a}| = {v}\) (the graph goes \({v}\) above and below the midline)."
        slips = [(a if a < 0 else None, 'k67.amplitude_negative'), (d, 'k67.amplitude_midline_swapped')]
    else:
        v = d
        s = rf"The number added at the end moves the graph up or down: the midline is \(y = {d}\)."
        slips = [(abs(a), 'k67.amplitude_midline_swapped')]
    record('m67_s63_amplitude', ask=ask, fn=fn, a=a, b=b, d=d, derived=_small(('b', b)))
    return _num(v, 'In y = a·sin(bx) + d: the amplitude is |a|, the midline y = d.', 1, slips, q, s)


@practice_kind('K555')
def pm6_period(tier):
    fn = random.choice(('sin', 'cos'))
    if tier == F_:
        b = F(random.choice((2, 3, 4, 5, 6)))
    elif tier == I_:
        b = random.choice((F(1, 2), F(1, 3), F(2, 3), F(3, 2), F(1, 4)))
    else:
        b = random.choice((F(-2), F(-1, 2), F(3, 4), F(-3), F(5, 2)))
    c = 0 if tier != D_ else random.choice((1, -2, 3))
    top = 'x' if abs(b.numerator) == 1 else f'{abs(b.numerator)}x'
    bt = ('-' if b < 0 else '') + (rf"\frac{{{top}}}{{{b.denominator}}}" if b.denominator != 1 else top)
    arg = bt + (f'{c:+d}' if c else '')
    period = F(2) / abs(b)
    q = rf"Find the period of \(y = \{fn}\left({arg}\right)\). Give it as a multiple of \(\pi\)."
    s = rf"The period is \(\dfrac{{2\pi}}{{|b|}}\) with \(b = {frac_tex(b)}\): \({frac_tex(period)}\pi\)."
    record('m67_s63_period', fn=fn, b=frac_key(b), c=c, derived=('c',))
    return practice(q, s, 'Period = 2π/|b|, where b is the number in front of x.', 1, frac_key(period),
                    atype='pi_multiple', fmt='e.g. 2/3',
                    answer_slips=_slips(*[(frac_key(v), n) for v, n in ((2 * abs(b), 'k67.period_times'),)
                                          if v != period]))


@practice_kind('K556')
def pm6_phase(tier):
    a, b, d = random.choice((2, 3, 4)), random.choice((1, 2, 3)), random.choice((0, 1, -2, 5))
    c = random.choice((1, 2, -1, -3, F(1, 2)))
    if tier == D_ and b == 1:
        b = random.choice((2, 3))
    if tier == I_ or b == 1:
        arg = 'x' + ('-' if c > 0 else '+') + _dec(abs(F(c)))
        inner = arg if b == 1 else rf"{b}\left({arg}\right)"
        form = 'factored'
        e = None
    else:
        e = b * F(c)
        inner = rf"{b}x" + ('-' if e > 0 else '+') + _dec(abs(e))
        form = 'expanded'
    q = (rf"The graph of \(y = {a}\sin\left({inner}\right){'' if not d else f'{d:+d}'}\) is the graph of \(y = {a}\sin "
         rf"{'x' if b == 1 else f'({b}x)'}{'' if not d else f'{d:+d}'}\) moved sideways by \(c\) (to the right when "
         rf"\(c > 0\)). Find \(c\).")
    if form == 'factored':
        s = rf"\(\sin(b(x-c))\): the bracket is \(({'x' + ('-' if c > 0 else '+') + _dec(abs(F(c)))})\), so \(c = {_dec(c)}\)."
        slips = [(-F(c), 'k67.phase_sign')]
    else:
        s = (rf"Take \({b}\) out of the bracket: \({inner} = {b}\left(x{'-' if c > 0 else '+'}{_dec(abs(F(c)))}\right)\), so "
             rf"\(c = {_dec(c)}\).")
        slips = [(e, 'k67.phase_not_factored'), (-F(c), 'k67.phase_sign')]
    record('m67_s63_phase', form=form, b=b, c=frac_key(F(c)), e=_num_key(e) if e is not None else '',
           derived=(('b',) if b == 1 else ()) + (('c',) if form == 'expanded' else ()))
    return _num(c, 'Write the bracket as b(x − c): c is the shift, to the right when c > 0.', 2, slips, q, s)


@practice_kind('K557')
def pm6_fit(tier):
    d = random.choice((10, 12, 15, 20, 5))
    a = random.choice((2, 3, 4, 5, 6))
    P = random.choice((12, 24, 10, 20))
    tmax = random.choice((2, 3, 4, 5, 6))
    M, m = d + a, d - a
    tmin = tmax + F(P, 2)
    # intermediate: a or d (the heights); difficult: b or c (the times: the period first)
    ask = random.choice(('a', 'd')) if tier == I_ else random.choice(('b', 'c'))
    q = (rf"A quantity follows \(y = a\sin\left(b(t-c)\right)+d\). Its maximum, \({M}\), is at \(t = {tmax}\) and the next "
         rf"minimum, \({m}\), at \(t = {_dec(tmin)}\). Find \({ask}\)" + (r' (with \(0\leq c < \) the period)' if ask == 'c' else '')
         + (r' (exactly, with \(b>0\))' if ask == 'b' else '') + '.')
    c = (tmax - F(P, 4)) % P
    v = {'a': F(M - m, 2), 'd': F(M + m, 2), 'c': c, 'b': None}[ask]
    s = {'a': rf"\(a = \dfrac{{\max-\min}}{{2}} = \dfrac{{{M}-{m}}}{{2}} = {a}\).",
         'd': rf"\(d = \dfrac{{\max+\min}}{{2}} = \dfrac{{{M}+{m}}}{{2}} = {d}\).",
         'b': (rf"From a maximum to the next minimum is half a period: \({_dec(tmin)}-{tmax} = {_dec(F(P, 2))}\), so the "
               rf"period is \({P}\). Then \(b = \dfrac{{2\pi}}{{\text{{period}}}} = \dfrac{{2\pi}}{{{P}}} = "
               rf"{tex(2 * sp.pi / P)}\)."),
         'c': (rf"Half a period is \({_dec(tmin)}-{tmax} = {_dec(F(P, 2))}\), so the period is \({P}\). A sine curve reaches its "
               rf"maximum a quarter period after \(c\): \(c = {tmax}-{_dec(F(P, 4))} = {_dec(tmax - F(P, 4))}\)"
               + (rf". That is below 0, so add a period: \(c = {_dec(c)}\)." if c != tmax - F(P, 4) else '.'))}[ask]
    record('m67_s63_fit', M=M, m=m, tmax=tmax, tmin=_num_key(tmin), ask=ask)
    hint = 'a = (max − min)/2, d = (max + min)/2; the maximum is a quarter period after c; b = 2π/period.'
    if ask == 'b':
        b = 2 * sp.pi / P
        return practice(q, s, hint, 3, key(b), atype='exact_value', fmt='e.g. π/6',
                        answer_slips=_slips((key(4 * sp.pi / P), 'k67.period_half_read'),
                                            (key(sp.Rational(P)), 'k67.b_is_period')))
    slips = {'a': [(M - m, 'k67.amplitude_full_range')], 'd': [(F(M - m, 2), 'k67.midline_half_range')],
             'c': [(tmax, 'k67.phase_at_max')]}[ask]
    return practice(q, s, hint, 2 if ask in 'ad' else 3, key(sp.Rational(v.numerator, v.denominator)),
                    atype='exact_value', fmt='e.g. 7/2',
                    answer_slips=_slips(*[(key(sp.Rational(F(w).numerator, F(w).denominator)), n) for w, n in slips
                                          if F(w) != v]))


@practice_kind('K558')
def pm6_use(tier):
    a, d = random.choice((2, 3, 4, 5)), random.choice((10, 12, 15, 20))
    P = random.choice((12, 24, 10))
    b = 2 * math.pi / P
    c = random.choice((0, 1, 2, 3)) if tier != F_ else 0
    if tier == D_:
        t = c + P / 4
        v = t
        q = (rf"A model is \(y = {a}\sin\left(\dfrac{{2\pi}}{{{P}}}(t-{c})\right)+{d}\). Find the first time \(t > 0\) when "
             rf"\(y\) is greatest, to 3 significant figures.").replace('(t-0)', 't')
        s = rf"The maximum is a quarter period after \(c\): \(t = {c}+\dfrac{{{P}}}{{4}} = {sig3(v)}\)."
        slips = [(c, 'k67.phase_at_max')] if c else []
        record('m67_s63_use', ask='max', a=a, P=P, c=c, d=d, derived=('a', 'd'))
    else:
        t = random.choice([v_ for v_ in (1, 2, 5, 7, 9) if v_ != c])         # t = c gives y = d with no work
        v = a * math.sin(b * (t - c)) + d
        q = (rf"A model is \(y = {a}\sin\left(\dfrac{{2\pi}}{{{P}}}(t-{c})\right)+{d}\) (radians). Find \(y\) at \(t = {t}\), "
             rf"to 3 significant figures.").replace('(t-0)', 't')
        s = rf"Put \(t = {t}\) in, with the GDC in radians: \(y\approx {sig3(v)}\)."
        wrong = a * math.sin(math.radians(b * (t - c))) + d
        slips = [(wrong, 'k67.calc_degrees')]
        record('m67_s63_use', ask='value', a=a, P=P, c=c, d=d, t=t, derived=('c',) if c == 0 else ())
    return _gdc(v, 'Use radians on the GDC; the maximum of a sine model is a quarter period after c.', 2, slips, q, s,
                fmt='e.g. 13.5')


@practice_kind('K559')
def pm6_above_level(tier):
    a, d = random.choice((2, 3, 4, 5)), random.choice((10, 12, 15))
    P = random.choice((12, 24, 10))
    L = d + random.choice((-1, 1)) * random.randint(1, a - 1)
    u = (L - d) / a
    frac = (math.pi - 2 * math.asin(u)) / (2 * math.pi)
    v = P * frac
    q = (rf"A model is \(y = {a}\sin\left(\dfrac{{2\pi}}{{{P}}}t\right)+{d}\). For how long in one period is \(y\) above "
         rf"\({L}\)? Give the time to 3 significant figures.")
    s = (rf"Solve \(y = {L}\) with the GDC (intersect) to find the two times in one period, and subtract them; the curve "
         rf"is above \({L}\) for about \({sig3(v)}\) of the \({P}\) time units.")
    record('m67_s63_above_level', a=a, P=P, d=d, L=L)
    return _gdc(v, 'Find where the curve crosses the level in one period (GDC intersect) and take the time between.', 3,
                [(P / 2, 'k67.above_level_half')], q, s, fmt='e.g. 7.65')


def _wave(shape, lo, hi, P, x0=-6, x1=6):
    pts = []
    t = x0
    while t <= x1 + 1e-9:
        ph = ((t % P) + P) % P / P
        if shape == 'saw':
            y = lo + (hi - lo) * ph
        elif shape == 'tri':
            y = lo + (hi - lo) * (2 * ph if ph < 0.5 else 2 - 2 * ph)
        else:
            y = hi if ph < 0.5 else lo
        pts.append((t, y))
        t += P / 40
    return pts


def wave_text(amp, period):
    return f'Amplitude {_dec(amp)}, period {_dec(period)}'


@mcq_kind('K560')
def pm6_other_periodic(tier):
    shape = random.choice(('tri', 'square', 'saw'))
    lo = random.randint(-3, 0)
    hi = lo + random.choice((2, 4, 6))
    P = random.choice((2, 3, 4))
    amp = F(hi - lo, 2)
    right = wave_text(amp, P)
    wrong = {wave_text(hi - lo, P): 'k67.amplitude_full_range', wave_text(amp, F(P, 2)): 'k67.period_half_read',
             wave_text(amp, 2 * P): None}
    texts = _shuffled([right] + [w for w in wrong if w != right][:3])
    o, letter = _fixed_options(texts, right, {w: n for w, n in wrong.items() if n})
    svg = graph_svg([_wave(shape, lo, hi, P)], -6, 6, lo - 1, hi + 1, aria='A periodic graph that is not a sine curve')
    q = f"Which amplitude and period does this periodic graph have?{svg}"
    s = (rf"The graph goes from \({lo}\) up to \({hi}\): the amplitude is half of that, \({_dec(amp)}\). It repeats every "
         rf"\({P}\) units: the period is \({P}\). Answer: <strong>{letter}</strong>")
    record('m67_s63_wave', lo=lo, hi=hi, P=P, derived=('lo', 'hi', 'P'))
    return q, s, 'Amplitude: half the distance from the lowest to the highest value. Period: the length of one repeat.', \
        1, o, letter
