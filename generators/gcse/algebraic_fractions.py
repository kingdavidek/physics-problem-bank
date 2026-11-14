"""
GCSE Maths – Algebraic Fractions
5 foundational · 5 intermediate · 5 difficult · 8 MCQ (randomised each time)
"""
from generators.shared.rounding import round_half_up as round, fmt_dp
import random
import re
from math import gcd
from generators.shared.answer_checkers import FORM_SIMPLIFIED, linear_format_hint
from generators.shared.utils import make_problem, coef
from generators.shared.verify_hook import verifies
from generators.shared.variant_utils import (
    select_tier_variants,
    mcq_variants_from_pool,
    run_mcq_variant,
    pick_named_variant,
)


def _frac(num, den):
    return rf"\dfrac{{{num}}}{{{den}}}"


def _math(tex):
    """Wrap raw TeX so MathJax renders it inline."""
    return rf"\({tex}\)"


def _af_step(content):
    """Spaced block for one solution step (rendered inside .answer)."""
    return f'<div style="margin:0 0 18px 0;line-height:1.75;">{content}</div>'


def _af_math_line(content):
    """Indented maths line with extra vertical space."""
    return f'<div style="margin:10px 0 0 20px;">{content}</div>'


def _af_answer(content):
    """Final answer line, separated from working."""
    return f'<div style="margin:14px 0 0 0;padding-top:10px;">{content}</div>'


def _fmt_linear(coeff, const=0):
    """ax + b style, coeff and const integers."""
    parts = []
    if coeff == 1:
        parts.append("x")
    elif coeff == -1:
        parts.append("-x")
    elif coeff != 0:
        parts.append(f"{coeff}x")
    if const > 0:
        parts.append(f"+ {const}")
    elif const < 0:
        parts.append(f"- {abs(const)}")
    return " ".join(parts) if parts else "0"


def _af_raw(value):
    """Canonical numeric string for typed answer checking."""
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        val = round(value, 4)
        if val == int(val):
            return str(int(val))
        return f'{fmt_dp(val, 4)}'.rstrip('0').rstrip('.')
    return str(value)


def _af_fraction_answer(num, den, form=None):
    """Numeric fraction → stacked algebraic_fraction UI (or integer number)."""
    g = gcd(int(num), int(den))
    n, d = int(num) // g, int(den) // g
    if d < 0:
        n, d = -n, -d
    if d == 1:
        return n
    return _af_alg_fraction_answer(n, d, form=form)


def _af_alg_fraction_answer(numerator, denominator, format_hint=None, form=None):
    payload = {
        'type': 'algebraic_fraction',
        'numerator': str(numerator).strip(),
        'denominator': str(denominator).strip(),
    }
    if format_hint:
        payload['format_hint'] = format_hint
    if form:
        payload['form'] = form       # 'simplified': the checker also wants lowest terms (batch C2, the "Simplify" slots)
    return payload


def _af_algebraic_answer(expr, format_hint=None, form=None):
    payload = {'type': 'algebraic', 'value': str(expr).strip()}
    if format_hint:
        payload['format_hint'] = format_hint
    if form:
        payload['form'] = form       # the written form the checker insists on (answer_checkers.ANSWER_FORMS)
    return payload


def _af_linear_answer(value, var='x'):
    return {
        'type': 'linear',
        'value': _af_raw(value),
        'var': str(var).strip().lower(),
    }


def _af_problem_from_output(out, difficulty):
    q, s, hint, marks = out[:4]
    extra = {}
    if len(out) >= 6 and isinstance(out[4], (list, tuple)):
        extra = {
            'options': list(out[4]),
            'correct_answer': out[5],
            'choice_no_shuffle': True,
        }
    elif len(out) >= 5:
        raw = out[4]
        if isinstance(raw, dict):
            raw_type = raw.get('type')
            if raw_type == 'algebraic_fraction':
                num = str(raw.get('numerator') or '').strip()
                den = str(raw.get('denominator') or '').strip()
                if num and den:
                    extra = {
                        'correct_answer_raw': f'{num}|{den}',
                        'answer_type': 'algebraic_fraction',
                        'answer_format_hint': raw.get(
                            'format_hint',
                            'Enter the numerator and denominator',
                        ),
                    }
                    if raw.get('form'):
                        extra['answer_form'] = raw['form']     # 'simplified': the checker also needs lowest terms
            elif raw_type == 'algebraic':
                text = str(raw.get('value') or '')
                extra = {
                    'correct_answer_raw': text,
                    'answer_type': 'algebraic',
                    'answer_format_hint': raw.get(
                        'format_hint',
                        'Enter the simplified expression',
                    ),
                }
                if raw.get('form'):
                    extra['answer_form'] = raw['form']
            elif raw_type == 'linear':
                var = raw.get('var') or 'x'
                val = raw.get('value')
                extra = {
                    'correct_answer_raw': (
                        str(val) if var == 'x' else f'{var}={val}'
                    ),
                    'answer_type': 'linear',
                    'answer_format_hint': linear_format_hint(str(val) if var == 'x' else f'{var}={val}'),
                }
            elif raw_type == 'quadratic_roots':
                from generators.gcse import maths_variety_b as vb
                extra = vb.problem_extra(raw)
            elif raw_type == 'fraction':
                value = raw.get('value')
                if value is not None and str(value).strip():
                    text = str(value).strip()
                    if '/' in text:
                        num, den = text.split('/', 1)
                        extra = {
                            'correct_answer_raw': f'{num.strip()}|{den.strip()}',
                            'answer_type': 'algebraic_fraction',
                            'answer_format_hint': 'Enter the numerator and denominator',
                        }
                    else:
                        extra = {
                            'correct_answer_raw': text,
                            'answer_type': 'number',
                            'answer_format_hint': 'Enter a number',
                        }
        elif isinstance(raw, (int, float)):
            extra = {
                'correct_answer_raw': _af_raw(raw),
                'answer_type': 'number',
                'answer_format_hint': 'Enter a number',
            }
        elif isinstance(raw, str):
            if '/' in raw and not any(ch.isalpha() for ch in raw):
                num, den = raw.split('/', 1)
                extra = {
                    'correct_answer_raw': f'{num.strip()}|{den.strip()}',
                    'answer_type': 'algebraic_fraction',
                    'answer_format_hint': 'Enter the numerator and denominator',
                }
            else:
                extra = {
                    'correct_answer_raw': raw,
                    'answer_type': 'number',
                    'answer_format_hint': 'Enter a number',
                }
    return make_problem(
        q, s, hint, difficulty, marks,
        'gcse', 'maths', 'algebraic_fractions', **extra,
    )


