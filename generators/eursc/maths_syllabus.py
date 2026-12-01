"""European School mathematics S4-S5: the syllabus lines and what serves them.

Phase 0 of docs/EURSC_MATHS_S4_S5_PLAN.md. Pure data, no imports from the
generators: Phase 1 builds the `eursc/maths` pools from it, and
`scripts/eursc_maths_reuse_map.py` resolves it against the GCSE slots, checks it
and writes the slot-by-slot list (docs/EURSC_MATHS_REUSE.md).

Sources: Mathematics Syllabus S4-S5, 4 periods (2019-01-D-48-en-4) and
6 periods (2019-01-D-49-en-4). Line wording is a short paraphrase of the content
and learning objectives, which are mandatory; the final column (key contexts,
phenomena and activities, with the six icons, Extension among them) is
suggestions, so nothing in it is a line or a kind of its own. Checked against the
printed text on 2026-11-15; `check` is kept for a later doubt.

Line ids are `<course>.<year>.<domain><nn>`: course 4p or 6p, year s4 or s5,
domain A (algebra and number), G (geometry), S (statistics and probability).

Reuse references (GCSE maths, `TOPICS['gcse']['maths']`):

* `slug:family`  every practice slot of that GCSE topic whose records carry the
  family (the `alg` family is split by task, `alg:<task>`), and every MCQ entry
  of that topic that records it;
* `slug/fn`      one practice slot function (all tiers where it is a slot);
* `slug~regex`   bank MCQ items of that topic whose question matches (case
  insensitive); bank items record no family;
* a leading `-`  removes what the reference names from the line.
"""

COURSES = ('4p', '6p')
YEARS = ('s4', 's5')
DOMAINS = {'A': 'Algebra', 'G': 'Geometry', 'S': 'Statistics and probability'}

# Topic slugs (section 3 of the plan) and their year in each course.
TOPIC_PLACEMENT = {
    'calculations': {'4p': 's4', '6p': 's4'},
    'roots_surds': {'4p': 's4', '6p': 's4'},
    'powers_scientific_notation': {'4p': 's5', '6p': 's4'},
    'rational_indices': {'4p': 's5', '6p': 's5'},
    'proportionality': {'4p': 's4', '6p': 's4'},
    'linear_models': {'4p': 's4', '6p': 's4'},
    'simultaneous_equations': {'4p': 's4', '6p': 's4'},
    'polynomials': {'4p': 's4', '6p': 's4'},
    'pascal_binomial': {'4p': 's5', '6p': 's4'},
    'power_equations': {'4p': 's5', '6p': 's4'},
    'quadratic_models': {'4p': 's5', '6p': 's5'},
    'exponential_models': {'4p': 's5', '6p': 's5'},
    'logarithms': {'6p': 's5'},
    'periodic_models': {'4p': 's5', '6p': 's5'},
    'algorithms': {'4p': 's5', '6p': 's5'},
    'right_angled_triangles': {'4p': 's4', '6p': 's4'},
    'circles': {'6p': 's4'},
    'enlargement': {'4p': 's4', '6p': 's4'},
    'similar_triangles': {'4p': 's4', '6p': 's4'},
    'coordinates_vectors': {'6p': 's4'},
    'angles_radians': {'4p': 's5', '6p': 's5'},
    'unit_circle_trigonometry': {'6p': 's5'},
    'sine_cosine_rules': {'6p': 's5'},
    'vectors_2d': {'6p': 's5'},
    'solid_geometry': {'4p': 's5', '6p': 's5'},
    'data_collection': {'4p': 's4', '6p': 's4'},
    'organising_data': {'4p': 's4', '6p': 's4'},
    'averages_spread': {'4p': 's4', '6p': 's4'},
    'statistical_charts': {'4p': 's4', '6p': 's4'},
    'probability': {'4p': 's4', '6p': 's4'},
    'conditional_probability': {'4p': 's5', '6p': 's5'},
    'sampling_inference': {'4p': 's5', '6p': 's5'},
    'standard_deviation': {'4p': 's5', '6p': 's5'},
}

# New question kinds: number -> (what it asks, courses). N1 to N55 and N8b come
# from the plan (section 3); N56 to N71 were added in Phase 0 for lines that no
# GCSE slot serves. N60, N62 and N63 were folded into N47, N5 and N15; N68 (the
# sliding ladder) is served by a GCSE loci slot. The printed check (2026-11-15)
# retired N18 (Viète), N30 (Heron's algorithm) and N59 (percentage points): the
# syllabuses name them only in the final column, which is suggestions, not content.
NEW_KINDS = {
    'N1': ('Exact against approximate values (surds, fractions, π); which a calculator shows', COURSES),
    'N2': ('Σ and Δ notation in elementary sums and differences', ('6p',)),
    'N3': ('A rational number as a/b; terminating and recurring decimals; ℚ, ℝ and the number line', ('6p',)),
    'N4': ('√(a²) = |a| and the radical rules with their conditions', COURSES),
    'N5': ('SI prefixes (micro to exa) and the calculator E notation', ('4p',)),
    'N6': ('Accuracy against precision', ('4p',)),
    'N7': ('An index written as a root and back; a science formula rewritten with indices', COURSES),
    'N8': ('Is this table proportional, directly or inversely?', COURSES),
    'N8b': ('The graph of a direct or an inverse proportion, including a metric or currency conversion graph', COURSES),
    'N9': ('ax + by + c = 0 to y = mx + p and back', COURSES),
    'N10': ('Relation or function (vertical line test, a table, a diagram)', COURSES),
    'N11': ('Variable or parameter', COURSES),
    'N12': ('Degree, order, terms and coefficients of a polynomial; polynomials in two variables', COURSES),
    'N13': ("Pascal's triangle and (x + 1)ⁿ, (a + b)ⁿ", COURSES),
    'N14': ('(a ± b)³', ('4p',)),
    'N15': ('y = axⁿ from a table or a graph; solve axⁿ = b and ax² + bx = 0', COURSES),
    'N16': ('y = a(x − p)² + q from a, p, q: vertex, axis, the effect of each parameter', COURSES),
    'N17': ('The factor theorem: f(x) = (x − a)·g(x)', ('6p',)),
    'N19': ('The sign of h = f·g, f and g linear (sign table, intervals)', ('6p',)),
    'N20': ('The growth factor per time unit, and its link to a percentage', COURSES),
    'N21': ('Linear or exponential, from a table', COURSES),
    'N22': ('Solve aˣ = k from a graph or a table of values (inequalities in 6P)', COURSES),
    'N23': ('A logarithm from a power', ('6p',)),
    'N24': ('The log rules', ('6p',)),
    'N25': ('Simple exponential and logarithmic equations, checked in the original', ('6p',)),
    'N26': ('Period, amplitude and midline from a graph', COURSES),
    'N27': ('y = a·sin(b(x + c)) + d: the effect of each parameter', COURSES),
    'N28': ('Trace a flowchart', COURSES),
    'N29': ('Trace a loop with a condition; the value of a variable after n steps', COURSES),
    'N31': ('Properties of a right-angled triangle: half a rectangle, the circumcentre, the median to the hypotenuse, complementary angles', ('6p',)),
    'N32': ('The intercept theorem with two transversals, and its converse (parallel lines)', COURSES),
    'N33': ('Coordinates in a frame (O, I, J) that is not at right angles', ('6p',)),
    'N34': ('Degrees to radians and back', COURSES),
    'N35': ('Exact values in radians (0, π/6, π/4, π/3, π/2)', COURSES),
    'N36': ('Oriented angles; complementary, supplementary and associated angles on the unit circle', ('6p',)),
    'N37': ('sin² x + cos² x = 1', ('6p',)),
    'N38': ('sin x = a, cos x = a, tan x = a on an interval or on ℝ (also quadratic in sin or cos)', ('6p',)),
    'N39': ('Addition, subtraction and double-angle formulas with numbers', ('6p',)),
    'N40': ('Components in a basis; linear dependence and independence', ('6p',)),
    'N41': ('The scalar product (components, |u||v|cos θ)', ('6p',)),
    'N42': ('Orthogonality and the angle between two vectors; orthonormal basis', ('6p',)),
    'N43': ('Level of measurement: nominal, ordinal, interval, ratio', COURSES),
    'N44': ('A misleading graph or claim (scale, base, selection)', COURSES),
    'N45': ("Simpson's paradox", ('6p',)),
    'N46': ('Relative and cumulative frequency columns, as fractions and percentages', COURSES),
    'N47': ('Which average to use, and what one extreme value does to the mean, median and mode', COURSES),
    'N48': ('P(A ∩ B) = P(A)·P(B) as a test of independence', COURSES),
    'N49': ('Bias in a sample or a survey; leading questions and exhaustive answers (4P)', COURSES),
    'N50': ('Stratified sampling', ('4p',)),
    'N51': ('Sample variation from simulated samples', COURSES),
    'N52': ('Population and sample; what a sample can claim; the enquiry cycle (6P)', COURSES),
    'N53': ('The standard deviation of up to six values (population and sample)', COURSES),
    'N54': ('Mean ± 1, 2 or 3 standard deviations', ('4p',)),
    'N55': ('A linear change of the data: its effect on the mean and the standard deviation', ('6p',)),
    'N56': ('A product by an identity (19 × 21 = 20² − 1, 49² = (50 − 1)²)', ('4p',)),
    'N57': ('tan x = sin x / cos x, from the sides of a right-angled triangle', COURSES),
    'N58': ('What an enlargement keeps (angles, parallel lines, ratios) and what it changes', COURSES),
    'N61': ('A histogram with equal class widths (frequency on the vertical axis)', COURSES),
    'N64': ('Lengths in a pyramid or a cone from a plane section; the surface area of a pyramid (4P)', COURSES),
    'N65': ('Compare two data sets by mean and standard deviation', COURSES),
    'N66': ('Find the division by zero in a false proof', ('6p',)),
    'N67': ('The proof that √2 is irrational, steps in order', ('6p',)),
    'N69': ('AB = CD exactly when AC = BD (the parallelogram ABDC)', ('6p',)),
    'N70': ('Which transformations keep equal vectors equal; isometries', ('6p',)),
    'N71': ('The proof of the sine or the cosine rule, steps in order', ('6p',)),
    # Phase 4: the GCSE slots that serve "use in triangles" are higher tier only, so the foundational band of the
    # sine and cosine rules has its own one-step uses
    'N71b': ('The cosine rule, the sine rule and the area formula used once in a labelled triangle', ('6p',)),
    # Phase 6: the review found "exhaustive" in no question although both S4 syllabuses name it
    'N72': ('Exhaustive and mutually exclusive events on a sample space', ('4p', '6p')),
}

