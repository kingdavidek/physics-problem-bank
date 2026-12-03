# European School mathematics, S6 and S7: question generators (plan)

**Status:** planned 2026-12-01 on the Phase 6 tree of `docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md` (the phase marked "Later" there). David took decisions G1 to G8 on 2026-12-01 (section 1) and approved the S7 map on 2026-12-02, with a first wave of one kind per section (section 6). Phase 1, the platform, is built (2026-12-02, section 7; full suite 137 of 137), and so are Phase 2a, the 129 first-wave kinds of S7 5P (2026-12-02, section 8; full suite 137 of 137), Phase 3a, the 63 first-wave kinds of S7 3P (2026-12-02, section 9; full suite 137 of 137), and Phases 2b and 3b, the 104 second-wave kinds of S7 (2026-12-02, section 10; full suite 136 of 137, the one failure fixed and the kinds smoke passing when run again), so all 296 S7 kinds of the map are built. Next: Phase 0b, the S6 map. The work up to the map is committed as `ca1799d` and Phases 1 and 2a as `d7c1de1`, both on the laptop (David pushes them); Phases 3a, 2b and 3b are committed together (2026-12-03, on the laptop; David pushes).

**Goal.** Practice for the 75 S6 and S7 lessons that does not run out. Each lesson's Practice Quiz, Quick Test and set work draw freshly generated questions (new numbers and contexts each time) at three tiers, checked to the standard of GCSE and S4/S5: every computed answer re-solved by an independent solver, every wrong option a computed slip with a note. The lessons' own banks stay in use beside them.

**Where we are.**
- 75 lessons (194 syllabus lines: S6 3P 54, S6 5P 63, S7 3P 39, S7 5P 38). Each is a topic `eursc/maths67/<slug>` whose generator serves the lesson's fixed bank (`generators/eursc/maths67.py`).
- The banks hold 1,639 multiple-choice questions: one Quick Check per section (they stay on the page) and 12 to 20 practice questions per lesson, 4 to 7 per tier. A pupil who does a lesson's Practice Quiz twice sees the same questions again, and there are no typed answers.
- S6 and S7 pupils get no question of the day, and keep none (G7).

---

## 1. Decisions (taken by David on 2026-12-01)

| # | Question | Decision |
|---|---|---|
| G1 | Order of work | **S7 first** (5P, then 3P), then S6 (5P, then 3P). S7 pupils revise for the pre-BAC and the BAC this school year |
| G2 | What a generator is | **A question kind written for a syllabus line**, to the S4/S5 standard: inputs drawn per tier, the answer computed and recorded, an independent solver works the answer out again from the question, wrong options computed from named slips. Bank questions are not turned into templates |
| G3 | Reuse | **Yes, where a GCSE or S4/S5 slot matches the line's level and notation**, through the European School wording layer S4/S5 already uses. Phase 0 lists every slot. Little fits S7 (section 6); most reuse will be in S6 |
| G4 | Answer formats | **Typed answers where the app can check them**, with new checkers (section 6 lists them: a complex number, an interval, a limit, a vector up to a multiple, a plane's equation), **multiple choice** for readings, methods and graphs |
| G5 | The GDC | **A question may ask for a value the GDC gives** (marked "GDC", answer to 3 significant figures, accepted within the rounding): pupils use their own calculator, as at the BAC. Other questions give the GDC's output and ask for the reading or the decision |
| G6 | The lesson banks | **Kept in the practice pool**, beside the generated kinds, so a quiz mixes both; a 10-question quiz is mostly generated. Quick Checks stay on the page |
| G7 | Question of the day | **S6 and S7 stay out of the question of the day.** No tracks are built |
| G8 | Graphs in questions | **Drawn by the generator as SVG** where the line is about reading or sketching a graph (functions, derivative graphs, distributions, scatter diagrams), as the S4/S5 drawings do |

---

## 2. What a lesson gets

- **Bands.** For each tier, the lesson's generated kinds and its bank's practice questions. A kind serves one or more tiers through its input ranges (S4/S5 practice).
- **Floors.** Every lesson has at least **5 generated kinds of its own**, and every band at least **3**, of which at least 2 are typed where the line allows it. A section of a lesson whose content no kind practises is listed in the phase notes.
- **Each kind is tagged** with its lesson, its syllabus lines and its tiers (`@practice_kind('K12', '5p_vector_product', 'fid', lines=('5p.s7.GE04',))`), and joins only the lesson whose lines name it. Each lesson belongs to one course, so nothing can leak from 5P into 3P.
- **Solutions and hints.** A step-by-step solution in the lesson's own words and notation (f′(x), ]a, b[, column vectors, ≈ with 3 significant figures), and the named-slip hint after a wrong answer, as GCSE gives it.
- **Size.** The floor is 75 lessons × 5 kinds, about 375. The S7 map (section 6) gives each S7 lesson 7 to 11 kinds, so that every section of the lesson is practised: 296 kinds for the 34 S7 lessons and 14 reused slots. S6 at the same rate would add about 350, with more reuse.

---

## 3. Verification

The S4/S5 harness (`scripts/gcse_verify/eursc_harness.py`) is extended to `eursc/maths67`:
- every kind at 200 seeds per tier, re-solved by `scripts/gcse_verify/solvers_eursc_maths67.py` (SymPy where it helps), with mutation tests: a solver must fail on a wrong key;
- wrong options: each one is the slip its note names, and none equals the key;
- the wording scan: European School conventions and the lessons' notation;
- a coverage smoke: every syllabus line is served by a kind or a reused slot, and no kind names a line of another course or year;
- the new answer checkers tested on correct, equivalent and wrong answers (2 + 3i and 3i + 2; ]−2, 3] and (−2, 3]);
- GCSE and S4/S5 outputs byte-identical after every phase (the reused slots run in European School wording only).