def _af_problem(variant_fn, difficulty):
    return _af_problem_from_output(variant_fn(), difficulty)


def _af_add_scaled_x_steps(p, q_num, k):
    """Step-by-step solution for p/x + q/(kx). Returns (solution_html, hint, top, lcd)."""
    lcd = f"{k}x"
    top = p * k + q_num
    s = (
        _af_step(
            f"<strong>Step 1</strong> — the LCD of x and {k}x is <strong>{lcd}</strong>."
        )
        + _af_step(
            f"<strong>Step 2</strong> — rewrite {p}/x with denominator {lcd}:"
            + _af_math_line(
                rf"\(\dfrac{{{p}}}{{x}} = \dfrac{{{p} \times {k}}}{{{k}x}} = \dfrac{{{p * k}}}{{{lcd}}}\)"
            )
        )
        + _af_step(
            f"<strong>Step 3</strong> — the second fraction already has denominator {lcd}. "
            f"Add the tops:"
            + _af_math_line(
                rf"\(\dfrac{{{p * k}}}{{{lcd}}} + \dfrac{{{q_num}}}{{{lcd}}} = "
                rf"\dfrac{{{p * k} + {q_num}}}{{{lcd}}} = {_frac(str(top), lcd)}\)"
            )
        )
        + _af_answer(rf"<strong>Answer:</strong> \({_frac(str(top), lcd)}\)")
    )
    hint = (
        f"The denominators x and {k}x share a common multiple {k}x. "
        f"Multiply the first fraction's top and bottom by {k}, then add the numerators."
    )
    return s, hint, top, lcd


def _af_add_reciprocal_style_steps(n1, n2, c):
    """Step-by-step for n1/x + n2/(x+c). Returns (solution_html, hint, num, den)."""
    lcd = f"x(x + {c})"
    sum_coeff = n1 + n2
    const = n1 * c
    num = f"{sum_coeff}x + {const}"
    # review C10: a coefficient of 1 is not written (x, not 1x; (x + c), not 1(x + c))
    b1 = f"{n1}(x + {c})" if n1 != 1 else f"(x + {c})"
    t1 = f"{n1}x" if n1 != 1 else "x"
    t2 = f"{n2}x" if n2 != 1 else "x"
    s = (
        _af_step(
            f"<strong>Step 1</strong> — find the lowest common denominator (LCD). "
            f"The denominators are x and (x + {c}), so LCD = <strong>{lcd}</strong>."
        )
        + _af_step(
            "<strong>Step 2</strong> — rewrite each fraction with denominator "
            f"{lcd}:"
            + _af_math_line(
                rf"\(\dfrac{{{n1}}}{{x}} = \dfrac{{{b1}}}{{{lcd}}}\) "
                rf"(multiply top and bottom by (x + {c}))"
            )
            + _af_math_line(
                rf"\(\dfrac{{{n2}}}{{x + {c}}} = \dfrac{{{t2}}}{{{lcd}}}\) "
                rf"(multiply top and bottom by x)"
            )
        )
        + _af_step(
            "<strong>Step 3</strong> — add the numerators (keep the same denominator):"
            + _af_math_line(rf"\(\dfrac{{{b1} + {t2}}}{{{lcd}}}\)")
        )
        + _af_step(
            "<strong>Step 4</strong> — expand the brackets and collect like terms:"
            + _af_math_line(
                rf"\({b1} + {t2} = {t1} + {n1 * c} + {t2} = {sum_coeff}x + {const}\)"
            )
        )
        + _af_answer(
            f"<strong>Answer:</strong> "
            rf"\(\dfrac{{{sum_coeff}x + {const}}}{{{lcd}}}\)"
        )
    )
    hint = (
        f"When denominators are x and (x + {c}), multiply them to get the LCD: x(x + {c}). "
        f"Convert each fraction, add the numerators, expand brackets, then collect the x terms "
        f"and the number terms separately."
    )
    return s, hint, num, lcd