# What each wording flag of the reuse list means for a European School question. Since Phase 1 the GCSE text is
# reworded on the finished problem (generators/shared/conventions.py); the flag says which rule does it.
WORDING = {
    'money_gbp': 'euros and cents (conventions, every question)',
    'standard_form': '"scientific notation" (conventions, every question)',
    'line_c': 'y = mx + p (conventions rule line_p, named in SLOT_RULES)',
    'imperial': 'left out (EXCLUDED): no metric branch',
    'uk_context': 'S4 and S5 for Year 10 and 11 (conventions, every question)',
    'gcse_word': 'no "GCSE" in the text (conventions, every question)',
    'bidmas': '"the order of operations", not BIDMAS (conventions, every question)',
}

# Reused GCSE slots whose text needs a rule of conventions.py that is too risky for every question.
SLOT_RULES = {
    'graphs/_gra_found_05': ('line_p',),
    'graphs/_gra_diff_01': ('line_p',),
    'graphs/gcse_gra_line_through_two_points': ('line_p',),
    'graphs/gcse_gra_parallel_through_point': ('line_p',),
    'graphs/gcse_gra_perpendicular_bisector': ('line_p',),
    'graphs/gcse_gra_perpendicular_line': ('line_p',),
    'simultaneous_equations/_sim_d_apples_oranges': ('pence',),
    'decimals/gcse_dec_practice_word_total': ('pence',),
    'graphical_simultaneous_equations/_gsim_d_find_second_constant': ('line_p',),
    'changing_the_subject/_cts_f_two_step_y_mx_c': ('line_p',),
}

# GCSE slots and bank items a line names but no European School pool may serve (same reference syntax as a
# line's reuse list), with the reason.
EXCLUDED = {
    'simultaneous_equations/gcse_sim_equal_cost': 'a taxi fare per mile (imperial units)',
    'ratio_proportion/_ratio_diff_02': 'an exchange rate from pounds to euros, which rewording cannot fix',
    "bidmas~stand for": 'asks what a letter of BIDMAS stands for',
    'trigonometry~SOH CAH TOA': 'asks what a mnemonic the syllabus does not use helps to remember',
}

# Pupil-facing topic names (Phase 1 registers the topics whose year is built).
TOPIC_NAMES = {
    'calculations': 'Calculations and Number',
    'roots_surds': 'Squares, Roots and Surds',
    'powers_scientific_notation': 'Powers and Scientific Notation',
    'rational_indices': 'Negative and Rational Indices',
    'proportionality': 'Direct and Inverse Proportion',
    'linear_models': 'Linear Models',
    'simultaneous_equations': 'Simultaneous Equations',
    'polynomials': 'Polynomials',
    'pascal_binomial': "Expansions and Pascal's Triangle",
    'power_equations': 'Power Functions and Equations',
    'quadratic_models': 'Quadratic Models',
    'exponential_models': 'Exponential Growth and Decay',
    'logarithms': 'Logarithms',
    'periodic_models': 'Periodic Models',
    'algorithms': 'Algorithms and Programs',
    'right_angled_triangles': 'Right-Angled Triangles',
    'circles': 'Circles',
    'enlargement': 'Enlargement',
    'similar_triangles': 'Congruent and Similar Triangles',
    'coordinates_vectors': 'Coordinates and Vectors',
    'angles_radians': 'Degrees and Radians',
    'unit_circle_trigonometry': 'The Unit Circle',
    'sine_cosine_rules': 'Sine and Cosine Rules',
    'vectors_2d': 'Vectors in the Plane',
    'solid_geometry': 'Solid Geometry',
    'data_collection': 'Collecting Data',
    'organising_data': 'Organising Data',
    'averages_spread': 'Averages and Spread',
    'statistical_charts': 'Statistical Charts',
    'probability': 'Probability',
    'conditional_probability': 'Conditional Probability',
    'sampling_inference': 'Sampling and Inference',
    'standard_deviation': 'Standard Deviation',
}

# The domain (unit heading) of each topic.
TOPIC_DOMAIN = {t: ('G' if t in ('right_angled_triangles', 'circles', 'enlargement', 'similar_triangles',
                                 'coordinates_vectors', 'angles_radians', 'unit_circle_trigonometry',
                                 'sine_cosine_rules', 'vectors_2d', 'solid_geometry')
                    else 'S' if t in ('data_collection', 'organising_data', 'averages_spread', 'statistical_charts',
                                      'probability', 'conditional_probability', 'sampling_inference',
                                      'standard_deviation')
                    else 'A') for t in TOPIC_PLACEMENT}


def _l(lid, topic, text, reuse=(), new=(), tech='', limit='', check=''):
    course, year, rest = lid.split('.')
    return {'id': lid, 'course': course, 'year': year, 'domain': rest[0], 'topic': topic, 'text': text,
            'reuse': tuple(reuse), 'new': tuple(new), 'tech': tech, 'limit': limit, 'check': check}


_CALC = ('bidmas:arith', 'bidmas:num_directed', 'bidmas:product', 'bidmas:quotient', 'bidmas:bidmas_brackets',
         'bidmas:bidmas_sub_neg', 'bidmas:bidmas_fraction_bar', 'bidmas:bidmas_fraction_bar_neg',
         'fdp:frac_add_sub', 'fdp:frac_mul_div', 'fdp:frac_mixed_add_sub', 'fdp:frac_mixed_mul_div',
         'decimals:arith', 'decimals:product', 'decimals:quotient', 'number:num_directed',
         'bidmas/gcse_bidmas_neg_indices_division', 'bidmas~.', 'decimals~[0-9] ?[-+×÷] ?[0-9]|=$')
_RULES = ('bidmas:bidmas_missing', 'bidmas:bidmas_inverse_check', 'bidmas:bidmas_root_mix', 'algebra:alg:simplify',
          'algebra:alg:substitute', 'algebra/algebra_practice_expand_single',
          'algebra/algebra_practice_expand_two_brackets', 'algebra~^simplify|^expand: 3')
_PRIMES = ('multiples_factors:mf_factors_list', 'multiples_factors:mf_factor_count', 'multiples_factors:mf_factor_pairs',
           'multiples_factors:mf_factor_of', 'multiples_factors:mf_is_prime', 'multiples_factors:mf_multiple',
           'multiples_factors:mf_next_multiple', 'multiples_factors:mf_multiples_between', 'multiples_factors:mf_divisibility',
           'multiples_factors:mf_common_factor_count', 'multiples_factors:mf_pf_exponents', 'multiples_factors:mf_primes_between',
           'multiples_factors:mf_factor_count_primes', 'multiples_factors:num_prime_factors', 'multiples_factors:mf_square_multiplier',
           'number:num_prime_factors', 'multiples_factors~prime|factor|multiple')
_HCF_LCM = ('multiples_factors:num_hcf', 'multiples_factors:num_lcm', 'multiples_factors:mf_hcf3', 'multiples_factors:mf_lcm3',
            'multiples_factors:mf_hcf_fraction', 'multiples_factors:mf_buses', 'multiples_factors:mf_laps',
            'multiples_factors:mf_other_number', 'multiples_factors:num_hcf_lcm', 'number:num_hcf_lcm',
            'multiples_factors~hcf|lcm|tile|buses')
_FDP = ('fdp:fdp_decimal_to_fraction', 'fdp:fdp_fraction_to_pct', 'fdp:fdp_decimal_to_pct', 'fdp:fdp_pct_to_decimal',
        'fdp:fdp_pct_to_fraction', 'fdp:quotient', 'fdp:order_values', 'decimals:fdp_decimal_to_fraction',
        'decimals:num_order', 'decimals:order_values', 'decimals:num_round_dp', 'number:num_round_dp', 'number:num_order',
        'number:num_compare', 'fdp~as a (decimal|percentage|fraction)|largest|equals 1/2', 'decimals~as a (decimal|fraction)|largest|round')
_SURD_BASIC = ('surds/gcse_surds_simplify', 'surds/gcse_surds_add_subtract', 'surds/gcse_surds_practice_divide',
               'surds/gcse_surds_multiply', 'surds/gcse_surds_simplify_multiple', 'surds/gcse_surds_practice_compare',
               'surds/gcse_surds_practice_mixed_simplify', 'surds/gcse_surds_expand_simple', 'surds/gcse_surds_square_bracket',
               'surds/gcse_surds_practice_double_bracket', 'surds/gcse_surds_practice_perimeter_exact', 'surds/gcse_surds_exact_area',
               'surds/gcse_surds_expand_diff_subtract', 'surds:surds_add_like', 'surds:surds_multiply_coef', 'surds:surds_square',
               'surds:surds_match_simplified', 'surds:surds_expand_single', 'surds:surds_pythagoras',
               'surds~simplif|equals|√[0-9]+ [-+×÷]|\\(√5\\)|expand \\(2')