---

## 4. Phases

| Phase | Content | Done when |
|---|---|---|
| 0 | **The map**: each of the 194 lines gets its reused slots (with the rewording they need) or its numbered new kinds (K1, K2, …), lesson by lesson; the coverage smoke. 0a is S7 (written, section 6); 0b is S6, written before Phase 4 | David approves the list |
| 1 | **Platform**: the kinds registry and records (`maths67_kinds.py`), bands that mix kinds and bank questions, the new checkers (section 6), the gates GCSE maths has (named-slip hints, whole-pool Quick Test and set work, the lesson-quiz kind check), the harness. No question-of-the-day tracks (G7) | the smokes and the full suite pass; GCSE and S4/S5 unchanged (done 2026-12-02, section 7) |
| 2a | S7 5P, first wave: one kind per section, 129 kinds, and the 8 reused slots (can be split: analysis, then complex numbers and geometry, then statistics) | every section of every S7 5P lesson practised by its first-wave kind (done 2026-12-02, section 8) |
| 3a | S7 3P, first wave: 63 kinds and the 6 reused slots | every section of every S7 3P lesson practised by its first-wave kind (done 2026-12-02, section 9) |
| 2b, 3b | S7 second wave: the other 71 kinds for 5P and 33 for 3P | every S7 band at its floor (done 2026-12-02, section 10) |
| 4 | S6 5P kinds (27 lessons) | every S6 5P band at its floor |
| 5 | S6 3P kinds (14 lessons) | every S6 3P band at its floor |
| 6 | An independent review, as in Phase 6 of the lessons | findings fixed or listed |

Phases 2 to 5 follow G1, in the order 2a, 3a, 2b, 3b, then 4 and 5 (each S6 phase also in two waves). Each phase ends with the full suite and a drift report.

---

## 5. Risks

- **Size.** About 650 new kinds (296 for S7) is more than twice the S4/S5 work (about 300 kind functions). Each phase can be split by domain, and each lesson becomes better the moment its first kinds land, since the bank stays beside them. If the work must shrink, the map can keep every section and drop the second kind of a section first.
- **Typed expressions.** A derivative or a primitive can be written in many equivalent forms (e^x·x², x²e^x; ln|x| + C). The algebraic checker compares with SymPy; each kind's answer form is stated in the question ("give your answer in the form …"), and the checker is tested on the forms pupils write.
- **GDC values.** Rounding differs between calculators; the tolerance follows the significant figures asked.
- **Reuse.** A GCSE slot can carry GCSE notation or a level below the line (S6 5P asks for more than GCSE on functions and vectors). Phase 0 checks each reused slot against the line; the byte-identity check keeps GCSE as it is.
- **Graphs.** Generated SVG graphs must stay readable on a phone at 360 px, as the lesson explorers now are.

---

## 6. Phase 0a: the S7 map (2026-12-01)

