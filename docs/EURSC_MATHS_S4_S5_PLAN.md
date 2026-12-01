# European School mathematics, S4 and S5: plan

**Status:** planned 2026-11-14 on `d9596df`. All decisions taken (M1 to M8, David, 2026-11-14: section 1 and section 9). Phase 0 complete (section 11): the line-by-line map, the slot-by-slot reuse list and its smoke, built 2026-11-14, and the check against the printed syllabuses, done 2026-11-15. Phase 1 built 2026-11-14 (section 12): the platform and the S4 topics of both courses by reuse. Phase 2 built 2026-11-15 (section 13): the S4 new kinds, every S4 band at its floor. Phase 3 built 2026-11-15 (section 14): S5 for both courses by reuse and 24 new kinds, every 4P S5 band at its floor. Phase 4 built 2026-11-15 (section 15): the 6P-only S5 kinds and logarithms, every band of both courses at its floor; committed (`7373e79`). Phase 5 built 2026-11-15 (section 16): a lesson page for each of the 33 topics. Phase 6 built 2026-11-15 (section 17): the independent review and its fixes, and the question of the day for European School maths (M6). The question of the day per course built 2026-11-16 (section 18), replacing M6's shared question. Phases 5 and 6 and section 18 not committed.

**Goal.** A European School mathematics option for S4 and S5, beside the GCSE one, that follows the two official syllabuses (4 periods and 6 periods), reuses the GCSE maths generators wherever a syllabus line is already served, and adds what is missing. Pupils pick their course (4P or 6P) once; the topic list, the years and the questions follow it.

**Sources.** Mathematics Syllabus S4-S5, 4 periods, ref. 2019-01-D-48-en-4, and 6 periods, ref. 2019-01-D-49-en-4 (both approved by the Joint Teaching Committee, February 2019; in force in S4 from September 2019 and in S5 from September 2020): <https://www.eursc.eu/Syllabuses/2019-01-D-48-en-4.pdf> and <https://www.eursc.eu/Syllabuses/2019-01-D-49-en-4.pdf>. This plan was written from text extracts of both PDFs, where the icons (extension, digital, history) and a few symbols did not survive; every row was then checked against the printed tables (2026-11-15, section 11).

---

## 1. Decisions taken

| # | Decision | Choice |
|---|---|---|
| M1 | One subject or two | **One subject, `eursc/maths`, with a 4P/6P switch.** Each topic is tagged with the course or courses whose syllabus has it; a pupil sees only their course's topics, under their course's year. |
| M2 | GCSE wording | **Change it for European School pupils**: euros and cents, "scientific notation", the line written y = mx + p, metric units. GCSE pupils keep exactly what they have today (section 5). |

---

## 2. What the two syllabuses ask for

Both courses are organised by year into Algebra, Geometry, and Statistics and probability, with six competences (knowledge and comprehension, methods, problem solving, interpretation, communication, digital competence) and the European Schools marking scale (A to FX). Technology is expected throughout (calculators, graphing and dynamic geometry software, spreadsheets, CAS in S5, a programming tool). Neither document mentions a harmonised end-of-S5 test.

**Differences that shape the design:**

* The 4P course has **no vectors, no logarithms, no sine or cosine rule**, and solves quadratics with technology (no formula, no completing the square). It has a few things 6P does not: SI prefixes, accuracy and precision, survey design and leading questions, stratified sampling, surface areas and volumes of solids.
* Some content sits in **different years by course**: scientific notation and integer powers (4P S5, 6P S4), Pascal's triangle (4P S5, 6P S4), simple power and quadratic equations (4P S5, 6P S4).
* Both write the line as **y = mx + p** and also use the general form ax + by + c = 0.
* Neither has bearings, sequences, ruler-and-compass constructions (6P keeps the compass definition of a circle and the sliding-ladder locus), circle theorems beyond the right angle in a semicircle and the tangent, composite or inverse functions, bounds and error intervals, scatter graphs or correlation, or linear and quadratic inequalities as a topic.
* Syllabus limitations the questions must respect: Pythagoras in 2D only in S4; 4P rationalises only 1/√a; tree diagrams of at most three stages; pie charts of at most six categories (4P); stem-and-leaf for fewer than 25 values; standard deviation by hand for at most six values; 4P power formulae only for the indices −1, −2, −3, ½, ⅓, ⅔.

---

## 3. Topics (33) and where the bank already serves them

Topic slugs follow the syllabus blocks. "Reuse" names the GCSE topics whose slots serve the block; "New" is what has to be written (section 4 numbers them). This table is the summary, corrected in Phase 0. The source of truth is the map, `generators/eursc/maths_syllabus.py` (159 syllabus lines, each with the GCSE slots that serve it and its new kinds), and the slot-by-slot list generated from it, `docs/EURSC_MATHS_REUSE.md` (section 11).

### Algebra and number

