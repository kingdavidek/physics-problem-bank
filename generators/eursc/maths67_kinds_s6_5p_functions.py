"""European School maths S6 5P, functions: the first-wave kinds (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 4a).

5p_functions_domain_range (K312-K317), 5p_function_properties (K319-K323), 5p_combining_functions (K326-K330),
5p_inverse_functions (K333-K336), 5p_graph_transformations (K340-K346) and 5p_rational_functions (K349-K352). Every
computed kind records the numbers its question shows with ``record('m67_s6_...')``;
``scripts/gcse_verify/solvers_eursc67_s6_functions.py`` works the answer and every named slip out again from them.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as F

import sympy as sp

from generators.eursc.maths67_kinds import mcq_kind, practice_kind
from generators.eursc.maths67_kinds_s6_tools import graph_svg, sample
from generators.eursc.maths67_kinds_s7_3p_analysis import _num_key, _num_tex
from generators.eursc.maths67_kinds_s7_5p_analysis import _fixed_options, _lin, _slips
from generators.eursc.maths67_kinds_tools import (
    D_, F_, I_, NONUNIT, X, frac_key, frac_tex, fx, ivl, ivl_tex, key, par, set_key, set_tex, solve_set, tex,
)
from generators.eursc.maths_kinds_common import practice
from generators.shared.verify_hook import record

_FMT_SET = 'e.g. [−2, 3[ U ]3, +∞['
_REL = {'>': lambda e: e > 0, '<': lambda e: e < 0, '>=': lambda e: e >= 0, '<=': lambda e: e <= 0}
_REL_TEX = {'>': '>', '<': '<', '>=': r'\geq', '<=': r'\leq'}
_REL_FLIP = {'>': '<', '<': '>', '>=': '<=', '<=': '>='}


def _domain(f):
    from sympy.calculus.util import continuous_domain
    return continuous_domain(f, X, sp.Reals)


def _set_slip(s, note, key_):
    """A set slip as [key, note], or None when it equals the key (or has no key: an isolated point)."""
    try:
        k = set_key(s)
    except ValueError:
        return None
    return None if k == key_ else (k, note)


def _shuffled(items):
    items = list(items)
    random.shuffle(items)
    return items


# =====================================================================================================================
# 5p_functions_domain_range
# =====================================================================================================================

def _pairs_tex(pairs):
    return r'\(\{' + r',\,'.join(rf'({a},\,{b})' for a, b in pairs) + r'\}\)'


@mcq_kind('K312')
def fd6_is_function(tier):
    c, k, r = random.randint(1, 6), random.choice((2, 3, 4, 5)), random.choice((2, 3, 4, 5))
    xs = random.sample(range(-3, 6), 4)
    if tier == I_:
        return _is_function_graph()
    good = [rf"\(y = x^2-{c}\)", rf"\(y = \sqrt{{x+{c}}}\)", rf"\(y = \dfrac{{{k}}}{{x-{c}}}\)",
            _pairs_tex([(x, random.choice((1, 2, 3))) for x in sorted(xs)])]
    if tier == D_:
        return _is_function_implicit(c, k, r)
    twice = sorted(xs[:3])
    bad_list = [(x, random.randint(-2, 6)) for x in twice]
    y2 = bad_list[1][1] + random.choice((1, 2, 3))
    bad_list.append((twice[1], y2))
    bad_list.sort()
    bad = {_pairs_tex(bad_list): 'k67.func_x_twice', rf"\(y^2 = x+{c}\)": 'k67.func_two_y',
           rf"\(x^2+y^2 = {r * r}\)": 'k67.func_two_y', rf"\(x = y^2-{c}\)": 'k67.func_two_y'}
    right = random.choice(good)
    wrong = [_pairs_tex(bad_list)] + random.sample([t for t in bad if t != _pairs_tex(bad_list)], 2)
    texts = _shuffled([right] + wrong)
    o, letter = _fixed_options(texts, right, {t: bad[t] for t in wrong})
    q = r"Which of these defines \(y\) as a function of \(x\)?"
    s = (r"A list of pairs is a function when no \(x\)-value appears twice with different \(y\)-values; an equation is a "
         r"function when each \(x\) gives only one \(y\). " + rf"Only {right} does this. "
         + r"The others fail: a repeated \(x\) in the list, or an \(x\) that gives two values of \(y\) (\(+\) and \(-\)). "
         + f"Answer: <strong>{letter}</strong>")
    record('m67_s6_is_function', level=tier)
    return q, s, 'Check whether one x can give two different values of y.', 1, o, letter


def _turn(pts):
    return [(y, x) for x, y in pts]


# the graph of each relation (the equation is recorded, so that the checker reads it, not the name)
_REL_GRAPHS = {
    'parab': ('y=x^2-3', lambda: [sample(lambda x: x * x - 3, -2.6, 2.6)]),
    'cubic': ('y=x^3-3x', lambda: [sample(lambda x: x ** 3 - 3 * x, -2.1, 2.1)]),
    'hyper': ('y=2/x', lambda: [sample(lambda x: 2 / x, -4, -0.5), sample(lambda x: 2 / x, 0.5, 4)]),
    'root': ('y=sqrt(x+3)', lambda: [sample(lambda x: (x + 3) ** 0.5, -3, 4)]),
    'circle': ('x^2+y^2=9', lambda: [[(3 * math.cos(t / 60 * math.pi), 3 * math.sin(t / 60 * math.pi))
                                       for t in range(121)]]),
    'side_parab': ('x=y^2-3', lambda: [_turn(sample(lambda y: y * y - 3, -2.6, 2.6))]),
    'side_cubic': ('x=y^3-3y', lambda: [_turn(sample(lambda y: y ** 3 - 3 * y, -2.1, 2.1))]),
    'ellipse': ('x^2/9+y^2/4=1', lambda: [[(3 * math.cos(t / 60 * math.pi), 2 * math.sin(t / 60 * math.pi))
                                           for t in range(121)]]),
}


def _is_function_graph():
    from generators.eursc.maths67_kinds_s6_tools import panels_svg
    right = random.choice(('parab', 'cubic', 'hyper', 'root'))
    shapes = [right] + random.sample(('circle', 'side_parab', 'side_cubic', 'ellipse'), 3)
    random.shuffle(shapes)
    texts = [f'Graph {n + 1}' for n in range(4)]
    right_text = texts[shapes.index(right)]
    notes = {t: 'k67.func_vertical_line' for t in texts if t != right_text}
    o, letter = _fixed_options(texts, right_text, notes)
    svg = panels_svg([_REL_GRAPHS[n][1]() for n in shapes], -4, 4, -4, 4, x_step=1, y_step=1,
                     aria='Four graphs numbered 1 to 4, each showing one curve')
    q = rf"Which graph shows \(y\) as a function of \(x\)?{svg}"
    s = (rf"Use vertical lines (the vertical line test): in {right_text} every vertical line meets the curve at most "
         r"once, so each \(x\) gives only one \(y\). In each of the other graphs some vertical line meets the curve "
         r"twice: one \(x\) with two values of \(y\). " + f"Answer: <strong>{letter}</strong>")
    record('m67_s6_is_function', level=I_, form='graph', **{f'g{n + 1}': _REL_GRAPHS[sh][0] for n, sh in enumerate(shapes)})
    return q, s, 'Imagine vertical lines: can one of them meet the curve twice?', 2, o, letter


def _is_function_implicit(c, k, r):
    good = {rf"\(x = y^3+{c}\)": rf"y = \sqrt[3]{{x-{c}}}", rf"\(y^3 = x-{c}\)": rf"y = \sqrt[3]{{x-{c}}}",
            rf"\(x+{k}y = {c}\)": rf"y = \dfrac{{{c}-x}}{{{k}}}"}
    bad = {rf"\(y^2 = x+{c}\)": rf"y = \pm\sqrt{{x+{c}}}", rf"\(x^2+y^2 = {r * r}\)": rf"y = \pm\sqrt{{{r * r}-x^2}}",
           rf"\(x = y^2-{c}\)": rf"y = \pm\sqrt{{x+{c}}}", rf"\(x^2-y^2 = {r * r}\)": rf"y = \pm\sqrt{{x^2-{r * r}}}"}
    right = random.choice(sorted(good))
    wrong = random.sample(sorted(bad), 3)
    texts = _shuffled([right] + wrong)
    o, letter = _fixed_options(texts, right, {t: 'k67.func_two_y' for t in wrong})
    q = r"Which of these equations defines \(y\) as a function of \(x\)?"
    others = '; '.join(rf"{t} gives \({bad[t]}\)" for t in wrong)
    s = (rf"Rewrite each equation with \(y\) on its own. {right} gives \({good[right]}\): one \(y\) for each \(x\), "
         rf"so it is a function. The others give two values of \(y\) (\(+\) and \(-\)) for some \(x\): {others}. "
         + f"Answer: <strong>{letter}</strong>")
    record('m67_s6_is_function', level=D_)
    return q, s, 'Solve each equation for y: does one x give one y, or two?', 2, o, letter


@practice_kind('K313')
def fd6_evaluate(tier):
    if tier == F_:
        p, q_, r = random.choice((1, 2, 3, -1, -2)), random.randint(-6, 6), random.randint(-9, 9)
        a = random.choice((-1, -2, -3, -4, -5, 2, 3))
        val = p * a * a + q_ * a + r
        f_tex = tex(p * X ** 2 + q_ * X + r)
        q = rf"\(f(x) = {f_tex}\). Find \(f({a})\)."
        sub = f_tex.replace('x', f'({a})')
        s = rf"Replace every \(x\) by \(({a})\), in brackets: \(f({a}) = {sub} = {val}\)."
        record('m67_s6_evaluate', form='quad', p=p, q=q_, r=r, a=a)
        slips = _slips((str(-p * a * a + q_ * a + r), 'k67.square_negative')) if a < 0 else []
        return practice(q, s, 'Replace every x by the number in brackets, then work it out.', 1, str(val),
                        atype='number', answer_slips=slips)
    while True:
        p, q_, r, t = random.choice(NONUNIT), random.randint(-9, 9), random.choice((1, 2, 3)), random.randint(-6, 6)
        a = random.randint(-5, 5)
        if r * a + t != 0 and (p * a + q_) != 0:
            break
    val = F(p * a + q_, r * a + t)
    f_tex = rf"\dfrac{{{_lin(p, q_)}}}{{{_lin(r, t)}}}"
    q = rf"\(f(x) = {f_tex}\). Find \(f({a})\). Give an exact value."
    s = (rf"\(f({a}) = \dfrac{{{p}\times({a}){q_:+d}}}{{{r}\times({a}){t:+d}}} = \dfrac{{{p * a + q_}}}{{{r * a + t}}}"
         rf" = {frac_tex(val)}\).")
    record('m67_s6_evaluate', form='frac', p=p, q=q_, r=r, t=t, a=a)
    return practice(q, s, 'Replace every x by the number in brackets, then work out the top and the bottom.', 1,
                    _num_key(val), atype='fraction')


def _quad_val(a, h, k, x):
    return a * (x - h) ** 2 + k


@practice_kind('K314')
def fd6_domain_graph(tier):
    while True:
        if tier == F_:
            form, ask = 'line', 'domain'
            m, c = random.choice((1, -1, 2, -2, F(1, 2), F(-1, 2))), random.randint(-3, 3)
            x1 = random.randint(-5, 0)
            x2 = random.randint(x1 + 2, 5)
            if m.denominator == 2 if isinstance(m, F) else False:
                x1, x2 = x1 - x1 % 2, x2 - x2 % 2
            fn = lambda x, m=m, c=c: m * x + c          # noqa: E731
            pars = {'m': str(m), 'c': c}
        else:
            form = 'quad'
            ask = random.choice(('domain', 'range')) if tier == I_ else 'range'
            a, h, k = random.choice((1, -1)), random.randint(-2, 2), random.randint(-3, 3)
            x1, x2 = h - random.randint(1, 3), h + random.randint(1, 3)
            if tier == D_ and random.random() < 0.5:
                x1 = h + random.choice((0, 1)) if random.random() < 0.5 else x1
            fn = lambda x, a=a, h=h, k=k: _quad_val(a, h, k, x)  # noqa: E731
            pars = {'a': a, 'h': h, 'k': k}
        y1, y2 = F(fn(x1)), F(fn(x2))
        if x1 >= x2 or y1 == y2 or max(abs(y1), abs(y2)) > 9:
            continue
        c1, c2 = random.choice((True, False)), random.choice((True, False))
        if tier == D_ and c1 and c2:
            continue
        break
    cand = [(y1, c1), (y2, c2)]
    if form == 'quad' and x1 < h < x2:
        cand.append((F(k), True))
    lo, hi = min(v for v, _ in cand), max(v for v, _ in cand)
    lo_c = any(c for v, c in cand if v == lo)
    hi_c = any(c for v, c in cand if v == hi)
    if ask == 'domain':
        want, swap = (x1, x2, c1, c2), (lo, hi, lo_c, hi_c)
    else:
        want, swap = (lo, hi, lo_c, hi_c), (x1, x2, c1, c2)
    key_ = ivl(*want)
    ys = [float(y1), float(y2)] + ([float(k)] if form == 'quad' else [])
    y_lo, y_hi = min(min(ys) - 1, -1), max(max(ys) + 1, 1)
    pts = sample(fn, x1, x2, 120)
    svg = graph_svg([pts], -6, 6, int(y_lo), int(y_hi) + 1, dots=[(x1, float(y1), c1), (x2, float(y2), c2)],
                    y_step=1 if y_hi - y_lo <= 14 else 2, aria='The graph of f between two end points')
    q = (rf"The graph of \(f\) is drawn below. A filled dot is part of the graph; an open circle is not. "
         rf"Write the {ask} of \(f\) as an interval.{svg}")
    if ask == 'domain':
        s = (rf"Read the \(x\)-values from the leftmost to the rightmost point: from \({x1}\) "
             rf"({'filled' if c1 else 'open'}) to \({x2}\) ({'filled' if c2 else 'open'}). The domain is \({ivl_tex(*want)}\).")
    else:
        s = (rf"Read the heights from the lowest to the highest point of the graph: the lowest is \({_num_tex(lo)}\) "
             rf"({'reached' if lo_c else 'not reached: open circle'}), the highest \({_num_tex(hi)}\) "
             rf"({'reached' if hi_c else 'not reached: open circle'}). The range is \({ivl_tex(*want)}\).")
    record('m67_s6_domain_graph', form=form, ask=ask, x1=x1, x2=x2, c1=int(c1), c2=int(c2), **pars,
           derived=('x1', 'x2', 'c1', 'c2') + tuple(pars))
    slips = [(ivl(*swap), 'k67.range_domain_swapped' if ask == 'range' else 'k67.domain_range_swapped')]
    opened = [(want[0], want[1], True, want[3]), (want[0], want[1], want[2], True)]
    for alt, closed in zip(opened, (want[2], want[3])):
        if not closed:
            slips.append((ivl(*alt), 'k67.open_end_closed'))
    slips = _slips(*[(v, n) for v, n in slips if v != key_])
    return practice(q, s, 'Domain: the x-values, read along the x-axis. Range: the y-values the graph reaches.', 1,
                    key_, atype='interval', fmt=_FMT_SET, answer_slips=slips)


@practice_kind('K315')
def fd6_domain_formula(tier):
    if tier == F_:
        a, b = random.choice((1, 2, 3, -1, -2, -3)), random.randint(-9, 9)
        f, form = sp.sqrt(a * X + b), 'root'
        f_tex = rf"\sqrt{{{_lin(a, b)}}}"
        cond = rf"{_lin(a, b)}\geq 0"
        rec = {'a': a, 'b': b}
    elif tier == I_:
        a = random.randint(-5, 5)
        b = random.randint(-a + 1, -a + 8)
        f, form = sp.sqrt(X + a) / (X - b), 'root_quot'
        f_tex = rf"\dfrac{{\sqrt{{{_lin(1, a)}}}}}{{{_lin(1, -b)}}}"
        cond = rf"{_lin(1, a)}\geq 0\) and \({_lin(1, -b)}\neq 0"
        rec = {'a': a, 'b': b}
    else:
        form = random.choice(('inv_root', 'root_quot2'))
        if form == 'inv_root':
            a, b = random.choice((2, 3, -2, -3, 4, -4)), random.randint(-9, 9)
            f = 1 / sp.sqrt(a * X + b)
            f_tex = rf"\dfrac{{1}}{{\sqrt{{{_lin(a, b)}}}}}"
            cond = rf"{_lin(a, b)}> 0"
            rec = {'a': a, 'b': b}
        else:
            a, k = random.randint(1, 5), random.randint(1, 4)
            f = sp.sqrt(X + a) / (X ** 2 - k * k)
            f_tex = rf"\dfrac{{\sqrt{{{_lin(1, a)}}}}}{{x^2-{k * k}}}"
            cond = rf"{_lin(1, a)}\geq 0\) and \(x^2\neq {k * k}"
            rec = {'a': a, 'k': k}
    dom = _domain(f)
    key_ = set_key(dom)
    q = rf"Find the domain of \(f(x) = {f_tex}\). Write it as an interval or a union of intervals."
    s = (rf"The condition{'s are' if 'and' in cond else ' is'} \({cond}\). Keep the \(x\)-values that meet "
         rf"{'them all' if 'and' in cond else 'it'}: the domain is \({set_tex(dom)}\).")
    record('m67_s6_domain_formula', form=form, **rec, derived=('k',) if form == 'root_quot2' else ())
    slips = []
    end = dom.inf if dom.inf != -sp.oo else dom.sup
    if form in ('root', 'root_quot', 'root_quot2'):
        slips.append(_set_slip(dom - sp.FiniteSet(end), 'k67.domain_root_closed', key_))
    if form == 'inv_root':
        slips.append(_set_slip(dom + sp.FiniteSet(end), 'k67.domain_closed', key_))
    if form in ('root_quot', 'root_quot2'):
        slips.append(_set_slip(_domain(sp.sqrt(X + a)), 'k67.domain_pole_kept', key_))
    return practice(q, s, 'A square root needs what is under it to be ≥ 0; a bottom cannot be 0.', 2, key_,
                    atype='interval', fmt=_FMT_SET, answer_slips=_slips(*[sl for sl in slips if sl]))


@practice_kind('K316')
def fd6_range_formula(tier):
    from sympy.calculus.util import function_range
    if tier == F_:
        a, h, k = random.choice((1, -1, 2, -2, 3)), random.randint(-5, 5), random.randint(-6, 6)
        f, form = a * (X - h) ** 2 + k, 'vertex'
        lead = '' if a == 1 else '-' if a == -1 else str(a)
        f_tex = (rf"{lead}({_lin(1, -h)})^2" if h else rf"{lead}x^2") + (f'{k:+d}' if k else '')
        why = (rf"A square is never negative, so \(f(x)\) is {'at least' if a > 0 else 'at most'} \({k}\), the value at the "
               rf"vertex \(x = {h}\).")
        rec = {'a': a, 'h': h, 'k': k}
    elif tier == I_ and random.random() < 0.6:
        a, h, k = random.choice((1, -1)), random.randint(-5, 5), random.randint(-6, 6)
        f, form = sp.expand(a * (X - h) ** 2 + k), 'expanded'
        f_tex = tex(f)
        why = (rf"Complete the square: \(f(x) = {'' if a == 1 else '-'}({_lin(1, -h)})^2{k:+d}\), so the vertex is "
               rf"\(({h},\,{k})\) and \(f(x)\) is {'at least' if a > 0 else 'at most'} \({k}\).")
        rec = {'p2': a, 'p1': int(-2 * a * h), 'p0': int(a * h * h + k)}
    elif tier == I_:
        a, b = random.randint(-5, 5), random.randint(-6, 6)
        f, form = sp.sqrt(X - a) + b, 'root'
        f_tex = rf"\sqrt{{{_lin(1, -a)}}}{b:+d}" if b else rf"\sqrt{{{_lin(1, -a)}}}"
        why = rf"A square root is never negative and takes every value from 0 up, so \(f(x)\) takes every value from \({b}\) up."
        rec = {'a': a, 'b': b}
    else:
        form = random.choice(('hyper', 'expanded2'))
        if form == 'hyper':
            m, h, v = random.choice(NONUNIT), random.choice((-3, -2, -1, 1, 2, 3)), random.choice((-4, -3, -2, 2, 3, 4))
            f = m / (X - h) + v
            f_tex = rf"\dfrac{{{m}}}{{{_lin(1, -h)}}}{v:+d}"
            why = rf"\(\dfrac{{{m}}}{{{_lin(1, -h)}}}\) takes every value except 0, so \(f(x)\) takes every value except \({v}\)."
            rec = {'m': m, 'h': h, 'v': v}
        else:
            a, h = random.choice((2, -2)), F(random.choice((-5, -3, -1, 1, 3, 5)), 2)
            k = F(2 * random.randint(-5, 4) + 1, 2)
            f = sp.expand(a * (X - sp.Rational(h.numerator, h.denominator)) ** 2 + sp.Rational(k.numerator, k.denominator))
            f_tex = tex(f)
            why = (rf"Take {a} out and complete the square: the vertex is at \(x = {frac_tex(h)}\), where "
                   rf"\(f = {frac_tex(k)}\). So \(f(x)\) is {'at least' if a > 0 else 'at most'} \({frac_tex(k)}\).")
            rec = {'p2': a, 'p1': int(sp.Poly(f, X).all_coeffs()[1]), 'p0': int(sp.Poly(f, X).all_coeffs()[2])}
    rng = function_range(f, X, _domain(f))
    key_ = set_key(rng)
    q = rf"Find the range of \(f(x) = {f_tex}\). Write it as an interval or a union of intervals."
    s = f"{why} The range is \\({set_tex(rng)}\\)."
    record('m67_s6_range_formula', form=form, **rec)
    slips = []
    if form in ('vertex', 'expanded', 'expanded2'):
        top = rng.sup if rng.sup != sp.oo else rng.inf
        flipped = sp.Interval(top, sp.oo) if rng.sup != sp.oo else sp.Interval(-sp.oo, top)
        slips.append(_set_slip(flipped, 'k67.range_parabola_direction', key_))
        if form != 'expanded2':
            hx = rec.get('h', h)
            slips.append(_set_slip(sp.Interval(hx, sp.oo) if rng.sup == sp.oo else sp.Interval(-sp.oo, hx),
                                   'k67.range_vertex_x', key_))
    elif form == 'root':
        slips.append(_set_slip(sp.Interval(0, sp.oo), 'k67.range_forgot_shift', key_))
    else:
        slips.append(_set_slip(sp.Union(sp.Interval.open(-sp.oo, h), sp.Interval.open(h, sp.oo)),
                               'k67.range_asymptote_x', key_))
    return practice(q, s, 'Think of the shape of the graph: the vertex of a parabola, the starting point of a root graph, '
                    'the asymptote of a hyperbola.',
                    2, key_, atype='interval', fmt=_FMT_SET, answer_slips=_slips(*[sl for sl in slips if sl]))


@practice_kind('K317')
def fd6_model_domain(tier):
    form = random.choice(('rect', 'fence')) if tier == I_ else 'box'
    if form == 'rect':
        P = random.choice(range(12, 41, 2))
        top = F(P, 2)
        q = (rf"A rectangle has perimeter \({P}\) cm and one side \(x\) cm. Its area is \(A(x) = x({_num_tex(top)}-x)\). "
             rf"Find the domain of \(A\) in this context, as an interval.")
        conds = rf"\(x>0\) and \({_num_tex(top)}-x>0\)"
        rec = {'P': P}
        slips = []
    elif form == 'fence':
        L = random.choice(range(10, 61, 2))
        top = F(L, 2)
        q = (rf"A farmer has \({L}\) m of fence for three sides of a rectangular pen against a wall. The two sides "
             rf"at right angles to the wall are \(x\) m long, so the area is \(A(x) = x({L}-2x)\). "
             rf"Find the domain of \(A\) in this context, as an interval.")
        conds = rf"\(x>0\) and \({L}-2x>0\), so \(x<{_num_tex(top)}\)"
        rec = {'L': L}
        slips = []
    else:
        a, b = sorted(random.sample(range(8, 31, 2), 2))
        top = F(a, 2)
        q = (rf"Squares of side \(x\) cm are cut from the corners of a \({a}\) cm by \({b}\) cm sheet of card, and the "
             rf"sides are folded up to make an open box. Its volume is \(V(x) = x({a}-2x)({b}-2x)\). "
             rf"Find the domain of \(V\) in this context, as an interval.")
        conds = rf"\(x>0\), \({a}-2x>0\) and \({b}-2x>0\): the smaller side decides, \(x<{_num_tex(top)}\)"
        rec = {'a': a, 'b': b}
        slips = [(ivl(0, sp.Rational(b, 2)), 'k67.model_both_sides')]
    key_ = ivl(0, sp.Rational(top.numerator, top.denominator))
    s = rf"Every length must be positive: {conds}. The domain is \({ivl_tex(0, sp.Rational(top.numerator, top.denominator))}\)."
    record('m67_s6_model_domain', form=form, **rec)
    slips.append((ivl(0, sp.Rational(top.numerator, top.denominator), True, True), 'k67.model_end_included'))
    return practice(q, s, 'Write a condition for each length (it must be positive), then solve them together.', 2, key_,
                    atype='interval', fmt='e.g. ]0, 6[', answer_slips=_slips(*slips))


# =====================================================================================================================
# 5p_function_properties
# =====================================================================================================================

def _fac_tex(v, power=1):
    body = 'x' if v == 0 else rf"({_lin(1, -v)})"
    return body + (f'^{power}' if power != 1 else '')


@practice_kind('K319')
def fp6_zeros_sign(tier):
    rel = random.choice(('>', '<')) if tier != D_ else random.choice(('>=', '<='))
    while True:
        roots = random.sample(range(-5, 6), 3)
        if tier == F_:
            facs, lead = [(roots[0], 1), (roots[1], 1)], random.choice((1, -1))
        elif tier == I_:
            facs, lead = [(roots[0], 1), (roots[1], 2)], 1
        else:
            facs, lead = [(roots[0], 2), (roots[1], 1), (roots[2], 1)], random.choice((1, -1))
        f = lead * sp.Mul(*[(X - v) ** m for v, m in facs])
        sol = solve_set(_REL[rel](f))
        parts = sol.args if isinstance(sol, sp.Union) else (sol,)
        if sol != sp.EmptySet and not any(isinstance(p_, sp.FiniteSet) for p_ in parts):
            break
    f_tex = ('-' if lead < 0 else '') + ''.join(_fac_tex(v, m) for v, m in sorted(facs, key=lambda t: t[0]))
    key_ = set_key(sol)
    word = {'>': 'positive', '<': 'negative', '>=': 'positive or zero', '<=': 'negative or zero'}[rel]
    q = (rf"\(f(x) = {f_tex}\). For which \(x\) is \(f(x){_REL_TEX[rel]} 0\) ({word})? "
         rf"Write the answer as an interval or a union of intervals.")
    sq = [v for v, m in facs if m == 2]
    s = (rf"The \(x\)-intercepts are " + ', '.join(rf"\({v}\)" for v, _ in sorted(facs)) + '. '
         + (rf"The squared factor \({_fac_tex(sq[0], 2)}\) is never negative, so the sign does not change at "
            rf"\(x = {sq[0]}\). " if sq else '')
         + rf"A sign table gives \(f(x){_REL_TEX[rel]} 0\) for \(x\) in \({set_tex(sol)}\).")
    rec = {f'r{i}': v for i, (v, _) in enumerate(facs)}
    rec.update({f'm{i}': m for i, (_, m) in enumerate(facs)})
    record('m67_s6_zeros_sign', lead=lead, rel=rel, **rec, derived=('lead',))
    slips = [_set_slip(solve_set(_REL[_REL_FLIP[rel]](f)), 'k67.sign_reversed', key_)]
    if sq:
        single = lead * sp.Mul(*[(X - v) for v, m in facs])
        slips.append(_set_slip(solve_set(_REL[rel](single)), 'k67.square_sign_change', key_))
    return practice(q, s, 'Make a sign table: a squared factor never changes sign.', 2, key_, atype='interval',
                    fmt=_FMT_SET, answer_slips=_slips(*[sl for sl in slips if sl]))


@practice_kind('K320')
def fp6_sign_table(tier):
    rel = random.choice(('>', '<', '>=', '<='))
    while True:
        if tier == F_:
            form = random.choice(('prod', 'quad'))
            if form == 'prod':
                p, q_, r = random.choice((2, 3, -2, -1)), random.choice((-5, -3, -1, 1, 3, 5)), random.randint(-5, 5)
                num, den = (p * X + q_) * (X + r), sp.Integer(1)
                e_tex = rf"({_lin(p, q_)})({_lin(1, r)})"
                rec = {'p': p, 'q': q_, 'r': r}
            else:
                r1, r2 = random.sample(range(-6, 7), 2)
                num, den = sp.expand((X - r1) * (X - r2)), sp.Integer(1)
                e_tex = tex(num)
                rec = {'b': int(-(r1 + r2)), 'c': int(r1 * r2)}
        elif tier == I_:
            form = 'quot'
            a, b = random.sample(range(-6, 7), 2)
            num, den = X - a, X - b
            e_tex = rf"\dfrac{{{_lin(1, -a)}}}{{{_lin(1, -b)}}}"
            rec = {'a': a, 'b': b}
        else:
            form = 'quot3'
            a, b, c = random.sample(range(-5, 6), 3)
            num, den = (X - a) * (X - b), X - c
            e_tex = rf"\dfrac{{{_fac_tex(a)}{_fac_tex(b)}}}{{{_lin(1, -c)}}}"
            rec = {'a': a, 'b': b, 'c': c}
        f = num / den
        sol = solve_set(_REL[rel](f))
        parts = sol.args if isinstance(sol, sp.Union) else (sol,)
        if sol != sp.EmptySet and sol != sp.Reals and not any(isinstance(p_, sp.FiniteSet) for p_ in parts):
            break
    key_ = set_key(sol)
    zeros = sorted(set(sp.solve(num, X)) | set(sp.solve(den, X)) if den != 1 else set(sp.solve(num, X)), key=float)
    poles = sorted(sp.solve(den, X), key=float) if den != 1 else []
    q = rf"Solve \({e_tex}{_REL_TEX[rel]} 0\). Write the solution as an interval or a union of intervals."
    s = (r"Make a sign table with the \(x\)-values " + ', '.join(rf"\({tex(v)}\)" for v in zeros) + '. '
         + ((rf"\(x = {tex(poles[0])}\) makes the bottom 0 (‖): it is never a solution. ") if poles else '')
         + (r"For \(\geq\) and \(\leq\) the \(x\)-intercepts are included. " if rel in ('>=', '<=') else '')
         + rf"The solution is \({set_tex(sol)}\).")
    record('m67_s6_sign_table', form=form, rel=rel, **rec)
    slips = [_set_slip(solve_set(_REL[_REL_FLIP[rel]](f)), 'k67.sign_reversed', key_)]
    if poles and rel in ('>=', '<='):
        slips.append(_set_slip(sp.Union(sol, sp.FiniteSet(*poles)), 'k67.sign_pole_included', key_))
    return practice(q, s, 'Find where each factor is 0, make a sign table, and never include a value that makes the '
                    'bottom 0.', 2, key_, atype='interval', fmt=_FMT_SET, answer_slips=_slips(*[sl for sl in slips if sl]))


_PARITY_TEXTS = ('Even', 'Odd', 'Neither')


def _parity_pool6(tier):
    a, b, c = random.randint(2, 5), random.randint(1, 6), random.randint(1, 9)
    pool = [
        ('odd', f'{a}*x^3-{b}*x', rf'{a}x^3-{b}x', None, None),
        ('even', f'{a}*x^4-{b}*x^2+{c}', rf'{a}x^4-{b}x^2+{c}', None, None),
        ('neither', f'x^2+{b}*x', rf'x^2+{b}x', 'k67.parity_mixed', None),
        ('neither', f'{a}*x^3+{c}', rf'{a}x^3+{c}', 'k67.parity_constant', None),
    ]
    if tier != F_:
        pool = []                           # each tier draws from its own functions
    if tier == I_:
        pool += [
            ('odd', f'x^2*sin({a}*x)', rf'x^2\sin({a}x)', 'k67.parity_product', None),
            ('even', f'x*sin({a}*x)', rf'x\sin({a}x)', 'k67.parity_product', None),
            ('neither', f'cos(x)+{b}*x', rf'\cos x+{b}x', 'k67.parity_mixed', None),
            ('neither', f'x^2', 'x^2', 'k67.parity_domain', (-a, a + random.randint(1, 3))),
        ]
    if tier == D_:
        pool += [
            ('odd', f'{a}*x/(x^2+{c})', rf'\dfrac{{{a}x}}{{x^2+{c}}}', None, None),
            ('even', f'(x^2+{c})/(x^2+{b})', rf'\dfrac{{x^2+{c}}}{{x^2+{b}}}', None, None) if b != c else
            ('even', f'x^2*cos(x)', r'x^2\cos x', 'k67.parity_product', None),
            ('neither', f'x^3', 'x^3', 'k67.parity_domain', (-a - random.randint(1, 3), a)),
        ]
    return pool


@mcq_kind('K321')
def fp6_parity(tier):
    parity, f_key, f_tex, note, dom = random.choice(_parity_pool6(tier))
    right = {'even': 'Even', 'odd': 'Odd', 'neither': 'Neither'}[parity]
    slip_text = {'k67.parity_product': 'Even' if parity == 'odd' else 'Odd', 'k67.parity_constant': 'Odd',
                 'k67.parity_mixed': 'Even',
                 'k67.parity_domain': 'Even' if f_key == 'x^2' else 'Odd'}.get(note)
    o, letter = _fixed_options(list(_PARITY_TEXTS), right, {slip_text: note} if note else {})
    if dom:
        q = rf"\(f(x) = {f_tex}\) is defined on \([{dom[0]},\,{dom[1]}]\). Is \(f\) even, odd or neither?"
        s = (rf"The domain \([{dom[0]},\,{dom[1]}]\) is not symmetric: \({dom[1]}\) is in it but \({-dom[1]}\) is not. "
             rf"So \(f\) is neither even nor odd, even though the formula alone would be. Answer: <strong>{letter}</strong>")
        record('m67_s6_parity', fn=f_key, lo=dom[0], hi=dom[1])
    else:
        f = fx(f_key)
        g = sp.expand(f.subs(X, -X)) if f.is_polynomial(X) else f.subs(X, -X)
        verdict = {'even': r'= f(x)', 'odd': r'= -f(x)', 'neither': r'\neq f(x)\) and \(f(-x)\neq -f(x)'}[parity]
        q = rf"Is \(f(x) = {f_tex}\) even, odd or neither? (Its domain is \(\mathbb{{R}}\).)"
        s = (rf"The domain is symmetric. Replace \(x\) by \(-x\): \(f(-x) = {tex(g)}\), so \(f(-x) {verdict}\). "
             rf"\(f\) is {right.lower()}. Answer: <strong>{letter}</strong>")
        record('m67_s6_parity', fn=f_key)
    return q, s, 'Check that the domain is symmetric, then compare f(−x) with f(x) and with −f(x).', 1, o, letter


@practice_kind('K322')
def fp6_period(tier):
    fn = random.choice(('sin', 'cos')) if tier == F_ else random.choice(('sin', 'cos', 'tan'))
    if tier == F_:
        a = F(random.choice((2, 3, 4, 5, 6)))
    else:
        a = random.choice((F(2), F(3), F(4), F(6), F(1, 2), F(1, 3), F(2, 3), F(3, 4), F(1, 4), F(3, 2)))
    lam = random.choice((2, 3, 4, 5)) * random.choice((1, -1))
    b = random.choice((1, 2, -1, -3))
    c = random.choice((0, 1, -2, 3))
    top = 'x' if a.numerator == 1 else f'{a.numerator}x'
    a_tex = rf"\frac{{{top}}}{{{a.denominator}}}" if a.denominator != 1 else f'{a.numerator}x'
    arg = rf"{a_tex}{b:+d}" if fn != 'tan' else a_tex
    lam_tex = '-' if lam == -1 else str(lam)
    c_tex = '' if c == 0 else f'{c:+d}'
    base = F(1) if fn == 'tan' else F(2)
    period = base / a
    q = (rf"Find the period of \(f(x) = {lam_tex}\{fn}\left({arg}\right){c_tex}\). Give it as a multiple of \(\pi\).")
    s = (rf"The period of \(\{fn}(ax+b)\) is \(\dfrac{{{'π' if fn == 'tan' else '2π'}}}{{|a|}}\)".replace('π', r'\pi')
         + rf"; here \(a = {frac_tex(a)}\), so the period is \({frac_tex(period)}\pi\). The other numbers ("
         + ', '.join(rf"\({v}\)" for v in ([lam] + ([b] if fn != 'tan' else []) + ([c] if c else [])))
         + ") do not change it.")
    if not (c or fn != 'tan'):                          # tan with c = 0: only the number in front is left
        s = s.replace('The other numbers (', 'The other number (').replace(') do not change it.', ') does not change it.')
    record('m67_s6_period', fn=fn, a=frac_key(a), lam=lam, b=b if fn != 'tan' else 0, c=c,
           derived=('lam', 'b', 'c'))
    slips = [(frac_key(base / abs(lam)), 'k67.period_lambda')]
    if fn == 'tan':
        slips.append((frac_key(F(2) / a), 'k67.period_tan_2pi'))
    else:
        slips.append((frac_key(F(2) * a), 'k67.period_times'))
    slips = _slips(*[(v, n) for v, n in slips if v != frac_key(period)])
    return practice(q, s, 'Only the number a in front of x changes the period: 2π/|a| for sin and cos, π/|a| for tan.', 1,
                    frac_key(period), atype='pi_multiple', fmt='e.g. 2/3', answer_slips=slips)


_COMBO = (
    ('x^2*cos(x)', r'x^2\cos x', 'prod'), ('x*sin(x)', r'x\sin x', 'prod'), ('x^3*cos(x)', r'x^3\cos x', 'prod'),
    ('x^2*sin(x)', r'x^2\sin x', 'prod'), ('x*cos(x)', r'x\cos x', 'prod'), ('sin(x)*cos(x)', r'\sin x\cos x', 'prod'),
    ('x^4*sin(x)', r'x^4\sin x', 'prod'), ('x^3*sin(x)', r'x^3\sin x', 'prod'),
    ('x^2+cos(x)', r'x^2+\cos x', 'sum'), ('x^3+sin(x)', r'x^3+\sin x', 'sum'), ('x^2+sin(x)', r'x^2+\sin x', 'sum'),
    ('x+cos(x)', r'x+\cos x', 'sum'), ('x^3-x*cos(x)', r'x^3-x\cos x', 'sum'),
)
_REPS = {'even': 'x^2+1', 'odd': 'x^3'}


@mcq_kind('K323')
def fp6_combine_parity(tier):
    from generators.eursc.maths67_kinds_tools import fx as _fx
    if tier == F_ or random.random() < 0.5:
        f_key, f_tex, op = random.choice(_COMBO)
        f = _fx(f_key)
        g = f.subs(X, -X)
        right = 'Even' if sp.simplify(g - f) == 0 else 'Odd' if sp.simplify(g + f) == 0 else 'Neither'
        q = rf"Is \(h(x) = {f_tex}\) even, odd or neither?"
        how = ("a product: even × even and odd × odd are even, even × odd is odd" if op == 'prod' else
               "a sum: even + even is even, odd + odd is odd, and even + odd (both non-zero) is neither")
        s = (rf"\(x^2\), \(x^4\) and \(\cos x\) are even; \(x\), \(x^3\) and \(\sin x\) are odd. \(h\) is {how}. "
             rf"So \(h\) is {right.lower()}.")
        note = 'k67.parity_product_h' if op == 'prod' else 'k67.parity_mixed_h' if right == 'Neither' else None
        slip_text = ('Odd' if right == 'Even' else 'Even') if op == 'prod' else ('Even' if right == 'Neither' else None)
        record('m67_s6_combine_parity', form='concrete', fn=f_key)
    else:
        pf, pg = random.choice((('even', 'odd'), ('odd', 'odd'), ('even', 'even'), ('odd', 'even')))
        op = random.choice(('prod', 'quot', 'sum'))
        sym = {'prod': r'f(x)\,g(x)', 'quot': r'\dfrac{f(x)}{g(x)}', 'sum': r'f(x)+g(x)'}[op]
        q = (rf"\(f\) is an {pf} function and \(g\) is an {pg} function, both defined on \(\mathbb{{R}}\), and neither of "
             rf"them is the zero function" + (r" (\(g(x)\neq 0\) for every \(x\))" if op == 'quot' else '')
             + rf". Is \(h(x) = {sym}\) even, odd or neither?")
        if op == 'sum':
            right = pf.capitalize() if pf == pg else 'Neither'
        else:
            right = 'Even' if pf == pg else 'Odd'
        how = {'prod': 'product', 'quot': 'quotient', 'sum': 'sum'}[op]
        s = (rf"Work out \(h(-x)\): replace \(f(-x)\) by \({'f(x)' if pf == 'even' else '-f(x)'}\) and \(g(-x)\) by "
             rf"\({'g(x)' if pg == 'even' else '-g(x)'}\). For a {how}, this gives that \(h\) is {right.lower()}"
             + (" (an even plus an odd function, neither of them zero, is neither)" if right == 'Neither' else '') + '.')
        note = 'k67.parity_product_h' if op != 'sum' else ('k67.parity_mixed_h' if right == 'Neither' else None)
        slip_text = ('Odd' if right == 'Even' else 'Even') if op != 'sum' else ('Even' if right == 'Neither' else None)
        record('m67_s6_combine_parity', form='abstract', op=op, pf_word=pf, pg_word=pg)
    o, letter = _fixed_options(list(_PARITY_TEXTS), right, {slip_text: note} if note and slip_text else {})
    return q, s + f" Answer: <strong>{letter}</strong>", 'Use the rules for even and odd functions, or work out h(−x).', \
        1, o, letter


# =====================================================================================================================
# 5p_combining_functions
# =====================================================================================================================

@practice_kind('K326')
def cf6_operations(tier):
    a = random.randint(-4, 3)
    b = a + random.randint(2, 7)
    f, g = sp.sqrt(X - a), sp.sqrt(b - X)
    f_tex, g_tex = rf"\sqrt{{{_lin(1, -a)}}}", rf"\sqrt{{{b}-x}}" if b else r"\sqrt{-x}"
    if tier == F_:
        op = random.choice(('sum', 'prod'))
    elif tier == I_:
        op = random.choice(('quot', 'quot_r'))
    else:
        op = 'quot2'
        k = random.randint(max(1, a + 1), 4)        # a zero of the bottom inside the domain of the root
        g, g_tex = X ** 2 - k * k, rf"x^2-{k * k}"
    h = {'sum': f + g, 'prod': f * g, 'quot': f / g, 'quot_r': g / f, 'quot2': f / g}[op]
    shown = {'sum': 'f+g', 'prod': r'f\cdot g', 'quot': r'\dfrac{f}{g}', 'quot_r': r'\dfrac{g}{f}', 'quot2': r'\dfrac{f}{g}'}[op]
    dom = _domain(h)
    key_ = set_key(dom)
    q = rf"\(f(x) = {f_tex}\) and \(g(x) = {g_tex}\). Find the domain of \({shown}\)."
    df, dg = _domain(f), _domain(g)
    s = (rf"Domain of \(f\): \({set_tex(df)}\). Domain of \(g\): \({set_tex(dg)}\). Keep the overlap"
         + (", and leave out every \\(x\\) where the bottom is 0" if op.startswith('quot') else '')
         + rf": the domain is \({set_tex(dom)}\).")
    rec = {'a': a, 'b': b} if op != 'quot2' else {'a': a, 'k': k}
    record('m67_s6_operations', op=op, **rec, derived=('k',) if op == 'quot2' else ())
    slips = []
    if op in ('sum', 'prod'):
        slips.append(_set_slip(sp.Union(df, dg), 'k67.domain_union', key_))
    else:
        slips.append(_set_slip(sp.Intersection(df, dg), 'k67.domain_pole_kept', key_))
    return practice(q, s, 'Find the domain of each function and keep the x-values in both; for a quotient, also leave out '
                    'the zeros of the bottom.', 2, key_, atype='interval', fmt=_FMT_SET,
                    answer_slips=_slips(*[sl for sl in slips if sl]))


def _fn_pair(tier):
    if tier == F_:
        a, b, c, d = random.choice(NONUNIT), random.randint(-6, 6), random.choice(NONUNIT), random.randint(-6, 6)
        return a * X + b, c * X + d
    if tier == I_:
        b, c, d = random.randint(-6, 6), random.choice(NONUNIT), random.choice((-5, -3, -1, 1, 2, 4))
        return X ** 2 + b, c * X + d
    k, b, c, d = random.choice(NONUNIT), random.randint(-5, 5), random.choice((2, 3, -2)), random.randint(-5, 5)
    return k / (X + b), c * X + d


@practice_kind('K327')
def cf6_compose(tier):
    while True:
        f, g = _fn_pair(tier)
        order = random.choice(('fg', 'gf'))
        h = sp.expand(f.subs(X, g)) if order == 'fg' else sp.expand(g.subs(X, f))
        other = sp.expand(g.subs(X, f)) if order == 'fg' else sp.expand(f.subs(X, g))
        if sp.simplify(h - other) != 0:
            break
    h = sp.factor(h) if not h.is_polynomial(X) else h
    other = sp.factor(other) if not other.is_polynomial(X) else other
    shown = r'(f\circ g)(x)' if order == 'fg' else r'(g\circ f)(x)'
    inner, outer = ('g', 'f') if order == 'fg' else ('f', 'g')
    q = rf"\(f(x) = {tex(f)}\) and \(g(x) = {tex(g)}\). Find \({shown}\) and simplify."
    in_e = g if order == 'fg' else f
    s = (rf"\({shown} = {outer}\big({inner}(x)\big)\): replace every \(x\) in \({outer}(x)\) by \(({tex(in_e)})\). "
         rf"This gives \({shown} = {tex(h)}\).")
    record('m67_s6_compose', f_fn=key(f), g_fn=key(g), order=order)
    slips = _slips((key(other), 'k67.compose_order'), (key(sp.expand(f * g)), 'k67.compose_product'))
    return practice(q, s, f"{outer}∘{inner} means {outer} after {inner}: put the whole of {inner}(x) in place of x in {outer}.",
                    2, key(h),
                    atype='expression', fmt='e.g. 6x − 1', answer_slips=slips)


@practice_kind('K328')
def cf6_comp_domain(tier):
    if tier == I_:
        form = random.choice(('root_lin', 'inv_quad'))
        if form == 'root_lin':
            a, b = random.randint(-9, 9), random.choice((1, 2, 3, -1, -2, -3))
            f, g = sp.sqrt(X), a - b * X
            rec = {'a': a, 'b': b}
            cond = rf"\(g(x) = {tex(g)}\geq 0\)"
        else:
            k = random.randint(1, 5)
            f, g = 1 / X, X ** 2 - k * k
            rec = {'k': k}
            cond = rf"\(g(x) = x^2-{k * k}\neq 0\)"
    else:
        form = random.choice(('root_quot', 'inv_root'))
        if form == 'root_quot':
            a, b = random.sample(range(-5, 6), 2)
            f, g = sp.sqrt(X), (X - a) / (X - b)
            rec = {'a': a, 'b': b}
            cond = rf"\(x\neq {b}\) and \(g(x) = \dfrac{{{_lin(1, -a)}}}{{{_lin(1, -b)}}}\geq 0\) (a sign table)"
        else:
            c = random.randint(1, 4)
            f, g = 1 / (X - c), sp.sqrt(X)
            rec = {'c': c}
            cond = rf"\(x\geq 0\) (for \(g\)) and \(g(x) = \sqrt{{x}}\neq {c}\), so \(x\neq {c * c}\)"
    h = f.subs(X, g)
    dom = _domain(h)
    key_ = set_key(dom)
    q = rf"\(f(x) = {tex(f)}\) and \(g(x) = {tex(g)}\). Find the domain of \(f\circ g\)."
    s = (rf"\(x\) must be in the domain of \(g\), and \(g(x)\) in the domain of \(f\): {cond}. "
         rf"The domain of \(f\circ g\) is \({set_tex(dom)}\).")
    record('m67_s6_comp_domain', form=form, **rec, derived=('k',) if form == 'inv_quad' else ())
    slips = _slips(_set_slip(_domain(g), 'k67.comp_domain_inner_only', key_) or (None, None))
    return practice(q, s, 'x must be in the domain of g, and g(x) must be in the domain of f.', 3, key_,
                    atype='interval', fmt=_FMT_SET, answer_slips=slips)


@mcq_kind('K329')
def cf6_decompose(tier):
    form = random.choice(('pow', 'root') if tier == F_ else ('recip', 'sin'))
    a, b = random.choice((2, 3, 4, 5)), random.choice((-7, -5, -3, -1, 1, 2, 3, 5))
    if form == 'pow':
        n = random.choice((3, 4, 5))
        h_tex, h_key = rf"({_lin(a, b)})^{n}", f'({a}*x{b:+d})^{n}'
        right = (_lin(a, b), f'x^{n}')
        wrong = {(f'x^{n}', _lin(a, b)): 'k67.decompose_swapped', (f'{a}x', rf"x^{n}{b:+d}"): 'k67.decompose_bracket',
                 (_lin(a, b), f'{n}x'): 'k67.decompose_outer'}
    elif form == 'root':
        b = abs(b) + 1
        h_tex, h_key = rf"\sqrt{{{a}x^2+{b}}}", f'sqrt({a}*x^2+{b})'
        right = (rf"{a}x^2+{b}", r"\sqrt{x}")
        wrong = {(r"\sqrt{x}", rf"{a}x^2+{b}"): 'k67.decompose_swapped', (rf"{a}x^2", rf"\sqrt{{x}}+{b}"): 'k67.decompose_bracket',
                 (rf"{a}x^2+{b}", r"x^2"): 'k67.decompose_outer'}
    elif form == 'recip':
        h_tex, h_key = rf"\dfrac{{{a}}}{{{_lin(1, b)}}}", f'{a}/(x{b:+d})'
        right = (_lin(1, b), rf"\dfrac{{{a}}}{{x}}")
        wrong = {(rf"\dfrac{{{a}}}{{x}}", _lin(1, b)): 'k67.decompose_swapped',
                 (r"x", rf"\dfrac{{{a}}}{{x}}{b:+d}"): 'k67.decompose_bracket',
                 (_lin(1, b), rf"{a}x"): 'k67.decompose_outer'}
    else:
        h_tex, h_key = rf"\sin({_lin(a, b)})", f'sin({a}*x{b:+d})'
        right = (_lin(a, b), r"\sin x")
        wrong = {(r"\sin x", _lin(a, b)): 'k67.decompose_swapped', (f'{a}x', rf"\sin x{b:+d}"): 'k67.decompose_bracket',
                 (_lin(a, b), f'{a}x'): 'k67.decompose_outer'}

    def opt(pair):
        return rf"\(g(x) = {pair[0]}\), \(f(x) = {pair[1]}\)"
    texts = _shuffled([opt(right)] + [opt(p) for p in wrong])
    o, letter = _fixed_options(texts, opt(right), {opt(p): n for p, n in wrong.items()})
    q = rf"\(h(x) = {h_tex}\). Which pair of functions gives \(h(x) = f\big(g(x)\big)\)?"
    s = (rf"The inner function \(g\) is what you calculate first: \(g(x) = {right[0]}\). Then \(f\) does the last step: "
         rf"\(f(x) = {right[1]}\). Check: \(f\big(g(x)\big) = {h_tex}\). Answer: <strong>{letter}</strong>")
    record('m67_s6_decompose', fn=h_key)
    return q, s, 'Ask what you would calculate first: that is the inner function g.', 1, o, letter


@practice_kind('K330')
def cf6_unknown(tier):
    if tier == I_:
        a, b, m, n = random.choice(NONUNIT), random.randint(-6, 6), random.choice(NONUNIT), random.randint(-6, 6)
        p, q_ = a * m, a * n + b
        g = m * X + n
        q = (rf"\(f(x) = {_lin(a, b)}\) and \((f\circ g)(x) = {_lin(p, q_)}\). Find \(g(x)\).")
        s = (rf"\(f\big(g(x)\big) = {a}\,g(x){b:+d}\). Set it equal: \({a}\,g(x){b:+d} = {_lin(p, q_)}\), so "
             rf"\({a}\,g(x) = {_lin(p, q_ - b)}\) and \(g(x) = {tex(g)}\).")
        record('m67_s6_unknown', form='inner', a=a, b=b, p=p, q=q_)
        slips = _slips((key(sp.expand(a * (p * X + q_) + b)), 'k67.unknown_applied_f'))
        return practice(q, s, 'Write f(g(x)) with the rule of f, set it equal to the formula given, and solve for g(x).', 2,
                        key(g), atype='expression', fmt='e.g. 2x + 3', answer_slips=slips)
    c, u, v = random.choice((-4, -3, -2, -1, 1, 2, 3, 4)), random.randint(-5, 5), random.randint(-6, 6)
    hx = X ** 2 + u * X + v
    given = sp.expand(hx.subs(X, X + c))
    q = rf"\(f(x) = {_lin(1, c)}\) and \((h\circ f)(x) = {tex(given)}\). Find \(h(x)\)."
    mid = '' if u == 0 else ('+' if u > 0 else '-') + ('' if abs(u) == 1 else str(abs(u))) + f'({_lin(1, c)})'
    s = (rf"Write the given expression with the bracket \(({_lin(1, c)})\): \({tex(given)} = "
         rf"({_lin(1, c)})^2{mid}{f'{v:+d}' if v else ''}\) (expand to check). "
         rf"So \(h(x) = {tex(hx)}\).")
    record('m67_s6_unknown', form='outer', c=c, p2=1, p1=int(sp.Poly(given, X).all_coeffs()[1]),
           p0=int(sp.Poly(given, X).all_coeffs()[2]))
    slips = _slips((key(given), 'k67.unknown_outer_given'))
    return practice(q, s, 'Rewrite the given expression using the bracket f(x); then replace that bracket by x.', 3,
                    key(hx), atype='expression', fmt='e.g. x² + 2x − 1', answer_slips=slips)


# =====================================================================================================================
# 5p_inverse_functions
# =====================================================================================================================

def _pt(x, y):
    return f'({frac_key(F(x))}, {frac_key(F(y))})'


def _pt_tex(x, y):
    return rf"\left({frac_tex(F(x))},\,{frac_tex(F(y))}\right)"


@mcq_kind('K333')
def if6_has_inverse(tier):
    a, c = random.choice((2, 3, 4, -2, -3)), random.randint(1, 6)
    good = [rf"\(f(x) = x^3+{c}\)", rf"\(f(x) = {a}x-{c}\)", rf"\(f(x) = \sqrt{{x-{c}}}\)"]
    if tier == I_:
        good += [rf"\(f(x) = {c}-x^3\)", rf"\(f(x) = \sqrt{{{c}-x}}\)"]
    bad = {rf"\(f(x) = x^2+{c}\)": 'k67.inverse_not_monotonic', rf"\(f(x) = (x-{c})^2\)": 'k67.inverse_not_monotonic',
           rf"\(f(x) = x^4-{c}\)": 'k67.inverse_not_monotonic', r"\(f(x) = \sin x\)": 'k67.inverse_periodic',
           r"\(f(x) = \cos x\)": 'k67.inverse_periodic', rf"\(f(x) = x^2-{2 * c}x\)": 'k67.inverse_not_monotonic'}
    right = random.choice(good)
    wrong = random.sample(list(bad), 3)
    texts = _shuffled([right] + wrong)
    o, letter = _fixed_options(texts, right, {t: bad[t] for t in wrong})
    q = (r"Each function below has its largest possible domain. Which one has an inverse function on its whole domain?")
    s = (rf"{right} is strictly monotonic on its domain (always increasing or always decreasing), so every horizontal "
         r"line meets its graph at most once. Each of the others takes some value at two different \(x\)-values (a "
         r"parabola-like graph, or a periodic one), so it has no inverse on its whole domain. "
         f"Answer: <strong>{letter}</strong>")
    record('m67_s6_has_inverse', level=tier)
    return q, s, 'Use the horizontal line test: a function has an inverse when no two x-values give the same y-value.', \
        1, o, letter


@practice_kind('K334')
def if6_formula(tier):
    if tier == F_:
        a, b = random.choice(NONUNIT), random.randint(-9, 9)
        if b == 0:
            b = 4
        f, g = a * X + b, (X - b) / a
        q = rf"\(f(x) = {_lin(a, b)}\). Find \(f^{{-1}}(x)\)."
        s = (rf"Write \(y = {_lin(a, b)}\) and solve for \(x\): \(x = \dfrac{{y{-b:+d}}}{{{a}}}\). Swap the letters: "
             rf"\(f^{{-1}}(x) = \dfrac{{x{-b:+d}}}{{{a}}}\).")
        record('m67_s6_inverse_formula', form='lin', a=a, b=b)
        slips = _slips((key((X + b) / a), 'k67.inverse_sign'), (key(1 / (a * X + b)), 'k67.inverse_reciprocal'))
    elif tier == I_:
        while True:
            a, b, c, d = random.choice(NONUNIT), random.randint(-6, 6), random.choice((1, 2, 3)), random.randint(-6, 6)
            if a * d - b * c != 0 and a != -d:
                break
        f = (a * X + b) / (c * X + d)
        g = (b - d * X) / (c * X - a)
        q = rf"\(f(x) = \dfrac{{{_lin(a, b)}}}{{{_lin(c, d)}}}\). Find \(f^{{-1}}(x)\)."
        y = sp.Symbol('y')
        s = (rf"Write \(y = \dfrac{{{_lin(a, b)}}}{{{_lin(c, d)}}}\) and multiply out: \(y({_lin(c, d)}) = {_lin(a, b)}\). "
             rf"Collect the \(x\) terms on one side: \(x({tex(c * y - a)}) = {tex(b - d * y)}\), so "
             rf"\(x = {tex((b - d * y) / (c * y - a))}\). Swap the letters: \(f^{{-1}}(x) = {tex(g)}\).")
        record('m67_s6_inverse_formula', form='frac', a=a, b=b, c=c, d=d)
        slips = _slips((key(sp.factor(1 / f)), 'k67.inverse_reciprocal'))
    else:
        form = random.choice(('root', 'square'))
        if form == 'root':
            a, b = random.choice((1, 2, 3)), random.randint(-6, 6)
            f, g = sp.sqrt(a * X + b), (X ** 2 - b) / a
            dom = rf"x\geq {frac_tex(F(-b, a))}"
            q = rf"\(f(x) = \sqrt{{{_lin(a, b)}}}\) for \({dom}\). Find \(f^{{-1}}(x)\) (for \(x\geq 0\))."
            s = (rf"Write \(y = \sqrt{{{_lin(a, b)}}}\) and square: \(y^2 = {_lin(a, b)}\), so \(x = \dfrac{{y^2{-b:+d}}}{{{a}}}\)"
                 .replace(r'\dfrac{y^2+0}{1}', 'y^2').replace(r'\dfrac{y^2-0}{1}', 'y^2')
                 + rf". Swap the letters: \(f^{{-1}}(x) = {tex(g)}\), for \(x\geq 0\) (the range of \(f\)).")
            record('m67_s6_inverse_formula', form='root', a=a, b=b)
            slips = _slips((key(1 / sp.sqrt(a * X + b)), 'k67.inverse_reciprocal'))
        else:
            h, k = random.randint(-4, 4), random.randint(-6, 6)
            f, g = (X - h) ** 2 + k, h + sp.sqrt(X - k)
            q = (rf"\(f(x) = {'x^2' if h == 0 else '(' + _lin(1, -h) + ')^2'}{f'{k:+d}' if k else ''}\) for \(x\geq {h}\). "
                 rf"Find \(f^{{-1}}(x)\).")
            sq = 'x' if h == 0 else f'(x{-h:+d})'
            yk = 'y' if k == 0 else f'y{-k:+d}'
            root = rf"\sqrt{{{yk}}}" if h == 0 else rf"{h}+\sqrt{{{yk}}}"
            s = (rf"Write \(y = {sq}^2{f'{k:+d}' if k else ''}\), so \({sq}^2 = {yk}\). Since \(x\geq {h}\), take the "
                 rf"positive root: \(x = {root}\). Swap the letters: \(f^{{-1}}(x) = {tex(g)}\).")
            record('m67_s6_inverse_formula', form='square', h=h, k=k)
            slips = _slips((key(h - sp.sqrt(X - k)), 'k67.inverse_branch'))
    return practice(q, s, 'Write y = f(x), solve for x, then swap the letters x and y.', 2, key(g), atype='expression',
                    fmt='e.g. (x − 3)/2', answer_slips=slips)


@practice_kind('K335')
def if6_graph_point(tier):
    if tier == F_:
        p, q_ = random.choice(NONUNIT + (7, 8, 0)), random.choice(NONUNIT + (9, 10))
        if p == q_:
            p = -p
        q = rf"The point \(({p},\,{q_})\) is on the graph of \(f\), which has an inverse. Which point is on the graph of \(f^{{-1}}\)?"
        s = rf"\(f\) takes \({p}\) to \({q_}\), so \(f^{{-1}}\) takes \({q_}\) back to \({p}\): the coordinates swap, \(({q_},\,{p})\)."
        record('m67_s6_inverse_point', form='point', p=p, q=q_)
        return practice(q, s, 'The graph of f⁻¹ is the reflection of the graph of f in y = x: the coordinates swap.', 1,
                        _pt(q_, p), atype='point', fmt='e.g. (4, −1)', answer_slips=_slips((_pt(p, q_), 'k67.inverse_point_same')))
    while True:
        m = random.randint(-4, 4)
        if tier == I_:
            a, b = random.choice(NONUNIT), random.randint(-9, 9)
            f, f_tex, rec = a * X + b, _lin(a, b), {'form': 'lin', 'a': a, 'b': b}
        else:
            form = random.choice(('cube', 'frac'))
            if form == 'cube':
                c = random.randint(-6, 6)
                f, f_tex, rec = X ** 3 + c, f'x^3{c:+d}' if c else 'x^3', {'form': 'cube', 'c': c}
            else:
                a, b, d = random.choice(NONUNIT), random.randint(-6, 6), random.randint(-5, 5)
                if a * d - b == 0 or m == -d or a == -d:
                    continue
                f, f_tex, rec = (a * X + b) / (X + d), rf"\dfrac{{{_lin(a, b)}}}{{{_lin(1, d)}}}", \
                    {'form': 'frac', 'a': a, 'b': b, 'd': d}
        k = f.subs(X, m)
        try:
            fk = f.subs(X, k)
        except ZeroDivisionError:
            continue
        if k.is_Rational and k != m and fk.is_finite and abs(k) < 70:
            break
    kf = F(int(k.p), int(k.q))
    q = (rf"\(f(x) = {f_tex}\). Find the point of the graph of \(f^{{-1}}\) whose \(x\)-coordinate is \({_num_tex(kf)}\).")
    s = (rf"\(f^{{-1}}({_num_tex(kf)})\) is the \(x\) with \(f(x) = {_num_tex(kf)}\): solving gives \(x = {m}\) "
         rf"(check: \(f({m}) = {_num_tex(kf)}\)). The point is \({_pt_tex(kf, m)}\).")
    record('m67_s6_inverse_point', k=_num_key(kf), **rec, derived=('k',))
    slip = (_pt(kf, F(int(sp.fraction(fk)[0]), int(sp.fraction(fk)[1]))), 'k67.inverse_evaluated') if fk.is_finite else (None, None)
    return practice(q, s, 'f⁻¹(k) is the x-value for which f(x) = k: solve the equation f(x) = k.', 2, _pt(kf, m),
                    atype='point', fmt='e.g. (4, −1)', answer_slips=_slips(slip))


@mcq_kind('K336')
def if6_self_inverse(tier):
    c, k, a = random.randint(1, 9), random.choice((2, 3, 4, 5, 6)), random.choice((2, 3))
    b = random.choice([v for v in range(1, 6) if v != a * a])     # b = a² makes (ax + b)/(x + a) the constant a
    if tier == I_:
        good = [rf"\(f(x) = {c}-x\)", rf"\(f(x) = \dfrac{{{k}}}{{x}}\)", rf"\(f(x) = -\dfrac{{{k}}}{{x}}\)"]
        bad = [rf"\(f(x) = x+{c}\)", rf"\(f(x) = {k}x\)", rf"\(f(x) = x-{c}\)", rf"\(f(x) = -{k}x\)"]
    else:
        e = random.choice([v for v in range(1, 6) if v != a])
        good = [rf"\(f(x) = \dfrac{{{a}x+{b}}}{{x-{a}}}\)", rf"\(f(x) = \dfrac{{{a}x+{b}}}{{2x-{a}}}\)"]
        bad = [rf"\(f(x) = \dfrac{{{a}x+{b}}}{{x+{a}}}\)", rf"\(f(x) = \dfrac{{{k}}}{{x+{c}}}\)",
               rf"\(f(x) = \dfrac{{1}}{{x}}+{c}\)", rf"\(f(x) = \dfrac{{{a}x+{e}}}{{x-{e}}}\)"]
    right = random.choice(good)
    wrong = random.sample(bad, 3)
    texts = _shuffled([right] + wrong)
    o, letter = _fixed_options(texts, right, {t: 'k67.self_inverse_ff' for t in wrong})
    q = r"Which of these functions is its own inverse?"
    s = (rf"For {right}, working out \(f\big(f(x)\big)\) gives back \(x\) for every \(x\) in the domain, so \(f^{{-1}} = f\). "
         r"For each of the others, \(f\big(f(x)\big)\neq x\). " + f"Answer: <strong>{letter}</strong>")
    record('m67_s6_self_inverse', level=tier)
    return q, s, 'A function is its own inverse when f(f(x)) = x for every x.', 2, o, letter


# =====================================================================================================================
# 5p_graph_transformations
# =====================================================================================================================

@practice_kind('K340')
def gt6_vertex_form(tier):
    if tier == F_:
        a, h = 1, F(random.choice([v for v in range(-6, 7) if v]))
    elif tier == I_:
        a = random.choice((1, -1))
        h = F(random.choice((-7, -5, -3, -1, 1, 3, 5, 7)), 2) if a == 1 else F(random.choice([v for v in range(-5, 6) if v]))
    else:
        a = random.choice((2, 3, -2))
        h = F(random.choice((-5, -3, -1, 1, 3, 5)), 2) if a != 3 else F(random.choice((-4, -2, -1, 1, 2, 4)), 3)
    b = -2 * a * h                                  # a whole number by the choices above
    c = random.randint(-9, 9)
    k = c - a * h * h
    f = a * X ** 2 + int(b) * X + c
    q = rf"The parabola \(y = {tex(f)}\) is \(y = x^2\) transformed. Find its vertex, by completing the square."
    lead = '' if a == 1 else '-' if a == -1 else str(a)
    s = (rf"Complete the square: \(y = {lead}\left(x{'-' if h > 0 else '+'}{frac_tex(abs(h))}\right)^2"
         + (rf"{'+' if k > 0 else '-'}{frac_tex(abs(k))}" if k else '') + rf"\). The vertex is \({_pt_tex(h, k)}\).")
    record('m67_s6_vertex', p2=a, p1=int(b), p0=c)
    return practice(q, s, 'Take out the number in front of x², then complete the square: y = a(x − h)² + k.', 2,
                    _pt(h, k), atype='point', fmt='e.g. (3/2, −1)', answer_slips=_slips((_pt(-h, k), 'k67.vertex_h_sign')))


_BASES = (('x^2', 'x^2'), ('x^3', 'x^3'), ('sqrt(x)', r'\sqrt{x}'), ('2/x', r'\dfrac{2}{x}'), ('x^2-3*x', 'x^2-3x'))


@practice_kind('K341')
def gt6_translate(tier):
    b_key, b_tex = random.choice(_BASES[:3] if tier == F_ else _BASES[3:])
    h, k = random.choice((-4, -3, -2, -1, 1, 2, 3, 4)), random.choice((-5, -3, -2, -1, 1, 2, 4, 5))
    f = fx(b_key)
    new = f.subs(X, X - h) + k
    new = sp.expand(new) if new.is_polynomial(X) else new
    lr = f"{abs(h)} unit{'s' if abs(h) > 1 else ''} to the {'right' if h > 0 else 'left'}"
    ud = f"{abs(k)} unit{'s' if abs(k) > 1 else ''} {'up' if k > 0 else 'down'}"
    q = (rf"The graph of \(y = f(x)\), where \(f(x) = {b_tex}\), is moved {lr} and {ud}. "
         rf"Give the equation of the new graph: \(y = \dots\)")
    s = (rf"Moving {lr} means \(y = f(x{-h:+d})\) (inside the bracket, the opposite sign); moving {ud} adds \({k}\) outside. "
         rf"So \(y = f(x{-h:+d}){k:+d} = {tex(new)}\).")
    record('m67_s6_translate', fn=b_key, h=h, k=k)
    wrong = f.subs(X, X + h) + k
    wrong = sp.expand(wrong) if wrong.is_polynomial(X) else wrong
    return practice(q, s, 'A number inside the bracket acts on x the opposite way; a number outside acts on y as written.',
                    2, key(new), atype='expression', fmt='e.g. (x − 3)² + 2',
                    answer_slips=_slips((key(wrong), 'k67.translate_inside_sign')))


def stretch_text(where, k):
    """The description of k·f(x) ('out') or f(k·x) ('in'), in the lessons' words."""
    k = F(k)
    if where == 'out':
        text = f'Vertical stretch, factor {frac_key(abs(k))}'
        return text + (', and reflection in the x-axis' if k < 0 else '')
    text = f'Horizontal stretch, factor {frac_key(1 / abs(k))}'
    return text + (', and reflection in the y-axis' if k < 0 else '')


