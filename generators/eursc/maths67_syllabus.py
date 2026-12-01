"""European School mathematics S6-S7: the syllabus lines, the lessons that teach them, and the sheets they come from.

Phase 0 of docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md (section 13). Pure data: the lesson platform (Phase 1), the import
tool (Phase 2) and the lessons smoke read it; `scripts/test_eursc_maths67_syllabus_smoke.py` checks it.

Sources: Mathematics Syllabus S6-S7, 3 periods (2021-01-D-52-en-3) and 5 periods (2021-01-D-53-en-3). Each line is a
short paraphrase of one learning objective, read row by row from the published PDFs on 2026-11-17. Suggested contexts,
projects and history (Collatz, Zeno, Napier's tables, ...) are not lines: they are kept in `note` and may become a box
in a lesson, but no lesson has to carry them.

Line ids are `<course>.<year>.<domain><nn>`: course 3p or 5p, year s6 or s7, domain AL (algebra), AN (analysis),
GE (geometry) or SP (statistics and probability), numbered in syllabus order within the domain.

`mode` says how a lesson covers the line:
* 'core'    taught, worked through and checked with a Quick Check;
* 'tech'    the objective is using a tool (calculator, GeoGebra, spreadsheet, program): the lesson explains what the
            tool does and what its output means, and checks the reading of an output;
* 'explore' an investigation: the lesson shows its result (often with an animation) and checks the idea, not the
            investigation.
"""
from collections import namedtuple

COURSES = ('3p', '5p')
YEARS = ('s6', 's7')
DOMAINS = {'AL': 'Algebra', 'AN': 'Analysis', 'GE': 'Geometry', 'SP': 'Statistics and probability'}
SOURCES = {
    '3p': ('2021-01-D-52-en-3', 'https://www.eursc.eu/Syllabuses/2021-01-D-52-en-3.pdf'),
    '5p': ('2021-01-D-53-en-3', 'https://www.eursc.eu/Syllabuses/2021-01-D-53-en-3.pdf'),
}
# Course-wide notes from the syllabuses, which limit what a lesson asks without technology.
COURSE_NOTES = {
    ('5p', 's6'): (
        'Without technology, the basic functions are: polynomials of degree at most 3, (ax + b)/(cx + d), sqrt(ax + b), '
        'lambda cos, lambda sin and tan, lambda a^x and lambda e^(ax + b), and lambda log_a(ax + b) + c with bases e, 10 '
        'and 2. Technology extends the analysis beyond them. Exponentials and logarithms are the second semester.'
    ),
    ('5p', 's7'): (
        'Without technology, the basic functions are: polynomials of degree at most 3, P(x)/Q(x) with P and Q of degree '
        'at most 2, lambda sqrt(ax + b) + c, the trigonometric functions and tan, lambda e^(ax + b), '
        'lambda (e^(ax) + e^(-ax)), lambda ln(ax + b) + c, and lambda x^alpha ln x for alpha in {-2, -1, 1, 2}. '
        'Technology extends the analysis beyond them.'
    ),
}

Lesson = namedtuple('Lesson', 'slug course year domain title')
Line = namedtuple('Line', 'id block text lesson mode limit note')


def _line(lid, block, text, lesson, mode='core', limit='', note=''):
    return Line(lid, block, text, lesson, mode, limit, note)


# The syllabus blocks of Phase 0 (decisions D2, D3 and D12): each line's `lesson` below names its block. Since
# 2026-11-28 a block is no longer one lesson: see PLAN.
BLOCKS = (
    # 3 periods, S6
    Lesson('3p_functions', '3p', 's6', 'AN', 'Functions and their graphs'),
    Lesson('3p_rate_of_change', '3p', 's6', 'AN', 'Rate of change: secants and tangents'),
    Lesson('3p_derivative', '3p', 's6', 'AN', 'The derivative: gradient function and power rule'),
    Lesson('3p_derivative_applications', '3p', 's6', 'AN', 'Using the derivative: tangents, increase and extrema'),
    Lesson('3p_periodic_models', '3p', 's6', 'AN', 'Periodic models'),
    Lesson('3p_combinatorics', '3p', 's6', 'SP', 'Counting: arrangements, permutations and combinations'),
    Lesson('3p_probability', '3p', 's6', 'SP', 'Probability: conditional probability, independence and Bayes'),
    Lesson('3p_random_variables', '3p', 's6', 'SP', 'Discrete random variables'),
    Lesson('3p_binomial', '3p', 's6', 'SP', 'The Bernoulli process and the binomial distribution'),
    Lesson('3p_models_overview', '3p', 's6', 'SP', 'Choosing a model'),
    # 3 periods, S7
    Lesson('3p_exp_log_functions', '3p', 's7', 'AN', 'The functions e^x and ln x'),
    Lesson('3p_exp_log_models', '3p', 's7', 'AN', 'Exponential and logarithmic models'),
    Lesson('3p_area_approximation', '3p', 's7', 'AN', 'Area under a graph by approximation'),
    Lesson('3p_integration', '3p', 's7', 'AN', 'Primitives, the definite integral and areas'),
    Lesson('3p_integration_applications', '3p', 's7', 'AN', 'Integral calculus as a tool'),
    Lesson('3p_bivariate_statistics', '3p', 's7', 'SP', 'Bivariate statistics: correlation and regression'),
    Lesson('3p_continuous_distributions', '3p', 's7', 'SP', 'Continuous random variables and the normal distribution'),
    Lesson('3p_hypothesis_testing', '3p', 's7', 'SP', 'Hypothesis testing'),
    # 5 periods, S6
    Lesson('5p_complex_numbers_intro', '5p', 's6', 'AL', 'Complex numbers'),
    Lesson('5p_sequences', '5p', 's6', 'AL', 'Sequences'),
    Lesson('5p_real_functions', '5p', 's6', 'AN', 'Real functions: domain, range, zeros, parity and periodicity'),
    Lesson('5p_combining_functions', '5p', 's6', 'AN', 'Combining functions, inverse functions and continuity'),
    Lesson('5p_function_graphs', '5p', 's6', 'AN', 'Graphs of the basic functions and their transformations'),
    Lesson('5p_limits', '5p', 's6', 'AN', 'Limits'),
    Lesson('5p_differentiation', '5p', 's6', 'AN', 'Differentiation: first principles and the rules'),
    Lesson('5p_derivative_applications', '5p', 's6', 'AN', 'Studying a function with limits and derivatives'),
    Lesson('5p_exp_log', '5p', 's6', 'AN', 'Exponentials and logarithms'),
    Lesson('5p_exp_log_equations', '5p', 's6', 'AN', 'Exponential and logarithmic equations and graphs'),
    Lesson('5p_lines_circles_2d', '5p', 's6', 'GE', 'Lines and circles in the plane'),
    Lesson('5p_angles_distances_2d', '5p', 's6', 'GE', 'Angles, projections and distances in the plane'),
    Lesson('5p_combinatorics', '5p', 's6', 'SP', 'Counting: arranging and choosing'),
    Lesson('5p_binomial_theorem', '5p', 's6', 'SP', "Pascal's triangle, the binomial theorem and sum notation"),
    Lesson('5p_probability', '5p', 's6', 'SP', 'Probability: conditional probability, independence and Bayes'),
    Lesson('5p_random_variables', '5p', 's6', 'SP', 'Discrete random variables'),
    Lesson('5p_binomial', '5p', 's6', 'SP', 'The binomial distribution'),
    # 5 periods, S7
    Lesson('5p_complex_numbers', '5p', 's7', 'AL', 'Complex numbers: modulus, argument and the three forms'),
    Lesson('5p_complex_roots', '5p', 's7', 'AL', 'The nth roots of a complex number'),
    Lesson('5p_arithmetic_geometric_sequences', '5p', 's7', 'AL', 'Arithmetic and geometric sequences'),
    Lesson('5p_function_study', '5p', 's7', 'AN', 'Studying functions: indeterminate limits and oblique asymptotes'),
    Lesson('5p_integration', '5p', 's7', 'AN', 'Integration: primitives, the definite integral and techniques'),
    Lesson('5p_integration_applications', '5p', 's7', 'AN', 'Improper integrals, areas and volumes'),
    Lesson('5p_lines_3d', '5p', 's7', 'GE', 'Points, vectors and lines in space'),
    Lesson('5p_vector_product', '5p', 's7', 'GE', 'The vector product and the triple product'),
    Lesson('5p_planes_intersections', '5p', 's7', 'GE', 'Planes, intersections and projections in space'),
    Lesson('5p_distances_angles_3d', '5p', 's7', 'GE', 'Distances and angles in space'),
    Lesson('5p_bivariate_statistics', '5p', 's7', 'SP', 'Bivariate statistics: correlation and regression'),
    Lesson('5p_continuous_distributions', '5p', 's7', 'SP', 'Continuous random variables'),
    Lesson('5p_normal_distribution', '5p', 's7', 'SP', 'The normal and exponential distributions'),
)

