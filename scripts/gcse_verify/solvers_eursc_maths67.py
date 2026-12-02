"""Shared helpers of the European School S6-S7 solvers (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 1 on).

The kinds live in ``generators/eursc/maths67_kinds_<year>_<course>_<domain>.py``; each records the numbers its question
shows with ``record('m67_...', ...)``. The solvers that work the answers out again from those inputs are in the domain
modules ``solvers_eursc67_algebra``, ``_analysis``, ``_geometry`` and ``_stats``, written from the maths and importing
nothing from the generators (the independence rule of the GCSE verification). Keys are read by the eval-free reader
``solvers_eursc67_read``, never used to produce the answer.

A solver returns the expected atoms: a ``Fraction`` for a rational value, ``Approx`` for a rounded or GDC value, or a
``Pick`` (a test on the key or option text) for an exact irrational value, a complex number, an expression, an
interval, a point, a vector or a choice of words.

``TYPED_SLIPS[(note id, family)]`` gives the values a named slip of a typed answer leads to (``answer_slips`` on the
problem); the kinds smoke checks every slip value against it. The slips behind option notes are in ``mcq_notes_s67``.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction

import sympy

from . import core
from .registry import fr
from .solvers_eursc67_read import value as read_key

F = Fraction
I = sympy.I
PI = sympy.pi
TYPED_SLIPS: dict = {}
TOL = 1e-12


def typed_slip(note_id, family):
    def deco(fn):
        TYPED_SLIPS[(note_id, family)] = fn
        return fn
    return deco


def read_value(text, complex_unit=True):
    """A SymPy value of a key written as 2*sqrt(5), ln(3)/2, 3-4i, e^2 (the forms the kinds write)."""
    return read_key(text)


def same(a, b):
    try:
        return abs(complex(sympy.N(a - b, 40))) < TOL * max(1.0, abs(complex(sympy.N(b, 40))))
    except (TypeError, ValueError):
        return False


def value_pick(target, what, test_form=None):
    """A Pick that reads the key and compares it with ``target`` (and, if given, checks its written form)."""
    def test(text):
        try:
            ok = same(read_key(text), target)
        except (core.Cannot, TypeError, ValueError, ZeroDivisionError):
            return False
        return ok and (test_form is None or test_form(str(text)))
    return core.Pick(test, f'{what} = {target}')


def exact(target, what):
    """A Fraction when the value is rational, else a Pick on the key's exact value."""
    target = sympy.nsimplify(target) if not isinstance(target, sympy.Basic) else target
    if target.is_Rational:
        return F(int(target.p), int(target.q))
    return value_pick(target, what)


def infinite_pick(sign):
    want = ('oo', '+oo') if sign > 0 else ('-oo',)
    return core.Pick(lambda t: str(t).replace(' ', '') in want, '+∞' if sign > 0 else '−∞')


def approx(value, places):
    return core.Approx(float(sympy.N(value, 30)), ('dp', places))


def approx_sf(value, figures=3):
    return core.Approx(float(sympy.N(value, 30)), ('sf', figures))


def alg_form(text):
    """The key of an 'a + bi' question has no e^, exp, cos or sin."""
    return not re.search(r'e\^|exp|cos|sin', str(text).split('|')[0])


_EXP = re.compile(r'^\s*(?P<r>.*?)\s*\*?\s*e\^\(\s*(?P<arg>.+)\)\s*$')


def exp_form(text):
    """The key is r*e^(i*θ) with r > 0 and θ in ]−π, π] (read independently of the checker)."""
    m = _EXP.match(str(text).split('|')[0])
    if not m or 'i' not in m.group('arg'):
        return False
    try:
        r = sympy.Integer(1) if m.group('r').strip() in ('', '+') else read_key(m.group('r'))
        theta = sympy.nsimplify(read_key(m.group('arg')) / I)
        rv, tv = complex(sympy.N(r)), complex(sympy.N(theta))
    except (core.Cannot, TypeError, ValueError):
        return False
    return abs(rv.imag) < TOL and abs(tv.imag) < TOL and rv.real > 0 and -math.pi < tv.real <= math.pi + TOL