@mcq_kind('K342')
def gt6_stretch(tier):
    where = {F_: 'out', I_: 'in', D_: 'in'}[tier]       # difficult: inside, with a reflection as well
    k = random.choice((F(2), F(3), F(4), F(1, 2), F(1, 3)))
    if tier == D_:
        k = -k
    right = stretch_text(where, k)
    other = 'in' if where == 'out' else 'out'
    wrong = {stretch_text(other, k if where == 'out' else 1 / k): 'k67.stretch_direction',
             stretch_text(where, 1 / k): 'k67.stretch_factor_inverse'}
    if tier == D_:
        flip = right.replace('x-axis', 'TMP').replace('y-axis', 'x-axis').replace('TMP', 'y-axis')
        wrong[flip] = 'k67.reflect_axis'
    else:
        wrong[stretch_text(other, 1 / k if where == 'out' else k)] = None
    texts = _shuffled([right] + [t for t in wrong if t != right])[:4]
    if right not in texts:
        texts[0] = right
    o, letter = _fixed_options(texts, right, {t: n for t, n in wrong.items() if n})
    k_tex = frac_tex(k) if k.denominator == 1 else (('-' if k < 0 else '') + rf"\frac{{{abs(k.numerator)}}}{{{k.denominator}}}")
    eq = rf"y = {k_tex}f(x)" if where == 'out' else rf"y = f\left({k_tex}x\right)"
    q = rf"Which transformation takes the graph of \(y = f(x)\) to the graph of \({eq}\)?"
    s = (("A number multiplying f(x), outside the bracket, acts on y as it is written: every y-value is multiplied by it. "
          if where == 'out' else
          "A number multiplying x, inside the bracket, acts on x the opposite way: every x-value is divided by it. ")
         + (r"A negative factor also reflects the graph. " if k < 0 else '')
         + f"So: {right.lower()}. Answer: <strong>{letter}</strong>")
    record('m67_s6_stretch', where=where, k=frac_key(k), derived=('k',))
    return q, s, 'Outside the bracket: vertical, by the factor. Inside: horizontal, by 1 over the factor.', 1, o, letter


