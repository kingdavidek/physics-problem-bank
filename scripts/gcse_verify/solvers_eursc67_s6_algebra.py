"""Solvers for the S6 5P algebra kinds (complex numbers, sequences), from the recorded inputs only.

See ``solvers_eursc_maths67`` for the rules and the atoms. Every function here is written from the maths and imports
nothing from the generators.
"""
from __future__ import annotations

from fractions import Fraction

import sympy

from . import core
from .registry import fr, solver
from .solvers_eursc_maths67 import (
    X, alg_form, approx_sf, function_pick, infinite_pick, list_pick, read_value, typed_slip, value_pick,
)

F = Fraction
I = sympy.I


def _q(x):
    x = fr(x)
    return sympy.Rational(x.numerator, x.denominator)


# ---------------------------------------------------------------------------------------------------------------------
# 5p_complex_numbers_intro
# ---------------------------------------------------------------------------------------------------------------------

def _ipow(n, slip=None):
    """i to the power n; ``slip`` 'square' reads i² as 1, 'cube' reads i³ as i."""
    r = int(n) % 4
    if slip == 'square' and r == 2:
        return sympy.Integer(1)
    if slip == 'cube' and r == 3:
        return I
    return I ** int(n)


def _power_value(i, slip=None):
    if 'm' not in i:
        return _ipow(i['n'], slip)
    return sympy.expand(fr(i['a']) * _ipow(i['n'], slip) + fr(i['b']) * _ipow(i['m'], slip))


@solver('m67_s6_power_i')
def _power_i(n, m=None, a=None, b=None):
    i = {'n': n} if m is None else {'n': n, 'm': m, 'a': a, 'b': b}
    return [value_pick(_power_value(i), 'the power of i', test_form=alg_form)]


@typed_slip('k67.pow_i_square', 'm67_s6_power_i')
def _slip_pow_square(i):
    return [_power_value(i, 'square')]


@typed_slip('k67.pow_i_cube', 'm67_s6_power_i')
def _slip_pow_cube(i):
    return [_power_value(i, 'cube')]


def _arith(i, slip=None):
    z = fr(i['a']) + fr(i['b']) * I
    if i['op'] == 'sq':
        if slip == 'middle':
            return sympy.Integer(fr(i['a']) ** 2 - fr(i['b']) ** 2)
        return sympy.expand(z * z)
    w = fr(i['c']) + fr(i['d']) * I
    if i['op'] == 'mulconj':
        return sympy.expand(z * (w if slip == 'conj' else sympy.conjugate(w)))
    if i['op'] == 'sqplus':
        if slip == 'middle':
            return sympy.Integer(fr(i['a']) ** 2 - fr(i['b']) ** 2) + w
        return sympy.expand(z * z + w)
    if i['op'] == 'add':
        return z + w
    if i['op'] == 'sub':
        return z - (w if slip != 'sign' else fr(i['c']) - fr(i['d']) * I)
    if slip == 'i2':                        # i² read as +1
        a, b, c, d = (fr(i[k]) for k in 'abcd')
        return a * c + b * d + (a * d + b * c) * I
    return sympy.expand(z * w)


@solver('m67_s6_cplx_arith')
def _cplx_arith(a, b, op, c=None, d=None):
    return [value_pick(_arith({'a': a, 'b': b, 'c': c, 'd': d, 'op': op}), f'z {op} w', test_form=alg_form)]


@typed_slip('k67.cplx_sign', 'm67_s6_cplx_arith')
def _slip_arith_sign(i):
    return [_arith(i, 'sign')] if i['op'] == 'sub' else []


@typed_slip('k67.cplx_i2', 'm67_s6_cplx_arith')
def _slip_arith_i2(i):
    return [_arith(i, 'i2')] if i['op'] == 'mul' else []


@typed_slip('k67.square_no_middle', 'm67_s6_cplx_arith')
def _slip_arith_square(i):
    return [_arith(i, 'middle')] if i['op'] in ('sq', 'sqplus') else []


@typed_slip('k67.conj_skipped', 'm67_s6_cplx_arith')
def _slip_arith_conj(i):
    return [_arith(i, 'conj')] if i['op'] == 'mulconj' else []


