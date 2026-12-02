# European School mathematics, S6 and S7: the kinds map (Phase 0)

Written by `scripts/eursc_maths67_kinds_map.py` from `generators/eursc/maths67_kinds_map.py`; do not edit by hand. Plan: `docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md` (decisions G1 to G8, section 6). Mapped so far: S7.

Each lesson gets numbered question kinds (K1, K2, ...), each written for one or more syllabus lines and for the sections of the lesson it practises, at the tiers it serves (f foundational, i intermediate, d difficult). Reused GCSE and S4/S5 slots are listed under their lesson. The lesson's bank stays in the practice pool beside them (G6).

The **first wave** (column 1) is one kind per section, built first; the kinds marked 2 follow (David, 2026-12-02). Reused slots join with the first wave.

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
| `dir` | a direction or normal vector in space, any non-zero multiple accepted | direction |
| `plane` | a Cartesian equation ax + by + cz = d, any non-zero multiple accepted | plane |
| `mcq` | multiple choice, each wrong option a computed slip with a note | mcq |
| `svg` | multiple choice on a graph the generator draws as SVG (decision G8) | mcq |
| `concept` | multiple choice on a meaning or a method that no solver can work out again; at most one per band | mcq |

## Totals

| Course and year | Lessons | Kinds | First wave | Typed | Multiple choice | Reused slots |
|---|---|---|---|---|---|---|
| S7 5P | 23 | 200 | 129 | 165 | 35 | 8 |
| S7 3P | 11 | 96 | 63 | 74 | 22 | 6 |

By answer format: `num` 93, `approx` 21, `gdc` 22, `exact` 27, `pi` 8, `expr` 27, `pt` 9, `vec` 3, `list` 4, `cplx` 11, `intv` 12, `lim` 5, `dir` 4, `plane` 1, `mcq` 52, `svg` 9, `concept` 2.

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

Bands (kinds, of which typed): f 6 (5), i 8 (7), d 5 (5); first wave f 3 (3), i 4 (4), d 3 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K11 `croot_square_alg` | 1 | 1 | AL04 | fid | `cplx` | A square root of a + bi in algebraic form (x² − y² = a, 2xy = b): the one with positive real part |
| K12 `croot_square_exp` | 2 | 1 | AL04 | fi | `cplx` | A square root of r·e^{iθ} in exponential form: the one with argument in ]−π/2, π/2] |
| K13 `croot_unity_which` | 2 | 2 | AL04 | fi | `mcq` | Which number is an nth root of unity (slips: argument 2π/(n ± 1), modulus not 1) |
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

Bands (kinds, of which typed): f 6 (5), i 8 (6), d 6 (5); first wave f 4 (4), i 6 (5), d 6 (5).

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
| K54 `ci_method` | 1 | 7 | AN01 | id | `mcq` | Which key idea starts a question on a composite or an inverse, from the form of the question |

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

Bands (kinds, of which typed): f 4 (3), i 6 (4), d 5 (4); first wave f 3 (3), i 4 (4), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K72 `lim_known` | 1 | 1 | AN02 | fi | `lim` | A limit with no indeterminate form, such as (x + 2)/x as x tends to 0⁺ |
| K73 `lim_indeterminate` | 2 | 1 | AN02 | fi | `mcq` | Which limit is an indeterminate form (∞/∞, 0/0, 0 × ∞), worked out from its parts |
| K74 `lim_infinity` | 1 | 2 | AN02 | fid | `lim` | The limit at +∞ or −∞ of a rational function, from the highest powers |
| K75 `lim_zero_over_zero` | 1 | 3 | AN02 | fid | `num` | A 0/0 limit at a number, by factorising |
| K76 `lim_growth` | 1 | 4 | AN02 | id | `lim` | A limit by compared growth: xⁿe^{−x}, eˣ/xⁿ, ln x / x, x ln x at 0⁺ |
| K77 `lim_conjugate` | 1 | 5 | AN02 | d | `num` | √(x² + ax) − x at +∞, by the conjugate |
| K78 `lim_method` | 2 | 5 | AN02 | id | `mcq` | Which method finds a given limit (highest powers, factorise, compared growth, conjugate) |

### `5p_asymptotes`: Asymptotes: vertical, horizontal and oblique

Lines: AN03 the equation of an oblique asymptote.

Sections: 1 Vertical asymptotes; 2 Horizontal asymptotes and the position of the curve; 3 Oblique asymptotes of a fraction: divide; 4 Oblique asymptotes of other functions: find a, then b; 5 Finding all the asymptotes of a graph.

Bands (kinds, of which typed): f 5 (4), i 7 (4), d 5 (3); first wave f 3 (3), i 5 (4), d 4 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K79 `as_vertical_x` | 2 | 1 | AN03 | f | `num` | The vertical asymptote x = c of a rational function, a common factor cancelled first |
| K80 `as_vertical_limit` | 1 | 1 | AN03 | fi | `lim` | The one-sided limit of (ax + b)/(x − c) at c, from the left or the right |
| K81 `as_hole_or_asymptote` | 2 | 1 | AN03 | fi | `mcq` | A hole or a vertical asymptote where the denominator is zero |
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