@practice_kind('K343')
def gt6_reflect(tier):
    p, q_ = random.choice(NONUNIT), random.choice(NONUNIT)
    form = random.choice(('neg_f', 'f_neg')) if tier == F_ else random.choice(('kf', 'k_neg'))
    k = random.choice((2, 3, -2, -3)) if form in ('kf', 'k_neg') else None
    if form == 'neg_f':
        eq, img, slip = 'y = -f(x)', (p, -q_), (-p, q_)
    elif form == 'f_neg':
        eq, img, slip = 'y = f(-x)', (-p, q_), (p, -q_)
    elif form == 'kf':
        eq, img, slip = f'y = {k}f(x)', (p, k * q_), (k * p, q_)
    else:
        eq, img, slip = f'y = f({k}x)', (F(p, k), q_), (k * p, q_)
    note = 'k67.reflect_axis' if form in ('neg_f', 'f_neg') else ('k67.stretch_direction' if form == 'kf' else
                                                                    'k67.stretch_factor_inverse')
    q = (rf"The point \(({p},\,{q_})\) is on the graph of \(y = f(x)\). Find its image on the graph of \({eq}\).")
    rule = {'neg_f': r'\((x,y)\to(x,\,-y)\): a reflection in the \(x\)-axis',
            'f_neg': r'\((x,y)\to(-x,\,y)\): a reflection in the \(y\)-axis',
            'kf': rf'\((x,y)\to(x,\,{k}y)\): a vertical stretch' + (r', with a reflection in the \(x\)-axis' if k and k < 0 else ''),
            'k_neg': rf'\((x,y)\to\left(\frac{{x}}{{{k}}},\,y\right)\): a horizontal stretch'
                     + (r', with a reflection in the \(y\)-axis' if k and k < 0 else '')}[form]
    s = rf"The rule is {rule}. So \(({p},\,{q_})\) goes to \({_pt_tex(*img)}\)."
    record('m67_s6_reflect', form=form, p=p, q=q_, k=k if k else 0)
    return practice(q, s, 'Outside the bracket acts on y; inside the bracket acts on x, the opposite way.', 1, _pt(*img),
                    atype='point', fmt='e.g. (4, −1)', answer_slips=_slips((_pt(*slip), note)))