def _top(i, slip=None):
    if i['form'] == 'solve':
        if slip == 'not_moved':
            return fr(i['g']) + fr(i['h']) * I
        return (fr(i['g']) - fr(i['e'])) + (fr(i['h']) - fr(i['f'])) * I
    return (fr(i['a']) + fr(i['b']) * I) if i['form'] == 'quot' else sympy.Integer(1)


@solver('m67_s6_divide')
def _divide(form, c, d, a=None, b=None, e=None, f=None, g=None, h=None):
    i = {'form': form, 'a': a, 'b': b, 'e': e, 'f': f, 'g': g, 'h': h}
    w = fr(c) + fr(d) * I
    return [value_pick(sympy.expand_complex(_top(i) / w), 'the quotient', test_form=alg_form)]


@typed_slip('k67.solve_term_not_moved', 'm67_s6_divide')
def _slip_solve_not_moved(i):
    if i['form'] != 'solve':
        return []
    return [sympy.expand_complex(_top(i, 'not_moved') / (fr(i['c']) + fr(i['d']) * I))]


@typed_slip('k67.inverse_parts', 'm67_s6_divide')
def _slip_inverse_parts(i):
    return [sympy.Rational(1) / fr(i['c']) + 1 / (fr(i['d']) * I)] if i['form'] == 'inv' else []


@typed_slip('k67.div_parts', 'm67_s6_divide')
def _slip_div_parts(i):
    if i['form'] != 'quot':
        return []
    return [_q(F(fr(i['a']), fr(i['c']))) + _q(F(fr(i['b']), fr(i['d']))) * I]


@typed_slip('k67.conj_denominator_minus', 'm67_s6_divide')
def _slip_div_bottom(i):
    c, d = fr(i['c']), fr(i['d'])
    if c * c == d * d:
        return []
    top = sympy.expand(_top(i) * (c - d * I))
    return [top / _q(c * c - d * d)]


def _quad_roots(a, b, c):
    z = sympy.Symbol('z')
    return list(sympy.roots(sympy.Poly(fr(a) * z ** 2 + fr(b) * z + fr(c), z)).keys())


@solver('m67_s6_quadratic')
def _quadratic(a, b, c):
    roots = _quad_roots(a, b, c)
    if len(roots) != 2 or any(sympy.im(r) == 0 for r in roots):
        raise core.Cannot('not two non-real roots')
    return [list_pick(roots, 'the two roots')]


@typed_slip('k67.quad_minus_b', 'm67_s6_quadratic')
def _slip_quad_sign(i):
    # the real part −b/(2a) taken with the wrong sign: the roots of az² − bz + c
    return [list_pick(_quad_roots(i['a'], -fr(i['b']), i['c']), 'roots with b/(2a)')]


def _conj_solution(i, as_z=False):
    x, y = sympy.symbols('x y', real=True)
    p, qc, b = fr(i['p']), fr(i['q']), fr(i['b'])
    z, zb = x + y * I, (x + y * I) if as_z else (x - y * I)
    lhs = sympy.expand((p + qc * I) * z + b * zb)
    eqs = [sympy.re(lhs) - fr(i['re']), sympy.im(lhs) - fr(i['im'])]
    sol = sympy.solve(eqs, [x, y], dict=True)
    if len(sol) != 1:
        raise core.Cannot('no single solution')
    return sol[0][x] + sol[0][y] * I


@solver('m67_s6_conj_eq')
def _conj_eq(p, q, b, re, im):
    return [value_pick(_conj_solution({'p': p, 'q': q, 'b': b, 're': re, 'im': im}), 'z', test_form=alg_form)]


@typed_slip('k67.conj_as_z', 'm67_s6_conj_eq')
def _slip_conj_as_z(i):
    return [_conj_solution(i, as_z=True)]


# ---------------------------------------------------------------------------------------------------------------------
# 5p_sequences
# ---------------------------------------------------------------------------------------------------------------------

def _explicit(i, n):
    return fr(i['p2']) * n * n + fr(i['p1']) * n + fr(i['p0'])


def _recursive(i, n):
    a, b, c = fr(i['a']), fr(i.get('b', 0)), fr(i.get('c', 0))
    u, k = fr(i['first']), int(i['start'])
    while k < n:
        u = a * u + b * k + c
        k += 1
    return u


