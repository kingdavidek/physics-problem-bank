"""
GCSE Maths – Quadratic Simultaneous Equations
5 foundational · 5 intermediate · 5 difficult · 4 MCQ (randomised each time)

Typical pair: y = x² (parabola) and y = ax + b (straight line).
Graded practice variants return (question, solution, hint, marks, raw).
Conceptual practice variants return MCQ 6-tuples (options + correct letter).
"""
import random
from generators.shared.answer_checkers import linear_format_hint
from generators.shared.utils import make_problem, quadratic_roots_format_hint, quadratic_roots_ui_labels, coef
from generators.gcse import maths_mcq_growth as _G
from generators.shared.verify_hook import verifies
from generators.shared.variant_utils import (
    select_tier_variants,
    mcq_variants_from_pool,
    run_mcq_variant,
    pick_named_variant,
)


def _fmt_b(b):
    if b > 0:
        return f"+ {b}"
    if b < 0:
        return f"- {abs(b)}"
    return ""


def _fmt_ax(a):
    """Format a coefficient times x (e.g. x, -x, 3x, -10x)."""
    if a == 1:
        return "x"
    if a == -1:
        return "-x"
    return f"{a}x"


def _fmt_signed_x(coeff):
    """Polynomial x-term with leading sign (e.g. '+ 3x', '- x')."""
    if coeff == 0:
        return ""
    if coeff == 1:
        return "+ x"
    if coeff == -1:
        return "- x"
    if coeff > 0:
        return f"+ {coeff}x"
    return f"- {abs(coeff)}x"


def _fmt_rearranged_quad(a, b):
    """Format x² = ax + b as a tidy =0 quadratic (no double minuses)."""
    parts = ["x^2"]
    x_part = _fmt_signed_x(-a)
    c_part = _fmt_b(-b)
    if x_part:
        parts.append(x_part)
    if c_part:
        parts.append(c_part)
    return " ".join(parts) + " = 0"


def _fmt_linear(a, b):
    if a == 1:
        return rf"\(y = x {_fmt_b(b)}\)"
    if a == -1:
        return rf"\(y = -x {_fmt_b(b)}\)"
    return rf"\(y = {a}x {_fmt_b(b)}\)"


def _factor_pair(r1, r2):
    f1 = f"(x - {r1})" if r1 > 0 else (f"(x + {abs(r1)})" if r1 < 0 else "(x)")
    f2 = f"(x - {r2})" if r2 > 0 else (f"(x + {abs(r2)})" if r2 < 0 else "(x)")
    return f1, f2


def _qsim_raw(value):
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if value == int(value):
            return str(int(value))
        return f"{value:g}"
    return str(value)


def _qsim_quadratic_roots_answer(*roots):
    return {'type': 'quadratic_roots', 'roots': tuple(_qsim_raw(r) for r in roots)}


def _qsim_linear_answer(value, var='y'):
    return {'type': 'linear', 'value': _qsim_raw(value), 'var': str(var).strip().lower()}


def _qsim_fields_answer(values, labels):
    return {
        'type': 'number_fields',
        'values': tuple(_qsim_raw(v) for v in values),
        'labels': tuple(labels),
    }


def _qsim_linear_raw(raw):
    var = raw.get('var') or 'x'
    val = raw.get('value')
    if var == 'x':
        return str(val)
    return f'{var}={val}'


def _qsim_solution_fields(r1, y1, r2, y2):
    return _qsim_fields_answer(
        [r1, y1, r2, y2],
        ['x (1st solution)', 'y (1st solution)', 'x (2nd solution)', 'y (2nd solution)'],
    )