@practice_kind('K344')
def gt6_combined(tier):
    while True:
        x0, y0 = random.randint(-4, 6), random.randint(-5, 5)
        a = random.choice((2, 3, -1, -2, F(1, 2)))
        b = random.choice((2, 3)) if tier == I_ else random.choice((-2, -3))      # difficult: a reflection inside too
        c = b * random.choice((-3, -2, -1, 1, 2, 3))
        k = random.randint(-5, 5)
        nx, ny = F(x0 - c, b), a * y0 + k
        sx = F(x0, b) - c
        if sx != nx:
            break
    a_tex = '' if a == 1 else ('-' if a == -1 else (frac_tex(F(a)) if F(a).denominator != 1 else str(a)))
    inner = _lin(b, c)
    eq = rf"y = {a_tex}f({inner}){f'{k:+d}' if k else ''}"
    q = (rf"The graph of \(y = f(x)\) passes through \(({x0},\,{y0})\). Find the image of this point on the graph of \({eq}\).")
    cb = F(c, b)
    sgn = '+' if cb > 0 else '-'
    a_num = '1' if a == 1 else '-1' if a == -1 else (frac_tex(F(a)) if F(a).denominator != 1 else str(a))
    s = (rf"Take \({b}\) out of the bracket: \(f({inner}) = f\left({b}\left(x{sgn}{frac_tex(abs(cb))}\right)\right)\). "
         rf"Inside: divide the \(x\)-value by \({b}\), then move it by \({frac_tex(-cb)}\): "
         rf"\(x = \dfrac{{{x0}}}{{{b}}}{'-' if cb > 0 else '+'}{frac_tex(abs(cb))} = {frac_tex(nx)}\). "
         rf"Outside: \(y = {a_num}\times({y0}){k:+d} = {frac_tex(F(ny))}\). The image is \({_pt_tex(nx, ny)}\).")
    record('m67_s6_combined', a=frac_key(F(a)), b=b, c=c, k=k, x0=x0, y0=y0, derived=('a',))
    return practice(q, s, 'Take b out of the bracket first: the x-value solves bx + c = x₀; the y-value is a·y₀ + k.', 3,
                    _pt(nx, ny), atype='point', fmt='e.g. (3/2, −1)', answer_slips=_slips((_pt(sx, ny), 'k67.bracket_b_first')))