Sections: 1 Primitives: undoing the derivative; 2 The table of primitives; 3 Reverse chain rule: spotting u′ times a function of u; 4 Rewriting before you integrate: linear over linear, and sums of exponentials; 5 Velocity and position from acceleration.

Bands (kinds, of which typed): f 4 (3), i 7 (6), d 7 (7); first wave f 3 (3), i 4 (4), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K104 `pr_polynomial` | 1 | 1 | AN04 | fid | `expr` | The primitive of a polynomial with F(a) = b |
| K105 `pr_check` | 2 | 1 | AN04 | fi | `mcq` | Which function is a primitive of f (slips: differentiated instead, the chain-rule factor missing) |
| K106 `pr_table` | 1 | 2 | AN04 | fid | `expr` | The primitive of e^{ax + b}, sin(ax + b), cos(ax + b), 1/(ax + b) or (ax + b)ⁿ with F(0) = 0 |
| K107 `pr_reverse_chain` | 1 | 3 | AN04 | id | `expr` | The primitive of u′uⁿ, u′/u or u′e^u (a factor to adjust) with F(0) = 0 |
| K108 `pr_reverse_chain_value` | 2 | 3 | AN04 | id | `num` | F(1) for the primitive of x(x² + 1)ⁿ with F(0) = 0 |
| K109 `pr_linear_over_linear` | 1 | 4 | AN04 | d | `expr` | The primitive of (ax + b)/(x + c), written as a + k/(x + c) first |
| K110 `pr_motion` | 1 | 5 | AN04 | fid | `num` | v(t) or s(t) at a time, from a(t) and the starting values |
| K111 `pr_find_k` | 2 | 2 | AN04 | id | `num` | The value of k that makes F a primitive of f, such as (x + k)eˣ for (x + 3)eˣ |

### `5p_definite_integral`: The definite integral and areas

Lines: AN05 F(b) - F(a), and the area under a non-negative function; AN08 plane areas, volumes of revolution about the x-axis, and numerical integration.

Sections: 1 Calculating a definite integral: F(b) − F(a); 2 Combining integrals: linearity, joining the ends, swapping the ends; 3 Comparing integrals: showing that an integral lies between two numbers; 4 Area between a graph and the x-axis when f changes sign; 5 Area between two graphs.

Bands (kinds, of which typed): f 4 (4), i 7 (6), d 7 (6); first wave f 3 (3), i 5 (4), d 5 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K112 `di_polynomial` | 1 | 1 | AN05 | fid | `num` | The integral from a to b of a polynomial |
| K113 `di_exact` | 2 | 1 | AN05 | id | `exact` | The integral of e^{ax}, 1/(ax + b), sin, cos or u′/u, as an exact value |
| K114 `di_combine` | 1 | 2 | AN06 | fid | `num` | An integral from given ones, by linearity, joining the ends and swapping them |
| K115 `di_odd` | 2 | 2, 4 | AN06 AN08 | fi | `num` | The integral from −a to a of an odd function, or the area between its graph and the x-axis |
| K116 `di_bounds` | 1 | 3 | AN06 | id | `mcq` | The two numbers an integral lies between, from bounds of f (slip: the width b − a left out) |
| K117 `di_area_sign` | 1 | 4 | AN05 AN08 | fid | `num` | The area between a graph and the x-axis when f changes sign, split at the zero |
| K118 `di_area_between` | 1 | 5 | AN08 | id | `num` | The area between a parabola and a line, or two parabolas, the meeting points first |
| K119 `di_unknown_end` | 2 | 1 | AN05 | d | `num` | The end b > 0 for which the integral from 0 to b of f equals k |

### `5p_integration_techniques`: Substitution and integration by parts

Lines: AN06 order, additivity, reversal and linearity; integration by parts and by a given substitution.

Sections: 1 Integration by substitution; 2 Substitution for x times a root: u = ax + b; 3 Integration by parts; 4 Integrals with ln x: integration by parts with u = ln x; 5 Linear over linear: a linear expression divided by a linear expression; 6 Which method? Choosing how to start.

Bands (kinds, of which typed): f 3 (2), i 6 (5), d 7 (6); first wave f 3 (2), i 6 (5), d 6 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K120 `it_substitution` | 1 | 1 | AN06 | fid | `exact` | An integral of u′·g(u) with the substitution given (u = ln x, u = x² + 1, u = sin x) |
| K121 `it_sub_root` | 1 | 2 | AN06 | id | `num` | The integral of x/√(x + a) or x√(x + a) with u = x + a |
| K122 `it_parts` | 1 | 3 | AN06 | fid | `exact` | The integral of (ax + b)e^{cx}, x sin x or x cos x, by parts |
| K123 `it_parts_twice` | 2 | 3 | AN06 | d | `exact` | The integral of x²eˣ, by parts twice |
| K124 `it_parts_ln` | 1 | 4 | AN06 | id | `exact` | The integral of xⁿ ln x or ln x, by parts with u = ln x |
| K125 `it_linear_over_linear` | 1 | 5 | AN06 | id | `exact` | The integral of (ax + b)/(x + c), written as a + k/(x + c) first |
| K126 `it_method` | 1 | 6 | AN06 | fid | `mcq` | Which method starts a given integral (a substitution, by parts, rewrite first), from its form |