# The lessons (decision D3 as revised by David on 2026-11-28): one lesson per revision sheet, as his sheets are lesson
# sized; and, for the lines no sheet teaches, a lesson to write (Phase 5). In syllabus order within each course and
# year. Each row: slug, course, year, domain, title, the lines it teaches (each line has one such lesson), and the
# lines it also uses (taught in another lesson, or a wide line such as 5p.s7.AN01 that several lessons serve). Ids are
# short: the course and year are the lesson's.
PLAN = (
    # 3 periods, S6 (14 sheets)
    ('3p_functions_from_graphs', '3p', 's6', 'AN', 'Functions from graphs', 'AN01 AN02 AN03', ''),
    ('3p_quadratic_functions', '3p', 's6', 'AN', 'Quadratic functions', '', 'AN04'),
    ('3p_linear_inverse_exponential', '3p', 's6', 'AN', 'Linear, inverse and exponential models', 'AN04', ''),
    ('3p_rate_of_change', '3p', 's6', 'AN', 'Rates of change: secants and tangents', 'AN05 AN06 AN07 AN08 AN09 AN10', ''),
    ('3p_derivative', '3p', 's6', 'AN', 'The derivative function', 'AN11 AN12 AN13 AN14 AN15 AN16 AN17', ''),
    ('3p_derivative_applications', '3p', 's6', 'AN', 'Using derivatives', 'AN18 AN19 AN20 AN21 AN22', ''),
    ('3p_periodic_models', '3p', 's6', 'AN', 'Periodic models', 'AN23 AN24 AN25 AN26 AN27', ''),
    ('3p_counting', '3p', 's6', 'SP', 'Counting and ordered choices', 'SP01 SP02 SP03 SP06', ''),
    ('3p_combinations', '3p', 's6', 'SP', "Combinations and Pascal's triangle", 'SP04 SP05', 'SP06 SP07'),
    ('3p_probability_rules', '3p', 's6', 'SP', 'Probability rules', 'SP07 SP08', ''),
    ('3p_conditional_probability', '3p', 's6', 'SP', 'Conditional probability and Bayes', 'SP09 SP10 SP11', 'SP08'),
    ('3p_random_variables', '3p', 's6', 'SP', 'Random variables', 'SP12 SP13 SP14 SP15', ''),
    ('3p_binomial', '3p', 's6', 'SP', 'The binomial distribution',
     'SP16 SP17 SP18 SP19 SP20 SP21 SP22 SP23 SP24 SP25', ''),
    ('3p_models_overview', '3p', 's6', 'SP', 'Overview of models: fitting functions to data', 'SP26 SP27', ''),
    # 3 periods, S7 (9 sheets; integration by approximation and by primitives have none yet)
    ('3p_functions_review', '3p', 's7', 'AN', 'Functions and derivatives: review', '', ''),
    ('3p_exponential_function', '3p', 's7', 'AN', 'The exponential function', 'AN01 AN02', ''),
    ('3p_natural_logarithm', '3p', 's7', 'AN', 'The natural logarithm', 'AN03 AN04', ''),
    ('3p_exp_log_models', '3p', 's7', 'AN', 'Exponential and logarithmic models', 'AN05 AN06 AN07 AN08', ''),
    ('3p_area_approximation', '3p', 's7', 'AN', 'Area under a graph by approximation', 'AN09 AN10 AN11 AN12', ''),
    ('3p_integration', '3p', 's7', 'AN', 'Primitives, the definite integral and areas',
     'AN13 AN14 AN15 AN16 AN17 AN18 AN19', ''),
    ('3p_integration_applications', '3p', 's7', 'AN', 'Integral calculus as a tool', 'AN20', ''),
    ('3p_bivariate_statistics', '3p', 's7', 'SP', 'Bivariate statistics', 'SP01 SP02 SP03 SP04 SP05 SP06 SP07 SP08', ''),
    ('3p_continuous_distributions', '3p', 's7', 'SP', 'Continuous variables and the normal distribution',
     'SP09 SP10 SP11 SP12 SP13 SP14', ''),
    ('3p_hypothesis_testing', '3p', 's7', 'SP', 'Hypothesis tests with the binomial distribution',
     'SP15 SP17 SP18 SP19', ''),
    ('3p_test_errors', '3p', 's7', 'SP', 'Errors and tests with the normal distribution', 'SP16', 'SP15'),
    # 5 periods, S6 (26 sheets; Euler's and Newton's methods and the full study have none yet)
    ('5p_complex_numbers_intro', '5p', 's6', 'AL', 'Introduction to complex numbers', 'AL01 AL02 AL03 AL04', ''),
    ('5p_sequences', '5p', 's6', 'AL', 'Sequences', 'AL05 AL06 AL07 AL08 AL09 AL10', ''),
    ('5p_functions_domain_range', '5p', 's6', 'AN', 'Functions, domain and range', 'AN01 AN02', ''),
    ('5p_function_properties', '5p', 's6', 'AN', 'Properties of functions', 'AN03 AN04', ''),
    ('5p_combining_functions', '5p', 's6', 'AN', 'Combining functions', 'AN05', 'AN06'),
    ('5p_inverse_functions', '5p', 's6', 'AN', 'Inverse functions', 'AN06', ''),
    ('5p_graph_transformations', '5p', 's6', 'AN', 'Graph transformations', 'AN08 AN09', ''),
    ('5p_rational_functions', '5p', 's6', 'AN', 'Rational functions and inequalities', '', 'AN04 AN08 AN17'),
    ('5p_limits', '5p', 's6', 'AN', 'Limits and asymptotes', 'AN07 AN10 AN11', ''),
    ('5p_derivative', '5p', 's6', 'AN', 'The derivative', 'AN12 AN13 AN16', ''),
    ('5p_differentiation_rules', '5p', 's6', 'AN', 'Rules of differentiation', 'AN14 AN15', ''),
    ('5p_derivative_applications', '5p', 's6', 'AN', 'Applications of the derivative', 'AN17 AN18', ''),
    ('5p_exp_log', '5p', 's6', 'AN', 'Exponentials and logarithms', 'AN19 AN22 AN23 AN24', 'AN26'),
    ('5p_exp_log_methods', '5p', 's6', 'AN', "Euler's and Newton's methods, and the full study of a function",
     'AN20 AN21 AN25 AN26', ''),
    ('5p_vectors_distance', '5p', 's6', 'GE', 'Vectors in 2D and distance', 'GE02', ''),
    ('5p_line_equations', '5p', 's6', 'GE', 'Equations of a line', 'GE01', ''),
    ('5p_circles', '5p', 's6', 'GE', 'Circles', 'GE03', ''),
    ('5p_intersecting_lines', '5p', 's6', 'GE', 'Intersecting lines', 'GE04', ''),
    ('5p_scalar_product', '5p', 's6', 'GE', 'Scalar product, angles, parallel and perpendicular lines', 'GE05 GE06', ''),
    ('5p_projection_distances', '5p', 's6', 'GE', 'Projection and distances', 'GE07 GE08', ''),
    ('5p_velocity_vectors', '5p', 's6', 'GE', 'Velocity vectors and motion', 'GE09', ''),
    ('5p_counting', '5p', 's6', 'SP', 'Counting principles and permutations', 'SP01', 'SP02'),
    ('5p_combinations', '5p', 's6', 'SP', 'Combinations', 'SP02', ''),
    ('5p_binomial_theorem', '5p', 's6', 'SP', "Pascal's triangle and the binomial theorem", 'SP03 SP04 SP05', ''),
    ('5p_probability', '5p', 's6', 'SP', 'Probability', 'SP06 SP07 SP08 SP09', ''),
    ('5p_random_variables', '5p', 's6', 'SP', 'Discrete random variables', 'SP10 SP11 SP12 SP13 SP14', ''),
    ('5p_binomial', '5p', 's6', 'SP', 'The binomial distribution', 'SP15 SP16 SP17 SP18', ''),
    # 5 periods, S7 (14 sheets; complex numbers, geometry in space and statistics have none yet)
    ('5p_complex_numbers', '5p', 's7', 'AL', 'Complex numbers: modulus, argument and the three forms',
     'AL01 AL02 AL03', ''),
    ('5p_complex_roots', '5p', 's7', 'AL', 'The nth roots of a complex number', 'AL04', ''),
    ('5p_arithmetic_geometric_sequences', '5p', 's7', 'AL', 'Arithmetic and geometric sequences', 'AL05 AL06 AL08', ''),
    ('5p_sums_of_terms', '5p', 's7', 'AL', 'Sums of consecutive terms', 'AL07', ''),
    ('5p_functions_review', '5p', 's7', 'AN', 'Review of functions', '', 'AN01'),
    ('5p_composite_inverse', '5p', 's7', 'AN', 'Composite and inverse functions', '', 'AN01'),
    ('5p_trig_functions', '5p', 's7', 'AN', 'Trigonometric functions', '', 'AN01'),
    ('5p_exp_log_functions', '5p', 's7', 'AN', 'Exponential and logarithmic functions', '', 'AN01'),
    ('5p_limits_growth', '5p', 's7', 'AN', 'Limits: indeterminate forms and compared growth', 'AN02', ''),
    ('5p_asymptotes', '5p', 's7', 'AN', 'Asymptotes: vertical, horizontal and oblique', 'AN03', ''),
    ('5p_function_study', '5p', 's7', 'AN', 'Derivatives and the complete study of a function', 'AN01', ''),
    ('5p_optimisation', '5p', 's7', 'AN', 'Optimisation', '', 'AN01'),
    ('5p_primitives', '5p', 's7', 'AN', 'Primitives', 'AN04', ''),
    ('5p_definite_integral', '5p', 's7', 'AN', 'The definite integral and areas', 'AN05', 'AN08'),
    ('5p_integration_techniques', '5p', 's7', 'AN', 'Substitution and integration by parts', 'AN06', ''),
    ('5p_improper_volumes', '5p', 's7', 'AN', 'Improper integrals and volumes', 'AN07 AN08', ''),
    ('5p_lines_3d', '5p', 's7', 'GE', 'Points, vectors and lines in space', 'GE01 GE02 GE03', ''),
    ('5p_vector_product', '5p', 's7', 'GE', 'The vector product and the triple product', 'GE04 GE05', ''),
    ('5p_planes_intersections', '5p', 's7', 'GE', 'Planes, intersections and projections in space', 'GE06 GE07 GE08', ''),
    ('5p_distances_angles_3d', '5p', 's7', 'GE', 'Distances and angles in space', 'GE09 GE10', ''),
    ('5p_bivariate_statistics', '5p', 's7', 'SP', 'Bivariate statistics: correlation and regression',
     'SP01 SP02 SP03 SP04 SP05', ''),
    ('5p_continuous_distributions', '5p', 's7', 'SP', 'Continuous random variables', 'SP06 SP07 SP08 SP09', ''),
    ('5p_normal_distribution', '5p', 's7', 'SP', 'The normal and exponential distributions', 'SP10 SP11 SP12', ''),
)
# A review lesson of S7 goes back over S6 lines and teaches no line of its own year.
REVIEW = {
    '3p_functions_review': '3p.s6.AN01 3p.s6.AN02 3p.s6.AN03 3p.s6.AN05 3p.s6.AN10 3p.s6.AN16 3p.s6.AN18 3p.s6.AN20 '
                           '3p.s6.AN21',
}
LESSONS = tuple(Lesson(*row[:5]) for row in PLAN)


