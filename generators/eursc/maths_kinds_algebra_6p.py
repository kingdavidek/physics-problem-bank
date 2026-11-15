"""European School kinds, 6P-only S5 algebra (docs/EURSC_MATHS_S4_S5_PLAN.md, Phase 4).

N17 the factor theorem, f(x) = (x − a)·g(x); N19 the sign of h = f·g with f and g linear; N23 a logarithm from a power;
N24 the log rules; N25 simple exponential and logarithmic equations, checked in the original equation.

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
    frac,
    minus,
    notes_kept,
    num,
    opts,
    poly_text,
    practice,
    sopts,
    tex_frac,
)
from generators.shared.utils import quadratic_roots_format_hint, quadratic_roots_ui_labels
from generators.shared.verify_hook import record

F_, I_, D_ = 'foundational', 'intermediate', 'difficult'


# ══════════════════════════════════════════════════════════════════════════════
# N17 the factor theorem
# ══════════════════════════════════════════════════════════════════════════════

def _expand(roots):
    """Coefficients, highest power first, of the monic polynomial with these roots."""
    out = [1]
    for r in roots:
        out = [a - r * b for a, b in zip(out + [0], [0] + out)]
    return out


def _value(coeffs, x):
    v = 0
    for c in coeffs:
        v = v * x + c
    return v


def _poly(coeffs):
    n = len(coeffs) - 1
    return poly_text([(c, n - i) for i, c in enumerate(coeffs)])


def _bracket(a):
    """x − a as the factor is written: (x - 3), (x + 2)."""
    return f"x {'-' if a > 0 else '+'} {abs(a)}" if a else 'x'


def _factor_text(a):
    return minus(_bracket(a))


def _shows_minus_digit(coeffs, *values):
    """True when the printed question has a minus sign before a digit (negative options are then expected)."""
    n = len(coeffs) - 1
    neg = any(c < 0 and (abs(c) > 1 or i == n) for i, c in enumerate(coeffs))
    return neg or any(v < 0 for v in values)


def _cubic(tier, factor):
    """(coefficients, a): a monic cubic; (x − a) is a factor exactly when ``factor``."""
    a = random.choice([1, 2, -1, -2]) if tier == F_ else random.choice([1, 2, 3, -1, -2, -3])
    r, s = random.sample([v for v in range(-4, 5) if v not in (0, a)], 2)
    coeffs = _expand([a, r, s])
    if not factor:
        coeffs[-1] += random.choice([-3, -2, -1, 1, 2, 3])
    return coeffs, a


@practice_kind('N17', 'quadratic_models', 'fid')
def n17_value(tier):
    coeffs, a = _cubic(tier, random.random() < 0.5)
    v = _value(coeffs, a)
    q = (rf"To test whether \(({_bracket(a)})\) is a factor of \(f(x) = {_poly(coeffs)}\), work out "
         rf"\(f({a})\).")
    verdict = 'it is 0, so the factor theorem says it is a factor' if v == 0 else 'it is not 0, so it is not a factor'
    s = rf"Put x = {minus(a)} into every term: \(f({a}) = {v}\); {verdict}."
    record('es_factor_value', coeffs=tuple(coeffs), a=a)
    return practice(q, s, 'Replace x by the number in every term, powers first.', 2, v)


_YES, _NO = 'yes: f(a) = 0', 'no: f(a) is not 0'


@practice_kind('N17', 'quadratic_models', 'fid')
def n17_is_factor(tier):
    coeffs, a = _cubic(tier, random.random() < 0.5)
    v = _value(coeffs, a)
    texts = [t.replace('(a)', f'({minus(a)})') for t in (_YES, _NO)]
    q = rf"Is \(({_bracket(a)})\) a factor of \(f(x) = {_poly(coeffs)}\)?"
    s = (rf"By the factor theorem, \(({_bracket(a)})\) is a factor exactly when \(f({a}) = 0\). Here \(f({a}) = {v}\). "
         "Answer: {L}")
    record('es_factor_test', coeffs=tuple(coeffs), a=a)
    return choice(q, s, 'Work out f at the number that makes the bracket zero.', 2, texts, texts[0] if v == 0 else texts[1])


@practice_kind('N17', 'quadratic_models', 'id')
def n17_find_k(tier):
    while True:
        a = random.choice([1, 2, 3, -1, -2])
        r, s = random.sample([v for v in range(-5, 6) if v not in (0, a)], 2)
        coeffs = _expand([a, r, s])
        hidden = random.choice([1, 2])        # the coefficient of x (power 1) or of x² (power 2)
        k = coeffs[3 - hidden]
        if k and abs(k) > 1 and all(c for i, c in enumerate(coeffs) if i != 3 - hidden):
            break
    shown = list(coeffs)
    terms = []
    for i, c in enumerate(shown):
        p = 3 - i
        if p == hidden:
            terms.append(('k', p))
        else:
            terms.append((c, p))
    text = []
    for c, p in terms:
        xp = '' if p == 0 else 'x' if p == 1 else f'x^{{{p}}}'
        if c == 'k':
            text.append(f'+ k{xp}')
        elif not text:
            text.append(poly_text([(c, p)]))
        else:
            text.append(f"{'-' if c < 0 else '+'} {abs(c) if abs(c) != 1 or p == 0 else ''}{xp}")
    expr = ' '.join(text)
    q = rf"\(({_bracket(a)})\) is a factor of \(f(x) = {expr}\). Find k."
    s = (rf"By the factor theorem \(f({a}) = 0\). Put x = {minus(a)} in and solve the equation for k: k = {minus(k)}.")
    known = tuple(None if i == 3 - hidden else c for i, c in enumerate(coeffs))
    record('es_factor_k', derived=('hidden',), coeffs=known, a=a, hidden=hidden)
    return practice(q, s, 'The factor theorem says f of that number is zero. Write that equation and solve it for k.', 3, k)


@practice_kind('N17', 'quadratic_models', 'd')
def n17_other_roots(tier):
    a = random.choice([1, 2, 3, -1, -2, -3])
    r, s = random.sample([v for v in range(-6, 7) if v not in (0, a)], 2)
    coeffs = _expand([a, r, s])
    q = (rf"\(f(x) = {_poly(coeffs)}\) and \(f({a}) = 0\). Use the factor \(({_bracket(a)})\) to find the other two "
         rf"solutions of \(f(x) = 0\).")
    quad = _expand([r, s])
    s_ = (rf"\(f({a}) = 0\), so \(f(x) = ({_bracket(a)})({_poly(quad)})\) (divide, or compare coefficients). "
          rf"The quadratic factor is zero at x = {minus(min(r, s))} and x = {minus(max(r, s))}.")
    record('es_factor_roots', coeffs=tuple(coeffs), a=a)
    return practice(q, s_, 'Write f(x) as the bracket times a quadratic, then solve the quadratic.', 3, f'{min(r, s)},{max(r, s)}',
                    'quadratic_roots', quadratic_roots_format_hint(2), answer_labels=quadratic_roots_ui_labels(2))


@mcq_kind('N17', 'quadratic_models', 'fid')
def n17_m_value(tier):
    while True:
        coeffs, a = _cubic(tier, random.random() < 0.4)
        v = _value(coeffs, a)
        times = sum(c * (len(coeffs) - 1 - i) * a if i < len(coeffs) - 1 else c for i, c in enumerate(coeffs))
        tagged = [(_value(coeffs, -a), 'mcq.es_factor_value_sign'), (coeffs[-1], 'mcq.es_factor_constant_only'),
                  (times, 'mcq.es_factor_power_times')]
        ok_sign = v <= 0 or _shows_minus_digit(coeffs, a) or all(t > 0 for t, _ in tagged)
        if len({t for t, _ in tagged} | {v}) == 4 and ok_sign:
            break
    o, letter = opts(v, tagged, fmt=lambda x: minus(x))
    q = rf"\(f(x) = {_poly(coeffs)}\). What is \(f({a})\)?"
    s = rf"Put x = {minus(a)} into every term: \(f({a}) = {v}\). Answer: <strong>{letter}</strong>"
    record('es_factor_value', coeffs=tuple(coeffs), a=a)
    return q, s, 'Replace x by the number in every term, powers first.', 2, o, letter


def _divisors(n):
    n = abs(n)
    return [d for d in range(1, n + 1) if n % d == 0]


@mcq_kind('N17', 'quadratic_models', 'fid')
def n17_m_factor(tier):
    while True:
        a = random.choice([1, 2, 3, -1, -2, -3])
        p, qc = random.randint(-3, 3), random.choice([-5, -3, -2, 2, 3, 5, 7])
        if p * p - 4 * qc >= 0 and math.isqrt(p * p - 4 * qc) ** 2 == p * p - 4 * qc:
            continue                       # the quadratic factor must have no whole roots: one factor only
        coeffs = [1, p - a, qc - a * p, -a * qc]
        others = [d * sg for d in _divisors(coeffs[-1]) for sg in (1, -1)
                  if d * sg not in (a, -a) and _value(coeffs, d * sg) != 0]
        if _value(coeffs, -a) == 0 or len(others) < 2:
            continue
        b1, b2 = random.sample(others, 2)
        break
    tagged = [(_factor_text(-a), 'mcq.es_factor_sign'), (_factor_text(b1), 'mcq.es_factor_divisor'),
              (_factor_text(b2), 'mcq.es_factor_divisor')]
    o, letter = sopts(_factor_text(a), tagged)
    q = rf"Which of these is a factor of \(f(x) = {_poly(coeffs)}\)?"
    s = (rf"\(f({a}) = 0\), so by the factor theorem \(({_bracket(a)})\) is a factor; f is not 0 at the other numbers. "
         rf"Answer: <strong>{letter}</strong>")
    record('es_factor_which', coeffs=tuple(coeffs))
    return q, s, '(x − a) is a factor exactly when f(a) = 0. Try the number that makes each bracket zero.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N19 the sign of h = f·g, f and g linear
# ══════════════════════════════════════════════════════════════════════════════

def _linear(p, z):
    """p·x + q with zero z, as (p, q)."""
    return p, -p * z


def _sign_setup(tier, lead=None):
    z1, z2 = sorted(random.sample(range(-5, 7), 2))
    p1 = random.choice([1, 2, 3]) if tier == F_ else random.choice([1, 2, 3, -1, -2])
    p2 = random.choice([1, 2]) if tier == F_ else random.choice([1, 2, -1])
    if lead is not None and (p1 * p2 > 0) != (lead > 0):
        p2 = -p2
    f, g = _linear(p1, z1), _linear(p2, z2)
    if random.random() < 0.5:
        f, g = g, f
    return f, g, z1, z2


def _lin_tex(fq):
    p, q = fq
    return poly_text([(p, 1), (q, 0)])


def _h_tex(f, g):
    return rf"h(x) = ({_lin_tex(f)})({_lin_tex(g)})"


def _h(f, g, x):
    return (f[0] * x + f[1]) * (g[0] * x + g[1])


@practice_kind('N19', 'quadratic_models', 'f')
def n19_zeros(tier):
    f, g, z1, z2 = _sign_setup(tier)
    q = rf"\({_h_tex(f, g)}\). Find the two values of x where h(x) = 0."
    s = rf"A product is zero when one of its factors is zero: \({_lin_tex(f)} = 0\) or \({_lin_tex(g)} = 0\), so x = {minus(z1)} or x = {minus(z2)}."
    record('es_sign_zeros', f=f, g=g)
    return practice(q, s, 'Set each bracket equal to zero.', 2, f'{z1},{z2}', 'quadratic_roots', quadratic_roots_format_hint(2),
                    answer_labels=quadratic_roots_ui_labels(2))


_SIGNS = ('positive', 'negative', 'zero')


@practice_kind('N19', 'quadratic_models', 'fid')
def n19_sign_at(tier):
    f, g, z1, z2 = _sign_setup(tier)
    x0 = random.choice([z1 - 1, z1 - 2, z2 + 1, z2 + 2] + [x for x in range(z1 + 1, z2)] * 2 + ([z1] if tier != F_ else []))
    v = _h(f, g, x0)
    word = 'zero' if v == 0 else 'positive' if v > 0 else 'negative'
    q = rf"\({_h_tex(f, g)}\). Is h({x0}) positive, negative or zero? Use a sign table rather than working it out."
    s = (rf"The zeros are {minus(z1)} and {minus(z2)}. At x = {minus(x0)} the first bracket is "
         rf"{'positive' if f[0] * x0 + f[1] > 0 else 'negative' if f[0] * x0 + f[1] < 0 else 'zero'} and the second "
         rf"{'positive' if g[0] * x0 + g[1] > 0 else 'negative' if g[0] * x0 + g[1] < 0 else 'zero'}, so h({x0}) is {word}. "
         "Answer: {L}")
    record('es_sign_at', f=f, g=g, x=x0)
    return choice(q, s, 'Find the sign of each bracket at that x, then multiply the signs.', 1, list(_SIGNS), word)


def _regions(z1, z2):
    """The interval statements a sign table gives, keyed by name, in LaTeX (a bare < in the HTML would read as a tag)."""
    return {'outside': rf'\(x \lt {z1}\) or \(x \gt {z2}\)', 'inside': rf'\({z1} \lt x \lt {z2}\)',
            'left': rf'\(x \lt {z1}\)', 'right': rf'\(x \gt {z2}\)', 'above_low': rf'\(x \gt {z1}\)',
            'below_high': rf'\(x \lt {z2}\)'}


_REL = {'>': r'\gt', '<': r'\lt'}


def _where(f, g, ask):
    """'inside' or 'outside': where h > 0 (ask '>') or h < 0 (ask '<')."""
    lead = f[0] * g[0]
    pos_outside = lead > 0
    return 'outside' if (ask == '>') == pos_outside else 'inside'


@practice_kind('N19', 'quadratic_models', 'id')
def n19_interval(tier):
    f, g, z1, z2 = _sign_setup(tier)
    ask = random.choice(['>', '<'])
    regions = _regions(z1, z2)
    texts = [regions[k] for k in ('outside', 'inside', 'left', 'right')]
    correct = regions[_where(f, g, ask)]
    q = rf"\({_h_tex(f, g)}\). For which values of x is \(h(x) {_REL[ask]} 0\)?"
    s = (rf"The zeros are {minus(z1)} and {minus(z2)}. A sign table of the two brackets shows h is "
         rf"{'positive' if f[0] * g[0] > 0 else 'negative'} outside the zeros and "
         rf"{'negative' if f[0] * g[0] > 0 else 'positive'} between them. Answer: {{L}}")
    record('es_sign_interval', f=f, g=g, ask=ask)
    return choice(q, s, 'Make a sign table: the sign of each bracket left of, between and right of the zeros.', 2, texts, correct)


@practice_kind('N19', 'quadratic_models', 'd')
def n19_count(tier):
    while True:
        f, g, z1, z2 = _sign_setup(tier)
        if z2 - z1 >= 3:
            break
    ask = '<' if f[0] * g[0] > 0 else '>'
    q = rf"\({_h_tex(f, g)}\). How many whole numbers x make \(h(x) {_REL[ask]} 0\)?"
    s = (rf"h has the zeros {minus(z1)} and {minus(z2)} and has that sign only between them, zeros excluded: the whole "
         rf"numbers from {minus(z1 + 1)} to {minus(z2 - 1)}, which is {z2 - z1 - 1} numbers.")
    record('es_sign_count', f=f, g=g, ask=ask)
    return practice(q, s, 'Find the zeros and where h has that sign; then count the whole numbers there.', 2, z2 - z1 - 1)


@mcq_kind('N19', 'quadratic_models', 'fid')
def n19_m_interval(tier):
    f, g, z1, z2 = _sign_setup(tier)
    ask = random.choice(['>', '<'])
    regions = _regions(z1, z2)
    key = _where(f, g, ask)
    other = 'inside' if key == 'outside' else 'outside'
    sides = ('left', 'right') if key == 'outside' else ('above_low', 'below_high')
    tagged = [(regions[other], 'mcq.es_sign_reversed')] + [(regions[k], 'mcq.es_sign_one_side') for k in sides]
    o, letter = sopts(regions[key], tagged)
    q = rf"\({_h_tex(f, g)}\). For which values of x is \(h(x) {_REL[ask]} 0\)?"
    s = (rf"The zeros are {minus(z1)} and {minus(z2)}; the sign table gives \(h(x) {_REL[ask]} 0\) for "
         rf"{regions[key]}. Answer: <strong>{letter}</strong>")
    record('es_sign_interval', f=f, g=g, ask=ask)
    return q, s, 'Make a sign table: the sign of each bracket left of, between and right of the zeros.', 2, o, letter


# ══════════════════════════════════════════════════════════════════════════════
# N23 a logarithm from a power, N24 the log rules, N25 equations
# ══════════════════════════════════════════════════════════════════════════════

def _log_tex(b, x):
    arg = tex_frac(F(x)) if F(x).denominator != 1 else str(F(x).numerator)
    return rf"\log_{{{b}}} {arg}"


_LOG_FRACTIONAL = ((4, 8), (9, 27), (8, 2), (8, 4), (16, 8), (27, 9), (25, 125), (100, 10), (49, 7), (4, F(1, 2)))


def _log_setup(tier):
    """(base, argument, value) with base^value = argument."""
    if tier == D_:
        b, x = random.choice(_LOG_FRACTIONAL)
        for qd in range(1, 7):
            for p in range(-12, 13):
                if F(b) ** p == F(x) ** qd:
                    return b, F(x), F(p, qd)
    b = random.choice([2, 3, 5, 10])
    top = {2: 6, 3: 4, 5: 3, 10: 4}[b]
    if tier == F_ or random.random() < 0.4:
        k = random.randint(3 if b == 2 else 2, top)
        return b, F(b) ** k, F(k)
    kind = random.choice(['neg', 'neg', 'zero', 'one'])
    if kind == 'neg':
        k = random.randint(1, min(3, top))
        return b, F(1, b ** k), F(-k)
    return (b, F(1), F(0)) if kind == 'zero' else (b, F(b), F(1))


@practice_kind('N23', 'logarithms', 'fid')
def n23_value(tier):
    b, x, v = _log_setup(tier)
    q = rf"Without a calculator, work out \({_log_tex(b, x)}\)."
    s = (rf"\({_log_tex(b, x)}\) is the power of {b} that gives {num(x) if x.denominator == 1 else minus(frac(x))}: "
         rf"\({b}^{{{tex_frac(v)}}} = {tex_frac(x)}\), so the answer is {minus(frac(v))}.")
    record('es_log_value', base=b, num=x.numerator, den=x.denominator)
    return practice(q, s, 'Ask: the base to what power gives this number?', 1, frac(v), 'fraction')


@practice_kind('N23', 'logarithms', 'fi')
def n23_between(tier):
    while True:
        b = random.choice([2, 3, 10])
        x = random.randint(5, 900) if b != 10 else random.randint(15, 9000)
        k = 0
        while b ** (k + 1) <= x:
            k += 1
        if b ** k != x and k >= 1:
            break
    q = (rf"\({_log_tex(b, x)}\) lies between two consecutive whole numbers. What is the smaller one?")
    s = (rf"\({b}^{{{k}}} = {b ** k}\) and \({b}^{{{k + 1}}} = {b ** (k + 1)}\), and {x} lies between them, so "
         rf"\({_log_tex(b, x)}\) lies between {k} and {k + 1}.")
    record('es_log_between', base=b, n=x)
    return practice(q, s, 'List the powers of the base until you pass the number.', 1, k)


@mcq_kind('N23', 'logarithms', 'fid')
def n23_m_value(tier):
    while True:
        b, x, v = _log_setup(tier)
        cands = [(x / b, 'mcq.es_log_divided')]
        if v.denominator != 1:
            cands.append((1 / v, 'mcq.es_log_inverted'))
        if v < 0:
            cands.append((-v, 'mcq.es_log_sign'))
        cands += [(v + 1, 'mcq.es_log_off_by_one'), (v - 1, 'mcq.es_log_off_by_one')]
        tagged, seen = [], {frac(v)}
        for c, note in cands:
            if frac(c) not in seen and (v <= 0 or c > 0) and len(tagged) < 3:
                seen.add(frac(c))
                tagged.append((c, note))
        if len(tagged) == 3:
            break
    o, letter = opts(v, tagged, fmt=lambda c: minus(frac(c)))
    q = rf"What is \({_log_tex(b, x)}\)?"
    s = rf"\({b}^{{{tex_frac(v)}}} = {tex_frac(x)}\), so \({_log_tex(b, x)} = {tex_frac(v)}\). Answer: <strong>{letter}</strong>"
    record('es_log_value', base=b, num=x.numerator, den=x.denominator)
    return q, s, 'Ask: the base to what power gives this number?', 1, o, letter


def _combine_cases(tier):
    """(base, a, ka, c, op, value): ka·log_b a ± log_b c = value, a whole number."""
    out = []
    for b in (2, 3, 5, 6, 10, 12):
        for ka in ((1,) if tier == F_ else (2, 3) if tier == D_ else (1, 2)):
            for a in range(2, 13):
                if a % b == 0 or any(b ** j == a for j in range(1, 5)):
                    continue
                for k in range(1, 5):
                    target = b ** k
                    top = a ** ka
                    if target % top == 0 and 1 < target // top <= 60 and (target // top) != a:
                        out.append((b, a, ka, target // top, '+', k))
                    if top % target == 0 and 1 < top // target <= 60 and (top // target) != a:
                        out.append((b, a, ka, top // target, '-', k))
    return out


def _combine_tex(b, a, ka, c, op):
    head = '' if ka == 1 else str(ka)
    return rf"{head}\log_{{{b}}} {a} {op} \log_{{{b}}} {c}"


@practice_kind('N24', 'logarithms', 'fid')
def n24_combine(tier):
    b, a, ka, c, op, k = random.choice(_combine_cases(tier))
    arg = a ** ka * c if op == '+' else F(a ** ka, c)
    q = rf"Without a calculator, work out \({_combine_tex(b, a, ka, c, op)}\)."
    inner = (rf"{a}^{{{ka}}} " if ka > 1 else f'{a} ') + (rf"\times {c}" if op == '+' else rf"\div {c}")
    s = (rf"{'The power rule moves the number in front inside, then the' if ka > 1 else 'The'} "
         rf"{'product' if op == '+' else 'quotient'} rule: \(\log_{{{b}}}({inner}) = {_log_tex(b, arg)} = {k}\).")
    record('es_log_combine', base=b, a=a, ka=ka, c=c, op=op)
    return practice(q, s, 'Write it as one logarithm with the log rules, then ask which power of the base it is.', 2, k)


_RULES = {
    'sum': (r'\log(x) + \log(y)', 'log(xy)', [('log(x + y)', 'mcq.es_logrule_inside'), ('log(x) × log(y)', 'mcq.es_logrule_logs_multiplied'),
                                              ('log(x/y)', 'mcq.es_logrule_other_rule')]),
    'difference': (r'\log(x) - \log(y)', 'log(x/y)', [('log(x − y)', 'mcq.es_logrule_inside'), ('log(x) ÷ log(y)', 'mcq.es_logrule_logs_divided'),
                                                      ('log(xy)', 'mcq.es_logrule_other_rule')]),
}


@mcq_kind('N24', 'logarithms', 'fid')
def n24_m_rule(tier):
    rule = random.choice(['sum', 'difference', 'power'])
    if rule == 'power':
        k = random.randint(2, 4)
        sup = {2: '²', 3: '³', 4: '⁴'}[k]
        lhs, key = rf'{k}\log(x)', f'log(x{sup})'
        tagged = [(f'log({k}x)', 'mcq.es_logrule_power_times'), (f'(log x){sup}', 'mcq.es_logrule_power_outside'),
                  (f'log(x) + {k}', 'mcq.es_logrule_power_added')]
    else:
        k = 1
        lhs, key, tagged = _RULES[rule]
    o, letter = sopts(key, tagged)
    q = rf"All the logarithms have the same base, and x and y are positive. Which expression is equal to \({lhs}\)?"
    s = (rf"The {'product' if rule == 'sum' else 'quotient' if rule == 'difference' else 'power'} rule: \({lhs}\) = {key}. "
         rf"Answer: <strong>{letter}</strong>")
    record('es_log_rule', rule=rule, k=k)
    return q, s, 'A sum of logs is the log of a product; a difference is the log of a quotient; a number in front is a power.', 1, o, letter


def _arg_slips(a, ka, c, op, k):
    """(N, three tagged slips) for ka·log a ± log c = log N, or None when three distinct slips do not exist."""
    top = a ** ka
    arg = F(top * c) if op == '+' else F(top, c)
    cands = [(F(top + c) if op == '+' else F(top - c), 'mcq.es_logrule_inside'),
             (F(top, c) if op == '+' else F(top * c), 'mcq.es_logrule_other_rule'),
             (F(k), 'mcq.es_logrule_value_instead')]
    if ka > 1:
        cands.append((F(a * ka * c) if op == '+' else F(a * ka, c), 'mcq.es_logrule_power_times'))
    tagged, seen = [], {frac(arg)}
    for v, note in cands:
        if frac(v) not in seen and v > 0 and len(tagged) < 3:
            seen.add(frac(v))
            tagged.append((v, note))
    return (arg, tagged) if len(tagged) == 3 else None


@mcq_kind('N24', 'logarithms', 'fid')
def n24_m_arg(tier):
    # the cases are filtered first, not redrawn in a loop: the harness walks a table of tuples row by row
    b, a, ka, c, op, k = random.choice([case for case in _combine_cases(tier) if _arg_slips(*case[1:])])
    arg, tagged = _arg_slips(a, ka, c, op, k)
    o, letter = opts(arg, tagged, fmt=lambda v: frac(v))
    q = rf"\({_combine_tex(b, a, ka, c, op)} = \log_{{{b}}} N\). What is N?"
    s = (rf"{'The power rule, then the ' if ka > 1 else 'The '}{'product' if op == '+' else 'quotient'} rule: "
         rf"N = {frac(arg)}. Answer: <strong>{letter}</strong>")
    record('es_log_combine_arg', base=b, a=a, ka=ka, c=c, op=op)
    return q, s, 'A sum of logs is the log of a product; a difference is the log of a quotient; a number in front is a power.', 2, o, letter


def _log_eq_setup(tier):
    """(base, k, m, c): log_b(m·x + c) = k with a whole solution."""
    while True:
        b = random.choice([2, 3, 5, 10])
        k = random.randint(2, {2: 6, 3: 4, 5: 3, 10: 3}[b])
        if tier == F_:
            return b, k, 1, 0
        m = 1 if tier == I_ else random.choice([2, 3])
        c = random.choice([-5, -3, -2, -1, 1, 2, 3, 4])
        if (b ** k - c) % m == 0 and (b ** k - c) // m > 0:
            return b, k, m, c


def _arg_tex(m, c):
    return poly_text([(m, 1), (c, 0)])


@practice_kind('N25', 'logarithms', 'fid')
def n25_log_eq(tier):
    b, k, m, c = _log_eq_setup(tier)
    x = (b ** k - c) // m
    q = rf"Solve \(\log_{{{b}}}({_arg_tex(m, c)}) = {k}\)."
    s = (rf"A logarithm undoes a power: \({_arg_tex(m, c)} = {b}^{{{k}}} = {b ** k}\), so x = {minus(x)}. "
         rf"Check: \({_arg_tex(m, c)}\) is then {b ** k}, which is positive, and \(\log_{{{b}}} {b ** k} = {k}\).")
    record('es_log_equation', base=b, k=k, m=m, c=c)
    return practice(q, s, 'Write the equation as a power: the inside equals the base to the power on the right.', 2, x)


@mcq_kind('N25', 'logarithms', 'fid')
def n25_m_log_eq(tier):
    while True:
        b, k, m, c = _log_eq_setup(tier)
        x = F(b ** k - c, m)
        cands = [(F(b * k - c, m), 'mcq.es_logeq_times'), (F(k ** b - c, m), 'mcq.es_logeq_swapped'),
                 (F(b + k - c, m), 'mcq.es_logeq_added')]
        if c:
            cands.append((F(b ** k + c, m), 'mcq.es_logeq_shift_sign'))
        tagged, seen = [], {num(x)}
        for v, note in cands:
            if num(v) not in seen and v > 0 and (v * 100).denominator == 1 and len(tagged) < 3:
                seen.add(num(v))
                tagged.append((v, note))
        if len(tagged) == 3 and notes_kept(x, [v for v, _ in tagged], num):
            break
    o, letter = opts(x, tagged, fmt=lambda v: num(v))
    q = rf"Solve \(\log_{{{b}}}({_arg_tex(m, c)}) = {k}\)."
    s = rf"\({_arg_tex(m, c)} = {b}^{{{k}}} = {b ** k}\), so x = {num(x)}. Answer: <strong>{letter}</strong>"
    record('es_log_equation', base=b, k=k, m=m, c=c)
    return q, s, 'Write the equation as a power: the inside equals the base to the power on the right.', 2, o, letter


_EXP_BASES = ('2', '3', '5', '1.5', '1.05', '1.1')


@practice_kind('N25', 'logarithms', 'id')
def n25_exp_eq(tier):
    while True:
        bw = random.choice(_EXP_BASES)
        n = random.choice([7, 10, 12, 20, 30, 50, 100, 200]) if F(bw) > 2 or bw == '2' else random.choice([2, 3, 4, 5])
        b = F(bw)
        if not any(b ** j == n for j in range(1, 12)):
            break
    x = math.log(n) / math.log(float(b))
    q = rf"Solve \({bw}^x = {n}\). Give x to 2 decimal places."
    s = (rf"Take logarithms: \(x = \log_{{{bw}}} {n} = \frac{{\log {n}}}{{\log {bw}}} \approx {x:.4f}\), so x ≈ {x:.2f}. "
         rf"Check: \({bw}^{{{x:.2f}}}\) is close to {n}.")
    record('es_exp_log', base_word=bw, n=n)
    return practice(q, s, 'Take the logarithm of both sides, or use x = log of the number divided by log of the base.', 2, f'{x:.2f}')


def _sum_eq_cases():
    """(base, m, k, root, other root): log_b x + log_b(x + m) = k, x(x + m) = b^k."""
    out = []
    for b in (2, 3, 5, 6, 10):
        for k in range(1, 7):
            t = b ** k
            if t > 200:
                continue
            for r in range(1, 15):
                if t % r == 0:
                    m = t // r - r
                    if m > 0:
                        out.append((b, m, k, r, -(r + m)))
    return out


def _sum_eq_tex(b, m, k):
    return rf"\log_{{{b}}} x + \log_{{{b}}}(x + {m}) = {k}"


@practice_kind('N25', 'logarithms', 'd')
def n25_sum_eq(tier):
    b, m, k, r, s_ = random.choice(_sum_eq_cases())
    q = rf"Solve \({_sum_eq_tex(b, m, k)}\). Check your solutions in the original equation."
    s = (rf"Product rule: \(\log_{{{b}}}(x(x + {m})) = {k}\), so \(x^2 + {m}x = {b ** k}\), which gives x = {r} or "
         rf"x = {minus(s_)}. For x = {minus(s_)} the logarithm of a negative number is not defined, so the only solution is "
         rf"x = {r}.")
    record('es_log_sum_equation', base=b, m=m, k=k)
    return practice(q, s, 'Combine the logs, solve the quadratic, then check each solution: a log needs a positive number.', 3, r)


def _roots_text(roots, only=True):
    roots = [minus(v) for v in roots]
    if not roots:
        return 'no solution'
    if len(roots) == 1:
        return f'x = {roots[0]} only'
    return ' or '.join(f'x = {v}' for v in roots)


@mcq_kind('N25', 'logarithms', 'd')
def n25_m_check(tier):
    b, m, k, r, s_ = random.choice(_sum_eq_cases())
    tagged = [(_roots_text([r, s_]), 'mcq.es_logeq_not_checked'), (_roots_text([s_]), 'mcq.es_logeq_wrong_root'),
              (_roots_text([]), 'mcq.es_logeq_none')]
    o, letter = sopts(_roots_text([r]), tagged)
    q = rf"Solve \({_sum_eq_tex(b, m, k)}\)."
    s = (rf"\(x^2 + {m}x = {b ** k}\) gives x = {r} or x = {minus(s_)}; the log of a negative number is not defined, so only "
         rf"x = {r} solves the original equation. Answer: <strong>{letter}</strong>")
    record('es_log_sum_equation', base=b, m=m, k=k)
    return q, s, 'Solve, then check every solution in the original equation.', 3, o, letter