### `5p_improper_volumes`: Improper integrals and volumes

Lines: AN07 improper integrals, simple cases; AN08 plane areas, volumes of revolution about the x-axis, and numerical integration.

Sections: 1 Improper integrals: an end at infinity or at an asymptote; 2 Volume of a solid of revolution; 3 Numerical integration: the rectangle and trapezium rules.

Bands (kinds, of which typed): f 5 (4), i 8 (6), d 6 (5); first wave f 3 (3), i 3 (3), d 3 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K127 `iv_infinite_end` | 1 | 1 | AN07 | fid | `exact` | The integral from a to +∞ of x^{−p} (p > 1) or of e^{−kx} |
| K128 `iv_converges` | 2 | 1 | AN07 | fi | `mcq` | Converges or diverges, for xᵖ at +∞ or at 0 (slip: the rule of the other end) |
| K129 `iv_asymptote_end` | 2 | 1 | AN07 | id | `num` | The integral from 0 to a of x^{−1/2} or x^{−2/3}, with an asymptote at 0 |
| K130 `iv_volume` | 1 | 2 | AN08 | fid | `pi` | The volume of revolution of a line, √(ax + b) or a parabola about the x-axis |
| K131 `iv_solid` | 2 | 2 | AN08 | id | `pi` | The volume of a cone, a sphere or a slice of a sphere, by integration |
| K132 `iv_trapezium` | 1 | 3 | AN08 | fid | `approx` | The trapezium rule with n strips, for a function or a table |
| K133 `iv_rectangles` | 2 | 3 | AN08 | fi | `approx` | The rectangle rule with n strips, at the left or the right ends |
| K134 `iv_over_under` | 2 | 3 | AN08 | id | `mcq` | Whether a rectangle or trapezium estimate is too big or too small (f increasing or decreasing, convex or concave) |

### `5p_lines_3d`: Points, vectors and lines in space

Lines: GE01 a coordinate system in space; points and unit vectors; GE02 a line from a point and a vector, or two points: vector, parametric and Cartesian equations; GE03 parallel vectors, the scalar product and perpendicular vectors in space.

Sections: 1 Coordinates in space: points, vectors and unit vectors; 2 A line in space: vector and parametric equations; 3 Cartesian equations of a line in space; 4 Parallel vectors and parallel lines; 5 The scalar product in space: perpendicular vectors.

Bands (kinds, of which typed): f 7 (6), i 9 (7), d 7 (4); first wave f 4 (4), i 5 (5), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K135 `l3_distance` | 1 | 1 | GE01 | fid | `exact` | The distance between two points in space |
| K136 `l3_unit` | 2 | 1 | GE01 | fi | `vec` | The unit vector in the direction of a vector whose length is a whole number |
| K137 `l3_on_line` | 2 | 2 | GE02 | fid | `mcq` | Which point lies on a line given parametrically (slip: only one coordinate fits) |
| K138 `l3_param_point` | 1 | 2 | GE02 | fi | `pt` | The point of a line at a given parameter, or where it meets a coordinate plane |
| K139 `l3_two_points` | 2 | 2 | GE02 | fi | `dir` | A direction vector of the line through two points |
| K140 `l3_cartesian` | 1 | 3 | GE02 | id | `dir` | A direction vector from Cartesian equations (x − a)/p = (y − b)/q = (z − c)/r |
| K141 `l3_parallel_k` | 1 | 4 | GE03 | fid | `num` | The value of k that makes two vectors parallel |
| K142 `l3_collinear` | 2 | 4 | GE03 | id | `mcq` | Three points on one line or not; two lines parallel or the same line |
| K143 `l3_perpendicular` | 1 | 5 | GE03 | fid | `num` | The value of c that makes two vectors perpendicular (scalar product 0) |
| K144 `l3_right_angle` | 2 | 5 | GE03 | d | `mcq` | At which vertex a triangle has its right angle, from scalar products |

### `5p_vector_product`: The vector product and the triple product

Lines: GE04 the vector product, and the areas of triangles and parallelograms; GE05 the scalar triple product: volumes of a parallelepiped and a tetrahedron; coplanar points.

Sections: 1 The vector product u × v; 2 What u × v means: its direction and its length; 3 Areas of parallelograms and triangles; 4 The scalar triple product and volumes; 5 Coplanar vectors and points.

Bands (kinds, of which typed): f 4 (3), i 7 (6), d 7 (7); first wave f 3 (3), i 5 (5), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K145 `vp_compute` | 1 | 1 | GE04 | fid | `vec` | The vector product u × v |
| K146 `vp_meaning` | 2 | 2 | GE04 | fi | `mcq` | What u × v tells (zero: parallel; perpendicular to both; length |u||v| sin θ), from given vectors |
| K147 `vp_perp_unit` | 1 | 2 | GE04 | id | `vec` | The unit vector perpendicular to two vectors with a positive first component |
| K148 `vp_area` | 1 | 3 | GE04 | fid | `exact` | The area of a triangle or a parallelogram from its vertices |
| K149 `vp_height` | 2 | 3 | GE04 | d | `exact` | The height of a parallelogram from its area and a side |
| K150 `vp_triple` | 1 | 4 | GE05 | fid | `num` | The scalar triple product (u × v)·w |
| K151 `vp_volume` | 2 | 4 | GE05 | id | `num` | The volume of a parallelepiped or a tetrahedron from four points |
| K152 `vp_coplanar` | 1 | 5 | GE05 | id | `num` | The value of d that puts four points in one plane |