def _ids(row, field):
    return tuple(f'{row[1]}.{row[2]}.{short}' for short in row[field].split())


TEACHES = {row[0]: _ids(row, 5) for row in PLAN}
ALSO = {row[0]: _ids(row, 6) for row in PLAN if row[6]}

_L = _line
_LINES = (
    # ---- 3 periods, S6 -------------------------------------------------------------------------------------------
    _L('3p.s6.AN01', 'Function', 'the concept of a function; domain and range read from a graph; sketch the graph of |f|',
       '3p_functions'),
    _L('3p.s6.AN02', 'Function', 'find graphically where a function increases or decreases, and why', '3p_functions'),
    _L('3p.s6.AN03', 'Function', 'find graphically where a function is positive or negative, and why', '3p_functions'),
    _L('3p.s6.AN04', 'Function', 'revisit the S5 models: linear, quadratic, inverse proportionality, exponential',
       '3p_functions'),
    _L('3p.s6.AN05', 'Rate of change', 'compare the average rate of change with the rate of change at a point, and see '
       'that a tangent is needed', '3p_rate_of_change', limit='no formal investigation of limits'),
    _L('3p.s6.AN06', 'Rate of change', 'sketch a secant through two points of a graph and find its equation',
       '3p_rate_of_change'),
    _L('3p.s6.AN07', 'Rate of change', 'programs that give the equation of a line through two points (vertical lines '
       'included) and rates of change near a point (S5 review)', '3p_rate_of_change', mode='tech'),
    _L('3p.s6.AN08', 'Rate of change', 'the tangent line: definition and idea', '3p_rate_of_change'),
    _L('3p.s6.AN09', 'Rate of change', 'sketch the tangent at a point of a graph and find its equation',
       '3p_rate_of_change'),
    _L('3p.s6.AN10', 'Rate of change', 'the gradient of the tangent is the rate of change at that point',
       '3p_rate_of_change'),
    _L('3p.s6.AN11', 'Derivative', 'discover the graph of the derivative by plotting gradients; link distance, velocity '
       'and acceleration graphs', '3p_derivative'),
    _L('3p.s6.AN12', 'Derivative', "the derivative as the gradient function, dy/dx = f'(x); velocity and acceleration as "
       'derivatives, average and instantaneous', '3p_derivative'),
    _L('3p.s6.AN13', 'Derivative', 'the derivative of a constant is 0', '3p_derivative'),
    _L('3p.s6.AN14', 'Derivative', 'the power rules for x^n and a x^n (n a positive integer, a real)', '3p_derivative'),
    _L('3p.s6.AN15', 'Derivative', 'explore the power rules and ax^2 + bx + c with a tool', '3p_derivative', mode='tech'),
    _L('3p.s6.AN16', 'Derivative', 'differentiate polynomials term by term', '3p_derivative',
       limit='formal notation kept to a minimum'),
    _L('3p.s6.AN17', 'Derivative', "the link between the graphs of y = f(x) and y = f'(x)", '3p_derivative'),
    _L('3p.s6.AN18', 'Applications of derivatives', 'the gradient and the equation of the tangent at a point (and a '
       'program for it)', '3p_derivative_applications'),
    _L('3p.s6.AN19', 'Applications of derivatives', 'find the point where the function has a given gradient',
       '3p_derivative_applications'),
    _L('3p.s6.AN20', 'Applications of derivatives', "f' > 0 increasing, f' < 0 decreasing, f' = 0 a stationary point",
       '3p_derivative_applications'),
    _L('3p.s6.AN21', 'Applications of derivatives', 'extrema and their nature from a graph, a sign table or the second '
       'derivative; optimisation', '3p_derivative_applications', note='contexts: hill gradients, ski jumps, the '
       'largest rectangle'),
    _L('3p.s6.AN22', 'Applications of derivatives', 'interpret the rate of change of a model (velocity to acceleration)',
       '3p_derivative_applications', note='contexts: warming and cooling, heart-rate recovery'),
    _L('3p.s6.AN23', 'Periodic modelling', 'how a, b, c, d change the graph of f(x) = a sin(b(x - c)) + d',
       '3p_periodic_models', note='contexts: tides, day length, pendulums'),
    _L('3p.s6.AN24', 'Periodic modelling', 'the period 2pi/b as the distance between consecutive matching positions',
       '3p_periodic_models'),
    _L('3p.s6.AN25', 'Periodic modelling', 'read the amplitude, period, phase and vertical shift; fit the parameters to a '
       'real situation', '3p_periodic_models'),
    _L('3p.s6.AN26', 'Periodic modelling', 'interpret a sine model and use it to predict', '3p_periodic_models'),
    _L('3p.s6.AN27', 'Periodic modelling', 'periodic models that are not sine curves still have an amplitude, a period '
       'and a phase', '3p_periodic_models', mode='explore', note='contexts: heartbeats, square waves, traffic lights'),
    _L('3p.s6.SP01', 'Combinatorics', 'ordered arrangements of k from n with repetition: n^k', '3p_combinatorics'),
    _L('3p.s6.SP02', 'Combinatorics', 'permutations of n distinct objects: n!', '3p_combinatorics'),
    _L('3p.s6.SP03', 'Combinatorics', 'permutations of k from n without repetition: n!/(n - k)!', '3p_combinatorics'),
    _L('3p.s6.SP04', 'Combinatorics', 'combinations of k from n: n choose k (tree diagrams for the first levels)',
       '3p_combinatorics'),
    _L('3p.s6.SP05', 'Combinatorics', "compute the counts by hand for small values (Pascal's triangle) and with "
       'technology otherwise', '3p_combinatorics'),
    _L('3p.s6.SP06', 'Combinatorics', 'counting passwords, barcodes, number plates, bank numbers, shelves, lotteries and '
       'card hands', '3p_combinatorics', mode='explore'),
    _L('3p.s6.SP07', 'Combinatorics', 'classical probability with counts from arrangements, permutations and '
       'combinations', '3p_combinatorics', note='contexts: the birthday problem, lottery and poker'),
    _L('3p.s6.SP08', 'Elementary probability', 'derive the complement, addition and conditional probability formulas '
       'from contingency tables, tree diagrams and Venn diagrams', '3p_probability'),
    _L('3p.s6.SP09', 'Independent events', 'identify independent events: P(A and B) = P(A) P(B), or P(A|B) = P(A)',
       '3p_probability'),
    _L('3p.s6.SP10', "Bayes' theorem and total probability", "apply Bayes' theorem for A and B with P(B) not 0",
       '3p_probability', limit='the expanded total-probability form is not required expressly'),
    _L('3p.s6.SP11', "Bayes' theorem and total probability", 'sensitivity, specificity and accuracy of a test',
       '3p_probability', note='contexts: disease, breath and blood alcohol tests'),
    _L('3p.s6.SP12', 'Discrete random variables', 'a finite discrete random variable and its probabilities',
       '3p_random_variables'),
    _L('3p.s6.SP13', 'Discrete random variables', 'expected value and standard deviation, by hand and with technology, '
       'including the discrete uniform distribution', '3p_random_variables',
       limit='by hand, data sets of up to six values'),
    _L('3p.s6.SP14', 'Discrete random variables', 'compare games and insurance by expected value; is it fair?',
       '3p_random_variables'),
    _L('3p.s6.SP15', 'Discrete random variables', 'programs for the expected value, the standard deviation and the mean '
       'gain over repeated games (S5 review)', '3p_random_variables', mode='tech'),
    _L('3p.s6.SP16', 'Bernoulli process', 'a Bernoulli trial has exactly two outcomes, success and failure',
       '3p_binomial'),
    _L('3p.s6.SP17', 'Bernoulli process', 'recognise a Bernoulli process and find the probability of a sequence of '
       'successes and failures (tree diagram)', '3p_binomial'),
    _L('3p.s6.SP18', 'Binomial distribution', 'B(n, p) is the distribution of the number of successes', '3p_binomial'),
    _L('3p.s6.SP19', 'Binomial distribution', 'P(X = k) = (n choose k) p^k (1 - p)^(n - k); how n and p change the '
       'symmetry', '3p_binomial'),
    _L('3p.s6.SP20', 'Binomial distribution', "P(X <= k), P(X >= k) and P(k <= X <= k') with technology", '3p_binomial',
       mode='tech'),
    _L('3p.s6.SP21', 'Binomial distribution', 'the number of paths in a grid', '3p_binomial', mode='explore'),
    _L('3p.s6.SP22', 'Binomial distribution', 'E(X) = np and sigma = sqrt(np(1 - p))', '3p_binomial'),
    _L('3p.s6.SP23', 'Binomial distribution', 'when different distributions have the same expected value', '3p_binomial',
       mode='explore'),
    _L('3p.s6.SP24', 'Modelling with the binomial distribution', 'recognise when the binomial distribution models a '
       'situation, including small samples from large populations', '3p_binomial'),
    _L('3p.s6.SP25', 'Modelling with the binomial distribution', 'simulate to measure the error of the binomial '
       'approximation; its probabilities, expected value and standard deviation', '3p_binomial', mode='tech'),
    _L('3p.s6.SP26', 'Overview of models', 'analyse an unfamiliar problem and choose a model: linear, quadratic, '
       'periodic, exponential or statistical', '3p_models_overview'),
    _L('3p.s6.SP27', 'Overview of models', 'categorise the models, and use several to check or improve a fit with '
       'technology', '3p_models_overview', mode='tech', note='contexts: virus spread, stock market, weather'),

    # ---- 3 periods, S7 -------------------------------------------------------------------------------------------
    _L('3p.s7.AN01', 'Exponential function', 'y = e^x for all real x: domain, derivative, growth and global behaviour',
       '3p_exp_log_functions', note='explored through the derivative of a^x'),
    _L('3p.s7.AN02', 'Exponential function', 'compare exponential forms and convert K e^(ax + b) to C A^x',
       '3p_exp_log_functions'),
    _L('3p.s7.AN03', 'Natural logarithm', 'y = ln x for x > 0: domain, derivative, growth and global behaviour',
       '3p_exp_log_functions'),
    _L('3p.s7.AN04', 'Natural logarithm', 'e^x and ln x are inverse functions: y = e^x if and only if x = ln y; '
       'convert K A^x to K e^(ax)', '3p_exp_log_functions'),
    _L('3p.s7.AN05', 'Exponential and logarithmic models', 'how the parameters transform k e^(a(x + b)) and '
       'k ln(a(x + b)), with a tool', '3p_exp_log_models'),
    _L('3p.s7.AN06', 'Exponential and logarithmic models', 'growth and decay rates from the parameters; long-term '
       'behaviour; adapting to a logistic model', '3p_exp_log_models',
       note='contexts: population, compound interest, depreciation, an island carrying capacity'),
    _L('3p.s7.AN07', 'Exponential and logarithmic models', 'solve exponential and logarithmic equations with a graphing '
       'tool or CAS', '3p_exp_log_models', mode='tech'),
    _L('3p.s7.AN08', 'Exponential and logarithmic models', 'increasing and decreasing change in these models, and '
       'logarithmic scales for growth data', '3p_exp_log_models', note='context: pandemic infection rates'),
    _L('3p.s7.AN09', 'Area through approximation', 'the left-rectangle sum from x to x + 3 (width 1) approximates the '
       'area under a non-negative f', '3p_area_approximation', note='why areas matter: velocity-time graphs'),
    _L('3p.s7.AN10', 'Area through approximation', 'how the width h changes the approximation from x to x + nh, for '
       'increasing and decreasing f', '3p_area_approximation', mode='tech', limit='values with nh = 6, so that n and '
       'h are integers'),
    _L('3p.s7.AN11', 'Area through approximation', 'other shapes (triangles, right or centred rectangles, trapezia) and '
       'how well they do, compared with CAS', '3p_area_approximation', mode='explore'),
    _L('3p.s7.AN12', 'Area through approximation', 'the area under a non-negative f from a to b is the integral '
       'from a to b of f(x) dx', '3p_area_approximation'),
    _L('3p.s7.AN13', 'Primitive and indefinite integral', 'the link between derivatives and primitives; the primitive '
       'and the area function', '3p_integration'),
    _L('3p.s7.AN14', 'Primitive and indefinite integral', 'primitives of polynomials, k e^(ax + b) and k/(ax + b), with '
       'a tool', '3p_integration', mode='tech', limit='a, b, k real; a and k not 0'),
    _L('3p.s7.AN15', 'Definite integral', 'the integral of a non-negative f from a to b is F(b) - F(a)',
       '3p_integration'),
    _L('3p.s7.AN16', 'Definite integral', 'the properties seen geometrically: an interval of width 0, additivity, a '
       'constant factor', '3p_integration'),
    _L('3p.s7.AN17', 'Definite integral', 'areas where the graph changes sign, and between two graphs, by splitting the '
       'interval', '3p_integration'),
    _L('3p.s7.AN18', 'Definite integral', 'areas with a tool for polynomials, k e^(ax + b), k/(ax + b) and combinations',
       '3p_integration', mode='tech', limit='a, b, k real; a and k not 0'),
    _L('3p.s7.AN19', 'Definite integral', 'areas with a tool from the integral of |f(x)| or |f(x) - g(x)|',
       '3p_integration', mode='tech'),
    _L('3p.s7.AN20', 'Integral calculus as a tool', 'displacement, velocity and acceleration; a total from a rate; arc '
       'length; volumes of solids', '3p_integration_applications', limit='the formulae are given'),
    _L('3p.s7.SP01', 'Bivariate statistics', 'scatter diagram and mean point, and the role of the mean point',
       '3p_bivariate_statistics'),
    _L('3p.s7.SP02', 'Bivariate statistics', 'interpret a scatter diagram; correlation is not causality',
       '3p_bivariate_statistics'),
    _L('3p.s7.SP03', 'Bivariate statistics', 'fitting a model to bivariate data', '3p_bivariate_statistics',
       limit='other kinds of regression are only mentioned'),
    _L('3p.s7.SP04', 'Modelling with a linear function', 'when y = mx + p is a relevant fit, with a tool',
       '3p_bivariate_statistics', mode='tech'),
    _L('3p.s7.SP05', 'Modelling with a linear function', "Pearson's r with a tool: strength and direction",
       '3p_bivariate_statistics'),
    _L('3p.s7.SP06', 'Modelling with a linear function', 'a spreadsheet: data, scatter diagram, mean point, least '
       'squares line and r', '3p_bivariate_statistics', mode='tech'),
    _L('3p.s7.SP07', 'Modelling with a linear function', 'linear regression in real problems, including transformed '
       'data (X, ln Y) and (ln X, Y)', '3p_bivariate_statistics'),
    _L('3p.s7.SP08', 'Modelling with a linear function', 'interpolation, extrapolation and forecasts, and the limits of '
       'extrapolation', '3p_bivariate_statistics'),
    _L('3p.s7.SP09', 'Continuous random variables', 'continuous random variables and their probabilities as integrals',
       '3p_continuous_distributions', note='contexts: random numbers between 0 and 1, ages to the second'),
    _L('3p.s7.SP10', 'Modelling with the normal distribution', 'data modelled by a normal distribution with mean mu and '
       'standard deviation sigma', '3p_continuous_distributions', limit='no development of this result and no '
       'explanation of the central limit theorem'),
    _L('3p.s7.SP11', 'Modelling with the normal distribution', 'the empirical rule: about 0.68, 0.95 and 0.997 within 1, '
       '2 and 3 standard deviations', '3p_continuous_distributions'),
    _L('3p.s7.SP12', 'Modelling with the normal distribution', 'P(X <= b), P(a <= X), P(a <= X <= b), and a with '
       'P(X <= a) = k, with a tool', '3p_continuous_distributions', mode='tech'),
    _L('3p.s7.SP13', 'Modelling with the normal distribution', 'for which n and p a binomial distribution fits the '
       'normal curve with mu = np, sigma = sqrt(np(1 - p))', '3p_continuous_distributions', mode='explore',
       limit='the conditions for a good fit vary in the literature'),
    _L('3p.s7.SP14', 'Modelling with the normal distribution', 'model continuous random variables, the normal among '
       'them, with integrals for the probabilities', '3p_continuous_distributions'),
    _L('3p.s7.SP15', 'Hypothesis testing', 'the procedure: one- and two-tailed hypotheses, type I and II errors, test '
       'statistic, critical value and region, p-value, decision', '3p_hypothesis_testing'),
    _L('3p.s7.SP16', 'Hypothesis testing', 'two-tailed alternatives, including for a mean', '3p_hypothesis_testing'),
    _L('3p.s7.SP17', 'Hypothesis testing', 'the critical value and region at the 5% and 1% levels',
       '3p_hypothesis_testing'),
    _L('3p.s7.SP18', 'Hypothesis testing', 'tests on binomial models: hypotheses, statistic, critical region, p-value, '
       'decision and interpretation', '3p_hypothesis_testing',
       limit='a type II error only when an alternative proportion is given'),
    _L('3p.s7.SP19', 'Hypothesis testing', 'a test on a real problem with a tool, and what its outcome means',
       '3p_hypothesis_testing', mode='tech', limit='binomial and normal distributions only'),

    # ---- 5 periods, S6 -------------------------------------------------------------------------------------------
    _L('5p.s6.AL01', 'Complex numbers', 'z = a + bi: real part, imaginary part, conjugate and inverse',
       '5p_complex_numbers_intro', note='history: Cardano, Bombelli, the Basel problem'),
    _L('5p.s6.AL02', 'Complex numbers', 'sums, products and quotients of complex numbers', '5p_complex_numbers_intro'),
    _L('5p.s6.AL03', 'Equations with complex solutions', 'quadratic equations with real coefficients and a negative '
       'discriminant', '5p_complex_numbers_intro'),
    _L('5p.s6.AL04', 'Equations with complex solutions', 'other equations with complex solutions',
       '5p_complex_numbers_intro', limit='second-degree equations only'),
    _L('5p.s6.AL05', 'Sequences', 'sequences from examples; growth and decay', '5p_sequences',
       note='projects: Collatz, Recaman, primes, Mersenne primes, Fibonacci and the golden ratio'),
    _L('5p.s6.AL06', 'Sequences', 'explicit and recursive notation, first term u0 or u1', '5p_sequences'),
    _L('5p.s6.AL07', 'Sequences', 'terms of explicit and recursive sequences, with or without technology',
       '5p_sequences'),
    _L('5p.s6.AL08', 'Sequences', 'the graph of a sequence', '5p_sequences'),
    _L('5p.s6.AL09', 'Sequences', 'whether an explicit sequence is increasing or decreasing', '5p_sequences'),
    _L('5p.s6.AL10', 'Sequences', 'the limit of an explicit sequence; (-1)^n, (-1)^n/n and 1/n', '5p_sequences'),
    _L('5p.s6.AN01', 'Real functions', 'real situations modelled by functions and graphs', '5p_real_functions'),
    _L('5p.s6.AN02', 'Real functions', 'domain and range', '5p_real_functions'),
    _L('5p.s6.AN03', 'Real functions', 'parity and periodicity', '5p_real_functions'),
    _L('5p.s6.AN04', 'Real functions', 'domain, range, zeros, sign, parity and periodicity by graph, numbers or algebra',
       '5p_real_functions'),
    _L('5p.s6.AN05', 'Combining functions', 'sum, product, quotient and composition, and their domains',
       '5p_combining_functions'),
    _L('5p.s6.AN06', 'Combining functions', 'inverse functions and composition', '5p_combining_functions'),
    _L('5p.s6.AN07', 'Combining functions', 'continuity, removable discontinuities, left and right limits',
       '5p_combining_functions', note='context: algebraic and transcendental numbers'),
    _L('5p.s6.AN08', 'Graphs of functions', 'graphs of the basic functions, and the graphs of inverse functions',
       '5p_function_graphs'),
    _L('5p.s6.AN09', 'Graphs of functions', 'transformations f(x) + k, f(x + k), k f(x) and f(kx)', '5p_function_graphs',
       note='starts from completing the square (S5)'),
    _L('5p.s6.AN10', 'Limits', 'finite and infinite limits at a point and at infinity', '5p_limits',
       note="contexts: Zeno's paradoxes, Cantor's sizes of infinity"),
    _L('5p.s6.AN11', 'Limits', 'limits at infinity, one-sided limits and limits at the ends of the domain', '5p_limits'),
    _L('5p.s6.AN12', 'Differentiation', 'the derivative at a point as the gradient of the curve', '5p_differentiation',
       note='contexts: speed, acceleration and jerk; the Leibniz-Newton controversy'),
    _L('5p.s6.AN13', 'Differentiation', 'derivatives from first principles', '5p_differentiation',
       limit='polynomials of degree at most 3, 1/x and sqrt x'),
    _L('5p.s6.AN14', 'Differentiation', 'the sum, product, quotient and chain rules on the basic functions',
       '5p_differentiation'),
    _L('5p.s6.AN15', 'Differentiation', 'first, second and higher derivatives and what they mean', '5p_differentiation'),
    _L('5p.s6.AN16', 'Differentiation', 'the gradient and the equation of a tangent', '5p_differentiation'),
    _L('5p.s6.AN17', 'Application of limits and derivatives', 'asymptotes, increase and decrease, local and global '
       'extrema, convexity and inflection points; optimisation', '5p_derivative_applications',
       note='context: marginal analysis in economics'),
    _L('5p.s6.AN18', 'Application of limits and derivatives', "a function's features from the graph of its derivative, "
       'and the reverse', '5p_derivative_applications'),
    _L('5p.s6.AN19', 'Exponentials and logarithms', 'exponential functions reviewed; logarithmic functions, their '
       'properties and graphs', '5p_exp_log'),
    _L('5p.s6.AN20', 'Exponentials and logarithms', "e^x as the solution of y' = y with y(0) = 1, and ln as its inverse",
       '5p_exp_log', mode='explore'),
    _L('5p.s6.AN21', 'Exponentials and logarithms', "Euler's method for y' = y, as an algorithm with several step sizes",
       '5p_exp_log', mode='tech'),
    _L('5p.s6.AN22', 'Exponentials and logarithms', 'the definitions of ln and of e^x', '5p_exp_log'),
    _L('5p.s6.AN23', 'Exponentials and logarithms', 'the index laws and the logarithm rules (product, quotient, power, '
       'root)', '5p_exp_log', limit='positive bases other than 1, real exponents',
       note='context: equal temperament in music'),
    _L('5p.s6.AN24', 'Equations and inequalities', 'exponential and logarithmic equations and inequalities, rejecting '
       'invalid solutions', '5p_exp_log_equations', note="history: Napier's and Briggs' tables"),
    _L('5p.s6.AN25', 'Equations and inequalities', "Newton's tangent method, as an algorithm for roots",
       '5p_exp_log_equations', mode='tech', note='example: ln x + x'),
    _L('5p.s6.AN26', 'Exponentials and logarithms', 'domain, intercepts, limits, asymptotes, derivatives, extrema, '
       'curvature and inflection, and the sketch', '5p_exp_log_equations',
       note='applications in physics, biology and economics'),
    _L('5p.s6.GE01', 'Lines in the plane', 'vector, parametric and Cartesian equations of a line; loci',
       '5p_lines_circles_2d'),
    _L('5p.s6.GE02', 'Distance', 'the distance between two points', '5p_lines_circles_2d'),
    _L('5p.s6.GE03', 'Circles', 'the equation of a circle; centre and radius from the equation', '5p_lines_circles_2d'),
    _L('5p.s6.GE04', 'Intersection of lines', 'intersecting, coincident or parallel lines, and the point of '
       'intersection', '5p_lines_circles_2d', note='history: the parallel postulate'),
    _L('5p.s6.GE05', 'Angle between two lines', 'the scalar product, orthogonal vectors and the angle between two lines',
       '5p_angles_distances_2d'),
    _L('5p.s6.GE06', 'Parallel and perpendicular lines', 'recognise them from their equations; the line through a point '
       'parallel or perpendicular to a line', '5p_angles_distances_2d'),
    _L('5p.s6.GE07', 'Projection', 'the perpendicular projection of a point on a line', '5p_angles_distances_2d'),
    _L('5p.s6.GE08', 'Distances', 'the distance from a point to a line, and between two parallel lines',
       '5p_angles_distances_2d'),
    _L('5p.s6.GE09', 'Applications', 'the velocity vector and the speed of a moving object', '5p_lines_circles_2d'),
    _L('5p.s6.SP01', 'Tree diagrams', 'tree diagrams and their limits', '5p_combinatorics'),
    _L('5p.s6.SP02', 'Permutations and combinations', 'permutations and combinations, with and without repetition',
       '5p_combinatorics', note='contexts: grid paths, passwords, barcodes, lotteries; a program for factorials'),
    _L('5p.s6.SP03', 'Combinational formulas', "the identities: (n 0) = (n n) = 1, (n 1) = n, symmetry, Pascal's rule",
       '5p_binomial_theorem'),
    _L('5p.s6.SP04', "Pascal's triangle and the binomial theorem", "Pascal's triangle and the expansion of (x + y)^n; "
       'a row adds up to 2^n', '5p_binomial_theorem'),
    _L('5p.s6.SP05', 'Sum notation', 'finite and infinite sums in sigma notation', '5p_binomial_theorem'),
    _L('5p.s6.SP06', 'Elementary probability', 'the complement and the addition rules', '5p_probability'),
    _L('5p.s6.SP07', 'Conditional probability', 'the conditional probability rule and its notation', '5p_probability'),
    _L('5p.s6.SP08', 'Independent events', 'identify independent events with the equivalent formulas',
       '5p_probability'),
    _L('5p.s6.SP09', "Total probability and Bayes' theorem", "the total probability law and Bayes' theorem for two "
       'events', '5p_probability', limit='the expanded formula need not be known',
       note='contexts: vaccination, test reliability'),
    _L('5p.s6.SP10', 'Discrete random variables', 'a finite discrete random variable and its probabilities',
       '5p_random_variables'),
    _L('5p.s6.SP11', 'Probability function', 'the probability function P(X = x_i)', '5p_random_variables',
       note="examples: uniform, Poisson processes, Benford's law"),
    _L('5p.s6.SP12', 'Cumulative distribution function', 'probabilities add up to 1; F(x) = P(X <= x)',
       '5p_random_variables'),
    _L('5p.s6.SP13', 'Expected value', 'the expected value and what it means', '5p_random_variables'),
    _L('5p.s6.SP14', 'Variance and standard deviation', 'variance and standard deviation; Var(X) = E(X^2) - E(X)^2; the '
       'uniform case; linear combinations', '5p_random_variables'),
    _L('5p.s6.SP15', 'Binomial distribution', 'Bernoulli trials and the binomial conditions; binomial probabilities',
       '5p_binomial', limit='by hand for n <= 4, with technology otherwise'),
    _L('5p.s6.SP16', 'Binomial distribution', 'E(X) = np and Var(X) = np(1 - p); the Poisson approximation',
       '5p_binomial', limit='Poisson for large n and small p'),
    _L('5p.s6.SP17', 'Modelling with the binomial distribution', 'recognise and model binomial situations',
       '5p_binomial', note='contexts: Galton board, quality control, urns with replacement'),
    _L('5p.s6.SP18', 'Binomial approximation', 'the binomial distribution for small samples from a large population',
       '5p_binomial', limit='the idea only, no proof'),

    # ---- 5 periods, S7 -------------------------------------------------------------------------------------------
    _L('5p.s7.AL01', 'Complex numbers', 'the geometric representation of a complex number', '5p_complex_numbers',
       note='example: electrical quantities in physics'),
    _L('5p.s7.AL02', 'Complex numbers', 'modulus and argument, of an inverse, a product and a quotient',
       '5p_complex_numbers'),
    _L('5p.s7.AL03', 'Complex numbers', 'the algebraic, trigonometric and exponential forms and converting between them; '
       'choosing the best form', '5p_complex_numbers', limit='argument in ]-pi, pi]',
       note="Euler's identity, double-angle proofs"),
    _L('5p.s7.AL04', 'nth roots', 'solve z^n = a and draw the solutions', '5p_complex_roots', limit='n >= 2'),
    _L('5p.s7.AL05', 'Arithmetic and geometric sequences', 'definitions; first term, common difference and common '
       'ratio', '5p_arithmetic_geometric_sequences'),
    _L('5p.s7.AL06', 'Arithmetic and geometric sequences', 'limits of arithmetic and geometric sequences',
       '5p_arithmetic_geometric_sequences'),
    _L('5p.s7.AL07', 'Arithmetic and geometric sequences', 'the sum of n consecutive terms, in sigma notation; problems '
       'given a sum', '5p_arithmetic_geometric_sequences', note='the wheat and chessboard problem'),
    _L('5p.s7.AL08', 'Arithmetic and geometric sequences', 'applications: simple and compound interest, growth and decay',
       '5p_arithmetic_geometric_sequences'),
    _L('5p.s7.AN01', 'Study of real functions', 'the S6 study applied to the wider set of functions; the bisection '
       'method', '5p_function_study', note='the Dirichlet function'),
    _L('5p.s7.AN02', 'Indeterminate limits', 'the forms infinity/infinity, 0/0 and 0 times infinity, and how to resolve '
       'them', '5p_function_study', note='the debate on 0^0'),
    _L('5p.s7.AN03', 'Oblique asymptotes', 'the equation of an oblique asymptote', '5p_function_study'),
    _L('5p.s7.AN04', 'Indefinite integral', 'primitives; the indefinite integral as the set of all primitives',
       '5p_integration', note='history: the mean speed theorem'),
    _L('5p.s7.AN05', 'Definite integral', 'F(b) - F(a), and the area under a non-negative function', '5p_integration'),
    _L('5p.s7.AN06', 'Integral properties and calculation', 'order, additivity, reversal and linearity; integration by '
       'parts and by a given substitution', '5p_integration', limit='for P(x)/Q(x), P and Q linear'),
    _L('5p.s7.AN07', 'Improper integrals', 'improper integrals, simple cases', '5p_integration_applications'),
    _L('5p.s7.AN08', 'Areas and volumes of revolution', 'plane areas, volumes of revolution about the x-axis, and '
       'numerical integration', '5p_integration_applications',
       note="trapezium and rectangle rules, Monte Carlo, Torricelli's trumpet"),
    _L('5p.s7.GE01', 'Vectors in space', 'a coordinate system in space; points and unit vectors', '5p_lines_3d'),
    _L('5p.s7.GE02', 'Lines', 'a line from a point and a vector, or two points: vector, parametric and Cartesian '
       'equations', '5p_lines_3d', note='context: navigation'),
    _L('5p.s7.GE03', 'Parallelism and orthogonality', 'parallel vectors, the scalar product and perpendicular vectors in '
       'space', '5p_lines_3d'),
    _L('5p.s7.GE04', 'Vector product', 'the vector product, and the areas of triangles and parallelograms',
       '5p_vector_product'),
    _L('5p.s7.GE05', 'Triple product', 'the scalar triple product: volumes of a parallelepiped and a tetrahedron; '
       'coplanar points', '5p_vector_product'),
    _L('5p.s7.GE06', 'Planes', 'a plane from two lines, a point and two vectors, or three points; its equations; a line '
       'as two planes meeting', '5p_planes_intersections'),
    _L('5p.s7.GE07', 'Intersections', 'two lines, a line and a plane, two planes', '5p_planes_intersections'),
    _L('5p.s7.GE08', 'Orthogonal projection', 'the orthogonal projection of a point on a plane',
       '5p_planes_intersections'),
    _L('5p.s7.GE09', 'Distances', 'point to line, point to plane, two planes, two parallel lines',
       '5p_distances_angles_3d', note='skew lines and spheres as investigations'),
    _L('5p.s7.GE10', 'Angles', 'between two vectors, two lines, two planes, a line and a plane; parallelism with '
       'vectors', '5p_distances_angles_3d'),
    _L('5p.s7.SP01', 'Bivariate statistics', 'scatter diagram and mean point', '5p_bivariate_statistics'),
    _L('5p.s7.SP02', 'Bivariate statistics', 'interpret a scatter diagram; a line of best fit by eye',
       '5p_bivariate_statistics', note='misuse of correlation and causality'),
    _L('5p.s7.SP03', 'Bivariate statistics', "the least squares line of y on x and Pearson's r",
       '5p_bivariate_statistics', note='other models by trial and error; outliers'),
    _L('5p.s7.SP04', 'Bivariate statistics', 'the coefficient of determination', '5p_bivariate_statistics'),
    _L('5p.s7.SP05', 'Bivariate statistics', 'correlation and regression on real data: interpolation, extrapolation, '
       'forecasts', '5p_bivariate_statistics'),
    _L('5p.s7.SP06', 'Continuous distributions', 'continuous random variables: probabilities as areas; compared with '
       'discrete ones', '5p_continuous_distributions', limit='no theoretical development'),
    _L('5p.s7.SP07', 'Probability density', 'the properties of a density; probabilities by integration',
       '5p_continuous_distributions'),
    _L('5p.s7.SP08', 'Cumulative distribution function', 'F(x) as the integral of the density up to x',
       '5p_continuous_distributions'),
    _L('5p.s7.SP09', 'Expected value and variance', 'E(X), Var(X) and sigma by integration; Var(X) = E(X^2) - E(X)^2',
       '5p_continuous_distributions', note='the centre of gravity'),
    _L('5p.s7.SP10', 'Normal distribution', 'the normal model; the normal approximation of the binomial with continuity '
       'correction; the exponential distribution, E = 1/lambda, Var = 1/lambda^2', '5p_normal_distribution',
       limit='normal approximation when npq > 9', note='the central limit theorem is discussed'),
    _L('5p.s7.SP11', 'Standardisation', 'standardise a normal variable; find the mean or standard deviation',
       '5p_normal_distribution'),
    _L('5p.s7.SP12', 'Normal distribution', 'fit a normal curve to data with technology and estimate probabilities',
       '5p_normal_distribution', mode='tech'),
)

