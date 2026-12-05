"""Safe reader for the keys and options of the European School S6-S7 kinds (no eval, exec, sympify or parse_expr).

The S6-S7 keys are written by the kinds in a small syntax: numbers (3, 2.5, 1/2), + - * / ^, brackets, implicit
multiplication (4i, 2x, 3sqrt(5), (x+1)e^x), the names sqrt, ln, log (base 10), exp, sin, cos, tan, the constants
e, pi (or π) and i, and the letters x, t, n, y, z. ``value(text)`` reads one into a SymPy object with a hand-written
recursive-descent parser, building SymPy numbers and functions directly, so nothing is ever evaluated from a string.
Option texts with words around the maths are not read here.

Caps: 200 characters, a literal exponent of at most 12 (e^(...) excepted), brackets nested at most 30 deep.
"""
from __future__ import annotations

import re
from fractions import Fraction

import sympy

from .core import Cannot

MAX_LEN = 200
MAX_EXP = 12
MAX_DEPTH = 30
FUNCS = {'sqrt': sympy.sqrt, 'ln': sympy.log, 'log': lambda a: sympy.log(a, 10), 'exp': sympy.exp,
         'sin': sympy.sin, 'cos': sympy.cos, 'tan': sympy.tan}
CONSTS = {'e': sympy.E, 'pi': sympy.pi, 'i': sympy.I, 'oo': sympy.oo}
LETTERS = ('x', 't', 'n', 'y', 'z')
_TOKEN = re.compile(r'\s*(?:(\d+(?:\.\d+)?)|(sqrt|ln|log|exp|sin|cos|tan|pi|oo|[a-z])|(\*\*|[-+*/^()]))')


def _tokens(text):
    s = str(text).replace('−', '-').replace('π', 'pi').replace('√', 'sqrt').replace('∞', 'oo')
    if len(s) > MAX_LEN:
        raise Cannot(f'key longer than {MAX_LEN} characters')
    out, pos = [], 0
    while pos < len(s):
        if s[pos].isspace():
            pos += 1
            continue
        m = _TOKEN.match(s, pos)
        if not m or m.end() == pos:
            raise Cannot(f'unreadable at {s[pos:pos + 10]!r} in {s!r}')
        num, name, op = m.groups()
        if num is not None:
            out.append(('num', Fraction(num)))
        elif name is not None:
            if name not in FUNCS and name not in CONSTS and name not in LETTERS:
                raise Cannot(f'unknown name {name!r} in {s!r}')
            out.append(('name', name))
        else:
            out.append(('op', '^' if op == '**' else op))
        pos = m.end()
    return out


class _Parser:
    def __init__(self, toks):
        self.toks, self.i, self.depth = toks, 0, 0

    def peek(self):
        return self.toks[self.i] if self.i < len(self.toks) else (None, None)

    def take(self, kind=None, val=None):
        tok = self.peek()
        if tok[0] is None or (kind and tok[0] != kind) or (val and tok[1] != val):
            raise Cannot(f'expected {val or kind}, found {tok}')
        self.i += 1
        return tok

    def expr(self):
        node = self.term()
        while self.peek() in (('op', '+'), ('op', '-')):
            op = self.take()[1]
            right = self.term()
            node = node + right if op == '+' else node - right
        return node

    def term(self):
        node = self.unary()
        while True:
            tok = self.peek()
            if tok in (('op', '*'), ('op', '/')):
                self.take()
                right = self.unary()
                if tok[1] == '/':
                    if right == 0:
                        raise Cannot('division by zero')
                    node = node / right
                else:
                    node = node * right
            elif tok[0] in ('num', 'name') or tok == ('op', '('):
                node = node * self.power()          # implicit multiplication: 4i, 2sqrt(5), (x+1)e^x
            else:
                return node

    def unary(self):
        if self.peek() == ('op', '-'):
            self.take()
            return -self.unary()
        if self.peek() == ('op', '+'):
            self.take()
            return self.unary()
        return self.power()

    def power(self):
        base = self.atom()
        if self.peek() == ('op', '^'):
            self.take()
            exponent = self.unary()
            if base != sympy.E:
                if exponent.is_number:
                    if abs(exponent) > MAX_EXP:
                        raise Cannot(f'exponent {exponent} not allowed')
                elif not (base.is_number and base.is_positive):      # 2^x and (1/2)^x read; x^x does not
                    raise Cannot(f'exponent {exponent} not allowed')
            return sympy.exp(exponent) if base == sympy.E else base ** exponent
        return base

    def atom(self):
        kind, val = self.peek()
        if kind == 'num':
            self.take()
            return sympy.Rational(val.numerator, val.denominator)
        if kind == 'op' and val == '(':
            self.take()
            self.depth += 1
            if self.depth > MAX_DEPTH:
                raise Cannot('brackets nested too deep')
            node = self.expr()
            self.take('op', ')')
            self.depth -= 1
            return node
        if kind == 'name':
            self.take()
            if val in FUNCS:
                if self.peek() == ('op', '('):
                    arg = self.atom()
                else:
                    arg = self.power()           # ln x, sin 2x is not written by the kinds
                return FUNCS[val](arg)
            if val in CONSTS:
                return CONSTS[val]
            return sympy.Symbol(val, real=True)
        raise Cannot(f'unexpected {val!r}')


