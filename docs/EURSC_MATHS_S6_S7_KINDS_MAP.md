# European School mathematics, S6 and S7: the kinds map (Phase 0)

Written by `scripts/eursc_maths67_kinds_map.py` from `generators/eursc/maths67_kinds_map.py`; do not edit by hand. Plan: `docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md` (decisions G1 to G8; the S7 map in section 6, the S6 map in section 11). Mapped so far: S6, S7.

Each lesson gets numbered question kinds (K1, K2, ...), each written for one or more syllabus lines and for the sections of the lesson it practises, at the tiers it serves (f foundational, i intermediate, d difficult). Reused GCSE and S4/S5 slots are listed under their lesson. The lesson's bank stays in the practice pool beside them (G6).

The **first wave** (column 1) is one kind per section, built first; the kinds marked 2 follow (David, 2026-12-02, for S7; the same rule for S6). Reused slots join with the first wave.

## Answer formats

| Code | The pupil gives | Checker |
|---|---|---|
| `num` | an exact number: a whole number, a decimal or a fraction | number, fraction |
| `approx` | a value rounded as the question says (decimal places or significant figures), accepted within half a unit of the last digit | rounded |
| `gdc` | a value from the GDC, to 3 significant figures, accepted within the rounding; the question is marked GDC (decision G5) | rounded |
| `exact` | an exact value with a root, π, e or ln | exact_value |
| `pi` | a multiple of π | pi_multiple |
| `expr` | an expression in x: a derivative, a primitive fixed by a value, an inverse, a line y = mx + p | expression |
| `pt` | a point, (x, y) or (x, y, z) | point |
| `vec` | a vector with exact components, in the plane or in space | vector (2D), vector3 (3D) |
| `list` | several exact values, in any order | exact_list |
| `cplx` | a complex number; where the question asks for a form (a + bi or r·e^{iθ}) the form is checked too | complex |
| `intv` | an interval or a union of intervals, in the lessons' notation ]a, b] (the (a, b] notation accepted) | interval |
| `lim` | a limit: a number, +∞ or −∞ | limit |
| `dir` | a direction or normal vector, in the plane or in space, any non-zero multiple accepted | direction |
| `plane` | a Cartesian equation ax + by + cz = d, any non-zero multiple accepted | plane |
| `mcq` | multiple choice, each wrong option a computed slip with a note | mcq |
| `svg` | multiple choice on a graph the generator draws as SVG (decision G8) | mcq |
| `concept` | multiple choice on a meaning or a method that no solver can work out again; at most one per band | mcq |

## Totals

| Course and year | Lessons | Kinds | First wave | Typed | Multiple choice | Reused slots |
|---|---|---|---|---|---|---|
| S6 5P | 27 | 209 | 160 | 170 | 39 | 16 |
| S7 5P | 23 | 200 | 131 | 165 | 35 | 8 |
| S6 3P | 14 | 103 | 91 | 84 | 19 | 13 |
| S7 3P | 11 | 96 | 65 | 74 | 22 | 6 |

By answer format: `num` 224, `approx` 34, `gdc` 32, `exact` 40, `pi` 12, `expr` 51, `pt` 35, `vec` 7, `list` 13, `cplx` 16, `intv` 37, `lim` 13, `dir` 5, `plane` 1, `mcq` 101, `svg` 19, `concept` 11.

## S6 5P

### `5p_complex_numbers_intro`: Introduction to complex numbers

Lines: AL01 z = a + bi: real part, imaginary part, conjugate and inverse; AL02 sums, products and quotients of complex numbers; AL03 quadratic equations with real coefficients and a negative discriminant; AL04 other equations with complex solutions.

Sections: 1 What is a complex number?; 2 Powers of i; 3 Adding, subtracting and multiplying; 4 The conjugate, division and the inverse; 5 Quadratic equations with a negative discriminant; 6 Solving equations with z and z̄.

Bands (kinds, of which typed): f 6 (5), i 7 (6), d 5 (5); first wave f 5 (5), i 6 (6), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K297 `ci6_power_i` | 1 | 2 | AL01 | fi | `cplx` | A power of i, from the remainder of the power divided by 4 |
| K298 `ci6_arith` | 1 | 3 | AL02 | fid | `cplx` | A sum, difference, product or square of complex numbers, then z·w̄ or z² + w, written as a + bi |
| K299 `ci6_divide` | 1 | 4 | AL01 AL02 | fid | `cplx` | An inverse, a quotient, or z from (c + di)z + w = u, written as a + bi with the conjugate of the bottom |
| K300 `ci6_quadratic` | 1 | 5 | AL03 | fid | `list` | The two non-real roots of a quadratic with real coefficients and a negative discriminant |
| K301 `ci6_conj_equation` | 1 | 6 | AL04 AL01 | id | `cplx` | Solve an equation with z and its conjugate: put z = x + yi and match the real and imaginary parts |
| K302 `ci6_parts` | 1 | 1, 2, 3 | AL01 | fi | `cplx` | The real or the imaginary part of an expression in z (slip: the imaginary part given with i, which the complex answer box can read) |
| K303 `ci6_conjugate_mcq` | 2 | 4 | AL01 | fi | `mcq` | Which number is the conjugate or the inverse of z (slips: the real part negated, 1/a + 1/(bi)) |
| K304 `ci6_from_roots` | 2 | 5 | AL03 | d | `expr` | The quadratic with real coefficients that has a given non-real root (its conjugate is the other root) |

### `5p_sequences`: Sequences

Lines: AL05 sequences from examples; growth and decay; AL06 explicit and recursive notation, first term u0 or u1; AL07 terms of explicit and recursive sequences, with or without technology; AL08 the graph of a sequence; AL09 whether an explicit sequence is increasing or decreasing; AL10 the limit of an explicit sequence; (-1)^n, (-1)^n/n and 1/n.

Sections: 1 What is a sequence?; 2 Finding terms: explicit and recursive rules; 3 Showing that a sequence is increasing or decreasing; 4 Finding the limit of a sequence given by a formula; 5 Exploring a recursive rule with the GDC.

Bands (kinds, of which typed): f 5 (2), i 7 (3), d 5 (3); first wave f 3 (2), i 4 (3), d 4 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K305 `sq6_term` | 1 | 2 | AL05 AL06 AL07 | fid | `num` | A term of a sequence from its explicit formula or its recursive rule (first term u0 or u1) |
| K306 `sq6_monotone` | 1 | 3 | AL09 AL08 | fid | `mcq` | Whether an explicit sequence increases or decreases, from the sign of u(n+1) − u(n) |
| K307 `sq6_limit` | 1 | 4 | AL10 | fid | `lim` | The limit of a fraction in n (divide by the highest power), or +∞ |
| K308 `sq6_recursive_gdc` | 1 | 5 | AL07 AL10 | id | `gdc` | A term far along a recursive sequence with the GDC, or the value its terms approach |
| K309 `sq6_find_rule` | 2 | 2 | AL05 AL06 | fi | `mcq` | Which explicit or recursive rule gives the terms listed |
| K310 `sq6_graph` | 2 | 3 | AL08 | fi | `svg` | Which drawn graph of the points (n, uₙ) belongs to a sequence |
| K311 `sq6_oscillating` | 2 | 4 | AL10 | id | `mcq` | Whether (−1)ⁿ, (−1)ⁿ/n, 1/n or a fraction in n converges, and to what |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `5p_functions_domain_range`: Functions, domain and range

Lines: AN01 real situations modelled by functions and graphs; AN02 domain and range.

Sections: 1 Is it a function? Lists, equations and graphs; 2 Function notation: finding f(3), f(a + 1) and solving f(x) = k; 3 Domain and range from a graph; 4 The domain from a formula; 5 The range from a formula; 6 Functions as models: the domain from the context.

Bands (kinds, of which typed): f 6 (4), i 7 (6), d 6 (5); first wave f 6 (4), i 6 (5), d 5 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K312 `fd6_is_function` | 1 | 1 | AN01 | fid | `mcq` | Which list of pairs, equation or graph gives y as a function of x (the vertical line test) |
| K313 `fd6_evaluate` | 1 | 2 | AN01 | fi | `num` | f(3) or f(−2) for a quadratic or a fraction |
| K314 `fd6_domain_graph` | 1 | 3 | AN02 | fid | `intv` | The domain or the range of a drawn function as an interval, filled and open ends read |
| K315 `fd6_domain_formula` | 1 | 4 | AN02 | fid | `intv` | The domain of a formula with a square root and a denominator |
| K316 `fd6_range_formula` | 1 | 5 | AN02 | fid | `intv` | The range of a quadratic from its vertex, of √(x − a) + b or of a/x + b |
| K317 `fd6_model_domain` | 1 | 6 | AN01 AN02 | id | `intv` | The domain of a model from its context: every length or time positive |
| K318 `fd6_solve_value` | 2 | 2 | AN01 | id | `list` | The x-values with f(x) = k for a quadratic |
| reused `eursc:N10/n10_m_which_function` | 1 | 1 | AN01 | f | `mcq` | Which set of pairs (x, y) gives y as a function of x |

### `5p_function_properties`: Properties of functions

Lines: AN03 parity and periodicity; AN04 domain, range, zeros, sign, parity and periodicity by graph, numbers or algebra.

Sections: 1 The x-intercepts and the sign of a function; 2 Solving an inequality with a sign table; 3 Even, odd or neither: testing f(−x); 4 Periodic functions: finding and using the period; 5 Combining even and odd functions.

Bands (kinds, of which typed): f 6 (3), i 7 (4), d 4 (3); first wave f 5 (3), i 5 (3), d 3 (2).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K319 `fp6_zeros_sign` | 1 | 1 | AN04 | fid | `intv` | Where a factorised polynomial is positive or negative (a squared factor keeps its sign) |
| K320 `fp6_sign_table` | 1 | 2 | AN04 | fid | `intv` | Solve a polynomial or fraction inequality with a sign table |
| K321 `fp6_parity` | 1 | 3 | AN03 AN04 | fid | `mcq` | Even, odd or neither, from f(−x), with a domain that is not symmetric as a trap |
| K322 `fp6_period` | 1 | 4 | AN03 | fi | `pi` | The period of λ·sin(ax + b) + c, λ·cos(ax + b) + c or tan(ax) |
| K323 `fp6_combine_parity` | 1 | 5 | AN03 | fi | `mcq` | Whether a sum or a product of known even and odd functions is even or odd (x²·cos x, x·sin x) |
| K324 `fp6_periodic_value` | 2 | 4 | AN03 AN04 | id | `num` | f at a large or negative x for a periodic function known on one period |
| K325 `fp6_parity_graph` | 2 | 3 | AN03 | fi | `svg` | Which drawn graph is of an even or an odd function (symmetric in the y-axis, or about the origin) |

### `5p_combining_functions`: Combining functions

Lines: AN05 sum, product, quotient and composition, and their domains; AN06 inverse functions and composition.

Sections: 1 Adding, subtracting, multiplying and dividing functions, and their domain; 2 Composition: one function after another; 3 Finding the domain of a composite; 4 Writing a function as a composite f(g(x)); 5 Finding an unknown function, and inverses.

Bands (kinds, of which typed): f 6 (4), i 7 (5), d 4 (4); first wave f 4 (3), i 5 (4), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K326 `cf6_operations` | 1 | 1 | AN05 | fid | `intv` | The domain of f + g, f·g or f/g: the overlap, without the zeros of g for f/g |
| K327 `cf6_compose` | 1 | 2 | AN05 | fid | `expr` | (f ∘ g)(x) or (g ∘ f)(x), simplified |
| K328 `cf6_comp_domain` | 1 | 3 | AN05 | id | `intv` | The domain of f ∘ g with a root or a fraction, from both conditions |
| K329 `cf6_decompose` | 1 | 4 | AN05 | fi | `mcq` | Which pair f, g gives h = f ∘ g (the inner function first) |
| K330 `cf6_unknown` | 1 | 5 | AN05 AN06 | id | `expr` | The inner or the outer function, from f and f ∘ g |
| K331 `cf6_compose_value` | 2 | 2 | AN05 | fi | `num` | (f ∘ g)(a): g first, then f |
| K332 `cf6_order` | 2 | 2 | AN05 | fi | `mcq` | Whether a formula is f ∘ g or g ∘ f (slip: the order) |
| reused `gcse:functions/_fn_i_composite_linear` | 1 | 2 | AN05 | f | `num` | f(g(a)) for two linear functions |

### `5p_inverse_functions`: Inverse functions

Lines: AN06 inverse functions and composition.

Sections: 1 What is an inverse function?; 2 Deciding whether a function has an inverse: the horizontal line test; 3 Finding the formula of the inverse and checking it; 4 The graph of the inverse: reflect in the line y = x; 5 Functions that are their own inverse, and the notation f⁻¹.

Bands (kinds, of which typed): f 5 (4), i 6 (4), d 5 (4); first wave f 4 (3), i 4 (2), d 3 (2).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K333 `if6_has_inverse` | 1 | 2 | AN06 | fi | `mcq` | Which function has an inverse on its domain (the horizontal line test, strictly monotone) |
| K334 `if6_formula` | 1 | 3 | AN06 | fid | `expr` | The formula of f⁻¹ for a linear function, (ax + b)/(cx + d) or a root function |
| K335 `if6_graph_point` | 1 | 4 | AN06 | fid | `pt` | A point of the graph of f⁻¹ from a point or a value of f (the coordinates swap) |
| K336 `if6_self_inverse` | 1 | 5 | AN06 | id | `mcq` | Which function is its own inverse: f(f(x)) = x |
| K337 `if6_inverse_value` | 2 | 3 | AN06 | fi | `num` | f⁻¹(b), by solving f(x) = b |
| K338 `if6_domain` | 2 | 3, 4 | AN06 | id | `intv` | The domain of f⁻¹: the range of f |
| K339 `if6_restrict` | 2 | 2 | AN06 | d | `intv` | The largest domain [h, +∞[ or ]−∞, h] on which a quadratic has an inverse |
| reused `gcse:functions/_fn_i_inverse_linear` | 1 | 3 | AN06 | f | `expr` | The inverse of a linear function |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `5p_graph_transformations`: Graph transformations

Lines: AN08 graphs of the basic functions, and the graphs of inverse functions; AN09 transformations f(x) + k, f(x + k), k f(x) and f(kx).

Sections: 1 Vertex form as a transformation of y = x²; 2 Moving a graph: f(x) + k and f(x + k); 3 Stretching a graph: k · f(x) and f(k · x); 4 Reflecting a graph: −f(x) and f(−x); 5 Combining transformations: take b out of the bracket first; 6 Rational functions: y = 1/x moved and stretched; 7 Sine and cosine graphs: amplitude, period, move and range.

Bands (kinds, of which typed): f 7 (5), i 9 (7), d 5 (4); first wave f 5 (4), i 7 (6), d 5 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K340 `gt6_vertex_form` | 1 | 1 | AN09 AN08 | fid | `pt` | The vertex of y = ax² + bx + c from its vertex form, by completing the square |
| K341 `gt6_translate` | 1 | 2 | AN09 | fi | `expr` | The equation of y = f(x) moved up or down and left or right, for a given f |
| K342 `gt6_stretch` | 1 | 3 | AN09 | fid | `mcq` | Which description fits k·f(x) or f(k·x): a vertical or a horizontal stretch, by k or 1/k |
| K343 `gt6_reflect` | 1 | 4 | AN09 AN08 | fi | `pt` | The image of a point of the graph under −f(x), f(−x) or k·f(x) |
| K344 `gt6_combined` | 1 | 5 | AN09 | id | `pt` | The image of a point or of the vertex under a·f(b(x + h)) + k, with b taken out of the bracket first |
| K345 `gt6_rational` | 1 | 6 | AN08 AN09 | id | `pt` | The centre where the asymptotes of (ax + b)/(x + d) cross, from k/(x − h) + v |
| K346 `gt6_sine_range` | 1 | 7 | AN08 AN09 | fid | `intv` | The range of a·sin(bx + c) + d or a·cos(bx + c) + d |
| K347 `gt6_sine_period` | 2 | 7 | AN09 | fi | `pi` | The period 2π/|b| of a·sin(bx + c) + d |
| K348 `gt6_which_graph` | 2 | 2, 3, 4 | AN09 | fi | `svg` | Which drawn graph is y = f(x) moved, stretched or reflected as the equation says |

### `5p_rational_functions`: Rational functions and inequalities

Lines: AN04 domain, range, zeros, sign, parity and periodicity by graph, numbers or algebra; AN08 graphs of the basic functions, and the graphs of inverse functions; AN17 asymptotes, increase and decrease, local and global extrema, convexity and inflection points; optimisation.

Sections: 1 Rational functions y = (ax + b)/(cx + d): domain, asymptotes and intercepts; 2 Where two graphs meet, and solving f(x) > g(x); 3 Solving inequalities with a fraction: the sign table; 4 Tables of variations: where a function increases and decreases.

Bands (kinds, of which typed): f 6 (5), i 7 (6), d 4 (4); first wave f 3 (3), i 4 (4), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K349 `rf6_asymptote` | 1 | 1 | AN08 AN17 AN04 | fid | `num` | The number in x = … or y = … for the vertical or the horizontal asymptote of (ax + b)/(cx + d) |
| K350 `rf6_meet_inequality` | 1 | 2 | AN04 | fid | `intv` | Where f(x) > g(x) for a line and a parabola, two parabolas or a fraction, from where the graphs meet |
| K351 `rf6_fraction_ineq` | 1 | 3 | AN04 | fid | `intv` | Solve a fraction inequality such as (ax + b)/(cx + d) ≥ k with a sign table |
| K352 `rf6_variations` | 1 | 4 | AN17 AN08 | id | `intv` | Where a function increases, from its formula or its table of variations (an asymptote splits the intervals) |
| K353 `rf6_meet_point` | 2 | 2 | AN04 | fi | `pt` | A point where the graphs of a line and a fraction or a parabola meet |
| K354 `rf6_intercepts` | 2 | 1 | AN04 | fi | `pt` | The x- or y-intercept of (ax + b)/(cx + d) |
| K355 `rf6_asymptotes_mcq` | 2 | 1 | AN08 | fi | `mcq` | Which pair of asymptotes belongs to (ax + b)/(cx + d) (slips: −d/c and a/c mixed up) |

### `5p_limits`: Limits and asymptotes

Lines: AN07 continuity, removable discontinuities, left and right limits; AN10 finite and infinite limits at a point and at infinity; AN11 limits at infinity, one-sided limits and limits at the ends of the domain.

Sections: 1 What a limit means, and finding it by substituting; 2 Limits of the form 0/0: factorise and cancel; 3 One-sided limits and continuity; 4 Infinite limits and vertical asymptotes; 5 Limits at infinity and horizontal asymptotes; 6 Limits at an end point of the domain; 7 Which method? Choosing how to find a limit.

