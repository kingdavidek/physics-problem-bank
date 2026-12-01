"""European School mathematics S6-S7: each lesson's MCQs (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, section 5).

Each lesson's items live in `generators/eursc/maths67_banks/lesson_<slug>.py` (one module per lesson, since Phase 4).

`BANKS[<lesson slug>]` holds the lesson's Quick Checks (``quick=True``, shown on the lesson page by id) and its
practice questions (the topic's generator serves these by tier; decision D7). Every item is checked by
`scripts/test_eursc_maths67_lessons_smoke.py`:

* ``truth`` is a SymPy expression, written from the question and not from the options, that gives the right answer;
  ``values`` gives each option's value in the same form. The right option must equal ``truth`` and no other may.
  An item that cannot be computed (a statement, a graph) sets ``truth=None`` and says why in ``by_hand``.
* ``wrong`` gives, where it can be computed, the expression of each distractor's mistake: the smoke checks that the
  mistake gives that option.
* ``notes`` is what a pupil reads after picking that wrong option (decision D9): the mistake, not the answer.

Expressions see the names in `NAMES` (x, t, n, k, a, b, diff, Eq, solve, Rational, sqrt, binomial, factorial, Sum,
...). Builtins are not available: a comprehension or a lambda is.
"""
from generators.eursc.maths67_banks import MCQ, load, mcq  # noqa: F401 - MCQ and mcq for older imports