@practice_kind('K345')
def gt6_rational(tier):
    while True:
        a, b = random.choice(NONUNIT), random.randint(-9, 9)
        c = 1 if tier == I_ else random.choice((2, 3))
        d = random.choice([v for v in range(-6, 7) if v])
        if a * d - b * c != 0:
            break
    cx_, cy = F(-d, c), F(a, c)
    m = F(b * c - a * d, c * c)
    q = (rf"The graph of \(f(x) = \dfrac{{{_lin(a, b)}}}{{{_lin(c, d)}}}\) is the graph of \(y = \dfrac{{1}}{{x}}\) transformed "
         rf"(stretched, maybe reflected, and moved). Find the point where its two asymptotes cross.")
    if c == 1:
        r = b - a * d
        s = (rf"Write the top as a number times the bottom plus a remainder: \(f(x) = {a}{'+' if r > 0 else '-'}"
             rf"\dfrac{{{abs(r)}}}{{{_lin(c, d)}}}\). The asymptotes are \(x = {frac_tex(cx_)}\) (the bottom is 0) and "
             rf"\(y = {frac_tex(cy)}\), so they cross at \({_pt_tex(cx_, cy)}\).")
    else:
        s = (rf"The vertical asymptote is where the bottom is 0: \({_lin(c, d)} = 0\), so \(x = {frac_tex(cx_)}\). The "
             rf"horizontal asymptote is \(y = \dfrac{{{a}}}{{{c}}} = {frac_tex(cy)}\) (the numbers in front of \(x\)). "
             rf"They cross at \({_pt_tex(cx_, cy)}\).")
    record('m67_s6_rational_centre', a=a, b=b, c=c, d=d)
    slips = [(_pt(-cx_, cy), 'k67.centre_sign')]
    if c != 1:
        slips.append((_pt(cx_, a), 'k67.centre_a_over_c'))
    return practice(q, s, 'The vertical asymptote is where the bottom is 0; the horizontal one is y = a/c.', 2,
                    _pt(cx_, cy), atype='point', fmt='e.g. (−2, 3)', answer_slips=_slips(*slips))


