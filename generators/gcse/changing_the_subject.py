"""
GCSE Maths – Changing the Subject
8 foundational · 10 intermediate · 10 difficult · 12 MCQ types (randomised each time)
Graded practice variants return (question, solution, hint, marks, raw)
or an MCQ 6-tuple (question, solution, hint, marks, options, correct_letter).
"""
import math
import random
from generators.shared.utils import make_problem, coef
from generators.shared.variant_utils import (
    select_tier_variants,
    mcq_variants_from_pool,
    run_mcq_variant,
    pick_named_variant,
)


from generators.shared.verify_hook import verifies
def _q_make(subject, formula):
    return rf"Make <strong>\({subject}\)</strong> the subject of the formula \({formula}\)."


def _frac(n, d):
    if d == 1:
        return str(n)
    return rf"\dfrac{{{n}}}{{{d}}}"


def _lowest_terms(n, d):
    """Integer fraction n/d in lowest terms with a positive denominator (3/-2 -> -3/2, -13/-2 -> 13/2)."""
    g = math.gcd(n, d) or 1
    n, d = n // g, d // g
    return (-n, -d) if d < 0 else (n, d)


def _half_coeff_tex(a):
    """TeX for (a/2) written as one coefficient: 3 -> '\\dfrac{3}{2}', 4 -> '2' (never '\\dfrac{1}{2}4')."""
    if a % 2 == 0:
        return '' if a == 2 else str(a // 2)
    return rf"\dfrac{{{a}}}{{2}}"


def _sqrt_tex(expr):
    """Wrap LaTeX expression in \\sqrt{...} without nested f-string brace errors."""
    return rf"\sqrt{{{expr}}}"


def _subj_frac(num, den):
    if den == 1:
        return str(num)
    return f'({num})/({den})'


def _subj_sqrt(inner):
    return f'√({inner})'


def _subj_formula(subject, rhs):
    return f'{subject}={rhs}'


def _subj_algebraic_answer(expr, format_hint=None):
    payload = {'type': 'algebraic', 'value': str(expr)}
    if format_hint:
        payload['format_hint'] = format_hint
    return payload


def _subj_problem_from_output(out, difficulty):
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
        if isinstance(raw, dict) and raw.get('type') == 'algebraic':
            text = str(raw.get('value') or '')
            extra = {
                'correct_answer_raw': text,
                'answer_type': 'algebraic',
                'answer_format_hint': raw.get(
                    'format_hint',
                    'Enter the right-hand side, e.g. P/V or (y - 3)/2',
                ),
            }
            if '=' in text:
                extra['answer_subject'] = text.split('=', 1)[0]
    return make_problem(
        q, s, hint, difficulty, marks,
        'gcse', 'maths', 'changing_the_subject', **extra
    )


# ══════════════════════════════════════════════════════════════════════════════
# FOUNDATIONAL (5)
# ══════════════════════════════════════════════════════════════════════════════

@verifies('alg', task='rearrange')
def _cts_f_one_step_add():
    a = random.randint(2, 9)
    if random.choice([True, False]):
        q = _q_make("u", rf"v = u + {a}t")
        s = (
            rf"Subtract \({a}t\) from both sides:<br>"
            rf"<strong>\(u = v - {a}t\)</strong>"
        )
        hint = rf"Move the \({a}t\) term to the other side."
        ans = _subj_algebraic_answer(_subj_formula('u', f'v-{a}t'))
    else:
        q = _q_make("t", rf"v = u + {a}t")
        s = (
            rf"Subtract \(u\) from both sides: \(v - u = {a}t\)<br>"
            rf"Divide by \({a}\): <strong>\(t = \dfrac{{v - u}}{{{a}}}\)</strong>"
        )
        hint = "Subtract u, then divide by the coefficient of t."
        ans = _subj_algebraic_answer(_subj_formula('t', _subj_frac('v-u', a)))
    return q, s, hint, 2, ans


@verifies('alg', task='rearrange')
def _cts_f_one_step_divide():
    k = random.randint(2, 12)
    letter = random.choice(["t", "x", "n"])
    rhs = random.choice(["s", "d", "y"])
    q = _q_make(letter, rf"{rhs} = {k}{letter}")
    s = rf"Divide both sides by \({k}\): <strong>\({letter} = \dfrac{{{rhs}}}{{{k}}}\)</strong>"
    return q, s, "Undo multiplication by dividing both sides.", 1, _subj_algebraic_answer(
        _subj_formula(letter, _subj_frac(rhs, k))
    )


@verifies('alg', task='rearrange')
def _cts_f_two_step_y_mx_c():
    m = random.randint(2, 9)
    c = random.randint(1, 15)
    q = _q_make("x", rf"y = {m}x + {c}")
    s = (
        rf"Subtract \({c}\): \(y - {c} = {m}x\)<br>"
        rf"Divide by \({m}\): <strong>\(x = \dfrac{{y - {c}}}{{{m}}}\)</strong>"
    )
    return q, s, "Undo +c first, then divide by the coefficient of x.", 2, _subj_algebraic_answer(
        _subj_formula('x', _subj_frac(f'y-{c}', m))
    )


@verifies('alg', task='rearrange')
def _cts_f_perimeter():
    if random.choice([True, False]):
        q = _q_make("w", r"P = 2l + 2w")
        s = (
            r"Subtract \(2l\) from both sides: \(P - 2l = 2w\)<br>"
            r"Divide by 2: <strong>\(w = \dfrac{P - 2l}{2}\)</strong>"
        )
        ans = _subj_algebraic_answer(_subj_formula('w', _subj_frac('p-2l', 2)))
    else:
        q = _q_make("l", r"P = 2l + 2w")
        s = (
            r"Subtract \(2w\) from both sides: \(P - 2w = 2l\)<br>"
            r"Divide by 2: <strong>\(l = \dfrac{P - 2w}{2}\)</strong>"
        )
        ans = _subj_algebraic_answer(_subj_formula('l', _subj_frac('p-2w', 2)))
    return q, s, "Treat P = 2l + 2w like a normal equation.", 2, ans


@verifies('alg', task='rearrange')
def _cts_f_ax_plus_by():
    a = random.randint(2, 6)
    b = random.randint(2, 5)
    c = random.randint(12, 36)
    q = _q_make("y", rf"{a}x + {b}y = {c}")
    s = (
        rf"Subtract \({a}x\) from both sides: \({b}y = {c} - {a}x\)<br>"
        rf"<strong>\(y = \dfrac{{{c} - {a}x}}{{{b}}}\)</strong>"
    )
    return q, s, "Treat x as a known value; isolate y like a normal equation.", 2, _subj_algebraic_answer(
        _subj_formula('y', _subj_frac(f'{c}-{a}x', b))
    )


@verifies('alg', task='rearrange')
def _cts_f_speed_time():
    if random.choice([True, False]):
        q = _q_make("t", r"v = \dfrac{s}{t}")
        s = (
            r"Multiply by \(t\): \(vt = s\)<br>"
            r"Divide by \(v\): <strong>\(t = \dfrac{s}{v}\)</strong>"
        )
        hint = "Remove the fraction: multiply by t, then divide by v."
        ans = _subj_algebraic_answer(_subj_formula('t', _subj_frac('s', 'v')))
    else:
        q = _q_make("s", r"v = \dfrac{s}{t}")
        s = (
            r"Multiply by \(t\): <strong>\(s = vt\)</strong>"
        )
        hint = "Multiply both sides by t to clear the denominator."
        ans = _subj_algebraic_answer(_subj_formula('s', 'v*t'))
    return q, s, hint, 2, ans


@verifies('alg', task='rearrange')
def _cts_f_work_formula():
    if random.choice([True, False]):
        q = _q_make("F", r"W = Fd")
        s = r"Divide both sides by \(d\): <strong>\(F = \dfrac{W}{d}\)</strong>"
        hint = "W = Fd is linear in F — divide by d."
        ans = _subj_algebraic_answer(_subj_formula('f', _subj_frac('w', 'd')))
    else:
        q = _q_make("d", r"W = Fd")
        s = r"Divide both sides by \(F\): <strong>\(d = \dfrac{W}{F}\)</strong>"
        hint = "Divide both sides by F to isolate d."
        ans = _subj_algebraic_answer(_subj_formula('d', _subj_frac('w', 'f')))
    return q, s, hint, 2, ans


@verifies('alg', task='rearrange')
def _cts_f_subtracted_subject():
    """Foundational (Phase 3 batch C1): the subject is being subtracted, y = a - bx (the sign is the trap)."""
    a = random.randint(4, 20)
    b = random.choice([1, 1, 2, 3, 4, 5])
    letter = random.choice(['x', 't', 'p'])
    term = letter if b == 1 else f'{b}{letter}'
    q = _q_make(letter, rf"y = {a} - {term}")
    if b == 1:
        s = (rf"Add \({letter}\) to both sides: \(y + {letter} = {a}\)<br>"
             rf"Subtract \(y\): <strong>\({letter} = {a} - y\)</strong>")
        ans = _subj_algebraic_answer(_subj_formula(letter, f'{a}-y'))
    else:
        s = (rf"Add \({term}\) to both sides: \(y + {term} = {a}\)<br>"
             rf"Subtract \(y\): \({term} = {a} - y\)<br>"
             rf"Divide by \({b}\): <strong>\({letter} = \dfrac{{{a} - y}}{{{b}}}\)</strong>")
        ans = _subj_algebraic_answer(_subj_formula(letter, _subj_frac(f'{a}-y', b)))
    hint = f"The {letter} term is being taken away. Add it to both sides first so it becomes positive."
    return q, s, hint, 2, ans


@verifies('alg', task='first_step')
def _cts_f_first_step():
    m = random.randint(2, 7)
    c = random.randint(1, 12)
    q = (
        rf"To make \(x\) the subject of \(y = {m}x + {c}\), "
        rf"what should you do <strong>first</strong>?"
    )
    correct = rf"Subtract \({c}\) from both sides"
    wrong = [
        rf"Divide both sides by \({m}\)",
        rf"Add \({c}\) to both sides",
        rf"Square both sides",
    ]
    texts = wrong + [correct]
    random.shuffle(texts)
    letters = "ABCD"
    correct_letter = letters[texts.index(correct)]
    opts = [f"{letters[i]}  {texts[i]}" for i in range(4)]
    s = (
        rf"Undo \(+{c}\) first (reverse order): subtract \({c}\) from both sides.<br>"
        rf"Answer: <strong>{correct_letter}</strong>"
    )
    return q, s, "Undo operations in reverse order: +c before ×m.", 2, opts, correct_letter


# ══════════════════════════════════════════════════════════════════════════════
# INTERMEDIATE (5)
# ══════════════════════════════════════════════════════════════════════════════

@verifies('alg', task='rearrange')
def _cts_i_vuat():
    a = random.randint(2, 8)
    q = _q_make("t", rf"v = u + {a}t")
    s = (
        rf"\(v - u = {a}t\)<br>"
        rf"<strong>\(t = \dfrac{{v - u}}{{{a}}}\)</strong>"
    )
    return q, s, "Isolate the term in t, then divide.", 3, _subj_algebraic_answer(
        _subj_formula('t', _subj_frac('v-u', a))
    )


@verifies('alg', task='rearrange')
def _cts_i_sqrt_area():
    q = _q_make("r", r"A = \pi r^2")
    s = (
        r"Divide by \(\pi\): \(A/\pi = r^2\)<br>"
        r"Square root both sides: <strong>\(r = \sqrt{\dfrac{A}{\pi}}\)</strong>"
    )
    return q, s, "Undo squaring with a square root.", 3, _subj_algebraic_answer(
        _subj_formula('r', _subj_sqrt('a/π'))
    )


@verifies('alg', task='rearrange')
def _cts_i_half_at_squared():
    a = random.randint(2, 6)
    q = _q_make("t", rf"s = {_half_coeff_tex(a)}t^2")
    if a % 2 == 0:
        k = a // 2
        inner = _frac("s", k)
        s = (
            (rf"Divide by \({k}\): \({inner} = t^2\)<br>" if k != 1 else rf"\({inner} = t^2\)<br>")
            + rf"<strong>\(t = {_sqrt_tex(inner)}\)</strong>"
        )
        inner = _subj_frac('s', k)
    else:
        inner = _frac("2s", a)
        s = (
            rf"Multiply by \(2\): \(2s = {a}t^2\)<br>"
            rf"Divide by \({a}\): \({inner} = t^2\)<br>"
            rf"<strong>\(t = {_sqrt_tex(inner)}\)</strong>"
        )
        inner = _subj_frac('2s', a)
    return q, s, "Clear the fraction, isolate t², then take the square root.", 4, _subj_algebraic_answer(
        _subj_formula('t', _subj_sqrt(inner))
    )


@verifies('alg', task='rearrange')
def _cts_i_linear_fraction():
    a = random.randint(2, 5)
    b = random.randint(1, 9)
    c = random.randint(2, 6)
    q = _q_make("x", rf"y = \dfrac{{{a}x + {b}}}{{{c}}}")
    s = (
        rf"Multiply by \({c}\): \({c}y = {a}x + {b}\)<br>"
        rf"Subtract \({b}\): \({c}y - {b} = {a}x\)<br>"
        rf"<strong>\(x = \dfrac{{{c}y - {b}}}{{{a}}}\)</strong>"
    )
    return q, s, "Remove the fraction first (multiply by the denominator).", 3, _subj_algebraic_answer(
        _subj_formula('x', _subj_frac(f'{c}*y-{b}', a))
    )


@verifies('alg', task='rearrange')
def _cts_i_distance_speed():
    k = random.randint(3, 9)
    q = _q_make("t", rf"D = {k}t")
    s = rf"<strong>\(t = \dfrac{{D}}{{{k}}}\)</strong>"
    return q, s, "Same as solving D = kt for t.", 2, _subj_algebraic_answer(
        _subj_formula('t', _subj_frac('d', k))
    )


@verifies('alg', task='rearrange')
def _cts_i_F_ma():
    a = random.randint(2, 9)
    if random.choice([True, False]):
        q = _q_make("m", rf"F = {a}m")
        s = rf"Divide both sides by \({a}\): <strong>\(m = \dfrac{{F}}{{{a}}}\)</strong>"
        hint = "F = ma with a numerical coefficient — divide by a."
        ans = _subj_algebraic_answer(_subj_formula('m', _subj_frac('f', a)))
    else:
        q = _q_make("a", r"F = ma")
        s = rf"Divide both sides by \(m\): <strong>\(a = \dfrac{{F}}{{m}}\)</strong>"
        hint = "Divide by m to make a the subject."
        ans = _subj_algebraic_answer(_subj_formula('a', _subj_frac('f', 'm')))
    return q, s, hint, 3, ans


@verifies('alg', task='rearrange')
def _cts_i_circumference():
    q = _q_make("r", r"C = 2\pi r")
    s = r"Divide both sides by \(2\pi\): <strong>\(r = \dfrac{C}{2\pi}\)</strong>"
    return q, s, "Undo multiplication by 2π.", 3, _subj_algebraic_answer(
        _subj_formula('r', _subj_frac('c', '2π'))
    )


@verifies('alg', task='rearrange')
def _cts_i_triangle_area():
    q = _q_make("h", r"A = \dfrac{1}{2}bh")
    s = (
        r"Multiply by 2: \(2A = bh\)<br>"
        r"Divide by \(b\): <strong>\(h = \dfrac{2A}{b}\)</strong>"
    )
    return q, s, "Clear the ½ first, then divide by b.", 3, _subj_algebraic_answer(
        _subj_formula('h', _subj_frac('2a', 'b'))
    )


@verifies('alg', task='rearrange')
def _cts_i_y_ax_squared():
    a = random.randint(2, 7)
    inner = _frac("y", a)
    q = _q_make("x", rf"y = {a}x^2")
    s = (
        rf"Divide by \({a}\): \(y/{a} = x^2\)<br>"
        rf"<strong>\(x = {_sqrt_tex(inner)}\)</strong>"
    )
    return q, s, "Divide by the coefficient, then square root.", 3, _subj_algebraic_answer(
        _subj_formula('x', _subj_sqrt(_subj_frac('y', a)))
    )


@verifies('alg', task='rearrange')
def _cts_i_suvat_make_u():
    a = random.randint(2, 5)
    half = _half_coeff_tex(a)
    q = _q_make("u", rf"s = ut + {half}t^2")
    s = (
        rf"Subtract \({half}t^2\): \(s - {half}t^2 = ut\)<br>"
        rf"Divide by \(t\): <strong>\(u = \dfrac{{s - {half}t^2}}{{t}}\)</strong>"
    )
    return q, s, "Remove the t² term, then divide by t.", 4, _subj_algebraic_answer(
        _subj_formula('u', _subj_frac(f's-{a}*t^2/2', 't'))
    )


# ══════════════════════════════════════════════════════════════════════════════
# DIFFICULT (9)
# ══════════════════════════════════════════════════════════════════════════════

@verifies('alg', task='rearrange')
def _cts_d_kinetic():
    if random.choice([True, False]):
        q = _q_make("v", r"E = \dfrac{1}{2}mv^2")
        s = (
            r"Multiply by 2: \(2E = mv^2\)<br>"
            r"Divide by \(m\): \(\dfrac{2E}{m} = v^2\)<br>"
            r"<strong>\(v = \sqrt{\dfrac{2E}{m}}\)</strong>"
        )
        hint = "Clear the fraction and the square, then square root."
        ans = _subj_algebraic_answer(_subj_formula('v', _subj_sqrt(_subj_frac('2e', 'm'))))
    else:
        q = _q_make("m", r"E = \dfrac{1}{2}mv^2")
        s = (
            r"Multiply by 2: \(2E = mv^2\)<br>"
            r"<strong>\(m = \dfrac{2E}{v^2}\)</strong>"
        )
        hint = "Multiply by 2, then divide by v²."
        ans = _subj_algebraic_answer(_subj_formula('m', _subj_frac('2e', 'v^2')))
    return q, s, hint, 4, ans


@verifies('alg', task='rearrange')
def _cts_d_v_squared_u():
    a = random.randint(2, 6)
    inner = f"v^2 - {a}s"
    q = _q_make("u", rf"v^2 = u^2 + {a}s")
    s = (
        rf"Subtract \({a}s\): \(v^2 - {a}s = u^2\)<br>"
        rf"<strong>\(u = {_sqrt_tex(inner)}\)</strong>"
    )
    return q, s, "Isolate u², then take the square root.", 4, _subj_algebraic_answer(
        _subj_formula('u', _subj_sqrt(f'v^2-{a}s'))
    )


@verifies('alg', task='rearrange')
def _cts_d_density():
    q = _q_make("V", r"\rho = \dfrac{m}{V}")
    s = (
        r"Multiply by \(V\): \(\rho V = m\)<br>"
        r"Divide by \(\rho\): <strong>\(V = \dfrac{m}{\rho}\)</strong>"
    )
    return q, s, "Multiply by the denominator, then divide by ρ.", 4, _subj_algebraic_answer(
        _subj_formula('v', _subj_frac('m', 'ρ'))
    )


@verifies('alg', task='rearrange')
def _cts_d_inverse_proportion():
    k = random.randint(3, 18)
    q = _q_make("x", rf"y = \dfrac{{{k}}}{{x}}")
    s = (
        rf"Multiply by \(x\): \(xy = {k}\)<br>"
        rf"Divide by \(y\): <strong>\(x = {_frac(k, 'y')}\)</strong>"
    )
    return q, s, "Clear the fraction: multiply by x.", 4, _subj_algebraic_answer(
        _subj_formula('x', _subj_frac(k, 'y'))
    )


@verifies('alg', task='rearrange')
def _cts_d_P_VI():
    if random.choice([True, False]):
        q = _q_make("I", r"P = VI")
        s = r"Divide both sides by \(V\): <strong>\(I = \dfrac{P}{V}\)</strong>"
        hint = "P = VI — divide by V to isolate I."
        ans = _subj_algebraic_answer(_subj_formula('i', _subj_frac('p', 'v')))
    else:
        q = _q_make("V", r"P = VI")
        s = r"Divide both sides by \(I\): <strong>\(V = \dfrac{P}{I}\)</strong>"
        hint = "Divide by I to make V the subject."
        ans = _subj_algebraic_answer(_subj_formula('v', _subj_frac('p', 'i')))
    return q, s, hint, 3, ans


@verifies('alg', task='rearrange')
def _cts_d_V_lwh():
    q = _q_make("h", r"V = lwh")
    s = (
        r"Divide both sides by \(lw\): <strong>\(h = \dfrac{V}{lw}\)</strong>"
    )
    return q, s, "Divide by the product of the other two dimensions.", 3, _subj_algebraic_answer(
        _subj_formula('h', _subj_frac('v', 'l*w'))
    )


@verifies('alg', task='rearrange')
def _cts_d_y_ax2_plus_c():
    a = random.randint(2, 5)
    c = random.randint(1, 12)
    inner = _frac(f"y - {c}", a)
    q = _q_make("x", rf"y = {a}x^2 + {c}")
    s = (
        rf"Subtract \({c}\): \(y - {c} = {a}x^2\)<br>"
        rf"Divide by \({a}\): \(x^2 = {inner}\)<br>"
        rf"<strong>\(x = {_sqrt_tex(inner)}\)</strong>"
    )
    return q, s, "Undo +c, divide by a, then square root.", 4, _subj_algebraic_answer(
        _subj_formula('x', _subj_sqrt(_subj_frac(f'y-{c}', a)))
    )


@verifies('alg', task='rearrange')
def _cts_d_suvat_u_zero():
    a = random.randint(2, 5)
    q = _q_make("t", rf"s = {_half_coeff_tex(a)}t^2")
    if a % 2 == 0:
        k = a // 2
        inner = _frac("s", k)
        s = (
            (rf"Divide by \({k}\): \(t^2 = {inner}\)<br>" if k != 1 else rf"\(t^2 = {inner}\)<br>")
            + rf"<strong>\(t = {_sqrt_tex(inner)}\)</strong>"
        )
        inner = _subj_frac('s', k)
    else:
        inner = _frac("2s", a)
        s = (
            rf"Multiply by 2: \(2s = {a}t^2\)<br>"
            rf"Divide by \({a}\): \(t^2 = {inner}\)<br>"
            rf"<strong>\(t = {_sqrt_tex(inner)}\)</strong>"
        )
        inner = _subj_frac('2s', a)
    return q, s, "When u = 0, suvat reduces to s = ½at².", 4, _subj_algebraic_answer(
        _subj_formula('t', _subj_sqrt(inner))
    )


@verifies('alg', task='rearrange')
def _cts_d_subject_on_both_sides():
    a = random.randint(2, 4)
    b = random.randint(1, 8)
    c = random.randint(1, 5)
    while c == a:          # equal coefficients would cancel the x terms (division by zero)
        c = random.randint(1, 5)
    d = random.randint(3, 12)
    while d == b:          # x = 0 would be keyed as 0/-1, a form the checker reads loosely
        d = random.randint(3, 12)
    q = _q_make("x", rf"{a}x + {b} = {coef(c, 'x')} + {d}")
    coeff = a - c
    const = d - b
    n_x, d_x = _lowest_terms(const, coeff)
    s = (
        rf"Subtract \({coef(c, 'x')}\) and \({b}\): \({coef(coeff, 'x')} = {const}\)<br>"
        rf"<strong>\(x = {_frac(n_x, d_x)}\)</strong>"
    )
    return q, s, "Collect x terms on one side, numbers on the other.", 4, _subj_algebraic_answer(
        _subj_formula('x', _subj_frac(n_x, d_x))
    )


@verifies('alg', task='rearrange')
def _cts_d_rational_x():
    p = random.randint(1, 5)
    q_val = random.randint(2, 6)
    k = random.randint(2, 5)
    q = _q_make("x", rf"\dfrac{{x + {p}}}{{x - {q_val}}} = {k}")
    s = (
        rf"Multiply by \(x - {q_val}\): \(x + {p} = {k}(x - {q_val})\)<br>"
        rf"Expand: \(x + {p} = {k}x - {k * q_val}\)<br>"
        rf"Collect \(x\): \(x - {k}x = -{k * q_val} - {p}\)<br>"
        rf"<strong>\(x = {_frac(*_lowest_terms(-k * q_val - p, 1 - k))}\)</strong>"
    )
    num, den = _lowest_terms(-k * q_val - p, 1 - k)
    return q, s, "Multiply by the denominator, then collect like terms.", 5, _subj_algebraic_answer(
        _subj_formula('x', _subj_frac(num, den))
    )


# ══════════════════════════════════════════════════════════════════════════════
# MCQ (12 — randomised)
# ══════════════════════════════════════════════════════════════════════════════

@verifies('alg', task='rearrange')
def _cts_mcq_y_mx_c():
    m = random.randint(2, 8)
    c = random.randint(1, 14)
    correct = rf"\(x = \dfrac{{y - {c}}}{{{m}}}\)"
    wrong = [
        rf"\(x = \dfrac{{y + {c}}}{{{m}}}\)",
        rf"\(x = {m}(y - {c})\)",
        rf"\(x = \dfrac{{{m}y - {c}}}{{{m}}}\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = rf"Make \(x\) the subject of \(y = {m}x + {c}\)."
    sol = rf"<strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Subtract c, then divide by m.", 2, opts, correct_letter


@verifies('alg', task='rearrange')
def _cts_mcq_vuat():
    a = random.randint(2, 9)
    correct = rf"\(t = \dfrac{{v - u}}{{{a}}}\)"
    wrong = [
        rf"\(t = \dfrac{{v + u}}{{{a}}}\)",
        rf"\(t = {a}(v - u)\)",
        rf"\(t = \dfrac{{u - v}}{{{a}}}\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = rf"Make \(t\) the subject of \(v = u + {a}t\)."
    sol = rf"<strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Subtract u, then divide by a.", 2, opts, correct_letter


@verifies('alg', task='rearrange')
def _cts_mcq_sqrt_r():
    correct = r"\(r = \sqrt{\dfrac{A}{\pi}}\)"
    wrong = [
        r"\(r = \dfrac{A}{\pi}\)",
        r"\(r = \sqrt{A\pi}\)",
        r"\(r = \dfrac{\sqrt{A}}{\pi}\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = r"Make \(r\) the subject of \(A = \pi r^2\)."
    sol = rf"<strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Divide by π, then square root.", 2, opts, correct_letter


@verifies('alg', task='rearrange')
def _cts_mcq_kinetic():
    if random.choice([True, False]):
        correct = r"\(v = \sqrt{\dfrac{2E}{m}}\)"
        wrong = [
            r"\(v = \dfrac{2E}{m}\)",
            r"\(v = \sqrt{\dfrac{E}{2m}}\)",
            r"\(v = \dfrac{\sqrt{2E}}{m}\)",
        ]
        q = r"Make \(v\) the subject of \(E = \dfrac{1}{2}mv^2\)."
        hint = "Multiply by 2, divide by m, then square root."
    else:
        correct = r"\(m = \dfrac{2E}{v^2}\)"
        wrong = [
            r"\(m = \dfrac{E}{2v^2}\)",
            r"\(m = \dfrac{2E}{v}\)",
            r"\(m = \dfrac{E}{v^2}\)",
        ]
        q = r"Make \(m\) the subject of \(E = \dfrac{1}{2}mv^2\)."
        hint = "Multiply by 2, then divide by v²."
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    sol = rf"<strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, hint, 3, opts, correct_letter


@verifies('alg', task='rearrange')
def _cts_mcq_triangle_h():
    correct = r"\(h = \dfrac{2A}{b}\)"
    wrong = [
        r"\(h = \dfrac{A}{2b}\)",
        r"\(h = \dfrac{A}{b}\)",
        r"\(h = 2Ab\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = r"Make \(h\) the subject of \(A = \dfrac{1}{2}bh\)."
    sol = rf"<strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Multiply by 2, then divide by b.", 2, opts, correct_letter


@verifies('alg', task='rearrange')
def _cts_mcq_circumference():
    correct = r"\(r = \dfrac{C}{2\pi}\)"
    wrong = [
        r"\(r = \dfrac{C}{\pi}\)",
        r"\(r = \dfrac{2C}{\pi}\)",
        r"\(r = C - 2\pi\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = r"Make \(r\) the subject of \(C = 2\pi r\)."
    sol = rf"<strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Divide both sides by 2π.", 2, opts, correct_letter


@verifies('alg', task='rearrange')
def _cts_mcq_inverse():
    k = random.randint(4, 15)
    correct = rf"\(x = {_frac(k, 'y')}\)"
    wrong = [
        rf"\(x = {_frac('y', k)}\)",
        rf"\(x = {k}y\)",
        rf"\(x = y - {k}\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = rf"Make \(x\) the subject of \(y = \dfrac{{{k}}}{{x}}\)."
    sol = rf"<strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Multiply by x, then divide by y.", 2, opts, correct_letter


@verifies('alg', task='rearrange')
def _cts_mcq_density():
    correct = r"\(V = \dfrac{m}{\rho}\)"
    wrong = [
        r"\(V = m\rho\)",
        r"\(V = \dfrac{\rho}{m}\)",
        r"\(V = m - \rho\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = r"Make \(V\) the subject of \(\rho = \dfrac{m}{V}\)."
    sol = rf"<strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Multiply by V, then divide by ρ.", 3, opts, correct_letter


@verifies('alg', task='rearrange')
def _cts_mcq_two_step():
    a = random.randint(2, 6)
    b = random.randint(2, 6)
    correct = rf"\(x = \dfrac{{y + {b}}}{{{a}}}\)"
    wrong = [
        rf"\(x = \dfrac{{y - {b}}}{{{a}}}\)",
        rf"\(x = {a}y + {b}\)",
        rf"\(x = \dfrac{{y}}{{{a}}} + {b}\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = rf"Make \(x\) the subject of \(y = {a}x - {b}\)."
    sol = rf"Add {b}, then divide by {a}: <strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Add the constant, then divide by the coefficient.", 2, opts, correct_letter


@verifies('alg', task='rearrange')
def _cts_mcq_pythagoras():
    correct = r"\(a = \sqrt{c^2 - b^2}\)"
    wrong = [
        r"\(a = c^2 - b^2\)",
        r"\(a = \sqrt{c^2 + b^2}\)",
        r"\(a = c - b\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = r"Make \(a\) the subject of \(c^2 = a^2 + b^2\)."
    sol = rf"Subtract \(b^2\), then square root: <strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Isolate a², then take the square root.", 3, opts, correct_letter


@verifies('alg', task='rearrange')
def _cts_mcq_speed():
    correct = r"\(t = \dfrac{d}{v}\)"
    wrong = [
        r"\(t = dv\)",
        r"\(t = \dfrac{v}{d}\)",
        r"\(t = d - v\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = r"Make \(t\) the subject of \(v = \dfrac{d}{t}\)."
    sol = rf"Multiply by t, then divide by v: <strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Multiply both sides by t first.", 2, opts, correct_letter


@verifies('alg', task='rearrange')
def _cts_mcq_force():
    correct = r"\(a = \dfrac{F}{m}\)"
    wrong = [
        r"\(a = Fm\)",
        r"\(a = \dfrac{m}{F}\)",
        r"\(a = F - m\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = r"Make \(a\) the subject of \(F = ma\)."
    sol = rf"Divide both sides by m: <strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Divide both sides by the other factor.", 2, opts, correct_letter


# Phase 4 of docs/GCSE_MATHS_VARIETY.md: five more kinds (two first steps, a bracket, the subject on both sides).

def _cts_options(correct, wrong):
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    return [f"{letters[i]}  {forms[i]}" for i in range(4)], correct_letter


@verifies('alg', task='rearrange')
def _cts_mcq_perimeter():
    """P = 2l + 2w, make w the subject (F)."""
    correct = r"\(w = \dfrac{P - 2l}{2}\)"
    wrong = [r"\(w = \dfrac{P - l}{2}\)", r"\(w = \dfrac{P}{2} - 2l\)", r"\(w = \dfrac{P + 2l}{2}\)"]
    opts, letter = _cts_options(correct, wrong)
    q = r"The perimeter of a rectangle is \(P = 2l + 2w\). Make \(w\) the subject."
    sol = rf"Take away \(2l\): \(2w = P - 2l\). Divide by 2: <strong>{correct}</strong>. Answer: <strong>{letter}</strong>"
    return q, sol, "Undo the + 2l first, then undo the × 2.", 2, opts, letter


@verifies('alg', task='rearrange')
def _cts_mcq_over_number():
    """y = (x + a)/b, make x the subject (F)."""
    a, b = random.randint(2, 9), random.randint(2, 6)
    correct = rf"\(x = {b}y - {a}\)"
    wrong = [rf"\(x = {b}(y - {a})\)", rf"\(x = \dfrac{{y}}{{{b}}} - {a}\)", rf"\(x = {b}y + {a}\)"]
    opts, letter = _cts_options(correct, wrong)
    q = rf"Make \(x\) the subject of \(y = \dfrac{{x + {a}}}{{{b}}}\)."
    sol = rf"Multiply by {b}: \({b}y = x + {a}\). Take away {a}: <strong>{correct}</strong>. Answer: <strong>{letter}</strong>"
    return q, sol, "Clear the fraction first by multiplying both sides.", 2, opts, letter


@verifies('alg', task='rearrange')
def _cts_mcq_bracket():
    """y = a(x − b), make x the subject (I)."""
    a, b = random.randint(2, 6), random.randint(2, 9)
    correct = rf"\(x = \dfrac{{y}}{{{a}}} + {b}\)"
    wrong = [rf"\(x = \dfrac{{y}}{{{a}}} - {b}\)", rf"\(x = \dfrac{{y - {b}}}{{{a}}}\)", rf"\(x = {a}y + {b}\)"]
    opts, letter = _cts_options(correct, wrong)
    q = rf"Make \(x\) the subject of \(y = {a}(x - {b})\)."
    sol = rf"Divide by {a}: \(\dfrac{{y}}{{{a}}} = x - {b}\). Add {b}: <strong>{correct}</strong>. Answer: <strong>{letter}</strong>"
    return q, sol, "Undo the bracket's multiplier first, then the subtraction inside it.", 2, opts, letter


@verifies('alg', task='rearrange')
def _cts_mcq_both_sides():
    """a x + y = b x + c with x on both sides (D)."""
    b = random.randint(1, 4)
    a = b + random.randint(2, 5)
    c = random.randint(2, 12)
    d = a - b
    bx = 'x' if b == 1 else f'{b}x'
    correct = rf"\(x = \dfrac{{{c} - y}}{{{d}}}\)"
    wrong = [rf"\(x = \dfrac{{{c} + y}}{{{d}}}\)", rf"\(x = \dfrac{{y - {c}}}{{{d}}}\)", rf"\(x = \dfrac{{{c} - y}}{{{a + b}}}\)"]
    opts, letter = _cts_options(correct, wrong)
    q = rf"Make \(x\) the subject of \({a}x + y = {bx} + {c}\)."
    sol = (rf"Collect the \(x\) terms on one side: \({a}x - {bx} = {c} - y\), so \({d}x = {c} - y\). "
           rf"Divide by {d}: <strong>{correct}</strong>. Answer: <strong>{letter}</strong>")
    return q, sol, "Get every x term on one side and everything else on the other.", 3, opts, letter


@verifies('alg', task='rearrange')
def _cts_mcq_fraction_both():
    """y = (x + a)/(x − b): the subject appears twice (D)."""
    a, b = random.randint(1, 7), random.randint(1, 6)
    correct = rf"\(x = \dfrac{{{a} + {b}y}}{{y - 1}}\)"
    wrong = [rf"\(x = \dfrac{{{a} - {b}y}}{{y - 1}}\)", rf"\(x = \dfrac{{{a} + {b}y}}{{y + 1}}\)", rf"\(x = \dfrac{{{a} + {b}}}{{y - 1}}\)"]
    opts, letter = _cts_options(correct, wrong)
    q = rf"Make \(x\) the subject of \(y = \dfrac{{x + {a}}}{{x - {b}}}\)."
    sol = (rf"Multiply by \(x - {b}\): \(xy - {b}y = x + {a}\). Collect the \(x\) terms: \(xy - x = {a} + {b}y\), so "
           rf"\(x(y - 1) = {a} + {b}y\). Divide by \(y - 1\): <strong>{correct}</strong>. Answer: <strong>{letter}</strong>")
    return q, sol, "Multiply out the fraction, collect the x terms, then factorise x out.", 4, opts, letter


_CTS_MCQ_POOL = [
    _cts_mcq_y_mx_c,
    _cts_mcq_vuat,
    _cts_mcq_sqrt_r,
    _cts_mcq_kinetic,
    _cts_mcq_triangle_h,
    _cts_mcq_circumference,
    _cts_mcq_inverse,
    _cts_mcq_density,
    _cts_mcq_two_step,
    _cts_mcq_pythagoras,
    _cts_mcq_speed,
    _cts_mcq_force,
    _cts_mcq_perimeter,            # Phase 4 of docs/GCSE_MATHS_VARIETY.md
    _cts_mcq_over_number,
    _cts_mcq_bracket,
    _cts_mcq_both_sides,
    _cts_mcq_fraction_both,
]

# Phase 2 (2026-10-27): each band has its own list of the 12 generators (slot i is list[i % len]); before, every band
# served the first four.  One step (F = a = F/m) and two steps (y = mx + c) are Foundation; a subject that sits in a
# denominator (v = d/t, rho = m/V, y = k/x) or under a root (A = pi r^2) is the middle band and the top; squares,
# a half and a root together (E = 1/2 m v^2, c^2 = a^2 + b^2) are the top band.  All twelve are reachable.
_CTS_MCQ_BANDS = {
    "foundational": [_cts_mcq_force, _cts_mcq_two_step, _cts_mcq_y_mx_c, _cts_mcq_triangle_h,
                     _cts_mcq_circumference, _cts_mcq_vuat, _cts_mcq_perimeter, _cts_mcq_over_number],
    "intermediate": [_cts_mcq_vuat, _cts_mcq_triangle_h, _cts_mcq_circumference, _cts_mcq_speed,
                     _cts_mcq_density, _cts_mcq_inverse, _cts_mcq_sqrt_r, _cts_mcq_bracket],
    "difficult": [_cts_mcq_kinetic, _cts_mcq_pythagoras, _cts_mcq_sqrt_r, _cts_mcq_inverse,
                  _cts_mcq_density, _cts_mcq_speed, _cts_mcq_both_sides, _cts_mcq_fraction_both],
}


def _cts_mcq_dispatch():
    return random.choice(_CTS_MCQ_POOL)()


# ══════════════════════════════════════════════════════════════════════════════
# VARIANTS & ENTRY
# ══════════════════════════════════════════════════════════════════════════════

_FOUNDATIONAL = [
    _cts_f_one_step_add,
    _cts_f_one_step_divide,
    _cts_f_two_step_y_mx_c,
    _cts_f_perimeter,
    _cts_f_first_step,
    _cts_f_ax_plus_by,
    _cts_f_speed_time,
    _cts_f_work_formula,
    _cts_f_subtracted_subject,        # Phase 3 batch C1
]

_INTERMEDIATE = [
    _cts_i_vuat,
    _cts_i_sqrt_area,
    _cts_i_half_at_squared,
    _cts_i_linear_fraction,
    _cts_i_distance_speed,
    _cts_i_F_ma,
    _cts_i_circumference,
    _cts_i_triangle_area,
    _cts_i_y_ax_squared,
    _cts_i_suvat_make_u,
]

_DIFFICULT = [
    _cts_d_kinetic,
    _cts_d_suvat_u_zero,
    _cts_d_subject_on_both_sides,
    _cts_d_rational_x,
    _cts_d_v_squared_u,
    _cts_d_density,
    _cts_d_inverse_proportion,
    _cts_d_P_VI,
    _cts_d_V_lwh,
    _cts_d_y_ax2_plus_c,
]

_POOLS = {
    "foundational": _FOUNDATIONAL,
    "intermediate": _INTERMEDIATE,
    "difficult": _DIFFICULT,
}


def gcse_changing_the_subject_variants(difficulty, mode="practice"):
    if mode == "mcq":
        return mcq_variants_from_pool(
            _CTS_MCQ_BANDS.get(difficulty, _CTS_MCQ_POOL), "changing_the_subject", difficulty
        )

    pool = _POOLS.get(difficulty)
    if not pool:
        combined = _FOUNDATIONAL + _INTERMEDIATE + _DIFFICULT
        return select_tier_variants(combined, 5)
    return select_tier_variants(pool, 5)


def gcse_changing_the_subject(difficulty, mode, variant_name=None):
    if mode == "mcq":
        variants = gcse_changing_the_subject_variants(difficulty, "mcq")
        q, s, hint, marks, opts, ans = run_mcq_variant(variants, variant_name)
        return make_problem(
            q, s, hint, difficulty, marks,
            "gcse", "maths", "changing_the_subject",
            options=opts, correct_answer=ans,
        )

    variants = gcse_changing_the_subject_variants(difficulty, mode)
    variant = pick_named_variant(variants, variant_name)

    return _subj_problem_from_output(variant(), difficulty)