### `5p_planes_intersections`: Planes, intersections and projections in space

Lines: GE06 a plane from two lines, a point and two vectors, or three points; its equations; a line as two planes meeting; GE07 two lines, a line and a plane, two planes; GE08 the orthogonal projection of a point on a plane.

Sections: 1 A plane: vector and parametric equations; 2 The Cartesian equation ax + by + cz = d; 3 A line as two planes meeting; 4 Two lines in space: intersecting, parallel or skew; 5 A line and a plane; two planes; 6 The orthogonal projection of a point on a plane.

Bands (kinds, of which typed): f 6 (4), i 8 (6), d 8 (7); first wave f 4 (3), i 6 (5), d 5 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K153 `pl_param_point` | 1 | 1 | GE06 | fi | `pt` | The point of a plane r = OA + s·u + t·v for given s and t |
| K154 `pl_cartesian_d` | 1 | 2 | GE06 | fid | `num` | d in ax + by + cz = d for the plane through a point with a given normal |
| K155 `pl_normal` | 2 | 2 | GE06 | f | `dir` | A normal vector read from a Cartesian equation |
| K156 `pl_three_points` | 2 | 2 | GE06 | id | `plane` | A Cartesian equation of the plane through three points (n = AB × AC) |
| K157 `pl_two_planes_line` | 1 | 3 | GE06 | id | `dir` | A direction vector of the line where two planes meet (n₁ × n₂) |
| K158 `pl_two_lines` | 1 | 4 | GE07 | fid | `mcq` | Two lines: they meet, are parallel, are the same line, or are skew |
| K159 `pl_lines_meet` | 2 | 4 | GE07 | d | `pt` | The meeting point of two lines that meet |
| K160 `pl_line_plane_point` | 1 | 5 | GE07 | fid | `pt` | Where a line meets a plane |
| K161 `pl_line_plane_relation` | 2 | 5 | GE07 | fi | `mcq` | A line and a plane, or two planes: they meet, are parallel, or one lies in the other |
| K162 `pl_projection` | 1 | 6 | GE08 | id | `pt` | The orthogonal projection of a point on a plane |
| K163 `pl_reflection` | 2 | 6 | GE08 | d | `pt` | The reflection of a point in a plane |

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

Sections: 1 The scatter diagram and the mean point; 2 Reading a scatter diagram; a line by eye; 3 The least squares line of y on x; 4 Pearson’s r and the coefficient of determination; 5 Other models; 6 Using the model: interpolation and extrapolation.

Bands (kinds, of which typed): f 9 (4), i 9 (6), d 6 (6); first wave f 7 (4), i 6 (5), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K173 `bv_mean_point` | 1 | 1 | SP01 | fid | `pt` | The mean point G of up to eight points |
| K174 `bv_line_by_eye` | 1 | 2 | SP02 | fi | `svg` | Which line drawn on a scatter diagram is a good line of best fit (through G, the points either side) |
| K175 `bv_least_squares` | 1 | 3 | SP03 | fid | `expr` | The least squares line of y on x from x̄, ȳ, s_xy and s_x² |
| K176 `bv_gdc_line` | 2 | 3 | SP03 | id | `gdc` | The slope, the intercept or r of the least squares line of a small table |
| K177 `bv_r_squared` | 1 | 4 | SP04 | fid | `num` | The coefficient of determination from r, the share of the variation the line explains |
| K178 `bv_describe_r` | 2 | 4 | SP03 SP02 | fi | `mcq` | The strength and direction of a correlation from r |
| K179 `bv_exp_model` | 1 | 5 | SP03 | id | `approx` | C in y = C·e^{mx} from the line ln y = mx + p (C = e^p, not p) |
| K180 `bv_predict` | 1 | 6 | SP05 | fid | `num` | A prediction from the least squares line |
| K181 `bv_inter_extra` | 2 | 6 | SP05 | fi | `mcq` | Interpolation or extrapolation, and how far to trust it |
| reused `gcse:maths_num_stats_prob_rat/_gra_scatter_positive` | 1 | 2 | SP02 | f | `svg` | The correlation a drawn scatter graph shows (wording: "scatter diagram" for "scatter graph") |
| reused `gcse:maths_num_stats_prob_rat/_gra_scatter_negative` | 1 | 2 | SP02 | f | `svg` | The correlation a drawn scatter graph shows (wording: "scatter diagram" for "scatter graph") |

### `5p_continuous_distributions`: Continuous random variables

Lines: SP06 continuous random variables: probabilities as areas; compared with discrete ones; SP07 the properties of a density; probabilities by integration; SP08 F(x) as the integral of the density up to x; SP09 E(X), Var(X) and sigma by integration; Var(X) = E(X^2) - E(X)^2.