def _af_random_denominator():
    """GCSE-style linear denominator in x."""
    kind = random.randint(0, 3)
    b = random.randint(1, 9)
    if kind == 0:
        return "x"
    if kind == 1:
        return f"x + {b}"
    if kind == 2:
        return f"x - {b}"
    a = random.randint(2, 4)
    return f"{a}x" if random.random() < 0.45 else f"{a}x + {random.randint(1, 6)}"


# ══════════════════════════════════════════════════════════════════════════════
# FOUNDATIONAL (5)
# ══════════════════════════════════════════════════════════════════════════════

@verifies('alg', task='simplify', form=None)
def _af_f_cancel_numeric():
    a = random.randint(2, 12)
    b = random.randint(2, 12)
    g = gcd(a, b)
    num, den = a, b
    q = rf"Simplify <strong>{_math(_frac(f'{num}x', f'{den}x'))}</strong>."
    s = (
        rf"Cancel the common factor \(x\) (and \(\gcd({num},{den})={g}\)):<br>"
        rf"<strong>\({_frac(num // g, den // g)}\)</strong>"
    )
    return q, s, "Cancel common factors in numerator and denominator only.", 2, _af_fraction_answer(num, den, form=FORM_SIMPLIFIED)


@verifies('alg', task='simplify', form=None)
def _af_f_same_denominator_add():
    p = random.randint(2, 12)
    q_val = random.randint(2, 12)
    d = _af_random_denominator()
    tex = _frac(str(p), d) + " + " + _frac(str(q_val), d)
    q = rf"Write as a single fraction: <strong>{_math(tex)}</strong>."
    s = rf"Same denominator: <strong>\({_frac(str(p + q_val), d)}\)</strong>"
    return q, s, "Add the numerators; keep the denominator.", 2, _af_alg_fraction_answer(
        p + q_val, d,
    )


@verifies('alg', task='simplify', form=None)
def _af_f_multiply():
    a = random.randint(2, 9)
    b = random.randint(2, 9)
    g = gcd(b, a)
    tex = _frac("x", str(a)) + r" \times " + _frac(str(b), "x")
    q = rf"Simplify <strong>{_math(tex)}</strong>."
    if b == a:
        s = r"Cancel \(x\): <strong>\(1\)</strong>"
        raw = 1
    else:
        s = rf"Multiply then cancel \(x\): <strong>\({_frac(b // g, a // g)}\)</strong>"
        raw = _af_fraction_answer(b, a, form=FORM_SIMPLIFIED)
    return q, s, "Multiply tops and bottoms, then cancel common factors.", 2, raw


@verifies('alg', task='simplify', form=None)
def _af_f_divide():
    m = random.randint(2, 8)
    n = random.randint(2, 9)
    tex = _frac("x", str(m)) + r" \div " + _frac(str(n), "x")
    q = rf"Simplify <strong>{_math(tex)}</strong>."
    s = (
        rf"Flip and multiply: \(\dfrac{{x}}{{{m}}} \times \dfrac{{x}}{{{n}}} = "
        rf"\dfrac{{x^2}}{{{m * n}}}\) — or cancel to <strong>\({_frac('x^2', str(m * n))}\)</strong>."
    )
    return q, s, "Divide by a fraction = multiply by its reciprocal.", 3, _af_alg_fraction_answer(
        'x^2', m * n, form=FORM_SIMPLIFIED,
    )

@verifies('alg', task='simplify', form=None)
def _af_f_factor_cancel():
    """(kx + kd)/(x + d) = k"""
    k = random.randint(2, 5)
    d = random.randint(2, 8)
    num = _fmt_linear(k, k * d)
    den = _fmt_linear(1, d)
    q = rf"Simplify <strong>{_math(_frac(num, den))}</strong>."
    s = (
        _af_step(rf"Factorise numerator: \({k}(x + {d})\)")
        + _af_answer(
            rf"Cancel \((x + {d})\): <strong>\({k}\)</strong> (for \(x \neq -{d}\))."
        )
    )
    return q, s, "Factorise the top fully, then cancel matching brackets.", 3, k


# ══════════════════════════════════════════════════════════════════════════════
# INTERMEDIATE (5)
# ══════════════════════════════════════════════════════════════════════════════

@verifies('alg', task='simplify', form=None)
def _af_i_diff_denominator_add():
    """p/x + q/(kx) with procedural numerators."""
    p = random.randint(1, 6)
    q_num = random.randint(1, 6)
    k = random.randint(2, 7)
    q = rf"Write as a single fraction: <strong>\(\dfrac{{{p}}}{{x}} + \dfrac{{{q_num}}}{{{k}x}}\)</strong>."
    s, hint, top, lcd = _af_add_scaled_x_steps(p, q_num, k)
    return q, s, hint, 3, _af_alg_fraction_answer(top, lcd)