# Each line's lesson is the PLAN lesson that teaches it; its Phase 0 block stays in BLOCK_OF.
_PRIMARY = {lid: slug for slug, ids in TEACHES.items() for lid in ids}
BLOCK_OF = {line.id: line.lesson for line in _LINES}
LINES = tuple(line._replace(lesson=_PRIMARY.get(line.id, '')) for line in _LINES)


# The sheets (decision D11: kept outside the repo; the name, size, date and SHA-256 identify each). A sheet's `routes`
# send its key ideas and questions, by number, to their lessons (D3); a part whose lesson does not exist yet is `held`
# for it. Kinds: 'sheet' and 'solutions' for the first examples (a pair), 'lesson' for an interactive sheet, which
# holds its own solutions. A solutions sheet routes nothing: each solution follows its question. The import tool
# (scripts/eursc_maths67_import.py) reads these routes.
Sheet = namedtuple('Sheet', 'name kind course year size sha256 received routes held')
Route = namedtuple('Route', 'ideas questions note')


def _route(ideas=(), questions=(), note=''):
    return Route(tuple(ideas), tuple(questions), note)


SHEETS = (
    # the first examples (2026-11-16): superseded by their interactive versions (SUPERSEDED), so they route nothing
    Sheet('S6_M3_Derivative_Revision.html', 'sheet', '3p', 's6', 719588,
          '5a1c3cc0e3b541ff725914f4d8f3aa3b34b5f42f3faac425906fa172b26d3a21', '2026-11-16', {}, {}),
    Sheet('S6_M3_Derivative_Revision_Solutions.html', 'solutions', '3p', 's6', 271222,
          '4034d47957f8b1f446182aa99a5230a0b994249b8c89afe54315a56250bbf50a', '2026-11-16', {}, {}),
    Sheet('S6_M5_Combinatorics_Revision.html', 'sheet', '5p', 's6', 295998,
          'c078f38ca25d09b6ee3712120020d35172ff30420a1ff0d60a0c66aac64e591d', '2026-11-16', {}, {}),
    Sheet('S6_M5_Combinatorics_Revision_Solutions.html', 'solutions', '5p', 's6', 291353,
          '63b0656f70fe8ff001a1feeed1c451504210613bf98567abe01d98499619a2f2', '2026-11-16', {}, {}),
    # the interactive sheets, received 2026-11-28 (one file each, solutions inside): one lesson each
    Sheet('S6_M3_B1_Binomial_Distribution_v2.html', 'lesson', '3p', 's6', 484532,
          '96e1bbc20230a19a9ce6e01b9e025f82f0551eece8659c0c1fc816907ead5905', '2026-11-28',
          {'3p_binomial': _route(range(1, 5), range(1, 13))}, {}),
    Sheet('S6_M3_C1_Counting_Ordered_Choices_v2.html', 'lesson', '3p', 's6', 375138,
          '18224b7fd65d682610728099a124a29e515af192a0460a531cef4d8e40075b09', '2026-11-28',
          {'3p_counting': _route(range(1, 8), range(1, 13))}, {}),
    Sheet('S6_M3_C2_Combinations_Pascal_v2.html', 'lesson', '3p', 's6', 427188,
          '3ac960352deed2bca15ca8ca480f24926eac020c1fc6b6f0c5ff0bfd8ac0e595', '2026-11-28',
          {'3p_combinations': _route(range(1, 6), range(1, 13))}, {}),
    Sheet('S6_M3_F1_Functions_from_Graphs_v2.html', 'lesson', '3p', 's6', 734161,
          '5c051e246a8b8db456ca3814573815a5c3125901c2ff52056e566eaac8d432b6', '2026-11-28',
          {'3p_functions_from_graphs': _route(range(1, 6), range(1, 13))}, {}),
    Sheet('S6_M3_F2_Quadratic_Functions_v2 (1).html', 'lesson', '3p', 's6', 1077451,
          '5555c1512de17bb796afcaa72fc6c5c9317dd5b0163674033ea8906b26cfd629', '2026-11-28',
          {'3p_quadratic_functions': _route(range(1, 8), range(1, 21))}, {}),
    Sheet('S6_M3_F3_Linear_Inverse_Exponential_v2.html', 'lesson', '3p', 's6', 639926,
          '92fc3dff796b0516aa168c9f9195ca3f9b1eb85907ea42477ec14aa05b0f6384', '2026-11-28',
          {'3p_linear_inverse_exponential': _route(range(1, 7), range(1, 13))}, {}),
    Sheet('S6_M3_F4_Rates_of_Change_v2.html', 'lesson', '3p', 's6', 629031,
          '691018db826f0a4b850d1085e0e834b5e624597e7fc02a747cfc53d7463789bd', '2026-11-28',
          {'3p_rate_of_change': _route(range(1, 6), range(1, 13))}, {}),
    Sheet('S6_M3_F5_Derivative_Function_v2.html', 'lesson', '3p', 's6', 740579,
          'd7e3103f70bdb306f2833d444fde2133ba7eea5e0c29eeb0f7bd444d04bd6c03', '2026-11-28',
          {'3p_derivative': _route(range(1, 6), range(1, 13))}, {}),
    Sheet('S6_M3_F6_Using_Derivatives_v2.html', 'lesson', '3p', 's6', 836317,
          '0456344bd5877bc21232f7c681bc3486e0b5de3b0a421dd7da1076e7fb70d3e2', '2026-11-28',
          {'3p_derivative_applications': _route(range(1, 7), range(1, 13))}, {}),
    Sheet('S6_M3_F7_Periodic_Models_v2.html', 'lesson', '3p', 's6', 722408,
          '24c8517aab2889e5bed781dea9aaf5ed801d69bea6ec116e5dae1a5e02627548', '2026-11-28',
          {'3p_periodic_models': _route(range(1, 7), range(1, 13))}, {}),
    Sheet('S6_M3_O2_Overview_of_Models.html', 'lesson', '3p', 's6', 499867,
          '6c4ce50ee4bb50016d2a9d3d14d9679ccb852ae5d43e7cc9843386ab6d303aa2', '2026-11-28',
          {'3p_models_overview': _route(range(1, 6), range(1, 13))}, {}),
    Sheet('S6_M3_P1_Probability_Rules_v2.html', 'lesson', '3p', 's6', 499034,
          '057aa606725adc47e5a414351616dc8fbc5941646728b4802e69cf1555df6b89', '2026-11-28',
          {'3p_probability_rules': _route(range(1, 6), range(1, 13))}, {}),
    Sheet('S6_M3_P2_Conditional_Probability_Bayes_v2.html', 'lesson', '3p', 's6', 458414,
          '2fb4ecd6b70150abe0a9976241e5c2e86360c4ed223c87a1308b105183bc1085', '2026-11-28',
          {'3p_conditional_probability': _route(range(1, 6), range(1, 13))}, {}),
    Sheet('S6_M3_R1_Random_Variables_v2.html', 'lesson', '3p', 's6', 487224,
          'f95d25d9c81761aff57859b54a692a960bf4c76bcf0c741a9a20088abcbfc002', '2026-11-28',
          {'3p_random_variables': _route(range(1, 5), range(1, 13))}, {}),
    Sheet('S7_M3_F1_Functions_Derivatives_Review_v2.html', 'lesson', '3p', 's7', 575378,
          'd7336a2db2738ef85d85fcfcb96dbf699cb0ee129e498404b06cbc6108f6edcf', '2026-11-28',
          {'3p_functions_review': _route(range(1, 7), range(1, 7))}, {}),
    Sheet('S7_M3_F2_Exponential_Function_v2.html', 'lesson', '3p', 's7', 445618,
          'daa764e1ac63cd7861ccbe3635c9d1dc897e25fa4cd6c2103f18317de694bce5', '2026-11-28',
          {'3p_exponential_function': _route(range(1, 6), range(1, 7))}, {}),
    Sheet('S7_M3_F3_Natural_Logarithm_v2.html', 'lesson', '3p', 's7', 437524,
          '5eb71aac171c8b93cbc3e45737eff044545545fe6d2dfc9264459005c66ab841', '2026-11-28',
          {'3p_natural_logarithm': _route(range(1, 6), range(1, 7))}, {}),
    Sheet('S7_M3_F4_Exp_Log_Models_v2.html', 'lesson', '3p', 's7', 373657,
          'cc7d88f63ceed38f161090c243920fad06190bff72eecbb13947ffaddce4e688', '2026-11-28',
          {'3p_exp_log_models': _route(range(1, 5), range(1, 6))}, {}),
    Sheet('S7_M3_F7_Integral_Calculus_Tool_v2.html', 'lesson', '3p', 's7', 618330,
          'e82c27f83047a325900fe80090e88e264e7f61711c51710bf22db47d387db17c', '2026-11-28',
          {'3p_integration_applications': _route(range(1, 6), range(1, 13))}, {}),
    Sheet('S7_M3_S1_Bivariate_Statistics_v2.html', 'lesson', '3p', 's7', 297002,
          '5223cb679ccbf544c0b15378e357e10e06b21c65cc958aa99487660f7b40765c', '2026-11-28',
          {'3p_bivariate_statistics': _route(range(1, 5), range(1, 11))}, {}),
    Sheet('S7_M3_S2_Normal_Distribution_v2.html', 'lesson', '3p', 's7', 407284,
          '0b6b720fcae33c413fa75898f64a8b1cd12eb6ba77b9dba783676cb405c8a2f9', '2026-11-28',
          {'3p_continuous_distributions': _route(range(1, 5), range(1, 10))}, {}),
    Sheet('S7_M3_S3_Hypothesis_Testing_v2.html', 'lesson', '3p', 's7', 474063,
          'af9a79b79c688a5113ffd169aae6cef7f93a958b5c23afa6ffbcc36c628261bf', '2026-11-28',
          {'3p_hypothesis_testing': _route(range(1, 6), range(1, 13))}, {}),
    Sheet('S7_M3_S4_Errors_Normal_Tests_v2.html', 'lesson', '3p', 's7', 398122,
          '5bfba35d091511c46b80ef6ced67436ff42c33326b29fbd2779a376dbc46d1d5', '2026-11-28',
          {'3p_test_errors': _route(range(1, 4), range(1, 11))}, {}),
    Sheet('S6_M5_B1_Binomial_Distribution_v2.html', 'lesson', '5p', 's6', 556489,
          'ff2759762b8de8b1c7d73291a8d5744463d35c811f8b276408515b35ff22758c', '2026-11-28',
          {'5p_binomial': _route(range(1, 4), range(1, 12))}, {}),
    Sheet('S6_M5_C1_Counting_Permutations_v2.html', 'lesson', '5p', 's6', 432793,
          'f08c58ac7e4fa0d219f3c3c06f57d04a44bde0438392e3e8e1ea93eab8eb9706', '2026-11-28',
          {'5p_counting': _route(range(1, 7), range(1, 13))}, {}),
    Sheet('S6_M5_C2_Combinations_v2.html', 'lesson', '5p', 's6', 514576,
          '18bb255a1b102be920a6d4ccd06b8de41acd716c37ae5b41c4a9809ffca1e5e2', '2026-11-28',
          {'5p_combinations': _route(range(1, 6), range(1, 13))}, {}),
    Sheet('S6_M5_C3_Pascal_Binomial_Theorem_v2.html', 'lesson', '5p', 's6', 873261,
          'd2ec435f4ed733918f66ba3b8cd240c520b378ada9c3e09f6abe435e559d22f4', '2026-11-28',
          {'5p_binomial_theorem': _route(range(1, 6), range(1, 13))}, {}),
    Sheet('S6_M5_D1_Discrete_Random_Variables_v2.html', 'lesson', '5p', 's6', 666585,
          'bcf2350f961142a4dbbdf1272443d3c568fda2a2531ca327205994207e19e2b4', '2026-11-28',
          {'5p_random_variables': _route(range(1, 5), range(1, 12))}, {}),
    Sheet('S6_M5_F1_Functions_Domain_Range_v2.html', 'lesson', '5p', 's6', 501290,
          '0007ff79c6c32c720f87246c872759ff7bc6caa0fb1315b577cd2c29ed55895b', '2026-11-28',
          {'5p_functions_domain_range': _route(range(1, 7), range(1, 7))}, {}),
    Sheet('S6_M5_F10_Rules_of_Differentiation_v2.html', 'lesson', '5p', 's6', 849815,
          'b61d04ceb7f311e7f2fd222601f0a33f1b5dfd9e2fa1d2f2035ff2ce68f0186d', '2026-11-28',
          {'5p_differentiation_rules': _route(range(1, 7), range(1, 13))}, {}),
    Sheet('S6_M5_F11_Applications_of_the_Derivative_v2.html', 'lesson', '5p', 's6', 758650,
          '09eb6da59df0d7cf6500a6384124ac081b1e423eae7a495a3845b010d9f11bb1', '2026-11-28',
          {'5p_derivative_applications': _route(range(1, 7), range(1, 13))}, {}),
    Sheet('S6_M5_F12_Exponentials_Logarithms_v2.html', 'lesson', '5p', 's6', 731615,
          '64042e1ea721723b4b578cc37b717417c1ae0098b11a2426231fa98376872e7b', '2026-11-28',
          {'5p_exp_log': _route(range(1, 6), range(1, 12))}, {}),
    Sheet('S6_M5_F2_Properties_of_Functions_v2.html', 'lesson', '5p', 's6', 597337,
          '9bfd54109121c1236aa8b9130b4d520ea054c898ce58b312d8553f84669fe9f5', '2026-11-28',
          {'5p_function_properties': _route(range(1, 5), range(1, 7))}, {}),
    Sheet('S6_M5_F3_Combining_Functions_v2.html', 'lesson', '5p', 's6', 715002,
          'ca3a3b1733fcaec6b4f62fc6d229fff028662efc062484d2c67ca68e20f3ed2c', '2026-11-28',
          {'5p_combining_functions': _route(range(1, 6), range(1, 10))}, {}),
    Sheet('S6_M5_F4_Inverse_Functions_v2.html', 'lesson', '5p', 's6', 462999,
          'e2975d716e67068052f0c3c416e22b47a4ea65881b1dc6d7b08f4840838f3281', '2026-11-28',
          {'5p_inverse_functions': _route(range(1, 5), range(1, 7))}, {}),
    Sheet('S6_M5_F6_Graph_Transformations_v2.html', 'lesson', '5p', 's6', 663721,
          '6cdaa32eb01d26eb8cf091d5b8479d5700b120932e15adb3ecaaf9e66c55b31f', '2026-11-28',
          {'5p_graph_transformations': _route(range(1, 8), range(1, 8))}, {}),
    Sheet('S6_M5_F7_Rational_Functions_Inequalities_v2.html', 'lesson', '5p', 's6', 478829,
          '604199c94ed4993335d795a862d86c3420b5d69bf64795345843ceaa07ae91a0', '2026-11-28',
          {'5p_rational_functions': _route(range(1, 5), range(1, 7))}, {}),
    Sheet('S6_M5_F8_Limits_Asymptotes_v2.html', 'lesson', '5p', 's6', 704714,
          '88497d3e038ce96aec4d6ba5a874f9ec106a0c459120894dbf520d101a6dd2a0', '2026-11-28',
          {'5p_limits': _route(range(1, 7), range(1, 9))}, {}),
    Sheet('S6_M5_F9_The_Derivative_v2.html', 'lesson', '5p', 's6', 586421,
          '301d94f1a29bf9d9c4da3d0df8df9abeaabc25482fd17160a27338130b996b14', '2026-11-28',
          {'5p_derivative': _route(range(1, 5), range(1, 12))}, {}),
    Sheet('S6_M5_P1_Probability_v2.html', 'lesson', '5p', 's6', 666108,
          'bab77eaffb3a1655df856972c919875d8df993f0e02fa0432466e42e0c572b26', '2026-11-28',
          {'5p_probability': _route(range(1, 7), range(1, 13))}, {}),
    Sheet('S6_M5_Q1_Sequences_v2.html', 'lesson', '5p', 's6', 605717,
          '07949974cd81f160690381c041991a6b921c40714712b38cc62977d1cbe0f19f', '2026-11-28',
          {'5p_sequences': _route(range(1, 5), range(1, 11))}, {}),
    Sheet('S6_M5_V1_Vectors_Distance_v2.html', 'lesson', '5p', 's6', 787053,
          'fe292665a3cb8b2fc9e5b5f89a7b13055aee9ccf9c4d38346553ddc48deceec6', '2026-11-28',
          {'5p_vectors_distance': _route(range(1, 6), range(1, 13))}, {}),
    Sheet('S6_M5_V2_Equations_of_a_Line_v2.html', 'lesson', '5p', 's6', 631475,
          'b05f00ed59d2164488cf4282c755bb1cd6815d21d8cbd010be79ae385541b1d8', '2026-11-28',
          {'5p_line_equations': _route(range(1, 5), range(1, 12))}, {}),
    Sheet('S6_M5_V3_Circles_v2.html', 'lesson', '5p', 's6', 730830,
          'e0bf6d3d08fece5cee5d790022bfd82cb28156ffbd7ceac05419a279c5e3003b', '2026-11-28',
          {'5p_circles': _route(range(1, 7), range(1, 13))}, {}),
    Sheet('S6_M5_V4_Intersecting_Lines_v2.html', 'lesson', '5p', 's6', 651684,
          '91cb9349f7a9ee123a574348422c2907ba084d4778636212fbc72bad8e28da46', '2026-11-28',
          {'5p_intersecting_lines': _route(range(1, 5), range(1, 13))}, {}),
    Sheet('S6_M5_V5_Scalar_Product_Angles_v2.html', 'lesson', '5p', 's6', 738847,
          'c6a3c70fa3fa8ee0985a25d8955214f82ac3dd8028a46beaf7aa3f6291cde62f', '2026-11-28',
          {'5p_scalar_product': _route(range(1, 7), range(1, 13))}, {}),
    Sheet('S6_M5_V6_Projection_Distances_v2.html', 'lesson', '5p', 's6', 622887,
          'a5628c4930a83cc704372cd5aab39814d80c22825955c0278ccef71cf3b40c5a', '2026-11-28',
          {'5p_projection_distances': _route(range(1, 5), range(1, 12))}, {}),
    Sheet('S6_M5_V7_Velocity_Motion_v2.html', 'lesson', '5p', 's6', 678915,
          '68b4fbf5811c4c3ed84e824224e37a5ce5a280d52627df0ba5215bb04cf8025c', '2026-11-28',
          {'5p_velocity_vectors': _route(range(1, 6), range(1, 12))}, {}),
    Sheet('S6_M5_Z1_Complex_Numbers_v2.html', 'lesson', '5p', 's6', 856481,
          'da6f08f9162b151a31f7c01b2c0e3cecf293ff675968c81b90f6f38ee6c09ee8', '2026-11-28',
          {'5p_complex_numbers_intro': _route(range(1, 6), range(1, 13))}, {}),
    Sheet('S7_M5_F1_Review_Bisection_v2.html', 'lesson', '5p', 's7', 549357,
          'a9c1a6ce7fd7a098e9f851833e624f5431fb4a133b26137654f281b4d8497e52', '2026-11-28',
          {'5p_functions_review': _route(range(1, 5), range(1, 6))}, {}),
    Sheet('S7_M5_F2_Composite_Inverse_v2.html', 'lesson', '5p', 's7', 682419,
          'a803b48a9c2bb912f13bc4e7b759e9a7427c6292cabde4b4c06fa62b218cb148', '2026-11-28',
          {'5p_composite_inverse': _route(range(1, 7), range(1, 7))}, {}),
    Sheet('S7_M5_F3_Trig_Functions_v2.html', 'lesson', '5p', 's7', 800665,
          'c08a531d505eeaf8d2930c803f78392e7494bc96737d1590c56d0515246c850b', '2026-11-28',
          {'5p_trig_functions': _route(range(1, 7), range(1, 7))}, {}),
    Sheet('S7_M5_F4_Exp_Log_v2.html', 'lesson', '5p', 's7', 699422,
          '1de29dcd920290c20800a5627c6490ba40f0a640c287469cbece09263cc99a48', '2026-11-28',
          {'5p_exp_log_functions': _route(range(1, 7), range(1, 7))}, {}),
    Sheet('S7_M5_F5_Limits_Compared_Growth_v2.html', 'lesson', '5p', 's7', 574299,
          'bf672bc9cb2f2c11ebdd2c48eaeec7de918705616fa995c0b8a983556923a8c7', '2026-11-28',
          {'5p_limits_growth': _route(range(1, 6), range(1, 6))}, {}),
    Sheet('S7_M5_F6_Asymptotes_v2.html', 'lesson', '5p', 's7', 550801,
          '5f320be6c736640d7564d4c7b57984b754c8b053016f2965534e24b6b0f76448', '2026-11-28',
          {'5p_asymptotes': _route(range(1, 6), range(1, 7))}, {}),
    Sheet('S7_M5_F7_Derivatives_Function_Study_v2.html', 'lesson', '5p', 's7', 701932,
          '78077f21386b2ba8eb6737be3ffd3647fc71e962016db7eca66f50e445c69512', '2026-11-28',
          {'5p_function_study': _route(range(1, 6), range(1, 7))}, {}),
    Sheet('S7_M5_F8_Optimisation_v2.html', 'lesson', '5p', 's7', 868620,
          '4aa53629a11a65d07b2121251373893cfadb8f9ae892674a8b9b37087c0adea6', '2026-11-28',
          {'5p_optimisation': _route(range(1, 6), range(1, 12))}, {}),
    Sheet('S7_M5_I1_Primitives_v2.html', 'lesson', '5p', 's7', 778437,
          'd88c8d3236a1d2206ee6f4d58287fba3d1a600c479a9d3f3d038642e4c35128a', '2026-11-28',
          {'5p_primitives': _route(range(1, 6), range(1, 12))}, {}),
    Sheet('S7_M5_I2_Definite_Integral_Areas_v2.html', 'lesson', '5p', 's7', 616321,
          'ffa12582e134a54595d47e3428649f34fb9b3f817e41c10c9b4ca66abdaa76f1', '2026-11-28',
          {'5p_definite_integral': _route(range(1, 5), range(1, 12))}, {}),
    Sheet('S7_M5_I3_Substitution_Parts_v2.html', 'lesson', '5p', 's7', 672191,
          '9d65417f96209fb4807564594a7f830d21bde6143ae91fc2f5aa4c40ecb8250a', '2026-11-28',
          {'5p_integration_techniques': _route(range(1, 7), range(1, 13))}, {}),
    Sheet('S7_M5_I4_Improper_Volumes_Numerical_v2.html', 'lesson', '5p', 's7', 378962,
          'ae5a696619a63da2ec603ccfc49e5f8a667d31ce37b119b7a8b61090ba664875', '2026-11-28',
          {'5p_improper_volumes': _route(range(1, 3), range(1, 9))}, {}),
    Sheet('S7_M5_Q1_Arithmetic_Geometric_Sequences_v2.html', 'lesson', '5p', 's7', 601222,
          '6dbba7acff5856bc067f227d3fbcf83c1736f28c71b506d0699659afebaa249f', '2026-11-28',
          {'5p_arithmetic_geometric_sequences': _route(range(1, 6), range(1, 13))}, {}),
    Sheet('S7_M5_Q2_Sums_Consecutive_Terms_v2.html', 'lesson', '5p', 's7', 608783,
          'b2380598df4f2abcb54b0ecb6010fc4429a06525ce6a3204c3069d7a506daad8', '2026-11-28',
          {'5p_sums_of_terms': _route(range(1, 6), range(1, 13))}, {}),
)
SUPERSEDED = {
    'S6_M3_Derivative_Revision.html': 'S6_M3_F5_Derivative_Function_v2.html',
    'S6_M5_Combinatorics_Revision.html': 'S6_M5_C1_Counting_Permutations_v2.html, S6_M5_C2_Combinations_v2.html and '
                                         'S6_M5_C3_Pascal_Binomial_Theorem_v2.html',
}


def sheet_by_hash(sha256):
    return next((s for s in SHEETS if s.sha256 == sha256), None)


def solutions_for(sheet):
    """The manifest entry of a sheet's solutions sheet (same name with _Solutions), or None."""
    name = sheet.name.replace('.html', '_Solutions.html')
    return next((s for s in SHEETS if s.name == name and s.kind == 'solutions'), None)


def lessons_for(course, year):
    return [lesson for lesson in LESSONS if lesson.course == course and lesson.year == year]


def lines_for(lesson_slug):
    """The lines a lesson names: those it teaches, then those it also uses, in syllabus order; for a review lesson,
    the earlier year's lines it goes back over."""
    also = set(ALSO.get(lesson_slug, ()))
    review = set(REVIEW.get(lesson_slug, '').split())
    return [line for line in LINES if line.lesson == lesson_slug or line.id in also or line.id in review]


def review_lines(lesson_slug):
    return tuple(REVIEW.get(lesson_slug, '').split())