Sections: 1 Continuous random variables; 2 The probability density function; 3 Probabilities by integration; 4 The cumulative distribution function; 5 The expected value; 6 Variance and standard deviation.

Bands (kinds, of which typed): f 6 (5), i 7 (7), d 7 (7); first wave f 5 (4), i 5 (5), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K182 `cd_which_continuous` | 1 | 1 | SP06 | f | `concept` | Which random variable is continuous (a measured quantity) and which discrete (a count) |
| K183 `cd_find_k` | 1 | 2 | SP07 | fid | `num` | The constant k that makes kx, kx², k(a − x) or a constant on [0, a] a density |
| K184 `cd_probability` | 1 | 3 | SP07 | fid | `num` | P(a ≤ X ≤ b) by integrating the density |
| K185 `cd_cdf` | 1 | 4 | SP08 | fid | `num` | A probability from F: P(a ≤ X ≤ b) = F(b) − F(a) |
| K186 `cd_density_from_cdf` | 2 | 4 | SP08 | id | `expr` | The density f = F′ from F, or F from f |
| K187 `cd_median` | 2 | 4 | SP08 | d | `exact` | The median m, from F(m) = 1/2 |
| K188 `cd_expectation` | 1 | 5 | SP09 | fid | `num` | E(X) by integration |
| K189 `cd_variance` | 1 | 6 | SP09 | id | `num` | Var(X) = E(X²) − E(X)², from the density or from E(X) and E(X²) |
| K190 `cd_uniform` | 2 | 3, 5 | SP07 SP09 | fi | `num` | The uniform distribution on [a, b]: a probability, the mean or the variance |

### `5p_normal_distribution`: The normal and exponential distributions

Lines: SP10 the normal model; the normal approximation of the binomial with continuity correction; the exponential distribution, E = 1/lambda, Var = 1/lambda^2; SP11 standardise a normal variable; find the mean or standard deviation; SP12 fit a normal curve to data with technology and estimate probabilities.

Sections: 1 The normal distribution; 2 Standardisation; 3 Finding the mean or the standard deviation; 4 The normal approximation of the binomial; 5 The exponential distribution; 6 Fitting a normal model to data.

Bands (kinds, of which typed): f 6 (5), i 9 (7), d 8 (7); first wave f 5 (5), i 6 (6), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K191 `nd_gdc_probability` | 1 | 1 | SP10 | fid | `gdc` | P(X ≤ b), P(X ≥ a) or P(a ≤ X ≤ b) for N(μ, σ²) |
| K192 `nd_inverse` | 2 | 1, 3 | SP10 SP11 | id | `gdc` | The value a with P(X ≤ a) = p (inverse normal) |
| K193 `nd_standardise` | 1 | 2 | SP11 | fid | `num` | z = (x − μ)/σ for a value |
| K194 `nd_find_mean_sd` | 1 | 3 | SP11 | id | `num` | μ or σ from a probability and a given value of Φ |
| K195 `nd_find_both` | 2 | 3 | SP11 | d | `approx` | σ (then μ) from two probabilities |
| K196 `nd_approx_params` | 1 | 4 | SP10 | fi | `exact` | The normal approximation of B(n, p): μ = np and σ = √(np(1 − p)) |
| K197 `nd_continuity` | 2 | 4 | SP10 | id | `mcq` | Which normal probability, with the continuity correction, approximates P(X ≤ k), P(X < k) or P(X = k) |
| K198 `nd_exponential` | 1 | 5 | SP10 | fid | `exact` | The exponential distribution with mean 1/λ: P(X > a) = e^{−λa}, P(X ≤ a), or the median ln 2/λ |
| K199 `nd_fit_data` | 1 | 6 | SP12 | id | `gdc` | A normal estimate of a probability from a small data set's mean and standard deviation |
| K200 `nd_histogram` | 2 | 6 | SP12 | fi | `svg` | Which drawn histogram a normal curve fits (symmetric, one peak) |
| reused `eursc:N54/n54_rule` | 1 | 1 | SP10 | f | `num` | A percentage from the 68-95-99.7 rule (wording: "normally distributed" for "bell-shaped") |

## S7 3P

### `3p_functions_review`: Functions and derivatives: review

Lines: AN01 the concept of a function; domain and range read from a graph; sketch the graph of |f|; AN02 find graphically where a function increases or decreases, and why; AN03 find graphically where a function is positive or negative, and why; AN05 compare the average rate of change with the rate of change at a point, and see that a tangent is needed; AN10 the gradient of the tangent is the rate of change at that point; AN16 differentiate polynomials term by term; AN18 the gradient and the equation of the tangent at a point (and a program for it); AN20 f' > 0 increasing, f' < 0 decreasing, f' = 0 a stationary point; AN21 extrema and their nature from a graph, a sign table or the second derivative; optimisation.

Sections: 1 Reading a graph: domain, range, increasing and decreasing; 2 The x-intercepts, the sign of f(x), and solving f(x) = k; 3 Average rate of change and rate of change at a point; 4 Differentiating polynomials and the equation of a tangent; 5 Where f increases or decreases: the table of variations; 6 The greatest and least value on an interval; 7 Optimisation: the largest or smallest value in a problem; 8 Choosing the right method.