@verifies('alg', task='simplify', form=None)
def _af_i_difference_of_squares():
    r = random.randint(2, 15)
    q = rf"Simplify <strong>{_math(_frac(f'x^2 - {r * r}', 'x - ' + str(r)))}</strong>."
    s = (
        _af_step(rf"Factorise top: \((x - {r})(x + {r})\)")
        + _af_answer(
            rf"Cancel \((x - {r})\): <strong>\(x + {r}\)</strong> (\(x \neq {r}\))."
        )
    )
    return q, s, "Difference of squares on the numerator.", 3, _af_algebraic_answer(
        f'x+{r}', format_hint='e.g. x + 3', form=FORM_SIMPLIFIED,
    )


@verifies('alg', task='simplify', form=None)
def _af_i_single_fraction_add():
    a = random.randint(1, 4)
    b = random.randint(1, 5)
    c = random.randint(2, 6)
    q = rf"Write as a single fraction: <strong>\(\dfrac{{{a}}}{{x}} + \dfrac{{{b}}}{{x + {c}}}\)</strong>."
    s, hint, num, den = _af_add_reciprocal_style_steps(a, b, c)
    return q, s, hint, 4, _af_alg_fraction_answer(num, den)


@verifies('alg', task='simplify', form=None)
def _af_i_multiply_two():
    p = random.randint(1, 8)
    q_val = random.randint(1, 8)
    tex = (
        _frac(f"x + {p}", "x")
        + r" \times "
        + _frac("x", f"x + {q_val}")
    )
    q = rf"Simplify <strong>{_math(tex)}</strong>."
    s = (
        _af_step(
            "<strong>Step 1</strong> — multiply numerators and denominators:"
            + _af_math_line(
                rf"\(\dfrac{{(x + {p}) \times x}}{{x \times (x + {q_val})}} = "
                rf"\dfrac{{(x + {p})x}}{{x(x + {q_val})}}\)"
            )
        )
        + _af_step(
            "<strong>Step 2</strong> — cancel the common factor x (x ≠ 0):"
            + _af_math_line(rf"<strong>\({_frac(f'x + {p}', f'x + {q_val}')}\)</strong>")
        )
    )
    hint = (
        "Multiply tops together and bottoms together, then look for common factors "
        "in the numerator and denominator before cancelling."
    )
    if p == q_val:
        return q, s, hint, 3, 1
    return q, s, hint, 3, _af_alg_fraction_answer(f'x+{p}', f'x+{q_val}', form=FORM_SIMPLIFIED)


@verifies('alg', task='simplify', form=None)
def _af_i_quadratic_cancel():
    lo = random.randint(2, 9)
    hi = random.randint(2, 9)
    while hi == lo:
        hi = random.randint(2, 9)
    sum_r = lo + hi
    prod = lo * hi
    q = rf"Simplify <strong>{_math(_frac(f'x^2 - {sum_r}x + {prod}', f'x - {lo}'))}</strong>."
    s = (
        _af_step(rf"Factorise: \((x - {lo})(x - {hi})\) on top")
        + _af_answer(
            rf"Cancel \((x - {lo})\): <strong>\(x - {hi}\)</strong> (\(x \neq {lo}\))."
        )
    )
    return q, s, "Factorise the quadratic numerator first.", 4, _af_algebraic_answer(
        f'x-{hi}', format_hint='e.g. x - 3', form=FORM_SIMPLIFIED,
    )

# ══════════════════════════════════════════════════════════════════════════════
# DIFFICULT (5)
# ══════════════════════════════════════════════════════════════════════════════

@verifies('alg', task='solve_linear')
def _af_d_solve_simple():
    """a/x = p/q style with integer solution."""
    a = random.randint(2, 12)
    rhs_num = random.randint(1, 4)
    rhs_den = random.randint(2, 9)
    while gcd(a, rhs_num) != 1 and random.random() < 0.5:
        rhs_num = random.randint(1, 4)
    x_ans = a * rhs_den // rhs_num
    if rhs_num * x_ans != a * rhs_den:
        rhs_den = rhs_num * random.randint(2, 5)
        x_ans = a * rhs_den // rhs_num
    tex = _frac(str(a), "x") + " = " + _frac(str(rhs_num), str(rhs_den))
    q = rf"Solve <strong>{_math(tex)}</strong>."
    s = (
        _af_step(
            "<strong>Step 1</strong> — multiply both sides by x to clear the denominator:"
            + _af_math_line(rf"\({a} = \dfrac{{{coef(rhs_num, 'x')}}}{{{rhs_den}}}\)")
        )
        + _af_step(
            f"<strong>Step 2</strong> — multiply both sides by {rhs_den}:"
            + _af_math_line(rf"\({a * rhs_den} = {coef(rhs_num, 'x')}\)")
        )
        + _af_answer(
            (f"<strong>Step 3</strong> — divide both sides by {rhs_num}: " if rhs_num != 1
             else "<strong>Step 3</strong> — so ")
            +
            rf"<strong>\(x = {x_ans}\)</strong>"
        )
    )
    hint = (
        "Remove fractions by multiplying both sides by the denominators, one at a time. "
        "Start by multiplying by x, then by the remaining denominator."
    )
    return q, s, hint, 4, _af_linear_answer(x_ans)