**Built.**
- `generators/eursc/maths67_kinds_map.py`: every S7 lesson's kinds as data, one row each: K-number, name, the sections of the lesson it practises, its syllabus lines, its tiers, its answer format and what it asks. Then the reused slots, and the sections no kind practises (none).
- `scripts/eursc_maths67_kinds_map.py` writes the readable list, `docs/EURSC_MATHS_S6_S7_KINDS_MAP.md` (one table per lesson, with its lines, sections and band counts).
- `scripts/test_eursc_maths67_kinds_map_smoke.py`, the coverage smoke. It checks:
  - K-numbers in order;
  - every cited section exists, and every section is practised;
  - every line a kind names is one its lesson teaches, uses, goes back over or cites in a section, of the lesson's own course, and every line of the lesson is named;
  - the floors: at least 5 kinds of its own per lesson; per band at least 3, at least 2 typed, at most one concept kind;
  - every reused slot exists and serves the tiers given;
  - the readable list is up to date.

  Planted faults (a 3P line in a 5P kind, a dropped section, a thin band, a wrong number, a missing slot, a bad tier, a line from another lesson) each make it fail.

**Totals.**

| | Lessons | Kinds | Typed | Multiple choice | Reused slots |
|---|---|---|---|---|---|
| S7 5P | 23 | 200 | 165 | 35 | 8 |
| S7 3P | 11 | 96 | 74 | 22 | 6 |

- Each lesson has 7 to 11 kinds of its own.
- Each band has at least 3 kinds, 2 of them typed. The thinnest is the foundational band of `5p_integration_techniques`: 3 kinds, 2 typed.
- Graphs drawn as SVG (G8): 9 kinds, plus 4 reused scatter graphs.
- Questions marked GDC (G5): 22 kinds.

**Answer formats and checkers (G4).**
- Already in the app: exact numbers (`number`, `fraction`), rounded and GDC values (`number_estimate`), exact values and expressions (`algebraic`), multiples of π (`pi_multiple`).
- Extended in Phase 1: `vector` to three components, and `number_list` to exact values.
- New in Phase 1:
  - a point in 2D or 3D;
  - a complex number, with its form checked where the question asks for a + bi or r·e^{iθ};
  - an interval or union, in ]a, b] notation with (a, b] accepted;
  - a limit (a number, +∞ or −∞);
  - a direction or normal vector up to a non-zero multiple;
  - a plane's Cartesian equation up to a multiple.

  The plan had named two of these; the map needs six.
- A primitive is always fixed by a value (F(0) = 0, or a point), so the algebraic checker can compare it without "+ C".

**Reuse (G3).** Little of GCSE or S4/S5 fits S7. The S4/S5 trigonometry works in degrees, and its logarithm and sequence kinds sit below the S7 lines. The 14 slots are all at the foundational tier, except `n27_min`, which is intermediate:

| Slots | Used in |
|---|---|
| N20, growth factor and percentage (4 slots) | `3p_exponential_function`, `3p_exp_log_models`, `5p_arithmetic_geometric_sequences` |
| N54, the 68-95-99.7 rule (2 slots) | `3p_continuous_distributions`, `5p_normal_distribution` |
| N27, the greatest and least value of a·sin(bx) + d (`n27_min` is intermediate only) | `5p_trig_functions` |
| N35, exact values in radians, multiple choice | `5p_trig_functions` |
| N24, a log rule, multiple choice | `5p_exp_log_functions` |
| The GCSE scatter graphs (4 slots) | both bivariate lessons |

The wording each slot needs is listed beside it.

**Checked against the lessons.** Each kind was read against its lesson's text. Eight kinds asked for more than the lesson teaches and were brought back to what it covers:
- reading a graph of f′ was replaced by the range from the limits and the extreme value;
- tan x asymptotes instead of tan(ax + b);
- the odd-function integral and its area, with no even case;
- left and right rectangles, with no midpoint;
- the growth factor of K·e^{at}, instead of finding a from two values;
- roots of unity for n = 3, 4 and 6;
- volumes of revolution of lines in 3P;
- inverse normal tied to the section that teaches it.

The smoke caught one reused slot (`n27_min`) that has no foundational tier.