def _qsim_problem_from_output(out, difficulty):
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
            if raw_type == 'quadratic_roots':
                roots = raw.get('roots') or ()
                extra = {
                    'correct_answer_raw': ','.join(str(r) for r in roots),
                    'answer_type': 'quadratic_roots',
                    'answer_labels': quadratic_roots_ui_labels(len(roots)),
                    'answer_format_hint': quadratic_roots_format_hint(len(roots)),
                }
            elif raw_type == 'number_fields':
                values = raw.get('values') or ()
                labels = raw.get('labels') or ()
                if values and len(values) == len(labels):
                    extra = {
                        'correct_answer_raw': '|'.join(str(v) for v in values),
                        'answer_type': 'number_fields',
                        'answer_labels': list(labels),
                        'answer_format_hint': (
                            'Enter a number in every field, with the smaller x first'
                            if len(values) == 4 else 'Enter a number in every field'
                        ),
                    }
            elif raw_type == 'linear':
                extra = {
                    'correct_answer_raw': _qsim_linear_raw(raw),
                    'answer_type': 'linear',
                    'answer_format_hint': linear_format_hint(_qsim_linear_raw(raw)),
                }
            else:
                from generators.gcse import maths_variety_b as vb
                extra = vb.problem_extra(raw)
        elif isinstance(raw, (int, float)):
            extra = {
                'correct_answer_raw': _qsim_raw(raw),
                'answer_type': 'number',
                'answer_format_hint': 'Enter a number',
            }
        elif isinstance(raw, str):
            extra = {
                'correct_answer_raw': raw,
                'answer_type': 'number',
                'answer_format_hint': 'Enter a number',
            }
    return make_problem(
        q, s, hint, difficulty, marks,
        'gcse', 'maths', 'quadratic_simultaneous_equations', **extra
    )


def _roots_from_line(r1=None, r2=None, *, require_a_nonzero=True, require_a_not_one=False):
    """Integer roots r1, r2 for y=x² meeting y=ax+b with a=r1+r2, b=-r1*r2."""
    if r1 is None or r2 is None:
        while True:
            r1 = random.randint(-8, 8)
            r2 = random.randint(-8, 8)
            if r1 == r2 or r1 == 0 or r2 == 0:
                continue
            a = r1 + r2
            if require_a_nonzero and a == 0:
                continue
            if require_a_not_one and a == 1:
                continue
            break
    r1, r2 = sorted((r1, r2))      # the answer boxes ask for the smaller x first
    a = r1 + r2
    b = -r1 * r2
    return r1, r2, a, b


def _roots_positive_pair():
    """Two distinct positive integer roots (e.g. time problems)."""
    while True:
        r1 = random.randint(2, 15)
        r2 = random.randint(2, 15)
        if r1 != r2:
            break
    r1, r2 = sorted((r1, r2))
    a = r1 + r2
    b = -r1 * r2
    return r1, r2, a, b


def _roots_with_negative():
    """One negative and one positive root."""
    while True:
        r1 = random.randint(-8, -1)
        r2 = random.randint(1, 8)
        if r1 != r2 and r1 + r2 != 0:      # a = 0 would leave the line as the constant "0x + c"
            break
    a = r1 + r2
    b = -r1 * r2
    return r1, r2, a, b


# ══════════════════════════════════════════════════════════════════════════════
# FOUNDATIONAL (5)
# ══════════════════════════════════════════════════════════════════════════════

@verifies('alg', task='keyed_text', text='a pair (x, y) that satisfies both equations at the same time')
def _qsim_f_what_is_intersection():
    correct = "A pair (x, y) that satisfies both equations at the same time"
    distractors = [
        "The midpoint between the parabola and the line",
        "The gradient where the line meets the parabola",
        "The average of the two y-values at the intersections",
    ]
    texts = [correct] + distractors
    random.shuffle(texts)
    letters = "ABCD"
    correct_letter = letters[texts.index(correct)]
    opts = [f"{letters[i]}  {texts[i]}" for i in range(4)]
    q = (
        r"A parabola \(y = x^2\) and a straight line meet at two points on a graph. "
        r"What does each intersection point represent?"
    )
    s = (
        r"Each point is a <strong>pair (x, y)</strong> that satisfies <strong>both</strong> "
        r"equations at the same time — a solution to the simultaneous equations.<br>"
        rf"Answer: <strong>{correct_letter}</strong>"
    )
    return q, s, "Intersection = simultaneous solution.", 1, opts, correct_letter


_qsim_f_what_is_intersection._fixed_stem = True