Bands (kinds, of which typed): f 9 (8), i 11 (10), d 7 (7); first wave f 6 (5), i 8 (7), d 5 (5).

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
| K211 `fr3_method` | 1 | 8 | AN01 AN03 AN05 AN18 AN20 AN21 | fi | `mcq` | Which method answers a question about a model (read the graph, the sign of f′, the average rate, the tangent) |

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

Sections: 1 The natural logarithm ln x: the inverse of eˣ; 2 Solving an exponential equation exactly; 3 Solving an equation with the GDC; 4 The derivative of ln x, and using it; 5 Writing C·Aˣ as K·e^(ax); doubling time and half-life.

Bands (kinds, of which typed): f 6 (5), i 8 (7), d 6 (6); first wave f 5 (5), i 5 (5), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K220 `ln3_exact_value` | 1 | 1 | AN04 AN03 | fid | `num` | ln(eᵏ), ln(1/eᵏ), e^{ln k} or ln 1, without a calculator |
| K221 `ln3_domain_sign` | 2 | 1 | AN03 | fi | `mcq` | Where ln is defined, and its sign (ln x < 0 for 0 < x < 1) |
| K222 `ln3_solve_exact` | 1 | 2 | AN04 | fid | `exact` | Solve a·e^{bx} = c exactly |
| K223 `ln3_solve_gdc` | 1 | 3 | AN04 AN07 | fi | `gdc` | Solve a·bˣ = c or a·e^{bx} + d = c |
| K224 `ln3_derivative` | 1 | 4 | AN03 | fid | `expr` | The derivative of k·ln(ax + b) or x + k·ln x |
| K225 `ln3_tangent` | 2 | 4 | AN03 | id | `expr` | The tangent to y = k·ln x at a point |
| K226 `ln3_convert` | 2 | 5 | AN04 | id | `approx` | C·Aˣ written as C·e^{ax}: a = ln A |
| K227 `ln3_doubling` | 1 | 5 | AN04 AN06 | fid | `approx` | The doubling time or the half-life of C·Aˣ or K·e^{at} |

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

Sections: 1 Primitives: undoing the derivative; 2 The area function is a primitive; 3 The primitives of polynomials, k·e^(ax+b) and k/(ax+b); 4 The definite integral: F(b) − F(a); 5 Properties of the integral, seen on the graph; 6 Areas when the graph changes sign, and between two graphs; 7 Areas with the GDC: the integral of |f(x)| or |f(x) − g(x)|.

Bands (kinds, of which typed): f 6 (4), i 9 (7), d 8 (7); first wave f 5 (4), i 7 (6), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K244 `in3_which_primitive` | 1 | 1 | AN13 | fi | `mcq` | Which function is a primitive of f (slips: the derivative instead, a factor missing) |
| K245 `in3_area_function` | 1 | 2 | AN13 | fi | `expr` | A′(x) for the area function A(x) under f from 0 to x |
| K246 `in3_primitive` | 1 | 3 | AN14 | fid | `expr` | The primitive of a polynomial, k·e^{ax + b} or k/(ax + b) that is 0 at a given point |
| K247 `in3_primitive_point` | 2 | 3 | AN14 | id | `expr` | The primitive through a given point |
| K248 `in3_definite` | 1 | 4 | AN15 | fid | `num` | The integral from a to b of a polynomial |
| K249 `in3_properties` | 1 | 5 | AN16 | fid | `num` | An integral from given ones (joining intervals, a constant factor, an interval of width 0) |
| K250 `in3_area_sign` | 1 | 6 | AN17 | id | `num` | The area when the graph crosses the x-axis, split at the zero |
| K251 `in3_area_between` | 2 | 6 | AN17 | d | `num` | The area between a parabola and a line, the meeting points first |
| K252 `in3_gdc_setup` | 2 | 7 | AN18 AN19 | fid | `mcq` | Which GDC integral gives an area (|f(x)|, |f(x) − g(x)|, the right ends) |
| K253 `in3_gdc_area` | 1 | 7 | AN18 AN19 | id | `gdc` | An area from the integral of |f(x) − g(x)| between the meeting points |

### `3p_integration_applications`: Integral calculus as a tool

Lines: AN20 displacement, velocity and acceleration; a total from a rate; arc length; volumes of solids.

Sections: 1 Displacement and distance travelled from the velocity; 2 Distance from a velocity graph or a table, and the average speed; 3 Velocity and position from acceleration; 4 Total amount from a rate of change; 5 Volume of a solid of revolution; 6 Arc length: the length of a curve.