_RATIONALISE_A = ('surds/gcse_surds_rationalise_simple', 'surds:surds_rationalise_coef', 'surds~rationalise: 1/√')
_RATIONALISE_CONJ = ('surds/gcse_surds_rationalise_compound', 'surds/gcse_surds_practice_rationalise_binomial_diff',
                     'surds~1/\\(√5 - √3\\)')
_INDEX_LAWS = ('number:num_index_mult', 'number:num_index_div', 'number:num_index_pow', 'number:num_power',
               'algebra/algebra_practice_index_laws_simplify', 'algebra/algebra_practice_index_laws_coefficients',
               'bidmas:bidmas_root_mix', 'bidmas/gcse_bidmas_power', 'bidmas/gcse_neg_powers', 'bidmas~²|\\^2', 'algebra~3x² × 2x')
_SCI = ('number:num_to_standard_form', 'number:num_from_standard_form', 'number:num_sf_product', 'number:num_sf_quotient',
        'number:num_sf_total', 'number:num_sf_difference', 'number:num_sf_mixed', 'number:num_compare_sf',
        'number:num_round_sf', 'number:num_product_sf', 'number:num_scale_pow10', 'decimals:num_scale_pow10')
_NEG_FRAC_INDEX = ('number:num_neg_index', 'number:num_frac_index', 'number:num_zero_neg_index', 'number:num_find_index')
_DIRECT = ('ratio_proportion:prop_direct', 'ratio_proportion:prop_scale', 'ratio_proportion:ratio_unitary',
           'ratio_proportion:ratio_holiday', 'ratio_proportion:num_best_value')
_INVERSE = ('ratio_proportion:prop_inverse', 'ratio_proportion:prop_plumbers', 'changing_the_subject/_cts_d_inverse_proportion')
_FUNC = ('functions/_fn_f_meaning_notation', 'functions/_fn_f_evaluate_linear', 'functions/_fn_f_input_output',
         'functions/_fn_f_machine_find_input', 'functions/_fn_f_machine_add_then_multiply', 'functions/gcse_fn_f_negative_input',
         'functions/_fn_f_find_input_linear', 'functions/_fn_i_sum_two_values', 'graphs:alg:gr_subst')
_LINE_BASICS = ('graphs:alg:gr_gradient2', 'graphs:alg:gr_yint', 'graphs:alg:gr_equation_from', 'graphs:gr_gradient_graph',
                'graphs:gr_line_two_points', 'graphs:gr_x_intercept', 'graphs:gr_missing_coordinate', 'graphs:alg:gr_line_multipart',
                'graphs:alg:gr_quadrant', 'graphs:alg:gr_midpoint', 'graphical_simultaneous_equations:alg:gsim_gradient',
                'graphical_simultaneous_equations:alg:gsim_intercept')
_LINE_RELATED = ('graphs:alg:gr_speed', 'graphs:alg:gr_journey', 'equations_inequalities:alg:solve_linear',
                 'algebra:alg:solve_linear', 'equations_inequalities:alg:verify_solution', 'equations_inequalities:alg:equal_exprs',
                 'equations_inequalities~^(what is the solution|solve 5|the solution to)', 'algebra~^solve: [0-9]?x [-+] |^solve: [0-9]x =|^solve: 2\\(')
_PARALLEL_PERP = ('graphs:alg:gr_parallel', 'graphs:gr_parallel_through', 'graphs:gr_perp_gradient', 'graphs:gr_perp_line',
                  'graphs:gr_perp_bisector')
_SIM_LINEAR = ('simultaneous_equations:alg:solve_system', 'simultaneous_equations:linear_system_2', 'simultaneous_equations:sim_ages',
               'simultaneous_equations:sim_equal_cost', 'simultaneous_equations:sim_expr_value', 'simultaneous_equations:sim_parallel_k',
               'simultaneous_equations:sim_sub_solution', 'simultaneous_equations:sim_two_item_check', 'simultaneous_equations:alg:keyed_text',
               'equations_inequalities/_eq_inter_simult_elim', 'equations_inequalities/_eq_inter_simult_sub',
               'equations_inequalities/_eq_inter_simult_elimination_general_var', 'equations_inequalities/_eq_diff_simult_non_integer',
               'equations_inequalities/_eq_diff_simult_linear_pair_var', 'algebra/algebra_practice_simultaneous',
               'graphical_simultaneous_equations/_gsim_f_read_intersection', 'graphical_simultaneous_equations/_gsim_f_which_point_on_both',
               'graphical_simultaneous_equations/_gsim_f_how_many_solutions_lines', 'graphical_simultaneous_equations/_gsim_f_read_y_at_crossing',
               'graphical_simultaneous_equations/_gsim_f_meaning_of_crossing', 'graphical_simultaneous_equations/_gsim_f_solve_from_equations',
               'graphical_simultaneous_equations/_gsim_f_read_x_at_crossing', 'graphical_simultaneous_equations/_gsim_i_standard_form_pair',
               'graphical_simultaneous_equations/_gsim_i_equations_from_graph', 'graphical_simultaneous_equations/_gsim_i_negative_gradient',
               'graphical_simultaneous_equations/_gsim_i_no_solution_parallel', 'graphical_simultaneous_equations/_gsim_i_cost_at_break_even',
               'graphical_simultaneous_equations/_gsim_d_cheaper_up_to', 'graphical_simultaneous_equations/_gsim_d_find_second_constant',
               'graphical_simultaneous_equations/_gsim_d_context_graph', 'graphs:alg:gr_intersect',
               'simultaneous_equations~.', 'equations_inequalities~simultaneously|which pair satisfies', 'algebra~simultaneously')
_POLY_SIMPLIFY = ('algebra:alg:simplify', 'algebra:alg_form_expr', 'algebra~^simplify')
_POLY_MULT = ('algebra:alg:expand', 'algebra~^expand')
_FACT_COMMON = ('algebra/algebra_practice_factorise_hcf', 'algebra/algebra_practice_factorise_simple', 'algebra~factorise: 6x')
_FACT_QUAD = ('algebra/algebra_practice_factorise', 'algebra/algebra_practice_factorise_quadratic')
_IDENTITIES = ('algebra/algebra_practice_difference_two_squares', 'algebra/algebra_practice_expand_binomial',
               'algebra/algebra_practice_expand_two_brackets', 'algebra~x² - 9|\\(x \\+ 3\\)\\(x \\+ 2\\)',
               'equations_inequalities~equivalent to \\(x\\+4\\)')
_PYTH = ('pythagoras:pyth_hyp', 'pythagoras:pyth_leg', 'pythagoras:pyth_is_right', 'trigonometry:pyth_hyp', 'trigonometry:pyth_leg',
         'trigonometry:pyth_is_right', 'pythagoras:pyth_student_check', '-pythagoras/_py_i8_cone_slant', '-trigonometry/_trig_inter_bearing',
         'pythagoras~right triangle has|pythagoras|right-angled|hypotenuse')
_PYTH_2D = ('pythagoras:pyth_rhombus', 'pythagoras:pyth_ladder_slide', 'pythagoras:pyth_ladder_two', 'pythagoras:pyth_perimeter',
            'pythagoras:pyth_isosceles_height', 'pythagoras:pyth_area_to_sides', 'pythagoras:pyth_square_area_diag', 'pythagoras:pyth_dist',
            'pythagoras:pyth_dist_surd', 'pythagoras:pyth_journey', 'pythagoras:pyth_algebraic', 'pythagoras:pyth_cut_corner',
            'pythagoras:pyth_two_triangles', 'pythagoras:pyth_roof_truss', 'graphs:alg:gr_midpoint',
            'pythagoras~rectangle|distance|ladder')
_TRIG_RIGHT = ('trigonometry:trig_side', 'trigonometry:trig_angle', 'trigonometry:trig_isosceles_apex',
               'trigonometry~sin\\\\theta = opposite|tan\\\\theta|soh cah toa')
_ELEV = ('trigonometry/_trig_inter_elevation', 'trigonometry/_trig_inter_depression', 'trigonometry~elevation|depression')
_ENLARGE = ('transformations/_trans_found_enlarge_origin', 'transformations/_trans_inter_enlarge_not_origin',
            'transformations/_trans_inter_enlarge_frac_sf', 'transformations/_trans_inter_describe_enlargement_full',
            'transformations:trans_enlarge_centre', 'transformations~enlarged by scale factor 3')
_ENLARGE_NEG = ('transformations/_trans_inter_enlarge_neg_sf', 'transformations/_trans_diff_negative_enlarge_describe',
                'transformations/_trans_diff_fractional_neg_sf')
_SCALE = ('similarity_congruence:sim_sf', 'similarity_congruence:sim_scale_length', 'similarity_congruence:sim_model',
          'similarity_congruence:sim_map_length', 'similarity_congruence:sim_map_area', 'ratio_proportion:ratio_map_scale',
          'ratio_proportion:ratio_hike', 'similarity_congruence~map scale')
