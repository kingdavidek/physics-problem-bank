# European School mathematics, S6 and S7: question generators (plan)

**Status:** planned 2026-12-01 on the Phase 6 tree of `docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md` (the phase marked "Later" there). David took decisions G1 to G8 on 2026-12-01 (section 1). Phase 0a (the S7 map) is written and waits for his approval (section 6). Not committed: the last commit is `7373e79`; the lessons work since then waits for David's commit from his laptop.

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
| 1 | **Platform**: the kinds registry and records (`maths67_kinds.py`), bands that mix kinds and bank questions, the new checkers (section 6), the gates GCSE maths has (named-slip hints, whole-pool Quick Test and set work, the lesson-quiz kind check), the harness. No question-of-the-day tracks (G7) | the smokes and the full suite pass; GCSE and S4/S5 unchanged |
| 2 | S7 5P kinds (23 lessons; can be split: analysis, then complex numbers and geometry, then statistics) | every S7 5P band at its floor |
| 3 | S7 3P kinds (11 lessons) | every S7 3P band at its floor |
| 4 | S6 5P kinds (27 lessons) | every S6 5P band at its floor |
| 5 | S6 3P kinds (14 lessons) | every S6 3P band at its floor |
| 6 | An independent review, as in Phase 6 of the lessons | findings fixed or listed |

Phases 2 to 5 follow G1. Each phase ends with the full suite and a drift report.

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

**For David's approval.**
- The list itself: `docs/EURSC_MATHS_S6_S7_KINDS_MAP.md`.
- Whether 7 to 11 kinds per lesson is the right size, or whether to keep one kind per section for now (about 200 for S7) and add the rest later.

**Next.**
- Phase 1, the platform: the kinds registry, mixed bands, the six new checkers and two extensions, the gates and the harness.
- Phase 0b (S6) before Phase 4.