@solver('m67_s6_seq_term')
def _seq_term(form, n, **i):
    i['form'] = form
    return [_explicit(i, int(n)) if form == 'explicit' else _recursive(i, int(n))]


@typed_slip('k67.minus_square', 'm67_s6_seq_term')
def _slip_minus_square(i):
    # -n² read as (-n)²
    if i['form'] != 'explicit' or fr(i['p2']) != -1:
        return []
    n = int(i['n'])
    return [n * n + fr(i['p1']) * n + fr(i['p0'])]


@typed_slip('k67.seq_index_shift', 'm67_s6_seq_term')
def _slip_shift(i):
    return [_recursive(i, int(i['n']) - 1)] if i['form'] == 'recursive' else []


def mono_terms(form, p, q, start, upto=60):
    out = []
    for n in range(int(start), upto + 1):
        out.append({'lin': lambda: F(p * n + q), 'minus_frac': lambda: F(q) - F(p, n + 1),
                    'plus_frac': lambda: F(q) + F(p, n + 1), 'quad': lambda: F(n * n - p * n),
                    'n_over_q': lambda: F(n, p ** n), 'q_over_n': lambda: F(p ** n, n)}[form]())
    return out


def mono_word(form, p, q, start):
    t = mono_terms(form, int(p), int(q), start)
    steps = [b - a for a, b in zip(t, t[1:])]
    if all(v >= 0 for v in steps):
        return 'Increasing'
    if all(v <= 0 for v in steps):
        return 'Decreasing'
    return 'Neither increasing nor decreasing'


@solver('m67_s6_monotone')
def _monotone(form, p, q, start):
    want = mono_word(form, p, q, start)
    return [core.Pick(lambda t, w=want: core.norm_text(t) == core.norm_text(w), want)]


_N = sympy.Symbol('n', positive=True)


def _seq_expr(i):
    a, b, c, d = (fr(i.get(k, 0)) for k in 'abcd')
    n = _N
    form = i['form']
    if form == 'lin':
        return (a * n + b) / (c * n + d)
    if form == 'quad':
        return (a * n ** 2 + b * n + c) / (d * n ** 2 + fr(i['e']))
    if form == 'quad_low':
        return (a * n + c) / (d * n ** 2 + fr(i['e']))
    if form == 'up':
        return (a * n ** 2 + b) / (c * n + d)
    qn = int(i['qn'])
    return (a * qn ** n + b) / (c * qn ** n + d)


def _lim_atom(v):
    if v == sympy.oo:
        return infinite_pick(1)
    if v == -sympy.oo:
        return infinite_pick(-1)
    return F(int(v.p), int(v.q))


@solver('m67_s6_seq_limit')
def _seq_limit(**i):
    return [_lim_atom(sympy.limit(_seq_expr(i), _N, sympy.oo))]


@typed_slip('k67.seqlim_constants', 'm67_s6_seq_limit')
def _slip_seqlim_constants(i):
    # the ratio of the constant terms
    if i['form'] in ('quad', 'quad_low'):
        return [_q(F(fr(i['c']), fr(i['e'])))]
    return [_q(F(fr(i['b']), fr(i['d'])))] if fr(i['d']) else []


@typed_slip('k67.seqlim_degrees', 'm67_s6_seq_limit')
def _slip_seqlim_degrees(i):
    return [_q(F(fr(i['a']), fr(i['d'])))] if i['form'] == 'quad_low' else []


@typed_slip('k67.seqlim_degrees_inf', 'm67_s6_seq_limit')
def _slip_seqlim_degrees_inf(i):
    return [_q(F(fr(i['a']), fr(i['c'])))] if i['form'] == 'up' else []


def _gdc_rule(i):
    form = i['form']
    if form in ('term', 'lin'):
        a, b = fr(i['a']), fr(i['b'])
        return lambda u: a * u + b
    k = fr(i['k'])
    if form == 'root':
        return lambda u: sympy.sqrt(u + k)
    return lambda u: 1 + k / u