Bands (kinds, of which typed): f 5 (5), i 7 (7), d 6 (6); first wave f 5 (5), i 6 (6), d 4 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K254 `ia_displacement` | 1 | 1 | AN20 | fid | `num` | The displacement or the distance travelled for a linear v(t) that changes sign |
| K255 `ia_table` | 1 | 2 | AN20 AN09 | fi | `num` | The distance from a table of speeds, with left rectangles |
| K256 `ia_average_speed` | 2 | 2 | AN20 | id | `num` | The average speed over an interval, from the integral of v |
| K257 `ia_acceleration` | 1 | 3 | AN20 | fid | `num` | The stopping distance, or v and s at a time, from a constant or linear acceleration |
| K258 `ia_total_rate` | 1 | 4 | AN20 | fid | `num` | The total amount from a rate of change (a tank filling, energy used) |
| K259 `ia_volume` | 1 | 5 | AN20 | id | `pi` | The volume of revolution of y = k or y = mx + c about the x-axis, by hand |
| K260 `ia_arc_line` | 1 | 6 | AN20 | fi | `exact` | The length of a straight line from the arc-length formula, checked with Pythagoras |
| K261 `ia_arc_gdc` | 2 | 6 | AN20 | d | `gdc` | The length of a curve from the integral of √(1 + f′(x)²) |

### `3p_bivariate_statistics`: Bivariate statistics

Lines: SP01 scatter diagram and mean point, and the role of the mean point; SP02 interpret a scatter diagram; correlation is not causality; SP03 fitting a model to bivariate data; SP04 when y = mx + p is a relevant fit, with a tool; SP05 Pearson's r with a tool: strength and direction; SP06 a spreadsheet: data, scatter diagram, mean point, least squares line and r; SP07 linear regression in real problems, including transformed data (X, ln Y) and (ln X, Y); SP08 interpolation, extrapolation and forecasts, and the limits of extrapolation.

Sections: 1 Scatter diagrams: plotting and describing; 2 The mean point G; 3 Correlation and Pearson’s coefficient r; 4 The least squares regression line; 5 Interpreting the slope and the intercept; 6 Using the line: interpolation, extrapolation, forecasting.

Bands (kinds, of which typed): f 9 (3), i 8 (4), d 5 (4); first wave f 8 (3), i 6 (3), d 3 (2).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K262 `b3_describe` | 1 | 1 | SP01 SP02 | fi | `svg` | The direction and the strength of the correlation in a drawn scatter diagram |
| K263 `b3_mean_point` | 1 | 2 | SP01 SP06 | fid | `pt` | The mean point of up to eight points |
| K264 `b3_describe_r` | 1 | 3 | SP05 SP02 | fid | `mcq` | The strength and direction of a correlation from r |
| K265 `b3_line_through_g` | 1 | 4 | SP04 SP03 | fi | `expr` | The regression line from its slope and the mean point |
| K266 `b3_gdc_line` | 2 | 4 | SP04 SP06 | id | `gdc` | The slope, the intercept or r of the regression line of a small table |
| K267 `b3_interpret` | 1 | 5 | SP07 SP04 | fi | `mcq` | What the slope or the intercept means in context (slips: the units, the direction) |
| K268 `b3_predict` | 1 | 6 | SP08 SP07 | fid | `num` | A prediction from the regression line |
| K269 `b3_extrapolation` | 2 | 6 | SP08 | fi | `mcq` | Interpolation or extrapolation, and whether the prediction can be trusted |
| K270 `b3_transformed` | 2 | 6 | SP07 | d | `approx` | A model from transformed data: ln y = mx + p gives y = e^p·e^{mx} |
| reused `gcse:maths_num_stats_prob_rat/_gra_scatter_positive` | 1 | 1 | SP02 | f | `svg` | The correlation a drawn scatter graph shows (wording: "scatter diagram" for "scatter graph") |
| reused `gcse:maths_num_stats_prob_rat/_gra_scatter_no_correlation` | 1 | 1 | SP02 | f | `svg` | The correlation a drawn scatter graph shows (wording: "scatter diagram" for "scatter graph") |

### `3p_continuous_distributions`: Continuous variables and the normal distribution

Lines: SP09 continuous random variables and their probabilities as integrals; SP10 data modelled by a normal distribution with mean mu and standard deviation sigma; SP11 the empirical rule: about 0.68, 0.95 and 0.997 within 1, 2 and 3 standard deviations; SP12 P(X <= b), P(a <= X), P(a <= X <= b), and a with P(X <= a) = k, with a tool; SP13 for which n and p a binomial distribution fits the normal curve with mu = np, sigma = sqrt(np(1 - p)); SP14 model continuous random variables, the normal among them, with integrals for the probabilities.

Sections: 1 Continuous random variables and density functions; 2 The normal distribution N(μ, σ²); 3 The empirical rule, and checking a normal model; 4 Finding normal probabilities with the GDC; 5 Finding a value when the probability is given: inverse normal; 6 The interval that holds the middle p %.

