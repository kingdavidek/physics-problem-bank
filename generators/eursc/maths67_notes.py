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
    # 3p_functions_review
    'k67.range_domain_swapped': 'The range is read on the y-axis (the heights of the graph); those are the x-values of the '
                                'domain.',
    'k67.graph_count_zeros': 'Count where the graph meets the line y = k, not where it cuts the x-axis.',
    'k67.rate_not_divided': 'The average rate of change is the change in f divided by the change in x.',
    'k67.derivative_constant_kept': 'A constant term has derivative 0: it does not stay in f′(x).',
    # 3p_exponential_function
    'k67.factor_as_percent': 'A × 100 is the new value as a percentage of the old one: the change is its difference from '
                             '100 %.',
    'k67.factor_power_step': 'With 2x in the power, one step in x multiplies by A², not by A.',
    'k67.tangent_point_forgotten': 'The tangent passes through (a, f(a)): y = f′(a)(x − a) + f(a).',
    'k67.rate_as_factor': 'The factor per unit is eᵃ: a itself (as 1 + a or as a %) is only close to it when a is small.',
    'k67.exp_divide_first': 'Divide by the number in front first: K·e^(at) = c gives e^(at) = c/K, then take ln.',
    'k67.exp_constant_forgotten': 'Take the constant term away first, then divide: only then take ln.',
    # 3p_natural_logarithm
    'k67.ln_reciprocal_sign': '1/eᵏ = e^(−k), so its ln is negative.',
    'k67.ln_product_powers': 'eᵃ × eᵇ = e^(a + b) and eᵃ ÷ eᵇ = e^(a − b): add or subtract the powers.',
    'k67.exp_ln_power': 'm ln k = ln(kᵐ), so e^(m ln k) = kᵐ, not m × k.',
    'k67.exp_ln_minus': '−ln k = ln(1/k), so e^(−ln k) = 1/k.',
    'k67.power_base_times_a': 'a·bˣ is not (ab)ˣ: divide by a first, then solve bˣ = c/a.',
    'k67.derivative_factor_dropped': 'A number in front stays: (k ln x)′ = k/x.',
    'k67.double_the_start': 'Compare with the start value: C·Aᵗ = rC gives Aᵗ = r, whatever C is.',
    # 3p_exp_log_models
    'k67.domain_shift_sign': 'x + b > 0 gives x > −b: the sign of b changes.',
    'k67.domain_negative_a': 'a is negative: a(x + b) > 0 means x + b < 0 (dividing by a turns the inequality round).',
    'k67.growth_not_linear': 'The change is not linear: solve e^(at) = 2 (or ½) with ln, which gives ln 2 / |a|.',
    'k67.decay_rate_sign': 'A decay has a < 0: e^(aT) = ½ gives a = ln(½)/T = −ln 2/T.',
    'k67.limit_model_complement': 'L(1 − e^(−bt)) = c gives e^(−bt) = 1 − c/L, not c/L.',
    'k67.logistic_start_for_limit': 'As t grows, e^(−bt) tends to 0, so the bottom tends to 1 and the model levels off at '
                                    'L.',
    'k67.exp_zero_is_one': 'e⁰ = 1, not 0: at t = 0 the bottom is 1 + a.',
    'k67.logistic_minus_one': 'L/N(0) is 1 + a: subtract 1 to get a.',
    # 3p_area_approximation
    'k67.distance_max_times_time': 'The distance is the area under the graph: the sloping parts give triangles or '
                                   'trapezia, not rectangles.',
    'k67.left_right_swapped': 'Left rectangles take the height at the left end of each strip, starting with f(a).',
    'k67.strip_width_forgotten': 'Each rectangle has area width × height: multiply the sum of the heights by the width.',
    'k67.trapezium_mean_not_halved': 'T is the mean of L and R: divide L + R by 2.',
    'k67.middle_at_left_end': 'Centred rectangles take the height at the middle of each strip, not at its left end.',
    'k67.trapezium_no_half': 'A trapezium\'s area is the mean of the parallel sides times the width: divide by 2.',
    # 3p_integration
    'k67.primitive_derivative': 'That is a derivative: a primitive F has F′ = f.',
    'k67.primitive_not_divided': 'Raise the power by 1 and divide by the new power.',
    'k67.primitive_old_power': 'Divide by the new power n + 1, not by n.',
    'k67.primitive_factor_missing': 'Undo the chain rule: divide by a. Differentiating this gives a times too much.',
    'k67.area_function_primitive': 'A′(x) is f(x) itself: the derivative undoes the integral.',
    'k67.area_function_integrated': 'f is the derivative of A: differentiate A, do not integrate it.',
    'k67.area_wrong_ends': 'The region ends where the graphs meet: solve f(x) = g(x) for the ends.',
    # 3p_integration_applications
    'k67.displacement_not_distance': 'Displacement counts motion backwards as negative: it is the integral of v itself.',
    'k67.left_last_included': 'Left rectangles use every value except the last one.',
    'k67.stopping_half_missing': 'The distance is the area of a triangle under the speed-time graph: ½ × base × height.',
    'k67.total_start_forgotten': 'The integral of the rate gives the change: add the amount at the start.',
    'k67.arc_one_forgotten': 'The formula is ∫√(1 + f′(x)²) dx: the 1 is missing.',
    # 3p_bivariate_statistics
    'k67.correlation_direction': 'Points that rise from left to right (r > 0) show a positive correlation; points that '
                                 'fall (r < 0) a negative one.',
    'k67.correlation_strength': 'Judge the strength by |r|: above 0.8 strong, from 0.5 to 0.8 moderate, below 0.5 weak.',
    'k67.r_squared_as_r': 'That judges r² as if it were r: take the square root first, r = ±√(r²).',
    'k67.slope_direction': 'A positive slope means y goes up as x goes up; a negative one means it goes down.',
    'k67.slope_units_swapped': 'The slope is in units of y for each unit of x: the units are the wrong way round.',
    'k67.slope_as_intercept': 'That describes the intercept p: the slope m is the change in y for each extra unit of x.',
    'k67.intercept_as_slope': 'That describes a slope: the intercept p is the value of y when x is 0.',
    'k67.intercept_axes_swapped': 'The intercept is a value of y (when x = 0), not a value of x.',
    # 3p_continuous_distributions
    'k67.empirical_not_halved': 'The 68 %, 95 % and 99.7 % are split evenly on the two sides of μ: take half for one side.',
    'k67.inverse_area_above': 'The inverse normal of the GDC takes the area to the left of the value: use 1 − p for the '
                              'top p %.',
    'k67.middle_not_halved': 'Below the upper end lies the middle p % plus half of the rest: the area is (1 + p)/2.',
    # 3p_hypothesis_testing
    'k67.h1_direction': 'H₁ says what is suspected: check the direction of the inequality.',
    'k67.h1_two_tailed': 'The suspicion has a direction, so the test is one-tailed: H₁ uses > or <, not ≠.',
    'k67.h1_one_tailed': 'A change either way is suspected, so the test is two-tailed: H₁ uses ≠.',
    'k67.hypotheses_swapped': 'H₀ is the old value, p = p₀; H₁ is the suspicion.',
    'k67.tail_k_excluded': 'P(X ≥ k) = 1 − P(X ≤ k − 1): the observed value k itself belongs to the tail.',
    'k67.critical_first_above': 'The critical region needs a probability at or below the level: at this value it is above.',
    'k67.actual_level_nominal': 'The actual level is the probability of the critical region under H₀, not the level chosen.',
    'k67.two_tailed_not_doubled': 'For a two-tailed test, double the tail probability (or compare it with half the level).',
    'k67.decision_reversed': 'Reject H₀ when the p-value is below the level, and only then.',
    'k67.h0_proved_true': 'Not rejecting H₀ does not show that it is true: there is just not enough evidence against it.',
    'k67.conclusion_direction': 'The evidence is for H₁ in its own direction: check higher or lower.',
    # 3p_test_errors
    'k67.type1_one_tail': 'The critical region has two tails here: add the probabilities of both.',
    # Phase 2b: 5p_complex_numbers and 5p_complex_roots
    'k67.point_conj_slip': 'That point is z̄ = a − bi: only the imaginary part changes sign (a reflection in the real '
                           'axis).',
    'k67.point_neg_slip': 'That point is −z: both parts change sign (a half-turn about O).',
    'k67.point_iz_slip': 'That point is iz = −b + ai: z turned a quarter-turn anticlockwise about O.',
    'k67.point_negconj_slip': 'That point is −z̄ = −a + bi: only the real part changes sign.',
    'k67.point_difference_slip': 'That point is a difference: z + w adds the real parts and adds the imaginary parts.',
    'k67.point_neg_sum_slip': 'That point is −(z + w): check the signs of both parts.',
    'k67.arg_range': 'The argument is taken in ]−π, π]: subtract 2π.',
    'k67.conj_denominator_minus': '(c + di)(c − di) = c² + d²: i² = −1 turns the minus into a plus.',
    'k67.quotient_parts': 'You cannot divide the parts one by one: multiply the top and the bottom by the conjugate of '
                          'the bottom.',
    'k67.arg_not_reduced': 'Bring the argument into ]−π, π] by adding or subtracting 2π.',
    'k67.arg_sign_kept': '1/z and z̄ both have the argument −θ: the sign changes.',
    'k67.sqroot_arg_not_halved': 'A square root halves the argument: (re^(iφ))² = r²e^(2iφ).',
    'k67.sqroot_mod_halved': 'The modulus of a square root is the square root of the modulus, not half of it.',
    'k67.unity_wrong_n': 'For zⁿ = 1 the argument is a multiple of 2π/n with this n: check n.',
    'k67.unity_modulus': 'A root of unity has modulus 1.',
    'k67.root_first_solution': 'That is the solution for k = 0: add 2π/n until the argument is in the interval.',
    'k67.root_arg_not_divided': 'Divide the argument by n: the solutions have the argument (φ + 2kπ)/n.',
    'k67.shift_forgotten': 'Those solve wⁿ = a with w = z − c: add c to get z.',
    # Phase 2b: 5p_arithmetic_geometric_sequences and 5p_sums_of_terms
    'k67.seq_check_difference': 'Arithmetic means the same difference every time: check every pair of terms.',
    'k67.seq_check_ratio': 'Geometric means the same ratio every time: check every pair of terms.',
    'k67.seq_check_both': 'Check the differences and the ratios: one of them stays the same.',
    'k67.threshold_not_rounded_up': 'The level must be passed: take the next whole number, not the one below.',
    'k67.sigma_term_shift': 'Check the first term: putting the first value of k into this general term gives another '
                            'number.',
    'k67.sum_kind_fixed': 'A fixed amount added each year gives an arithmetic sum: the same difference each time.',
    'k67.sum_first_term': 'The first year\'s amount is the first term: the rise starts in the second year.',
    'k67.percent_as_ratio': 'A rise of p % multiplies by 1 + p/100: that is the ratio.',
    'k67.sum_kind_percent': 'A percentage rise multiplies by the same number each year: the sum is geometric.',
    # Phase 2b: 5P analysis, second wave
    'k67.zero_sign': 'x − p = 0 gives x = p: the sign changes when the number leaves the bracket.',
    'k67.exp_zero_ln': 'eˣ = c gives x = ln c, not x = c.',
    'k67.zero_outside_domain': 'That value is outside the domain (ln x needs x > 0): it is not an intercept.',
    'k67.trig_one_solution': 'There is a second solution in [0, 2π]: use the symmetry of the unit circle.',
    'k67.ex_substitution_back': 'Those are the values of X = eˣ: go back to x with x = ln X.',
    'k67.ln_undo_with_exp': 'Undo ln with e: ln u = k gives u = eᵏ, not u = k.',
    'k67.ln_outsider_kept': 'Check each solution in the domain: what is inside each ln must be positive.',
    'k67.not_indeterminate': 'Work out the limits of the parts: this form gives a number or ±∞ at once.',
    'k67.inverse_not_monotonic': 'f turns inside this interval, so two x-values give the same y: there is no inverse there.',
    'k67.graph_amplitude': 'The amplitude is the height from the middle line to the top, half the distance from the lowest '
                           'to the highest value.',
    'k67.graph_period': 'One full wave has length 2π/a: read the period on the graph.',
    'k67.graph_midline': 'c is the height of the middle line, halfway between the lowest and the highest values.',
    'k67.hole_vs_asymptote': 'The top is not 0 there: nothing cancels, so f tends to ±∞ and there is an asymptote.',
    'k67.denominator_zero_undefined': 'Where the bottom is 0, f is not defined.',
    'k67.position_sign': 'Look at the sign of f(x) minus the asymptote for large x.',
    'k67.triangle_half_area': 'The area of a triangle is ½ × base × height.',
    'k67.primitive_power_rule': 'e^(ax) is not a power of x: its primitive is (1/a)e^(ax), the power stays ax.',
    'k67.reverse_chain_factor_n': 'Compare f with u′·uⁿ: the factor that makes it exactly u′·uⁿ is missing.',
    'k67.odd_doubled': 'The function is odd: its integral over [−a, a] is 0, because the two halves cancel.',
    'k67.unknown_end_negative': 'The question asks for b > 0: that is the other, negative, solution.',
    'k67.improper_other_end': 'At +∞, xᵖ needs p < −1 to converge; at 0, it needs p > −1.',
    'k67.improper_dropped_infinity': 'The term with the infinite end does not tend to 0 here: the integral diverges.',
    'k67.rect_wrong_ends': 'Check which end of each strip gives the height: left ends start at a, right ends finish at b.',
    'k67.estimate_side': 'Compare each strip with the curve: increasing or decreasing for rectangles, convex or concave '
                         'for trapezia and centred rectangles.',
    # Phase 2b: 5P geometry, second wave
    'k67.unit_by_square': 'Divide by the length |v|, not by |v|².',
    'k67.line_one_coordinate': 'One coordinate fitting is not enough: the same t must work in all three.',
    'k67.direction_sum': 'A direction vector is AB = B − A: subtract the coordinates.',
    'k67.collinear_check': 'Compare the vectors: they must be multiples of each other.',
    'k67.right_angle_vertex': 'The right angle is at the vertex where the two sides meeting there have a scalar product of '
                              '0.',
    'k67.cross_vs_dot': 'u × v = 0 means parallel; u · v = 0 means perpendicular: check which product is 0.',
    'k67.cross_perpendicular': 'Check the scalar products: this vector is not perpendicular to both u and v.',
    'k67.height_area': 'That is the area: divide it by the base |AB| to get the height.',
    'k67.tetra_sixth': 'The tetrahedron is a sixth of the parallelepiped: divide by 6.',
    'k67.volume_negative': 'A volume is positive: take the size of the triple product.',
    'k67.normal_missing_term': 'A missing letter has coefficient 0, and d is not part of the normal vector.',
    'k67.meet_wrong_parameter': 'Each parameter belongs to its own line: put t into the first line, or s into the second.',
    'k67.line_plane_dot': 'n · u = 0 means the line is parallel to the plane or in it: then check a point of the line.',
    'k67.reflection_half': 'That is the projection H: the reflection is as far again beyond the plane.',
    'k67.parallel_lines_points': 'AB is not perpendicular to the lines: use |AB × u| / |u|.',
    'k67.line_plane_swap': 'For a line and a plane: u · n = 0 means parallel, u a multiple of n means perpendicular.',
    'k67.distance_two_sides': 'The point can be on either side of the plane: ± gives two values.',
    # Phase 2b: 5P statistics, second wave
    'k67.gdc_lists_swapped': 'Put the x-values in the first list and the y-values in the second: swapped lists give the '
                             'line of x on y.',
    'k67.r_squared_given': 'The calculator shows both r and r²: the question asks for r.',
    'k67.r_variances_not_rooted': 'r = s_xy / (s_x s_y): take the square roots of the variances s_x² and s_y² first.',
    'k67.inside_outside': 'Compare the value with the range of the data: inside it is an interpolation, outside it an '
                          'extrapolation.',
    'k67.reliability_from_r': 'An interpolation is reliable when the correlation is strong (|r| close to 1), not when it '
                              'is weak.',
    'k67.extrapolation_trusted': 'Even with a strong correlation, an extrapolation assumes that the trend goes on outside '
                                 'the data: it is less reliable.',
    'k67.cdf_integrated': 'f is the derivative of F: differentiate F, do not integrate it.',
    'k67.cdf_differentiated': 'F is the area under f from 0 to x: integrate f, do not differentiate it.',
    'k67.median_midpoint': 'The median solves F(m) = 1/2: it is the middle of the interval only for a symmetric density.',
    'k67.median_root_outside': 'Of the two solutions of F(m) = 1/2, keep the one inside the interval where X lives.',
    'k67.uniform_not_divided': 'The density is 1/(b − a): multiply the length of the interval by it.',
    'k67.uniform_mean_width': 'E(X) is the middle of [a, b], (a + b)/2, not half the width.',
    'k67.uniform_var_not_squared': 'Var(X) = (b − a)²/12: square the width.',
    'k67.continuity_wrong_way': 'Keep all of k: for X ≤ k go up to k + 0.5, for X ≥ k go down to k − 0.5.',
    'k67.continuity_missing': 'Use the continuity correction: each whole number k stands for the interval from k − 0.5 to '
                              'k + 0.5.',
    'k67.continuity_interval': 'That interval stands for P(X = k) only.',
    'k67.continuity_strict': 'X < k leaves k out (X ≤ k − 1), so stop at k − 0.5; X > k means X ≥ k + 1, so start at '
                             'k + 0.5.',
    'k67.continuity_equal_zero': 'For a continuous Y, P(Y = k) = 0: use the interval from k − 0.5 to k + 0.5.',
    'k67.continuity_cumulative': 'That approximates P(X ≤ k), not P(X = k).',
    'k67.continuity_whole_unit': 'The correction is half a unit on each side of k: from k − 0.5 to k + 0.5.',
    'k67.histogram_skewed': 'A normal curve is symmetric: this histogram is skewed.',
    'k67.histogram_two_peaks': 'A normal curve has one peak: this histogram has two.',
    'k67.histogram_flat': 'A normal curve has one peak and low tails: this histogram is flat.',
    # Phase 3b: 3P analysis, second wave
    'k67.rate_is_value': 'That is the value at the point: the rate of change there is the derivative, the slope of the '
                         'tangent.',
    'k67.rate_average_for_instant': 'That is the average rate from 0 to that point: the rate at one moment is the '
                                    'derivative.',
    'k67.growth_decay_base': 'Look at the factor for each step: above 1 (or a > 0 in e^(ax)) is growth, between 0 and 1 '
                             '(a < 0) is decay.',
    'k67.growth_decay_coefficient': 'The number in front only sets the start value: the factor for each step decides '
                                    'growth or decay.',
    'k67.growth_negative_exponent': 'A minus in the exponent turns the factor round: A^(−x) = (1/A)^x.',
    'k67.power_beats_exp': 'In the long run eˣ is above any power xⁿ: the power is only larger between the two meeting '
                           'points.',
    'k67.between_crossings': 'Between the two meeting points the power xⁿ is above eˣ: check a value there.',
    'k67.ln_domain_forgotten': 'ln is only defined for a positive number: the bracket must be above 0.',
    'k67.ln_negative_input': 'ln of a negative number does not exist: ln is negative when the bracket is between 0 and 1.',
    'k67.ln_sign_reversed': 'ln u is negative for 0 < u < 1 and positive for u > 1: the sign is the other way round.',
    'k67.ln_whole_domain': 'ln u is not positive everywhere it is defined: it is negative for 0 < u < 1 and 0 at u = 1.',
    'k67.ln_one_zero': 'ln 1 = 0, which is not positive: the inequality is strict.',
    'k67.convert_a_minus_one': 'a = ln A: A − 1 is the change per step, close to ln A only when A is close to 1.',
    'k67.convert_power_forgotten': 'A^(kx) = e^(kx ln A): multiply ln A by k.',
    'k67.shift_direction': 'Adding b inside the bracket moves the graph b to the LEFT (to the right if b < 0).',
    'k67.shift_axis': 'Adding inside the bracket moves the graph sideways; adding outside moves it up or down.',
    'k67.stretch_axis': 'A factor in front stretches vertically; a factor of x inside stretches horizontally, by 1/a.',
    'k67.stretch_factor_inverse': 'y = f(ax) is a horizontal stretch by 1/a, not by a.',
    'k67.stretch_as_shift': 'Multiplying stretches the graph; adding moves it.',
    'k67.reflection_axis': 'A minus in front (−f(x)) reflects in the x-axis; a minus on x (f(−x)) reflects in the y-axis.',
    'k67.reflection_as_shift': 'A minus sign multiplies by −1: it reflects the graph, it does not move it.',
    'k67.factor_one_period': 'That is the factor for one year: over n years it is e^(an).',
    'k67.percent_added': 'Percentage changes compound: over n years the factor is e^(an), not n times the change of one '
                         'year.',
    'k67.log_scale_linear': 'It is ln y that is linear in t, so y itself is exponential: y = e^(mt + p).',
    'k67.log_intercept_not_exp': 'The constant is e^p, not p: y = e^(mt + p) = e^p · e^(mt).',
    'k67.log_slope_intercept_swapped': 'The slope m goes with t in the exponent; the intercept p gives the constant e^p.',
    'k67.change_speed': 'Look at the slope: steeper and steeper is faster and faster; flatter and flatter is more and more '
                        'slowly.',
    'k67.change_direction': 'Check whether the values go up or down as t grows: the sign of the derivative.',
    'k67.logistic_switch': 'A logistic model grows faster and faster at first, then more and more slowly as it nears its '
                           'limit.',
    'k67.narrower_strips': 'Narrower strips follow the curve more closely: the estimate gets closer to the area.',
    'k67.primitive_point_value': 'The constant comes from F(x₀) = y₀: C = y₀ − G(x₀), not y₀ itself.',
    'k67.area_part_missed': 'The region goes on past that point: integrate over the whole region.',
    'k67.area_one_graph': 'The region lies between the two graphs: integrate |f(x) − g(x)|.',
    'k67.average_not_divided': 'That is the distance: divide it by the time for the average speed.',
    'k67.average_of_ends': 'The mean of the speeds at the two ends is not the average speed unless v is linear: use the '
                           'integral.',
    'k67.average_velocity_for_speed': 'That is the average velocity: the speed uses the distance, the integral of |v|.',
    'k67.arc_not_squared': 'Square the derivative: the formula is ∫√(1 + f′(x)²) dx.',
    # Phase 3b: 3P statistics, second wave
    'k67.transformed_ln_value': 'That is ln y: undo the ln, y = e^(that value).',
    'k67.transformed_x_not_logged': 'The line uses ln x: put ln x into it, not x itself.',
    'k67.area_height_missed': 'The area of the rectangle is width × height: multiply by the height of the density.',
    'k67.normal_fit_np': 'np is below 5: the bar chart is too lopsided for a normal curve.',
    'k67.normal_fit_nq': 'n(1 − p) is below 5: the bar chart is too lopsided for a normal curve.',
    'k67.count_probability_only': 'That is the probability: the expected number is n × the probability.',
    'k67.inverse_area_left': 'P(X < a) is already the area to the left of a: enter it as it is.',
    'k67.area_halved': 'Halve only for an interval in the middle: here the area is on one side.',
    'k67.middle_lower_end': 'That area gives the lower end: for the upper end enter (1 + p)/2.',
    'k67.middle_area_outside': 'That is the area outside the middle interval: the area to the left of the upper end is '
                               '(1 + p)/2.',
    'k67.test_proves': 'A test gives evidence, never proof: rejecting H₀ does not prove it false.',
    'k67.error_types_swapped': 'Type 1: rejecting a true H₀. Type 2: accepting a false H₀.',
    'k67.error_missed': 'The decision does not match the truth: that is an error.',
    'k67.error_when_right': 'The decision matches the truth: no error is made.',
    'k67.type2_power': 'That is the probability of rejecting H₀: a type 2 error is NOT rejecting it.',
    'k67.type2_under_h0': 'Use the true p, not p₀: a type 2 error happens when H₀ is false.',
    'k67.type2_boundary': 'The critical value itself is in the critical region: the type 2 error stops just before it.',
    'k67.two_tailed_half_level': 'Two-tailed: each tail holds half the level, so the area to the left of the upper '
                                 'critical value is 1 − level/2.',
}