def value(text):
    """The SymPy value of a key (the part before any '|')."""
    toks = _tokens(str(text).split('|')[0].strip())
    if not toks:
        raise Cannot('empty key')
    p = _Parser(toks)
    node = p.expr()
    if p.i != len(toks):
        raise Cannot(f'unread tokens {toks[p.i:]} in {text!r}')
    return node


# ---------------------------------------------------------------------------------------------------------------------
# Sets, tuples and equations (the keys of the interval, point, vector, direction, list and plane answers)
# ---------------------------------------------------------------------------------------------------------------------

_INTERVAL = re.compile(r'^\s*([\[\](])\s*(.+?)\s*[;,]\s*(.+?)\s*([\[\])])\s*$')


def _endpoint(text):
    t = text.replace(' ', '')
    if t in ('oo', '+oo'):
        return sympy.oo
    if t == '-oo':
        return -sympy.oo
    return value(t)


def interval(text):
    """A SymPy set from ]a, b], (a, b], R, R\\{c, d}, or a union of them with U (endpoints read with ``value``)."""
    s = str(text).split('|')[0].replace('∪', ' U ').replace('ℝ', 'R').replace('∞', 'oo').replace('−', '-')
    out = sympy.EmptySet
    for piece in re.split(r'\s*U\s*(?=[\[\](]|R\b)', s.strip()):
        piece = piece.strip()
        if piece == 'R':
            out = sympy.Union(out, sympy.Reals)
            continue
        m = re.fullmatch(r'R\s*[\\∖-]\s*\{(.+)\}', piece)
        if m:
            points = [value(p) for p in m.group(1).split(',')]
            out = sympy.Union(out, sympy.Complement(sympy.Reals, sympy.FiniteSet(*points)))
            continue
        m = _INTERVAL.match(piece)
        if not m:
            raise Cannot(f'not an interval: {piece!r}')
        lb, a, b, rb = m.groups()
        lo, hi = _endpoint(a), _endpoint(b)
        out = sympy.Union(out, sympy.Interval(lo, hi, lb in '](' or lo == -sympy.oo, rb in '[)' or hi == sympy.oo))
    return out


def tuple_of(text):
    """The values of (a, b, c) or a, b, c, each read with ``value``."""
    s = str(text).split('|')[0].strip()
    if s.startswith('(') and s.endswith(')'):
        s = s[1:-1]
    return [value(p) for p in re.split(r'[;,]', s)]


def equation(text, names=('x', 'y', 'z')):
    """``left = right`` as the SymPy expression left - right (letters from ``names``)."""
    s = str(text).split('|')[0]
    if s.count('=') != 1:
        raise Cannot(f'not one equation: {s!r}')
    left, right = s.split('=')
    return sympy.expand(value(left) - value(right))