@practice_kind('K346')
def gt6_sine_range(tier):
    fn = random.choice(('sin', 'cos'))
    lam = random.choice((2, 3, 4, 5)) * (random.choice((1, -1)) if tier != F_ else 1)
    a = random.choice((2, 3, 4)) if tier != F_ else random.choice((1, 2, 3))
    b = random.choice((0, 1, -2)) if tier == D_ else 0
    c = random.choice((-4, -3, -2, -1, 1, 2, 3, 5))
    arg = ('x' if a == 1 else f'{a}x') + (f'{b:+d}' if b else '')
    q = rf"Find the range of \(f(x) = {lam}\{fn}({arg}){c:+d}\). Write it as an interval."
    lo, hi = c - abs(lam), c + abs(lam)
    s = (rf"\(\{fn}\) takes every value in \([-1,\,1]\). Multiplying by \({lam}\) gives \([{-abs(lam)},\,{abs(lam)}]\); adding "
         rf"\({c}\) moves it to \([{lo},\,{hi}]\). The number inside the bracket does not change the range.")
    record('m67_s6_sine_range', fn=fn, lam=lam, a=a, b=b, c=c)
    slips = [(ivl(-abs(lam), abs(lam), True, True), 'k67.range_forgot_shift')]
    if abs(a) != abs(lam) and a != 1:
        slips.append((ivl(c - a, c + a, True, True), 'k67.range_b_amplitude'))
    return practice(q, s, 'sin and cos take values from −1 to 1: multiply by the amplitude, then add the number outside.',
                    1, ivl(lo, hi, True, True), atype='interval', fmt='e.g. [−1, 5]', answer_slips=_slips(*slips))


# =====================================================================================================================
# 5p_rational_functions
# =====================================================================================================================

@practice_kind('K349')
def rf6_asymptote(tier):
    while True:
        a, b = random.choice(NONUNIT), random.randint(-9, 9)
        c = 1 if tier == F_ else random.choice((2, 3, -2, 4))
        d = random.choice([v for v in range(-8, 9) if v])
        if a * d - b * c != 0 and F(b, d) != F(a, c) and F(-d, c) != F(d, c) and (tier != D_ or b):
            break
    which = random.choice(('v', 'h'))
    f_tex = rf"\dfrac{{{_lin(a, b)}}}{{{_lin(c, d)}}}"
    if tier == D_:                          # difficult: the terms written the other way round, constant first
        f_tex = rf"\dfrac{{{b}{'+' if a > 0 else '-'}{'' if abs(a) == 1 else abs(a)}x}}{{{d}{'+' if c > 0 else '-'}{'' if abs(c) == 1 else abs(c)}x}}" \
            if b else f_tex
    if which == 'v':
        val, eq = F(-d, c), 'x'
        q = (rf"Find the vertical asymptote of \(f(x) = {f_tex}\). Give the number \(k\) in its equation \(x = k\).")
        s = rf"The bottom is 0 when \({_lin(c, d)} = 0\), that is \(x = {frac_tex(val)}\). The asymptote is \(x = {frac_tex(val)}\)."
        slips = [(_num_key(F(d, c)), 'k67.asym_v_sign')]
    else:
        val, eq = F(a, c), 'y'
        q = (rf"Find the horizontal asymptote of \(f(x) = {f_tex}\). Give the number \(k\) in its equation \(y = k\).")
        s = (rf"Far to the left and right, the \(x\)-terms decide: \(y = \dfrac{{{a}}}{{{c}}} = {frac_tex(val)}\), the number in "
             rf"front of \(x\) on top over the number in front of \(x\) below.")
        slips = [(_num_key(F(b, d)), 'k67.asym_h_constants')]
    record('m67_s6_asymptote', which=which, a=a, b=b, c=c, d=d)
    return practice(q, s, 'Vertical: where the bottom is 0. Horizontal: the number in front of x on top over the one below.',
                    1, _num_key(val), atype='fraction', answer_slips=_slips(*[(v, n) for v, n in slips if v != _num_key(val)]))


@practice_kind('K350')
def rf6_meet_inequality(tier):
    rel = random.choice(('>', '<', '>=', '<='))
    if tier == F_:
        r1, r2 = sorted(random.sample(range(-5, 6), 2))
        m, c = random.randint(-4, 4), random.randint(-6, 6)
        p, q0 = m - (r1 + r2), c + r1 * r2
        f, g = X ** 2 + p * X + q0, m * X + c
        diff = sp.expand(f - g)
        form = 'parabola'
        why = rf"\(f(x)-g(x) = {tex(diff)} = ({_lin(1, -r1)})({_lin(1, -r2)})\)"
        rec = {'p': p, 'q': q0, 'm': m, 'c': c}
    elif tier == I_:
        r1, r2 = sorted(random.sample(range(-5, 6), 2))
        m, c = random.randint(-4, 4), random.randint(-6, 6)
        p, q0 = m + r1 + r2, c - r1 * r2
        f, g = X ** 2 + p * X + q0, 2 * X ** 2 + m * X + c
        diff = sp.expand(f - g)
        form = 'two_parab'
        why = (rf"\(f(x)-g(x) = {tex(diff)}\) \(= -({_lin(1, -r1)})({_lin(1, -r2)})\) (the minus in front makes it "
               r"positive between the two roots and negative outside them)")
        rec = {'p': p, 'q': q0, 'm': m, 'c': c}
    else:
        while True:
            r1, r2 = sorted(random.sample([v for v in range(-5, 6) if v], 2))
            k, c = -r1 * r2, -(r1 + r2)
            if k:
                break
        f, g = k / X, X + c
        diff = sp.factor((k - X ** 2 - c * X) / X)
        form = 'hyper'
        why = (rf"\(f(x)-g(x) = \dfrac{{{k}-x^2{-c:+d}x}}{{x}}\)".replace('+0x', '').replace('-0x', '')
               + r", with a sign table for the top and the bottom (\(x = 0\) is never a solution)")
        rec = {'k': k, 'c': c}
    sol = solve_set(_REL[rel](f - g))
    key_ = set_key(sol)
    q = (rf"\(f(x) = {tex(f)}\) and \(g(x) = {tex(g)}\). Solve \(f(x){_REL_TEX[rel]} g(x)\). Write the answer as an "
         rf"interval or a union of intervals.")
    s = f"Study the sign of {why}. The graphs meet at \\(x = {r1}\\) and \\(x = {r2}\\). The solution is \\({set_tex(sol)}\\)."
    record('m67_s6_meet_ineq', form=form, rel=rel, **rec)
    slips = [_set_slip(solve_set(_REL[_REL_FLIP[rel]](f - g)),
                       'k67.leading_negative' if form == 'two_parab' else 'k67.sign_reversed', key_)]
    if form == 'hyper':
        slips.append(_set_slip(solve_set(_REL[rel](k - X * (X + c))), 'k67.multiply_by_x', key_))
    return practice(q, s, 'Get 0 on one side: study the sign of f(x) − g(x).', 2, key_, atype='interval', fmt=_FMT_SET,
                    answer_slips=_slips(*[sl for sl in slips if sl]))


@practice_kind('K351')
def rf6_fraction_ineq(tier):
    rel = random.choice(('>', '<', '>=', '<='))
    while True:
        a, b = random.choice(NONUNIT), random.randint(-9, 9)
        c = 1 if tier != D_ else random.choice((2, -1, 3))
        d = random.randint(-6, 6)
        # foundational: compared with 0; intermediate: with k, moved over first; difficult: c ≠ 1 as well
        k = 0 if tier == F_ else random.choice((1, 2, 3, -2, -1))
        if a - k * c == 0 or a * d - b * c == 0:
            continue
        f = (a * X + b) / (c * X + d)
        sol = solve_set(_REL[rel](f - k))
        if sol not in (sp.EmptySet, sp.Reals):
            break
    key_ = set_key(sol)
    top = sp.expand(a * X + b - k * (c * X + d))
    q = (rf"Solve \(\dfrac{{{_lin(a, b)}}}{{{_lin(c, d)}}}{_REL_TEX[rel]} {k}\). Write the answer as an interval or a union "
         rf"of intervals.")
    first = '' if k == 0 else \
        (rf"Get 0 on one side and write one fraction: \(\dfrac{{{_lin(a, b)}-{k}({_lin(c, d)})}}{{{_lin(c, d)}}} = "
         rf"\dfrac{{{tex(top)}}}{{{_lin(c, d)}}}{_REL_TEX[rel]} 0\). ".replace('-1(', '-(').replace('--', '+'))
    s = (first + rf"A sign table with \(x = {frac_tex(F(-int(top.coeff(X, 0)), int(top.coeff(X, 1))))}\) and "
           rf"\(x = {frac_tex(F(-d, c))}\) (never included) gives \({set_tex(sol)}\).")
    record('m67_s6_fraction_ineq', rel=rel, a=a, b=b, c=c, d=d, k=k)
    slips = [_set_slip(solve_set(_REL[rel](a * X + b - k * (c * X + d))), 'k67.fraction_cross_multiply', key_)]
    if rel in ('>=', '<='):
        slips.append(_set_slip(sp.Union(sol, sp.FiniteSet(sp.Rational(-d, c))), 'k67.sign_pole_included', key_))
    return practice(q, s, 'Do not multiply by the bottom (its sign changes): get 0 on one side, make one fraction and use '
                    'a sign table.', 3, key_, atype='interval', fmt=_FMT_SET, answer_slips=_slips(*[sl for sl in slips if sl]))


@practice_kind('K352')
def rf6_variations(tier):
    if tier == I_:
        a, h, k = random.choice((1, -1, 2, -2)), random.randint(-5, 5), random.randint(-6, 6)
        f = sp.expand(a * (X - h) ** 2 + k)
        want = 'increases'
        sol = sp.Interval(h, sp.oo) if a > 0 else sp.Interval(-sp.oo, h)
        other = sp.Interval(-sp.oo, h) if a > 0 else sp.Interval(h, sp.oo)
        q = rf"Find the interval on which \(f(x) = {tex(f)}\) increases."
        s = (rf"Complete the square: \(f(x) = {'' if a == 1 else '-' if a == -1 else a}({_lin(1, -h)})^2{k:+d}\). "
             rf"With \(a{'>' if a > 0 else '<'}0\), \(f\) {'decreases to its minimum' if a > 0 else 'increases to its maximum'} at "
             rf"\(x = {h}\), then {'increases' if a > 0 else 'decreases'}. So \(f\) increases on \({set_tex(sol)}\).").replace('+0\\)', '\\)')
        record('m67_s6_variations', form='quad', p2=a, p1=int(-2 * a * h), p0=int(a * h * h + k))
        slips = [(set_key(other), 'k67.variation_direction')]
        fmt = 'e.g. [3, +∞['
    else:
        while True:
            a, b, d = random.choice(NONUNIT), random.randint(-9, 9), random.choice([v for v in range(-5, 6) if v])
            m = b - a * d
            if m:
                break
        f = (a * X + b) / (X + d)
        want = 'increases' if m < 0 else 'decreases'
        sol = sp.Union(sp.Interval.open(-sp.oo, -d), sp.Interval.open(-d, sp.oo))
        q = (rf"Find the intervals on which \(f(x) = \dfrac{{{_lin(a, b)}}}{{{_lin(1, d)}}}\) {want}. Write them joined "
             rf"by U.")
        s = (rf"Write \(f(x) = {a}+\dfrac{{{m}}}{{{_lin(1, d)}}}\). With \({m}{'<' if m < 0 else '>'}0\), \(f\) {want} on "
             rf"\(]-\infty,{-d}[\) and on \(]{-d},+\infty[\), each separately (not across the asymptote \(x = {-d}\), "
             rf"‖ in the table). Joined by U: \({set_tex(sol)}\).")
        record('m67_s6_variations', form='hyper', a=a, b=b, d=d, want_word=want)
        slips = [('R', 'k67.variation_asymptote_kept')]
        fmt = 'e.g. ]−∞, 2[ U ]2, +∞['
    key_ = set_key(sol)
    return practice(q, s, 'Write the function in a form you know (vertex form, or a number plus m/(x − h)), then read the '
                    'arrows.', 2, key_, atype='interval', fmt=fmt, answer_slips=_slips(*[(v, n) for v, n in slips if v != key_]))


# =====================================================================================================================
# Phase 4b: the second wave (K318 K324 K325 K331 K332 K337 K338 K339 K347 K348 K353 K354 K355)
# =====================================================================================================================

def _small(*pairs):
    """The names of the recorded numbers the question does not print (0, 1 or −1 in front of a term)."""
    return tuple(n for n, v in pairs if v in (0, 1, -1))