**David's answers (2026-12-02).**
- The list is approved.
- Build one kind per section first, then the rest. `WAVE1` in the map names the first-wave kind of each section: 192 for S7 (129 for 5P, 63 for 3P), with the 14 reused slots. Where a section has several kinds, the choice favours a typed answer and a kind that serves all three tiers. The other 104 kinds are the second wave. The smoke checks that the first wave has one kind per section and practises every section; the readable list marks each kind 1 or 2.
- In the first wave, every band has at least 3 kinds, 2 of them typed, except the foundational band of `3p_test_errors`: 2 kinds, both typed. That lesson has no foundational kind for sections 2 and 4. The lesson's bank questions fill the band until the second wave.
- Order (my reading of "then add the rest"): the S7 first wave (5P, then 3P), then the S7 second wave, then S6. S7 pupils sit the BAC this year, so S7 is finished before S6 begins.

**Next.**
- Phase 1, the platform: the kinds registry, mixed bands, the six new checkers and two extensions, the gates and the harness.
- Phase 0b (S6) before Phase 4.

---

## 7. Phase 1: the platform (2026-12-02)

**Answer checkers** (`generators/shared/answer_checkers_s67.py`, imported at the end of `answer_checkers.py`, so no GCSE or S4/S5 answer is graded differently):
- **Eleven checkers:**
  - `exact_value` (a decimal close to the value gets "give the exact value"; a terminating decimal of a rational key is accepted);
  - `rounded`, for answers rounded by hand and for GDC values: key `value|unit`, accepted within one unit of the last place, more digits accepted, too few gets a note on the accuracy;
  - `limit` (+∞, −∞ or a value);
  - `expression`, compared at sample points where the key is defined, so ln(2x) and ln 2 + ln x are the same; a "+ C" gets its own note, and `e^2x` gets "put the power in brackets";
  - `complex` (`|alg` or `|exp` asks for a form: r > 0 and θ in ]−π, π]);
  - `point`, `vector3` and `direction` (any non-zero multiple);
  - `exact_list` (any order; "x = 1 or x = 2" accepted);
  - `plane` (any non-zero multiple);
  - `interval` (]a, b], (a, b], ℝ, ℝ∖{1}, unions with ∪ or U, inequalities in x).
- **One parser for pupil text:**
  - it reads the usual signs: −, ×, π, √, ∞, superscripts, and a decimal comma;
  - it handles implicit multiplication (2x, xe^x, sin 2x, ln x) and splits glued names (ipi, xlnx, sinx);
  - it never runs Python: identifiers are whitelisted;
  - it refuses any tree too large to compute before SymPy evaluates it (9^9^9^9, (x+1)^9999).
- **Registration:** all eleven are SymPy types, so their keys are session-bound only.
- **Smoke:** `scripts/test_eursc_maths67_checkers_smoke.py` checks 82 answers in pupils' forms, 7 wrong-form notes and 220 hostile texts (none raises or is slow), and that the GCSE checkers are untouched.

**Answer rows.**
- One row for the eleven types (`free-response-row--s67`): a text box with the right keyboard and insert buttons for the symbols each type needs (√, π, e, ln, i, ∞, ∪, brackets).
- It is in the partial and in `site.js` (`S67_ROWS`); no new CSS.
- `site.js` is now `?v=42`, with a dated ledger line for its byte cap (+2,286 B).
- Set work keeps its plain text box, which these checkers read.

**Kinds registry** (`generators/eursc/maths67_kinds.py`):
- `@practice_kind('K3')` and `@mcq_kind('K25')` take the K-number and check the function against its map row: lesson, tiers, and mode against the answer format. A concept row registers with `concept=True`.
- Domain modules are listed in `MODULES` (since Phase 2a, four for S7 5P: `maths67_kinds_s7_5p_algebra`, `_analysis`, `_geometry` and `_stats`; since Phase 3a, two for S7 3P: `maths67_kinds_s7_3p_analysis` and `_stats`).
- The smoke checks that the functions of a K-number together serve every tier of its row.

**Bands** (`generators/eursc/maths67.py`):
- A lesson with kinds serves every kind of the tier and its reused slots (G3), plus one bank slot for every two kinds (G6). Each bank slot draws one of the tier's bank questions at random, so a quiz is mostly generated.
- Multiple-choice mode takes only the kinds whose questions have options.
- A band with no kind serves its bank exactly as before.
- Reused slots go through `_Reused`:
  - the S4/S5 exact values are called at their intermediate tier, so they are in radians;
  - "scatter graph" becomes "scatter diagram";
  - "bell-shaped" becomes "normally distributed".