_AREA_VOL_FACTOR = ('similarity_congruence:sim_area_k', 'similarity_congruence:sim_area_down', 'similarity_congruence:sim_lsf_from_area',
                    'similarity_congruence:sim_area_ratio', 'similarity_congruence:sim_lsf_two', 'similarity_congruence:sim_vol_k',
                    'similarity_congruence:sim_vol_from_lengths', 'similarity_congruence:sim_dim_from_vol',
                    'similarity_congruence:sim_vol_sa', 'similarity_congruence:sim_cone_scale', 'transformations:sim_area_k',
                    'transformations:sim_k_from_area', 'mensuration:mens_similar', 'mensuration:mens_similar_cuboids',
                    'similarity_congruence~scale factor|ratio of their|volume ratio', 'transformations~area of the image|area 108',
                    'mensuration~similar')
_CONGRUENT_SIMILAR = ('similarity_congruence:sim_congruence', 'similarity_congruence:sim_tri_angles', 'similarity_congruence:sim_sides',
                      'similarity_congruence:sim_chain', 'similarity_congruence:sim_alg_prop', 'similarity_congruence:sim_series',
                      'similarity_congruence:sim_altitude', 'similarity_congruence:sim_quad_prop', 'similarity_congruence:sim_rect_alg',
                      'similarity_congruence:sim_quad_angles', 'similarity_congruence:sim_shadow', 'transformations:trans_cs',
                      'similarity_congruence~congruen|triangle abc ~|corresponding angles')
_INTERCEPT = ('similarity_congruence:sim_parallel', 'similarity_congruence:sim_overlap', 'similarity_congruence:sim_bpt',
              'similarity_congruence~de ∥ bc')
_FREQ_TABLES = ('statistics:stats_freq_mean', 'statistics:stats_table_mode', 'statistics:stats_table_median',
                'statistics:stats_two_way_read', 'statistics:stats_two_way_complete', 'statistics:stats_missing_freq',
                'statistics:stats_median_class', 'statistics:stats_midpoint')
_AVERAGES = ('statistics:stats_list', 'statistics:stats_table_mode', 'statistics:stats_table_median', 'statistics:stats_freq_mean',
             'statistics:stats_missing_value', 'statistics:stats_missing_freq', 'statistics:stats_combined_mean', 'decimals:dec_mean')
_QUARTILES = ('statistics:stats_stem_leaf', 'statistics:stats_box', 'statistics:stats_cf', 'statistics:stats_compare')
_PROB_BASIC = ('probability:prob_sample_space', 'probability:prob_coins', 'probability:prob_die', 'probability:prob_die_or',
               'probability:prob_bag')
_VENN = ('probability:prob_venn2', 'probability:prob_venn_set', 'probability:prob_venn3_parts', 'probability:prob_venn3_clues',
         'probability:prob_union')
_TREE = ('probability:prob_tree', 'probability:prob_three_same', 'probability:prob_at_least_one', 'probability:prob_two_day',
         'probability:prob_freq_tree_fill', 'probability:prob_counters_algebraic')
_EVENTS = ('probability:prob_complement', 'probability:prob_independent', 'probability:prob_union', 'probability:prob_die_or',
           'probability:prob_relative', 'probability:prob_expected')
_COND = ('probability:prob_conditional', 'probability:prob_freq_tree_cond', 'probability:prob_two_day', 'probability:prob_which_bag',
         'probability:prob_two_way', 'probability:prob_three_same', 'probability:prob_counters_algebraic', 'probability:prob_tree',
         'statistics:stats_two_way_percent')
_LAWS = ('probability:prob_complement', 'probability:prob_union', 'probability:prob_die_or', 'probability:prob_venn2',
         'probability:prob_venn_set', 'probability:prob_independent_union', 'probability:prob_two_way')
_QUAD_GRAPH = ('graphs:alg:gr_quad_features', 'graphs:alg:gr_roots', 'graphs:gr_transform_point', 'functions/_fn_d_multipart_quadratic_graph',
               'graphical_simultaneous_equations/_gsim_d_horizontal_line_roots', 'graphical_simultaneous_equations/_gsim_i_parabola_two_solutions',
               'graphical_simultaneous_equations/_gsim_i_parabola_read_one_point', 'graphical_simultaneous_equations/_gsim_d_read_roots_then_check',
               'completing_the_square/gcse_cts_f_read_min_value', 'completing_the_square/gcse_cts_f_line_of_symmetry')
_QUAD_SOLVE_6P = ('equations_inequalities/_eq_diff_quadratic_factorise', 'equations_inequalities/_eq_diff_quadratic_formula',
                  'equations_inequalities/_eq_diff_quadratic_formula_generated', 'equations_inequalities/_eq_diff_complete_square_solve',
                  'equations_inequalities/_eq_diff_complete_square', 'algebra/algebra_practice_quadratic_1', 'algebra/algebra_practice_factorise',
                  'completing_the_square:alg:complete_square', 'completing_the_square:alg:solve_poly', 'completing_the_square:cts_hence_solve',
                  'completing_the_square:alg:cts_half', 'completing_the_square:alg:cts_missing_constant', 'completing_the_square:alg:cts_square_the_half',
                  'completing_the_square:alg:show_that_square', 'completing_the_square:cts_a_minus_sq', 'completing_the_square:cts_q_given_p',
                  'completing_the_square:cts_from_vertex', 'equations_inequalities~x\\^2 - 5x|x\\^2 \\+ 2x - 8', 'algebra~x² - 5x')
_VERTEX = ('completing_the_square:alg:min_point', 'completing_the_square:alg:min_x', 'completing_the_square:cts_min_read',
           'completing_the_square:cts_min_nonmonic', 'completing_the_square:alg:extremum_value', 'graphs:alg:gr_quad_features')
_DISCRIMINANT = ('completing_the_square:cts_count_roots', 'quadratic_simultaneous_equations:alg:qsim_count',
                 'quadratic_simultaneous_equations:qsim_tangent_k', 'quadratic_simultaneous_equations:qsim_largest_k_miss',
                 'graphical_simultaneous_equations:alg:gsim_tangent_k', 'graphical_simultaneous_equations/_gsim_d_line_misses_parabola',
                 'graphical_simultaneous_equations/_gsim_d_tangent_one_solution', 'graphical_simultaneous_equations/_gsim_i_parabola_count_intersections',
                 'equations_inequalities~discriminant')
_LINE_PARABOLA = ('quadratic_simultaneous_equations:alg:qsim_solve', 'quadratic_simultaneous_equations:alg:qsim_x_values',
                  'quadratic_simultaneous_equations:alg:qsim_find_y', 'quadratic_simultaneous_equations:alg:point_on_both',
                  'quadratic_simultaneous_equations:alg:substituted_equation', 'quadratic_simultaneous_equations:alg:solve_poly',
                  'quadratic_simultaneous_equations:qsim_sub_coeffs', 'quadratic_simultaneous_equations:qsim_y_from_x',
                  'quadratic_simultaneous_equations:qsim_midpoint', 'quadratic_simultaneous_equations:alg:keyed_text',
                  '-quadratic_simultaneous_equations/gcse_qsim_f_circle_line_y', '-quadratic_simultaneous_equations/gcse_qsim_i_circle_line',
                  '-quadratic_simultaneous_equations/gcse_qsim_i_hyperbola_line', '-quadratic_simultaneous_equations/gcse_qsim_d_circle_show_that',
                  'graphs:alg:gr_quad_intersection', 'graphical_simultaneous_equations/_gsim_d_both_parabola_points',
                  'graphical_simultaneous_equations/_gsim_i_verify_algebra_from_graph', 'equations_inequalities/_eq_diff_simult_one_quadratic')
_QUAD_PROBLEMS = ('equations_inequalities/_eq_diff_quadratic_from_geometry', 'equations_inequalities/_eq_diff_quadratic_from_consecutive',
                  'algebra/algebra_practice_form_quadratic_area', 'quadratic_simultaneous_equations/_qsim_d_word_problem',
                  'completing_the_square/_cts_d_minimum_value_word')
_EXPONENTIAL = ('number:num_compound', 'number:num_reverse_compound', 'number:num_two_pct_changes', 'fdp:fdp_simple_vs_compound',
                'fdp:num_two_pct_changes', 'graphs:gr_exponential', 'fdp~increased by 10% then|15% increase then')
_TRIG_GRAPH = ('trigonometry:trig_graph_feature', 'trigonometry:trig_graph_read')
_EXACT = ('trigonometry:trig_exact', 'trigonometry:trig_exact_expr', 'trigonometry:trig_sin2_cos2_30', 'trigonometry~exact value')
_SPACE = ('pythagoras:pyth_space_diag', 'pythagoras:pyth_space_diag_two', 'pythagoras:pyth_cube_diag', 'trigonometry:trig_3d_angle',
          'pythagoras/_py_i8_cone_slant', 'mensuration/_mens_diff_cone_height_from_slant', 'mensuration/_mens_diff_cone_slant_from_height',
          'pythagoras~space diagonal', 'trigonometry~3d trigonometry')
_SURFACE = ('mensuration:mens_cuboid_sa', 'mensuration:mens_cyl_sa', 'mensuration:mens_cone_sa_slant', 'mensuration:mens_cone_sa_height',
            'mensuration:mens_sphere_sa', 'mensuration:mens_hemi_cone_sa', 'mensuration:mens_tri_prism_sa', 'mensuration:mens_exact_pi_cyl',
            'mensuration:mens_silo', 'mensuration~surface area')
_VOLUME = ('mensuration:mens_cuboid_vol', 'mensuration:mens_tri_prism_vol', 'mensuration:mens_cyl_vol', 'mensuration:mens_cone_vol',
           'mensuration:mens_sphere_vol', 'mensuration:mens_pyramid_vol', 'mensuration:mens_prism_compound', 'mensuration:mens_cyl_height',
           'mensuration:mens_sphere_radius_from_volume', 'mensuration:mens_cone_vol_from_slant', 'mensuration:mens_cyl_hemisphere',
           'mensuration:mens_frustum', 'mensuration:mens_frustum_tank', 'mensuration:mens_tank', 'mensuration:mens_fill_time',
           'mensuration:mens_submerged_rise', 'mensuration:mens_cone_container', 'mensuration:mens_open_box', 'mensuration:mens_cyl_mass',
           'similarity_congruence:sim_frustum', 'mensuration~volume|frustum|silo')