def tends(text, value):
    words = {'0': 'it tends to 0', 'oo': 'it tends to +∞', '-oo': 'it tends to −∞'}
    return core.norm_text(text) == core.norm_text(words[value])


def q_frac(text):
    """An exact Fraction from a recorded string such as '2.5', '-1/2' or '3'."""
    return fr(text)


# ---------------------------------------------------------------------------------------------------------------------
# Picks for sets, functions, tuples and planes
# ---------------------------------------------------------------------------------------------------------------------

from .solvers_eursc67_read import equation as _read_equation  # noqa: E402
from .solvers_eursc67_read import interval as _read_interval  # noqa: E402
from .solvers_eursc67_read import tuple_of as _read_tuple  # noqa: E402

X = sympy.Symbol('x', real=True)
SAMPLES = (0.37, 0.81, 1.23, 1.67, 2.29, 2.83, 3.41, 4.07, 5.37, 6.71, 8.13, 10.6, 12.9,
           -0.43, -1.27, -2.11, -3.05, -4.59, -6.23, -8.17, -10.3, -12.7)


def set_pick(target, what):
    def test(text):
        try:
            got = _read_interval(text)
        except (core.Cannot, TypeError, ValueError):
            return False
        try:
            return sympy.simplify(sympy.SymmetricDifference(got, target)) == sympy.EmptySet
        except (TypeError, ValueError):
            return False
    return core.Pick(test, f'{what} = {target}')


def same_function(a, b, var=X, points=SAMPLES):
    """True when a and b agree at every sample point where b is a finite real (at least four of them)."""
    used = 0
    for x0 in points:
        try:
            kb = complex(sympy.N(b.subs(var, x0), 30))
        except (TypeError, ValueError, ZeroDivisionError):
            continue
        if abs(kb.imag) > 1e-9 or not math.isfinite(kb.real):
            continue
        try:
            ka = complex(sympy.N(a.subs(var, x0), 30))
        except (TypeError, ValueError, ZeroDivisionError):
            return False
        if not abs(ka - kb) <= 1e-9 * max(1.0, abs(kb)):
            return False
        used += 1
    return used >= 4


def function_pick(target, what, var=X):
    def test(text):
        try:
            got = read_key(text)
        except (core.Cannot, TypeError, ValueError, ZeroDivisionError):
            return False
        got = got.subs(sympy.Symbol(var.name, real=True), var)
        return same_function(got, target, var)
    return core.Pick(test, f'{what} = {target}')


def tuple_pick(target, what, direction=False):
    target = [sympy.nsimplify(t) for t in target]

    def test(text):
        try:
            got = _read_tuple(text)
        except (core.Cannot, TypeError, ValueError):
            return False
        if len(got) != len(target):
            return False
        if not direction:
            return all(same(g, t) for g, t in zip(got, target))
        if all(same(g, 0) for g in got):
            return False
        return all(same(got[a] * target[b], got[b] * target[a]) for a in range(len(got)) for b in range(a + 1, len(got)))
    return core.Pick(test, f'{what} = {target}')


def list_pick(targets, what):
    def test(text):
        try:
            got = _read_tuple('(' + str(text).split('|')[0] + ')')
        except (core.Cannot, TypeError, ValueError):
            return False
        left = list(targets)
        for g in got:
            hit = next((t for t in left if same(g, t)), None)
            if hit is None:
                return False
            left.remove(hit)
        return not left
    return core.Pick(test, f'{what} = {targets}')


def plane_pick(coefs, what):
    """coefs: (a, b, c, d) of ax + by + cz - d = 0; any non-zero multiple accepted."""
    xs = [sympy.Symbol(n, real=True) for n in 'xyz']

    def test(text):
        try:
            e = _read_equation(text)
        except (core.Cannot, TypeError, ValueError):
            return False
        e = e.subs({sympy.Symbol(n, real=True): s for n, s in zip('xyz', xs)})
        poly = sympy.Poly(e, *xs)
        got = [poly.coeff_monomial(s) for s in xs] + [-poly.coeff_monomial(1)]
        return all(same(got[a] * coefs[b], got[b] * coefs[a]) for a in range(4) for b in range(a + 1, 4)) and \
            any(not same(g, 0) for g in got)
    return core.Pick(test, f'{what}: {coefs}')