**Gates**, as GCSE maths has them, now on for `maths67`:
- the lesson-quiz kind check;
- the whole-pool Quick Test and set work;
- named slips:
  - a typed kind lists its own slips on the problem (`answer_slips`, server-only);
  - a wrong answer that the checker accepts for exactly one slip gets that slip's note, in practice and in the graded results;
  - a wrong option gets its note: the kind's named slip (`k67.*` ids, texts in `generators/eursc/maths67_notes.py`), or the bank's own note, which the banks always had but practice never showed until now;
  - no GCSE rule runs on S6-S7 answers, and nothing is reworded.
- S6 and S7 stay out of the question of the day (G7): the smoke checks it.

**Verification.**
- `scripts/gcse_verify/solvers_eursc_maths67.py` re-solves every kind from its recorded inputs, written from the maths and importing no generator. It reads keys with `solvers_eursc67_read.py`, an eval-free recursive-descent reader (the GCSE independence rule forbids `sympify` and `parse_expr`), and also re-derives every typed slip (`TYPED_SLIPS`).
- `scripts/gcse_verify/mcq_notes_s67.py` registers the slips behind the S6-S7 option notes into `mcq_notes.SLIPS`, so `verify_option` checks them as it checks GCSE and S4/S5 notes.
- `core.split_key` reads the value of an S6-S7 key (`value|option`).
- `scripts/test_eursc_maths67_kinds_smoke.py` runs every kind at 200 seeds per tier. It checks labels, wording, the key accepted by its own checker, the re-solve, the slips and notes, and a mutation test (a wrong key must fail). Then the bands, the reused slots (re-solved by the GCSE or S4/S5 engine), the gates, and the app: practice, answer check with a slip's note, topic page, lesson quiz, Quick Test.

**Smokes updated.**
- `test_answer_check_smoke` now lists `answer_slips` among the server-only keys.
- The two `site.js` caps carry the new ledger line.
- The lessons smoke accepts a typed question in a Practice Quiz of a lesson with kinds, and follows the quiz's redirect.
- The lessons smoke caught one real repeat: K182's question was word for word the lesson's Quick Check, so it was reworded.

**Pilots** (first in `maths67_kinds_s7_5p.py`; Phase 2a moved them to their domain modules), written to prove the platform. All are first-wave kinds:
- K1, a complex sum, difference or product, with two named slips;
- K3, a modulus as an exact value, with two named slips;
- K25, compared growth, multiple choice with a noted slip;
- K56, a period as a multiple of π. With it, `5p_trig_functions` gains its three reused S4/S5 slots.
- K182, continuous or discrete, a concept question.

The smoke at 200 seeds per tier:
- 2,200 problems;
- 2,000 computed answers re-solved;
- 2,000 planted wrong keys caught;
- 2,638 typed slips and 400 option notes re-derived;
- 80 reused-slot problems verified.

Full suite: 137 of 137 smokes pass (the two new ones included); GCSE output unchanged (correctness and verification smokes), S4/S5 unchanged (its smoke, twins included).

---

## 8. Phase 2a: the S7 5P first wave (2026-12-02)

All 129 first-wave kinds of the 23 S7 5P lessons are written: the 124 new ones and the five pilots. Every lesson now serves one generated kind per section at each of its tiers, beside its reused slots and its bank.

**Modules.** One generator module per domain, each kind under its K-number:
- `generators/eursc/maths67_kinds_s7_5p_algebra.py`: 22 kinds (complex numbers, roots, sequences, sums of terms);
- `generators/eursc/maths67_kinds_s7_5p_analysis.py`: 66 kinds in 12 lessons (functions to improper integrals and volumes);
- `generators/eursc/maths67_kinds_s7_5p_geometry.py`: 22 kinds (lines, the vector product, planes, distances and angles);
- `generators/eursc/maths67_kinds_s7_5p_stats.py`: 19 kinds (bivariate data, continuous distributions, the normal distribution).

The pilot module `maths67_kinds_s7_5p.py` is gone. Shared helpers are in `generators/eursc/maths67_kinds_tools.py`: keys and TeX, angles, the exponential form, intervals and sets, rounded keys, and `chain()`, which writes a chain of equal expressions as separate formulas so that a phone can wrap it.