| Topic (`eursc/maths/…`) | 4P | 6P | Reuse (GCSE) | New |
|---|---|---|---|---|
| `calculations` | S4 | S4 | `bidmas`, `fdp`, `decimals`, `multiples_factors` (LCM, HCF, primes), `number` (recurring decimals, 6P) | N1 exact against approximate; N2 Δ and Σ notation (6P); N3 a rational number as a/b, the real number line (6P); N66 the division by zero in a false proof (6P) |
| `roots_surds` | S4 | S4 | `surds` (simplify, multiply, rationalise; conjugates for 6P only), `number` (squares and roots; for 4P S4 also the index laws of years 1 to 3) | N4 √(a²) = \|a\| and the radical rules (both courses); N67 the proof that √2 is irrational (6P) |
| `powers_scientific_notation` | S5 | S4 | `number` (index laws, standard form, significant figures), reworded (section 5) | N5 SI prefixes and the calculator E notation (4P); N6 accuracy and precision (4P) |
| `rational_indices` | S5 | S5 | `number` (negative and fractional indices) | N7 an index written as a root and back; rewriting a science formula with indices (6P) |
| `proportionality` | S4 | S4 | `ratio_proportion` (direct and inverse proportion, including MCQ types 13 and 15) | N8 is this table proportional, direct or inverse?; N8b the graph of a direct or an inverse proportion |
| `linear_models` | S4 | S4 | `graphs` (gradient, intercepts, line through two points or a point, parallel and perpendicular for 6P), `functions` (notation, evaluate), `equations_inequalities` (linear), `algebraic_fractions` (equations with fractions, 6P) | N9 ax + by + c = 0 to y = mx + p and back; N10 relation or function (vertical line test); N11 variable or parameter |
| `simultaneous_equations` | S4 | S4 | `simultaneous_equations`, `graphical_simultaneous_equations` | none |
| `polynomials` | S4 | S4 | `algebra` (collect, expand, factorise, the identities; three brackets for 6P) | N12 degree and order of a polynomial; polynomials in two variables; N56 a product by an identity, 19 × 21 (4P) |
| `pascal_binomial` | S5 | S4 | `algebra` (three brackets, substitution, expanding); for 4P it also holds the S5 block "polynomials of order greater than 2" (values, adding and multiplying, expanding formulae) | N13 Pascal's triangle and (x + 1)ⁿ, (a + b)ⁿ; N14 the cube identity (4P) |
| `power_equations` | S5 | S4 | `ratio_proportion` (y in proportion to xⁿ), `functions` (f(x) = k for a square), `graphical_simultaneous_equations` (y = x² against y = k), `graphs` (roots of x(x + a)) | N15 y = axⁿ from a table or graph; solve axⁿ = b and ax² + bx = 0 (both courses: no GCSE slot sets ax² + bx = 0 on its own) |
| `quadratic_models` | S5 | S5 | 4P: `graphs` (quadratic features, transformations of y = x²). 6P adds `completing_the_square`, `equations_inequalities` (formula, discriminant, where f(x) is positive or negative), `quadratic_simultaneous_equations` (line and parabola only) | N16 y = a(x − p)² + q from a, p, q; N17 the factor theorem f(x) = (x − a)·g(x) (6P); N19 the sign of h = f·g, f and g linear (6P). N18 (sum and product of the roots) is retired: on the printed page it is a suggested context only |
| `exponential_models` | S5 | S5 | `number` (compound growth, depreciation), `fdp` (compound percentages), `graphs` (a and b of y = a·bˣ from a graph) | N20 the growth factor per time unit; N21 linear or exponential, from a table; N22 solve aˣ = k from a graph or a table (inequalities for 6P) |
| `logarithms` | none | S5 | none | N23 a logarithm from a power; N24 the log rules; N25 simple exponential and logarithmic equations |
| `periodic_models` | S5 | S5 | `trigonometry` (reading y = sin x and y = cos x graphs), `graphs` (graph transformations) | N26 period, amplitude and midline; N27 y = a·sin(b(x + c)) + d (both; for 4P the extracts disagree, check) |
| `algorithms` | S5 | S5 | none in maths | N28 trace a flowchart; N29 trace a loop with a condition (Heron's algorithm for a square root, a suggested context in both, is one of its programs; N30 is retired) |

### Geometry

| Topic | 4P | 6P | Reuse | New |
|---|---|---|---|---|
| `right_angled_triangles` | S4 | S4 | `pythagoras` (2D, converse, triples), `trigonometry` (sin, cos, tan, elevation and depression) | N31 properties of a right-angled triangle (the median to the hypotenuse, the circumcentre) (6P); N57 tan x = sin x / cos x (both) |
| `circles` | none | S4 | `mensuration` (circumference, area, arc, sector), `circle_theorems` and `geometry_angles` (angle in a semicircle, tangent and radius only), `constructions_loci` (the ladder's midpoint, one slot; in one extract only, check) | none (the ladder's 6P argument is the median to the hypotenuse, N31) |
| `enlargement` | S4 | S4 | `transformations` (enlargement), `similarity_congruence` (length, area and volume factors) | N58 what an enlargement keeps and what it changes |
| `similar_triangles` | S4 | S4 | `similarity_congruence` (similar and congruent triangles, the parallel-line case of the intercept theorem) | N32 the intercept theorem in its two-transversal form |
| `coordinates_vectors` | none | S4 | `vectors` (columns, multiples, combinations, parallel, collinear, position vectors), `transformations` (translation, half turn) | N33 coordinates in a frame (O, I, J) that is not at right angles; N69 AB = CD exactly when AC = BD; N70 which transformations keep equal vectors equal |
| `angles_radians` | S5 | S5 | `trigonometry` (exact values) | N34 degrees to radians and back; N35 exact values in radians |
| `unit_circle_trigonometry` | none | S5 | `trigonometry` (both solutions of sin x = k in 0° to 360°) | N36 associated and supplementary angles; N37 sin² + cos² = 1; N38 trig equations on ℝ (and quadratic in sin or cos); N39 addition and double-angle formulas with numbers |
| `sine_cosine_rules` | none | S5 | `trigonometry` (sine rule, cosine rule, ½ab·sin C) | N71 the proof of the sine or cosine rule, steps in order |
| `vectors_2d` | none | S5 | `vectors` (magnitude, parallel) | N40 components in a basis, linear independence; N41 the scalar product; N42 orthogonality and the angle between two vectors |
| `solid_geometry` | S5 | S5 | `pythagoras` (space diagonals, the cone's slant), `trigonometry` (3D), plus for 4P `mensuration` (surface areas and volumes) and `similarity_congruence` (volume factor) | N64 lengths in a pyramid or a cone from a plane section; the surface area of a pyramid (4P) |

### Statistics and probability

| Topic | 4P | 6P | Reuse | New |
|---|---|---|---|---|
| `data_collection` | S4 | S4 | none | N43 levels of measurement; N44 a misleading graph or claim; N45 Simpson's paradox (6P) |
| `organising_data` | S4 | S4 | `statistics` (frequency tables, stem and leaf, two-way tables), `probability` (relative frequency) | N46 relative and cumulative frequency columns (N59, percentage points against per cent, is retired: a suggested context only) |
| `averages_spread` | S4 | S4 | `statistics` (mean, median, mode, quartiles, range, IQR, from lists and tables) | N47 what one extreme value does to the mean, median and mode |
| `statistical_charts` | S4 | S4 | `statistics` (pie, bar, histogram, frequency density for 6P, cumulative frequency, box plot, comparing two sets) | N61 a histogram with equal class widths (GCSE histograms all use frequency density). Both syllabuses say cumulative frequency polygon: the GCSE drawing already joins its points with straight lines, and the wording says polygon (section 5) |
| `probability` | S4 | S4 | `probability` (sample spaces, Venn, trees of at most three stages, complementary, mutually exclusive, independent, experimental and theoretical) | none |
| `conditional_probability` | S5 | S5 | `probability` (the addition rule, conditional probability from trees, Venn diagrams and two-way tables, independence) | N48 P(A∩B) = P(A)·P(B) as a test |
| `sampling_inference` | S5 | S5 | `statistics` (a proportion from a sample) | N49 bias (both; leading questions and exhaustive answers 4P); N50 stratified sampling (4P); N51 sample variation from simulated samples; N52 the enquiry cycle (6P) and what a sample can claim |
| `standard_deviation` | S5 | S5 | `statistics` (comparing distributions) | N53 the standard deviation of up to six values (population and sample); N54 mean ± 1, 2 or 3 standard deviations (4P); N55 a linear change of the data (6P); N65 two data sets compared by mean and standard deviation |

**GCSE content not offered** (it stays in GCSE): bearings, sequences (6P's Σ notation is N2), algebraic proof, compound measures, constructions and loci other than the ladder's midpoint, circle theorems beyond the semicircle and tangent, the equation of a circle, simplifying algebraic fractions (6P keeps equations with fractions), composite and inverse functions, iteration and change of sign, bounds and error intervals, scatter graphs and correlation, time series, frequency polygons, capture-recapture, linear and quadratic inequalities as their own kind, circle-and-line and hyperbola-and-line simultaneous equations, imperial units and conversion graphs. In all, 518 of the 1172 GCSE practice slots are not reused, 163 of them in the four topics left out whole (bearings, sequences, compound measures, algebraic proof); the reuse list ends with them by topic. Material from S1 to S3 (order of operations, angle facts, reflections and rotations, area and perimeter) is offered only through `calculations` and as review, not as a course topic.

**Coverage today** (measured in Phase 0). Of the 159 syllabus lines, 64 are served by GCSE slots alone, 77 by GCSE slots and a new kind, and 18 by new kinds only (variables and parameters, Σ and Δ, data collection, the equal-width histogram, Pascal's triangle for 4P, algorithms, surveys and sampling, the standard deviation, logarithms, oriented angles). 654 GCSE practice slots are reused (4P 476, 6P 609) and 386 of the 822 MCQ entries. S4 is mostly served; S5 about half; 6P S5 least.

---

## 4. New question kinds (65: N1 to N71 and N8b, less N18, N30, N59, N60, N62, N63, N68; in section 3)

The list with each kind's courses is `NEW_KINDS` in the map. Phase 0 added N56 to N71 for lines no GCSE slot serves (N60, N62 and N63 were folded into N47, N5 and N15 before use; N68, the sliding ladder, was dropped when a GCSE loci slot turned out to serve it) and retired N18. The printed check retired N30 and N59 as well: like N18, they are suggested contexts of the final column, not content (section 11).

Each is written to the standard of the GCSE variety plan: computed answers recorded with `record()` and re-solved by an independent solver, multiple-choice distractors that are computed slips with a verified note, and an explanation pupils can follow. Definition and method items (as built in Phase 2: N11, N43, N66, N67) are flagged concept and kept to one slot per band, as in GCSE; N1 and N10 turned out computable and are re-solved. Typed-answer hint rules for the new kinds are not written yet (section 13). Where the syllabus says "with technology" the question gives the table, graph or output the technology would show and asks for the reading or the decision (the app has no CAS).

As built: generators in `generators/eursc/maths_kinds_algebra.py`, `_geometry.py` and `_stats.py` (registered through `generators/eursc/maths_kinds.py`), drawings in `generators/eursc/maths_drawings.py`, solvers in `scripts/gcse_verify/solvers_eursc_maths.py`, notes in `generators/shared/mcq_notes.py` and their slips in `scripts/gcse_verify/mcq_notes.py`.

---

## 5. European School wording (decision M2)

**Rule.** The same generator writes GCSE wording for GCSE pupils and European School wording for European School pupils. GCSE output stays byte for byte the same.

**How (as built in Phase 1).** The plan first had helpers called inside the GCSE generators. Phase 1 rewords the finished problem instead: `generators/shared/conventions.py` (`eursc_value`) runs on every European School problem after the GCSE code has generated it, and on nothing else, so no GCSE generator file changes and GCSE output cannot move. Only text changes; numbers, keys and records do not.

| GCSE | European School | Where |
|---|---|---|
| £12.50, "pounds", "pence", "penny" | €12.50, "euros", "cents", "cent" | every question |
| standard form | scientific notation | every question |
| BIDMAS | the order of operations | every question |
| Year 10, Year 11 | S4, S5 | every question |
| "At GCSE, ..." | (dropped) | every question |
| y = mx + c, the intercept c | y = mx + p, p | rule `line_p`, on the six line slots named in `SLOT_RULES` |
| a price "45p" | 45 cents | rule `pence`, on the two slots named in `SLOT_RULES` |
| cumulative frequency curve (ogive) | cumulative frequency polygon | every question (printed check, section 11: both syllabuses say polygon, and the GCSE drawing joins its points with straight lines) |

Option texts are reworded with their notes' keys; a note's text is reworded where it is shown (`option_notes.picked_note`), and a named slip or hint ladder where the answer check returns it. The European School's own kinds (Phase 2) are written in European School wording and pass through the same rewording and the same scan.

"Standard form" never appears in European School text: the syllabuses say scientific notation, and the GCSE phrase would mislead. "At GCSE" in a solution goes too.

Imperial units (miles, pounds as a mass, inches) are not converted: slots that use them are left out of the European School pools (`EXCLUDED` in the map, with an exchange rate from pounds and a bank item about the letters of BIDMAS). In generated questions (12 runs per slot) imperial units show in four GCSE slots only, and one of them is reused (a taxi fare per mile, `simultaneous_equations/gcse_sim_equal_cost`).

**Scope in the reused slots (Phase 0, 12 runs per slot):** 57 practice slots and 16 MCQ entries: money in pounds 32 slots and 10 MCQ entries, "standard form" 7 and 3, y = mx + c 6, BIDMAS 6 and 3, Year 10 or 11 in a two-way table 5, imperial 1, "At GCSE" 1. Each is marked ⚑ in the reuse list. **Scope in the source, measured on `d9596df`:** "£" on 227 lines in 14 GCSE generator files, "pence" or a price in p on 22 lines, "standard form" on 21 lines (one file), "y = mx + c" on 26 lines in 8 files, imperial units on 42 lines in 11 files. Notes and hint messages: `mcq.sf_front_number` (standard form) and three typed-answer rule messages that say pence or pounds (`lin.cost_not_divided`, `int.compound_for_simple`, `int.difference_missed`) get European wording through the same helper.

**Checker and hints.** `answer_units` reads euros and, since Phase 1, cents ("cent", "cents"): a European School money question accepts "€12.50" and refuses "£12.50"; one in cents accepts "29 cents" and refuses "29p" (tested in the European School maths smoke). The hint diagnosis and the option notes are keyed by record family; the answer check passes the GCSE topic the question came from (`problem['source_topic']`), so they work unchanged for reused slots.

**Proof.** (1) GCSE: a per-slot hash of every GCSE practice and MCQ slot, 3 seeds, against the tree before the change, must be identical (done in Phase 1, section 12). (2) European School: a scan of every generated question, solution, hint, option and note fails on "£", "pence", "penny", "standard form", "mx + c", "miles", "BIDMAS", "GCSE". (3) The European School problems are verified like GCSE ones (section 7), so a key that depended on the wording is caught.

---

## 6. The course switch and the platform

**Registry.** `TOPICS['eursc']['maths']` in `topic_registry.py`, one entry per topic of section 3:

```python
"pascal_binomial": {
    "name": "Pascal's Triangle and Expansions",
    "courses": ("4p", "6p"),
    "placement": {"4p": "s5", "6p": "s4"},      # the year depends on the course
    "unit_name": "Algebra",
    "syllabus_ref": {"4p": "S5 Algebra: Pascal's triangle", "6p": "S4 Algebra: Polynomials"},
    "order": 8,
    "func": eursc_maths_pascal_binomial,
    "variants_func": eursc_maths_pascal_binomial_variants,
}
```

**Course-tagged slots.** A topic that both courses share builds its bands from slots tagged `4p`, `6p` or both; the 6P-only parts of a shared block (conjugate denominators, frequency density, the quadratic formula) are tagged `6p`. As built, each course's pools are those its own lines name (`generators/eursc/maths_pools.py`, generated from the map), so a 6P-only slot cannot reach a 4P pool. The generator reads the course from `generators/eursc/maths_course.py`: a context variable (`course('4p')`, the same pattern as `whole_pool()`) where code sets it, otherwise the pupil's choice through a resolver the app registers (the session, then their settings), otherwise 6P, logged (decision M3). So the practice page, the generator page, the Quick Test and the lesson quiz follow the pupil's course without code of their own. Set work names the course in its topic picker (`eursc:maths:<topic>:4p`) and generates inside `course()`; the frozen questions are that course's, so the course is not stored as a column.

**Track and topics page.**

* `app._welcome_tracks` builds the key from level and year (`eursc_s1`); for maths it becomes level, subject, year and course (`eursc_maths_s4_6p`), labelled "European School S4 Mathematics (6 periods)"; the science keys stay as they are, so stored choices still resolve.
* `YEAR_LABELS` gains `s4` and `s5`.
* `templates/topics.html`: the European School maths group gets a 4P/6P switch beside its year and unit headings (Algebra, Geometry, Statistics and probability), remembered per pupil in their settings (`guide_json.maths_course`, beside the welcome keys) and shown as the course's own topic list. Topics of the other course are hidden, not greyed. As built it is a small form (`templates/partials/maths_course.html`), no script; the same question and switch show on the topic page and the generator page.
* `GENERATOR_LAUNCH_PATHS` gains `('eursc', 'maths')`.

**Features that are GCSE maths only today and must also cover `eursc/maths`:** the named-slip hint on a wrong answer (`app.py` answer check, `misconceptions.py` lines 1494 and 2097), the whole-pool Quick Test and set work (`whole_pool.py`) and the lesson-quiz kind check (`lesson_quiz.uses_kind_check`). The question of the day leaves out every `eursc` topic (`models/qotd.py`); keep it so until both S4 courses are complete (decision M6).

**Lessons.** Until Phase 5, `/topic/eursc/maths/<slug>` showed `templates/eursc_maths_topic.html`: the topic's syllabus lines for the pupil's course and the ways to practise it (it stays as the fallback for a topic with no lesson). Phase 5 writes one lesson page per topic, `templates/eursc_maths_<slug>_lesson.html`, written for the European School course (no GCSE references), with a 6P section where the course adds content. GCSE lesson pages are not reused as they are (they are written for GCSE and its notation).

**Badges and progress** follow from the registry (topic master per topic, subject completion per course list: `topic_status.course_slug_groups`) and need only labels.

---

## 7. Verification

* The GCSE verification harness reads `TOPICS['gcse']['maths']`; it becomes a list of (level, subject) pairs so `eursc/maths` runs through the same engine, coverage, variety and quiz checks, for **both courses**. As built in Phase 1: `scripts/gcse_verify/eursc_harness.py` enumerates the European School slots of both courses and generates each one beside its GCSE twin (same seed), and `scripts/test_eursc_maths_smoke.py` runs the GCSE engine on both. The variety, coverage and quiz ratchets for European School bands come with the floors in Phase 2.
* Reused slots keep their records and solvers. New kinds get solvers (section 4).
* The same targets as GCSE: every practice slot re-solved; at least 8 multiple-choice kinds per band wherever the syllabus block is large enough (smaller blocks such as `simultaneous_equations` get a reviewed lower floor); 60% of new distractors with a verified note; no repeated kind in a lesson quiz where the topic has ten kinds or more.
* A syllabus coverage check, built in Phase 0: `scripts/test_eursc_maths_syllabus_smoke.py` fails if a line is served by nothing, a reference names no slot, a topic's year or a kind's course disagrees with the lines, or the reuse list is stale. Phase 1 adds the other direction: every European School slot names the line it serves.
* The wording proof of section 5 and a course-leak check (no 6P-only slot in a 4P pool).

---

## 8. Phases

| Phase | Content | Done when |
|---|---|---|
| 0 | Check section 3 against the printed syllabuses; the slot-by-slot reuse list; flag reused slots that use imperial units, UK contexts or a technology step the app cannot show | every syllabus line mapped to slots or to a numbered new kind (done 2026-11-14, section 11); M3 to M8 decided (done 2026-11-14); the printed-page check (done 2026-11-15, section 11) |
| 1 | Platform: registry, course and convention context variables, the switch and tracks, labels, the gates of section 6, the generalised verification harness; the S4 topics of both courses built by **reuse only**, in European School wording | GCSE byte-identical; every S4 reused slot re-solved under both courses; the wording scan clean; full suite passes (done 2026-11-14, section 12) |
| 2 | S4 new kinds: N1 to N4, N8, N8b, N9 to N12, N13 and N15 (6P), N31 to N33, N43 to N47, N56 to N58, N61, N66, N67, N69, N70 | every S4 band at its floor; notes and hints as section 7 (done 2026-11-15, section 13; typed-answer hint rules for the new kinds deferred) |
| 3 | S5 for both courses: reuse, then N5 to N7, N13 to N16 (4P), N20 to N22, N26 to N29, N34, N35, N48 to N54, N64, N65 | every S5 band of 4P at its floor (done 2026-11-15, section 14; the 6P S5 bands of the topics that wait for a Phase 4 kind are below it) |
| 4 | 6P-only S5: N17, N19, N23 to N25, N36 to N42, N55, N71 | every 6P band at its floor (done 2026-11-15, section 15; N71b added) |
| 5 | Lesson pages, S4 then S5 | one page per topic, checked by the lesson smokes (done 2026-11-15, section 16) |
| 6 | Independent review of the whole option; the question-of-the-day decision | review findings fixed; M6 decided (done 2026-11-15, section 17) |

Each phase ends with the full suite and a drift report (GCSE outputs unchanged; any European School slot whose output moved, with the reason).

---

## 9. Decisions M3 to M8

All six were taken as recommended (David, 2026-11-14).

| # | Question | Decision |
|---|---|---|
| M3 | Course when a pupil has not chosen one | Ask once on the first European School maths page (4P or 6P, with one line on each), remember it; until then show 6P |
| M4 | Topics whose year differs by course (Pascal, scientific notation, power equations) | Show them under the course's own year |
| M5 | Lesson pages for shared topics | One page with a 6P section, not two pages |
| M6 | Question of the day | Keep European School topics out until both S4 courses are complete, then include maths (done in Phase 6, section 17: from 2026-11-16, the topics both courses share, written for 4P; replaced the same day, at David's request, by a question from each pupil's own course and year, section 18) |
| M7 | Language sections | English only for now; the decimal comma and other languages are a later step |
| M8 | S1 to S3 maths | Out of scope; the course key leaves room for it (`eursc_maths_s3`) |

---

## 10. Risks

* **The wording change touches many GCSE files.** The byte-identity check of section 5 is the guard; it runs in the verification smoke from Phase 1 on.
* **A missing course context.** An entry point that forgets to set it would fall back to 6P; each entry point gets a test, and the fallback is logged.
* **Syllabus text read from extracts.** Every row is checked against the printed PDFs before Phase 1 builds on it; 12 lines carry a `check` note in the map.
* **Sampled wording flags.** Phase 0 flags a slot when one of 12 generated questions shows GCSE wording; a rarer branch can be missed. Phase 1's wording scan (section 5) covers every generated output.
* **Technology-based items.** Where the syllabus expects GeoGebra, a spreadsheet or CAS, the question gives the output and asks for the reading; the lesson pages say which tool the class would use.
* **Size.** 33 topics and 67 new kinds is larger than one GCSE variety phase; Phases 2 to 4 can each be split by domain.

---

## 11. Phase 0 build notes (2026-11-14)

**Built** (nothing committed):

* `generators/eursc/maths_syllabus.py`, the map. 159 syllabus lines (4P S4 51, 4P S5 31, 6P S4 48, 6P S5 29), each with its topic, the GCSE references that serve it (by record family, by slot function, or by a pattern on bank MCQ questions, with exclusions), its new kinds, and notes on limits, technology and what to check on the printed page. Also the 33 topic placements, the 67 new kinds with their courses, and the wording flags. Pure data: Phase 1 builds the pools from it.
* `scripts/gcse_verify/eursc_syllabus.py`: generates every GCSE maths practice slot 12 times and every MCQ entry once, records families and wording flags, resolves each line to slots, checks the map and writes the list.
* `scripts/eursc_maths_reuse_map.py` (`--write`) and `docs/EURSC_MATHS_REUSE.md`: the slot-by-slot list, line by line, with GCSE tiers and ⚑ wording flags, then the GCSE slots no line reuses. Generated; deterministic.
* `scripts/test_eursc_maths_syllabus_smoke.py`: fails if a line is served by nothing, a reference names nothing, names a topic left out or uses a bank pattern on a topic with no bank, a topic's year disagrees with its lines, a new kind's courses disagree with the lines that use it, or the list is stale. About 8 seconds.

**Coverage.**

| Course | Year | Lines | GCSE slots only | Slots and new kinds | New kinds only | Practice slots | MCQ entries | Slots needing wording |
|---|---|---|---|---|---|---|---|---|
| 4P | S4 | 51 | 28 | 20 | 3 | 362 | 255 | 33 |
| 4P | S5 | 31 | 8 | 17 | 6 | 174 | 84 | 22 |
| 6P | S4 | 48 | 21 | 24 | 3 | 490 | 291 | 45 |
| 6P | S5 | 29 | 7 | 16 | 6 | 168 | 72 | 14 |

Across both courses 654 of the 1172 GCSE practice slots and 386 of the 822 MCQ entries (196 of the 340 bank items) are reused. A slot can serve lines in both courses, so the rows do not add up to these totals. Which reused slots go into which European School band is a Phase 1 decision; the list gives each slot's GCSE tiers to start from.

**Wording** (decision M2). 57 reused practice slots and 16 MCQ entries need the European School branch (numbers in section 5). The source count of imperial units (42 lines) overstates the output: in generated questions they show in four slots, one of them reused. Two flags were added in Phase 0: BIDMAS (six `bidmas` slots and three bank items say it) and "GCSE" (one vector solution says "At GCSE").

**Technology.** 15 lines expect a tool (CAS, a graphing tool, a spreadsheet, a simulation); each line's note says what the question shows instead.

**Corrections to the plan** (already applied above):

1. N4 is on both courses: 4P S4 lists √(a²) = |a| with the other radical rules.
2. 4P S4 puts the year 1 to 3 power rules in its roots block (`roots_surds`), and 4P S5 has a block "polynomials of order greater than 2" (values, adding and multiplying, (a ± b)³, expanding formulae), placed in `pascal_binomial` for 4P.
3. N15 is on both courses: 4P S5 has power relations and simple equations with one power; no GCSE slot sets ax² + bx = 0 on its own.
4. N27 and N30 are on both courses' lists. For N27 in 4P the two extracts disagree (learning objective or key context). (Printed check: N30 is retired, see below.)
5. One loci slot is reused, `constructions_loci/_cl_i3_ladder_midpoint` (the sliding ladder). Its GCSE solution argues with x² + y² = r²; the 6P argument is the median to the hypotenuse (N31). The rest of `constructions_loci` is not offered.
6. Every GCSE histogram uses frequency density; the equal-width histogram both courses ask for is N61.
7. Simplifying algebraic fractions and the equation of a circle are in neither syllabus; the map leaves them out (section 3).
8. N18 (sum and product of the roots) is in neither extract: retired unless the printed page lists it. (Printed check: a suggested context only; stays retired.)
9. New kinds N56 to N59, N61, N64 to N67 and N69 to N71 cover lines no slot serves: mental products by an identity, tan = sin/cos, what an enlargement keeps, percentage points, the equal-width histogram, pyramid and cone lengths, comparing by standard deviation, the division-by-zero fallacy, the proof that √2 is irrational, AB = CD exactly when AC = BD, transformations that keep equal vectors, and the proofs of the sine and cosine rules.
10. Whether 6P questions write conditional probability as P_B(A) is a Phase 1 wording decision.

**Printed check (2026-11-15).** Every line was checked against the printed tables of both PDFs on eursc.eu, read with the fetch tool (copies on other sites were found and not used). What the printed pages settle:

* **What is content.** The second column (content and learning objectives) is mandatory. The final column (key contexts, phenomena and activities) holds suggestions, marked with six icons: Activity, Cross-cutting concepts, Digital competence, Extension, History and Phenomenon; Extension is at the teacher's discretion. So nothing that appears only in the final column is a line or a kind.
* **Retired:** N18 (the sum and product of the roots, Viète), N30 (Heron's algorithm; it stays as one of the programs N29 traces) and N59 (percentage points): all three are final-column suggestions. 65 new kinds remain.
* **Kept as suggested contexts** a kind may use, not lines of their own: converting units on a proportion graph (4P S4, N8b) and the sliding ladder (6P S4 circles, served by the reused loci slot).
* **Limits confirmed:** the 4P row on polynomials in more than one variable has no learning objective of its own (recognised only); the 6P S4 averages are for non-categorical data only; graphs for several parameter values are given (4P S5, "with an appropriate technological tool").
* **Conditional probability.** The syllabus uses both P(A|B) and P_B(A); questions write P(A|B), the lesson shows both.
* **Wording.** Both syllabuses draw a cumulative frequency **polygon**; the GCSE drawing already joins its points with straight lines, so the wording rules now say polygon for "cumulative frequency curve" (section 5).

Every `check` note in the map is resolved into its line's limit or technology note; `check` stays for a later doubt. The reuse list and the pools were regenerated; the syllabus and European School maths smokes pass. Phase 0 is complete.

---

## 12. Phase 1 build notes (2026-11-14)

**Built** (nothing committed): European School maths S4 for both courses, by reuse only, on the platform.

* **Topics.** `generators/eursc/maths.py` builds each topic from its pools (`generators/eursc/maths_pools.py`, written from the map by `scripts/eursc_maths_reuse_map.py --write`) and registers it as `TOPICS['eursc']['maths']` with `courses`, `placement`, `syllabus_ref` per course, unit Algebra, Geometry or Statistics and probability. A question is the GCSE slot's, generated by the GCSE code, relabelled (`level`, `topic`, `topic_url`, `topic_name`, `course`, and `source_topic` for the hint rules) and reworded (section 5). A European School tier holds the GCSE slots of the same tier; an empty tier borrows the nearest one. A course gets a topic once its pool holds at least three different slots.
* **Registered:** 4P has 13 S4 topics (360 GCSE practice slots), 6P has 17 (488): the 13 shared ones plus powers and scientific notation, power functions and equations, circles, and coordinates and vectors. Waiting for their new kinds (Phase 2): collecting data (no slot), and 6P Pascal's triangle (one slot, a three-bracket expansion). Every topic has multiple choice in every tier. Borrowed tiers: 6P power equations foundational (practice and multiple choice) and 6P circles difficult (multiple choice). Thin difficult tiers (one to three slots of their own) in proportionality, polynomials, enlargement, organising data, averages and statistical charts are what Phase 2 raises to its floors.
* **Course.** `generators/eursc/maths_course.py` (section 6). The pupil's choice is kept in the session and in `guide_json.maths_course`; `POST /eursc/maths/course` sets it from the course question or the switch (`templates/partials/maths_course.html`), shown on the topics page, the topic page and the generator page. Welcome tracks `eursc_maths_s4_4p` and `eursc_maths_s4_6p` set the course too. Set work offers each topic per course ("Linear Models (4P)").
* **Topics page.** The European School maths group lists the pupil's course only, under S4 and its three units, numbered 1 to 13 (4P) or 1 to 17 (6P); before a choice it asks the course question (decision M3) and shows 6P. `/topic/eursc/maths/<slug>` shows the topic's syllabus lines for the course, Quick Test and Practise (`templates/eursc_maths_topic.html`, until the Phase 5 lessons).
* **Gates opened to European School maths:** the named slip and the hint ladder on a wrong answer (the GCSE topic's rules, the message reworded), the note on a picked option, the graded message on set work and quiz results, the whole-pool Quick Test and set work, and the lesson-quiz kind check. The question of the day still leaves European School topics out (decision M6). `GENERATOR_LAUNCH_PATHS` gains `('eursc', 'maths')`; `YEAR_LABELS` gains S4 and S5; the subject badges count a course's own topic list (`topic_status.course_slug_groups`).
* **Checker.** Cents are a currency unit (section 5).
* **Verification.** `scripts/gcse_verify/eursc_harness.py` and `scripts/test_eursc_maths_smoke.py` (about 10 seconds). On 3 runs of each of the 911 practice slots of both courses (2,733 questions), every European School question equals its GCSE twin reworded and relabelled (svg_kit's numbered drawing ids aside) and is re-solved by the GCSE engine, as the twin is; the records are read in the question's wording (a group named "Year 10 pupils" becomes "S4 pupils"). Of the 319 multiple-choice entries the bands serve, the 153 generators are re-solved on 2 runs each after rewording (306 runs) and 162 of 166 bank items by their specs (4 are pinned); the 630 positional slots build well-formed questions. The wording scan finds nothing; a wrong typed answer gets the GCSE twin's diagnosis; courses, tracks, set work, Quick Test, lesson quiz and the question of the day behave as above.
* **Solvers that read pounds from the question** now read euros too (five patterns in `solvers_algebra.py`, `solvers_variety_b.py`, `solvers_bank_algebra.py`); GCSE questions still say pounds, so nothing GCSE changes.

**GCSE unchanged.** A hash of every GCSE maths practice and MCQ slot (1,845 slots, 3 runs each, the problem and its records) taken before Phase 1 and again after it is identical.

**Changed from the plan:**

1. Wording by rewording the finished problem, not helpers inside the GCSE generators (section 5): no GCSE generator file changes. Two rules that would misfire on other questions run only on the slots that name them.
2. The course is read through a resolver, not set at each entry point; set work names it in the topic picker and does not store it (the frozen questions are the course's).
3. Three items are excluded (`EXCLUDED` in the map): the taxi fare per mile (imperial), the exchange rate from pounds, and the bank item that asks what a letter of BIDMAS stands for.
4. The variety, coverage and quiz ratchets for European School bands, and the reverse coverage check (each slot naming its line, true by construction since the pools are made from the lines), wait for Phase 2's floors.

**Done since:** the printed-page check of Phase 0 (section 11) and Phase 2 (section 13).


---

## 13. Phase 2 build notes (2026-11-15)

**Built** (nothing committed): the S4 new kinds of both courses, so every S4 band of a built topic is at its floor. 28 kinds are written (N1 to N4, N8, N8b, N9 to N13, N15, N31 to N33, N43 to N47, N56 to N58, N61, N66, N67, N69, N70) as 110 functions: 59 practice kinds, 50 multiple-choice generators and one set of concept items.

* **Where.** `generators/eursc/maths_kinds.py` is the registry: `@practice_kind`, `@mcq_kind` and `@concept_items` tag a function with its kind, its European School topic and the tiers it fits. A kind joins a (course, topic) only where a syllabus line of that course and topic names it (`line_courses`), so nothing leaks into the other course. The functions are in `maths_kinds_algebra.py`, `maths_kinds_geometry.py` and `maths_kinds_stats.py`, with helpers in `maths_kinds_common.py` and three drawings in `maths_drawings.py` (the graph of a direct or inverse proportion with a marked point, two lines cut by two parallels for the intercept theorem, a histogram with equal class widths and frequency on the vertical axis). Questions are written in European School wording from the start (y = mx + p, euros, ℕ ⊂ ℤ ⊂ ℚ ⊂ ℝ, the frame (O, I, J)).
* **Pools.** `generators/eursc/maths.py` adds the kinds to the pools beside the reused GCSE slots: a practice kind is a slot named `eursc.<function>.<tier letter>`, a multiple-choice generator joins the band's procedural entries, and concept items join its bank (kept to the band's last slot, as GCSE does). The kinds count toward `MIN_SLOTS`, so two topics are registered that Phase 1 left out: collecting data (both courses) and 6P Pascal's triangle. 4P has 14 S4 topics, 6P 19.
* **Verification.** Every computed kind records its inputs; `scripts/gcse_verify/solvers_eursc_maths.py` has 70 solvers written from the maths (no generator import). Answers are Fractions, rounded values, surds, or a `Pick` that tests the key or option text for sets of roots, lists, points, expressions and words. Every wrong option of a generator is a computed slip; 141 new notes (`mcq.es_*` in `generators/shared/mcq_notes.py`, linted as hint copy) and three GCSE ones are re-derived by slips in `scripts/gcse_verify/mcq_notes.py`.
* **Concept items**, exempt from re-solving: N11 (variable or parameter), N43 (levels of measurement, as a practice item and as multiple-choice items), N66 (the step of a false proof that divides by zero), N67 (the missing line of the proof that √2 is irrational). A band holds at most one.
* **Smoke.** `scripts/test_eursc_maths_smoke.py` gains: every native practice slot and generator re-solved on every run (concept items checked for structure), every note on a distractor verified and at least 60% of the distractors noted, the floors below, and every new kind of an S4 line of a built topic written (and no kind registered where no line names it). The multiple-choice notes smoke reads the three kind modules for note ids, so a note nothing uses still fails.

**Floors.** Every S4 band has at least **4 practice slots of its own** (reused and native, no borrowing) and at most one concept slot, and at least **4 multiple-choice kinds** (generators and computed bank items, concept items counted once). One reviewed lower floor: 6P powers and scientific notation, foundational, 2 kinds (line 6P S4 A10 is served by reuse only, and the GCSE foundational number band has two multiple-choice entries on it; Phase 3's N5 and N6 can be placed for 6P to raise it). The GCSE target of section 7, eight kinds per band, is met by the large blocks (calculations, linear models, right-angled triangles, probability, most of enlargement) and not by the small ones; they are the reviewed lower floor the section allows, and Phase 6 reviews them. Practice slots of the band's own (natives in brackets) / multiple-choice kinds, foundational · intermediate · difficult:

| Topic | 4P | 6P |
|---|---|---|
| `calculations` | 31 (1) / 29 · 29 (1) / 28 · 19 (0) / 25 | 32 (2) / 26 · 35 (4) / 28 · 29 (4) / 25 |
| `roots_surds` | 14 (1) / 9 · 16 (2) / 14 · 7 (1) / 9 | 11 (1) / 8 · 12 (2) / 9 · 13 (2) / 7 |
| `powers_scientific_notation` | — | 9 (0) / 2 · 11 (0) / 8 · 5 (0) / 5 |
| `proportionality` | 10 (3) / 5 · 8 (3) / 6 · 5 (3) / 4 | 10 (3) / 5 · 10 (3) / 6 · 7 (3) / 4 |
| `linear_models` | 28 (2) / 10 · 16 (3) / 9 · 8 (3) / 8 | 28 (2) / 10 · 19 (3) / 10 · 14 (3) / 11 |
| `simultaneous_equations` | 16 (0) / 6 · 18 (0) / 7 · 14 (0) / 7 | 16 (0) / 6 · 18 (0) / 7 · 14 (0) / 7 |
| `polynomials` | 8 (3) / 5 · 9 (3) / 8 · 5 (3) / 5 | 7 (2) / 5 · 8 (2) / 7 · 5 (2) / 4 |
| `pascal_binomial` | — | 4 (4) / 4 · 4 (4) / 4 · 4 (3) / 4 |
| `power_equations` | — | 4 (4) / 4 · 8 (5) / 6 · 8 (5) / 6 |
| `right_angled_triangles` | 20 (1) / 13 · 13 (1) / 14 · 9 (1) / 15 | 25 (3) / 14 · 15 (2) / 15 · 9 (1) / 16 |
| `circles` | — | 9 (2) / 4 · 11 (2) / 5 · 4 (2) / 4 |
| `enlargement` | 9 (3) / 4 · 10 (3) / 7 · 4 (2) / 6 | 13 (3) / 7 · 20 (3) / 10 · 11 (2) / 13 |
| `similar_triangles` | 8 (1) / 4 · 8 (2) / 5 · 10 (2) / 4 | 8 (1) / 4 · 8 (2) / 5 · 10 (2) / 4 |
| `coordinates_vectors` | — | 18 (2) / 6 · 14 (3) / 8 · 14 (3) / 5 |
| `data_collection` | 4 (4) / 4 · 5 (5) / 5 · 4 (4) / 5 | 4 (4) / 4 · 6 (6) / 6 · 5 (5) / 6 |
| `organising_data` | 7 (2) / 4 · 8 (3) / 6 · 6 (3) / 4 | 7 (2) / 4 · 8 (3) / 6 · 6 (3) / 4 |
| `averages_spread` | 8 (2) / 6 · 10 (3) / 5 · 6 (3) / 6 | 8 (2) / 6 · 10 (3) / 5 · 6 (3) / 6 |
| `statistical_charts` | 7 (4) / 5 · 12 (5) / 8 · 4 (3) / 8 | 6 (4) / 4 · 12 (5) / 7 · 6 (3) / 10 |
| `probability` | 15 (0) / 8 · 17 (0) / 8 · 11 (0) / 7 | 15 (0) / 8 · 17 (0) / 8 · 11 (0) / 7 |

No tier borrows any more: the borrowed tiers of Phase 1 (6P power equations foundational, 6P circles difficult) have their own slots.

**Checks run.** The European School maths smoke (default run, about 13 seconds): 228 native practice slots on 3 runs, 654 questions re-solved and 30 concept questions checked for structure; 205 native multiple-choice entries on 4 runs, 820 questions re-solved; 2,454 of their 2,460 distractors (99.8%) carry a note and every note is verified; 99 S4 bands at their floors; the 56 new kinds named by S4 lines of built topics all written. A wider scratch run (12 seeds per tier): 3,204 questions re-solved, 4,633 of 4,644 distractors noted and verified. The syllabus smoke, the multiple-choice notes smoke, the GCSE verification smoke (its independence check reads the new solver module: no `eval`, the expression readers are the existing safe ones) and the voice smoke (Appendix A of `docs/ZORP_CHARM.md` regenerated) pass; ruff clean; full suite 130 of 130. GCSE output is byte-identical: the per-slot hash of all 1,845 GCSE maths slots (3 runs each) equals the one taken before Phase 1.

**Changed from the plan:**

1. Concept items are N11, N43, N66 and N67 (the plan listed N1, N10, N11 and N43): exact against approximate (N1) and relation or function (N10) are re-solved.
2. **Typed-answer hint rules for the new kinds are deferred.** A wrong typed answer to a native question gets the generic diagnosis (the rules are keyed by GCSE topic and record family, and the new families have none yet). The multiple-choice notes are complete. Writing rules for the `es_*` families is a later phase (with Phase 3, or a hints phase of its own).
3. The multiple-choice floor is 4 kinds per band, with one reviewed lower floor, not 8 (above).
4. Two checks the plan put here wait: the variety ratchets of `scripts/gcse_verify/variety.py` (templates, strict kinds, queue repeats) and the lesson-quiz repeat check are not run on European School bands yet; the floors above count slots and kinds structurally.

**Notes for later phases.** `fixed()` in `maths_kinds_common.py` rounds a Fraction exactly, halves up: `rounding.fmt_dp` sends a Fraction through `format`, which rounds halves to even, so the new kinds use `fixed()`. Keys are exact or rounded as the question states; where a key would be a recurring decimal the generators redraw. A few distractors show a slip's value rounded to two places (the other town's rate, the real ratio beside a truncated axis); their notes are verified at the places shown.

---

## 14. Phase 3 build notes (2026-11-15)

**Built** (nothing committed): S5 for both courses. `generators/eursc/maths.py` builds S4 and S5 (`BUILT_YEARS`); 4P has 13 S5 topics (27 in all), 6P 13 (32 in all). Logarithms (6P) is not registered: its three kinds are Phase 4. The S5 tracks `eursc_maths_s5_4p` and `eursc_maths_s5_6p` come from the registry like the S4 ones.

* **Reuse first.** Every reused S5 slot of both courses (174 for 4P, 168 for 6P in the map) is its GCSE twin relabelled and reworded, and is re-solved exactly as the twin. Rewording found one gap: "to the nearest pound" became "to the nearest euro", which the rounding readers did not know, so two reused slots (a depreciation and a salary chain) lost their accuracy. `euro` joins the nearest-unit tables of `generators/shared/misconceptions.py` and `scripts/gcse_verify/core.py`; GCSE questions never say euro, so GCSE output does not move.
* **New kinds.** 24 kinds as 116 functions in `generators/eursc/maths_kinds_algebra_s5.py`, `_geometry_s5.py` and `_stats_s5.py`: 64 practice kinds (two of them concept items), 48 multiple-choice generators and two sets of concept items. N5 prefixes and calculator notation, N6 accuracy and precision (concept), N7 negative and fraction indices with the 4P index set, N13 for 4P, N14 (a ± b)³, N16 y = a(x − p)² + q, N20 growth factors, N21 linear or exponential from a table, N22 aˣ = k and the first year past a target, N26 and N27 periodic graphs and y = a·sin(bx) + d in degrees, N28 flowcharts, N29 programs (a repeat loop, a while loop, assignments, Heron's method), N34 degrees and radians, N35 exact values, N48 independent events, N49 bias (concept), N50 stratified sampling, N51 sample variation, N52 from a sample to the population, N53 the standard deviation, N54 mean ± k standard deviations, N64 lengths in a cone, a pyramid and a cuboid, N65 comparing two data sets. Two drawings join `maths_drawings.py`: a flowchart (a branch, or a loop back to a step) and the graph of y = a·sin(bx) + d or a·cos(bx) + d with its maximum, midline and minimum dashed.
* **One kind, two depths.** `Kind.courses` (and `maths_kinds.serves`) keeps a function to one course where the two syllabuses ask for different depths of the same kind: N13 for 4P is (x + 1)ⁿ only (the `*_x1` functions), and the general (a + b)ⁿ functions of Phase 2 are now 6P only; the general form of a quadratic from its vertex form (`n16_general`) is 6P only; the surface area of a pyramid (`n64_pyramid_surface`) is 4P only, since 6P has no surface areas in S5. N12 now joins Pascal's triangle as well as polynomials, and N44 sampling as well as collecting data, as their lines say.
* **Verification.** 55 new solvers in `scripts/gcse_verify/solvers_eursc_maths.py` (125 in all), written from the maths. Scientific notation is an `SF` atom (the typed `front|power` key and the option `a × 10^n` read alike), a power of ten a `Pw`, and a point, the line x = c, a move of a graph, a multiple of π, an exact value with a root and a statement about two classes are `Pick` tests. Four families are `problem=True` because a typed answer and an option of the same family are written differently (the vertex, the axis of symmetry, degrees to radians, exact values). 106 new notes (`mcq.es_*`, linted as hint copy; Appendix A of `docs/ZORP_CHARM.md` regenerated) and 127 slips. The multiple-choice notes smoke reads the three new modules.
* **Smoke.** The floors and the written-kinds check of `scripts/test_eursc_maths_smoke.py` now cover S5. `PHASE4_KINDS` lists the 14 kinds Phase 4 writes; the 6P S5 bands of a topic whose lines name one of them are counted but not held to the floor, and a Phase 4 kind that gets written must leave the list. The app check looks for the S5 tracks and keeps 6P-only topics off both 4P tracks.

**Floors.** Every 4P S5 band, and every 6P S5 band of a topic that waits for nothing, has at least 4 practice slots of its own and 4 multiple-choice kinds, with no borrowing. Four 6P topics wait for Phase 4 and sit below the floor: the unit circle (N36 to N39), the sine and cosine rules (N71), vectors (N40 to N42) and the standard deviation (N55); quadratic models also waits (N17, N19) but is above the floor by reuse. Two empty 6P foundational bands (the unit circle, the sine and cosine rules) borrow the nearest tier until then. Practice slots of the band's own (natives in brackets) / multiple-choice kinds, foundational · intermediate · difficult:

| Topic | 4P | 6P |
|---|---|---|
| `powers_scientific_notation` | 12 (3) / 5 · 15 (4) / 11 · 7 (4) / 7 | (S4) |
| `rational_indices` | 4 (4) / 4 · 4 (4) / 4 · 9 (4) / 6 | 4 (4) / 4 · 4 (4) / 4 · 9 (4) / 6 |
| `pascal_binomial` | 14 (8) / 10 · 13 (8) / 12 · 9 (7) / 10 | (S4) |
| `power_equations` | 4 (4) / 4 · 6 (5) / 6 · 10 (5) / 6 | (S4) |
| `quadratic_models` | 6 (3) / 4 · 9 (5) / 5 · 10 (4) / 6 | 21 (3) / 14 · 28 (5) / 18 · 45 (5) / 17 |
| `exponential_models` | 6 (6) / 4 · 9 (8) / 6 · 16 (8) / 9 | 6 (6) / 4 · 9 (8) / 6 · 16 (8) / 9 |
| `periodic_models` | 5 (5) / 4 · 8 (6) / 4 · 6 (5) / 4 | 5 (5) / 4 · 8 (6) / 4 · 5 (5) / 4 |
| `algorithms` | 4 (4) / 4 · 6 (6) / 6 · 6 (6) / 6 | 4 (4) / 4 · 6 (6) / 6 · 6 (6) / 6 |
| `angles_radians` | 5 (4) / 4 · 5 (4) / 5 · 5 (4) / 5 | 5 (4) / 4 · 5 (4) / 5 · 5 (4) / 5 |
| `unit_circle_trigonometry` | — | 0 / 1 · 1 (0) / 1 · 2 (0) / 1 (Phase 4) |
| `sine_cosine_rules` | — | 0 / 1 · 2 (0) / 1 · 6 (0) / 2 (Phase 4) |
| `vectors_2d` | — | 3 (0) / 1 · 7 (0) / 2 · 4 (0) / 4 (Phase 4) |
| `solid_geometry` | 12 (5) / 9 · 29 (6) / 12 · 29 (6) / 16 | 5 (5) / 4 · 8 (5) / 4 · 9 (5) / 6 |
| `conditional_probability` | 12 (2) / 7 · 16 (3) / 7 · 20 (3) / 6 | 9 (2) / 4 · 14 (3) / 5 · 19 (3) / 6 |
| `sampling_inference` | 14 (7) / 12 · 9 (7) / 8 · 7 (7) / 6 | 6 (5) / 4 · 5 (5) / 4 · 5 (5) / 4 |
| `standard_deviation` | 5 (5) / 4 · 8 (7) / 5 · 8 (8) / 5 | 3 (3) / 2 · 5 (4) / 3 · 7 (5) / 3 (Phase 4) |

The reviewed lower floor of Phase 2 stays: N5 and N6 are on 4P lines only, so they cannot raise 6P powers and scientific notation (S4, foundational).

**Checks run.** The European School maths smoke (default run, about 20 seconds): 1,260 reused practice slots and 3,780 questions re-solved as their twins; 573 native practice slots, 1,662 questions re-solved and 57 concept questions checked; 481 native multiple-choice entries, 1,924 questions re-solved; 5,768 of their 5,772 distractors carry a note and every note is verified; 99 S4 and 63 S5 bands at their floors (15 6P S5 bands waiting); every one of the 106 mentions of a new kind on the S4 and S5 lines of built topics is written (11 more mentions wait for Phase 4). A ten-run smoke (12,600 reused and 5,540 native questions, 15,852 notes) and a scratch run of every native kind at 40 seeds per tier (24,000 questions, 33,429 notes) pass. The syllabus smoke, the multiple-choice notes smoke and the voice smoke pass; ruff clean; full suite 130 of 130. GCSE output is byte-identical: the per-slot hash of all 1,845 GCSE maths slots (3 runs each) equals the one taken before Phase 1.

**Changed from the plan:**

1. N13 is split by course rather than written twice (above), and three other functions are kept to one course.
2. The 6P S5 bands of four topics stay below the floor until Phase 4 writes their kinds (above); the plan's done-when asked only for 4P.
3. Typed-answer hint rules for the `es_*` families are still deferred (Phase 2, change 2).

**Notes for later phases.**

* The verification harness (`scripts/gcse_verify/harness.py`) walks a table of tuples row by row: `random.choice` over a list of tuples returns the run's row every time. A generator that redraws in a `while True` loop from such a table hangs on a row that never passes; the first N35 generator did. Draw the redraw loop from plain values, or take the distractors in order without a loop (as `n35_m_exact` now does).
* A distractor that shows as the key rounded to fewer places loses its note (`option_notes.attach`); `maths_kinds_common.notes_kept()` lets a generator redraw instead.
* A negative or zero option beside a positive key fails the option checks unless the question prints a minus sign before a digit (`options.ZERO_OK`); the generators make sure of one or keep the options positive (two Phase 2 generators, `n12_m_coefficient` and `n12_m_product_coeff`, needed the same guard on runs that had not come up before).
* The slips of `scripts/gcse_verify/mcq_notes.py` live in one module: a new helper must not reuse the name of an older one (an S5 `_es_base` briefly replaced the S4 one and broke the identity slips).

---

## 15. Phase 4 build notes (2026-11-15)

**Built** (nothing committed): the 6P-only S5 kinds, so every band of both courses, S4 and S5, is at its floor. 15 kinds as 61 functions (37 practice kinds, 24 multiple-choice generators) in `generators/eursc/maths_kinds_algebra_6p.py`, `_geometry_6p.py` and `_stats_6p.py`. With logarithms registered, 6P has 14 S5 topics (33 in all); 4P is unchanged (27).

* **Algebra.** N17 the factor theorem: f(a) to test a factor, whether a bracket is a factor, the missing coefficient k, the other two roots of a cubic once one is known, and which bracket is a factor (the cubic is built so that only one whole-number bracket divides it). N19 the sign of h = f·g with f and g linear: the zeros, the sign at a point and the interval where h is positive or negative from a sign table, and how many whole numbers make it negative. N23 to N25 logarithms with a whole-number base: a log from a power (whole, negative and fraction values), between which two whole numbers a log lies, the product, quotient and power rules, log equations, aˣ = b to two places, and a sum of two logs whose quadratic has a root that the original equation rules out.
* **Geometry.** N36 oriented angles and the associated angles of the unit circle (the answer given from one three-place value), N37 sin² x + cos² x = 1 in each quadrant, N38 sin x, cos x or tan x equal to an exact value on [0°, 360°) and the number of solutions of a quadratic in sin x or cos x, N39 the double-angle and addition formulas with Pythagorean triples and the exact values of 15°, 75° and 105°; N40 linear dependence, the missing component of a parallel vector and the coordinates in a basis, N41 the scalar product from components and from |u||v| cos θ, N42 the missing component of a perpendicular vector, the angle between two vectors and whether a basis is orthonormal.
* **N71 and the new N71b.** N71 is the proof of the area formula (foundational), the sine rule (intermediate) and the cosine rule (difficult), steps in order with two false steps in the bank (a `proof_steps` question, checked like the GCSE proofs against an independent model of each proof), and which step comes next. The GCSE slots that serve "use in triangles" are higher tier only, so the foundational band of the sine and cosine rules had nothing of its own; **N71b** (added to the map: 66 new kinds, `docs/EURSC_MATHS_REUSE.md` regenerated) is the area formula, the cosine rule for a side or an angle (whole-number triangles with 60° or 120° at the foundational tier) and the sine rule for a side, used once.
* **Statistics.** N55 a linear change of the data, y = ax + b: the new mean, the new standard deviation, and both (marks, temperatures in °F, values replaced by 100 − x).
* **Verification.** 41 new solvers (166 in all), 75 new notes and 79 slips. The answers are Fractions, rounded values, a `Pick` for a bracket that is a factor, an interval, a rule of logs, a set of angles or roots, an exact value with roots and a statement, and `Verdict`s for the ordered proof. The helpers of the slips module are named `_es6_*` this time, so none can replace an older one.
* **Smoke.** The waiting list of Phase 3 is gone: every S4 and S5 band of both courses is held to the floors, every topic the map places in a built year must be registered for that course, and every new kind of every S4 and S5 line must be written.

**Floors.** The 6P S5 bands, practice slots of their own (natives in brackets) / multiple-choice kinds, foundational · intermediate · difficult (the 4P bands are as in section 14):

| Topic | 6P |
|---|---|
| `rational_indices` | 4 (4) / 4 · 4 (4) / 4 · 9 (4) / 6 |
| `quadratic_models` | 25 (7) / 17 · 33 (10) / 21 · 52 (12) / 20 |
| `exponential_models` | 6 (6) / 4 · 9 (8) / 6 · 16 (8) / 9 |
| `logarithms` | 4 (4) / 4 · 5 (5) / 4 · 5 (5) / 5 |
| `periodic_models` | 5 (5) / 4 · 8 (6) / 4 · 5 (5) / 4 |
| `algorithms` | 4 (4) / 4 · 6 (6) / 6 · 6 (6) / 6 |
| `angles_radians` | 5 (4) / 4 · 5 (4) / 5 · 5 (4) / 5 |
| `unit_circle_trigonometry` | 5 (5) / 5 · 7 (6) / 7 · 8 (6) / 7 |
| `sine_cosine_rules` | 4 (4) / 5 · 7 (5) / 4 · 9 (3) / 6 |
| `vectors_2d` | 7 (4) / 4 · 14 (7) / 6 · 12 (8) / 8 |
| `solid_geometry` | 5 (5) / 4 · 8 (5) / 4 · 9 (5) / 6 |
| `conditional_probability` | 9 (2) / 4 · 14 (3) / 5 · 19 (3) / 6 |
| `sampling_inference` | 6 (5) / 4 · 5 (5) / 4 · 5 (5) / 4 |
| `standard_deviation` | 5 (5) / 4 · 7 (6) / 5 · 10 (8) / 5 |

No band borrows any more. The one reviewed lower floor (6P powers and scientific notation, S4, foundational, 2 multiple-choice kinds) stays: no 6P line of that topic names a new kind that could raise it.

**Checks run.** The European School maths smoke (default run, about 20 seconds): 1,257 reused practice slots and 3,771 questions re-solved as their twins (three fewer slots than Phase 3: the two foundational bands that borrowed now have their own); 658 native practice slots, 1,917 questions re-solved and 57 concept questions checked; 549 native multiple-choice entries, 2,196 questions re-solved; 6,583 of their 6,588 distractors carry a note and every note is verified; 99 S4 and 81 S5 bands at their floors; all 121 mentions of a new kind on S4 and S5 lines written. A ten-run smoke (12,570 reused and 6,390 native questions, 18,099 notes) and a scratch run of every native kind at 40 seeds per tier (30,120 questions, 41,589 notes) pass. The syllabus smoke, the multiple-choice notes smoke and the voice smoke (Appendix A regenerated) pass; ruff clean; full suite 130 of 130. GCSE output is byte-identical: the per-slot hash of all 1,845 GCSE maths slots (3 runs each) equals the one taken before Phase 1.

**Changed from the plan:**

1. N71b is new (above): the foundational band of the sine and cosine rules needed questions of its own, and the GCSE slots for using the rules are higher tier only.
2. Typed-answer hint rules for the `es_*` families are still deferred (Phase 2, change 2), now for all 287 native functions.

**Notes for later phases.** Inequalities are written in LaTeX (`\lt`, `\gt`), in the question and in the options: a bare < in the HTML reads as the start of a tag to the verification's tag stripper (and so would hide part of an option). An option whose unit is not plain letters (cm²) is not read as a number by the slip reader, so the area options print the number only and the question names the unit.

---

## 16. Phase 5 build notes (2026-11-15)

**Built** (nothing committed): one lesson page for each of the 33 topics, `templates/eursc_maths_<slug>_lesson.html`, S4 (19) then S5 (14), written for the European School course: no GCSE references, the European School's names and notation (y = mx + p, scientific notation, cumulative frequency polygon, Ω, P(A|B) beside P_B(A)), and the tool a class would use where the syllabus expects technology (GeoGebra and its CAS, a spreadsheet, the calculator's modes). 164 Quick Checks in all, 4 to 8 sections a lesson, each section with a worked example where it fits and one Quick Check, and a quick reference at the end. 12 lessons carry diagrams, 14 in all (inline SVG with attributes only, no inline style; colours from `currentColor` so they follow the theme).

* **One page, two courses (decision M5).** A section that only one course studies carries `data-course="4p"` or `"6p"`, a 4P or 6P tag in its title, and `L.only('<course>')`, which prints "In the 6P course only." for a pupil of the other course; the section stays readable. A topic of one course only (the six 6P-only topics, such as logarithms and circles) says so once under the title for a pupil of the other course. The course switch sits under the title, as on the topics page.
* **Shared parts.** `templates/partials/eursc_maths_lesson.html`: `hero(summary)` (title, a pill per course with its year, the course switch, the one-course note, the Practice Quiz button), `only(course)` and `practise()` (the practice quiz and the topic's generator). The sections and Quick Checks are written in each lesson, so the lesson-unify smoke can count them in the source.
* **App.** `_lesson_render_spec` gives a European School maths lesson the topic context of `_eursc_maths_topic_context` (the pupil's course, the switch, the quiz flag), which now also lists `lesson_courses` (short name and year of each course that has the topic). No route, static file or script changed, so no cache bump.
* **Syllabus.** Every section names the syllabus lines it teaches (`data-syllabus`); together a lesson's sections cover every line of its topic in both courses.

**Checks.** New `scripts/test_eursc_maths_lessons_smoke.py`: every registered topic has its lesson and no lesson names another topic; the shared parts are used and there is no inline style; every section names valid lines of its topic, the sections cover them all, and a one-course section holds only that course's lines and says so; every section has a Quick Check with options A to D in order, four distinct options and no length give-away, the keys spread over the letters; no GCSE wording (`conventions.SCAN`), no talk about the lesson itself, balanced `\(` and `\)`; and, for a 4P pupil and a 6P pupil, every lesson renders with the switch, all its Quick Checks, the quiz and practise links, and the right number of other-course notes. `scripts/test_lesson_unify_smoke.py` passes on the new pages. Every formula of the 33 pages was typeset with the vendored MathJax with no error, and the diagrams were checked by eye. Every Quick Check key was checked again from a list of all 164.

**Changed from the plan:** nothing. The syllabus-lines panel of the Phase 1 topic page is not on the lessons: each section names its lines in the page source, and the practise links are kept.

---

## 17. Phase 6: the independent review and the question of the day (2026-11-15)

**Built** (nothing committed). Three reviewers who had not seen the build read the whole option against the plan:
- generators and verification: every native kind at 200 seeds per tier, with mutation tests of the solvers;
- the app, the platform, the lessons and the new question of the day;
- the fit with the two printed syllabuses and the wording of generated questions, read as a European School teacher would.

Between them they reported 52 issues, 17 of them major (a few were found by two reviewers). All are fixed except the four listed at the end. Reviewers' scripts are in `/tmp/claude-0/review_a`, `_b` and `_c` of the build session (not kept).

**The question of the day (decision M6).** *Replaced by section 18 before it was committed: the shared pool, `daily_question_paths`, `EURSC_MATHS_FROM` and the `qotd_questions` table are gone.*
- From 2026-11-16 the daily pool (`models/qotd.py`, `daily_question_paths`) also holds the 27 European School maths topics both courses study. The question is written for 4P, which every European School pupil of that year can answer, and is named "<topic> (European School maths)". The 6P-only topics stay out, because one question is shared by everyone.
- Days before 2026-11-16 keep their old pool. So does a day already answered before the release: if a day has answers but no stored question, it is generated from the old pool.
- European School science stays out, and friend challenges keep their topic list. On a European School day the buddy does not offer "Challenge a friend to today's topic", since that topic cannot be picked there.
- **Each day's question is now stored once** (`daily_question`, new table `qotd_questions`, created at start-up; not personal data). Before, the page, the API and the answer check each generated the day's question again. A cold build and a warm one, or two worker processes with different hash seeds, could give different questions. That happened on some days even for GCSE topics (statistics, graphical simultaneous equations), so a pupil could be marked against the key of a question they never saw. Storing the question fixes this for every topic.
- European School maths pools that are built lazily now leave the global random state as they found it (`_keeps_random` in `generators/eursc/maths.py`, and the slot probe).

**Platform.**
- `_safe_redirect_target` refuses a target with control characters or inner spaces (`/<tab>/evil.example` became `//evil.example`), and any target with a scheme or a host. The course switch checks CSRF before it reads `next`.
- A signed-in pupil's own setting decides the course. The session only copies it, so a shared computer no longer hands one pupil's course to the next.
- A visitor's choice is saved to a new account at sign-in when the account has none, and it is cleared at sign-out.
- A reroll after a course switch reports "Could not reroll this question" instead of a server error.

**Courses and years: content that reached the wrong pool**, removed in the map (`maths_syllabus.py`, pools regenerated). A new smoke check, `check_leaks`, keeps each item out.

| Course and topic | Removed | Why |
|---|---|---|
| 4P roots and surds | the conjugate bank item | 4p.s4.A09: division by √a only |
| 4P calculations | recurring decimals | 6P (N3) |
| 4P linear models | four algebraic-fraction equation slots | 6p.s4.A13 |
| 4P enlargement | the map-area and model-volume slots | 4P S5 |
| 4P periodic models | solving sin x = a | 6P |
| 4P angles and radians | sin² + cos² = 1 | 6P |
| 4P quadratic models | a slot that needs completing the square | 6P only |
| 4P exponential models | N22 "first year it is worth more than…" | an inequality, 6P |
| 6P solid geometry | the cone volume and surface-area slots | the map's own limit |
| 6P S4 power equations | factored-quadratic roots | S5 |
| 6P S4 coordinates and vectors | the length of a vector | S5 |
| S4 probability, both courses | the Venn conditional-probability slot | S5 |

Also:
- N57's difficult S4 tier now uses Pythagoras, not sin² + cos² = 1.
- The negative-bases slot moved from rational indices to calculations.

**Lessons.**
- Averages and spread: "adding or removing an extreme value" is now shared, since 4P practises it.
- Sampling: stratified sampling moved into a 4P section, and the shared section has its own Quick Check.
- Scientific notation: accuracy and precision moved into a 4P section. The prefix tables now run from femto to exa, as the 4P syllabus lists them.
- Rational indices: the shared sections keep to the 4P indices; −½ moved to the 6P section.
- Similar triangles and the sine rule now also show the questions' notation: O, A, B, A′, B′ for the intercept theorem, and the angle A for α.
- Diagram labels are drawn in the text colour, since coloured labels failed contrast in one theme or the other.
- The lessons now hold 166 Quick Checks.

**Questions and their verification.**
- N71, "Which step comes next?": a later step is a distractor only when it needs a step not yet shown. Four states had two right answers.
- N71, "put the proof in order": it now accepts every valid order (`after=`). The solver checks the stored prerequisites against its own model of each proof.
- N7: the index of a root, formula or unit is now read from the form shown. The solver used to echo the generator's table, and a mutation test showed it could not fail.
- N26: a drawing check reads the drawn wave, so a period or a height that disagrees with the question is caught.
- N6 accuracy and precision now has a solver.
- The harness lets native practice kinds draw real table rows; with three runs it used to see rows 0 to 2 only.
- Practice choice items are shuffled. Some had always been keyed A or always D.
- N71b's foundational multiple-choice questions use 30° (area) and whole-number 60°/120° triangles (cosine rule), as the plan says.
- N14 now also asks for the coefficient of x².
- Smaller fixes:
  - radians-to-degrees solution text;
  - "1x" in N27;
  - realistic heights in N51;
  - an N49 example whose answers overlapped;
  - five notes reworded to fit every question they serve;
  - y = d for the midline and x = h for the axis, since c is the phase.

**Wording.** These rewording rules now apply to European School questions; the GCSE output is unchanged:
- "cumulative frequency graph" becomes "polygon";
- "two-way table" becomes "contingency table";
- "turning point" becomes "vertex";
- a numbered ice-cream "flavours" list becomes goals scored;
- "\(a\) p each" and "\(a = 44\)p" become cents;
- y = −2x + c and "undo +c" become p.

`conventions.SCAN` also looks for "y = …x + c", ") p each" and "turning point". The SOH CAH TOA bank item is excluded.

**New questions for objectives that had none.** 12 functions in `generators/eursc/maths_kinds_review.py`, verified like the rest:
- N27: where y = sin(b(x − c)) crosses or peaks, and which way it moves;
- N26: the asymptote and the period of y = tan(bx);
- N38 (6P), in radians on ℝ: equations with a shifted argument such as cos(x + π/4) = −½, and how many solutions an interval holds;
- N37 (6P): a quadratic in sin x reached through sin² + cos² = 1;
- N7 (6P): any rational index m/n;
- N52 (6P): the phases of the enquiry cycle;
- the new N72 (both courses, S4): exhaustive and mutually exclusive events;
- N8: y = k/x near 0 and for large x;
- N31 (6P): tangent or secant from the distance to the centre.

N5 now uses pico, femto, peta and exa. That makes 298 native functions, 179 solvers and 67 new kinds.

**Not fixed, with the reason:**
1. Complements are still written A′, where the syllabus writes Ā, and a few reused questions write "P(French and German)" rather than P(A ∩ B). Rewording these in every question, option and answer check is a larger change than the notation is worth; both forms are read the same way.
2. 80 multi-tier functions still give the same question at every tier; N71b, the one the plan named, is fixed. Giving each its own tier ranges is content work for later.
3. `_keeps_random` restores the process-wide random state. Under threads it could rewind another request's sequence during a cold build. The app runs a request per worker, and stored daily questions no longer depend on it.
4. The set-work list shows the topic name without the course. The frozen questions carry it, but the list page does not read them.

**Checks.**
- The European School maths smoke covers the daily question, the course across sign-in and sign-out, the redirects and the leaks.
- The lessons smoke, the syllabus smoke, the notes smoke and the voice smoke (Appendix A regenerated) all pass.
- Every native kind passes at 30 seeds per tier (23,370 questions, 31,374 notes), and so do the reviewers' re-check scripts.
- The full suite passes, and GCSE output is byte-identical (per-slot hash of all 1,845 slots).

## 18. The question of the day per course (2026-11-16)

**Built** at David's request (not committed). Each pupil now answers a question from their own course, not one question for the whole site. David's answers: the welcome track decides, else recent practice; one leaderboard, each friend on their own question; European School science stays out; a pupil's year and the years before it.

**Tracks** (`models/qotd.py`, `daily_tracks`). GCSE Mathematics, GCSE Computer Science, A-Level Physics, and European School S4 and S5 Mathematics for each course. The keys are the welcome tracks' (`eursc_maths_s5_4p`). A European School track holds its course's topics of its year and of S4:

| Track | Topics |
|---|---|
| S4 4P | 14 |
| S4 6P | 19 |
| S5 4P | 27 (13 S5) |
| S5 6P | 33 (14 S5) |

An S5 track draws an S5 topic two days in three and an S4 topic on the third (`OWN_YEAR_SHARE`, David, 2026-11-16); within a year, topics are drawn evenly. European School science has no track.

**Which track** (`daily_track_for`):
1. the course picked with the switch on the Daily page (guide_json `daily_track`, `set_daily_track`, `POST /qotd/track`);
2. else the welcome track. A European School maths track follows the course the pupil takes now: switching to 6P on a topic page moves them to the 6P question of the same year;
3. else the subject practised most in the last 28 days (the home page's recent-practice events). For European School maths: the pupil's course, at the latest year among the topics practised;
4. else GCSE Mathematics.

A European School science pupil falls through to rules 3 and 4.

**Questions and answers.**
- A track's question is drawn as before: difficult, one topic a day from the track's list (on an S5 track, from S5 or S4 as above), seeded by the day and the track. European School questions are built in the track's course.
- It is stored once per day and track, in the new table `qotd_track_questions` (not personal data; section 17 explains why it is stored).
- An answer is saved with its track (new column `qotd_attempts.track`). The page form and the answer API send the track the question was shown for, so a switch in another tab cannot mark a pupil against another question.
- Once answered, the day keeps that question. A switch takes effect the next day, and the page says so.
- An answer saved before tracks (no track) keeps the old site-wide question (`get_daily_question`, the GCSE and A-level pool). So does a form shown before the release.

**Leaderboards** are unchanged: one board of the pupil and the friends they follow, each friend's result on their own course's question. The Daily page says so.

**Elsewhere.**
- The bot's feed card and the buddy's friend-challenge prompt read the pupil's own question. The buddy still offers no friend challenge on a European School question.
- `GET /api/v1/qotd/today` and the answer reply gain `track` and `track_label`. `POST /api/v1/qotd/today/answer` takes an optional `track`.

**Checks.**
- The European School maths smoke's daily checks are rewritten:
  - the tracks and their topics;
  - 40 days of each European School track: the course, the years, the viewer's course making no difference, and the wording scan; over a year, an S5 track's share of S5 topics;
  - the welcome track, the course switch and the Daily switch;
  - an answer marked on the form's track;
  - a science pupil's fallbacks;
  - one board across tracks;
  - an answer saved before tracks.
- The Phase E smoke compares the API with the default track's stored question.