Bands (kinds, of which typed): f 6 (5), i 8 (7), d 6 (6); first wave f 6 (5), i 7 (6), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K356 `lm6_substitute` | 1 | 1 | AN10 | fi | `lim` | A limit found by putting the value in |
| K357 `lm6_factor` | 1 | 2 | AN10 AN07 | fid | `lim` | A limit of the form 0/0: factorise, cancel and put the value in |
| K358 `lm6_one_sided` | 1 | 3 | AN07 | fid | `lim` | A one-sided limit at a of a function given by two formulas, the k that makes the limit exist, or a 0/0 piece |
| K359 `lm6_infinite` | 1 | 4 | AN10 AN11 | fid | `lim` | The limit from one side at a vertical asymptote: +∞ or −∞ from the sign of the bottom |
| K360 `lm6_infinity` | 1 | 5 | AN10 AN11 | fid | `lim` | The limit at +∞ or −∞ of a fraction of polynomials (divide by the highest power) |
| K361 `lm6_endpoint` | 1 | 6 | AN11 | id | `lim` | The limit at the end point of the domain of a function with √(ax + b) |
| K362 `lm6_method` | 1 | 7 | AN10 AN11 AN07 | fi | `mcq` | Which method finds a given limit: put the value in, factorise, the sign of the bottom, the highest power |
| K363 `lm6_continuity_k` | 2 | 3 | AN07 | id | `num` | The value of k that makes a two-piece function continuous at a |

### `5p_derivative`: The derivative

Lines: AN12 the derivative at a point as the gradient of the curve; AN13 derivatives from first principles; AN16 the gradient and the equation of a tangent.

Sections: 1 What is the derivative?; 2 From the average rate of change to the derivative; 3 Finding a derivative from first principles; 4 Finding the equation of a tangent; 5 Reading the graph of f′; 6 Differentiating powers, sums and multiples.

Bands (kinds, of which typed): f 5 (4), i 7 (6), d 4 (4); first wave f 5 (4), i 6 (5), d 3 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K364 `dv6_average_rate` | 1 | 2 | AN12 | fi | `num` | The slope of PQ from x = a to x = a + h: the average rate of change |
| K365 `dv6_first_principles` | 1 | 3 | AN13 | id | `expr` | f′(x) from first principles for a quadratic or 1/x: the limit of (f(x + h) − f(x))/h |
| K366 `dv6_tangent` | 1 | 4 | AN16 | fid | `expr` | The equation y = mx + p of the tangent at x = a |
| K367 `dv6_read_fprime` | 1 | 5 | AN12 | fi | `svg` | Which drawn graph is f′ for a drawn f: zeros at the turning points, above the axis where f increases |
| K368 `dv6_power_rule` | 1 | 6 | AN13 AN14 | fid | `expr` | The derivative of a sum of powers, with fractions and roots written as powers first |
| K369 `dv6_value` | 1 | 1, 6 | AN12 | fi | `num` | f′(a), the slope of the tangent at x = a |
| K370 `dv6_given_slope` | 2 | 4 | AN16 | id | `pt` | The point where the tangent has a given slope |

### `5p_differentiation_rules`: Rules of differentiation

Lines: AN14 the sum, product, quotient and chain rules on the basic functions; AN15 first, second and higher derivatives and what they mean.

Sections: 1 The product rule: one function times another; 2 The quotient rule: one function divided by another; 3 The chain rule: a function of a function; 4 Derivatives of sine and cosine; 5 Which rule? Combining the rules; 6 The second derivative.

Bands (kinds, of which typed): f 7 (6), i 7 (6), d 6 (6); first wave f 6 (5), i 6 (5), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K371 `dr6_product` | 1 | 1 | AN14 | fid | `expr` | The derivative of a product with the product rule |
| K372 `dr6_quotient` | 1 | 2 | AN14 | fid | `expr` | The derivative of a quotient with the quotient rule, simplified |
| K373 `dr6_chain` | 1 | 3 | AN14 | fid | `expr` | The derivative of (ax + b)ⁿ or √(u) with the chain rule |
| K374 `dr6_trig` | 1 | 4 | AN14 | fid | `expr` | The derivative of k·sin(ax + b) or k·cos(ax + b), x in radians |
| K375 `dr6_which_rule` | 1 | 5 | AN14 | fi | `mcq` | Which rule to use first for a function: the last operation |
| K376 `dr6_second` | 1 | 6 | AN15 | fid | `num` | f″(a) for a polynomial or a product, or the acceleration s″(t) |
| K377 `dr6_combined` | 2 | 5 | AN14 | d | `expr` | The derivative of a function that needs two rules, such as x(2x + 1)³ or sin x / x |
| K378 `dr6_slope_value` | 2 | 1, 2, 3 | AN14 | fi | `num` | The slope f′(a) of a product, a quotient or a composite |

### `5p_derivative_applications`: Applications of the derivative

Lines: AN17 asymptotes, increase and decrease, local and global extrema, convexity and inflection points; optimisation; AN18 a function's features from the graph of its derivative, and the reverse.

Sections: 1 Where f increases and decreases: the sign of f′; 2 The table of variations; 3 Stationary points: local maximum, local minimum or neither?; 4 Where the graph is convex or concave, and points of inflexion; 5 Reading a function from the graph of its derivative; 6 Optimisation: the largest or smallest value in a problem; 7 Motion on a line: velocity, acceleration and distance; 8 How many solutions does f(x) = k have?.

Bands (kinds, of which typed): f 5 (3), i 8 (7), d 9 (8); first wave f 5 (3), i 7 (6), d 7 (6).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K379 `da6_monotone` | 1 | 1 | AN17 | fid | `intv` | Where a polynomial increases or decreases, from the sign of f′ |
| K380 `da6_extremum_value` | 1 | 2 | AN17 | fid | `num` | The local maximum or minimum value from the table of variations, or the constant k from that value |
| K381 `da6_nature` | 1 | 3 | AN17 | fid | `mcq` | Whether a stationary point is a local maximum, a local minimum or neither (the signs of f′ or f″) |
| K382 `da6_inflexion` | 1 | 4 | AN17 | id | `pt` | The point of inflexion of a cubic, given expanded or as a(x − p)²(x − q), from f″ |
| K383 `da6_from_fprime` | 1 | 5 | AN18 | f | `svg` | Read a drawn graph of f′: where f increases, its extrema or its points of inflexion |
| K384 `da6_optimise` | 1 | 6 | AN17 | id | `num` | The largest or smallest value of a quantity in a problem (a fence, a box, a cost) |
| K385 `da6_motion` | 1 | 7 | AN17 AN15 | fid | `num` | The velocity, the acceleration or the time an object turns round, from its position s(t) |
| K386 `da6_count_solutions` | 1 | 8 | AN17 | id | `num` | The number of solutions of f(x) = k, from the table of variations or from the formula |
| K387 `da6_convex` | 2 | 4 | AN17 | id | `intv` | Where the graph is convex: f″(x) > 0 |
| K388 `da6_optimise_two` | 2 | 6 | AN17 | d | `num` | The largest value of an expression in two numbers with a condition, such as x²y with x + y = 20 |

### `5p_exp_log`: Exponentials and logarithms

Lines: AN19 exponential functions reviewed; logarithmic functions, their properties and graphs; AN22 the definitions of ln and of e^x; AN23 the index laws and the logarithm rules (product, quotient, power, root); AN24 exponential and logarithmic equations and inequalities, rejecting invalid solutions; AN26 domain, intercepts, limits, asymptotes, derivatives, extrema, curvature and inflection, and the sketch.

Sections: 1 Exponential functions y = aˣ and the number e; 2 The natural logarithm ln x; 3 Logarithms in other bases: log x and log₂ x; 4 Laws of logarithms; 5 Equations and inequalities with logarithms; 6 Derivatives of eˣ and ln x; 7 Exponential growth and decay: the models; 8 Finding k, and when an amount is reached.

Bands (kinds, of which typed): f 9 (7), i 9 (8), d 7 (7); first wave f 9 (7), i 8 (7), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K389 `el6_exp_graph` | 1 | 1 | AN19 AN22 AN23 | fi | `svg` | Which drawn graph is y = aˣ, y = a⁻ˣ or y = eˣ + k (through (0, 1), above its asymptote) |
| K390 `el6_ln_solve` | 1 | 2 | AN22 AN19 AN24 | fid | `exact` | Solve e^(ax) = b or ln(x − a) = b exactly |
| K391 `el6_log_value` | 1 | 3 | AN19 AN23 | fi | `num` | log x or log₂ x of a power of 10 or of 2, without a calculator |
| K392 `el6_log_laws` | 1 | 4 | AN23 | fid | `exact` | An expression with ln or log written as one logarithm with the laws |
| K393 `el6_log_equation` | 1 | 5 | AN24 | id | `list` | Solve an equation with several logarithms or 2 ln(x + a), and reject the solutions outside the domain |
| K394 `el6_derivative` | 1 | 6 | AN26 | fid | `expr` | The derivative of a function with eˣ or ln x, with the product, quotient or chain rule |
| K395 `el6_model` | 1 | 7 | AN19 | fi | `approx` | A value of N₀e^(kt) or N₀e^(−kt) at a given time, or its change between two times |
| K396 `el6_find_k` | 1 | 8 | AN24 AN19 | id | `exact` | k in N₀e^(kt) from a second value, exactly |
| K397 `el6_when` | 2 | 8 | AN24 | id | `approx` | The time when N₀e^(kt) reaches a value, to 3 significant figures |
| K398 `el6_inequality` | 2 | 5 | AN24 | d | `intv` | Solve an inequality with eˣ or ln x: the domain first, the direction kept |
| reused `eursc:N23/n23_value` | 1 | 3 | AN19 | f | `num` | A logarithm of a power, without a calculator |
| reused `eursc:N24/n24_m_rule` | 1 | 4 | AN23 | f | `mcq` | Which expression equals log x + log y |
| reused `eursc:N25/n25_log_eq` | 1 | 5 | AN24 | f | `num` | Solve logₐ x = k |

### `5p_exp_log_methods`: Euler's and Newton's methods, and the full study of a function

Lines: AN20 e^x as the solution of y' = y with y(0) = 1, and ln as its inverse; AN21 Euler's method for y' = y, as an algorithm with several step sizes; AN25 Newton's tangent method, as an algorithm for roots; AN26 domain, intercepts, limits, asymptotes, derivatives, extrema, curvature and inflection, and the sketch.

Sections: 1 eˣ: the function equal to its own derivative; 2 Euler's method: building eˣ step by step; 3 Newton's method: finding a root with tangents; 4 Limits with eˣ and ln x: which one wins; 5 The full study of a function, from the domain to the sketch; 6 Models: reading a situation from the study of a function.

Bands (kinds, of which typed): f 5 (5), i 7 (7), d 6 (6); first wave f 4 (4), i 6 (6), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K399 `em6_own_derivative` | 1 | 1 | AN20 | fi | `exact` | The slope of y = k·eˣ at a point, or the point where the slope has a given value (slope = height) |
| K400 `em6_euler` | 1 | 2 | AN21 | fid | `approx` | Euler's estimate of eᵃ for y′ = y, y(0) = 1 with step h: (1 + h)ⁿ |
| K401 `em6_newton` | 1 | 3 | AN25 | fid | `approx` | One or two steps of Newton's method xₙ₊₁ = xₙ − f(xₙ)/f′(xₙ) |
| K402 `em6_limits` | 1 | 4 | AN26 | fid | `lim` | A limit mixing eˣ, ln x and powers: which one wins |
| K403 `em6_extremum` | 1 | 5 | AN26 | id | `exact` | The extremum of ln x / x or a similar product or quotient with eˣ or ln x, exactly |
| K404 `em6_model` | 1 | 6 | AN26 | id | `approx` | A model read from its study: the highest value, when it is reached, or the level it settles to |
| K405 `em6_domain` | 2 | 5 | AN26 | fi | `intv` | The domain of a function with ln and a fraction |
| K406 `em6_euler_error` | 2 | 2 | AN21 | d | `approx` | The error of Euler's estimate against eᵃ, for two step sizes |

### `5p_vectors_distance`: Vectors in 2D and distance

Lines: GE02 the distance between two points.

Sections: 1 The vector from A to B, and equal vectors; 2 Adding vectors and multiplying by a number; 3 Length of a vector and distance between two points; 4 Midpoint and a point part of the way from A to B; 5 Parallel vectors and points on one line.

Bands (kinds, of which typed): f 8 (7), i 7 (6), d 4 (4); first wave f 7 (7), i 5 (5), d 3 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K407 `vd6_vector_ab` | 1 | 1 | GE02 GE01 | fi | `vec` | The vector AB from the coordinates of A and B |
| K408 `vd6_combination` | 1 | 2 | GE01 | fi | `vec` | A combination such as 2u − 3v, component by component |
| K409 `vd6_distance` | 1 | 3 | GE02 | fid | `exact` | The distance AB or the length of a vector: a whole number or a simplified root |
| K410 `vd6_division_point` | 1 | 4 | GE02 GE01 | fid | `pt` | The midpoint of AB, the end B from the midpoint and A, or the point a fraction of the way from A to B |
| K411 `vd6_parallel_k` | 1 | 5 | GE01 GE04 | fid | `num` | The value of k that makes two vectors parallel: ad − bc = 0 |
| K412 `vd6_collinear` | 2 | 5 | GE01 | fi | `mcq` | Whether three points lie on one line: AB a multiple of AC |
| K413 `vd6_parallelogram` | 2 | 4 | GE02 GE01 | id | `pt` | The fourth vertex of a parallelogram ABCD |
| reused `eursc:N40/n40_k` | 1 | 5 | GE01 | f | `num` | The value of k that makes two vectors linearly dependent |
| reused `eursc:N69/n69_fourth` | 1 | 4 | GE02 | f | `vec` | The point D with AB = CD |

### `5p_line_equations`: Equations of a line

Lines: GE01 vector, parametric and Cartesian equations of a line; loci.

Sections: 1 What is a vector equation of a line?; 2 Writing the vector and parametric equations of a line; 3 Cartesian equation of a line: ax + by = c; 4 Slope and y-intercept: y = mx + p, and horizontal and vertical lines; 5 Finding the line through two points.

Bands (kinds, of which typed): f 6 (5), i 6 (5), d 3 (3); first wave f 5 (5), i 4 (4), d 2 (2).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K414 `le6_param_point` | 1 | 2 | GE01 | fid | `pt` | The point of the line A + t·u for a given t, or the point where t takes a given value |
| K415 `le6_to_cartesian` | 1 | 3 | GE01 | fi | `expr` | The Cartesian equation of a line from its parametric equations, written as y = mx + p |
| K416 `le6_slope` | 1 | 4 | GE01 | fi | `num` | The slope of a line from ax + by = c or from a direction vector |
| K417 `le6_two_points` | 1 | 5 | GE01 | fid | `expr` | The line through two points, as y = mx + p |
| K418 `le6_on_line` | 2 | 3 | GE01 | fi | `mcq` | Which point lies on a line given by ax + by = c or by its parametric form |
| K419 `le6_direction` | 2 | 2, 4 | GE01 | id | `dir` | A direction vector of ax + by = c, or a normal vector |
| reused `eursc:N9/n9_to_slope_form` | 1 | 4 | GE01 | f | `num` | ax + by + c = 0 written as y = mx + p: m and p |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `5p_circles`: Circles

Lines: GE03 the equation of a circle; centre and radius from the equation.

Sections: 1 Writing the equation of a circle from its centre and radius; 2 Where a circle cuts the axes; 3 Finding the centre and radius by completing the square; 4 Deciding whether an equation is a circle, a point or no points; 5 Deciding whether a point is inside, on or outside a circle; 6 Where a line meets a circle; tangents.

Bands (kinds, of which typed): f 6 (4), i 8 (6), d 5 (4); first wave f 5 (3), i 6 (4), d 4 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K420 `cr6_radius` | 1 | 1 | GE03 | fi | `exact` | The radius of a circle with a given centre through a given point, or read from its equation |
| K421 `cr6_axes` | 1 | 2 | GE03 | fid | `list` | Where a circle cuts the x-axis or the y-axis |
| K422 `cr6_centre` | 1 | 3 | GE03 | fid | `pt` | The centre of x² + y² + Dx + Ey + F = 0, by completing the square |
| K423 `cr6_circle_or_not` | 1 | 4 | GE03 | id | `mcq` | Whether an equation is a circle, a single point or no points: the sign of k |
| K424 `cr6_inside` | 1 | 5 | GE03 GE02 | fi | `mcq` | Whether a point is inside, on or outside a circle |
| K425 `cr6_contact` | 1 | 6 | GE03 | id | `pt` | The point of contact of a line that touches a circle |
| K426 `cr6_radius_general` | 2 | 3 | GE03 | id | `exact` | The radius of x² + y² + Dx + Ey + F = 0, after dividing by a if needed |
| K427 `cr6_meet_count` | 2 | 6 | GE03 | fi | `num` | How many points a line and a circle have in common, from the discriminant |
| reused `eursc:N31/n31_line_circle` | 1 | 6 | GE03 | f | `mcq` | Whether a line at a given distance from the centre is a tangent, a secant or neither |

### `5p_intersecting_lines`: Intersecting lines

Lines: GE04 intersecting, coincident or parallel lines, and the point of intersection.

Sections: 1 How two lines lie: intersecting, parallel or coincident; 2 Where two lines meet: solving the Cartesian equations; 3 Where lines meet when they are given in parametric form; 4 Three lines: concurrent lines and triangles.

Bands (kinds, of which typed): f 5 (3), i 6 (3), d 5 (4); first wave f 3 (2), i 4 (2), d 3 (2).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K428 `il6_position` | 1 | 1 | GE04 | fi | `mcq` | Whether two lines intersect, are parallel or coincide, from their equations |
| K429 `il6_meet_cartesian` | 1 | 2 | GE04 | fid | `pt` | The point where two lines ax + by = c meet |
| K430 `il6_meet_param` | 1 | 3 | GE04 GE01 | fid | `pt` | The point where a parametric line meets a Cartesian line, or two parametric lines meet |
| K431 `il6_concurrent` | 1 | 4 | GE04 | id | `mcq` | Whether three lines are concurrent: the point where two meet put into the third |
| K432 `il6_parallel_k` | 2 | 1 | GE04 | fi | `num` | The value of k for which two lines are parallel |
| K433 `il6_check_point` | 2 | 2 | GE04 | fi | `mcq` | Which point lies on both lines |
| K434 `il6_triangle_vertex` | 2 | 4 | GE04 | d | `pt` | A vertex of the triangle formed by three lines |
| K435 `il6_triangle_area` | 2 | 4 | GE04 | d | `num` | The area of the triangle formed by three lines, one side on an axis |

### `5p_scalar_product`: Scalar product, angles, parallel and perpendicular lines

Lines: GE05 the scalar product, orthogonal vectors and the angle between two lines; GE06 recognise them from their equations; the line through a point parallel or perpendicular to a line.

Sections: 1 Calculating the scalar product and reading its sign; 2 Perpendicular vectors and the normal vector of a line; 3 Finding the angle between two vectors; 4 Finding the angle between two lines; 5 Recognising parallel and perpendicular lines; 6 The line through a point, parallel or perpendicular to a line; 7 Right angles and altitudes in a triangle.