@practice_kind('K318')
def fd6_solve_value(tier):
    while True:
        r1, r2 = sorted(random.sample(range(-6, 7), 2))
        a = 1 if tier == I_ else random.choice((2, 3, -1, -2))
        m = random.choice([v for v in range(-9, 10) if v])
        b, c = -a * (r1 + r2), a * r1 * r2 + m
        if abs(c) <= 30:
            break
    f = a * X ** 2 + b * X + c
    q = rf"\(f(x) = {tex(f)}\). Find every value of \(x\) with \(f(x) = {m}\)."
    lead = '' if a == 1 else ('-' if a == -1 else str(a))
    s = (rf"Set \(f(x) = {m}\) and bring \({m}\) across: \({tex(f - m)} = 0\), which factorises as "
         rf"\({lead}{_fac_tex(r1)}{_fac_tex(r2)} = 0\). So \(x = {r1}\) or \(x = {r2}\).")
    record('m67_s6_solve_value', a=a, b=b, c=c, m=m, derived=_small(('a', a), ('b', b), ('c', c)))
    slips = [(f'{-r2}, {-r1}', 'k67.solve_value_sign')]
    zeros = sp.solve(f, X)
    if len(zeros) == 2 and all(z.is_rational for z in zeros):
        zs = sorted(zeros, key=float)
        slips.append((', '.join(_num_key(F(int(z.p), int(z.q))) for z in zs), 'k67.solve_value_zero'))
    return practice(q, s, 'Set f(x) equal to the value, move it across so that one side is 0, then factorise.', 2,
                    f'{r1}, {r2}', atype='exact_list', fmt='e.g. −2, 5', answer_slips=_slips(*slips))


@practice_kind('K324')
def fp6_periodic_value(tier):
    while True:
        T = random.choice((2, 3, 4, 5))
        p2, p1, p0 = random.choice((1, -1)), random.randint(-4, 4), random.randint(-5, 5)
        x0 = random.randint(0, T - 1)
        n = random.randint(3, 15)
        at = x0 + n * T if tier == I_ else x0 - n * T
        f = p2 * X ** 2 + p1 * X + p0
        val = int(f.subs(X, x0))
        if int(f.subs(X, at)) != val:
            break
    q = (rf"\(f\) is periodic with period \({T}\), and \(f(x) = {tex(f)}\) for \(0\leq x < {T}\). "
         rf"Find \(f({at})\).")
    if at >= 0:
        how = rf"\({at} = {x0}+{n}\times {T}\)"
    else:
        how = rf"\({at} = {x0}-{n}\times {T}\)"
    s = (rf"Subtract or add whole periods until you are in \([0,\,{T}[\): {how}, so \(f({at}) = f({x0}) = {val}\). "
         rf"The formula holds only for \(0\leq x < {T}\).")
    record('m67_s6_periodic_value', T=T, p2=p2, p1=p1, p0=p0, at=at, derived=_small(('p2', p2), ('p1', p1), ('p0', p0)))
    slips = [(str(int(f.subs(X, at))), 'k67.periodic_formula_outside')]
    if at < 0:
        trunc = -((-at) % T)
        if trunc != x0:
            slips.append((str(int(f.subs(X, trunc))), 'k67.periodic_negative_rest'))
    return practice(q, s, 'Add or subtract whole periods to bring the x-value into the interval where the formula holds.',
                    2, str(val), atype='number', answer_slips=_slips(*slips))


_PARITY_POOL = {
    'even': ('x^2/2-3', '4-x^2/2', 'x^4/16-x^2+2', '3*cos(x)'),
    'odd': ('x^3/8', 'x^3/8-x', '3*sin(x)', 'x^3/16+x/2'),
    'shift_even': ('(x-1)^2/2-3', '(x+1)^2/2-2', '3-(x-2)^2/2', '3*cos(x-1)'),
    'shift_odd': ('(x-1)^3/8', '(x+1)^3/8+1', '3*sin(x)+2'),
    'neither': ('x/2+1', '2^x/4', '2-x/2'),
}


def _curve(expr_key, lo=-4.0, hi=4.0):
    fn = sp.lambdify(X, fx(expr_key), 'math')
    return sample(fn, lo, hi)


@mcq_kind('K325')
def fp6_parity_graph(tier):
    from generators.eursc.maths67_kinds_s6_tools import panels_svg
    want = 'Even' if tier == F_ else random.choice(('Even', 'Odd'))
    if want == 'Even':
        picks = [('even', None), ('odd', 'k67.parity_graph_odd'), ('shift_even', 'k67.parity_graph_shifted'),
                 ('neither', None)]
    else:
        picks = [('odd', None), ('even', 'k67.parity_graph_even'), ('shift_odd', 'k67.parity_graph_shifted'),
                 ('neither', None)]
    fns = [(random.choice(_PARITY_POOL[g]), n) for g, n in picks]
    order = _shuffled(range(4))                       # order[k]: the function drawn in graph k + 1
    texts = [f'Graph {k + 1}' for k in range(4)]
    right = texts[order.index(0)]
    notes = {texts[order.index(j)]: n for j, (_, n) in enumerate(fns) if n}
    o, letter = _fixed_options(texts, right, notes)
    svg = panels_svg([[_curve(fns[order[k]][0])] for k in range(4)], -4, 4, -6, 6, y_step=2,
                     aria='Four graphs numbered 1 to 4')
    q = f"Which graph shows {'an even' if want == 'Even' else 'an odd'} function?{svg}"
    if want == 'Even':
        why = (r"An even function has \(f(-x) = f(x)\): its graph is symmetric in the \(y\)-axis (fold the page along "
               r"the \(y\)-axis and the two halves match).")
    else:
        why = (r"An odd function has \(f(-x) = -f(x)\): its graph is symmetric about the origin (a half turn about "
               r"\((0,\,0)\) leaves it the same).")
    s = f"{why} Only {right} does this. Answer: <strong>{letter}</strong>"
    record('m67_s6_parity_graph', want=want, **{f'p{k}': fns[order[k]][0] for k in range(4)})
    return q, s, 'Even: symmetric in the y-axis. Odd: symmetric about the origin (a half turn).', 1, o, letter


@practice_kind('K331')
def cf6_compose_value(tier):
    while True:
        f, g = _fn_pair(tier)
        if tier == I_ and not f.is_polynomial(X):
            continue
        order = random.choice(('fg', 'gf'))
        at = random.randint(-4, 4)
        inner, outer = (g, f) if order == 'fg' else (f, g)
        mid = inner.subs(X, at)
        val = outer.subs(X, mid)
        other = (f if order == 'gf' else g).subs(X, (g if order == 'gf' else f).subs(X, at))
        if val != other and abs(val) <= 200:
            break
    shown = r'(f\circ g)' if order == 'fg' else r'(g\circ f)'
    i_name, o_name = ('g', 'f') if order == 'fg' else ('f', 'g')
    q = rf"\(f(x) = {tex(f)}\) and \(g(x) = {tex(g)}\). Find \({shown}({at})\)."
    s = (rf"\({shown}({at}) = {o_name}\big({i_name}({at})\big)\): first \({i_name}({at}) = {mid}\), then "
         rf"\({o_name}({mid}) = {val}\).")
    record('m67_s6_compose_value', f_fn=key(f), g_fn=key(g), order=order, at=at)
    slips = [(str(other), 'k67.compose_order'), (str(f.subs(X, at) * g.subs(X, at)), 'k67.compose_product')]
    return practice(q, s, f'{o_name}∘{i_name} means {i_name} first, then {o_name}.', 1, str(val), atype='number',
                    answer_slips=_slips(*[(v, n) for v, n in slips if v != str(val)]))


@mcq_kind('K332')
def cf6_order(tier):
    while True:
        f, g = _fn_pair(tier)
        if not f.is_polynomial(X):
            continue
        combos = {'fg': sp.expand(f.subs(X, g)), 'gf': sp.expand(g.subs(X, f)), 'prod': sp.expand(f * g),
                  'sum': sp.expand(f + g)}
        if len({sp.srepr(v) for v in combos.values()}) == 4:
            break
    want = random.choice(('fg', 'gf'))
    label = {'fg': r"\(h(x) = f\big(g(x)\big)\)", 'gf': r"\(h(x) = g\big(f(x)\big)\)",
             'prod': r"\(h(x) = f(x)\times g(x)\)", 'sum': r"\(h(x) = f(x)+g(x)\)"}
    note = {'fg': 'k67.compose_order', 'gf': 'k67.compose_order', 'prod': 'k67.compose_product', 'sum': None}
    right = label[want]
    texts = _shuffled(label.values())
    o, letter = _fixed_options(texts, right, {label[c]: note[c] for c in label if c != want and note[c]})
    h = combos[want]
    q = rf"\(f(x) = {tex(f)}\) and \(g(x) = {tex(g)}\). Which is \(h(x) = {tex(h)}\)?"
    inner, outer = ('g', 'f') if want == 'fg' else ('f', 'g')
    s = (rf"Put \({inner}(x)\) in place of \(x\) in \({outer}(x)\): \({outer}\big({inner}(x)\big) = {tex(h)}\). "
         rf"The other order gives \({tex(combos['gf' if want == 'fg' else 'fg'])}\). Answer: <strong>{letter}</strong>")
    record('m67_s6_order', f_fn=key(f), g_fn=key(g), h_fn=key(h))
    return q, s, 'Work out f(g(x)) and g(f(x)) and compare them with h(x).', 1, o, letter


@practice_kind('K337')
def if6_inverse_value(tier):
    if tier == F_:
        while True:
            a, b = random.choice(NONUNIT), random.randint(-9, 9)
            m = random.randint(-12, 12)
            if b and (m - b) % a == 0 and m != b:
                break
        f = a * X + b
        val = F(m - b, a)
        q = rf"\(f(x) = {tex(f)}\). Find \(f^{{-1}}({m})\)."
        s = (rf"\(f^{{-1}}({m})\) is the \(x\) with \(f(x) = {m}\): \({tex(f)} = {m}\), so \({a}x = {m - b}\) and "
             rf"\(x = {_num_tex(val)}\).")
        record('m67_s6_inverse_value', form='lin', a=a, b=b, m=m)
    else:
        form = random.choice(('cube', 'root'))
        if form == 'cube':
            c, r = random.choice([v for v in range(-9, 10) if v]), random.choice((-3, -2, -1, 2, 3))
            m = r ** 3 + c
            f = X ** 3 + c
            val = F(r)
            q = rf"\(f(x) = {tex(f)}\). Find \(f^{{-1}}({m})\)."
            s = (rf"Solve \(f(x) = {m}\): \(x^3 = {m - c}\), so \(x = \sqrt[3]{{{m - c}}} = {r}\).")
            record('m67_s6_inverse_value', form='cube', c=c, m=m)
        else:
            c, r = random.choice([v for v in range(-9, 10) if v]), random.randint(1, 5)
            m = r
            f = sp.sqrt(X + c)
            val = F(r * r - c)
            q = rf"\(f(x) = \sqrt{{{_lin(1, c)}}}\), \(x\geq {-c}\). Find \(f^{{-1}}({m})\)."
            s = (rf"Solve \(f(x) = {m}\): \(\sqrt{{{_lin(1, c)}}} = {m}\), square: \({_lin(1, c)} = {m * m}\), so "
                 rf"\(x = {r * r - c}\).")
            record('m67_s6_inverse_value', form='root', c=c, m=m)
    fm = f.subs(X, m)
    slips = []
    if fm.is_rational:
        slips.append((_num_key(F(int(fm.p), int(fm.q))), 'k67.inverse_evaluated'))
        if fm != 0:
            slips.append((_num_key(1 / F(int(fm.p), int(fm.q))), 'k67.inverse_reciprocal'))
    return practice(q, s, 'f⁻¹(b) is the x-value with f(x) = b: set f(x) = b and solve.', 1, _num_key(val),
                    atype='fraction', answer_slips=_slips(*[(v, n) for v, n in slips if v != _num_key(val)]))


@practice_kind('K338')
def if6_domain(tier):
    form = random.choice(('root', 'neg_root', 'frac')) if tier != D_ else 'square'
    h, k = random.choice([v for v in range(-6, 7) if v]), random.choice([v for v in range(-6, 7) if v])
    if form == 'root':
        f_tex = rf"\sqrt{{{_lin(1, -h)}}}{k:+d}"
        dom, rng = sp.Interval(h, sp.oo), sp.Interval(k, sp.oo)
        why = rf"\(\sqrt{{{_lin(1, -h)}}}\) takes every value \(\geq 0\), so \(f(x)\geq {k}\)"
        record('m67_s6_inv_domain', form=form, h=h, k=k)
    elif form == 'neg_root':
        f_tex = rf"{k}-\sqrt{{{_lin(1, -h)}}}"
        dom, rng = sp.Interval(h, sp.oo), sp.Interval(-sp.oo, k)
        why = rf"\(\sqrt{{{_lin(1, -h)}}}\geq 0\) is subtracted, so \(f(x)\leq {k}\)"
        record('m67_s6_inv_domain', form=form, h=h, k=k)
    elif form == 'frac':
        while True:
            a, b, d = random.choice(NONUNIT), random.randint(-9, 9), random.choice([v for v in range(-6, 7) if v])
            if a * d != b:
                break
        f_tex = rf"\dfrac{{{_lin(a, b)}}}{{{_lin(1, d)}}}"
        dom = sp.Complement(sp.S.Reals, sp.FiniteSet(-d))
        rng = sp.Complement(sp.S.Reals, sp.FiniteSet(a))
        why = rf"\(f(x)\) takes every value except the horizontal asymptote \(y = {a}\)"
        record('m67_s6_inv_domain', form=form, a=a, b=b, d=d, derived=_small(('b', b)))
    else:
        f_tex = rf"(x{-h:+d})^2{k:+d}"
        dom, rng = sp.Interval(h, sp.oo), sp.Interval(k, sp.oo)
        why = rf"for \(x\geq {h}\) the square takes every value \(\geq 0\), so \(f(x)\geq {k}\)"
        record('m67_s6_inv_domain', form=form, h=h, k=k)
    cond = {'root': '', 'neg_root': '', 'frac': '', 'square': rf", \(x\geq {h}\)"}[form]
    q = rf"\(f(x) = {f_tex}\){cond}. Find the domain of \(f^{{-1}}\)."
    s = (rf"The domain of \(f^{{-1}}\) is the range of \(f\) (the inverse swaps \(x\) and \(y\)): {why}. "
         rf"So the domain of \(f^{{-1}}\) is \({set_tex(rng)}\).")
    slips = [_set_slip(dom, 'k67.inverse_domain_is_domain', set_key(rng))]
    return practice(q, s, 'The inverse swaps x and y: its domain is the range of f.', 2, set_key(rng), atype='interval',
                    fmt=_FMT_SET, answer_slips=_slips(*[sl for sl in slips if sl]))