**Verification.** One solver module per domain:
- `scripts/gcse_verify/solvers_eursc67_algebra.py`, `_analysis.py`, `_geometry.py` and `_stats.py`;
- on top of `solvers_eursc_maths67.py` (tests for sets, functions, points, vectors and planes) and the reader `solvers_eursc67_read.py` (now also intervals, tuples and equations).

Each solver works the answer out by another route than its kind:
- limits by SymPy's `limit` on the rebuilt function;
- primitives and integrals by `integrate`;
- domains and signs from a sign table with a test value in each part;
- an inverse by composing it with f both ways;
- geometry with SymPy matrices; the line where two planes meet from two of its points, not from n₁ × n₂;
- normal probabilities from the error function;
- the solutions counted from a table of variations by rebuilding a cubic that fits the table.

**Named slips.** 167 notes in `maths67_notes.py`; 185 typed-slip rules re-derive the slip values. The slips behind option notes (parity, all the asymptotes, the bounds of an integral, two lines in space, the line of best fit) are in `mcq_notes_s67.py`.

**One drawn graph.** K174, the line of best fit, draws a scatter diagram with four numbered lines as SVG (decision G8). Its solver finds the line through G whose slope is near the least squares slope.

**The kinds smoke** at 200 seeds per tier, all 129 kinds:
- 65,000 problems: 64,800 computed answers re-solved (the rest are concept questions) and 64,798 planted wrong keys caught;
- 62,936 typed slips and 4,459 option notes re-derived;
- 160 reused-slot problems verified by the GCSE and S4/S5 engines.
- It takes about 22 minutes, most of it in the analysis solvers (SymPy limits and integrals).