Bands (kinds, of which typed): f 8 (6), i 8 (6), d 5 (5); first wave f 7 (6), i 7 (6), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K436 `sp6_dot` | 1 | 1 | GE05 | fi | `num` | The scalar product of two vectors, and the type of angle from its sign |
| K437 `sp6_perp_k` | 1 | 2 | GE05 GE06 | fid | `num` | The value of k that makes two vectors perpendicular |
| K438 `sp6_angle_vectors` | 1 | 3 | GE05 | fid | `approx` | The angle between two vectors, or the angle BAC of a triangle, in degrees to 1 decimal place |
| K439 `sp6_angle_lines` | 1 | 4 | GE05 | id | `approx` | The acute angle between two lines, from direction or normal vectors |
| K440 `sp6_parallel_perp` | 1 | 5 | GE06 | fi | `mcq` | Whether two lines are parallel, perpendicular or neither, from their equations |
| K441 `sp6_line_through` | 1 | 6 | GE06 | fid | `expr` | The line through a point, parallel or perpendicular to ax + by = c, as y = mx + p |
| K442 `sp6_right_triangle` | 1 | 7 | GE05 GE06 | id | `num` | The area of a triangle with a right angle shown by a zero scalar product, or k for a right angle |
| K443 `sp6_normal` | 2 | 2 | GE06 | fi | `mcq` | Which vector is normal to the line ax + by = c |
| reused `eursc:N41/n41_dot` | 1 | 1 | GE05 | f | `num` | The scalar product of two vectors in components |
| reused `eursc:N42/n42_perp_k` | 1 | 2 | GE05 | f | `num` | The value of k that makes two vectors perpendicular |

### `5p_projection_distances`: Projection and distances

Lines: GE07 the perpendicular projection of a point on a line; GE08 the distance from a point to a line, and between two parallel lines.

Sections: 1 Projection on a line given by a vector equation; 2 Projection on a line given by a Cartesian equation, and the distance PH; 3 The distance from a point to a line, and which side of the line a point is on; 4 The distance between two parallel lines; 5 Reflections and areas with the projection and the distance.

Bands (kinds, of which typed): f 3 (2), i 5 (4), d 6 (6); first wave f 2 (2), i 4 (4), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K444 `pd6_projection_vector` | 1 | 1 | GE07 | fid | `pt` | The projection H of a point P on a line A + t·u |
| K445 `pd6_projection_cartesian` | 1 | 2 | GE07 GE08 | id | `pt` | The projection H of a point on ax + by = c, along the normal vector |
| K446 `pd6_distance` | 1 | 3 | GE08 | fid | `exact` | The distance from a point to ax + by = c (or to y = mx + p, rewritten first) |
| K447 `pd6_parallel_distance` | 1 | 4 | GE08 | id | `exact` | The distance between two parallel lines (the same a and b first) |
| K448 `pd6_reflection` | 1 | 5 | GE07 GE08 | d | `pt` | The reflection of a point in a line: H is the midpoint |
| K449 `pd6_side` | 2 | 3 | GE08 | fi | `mcq` | Whether two points are on the same side of a line: the sign of ax + by − c, or above and below y = mx + p |
| K450 `pd6_triangle_area` | 2 | 5 | GE08 | d | `num` | The area of a triangle: a base times the distance from the third vertex, halved |

### `5p_velocity_vectors`: Velocity vectors and motion

Lines: GE09 the velocity vector and the speed of a moving object.

Sections: 1 Position and velocity of a moving object; 2 Finding the speed, and a velocity with a given speed; 3 The path of an object, and when it reaches a line or a point; 4 Deciding whether two objects collide; 5 Finding when two objects are closest.

Bands (kinds, of which typed): f 3 (3), i 6 (5), d 5 (4); first wave f 3 (3), i 4 (3), d 3 (2).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K451 `vv6_position` | 1 | 1 | GE09 GE01 | fi | `pt` | The position r₀ + t·v of an object at a time t |
| K452 `vv6_speed` | 1 | 2 | GE09 | fi | `exact` | The speed of an object, the length of its velocity vector |
| K453 `vv6_path` | 1 | 3 | GE09 GE01 | fid | `num` | The time when an object crosses an axis, reaches a line, or is first at a distance from O |
| K454 `vv6_collide` | 1 | 4 | GE09 GE04 | id | `mcq` | Whether two objects collide (the same time for x and y) or only their paths cross |
| K455 `vv6_closest` | 1 | 5 | GE09 GE02 | d | `num` | The time when two objects are closest, from the quadratic d(t)² |
| K456 `vv6_velocity_speed` | 2 | 2 | GE09 | id | `vec` | The velocity with a given speed in the direction of a vector |
| K457 `vv6_path_equation` | 2 | 3 | GE09 GE01 | id | `expr` | The Cartesian equation y = mx + p of the path of an object |

### `5p_counting`: Counting principles and permutations

Lines: SP01 tree diagrams and their limits; SP02 permutations and combinations, with and without repetition.

Sections: 1 What is a counting problem?; 2 Counting choices made in stages: multiply; 3 Restrictions and “at least one”: count all, then subtract; 4 Counting separate cases: add; 5 Simplifying factorials and solving equations with them; 6 Permutations: choosing k of n in order; 7 Next to each other, or not: blocks and gaps; 8 Arranging objects when some are identical; 9 Choosing the right count.

Bands (kinds, of which typed): f 7 (6), i 9 (8), d 6 (6); first wave f 7 (6), i 8 (7), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K458 `co6_stages` | 1 | 2 | SP02 SP01 | fi | `num` | The number of ways to choose in stages (multiply), also when the options shrink |
| K459 `co6_restriction` | 1 | 3 | SP02 | fid | `num` | A count with a restriction or "at least one": all minus the ones not wanted |
| K460 `co6_cases` | 1 | 4 | SP02 SP01 | fi | `num` | A count split into separate cases that are added |
| K461 `co6_factorial` | 1 | 5 | SP02 | fid | `num` | A fraction of factorials simplified, or n from an equation such as n!/(n − 2)! = 56 |
| K462 `co6_permutations` | 1 | 6 | SP02 | fid | `num` | nPk: k of n chosen in order (a podium, a code without repeats) |
| K463 `co6_blocks` | 1 | 7 | SP02 | id | `num` | Arrangements with some objects together (a block) or apart (the gaps) |
| K464 `co6_identical` | 1 | 8 | SP02 | fid | `num` | Arrangements of a word or of objects with identical ones |
| K465 `co6_which_count` | 1 | 9 | SP02 SP01 | fi | `concept` | Which count fits a situation: nᵏ, n!, nPk or a combination |
| K466 `co6_digits` | 2 | 2, 3 | SP02 | id | `num` | How many numbers made from given digits meet a condition (even, above 500, no repeats) |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `5p_combinations`: Combinations

Lines: SP02 permutations and combinations, with and without repetition.

Sections: 1 What is a combination?; 2 Calculating n choose k; 3 A member who must be in; choosing, then arranging; grid routes; 4 Solving equations with combinations; 5 Choosing from groups, and splitting into groups; 6 “At least” and “at most”; 7 Combinations with repetition; 8 Choosing the right count.

Bands (kinds, of which typed): f 5 (4), i 6 (5), d 6 (6); first wave f 5 (4), i 6 (5), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K467 `cb6_choose` | 1 | 2 | SP02 | f | `num` | C(n, k): a team, a committee or a hand where the order does not matter |
| K468 `cb6_must_in` | 1 | 3 | SP02 | fid | `num` | A choice with a member who must be in, choose then arrange, or a shortest grid route |
| K469 `cb6_equation` | 1 | 4 | SP02 | id | `num` | n from an equation such as C(n, 2) = 45 |
| K470 `cb6_groups` | 1 | 5 | SP02 | fid | `num` | Choose from two groups and multiply, or split people into groups |
| K471 `cb6_at_least` | 1 | 6 | SP02 | fid | `num` | At least or at most k of one kind: add the cases, or all minus none |
| K472 `cb6_repetition` | 1 | 7 | SP02 | id | `num` | Combinations with repetition C(n + k − 1, k): scoops, x + y + z = 10 |
| K473 `cb6_which_count` | 1 | 8 | SP02 | fi | `concept` | Which formula fits: nᵏ, nPk, C(n, k) or C(n + k − 1, k) |
| K474 `cb6_cards` | 2 | 5, 6 | SP02 | d | `num` | A card-hand or lottery count with two conditions, split into cases |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `5p_binomial_theorem`: Pascal's triangle and the binomial theorem

Lines: SP03 the identities: (n 0) = (n n) = 1, (n 1) = n, symmetry, Pascal's rule; SP04 Pascal's triangle and the expansion of (x + y)^n; a row adds up to 2^n; SP05 finite and infinite sums in sigma notation.

Sections: 1 Building Pascal’s triangle and reading combinations from it; 2 Proving formulas with factorials; 3 Proving formulas by counting; 4 The binomial theorem; 5 Sum notation; 6 The general term; 7 Using the binomial theorem.

Bands (kinds, of which typed): f 5 (4), i 5 (5), d 6 (4); first wave f 5 (4), i 5 (5), d 6 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K475 `bt6_pascal` | 1 | 1 | SP03 SP04 | fi | `num` | A number of Pascal's triangle C(n, k) from the row above (Pascal's rule) |
| K476 `bt6_factorial_proof` | 1 | 2 | SP03 | d | `mcq` | The missing step in a proof of a combination identity with factorials |
| K477 `bt6_counting_proof` | 1 | 3 | SP03 SP04 | d | `concept` | Which counting story proves an identity such as k·C(n, k) = n·C(n − 1, k − 1) |
| K478 `bt6_coefficient` | 1 | 4 | SP04 | fid | `num` | A coefficient in the expansion of (ax + b)ⁿ |
| K479 `bt6_sigma` | 1 | 5 | SP05 | fid | `num` | The value of a finite sum in Σ notation, or of a geometric sum to infinity |
| K480 `bt6_general_term` | 1 | 6 | SP04 | id | `num` | The coefficient of the term in xᵏ, or the constant term, of (ax + b/x)ⁿ |
| K481 `bt6_use` | 1 | 7 | SP04 SP05 | id | `num` | A sum of combinations from (1 + x)ⁿ: x = 1 gives 2ⁿ, x = −1 the alternating sum |
| reused `eursc:N13/n13_m_next_row` | 1 | 1 | SP03 | f | `mcq` | The next row of Pascal's triangle |
| reused `eursc:N13/n13_coeff` | 1 | 4 | SP04 | f | `num` | A coefficient of (x + 1)ⁿ |

### `5p_probability`: Probability

Lines: SP06 the complement and the addition rules; SP07 the conditional probability rule and its notation; SP08 identify independent events with the equivalent formulas; SP09 the total probability law and Bayes' theorem for two events.

Sections: 1 Probability with equally likely outcomes; 2 “Not”, “or” and “and”: the complement and the addition rule; 3 Conditional probability: the probability of A given B; 4 Testing whether two events are independent; 5 Tree diagrams and the total probability formula; 6 Bayes’ theorem: from P(D | M) to P(M | D).

Bands (kinds, of which typed): f 7 (5), i 7 (6), d 5 (5); first wave f 7 (5), i 6 (5), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K482 `pb6_equally_likely` | 1 | 1 | SP06 SP02 | fi | `num` | A probability by counting equally likely outcomes, with combinations for hands |
| K483 `pb6_addition` | 1 | 2 | SP06 | fid | `num` | P(not A) or P(A or B) from P(A), P(B) and P(A and B) |
| K484 `pb6_conditional` | 1 | 3 | SP07 | fid | `num` | P(A | B) from a two-way table, from P(A and B) and P(B), or from P(A or B) |
| K485 `pb6_independent` | 1 | 4 | SP08 | fi | `mcq` | Whether two events are independent: P(A and B) against P(A)·P(B) |
| K486 `pb6_total` | 1 | 5 | SP09 | fid | `num` | The total probability of an event from a two-stage tree (two or three branches), or a rate found back from it |
| K487 `pb6_bayes` | 1 | 6 | SP09 | id | `num` | P(first stage | second stage) with Bayes' theorem |
| K488 `pb6_independent_value` | 2 | 4 | SP08 | id | `num` | The P(B) that makes A and B independent |
| reused `eursc:N48/n48_product` | 1 | 4 | SP08 | f | `num` | P(A ∩ B) for independent events |
| reused `eursc:N48/n48_test` | 1 | 4 | SP08 | f | `mcq` | Whether two events are independent, from P(A), P(B) and P(A ∩ B) |

### `5p_random_variables`: Discrete random variables

Lines: SP10 a finite discrete random variable and its probabilities; SP11 the probability function P(X = x_i); SP12 probabilities add up to 1; F(x) = P(X <= x); SP13 the expected value and what it means; SP14 variance and standard deviation; Var(X) = E(X^2) - E(X)^2; the uniform case; linear combinations.

Sections: 1 What is a random variable?; 2 The probability distribution of a random variable; 3 Two dice, and unknown probabilities; 4 The cumulative distribution function F(x) = P(X ≤ x); 5 From F back to the probabilities; 6 The expected value E(X); 7 Fair games: the expected gain; 8 Variance and standard deviation: how spread out X is.

Bands (kinds, of which typed): f 5 (5), i 7 (7), d 8 (8); first wave f 5 (5), i 7 (7), d 6 (6).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K489 `rv6_missing` | 1 | 2 | SP10 SP11 SP12 | fi | `num` | A missing probability in a distribution table: they add up to 1 |
| K490 `rv6_two_dice` | 1 | 3 | SP11 SP12 | fid | `num` | P(X = x) for the sum, the difference or the larger of two dice, or k in P(X = x) = k·x |
| K491 `rv6_cdf` | 1 | 4 | SP12 | fid | `num` | F(x) = P(X ≤ x) at a value, or P(X > x), from the table |
| K492 `rv6_from_cdf` | 1 | 5 | SP12 | id | `num` | P(X = x) from the values of F (the height of a jump), or P(X ≥ x) |
| K493 `rv6_expectation` | 1 | 6 | SP13 SP14 | fid | `num` | E(X) from the table |
| K494 `rv6_fair_game` | 1 | 7 | SP13 | fid | `num` | The fair stake, the expected gain of a game, or the prize that makes it fair |
| K495 `rv6_variance` | 1 | 8 | SP14 | id | `num` | Var(X) = E(X²) − E(X)² |
| K496 `rv6_sd` | 2 | 8 | SP14 | d | `exact` | σ(X) as an exact root |
| K497 `rv6_linear` | 2 | 8 | SP14 | d | `num` | Var(aX + b) or σ(aX + b) from Var(X) or σ(X) |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `5p_binomial`: The binomial distribution

Lines: SP15 Bernoulli trials and the binomial conditions; binomial probabilities; SP16 E(X) = np and Var(X) = np(1 - p); the Poisson approximation; SP17 recognise and model binomial situations; SP18 the binomial distribution for small samples from a large population.

Sections: 1 What is a binomial distribution?; 2 When is X binomial?; 3 The Bernoulli formula: exactly k successes; 4 “At most”, “at least”, “between”: cumulative probabilities; 5 At least one success: the smallest number of trials; 6 Expected value, variance and standard deviation; 7 The most likely value and the shape of the graph; 8 The Poisson approximation: many trials, a small p.

Bands (kinds, of which typed): f 4 (3), i 6 (5), d 5 (5); first wave f 4 (3), i 6 (5), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K498 `bn6_is_binomial` | 1 | 2 | SP17 SP15 SP18 | fi | `concept` | Whether a situation is binomial (a fixed n, two outcomes, the same p, independent trials), or which condition fails |
| K499 `bn6_exact` | 1 | 3 | SP15 | fid | `approx` | P(X = k) for B(n, p), to 3 significant figures |
| K500 `bn6_cumulative` | 1 | 4 | SP15 | fid | `gdc` | P(X ≤ k), P(X ≥ k) or P(a ≤ X ≤ b) with the calculator |
| K501 `bn6_at_least_one` | 1 | 5 | SP15 SP17 | d | `num` | The smallest n with P(at least one success) at least a given value |
| K502 `bn6_mean_var` | 1 | 6 | SP16 | fi | `num` | E(X) = np or Var(X) = np(1 − p) |
| K503 `bn6_mode` | 1 | 7 | SP16 | i | `num` | The most likely value of X ~ B(n, p) |
| K504 `bn6_poisson` | 1 | 8 | SP16 | id | `approx` | A Poisson approximation of a binomial probability, with λ = np |
| K505 `bn6_find_n_p` | 2 | 6 | SP16 | d | `num` | n or p from E(X) and Var(X) |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

## S7 5P

### `5p_complex_numbers`: Complex numbers: modulus, argument and the three forms

Lines: AL01 the geometric representation of a complex number; AL02 modulus and argument, of an inverse, a product and a quotient; AL03 the algebraic, trigonometric and exponential forms and converting between them; choosing the best form.

Sections: 1 The complex plane: a + bi as a point; 2 Modulus and argument; 3 The trigonometric form r(cos θ + i sin θ); 4 The exponential form and Euler's formula; 5 Products, quotients and the inverse; 6 Powers, and choosing the best form.

Bands (kinds, of which typed): f 6 (5), i 10 (9), d 8 (8); first wave f 4 (4), i 6 (6), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K1 `cplx_arith` | 1 | 1 | AL01 | fi | `cplx` | Add, subtract or multiply two complex numbers in algebraic form; give a + bi |
| K2 `cplx_point` | 2 | 1 | AL01 | fi | `svg` | Which marked point of the complex plane is a sum, a conjugate, −z or iz |
| K3 `cplx_modulus` | 1 | 2 | AL02 | fid | `exact` | The modulus of a + bi, a whole number or a simplified root |
| K4 `cplx_argument` | 2 | 2 | AL02 AL03 | fid | `pi` | The argument in ]−π, π] of a + bi on a special angle, the quadrant read from the signs |
| K5 `cplx_trig_to_alg` | 1 | 3 | AL03 | fid | `cplx` | r(cos θ + i sin θ) with a special θ, written as a + bi |
| K6 `cplx_alg_to_exp` | 1 | 4 | AL03 | id | `cplx` | a + bi written in exponential form r·e^{iθ}, θ in ]−π, π] |
| K7 `cplx_product_exp` | 1 | 5 | AL02 | fid | `cplx` | A product or quotient of two numbers in exponential form, in exponential form |
| K8 `cplx_quotient_alg` | 2 | 5 | AL02 | id | `cplx` | A quotient or an inverse in algebraic form, through the conjugate |
| K9 `cplx_arg_product` | 2 | 5 | AL02 | id | `pi` | The argument of a product, quotient, inverse or conjugate from the arguments of its parts, brought into ]−π, π] |
| K10 `cplx_power` | 1 | 6 | AL03 | id | `cplx` | A power (a + bi)ⁿ through the exponential form, given in algebraic form |

### `5p_complex_roots`: The nth roots of a complex number

Lines: AL04 solve z^n = a and draw the solutions.

Sections: 1 The square roots of a complex number; 2 The nth roots of unity; 3 Solving zⁿ = a; 4 Drawing the solutions: a regular polygon.