@verifies('alg', task='simplify', form=None)
def _af_d_add_reciprocal_style():
    n1 = random.randint(2, 7)
    n2 = random.randint(2, 7)
    c = random.randint(2, 9)
    q = rf"Write as a single fraction: <strong>\(\dfrac{{{n1}}}{{x}} + \dfrac{{{n2}}}{{x + {c}}}\)</strong>."
    s, hint, num, den = _af_add_reciprocal_style_steps(n1, n2, c)
    return q, s, hint, 4, _af_alg_fraction_answer(num, den)


@verifies('alg', task='simplify', form=None)
def _af_d_simplify_nested():
    k = random.randint(2, 7)
    d = random.randint(3, 12)
    q = rf"Simplify <strong>{_math(_frac(f'{k}(x^2 - {d * d})', f'(x - {d})(x + {d})'))}</strong>."
    s = (
        _af_step(rf"Top: \({k}(x - {d})(x + {d})\)")
        + _af_answer(rf"Cancel \((x - {d})(x + {d})\): <strong>\({k}\)</strong>")
    )
    return q, s, "Recognise difference of squares in both parts.", 4, k


@verifies('alg', task='simplify', form=None)
def _af_d_subtract_fractions():
    p = random.randint(4, 14)
    q_val = random.randint(2, 10)
    while q_val == p:                      # a top of 0 is no fraction to simplify (batch C2)
        q_val = random.randint(2, 10)
    d = _af_random_denominator()
    tex = _frac(str(p), d) + " - " + _frac(str(q_val), d)
    q = rf"Simplify <strong>{_math(tex)}</strong>."
    ans = p - q_val
    # a bottom of ax or ax + b may share a factor with the top: 6/(2x) is 3/x and 6/(2x + 6) is 3/(x + 3) (batch C2:
    # the key is now in lowest terms, as "Simplify" asks, and the checker insists on it)
    m = re.fullmatch(r'(\d+)x(?: \+ (\d+))?', d)
    g = gcd(abs(ans), int(m.group(1)), int(m.group(2) or 0)) if m else 1
    if g > 1:
        top, coeff, const = ans // g, int(m.group(1)) // g, int(m.group(2) or 0) // g
        d_low = ('x' if coeff == 1 else f'{coeff}x') + (f' + {const}' if const else '')
        s = (rf"Subtract the tops: \({_frac(str(ans), d)}\).<br>"
             rf"Top and bottom share the factor {g}, so cancel it: <strong>\({_frac(str(top), d_low)}\)</strong>")
        return q, s, "Subtract numerators when denominators match, then cancel any common factor.", 3, _af_alg_fraction_answer(
            top, d_low, form=FORM_SIMPLIFIED,
        )
    s = rf"<strong>\({_frac(str(ans), d)}\)</strong>"
    return q, s, "Subtract numerators when denominators match.", 3, _af_alg_fraction_answer(
        ans, d, form=FORM_SIMPLIFIED,
    )

@verifies('alg', task='solve_linear')
def _af_d_equation_with_linear_den():
    """(x + c)/x = r style with integer solution."""
    c = random.randint(2, 12)
    rhs = random.randint(2, 6)
    x_ans = c // (rhs - 1)
    if rhs == 1 or (rhs - 1) * x_ans != c:
        rhs = random.randint(2, 4)
        c = random.randint(2, 12) * (rhs - 1)
        x_ans = c // (rhs - 1)
    tex = _frac(f"x + {c}", "x") + f" = {rhs}"
    q = rf"Solve <strong>{_math(tex)}</strong>."
    s = (
        _af_step(
            "<strong>Step 1</strong> — multiply both sides by x (x ≠ 0):"
            + _af_math_line(rf"\(x + {c} = {rhs}x\)")
        )
        + _af_step(
            "<strong>Step 2</strong> — bring x terms to one side:"
            + _af_math_line(rf"\({c} = {rhs}x - x = {coef(rhs - 1, 'x')}\)")
        )
        + _af_answer(
            (f"<strong>Step 3</strong> — divide by {rhs - 1}: " if rhs != 2
             else "<strong>Step 3</strong> — so ")
            +
            rf"<strong>\(x = {x_ans}\)</strong>"
        )
    )
    hint = (
        "Multiply through by x to remove the fraction, then collect x terms on one side "
        "and numbers on the other. Remember x cannot be 0."
    )
    return q, s, hint, 4, _af_linear_answer(x_ans)


# ══════════════════════════════════════════════════════════════════════════════
# MCQ (8 — randomised)
# ══════════════════════════════════════════════════════════════════════════════

@verifies('alg', task='simplify', form=None)
def _af_mcq_cancel():
    k = random.randint(2, 5)
    d = random.randint(2, 7)
    correct = str(k)
    wrong = []
    for cand in (k + 1, d, k + d, k - 1, k + 2, 2 * k):
        s = str(cand)
        if s != correct and s not in wrong:
            wrong.append(s)
        if len(wrong) == 3:
            break
    vals = wrong + [correct]
    random.shuffle(vals)
    letters = "ABCD"
    correct_letter = letters[vals.index(correct)]
    opts = [f"{letters[i]}  {v}" for i, v in enumerate(vals)]
    num = _fmt_linear(k, k * d)
    den = _fmt_linear(1, d)
    q = rf"Simplify {_math(_frac(num, den))}."
    sol = rf"<strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Factorise and cancel the common bracket.", 2, opts, correct_letter