@verifies('alg', task='substituted_equation')
def _qsim_f_substitute_step():
    m = random.randint(1, 8)
    c = random.randint(1, 12)
    line = rf"\(y = x + {c}\)" if m == 1 else rf"\(y = {m}x + {c}\)"
    x_term = "x" if m == 1 else f"{m}x"
    correct = rf"\(x^2 - {x_term} - {c} = 0\)"
    wrong = [
        rf"\(x^2 + {x_term} - {c} = 0\)",
        rf"\(x^2 - {x_term} + {c} = 0\)",
        rf"\(2x^2 - {x_term} - {c} = 0\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = (
        rf"Solve:<br>\(y = x^2\)<br>{line}<br><br>"
        rf"After substituting the linear equation into the parabola, which equation in <strong>x</strong> do you get?"
    )
    s = (
        rf"Replace \(y\): \(x^2 = {x_term} + {c}\) → rearrange to "
        rf"<strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    )
    return q, s, "Set x² equal to the expression for y from the line.", 2, opts, correct_letter


@verifies('alg', task='qsim_solve')
def _qsim_f_simple_integer():
    r1, r2, a, b = _roots_from_line()
    y1, y2 = r1 * r1, r2 * r2
    q = rf"Solve:<br>\(y = x^2\)<br>{_fmt_linear(a, b)}"
    f1, f2 = _factor_pair(r1, r2)
    s = (
        rf"Substitute: \(x^2 = {coef(a, 'x')} {_fmt_b(b)}\) → factorise {f1}{f2} = 0<br>"
        rf"\(x = {r1}\) or \(x = {r2}\)<br>"
        rf"<strong>\(({r1}, {y1})\) and \(({r2}, {y2})\)</strong>"
    )
    return q, s, "Substitute, rearrange to zero, factorise, find y from either equation.", 3, _qsim_solution_fields(r1, y1, r2, y2)


@verifies('alg', task='qsim_find_y')
def _qsim_f_find_y_given_x():
    r1, r2, a, b = _roots_from_line()
    x_val = random.choice([r1, r2])
    y_val = x_val * x_val
    q = (
        rf"\(y = x^2\) and {_fmt_linear(a, b)} have a solution with \(x = {x_val}\). "
        rf"What is the corresponding <strong>\(y\)</strong>?"
    )
    s = (
        rf"Substitute \(x = {x_val}\): "
        rf"<strong>\(y = {x_val if x_val >= 0 else f'({x_val})'}^2 = {y_val}\)</strong> (matches the line too)."
    )
    return q, s, "Both equations give the same y when x is a true solution.", 2, _qsim_linear_answer(y_val, 'y')


@verifies('alg', task='substituted_equation')
def _qsim_f_rearrange_only():
    m = random.randint(2, 9)
    c = random.randint(1, 15)
    correct = rf"\(x^2 - {m}x - {c} = 0\)"
    wrong = [
        rf"\(x^2 + {m}x - {c} = 0\)",
        rf"\(x^2 - {m}x + {c} = 0\)",
        rf"\(2x^2 - {m}x - {c} = 0\)",
    ]
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = (
        rf"Solve:<br>\(y = x^2\)<br>\(y = {m}x + {c}\)<br><br>"
        rf"Which is the quadratic equation in <strong>x</strong> after substitution (equal to 0)?"
    )
    s = (
        rf"\(x^2 = {m}x + {c}\) → <strong>{correct}</strong>. "
        rf"Answer: <strong>{correct_letter}</strong>"
    )
    return q, s, "Move all terms to one side before factorising.", 2, opts, correct_letter


# ══════════════════════════════════════════════════════════════════════════════
# INTERMEDIATE (5)
# ══════════════════════════════════════════════════════════════════════════════

@verifies('alg', task='qsim_solve')
def _qsim_i_full_solve():
    r1, r2, a, b = _roots_from_line()
    y1, y2 = r1 * r1, r2 * r2
    q = rf"Solve the simultaneous equations:<br>\(y = x^2\)<br>{_fmt_linear(a, b)}"
    f1, f2 = _factor_pair(r1, r2)
    s = (
        rf"Substitute into \(y = x^2\):<br>"
        rf"\(x^2 = {_fmt_ax(a)} {_fmt_b(b)}\)<br>"
        rf"Rearrange: \({_fmt_rearranged_quad(a, b)}\)<br>"
        rf"Factorise: \({f1}{f2} = 0\)<br>"
        rf"\(x = {r1}\) or \(x = {r2}\)<br>"
        rf"When \(x = {r1}\), \(y = {y1}\). When \(x = {r2}\), \(y = {y2}\)<br>"
        rf"<strong>\(({r1}, {y1})\) and \(({r2}, {y2})\)</strong>"
    )
    return q, s, "Substitute the line into the parabola, factorise, then find both y-values.", 4, _qsim_solution_fields(r1, y1, r2, y2)


@verifies('alg', task='qsim_x_values')
def _qsim_i_find_x_only():
    r1, r2, a, b = _roots_from_line()
    q = (
        rf"Solve:<br>\(y = x^2\)<br>{_fmt_linear(a, b)}<br><br>"
        rf"Find all possible values of <strong>x</strong>."
    )
    s = rf"Factorise after substitution → <strong>\(x = {r1}\) or \(x = {r2}\)</strong>."
    return q, s, "Solve the quadratic in x first; y comes afterwards.", 3, _qsim_quadratic_roots_answer(r1, r2)


@verifies('alg', task='qsim_count')
def _qsim_i_graph_meaning():
    from generators.gcse.graphical_simultaneous_equations import (
        _svg_parabola_line,
        _fmt_line_eq,
    )
    r1, r2, a, b = _roots_from_line()
    svg = _svg_parabola_line(r1, r2, a, b, mark="none")
    q = (
        rf"The graphs of \(y = x^2\) and {_fmt_line_eq(a, b)} are shown below.<br>{svg}<br>"
        r"How many <strong>simultaneous solutions</strong> are there?"
    )
    s = r"Two intersections on the graph → <strong>2 solutions</strong> (two (x, y) pairs)."
    return q, s, "Each intersection is one (x, y) solution pair.", 1, 2


@verifies('alg', task='qsim_solve')
def _qsim_i_steeper_line():
    r1, r2, a, b = _roots_from_line(require_a_not_one=True)
    y1, y2 = r1 * r1, r2 * r2
    q = rf"Solve:<br>\(y = x^2\)<br>{_fmt_linear(a, b)}"
    f1, f2 = _factor_pair(r1, r2)
    s = (
        rf"Substitute, factorise \({f1}{f2} = 0\)<br>"
        rf"<strong>\(({r1}, {y1})\) and \(({r2}, {y2})\)</strong>"
    )
    return q, s, "Same method when the line has gradient ≠ 1.", 4, _qsim_solution_fields(r1, y1, r2, y2)


@verifies('alg', task='point_on_both')
def _qsim_i_check_pair():
    r1, r2, a, b = _roots_from_line()
    correct = random.choice([r1, r2])
    wrong_x = r1 + r2 if r1 + r2 not in (r1, r2, 0) else r2 + 1
    wrong_on_parabola = (wrong_x, wrong_x * wrong_x)
    wrong_on_line = (1, a + b)
    neither = (0, 1)
    correct_coord = f"({correct}, {correct * correct})"
    coords = [correct_coord]
    for pt in (wrong_on_parabola, wrong_on_line, neither, (correct + 2, a * (correct + 2) + b)):
        text = f"({pt[0]}, {pt[1]})"
        # The line point at x = 1 can coincide with the real solution: never repeat it.
        if text not in coords and pt not in ((r1, r1 * r1), (r2, r2 * r2)):
            coords.append(text)
    extra = 3
    while len(coords) < 4:
        text = f"({correct + extra}, {(correct + extra) ** 2})"
        if text not in coords and correct + extra not in (r1, r2):
            coords.append(text)
        extra += 1
    coords = coords[:4]
    random.shuffle(coords)
    letters = "ABCD"
    correct_letter = letters[coords.index(correct_coord)]
    opts = [f"{letters[i]}  {coords[i]}" for i in range(4)]
    q = (
        rf"Which point lies on <strong>both</strong> \(y = x^2\) and {_fmt_linear(a, b)}?"
    )
    s = (
        rf"Check substitution — <strong>{correct_letter}) {correct_coord}</strong> satisfies both.<br>"
        rf"Answer: <strong>{correct_letter}</strong>"
    )
    return q, s, "Substitute x and y into both equations.", 2, opts, correct_letter


# ══════════════════════════════════════════════════════════════════════════════
# DIFFICULT (5)
# ══════════════════════════════════════════════════════════════════════════════

@verifies('alg', task='qsim_solve')
def _qsim_d_non_monic_line():
    r1, r2, a, b = _roots_from_line(require_a_not_one=True)
    y1, y2 = r1 * r1, r2 * r2
    q = rf"Solve:<br>\(y = x^2\)<br>{_fmt_linear(a, b)}"
    f1, f2 = _factor_pair(r1, r2)
    s = (
        rf"\(x^2 = {a}x {_fmt_b(b)}\) → \({f1}{f2} = 0\)<br>"
        rf"<strong>\(({r1}, {y1})\) and \(({r2}, {y2})\)</strong>"
    )
    return q, s, "Works the same when the line has coefficient ≠ 1.", 4, _qsim_solution_fields(r1, y1, r2, y2)


@verifies('alg', task='qsim_solve')
def _qsim_d_exam_multipart():
    r1, r2, a, b = _roots_from_line()
    y1, y2 = r1 * r1, r2 * r2
    f1, f2 = _factor_pair(r1, r2)
    q = (
        rf"Solve:<br>\(y = x^2\) &nbsp; (1)<br>{_fmt_linear(a, b)} &nbsp; (2)<br><br>"
        rf"<strong>(a)</strong> Show that substituting (2) into (1) gives "
        rf"\({_fmt_rearranged_quad(a, b)}\).<br>"
        rf"<strong>(b)</strong> Hence solve the simultaneous equations."
    )
    s = (
        rf"<strong>(a)</strong> \(x^2 = {_fmt_ax(a)} {_fmt_b(b)}\) rearranges to "
        rf"\({_fmt_rearranged_quad(a, b)}\).<br>"
        rf"<strong>(b)</strong> \({f1}{f2} = 0\) → "
        rf"<strong>\(({r1}, {y1})\) and \(({r2}, {y2})\)</strong>"
    )
    return q, s, "Part (a) is method marks for correct substitution and rearrangement.", 5, _qsim_solution_fields(r1, y1, r2, y2)


@verifies('alg', task='qsim_count')
def _qsim_d_discriminant():
    """How many intersections from discriminant of x² - ax - b = 0 (0, 1 or 2)."""
    case = random.choice(["two", "one", "none"])
    if case == "two":
        _, _, a, b = _roots_from_line()
    elif case == "one":
        # Tangent: repeated root r → a = 2r, b = -r², Δ = 0
        r = random.choice([-4, -3, -2, -1, 1, 2, 3, 4, 5])
        a, b = 2 * r, -(r * r)
    else:
        # Misses parabola: Δ = a² + 4b < 0
        a = random.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
        # Need 4b < -a² → b ≤ -⌊a²/4⌋ - 1
        b_max = -(a * a) // 4 - 1
        b = random.randint(b_max - 8, b_max)

    disc = a * a + 4 * b  # x² - ax - b = 0
    n = 2 if disc > 0 else (1 if disc == 0 else 0)
    q = (
        rf"The line {_fmt_linear(a, b)} meets \(y = x^2\). "
        rf"The quadratic \({_fmt_rearranged_quad(a, b)}\) has discriminant \(\Delta = {disc}\). "
        rf"How many real points of intersection are there?"
    )
    if n == 2:
        s = rf"\(\Delta > 0\) → <strong>2</strong> intersection points (two solutions)."
        hint = "Positive discriminant → two distinct real roots for x."
    elif n == 1:
        s = rf"\(\Delta = 0\) → <strong>1</strong> intersection point (the line is a tangent)."
        hint = "Zero discriminant → exactly one repeated root for x."
    else:
        s = rf"\(\Delta < 0\) → <strong>0</strong> intersection points (no real solutions)."
        hint = "Negative discriminant → no real roots for x."
    return q, s, hint, 3, n


@verifies('alg', task='qsim_x_values')
def _qsim_d_word_problem():
    r1, r2, a, b = _roots_positive_pair()
    q = (
        r"A ball is thrown. Its height \(h\) metres after \(t\) seconds is modelled by "
        rf"\(h = t^2\) for part of the flight. A platform edge is at height \(h = {a}t {_fmt_b(b)}\). "
        r"When is the ball level with the platform edge? (Solve for \(t\).)"
    )
    f1, f2 = _factor_pair(r1, r2)
    s = (
        rf"Set \(t^2 = {a}t {_fmt_b(b)}\) → \({f1.replace('x', 't')}{f2.replace('x', 't')} = 0\)<br>"
        rf"<strong>\(t = {r1}\) s or \(t = {r2}\) s</strong>"
    )
    return q, s, "Same structure: quadratic meets linear.", 4, _qsim_quadratic_roots_answer(r1, r2)


@verifies('alg', task='qsim_solve')
def _qsim_d_negative_root():
    r1, r2, a, b = _roots_with_negative()
    y1, y2 = r1 * r1, r2 * r2
    q = rf"Solve:<br>\(y = x^2\)<br>{_fmt_linear(a, b)}"
    f1, f2 = _factor_pair(r1, r2)
    s = (
        rf"\({f1}{f2} = 0\) → \(x = {r1}\) or \(x = {r2}\)<br>"
        rf"<strong>\(({r1}, {y1})\) and \(({r2}, {y2})\)</strong>"
    )
    return q, s, "Include negative x-values when they factorise cleanly.", 4, _qsim_solution_fields(r1, y1, r2, y2)


# ══════════════════════════════════════════════════════════════════════════════
# MCQ (4 procedural — randomised)
# ══════════════════════════════════════════════════════════════════════════════

@verifies('alg', task='substituted_equation')
def _qsim_mcq_substitution_equation():
    c = random.randint(1, 7)
    wrong = [
        rf"\(x^2 + x - {c} = 0\)",
        rf"\(x^2 + x + {c} = 0\)",
        rf"\(2x^2 - x - {c} = 0\)",
    ]
    correct = rf"\(x^2 - x - {c} = 0\)"
    forms = wrong + [correct]
    random.shuffle(forms)
    letters = "ABCD"
    correct_letter = letters[forms.index(correct)]
    opts = [f"{letters[i]}  {forms[i]}" for i in range(4)]
    q = rf"Substitute \(y = x + {c}\) into \(y = x^2\). The equation in \(x\) is:"
    sol = rf"\(x^2 = x + {c}\) → <strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Rearrange so one side is zero.", 2, opts, correct_letter


@verifies('alg', task='point_on_both')
def _qsim_mcq_correct_pair():
    r1, r2, a, b = _roots_from_line()
    y1, y2 = r1 * r1, r2 * r2
    correct = f"({r1}, {y1})"
    solutions = {(r1, y1), (r2, y2)}
    candidates = [(r2, y1), (r1, r2), (r1 + r2, (r1 + r2) ** 2), (r1, -y1), (-r1, y2), (r1 + 1, y1)]
    wrong = []
    for pt in candidates:
        text = f"({pt[0]}, {pt[1]})"
        # never a second right answer, never a repeated option
        if pt not in solutions and text not in wrong:
            wrong.append(text)
    wrong = wrong[:3]
    pairs = wrong + [correct]
    random.shuffle(pairs)
    letters = "ABCD"
    correct_letter = letters[pairs.index(correct)]
    opts = [f"{letters[i]}  {pairs[i]}" for i in range(4)]
    q = rf"One solution of \(y = x^2\) and {_fmt_linear(a, b)} is:"
    sol = f"Check both equations — <strong>{correct}</strong>. Answer: <strong>{correct_letter}</strong>"
    return q, sol, "y must equal x² and also ax + b.", 2, opts, correct_letter


@verifies('alg', task='qsim_count')
def _qsim_mcq_number_of_solutions():
    # random line: two intersections if discriminant > 0
    r1, r2 = random.randint(-3, -1), random.randint(3, 7)
    while r1 + r2 == 0:                    # a = 0 would leave the line as the constant "0x + c"
        r1, r2 = random.randint(-3, -1), random.randint(3, 7)
    a, b = r1 + r2, -r1 * r2
    disc = a * a + 4 * b
    n = 2 if disc > 0 else 1
    correct = str(n)
    wrong = [str(x) for x in {0, 1, 2, 3} - {n}][:3]
    vals = wrong + [correct]
    random.shuffle(vals)
    letters = "ABCD"
    correct_letter = letters[vals.index(correct)]
    opts = [f"{letters[i]}  {v}" for i, v in enumerate(vals)]
    q = rf"How many solutions do \(y = x^2\) and {_fmt_linear(a, b)} have?"
    sol = f"<strong>{n}</strong> (discriminant of quadratic in x). Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Two distinct x-values → two (x, y) solutions.", 2, opts, correct_letter


@verifies('alg', task='x_root_of_system')
def _qsim_mcq_find_x():
    r1, r2, a, b = _roots_from_line()
    correct_x = random.choice([r1, r2])
    wrong = [r1 + r2, r1 - r2, -correct_x, correct_x + 1, correct_x - 1, correct_x + 2]
    # a distractor equal to the other root would be a second right answer
    wrong = list(dict.fromkeys(w for w in wrong if w not in (r1, r2)))[:3]
    vals = wrong + [correct_x]
    random.shuffle(vals)
    letters = "ABCD"
    correct_letter = letters[vals.index(correct_x)]
    opts = [f"{letters[i]}  x = {v}" for i, v in enumerate(vals)]
    q = rf"Solve \(y = x^2\) and {_fmt_linear(a, b)}. One value of \(x\) is:"
    sol = rf"Solutions \(x = {r1}\) or \(x = {r2}\). Answer: <strong>{correct_letter}</strong>"
    return q, sol, "Factorise the quadratic after substituting.", 2, opts, correct_letter


_QSIM_MCQ_POOL = [
    _qsim_mcq_substitution_equation,
    _qsim_mcq_correct_pair,
    _qsim_mcq_number_of_solutions,
    _qsim_mcq_find_x,
    _G.qsim_mcq_rearrange,              # Phase 4 of docs/GCSE_MATHS_VARIETY.md (maths_mcq_growth)
]

# Phase 2 (2026-10-27): band lists over the 4 generators (all four were already reachable, the same in every band).
# Forming the equation in x and counting the solutions are the first steps; finding x, and the point (x, y), are the
# top.  Four generators cannot make three different bands: more kinds are Phase 4 work.
_QSIM_MCQ_BANDS = {
    "foundational": [_qsim_mcq_substitution_equation, _qsim_mcq_number_of_solutions, _qsim_mcq_find_x,
                     _G.qsim_mcq_rearrange],
    "intermediate": [_qsim_mcq_substitution_equation, _qsim_mcq_find_x, _qsim_mcq_correct_pair,
                     _qsim_mcq_number_of_solutions],
    "difficult": [_qsim_mcq_correct_pair, _qsim_mcq_find_x, _qsim_mcq_substitution_equation],
}


def _qsim_mcq_dispatch():
    return random.choice(_QSIM_MCQ_POOL)()


# ══════════════════════════════════════════════════════════════════════════════
# VARIANTS & ENTRY
# ══════════════════════════════════════════════════════════════════════════════

_FOUNDATIONAL = [
    _qsim_f_what_is_intersection,
    _qsim_f_substitute_step,
    _qsim_f_simple_integer,
    _qsim_f_find_y_given_x,
    _qsim_f_rearrange_only,
]

_INTERMEDIATE = [
    _qsim_i_full_solve,
    _qsim_i_find_x_only,
    _qsim_i_graph_meaning,
    _qsim_i_steeper_line,
    _qsim_i_check_pair,
]

_DIFFICULT = [
    _qsim_d_non_monic_line,
    _qsim_d_exam_multipart,
    _qsim_d_discriminant,
    _qsim_d_word_problem,
    _qsim_d_negative_root,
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
        "foundational": _FOUNDATIONAL + [vb.gcse_qsim_f_expand_substitution, vb.gcse_qsim_f_y_from_x_values, vb.gcse_qsim_f_circle_line_y, vb.gcse_qsim_f_solve_substituted],
        "intermediate": _INTERMEDIATE + [vb.gcse_qsim_i_shifted_parabola, vb.gcse_qsim_i_circle_line, vb.gcse_qsim_i_sum_and_product, vb.gcse_qsim_i_hyperbola_line],
        "difficult": _DIFFICULT + [vb.gcse_qsim_d_tangent_k, vb.gcse_qsim_d_largest_k_miss, vb.gcse_qsim_d_midpoint_of_chord, vb.gcse_qsim_d_circle_show_that],
    }


def gcse_quadratic_simultaneous_equations_variants(difficulty, mode="practice"):
    if mode == "mcq":
        return mcq_variants_from_pool(
            _QSIM_MCQ_BANDS.get(difficulty, _QSIM_MCQ_POOL), "quadratic_simultaneous_equations", difficulty
        )

    pools = _batch_b_pools()
    pool = pools.get(difficulty)
    if not pool:
        return select_tier_variants(pools["foundational"] + pools["intermediate"] + pools["difficult"])
    return select_tier_variants(pool)


def gcse_quadratic_simultaneous_equations(difficulty, mode, variant_name=None):
    if mode == "mcq":
        variants = gcse_quadratic_simultaneous_equations_variants(difficulty, "mcq")
        q, s, hint, marks, opts, ans = run_mcq_variant(variants, variant_name)
        return make_problem(
            q, s, hint, difficulty, marks,
            "gcse", "maths", "quadratic_simultaneous_equations",
            options=opts, correct_answer=ans,
        )

    variants = gcse_quadratic_simultaneous_equations_variants(difficulty, mode)
    variant = pick_named_variant(variants, variant_name)

    return _qsim_problem_from_output(variant(), difficulty)