@practice_kind('K339')
def if6_restrict(tier):
    while True:
        a = random.choice((1, 1, 2, -1))
        h = F(random.randint(-8, 8), random.choice((1, 2)) if a == 1 else 1)
        b = -2 * a * h
        c = random.randint(-6, 6)
        if b.denominator == 1 and b != 0:
            b = int(b)
            break
    side = random.choice(('right', 'left'))
    p = int(h) + random.randint(1, 4) if side == 'right' else int(h) - random.randint(1, 4)
    if (side == 'right' and p <= h) or (side == 'left' and p >= h):
        p = int(h) + (2 if side == 'right' else -2)
    f = a * X ** 2 + b * X + c
    right = ivl(h, sp.oo, True) if side == 'right' else ivl(-sp.oo, h, False, True)
    q = (rf"\(f(x) = {tex(f)}\). Give the largest interval of the form \([h,\,+\infty[\) or \(]-\infty,\,h]\) that "
         rf"contains \({p}\) and on which \(f\) has an inverse.")
    s = (rf"A parabola turns at its vertex: \(x = -\dfrac{{b}}{{2a}} = -\dfrac{{{b}}}{{{2 * a}}} = {frac_tex(h)}\). On "
         rf"each side of it \(f\) is one-to-one. \({p}\) is on the {side} of \({frac_tex(h)}\), so the interval is "
         rf"\({ivl_tex(h, sp.oo, True) if side == 'right' else ivl_tex(-sp.oo, h, False, True)}\).")
    record('m67_s6_restrict', a=a, b=b, c=c, p=p, derived=_small(('a', a), ('c', c)))
    slips = [(ivl(-sp.oo, h, False, True) if side == 'right' else ivl(h, sp.oo, True), 'k67.restrict_wrong_side'),
             (ivl(-h, sp.oo, True) if side == 'right' else ivl(-sp.oo, -h, False, True), 'k67.restrict_vertex_sign'),
             (ivl(h, sp.oo) if side == 'right' else ivl(-sp.oo, h), 'k67.restrict_open')]
    return practice(q, s, 'Find the vertex x = −b/(2a): f has an inverse on each side of it.', 2, right, atype='interval',
                    fmt='e.g. [3, +∞[', answer_slips=_slips(*[(v, n) for v, n in slips if v != right]))


@practice_kind('K347')
def gt6_sine_period(tier):
    fn = random.choice(('sin', 'cos'))
    if tier == F_:
        b = F(random.choice((2, 3, 4, 5, 6)))
    else:
        b = random.choice((F(1, 2), F(1, 3), F(2, 3), F(3, 2), F(3, 4), F(-2), F(-3), F(-1, 2)))
    amp = random.choice((2, 3, 4, 5)) * random.choice((1, -1))
    c = random.choice((0, 1, -2, 3))
    d = random.choice((0, 1, -1, 2, -3))
    top = 'x' if abs(b.numerator) == 1 else f'{abs(b.numerator)}x'
    b_tex = ('-' if b < 0 else '') + (rf"\frac{{{top}}}{{{b.denominator}}}" if b.denominator != 1 else top)
    arg = b_tex + (f'{c:+d}' if c else '')
    q = (rf"The graph of \(y = \{fn} x\) is transformed into the graph of \(y = {amp}\{fn}\left({arg}\right)"
         rf"{f'{d:+d}' if d else ''}\). Find the period of the new graph. Give it as a multiple of \(\pi\).")
    period = F(2) / abs(b)
    s = (rf"Only the number in front of \(x\) changes the period: \(\dfrac{{2\pi}}{{|b|}}\) with \(b = {frac_tex(b)}\), "
         rf"so the period is \({frac_tex(period)}\pi\). The \({amp}\) stretches the graph vertically"
         + (' (and reflects it)' if amp < 0 else '') + (r" and the other numbers move it" if c or d else '') + '.')
    record('m67_s6_sine_period', fn=fn, b=frac_key(b), amp=amp, c=c, d=d, derived=('c', 'd'))
    slips = [(frac_key(F(2, abs(amp))), 'k67.period_lambda'), (frac_key(2 * abs(b)), 'k67.period_times')]
    return practice(q, s, 'Only the number in front of x changes the period: 2π/|b|.', 1, frac_key(period),
                    atype='pi_multiple', fmt='e.g. 2/3',
                    answer_slips=_slips(*[(v, n) for v, n in slips if v != frac_key(period)]))


# ---- which drawn graph is y = f(x) transformed --------------------------------------------------------------------

_BASE = ('(x-1)^2/2-2', 'x^3/8-x+1', 'sqrt(x+3)-1', '2-(x+1)^2/2')


def _transform(base, kind, k):
    e = fx(base)
    if kind == 'shift_x':
        return e.subs(X, X - k)
    if kind == 'shift_y':
        return e + k
    if kind == 'stretch_y':
        return k * e
    if kind == 'stretch_x':
        return e.subs(X, k * X)
    if kind == 'reflect_x':
        return -e
    return e.subs(X, -X)


def _transform_tex(kind, k):
    kt = frac_tex(F(k)) if k is not None else ''
    return {'shift_x': rf"f(x{-k:+d})" if k is not None and F(k).denominator == 1 else '',
            'shift_y': rf"f(x){k:+d}" if k is not None and F(k).denominator == 1 else '',
            'stretch_y': rf"{kt}f(x)", 'stretch_x': rf"f({kt}x)" if F(k or 1) != 1 else 'f(x)',
            'reflect_x': r"-f(x)", 'reflect_y': r"f(-x)"}[kind]


def _visible(e):
    fn = sp.lambdify(X, e, 'math')
    pts = [(x, y) for x, y in sample(fn, -5, 5, 80) if y is not None]
    return sum(1 for _, y in pts if -5 <= y <= 5) >= 20


@mcq_kind('K348')
def gt6_which_graph(tier):
    from generators.eursc.maths67_kinds_s6_tools import panels_svg
    while True:
        base = random.choice(_BASE)
        if tier == F_:
            kind = random.choice(('shift_x', 'shift_y'))
        else:
            kind = random.choice(('stretch_y', 'stretch_x', 'reflect_x', 'reflect_y'))
        k = random.choice((2, 3, -2)) if kind in ('shift_x', 'shift_y') else (2 if kind.startswith('stretch') else None)
        if kind == 'shift_x':
            wrong = [(('shift_x', -k), 'k67.translate_inside_sign'), (('shift_y', k), 'k67.transform_inside_outside'),
                     (('shift_y', -k), None)]
        elif kind == 'shift_y':
            wrong = [(('shift_x', k), 'k67.transform_inside_outside'),
                     (('shift_x', -k), 'k67.transform_inside_outside'), (('shift_y', -k), None)]
        elif kind == 'stretch_y':
            wrong = [(('stretch_x', k), 'k67.stretch_direction'), (('shift_y', k), 'k67.stretch_as_shift'),
                     (('stretch_y', F(1, k)), None)]
        elif kind == 'stretch_x':
            wrong = [(('stretch_x', F(1, k)), 'k67.stretch_factor_inverse'), (('stretch_y', k), 'k67.stretch_direction'),
                     (('shift_x', k), None)]
        elif kind == 'reflect_x':
            wrong = [(('reflect_y', None), 'k67.reflect_axis'), (('shift_y', -2), None), (('stretch_y', F(1, 2)), None)]
        else:
            wrong = [(('reflect_x', None), 'k67.reflect_axis'), (('shift_x', 2), None), (('stretch_x', F(1, 2)), None)]
        cands = [_transform(base, kind, k)] + [_transform(base, *w) for w, _ in wrong]
        distinct = all(not sp.simplify(cands[i] - cands[j]) == 0 for i in range(4) for j in range(i + 1, 4))
        if distinct and all(_visible(e) for e in cands + [fx(base)]):
            break
    order = _shuffled(range(4))
    texts = [f'Graph {j + 1}' for j in range(4)]
    right = texts[order.index(0)]
    notes = {texts[order.index(j + 1)]: n for j, (_, n) in enumerate(wrong) if n}
    o, letter = _fixed_options(texts, right, notes)

    def curve(e):
        return sample(sp.lambdify(X, e, 'math'), -5, 5)
    base_svg = graph_svg([curve(fx(base))], -5, 5, -5, 5, aria='The graph of y = f(x)', size=(300, 260))
    svg = panels_svg([[curve(cands[order[j]])] for j in range(4)], -5, 5, -5, 5,
                     aria='Four graphs numbered 1 to 4')
    eq = _transform_tex(kind, k)
    q = f"The graph of \\(y = f(x)\\) is drawn below.{base_svg}Which graph is \\(y = {eq}\\)?{svg}"
    what = {'shift_x': (rf"a number added inside the bracket moves the graph sideways, the opposite way: \(f(x{-k:+d})\) "
                        rf"moves it {abs(k)} to the {'right' if k > 0 else 'left'}") if kind == 'shift_x' else '',
            'shift_y': (rf"a number added outside moves the graph up or down: \(f(x){k:+d}\) moves it {abs(k)} "
                        rf"{'up' if k > 0 else 'down'}") if kind == 'shift_y' else '',
            'stretch_y': rf"a factor outside multiplies every height: a vertical stretch by {k}",
            'stretch_x': rf"a factor of \(x\) inside squeezes the graph sideways: a horizontal stretch by \(\frac{{1}}{{{k}}}\)",
            'reflect_x': r"a minus outside changes the sign of every height: a reflection in the \(x\)-axis",
            'reflect_y': r"a minus on \(x\) swaps left and right: a reflection in the \(y\)-axis"}[kind]
    s = f"For \\(y = {eq}\\): {what}. That is {right}. Answer: <strong>{letter}</strong>"
    rec = {f'p{j}': key(sp.simplify(cands[order[j]])) for j in range(4)}
    if k is None:
        record('m67_s6_which_graph', base=base, kind=kind, **rec)
    else:
        record('m67_s6_which_graph', base=base, kind=kind, k=frac_key(F(k)), **rec)
    return q, s, 'Inside the bracket: sideways and the opposite way. Outside: up and down, as written.', 1, o, letter


# ---- 5p_rational_functions ------------------------------------------------------------------------------------------

@practice_kind('K353')
def rf6_meet_point(tier):
    which = random.choice(('larger', 'smaller'))
    while True:
        r1, r2 = sorted(random.sample(range(-5, 6), 2))
        m = random.choice((1, -1, 2, -2, 3))
        if tier == F_:
            p = random.randint(-5, 5)
            b, c = m - (r1 + r2), p + r1 * r2
            curve = X ** 2 + b * X + c
            c_tex = tex(curve)
            ok = True
            rec = {'form': 'parabola', 'm': m, 'p': p, 'b': b, 'c': c}
            der = _small(('m', m), ('p', p), ('b', b), ('c', c))
        else:
            h = random.choice([v for v in range(-4, 5) if v not in (r1, r2)])
            p = m * h - m * (r1 + r2)
            a = -p * h - m * r1 * r2
            ok = a != 0 and abs(p) <= 15
            curve = a / (X - h)
            c_tex = rf"\dfrac{{{a}}}{{{_lin(1, -h)}}}"
            rec = {'form': 'fraction', 'm': m, 'p': p, 'a': a, 'h': h}
            der = _small(('m', m), ('p', p), ('h', h))
        if ok:
            break
    line = m * X + p
    x0 = r2 if which == 'larger' else r1
    x1 = r1 if which == 'larger' else r2
    y0, y1 = m * x0 + p, m * x1 + p
    q = (rf"The graphs of \(y = {c_tex}\) and \(y = {tex(line)}\) meet at two points. Find the point with the "
         rf"{which} \(x\)-coordinate.")
    if tier == F_:
        work = rf"\({c_tex} = {tex(line)}\), so \({tex(curve - line)} = 0\), \({_fac_tex(r1)}{_fac_tex(r2)} = 0\)"
    else:
        work = (rf"\(\dfrac{{{a}}}{{{_lin(1, -h)}}} = {tex(line)}\); multiply by \({_lin(1, -h)}\): "
                rf"\({tex(sp.expand((X - h) * line - a))} = 0\), so \({'' if m == 1 else ('-' if m == -1 else m)}"
                rf"{_fac_tex(r1)}{_fac_tex(r2)} = 0\)")
    s = (rf"Set the two equal: {work}. So \(x = {r1}\) or \(x = {r2}\); the {which} is \(x = {x0}\), and the line gives "
         rf"\(y = {y0}\). The point is \(({x0},\,{y0})\).")
    record('m67_s6_meet_point', which=which, derived=der, **rec)
    return practice(q, s, 'Set the two expressions equal, solve for x, then put x into the line for y.', 3, _pt(x0, y0),
                    atype='point', fmt='e.g. (2, −3)', answer_slips=_slips((_pt(x1, y1), 'k67.meet_other_point')))


@practice_kind('K354')
def rf6_intercepts(tier):
    while True:
        a, b = random.choice(NONUNIT), random.choice([v for v in range(-9, 10) if v])
        c = 1 if tier == F_ else random.choice((2, 3, -2))
        d = random.choice([v for v in range(-8, 9) if v])
        if a * d != b * c and F(-b, a) != F(-d, c) and F(b, d) != F(a, c):
            break
    which = random.choice(('x', 'y'))
    f_tex = rf"\dfrac{{{_lin(a, b)}}}{{{_lin(c, d)}}}"
    if which == 'x':
        pt = (F(-b, a), 0)
        q = rf"Find the point where the graph of \(f(x) = {f_tex}\) meets the \(x\)-axis."
        s = (rf"On the \(x\)-axis \(y = 0\): a fraction is 0 when its top is 0, \({_lin(a, b)} = 0\), so "
             rf"\(x = {frac_tex(pt[0])}\). The point is \({_pt_tex(*pt)}\).")
        slips = [(_pt(F(-d, c), 0), 'k67.intercept_bottom'), (_pt(0, F(b, d)), 'k67.intercept_other_axis')]
    else:
        pt = (0, F(b, d))
        q = rf"Find the point where the graph of \(f(x) = {f_tex}\) meets the \(y\)-axis."
        s = (rf"On the \(y\)-axis \(x = 0\): \(f(0) = \dfrac{{{b}}}{{{d}}} = {frac_tex(pt[1])}\). The point is "
             rf"\({_pt_tex(*pt)}\).")
        slips = [(_pt(0, F(a, c)), 'k67.intercept_asymptote'), (_pt(F(-b, a), 0), 'k67.intercept_other_axis')]
    record('m67_s6_intercepts', which=which, a=a, b=b, c=c, d=d, derived=_small(('c', c)))
    return practice(q, s, 'x-axis: y = 0, so the top is 0. y-axis: put x = 0.', 1, _pt(*pt), atype='point',
                    fmt='e.g. (−3/2, 0)', answer_slips=_slips(*slips))


@mcq_kind('K355')
def rf6_asymptotes_mcq(tier):
    while True:
        a, b = random.choice(NONUNIT), random.choice([v for v in range(-9, 10) if v])
        c = 1 if tier == F_ else random.choice((2, 3, -2))
        d = random.choice([v for v in range(-8, 9) if v])
        v, hz = F(-d, c), F(a, c)
        pairs = {(v, hz): None, (-v, hz): 'k67.asym_v_sign', (hz, v): 'k67.asym_swapped',
                 (v, F(b, d)): 'k67.asym_h_constants'}
        if a * d != b * c and len(pairs) == 4:
            break

    def opt(pr):
        return rf"\(x = {frac_tex(pr[0])}\) and \(y = {frac_tex(pr[1])}\)"
    right = opt((v, hz))
    texts = _shuffled(opt(pr) for pr in pairs)
    o, letter = _fixed_options(texts, right, {opt(pr): n for pr, n in pairs.items() if n})
    f_tex = rf"\dfrac{{{_lin(a, b)}}}{{{_lin(c, d)}}}"
    q = rf"Which pair gives the vertical and the horizontal asymptote of \(f(x) = {f_tex}\)?"
    s = (rf"Vertical: the bottom is 0 when \(x = {frac_tex(v)}\). Horizontal: far to the left and right the "
         rf"\(x\)-terms decide, \(y = \dfrac{{{a}}}{{{c}}} = {frac_tex(hz)}\). Answer: <strong>{letter}</strong>")
    record('m67_s6_asymptotes_mcq', a=a, b=b, c=c, d=d, derived=_small(('c', c)))
    return q, s, 'Vertical: where the bottom is 0. Horizontal: the number in front of x on top over the one below.', 1, \
        o, letter