# The fixture (Phase 1): one key idea of the derivative lesson, the power rule, registered only by the lessons smoke.
_FIXTURE = (
    mcq('power_x3', 'foundational', r'What is the derivative of \(x^3\)?',
        (r'\(3x^2\)', r'\(x^2\)', r'\(3x^3\)', r'\(3x^4\)'), 0,
        r'Multiply by the power, then lower the power by 1: \(x^3 \to 3x^2\).',
        notes={1: 'The power was lowered but not brought to the front as a factor.',
               2: 'The power came to the front but was not lowered by 1.',
               3: 'The power goes down by 1, not up.'},
        truth='diff(x**3, x)', values=('3*x**2', 'x**2', '3*x**3', '3*x**4'),
        wrong={1: 'x**(3 - 1)', 2: '3*x**3', 3: '3*x**(3 + 1)'}, quick=True),
    mcq('power_5x4', 'intermediate', r"\(f(x) = 5x^4\). What is \(f'(x)\)?",
        (r'\(5x^3\)', r'\(20x^4\)', r'\(20x^3\)', r'\(9x^3\)'), 2,
        r'The 5 in front comes along: \(5 \times 4 x^{3} = 20x^3\).',
        notes={0: 'The number in front stays as a factor: multiply it by the power.',
               1: 'Lower the power by 1 after bringing it to the front.',
               3: 'Multiply the number in front by the power; do not add them.'},
        truth='diff(5*x**4, x)', values=('5*x**3', '20*x**4', '20*x**3', '9*x**3'),
        wrong={0: '5*x**3', 1: '5*4*x**4', 3: '(5 + 4)*x**3'}, quick=True),
    # practice questions, served by the topic's generator
    mcq('power_x6', 'foundational', r'Differentiate \(x^6\).',
        (r'\(6x^6\)', r'\(6x^5\)', r'\(x^5\)', r'\(6x^7\)'), 1,
        r'Power to the front, power minus 1: \(x^6 \to 6x^5\).',
        notes={0: 'Lower the power by 1.', 2: 'Bring the power to the front as a factor.',
               3: 'The power goes down by 1, not up.'},
        truth='diff(x**6, x)', values=('6*x**6', '6*x**5', 'x**5', '6*x**7'),
        wrong={0: '6*x**6', 2: 'x**5', 3: '6*x**7'}),
    mcq('constant_7', 'foundational', r'Differentiate \(7\).',
        (r'\(7\)', r'\(1\)', r'\(0\)', r'\(7x\)'), 2,
        r'A constant does not change, so its gradient is 0: \(7 \to 0\).',
        notes={0: 'The graph of y = 7 is a horizontal line: what is its gradient?',
               1: 'A constant has gradient 0, not 1.', 3: 'That is a primitive of 7, not its derivative.'},
        truth='diff(7 + 0*x, x)', values=('7', '1', '0', '7*x')),
    mcq('linear_m2x', 'foundational', r'Differentiate \(-2x\).',
        (r'\(-2x\)', r'\(0\)', r'\(2\)', r'\(-2\)'), 3,
        r'\(-2x = -2x^1 \to -2 \cdot 1 \cdot x^0 = -2\).',
        notes={0: 'The power 1 goes down to 0, and x to the power 0 is 1.',
               1: 'Only a constant has derivative 0; -2x is a line with gradient -2.',
               2: 'Keep the sign of the coefficient.'},
        truth='diff(-2*x, x)', values=('-2*x', '0', '2', '-2')),
    mcq('power_4x2', 'foundational', r'Differentiate \(4x^2\).',
        (r'\(8x\)', r'\(8x^2\)', r'\(4x\)', r'\(2x\)'), 0,
        r'\(4 \times 2 = 8\) and the power drops to 1: \(4x^2 \to 8x\).',
        notes={1: 'Lower the power by 1.', 2: 'Multiply the 4 by the power 2.',
               3: 'The 4 in front stays as a factor.'},
        truth='diff(4*x**2, x)', values=('8*x', '8*x**2', '4*x', '2*x'),
        wrong={1: '8*x**2', 2: '4*x', 3: '2*x'}),
    mcq('polynomial', 'intermediate', r'Differentiate \(3x^4 - 5x^2 + 6x - 1\).',
        (r'\(12x^3 - 10x + 6x\)', r'\(12x^3 - 10x + 6\)', r'\(12x^3 - 10x + 5\)', r'\(12x^3 - 10x\)'), 1,
        r'Term by term: \(3x^4 \to 12x^3\), \(-5x^2 \to -10x\), \(6x \to 6\), \(-1 \to 0\).',
        notes={0: 'The derivative of 6x is 6: the x goes, as its power drops to 0.',
               2: 'The constant -1 has derivative 0; it does not combine with the 6.',
               3: 'The derivative of 6x is 6, not 0.'},
        truth='diff(3*x**4 - 5*x**2 + 6*x - 1, x)',
        values=('12*x**3 - 4*x', '12*x**3 - 10*x + 6', '12*x**3 - 10*x + 5', '12*x**3 - 10*x'),
        wrong={2: '12*x**3 - 10*x + 6 - 1', 3: '12*x**3 - 10*x'}),
    mcq('expand_product', 'intermediate', r'Expand, then differentiate \((x + 3)(x - 1)\).',
        (r'\(1\)', r'\(2x + 2\)', r'\(2x - 2\)', r'\(x + 2\)'), 1,
        r'\((x + 3)(x - 1) = x^2 + 2x - 3\), so the derivative is \(2x + 2\).',
        notes={0: 'A product cannot be differentiated bracket by bracket: expand first.',
               2: 'Check the expansion: 3x - x = 2x, so the middle term is +2x.',
               3: 'The x squared term gives 2x: bring the power down.'},
        truth='diff((x + 3)*(x - 1), x)', values=('1', '2*x + 2', '2*x - 2', 'x + 2'),
        wrong={0: 'diff(x + 3, x)*diff(x - 1, x)', 2: 'diff(x**2 - 2*x - 3, x)'}),
    mcq('half_x2', 'intermediate', r'Differentiate \(\tfrac{1}{2}x^2\).',
        (r'\(\tfrac{1}{2}x\)', r'\(2x\)', r'\(x\)', r'\(\tfrac{1}{2}x^2\)'), 2,
        r'\(\tfrac{1}{2} \times 2 = 1\), so \(\tfrac{1}{2}x^2 \to x\).',
        notes={0: 'Multiply the one half by the power 2.', 1: 'The one half in front stays as a factor.',
               3: 'Differentiate: the power comes down and drops by 1.'},
        truth="diff(Rational(1, 2)*x**2, x)", values=('x/2', '2*x', 'x', 'x**2/2'),
        wrong={0: 'Rational(1, 2)*x', 1: '2*x'}),
    mcq('gradient_at_2', 'intermediate', r'\(f(x) = x^3 - 2x\). What is the gradient of the graph at \(x = 2\)?',
        (r'\(4\)', r'\(12\)', r'\(14\)', r'\(10\)'), 3,
        r"\(f'(x) = 3x^2 - 2\), so \(f'(2) = 12 - 2 = 10\).",
        notes={0: 'That is the height f(2); the gradient is f′(2).',
               1: 'The term -2x also has a derivative: -2.',
               2: 'The derivative of -2x is -2, not +2.'},
        truth='diff(x**3 - 2*x, x).subs(x, 2)', values=('4', '12', '14', '10'),
        wrong={0: '(x**3 - 2*x).subs(x, 2)', 1: 'diff(x**3, x).subs(x, 2)', 2: '(3*x**2 + 2).subs(x, 2)'}),
    mcq('times_bracket', 'difficult', r'Differentiate \(x(x^2 - 4)\).',
        (r'\(2x\)', r'\(3x^2 - 4\)', r'\(3x^2 - 4x\)', r'\(3x^2\)'), 1,
        r'\(x(x^2 - 4) = x^3 - 4x\), so the derivative is \(3x^2 - 4\).',
        notes={0: 'Multiply out first: a product is not differentiated factor by factor.',
               2: 'The derivative of -4x is -4.', 3: 'The term -4x has derivative -4; it does not vanish.'},
        truth='diff(x*(x**2 - 4), x)', values=('2*x', '3*x**2 - 4', '3*x**2 - 4*x', '3*x**2'),
        wrong={0: 'diff(x, x)*diff(x**2 - 4, x)'}),
    mcq('square_bracket', 'difficult', r'Differentiate \((2x - 1)^2\).',
        (r'\(4x - 2\)', r'\(8x + 4\)', r'\(8x - 4\)', r'\(4x^2 - 4x + 1\)'), 2,
        r'\((2x - 1)^2 = 4x^2 - 4x + 1\), so the derivative is \(8x - 4\).',
        notes={0: 'Expand the square first: (2x - 1)(2x - 1).',
               1: 'Check the sign of the middle term: it is -4x.',
               3: 'That is the expansion; now differentiate it.'},
        truth='diff((2*x - 1)**2, x)', values=('4*x - 2', '8*x + 4', '8*x - 4', '4*x**2 - 4*x + 1'),
        wrong={0: '2*(2*x - 1)', 1: 'diff(4*x**2 + 4*x + 1, x)', 3: 'expand((2*x - 1)**2)'}),
    mcq('given_gradient', 'difficult',
        r'\(f(x) = x^3 - 2x\). At which points of the graph is the gradient equal to \(1\)?',
        (r'\((1, -1)\) and \((-1, 1)\)', r'\((1, 1)\) and \((-1, 1)\)', r'\((1, -1)\) only',
         r'\((1, -1)\) and \((-1, -1)\)'), 0,
        r'\(3x^2 - 2 = 1\) gives \(x^2 = 1\), so \(x = \pm 1\). Then \(f(1) = -1\) and \(f(-1) = 1\).',
        notes={1: 'The y-coordinate comes from f, not from f′.',
               2: 'x squared = 1 has two solutions.',
               3: 'Recompute f(-1) = (-1)^3 - 2(-1) = 1.'},
        truth='{(r, r**3 - 2*r) for r in solve(Eq(diff(x**3 - 2*x, x), 1), x)}',
        values=('{(1, -1), (-1, 1)}', '{(1, 1), (-1, 1)}', '{(1, -1)}', '{(1, -1), (-1, -1)}')),
    mcq('velocity', 'difficult',
        r'A cyclist is \(s(t) = 2t^2 + 3t\) metres from home after \(t\) seconds. What is the velocity at '
        r'\(t = 2\)?',
        (r'\(14\) m/s', r'\(11\) m/s', r'\(7\) m/s', r'\(8\) m/s'), 1,
        r"\(v(t) = s'(t) = 4t + 3\), so \(v(2) = 11\) m/s.",
        notes={0: 'That is the distance s(2), not the velocity.',
               2: 'That is the average velocity from t = 0 to t = 2; the velocity at t = 2 is s′(2).',
               3: 'The term 3t also has a derivative: 3.'},
        truth='diff(2*t**2 + 3*t, t).subs(t, 2)', values=('14', '11', '7', '8'),
        wrong={0: '(2*t**2 + 3*t).subs(t, 2)', 2: '(2*t**2 + 3*t).subs(t, 2)/2', 3: 'diff(2*t**2, t).subs(t, 2)'}),
)

BANKS = {
    'fixture': _FIXTURE,
    **load(),
}


def quick_check(slug, item_id):
    """A lesson's Quick Check by id (raises KeyError for an unknown one, so a template cannot name a missing item)."""
    for item in BANKS.get(slug, ()):
        if item.id == item_id and item.quick:
            return item
    raise KeyError(f'{slug}: no Quick Check {item_id!r}')