Bands (kinds, of which typed): f 6 (5), i 7 (7), d 5 (5); first wave f 3 (3), i 4 (4), d 3 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K11 `croot_square_alg` | 1 | 1 | AL04 | fid | `cplx` | A square root of a + bi in algebraic form (x² − y² = a, 2xy = b): the one with positive real part |
| K12 `croot_square_exp` | 2 | 1 | AL04 | fi | `cplx` | A square root of r·e^{iθ} in exponential form: the one with argument in ]−π/2, π/2] |
| K13 `croot_unity_which` | 2 | 2 | AL04 | f | `mcq` | Which number is an nth root of unity (slips: argument 2π/(n ± 1), modulus not 1) |
| K14 `croot_unity_kth` | 1 | 2 | AL04 | fi | `cplx` | The root e^{2ikπ/n} of unity for n = 3, 4 or 6, in algebraic form |
| K15 `croot_modulus` | 1 | 3 | AL04 | fid | `exact` | The modulus of the solutions of zⁿ = a, the nth root of |a| |
| K16 `croot_solve` | 2 | 3 | AL04 | id | `cplx` | The solution of zⁿ = a whose argument lies in a stated interval, in exponential form |
| K17 `croot_angle` | 2 | 4 | AL04 | fi | `pi` | The argument of the first solution of zⁿ = a, or the angle between two consecutive solutions |
| K18 `croot_polygon` | 1 | 4 | AL04 | id | `exact` | The regular polygon of the solutions: its radius, a side or its area |
| K19 `croot_shifted` | 2 | 4 | AL04 | d | `cplx` | (z − c)ⁿ = a: the centre of the polygon, or the solution with the largest real part |

### `5p_arithmetic_geometric_sequences`: Arithmetic and geometric sequences

Lines: AL05 definitions; first term, common difference and common ratio; AL06 limits of arithmetic and geometric sequences; AL08 applications: simple and compound interest, growth and decay.

Sections: 1 Arithmetic sequences: finding d and any term; 2 Geometric sequences: finding q and any term; 3 The limit of an arithmetic or geometric sequence; 4 Compared growth: a geometric sequence overtakes an arithmetic one; 5 Simple and compound interest: the capital after n years; 6 Growth and decay: a percentage change each period.

Bands (kinds, of which typed): f 8 (6), i 9 (7), d 7 (6); first wave f 6 (6), i 6 (5), d 5 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K20 `seq_arith_term` | 1 | 1 | AL05 | fid | `num` | A term of an arithmetic sequence from u₁ and d, or d and a term from two other terms |
| K21 `seq_arith_rank` | 2 | 1 | AL05 | id | `num` | The rank n of a given term of an arithmetic sequence |
| K22 `seq_geom_term` | 1 | 2 | AL05 | fid | `num` | A term of a geometric sequence from u₁ and q, or q from two terms (positive terms) |
| K23 `seq_type` | 2 | 1, 2 | AL05 | fi | `mcq` | Arithmetic, geometric or neither, from the first terms or from a formula |
| K24 `seq_limit` | 1 | 3 | AL06 | fid | `lim` | The limit of uₙ = a + b·qⁿ, or of an arithmetic sequence |
| K25 `seq_compared_growth` | 1 | 4 | AL06 | id | `mcq` | What (an + b)/qⁿ or qⁿ/(an + b) does as n grows (slip: the arithmetic part wins) |
| K26 `seq_interest` | 1 | 5 | AL08 AL05 | fid | `approx` | The capital after n years at r % simple or compound interest, to the cent |
| K27 `seq_threshold` | 2 | 5, 6 | AL08 AL06 | id | `num` | The first whole number of periods after which a capital doubles or an amount falls below a level |
| K28 `seq_decay` | 1 | 6 | AL08 | fi | `approx` | The amount left after n periods of a p % decrease |
| K29 `seq_simple_or_compound` | 2 | 5 | AL08 | f | `mcq` | Simple or compound interest, from a table of yearly values (a constant difference or a constant ratio) |
| reused `eursc:N20/n20_value` | 1 | 5 | AL08 | f | `approx` | The value after n years at p % a year, to the cent |

### `5p_sums_of_terms`: Sums of consecutive terms

Lines: AL07 the sum of n consecutive terms, in sigma notation; problems given a sum.

Sections: 1 Sigma notation: reading and writing a sum; 2 The sum of consecutive terms of an arithmetic sequence; 3 The sum of consecutive terms of a geometric sequence; 4 The limit of the sums of a geometric sequence; 5 Totals over several periods: arithmetic or geometric?; 6 Savings plans: deposits that earn interest.

Bands (kinds, of which typed): f 5 (3), i 8 (6), d 6 (6); first wave f 3 (3), i 6 (6), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K30 `sum_count_terms` | 1 | 1 | AL07 | fi | `num` | The number of terms of Σ from k = p to q, or of a + … + l with difference d |
| K31 `sum_sigma_read` | 2 | 1 | AL07 | fi | `mcq` | Which Σ expression is a written sum (slips: a bound off by one, the wrong general term) |
| K32 `sum_arith` | 1 | 2 | AL07 | fid | `num` | The sum of consecutive terms of an arithmetic sequence |
| K33 `sum_geom` | 1 | 3 | AL07 | fid | `num` | The sum of consecutive terms of a geometric sequence, u₁(1 − qⁿ)/(1 − q) |
| K34 `sum_limit` | 1 | 4 | AL07 AL06 | id | `num` | The limit of the sums of a geometric sequence with |q| < 1, as a fraction |
| K35 `sum_which_kind` | 2 | 5 | AL07 AL08 | fi | `mcq` | Which kind of sum gives a total over several periods (a fixed rise or a percentage rise) |
| K36 `sum_total` | 1 | 5 | AL07 AL08 | id | `approx` | The total paid over n years with a yearly rise of a fixed amount or of p % |
| K37 `sum_savings` | 1 | 6 | AL07 AL08 | id | `approx` | The value of a savings plan: a deposit at the start of each year at r % |
| K38 `sum_find_n` | 2 | 2, 3 | AL07 | d | `num` | The smallest n for which the sum of the first n terms passes a value |

### `5p_functions_review`: Review of functions

Lines: AN01 the S6 study applied to the wider set of functions; the bisection method.

Sections: 1 Finding the domain from a formula; 2 Finding the range; 3 Even, odd or neither: testing f(−x); 4 x-intercepts and the sign table; 5 The bisection method: closing in on a solution of f(x) = 0.

Bands (kinds, of which typed): f 6 (5), i 6 (5), d 6 (5); first wave f 5 (4), i 5 (4), d 5 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K39 `fr_domain` | 1 | 1 | AN01 | fid | `intv` | The domain of a function with a root, a fraction or ln |
| K40 `fr_range` | 1 | 2 | AN01 | fid | `intv` | The range of λ sin(ax) + c, λ cos x + c, a quadratic, or eˣ + c |
| K41 `fr_parity` | 1 | 3 | AN01 | fid | `mcq` | Even, odd or neither, from f(−x) (slip: one sign change missed) |
| K42 `fr_sign_solve` | 1 | 4 | AN01 | fid | `intv` | Solve a product or quotient inequality with a sign table |
| K43 `fr_zeros` | 2 | 4 | AN01 | fi | `list` | The x-intercepts of a factorised function, or of one with eˣ or ln |
| K44 `fr_bisection_step` | 1 | 5 | AN01 | fid | `intv` | The next interval of the bisection method, from the signs of f(a), f(b) and f(m) |
| K45 `fr_bisection_count` | 2 | 5 | AN01 | d | `num` | How many steps of the bisection method give a solution to a stated accuracy |

### `5p_composite_inverse`: Composite and inverse functions

Lines: AN01 the S6 study applied to the wider set of functions; the bisection method.

Sections: 1 Composite functions: the order matters; 2 The domain of a composite function; 3 Writing a function as a composite; the chain rule; 4 Inverse functions: when they exist, and their graph; 5 Finding the formula of an inverse function; 6 Restricting the domain, and where f and its inverse meet; 7 Choosing the method.

Bands (kinds, of which typed): f 6 (5), i 8 (6), d 5 (5); first wave f 4 (4), i 6 (5), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K46 `ci_value` | 2 | 1 | AN01 | fi | `num` | (f∘g)(a) or (g∘f)(a) for two given functions (slip: the order reversed) |
| K47 `ci_formula` | 1 | 1 | AN01 | fid | `expr` | (f∘g)(x) as an expression |
| K48 `ci_domain` | 1 | 2 | AN01 | id | `intv` | The domain of a composite such as ln(a − x²), √(ln x) or 1/(eˣ − k) |
| K49 `ci_chain` | 1 | 3 | AN01 | fid | `expr` | The derivative of a composite by the chain rule: ln u, e^u, √u, uⁿ |
| K50 `ci_inverse_point` | 1 | 4 | AN01 | f | `pt` | The point of the graph of f⁻¹ from a point of the graph of f |
| K51 `ci_inverse_exists` | 2 | 4 | AN01 | fi | `mcq` | Which function has an inverse on a given interval (strictly monotonic there) |
| K52 `ci_inverse_formula` | 1 | 5 | AN01 | fid | `expr` | The formula of f⁻¹ for a linear, exponential, logarithmic or (ax + b)/(cx + d) function |
| K53 `ci_meet` | 1 | 6 | AN01 | id | `num` | Where an increasing f and f⁻¹ meet: solve f(x) = x on the restricted domain |
| K54 `ci_method` | 1 | 7 | AN01 | i | `mcq` | Which key idea starts a question on a composite or an inverse, from the form of the question |

### `5p_trig_functions`: Trigonometric functions

Lines: AN01 the S6 study applied to the wider set of functions; the bisection method.

Sections: 1 Exact values of sin, cos and tan in radians; 2 Sine and cosine graphs: y = λ sin(ax + b) + c; 3 The tangent function: y = tan x; 4 Solving trigonometric equations in an interval; 5 Derivatives of sin, cos and tan; 6 A trigonometric limit: sin x / x tends to 1 as x tends to 0.

Bands (kinds, of which typed): f 9 (7), i 9 (8), d 7 (6); first wave f 7 (6), i 7 (7), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K55 `tr_exact` | 1 | 1 | AN01 | fid | `exact` | The exact value of sin, cos or tan at a multiple of π/6 or π/4, in any quadrant |
| K56 `tr_period` | 1 | 2 | AN01 | fid | `pi` | The period of λ sin(ax + b) + c or λ cos(ax + b) + c |
| K57 `tr_graph_match` | 2 | 2 | AN01 | fid | `svg` | Which formula λ sin(ax) + c matches a drawn graph (slips: amplitude, period or midline misread) |
| K58 `tr_tan_asymptote` | 1 | 3 | AN01 | fi | `pi` | The vertical asymptote of y = tan x that lies in a given interval |
| K59 `tr_equation_count` | 1 | 4 | AN01 | fid | `num` | The number of solutions of sin(ax) = k or cos(ax) = k in [0, 2π] |
| K60 `tr_equation_solve` | 2 | 4 | AN01 | fid | `list` | The solutions of sin x = k, cos x = k or tan x = k (special values) in [0, 2π], as multiples of π |
| K61 `tr_derivative` | 1 | 5 | AN01 | fid | `expr` | The derivative of λ sin(ax + b), λ cos(ax + b) or λ tan(ax + b) |
| K62 `tr_limit` | 1 | 6 | AN01 AN02 | id | `num` | The limit as x tends to 0 of sin(ax)/(bx) or tan(ax)/(bx), as a fraction |
| reused `eursc:N35/n35_m_exact` | 1 | 1 | AN01 | f | `mcq` | The exact value of sin, cos or tan of a special angle in radians (wording: radians only) |
| reused `eursc:N27/n27_max` | 1 | 2 | AN01 | f | `num` | The greatest value of a·sin(bx) + d |
| reused `eursc:N27/n27_min` | 1 | 2 | AN01 | i | `num` | The least value of a·sin(bx) + d |

### `5p_exp_log_functions`: Exponential and logarithmic functions

Lines: AN01 the S6 study applied to the wider set of functions; the bisection method.

Sections: 1 The exponential function y = eˣ and the laws of powers; 2 The natural logarithm ln x and the log laws; 3 Equations with e, and the substitution X = eˣ; 4 With ln: the domain first, then equations and inequalities; 5 Derivatives with e and ln; 6 Functions like eˣ + e⁻ˣ: symmetry, minimum and equations; 7 Which method? Choosing how to start.

Bands (kinds, of which typed): f 6 (5), i 8 (8), d 8 (7); first wave f 6 (5), i 6 (6), d 6 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K63 `el_simplify` | 1 | 1 | AN01 | fi | `expr` | A product or quotient of powers of e, as one power e^{ax + b} |
| K64 `el_ln_single` | 1 | 2 | AN01 | fid | `exact` | A sum of logarithms as one logarithm, or its exact value |
| K65 `el_exp_equation` | 1 | 3 | AN01 | fid | `exact` | Solve a·e^{bx + c} = d exactly |
| K66 `el_quadratic_in_ex` | 2 | 3 | AN01 | id | `list` | Solve e^{2x} + b·eˣ + c = 0 with X = eˣ, a negative X rejected |
| K67 `el_ln_equation` | 2 | 4 | AN01 | id | `exact` | Solve ln(ax + b) = k, or ln(x + a) + ln(x + b) = ln c after the domain (an outsider rejected) |
| K68 `el_inequality` | 1 | 4 | AN01 | fid | `intv` | Solve ln(ax + b) > k or e^{ax + b} < k, the domain first |
| K69 `el_derivative` | 1 | 5 | AN01 | fid | `expr` | The derivative of (ax + b)eˣ, x²e^{ax}, ln(ax + b), x ln x or ln x / x |
| K70 `el_cosh_like` | 1 | 6 | AN01 | id | `num` | The least value of a(e^{kx} + e^{−kx}), or the solutions of a(eˣ + e^{−x}) = c |
| K71 `el_method` | 1 | 7 | AN01 | d | `mcq` | The first step for an equation with e or ln (the domain, X = eˣ, ln of both sides), from its form |
| reused `eursc:N24/n24_m_rule` | 1 | 2 | AN01 | f | `mcq` | Which expression equals log x + log y |

### `5p_limits_growth`: Limits: indeterminate forms and compared growth

Lines: AN02 the forms infinity/infinity, 0/0 and 0 times infinity, and how to resolve them.

Sections: 1 Known results and indeterminate forms; 2 Limits at +∞ and −∞: take out the highest power of x; 3 Limits that give 0/0 at a number; 4 Compared growth: eˣ, powers of x and ln x; 5 Which method? Choosing how to find a limit.

Bands (kinds, of which typed): f 4 (3), i 6 (4), d 4 (4); first wave f 3 (3), i 4 (4), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K72 `lim_known` | 1 | 1 | AN02 | fi | `lim` | A limit with no indeterminate form, such as (x + 2)/x as x tends to 0⁺ |
| K73 `lim_indeterminate` | 2 | 1 | AN02 | fi | `mcq` | Which limit is an indeterminate form (∞/∞, 0/0, 0 × ∞), worked out from its parts |
| K74 `lim_infinity` | 1 | 2 | AN02 | fid | `lim` | The limit at +∞ or −∞ of a rational function, from the highest powers |
| K75 `lim_zero_over_zero` | 1 | 3 | AN02 | fid | `num` | A 0/0 limit at a number, by factorising |
| K76 `lim_growth` | 1 | 4 | AN02 | id | `lim` | A limit by compared growth: xⁿe^{−x}, eˣ/xⁿ, ln x / x, x ln x at 0⁺ |
| K77 `lim_conjugate` | 1 | 5 | AN02 | d | `num` | √(x² + ax) − x at +∞, by the conjugate |
| K78 `lim_method` | 2 | 5 | AN02 | i | `mcq` | Which method finds a given limit (highest powers, factorise, compared growth, conjugate) |

### `5p_asymptotes`: Asymptotes: vertical, horizontal and oblique

Lines: AN03 the equation of an oblique asymptote.

Sections: 1 Vertical asymptotes; 2 Horizontal asymptotes and the position of the curve; 3 Oblique asymptotes of a fraction: divide; 4 Oblique asymptotes of other functions: find a, then b; 5 Finding all the asymptotes of a graph.

Bands (kinds, of which typed): f 5 (4), i 6 (4), d 5 (3); first wave f 3 (3), i 5 (4), d 4 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K79 `as_vertical_x` | 2 | 1 | AN03 | f | `num` | The vertical asymptote x = c of a rational function, a common factor cancelled first |
| K80 `as_vertical_limit` | 1 | 1 | AN03 | fi | `lim` | The one-sided limit of (ax + b)/(x − c) at c, from the left or the right |
| K81 `as_hole_or_asymptote` | 2 | 1 | AN03 | f | `mcq` | A hole or a vertical asymptote where the denominator is zero |
| K82 `as_horizontal` | 1 | 2 | AN03 | fid | `num` | The horizontal asymptote of (ax + b)/(cx + d), or of a quotient of quadratics |
| K83 `as_position` | 2 | 2 | AN03 | id | `mcq` | Whether the curve lies above or below its asymptote for large x (the sign of f(x) − ℓ) |
| K84 `as_oblique_division` | 1 | 3 | AN03 | fid | `expr` | The oblique asymptote y = mx + p of (ax² + bx + c)/(x + d), by division |
| K85 `as_oblique_limits` | 1 | 4 | AN03 AN02 | id | `expr` | The oblique asymptote of ax + b + c·e^{−x} or (ax² + b)/x, from m = lim f(x)/x and p = lim (f(x) − mx) |
| K86 `as_all` | 1 | 5 | AN03 | id | `mcq` | All the asymptotes of a rational function (slips: a hole kept, the oblique one missed) |

### `5p_function_study`: Derivatives and the complete study of a function

Lines: AN01 the S6 study applied to the wider set of functions; the bisection method.

Sections: 1 Finding derivatives and the equation of a tangent; 2 Where f increases and decreases: the table of variations; 3 Local maximum and minimum, and the largest and smallest value; 4 Where f is convex or concave, and points of inflexion; 5 Studying a function: limits, variations and extreme values; 6 Finishing the study: zeros, sign and points of inflexion; 7 Using the study: how many solutions does f(x) = k have?.

Bands (kinds, of which typed): f 6 (6), i 9 (9), d 9 (9); first wave f 5 (5), i 7 (7), d 7 (7).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K87 `fs_derivative` | 1 | 1 | AN01 | fid | `expr` | The derivative of a product or a quotient (a polynomial with eˣ, ln x or a fraction) |
| K88 `fs_tangent` | 2 | 1 | AN01 | fid | `expr` | The tangent y = mx + p at a point (a polynomial, e^{ax} or ln x) |
| K89 `fs_increasing` | 1 | 2 | AN01 | fid | `intv` | Where f increases, from the sign of f′ |
| K90 `fs_local_extremum` | 1 | 3 | AN01 | fid | `num` | The local maximum or minimum value of a cubic or of x·e^{ax} |
| K91 `fs_global_interval` | 2 | 3, 5 | AN01 | id | `exact` | The greatest or least value on a closed interval (the ends and the stationary points) |
| K92 `fs_inflexion` | 1 | 4 | AN01 | fid | `num` | The x-coordinate of the point of inflexion of a cubic, from f″ |
| K93 `fs_sign` | 1 | 6 | AN01 | id | `intv` | Where (a − x)eˣ or (x − a) ln x is positive |
| K94 `fs_solutions_count` | 1 | 7 | AN01 | fid | `num` | The number of solutions of f(x) = k from the table of variations |
| K95 `fs_range` | 1 | 5 | AN01 | id | `intv` | The range of f on its domain, from its limits at the ends and its extreme value |