@solver('m67_s6_seq_gdc')
def _seq_gdc(**i):
    f = _gdc_rule(i)
    if i['form'] == 'term':
        u = _q(i['first'])
        for _ in range(int(i['n']) - int(i['start'])):
            u = f(u)
        return [approx_sf(u, 3)]
    L = sympy.Symbol('L')
    fixed = [s for s in sympy.solve(sympy.Eq(L, f(L)), L) if s.is_real]
    u = float(i['first'])
    g = sympy.lambdify(L, f(L))
    for _ in range(400):
        u = float(g(u))
    near = [s for s in fixed if abs(float(s) - u) < 1e-6]
    if len(near) != 1:
        raise core.Cannot('the terms do not settle at one fixed point')
    return [approx_sf(near[0], 3)]


@typed_slip('k67.seq_index_shift', 'm67_s6_seq_gdc')
def _slip_gdc_shift(i):
    if i['form'] != 'term':
        return []
    f = _gdc_rule(i)
    u = _q(i['first'])
    for _ in range(int(i['n']) - int(i['start']) - 1):
        u = f(u)
    return [u]


@typed_slip('k67.seq_limit_negative_root', 'm67_s6_seq_gdc')
def _slip_gdc_negative(i):
    if i['form'] not in ('root', 'recip'):
        return []
    L = sympy.Symbol('L')
    return [s for s in sympy.solve(L ** 2 - L - fr(i['k']), L) if s < 0]


# =====================================================================================================================
# Phase 4b: the second wave
# =====================================================================================================================

def _z(a, b):
    return fr(a) + fr(b) * I


def _parts_of(i):
    z = _z(i['a'], i['b'])
    w = fr(i['p']) * z + fr(i['q']) * sympy.conjugate(z) if i['form'] == 'lin' else z * z
    w = sympy.expand(w)
    return sympy.re(w), sympy.im(w)


@solver('m67_s6_parts')
def _parts(form, part, a, b, p=None, q=None):
    re_, im = _parts_of({'form': form, 'a': a, 'b': b, 'p': p, 'q': q})
    return [value_pick(re_ if part == 'Re' else im, f'{part} of the expression', test_form=alg_form)]


@typed_slip('k67.re_im_swapped', 'm67_s6_parts')
def _slip_parts_swapped(i):
    re_, im = _parts_of(i)
    return [im if i['part'] == 'Re' else re_]


@typed_slip('k67.im_with_i', 'm67_s6_parts')
def _slip_parts_with_i(i):
    return [_parts_of(i)[1] * I] if i['part'] == 'Im' else []


def option_complex(text):
    """The complex number an option shows, \\(3-2i\\) or \\(\\frac{3}{13}-\\frac{2}{13}i\\)."""
    from .latex import plain
    return read_value(plain(str(text)).replace('\\', '').strip())


def conj_target(form, a, b):
    z = _z(a, b)
    return sympy.conjugate(z) if form == 'conj' else sympy.expand_complex(1 / z)


def option_is(value):
    def test(text):
        try:
            return abs(complex(sympy.N(option_complex(text) - value))) < 1e-12
        except (core.Cannot, TypeError, ValueError, ZeroDivisionError):
            return False
    return test


@solver('m67_s6_conj_mcq')
def _conj_mcq(form, a, b):
    target = conj_target(form, a, b)
    return [core.Pick(option_is(target), f'{"the conjugate" if form == "conj" else "1/z"} = {target}')]


@solver('m67_s6_from_roots')
def _from_roots(p, q):
    z = fr(p) + fr(q) * I
    return [function_pick(sympy.expand((X - z) * (X - sympy.conjugate(z))), 'the quadratic')]


@typed_slip('k67.from_roots_sign', 'm67_s6_from_roots')
def _slip_from_roots(i):
    # (x + z)(x + z̄): the roots' signs not changed
    z = fr(i['p']) + fr(i['q']) * I
    return [function_pick(sympy.expand((X + z) * (X + sympy.conjugate(z))), '(x + z)(x + z̄)')]


# ---- sequences: rules read from the options ------------------------------------------------------------------------

def _rule_core(text):
    """An option's rule with no spaces, braces or TeX: 'u_n=5*2^n', 'u_1=-2,u_n+1=3u_n-1' (the raw TeX and its plain
    reading both come out the same way: the rules never put more than n in an exponent)."""
    t = str(text).strip()
    for a, b in (('\\(', ''), ('\\)', ''), ('\\ ', ''), ('\\,', ''), ('\\times', '*'), ('×', '*'), ('−', '-'),
                 ('{', ''), ('}', ''), (' ', '')):
        t = t.replace(a, b)
    return t


