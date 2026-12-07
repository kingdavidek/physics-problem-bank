"""Helpers shared by the European School maths kinds (docs/EURSC_MATHS_S4_S5_PLAN.md, Phase 2).

A practice kind returns ``practice(...)`` or ``choice(...)``: the question, solution, hint, marks and the answer fields
``generators/eursc/maths.py`` hands to ``make_problem`` with the European School labels. A multiple-choice kind returns
the 6-tuple ``(q, s, hint, marks, options, letter)`` the GCSE procedural generators return, with its wrong options
built from computed slips (``opts`` / ``sopts``, notes attached as in GCSE). Every kind records its inputs with
``record()`` for the verification (``scripts/gcse_verify/solvers_eursc_maths.py``).
"""
from __future__ import annotations

import random
from decimal import Decimal, localcontext
from fractions import Fraction

from generators.shared.rounding import fmt_dp

FORMAT_HINTS = {
    'number': 'Enter a number',
    'fraction': 'Enter a fraction (e.g. 3/4) or a whole number',
    'number_pair': 'Enter both values',
    'number_list': 'Enter the values separated by commas',
}


def practice(q, s, hint, marks, raw, atype='number', fmt=None, **extra):
    """A typed-answer practice question."""
    if fmt is None and atype == 'fraction' and '.' in str(raw).split('|')[0]:
        fmt = 'Enter a decimal or a fraction (e.g. 0.35 or 3/4)'      # a decimal key (S6-S7 Phase 6 review)
    fields = {'correct_answer_raw': str(raw), 'answer_type': atype,
              'answer_format_hint': fmt or FORMAT_HINTS.get(atype, 'Enter your answer')}
    fields.update(extra)
    return {'q': q, 's': s, 'hint': hint, 'marks': marks, 'extra': fields}


def choice(q, s, hint, marks, texts, correct, *, keep_order=False):
    """A practice question answered by picking one of ``texts``; ``correct`` is one of them. The texts are shuffled
    (Phase 6 review: kept in order, some kinds always keyed A or always D) unless ``keep_order`` (a natural order)."""
    letters = 'ABCDEF'
    texts = list(texts)
    if not keep_order:
        random.shuffle(texts)
    options = [f'{letters[i]}  {t}' for i, t in enumerate(texts)]
    return {'q': q, 's': s.replace('{L}', letters[texts.index(correct)]), 'hint': hint, 'marks': marks,
            'extra': {'options': options, 'correct_answer': letters[texts.index(correct)], 'choice_no_shuffle': True}}


def opts(correct, tagged, fmt=str):
    """Four options from the key and computed slips (``(value, note_id)`` pairs carry a note), as GCSE builds them."""
    from generators.gcse.maths_bank_procedural_mcq import _letter_opts_tagged
    return _letter_opts_tagged(correct, tagged, fmt)


def notes_kept(correct, values, fmt=str):
    """True when no slip value shows as the key rounded to fewer places (``option_notes.attach`` drops such a note,
    since a pupil who rounded the right answer would pick that option)."""
    from generators.shared.option_notes import rounds_from_key
    key = fmt(correct)
    return not any(rounds_from_key(fmt(v), key) for v in values)


def sopts(correct, tagged):
    """``opts`` for text options."""
    from generators.gcse.maths_bank_procedural_mcq import _string_opts_tagged
    return _string_opts_tagged(correct, tagged)


def frac(x):
    """A Fraction as the pupil writes it: 3, -2/3."""
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f'{x.numerator}/{x.denominator}'


def tex_frac(x):
    """A Fraction in LaTeX: 3, -\\frac{2}{3}."""
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    sign = '-' if x < 0 else ''
    return rf'{sign}\frac{{{abs(x.numerator)}}}{{{x.denominator}}}'


def fixed(x, dp=2):
    """``x`` to exactly ``dp`` places, halves rounded up (a Fraction is converted exactly, never through a float)."""
    if isinstance(x, Fraction):
        with localcontext() as ctx:
            ctx.prec = 60
            x = Decimal(x.numerator) / Decimal(x.denominator)
    return fmt_dp(x, dp)


def num(x, dp=2):
    """A number with at most ``dp`` places and no trailing zeros: 4, 2.5, 0.33."""
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    s = fixed(x, dp)
    return s.rstrip('0').rstrip('.') if '.' in s else s


def nz(lo, hi):
    while True:
        v = random.randint(lo, hi)
        if v:
            return v


def signed(k, v='x', first=False):
    """k v as a term of a sum: '+ 3x', '- x', or '3x' / '-x' first."""
    if k == 0:
        return ''
    body = v if abs(k) == 1 and v else f'{abs(k)}{v}'
    if first:
        return ('-' if k < 0 else '') + body
    return f'- {body}' if k < 0 else f'+ {body}'


_SUP = str.maketrans('0123456789-', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻')


def sup(n):
    """An exponent in superscript digits: 3 -> ³."""
    return str(n).translate(_SUP)


def minus(text):
    """Text with the typographic minus sign (option texts and tables)."""
    return str(text).replace('-', '−')


def table_html(rows):
    """A small table with a header cell at the start of each row: ``[('x', 1, 2), ('y', 3, 4)]``."""
    cell = 'padding:4px 12px;border:1px solid currentColor;text-align:center;'
    body = ''.join(
        '<tr>' + f'<th style="{cell}font-weight:600;">{row[0]}</th>'
        + ''.join(f'<td style="{cell}">{minus(v)}</td>' for v in row[1:]) + '</tr>'
        for row in rows)
    return f'<table style="border-collapse:collapse;margin:8px 0;opacity:.95;">{body}</table>'


def _power(var, n, style):
    if n == 0:
        return ''
    if n == 1:
        return var
    return f'{var}^{{{n}}}' if style == 'tex' else f'{var}{sup(n)}' if style == 'uni' else f'{var}^{n}'


def poly_text(terms, var='x', style='tex'):
    """``[(coef, power), ...]`` in the given order: ``3x^{4} - 2x^{2} + x - 7`` (``style`` 'tex'), ``3x⁴ − 2x² + x − 7``
    ('uni', for option texts) or ``3x^4 - 2x^2 + x - 7`` ('plain', the answer key). A power may be a tuple of
    (variable, exponent) pairs for a term in two variables: ``(3, (('x', 2), ('y', 1)))`` is 3x²y."""
    out = []
    neg = '−' if style == 'uni' else '-'
    for i, (c, n) in enumerate(terms):
        if c == 0:
            continue
        if isinstance(n, tuple):
            v = ''.join(_power(var_, e, style) for var_, e in n)
        else:
            v = _power(var, n, style)
        piece = str(abs(c)) if not v else v if abs(c) == 1 else f'{abs(c)}{v}'
        if not out:
            out.append((neg if c < 0 else '') + piece)
        else:
            out.append((f'{neg} ' if c < 0 else '+ ') + piece)
    return ' '.join(out) if out else '0'