New checks in the smoke:
- typed slips that are sets, functions or points (the slip's test is run on the value shown);
- a mutation for interval keys;
- a `<` before a letter inside `\( \)`, which the page would read as an HTML tag.

**Browser check.** 650 sample problems (every kind and tier, two seeds) were rendered with the site's MathJax at 390 px:
- no MathJax error;
- no formula wider than the screen;
- no sideways scroll.

**Found and fixed on the way.**
- The verification smoke bans `sympy.S` in solver modules: the interval reader used `sympy.S.Reals` (now `sympy.Reals`).
- Every module now parses under Python 3.11: three algebra lines and one geometry line had a backslash inside an f-string expression.
- `nsimplify` turned exact values such as −3 + 8 ln 2 into products of fractional powers: kinds now keep SymPy's exact result.
- The checkers' sample points now go up to 12.9 and down to −12.7, so `ln(x − 4)` has enough points where it is defined.
- Reading samples found display slips that the solvers had passed: a wrong factor in one solution (K89), a wrong reason for a rejected solution (K53), `1x` and `+0` forms, and three `<x` chains.

**Full suite:** 137 of 137 smokes pass. The first run failed the kinds smoke on two of 62,801 slips (a slip defined only for x < −3 had three sample points), so the sample points were extended and the kinds smoke, the checkers smoke and the answer-check smoke were run again.

**Next.** Phase 3a, the S7 3P first wave (63 kinds, 11 lessons), then the S7 second wave.

## 9. Phase 3a: the S7 3P first wave (2026-12-02)

All 63 first-wave kinds of the 11 S7 3P lessons are written. Every 3P lesson now serves one generated kind per section at each of its tiers, beside its reused slots and its bank.

**Modules.**
- `generators/eursc/maths67_kinds_s7_3p_analysis.py`: 41 kinds in 7 lessons (functions review, the exponential function, the natural logarithm, models, area approximation, integration and its applications);
- `generators/eursc/maths67_kinds_s7_3p_stats.py`: 22 kinds in 4 lessons (bivariate statistics, continuous distributions, hypothesis testing, test errors).

Where a 3P line asks for exactly the calculation of a 5P kind, the 3P kind serves the 5P generator: K248 (a definite integral of a polynomial), K249 (combining integrals), K250 (an area split at a zero), K263 (the mean point) and K273 (σ of the normal curve close to B(n, p)). K207, K209, K259, K268 and K276 are written for 3P but recorded in the 5P families, so the 5P solvers re-solve them.

**The 3P conventions**, from the lessons: GDC values to 3 significant figures; N(μ, σ²) written with σ² as a square, N(170, 8²); the five steps of a test with "accept H₀" or "reject H₀"; the correlation strong for |r| > 0.8, moderate from 0.5 to 0.8, weak below 0.5; the critical value of a test on a mean to 2 decimal places.

**Drawn graphs (decision G8).** K201 and K202 draw a function on a grid (its range, where it rises or falls, how many solutions f(x) = k has); K237 draws a speed-time graph made of straight pieces; K262 draws a scatter diagram.

**Verification.** Two solver modules, `scripts/gcse_verify/solvers_eursc67_3p_analysis.py` and `_3p_stats.py`, each working the answer out by another route than its kind:
- turning points and counts of solutions from the exact real roots of the polynomial;
- primitives, integrals and limits by SymPy;
- the time a model (power, rise to a limit, logistic) first reaches a value by bisection on the model itself;
- the area between two graphs by bisection for the meeting points and Simpson's rule;
- binomial tail probabilities summed exactly with fractions, and the critical value from its definition;
- inverse normal values by bisection on the error function, and the empirical rule from its three numbers;
- multiple-choice options read in words: the strength and direction of a correlation, what a slope or an intercept means, a pair of hypotheses, a conclusion (with "Accept H₀: this shows..." read as its own slip).

**Named slips.** 66 new notes (233 in `maths67_notes.py`) and 71 new typed-slip rules (256). The option slips for a primitive, a correlation, a slope or intercept reading, hypotheses and conclusions are in `mcq_notes_s67.py`.

**The kinds smoke** at 200 seeds per tier, the 63 kinds of the 11 3P lessons:
- 31,800 problems: 31,400 computed answers re-solved (the rest are concept questions) and 31,400 planted wrong keys caught;
- 26,630 typed slips and 9,000 option notes re-derived;
- 280 reused-slot problems verified by the GCSE and S4/S5 engines.
- It takes about 5 minutes; the whole kinds smoke (5P and 3P) about 28.

**Browser check.** 318 sample problems (every 3P kind and tier, two seeds) rendered with the site's MathJax at 390 px: no MathJax error, no formula wider than the screen, no sideways scroll (one two-tailed type 1 solution was split to get there).

**Found and fixed on the way.**
- A `<` in a question with HTML after it (a table) hides text from the presence check's tag stripper: such questions write `\lt` (as the S4/S5 kinds do).
- `e^{3x}` in an option flattens to `e^3x` in plain text, which reads as x·e³: the option readers put the power back in brackets.
- SymPy writes ³⁄₂x³ as `\frac{3 x^{3}}{2}`, which the plain-text reader cannot open: options write the number first, `\frac{3}{2}x^{3}`.
- A model solver that searched up to t = 10,000 overflowed on 1.2ᵗ: it now doubles its bracket from t = 1.
- A question that shows p₀ as a percentage (30 %) records the percentage, so that the presence check finds it.
- Reading samples: an estimate with centred rectangles of 12/x gave 1984/105 (reciprocals removed from the estimates), "x − (−1)" in a tangent, "μ + 1σ", a duplicated "= 4√2", a slip time below 0 (dropped), and one sentence on a domain that said the same thing twice.

**Full suite:** 137 of 137 smokes pass. In it the whole kinds smoke (5P and 3P, 192 kinds at 200 seeds per tier) re-solved 96,200 of 96,800 problems (the rest are concept questions), caught 96,194 planted wrong keys and re-derived 89,474 typed slips and 13,504 option notes; it takes about 30 minutes.

**Next.** The S7 second wave (the remaining 104 S7 kinds), then Phase 0b and S6.

## 10. Phases 2b and 3b: the S7 second wave (2026-12-02)

All 104 second-wave kinds of S7 are written: 71 for 5P and 33 for 3P. With the first wave, all 296 kinds of the S7 map are built, each for the lesson and the tiers the map gives it, and every S7 band is at its floor.

**Modules.**
- 5P algebra (16 kinds: complex numbers, roots, sequences, sums), geometry (16: lines, the vector product, planes, distances) and statistics (10: bivariate data, continuous distributions, the normal distribution) are added to their first-wave modules.
- 5P analysis has a second module, `generators/eursc/maths67_kinds_s7_5p_analysis2.py` (29 kinds in 12 lessons), as the first one already holds 66.
- 3P: `generators/eursc/maths67_kinds_s7_3p_analysis2.py` (20 kinds in 7 lessons, new), and 13 statistics kinds added to `maths67_kinds_s7_3p_stats.py`.
- K266 (the regression line with the GDC) and K269 (interpolation or extrapolation) are served by the 5P kinds K176 and K181: the same calculation and the same thresholds for r. K272 is written for 3P (a probability as the area of a rectangle or a trapezium) but recorded in the 5P family of K184.

**Drawn graphs (decision G8).** K2 marks points on an Argand diagram, K57 draws four sine and cosine graphs to match with an equation, and K200 draws four histograms, of which one suits a normal model.

**Verification.** Two new solver modules, `scripts/gcse_verify/solvers_eursc67_analysis2.py` and `solvers_eursc67_3p_analysis2.py`; the algebra, geometry and statistics ones (5P and 3P) are extended. Each works the answer out by another route than its kind:
- complex roots from r^(1/n)·e^(i(θ + 2kπ)/n), checked by raising them to the power n; arguments with the quadrant read from the signs;
- sequences classified from their terms; sums read back from a Σ;
- limits, asymptotes (a hole or an asymptote), primitives and improper integrals by SymPy; whether a 4-strip estimate is too big or too small by comparing it with the integral;
- in space: a point on a line from all three coordinates, the relation of a line and a plane from n · u and a point, reflections through the foot of the perpendicular;
- least squares and r from the data; the median from F(m) = ½; inverse normal values by bisection; the continuity correction read from the options as a region; a histogram's shape from its bars (peaks, skewness, flatness);
- 3P: eˣ against xⁿ by bisection on x = n ln x, each statement tested on a grid with the rounded ends given one unit of play; the sign of ln by `solveset`; a transformation read from its words; how a model changes from the signs of N′ and N″ on a grid (with the switch of a logistic model found by bisection); the GDC integrals of an area evaluated and compared with the region's area; type 2 errors from exact binomial sums.

**Named slips.** 146 new notes (379 in `maths67_notes.py`) and 98 new typed-slip rules (354). The option slips of the new choice kinds are in `mcq_notes_s67.py` (141 option-slip rules in all).

**The kinds smoke** at 200 seeds per tier, all 296 S7 kinds (first and second wave; the clean run after the fix below):
- 135,400 problems: 134,800 computed answers re-solved (the rest are concept questions) and 134,788 planted wrong keys caught;
- 115,915 typed slips and 54,703 option notes re-derived;
- 280 reused-slot problems verified by the GCSE and S4/S5 engines.
- It takes about 45 minutes. One choice kind had made it much slower: K252 worked out its integrals of |f(x)| numerically (63 seconds for 5 seeds of its lesson); they are now exact, piece by piece between the roots (8 seconds).

**Browser check.** 2,031 sample problems (every S7 kind and tier, three seeds) rendered with the site's MathJax at 390 px: no MathJax error, no formula wider than the screen, no sideways scroll, after three long inline formulas were split (K111, K156 and the first-wave K198).

**Found and fixed on the way.**
- K16: roots at angles that are not multiples of π/12 gave keys the checker refused as too big to check; the angles are kept on multiples of π/12.
- Values shown only in the options or worked out in the solution (K27, K73, K131, K236) are declared derived, so that the presence check does not look for them in the question.
- A `\dfrac` with braces inside does not open in plain text: the limit options write a flat fraction.
- K105: a slip that differs from a primitive only by a constant is compared by its derivative.
- K219: a GDC crossing at 12.71, shown as 12.7, was refused with 0.01 of play; the play is now half a unit of the last digit shown.
- K195: two equal probabilities made one slip divide by zero; the two probabilities now differ.
- "bell-shaped" is wording the kinds smoke bans: K200 says "symmetric, with one peak in the middle and low tails".
- Reading samples: signs and brackets in tangents (K206), "in in" (K242), an integral from 0 to 0 (K252), a step that named the wrong probability (K285), a double "so" (K280), "(−2)k" (K111), and other display fixes.

**Full suite:** 136 of 137 smokes pass. The kinds smoke failed on 23 of its 135,400 problems: K113, in the form 2x/(x² + b), recorded a constant a that the question does not show. It now records the 2 of 2x; the kinds of that lesson pass at 200 seeds per tier, and the whole kinds smoke was run again: it passes (the numbers above).

**Next.** Phase 0b, the map of the 41 S6 lessons, then Phases 4 and 5 (S6 5P and 3P).