def rule_of_option(text):
    """The function n -> u_n of an option 'u_n = ...' (explicit) or 'u_{s} = u0, u_{n+1} = ...' (recursive)."""
    import re
    t = _rule_core(text)
    m = re.fullmatch(r'u_(\d+)=(-?\d+),u_n\+1=(.+)', t)
    if m:
        st, u0, step = int(m.group(1)), F(int(m.group(2))), m.group(3)

        def rec(n):
            if n < st:
                raise core.Cannot('before the first term')
            u = u0
            for _ in range(n - st):
                u = fr(sympy.nsimplify(read_value(step.replace('u_n', f'*({u})').lstrip('*')
                                                  .replace('-*(', '-(').replace('+*(', '+('))))
            return u
        return rec
    if not t.startswith('u_n='):
        raise core.Cannot(f'not a rule: {t!r}')
    e = read_value(t[4:])
    n_sym = next(iter(e.free_symbols), None)
    if e.free_symbols and n_sym.name != 'n':
        raise core.Cannot(f'not a rule in n: {t!r}')
    return lambda n: fr(sympy.nsimplify(e.subs(n_sym, n) if n_sym is not None else e))


def rule_gives(text, start, terms):
    try:
        f = rule_of_option(text)
        return [f(n) for n in range(start, start + len(terms))] == [fr(v) for v in terms]
    except (core.Cannot, TypeError, ValueError, ZeroDivisionError):
        return False


def _terms(i, count, prefix='t'):
    return [i[f'{prefix}{k}'] for k in range(count)]


@solver('m67_s6_find_rule')
def _find_rule(start, t0, t1, t2, t3):
    terms = [t0, t1, t2, t3]
    return [core.Pick(lambda text: rule_gives(text, int(start), terms), f'the rule giving {terms}')]


def seq_rule_value(i, n):
    kind = i['kind']
    if kind == 'lin':
        return fr(i['a']) * n + fr(i['b'])
    if kind == 'sq':
        return F(n * n) + fr(i['c'])
    if kind == 'geo':
        return fr(i['b']) * fr(i['r']) ** n
    u = fr(i['u0'])
    for _ in range(n):
        u = fr(i['a']) * u + fr(i['b'])
    return u


def panel_points(i, text):
    """The u-values drawn in the graph an option names ('Graph 2'), or None."""
    t = core.norm_text(text)
    for k in range(4):
        if t == core.norm_text(f'Graph {k + 1}'):
            return [F(int(v)) for v in str(i[f'p{k}']).split(',')]
    return None


@solver('m67_s6_seq_graph')
def _seq_graph(**i):
    want = [seq_rule_value(i, n) for n in range(5)]
    return [core.Pick(lambda text: panel_points(i, text) == want, f'the graph with the points {want}')]


# ---- sequences: oscillating ----------------------------------------------------------------------------------------

def _osc_parts(form, a, c):
    """u_n for the even n (sign +1) and the odd n (sign −1), as expressions in n."""
    n = _N
    a, c = fr(a or 0), fr(c or 0)
    build = {'alt': lambda s: s + 0 * n, 'alt_over_n': lambda s: s / n, 'c_recip': lambda s: c + 1 / n,
             'c_alt_over_n': lambda s: c + s / n, 'a_alt': lambda s: a * s + 0 * n, 'alt_n': lambda s: s * n,
             'alt_over_sq': lambda s: c - s / n ** 2, 'frac': lambda s: (a * n + 1) / (n + c)}[form]
    return build(sympy.Integer(1)), build(sympy.Integer(-1))


def osc_answer(form, a=None, c=None):
    even, odd = (sympy.limit(e, _N, sympy.oo) for e in _osc_parts(form, a, c))
    if even != odd:
        return 'It has no limit'
    if even == sympy.oo:
        return 'It tends to +∞'
    if even == -sympy.oo:
        return 'It tends to −∞'
    v = F(int(even.p), int(even.q))
    return f'It converges to {v}'


@solver('m67_s6_oscillating')
def _oscillating(form, a=None, c=None):
    want = osc_answer(form, a, c)
    return [core.Pick(lambda t: core.norm_text(t) == core.norm_text(want), want)]