### `5p_optimisation`: Optimisation

Lines: AN01 the S6 study applied to the wider set of functions; the bisection method.

Sections: 1 The largest and smallest value: global maximum and minimum; 2 Word problems: building the function to optimise; 3 Word problems: finding the best value and answering; 4 The largest or smallest area of a shape against a curve; 5 Shortest distance from a point to a curve; 6 An area that depends on a: the largest or smallest value.

Bands (kinds, of which typed): f 3 (3), i 6 (6), d 7 (7); first wave f 3 (3), i 5 (5), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K96 `op_global` | 1 | 1 | AN01 | fid | `num` | The global maximum or minimum of a cubic on a closed interval |
| K97 `op_build` | 1 | 2 | AN01 | fi | `expr` | The quantity to optimise in terms of x (a perimeter for a fixed area, a box's volume) |
| K98 `op_ax_b_over_x` | 1 | 3 | AN01 | fid | `num` | The least value of ax + b/x for x > 0 |
| K99 `op_box` | 2 | 3 | AN01 | id | `num` | The largest volume of an open box cut from a square sheet |
| K100 `op_rectangle_under` | 1 | 4 | AN01 | id | `exact` | The largest rectangle under y = a − x², symmetric about the y-axis |
| K101 `op_tangent_triangle` | 2 | 4 | AN01 | d | `num` | The area of the triangle cut off by a tangent to a parabola and the two axes |
| K102 `op_closest` | 1 | 5 | AN01 | id | `num` | The point of a line or of y = √x closest to a given point (the squared distance minimised) |
| K103 `op_area_a` | 1 | 6 | AN01 AN05 | d | `num` | The value of a that makes the area under a parabola from a to a + h smallest |

### `5p_primitives`: Primitives

Lines: AN04 primitives; the indefinite integral as the set of all primitives.

Sections: 1 What is a primitive?; 2 The family of primitives F + C; 3 The table of primitives; 4 Reverse chain rule: spotting u′ times a function of u; 5 Rewriting before you integrate: linear over linear, and sums of exponentials; 6 Velocity and position from acceleration.

Bands (kinds, of which typed): f 4 (3), i 7 (6), d 6 (6); first wave f 4 (3), i 5 (4), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K104 `pr_polynomial` | 1 | 2 | AN04 | fid | `expr` | The primitive of a polynomial with F(a) = b |
| K105 `pr_check` | 1 | 1 | AN04 | fi | `mcq` | Which function is a primitive of f (slips: differentiated instead, the chain-rule factor missing) |
| K106 `pr_table` | 1 | 3 | AN04 | fid | `expr` | The primitive of e^{ax + b}, sin(ax + b), cos(ax + b), 1/(ax + b) or (ax + b)ⁿ with F(0) = 0 |
| K107 `pr_reverse_chain` | 1 | 4 | AN04 | id | `expr` | The primitive of u′uⁿ, u′/u or u′e^u (a factor to adjust) with F(0) = 0 |
| K108 `pr_reverse_chain_value` | 2 | 4 | AN04 | i | `num` | F(1) for the primitive of x(x² + 1)ⁿ with F(0) = 0 |
| K109 `pr_linear_over_linear` | 1 | 5 | AN04 | d | `expr` | The primitive of (ax + b)/(x + c), written as a + k/(x + c) first |
| K110 `pr_motion` | 1 | 6 | AN04 | fid | `num` | v(t) or s(t) at a time, from a(t) and the starting values |
| K111 `pr_find_k` | 2 | 3 | AN04 | id | `num` | The value of k that makes F a primitive of f, such as (x + k)eˣ for (x + 3)eˣ |

### `5p_definite_integral`: The definite integral and areas

Lines: AN05 F(b) - F(a), and the area under a non-negative function; AN08 plane areas, volumes of revolution about the x-axis, and numerical integration.

Sections: 1 What does a definite integral measure?; 2 Calculating a definite integral: F(b) − F(a); 3 Combining integrals: linearity, joining the ends, swapping the ends; 4 Comparing integrals: showing that an integral lies between two numbers; 5 Area between a graph and the x-axis when f changes sign; 6 Area between two graphs.

Bands (kinds, of which typed): f 4 (4), i 7 (6), d 7 (6); first wave f 3 (3), i 5 (4), d 5 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K112 `di_polynomial` | 1 | 2 | AN05 | fid | `num` | The integral from a to b of a polynomial |
| K113 `di_exact` | 2 | 2 | AN05 | id | `exact` | The integral of e^{ax}, 1/(ax + b), sin, cos or u′/u, as an exact value |
| K114 `di_combine` | 1 | 3 | AN06 | fid | `num` | An integral from given ones, by linearity, joining the ends and swapping them |
| K115 `di_odd` | 2 | 3, 5 | AN06 AN08 | fi | `num` | The integral from −a to a of an odd function, or the area between its graph and the x-axis |
| K116 `di_bounds` | 1 | 4 | AN06 | id | `mcq` | The two numbers an integral lies between, from bounds of f (slip: the width b − a left out) |
| K117 `di_area_sign` | 1 | 5 | AN05 AN08 | fid | `num` | The area between a graph and the x-axis when f changes sign, split at the zero |
| K118 `di_area_between` | 1 | 6 | AN08 | id | `num` | The area between a parabola and a line, or two parabolas, the meeting points first |
| K119 `di_unknown_end` | 2 | 2 | AN05 | d | `num` | The end b > 0 for which the integral from 0 to b of f equals k |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `5p_integration_techniques`: Substitution and integration by parts

Lines: AN06 order, additivity, reversal and linearity; integration by parts and by a given substitution.

Sections: 1 Integration by substitution; 2 Substitution for x times a root: u = ax + b; 3 Integration by parts; 4 Integrals with ln x: integration by parts with u = ln x; 5 Linear over linear: a linear expression divided by a linear expression; 6 Which method? Choosing how to start.

Bands (kinds, of which typed): f 3 (2), i 5 (5), d 7 (6); first wave f 3 (2), i 5 (5), d 6 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K120 `it_substitution` | 1 | 1 | AN06 | fid | `exact` | An integral of u′·g(u) with the substitution given (u = ln x, u = x² + 1, u = sin x) |
| K121 `it_sub_root` | 1 | 2 | AN06 | id | `num` | The integral of x/√(x + a) or x√(x + a) with u = x + a |
| K122 `it_parts` | 1 | 3 | AN06 | fid | `exact` | The integral of (ax + b)e^{cx}, x sin x or x cos x, by parts |
| K123 `it_parts_twice` | 2 | 3 | AN06 | d | `exact` | The integral of x²eˣ, by parts twice |
| K124 `it_parts_ln` | 1 | 4 | AN06 | id | `exact` | The integral of xⁿ ln x or ln x, by parts with u = ln x |
| K125 `it_linear_over_linear` | 1 | 5 | AN06 | id | `exact` | The integral of (ax + b)/(x + c), written as a + k/(x + c) first |
| K126 `it_method` | 1 | 6 | AN06 | fd | `mcq` | Which method starts a given integral (a substitution, by parts, rewrite first), from its form |

### `5p_improper_volumes`: Improper integrals and volumes

Lines: AN07 improper integrals, simple cases; AN08 plane areas, volumes of revolution about the x-axis, and numerical integration.

Sections: 1 Improper integrals: an end at infinity or at an asymptote; 2 Volume of a solid of revolution; 3 Numerical integration: the rectangle and trapezium rules.

Bands (kinds, of which typed): f 5 (4), i 6 (5), d 6 (5); first wave f 3 (3), i 3 (3), d 3 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K127 `iv_infinite_end` | 1 | 1 | AN07 | fid | `exact` | The integral from a to +∞ of x^{−p} (p > 1) or of e^{−kx} |
| K128 `iv_converges` | 2 | 1 | AN07 | f | `mcq` | Converges or diverges, for xᵖ at +∞ or at 0 (slip: the rule of the other end) |
| K129 `iv_asymptote_end` | 2 | 1 | AN07 | id | `num` | The integral from 0 to a of x^{−1/2} or x^{−2/3}, with an asymptote at 0 |
| K130 `iv_volume` | 1 | 2 | AN08 | fid | `pi` | The volume of revolution of a line, √(ax + b) or a parabola about the x-axis |
| K131 `iv_solid` | 2 | 2 | AN08 | id | `pi` | The volume of a cone, a sphere or a slice of a sphere, by integration |
| K132 `iv_trapezium` | 1 | 3 | AN08 | fid | `approx` | The trapezium rule with n strips, for a function or a table |
| K133 `iv_rectangles` | 2 | 3 | AN08 | f | `approx` | The rectangle rule with n strips, at the left or the right ends |
| K134 `iv_over_under` | 2 | 3 | AN08 | id | `mcq` | Whether a rectangle or trapezium estimate is too big or too small (f increasing or decreasing, convex or concave) |

### `5p_lines_3d`: Points, vectors and lines in space

Lines: GE01 a coordinate system in space; points and unit vectors; GE02 a line from a point and a vector, or two points: vector, parametric and Cartesian equations; GE03 parallel vectors, the scalar product and perpendicular vectors in space.

Sections: 1 What are coordinates in space?; 2 Vectors in space: unit vectors, lengths and midpoints; 3 A line in space: vector and parametric equations; 4 Cartesian equations of a line in space; 5 Parallel vectors and parallel lines; 6 The scalar product in space: perpendicular vectors.

Bands (kinds, of which typed): f 7 (6), i 8 (6), d 6 (3); first wave f 4 (4), i 5 (5), d 3 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K135 `l3_distance` | 1 | 2 | GE01 | fi | `exact` | The distance between two points in space |
| K136 `l3_unit` | 2 | 2 | GE01 | fi | `vec` | The unit vector in the direction of a vector whose length is a whole number |
| K137 `l3_on_line` | 2 | 3 | GE02 | fid | `mcq` | Which point lies on a line given parametrically (slip: only one coordinate fits) |
| K138 `l3_param_point` | 1 | 3 | GE02 | fi | `pt` | The point of a line at a given parameter, or where it meets a coordinate plane |
| K139 `l3_two_points` | 2 | 3 | GE02 | f | `dir` | A direction vector of the line through two points |
| K140 `l3_cartesian` | 1 | 4 | GE02 | id | `dir` | A direction vector from Cartesian equations (x − a)/p = (y − b)/q = (z − c)/r |
| K141 `l3_parallel_k` | 1 | 5 | GE03 | fid | `num` | The value of k that makes two vectors parallel |
| K142 `l3_collinear` | 2 | 5 | GE03 | id | `mcq` | Three points on one line or not; two lines parallel or the same line |
| K143 `l3_perpendicular` | 1 | 6 | GE03 | fid | `num` | The value of c that makes two vectors perpendicular (scalar product 0) |
| K144 `l3_right_angle` | 2 | 6 | GE03 | d | `mcq` | At which vertex a triangle has its right angle, from scalar products |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `5p_vector_product`: The vector product and the triple product

Lines: GE04 the vector product, and the areas of triangles and parallelograms; GE05 the scalar triple product: volumes of a parallelepiped and a tetrahedron; coplanar points.

Sections: 1 What is the vector product?; 2 The vector product u × v; 3 Testing for parallel vectors, and a vector perpendicular to two vectors; 4 Areas of parallelograms and triangles; 5 The scalar triple product and volumes; 6 Coplanar vectors and points.

Bands (kinds, of which typed): f 4 (3), i 6 (5), d 6 (6); first wave f 3 (3), i 4 (4), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K145 `vp_compute` | 1 | 2 | GE04 | fid | `vec` | The vector product u × v |
| K146 `vp_meaning` | 2 | 3 | GE04 | fi | `mcq` | What u × v tells (zero: parallel; perpendicular to both; length |u||v| sin θ), from given vectors |
| K147 `vp_perp_unit` | 1 | 3 | GE04 | id | `vec` | The unit vector perpendicular to two vectors with a positive first component |
| K148 `vp_area` | 1 | 4 | GE04 | fid | `exact` | The area of a triangle or a parallelogram from its vertices |
| K149 `vp_height` | 2 | 4 | GE04 | d | `exact` | The height of a parallelogram from its area and a side |
| K150 `vp_triple` | 1 | 5 | GE05 | f | `num` | The scalar triple product (u × v)·w |
| K151 `vp_volume` | 2 | 5 | GE05 | id | `num` | The volume of a parallelepiped or a tetrahedron from four points |
| K152 `vp_coplanar` | 1 | 6 | GE05 | id | `num` | The value of d that puts four points in one plane |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `5p_planes_intersections`: Planes, intersections and projections in space

Lines: GE06 a plane from two lines, a point and two vectors, or three points; its equations; a line as two planes meeting; GE07 two lines, a line and a plane, two planes; GE08 the orthogonal projection of a point on a plane.

Sections: 1 What is a plane in space?; 2 A plane: vector and parametric equations; 3 The Cartesian equation ax + by + cz = d; 4 A line as two planes meeting; 5 Two lines in space: intersecting, parallel or skew; 6 A line and a plane; two planes; 7 The orthogonal projection of a point on a plane.

Bands (kinds, of which typed): f 6 (4), i 8 (6), d 7 (6); first wave f 4 (3), i 6 (5), d 4 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K153 `pl_param_point` | 1 | 2 | GE06 | fi | `pt` | The point of a plane r = OA + s·u + t·v for given s and t |
| K154 `pl_cartesian_d` | 1 | 3 | GE06 | fi | `num` | d in ax + by + cz = d for the plane through a point with a given normal |
| K155 `pl_normal` | 2 | 3 | GE06 | f | `dir` | A normal vector read from a Cartesian equation |
| K156 `pl_three_points` | 2 | 3 | GE06 | id | `plane` | A Cartesian equation of the plane through three points (n = AB × AC) |
| K157 `pl_two_planes_line` | 1 | 4 | GE06 | id | `dir` | A direction vector of the line where two planes meet (n₁ × n₂) |
| K158 `pl_two_lines` | 1 | 5 | GE07 | fid | `mcq` | Two lines: they meet, are parallel, are the same line, or are skew |
| K159 `pl_lines_meet` | 2 | 5 | GE07 | d | `pt` | The meeting point of two lines that meet |
| K160 `pl_line_plane_point` | 1 | 6 | GE07 | fid | `pt` | Where a line meets a plane |
| K161 `pl_line_plane_relation` | 2 | 6 | GE07 | fi | `mcq` | A line and a plane, or two planes: they meet, are parallel, or one lies in the other |
| K162 `pl_projection` | 1 | 7 | GE08 | id | `pt` | The orthogonal projection of a point on a plane |
| K163 `pl_reflection` | 2 | 7 | GE08 | d | `pt` | The reflection of a point in a plane |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `5p_distances_angles_3d`: Distances and angles in space

Lines: GE09 point to line, point to plane, two planes, two parallel lines; GE10 between two vectors, two lines, two planes, a line and a plane; parallelism with vectors.

Sections: 1 The distance from a point to a plane; 2 The distance between two parallel planes; 3 The distance from a point to a line; 4 The angle between two vectors, and between two lines; 5 The angle between two planes; 6 The angle between a line and a plane.

Bands (kinds, of which typed): f 4 (3), i 7 (6), d 8 (8); first wave f 3 (3), i 6 (6), d 6 (6).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K164 `da_point_plane` | 1 | 1 | GE09 | fid | `num` | The distance from a point to a plane |
| K165 `da_parallel_planes` | 1 | 2 | GE09 | fid | `num` | The distance between two parallel planes (one equation a multiple of the other first) |
| K166 `da_point_line` | 1 | 3 | GE09 | id | `exact` | The distance from a point to a line |
| K167 `da_parallel_lines` | 2 | 3 | GE09 | d | `exact` | The distance between two parallel lines |
| K168 `da_angle_lines` | 1 | 4 | GE10 | fid | `approx` | The angle between two vectors or two lines, in degrees |
| K169 `da_angle_planes` | 1 | 5 | GE10 | id | `approx` | The angle between two planes, from their normals |
| K170 `da_angle_line_plane` | 1 | 6 | GE10 | id | `approx` | The angle between a line and a plane (90° minus the angle with the normal) |
| K171 `da_parallel_perp` | 2 | 4, 5, 6 | GE10 | fi | `mcq` | Parallel, perpendicular or neither: two lines, two planes, or a line and a plane |
| K172 `da_points_at_distance` | 2 | 1 | GE09 | d | `list` | The points of a line at a given distance from a plane (two values of the parameter) |

### `5p_bivariate_statistics`: Bivariate statistics: correlation and regression

Lines: SP01 scatter diagram and mean point; SP02 interpret a scatter diagram; a line of best fit by eye; SP03 the least squares line of y on x and Pearson's r; SP04 the coefficient of determination; SP05 correlation and regression on real data: interpolation, extrapolation, forecasts.

Sections: 1 What are bivariate data?; 2 The scatter diagram and the mean point; 3 Reading a scatter diagram; a line by eye; 4 The least squares line of y on x; 5 Pearson’s r and the coefficient of determination; 6 Other models; 7 Using the model: interpolation and extrapolation.

Bands (kinds, of which typed): f 9 (4), i 8 (6), d 5 (5); first wave f 7 (4), i 5 (5), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K173 `bv_mean_point` | 1 | 2 | SP01 | fid | `pt` | The mean point G of up to eight points |
| K174 `bv_line_by_eye` | 1 | 3 | SP02 | f | `svg` | Which line drawn on a scatter diagram is a good line of best fit (through G, the points either side) |
| K175 `bv_least_squares` | 1 | 4 | SP03 | fid | `expr` | The least squares line of y on x from x̄, ȳ, s_xy and s_x² |
| K176 `bv_gdc_line` | 2 | 4 | SP03 | id | `gdc` | The slope, the intercept or r of the least squares line of a small table |
| K177 `bv_r_squared` | 1 | 5 | SP04 | fid | `num` | The coefficient of determination from r, the share of the variation the line explains |
| K178 `bv_describe_r` | 2 | 5 | SP03 SP02 | fi | `mcq` | The strength and direction of a correlation from r |
| K179 `bv_exp_model` | 1 | 6 | SP03 | id | `approx` | C in y = C·e^{mx} from the line ln y = mx + p (C = e^p, not p) |
| K180 `bv_predict` | 1 | 7 | SP05 | fi | `num` | A prediction from the least squares line |
| K181 `bv_inter_extra` | 2 | 7 | SP05 | fi | `mcq` | Interpolation or extrapolation, and how far to trust it |
| reused `gcse:maths_num_stats_prob_rat/_gra_scatter_positive` | 1 | 3 | SP02 | f | `svg` | The correlation a drawn scatter graph shows (wording: "scatter diagram" for "scatter graph") |
| reused `gcse:maths_num_stats_prob_rat/_gra_scatter_negative` | 1 | 3 | SP02 | f | `svg` | The correlation a drawn scatter graph shows (wording: "scatter diagram" for "scatter graph") |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `5p_continuous_distributions`: Continuous random variables

Lines: SP06 continuous random variables: probabilities as areas; compared with discrete ones; SP07 the properties of a density; probabilities by integration; SP08 F(x) as the integral of the density up to x; SP09 E(X), Var(X) and sigma by integration; Var(X) = E(X^2) - E(X)^2.

Sections: 1 What is a continuous random variable?; 2 Probabilities as areas under a curve; 3 The probability density function; 4 Probabilities by integration; 5 The cumulative distribution function; 6 The expected value; 7 Variance and standard deviation.

Bands (kinds, of which typed): f 6 (5), i 7 (7), d 7 (7); first wave f 6 (5), i 6 (6), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K182 `cd_which_continuous` | 1 | 1 | SP06 | f | `concept` | Which random variable is continuous (a measured quantity) and which discrete (a count) |
| K183 `cd_find_k` | 1 | 3 | SP07 | fid | `num` | The constant k that makes kx, kx², k(a − x) or a constant on [0, a] a density |
| K184 `cd_probability` | 1 | 4 | SP07 | fid | `num` | P(a ≤ X ≤ b) by integrating the density |
| K185 `cd_cdf` | 1 | 5 | SP08 | fid | `num` | A probability from F: P(a ≤ X ≤ b) = F(b) − F(a) |
| K186 `cd_density_from_cdf` | 2 | 5 | SP08 | id | `expr` | The density f = F′ from F, or F from f |
| K187 `cd_median` | 2 | 5 | SP08 | d | `exact` | The median m, from F(m) = 1/2 |
| K188 `cd_expectation` | 1 | 6 | SP09 | fid | `num` | E(X) by integration |
| K189 `cd_variance` | 1 | 7 | SP09 | id | `num` | Var(X) = E(X²) − E(X)², from the density or from E(X) and E(X²) |
| K190 `cd_uniform` | 1 | 2, 4, 6 | SP07 SP09 | fi | `num` | The uniform distribution on [a, b]: a probability, the mean or the variance |

### `5p_normal_distribution`: The normal and exponential distributions

Lines: SP10 the normal model; the normal approximation of the binomial with continuity correction; the exponential distribution, E = 1/lambda, Var = 1/lambda^2; SP11 standardise a normal variable; find the mean or standard deviation; SP12 fit a normal curve to data with technology and estimate probabilities.

Sections: 1 What is the normal distribution?; 2 Normal probabilities with the GDC; 3 Standardisation; 4 Finding the mean or the standard deviation; 5 The normal approximation of the binomial; 6 The exponential distribution; 7 Fitting a normal model to data.

Bands (kinds, of which typed): f 6 (5), i 8 (7), d 8 (7); first wave f 5 (5), i 6 (6), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K191 `nd_gdc_probability` | 1 | 2 | SP10 | fid | `gdc` | P(X ≤ b), P(X ≥ a) or P(a ≤ X ≤ b) for N(μ, σ²) |
| K192 `nd_inverse` | 2 | 2, 4 | SP10 SP11 | id | `gdc` | The value a with P(X ≤ a) = p (inverse normal) |
| K193 `nd_standardise` | 1 | 3 | SP11 | fid | `num` | z = (x − μ)/σ for a value |
| K194 `nd_find_mean_sd` | 1 | 4 | SP11 | id | `num` | μ or σ from a probability and a given value of Φ |
| K195 `nd_find_both` | 2 | 4 | SP11 | d | `approx` | σ (then μ) from two probabilities |
| K196 `nd_approx_params` | 1 | 5 | SP10 | fi | `exact` | The normal approximation of B(n, p): μ = np and σ = √(np(1 − p)) |
| K197 `nd_continuity` | 2 | 5 | SP10 | id | `mcq` | Which normal probability, with the continuity correction, approximates P(X ≤ k), P(X < k) or P(X = k) |
| K198 `nd_exponential` | 1 | 6 | SP10 | fid | `exact` | The exponential distribution with mean 1/λ: P(X > a) = e^{−λa}, P(X ≤ a), or the median ln 2/λ |
| K199 `nd_fit_data` | 1 | 7 | SP12 | id | `gdc` | A normal estimate of a probability from a small data set's mean and standard deviation |
| K200 `nd_histogram` | 2 | 7 | SP12 | f | `svg` | Which drawn histogram a normal curve fits (symmetric, one peak) |
| reused `eursc:N54/n54_rule` | 1 | 2 | SP10 | f | `num` | A percentage from the 68-95-99.7 rule (wording: "normally distributed" for "bell-shaped") |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

## S6 3P

### `3p_functions_from_graphs`: Functions from graphs

Lines: AN01 the concept of a function; domain and range read from a graph; sketch the graph of |f|; AN02 find graphically where a function increases or decreases, and why; AN03 find graphically where a function is positive or negative, and why.

Sections: 1 Reading f(a), solving f(x) = k, and the vertical-line test; 2 Domain and range from a graph; 3 Where f increases and decreases; maximum and minimum; 4 x-intercepts and the sign of f; 5 Solving f(x) = k from a graph; 6 The graph of |f| and solving |f(x)| = k.

Bands (kinds, of which typed): f 7 (5), i 8 (7), d 3 (3); first wave f 6 (5), i 6 (6), d 2 (2).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K506 `fg6_read_value` | 1 | 1 | AN01 | fi | `num` | f(a) read from a drawn graph, or the x where f(x) = k |
| K507 `fg6_domain_range` | 1 | 2 | AN01 | fi | `intv` | The domain or the range of a drawn function, as an interval |
| K508 `fg6_monotone` | 1 | 3 | AN02 | fi | `intv` | Where a drawn function increases or decreases |
| K509 `fg6_sign` | 1 | 4 | AN03 | fid | `intv` | Where a drawn function is positive or negative (strictly or with the zeros), or positive and increasing |
| K510 `fg6_count` | 1 | 5 | AN03 | fi | `num` | How many solutions f(x) = k has, from a drawn graph |
| K511 `fg6_abs` | 1 | 6 | AN01 | id | `list` | The solutions of |f(x)| = k (or |f(x)| + m = k) for a linear f, with the graph of the V drawn |
| K512 `fg6_inequality` | 2 | 5 | AN03 | id | `intv` | The x-values with f(x) > k, or k₁ < f(x) < k₂, read from a drawn graph |
| K513 `fg6_abs_graph` | 2 | 6 | AN01 | fi | `svg` | Which drawn graph is y = |f(x)| |
| reused `eursc:N10/n10_function_table` | 1 | 1 | AN01 | f | `mcq` | Whether a table gives y as a function of x |

### `3p_quadratic_functions`: Quadratic functions

Lines: AN04 revisit the S5 models: linear, quadratic, inverse proportionality, exponential.

Sections: 1 The general form: y = ax² + bx + c; 2 Vertex form of a quadratic: y = a(x − h)² + k; 3 Finding the coordinates of the vertex; 4 x-intercepts: factorising and the discriminant; 5 Solving quadratic inequalities; 6 Quadratic models; 7 Where a line meets a parabola.

Bands (kinds, of which typed): f 9 (8), i 6 (6), d 5 (5); first wave f 8 (7), i 5 (5), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K514 `qf6_value` | 1 | 1 | AN04 | f | `num` | The value of y = ax² + bx + c at a point, or its y-intercept c |
| K515 `qf6_vertex_form` | 1 | 2 | AN04 | f | `pt` | The vertex (h, k) read from y = a(x − h)² + k (the sign in the bracket) |
| K516 `qf6_vertex` | 1 | 3 | AN04 | fid | `pt` | The vertex of y = ax² + bx + c, with x = −b/(2a) |
| K517 `qf6_intercepts` | 1 | 4 | AN04 | fid | `list` | The x-intercepts, by factorising or with the quadratic formula |
| K518 `qf6_inequality` | 1 | 5 | AN04 | id | `intv` | Solve ax² + bx + c > 0 from the x-intercepts and a sketch |
| K519 `qf6_model` | 1 | 6 | AN04 | fid | `num` | The greatest height, when it is reached, or when a ball lands, from a quadratic model |
| K520 `qf6_line_meets` | 1 | 7 | AN04 | id | `list` | The x-coordinates where a line meets a parabola |
| K521 `qf6_discriminant` | 2 | 4 | AN04 | fi | `num` | The number of x-intercepts from the discriminant, or the c that makes the graph touch the axis |
| reused `eursc:N16/n16_vertex` | 1 | 2 | AN04 | f | `pt` | The vertex of y = (x − h)² + k |
| reused `eursc:N19/n19_m_interval` | 1 | 5 | AN04 | f | `mcq` | Where a factorised quadratic is negative |
| reused `gcse:quadratic_simultaneous_equations/_qsim_i_full_solve` | 1 | 7 | AN04 | f | `list` | The points where a line meets y = x² |

### `3p_linear_inverse_exponential`: Linear, inverse and exponential models

Lines: AN04 revisit the S5 models: linear, quadratic, inverse proportionality, exponential.

Sections: 1 Linear models: finding and using y = mx + p; 2 Inverse proportionality: y = k/x (x·y stays the same); 3 Exponential models: y = a·bˣ from a percentage or two points; 4 Comparing linear and exponential growth; 5 Solving exponential equations with a table or a GDC; 6 Which model? Testing a table.

Bands (kinds, of which typed): f 9 (7), i 5 (4), d 3 (3); first wave f 9 (7), i 5 (4), d 2 (2).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K522 `li6_linear` | 1 | 1 | AN04 | fi | `num` | The slope or a value of a linear model from two data points |
| K523 `li6_inverse` | 1 | 2 | AN04 | f | `num` | A value of an inverse proportion y = k/x from one pair (x·y stays the same) |
| K524 `li6_exponential` | 1 | 3 | AN04 | fid | `approx` | The factor b of y = a·bˣ from a percentage, or a value of the model |
| K525 `li6_overtake` | 1 | 4 | AN04 | i | `num` | The first whole x where an exponential model overtakes a linear one |
| K526 `li6_solve` | 1 | 5 | AN04 | fid | `gdc` | Solve bˣ = c, a·bˣ = c or a·bˣ + d = c with a table or the GDC |
| K527 `li6_which_model` | 1 | 6 | AN04 | fi | `mcq` | Which model fits a table: equal differences, equal second differences, equal ratios or equal products |
| K528 `li6_two_points` | 2 | 3 | AN04 | d | `num` | a and b of y = a·bˣ through two points |
| reused `eursc:N8/n8_missing` | 1 | 2 | AN04 | f | `num` | A missing value of a direct or inverse proportion |
| reused `eursc:N20/n20_factor` | 1 | 3 | AN04 | f | `num` | The growth factor for p % a year |
| reused `eursc:N22/n22_solve` | 1 | 5 | AN04 | f | `num` | Solve aˣ = b with a table of powers |
| reused `eursc:N21/n21_table_kind` | 1 | 6 | AN04 | f | `mcq` | Whether a table is linear, exponential or neither |

### `3p_rate_of_change`: Rates of change: secants and tangents

Lines: AN05 compare the average rate of change with the rate of change at a point, and see that a tangent is needed; AN06 sketch a secant through two points of a graph and find its equation; AN07 programs that give the equation of a line through two points (vertical lines included) and rates of change near a point (S5 review); AN08 the tangent line: definition and idea; AN09 sketch the tangent at a point of a graph and find its equation; AN10 the gradient of the tangent is the rate of change at that point.

Sections: 1 What is a rate of change?; 2 Finding an average rate of change; 3 The average rate of change is the slope of a secant; 4 The rate of change at one point: the slope of the tangent; 5 The slope of PQ as an expression in h; 6 The equation of a tangent and estimating with it; 7 Reading the slope of a tangent from a graph; 8 Reading a rate of change in context; 9 Estimating a rate of change from a table.

Bands (kinds, of which typed): f 6 (5), i 6 (6), d 3 (3); first wave f 6 (5), i 5 (5), d 3 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K529 `rc6_average` | 1 | 2 | AN05 | fi | `num` | The average rate of change of f between a and b |
| K530 `rc6_secant` | 1 | 3 | AN06 AN05 | fi | `expr` | The equation y = mx + p of the secant through two points of a graph |
| K531 `rc6_estimate` | 1 | 4 | AN05 AN08 AN10 | f | `num` | An estimate of f′(a) from the slopes of PQ as Q gets closer to P |
| K532 `rc6_slope_h` | 1 | 5 | AN05 AN10 | id | `num` | f′(a) as the value the slope of PQ, an expression in h, approaches |
| K533 `rc6_tangent` | 1 | 6 | AN08 AN09 | fid | `expr` | The equation of the tangent at x = a, from f(a) and f′(a) |
| K534 `rc6_read_tangent` | 1 | 7 | AN09 | f | `num` | The slope of a drawn tangent, from two grid points on it |
| K535 `rc6_context` | 1 | 8 | AN10 AN05 | f | `mcq` | What a rate of change means in context, with its units |
| K536 `rc6_table` | 1 | 9 | AN10 AN07 | id | `num` | An estimate of the rate of change at t = a from a table: the values just before and after |
| K537 `rc6_tangent_estimate` | 2 | 6 | AN09 | i | `num` | An estimate of f near a with the tangent line |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `3p_derivative`: The derivative function

Lines: AN11 discover the graph of the derivative by plotting gradients; link distance, velocity and acceleration graphs; AN12 the derivative as the gradient function, dy/dx = f'(x); velocity and acceleration as derivatives, average and instantaneous; AN13 the derivative of a constant is 0; AN14 the power rules for x^n and a x^n (n a positive integer, a real); AN15 explore the power rules and ax^2 + bx + c with a tool; AN16 differentiate polynomials term by term; AN17 the link between the graphs of y = f(x) and y = f'(x).

Sections: 1 What is the derivative?; 2 Using f′: slopes, tangents and units; 3 Differentiating powers of x: the power rule; 4 Differentiating a polynomial term by term; 5 Sketching the graph of f′ from the graph of f; 6 Reading the graph of f′ to describe f; 7 Motion on a line: velocity and acceleration from the position.

Bands (kinds, of which typed): f 5 (4), i 6 (5), d 3 (3); first wave f 5 (4), i 6 (5), d 3 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K538 `de6_gradient` | 1 | 2 | AN11 AN12 | fi | `num` | The gradient f′(a) of a polynomial at a point |
| K539 `de6_power` | 1 | 3 | AN13 AN14 AN15 | fi | `expr` | The derivative of axⁿ or of a constant |
| K540 `de6_polynomial` | 1 | 4 | AN16 AN15 | fid | `expr` | The derivative of a polynomial, after expanding brackets or splitting a fraction by a number |
| K541 `de6_sketch_fprime` | 1 | 5 | AN17 AN11 | fi | `svg` | Which drawn graph is f′ for a drawn f |
| K542 `de6_read_fprime` | 1 | 6 | AN17 | id | `intv` | Where f increases or decreases, from a drawn graph of f′ |
| K543 `de6_motion` | 1 | 7 | AN12 AN11 | fid | `num` | The velocity or the acceleration at a time, from the position s(t) |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `3p_derivative_applications`: Using derivatives

Lines: AN18 the gradient and the equation of the tangent at a point (and a program for it); AN19 find the point where the function has a given gradient; AN20 f' > 0 increasing, f' < 0 decreasing, f' = 0 a stationary point; AN21 extrema and their nature from a graph, a sign table or the second derivative; optimisation; AN22 interpret the rate of change of a model (velocity to acceleration).

Sections: 1 Finding the equation of a tangent; 2 Where a function increases or decreases: the sign of f′; 3 Local maxima and minima: the sign of f′ or the second derivative; 4 Greatest and least values on an interval; 5 Optimisation: finding the best value; 6 The meaning of f′(a) in a model: rate and units; 7 Gradients, and where a graph is steepest; 8 Choosing the right method.

Bands (kinds, of which typed): f 5 (3), i 7 (7), d 4 (4); first wave f 5 (3), i 6 (6), d 3 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K544 `ap6_tangent` | 1 | 1 | AN18 AN19 | fi | `expr` | The tangent at x = a, as y = mx + p |
| K545 `ap6_monotone` | 1 | 2 | AN20 | fid | `intv` | Where a quadratic or a cubic increases or decreases, from the sign of f′ |
| K546 `ap6_extremum` | 1 | 3 | AN21 AN20 | fi | `pt` | A local maximum or minimum point of a cubic |
| K547 `ap6_interval` | 1 | 4 | AN21 | i | `num` | The greatest or least value on a closed interval |
| K548 `ap6_optimise` | 1 | 5 | AN21 | id | `num` | The best value in a problem: the largest area, volume or profit |
| K549 `ap6_meaning` | 1 | 6 | AN22 | f | `mcq` | What f′(a) means in a model, with its units |
| K550 `ap6_steepest` | 1 | 7 | AN22 AN21 | id | `num` | A gradient as a percentage, or where a graph is steepest |
| K551 `ap6_method` | 1 | 8 | AN18 AN20 AN21 AN22 | f | `mcq` | Which method answers a question: a tangent, the sign of f′, the extrema, the ends of an interval |
| K552 `ap6_given_slope` | 2 | 1 | AN19 | id | `pt` | The point where the graph has a given gradient |

### `3p_periodic_models`: Periodic models

Lines: AN23 how a, b, c, d change the graph of f(x) = a sin(b(x - c)) + d; AN24 the period 2pi/b as the distance between consecutive matching positions; AN25 read the amplitude, period, phase and vertical shift; fit the parameters to a real situation; AN26 interpret a sine model and use it to predict; AN27 periodic models that are not sine curves still have an amplitude, a period and a phase.

Sections: 1 The graph of y = sin x and its key values; 2 Amplitude and midline: y = a sin x + d; 3 The period of y = sin(bx); 4 The phase shift: y = sin(b(x − c)); 5 Finding a sine model from data or a graph; 6 Using a model: values, largest and smallest, levels; 7 How long above a level, and the limits of a model.

Bands (kinds, of which typed): f 7 (6), i 6 (6), d 5 (5); first wave f 6 (6), i 6 (6), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K553 `pm6_key_values` | 1 | 1 | AN23 | fi | `exact` | sin x at a key value in radians (0, π/6, π/2, ...) |
| K554 `pm6_amplitude` | 1 | 2 | AN23 AN25 | fi | `num` | The amplitude or the midline of y = a·sin x + d |
| K555 `pm6_period` | 1 | 3 | AN24 AN23 | fid | `pi` | The period 2π/b of y = sin(bx) |
| K556 `pm6_phase` | 1 | 4 | AN23 AN25 | id | `num` | The phase shift c of a·sin(b(x − c)) + d, read from the equation |
| K557 `pm6_fit` | 1 | 5 | AN25 | id | `exact` | a, d, b or c of a sine model from the maximum, the minimum and their times |
| K558 `pm6_use` | 1 | 6 | AN26 | fid | `gdc` | A value of a sine model at a time, or the time of its first maximum |
| K559 `pm6_above_level` | 1 | 7 | AN26 AN27 | d | `gdc` | How long a sine model stays above a level in one period |
| K560 `pm6_other_periodic` | 2 | 7 | AN27 | f | `svg` | The amplitude and the period read from a drawn periodic graph that is not a sine curve |
| reused `eursc:N34/n34_deg_to_rad` | 1 | 1 | AN23 | f | `pi` | An angle in degrees written in radians |
| reused `eursc:N27/n27_max` | 1 | 6 | AN26 | f | `num` | The greatest value of a·sin(bx) + d |

### `3p_counting`: Counting and ordered choices

Lines: SP01 ordered arrangements of k from n with repetition: n^k; SP02 permutations of n distinct objects: n!; SP03 permutations of k from n without repetition: n!/(n - k)!; SP06 counting passwords, barcodes, number plates, bank numbers, shelves, lotteries and card hands.

Sections: 1 What is a counting problem?; 2 Trees and the multiplication principle; 3 Adding separate cases: either … or …; 4 Ordered arrangements with repetition: nᵏ; 5 Permutations of n different objects: n!; 6 Permutations of k objects from n: podiums and officers; 7 Choosing the right count.

Bands (kinds, of which typed): f 6 (5), i 7 (6), d 4 (4); first wave f 6 (5), i 6 (5), d 3 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K561 `ct6_multiply` | 1 | 2 | SP01 SP06 | fi | `num` | The number of outcomes of choices in stages: the multiplication principle |
| K562 `ct6_cases` | 1 | 3 | SP06 | fid | `num` | A count split into separate cases that are added (codes of 2 or 3 characters) |
| K563 `ct6_repetition` | 1 | 4 | SP01 | fid | `num` | nᵏ arrangements with repetition: codes, PINs, number plates |
| K564 `ct6_factorial` | 1 | 5 | SP02 | fi | `num` | n! orders of n different objects, or a fraction of factorials simplified |
| K565 `ct6_permutation` | 1 | 6 | SP03 | fid | `num` | nPk: a podium, officers, a code without a repeated digit |
| K566 `ct6_which_count` | 1 | 7 | SP01 SP02 SP03 | fi | `concept` | Which count fits a situation: nᵏ, n! or nPk |
| K567 `ct6_restricted` | 2 | 3, 4, 6 | SP06 | id | `num` | A count with a condition: a code that starts with a letter, an even number, no repeated digit |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `3p_combinations`: Combinations and Pascal's triangle

Lines: SP04 combinations of k from n: n choose k (tree diagrams for the first levels); SP05 compute the counts by hand for small values (Pascal's triangle) and with technology otherwise; SP06 counting passwords, barcodes, number plates, bank numbers, shelves, lotteries and card hands; SP07 classical probability with counts from arrangements, permutations and combinations.

Sections: 1 What is a combination?; 2 Calculating n choose k; 3 A member who must be in; choosing, then arranging; grid routes; 4 Pascal’s triangle: combinations by hand; 5 Choosing from groups and counting “at least one”; 6 Permutation or combination?.

Bands (kinds, of which typed): f 6 (5), i 5 (4), d 3 (3); first wave f 6 (5), i 4 (3), d 2 (2).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K568 `cm6_choose` | 1 | 2 | SP04 SP05 | f | `num` | C(n, k): a team, a committee or a hand of cards, by hand or with nCr |
| K569 `cm6_must_in` | 1 | 3 | SP04 | fid | `num` | A choice with one member who must be in, choose then arrange, or a grid route |
| K570 `cm6_pascal` | 1 | 4 | SP05 SP04 | fi | `num` | A number of Pascal's triangle, from the row above |
| K571 `cm6_groups` | 1 | 5 | SP04 SP07 SP06 | fid | `num` | Choose from two groups and multiply, or "at least one" as all minus none |
| K572 `cm6_perm_or_comb` | 1 | 6 | SP04 | fi | `concept` | Permutation or combination: does the order matter in a situation |
| K573 `cm6_probability` | 2 | 5 | SP07 | id | `num` | A lottery or card-hand probability from combinations |
| reused `eursc:N13/n13_next_row` | 1 | 4 | SP05 | f | `list` | The next row of Pascal's triangle |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `3p_probability_rules`: Probability rules

Lines: SP07 classical probability with counts from arrangements, permutations and combinations; SP08 derive the complement, addition and conditional probability formulas from contingency tables, tree diagrams and Venn diagrams.

Sections: 1 Finding a probability by counting equally likely outcomes; 2 Relative frequency and expected numbers; 3 “Not”, “and”, “or”: the complement and the addition rule; 4 Venn diagrams: both, only, neither; 5 Experiments in stages: tree diagrams; 6 Finding the probability of “at least one”; 7 Choosing a method from the words in the question.

Bands (kinds, of which typed): f 6 (5), i 7 (6), d 4 (4); first wave f 6 (5), i 7 (6), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K574 `pr6_count` | 1 | 1 | SP07 | fi | `num` | A probability by counting equally likely outcomes (two dice, cards) |
| K575 `pr6_frequency` | 1 | 2 | SP07 | fi | `num` | A relative frequency, or the expected number n × p |
| K576 `pr6_complement_or` | 1 | 3 | SP08 | fid | `num` | P(not A) or P(A or B) with the addition rule |
| K577 `pr6_venn` | 1 | 4 | SP08 | fid | `num` | A probability from a Venn diagram of two groups: both, only one, neither |
| K578 `pr6_tree` | 1 | 5 | SP08 | fid | `num` | A probability from a two-stage tree, with or without replacement, or at least one of a colour |
| K579 `pr6_at_least_one` | 1 | 6 | SP08 | id | `num` | P(at least one) = 1 − P(none) over several stages |
| K580 `pr6_method` | 1 | 7 | SP07 SP08 | fi | `concept` | Which method the words of a question call for: count, Venn diagram, tree, complement |

### `3p_conditional_probability`: Conditional probability and Bayes

Lines: SP08 derive the complement, addition and conditional probability formulas from contingency tables, tree diagrams and Venn diagrams; SP09 identify independent events: P(A and B) = P(A) P(B), or P(A|B) = P(A); SP10 apply Bayes' theorem for A and B with P(B) not 0; SP11 sensitivity, specificity and accuracy of a test.

Sections: 1 Conditional probability: “given that”; 2 Independent events: checking and multiplying; 3 Tree diagrams and the total probability law; 4 Bayes’ theorem: turning a condition around; 5 Sensitivity, specificity and accuracy of a test; 6 Choosing a method from the words in the question.

Bands (kinds, of which typed): f 6 (3), i 6 (4), d 4 (4); first wave f 5 (2), i 6 (4), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K581 `cp6_given` | 1 | 1 | SP08 | fid | `num` | P(A | B) from a table of counts, from P(A and B) and P(B), or from P(A or B): only the outcomes in B count |
| K582 `cp6_independent` | 1 | 2 | SP09 | fi | `mcq` | Whether A and B are independent: P(A ∩ B) against P(A)·P(B) |
| K583 `cp6_total` | 1 | 3 | SP08 SP10 | fid | `num` | The total probability of the second stage, from a tree |
| K584 `cp6_bayes` | 1 | 4 | SP10 SP11 | id | `num` | P(first stage | result) with Bayes' theorem |
| K585 `cp6_test` | 1 | 5 | SP11 SP10 | id | `num` | The sensitivity, specificity or accuracy of a test from a table, or P(ill | positive) |
| K586 `cp6_method` | 1 | 6 | SP08 SP09 SP10 | fi | `concept` | Which method the words of a question call for |
| K587 `cp6_and_independent` | 2 | 2 | SP09 | f | `num` | P(A and B) for independent events |
| reused `eursc:N48/n48_test` | 1 | 2 | SP09 | f | `mcq` | Whether two events are independent, from P(A), P(B) and P(A ∩ B) |

### `3p_random_variables`: Random variables

Lines: SP12 a finite discrete random variable and its probabilities; SP13 expected value and standard deviation, by hand and with technology, including the discrete uniform distribution; SP14 compare games and insurance by expected value; is it fair?; SP15 programs for the expected value, the standard deviation and the mean gain over repeated games (S5 review).

Sections: 1 What is a random variable?; 2 The probability distribution of a random variable; 3 An unknown probability, and probabilities such as P(X ≥ 2); 4 The expected value: the long-run mean; 5 Fair games: the expected gain; 6 Standard deviation: how spread out the values are; 7 Comparing two games: expected value and standard deviation.

Bands (kinds, of which typed): f 4 (4), i 6 (5), d 4 (4); first wave f 4 (4), i 6 (5), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K588 `rq6_distribution` | 1 | 2 | SP12 SP13 | fi | `num` | A probability read from the distribution table, or a missing one |
| K589 `rq6_unknown` | 1 | 3 | SP12 | fid | `num` | k in a table with k, 2k, …, or P(X ≥ 2) from the table |
| K590 `rq6_expectation` | 1 | 4 | SP13 | fid | `num` | E(X) from the table |
| K591 `rq6_fair` | 1 | 5 | SP14 SP13 | fid | `num` | The fair stake, the expected gain of a game, or the prize that makes it fair |
| K592 `rq6_sd` | 1 | 6 | SP13 SP15 | id | `gdc` | σ(X) from the table, by hand or with the GDC |
| K593 `rq6_compare` | 1 | 7 | SP14 | i | `mcq` | Which of two games is better or safer, from E(X) and σ |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `3p_binomial`: The binomial distribution

Lines: SP16 a Bernoulli trial has exactly two outcomes, success and failure; SP17 recognise a Bernoulli process and find the probability of a sequence of successes and failures (tree diagram); SP18 B(n, p) is the distribution of the number of successes; SP19 P(X = k) = (n choose k) p^k (1 - p)^(n - k); how n and p change the symmetry; SP20 P(X <= k), P(X >= k) and P(k <= X <= k') with technology; SP21 the number of paths in a grid; SP22 E(X) = np and sigma = sqrt(np(1 - p)); SP23 when different distributions have the same expected value; SP24 recognise when the binomial distribution models a situation, including small samples from large populations; SP25 simulate to measure the error of the binomial approximation; its probabilities, expected value and standard deviation.

Sections: 1 What is a binomial distribution?; 2 Recognising a binomial distribution and using its formula; 3 “At most”, “at least”, “between”: using the GDC; 4 How many trials are needed?; 5 Expected value and standard deviation of B(n, p); 6 Sampling from a large population.

Bands (kinds, of which typed): f 5 (4), i 6 (6), d 3 (3); first wave f 4 (3), i 4 (4), d 2 (2).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K594 `bi6_formula` | 1 | 2 | SP16 SP17 SP18 SP19 | fid | `gdc` | P(X = k) for B(n, p), with the formula or the GDC |
| K595 `bi6_cumulative` | 1 | 3 | SP20 | fid | `gdc` | P(X ≤ k), P(X ≥ k) or P(a ≤ X ≤ b) with the binomial cdf |
| K596 `bi6_trials` | 1 | 4 | SP20 SP19 | i | `num` | The smallest n with P(at least one success) above a level |
| K597 `bi6_mean_sd` | 1 | 5 | SP22 SP19 SP23 | fi | `approx` | E(X) = np or σ = √(np(1 − p)), to 3 significant figures |
| K598 `bi6_sampling` | 1 | 6 | SP24 SP25 | f | `concept` | Whether a binomial model fits a sample: independent trials, or a small sample from a large population |
| K599 `bi6_grid` | 2 | 2 | SP21 | fi | `num` | The number of shortest paths on a grid, C(n, k), or the paths through a given point |
| K600 `bi6_sample_probability` | 2 | 6 | SP24 | id | `gdc` | A binomial probability for a small sample from a large population |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `3p_models_overview`: Overview of models: fitting functions to data

Lines: SP26 analyse an unfamiliar problem and choose a model: linear, quadratic, periodic, exponential or statistical; SP27 categorise the models, and use several to check or improve a fit with technology.

Sections: 1 Which model fits a table?; 2 Which model fits a graph or a situation?; 3 Fitting a model with the GDC; 4 What the numbers in a model mean; 5 Checking a model: the errors; 6 Choosing the better of two models; 7 Making predictions: inside or outside the data; 8 Models in context: the spread of a virus.

Bands (kinds, of which typed): f 7 (2), i 7 (3), d 3 (3); first wave f 7 (2), i 7 (3), d 3 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K601 `mo6_table` | 1 | 1 | SP26 | fi | `mcq` | Which model fits a table: differences, second differences, ratios or a repeating pattern |
| K602 `mo6_graph` | 1 | 2 | SP26 SP27 | fi | `svg` | Which model fits a drawn graph or a described situation |
| K603 `mo6_gdc_fit` | 1 | 3 | SP27 SP26 | id | `gdc` | A parameter of a linear or exponential model fitted with the GDC to a small table |
| K604 `mo6_meaning` | 1 | 4 | SP26 SP27 | f | `mcq` | What a number in a model means in context, with its units |
| K605 `mo6_error` | 1 | 5 | SP27 | fid | `num` | The error of a model at a data point: the data value minus the model value |
| K606 `mo6_better` | 1 | 6 | SP27 | i | `mcq` | Which of two models fits better, from their errors |
| K607 `mo6_predict` | 1 | 7 | SP26 SP27 | fi | `mcq` | Whether a prediction is inside or outside the data, and how far to trust it |
| K608 `mo6_virus` | 1 | 8 | SP27 SP26 | fid | `num` | The new cases in generation n, N₀·Rⁿ, or the total over n generations |
| reused `eursc:N21/n21_table_kind` | 1 | 1 | SP26 | f | `mcq` | Whether a table is linear, exponential or neither |

## S7 3P

### `3p_functions_review`: Functions and derivatives: review

Lines: AN01 the concept of a function; domain and range read from a graph; sketch the graph of |f|; AN02 find graphically where a function increases or decreases, and why; AN03 find graphically where a function is positive or negative, and why; AN05 compare the average rate of change with the rate of change at a point, and see that a tangent is needed; AN10 the gradient of the tangent is the rate of change at that point; AN16 differentiate polynomials term by term; AN18 the gradient and the equation of the tangent at a point (and a program for it); AN20 f' > 0 increasing, f' < 0 decreasing, f' = 0 a stationary point; AN21 extrema and their nature from a graph, a sign table or the second derivative; optimisation.

Sections: 1 Reading a graph: domain, range, increasing and decreasing; 2 The x-intercepts, the sign of f(x), and solving f(x) = k; 3 Average rate of change and rate of change at a point; 4 Differentiating polynomials and the equation of a tangent; 5 Where f increases or decreases: the table of variations; 6 The greatest and least value on an interval; 7 Optimisation: the largest or smallest value in a problem; 8 Choosing the right method.

Bands (kinds, of which typed): f 9 (8), i 10 (10), d 7 (7); first wave f 6 (5), i 7 (7), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K201 `fr3_read_graph` | 1 | 1 | AN01 AN02 | fi | `intv` | The range of a drawn function, or where it increases |
| K202 `fr3_solutions_graph` | 1 | 2 | AN03 AN01 | fi | `num` | The number of solutions of f(x) = k, read from a drawn graph |
| K203 `fr3_average_rate` | 1 | 3 | AN05 | fid | `num` | The average rate of change between two values (an average speed from s(t)) |
| K204 `fr3_rate_at_point` | 2 | 3 | AN10 | fi | `num` | The rate of change at a point, f′(a), for a polynomial |
| K205 `fr3_differentiate` | 1 | 4 | AN16 | fid | `expr` | The derivative of a polynomial, term by term |
| K206 `fr3_tangent` | 2 | 4 | AN18 | fid | `expr` | The equation of the tangent y = mx + p at a point |
| K207 `fr3_decreasing` | 1 | 5 | AN20 AN21 | fid | `intv` | Where a quadratic or a cubic decreases, from the sign of f′ |
| K208 `fr3_extremum` | 2 | 5 | AN21 | fid | `num` | The local maximum or minimum value of a cubic |
| K209 `fr3_interval_max` | 1 | 6 | AN21 | id | `num` | The greatest or least value on an interval (the ends and the stationary points) |
| K210 `fr3_optimise` | 1 | 7 | AN21 | id | `num` | The largest area, volume or profit in a problem (a rectangle with a given perimeter, an open box, a profit model) |
| K211 `fr3_method` | 1 | 8 | AN01 AN03 AN05 AN18 AN20 AN21 | f | `mcq` | Which method answers a question about a model (read the graph, the sign of f′, the average rate, the tangent) |

### `3p_exponential_function`: The exponential function

Lines: AN01 y = e^x for all real x: domain, derivative, growth and global behaviour; AN02 compare exponential forms and convert K e^(ax + b) to C A^x.

Sections: 1 Exponential functions y = Aˣ: growth or decay; 2 The function eˣ and its derivative; 3 Differentiating K·e^(ax+b); 4 Writing K·e^(ax+b) as C·Aˣ: the growth factor and the percentage change; 5 Solving an exponential equation with the GDC.

Bands (kinds, of which typed): f 7 (6), i 7 (6), d 6 (5); first wave f 5 (5), i 5 (5), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K212 `ex3_growth_decay` | 2 | 1 | AN02 | fi | `mcq` | Growth or decay, from y = C·Aˣ or from K·e^{ax} |
| K213 `ex3_percentage` | 1 | 1 | AN02 | fid | `num` | The percentage change per step of y = C·Aˣ |
| K214 `ex3_tangent_e` | 1 | 2 | AN01 | id | `expr` | The tangent to y = eˣ or K·eˣ at x = a, in exact form |
| K215 `ex3_derivative` | 1 | 3 | AN01 | fid | `expr` | The derivative of K·e^{ax + b} |
| K216 `ex3_gradient` | 2 | 3 | AN01 | fi | `approx` | The gradient of K·e^{ax + b} at a point, to 3 significant figures |
| K217 `ex3_growth_factor` | 1 | 4 | AN02 | id | `approx` | K·e^{ax} as K·Aˣ: the growth factor A = eᵃ, or the percentage change per unit |
| K218 `ex3_gdc_solve` | 1 | 5 | AN01 AN07 | fid | `gdc` | When a model K·e^{at} reaches a value |
| K219 `ex3_compare_growth` | 2 | 2 | AN01 | d | `mcq` | eˣ against xⁿ: which is larger for large x, and where they cross (the GDC output given) |
| reused `eursc:N20/n20_factor` | 1 | 1 | AN02 | f | `num` | The growth factor for p % a year |
| reused `eursc:N20/n20_percent` | 1 | 1 | AN02 | f | `num` | The percentage change for a growth factor |

### `3p_natural_logarithm`: The natural logarithm

Lines: AN03 y = ln x for x > 0: domain, derivative, growth and global behaviour; AN04 e^x and ln x are inverse functions: y = e^x if and only if x = ln y; convert K A^x to K e^(ax).

Sections: 1 What is ln x?; 2 The graph of ln x and exact values; 3 Solving an exponential equation exactly; 4 Solving an equation with the GDC; 5 The derivative of ln x, and using it; 6 Writing C·Aˣ as K·e^(ax); doubling time and half-life.

Bands (kinds, of which typed): f 6 (5), i 8 (7), d 6 (6); first wave f 6 (5), i 6 (5), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K220 `ln3_exact_value` | 1 | 1, 2 | AN04 AN03 | fid | `num` | ln(eᵏ), ln(1/eᵏ), e^{ln k} or ln 1, without a calculator |
| K221 `ln3_domain_sign` | 1 | 2 | AN03 | fi | `mcq` | Where ln is defined, and its sign (ln x < 0 for 0 < x < 1) |
| K222 `ln3_solve_exact` | 1 | 3 | AN04 | fid | `exact` | Solve a·e^{bx} = c exactly |
| K223 `ln3_solve_gdc` | 1 | 4 | AN04 AN07 | fi | `gdc` | Solve a·bˣ = c or a·e^{bx} + d = c |
| K224 `ln3_derivative` | 1 | 5 | AN03 | fid | `expr` | The derivative of k·ln(ax + b) or x + k·ln x |
| K225 `ln3_tangent` | 2 | 5 | AN03 | id | `expr` | The tangent to y = k·ln x at a point |
| K226 `ln3_convert` | 2 | 6 | AN04 | id | `approx` | C·Aˣ written as C·e^{ax}: a = ln A |
| K227 `ln3_doubling` | 1 | 6 | AN04 AN06 | fid | `approx` | The doubling time or the half-life of C·Aˣ or K·e^{at} |

### `3p_exp_log_models`: Exponential and logarithmic models

Lines: AN05 how the parameters transform k e^(a(x + b)) and k ln(a(x + b)), with a tool; AN06 growth and decay rates from the parameters; long-term behaviour; adapting to a logistic model; AN07 solve exponential and logarithmic equations with a graphing tool or CAS; AN08 increasing and decreasing change in these models, and logarithmic scales for growth data.

Sections: 1 Moving and stretching the graphs: y = k·e^(a(x + b)) and y = k·ln(a(x + b)); 2 Growth and decay: y = K·eᵃᵗ; 3 Percentage growth and depreciation: y = C·Aᵗ; 4 Answering questions with a model; 5 In the long run: levelling off, logistic growth and log scales.

Bands (kinds, of which typed): f 7 (6), i 8 (6), d 7 (4); first wave f 6 (6), i 5 (5), d 3 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K228 `em3_domain` | 1 | 1 | AN05 | fi | `intv` | The domain of k·ln(a(x + b)) |
| K229 `em3_parameters` | 2 | 1 | AN05 | fid | `mcq` | What a parameter does to the graph of k·e^{a(x + b)} or k·ln(a(x + b)) (a stretch, a shift, a reflection) |
| K230 `em3_half_life` | 1 | 2 | AN06 | fid | `approx` | The half-life or the doubling time of K·e^{at} |
| K231 `em3_growth_factor` | 2 | 2 | AN06 | id | `approx` | The growth factor A = eᵃ of K·e^{at}, and the percentage change per unit of time |
| K232 `em3_percentage_value` | 1 | 3 | AN06 | fi | `approx` | The value after n periods of p % growth or depreciation |
| K233 `em3_gdc_when` | 1 | 4 | AN07 AN06 | fid | `gdc` | When a model first reaches a value |
| K234 `em3_logistic` | 1 | 5 | AN06 AN08 | fid | `num` | What a logistic model L/(1 + a·e^{−bt}) levels off at, or its value at t = 0 |
| K235 `em3_log_scale` | 2 | 5 | AN08 | id | `mcq` | Which model a straight line on (t, ln y) gives (slip: a linear model) |
| K236 `em3_change_rate` | 2 | 5 | AN08 | d | `mcq` | Whether a model grows faster and faster or more and more slowly, and where |
| reused `eursc:N20/n20_value` | 1 | 3 | AN06 | f | `approx` | The value after n years at p % a year, to the cent |

### `3p_area_approximation`: Area under a graph by approximation

Lines: AN09 the left-rectangle sum from x to x + 3 (width 1) approximates the area under a non-negative f; AN10 how the width h changes the approximation from x to x + nh, for increasing and decreasing f; AN11 other shapes (triangles, right or centred rectangles, trapezia) and how well they do, compared with CAS; AN12 the area under a non-negative f from a to b is the integral from a to b of f(x) dx.

Sections: 1 Why areas matter: the distance from a velocity graph; 2 The left-rectangle sum with strips of width 1; 3 Narrower strips: how the width h changes the estimate; 4 Other shapes: centred rectangles and trapezia; 5 The exact area is an integral.

Bands (kinds, of which typed): f 5 (4), i 7 (6), d 5 (5); first wave f 4 (4), i 5 (5), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K237 `aa_distance_graph` | 1 | 1 | AN09 | fi | `num` | The distance from a velocity graph made of straight pieces |
| K238 `aa_left_unit` | 1 | 2 | AN09 | fid | `num` | The left-rectangle sum from x to x + 3 with strips of width 1 |
| K239 `aa_left_h` | 1 | 3 | AN10 | fid | `num` | The left or right sum with strips of width h |
| K240 `aa_over_under` | 2 | 3 | AN10 | fi | `mcq` | Too much or too little: the left sum for an increasing or a decreasing f, and what a smaller h does |
| K241 `aa_trapezium` | 1 | 4 | AN11 | id | `num` | The trapezium or centred-rectangle sum with n strips; T = (L + R)/2 |
| K242 `aa_table` | 2 | 2, 3 | AN09 | id | `num` | An estimate from a table of rates, with left rectangles |
| K243 `aa_exact_line` | 1 | 5 | AN12 | fid | `num` | The exact area under a straight line, written as an integral |

### `3p_integration`: Primitives, the definite integral and areas

Lines: AN13 the link between derivatives and primitives; the primitive and the area function; AN14 primitives of polynomials, k e^(ax + b) and k/(ax + b), with a tool; AN15 the integral of a non-negative f from a to b is F(b) - F(a); AN16 the properties seen geometrically: an interval of width 0, additivity, a constant factor; AN17 areas where the graph changes sign, and between two graphs, by splitting the interval; AN18 areas with a tool for polynomials, k e^(ax + b), k/(ax + b) and combinations; AN19 areas with a tool from the integral of |f(x)| or |f(x) - g(x)|.

Sections: 1 What is a primitive?; 2 The family of primitives F + C; 3 The area function is a primitive; 4 The primitives of polynomials, k·e^(ax+b) and k/(ax+b); 5 The definite integral: F(b) − F(a); 6 Properties of the integral, seen on the graph; 7 Areas when the graph changes sign, and between two graphs; 8 Areas with the GDC: the integral of |f(x)| or |f(x) − g(x)|.

Bands (kinds, of which typed): f 6 (4), i 9 (7), d 8 (7); first wave f 5 (4), i 8 (7), d 6 (6).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K244 `in3_which_primitive` | 1 | 1 | AN13 | fi | `mcq` | Which function is a primitive of f (slips: the derivative instead, a factor missing) |
| K245 `in3_area_function` | 1 | 3 | AN13 | fi | `expr` | A′(x) for the area function A(x) under f from 0 to x |
| K246 `in3_primitive` | 1 | 4 | AN14 | fid | `expr` | The primitive of a polynomial, k·e^{ax + b} or k/(ax + b) that is 0 at a given point |
| K247 `in3_primitive_point` | 1 | 2, 4 | AN14 | id | `expr` | The primitive through a given point |
| K248 `in3_definite` | 1 | 5 | AN15 | fid | `num` | The integral from a to b of a polynomial |
| K249 `in3_properties` | 1 | 6 | AN16 | fid | `num` | An integral from given ones (joining intervals, a constant factor, an interval of width 0) |
| K250 `in3_area_sign` | 1 | 7 | AN17 | id | `num` | The area when the graph crosses the x-axis, split at the zero |
| K251 `in3_area_between` | 2 | 7 | AN17 | d | `num` | The area between a parabola and a line, the meeting points first |
| K252 `in3_gdc_setup` | 2 | 8 | AN18 AN19 | fid | `mcq` | Which GDC integral gives an area (|f(x)|, |f(x) − g(x)|, the right ends) |
| K253 `in3_gdc_area` | 1 | 8 | AN18 AN19 | id | `gdc` | An area from the integral of |f(x) − g(x)| between the meeting points |

### `3p_integration_applications`: Integral calculus as a tool

Lines: AN20 displacement, velocity and acceleration; a total from a rate; arc length; volumes of solids.

Sections: 1 Displacement and distance travelled from the velocity; 2 Distance from a velocity graph or a table, and the average speed; 3 Velocity and position from acceleration; 4 Total amount from a rate of change; 5 Volume of a solid of revolution; 6 Arc length: the length of a curve.

Bands (kinds, of which typed): f 5 (5), i 6 (6), d 6 (6); first wave f 5 (5), i 5 (5), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K254 `ia_displacement` | 1 | 1 | AN20 | fid | `num` | The displacement or the distance travelled for a linear v(t) that changes sign |
| K255 `ia_table` | 1 | 2 | AN20 AN09 | f | `num` | The distance from a table of speeds, with left rectangles |
| K256 `ia_average_speed` | 2 | 2 | AN20 | id | `num` | The average speed over an interval, from the integral of v |
| K257 `ia_acceleration` | 1 | 3 | AN20 | fid | `num` | The stopping distance, or v and s at a time, from a constant or linear acceleration |
| K258 `ia_total_rate` | 1 | 4 | AN20 | fid | `num` | The total amount from a rate of change (a tank filling, energy used) |
| K259 `ia_volume` | 1 | 5 | AN20 | id | `pi` | The volume of revolution of y = k or y = mx + c about the x-axis, by hand |
| K260 `ia_arc_line` | 1 | 6 | AN20 | fi | `exact` | The length of a straight line from the arc-length formula, checked with Pythagoras |
| K261 `ia_arc_gdc` | 2 | 6 | AN20 | d | `gdc` | The length of a curve from the integral of √(1 + f′(x)²) |

### `3p_bivariate_statistics`: Bivariate statistics

Lines: SP01 scatter diagram and mean point, and the role of the mean point; SP02 interpret a scatter diagram; correlation is not causality; SP03 fitting a model to bivariate data; SP04 when y = mx + p is a relevant fit, with a tool; SP05 Pearson's r with a tool: strength and direction; SP06 a spreadsheet: data, scatter diagram, mean point, least squares line and r; SP07 linear regression in real problems, including transformed data (X, ln Y) and (ln X, Y); SP08 interpolation, extrapolation and forecasts, and the limits of extrapolation.

Sections: 1 What are bivariate data?; 2 Describing a scatter diagram; 3 The mean point G; 4 Correlation and Pearson’s coefficient r; 5 The least squares regression line; 6 Interpreting the slope and the intercept; 7 Using the line: interpolation, extrapolation, forecasting.

Bands (kinds, of which typed): f 9 (3), i 5 (4), d 5 (4); first wave f 8 (3), i 3 (3), d 3 (2).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K262 `b3_describe` | 1 | 2 | SP01 SP02 | f | `svg` | The direction and the strength of the correlation in a drawn scatter diagram |
| K263 `b3_mean_point` | 1 | 3 | SP01 SP06 | fid | `pt` | The mean point of up to eight points |
| K264 `b3_describe_r` | 1 | 4 | SP05 SP02 | fd | `mcq` | The strength and direction of a correlation from r |
| K265 `b3_line_through_g` | 1 | 5 | SP04 SP03 | fi | `expr` | The regression line from its slope and the mean point |
| K266 `b3_gdc_line` | 2 | 5 | SP04 SP06 | id | `gdc` | The slope, the intercept or r of the regression line of a small table |
| K267 `b3_interpret` | 1 | 6 | SP07 SP04 | f | `mcq` | What the slope or the intercept means in context (slips: the units, the direction) |
| K268 `b3_predict` | 1 | 7 | SP08 SP07 | fid | `num` | A prediction from the regression line |
| K269 `b3_extrapolation` | 2 | 7 | SP08 | fi | `mcq` | Interpolation or extrapolation, and whether the prediction can be trusted |
| K270 `b3_transformed` | 2 | 7 | SP07 | d | `approx` | A model from transformed data: ln y = mx + p gives y = e^p·e^{mx} |
| reused `gcse:maths_num_stats_prob_rat/_gra_scatter_positive` | 1 | 2 | SP02 | f | `svg` | The correlation a drawn scatter graph shows (wording: "scatter diagram" for "scatter graph") |
| reused `gcse:maths_num_stats_prob_rat/_gra_scatter_no_correlation` | 1 | 2 | SP02 | f | `svg` | The correlation a drawn scatter graph shows (wording: "scatter diagram" for "scatter graph") |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `3p_continuous_distributions`: Continuous variables and the normal distribution

Lines: SP09 continuous random variables and their probabilities as integrals; SP10 data modelled by a normal distribution with mean mu and standard deviation sigma; SP11 the empirical rule: about 0.68, 0.95 and 0.997 within 1, 2 and 3 standard deviations; SP12 P(X <= b), P(a <= X), P(a <= X <= b), and a with P(X <= a) = k, with a tool; SP13 for which n and p a binomial distribution fits the normal curve with mu = np, sigma = sqrt(np(1 - p)); SP14 model continuous random variables, the normal among them, with integrals for the probabilities.

Sections: 1 What is a continuous random variable?; 2 Density functions: probabilities as areas; 3 The normal distribution N(μ, σ²); 4 The empirical rule, and checking a normal model; 5 Finding normal probabilities with the GDC; 6 Finding a value when the probability is given: inverse normal; 7 The interval that holds the middle p %.

Bands (kinds, of which typed): f 7 (6), i 9 (7), d 6 (5); first wave f 5 (5), i 5 (5), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K271 `c3_find_k` | 1 | 2 | SP09 SP14 | fid | `num` | The constant k that makes kx or a constant on an interval a density |
| K272 `c3_probability` | 2 | 2 | SP09 SP14 | fi | `num` | P(a ≤ X ≤ b) for a simple density, as an area |
| K273 `c3_binomial_normal` | 1 | 3 | SP13 SP10 | fi | `approx` | μ = np and σ = √(np(1 − p)) of the normal curve close to B(n, p) |
| K274 `c3_binomial_fits` | 2 | 3 | SP13 | id | `mcq` | For which n and p the binomial distribution is close to a normal curve |
| K275 `c3_empirical` | 1 | 4 | SP11 SP10 | fid | `num` | A probability from the empirical rule (0.68, 0.95, 0.997 and their halves) |
| K276 `c3_gdc_prob` | 1 | 5 | SP12 | fid | `gdc` | P(X ≤ b), P(X ≥ a) or P(a ≤ X ≤ b) |
| K277 `c3_counts` | 2 | 5 | SP12 | id | `gdc` | An expected count: n times a normal probability |
| K278 `c3_inverse` | 1 | 6 | SP12 | i | `gdc` | The value that p % of the values exceed (inverse normal) |
| K279 `c3_middle` | 1 | 7 | SP12 | d | `gdc` | The upper end of the interval, symmetric about μ, that holds the middle p % |
| K280 `c3_inverse_areas` | 2 | 7 | SP12 | fi | `mcq` | Which area to enter in inverse normal (slips: the area above, not halving) |
| reused `eursc:N54/n54_rule` | 1 | 4 | SP11 | f | `num` | A percentage from the 68-95-99.7 rule (wording: "normally distributed" for "bell-shaped") |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `3p_hypothesis_testing`: Hypothesis tests with the binomial distribution

Lines: SP15 the procedure: one- and two-tailed hypotheses, type I and II errors, test statistic, critical value and region, p-value, decision; SP17 the critical value and region at the 5% and 1% levels; SP18 tests on binomial models: hypotheses, statistic, critical region, p-value, decision and interpretation; SP19 a test on a real problem with a tool, and what its outcome means.

Sections: 1 What is a hypothesis test?; 2 Setting up a test: H₀, H₁ and the test statistic; 3 Finding the p-value and deciding; 4 The critical region and the critical value; 5 The actual significance level, and deciding with the region; 6 Two-tailed tests; 7 Writing a complete test (five steps).

Bands (kinds, of which typed): f 5 (2), i 7 (4), d 5 (3); first wave f 4 (2), i 6 (4), d 4 (2).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K281 `h3_hypotheses` | 1 | 2 | SP15 SP18 | fid | `mcq` | The hypotheses for a claim and a suspicion (one- or two-tailed, the direction) |
| K282 `h3_p_value` | 1 | 3 | SP15 SP18 | fi | `gdc` | The p-value P(X ≥ k) or P(X ≤ k) under B(n, p₀) |
| K283 `h3_decision` | 2 | 3 | SP18 | fi | `mcq` | Reject H₀ or not, from a p-value and a level |
| K284 `h3_critical_value` | 1 | 4 | SP17 SP18 | fid | `num` | The critical value from given tail probabilities |
| K285 `h3_critical_gdc` | 2 | 4 | SP17 | d | `num` | The critical value at the 5 % or 1 % level, with the GDC and no table given |
| K286 `h3_actual_level` | 1 | 5 | SP17 SP15 | i | `gdc` | The actual significance level: the probability of the critical region under H₀ |
| K287 `h3_two_tailed` | 1 | 6 | SP16 SP15 SP18 | id | `gdc` | The p-value of a two-tailed test, worked out as the lesson does |
| K288 `h3_conclusion` | 1 | 7 | SP19 SP15 | fid | `mcq` | The right conclusion in context (slips: "H₀ is true", the wrong direction) |

Section 1 has no kind: the “What is …?” section of the lesson context (plan of the lessons, section 23); its Quick Check practises it

### `3p_test_errors`: Errors and tests with the normal distribution

Lines: SP15 the procedure: one- and two-tailed hypotheses, type I and II errors, test statistic, critical value and region, p-value, decision; SP16 two-tailed alternatives, including for a mean.

Sections: 1 Type 1 and type 2 errors; 2 How the significance level and the sample size change the errors; 3 Testing a mean with the normal distribution; 4 The critical value of a test on a mean.

Bands (kinds, of which typed): f 4 (2), i 6 (4), d 4 (3); first wave f 2 (2), i 4 (3), d 3 (2).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K289 `te_which_error` | 2 | 1 | SP15 | fi | `mcq` | Which error a decision would be, in context (type I or type II) |
| K290 `te_type1` | 1 | 1 | SP15 | fid | `gdc` | The probability of a type I error for a given critical region |
| K291 `te_type2` | 2 | 1 | SP15 | i | `gdc` | The probability of a type II error for a given true p |
| K292 `te_effects` | 1 | 2 | SP15 | id | `concept` | What a lower level or a larger sample does to the two errors |
| K293 `te_mean_p_value` | 1 | 3 | SP16 SP15 | fid | `gdc` | The p-value of a test on a mean, with M ~ N(μ₀, σ²) under H₀ |
| K294 `te_mean_decision` | 2 | 3 | SP16 | f | `mcq` | The decision of a test on a mean, from the sample mean and the critical value |
| K295 `te_mean_critical` | 1 | 4 | SP16 SP17 | i | `gdc` | The critical value of a one-tailed test on a mean |
| K296 `te_two_tailed_mean` | 2 | 4 | SP16 | d | `gdc` | The upper critical value of a two-tailed test on a mean |