_CIRCLE_MEAS = ('mensuration:mens_circle_area', 'mensuration:mens_circumference', 'mensuration:mens_diameter', 'mensuration:mens_arc',
                'mensuration:mens_arc_exact', 'mensuration:mens_sector_area', 'mensuration:mens_sector_perimeter',
                'mensuration:mens_radius_from_area', 'mensuration:mens_annulus', 'mensuration:mens_segment_60',
                'mensuration~circle|sector')
_CIRCLE_PROPS = ('circle_theorems:circ_semicircle_90', 'circle_theorems:circ_semi_third', 'circle_theorems:circ_tangent_triangle',
                 'circle_theorems:circ_tangent_base', 'circle_theorems:circ_tangent_length', 'geometry_angles:circ_semicircle',
                 'geometry_angles:circ_tangent_length')
_VEC_FREE = ('vectors:vec_add', 'vectors:vec_sub', 'vectors:vec_scale', 'vectors:vec_meaning', 'vectors:vec_equal_yn',
             'vectors:vec_displacement', 'vectors:vec_path_add', 'vectors:vec_equation', 'vectors:vec_position', 'vectors:vec_midpoint',
             'vectors:vec_section', 'vectors:vec_parallel_k', 'vectors:vec_parallel_t', 'vectors:vec_parallel_yn', 'vectors:vec_collinear',
             'vectors:vec_collinear_yn', 'vectors:vec_diag_proof', 'vectors:vec_parallelogram', 'vectors:vec_trapezium',
             'vectors:vec_tri_midpoint', 'vectors:vec_geometric_ratio', 'vectors:vec_combo_options', 'vectors:vec_sim',
             'vectors~represent|parallel to|position vectors|-2\\\\mathbf a|means:|mathbf a = \\\\begin pmatrix 1')
_VEC_TRANSFORM = ('vectors:vec_translate', 'transformations/_trans_found_translate', 'transformations/_trans_found_describe_translation',
                  'transformations/_trans_found_rotate_180', 'transformations/_trans_found_describe_rotation_180',
                  'transformations:trans_invariant_rot', 'transformations:trans_reverse', 'transformations~translated|rotation 180')
_VEC_LENGTH = ('vectors:vec_magnitude', 'vectors:vec_distance', 'vectors:vec_compare', 'vectors:vec_unit', 'pythagoras:pyth_dist',
               'pythagoras:pyth_dist_surd', 'vectors~magnitude|length of the vector|unit vector')
_SINE_COSINE = ('trigonometry:trig_sine_side', 'trigonometry:trig_sine_angle', 'trigonometry:trig_cosine_side',
                'trigonometry:trig_cosine_angle', 'trigonometry:trig_area', 'trigonometry:trig_area_side',
                '-trigonometry/_trig_diff_bearing_nonright', 'trigonometry~cosine rule|area of a triangle using sine|included angle|three sides|sin a > 1')