Bands (kinds, of which typed): f 7 (6), i 9 (7), d 7 (6); first wave f 5 (5), i 5 (5), d 5 (5).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K271 `c3_find_k` | 1 | 1 | SP09 SP14 | fid | `num` | The constant k that makes kx or a constant on an interval a density |
| K272 `c3_probability` | 2 | 1 | SP09 SP14 | fi | `num` | P(a ≤ X ≤ b) for a simple density, as an area |
| K273 `c3_binomial_normal` | 1 | 2 | SP13 SP10 | fi | `exact` | μ = np and σ = √(np(1 − p)) of the normal curve close to B(n, p) |
| K274 `c3_binomial_fits` | 2 | 2 | SP13 | id | `mcq` | For which n and p the binomial distribution is close to a normal curve |
| K275 `c3_empirical` | 1 | 3 | SP11 SP10 | fid | `num` | A probability from the empirical rule (0.68, 0.95, 0.997 and their halves) |
| K276 `c3_gdc_prob` | 1 | 4 | SP12 | fid | `gdc` | P(X ≤ b), P(X ≥ a) or P(a ≤ X ≤ b) |
| K277 `c3_counts` | 2 | 4 | SP12 | id | `gdc` | An expected count: n times a normal probability |
| K278 `c3_inverse` | 1 | 5 | SP12 | id | `gdc` | The value that p % of the values exceed (inverse normal) |
| K279 `c3_middle` | 1 | 6 | SP12 | d | `gdc` | The upper end of the interval, symmetric about μ, that holds the middle p % |
| K280 `c3_inverse_areas` | 2 | 6 | SP12 | fi | `mcq` | Which area to enter in inverse normal (slips: the area above, not halving) |
| reused `eursc:N54/n54_rule` | 1 | 3 | SP11 | f | `num` | A percentage from the 68-95-99.7 rule (wording: "normally distributed" for "bell-shaped") |

### `3p_hypothesis_testing`: Hypothesis tests with the binomial distribution

Lines: SP15 the procedure: one- and two-tailed hypotheses, type I and II errors, test statistic, critical value and region, p-value, decision; SP17 the critical value and region at the 5% and 1% levels; SP18 tests on binomial models: hypotheses, statistic, critical region, p-value, decision and interpretation; SP19 a test on a real problem with a tool, and what its outcome means.

Sections: 1 Setting up a test: H₀, H₁ and the test statistic; 2 Finding the p-value and deciding; 3 The critical region and the critical value; 4 The actual significance level, and deciding with the region; 5 Two-tailed tests; 6 Writing a complete test (five steps).

Bands (kinds, of which typed): f 5 (2), i 7 (4), d 7 (5); first wave f 4 (2), i 6 (4), d 6 (4).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K281 `h3_hypotheses` | 1 | 1 | SP15 SP18 | fid | `mcq` | The hypotheses for a claim and a suspicion (one- or two-tailed, the direction) |
| K282 `h3_p_value` | 1 | 2 | SP15 SP18 | fid | `gdc` | The p-value P(X ≥ k) or P(X ≤ k) under B(n, p₀) |
| K283 `h3_decision` | 2 | 2 | SP18 | fi | `mcq` | Reject H₀ or not, from a p-value and a level |
| K284 `h3_critical_value` | 1 | 3 | SP17 SP18 | fid | `num` | The critical value from given tail probabilities |
| K285 `h3_critical_gdc` | 2 | 3 | SP17 | d | `num` | The critical value at the 5 % or 1 % level, with the GDC and no table given |
| K286 `h3_actual_level` | 1 | 4 | SP17 SP15 | id | `gdc` | The actual significance level: the probability of the critical region under H₀ |
| K287 `h3_two_tailed` | 1 | 5 | SP16 SP15 SP18 | id | `gdc` | The p-value of a two-tailed test, worked out as the lesson does |
| K288 `h3_conclusion` | 1 | 6 | SP19 SP15 | fid | `mcq` | The right conclusion in context (slips: "H₀ is true", the wrong direction) |

### `3p_test_errors`: Errors and tests with the normal distribution

Lines: SP15 the procedure: one- and two-tailed hypotheses, type I and II errors, test statistic, critical value and region, p-value, decision; SP16 two-tailed alternatives, including for a mean.

Sections: 1 Type 1 and type 2 errors; 2 How the significance level and the sample size change the errors; 3 Testing a mean with the normal distribution; 4 The critical value of a test on a mean.

Bands (kinds, of which typed): f 4 (2), i 7 (4), d 6 (5); first wave f 2 (2), i 4 (3), d 4 (3).

| Kind | Wave | Sections | Lines | Tiers | Answer | The question |
|---|---|---|---|---|---|---|
| K289 `te_which_error` | 2 | 1 | SP15 | fi | `mcq` | Which error a decision would be, in context (type 1 or type 2) |
| K290 `te_type1` | 1 | 1 | SP15 | fid | `gdc` | The probability of a type 1 error for a given critical region |
| K291 `te_type2` | 2 | 1 | SP15 | id | `gdc` | The probability of a type 2 error for a given true p |
| K292 `te_effects` | 1 | 2 | SP15 | id | `concept` | What a lower level or a larger sample does to the two errors |
| K293 `te_mean_p_value` | 1 | 3 | SP16 SP15 | fid | `gdc` | The p-value of a test on a mean, with M ~ N(μ₀, σ²) under H₀ |
| K294 `te_mean_decision` | 2 | 3 | SP16 | fi | `mcq` | The decision of a test on a mean, from the sample mean and the critical value |
| K295 `te_mean_critical` | 1 | 4 | SP16 SP17 | id | `gdc` | The critical value of a one-tailed test on a mean |
| K296 `te_two_tailed_mean` | 2 | 4 | SP16 | d | `gdc` | The upper critical value of a two-tailed test on a mean |