@verifies('alg', task='simplify', form=None)
def _af_mcq_add_same():
    p = random.randint(2, 6)
    q_val = random.randint(2, 6)
    while p * q_val == p + q_val:
        q_val = random.randint(2, 6)
    d = r"x + 3"
    correct = rf"\({_frac(str(p + q_val), d)}\)"
    wrong = [
        rf"\({_frac(str(p * q_val), d)}\)",
        rf"\({_frac(str(p), d)} + {_frac(str(q_val), 'x')}\)",
        rf"\({_frac(str(p + q_val), 'x')}\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = rf"\({_frac(str(p), d)} + {_frac(str(q_val), d)}\) simplifies to:"
    sol = rf"<strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Add numerators.", 2, opts, correct_letter


@verifies('alg', task='simplify', form=None)
def _af_mcq_diff_squares():
    r = random.randint(3, 6)
    correct = rf"\(x + {r}\)"
    wrong = [rf"\(x - {r}\)", rf"\(x^2 + {r}\)", rf"\(x + {r * r}\)"]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = rf"{_math(_frac(f'x^2 - {r * r}', f'x - {r}'))} ="
    sol = rf"<strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Factorise x² − r².", 2, opts, correct_letter


@verifies('alg', task='solve_linear')
def _af_mcq_solve():
    c = random.randint(3, 6)
    correct = rf"\(x = {c}\)"
    wrong = [rf"\(x = {c + 1}\)", rf"\(x = 0\)", rf"\(x = -{c}\)"]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    tex = _frac(f"x + {c}", "x") + " = 2"
    q = rf"Solve {_math(tex)}."
    sol = (
        f"Multiply by x: x + {c} = 2x → {c} = x → "
        rf"<strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    )
    return q, sol, "Multiply both sides by x, then collect x terms on one side.", 3, opts, correct_letter


@verifies('alg', task='simplify', form=None)
def _af_mcq_multiply():
    a = random.randint(2, 5)
    b = random.randint(2, 6)
    while b == a:
        b = random.randint(2, 6)
    g = gcd(a, b)
    correct = rf"\({_frac(b // g, a // g)}\)"
    wrong = [
        rf"\({_frac(a // g, b // g)}\)",
        rf"\({_frac(a * b, 'x^2')}\)",
        rf"\({_frac('x^2', a * b)}\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    tex = _frac("x", str(a)) + r" \times " + _frac(str(b), "x")
    q = rf"Simplify {_math(tex)}."
    sol = rf"Multiply and cancel \(x\): <strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Multiply tops and bottoms, then cancel x.", 2, opts, correct_letter


@verifies('alg', task='simplify', form=None)
def _af_mcq_divide():
    m = random.randint(2, 4)
    n = random.randint(2, 5)
    while m * n == m + n:
        n = random.randint(2, 5)
    correct = rf"\({_frac('x^2', m * n)}\)"
    wrong = [
        rf"\({_frac('x^2', m + n)}\)",
        rf"\({_frac(m * n, 'x^2')}\)",
        rf"\({_frac(1, m * n)}\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    tex = _frac("x", str(m)) + r" \div " + _frac(str(n), "x")
    q = rf"Simplify {_math(tex)}."
    sol = (
        rf"Flip and multiply: \(\dfrac{{x}}{{{m}}} \times \dfrac{{x}}{{{n}}} = "
        rf"{correct}\). Answer: <strong>{correct_letter}</strong>"
    )
    return q, sol, "Dividing by a fraction = multiply by its reciprocal.", 3, opts, correct_letter


@verifies('alg', task='simplify', form=None)
def _af_mcq_subtract_same():
    p = random.randint(5, 9)
    q_val = random.randint(2, 4)
    d = random.choice([r"x + 1", r"x - 2", r"2x"])
    if d == "2x" and (p - q_val) % 2 == 0:
        p += 1 if p < 9 else -1              # an even numerator over 2x is not in lowest terms (4/2x is 2/x) and p + q = 2(p - q) made two options equal
    correct = rf"\({_frac(str(p - q_val), d)}\)"
    wrong = [
        rf"\({_frac(str(p + q_val), d)}\)",
        rf"\({_frac(str(p - q_val), 'x')}\)",
        rf"\({p - q_val}\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = rf"\({_frac(str(p), d)} - {_frac(str(q_val), d)}\) simplifies to:"
    sol = rf"Subtract numerators over the same denominator: <strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Subtract the numerators; keep the denominator.", 2, opts, correct_letter


@verifies('alg', task='simplify', form=None)
def _af_mcq_factor_cancel():
    r1 = random.randint(2, 5)
    r2 = random.randint(2, 5)
    while r2 == r1:
        r2 = random.randint(2, 5)
    b = r1 + r2
    c = r1 * r2
    num = f"x^2 + {b}x + {c}"
    den = f"x + {r1}"
    correct = rf"\(x + {r2}\)"
    wrong = [rf"\(x + {r1}\)", rf"\(x - {r2}\)", rf"\(x + {b}\)"]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = rf"Simplify {_math(_frac(num, den))}."
    sol = (
        rf"Factorise the numerator: \((x + {r1})(x + {r2})\), then cancel "
        rf"\((x + {r1})\): <strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    )
    return q, sol, "Factorise the quadratic, then cancel the common bracket.", 3, opts, correct_letter


@verifies('alg', task='simplify', form=None)
def _af_mcq_unlike_add():
    a, b = random.choice([(2, 3), (2, 5), (3, 4), (3, 5), (4, 5), (2, 7), (3, 7), (5, 6)])     # coprime: the key is in lowest terms
    if random.random() < 0.5:
        a, b = b, a
    correct = rf"\({_frac(f'{a + b}x', a * b)}\)"
    wrong = [
        rf"\({_frac('2x', a + b)}\)",
        rf"\({_frac('x', a * b)}\)",
        rf"\({_frac(f'{a * b}x', a + b)}\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    tex = _frac("x", str(a)) + " + " + _frac("x", str(b))
    q = rf"{_math(tex)} simplifies to:"
    sol = (
        rf"Use the common denominator {a * b}: \({_frac(f'{b}x', a * b)} + {_frac(f'{a}x', a * b)}\) = "
        rf"<strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    )
    return q, sol, "Write both fractions over a common denominator, then add the numerators.", 3, opts, correct_letter


@verifies('alg', task='simplify', form=None)
def _af_mcq_common_factor_cancel():
    a = random.randint(2, 5)
    b = random.randint(2, 6)
    correct = rf"\(x + {b}\)"
    wrong = [rf"\(x^2 + {b}\)", rf"\(x + {a * b}\)", rf"\({a}x + {b}\)"]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = rf"Simplify {_math(_frac(f'{a}x^2 + {a * b}x', f'{a}x'))}."
    sol = (
        rf"Factorise the top: \({a}x(x + {b})\), then cancel \({a}x\): "
        rf"<strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    )
    return q, sol, "Take out the common factor on the top, then cancel it with the bottom.", 3, opts, correct_letter


@verifies('alg', task='solve_linear')
def _af_mcq_solve_over_number():
    for _ in range(50):
        k, p, m = random.randint(2, 5), random.randint(1, 5), random.randint(2, 6)
        vals = [k * m - p, k * m + p, k * (m - p), m - p]
        if len(set(vals)) == 4 and vals[0] > 0:
            break
    correct = rf"\(x = {vals[0]}\)"
    wrong = [rf"\(x = {v}\)" for v in vals[1:]]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = rf"Solve {_math(_frac(f'x + {p}', k) + f' = {m}')}."
    sol = (
        rf"Multiply both sides by {k}: x + {p} = {k * m}, so "
        rf"<strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    )
    return q, sol, "Multiply both sides by the denominator first, then subtract.", 2, opts, correct_letter


# Phase 4 of docs/GCSE_MATHS_VARIETY.md: two more difficult kinds (factorise top and bottom; solve by cross-multiplying).

@verifies('alg', task='simplify', form=None)
def _af_mcq_quadratic_over_square():
    """(x² + (p + q)x + pq) / (x² − p²) = (x + q) / (x − p) (D)."""
    p_, q_ = random.sample(range(1, 7), 2)
    num = f"x^2 + {p_ + q_}x + {p_ * q_}"
    den = f"x^2 - {p_ * p_}"
    correct = rf"\({_frac(f'x + {q_}', f'x - {p_}')}\)"
    wrong = [rf"\({_frac(f'x + {q_}', f'x + {p_}')}\)", rf"\({_frac(f'x + {p_}', f'x - {p_}')}\)",
             rf"\({_frac(f'x - {q_}', f'x - {p_}')}\)"]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = rf"Simplify {_math(_frac(num, den))}."
    sol = (rf"Factorise both: the top is \((x + {p_})(x + {q_})\) and the bottom is \((x + {p_})(x - {p_})\), a "
           rf"difference of two squares. Cancel \((x + {p_})\): <strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>")
    return q, sol, "Factorise the top and the bottom fully before you cancel anything.", 3, opts, correct_letter


@verifies('alg', task='solve_linear')
def _af_mcq_solve_cross():
    """a / (x + b) = c / (x − d), solved by cross-multiplying (D)."""
    while True:
        a, c = random.randint(2, 7), random.randint(2, 7)
        b, d = random.randint(1, 6), random.randint(1, 6)
        if a != c and (a * d + c * b) % (a - c) == 0:
            x = (a * d + c * b) // (a - c)
            if x not in (-b, d) and abs(x) <= 30:
                break
    correct = rf"\(x = {x}\)"
    wrong_vals = []
    for v in (-x, x + 1, (a * d - c * b) // (a - c) if (a * d - c * b) % (a - c) == 0 else x - 2, x - 1):
        if v != x and v not in wrong_vals:
            wrong_vals.append(v)
    wrong = [rf"\(x = {v}\)" for v in wrong_vals[:3]]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    tex = _frac(str(a), f"x + {b}") + " = " + _frac(str(c), f"x - {d}")
    q = rf"Solve {_math(tex)}."
    sol = (rf"Cross-multiply: \({a}(x - {d}) = {c}(x + {b})\), so \({a}x - {a * d} = {c}x + {c * b}\) and "
           rf"\({'' if a - c == 1 else '-' if a - c == -1 else a - c}x = {a * d + c * b}\). So <strong>{correct}</strong>. "
           rf"Answer: <strong>{correct_letter}</strong>")
    return q, sol, "Multiply both sides by both denominators (cross-multiply), then solve the linear equation.", 4, opts, correct_letter


_AF_MCQ_POOL = [
    _af_mcq_cancel,
    _af_mcq_add_same,
    _af_mcq_diff_squares,
    _af_mcq_solve,
    _af_mcq_multiply,
    _af_mcq_divide,
    _af_mcq_subtract_same,
    _af_mcq_factor_cancel,
    _af_mcq_unlike_add,
    _af_mcq_common_factor_cancel,
    _af_mcq_solve_over_number,
    _af_mcq_quadratic_over_square,     # Phase 4 of docs/GCSE_MATHS_VARIETY.md
    _af_mcq_solve_cross,
]

# Phase 2 (2026-10-27): each band has its own list of the 11 generators (3 added to give a ten-question quiz enough kinds) (before, every band served the first four).
# Adding and subtracting over one denominator and cancelling a number are the first steps; multiplying and dividing
# fractions, and cancelling a bracket, are the middle; factorising first (x^2 + 5x + 6, x^2 - 16) and solving an
# equation with an algebraic fraction are the top.
_AF_MCQ_BANDS = {
    "foundational": [_af_mcq_add_same, _af_mcq_subtract_same, _af_mcq_cancel, _af_mcq_common_factor_cancel,
                     _af_mcq_multiply, _af_mcq_solve_over_number, _af_mcq_divide],
    "intermediate": [_af_mcq_multiply, _af_mcq_divide, _af_mcq_unlike_add, _af_mcq_factor_cancel,
                     _af_mcq_diff_squares, _af_mcq_subtract_same, _af_mcq_common_factor_cancel],
    "difficult": [_af_mcq_factor_cancel, _af_mcq_diff_squares, _af_mcq_solve, _af_mcq_unlike_add,
                  _af_mcq_divide, _af_mcq_cancel, _af_mcq_quadratic_over_square, _af_mcq_solve_cross],
}


def _af_mcq_dispatch():
    return random.choice(_AF_MCQ_POOL)()


# ══════════════════════════════════════════════════════════════════════════════
# VARIANTS & ENTRY
# ══════════════════════════════════════════════════════════════════════════════

_FOUNDATIONAL = [
    _af_f_cancel_numeric,
    _af_f_same_denominator_add,
    _af_f_multiply,
    _af_f_divide,
    _af_f_factor_cancel,
]

_INTERMEDIATE = [
    _af_i_diff_denominator_add,
    _af_i_difference_of_squares,
    _af_i_single_fraction_add,
    _af_i_multiply_two,
    _af_i_quadratic_cancel,
]

_DIFFICULT = [
    _af_d_solve_simple,
    _af_d_add_reciprocal_style,
    _af_d_simplify_nested,
    _af_d_subtract_fractions,
    _af_d_equation_with_linear_den,
]

_POOLS = {
    "foundational": _FOUNDATIONAL,
    "intermediate": _INTERMEDIATE,
    "difficult": _DIFFICULT,
}


def _batch_b_pools():
    # Phase 3 batch B kinds (lazy: maths_variety_b must never be imported while this module loads).
    from generators.gcse import maths_variety_b as vb
    return {
        "foundational": _FOUNDATIONAL + [vb.gcse_af_f_numeric_common_factor, vb.gcse_af_f_add_expression_numerators, vb.gcse_af_f_evaluate_fraction, vb.gcse_af_f_undefined_value],
        "intermediate": _INTERMEDIATE + [vb.gcse_af_i_simplify_two_quadratics, vb.gcse_af_i_divide_fractions, vb.gcse_af_i_add_numeric_denominators, vb.gcse_af_i_solve_cross_multiply],
        "difficult": _DIFFICULT + [vb.gcse_af_d_subtract_linear_denominators, vb.gcse_af_d_solve_reciprocal_quadratic, vb.gcse_af_d_simplify_non_monic, vb.gcse_af_d_solve_two_fractions],
    }


def gcse_algebraic_fractions_variants(difficulty, mode="practice"):
    if mode == "mcq":
        return mcq_variants_from_pool(
            _AF_MCQ_BANDS.get(difficulty, _AF_MCQ_POOL), "algebraic_fractions", difficulty
        )

    pools = _batch_b_pools()
    pool = pools.get(difficulty)
    if not pool:
        return select_tier_variants(pools["foundational"] + pools["intermediate"] + pools["difficult"])
    return select_tier_variants(pool)


def gcse_algebraic_fractions(difficulty, mode, variant_name=None):
    if mode == "mcq":
        variants = gcse_algebraic_fractions_variants(difficulty, "mcq")
        q, s, hint, marks, opts, ans = run_mcq_variant(variants, variant_name)
        return make_problem(
            q, s, hint, difficulty, marks,
            "gcse", "maths", "algebraic_fractions",
            options=opts, correct_answer=ans,
        )

    variants = gcse_algebraic_fractions_variants(difficulty, mode)
    variant = pick_named_variant(variants, variant_name)

    return _af_problem(variant, difficulty)