LINES = (
    # ---------------------------------------------------------------- 4P S4
    _l('4p.s4.A01', 'calculations', 'Basic calculations (+, −, ×, ÷) over ℚ', _CALC),
    _l('4p.s4.A02', 'calculations', 'Calculation rules and properties, verified and used in simple algebraic expressions', _RULES),
    _l('4p.s4.A03', 'calculations', 'Fractions and decimals, exact and approximate mode, LCM and HCF, simplifying and factorising, checked with technology',
       _FDP + _HCF_LCM + ('multiples_factors:num_prime_factors', 'number:num_prime_factors',
                          '-fdp~recurring'), ('N1',),
       tech='the calculator result is given in exact and in approximate form; the pupil chooses or checks'),
    _l('4p.s4.A04', 'roots_surds', 'Powers: the calculation rules from years 1 to 3', _INDEX_LAWS),
    _l('4p.s4.A05', 'roots_surds', 'The first 20 square numbers', ('number/_number_found_square_cube', 'bidmas:bidmas_root_mix', 'surds~√36')),
    _l('4p.s4.A06', 'roots_surds', 'Squaring and taking the square root as inverse operations',
       ('bidmas:bidmas_root_mix', 'number:num_between_sqrt', 'surds/gcse_surds_practice_between_which_integers', 'surds~between which')),
    _l('4p.s4.A07', 'roots_surds', '√2 is not rational; other surds; exact against approximate calculation',
       ('surds:surds_irrational', 'surds~irrational'), ('N1',)),
    _l('4p.s4.A08', 'roots_surds', 'Properties of radicals: √a·√b, √a/√b, √(a²b) = a√b, √(a²) = |a|',
       _SURD_BASIC + ('-surds~1/\\(√5 - √3\\)',), ('N4',)),
    _l('4p.s4.A09', 'roots_surds', 'Rationalising a denominator √a', _RATIONALISE_A, limit='division by √a only (no conjugates)'),
    _l('4p.s4.A10', 'proportionality', 'Direct proportion y = k·x; shared structure (s = v·t); exchange rates', _DIRECT, ('N8',)),
    _l('4p.s4.A11', 'proportionality', 'Inverse proportion y = k/x; behaviour near x = 0 and for large x; tables of values', _INVERSE, ('N8',)),
    _l('4p.s4.A12', 'proportionality', 'Graphs of direct and inverse proportion; graphs to convert between units', ('graphs/_gra_found_09',), ('N8b',),
       tech='the graph is drawn for the pupil; converting units is a suggested context (final column), so N8b may use it'),
    _l('4p.s4.A13', 'linear_models', 'Relations and functions; dependent and independent variables; vertical line test; f(x) notation', _FUNC, ('N10',)),
    _l('4p.s4.A14', 'linear_models', 'Linear equations as ax + by + c = 0 and y = mx + p, and converting between them',
       ('changing_the_subject/_cts_f_ax_plus_by', 'changing_the_subject/_cts_f_two_step_y_mx_c', 'graphs:alg:gr_equation_from'), ('N9',)),
    _l('4p.s4.A15', 'linear_models', 'Variables and parameters', (), ('N11',)),
    _l('4p.s4.A16', 'linear_models', 'Linear graphs: the effect of the gradient, the axis intercepts, related equations',
       _LINE_BASICS + _LINE_RELATED + ('-algebra/algebra_practice_solve_fraction_equation', '-equations_inequalities/_eq_diff_fractional_eq',
                                       '-equations_inequalities/_eq_diff_rearrange_fraction', '-equations_inequalities/_eq_inter_frac_eq'),
       tech='graphs of the family are drawn; the pupil reads the effect of the parameter'),
    _l('4p.s4.A17', 'simultaneous_equations', 'Two linear equations: graphical and algebraic (substitution, elimination) solution; limits of each method', _SIM_LINEAR),
    _l('4p.s4.A18', 'polynomials', 'Polynomial expressions: like terms, equivalent expressions, variables and coefficients', _POLY_SIMPLIFY, ('N12',)),
    _l('4p.s4.A19', 'polynomials', 'Adding, subtracting and multiplying polynomials in one variable; ordering by the highest power',
       _POLY_SIMPLIFY + _POLY_MULT + ('-algebra/algebra_practice_expand_three_binomials',), ('N12',),
       tech='a CAS check is shown as given output'),
    _l('4p.s4.A20', 'polynomials', 'Polynomials in more than one variable (recognised)', ('algebra/algebra_practice_collect_terms',), ('N12',),
       limit='recognised only: the printed row has no learning objective of its own'),
    _l('4p.s4.A21', 'polynomials', 'Factorising ax² + bx, ax² + abx, abx² + ax by a common factor', _FACT_COMMON),
    _l('4p.s4.A22', 'polynomials', 'Factorising x² + ax + bx + ab = (x + a)(x + b)', _FACT_QUAD),
    _l('4p.s4.A23', 'polynomials', '(a ± b)² and (a + b)(a − b); the area model; mental products such as 19 × 21', _IDENTITIES, ('N56',)),
    _l('4p.s4.G01', 'right_angled_triangles', "Pythagoras' theorem and its converse; a proof", _PYTH),
    _l('4p.s4.G02', 'right_angled_triangles', "Problems with Pythagoras' theorem in 2D: lengths, the distance between two points", _PYTH_2D,
       limit='2D only in S4'),
    _l('4p.s4.G03', 'right_angled_triangles', 'sin, cos and tan in a right-angled triangle: lengths and angles', _TRIG_RIGHT),
    _l('4p.s4.G04', 'right_angled_triangles', 'Angles of elevation and depression; tan x = sin x / cos x', _ELEV, ('N57',)),
    _l('4p.s4.G05', 'enlargement', 'Enlargements and reductions with a rational scale factor and a centre', _ENLARGE),
    _l('4p.s4.G06', 'enlargement', 'The scale factor of an enlargement (models, maps)',
       _SCALE + ('-similarity_congruence:sim_map_area', '-similarity_congruence/_sc_d14_scale_model_multi')),
    _l('4p.s4.G07', 'enlargement', 'Invariants of an enlargement: angles, parallel lines, ratios', ('transformations:trans_cs', 'transformations~not preserve lengths'), ('N58',)),
    _l('4p.s4.G08', 'similar_triangles', 'Congruent and similar triangles', _CONGRUENT_SIMILAR),
    _l('4p.s4.G09', 'similar_triangles', 'The intercept theorem, including enlargements and proving lines parallel', _INTERCEPT, ('N32',)),
    _l('4p.s4.S01', 'data_collection', 'Level of measurement; data from the media; the (mis)use of statistics', (), ('N43', 'N44')),
    _l('4p.s4.S02', 'organising_data', 'Absolute, relative and cumulative frequencies, by hand and by spreadsheet; comparing data sets',
       ('probability:prob_relative', 'statistics:stats_two_way_percent', 'statistics:stats_two_way_complete'), ('N46',),
       limit='not too many data points'),
    _l('4p.s4.S03', 'organising_data', 'Frequency tables, by hand and digitally', _FREQ_TABLES, ('N46',)),
    _l('4p.s4.S04', 'organising_data', 'Stem-and-leaf diagrams for small data sets', ('statistics:stats_stem_leaf',), limit='N < 25'),
    _l('4p.s4.S05', 'averages_spread', 'Mean, median and mode: choosing and interpreting; the mode from a frequency table', _AVERAGES, ('N47',)),
    _l('4p.s4.S06', 'averages_spread', 'Quartiles', _QUARTILES),
    _l('4p.s4.S07', 'averages_spread', 'Range and interquartile range; outliers', ('statistics:stats_list', 'statistics:stats_compare', 'statistics:stats_stem_leaf'), ('N47',)),
    _l('4p.s4.S08', 'statistical_charts', 'Graphs of data: estimating centre and spread; histogram against bar chart',
       ('statistics:stats_midpoint', 'statistics:stats_median_class', 'statistics:stats_freq_mean'), ('N61',)),
    _l('4p.s4.S09', 'statistical_charts', 'Pie charts', ('statistics:stats_pie',), limit='at most 6 categories'),
    _l('4p.s4.S10', 'statistical_charts', 'Bar charts', ('statistics:stats_bar',)),
    _l('4p.s4.S11', 'statistical_charts', 'Histograms of grouped data with equal class widths', (), ('N61',)),
    _l('4p.s4.S12', 'statistical_charts', 'Cumulative frequency polygons', ('statistics:stats_cf', 'statistics:stats_cf_multi'),
       limit='the GCSE drawing joins the points with straight lines (a polygon); conventions.py calls it one'),
    _l('4p.s4.S13', 'statistical_charts', 'Box plots', ('statistics:stats_box',)),
    _l('4p.s4.S14', 'statistical_charts', 'Comparing two data sets with graphs: centre and spread', ('statistics:stats_compare', 'statistics:stats_cf_multi')),
    _l('4p.s4.S15', 'probability', 'The sample space of a random experiment; systematic listing', _PROB_BASIC),
    _l('4p.s4.S16', 'probability', 'An event as a set of outcomes', ('probability:prob_die', 'probability:prob_die_or', 'probability:prob_bag', 'probability:prob_coins')),
    _l('4p.s4.S17', 'probability', 'Venn diagrams of outcomes and events', _VENN + ('-probability/gcse_prob_venn_conditional',)),
    _l('4p.s4.S18', 'probability', 'Tree diagrams of outcomes and events', _TREE, limit='at most three sets of branches'),
    _l('4p.s4.S19', 'probability', 'Complementary, independent, mutually exclusive and exhaustive events; relative frequency; experimental and theoretical probability', _EVENTS, ('N72',)),

    # ---------------------------------------------------------------- 4P S5
    _l('4p.s5.A01', 'rational_indices', 'Negative and rational powers; √x = x^½; science formulae rewritten; m/s = m·s⁻¹', _NEG_FRAC_INDEX, ('N7',),
       limit='indices −1, −2, −3, ½, ⅓, ⅔ only'),
    _l('4p.s5.A02', 'powers_scientific_notation', 'Scientific notation (positive and negative powers); calculator notation; SI prefixes; significant figures; accuracy and precision',
       _SCI + _INDEX_LAWS, ('N5', 'N6')),
    _l('4p.s5.A03', 'quadratic_models', 'Quadratic models y = a·x² in the sciences and economics', ('ratio_proportion:prop_square', 'changing_the_subject/_cts_i_y_ax_squared')),
    _l('4p.s5.A04', 'quadratic_models', 'Graphs of y = a(x − p)² + q by varying a, p, q; y = a·f(x), f(x − p), f(x) + q; equivalence with ax² + bx + c',
       ('graphs:gr_transform_point', 'completing_the_square/gcse_cts_f_read_min_value', 'completing_the_square/_cts_f_expand_check'), ('N16',),
       tech='the graphs for several parameter values are drawn'),
    _l('4p.s5.A05', 'quadratic_models', 'Quadratic functions: solutions with technology; intercepts, vertex, axis of symmetry; problems such as trajectories',
       _QUAD_GRAPH + ('-functions/_fn_d_multipart_quadratic_graph',),
       tech='the graph or a table is given; no formula, no completing the square in 4P'),
    _l('4p.s5.A06', 'pascal_binomial', 'Polynomial expressions with powers from the sciences: recognising them and calculating values',
       ('algebra:alg:substitute', 'functions/gcse_fn_f_three_values_quadratic', 'functions/_fn_i_quadratic_eval', 'graphs/_gra_inter_10', 'algebra~if x = 4')),
    _l('4p.s5.A07', 'pascal_binomial', 'Adding and multiplying expressions with powers; simplifying and ordering polynomials in one variable', _POLY_SIMPLIFY + _POLY_MULT, ('N12',)),
    _l('4p.s5.A08', 'pascal_binomial', '(a ± b)³', ('algebra/algebra_practice_expand_three_binomials',), ('N14',)),
    _l('4p.s5.A09', 'power_equations', 'Models of power relations: graphs and tables', ('ratio_proportion:prop_power', 'ratio_proportion:prop_square',
       'ratio_proportion:prop_root', 'ratio_proportion:prop_inverse_square'), ('N15',), tech='the table or graph from the tool is given'),
    _l('4p.s5.A10', 'power_equations', 'Simple equations with one power or a quadratic, by algebra, a graph or CAS',
       ('functions/gcse_fn_i_solve_square_equals', 'graphical_simultaneous_equations/_gsim_d_horizontal_line_roots', 'algebra~solve x² = 16|solve: x² = 2x'),
       ('N15',), tech='a graph or a CAS output is given'),
    _l('4p.s5.A11', 'pascal_binomial', 'Expanding formulae (simple ones by hand)', _POLY_MULT),
    _l('4p.s5.A12', 'pascal_binomial', "(x + 1)ⁿ and Pascal's triangle", (), ('N13',)),
    _l('4p.s5.A13', 'exponential_models', 'Exponential models y = C·aˣ for growth and decay; the effect of a, its link to percentages; compared with linear models',
       _EXPONENTIAL, ('N20', 'N21')),
    _l('4p.s5.A14', 'exponential_models', 'Exponential equations solved numerically or graphically', ('probability/gcse_prob_trials_needed',), ('N22',),
       tech='trial and improvement, a spreadsheet column or a graph is shown'),
    _l('4p.s5.A15', 'periodic_models', 'sin and cos on the unit circle; sketching sin x, cos x, tan x over a period; periodicity; parameters of y = a·sin(b(x + c)) + d',
       _TRIG_GRAPH, ('N26', 'N27'),
       tech='graphs for several parameter values are given (the printed objective: "with an appropriate technological tool")'),
    _l('4p.s5.A16', 'algorithms', 'Simple programs: sub-problems, flowcharts, variables, conditions and loops', (), ('N28', 'N29'),
       tech="the program or flowchart is printed; the pupil traces it (Heron's algorithm, a suggested context, is one of the programs)"),
    _l('4p.s5.G01', 'angles_radians', 'Degrees and radians on the unit circle; converting; exact ratios of 0°, 30°, 45°, 60°, 90°',
       _EXACT + ('-trigonometry:trig_sin2_cos2_30',), ('N34', 'N35')),
    _l('4p.s5.G02', 'solid_geometry', "Lengths in solids from plane sections: Pythagoras, trigonometry, the intercept theorem (cuboid diagonal, pyramid edges, cone height)",
       _SPACE, ('N64',)),
    _l('4p.s5.G03', 'solid_geometry', 'Surface areas of prisms, cylinders, pyramids, cones and spheres', _SURFACE, ('N64',)),
    _l('4p.s5.G04', 'solid_geometry', 'Volumes; the effect of an enlargement on volume; problems with regular solids', _VOLUME + _AREA_VOL_FACTOR),
    _l('4p.s5.S01', 'conditional_probability', 'Classical probability: favourable outcomes over possible outcomes', ('probability:prob_die', 'probability:prob_bag', 'probability:prob_sample_space')),
    _l('4p.s5.S02', 'conditional_probability', 'Complementary, mutually exclusive, exhaustive events; the addition rules with Venn diagrams, trees and contingency tables', _LAWS),
    _l('4p.s5.S03', 'conditional_probability', 'Conditional probability P(A|B) from Venn diagrams, trees and contingency tables', _COND),
    _l('4p.s5.S04', 'conditional_probability', 'Independent events, checked with P(A ∩ B) = P(A)·P(B)', ('probability:prob_independent', 'probability:prob_independent_union'), ('N48',)),
    _l('4p.s5.S05', 'sampling_inference', 'Surveys: bias, leading questions, exhaustive answers; good and bad surveys', (), ('N49',)),
    _l('4p.s5.S06', 'sampling_inference', 'Representing survey results; mean, mode, median; the effect of the scale', ('statistics:stats_bar', 'statistics:stats_pie', 'statistics:stats_list'), ('N44',)),
    _l('4p.s5.S07', 'sampling_inference', 'Simulated sampling; sample variation', (), ('N51',), tech='the simulated samples are given as a table or dot plot'),
    _l('4p.s5.S08', 'sampling_inference', 'Population and random sample', ('statistics:stats_sample_scale',), ('N52',)),
    _l('4p.s5.S09', 'sampling_inference', 'Statistical inference from a sample; uncertainty; stratified sampling', (), ('N50', 'N52')),
    _l('4p.s5.S10', 'standard_deviation', 'Standard deviation: its relation to the mean; population and sample; from a table; x̄ ± σ, ±2σ, ±3σ; extreme values', (), ('N53', 'N54'),
       limit='by hand for at most six values', tech='larger sets: the calculator summary is given'),
    _l('4p.s5.S11', 'standard_deviation', 'Comparing data sets by mean, mode, median, range, IQR and standard deviation', ('statistics:stats_compare',), ('N65',),
       limit='no categorical data'),

    # ---------------------------------------------------------------- 6P S4
    _l('6p.s4.A01', 'calculations', 'Basic calculations over ℚ; the division-by-zero fallacy', _CALC + ('algebraic_fractions:af_undefined',), ('N66',)),
    _l('6p.s4.A02', 'calculations', 'Calculation rules and properties from years 1 to 3 in numerical and algebraic expressions', _RULES),
    _l('6p.s4.A03', 'calculations', 'Prime numbers, prime factorisation, LCM and HCF', _PRIMES + _HCF_LCM),
    _l('6p.s4.A04', 'calculations', 'Notation for sums and differences (Σ, Δ)', (), ('N2',)),
    _l('6p.s4.A05', 'calculations', 'Rational numbers a/b; terminating and recurring decimals to and from fractions',
       ('decimals:dec_recurring_display', 'decimals:num_recurring_text', 'fdp:num_recurring_text', 'number:num_recurring_text',
        'decimals:fdp_decimal_to_fraction', 'fdp:fdp_decimal_to_fraction', 'decimals~recurring|as a fraction', 'fdp~recurring'), ('N3',)),
    _l('6p.s4.A06', 'roots_surds', 'Squares and surds: the first 20 squares, inverse operations, √2 is irrational, exact and approximate values',
       ('number/_number_found_square_cube', 'bidmas:bidmas_root_mix', 'number:num_between_sqrt', 'number:num_sqrt_tenths', 'surds:surds_irrational',
        'surds/gcse_surds_practice_between_which_integers', 'surds~irrational|√36|between which'), ('N1', 'N67')),
    _l('6p.s4.A07', 'roots_surds', 'Properties of radicals, including √(a²) = |a|', _SURD_BASIC + ('surds/gcse_surds_identity', 'surds/gcse_surds_practice_surd_equation', 'surds~solve: √'), ('N4',)),
    _l('6p.s4.A08', 'roots_surds', 'Rationalising denominators √a, b ± √a, √a ± √b', _RATIONALISE_A + _RATIONALISE_CONJ),
    _l('6p.s4.A09', 'calculations', 'The real numbers: ℚ and the irrationals; the number line; the rules extend from ℚ to ℝ', ('decimals:num_order', 'fdp:order_values', 'number:num_order'), ('N3',)),
    _l('6p.s4.A10', 'powers_scientific_notation', 'Integer indices and their laws; scientific notation; significant figures', _SCI + _INDEX_LAWS + ('number:num_zero_neg_index', 'number:num_neg_index')),
    _l('6p.s4.A11', 'proportionality', 'Direct and inverse proportion: models, tables, plots; is it proportional?; a formula in its three forms',
       _DIRECT + _INVERSE + ('changing_the_subject/_cts_f_speed_time', 'changing_the_subject/_cts_i_distance_speed',
                             'changing_the_subject/_cts_i_F_ma', 'changing_the_subject/_cts_d_density', 'changing_the_subject/_cts_d_P_VI'),
       ('N8', 'N8b'), limit='rewriting formulae in three forms and simple substitution'),
    _l('6p.s4.A12', 'linear_models', 'Relations and functions; vertical line test; y = f(x); variables and parameters; linear models', _FUNC + ('functions:alg:fn_solve',), ('N10', 'N11')),
    _l('6p.s4.A13', 'linear_models', 'Linear equations, including algebraic fractions',
       ('equations_inequalities:alg:solve_linear', 'algebra:alg:solve_linear', 'algebraic_fractions:alg:solve_linear',
        'algebra/algebra_practice_solve_fraction_equation', 'equations_inequalities/_eq_found_fraction_eq', 'equations_inequalities/_eq_inter_frac_eq',
        'equations_inequalities/_eq_diff_fractional_eq', 'equations_inequalities~^(what is the solution|solve 5|the solution to)')),
    _l('6p.s4.A14', 'linear_models', 'y = mx + p from two points or a point and the gradient; graphs; intercepts; zeros', _LINE_BASICS + ('graphs:alg:gr_speed', 'graphs:alg:gr_journey')),
    _l('6p.s4.A15', 'linear_models', 'ax + by + c = 0 and converting to and from y = mx + p', ('changing_the_subject/_cts_f_ax_plus_by', 'changing_the_subject/_cts_f_two_step_y_mx_c'), ('N9',)),
    _l('6p.s4.A16', 'linear_models', 'Parallel and perpendicular lines', _PARALLEL_PERP),
    _l('6p.s4.A17', 'linear_models', 'Collinear points', ('vectors:vec_collinear_yn', 'graphs:gr_missing_coordinate')),
    _l('6p.s4.A18', 'simultaneous_equations', 'Simultaneous linear equations: graphical, substitution and elimination methods; limits; problems', _SIM_LINEAR),
    _l('6p.s4.A19', 'polynomials', 'Polynomials: simplifying, ordering, adding, multiplying, factorising; (a ± b)² and a² − b²',
       _POLY_SIMPLIFY + _POLY_MULT + _FACT_COMMON + _FACT_QUAD + _IDENTITIES + ('algebra/algebra_practice_expand_three_binomials',), ('N12',)),
    _l('6p.s4.A20', 'pascal_binomial', "(a + b)ⁿ and Pascal's triangle", ('algebra/algebra_practice_expand_three_binomials',), ('N13',)),
    _l('6p.s4.A21', 'power_equations', 'Power functions y = axⁿ (n = 1, 2, 3, …): models, graphs, tables',
       ('ratio_proportion:prop_power', 'ratio_proportion:prop_square', 'graphs/_gra_inter_10'), ('N15',)),
    _l('6p.s4.A22', 'power_equations', 'Simple quadratics ax² = b and ax² + bx = 0, graphically or with technology',
       ('functions/gcse_fn_i_solve_square_equals', 'graphical_simultaneous_equations/_gsim_d_horizontal_line_roots', 'algebra~solve x² = 16|solve: x² = 2x'),
       ('N15',), tech='a graph is given for the graphical route'),
    _l('6p.s4.G01', 'right_angled_triangles', 'Properties of the right-angled triangle (half a rectangle, the circumcircle, the median, complementary angles); constructing an equal angle',
       ('circle_theorems:circ_semicircle_90', 'circle_theorems:circ_semi_third', 'geometry_angles:circ_semicircle', 'geometry_angles/_geom_found_complementary'),
       ('N31',), tech='constructing an equal angle is drawn by hand; the lesson shows it (no question kind)'),
    _l('6p.s4.G02', 'right_angled_triangles', "Pythagoras' theorem and its converse; proofs; problems; Pythagorean triples", _PYTH + _PYTH_2D, limit='2D only in S4'),
    _l('6p.s4.G03', 'right_angled_triangles', 'sin, cos, tan; tan p = sin p / cos p', _TRIG_RIGHT + _ELEV, ('N57',)),
    _l('6p.s4.G04', 'circles', 'Circle, arc, chord, sector; circumference and area; arc length and sector area; tangent and secant; the right triangle in a semicircle',
       _CIRCLE_MEAS + _CIRCLE_PROPS + ('constructions_loci/_cl_i3_ladder_midpoint',), ('N31',),
       limit='the sliding ladder is a suggested context (final column); its GCSE solution argues with x² + y² = r², '
             'a 6P one with the median to the hypotenuse (N31)'),
    _l('6p.s4.G05', 'enlargement', 'Enlargement: scale factor; effect on angles, lengths, areas and volumes; invariants', _ENLARGE + _ENLARGE_NEG + _SCALE + _AREA_VOL_FACTOR, ('N58',)),
    _l('6p.s4.G06', 'similar_triangles', 'Congruent and similar triangles; the intercept theorem; all circles are similar', _CONGRUENT_SIMILAR + _INTERCEPT, ('N32',)),
    _l('6p.s4.G07', 'coordinates_vectors', 'Coordinates of a point in a frame (O, I, J); OM = x·OI + y·OJ', ('vectors:vec_position', 'graphs:alg:gr_quadrant'), ('N33',)),
    _l('6p.s4.G08', 'coordinates_vectors', 'Free vectors: sum, difference, zero and opposite vectors, multiples, linear combinations; AB = CD ⇔ AC = BD; collinear vectors and parallel lines',
       _VEC_FREE + ('-vectors~position vectors of points P and Q',), ('N69',)),
    _l('6p.s4.G09', 'coordinates_vectors', 'Parallel projections, translations, enlargements and half turns keep equal vectors equal; isometries', _VEC_TRANSFORM, ('N70',)),
    # Simpson's paradox is the printed example of a misleading representation (final column, a suggestion): served by N45
    _l('6p.s4.S01', 'data_collection', "Types of data (nominal, ordinal, interval, ratio); misleading representations, such as Simpson's paradox", (), ('N43', 'N44', 'N45')),
    _l('6p.s4.S02', 'data_collection', 'A critical attitude to data and to the misuse of statistics', (), ('N44',)),
    _l('6p.s4.S03', 'organising_data', 'Absolute, relative and cumulative frequencies as proportions and percentages; comparing data sets',
       ('probability:prob_relative', 'statistics:stats_two_way_percent', 'statistics:stats_two_way_complete'), ('N46',), limit='not too many data points'),
    _l('6p.s4.S04', 'organising_data', 'Frequency tables by hand and with software', _FREQ_TABLES, ('N46',)),
    _l('6p.s4.S05', 'organising_data', 'Stem-and-leaf diagrams for small data sets', ('statistics:stats_stem_leaf',), limit='N ≤ 25'),
    _l('6p.s4.S06', 'averages_spread', 'Mode, mean, median and quartiles; adding or removing an extreme value', _AVERAGES + _QUARTILES, ('N47',),
       limit='these measures for non-categorical data only (printed limitation)'),
    _l('6p.s4.S07', 'averages_spread', 'Range and interquartile range, worked by hand', ('statistics:stats_list', 'statistics:stats_compare', 'statistics:stats_stem_leaf', 'statistics:stats_box')),
    _l('6p.s4.S08', 'statistical_charts', 'Bar charts', ('statistics:stats_bar',)),
    _l('6p.s4.S09', 'statistical_charts', 'Cumulative frequency polygons', ('statistics:stats_cf', 'statistics:stats_cf_multi'),
       limit='the GCSE drawing joins the points with straight lines (a polygon); conventions.py calls it one'),
    _l('6p.s4.S10', 'statistical_charts', 'Histograms with equal class widths', ('statistics:stats_midpoint',), ('N61',)),
    _l('6p.s4.S11', 'statistical_charts', 'Density histograms (unequal class widths)',
       ('statistics:stats_fd', 'statistics:stats_hist_mean', 'statistics:stats_hist_multi', 'statistics:stats_frequency_density', 'statistics:stats_median_class')),
    _l('6p.s4.S12', 'statistical_charts', 'Box plots', ('statistics:stats_box',)),
    _l('6p.s4.S13', 'statistical_charts', 'Comparing distributions: means, medians, IQRs, histograms and box plots together',
       ('statistics:stats_compare', 'statistics:stats_cf_multi', 'statistics:stats_hist_multi')),
    _l('6p.s4.S14', 'probability', 'Sample space (possibly infinite); events as subsets', _PROB_BASIC),
    _l('6p.s4.S15', 'probability', 'Venn diagrams', _VENN + ('-probability/gcse_prob_venn_conditional',)),
    _l('6p.s4.S16', 'probability', 'Tree diagrams', _TREE, limit='at most three sets of branches'),
    _l('6p.s4.S17', 'probability', 'Complementary, independent, mutually exclusive and exhaustive events; experimental and theoretical probability', _EVENTS, ('N72',)),

    # ---------------------------------------------------------------- 6P S5
    _l('6p.s5.A01', 'rational_indices', 'Negative and rational indices; their link to radicals; science formulae; scientific notation with technology', _NEG_FRAC_INDEX, ('N7',)),
    _l('6p.s5.A02', 'quadratic_models', 'The three forms of a quadratic (general, factored, vertex)',
       ('algebra:alg:expand', 'completing_the_square/_cts_f_write_completed_form', 'completing_the_square/_cts_i_complete_expression',
        'completing_the_square/gcse_cts_d_vertex_to_coefficients', 'completing_the_square/_cts_d_factor_a_out', 'completing_the_square/gcse_cts_d_fraction_form'), ('N16',)),
    _l('6p.s5.A03', 'quadratic_models', 'Solving by factorising, completing the square and the formula', _QUAD_SOLVE_6P),
    _l('6p.s5.A04', 'quadratic_models', 'The discriminant and the number of roots', _DISCRIMINANT),
    _l('6p.s5.A05', 'quadratic_models', 'Axis of symmetry and vertex', _VERTEX + ('completing_the_square/gcse_cts_f_line_of_symmetry',)),
    _l('6p.s5.A06', 'quadratic_models', 'Zeros and sign intervals; h = f·g; f(x) = (x − a)·g(x)',
       ('graphs:alg:gr_roots', 'equations_inequalities/_eq_diff_quadratic_ineq'), ('N17', 'N19'),
       limit='the sum and product of the roots (Viète) is a suggested context only, so N18 is retired'),
    _l('6p.s5.A07', 'quadratic_models', 'Intersections of a parabola and a line', _LINE_PARABOLA + _QUAD_GRAPH),
    _l('6p.s5.A08', 'quadratic_models', 'Worded and physical problems with quadratics', _QUAD_PROBLEMS),
    _l('6p.s5.A09', 'exponential_models', 'y = C·aˣ, growth (a > 1) and decay (0 < a < 1); models; equations and inequalities with technology',
       _EXPONENTIAL + ('probability/gcse_prob_trials_needed',), ('N20', 'N21', 'N22')),
    _l('6p.s5.A10', 'logarithms', 'Logarithms with a positive integer base: from powers, the basic properties, simple equations checked in the original', (), ('N23', 'N24', 'N25')),
    _l('6p.s5.A11', 'periodic_models', 'sin, cos and tan on ℝ; y = a·sin(b(x + c)) + d and the effect of each parameter', _TRIG_GRAPH, ('N26', 'N27')),
    _l('6p.s5.A12', 'algorithms', 'Simple programs: sub-problems, flowcharts, variables, conditions and loops', (), ('N28', 'N29'),
       tech="the program or flowchart is printed; the pupil traces it (Heron's algorithm, a suggested context, is one of the programs)"),
    _l('6p.s5.G01', 'angles_radians', 'Degrees and radians; exact ratios of 0, π/6, π/4, π/3, π/2', _EXACT, ('N34', 'N35')),
    _l('6p.s5.G02', 'unit_circle_trigonometry', 'Oriented angles; ratios of complementary and supplementary angles', (), ('N36',)),
    _l('6p.s5.G03', 'unit_circle_trigonometry', 'The Pythagorean identity', ('trigonometry:trig_sin2_cos2_30',), ('N37',)),
    _l('6p.s5.G04', 'unit_circle_trigonometry', 'Equations sin x = a, cos x = a, tan x = a and similar', ('trigonometry:trig_solve_k',), ('N38',)),
    _l('6p.s5.G05', 'unit_circle_trigonometry', 'Addition, subtraction and double-angle formulas (numerical angles)', ('trigonometry:trig_exact_expr',), ('N39',)),
    _l('6p.s5.G06', 'sine_cosine_rules', 'The cosine rule, the sine rule and area = ½bc·sin α: proofs and use in triangles', _SINE_COSINE, ('N71', 'N71b')),
    _l('6p.s5.G07', 'vectors_2d', 'Linear dependence and independence; bases; coordinates; linear combinations; parallel vectors',
       ('vectors:vec_parallel_k', 'vectors:vec_parallel_t', 'vectors:vec_parallel_yn', 'vectors:vec_sim', 'vectors:vec_equation'), ('N40',)),
    _l('6p.s5.G08', 'vectors_2d', 'The scalar product; magnitude; orthogonality; the cosine formula; orthonormal bases; the distance AB', _VEC_LENGTH, ('N41', 'N42')),
    _l('6p.s5.G09', 'solid_geometry', 'Lengths and distances in 3D from plane sections: Pythagoras and the intercept theorem (cuboid diagonals, pyramid edges, cone heights)',
       _SPACE + ('-mensuration/_mens_diff_cone_height_from_slant', '-mensuration/_mens_diff_cone_slant_from_height'), ('N64',),
       limit='no surface areas or volumes in 6P'),
    _l('6p.s5.S01', 'conditional_probability', 'Probability laws: 0 ≤ P(A) ≤ 1, the complement, the addition rule, mutually exclusive events', _LAWS),
    _l('6p.s5.S02', 'conditional_probability', 'Conditional probability P_B(A) = P(A|B) from Venn diagrams, trees, contingency tables and the formula', _COND,
       limit='the syllabus uses both P(A|B) and P_B(A); questions write P(A|B), the lesson shows both'),
    _l('6p.s5.S03', 'conditional_probability', 'Independent events, checked with P(A ∩ B) = P(A)·P(B)', ('probability:prob_independent', 'probability:prob_independent_union'), ('N48',)),
    _l('6p.s5.S04', 'sampling_inference', 'Population and random sample; sample variation; simulated sampling', ('statistics:stats_sample_scale',), ('N51', 'N52'),
       tech='the simulated samples are given'),
    _l('6p.s5.S05', 'standard_deviation', 'Standard deviation: meaning; technology; by hand for small samples; linear transformation of the data', (), ('N53', 'N55'),
       limit='by hand for n ≤ 6'),
    _l('6p.s5.S06', 'standard_deviation', 'Comparing data sets: means and standard deviations, medians and IQRs, histograms and box plots',
       ('statistics:stats_compare', 'statistics:stats_hist_multi', 'statistics:stats_cf_multi'), ('N65',)),
    _l('6p.s5.S07', 'sampling_inference', 'Statistical inference: claims about a population; uncertainty; biased and unbiased samples', (), ('N49', 'N52')),
    _l('6p.s5.S08', 'sampling_inference', 'The statistical enquiry cycle: problem, plan, data, analysis, conclusion', (), ('N52',)),
)

# GCSE topics with no reuse at all (section 3: "GCSE content not offered").
NOT_OFFERED = ('bearings', 'sequences', 'compound_measures', 'algebraic_proof')
