"""European School maths S6-S7: the notes of the named slips (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 1).

A kind tags a wrong option, or a slip value of a typed answer (``answer_slips``), with one of these ids. The pupil sees
the note after a wrong pick or a wrong typed answer that the slip gives exactly (``option_notes.note_text`` reads this
table for ids that start with ``k67.``). ``scripts/gcse_verify/solvers_eursc_maths67.py`` works out each slip again
from the question's inputs and checks that the tagged option or value is what the slip gives.

A note names the slip and the right step; it never gives the answer. Written in the lessons' words and notation.
"""

NOTES = {
    # 5p_complex_numbers
    'k67.cplx_i2': 'Remember i² = −1: the product of the two imaginary parts is a real number with its sign changed.',
    'k67.cplx_sign': 'Subtract both parts: the imaginary part of the second number changes sign too.',
    'k67.mod_sum': 'The modulus of a + bi is √(a² + b²), not a + b.',
    'k67.mod_no_root': 'That is a² + b²: the modulus is its square root.',
    'k67.cplx_cos_sin_swap': 'The real part is r cos θ and the imaginary part is r sin θ: here cos and sin are swapped.',
    'k67.cplx_forgot_r': 'Multiply by r: cos θ + i sin θ alone is the point on the unit circle.',
    'k67.arg_quadrant': 'Check the quadrant: the real part is negative, so the argument is not the angle tan⁻¹(b/a) '
                        'gives.',
    'k67.exp_mod_add': 'Multiply the moduli: only the arguments are added.',
    'k67.exp_quot_add': 'For a quotient, subtract the argument of the bottom number.',
    'k67.power_arg_not_multiplied': 'Raising to the power n multiplies the argument by n too.',
    'k67.power_mod_not_powered': 'The modulus is raised to the power n too.',
    # 5p_complex_roots
    'k67.sqroot_conj': 'Check by squaring: with this sign of the imaginary part the square has the opposite imaginary '
                       'part.',
    'k67.sqroot_other': 'That is the other square root: the question asks for the one with a positive real part.',
    'k67.unity_forgot_2': 'The argument of z_k is 2kπ/n: the 2 is missing.',
    'k67.root_mod_divide': 'The modulus of the solutions is the nth root of |a|, not |a| divided by n.',
    'k67.root_mod_unchanged': 'That is |a| itself: the solutions have its nth root as modulus.',
    'k67.polygon_side_radius': 'That is the radius of the circle; a side joins two neighbouring solutions.',
    'k67.polygon_area_half': 'Each triangle at O has area ½r² sin(2π/n): the ½ is missing.',
    # 5p_arithmetic_geometric_sequences
    'k67.growth_linear_wins': 'For q > 1, qⁿ grows faster than any an + b: the geometric part decides the limit.',
    'k67.arith_steps': 'Count the steps again: from u₁ to uₙ there are n − 1 steps, from u₀ to uₙ there are n.',
    'k67.geom_steps': 'Count the steps again: the power of q is the number of steps from the first term given.',
    'k67.geom_as_arith': 'The sequence is geometric: multiply by q at each step, do not add it.',
    'k67.limit_qn_to_0': 'For q > 1, qⁿ does not tend to 0: it grows without bound.',
    'k67.limit_qn_to_1': 'For −1 < q < 1, qⁿ tends to 0, not to 1.',
    'k67.compound_for_simple': 'Simple interest is worked out on the starting capital: the same amount every year.',
    'k67.simple_for_compound': 'With compound interest the interest earns interest too: multiply by q each year.',
    'k67.decay_linear': 'A fall of t % each time multiplies by 1 − t/100 each time: the falls get smaller.',
    'k67.decay_rate_as_factor': 'Multiply by what is left, 1 − t/100, not by t/100.',
    # 5p_sums_of_terms
    'k67.count_off_by_one': 'Check the number of terms: last − first + 1, counting both ends.',
    'k67.sum_arith_no_half': 'The sum is the number of terms × (first + last) ÷ 2: the ÷ 2 is missing.',
    'k67.sum_limit_sign': 'The limit is the first term ÷ (1 − q): check the sign in front of q.',
    'k67.total_last_only': 'That is the number of months × the last wage: the wages differ, so use the geometric sum.',
    'k67.savings_end_of_year': 'Each deposit is made at the start of a year, so the last one also earns a year of '
                               'interest.',
    'k67.savings_no_interest': 'The deposits earn interest: the total is a geometric sum.',
    # 5p_functions_review
    'k67.domain_root_closed': 'A square root accepts 0: the condition is ≥ 0, so the end point is included.',
    'k67.domain_one_condition': 'Each part of the function sets a condition: the domain must meet all of them at once.',
    'k67.domain_one_side': 'Solve the square condition on both sides: x² > k² gives x < −k or x > k, and x² < k² gives '
                           '−k < x < k.',
    'k67.domain_inside': 'A product (x − p)(x − q) is ≥ 0 outside its roots, not between them: check with a sign table.',
    'k67.domain_closed': 'The condition is strict (> 0), so the end point is not included.',
    'k67.range_forgot_shift': 'The number added at the end moves the whole range up or down.',
    'k67.range_parabola_direction': 'Check the sign in front of the square: it decides whether the vertex is the lowest '
                                    'or the highest point.',
    'k67.range_exp_closed': 'eˣ is never 0, so the end value of the range is never reached: the bracket is open.',
    'k67.parity_product': 'Even × odd is odd and odd × odd is even: work out f(−x) to check.',
    'k67.parity_constant': 'The constant term does not change sign: f(−x) is then neither f(x) nor −f(x).',
    'k67.parity_mixed': 'One term is even and the other is odd: f(−x) is then neither f(x) nor −f(x).',
    'k67.sign_reversed': 'Check which sign the question asks for: read the rows of the sign table where it holds.',
    'k67.sign_pole_included': 'A value that makes the bottom 0 is never a solution: its bracket is always open.',
    'k67.bisection_wrong_half': 'Keep the half where f changes sign: f must have opposite signs at its two ends.',
    # 5p_composite_inverse
    'k67.compose_order': 'f∘g applies g first, then f: the order matters.',
    'k67.compose_product': 'f∘g means f applied to g(x), not f(x) × g(x).',
    'k67.chain_forgot_inner': 'Chain rule: multiply by the derivative of the inner function too.',
    'k67.inverse_point_same': 'The graph of f⁻¹ is the mirror image of the graph of f in y = x: the coordinates swap.',
    'k67.inverse_reciprocal': 'f⁻¹ is the inverse function, not 1/f(x): solve y = f(x) for x.',
    'k67.meet_check': 'Check each solution against the domain and in the equation itself: one of them does not work.',
    # 5p_trig_functions
    'k67.period_times': 'The period of sin(ax + b) is 2π divided by a, not multiplied by a.',
    'k67.period_half_turn': 'One full turn is 2π, not π: the period of sin(ax + b) is 2π/a.',
    'k67.exact_sign': 'Check the sign with the quadrant of the angle.',
    'k67.exact_sin_cos': 'On the unit circle cos gives the x-coordinate and sin the y-coordinate: here they are swapped.',
    'k67.tan_zero_not_asymptote': 'tan x is 0 there; the asymptotes are where cos x = 0.',
    'k67.count_forgot_a': 'With ax inside, u = ax makes a full turns while x goes from 0 to 2π: count over all of them.',
    'k67.cos_derivative_sign': 'The derivative of cos is −sin: check the sign.',
    'k67.limit_ratio_flipped': 'Check which number goes on top: write the limit with sin u / u, u being the inside of sin.',
    'k67.limit_sinx_x_1': 'sin u / u tends to 1 only when the bottom is the same u as inside sin: a factor is left over.',
    # 5p_exp_log_functions
    'k67.power_of_power_add': 'A power of a power multiplies the exponents: (eᵃˣ)ᵇ = eᵃᵇˣ.',
    'k67.ln_sum_not_product': 'ln a + ln b = ln(ab), not ln(a + b).',
    'k67.ln_power_as_factor': 'k ln a = ln(aᵏ): the number in front becomes a power, not a factor.',
    'k67.exp_eq_forgot_b': 'Finish solving for x: divide by the number in front of x as well.',
    'k67.ln_ineq_domain': 'Find the domain first: what is inside ln must be positive, which gives the other end.',
    'k67.ln_ineq_direction': 'ln(c − x) > 0 means c − x > 1: with the minus sign in front of x, x is the smaller side.',
    'k67.product_rule_one_term': '(uv)′ = u′v + uv′, not u′v′.',
    'k67.cosh_min_lambda': 'At x = 0, e⁰ + e⁰ = 2: the 2 is missing.',
    # 5p_limits_growth
    'k67.limit_side': 'Check the sign of the bottom on this side of the value: it decides between +∞ and −∞.',
    'k67.limit_ln_zero': 'Compared growth is for products and quotients that are indeterminate: here ln x → −∞ and the '
                         'bottom → 0⁺, which is not an indeterminate form.',
    'k67.limit_exp_left': 'As x tends to −∞, eˣ tends to 0 (it is always positive), not to −∞.',
    'k67.limit_sign_leading': 'Keep the signs: a leading coefficient is the number in front of the highest power, with its '
                              'sign.',
    'k67.limit_degree_ratio': 'Compare the degrees first: when the top degree is smaller, the limit is 0.',
    'k67.limit_constant_ratio': 'As x tends to ±∞ the highest powers decide, not the constant terms.',
    'k67.limit_sign_minus_inf': 'As x tends to −∞, an odd power of x is negative: check the sign.',
    'k67.zero_over_zero_one': '0/0 is not 1: it tells you to rewrite first (factorise and cancel).',
    'k67.conjugate_forgot_2': 'After multiplying by the conjugate, the bottom is the sum of two equal terms: the factor 2 '
                              'is missing.',
    'k67.growth_power_wins': 'eˣ grows faster than any power of x, and any power of x grows faster than ln x: the faster '
                             'one decides.',
    'k67.inf_minus_inf_zero': '∞ − ∞ is not 0: rewrite first (take out the term that grows faster, or use the '
                              'conjugate).',
    # 5p_asymptotes
    'k67.limit_square_sign': 'A square is never negative: (x − c)² tends to 0⁺ from both sides.',
    'k67.asymptote_constant_ratio': 'As x tends to ±∞ the highest powers decide: use the leading coefficients, not the '
                                    'constant terms.',
    'k67.asymptote_wrong_end': 'Check which end: as x tends to −∞, eˣ tends to 0; as x tends to +∞, divide by eˣ.',
    'k67.oblique_no_division': 'Divide the top by the whole bottom (long division), not by its first term only.',
    'k67.oblique_m_only': 'That is only y = ax: b is the limit of f(x) − ax, find it too.',
    'k67.asymptote_hole_kept': 'At that value the top is 0 too: the bracket cancels and there is a hole, not an asymptote.',
    'k67.asymptote_sign': 'The bracket x − c is 0 at x = c: check the sign.',
    'k67.asymptote_equal_degrees': 'Equal degrees: the horizontal asymptote is y = the ratio of the leading coefficients, '
                                   'not y = 0.',
    'k67.asymptote_oblique_missed': 'The limits at ±∞ are infinite: divide to find the oblique asymptote.',
    'k67.asymptote_horizontal_for_oblique': 'The top degree is one more than the bottom degree: there is an oblique '
                                            'asymptote, not a horizontal one.',
    'k67.asymptote_one_missed': 'The bottom is 0 at two values: each gives a vertical asymptote.',
    # 5p_function_study
    'k67.quotient_rule_sign': 'The quotient rule has a minus on the top: (u′v − uv′)/v².',
    'k67.extremum_max_min': 'Check which one is asked: signs + then − give a maximum, − then + a minimum.',
    'k67.extremum_x_not_value': 'That is where the extremum is: the question asks for the value of the function there.',
    'k67.extremum_zero_of_f': 'That is where f(x) = 0; an extremum is where f′(x) = 0 and changes sign.',
    'k67.inflexion_vertex': '−b/(2a) is the vertex of a parabola; here solve f″(x) = 0.',
    'k67.inflexion_from_f_prime': 'That is where f′(x) = 0; a point of inflexion is where f″ changes sign.',
    'k67.sign_ln_factor': 'ln x is negative on ]0, 1[: put its sign in the sign table too.',
    'k67.count_every_part': 'Only a part of the table where k lies between the end values gives a solution.',
    'k67.range_extreme_open': 'The extreme value is reached: its bracket is closed.',
    # 5p_optimisation
    'k67.global_ends_forgotten': 'Compare with the values at the ends of the interval too: the global value can be there.',
    'k67.perimeter_half': 'The perimeter counts each side: two lengths and two widths.',
    'k67.box_cut_once': 'A square is cut at each corner, so the base loses 2x on each side: its side is a − 2x.',
    'k67.fence_two_sides': 'The fence makes three sides: two of length x, so the third is the total minus 2x.',
    'k67.rectangle_half_width': 'The rectangle goes from −t to t: its width is 2t.',
    'k67.closest_vertical': 'The closest point is not straight above or below A: minimise AP² over the whole line.',
    'k67.strip_start_at_vertex': 'The strip must be centred on the vertex: its middle, a + h/2, is at the vertex.',
    # 5p_primitives
    'k67.primitive_no_constant': 'Use the condition F(a) = b to find the constant C: here it is missing.',
    'k67.primitive_times_a': 'Undo the chain rule: divide by a, do not multiply.',
    'k67.reverse_chain_factor': 'u′ = 2x, so x = ½u′: the factor ½ is missing.',
    'k67.split_wrong_k': 'Write the top as a(x + c) + k first: k = b − ac, not b.',
    'k67.motion_forgot_v0': 'Each primitive has its own constant: use the starting velocity v(0) (and s(0)).',
    # 5p_definite_integral
    'k67.integral_order': 'The integral is F(b) − F(a): the upper end first.',
    'k67.integral_swap_sign': 'Swapping the ends of an integral changes its sign.',
    'k67.linearity_factor': 'Take every number out of the integral: each integral keeps its own factor.',
    'k67.join_ends': 'The integral from a to c is the integral from a to b plus the one from b to c.',
    'k67.bounds_width': 'Integrate the bounds too: m ≤ f(x) ≤ M gives m(b − a) and M(b − a).',
    'k67.bounds_width_b': 'The width of the interval is b − a, not b.',
    'k67.area_signed': 'That is the integral: below the x-axis it counts as negative, but an area is always positive.',
    'k67.area_top_bottom': 'Integrate top minus bottom: an area is positive.',
    # 5p_integration_techniques
    'k67.sub_bounds_unchanged': 'Change the ends too: with u = g(x) they become g(a) and g(b).',
    'k67.parts_sign': 'By parts, ∫uv′ = [uv] − ∫u′v: the second part is subtracted.',
    # 5p_improper_volumes
    'k67.improper_sign': 'Check the sign: the function is positive, so its integral is positive.',
    'k67.volume_not_squared': 'The volume is π ∫ y² dx: square y first.',
    'k67.trapezium_ends_doubled': 'Only the inner values are doubled: the first and the last count once.',
    # 5p_lines_3d
    'k67.distance_no_root': 'That is AB²: take the square root.',
    'k67.param_forgot_point': 'Start from the point: r = OA + t u, not t u alone.',
    'k67.cartesian_point_not_direction': 'The numbers subtracted from x, y and z give a point; the direction is in the '
                                         'bottoms.',
    'k67.parallel_not_multiple': 'Parallel means a multiple: v = m u, with the same factor m for every component.',
    'k67.perp_sign': 'Solve u · v = 0 again: check the sign when you move the terms across.',
    # 5p_vector_product
    'k67.cross_middle_sign': 'Check the middle component: it is ca′ − ac′ (or minus (ac′ − ca′)).',
    'k67.unit_not_divided': 'A unit vector has length 1: divide u × v by its length.',
    'k67.triangle_half': 'The parallelogram has area |AB × AC|; the triangle is half of it.',
    # 5p_planes_intersections
    'k67.plane_d_sign': 'In ax + by + cz = d, d is the value of ax + by + cz at the point, with its sign.',
    'k67.lines_skew_not_meet': 'Lines that are not parallel do not have to meet in space: check all three equations.',
    'k67.lines_same_or_parallel': 'Parallel directions: check whether a point of one line is on the other.',
    'k67.lines_meet_not_skew': 'Solve for t and s: here one pair of values works in all three equations.',
    'k67.line_plane_t_sign': 'Check the value of t: put the point back into the equation of the plane.',
    'k67.projection_sign': 'Move towards the plane, not away from it: check that H is in the plane.',
    # 5p_distances_angles_3d
    'k67.distance_no_norm': 'Divide by the length of the normal vector, √(a² + b² + c²).',
    'k67.planes_not_rescaled': 'Write both equations with the same normal first: divide the second one by its factor.',
    'k67.point_line_to_A': 'That is the distance to the point A of the line; the distance to the line is |AP × u| / |u|.',
    'k67.line_angle_acute': 'The angle between two lines (or planes) is the acute one: 180° minus the obtuse angle.',
    'k67.line_plane_normal_angle': 'That is the angle with the normal: the angle with the plane is 90° minus it.',
    # 5p_bivariate_statistics
    'k67.mean_not_divided': 'Those are the totals: divide each by the number of points.',
    'k67.eye_line_not_through_g': 'A good line passes through the mean point G: this one is above or below it.',
    'k67.eye_line_slope': 'This line passes through G but does not follow the direction of the points.',
    'k67.lsq_slope_flipped': 'The slope is s_xy divided by s_x², not the other way round.',
    'k67.lsq_intercept_sign': 'The line passes through G: p = ȳ − m x̄, with a minus.',
    'k67.r_sign_from_slope': 'r has the sign of the slope of the line: check it.',
    'k67.r_not_squared': 'The share of the variation explained is r², not r.',
    'k67.c_is_p': 'C is e^p, not p: e^(mx + p) = e^p · e^(mx).',
    'k67.predict_forgot_p': 'Add p too: y = mx + p.',
    # 5p_continuous_distributions
    'k67.density_k_reciprocal': 'The integral times k equals 1: k is 1 divided by the integral.',
    'k67.density_not_integrated': 'A probability is an area under f: integrate, do not subtract values of f.',
    'k67.cdf_one_end': 'That is P(X ≤ d): subtract F at the lower end too.',
    'k67.expectation_midpoint': 'E(X) is the middle only when f is symmetric: integrate x f(x).',
    'k67.variance_not_squared': 'Var(X) = E(X²) − E(X)²: square E(X) before you subtract.',
    # 5p_normal_distribution
    'k67.normal_variance_as_sd': 'N(μ, σ²) gives the variance: the standard deviation is its square root.',
    'k67.normal_wrong_tail': 'Check the side: that is the probability of the other tail.',
    'k67.normal_z_sign': 'x = μ + zσ, so μ = x − zσ: check the sign.',
    'k67.normal_z_times': 'σ = (x − μ)/z: divide by z, do not multiply.',
    'k67.sd_no_root': 'That is the variance np(1 − p): σ is its square root.',
    'k67.exp_tail_complement': 'P(X > t) = e^(−λt) and P(X ≤ t) = 1 − e^(−λt): check which one is asked.',
    'k67.exp_median_mean': 'That is the mean 1/λ; the median solves F(m) = ½, so m = ln 2 / λ.',
}
