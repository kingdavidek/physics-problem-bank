# European School mathematics, S6 and S7: lessons from revision sheets (plan)

**Status:** planned 2026-11-16 on the Phase 6 tree of `docs/EURSC_MATHS_S4_S5_PLAN.md`. All decisions taken (David, 2026-11-16 and 2026-11-17): D1 to D11 as recommended, D12 syllabus order (there is no full maths-support plan). Phase 0 done 2026-11-17 (section 13): the syllabus map and the lesson list. Phase 1 done 2026-11-21 (section 14): the platform and a fixture lesson; no real lesson yet. Phase 2 done 2026-11-21 (section 15): the import tool; extended 2026-11-28 to David's 63 interactive sheets, with D3 revised to one lesson per sheet (section 16). Phase 3 done 2026-11-28 (section 17): the three pilot lessons, live on the Learn page, reviewed by David and revised (the rubric adjusted, five long sections split). Nothing committed. A prototype of the two mechanical steps (maths and animations) was run on the two example pairs; its numbers are in sections 2 and 4. A pilot of context and a new section layout, on the S6 5P complex numbers lesson (2026-12-07, section 22), was reviewed by David on 2026-12-08 and trimmed; the rules and plan for the other lessons are section 23 (decisions taken 2026-12-08).

**Goal.** A full suite of S6 and S7 lessons (75, section 8) for both maths courses, 3 periods (3P) and 5 periods (5P), made by translating David's revision sheets into Problem Bank lessons. A sheet is an HTML page with animated "key ideas" and practice problems, plus a separate worked-solutions page. The lessons:
- keep the sheets' layout and their animations;
- take Problem Bank's colours, page chrome and lesson progress bar;
- turn the sheets' questions into Quick Check MCQs, like the other lessons on the platform;
- fill out material that is thin, so that no idea is rushed.

David keeps sending sheets. Section 10 is the procedure each new sheet goes through.

**Sources.**
- Mathematics Syllabus S6-S7, 3 periods, ref. 2021-01-D-52-en-3: <https://www.eursc.eu/Syllabuses/2021-01-D-52-en-3.pdf>.
- Mathematics Syllabus S6-S7, 5 periods, ref. 2021-01-D-53-en-3: <https://www.eursc.eu/Syllabuses/2021-01-D-53-en-3.pdf>.
- Both were approved by the Joint Teaching Committee in February 2021, in force in S6 from September 2021 and in S7 from September 2022. This plan was written from summaries of both PDFs; Phase 0 checks every line against the printed tables, as was done for S4 and S5.
- The example pairs (David, 2026-11-16):
  - S6 3P "The Derivative: Gradient Function & Power Rule" (revision, weeks 5 to 6), with its solutions sheet;
  - S6 5P "Combinatorics: Counting, Arranging and Choosing", with its solutions sheet.

---

## 1. Decisions

David took the recommendation on D1 to D11 (D1, D3 and D7 answered one by one, the rest together, 2026-11-17) and decided D12 on 2026-11-16.

| # | Decision | Options | Recommendation (taken) |
|---|---|---|---|
| D1 | Where S6/S7 lives | (a) the S4/S5 subject `eursc/maths`, with years S6 and S7 and courses 3P and 5P added; (b) a new subject, provisionally `eursc/maths67`, "European School Mathematics S6–S7" | **(b).** The pupil's 3P/5P choice stays apart from their 4P/6P choice. It gets its own group and subject link on the Learn page, and S4/S5 is left untouched. |
| D2 | One lesson per course, or shared lessons | (a) separate lessons per course; (b) shared lessons with sections marked for one course, as in S4/S5 | **(a).** The sheets are written per course, and the two courses differ in depth (5P derives from first principles and has the chain rule; 3P does not). |
| D3 | What a lesson is | (a) one lesson per syllabus block: a sheet is split or merged to fit; (b) one lesson per sheet | ~~(a)~~ **Revised by David on 2026-11-28: (b).** His 63 interactive sheets are lesson-sized units of his own sequence; merging the sheets of a block would make pages of 12 or more ideas and 24 problems, over the page budget. The lessons still follow the syllabus order (section 16). |
| D4 | Typography | (a) Problem Bank's serif for headings (Source Serif 4, the nearest to the sheets' Cambria) and Problem Bank's body font, with the sheets' layout and proportions; (b) the sheets' Cambria/Calibri font stacks | **(a).** Cambria and Calibri are Windows fonts: elsewhere the sheets fall back to Caladea, Carlito or Georgia, so the page would look different on every machine. |
| D5 | Practice problems | (a) each problem becomes a card with "Answers" and "Step-by-step solution" reveals; its MCQ versions go into the key-idea sections as Quick Checks; (b) as (a), plus a check MCQ in each practice card, which puts the cards on the progress bar | **(a).** The progress bar counts the ideas, and the practice stays work on paper with full solutions. |
| D6 | A printable worksheet | (a) none at first: the lesson page prints its practice part cleanly; (b) link the original sheet files as downloads | **(a).** The originals are 0.3 to 0.7 MB each and would drift from the lesson. |
| D7 | Practice Quiz and the topic's generator page | (a) a fixed bank per lesson, made of its MCQs; (b) lesson-only topics (the platform has none today: every topic has a generator); (c) parameterised generators now | **(a)**, with at least 12 MCQs beyond the Quick Checks, at least 3 per tier. Topic page, Practice Quiz, Quick Test and set work then work unchanged. Generators can come later, in a separate plan. |
| D8 | Material added during enrichment | (a) tagged in the source and listed for review, not shown to pupils; (b) a visible "Extra" badge | **(a)** |
| D9 | Notes on wrong options | (a) picking a wrong option in a Quick Check shows the sheet's "Watch out" note for that mistake (shown by `s67-lesson.js`, so `site.js` is unchanged); (b) none | **(a).** The watch-outs are the best teaching in the solutions sheets. |
| D10 | How animations play | (a) play only when on screen and the section is open, restart when first seen, a pause/play button, loop; (b) loop for ever, as on the sheets | **(a).** Moving content longer than 5 seconds needs a pause control (WCAG 2.2.2), and off-screen loops cost battery. |
| D11 | The original sheets | (a) kept outside the repo; the repo records each file's name, date and SHA-256; (b) committed | **(a).** They are 1 to 1.5 MB per pair, and the translated lesson is the maintained copy. |
| D12 | Lesson order | (a) syllabus order; (b) a semester-plan order | **Decided (David, 2026-11-16): (a).** There is no full maths-support plan, so the syllabuses alone set the lessons and their order. |

---

## 2. What the sheets are

Measured on the two example pairs.

**The file.**
- A self-contained HTML page with no scripts.
- The maths is MathJax output saved already rendered as SVG: 474 formulas across the four files, 117 KB of the 720 KB derivative sheet.
- Each formula keeps only its assistive MathML. The TeX source is not in the file, and there is no earlier version: these are the files as downloaded from Claude (David, 2026-11-16). The converter of section 4 is therefore the only route to TeX.

**Part 1, key ideas.** Each idea is a `section.idea` card: the text (a "Key idea n" label, a heading, paragraphs, `.key` formula boxes, lists) beside a figure.

**The figures.**
- Inline SVG with SMIL `<animate>` elements, looping every 11 to 18 seconds.
- Each figure has an `.anim` group and a `.still` group, and two captions: one for watching and one for the still.
- Reduced motion and print show the still. Every figure already has `role="img"` and an `aria-label`.
- They are drawn with 37 `g-*` classes that the sheet's CSS colours through 16 variables. Dark mode follows the system setting only.
- Sizes:
  - the four derivative figures are 143, 66, 6 and 342 KB, because their value lists hold up to 348 frames and one path morph has 265;
  - the six combinatorics figures are 6 to 12 KB each.

**Part 2, practice.**
- Numbered questions, each with a skill tag, lettered parts, a "calc" marker where a calculator is needed, and sometimes a graph or table.
- The derivative sheet has 5 questions (22 parts); the combinatorics sheet has 8 (28 parts).
- Then a self-check table and a footer.

**The solutions sheet.** An "answers at a glance" table, then for each question:
- the question restated;
- numbered steps, each with a reason;
- the answer;
- a "Watch out" (the common mistake);
- sometimes a figure.

**Thinness.** Words per key idea, maths left out:
- Derivative: 48 to 107 words. Ideas 1 to 4 have one example line each, and idea 5 has no figure.
- Combinatorics: 93 to 215 words. Each idea teaches two to four things (idea 2: n!, partial permutations and 0!).

---

## 3. What a translated lesson looks like

**Page and chrome.** The lesson uses `base.html`, the lesson rail and the progress bar (`lesson-progress.js`) unchanged. Its hero holds:
- the title;
- a course pill such as "S6 · 3 periods";
- a one-line summary taken from the sheet's lede, without the "Part 1 / Part 2" wording.

**Key-idea sections.**
- Each key idea becomes a `<details class="lesson-section">`; the first one is open. Its summary is the idea's number chip and title.
- Inside is the sheet's two-column card (text, then figure), which becomes one column below about 760 px.
- Key boxes, lists and figures look as they do on the sheet.
- Every section ends with exactly one Quick Check. The rail counts a section as done when its MCQ is answered correctly, so a section without one would never count; it counts every MCQ as a step, so a second one in the same section would count it twice (Phase 1). An idea needing two checks is split into two sections.

**Practice.** Under D5 (a):
- One card per question, as on the sheet: tag, parts, figures and the calc marker.
- Each card has two reveals, "Answers" and "Step-by-step solution".
- The solution keeps the sheet's numbered Step chips, its Answer box and its Watch out box, and links back to the idea it uses.

**Look.**
- The sheet's CSS is ported to `static/css/s67-lesson.css`, scoped under `.s67-lesson` and loaded only by these lessons (like `around.css` on the Daily page).
- Sizes are converted from print points to rem.
- The colour variables are mapped to Problem Bank tokens (table below), so light mode, dark mode and the theme switch all work. Fonts follow D4.

**Animations.**
- They stay SMIL inside inline SVG. They need no script, so they fit the site's CSP, and inline SVG is required for the token mapping to reach the drawing classes.
- `static/js/s67-lesson.js` adds a pause/play button and the play rules of D10.
- Reduced motion shows the still with no button; print shows the still.

**Maths.** TeX in `\( \)` and `\[ \]`, typeset by the site's own MathJax 3 (TeX input, SVG output), the same engine that rendered the sheets.

**Dropped from the sheet:**
- the name, class and date fields, the print button, the self-check table and the footer;
- the "Part 1 / Part 2" headings and their intros;
- instructions about how pupils work: "Work on lined paper and show every step", "Bring this sheet to the next session", "Read each idea and watch its animation before you start the problems". These go under David's lesson rules: no saying how pupils work, no in-class instructions;
- the revision weeks ("Revision · Weeks 5–6") and any lesson number or date: lesson pages carry neither (David's lesson rules). The "Key idea n" chips are section numbers and stay;
- "given" tag chips under worked problems, if a sheet has them.

**Colour map.** The sheet's variables, defined on `.s67-lesson`:

| Sheet variable | Problem Bank token |
|---|---|
| `--paper` | `--surface` |
| `--ink` | `--text` |
| `--muted`, `--faint` | `--text-muted`, `--text-subtle` |
| `--rule`, `--grid` | `--border`, `--border-soft` |
| `--panel` | `--surface-sunken` |
| `--accent`, `--accent-soft` | `--subject-maths`, `--subject-maths-soft` |
| `--alt` (the orange) | `--streak-600` |
| `--good`, `--good-soft` | `--correct-600`, `--success-bg` |
| `--warn`, `--warn-soft` | `--warning`, `--warning-bg` |
| `--shadeA`, `--shadeB` | the maths colour mixed at 16% and 30% (`color-mix`) |

---

## 4. The translation tool

`scripts/eursc_maths67_import.py <sheet> <solutions> [--lesson slug …]` does the mechanical part. Each step below was prototyped on the example pairs unless marked otherwise.

1. **Read the sheet.**
   - The course and year come from the header pill ("S6 Maths 3P"), and the title and lede from the page.
   - Ideas, questions and parts are numbered, and each solution is paired with its question by number.
   - Any structure the tool does not recognise is reported and stops the run, so it is never guessed.

2. **Maths.**
   - Every formula's MathML is converted to TeX.
   - The TeX is typeset again by the site's MathJax and the resulting MathML compared with the sheet's. A formula that does not come back identical is flagged for a hand check, never kept silently.
   - Prototype: all 474 formulas converted, and 468 (98.7%) came back identical.
   - The other 6 differ by a `\displaystyle` wrapper or a ✓ inside the maths: converter fixes for Phase 2.
   - It handles the MathJax constructs the sheets use, including `\binom`, `\tfrac`, `\dfrac`, `\sum` with limits, primes, `\big` delimiters and spaces.

3. **Figures.**
   - Each animation value list is rounded to 0.1 unit. A frame is dropped when a straight line between its neighbours gives it back within 0.3 unit, and `keyTimes` is rewritten to match.
   - The tool then compares the original and the slimmed animation numerically at every original key time, just before and after it, and halfway to the next (Phase 2: no browser is needed, section 15).
   - Prototype results:

     | Figure | Before | After |
     |---|---|---|
     | Derivative 1 | 143 KB | 31 KB |
     | Derivative 2 | 66 KB | 16 KB |
     | Derivative 4 | 342 KB | 49 KB |
     | The 6 KB to 12 KB figures | unchanged | unchanged |

     The frames differ on at most 0.06% of pixels, which is anti-aliasing.
   - Each figure is saved to `templates/eursc_maths67/figures/<lesson>_<n>.svg` and included inline.
   - Classes not yet in `s67-lesson.css` are reported.
   - A figure still over 60 KB is redrawn by hand. For example, derivative 4 moves a parabola up and down: one `transform` animation instead of 265 path frames.

4. **Text to template.** The tool writes a Jinja skeleton using the macros of `templates/partials/eursc_maths67_lesson.html`:
   - `hero`;
   - `idea` (a key-idea section);
   - `figure`;
   - `key` (a formula box);
   - `quickcheck` (renders an MCQ from its data by id);
   - `practice` (a question card);
   - `solution` (the two reveals).

   Every block from the sheet carries `data-origin="sheet"`. *(Not prototyped.)*

5. **Practice and solutions.** Question cards and their reveals are built from the two sheets. The "revisit" line of each solution becomes a link to the idea section. *(Not prototyped.)*

6. **MCQ stubs.** *(Not prototyped.)*
   - One stub per part with a short answer in the "answers at a glance" table: the part rewritten to stand alone, the answer, and empty distractor slots seeded from that question's Watch out.
   - Parts asking to sketch, prove or explain are listed as not suitable for an MCQ.

7. **Report.** It lists:
   - formulas flagged;
   - figure sizes and the frame comparison;
   - unknown classes;
   - words per section;
   - the syllabus lines the lesson must cover against the sections that cover them;
   - every instruction removed.

**Page weight.** From the measured parts, the derivative lesson comes to about 140 KB before compression, down from 720 KB:
- figures 102 KB;
- formulas as TeX, a few KB;
- text and structure.

After the tool comes the authoring pass (sections 5 and 6), done by hand.

---

## 5. Quick Checks

**Basic rules.**
- Every section has exactly one Quick Check, with four options, one right answer and no two options the same.
- **Where a Quick Check comes from**, in this order:
  1. a practice part that has a single short answer;
  2. a key fact of the idea;
  3. a Watch out;
  4. a new question.
- A Quick Check may be a variant of the section's "Try it" (the same skill, other numbers), never a copy of it: the "Try it" answer sits just above (David, 2026-11-28).

**Distractors.**
- Each distractor is a named mistake, never a random number. The sheets' own watch-outs come first. From the example pairs:
  - Derivative Q4(c): the point (1, 1), with the y-value taken from f′ instead of f.
  - Derivative Q2(f): the term 6x left as 6x or turned into 0, instead of 6.
  - Derivative Q1(a): f′(0) = 1, which reads the height of f instead of its gradient.
  - Combinatorics Q2(b): 4! = 24, forgetting the 3! arrangements inside the block.
  - Combinatorics Q3(c): 720 for the set of medal winners, which counts the order (a permutation instead of a combination).
- Graph questions ("which graph is f′?") use four small SVG options drawn with the same classes.

**Data.**
- MCQs live in data (`generators/eursc/maths67_checks.py`, one dict per lesson), not written into the template.
- Each MCQ records: the stem (TeX), the options, the answer, each distractor's mistake, a check that recomputes the answer (SymPy or fractions), and its tier for the bank (D7).
- Where it can be computed, each distractor is checked to come out of its named mistake.
- The template names MCQs by id, so the smoke checks exactly what pupils see.

**Notes on wrong options (D9).** The macro writes each distractor's note into the markup (`data-note`). A wrong pick shows it under the feedback line (`s67-lesson.js`).

**Questions that cannot be MCQs.** Proofs, sketches and "explain" parts stay as practice with full solutions. Where useful, they get one MCQ on a key step, such as "which step comes next?" or "which graph?".

---

## 6. Enrichment: making thin material clear

The tool's report and this rubric decide what to add. For every syllabus line of the lesson:

1. **What and why.** An explanation of the idea and the reason it works, not only the rule.
2. **A worked example.** Fully stepped, in the solutions sheet's numbered Step style.
3. **A common mistake.** A Watch out, taken from the solutions sheet when it has one.
4. **A Quick Check.**
5. **A picture, when the idea is visual.** The sheet's animation, or a new still or animated figure in the same vocabulary: the `g-*` classes, a still and an animated version, both captions and an `aria-label`.

**Splitting and filling.**
- A section under about 120 words, or with no example, is filled in.
- A section over about 250 words, or bringing in three or more new formulas, is split into steps, each with its own Quick Check. This holds even when it renumbers the sheet's key ideas: the sheet's "Key idea N" references are renumbered to match, and they stay in the text (David, 2026-11-28).
- A part that a split leaves without a worked example, a Watch out or a formula box gets one, marked as added. A part about a graph gets a still figure.

**Recaps.** A lesson that rests on earlier work starts with a short "Before you start" recap with a Quick Check. For example, the derivative lesson needs the gradient of a line and of a tangent, unless the rate-of-change lesson comes first on the path.

**Sheet text.**
- The sheet's own text is changed only to remove the instructions listed in section 3 and to apply the wording rules.
- Additions carry `data-origin="added"` (D8). The report lists every added and every changed block for David's review.

**What the pilots would get.**
- **Derivative (S6 3P).**
  - Worked examples for ideas 1 to 4: reading f′ from the graph of f step by step; going from s(t) to v(t) to a(t); the power rule with fractions and negatives; the gradient of a polynomial at a point.
  - A term-by-term animation for idea 5, which has no figure.
  - The "Before you start" recap above.
- **Combinatorics (S6 5P).**
  - Idea 2 split three ways: n!, then n!/(n − k)!, then 0!.
  - Idea 3 split into where the formula comes from, and two groups chosen at once.
  - Each strategy of idea 7 gets an example and a Quick Check.
  - Ideas 5 and 6 go to the binomial-theorem lesson (D3).

---

## 7. Platform work, done once

**Subject (D1).**
- Registry entries under `TOPICS['eursc']['maths67']`, with `courses` ('3p', '5p'), `placement` ('s6' or 's7'), `syllabus_ref`, unit and order.
- A 3P/5P course setting beside the 4P/6P one: same mechanism (`maths_course`), separate guide_json key.
- Welcome tracks `eursc_maths67_s6_3p`, `…_s6_5p`, `…_s7_3p` and `…_s7_5p`.
- A Learn page group, which the new subject links pick up on their own.
- Topic pages.

**Fixed bank (D7).**
- Each topic's `func` and `variants_func` serve its bank by tier, and the topic carries `lesson_bank`.
- The Practice Quiz, Quick Test and set work then run unchanged.
- A topic is registered only when its lesson exists.

**Lesson files.** The partial, `s67-lesson.css`, `s67-lesson.js` (animations and the D9 notes), the MCQ data and its checker. Cache pins and CSS caps are updated with dated notes; the new CSS goes on the on-demand list in the three size smokes.

**Not changed.**
- GCSE and European School S4/S5 output stay byte-identical, checked as in earlier phases.
- The question of the day gets S6/S7 tracks only once banks exist, in a later step.
- European School science is untouched.

---

## 8. The lessons

75 lessons teach the 194 syllabus lines (decision D3 as revised on 2026-11-28, section 16): one lesson per revision sheet, in syllabus order (D12), and a lesson for the lines no sheet teaches yet (Phase 5). The source of truth is the map, `generators/eursc/maths67_syllabus.py` (`PLAN`): every line has an id, such as `3p.s6.AN14`, and exactly one lesson that teaches it; a lesson may also use lines another lesson teaches. Sections will name their lines in `data-syllabus`, as in the S4/S5 lessons. The tables are generated from the map; "Teaches" and "Also uses" are ids within the course and year. The Phase 0 list of 48 lessons, one per syllabus block, stays in the map as `BLOCKS`.

### S6, 3 periods: 14 lessons (14 with a sheet), 54 lines

| # | Lesson (`maths67/…`) | Title | Teaches | Also uses | Sheet |
|---|---|---|---|---|---|
| 1 | `3p_functions_from_graphs` | Functions from graphs | AN01–AN03 |  | S6_M3_F1_Functions_from_Graphs_v2 |
| 2 | `3p_quadratic_functions` | Quadratic functions |  | AN04 | S6_M3_F2_Quadratic_Functions_v2 (1) |
| 3 | `3p_linear_inverse_exponential` | Linear, inverse and exponential models | AN04 |  | S6_M3_F3_Linear_Inverse_Exponential_v2 |
| 4 | `3p_rate_of_change` | Rates of change: secants and tangents | AN05–AN10 |  | S6_M3_F4_Rates_of_Change_v2 |
| 5 | `3p_derivative` | The derivative function | AN11–AN17 |  | S6_M3_F5_Derivative_Function_v2 |
| 6 | `3p_derivative_applications` | Using derivatives | AN18–AN22 |  | S6_M3_F6_Using_Derivatives_v2 |
| 7 | `3p_periodic_models` | Periodic models | AN23–AN27 |  | S6_M3_F7_Periodic_Models_v2 |
| 8 | `3p_counting` | Counting and ordered choices | SP01–SP03, SP06 |  | S6_M3_C1_Counting_Ordered_Choices_v2 |
| 9 | `3p_combinations` | Combinations and Pascal's triangle | SP04–SP05 | SP06–SP07 | S6_M3_C2_Combinations_Pascal_v2 |
| 10 | `3p_probability_rules` | Probability rules | SP07–SP08 |  | S6_M3_P1_Probability_Rules_v2 |
| 11 | `3p_conditional_probability` | Conditional probability and Bayes | SP09–SP11 | SP08 | S6_M3_P2_Conditional_Probability_Bayes_v2 |
| 12 | `3p_random_variables` | Random variables | SP12–SP15 |  | S6_M3_R1_Random_Variables_v2 |
| 13 | `3p_binomial` | The binomial distribution | SP16–SP25 |  | S6_M3_B1_Binomial_Distribution_v2 |
| 14 | `3p_models_overview` | Overview of models: fitting functions to data | SP26–SP27 |  | S6_M3_O2_Overview_of_Models |

### S7, 3 periods: 11 lessons (9 with a sheet), 39 lines

| # | Lesson (`maths67/…`) | Title | Teaches | Also uses | Sheet |
|---|---|---|---|---|---|
| 1 | `3p_functions_review` | Functions and derivatives: review |  | reviews S6 AN01–AN03, AN05, AN10, AN16, AN18, AN20–AN21 | S7_M3_F1_Functions_Derivatives_Review_v2 |
| 2 | `3p_exponential_function` | The exponential function | AN01–AN02 |  | S7_M3_F2_Exponential_Function_v2 |
| 3 | `3p_natural_logarithm` | The natural logarithm | AN03–AN04 |  | S7_M3_F3_Natural_Logarithm_v2 |
| 4 | `3p_exp_log_models` | Exponential and logarithmic models | AN05–AN08 |  | S7_M3_F4_Exp_Log_Models_v2 |
| 5 | `3p_area_approximation` | Area under a graph by approximation | AN09–AN12 |  | *to write* |
| 6 | `3p_integration` | Primitives, the definite integral and areas | AN13–AN19 |  | *to write* |
| 7 | `3p_integration_applications` | Integral calculus as a tool | AN20 |  | S7_M3_F7_Integral_Calculus_Tool_v2 |
| 8 | `3p_bivariate_statistics` | Bivariate statistics | SP01–SP08 |  | S7_M3_S1_Bivariate_Statistics_v2 |
| 9 | `3p_continuous_distributions` | Continuous variables and the normal distribution | SP09–SP14 |  | S7_M3_S2_Normal_Distribution_v2 |
| 10 | `3p_hypothesis_testing` | Hypothesis tests with the binomial distribution | SP15, SP17–SP19 |  | S7_M3_S3_Hypothesis_Testing_v2 |
| 11 | `3p_test_errors` | Errors and tests with the normal distribution | SP16 | SP15 | S7_M3_S4_Errors_Normal_Tests_v2 |

### S6, 5 periods: 27 lessons (26 with a sheet), 63 lines

| # | Lesson (`maths67/…`) | Title | Teaches | Also uses | Sheet |
|---|---|---|---|---|---|
| 1 | `5p_complex_numbers_intro` | Introduction to complex numbers | AL01–AL04 |  | S6_M5_Z1_Complex_Numbers_v2 |
| 2 | `5p_sequences` | Sequences | AL05–AL10 |  | S6_M5_Q1_Sequences_v2 |
| 3 | `5p_functions_domain_range` | Functions, domain and range | AN01–AN02 |  | S6_M5_F1_Functions_Domain_Range_v2 |
| 4 | `5p_function_properties` | Properties of functions | AN03–AN04 |  | S6_M5_F2_Properties_of_Functions_v2 |
| 5 | `5p_combining_functions` | Combining functions | AN05 | AN06 | S6_M5_F3_Combining_Functions_v2 |
| 6 | `5p_inverse_functions` | Inverse functions | AN06 |  | S6_M5_F4_Inverse_Functions_v2 |
| 7 | `5p_graph_transformations` | Graph transformations | AN08–AN09 |  | S6_M5_F6_Graph_Transformations_v2 |
| 8 | `5p_rational_functions` | Rational functions and inequalities |  | AN04, AN08, AN17 | S6_M5_F7_Rational_Functions_Inequalities_v2 |
| 9 | `5p_limits` | Limits and asymptotes | AN07, AN10–AN11 |  | S6_M5_F8_Limits_Asymptotes_v2 |
| 10 | `5p_derivative` | The derivative | AN12–AN13, AN16 |  | S6_M5_F9_The_Derivative_v2 |
| 11 | `5p_differentiation_rules` | Rules of differentiation | AN14–AN15 |  | S6_M5_F10_Rules_of_Differentiation_v2 |
| 12 | `5p_derivative_applications` | Applications of the derivative | AN17–AN18 |  | S6_M5_F11_Applications_of_the_Derivative_v2 |
| 13 | `5p_exp_log` | Exponentials and logarithms | AN19, AN22–AN24 | AN26 | S6_M5_F12_Exponentials_Logarithms_v2 |
| 14 | `5p_exp_log_methods` | Euler's and Newton's methods, and the full study of a function | AN20–AN21, AN25–AN26 |  | *to write* |
| 15 | `5p_vectors_distance` | Vectors in 2D and distance | GE02 |  | S6_M5_V1_Vectors_Distance_v2 |
| 16 | `5p_line_equations` | Equations of a line | GE01 |  | S6_M5_V2_Equations_of_a_Line_v2 |
| 17 | `5p_circles` | Circles | GE03 |  | S6_M5_V3_Circles_v2 |
| 18 | `5p_intersecting_lines` | Intersecting lines | GE04 |  | S6_M5_V4_Intersecting_Lines_v2 |
| 19 | `5p_scalar_product` | Scalar product, angles, parallel and perpendicular lines | GE05–GE06 |  | S6_M5_V5_Scalar_Product_Angles_v2 |
| 20 | `5p_projection_distances` | Projection and distances | GE07–GE08 |  | S6_M5_V6_Projection_Distances_v2 |
| 21 | `5p_velocity_vectors` | Velocity vectors and motion | GE09 |  | S6_M5_V7_Velocity_Motion_v2 |
| 22 | `5p_counting` | Counting principles and permutations | SP01 | SP02 | S6_M5_C1_Counting_Permutations_v2 |
| 23 | `5p_combinations` | Combinations | SP02 |  | S6_M5_C2_Combinations_v2 |
| 24 | `5p_binomial_theorem` | Pascal's triangle and the binomial theorem | SP03–SP05 |  | S6_M5_C3_Pascal_Binomial_Theorem_v2 |
| 25 | `5p_probability` | Probability | SP06–SP09 |  | S6_M5_P1_Probability_v2 |
| 26 | `5p_random_variables` | Discrete random variables | SP10–SP14 |  | S6_M5_D1_Discrete_Random_Variables_v2 |
| 27 | `5p_binomial` | The binomial distribution | SP15–SP18 |  | S6_M5_B1_Binomial_Distribution_v2 |

### S7, 5 periods: 23 lessons (14 with a sheet), 38 lines

| # | Lesson (`maths67/…`) | Title | Teaches | Also uses | Sheet |
|---|---|---|---|---|---|
| 1 | `5p_complex_numbers` | Complex numbers: modulus, argument and the three forms | AL01–AL03 |  | *to write* |
| 2 | `5p_complex_roots` | The nth roots of a complex number | AL04 |  | *to write* |
| 3 | `5p_arithmetic_geometric_sequences` | Arithmetic and geometric sequences | AL05–AL06, AL08 |  | S7_M5_Q1_Arithmetic_Geometric_Sequences_v2 |
| 4 | `5p_sums_of_terms` | Sums of consecutive terms | AL07 |  | S7_M5_Q2_Sums_Consecutive_Terms_v2 |
| 5 | `5p_functions_review` | Review of functions |  | AN01 | S7_M5_F1_Review_Bisection_v2 |
| 6 | `5p_composite_inverse` | Composite and inverse functions |  | AN01 | S7_M5_F2_Composite_Inverse_v2 |
| 7 | `5p_trig_functions` | Trigonometric functions |  | AN01 | S7_M5_F3_Trig_Functions_v2 |
| 8 | `5p_exp_log_functions` | Exponential and logarithmic functions |  | AN01 | S7_M5_F4_Exp_Log_v2 |
| 9 | `5p_limits_growth` | Limits: indeterminate forms and compared growth | AN02 |  | S7_M5_F5_Limits_Compared_Growth_v2 |
| 10 | `5p_asymptotes` | Asymptotes: vertical, horizontal and oblique | AN03 |  | S7_M5_F6_Asymptotes_v2 |
| 11 | `5p_function_study` | Derivatives and the complete study of a function | AN01 |  | S7_M5_F7_Derivatives_Function_Study_v2 |
| 12 | `5p_optimisation` | Optimisation |  | AN01 | S7_M5_F8_Optimisation_v2 |
| 13 | `5p_primitives` | Primitives | AN04 |  | S7_M5_I1_Primitives_v2 |
| 14 | `5p_definite_integral` | The definite integral and areas | AN05 | AN08 | S7_M5_I2_Definite_Integral_Areas_v2 |
| 15 | `5p_integration_techniques` | Substitution and integration by parts | AN06 |  | S7_M5_I3_Substitution_Parts_v2 |
| 16 | `5p_improper_volumes` | Improper integrals and volumes | AN07–AN08 |  | S7_M5_I4_Improper_Volumes_Numerical_v2 |
| 17 | `5p_lines_3d` | Points, vectors and lines in space | GE01–GE03 |  | *to write* |
| 18 | `5p_vector_product` | The vector product and the triple product | GE04–GE05 |  | *to write* |
| 19 | `5p_planes_intersections` | Planes, intersections and projections in space | GE06–GE08 |  | *to write* |
| 20 | `5p_distances_angles_3d` | Distances and angles in space | GE09–GE10 |  | *to write* |
| 21 | `5p_bivariate_statistics` | Bivariate statistics: correlation and regression | SP01–SP05 |  | *to write* |
| 22 | `5p_continuous_distributions` | Continuous random variables | SP06–SP09 |  | *to write* |
| 23 | `5p_normal_distribution` | The normal and exponential distributions | SP10–SP12 |  | *to write* |

---

## 9. Phases

| Phase | Work | Done when |
|---|---|---|
| 0 | Decisions D1 to D12; the syllabus map from both PDFs; the lesson list in syllabus order; the sources manifest (D11) | map and list approved by David (built 2026-11-17, section 13) |
| 1 | The platform (section 7) and a fixture lesson | its smoke, the full suite, GCSE and S4/S5 byte identity (done 2026-11-21, section 14) |
| 2 | The import tool (section 4), run on the two example pairs; then on the 63 interactive sheets | every formula round-trips or is flagged; every figure passes the frame comparison and is within its budget; every graph builds in a browser under the site's CSP (done 2026-11-21 and 2026-11-28, sections 15 and 16) |
| 3 | Pilot lessons: S6 3P derivative; S6 5P combinatorics and binomial theorem; Quick Checks, bank and enrichment written | David's review; the rubric adjusted to his comments (done 2026-11-28, section 17) |
| 4 | Each new sheet translated as it arrives (section 10), one patch per sheet | the per-sheet checks pass (S6 done 2026-11-28, section 18; S7 done 2026-11-28, section 19) |
| 5 | The 12 lessons no sheet covers (section 8, "to write"), written in the same format: key ideas with figures, practice with solutions, Quick Checks | every line of the four course-years sits in a lesson (done 2026-11-29, section 20) |
| 6 | An independent review of each completed course-year, as in S4/S5 Phase 6 | findings fixed or listed (done 2026-11-30, section 21) |
| Later | S6/S7 generators (a separate plan) | `docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md`: decisions G1 to G8 taken 2026-12-01 (no question-of-the-day tracks); Phase 0a, the S7 map, approved 2026-12-02 (one kind per section first) |

---

## 10. Translating a new sheet (the routine)

1. **Import.** Store the pair outside the repo and add it to the manifest (D11). Run the import tool.
2. **Fix what it flagged.** Formulas that did not round-trip; figures over budget, with unknown classes or failing the frame comparison.
3. **Route.** Send each idea and each question to its lesson using the syllabus map (D3). Merge into an existing lesson if the block already has one.
4. **Quick Checks.** Write them, and the bank MCQs (section 5, D7). Run the MCQ checker.
5. **Enrich.** Audit the lesson against the rubric and make the additions (section 6).
6. **Wording.** Remove instructions on how pupils work; apply the wording rules.
7. **Look at it.** Check MathJax, light and dark themes, phone width, reduced motion and print.
8. **Test.** Run the smoke and the full suite.
9. **Hand over.** Send the patch to the laptop, uncommitted, and report to David:
   - what was added;
   - what was cut;
   - any syllabus line still uncovered;
   - any part of the sheet that sits outside its course's syllabus or year.

---

## 11. Checks

`scripts/test_eursc_maths67_lessons_smoke.py`:

**Pages.**
- Every lesson renders for a signed-out visitor and for a pupil of each course.
- Each lesson holds:
  - one rail step per section;
  - no `mjx-container` left from the sheet;
  - no unbalanced `\(` `\)`;
  - no `<script>` inside a figure.
- Lesson pages are at most 200 KB before compression.

**Quick Checks and bank.**
- Every Quick Check has four distinct options, and its `data-correct` matches one of them.
- Every MCQ's checked answer equals its key, and each computable distractor comes out of its named mistake.
- Under D7 each bank has at least 12 MCQs and at least 3 per tier.

**Figures.**
- Every figure has both an animated and a still version, both captions and an `aria-label`.
- It uses only classes that `s67-lesson.css` defines, and is at most 60 KB.

**Syllabus.** Every line of the map is named by a section's `data-syllabus`; no lesson names a line of the other course or a later year.

**Lesson rules.**
- None of the removed instruction phrases remain.
- No "your teacher will".
- Added blocks carry `data-origin`.

**Elsewhere.**
- The voice lint covers the D9 notes.
- The import tool's round trip runs MathJax in Node and its frame comparison is numeric (section 15). `scripts/test_eursc_maths67_import_smoke.py` runs the tool on a sample pair; the lessons smoke checks what is installed.

---

## 12. Risks and open points

- **No TeX in the sheets.** The sheets as downloaded from Claude hold only MathML; no version with TeX exists. The converter covers what MathJax produces, and the round trip of section 4 is the guard: a formula that does not come back identical is checked by hand.
- **Correctness.**
  - The sheets' answers are re-derived by the MCQ checks, and the solution steps are read in review.
  - A wrong answer found on a sheet is reported to David, not quietly fixed.
- **Each sheet is a little different.** Opus-made sheets will vary in classes and structure. The tool stops on what it does not know, and the stylesheet grows one reviewed class at a time.
- **Weight.** Budgets of 60 KB per figure and 200 KB per lesson; one heavy figure in the examples already needs a hand redraw.
- **Scope.** Each lesson's bank adds authoring work: 48 lessons, each with 15 to 25 MCQs. Phase 5 writes whole lessons where no sheet comes.
- **Accessibility.** The pause control, the still under reduced motion, the existing `aria-label`s, and contrast through Problem Bank's tokens, which are checked for both themes.

---

## 13. Phase 0: the syllabus map and the lesson list (2026-11-17)

**Built** (nothing committed):
- `generators/eursc/maths67_syllabus.py`, the map. It holds:
  - 194 syllabus lines: 3P S6 54, 3P S7 39, 5P S6 63, 5P S7 38;
  - the 48 lessons of section 8;
  - the 5P notes on the basic functions pupils work with without technology;
  - the manifest of the two example pairs (D11), with names, sizes, dates, SHA-256 and routes.
- `scripts/test_eursc_maths67_syllabus_smoke.py`. It checks:
  - ids of the right form, numbered without gaps;
  - every line taught in a lesson of its own course, year and domain;
  - every lesson teaches at least one line;
  - lessons listed together by course and year, with the course prefix;
  - sheet routes name existing lessons and lines;
  - every sheet has its solutions.

  A mutation run is caught: a line moved to an S7 lesson, a gap in the numbering, a sheet routed to the other course.

**How the syllabuses were read.** Each published PDF was read table by table with the fetch tool: 3P S6, 3P S7, then 5P S6 and S7 in two parts each. This is the same reading the S4/S5 printed-page check used.
- A line is one learning objective. Suggested contexts, projects and history (Collatz, Zeno, Napier's tables, the Basel problem, ...) are not lines; they are kept in `note` (41 lines carry one). Limitations are kept in `limit` (25 lines).
- The 5P tables were read one subtopic per row. Where a subtopic lists several objectives, its line names them together: for example, `5p.s7.SP10` holds the normal model, the normal approximation of the binomial and the exponential distribution.
- The tables' icons (extension, digital, history) did not survive the reading. Nothing depends on them: they mark suggestions, not content.

**Modes.**
- 169 lines are `core`.
- 18 are `tech`: programs, spreadsheets, CAS, and probabilities read from a calculator. The lesson explains what the tool gives and checks the reading of its output.
- 7 are `explore`: investigations such as grid paths, non-sine periodic models, and e^x as the solution of y' = y. The lesson shows the result, often as an animation, and checks the idea.

**Changes from the provisional list** (48 lessons, not about 45):
- **3P S7.** The one-row block "Continuous random variables" leads straight into the normal distribution and is taught with it (`3p_continuous_distributions`).
- **5P S6, splits.** Three blocks are split in two:
  - exponentials and logarithms: the functions, e and the laws; then equations, Newton's method and curve sketching;
  - vectors in 2D: lines and circles, with the velocity vector; then angles, projections and distances;
  - discrete distributions: random variables; then the binomial distribution.
- **5P S6, combinational formulas.** The identities and Pascal's rule go with Pascal's triangle in `5p_binomial_theorem`, which is how the combinatorics sheet teaches them (idea 5).
- **5P S7, splits.**
  - Integration is split in two: primitives, the definite integral and techniques; then improper integrals, areas, volumes and numerical methods.
  - Geometry in space becomes four lessons: points, vectors and lines; the vector and triple products; planes, intersections and projections; distances and angles.

**Routing of the example sheets (D3).**
- **Derivative (S6 3P).** Ideas 1 to 5 and questions 1, 2, 3 and 5 go to `3p_derivative`, which they cover except `3p.s6.AN15`. That line is exploring the rules with a tool, and becomes a technology box in the enrichment pass.
- Question 4 and its solution (gradient at a point, a given gradient, increasing or decreasing) serve `3p.s6.AN18` to `AN20`, the applications block. They are held for `3p_derivative_applications`, which no sheet covers yet. Idea 5's short paragraph on the gradient at a point stays: it ends the "differentiate, then substitute" idea, and the applications lesson takes it up properly.
- **Combinatorics (S6 5P).**
  - Ideas 1 to 4 and 7, with questions 1 to 5 and 8, go to `5p_combinatorics`.
  - Ideas 5 and 6, with questions 6 and 7, go to `5p_binomial_theorem`.
  - Between them they cover all five lines (`5p.s6.SP01` to `SP05`).

**Coverage today.**
- **Three lessons have their sheet:** `3p_derivative`, `5p_combinatorics` and `5p_binomial_theorem`.
- **One more has a part:** `3p_derivative_applications`, through the held question 4.
- **The other 44 lessons wait for sheets (Phase 4) or are written in Phase 5.**

---

## 14. Phase 1: the platform (2026-11-21)

**Built** (nothing committed). No real lesson exists yet, so pupils see no change: `eursc/maths67` is registered only once a lesson is.

**The subject** (`generators/eursc/maths67.py`).
- `registry_entries()` registers each lesson of the map whose page (`templates/eursc_maths67/<slug>.html`) and bank exist, in syllabus order. `topic_registry.py` adds the subject only when at least one lesson is registered.
- A topic carries `courses` (one course, D2), `placement`, `syllabus_ref` (the map's lines), unit code and name (the domain), and `lesson_bank`.
- Its generator serves the bank's practice questions by tier (the nearest tier when one is empty). Quick Checks stay on the page and are never drawn into the Practice Quiz (D7).

**The banks** (`generators/eursc/maths67_bank.py`). One tuple of MCQs per lesson. Each MCQ holds:
- its stem, options and key;
- the solution and a hint;
- a note per wrong option (D9);
- `truth`: a SymPy expression for the answer, written from the question;
- `values`: each option's value in the same form;
- `wrong`: where it can be computed, the expression of each distractor's mistake;
- `quick`: whether it is a Quick Check.

An item that cannot be computed sets `truth=None` and gives a reason in `by_hand`.

**The 3P/5P setting.**
- It works like the S4/S5 one, as a separate setting: guide_json `maths67_course`, session `eursc_maths67_course`, and `POST /eursc/maths67/course`.
- A visitor's choice is moved to the account at sign-in and cleared at sign-out.
- It only decides which course's lessons the Learn page and the practice picker show. Until a pupil chooses, the Learn page shows 5P, the larger course, as 6P is shown for S4/S5.
- The welcome tracks are `eursc_maths67_<year>_<course>`, and picking one sets the S6-S7 course, not the S4/S5 one.
- `partials/maths_course.html` now takes the form's action and its "until you choose" line from the view, so it serves both settings; the S4/S5 output is unchanged.

**Pages.**
- **Learn page:** a group "European School Mathematics S6–S7 (3 periods / 5 periods)", in the maths colour and icon, with its subject link.
- **Lesson:** `/topic/eursc/maths67/<slug>` renders `templates/eursc_maths67/<slug>.html` with `_maths67_topic_context`.
- **Other places:** the practice page, the Practice Quiz, Quick Test and set work (catalogue label "Name (S6 3P)") work through the generator. `('eursc', 'maths67')` becomes a launch path once a lesson is registered (`_launch_paths()`). The constant `GENERATOR_LAUNCH_PATHS` is unchanged, because several smokes pin it. `YEAR_LABELS` gains S6 and S7. The search index names the group "European School Mathematics S6–S7".

**The lesson format.**
- `templates/partials/eursc_maths67_lesson.html`: `hero`, `idea` (a key-idea section, the text beside its figure, ending with its Quick Check), `figure`, `quickcheck` (rendered from the bank by id), `practice_heading`, `card`, `reveal` and `practise`.
- `static/css/s67-lesson.css` (8.3 KB, on demand): the sheets' layout, practice cards and Step chips, and all 37 drawing classes.
  - The sheets' colour variables are defined from Problem Bank tokens.
  - In dark mode the maths colour, the orange and the green take their 300/400 steps, because the 500 steps are too dark to read on dark surfaces.
  - Headings use Problem Bank's serif (D4).
- `static/js/s67-lesson.js`:
  - an animation plays only while 40% of it is on screen in an open section, and starts from the beginning the first time;
  - a pause/play button with `aria-pressed`;
  - under reduced motion the animations are paused and only the still shows;
  - the D9 notes are shown on a wrong pick, and typeset when they hold TeX.

**The fixture.** `templates/eursc_maths67/fixture.html` and `templates/eursc_maths67/figures/fixture_power_rule.svg`, with a 14-item bank. It holds:
- two key-idea sections, the power rule and a number in front;
- an animated figure drawn in the sheets' vocabulary;
- a practice card with its two reveals.

Only the lessons smoke registers it.

**Checks.**
- `scripts/test_eursc_maths67_lessons_smoke.py`. Planted faults were caught: two right options, a note on the key, a mistake that does not give its option, a section without a Quick Check, an in-class instruction, a bad figure. It checks:
  - registry rules;
  - every bank item (answer recomputed, no second right option, each mistake gives its option, at least 12 practice questions, at least 3 per tier, keys on at least three letters);
  - every figure (both versions, accessible name, no script, known classes, under 60 KB);
  - the fixture page (one Quick Check per section, four distinct options, notes on wrong options only, no pre-rendered MathJax, balanced delimiters, no in-class instructions or weeks, `data-origin` on every block, under 200 KB);
  - the course setting across a visitor, sign-up, the welcome track and sign-out;
  - the Practice Quiz (10 questions, no Quick Check repeated), the practice page and the set-work label.
- **Screenshots** (light, dark, phone, reduced motion): no horizontal scroll; the animation plays and pauses; the still shows under reduced motion; a wrong pick shows its note.
- **CSS caps:** `s67-lesson.css` is on the on-demand list of the three size smokes, and the CSS tree cap is raised from 284,900 to 293,400.
- **Unchanged outputs:** GCSE maths and European School S4/S5 maths (both courses) give byte-identical output. That is 3,975 slot hashes at fixed seeds; the variant lists are built under a fixed seed, because one GCSE algebra tier draws a different subset per run, a pre-existing behaviour.

**Changed from the plan.**
- One Quick Check per section, not "at least one".
- The D9 notes are shown by the lesson's own script, so `site.js` and its size cap are untouched.
- The lessons live in `templates/eursc_maths67/`.

**Open for Phase 2.**
- **The sheets are needed again.** The two example pairs are not kept in this workspace (D11). The import tool needs them, for example in the repo's uncommitted `Claude outputs/` folder.
- **Interactive graphs.** David's newer revision lessons (the `revision-lesson-review` protocol) have interactive graphs: an inline `<script>` and a shared `graph-engine.js`, plus an "Edit text / Save a copy" feature.
  - The site's CSP refuses inline scripts, so the import tool must move a sheet's graph code into a static file, with the engine under `static/js/`, and drop the editing feature.
  - This needs the engine and the template lesson (`S6_M3_F2_Quadratic_Functions_v2.html`).

---

## 15. Phase 2: the import tool (2026-11-21)

**Built** (nothing committed). The tool is ready; it has not yet run on David's sheets, because the example pairs are not in this workspace (section 14). It runs on them, and on every new sheet, as soon as they are in `Claude outputs/eursc_maths67_sources/` on the laptop.

**The command.** `python scripts/eursc_maths67_import.py SHEET.html SHEET_Solutions.html [--lesson SLUG] [--out DIR] [--no-round-trip] [--force]`.
- The pair is looked up in the manifest by SHA-256, and its routes send each key idea and question to its lesson. `--lesson` sends everything to one lesson, for a sheet not yet in the manifest; a sheet that is in neither is refused.
- The drafts go to `Claude outputs/eursc_maths67_import/<sheet>/`, laid out as in the repo, so a reviewed draft is installed by copying:
  - `templates/eursc_maths67/<lesson>.html`, the page in the lesson format: the hero from the lede, one `S.idea` per key idea with its figure and captions, one `S.card` per question with its "Answers" and "Step-by-step solution" reveals (steps, Answer, Watch out, and the "revisit" line as links to the sections);
  - `templates/eursc_maths67/figures/<lesson>_<n>.svg` for the ideas' figures, `_q<n>` for a question's drawing and `_s<n>` for a solution's;
  - `<lesson>_bank_stubs.py`, the MCQ stubs;
  - `formulas.json`, every formula with its TeX and round-trip result;
  - `report.md`.
- Exit status 0 when nothing is flagged, 1 when the drafts have points to check, 2 when the reader stopped.

**The parts** (`scripts/s67_import/`, standard library only):
- `dom.py`, a small HTML tree on the standard parser. It restores SVG's mixed-case names (`viewBox`, `keyTimes`, `animateTransform`), which the parser lowercases.
- `sheet.py`, the reader. It reads the header (course and year from the pill), the lede without its "Part 1 / Part 2" sentence, the ideas, questions with their parts and calc markers, the answers at a glance split by part, and the solutions with their steps.
  - It takes out the chrome (fields, print button, weeks, part intros, self-check, footer) and lists each piece.
  - Anything left over, a number out of sequence, a solution without its question or a `<script>` stops the run.
- `mathml.py`, the converter, and `tex2mml.js`, the round trip: MathJax 3.2.2 in Node, one fresh document per formula, an `merror` reported as an error. The comparison drops MathJax's bookkeeping attributes and unwraps rows around one element.
  - Converter fixes found on a 65-formula corpus of the sheets' constructs: `\boxed` (its display-style wrapper), `\%` and the other TeX specials as identifiers, `\underbrace`, `\mathbf` against `\boldsymbol`, and arrays with rules (`|` and `\hline`). The corpus now round-trips completely.
  - The `\displaystyle` wrapper and the ✓ that the prototype missed (section 4) are handled.
  - The TeX is written to read well: no braces around a one-character script, a space where `\log_2 8` would read as `\log_28`, and no `{{`, `{%` or `{#`, which Jinja would take as tags.
- `figures.py`, the slimmer.
  - Rounding and frame dropping as in section 4. The tolerance depends on the attribute: 0.3 unit and one decimal for geometry, 0.005 and three decimals for opacities and scales (0.3 would be visible there).
  - A repeated key time (a jump) is kept, and each side is simplified on its own.
  - Discrete, paced and spline timing, colours, and paths whose commands change are left as they are and reported.
  - Ids get the figure's name as a prefix (`s67-<lesson>-<n>-…`), with their `url(#…)`, `href` and `begin` references, so two figures on one page cannot clash.
- `draft.py`, the drafts: the class map (`key` → `s67-key`, `parts` → `s67-parts`, …), instruction sentences taken out of the text, the MCQ stubs. A part asking to sketch, prove or explain is listed as not an MCQ.

**The frame check is numeric, not screenshots.** SMIL's linear interpolation is exact arithmetic, so the tool evaluates the original and the slimmed animation at every original key time, just before and after it (for jumps), and halfway to the next. Between two of those moments both are straight lines, so this covers every frame a browser can draw. No browser is needed, which matters because the laptop cannot download Playwright's Chromium.

**Changed from the plan.**
- The manifest's routes are now data: `Route(ideas, questions, note)` by number, on the sheet's entry. A solutions entry routes nothing; each solution follows its question. The syllabus smoke checks that no part is routed twice and that none is left out.
- The lessons smoke no longer asks a figure with no animation (a question's graph) for animated and still versions.

**Checks.** `scripts/test_eursc_maths67_import_smoke.py` runs on `scripts/s67_import/sample/`. That is a made-up pair in the sheets' structure, typeset by MathJax 3.2.2 as the sheets were (`make_sample.py`, `typeset.js`): 2 key ideas, one with an animation of 1,087 frames, 3 questions with 5 parts, 54 formulas. It checks:
- every formula converts to the recorded TeX; with MathJax installed, all 54 and the corpus round-trip;
- the figure rules: slimmed within budget, the frame check passes, a planted bent frame is caught, and jumps, ids and number spacing survive;
- the reader, with planted faults: unknown content, a script, a gap in the numbering, a missing solution;
- the drafts: the page compiles and renders through the app (2 sections, 3 cards, no instruction left, under 200 KB); the figures pass the lessons smoke's rules; the stubs are valid Python; a sheet outside the manifest is refused.

Mutations are caught: a converter that writes `\frac` for `\binom`, and a slimmer with 20 times its tolerance. On the sample, the figure goes from 18.9 KB to 2.2 KB.

**Setup on the laptop.** The tool runs with the venv's Python 3.13 (`$HOME/pbvenv`). The round trip needs Node and `mathjax-full@3.2.2`, installed in `$HOME/mjnode`. Without it, `--no-round-trip` runs and the report says the maths is unchecked.

**Next.**
- David's example pairs into `Claude outputs/eursc_maths67_sources/`.
- Run the tool on each. Fix what the reader stops on (a real sheet will differ from the sample somewhere) and every formula flagged. Redraw the figures still over 60 KB: derivative 4 is expected to be one.
- Then Phase 3: the pilot lessons.
- The newer interactive sheets still need `graph-engine.js` and the template lesson: the reader stops on their `<script>`.

---

## 16. Phase 2, continued: the interactive sheets (2026-11-28)

**What arrived.** 63 interactive sheets (v2) in four folders of `Claude outputs/eursc_maths67_sources/`: S6 3P 14, S6 5P 26, S7 3P 9, S7 5P 14.
- Each is one file:
  - Part 1, the key ideas: bullets, a formula box, a worked example, a Watch out, a quick check with its answers, and an interactive graph (an "explorer") beside the text;
  - Part 2, the practice problems;
  - Part 3, the worked solutions, often with an answers-at-a-glance table;
  - one inline script that draws the graphs.
- They weigh 0.30 to 1.08 MB, 80 to 90% of it pre-drawn maths. In the S6 3P derivative sheet, the 453 formulas are 621 of its 741 KB, and the script is 30 KB.
- None uses SMIL animations, so the slimming of section 4 does not apply to them. Their motion is drawn live by the script.

**D3 revised (David, 2026-11-28): one lesson per sheet.** The lesson list is now 75 (section 8): 63 with a sheet and 12 to write.
- In the map, `PLAN` gives each lesson the lines it teaches (`TEACHES`: every line has exactly one) and the lines it also uses (`ALSO`). The S7 3P review lesson goes back over S6 lines (`REVIEW`). The Phase 0 blocks stay as `BLOCKS`, and each line's block in `BLOCK_OF`.
- The two first example pairs are superseded by their interactive versions (`SUPERSEDED`), so they route nothing.
- Line assignments to check in review:
  - 3P S6: `AN04` (the S5 models) is taught by linear, inverse and exponential models; quadratic functions also uses it.
  - 3P S6: `SP06` (passwords, plates, lotteries) is taught by counting, and also used by combinations. `SP07` (probability by counting) is taught by probability rules, and also used by combinations.
  - 3P S6: `SP08` (the formulas from tables and trees) is taught by probability rules, and also used by conditional probability.
  - 3P S7: hypothesis tests teaches `SP15`, `SP17` to `SP19`; errors and normal tests teaches `SP16` (two-tailed, including a mean) and also uses `SP15`.
  - 5P S6: rational functions and inequalities teaches no line of its own. It uses `AN04`, `AN08` and `AN17`.
  - 5P S6: `AN20`, `AN21`, `AN25` and `AN26` (e^x from y′ = y, Euler's and Newton's methods, the full study) have no sheet. They make `5p_exp_log_methods`, to write; exponentials and logarithms also uses `AN26`.
  - 5P S7: the review sheets F1 to F4 and optimisation use `AN01` ("the S6 study applied to the wider set of functions"), which the complete study of a function teaches.
- The syllabus smoke checks: one teaching lesson per line, of its course, year and domain; `ALSO` and `REVIEW` lines that exist; at most one sheet per lesson; every part of a sheet routed; the superseded sheets.

**The tool, extended:**
- **Reader** (`sheet.py`).
  - A v2 sheet is read alone: `eursc_maths67_import.py SHEET`.
  - It also takes out, and lists: the series list (`ol.seq`), the "I can" list, the "More practice" heading, the series number in the title ("5 ·"), the "Part 3" wording, and the print and open-all buttons.
  - A page with a script given with a separate solutions sheet stops the run.
- **Graphs** (`graphs.py`).
  - The CSP refuses inline scripts, so each sheet's script becomes a static file, `static/js/s67/<sheet>.js`, loaded by its lesson only (`S.practise(graphs=...)`).
  - The engine differs from sheet to sheet (55 versions among 63 sheets), so each keeps its own copy, unchanged up to `function init(`. The page code is replaced:
    - it builds only the graphs marked `data-s67="<sheet>"`;
    - it drops the edit mode ("Edit text / Save a copy"), the solutions' open/close buttons and printing.
  - Checks:
    - every graph the page uses is defined (a scanner reads the `EXPLORERS` keys, also when a function builds the object);
    - the page code is the standard one;
    - no `eval` or `new Function`;
    - `node --check`.
- **Drafts** (`draft.py`).
  - The idea macro takes `graph=(kind, name, sheet)` and a single caption.
  - Every class of the sheet becomes `s67-<class>`, styled in `s67-lesson.css`.
  - The sheet's quick checks stay, with their answer reveals, headed **"Try it"**. The section's Quick Check is the platform's MCQ on the progress rail, and two boxes called "Quick check" would confuse.
  - `#sol-N` links point at the practice card.
  - A glance row is split by part when its answers match the parts.
  - The MCQ stubs start with each idea's quick-check items, as candidates for the section's Quick Check.
- **Colours.** Each sheet has its own two colours, and its words name them ("the purple point", "red and blue balls"). The tool reads them and gives the lesson the Problem Bank tokens of the same family (`s67-acc-*`, `s67-alt-*`), so the words stay true and the palette stays Problem Bank's:
  - green: correct;
  - teal: chemistry;
  - blue: brand;
  - violet: XP;
  - amber: streak;
  - red: wrong;
  - indigo: maths, the default.

  The S6 3P statistics sheets are pink and come out red. That is one class per lesson to change if red reads as "wrong".
- **Stylesheet.** `s67-lesson.css` grows from 8.3 to 21.6 KB:
  - the sheets' blocks;
  - the explorer controls;
  - 60 more drawing classes;
  - a closer line spacing for the lesson text.

  It holds no raw colour values. Caps: 22,500 for the file (lessons smoke) and 306,800 for the CSS tree (three size smokes).
- **Converter fixes** found on the real sheets:
  - `\iff`, `\implies` and `\impliedby` (an arrow between two thick spaces);
  - `cases`;
  - `\lim\limits` and `\sum\limits` in a line of text;
  - `\square`.

  The smoke's corpus is now 43 formulas.
- **Batch.** `--all FOLDER [--only TEXT]` writes `summary.md` beside the drafts.

**Results (laptop, 2026-11-28).**
- All 63 sheets read with no issue.
- Maths: 20,410 formulas, every one typeset again identical.
- Graphs: 302 explorers (640 sliders) and 10 scripted figures; every ported script parses.
- Saved drawings: 14 static drawings, all under 60 KB.
- Weight: pages of 41 to 77 KB before compression with the site's frame, against 0.30 to 1.08 MB for the sheets (38.8 MB to 3.7 MB in all).
- 1,535 MCQ stubs.
- Two table classes have no style (`dtab`, `ktab`, one table each); they are dropped and the table keeps the data-table look.

**Browser check (cloud Chromium, the app with its CSP, all 63 drafts):**
- every explorer and scripted figure is built;
- moving a slider changes every explorer;
- no console error and no CSP violation;
- no MathJax error and no raw TeX left;
- no horizontal scroll at 390 px.

Screenshots (light, dark, phone) were looked at. One page load logged a service-worker update error from the test server, not from the lesson.

**Checks.**
- The import smoke adds a v2 sample, `scripts/s67_import/sample/S6_M3_Z9_Sample_Interactive_v2.html`, with a small copy of the engine. On it, it checks:
  - the reader;
  - the port, with planted faults: extra page code, no init, an undefined graph;
  - the draft rendered through the app: the graph marks, the script tag, the colours, "Try it", the card link, no inline script.
- The lessons smoke accepts a review lesson's S6 lines, and a figure without animation (no still needed).

**For Phase 3 (installing the pilots).**
- **The ported scripts:** 63 files, 1.7 MB in `static/js/s67/`, about 27 KB per lesson, loaded only by its lesson and cached. With all of them in place, the six smokes that scan `static/` JS pass (tested in the cloud copy).
- **Each draft still needs:**
  - its Quick Checks, one per section, from the stubs;
  - `data-syllabus` on every section and card;
  - its bank of at least 12 MCQs;
  - the enrichment pass.

  Since the sheets follow David's key-ideas guidelines (bullets, a formula box, a worked example, a Watch out, a quick check), the enrichment pass is lighter than section 6 expected: the S6 3P derivative sheet has 84 to 321 words per idea, against 48 to 107 in its first version. Each draft's report lists the words per section.
- **The 12 lessons to write** are Phase 5.

---

## 17. Phase 3: the pilot lessons (2026-11-28)

**Live (on the laptop, uncommitted).** Three lessons are registered, so the S6–S7 subject now shows on the Learn page with its 3P/5P question:
- S6 3P `3p_derivative`, *The derivative function*, from sheet S6_M3_F5;
- S6 5P `5p_combinations`, *Combinations*, from S6_M5_C2;
- S6 5P `5p_binomial_theorem`, *Pascal's triangle and the binomial theorem*, from S6_M5_C3.

Under D3 revised, the "combinatorics and binomial theorem" pilot of section 9 is these two 5P lessons. Each lesson keeps all five key ideas and all twelve questions of its sheet. The topic page, Practice Quiz, Quick Test and set work run on each bank. Pages weigh 62 to 74 KB before compression, plus the sheet's graph script (26 to 27 KB, cached).

**Semester plan and syllabus.** There is no semester plan for this course, so the syllabus map decides. Each pilot teaches exactly the lines the map gives it (`3p.s6.AN11`–`AN17`; `5p.s6.SP02`; `5p.s6.SP03`–`SP05`). Every section and card names its lines in `data-syllabus`. One gap was found: `SP05` says "finite and infinite sums", and the sheet has only finite ones (filled, below).

**Quick Checks (section 5).** Fifteen, one per section, in `maths67_bank.BANKS`:
- Each is a variant of the section's "Try it" (the same skill, other numbers) or a practice part. It is never a copy of a "Try it" item, because that item's answer sits just above it.
- Every distractor is a named mistake, mostly the sheet's own Watch outs (the slope read as the height, the power not lowered, n(n + 1)/2 for the binomial coefficient, the order counted).
- One is checked by hand: what the graph of f has where f′ changes sign.

**Banks (D7).** 14, 14 and 15 practice MCQs (at least 3 per tier), all from the sheets' practice parts. Their answers sit on all four letters. Every key is recomputed with SymPy from the question. 153 of the 171 computable distractors are recomputed from their mistakes. Every wrong option has a note (D9).

**Enrichment (section 6).** All 15 sections already had the rubric's parts: a rule with its reason, a worked example, a Watch out, a check, and the sheet's interactive graph. The changes are:
- **Added** (`data-origin="added"`):
  - derivative, idea 2: why the power rule works, through the slope of a secant, 2x + h. This was the one section under 120 words (96);
  - binomial theorem, idea 4: an infinite sum in Σ notation, with its value as a limit (`SP05`).
- **Changed:**
  - combinations, idea 5: its decision table becomes the idea's formula box (the only idea without one);
  - series references replaced by named lessons: "(see Functions 4: Rates of change)", "(sheet 1)" three times, "sheet 2" twice.
- **Not done, for David:**
  - four sections run over about 250 words, where the rubric says split: derivative 4 (296, with its table), combinations 1 (283), combinations 3 (277), binomial theorem 2 (263). Splitting renumbers the sheet's key ideas, which the sheets refer to ("Key idea 3"), and adds a Quick Check each. They stay as the sheets have them until David decides.
  - No "Before you start" recap: the rate-of-change lesson comes before the derivative on the path, and counting before combinations.

**Platform changes, now that the subject is live.**
- The badge catalogue gains the subject's three badges; they are named "European School Maths S6–S7" (`models/topic_status.py`).
- Lesson search gets the same group name, and it indexes the lesson text from `templates/eursc_maths67/` (`models/lesson_search.py`).
- Two smokes follow the live state:
  - the welcome smoke checks against `_launch_paths()`, not the fixed `GENERATOR_LAUNCH_PATHS`;
  - the E11 Phase 2 smoke counts 62 badges.
- Question-of-the-day tracks stay out (section 9, "Later").

**Checks.** The lessons smoke now covers every registered lesson, not only the fixture:
- A section is cut at the next section, not at its first `</details>`. A real section holds the "Try it" answers, so the old split saw no Quick Check. A planted section without its Quick Check is caught.
- Every section and card of a real lesson carries `data-syllabus` (planted fault caught).
- The Practice Quiz, the practice page and the set-work label are checked for every lesson.
- With no course chosen, the Learn page shows no 3P lesson.
- Bank expressions run in one namespace, so a lambda or a comprehension sees the names; `a` and `b` were added.

**Browser check** (cloud Chromium, the app with its CSP, light and dark):
- all 15 graphs built and responsive;
- no console error and no CSP violation, apart from one service-worker update error from the test server after a reload;
- no MathJax error and no raw TeX;
- a wrong pick shows its note;
- answering the five Quick Checks fills the rail to "5 of 5 sections · 100%";
- no horizontal scroll at 390 px.

Screenshots were looked at.

**Questions for David's review** (the rubric is adjusted to his answers):
1. Are the Quick Checks right as variants of the "Try it" items?
2. Should the four long sections be split?
3. Is the wording of the two additions right?
4. The sheet text keeps its "Key idea N" cross-references. The page numbers its sections 1 to 5 but does not say "Key idea". Is that clear enough?
5. Is anything in the three lessons outside what he teaches in S6?

**David's review (2026-11-28) and the revision.**
- His answers:
  1. Quick Checks as variants of "Try it": yes.
  2. Split the four long sections: yes.
  3. The two additions: fine as they are.
  4. "Key idea N" references: clear enough.
- **Rubric adjusted** (sections 5 and 6): the variant rule; splitting even when it renumbers the sheet's ideas, with the references renumbered; what a split part gets.
- **Splits.** The lessons now have 6, 7 and 7 sections:

  | Lesson | Sheet idea | Becomes |
  |---|---|---|
  | Derivative | 4 | 4 *Sketching the graph of f′ from the graph of f* (the explorer); 5 *Reading the graph of f′ to describe f* (a new still figure) |
  | Combinations | 1 | 1 *Combinations: when the order does not matter* (the explorer); 2 *A member who must be in; choosing, then arranging; grid routes* (a new grid figure) |
  | Combinations | 3 | 4 *Choosing from groups, and splitting into groups*; 5 *"At least" and "at most"* (the explorer) |
  | Binomial theorem | 2 | 2 *Proving formulas with factorials*; 3 *Proving formulas by counting* (the explorer) |
  | Binomial theorem | 4 | 5 *Sum notation*; 6 *The general term* (the explorer) |

  The binomial theorem's idea 4 was not one of the four. The added infinite sum took it to 283 words, so the same rule split it too.
- **What each new part got** (all marked as added):
  - five Quick Checks: an interval where f′ < 0, choosing then arranging singers, "at least one girl", a factorial quotient, a Σ sum. Each has its distractors recomputed from their mistakes, except the interval, which is checked by hand;
  - worked examples for the f′ reading, the grid route and Σ notation;
  - Watch outs for the f′ reading, grid routes, "at least one", factorials and Σ;
  - formula boxes for the f′ reading, the second combinations part, and factorials;
  - two still figures in the drawing classes: `3p_derivative_read_fprime.svg` (4.2 KB) and `5p_combinations_grid_route.svg` (1.4 KB). The grid figure's caption writes C(5, 2) in plain text, as the graphs do: TeX in that caption made MathJax fail.
- **Sheet text changed** by the splits:
  - the questions and answers of a split example are divided between the parts (combinations: Lina; binomial theorem: Pascal's rule proved "again, by counting");
  - "use the table the other way round" now says "the table of Key idea 4";
  - "prove it by counting" now says "prove a formula by counting";
  - a "Try it" whose context was in the other part now restates it;
  - references renumbered: "Key idea 4" to 6 (combinations) and "Key idea 2" to 3 (binomial theorem).
- Every section is now between 109 and 241 words. The shortest, *Sum notation*, is just under the fill-in mark of about 120, and it has its added example and Watch out.
- **Checks.** The lessons smoke passes with 20 Quick Checks. The browser check shows every graph built, no MathJax error, and rails that fill to 6 of 6, 7 of 7 and 7 of 7. Screenshots of the new parts were looked at.

---

## 18. Phase 4: the S6 lessons (2026-11-28)

**Scope.** David asked for S6 only, then a stop for his review before S7. The 37 S6 sheets that were not pilots are translated, installed and registered: 13 for S6 3P and 24 for S6 5P. With the three pilots, every S6 lesson that has a sheet is live (14 for 3P, 26 for 5P). `5p_exp_log_methods` has no sheet, so it waits for Phase 5. S7 is not started.

**Semester plan and syllabus.** There is no semester plan for this course, so the syllabus map decided every lesson, as in Phase 3. Each lesson teaches the lines the map gives it, and every section and card names its lines in `data-syllabus`. Where the map gives a lesson a line its sheet does not teach, the line was added (marked `data-origin="added"`):
- `3p_conditional_probability`: a new section, *Sensitivity, specificity and accuracy of a test* (SP11).
- `3p_binomial`: grid paths as a Try it (SP21); the same mean with a different spread (SP23). SP25 is only partly covered: the sheet has no simulation.
- `3p_models_overview`: SP26 "statistical models" is only one added line pointing to the binomial lesson. There is no O1 overview sheet for counting and probability.
- `5p_sequences`: a sequence from its first terms (AL05); the sequences \((-1)^n\) and \((-1)^n/n\) (AL10).
- `5p_graph_transformations`: the graph of an inverse function as a reflection in y = x (AN08).
- `5p_line_equations`: loci, through the perpendicular bisector (GE01).
- `5p_counting`: tree diagrams and their limits (SP01).
- `5p_random_variables`: the uniform case and linear combinations, E(aX + b), Var(aX + b), σ(aX + b) (SP14).
- `5p_binomial`: a new section, *The Poisson approximation* (SP16). The Galton board (a context in SP17's note) is not added.
- `5p_vectors_distance`: the map gives it GE02 only, but components, sums, multiples and parallel vectors are S5 review with no S6 line. Those sections are tagged with the lines they prepare (GE01, GE04).

**Rubric applied** (sections 5 and 6, as adjusted after the Phase 3 review):
- A section over 260 words is split, and the "Key idea N" references are renumbered.
- A section under about 110 words, or one without an example, a Watch out or a formula box, gets the missing part, marked as added.
- Each section has one Quick Check: a variant of its "Try it", never a copy.
- Each bank has at least 12 practice MCQs (at least 3 per tier), from the sheet's practice. Every key is recomputed with SymPy, or checked by hand with a reason given.
- References to other sheets ("sheet 2", "Functions 10", "Lessons 1 to 4") now name the lesson ("see the lesson on combinations").

**The lessons.** The section count is after the splits and additions; the bank is Quick Checks + practice.

| Lesson | Sections (sheet ideas) | Bank | Main changes |
|---|---|---|---|
| `3p_functions_from_graphs` | 6 (5) | 6 + 15 | idea 4 split, with a new still figure `3p_functions_from_graphs_sign.svg` |
| `3p_quadratic_functions` | 7 (7) | 7 + 15 | fills: why −b/2a, why Δ decides, two formula boxes, two Watch outs |
| `3p_linear_inverse_exponential` | 6 (6) | 6 + 15 | one formula box added |
| `3p_rate_of_change` | 8 (5) | 8 + 15 | ideas 1, 2 and 5 split |
| `3p_derivative_applications` | 8 (6) | 8 + 14 | ideas 3 and 5 split, with a new still figure `3p_derivative_applications_extrema.svg` |
| `3p_periodic_models` | 7 (6) | 7 + 15 | idea 6 split |
| `3p_counting` | 7 (7) | 7 + 15 | references only |
| `3p_combinations` | 6 (5) | 6 + 16 | idea 1 split, as in the 5P pilot |
| `3p_probability_rules` | 7 (5) | 7 + 15 | ideas 1 and 2 split |
| `3p_conditional_probability` | 6 (5) | 6 + 15 | added section 5 (SP11) |
| `3p_random_variables` | 6 (4) | 6 + 15 | ideas 1 and 2 split, with a new bar chart `3p_random_variables_girls.svg` |
| `3p_binomial` | 5 (4) | 5 + 14 | idea 2 split; SP21 and SP23 added |
| `3p_models_overview` | 8 (5) | 8 + 16 | three splits |
| `5p_complex_numbers_intro` | 5 (5) | 5 + 17 | one line added to idea 2 |
| `5p_sequences` | 4 (4) | 4 + 17 | AL05 and AL10 added |
| `5p_functions_domain_range` | 6 (6) | 6 + 16 | none |
| `5p_function_properties` | 5 (4) | 5 + 17 | idea 1 split |
| `5p_combining_functions` | 5 (5) | 5 + 17 | references only |
| `5p_inverse_functions` | 4 (4) | 4 + 16 | one line added to idea 4 |
| `5p_graph_transformations` | 7 (7) | 7 + 17 | AN08 added |
| `5p_rational_functions` | 4 (4) | 4 + 12 | references only |
| `5p_limits` | 7 (6) | 7 + 16 | idea 1 split |
| `5p_derivative` | 5 (4) | 5 + 17 | idea 1 split |
| `5p_differentiation_rules` | 6 (6) | 6 + 18 | two lines added (the slope of sin; the third derivative) |
| `5p_derivative_applications` | 8 (6) | 8 + 15 | ideas 1 and 3 split |
| `5p_exp_log` | 8 (5) | 8 + 17 | three splits |
| `5p_vectors_distance` | 5 (5) | 5 + 17 | syllabus tags (above) |
| `5p_line_equations` | 4 (4) | 4 + 15 | GE01 loci added |
| `5p_circles` | 6 (6) | 6 + 17 | references only |
| `5p_intersecting_lines` | 4 (4) | 4 + 15 | none |
| `5p_scalar_product` | 7 (6) | 7 + 18 | idea 5 split |
| `5p_projection_distances` | 5 (4) | 5 + 16 | idea 1 split |
| `5p_velocity_vectors` | 5 (5) | 5 + 16 | import artefacts fixed (below) |
| `5p_counting` | 8 (6) | 8 + 18 | ideas 1 and 4 split; SP01 added |
| `5p_probability` | 6 (6) | 6 + 18 | none |
| `5p_random_variables` | 7 (4) | 7 + 18 | ideas 1, 2 and 3 split; SP14 added |
| `5p_binomial` | 7 (3) | 7 + 16 | all three ideas split; added section 7 (Poisson) |

All 40 S6 banks hold 879 MCQs.

**Fixes to David's sheets** (in the lessons; the sheets themselves are unchanged):
- `3p_random_variables`, question 1(b): "Find the variance P(X ≥ 2)" now reads "Find P(X ≥ 2)".
- `5p_line_equations`, question 1: the answer labels were doubled ("(a) (a) …").
- `5p_scalar_product`, idea 1: the example printed the first vector as (2, 5) but computed with (2, −3).
- `5p_random_variables`, question 4: the short answers were one part off ("(b) 0.6 (c) 0.85 (d) 1.7"). They now read "(b) 0.6 and 0.85 (c) 1.7".
- `5p_velocity_vectors` (import artefacts): 16 points had lost the comma between their coordinates ("(7 5)"), and 10 answer labels were doubled. The doubled-label artefact is also in the S7 drafts `3p_functions_review`, `3p_bivariate_statistics` and `5p_optimisation`, to fix in the S7 phase.

**Test changes** (`scripts/test_eursc_maths67_lessons_smoke.py`):
- `WEEKS_AS_UNIT`: `3p_models_overview` may write "weeks 3", because its virus and website problems count in weeks.
- `limit` is added to the bank namespace.
- `_same` compares equal keys first, because `oo − oo` is `nan`.

**Checks.**
- The lessons smoke passes: 41 lesson pages (the fixture included), 893 MCQs, 20 figures.
- Browser check of all 37 new lessons (cloud Chromium, the app with its CSP), with `scratchpad/s67browser/check_s6.py`: status 200, every explorer and figure built, no MathJax error and no raw TeX, as many Quick Checks as sections and each answered right, no horizontal scroll at 390 px.
- The full suite passes on a snapshot of the tree: all 134 smokes.

**For David's review:**
1. The two added sections (`3p_conditional_probability` 5, `5p_binomial` 7) and the other syllabus fills above.
2. `5p_vectors_distance`: should its S5 review sections stay, tagged as they are?
3. The sheet fixes: should they also go into the sheets?
4. Then S7: 23 lessons with a sheet (9 for 3P, 14 for 5P).

**David's review (2026-11-28).**
1. The two added sections and the other syllabus fills: right.
2. The S5 review sections of `5p_vectors_distance` stay, tagged as they are.
3. The sheet fixes go into the sheets too. Done the same evening, after checking each fix against the sheet itself. The corrected sheets are new `_v3` copies in `Claude outputs/eursc_maths67_sources_corrected/`; the `_v2` files are kept, and the import tool still reads them.
   - Real errors in the sheets, now fixed in the `_v3` copies:
     - `S6_M3_R1` question 1(b): "Find the variance P(X ≥ 2)" now reads "Find P(X ≥ 2)".
     - `S6_M5_V5` key idea 1 example: the first vector printed as (2, 5) is now (2, −3), as the calculation uses. The formula was typeset again with MathJax 3.2.2 (SVG, with its own glyphs) and checked in a browser.
     - `S6_M5_D1` question 4, answers at a glance: "0.6; 0.85" made 0.85 look like the answer to (c). It now reads "0.6 and 0.85", as the other rows do.
   - Import artefacts, not errors in the sheets (the sheets are unchanged):
     - `S6_M5_V2` question 1 and `S6_M5_V7`: the sheet's answers at a glance already carry "(a)" and "(b)", and the draft writer added its own labels too.
     - `S6_M5_V7`: the converter lost the comma inside some points, such as (7, 5).
     - Open point for the import tool: `scripts/s67_import/draft.py` `_answers` should not add a label the answer already starts with. Three S7 drafts show the same doubled labels, and each S7 lesson fixes its own.
4. S7 starts (section 19).

## 19. Phase 4: the S7 lessons (2026-11-28)

**Scope.** After the review in section 18, the 23 S7 sheets are translated, installed and registered: 9 for S7 3P and 14 for S7 5P. Every S6 and S7 lesson that has a sheet is now live (63 lessons). The S7 lessons without a sheet wait for Phase 5: `3p_area_approximation` and `3p_integration` for 3P, and nine for 5P (complex numbers, geometry in space, statistics).

**Semester plan and syllabus.** There is still no semester plan for this course, so the syllabus map decided every S7 lesson, as for S6. None was made from a semester plan. Each lesson teaches the lines the map gives it, every section and card names its lines, and the lines the sheets do not teach were added (marked `data-origin="added"`):
- `3p_exp_log_models`: a new section 5, *In the long run: levelling off, logistic growth and log scales* (AN06 long-term behaviour and the logistic model; AN08 increasing and decreasing change, logarithmic scales).
- `3p_continuous_distributions`: the normal approximation to the binomial, one line and a formula-box line (SP13).
- `5p_functions_review`: a new section 5, *The bisection method* (AN01). The sheet's file name says "Bisection", but it does not teach it.
- `5p_improper_volumes`: a new section 3, *Numerical integration: the rectangle and trapezium rules* (AN08). The file name says "Numerical", but the sheet does not teach it. Monte Carlo and Torricelli's trumpet (contexts in AN08's note) are not added.
- `3p_functions_review` is a review lesson: its sections are tagged with the S6 lines they review (`3p.s6.*`).
- The map gives several S7 5P function lessons only "also uses AN01". Their sections are tagged AN01, and AN02, AN03 and AN05 where they teach them.
- `5p_definite_integral`: the properties of the integral (linearity, joining, swapping the ends, comparing) are tagged AN06, the line that names them.
- `3p_integration_applications`: section 2 and question 11 also carry AN09 (rectangles), because the area-approximation lesson has no sheet yet.

**Rubric applied:** as in section 18 (splits over 260 words with the references renumbered, fills marked as added, one Quick Check per section as a variant of its Try it, at least 12 practice MCQs with 3 per tier, every key recomputed with SymPy or checked by hand with a reason). Method tables and step lists became a formula box with an added worked example, a Watch out and a Try it, as in Phase 3. In `5p_improper_volumes` the references "(Integration 3)" and "(Functions 5)" were dropped instead of renamed: the topic names say enough, and the lesson names would take section 1 over 260 words.

**The lessons.**

| Lesson | Sections (sheet ideas) | Bank | Main changes |
|---|---|---|---|
| `3p_functions_review` | 8 (6) | 8 + 14 | ideas 1 and 4 split; method table as a formula box; S6 tags |
| `3p_exponential_function` | 5 (5) | 5 + 14 | none |
| `3p_natural_logarithm` | 5 (5) | 5 + 17 | a formula box added to idea 3 (the GDC) |
| `3p_exp_log_models` | 5 (4) | 5 + 15 | added section 5 (AN06, AN08) |
| `3p_integration_applications` | 6 (5) | 6 + 18 | idea 1 split |
| `3p_bivariate_statistics` | 6 (4) | 6 + 15 | ideas 1 and 3 split |
| `3p_continuous_distributions` | 6 (4) | 6 + 16 | ideas 2 and 4 split; SP13 added |
| `3p_hypothesis_testing` | 6 (5) | 6 + 14 | idea 3 split; the five steps in a formula box |
| `3p_test_errors` | 4 (3) | 4 + 17 | idea 3 split |
| `5p_arithmetic_geometric_sequences` | 6 (5) | 6 + 17 | idea 3 split |
| `5p_sums_of_terms` | 6 (5) | 6 + 17 | idea 5 split |
| `5p_functions_review` | 5 (4) | 5 + 13 | added section 5 (bisection) |
| `5p_composite_inverse` | 7 (6) | 7 + 15 | idea 5 split; method list as a formula box |
| `5p_trig_functions` | 6 (6) | 6 + 20 | references only |
| `5p_exp_log_functions` | 7 (6) | 7 + 16 | idea 3 split; method table renumbered |
| `5p_limits_growth` | 5 (5) | 5 + 14 | method table as a formula box |
| `5p_asymptotes` | 5 (5) | 5 + 14 | method steps as a formula box, with an added example |
| `5p_function_study` | 7 (5) | 7 + 15 | ideas 2 and 4 split |
| `5p_optimisation` | 6 (5) | 6 + 15 | idea 2 split |
| `5p_primitives` | 5 (5) | 5 + 18 | references only |
| `5p_definite_integral` | 5 (4) | 5 + 18 | idea 2 split |
| `5p_integration_techniques` | 6 (6) | 6 + 16 | none |
| `5p_improper_volumes` | 3 (2) | 3 + 17 | added section 3 (numerical integration) |

The 23 S7 banks hold 495 MCQs; with S6, 1,374.

**Import artefacts fixed in the lessons** (the sheets are right): the doubled answer labels ("(a) (a) …") in `3p_functions_review` question 5, `3p_bivariate_statistics` question 9 and `5p_optimisation` question 5. No real error was found in the S7 sheets: every card answer and every Try it was recomputed.

**A rendering fix in the banks.** The S7 banks, and some formula boxes and examples added to S7 lessons, wrote a derivative as `f\prime(x)`. MathJax draws a bare `\prime` as a large low stroke, so it read like "f/(x)". All 155 cases are now `f^{\prime}(x)`, which draws f′(x), as the S6 banks' `f'(x)` does.

**Test changes.**
- `scripts/test_eursc_maths67_lessons_smoke.py`: `tan` is added to the bank namespace.
- `lesson_5p_intersecting_lines.py` (S6): an option string with `\(` is now a raw string. Python warned about an invalid escape.

**Checks.**
- The lessons smoke passes: 64 lesson pages (the fixture included), 1,388 MCQs, 20 figures.
- Browser check of all 23 S7 lessons, as for S6: status 200, every explorer and figure built, no MathJax error, no raw TeX, every Quick Check answered right, no horizontal scroll at 390 px. The 21 lessons the prime fix touched were checked again after it.
- The full suite passes on a snapshot of the tree: all 134 smokes.

**For David's review:**
1. The four added sections and the other syllabus fills above.
2. Phase 5: the 12 lessons no sheet covers (`5p_exp_log_methods` in S6, the 11 in S7), written in the same format from the syllabus.

**David's review (2026-11-28).**
1. The four added sections and the other syllabus fills: right.
2. Phase 5 starts (section 20).
3. Two references left in the S7 lessons were renamed at the start of Phase 5: "(Quick check 1, question 2)" and "(Quick check 2, question 2)" in `5p_primitives` now read "(the second Try it below)", and "as in Functions 1" in `3p_natural_logarithm` now reads "as in the review of functions and derivatives".

---

## 20. Phase 5: the lessons no sheet covers (2026-11-29)

**Scope.** The 12 lessons that no sheet covers are written from the syllabus, in the format of the translated lessons: key ideas with an interactive explorer each, a formula box, a worked example, a Watch out and a Try it; practice cards with step-by-step solutions; one Quick Check per section; a bank of at least 12 practice MCQs with 3 per tier. With them, every line of the four course-years sits in a lesson: 75 lessons and the fixture.

**Semester plan and syllabus.** There is no semester plan for this course, so the syllabus map decided every lesson, as in Phase 4. None was made from a semester plan. Every section and card names its lines, and all 37 lines the map gives these lessons are taught. Everything on these pages is new, so sections and cards carry `data-origin="written"`. On the lines' notes and limits:
- GE09 (distances): the note "skew lines and spheres as investigations" is not on the page; investigations are David's to set. The angle between skew lines (GE10) is taught.
- SP02 and SP03: correlation and causation, other models by trial and error, and outliers are taught (sections 2, 3 and 5 of `5p_bivariate_statistics`).
- SP06: "no theoretical development": probabilities as areas, from a histogram whose classes narrow, with no limit argument.
- SP09: the centre of gravity is the picture for E(X) (an explorer and a card).
- SP10: the central limit theorem is discussed in section 1 and used in one card; the normal approximation uses the limit \(npq > 9\) and the continuity correction. The exponential distribution is section 5 of `5p_normal_distribution`, as the map gives it.
- SP12 (technology): a GDC-fitted example and an explorer that fits a curve to a histogram of 200 times.

**Choices for consistency with the translated lessons.** The regression line is \(y = mx+p\) with the strength bands of `3p_bivariate_statistics` (\(|r| > 0.8\) strong, \(0.5\le|r|\le 0.8\) moderate, below 0.5 weak); the covariance and variances use \(\frac{1}{n}\), as the GDC's σ. Geometry in space writes vectors as columns and lines as \(\vec r = \vec a+t\,\vec u\), as `5p_lines_3d` does. The 3D explorers draw on a canvas frame with a "turn the view" slider.

**The lessons.**

| Lesson | Lines | Sections | Explorers | Cards | Bank |
|---|---|---|---|---|---|
| `5p_exp_log_methods` (S6) | AN20 AN21 AN25 AN26 | 6 | 6 | 13 | 6 + 17 |
| `3p_area_approximation` | AN09 to AN12 | 5 | 5 | 10 | 5 + 15 |
| `3p_integration` | AN13 to AN19 | 7 | 7 | 11 | 7 + 17 |
| `5p_complex_numbers` | AL01 to AL03 | 6 | 6 | 10 | 6 + 16 |
| `5p_complex_roots` | AL04 | 4 | 4 | 10 | 4 + 15 |
| `5p_lines_3d` | GE01 to GE03 | 5 | 5 | 10 | 5 + 17 |
| `5p_vector_product` | GE04 GE05 | 5 | 5 | 9 | 5 + 13 |
| `5p_planes_intersections` | GE06 to GE08 | 6 | 6 | 10 | 6 + 15 |
| `5p_distances_angles_3d` | GE09 GE10 | 6 | 6 | 10 | 6 + 16 |
| `5p_bivariate_statistics` | SP01 to SP05 | 6 | 6 | 10 | 6 + 16 |
| `5p_continuous_distributions` | SP06 to SP09 | 6 | 6 | 10 | 6 + 16 |
| `5p_normal_distribution` | SP10 to SP12 | 6 | 6 | 10 | 6 + 16 |

The 12 banks hold 257 MCQs; all banks together, 1,645. Each lesson's explorers are in `static/js/s67/<slug>.js`: the shared engine of the translated lessons, then the lesson's own explorers.

**How they were checked.** Every card answer, Try it and example was recomputed (SymPy or by hand); every bank key is a SymPy expression where the answer is a value, and the distractors that come from a named mistake are recomputed from that mistake. The answer letters are spread over A to D.

**Fixes outside these lessons, found on the way.**
- Import artefact: 13 exponents flattened in titles, tags and ledes ("x2" for x²) are restored in `3p_counting`, `3p_exp_log_models`, `5p_exp_log`, `5p_exp_log_functions`, `5p_limits_growth`, `5p_definite_integral` and `5p_improper_volumes`.
- Bank strings are not run through the lesson markup, so a variable is written `\(x\)` in a bank, never `*x*`.

**Test changes.** `scripts/test_eursc_maths67_lessons_smoke.py`: `asin` and `acos` are added to the bank namespace, for the keys of angles in degrees.

**Checks.**
- The lessons smoke passes: 76 lesson pages (the fixture included), 1,645 MCQs, 20 figures.
- Browser check of the 12 lessons: status 200, every explorer built, no MathJax error, no raw TeX, every Quick Check answered right, and no formula wider than its column at 1,100 or 390 px. Each lesson's explorers were also looked at in a screenshot.
- Every syllabus line the map gives these lessons appears in its lesson.
- The full suite passes on a snapshot of the tree: all 134 smokes.

**For David's review:**
1. The 12 lessons, all written from the syllabus (no semester plan).
2. The choices above: the GE09 investigations left out; \(\frac{1}{n}\) in the covariance; the exponential distribution inside the normal lesson.

**David's review (2026-11-29).** Phase 5 accepted; start Phase 6. He asked that the slider graphs also work in the app installed on a phone (section 21).

---

## 21. Phase 6: the independent review, and the lessons as a phone app (2026-11-30)

**The review.** Six reviewers who had not built the lessons read all 75 against the plan, the syllabus map and David's lesson rules: S6 3P (14 lessons), S6 5P in two halves (14 and 13), S7 3P (11), S7 5P in two halves (12 and 11). Each recomputed every worked example, Try it, formula box, card answer, Quick Check and bank key (SymPy), checked every wrong-option note against its option, drove every explorer through its sliders and choice buttons (about 8,000 settings in all, edge cases included) and compared the readouts with its own values, and checked each page at 390 px. Their brief and fix rules are kept with the session's review scripts (`/tmp/claude-0/review6/`, not in the repo).

They reported **166 findings: 34 major, 132 minor.** No worked example on a page was wrong except the ones below; most findings were wrong-option notes, explorer wording, consistency of terms and formulas too wide for a phone.

**Majors fixed (all):**
- Maths on a page: `3p_derivative_applications` said the hill path is steepest at x = 30 m (27 %); the way down at x = 90 m (−81 %) is steeper. `5p_velocity_vectors`: the rule "180° minus the calculator's angle" is now "minus the size of the angle", with a worked case. `5p_exp_log_methods` card 5: the Euler error first drops below 0.001 at n = 1359, not 1360. `3p_bivariate_statistics`: r ≈ 0.996, not 0.997 (card 2 and three bank items). `3p_continuous_distributions` section 6: a Try it now gives its distribution.
- Banks: wrong option values or notes in `3p_exp_log_models` (two), `3p_integration`, `3p_hypothesis_testing`, `3p_bivariate_statistics`, `5p_intersecting_lines`, `5p_complex_numbers`; five yes/no items where a second option had the right answer for a wrong reason now say "Choose the answer with the right reason"; a Bayes Quick Check in `5p_probability` now carries its own data; six banks wrote a prime as `\'` (a red MathJax error), now `^{\prime}`.
- Explorers: `vt` gave a negative distance; `family`, `modarg` and `coords` squared negative numbers without brackets (−2.5² for (−2.5)²); `motion` (missing braces) said "at rest" at t = 0 for any start speed; `chooser` and `which` named the wrong key ideas.
- Syllabus: `3p_bivariate_statistics` now teaches SP07's transformed data (a line in section 5 and card 10 (e), marked added). In `3p_counting` and `3p_combinations`, arrangements with identical objects and combinations with repetition are 5P content (5p.s6.SP02); David's sheets taught them in 3P. At David's request (2026-11-30) they are removed: `3p_counting` loses section 6 (identical objects, explorer `repeats`), Step 4 and example (d) of the last section, card 9 (arranging letters) and card 10 (grid routes by n!/(a!b!); grid routes stay in `3p_combinations` with nCr), and the bank items `apple_words`, `level_words`, `statistics_words` and `grid_routes_4_3`; its `chooser` explorer now offers "all n in a row" without identical objects. `3p_combinations` loses section 4 (combinations with repetition, explorer `scoops`), card 7, the extension line of the last section's box and its example (c), and the bank items `scoops_repeat` and `cups_5_flavours`. The lessons now have 6 and 5 sections, 10 and 11 cards; the banks 6 + 12 and 5 + 15.
- Phone layout: the population table in `3p_rate_of_change` card 1 and the data tables in `5p_random_variables` card 10 and `3p_bivariate_statistics` are no longer cut off at 390 px; Quick Check options no longer run off their button (below).

**Minors fixed:** wrong-option notes rewritten where they did not explain their option, and repeated or impossible distractors replaced (about 50 items); answer letters spread so that every bank uses each letter at least three times; terms made consistent within each course-year (x-intercepts, slope, table of variations, indeterminate, Cartesian, quadrant, left rectangles, GDC in 3P and calculator in S6 5P, "type I and II" noted); stale references to sheets, parts and key ideas renumbered; explorer readouts tidied (no "1x", "+ −3", "2 × −3", "= " after a verb; exact values with "=", rounded ones with "≈"); every practice card now has an "Answers" reveal with part labels (84 cards had none) and an Answer box; long chains of formulas no longer held in one no-wrap span; three skill lines with flattened exponents; programming bullets for AN07, AN18 and SP15; AN27's period, amplitude and phase.

**Not done, on purpose:**
- Section length. The reviewers counted a section's words with its Try it block, and found about 25 sections over 260. The rubric David approved in Phase 3 counts a section without its Try it block; by that count only `5p_limits_growth` section 2 was over, and a bullet that repeated the asymptotes lesson was cut. `3p_hypothesis_testing` section 1 also lost two sentences that repeated its Watch out.
- `3p_area_approximation`, `3p_integration` and the other written lessons keep "Step 1 … Step 2 …" inside one bullet.
- The calc chip's tooltip says "calculator" in 3P too (a shared partial).

**The lessons in the installed app (David, 2026-11-29).** Problem Bank is a PWA (`static/manifest.webmanifest`, `static/js/sw.js`: scripts network-first, pages network-first). A check script opened all 75 lessons in Chromium as a phone (360 px, touch, standalone display mode) and tapped every slider: each moved and redrew its graph, but on phones a long label left many sliders very short (under 120 px; the shortest 24 px). Changes:
- `static/css/s67-lesson.css`: below 520 px each slider's label sits on its own line and the slider takes the full width; on touch screens the sliders are 34 px tall and the Play/Reset buttons 36 px; `.ctrls label .nc` keeps a Greek letter lower case in a slider label (the labels are upper case).
- `templates/partials/eursc_maths67_lesson.html`: a Quick Check option is wrapped in `<span class="s67-opt">`, so text and formulas wrap inside the button on a phone; the stylesheet and the explorer scripts are loaded with `?v=2`.
- The S7 complex-number explorers label their angle sliders "θ (× π/12)".
- Inline formulas on phones: a scan of all 75 lessons at 390 px found 129 inline formulas sticking out of their box in 38 lessons, most of them in the translated S6 lessons (the reviewers had counted only page-level scroll). They are split at their top-level relation signs (=, ≈, ≤, …) into pieces that can wrap, and 84 no-wrap spans that held a chain of formulas now hold only the last formula and its punctuation. What is left are numbers in table cells (the limits guide tables, the exact-values table, the k-table), which scroll with their table.

**Sheet errors, corrected in copies.** Three of the errors above were in David's sheets, so, as in Phase 4, they are also fixed in `_v3` copies on his laptop (`Claude outputs/eursc_maths67_sources_corrected/`, not in the repo): `S6_M3_F6_Using_Derivatives_v3.html` (the way down is steepest), `S6_M5_V7_Velocity_Motion_v3.html` (180° minus the size of the calculator's angle) and `S7_M3_S1_Bivariate_Statistics_v3.html` (r ≈ 0.996).

**The service worker.** `static/js/pwa.js` asks each registration to update once after a cache migration; a rejected update ("the object is in an invalid state", seen when a page closes during the update) was an unhandled error. It is now caught (`reg.update().catch(…)`), and `base.html` loads `pwa.js?v=6`.

**Checks.**
- The lessons smoke passes: 76 lesson pages (the fixture included), 1,639 MCQs after the removals, 20 figures. Every explorer script parses (`node --check`).
- Browser check of all 75 lessons after the fixes: status 200, every explorer built, every Quick Check answered right, no MathJax error, no raw TeX, no console error, no horizontal scroll at 390 px.
- As the installed app on a 360 px phone (standalone, touch): no horizontal scroll on any lesson; every visible slider is at least 129 px wide (before: 24 px); a tap on each of the 766 sliders lands on the slider and moves it (the few that do not change their value are held by another slider, as designed).
- The full suite passes on a snapshot of the tree: all 134 smokes.

**David's review (2026-11-30).**
1. The two 5P topics in the S6 3P counting lessons: removed (above).
2. The section-length rule stays as it is (the Try it block is not counted).
3. The steps in the written lessons stay inside one bullet.

**Test changes.** `scripts/test_eursc_maths67_import_smoke.py` expects the explorer scripts at `?v=2`. The site's CSS total (cap 306,800 B in `test_u8_a11y_smoke.py` and `test_zorp_charm_smoke.py`) is kept under the cap by writing the new phone rules compactly.

## 22. Context and layout: the complex numbers pilot (2026-12-07)

David looked at `5p_complex_numbers_intro` (S6 5P) on 2026-12-07 and asked for two changes, on this lesson first, before the other lessons follow:
- **Context.** The sheets were written for revision, so a lesson starts straight with how to do things. A lesson on the platform also has to say what the idea is and why it is needed (what a complex or an imaginary number is).
- **Layout.** All the text sat in the left column and the figure in the right one, so below the figure the right column was empty.

**Context added** (all marked `data-origin="added"`, D8):
- A new section 1, "What is a complex number?": why x² = −1 has no real solution, the number i with i² = −1, imaginary numbers, a + bi with its real and imaginary parts, the real numbers inside ℂ, and equal complex numbers (moved from the sheet's idea 1). It has a new still figure, `figures/5p_complex_numbers_intro_sets.svg` (the nested sets ℕ to ℂ, with two example numbers in each), a table example, a Try it, and a new Quick Check (`parts`: the imaginary part of 4 − 7i).
- The sheet's idea 1 becomes section 2, "Powers of i": why the powers repeat every four (i³ and i⁴ worked out), a Watch out for the remainder 0, and a second Try it.
- Sections 3 to 6 (the sheet's ideas 2 to 5) each open with a short paragraph on what the idea is and why it works (treat i as a letter; why the conjugate makes the bottom real; square roots of a negative number; why z = x + yi turns one equation into two). The "Key idea" references are renumbered.
- The hero summary is a full sentence.
- **Trimmed after David's first look (2026-12-08).** The context has to be plain and short for a pupil meeting complex numbers for the first time. Out: the story of mathematicians "adding" numbers (confusing), the history note, the point-with-two-coordinates comparison, and anything the bullets already say. The figure now shows example numbers in each set instead of the equations each set solves, and the why-paragraphs are one to three sentences.

**Layout.** A section opens with its why-paragraph across the full width (`.s67-why`). The figure or explorer is placed inside the text, after it (`S.figure` or `S.graph` in the body instead of the `idea()` argument). From 761 px it floats on the right, and the bullets, box, examples, Watch out and Try it flow beside it and then under it, so neither side is left empty. On a phone it comes after the why-paragraph, before the bullets. The bullets of such a section have a line height of 1.6 instead of 1.9. Sections that keep their figure in the `idea()` argument are unchanged, so the other lessons look as before. `s67-lesson.css` is loaded as `?v=3`.

**Checks.** The lessons smoke passes (76 pages, 1,640 MCQs, 21 figures); its CSS cap is 23,500 B (the stylesheet is 22,897 B). The site's CSS total rose to 307,645 B, so the caps in `test_u8_a11y_smoke.py`, `test_zorp_charm_smoke.py` and `test_gcse_maths_hints_ladder_smoke.py` are raised from 306,800 to 307,800 B; those three smokes and the import smoke pass. Browser check of the lesson at 1,280 and 390 px, light and dark: no MathJax error, no raw TeX, no horizontal scroll. Every new statement and answer was checked by hand.

**Next.** David reviews the lesson. If he keeps the approach, the other lessons get the same two changes, lesson by lesson (a why-paragraph per section, a "What is …?" section where a lesson starts without one, and the figure moved into the text).

## 23. Context and layout for the other lessons: rules and plan (planned 2026-12-08)

David asked on 2026-12-08 for rules and a plan to give the other lessons the changes of the pilot (section 22), and took decisions D1 to D5 the same day. The plan is also in the chat as a Claude Doc.

### Summary

The other 74 S6–S7 lessons get the two changes piloted on the S6 5P complex numbers lesson. Each section opens with a short, plain paragraph on what the idea is and why it works. The figure or explorer moves into the section text, so that no column is left empty.

- **Why.** The lessons were translated from revision sheets, which start straight with how to do things. A lesson on the platform is also where pupils meet the idea, so it must say what the idea is first.
- **What David's review of the pilot added.** The context has to be plain and short for a pupil meeting the idea for the first time: no story of how mathematics developed, no history notes, no comparisons with later topics, and nothing the bullets already say.
- **How.** The layout change is mechanical and goes to all lessons at once. The context is written lesson by lesson, in batches by course, and David reviews the first batch before the others follow.

### Content rules

The reader is a pupil meeting the idea for the first time. Every added sentence must help that pupil understand or solve something.

1. **A why-paragraph opens every section.** One to three sentences, at most 55 words. It says what the idea is, or why the method works. It does not give the steps: the bullets do that.
2. **State facts directly.** Define a term ("i is defined by i² = −1") instead of telling how it came about.
3. **No fluff.** Leave out:
    - stories of how mathematics developed ("mathematicians added new numbers");
    - history notes and names;
    - lists of applications ("used in electronics");
    - comparisons that need a later topic ("like a point with two coordinates", before the complex plane);
    - rhetorical questions, "imagine", and words such as "powerful" or "magic".
4. **Say each fact once.** The why-paragraph does not repeat a bullet, the box or an example. If a bullet already says what the idea is, the why-paragraph gives only the reason it works, in one sentence.
5. **Plain words, the course's own terms.** A new term is in bold where it first appears and is defined there. Notation and level follow the syllabus line, as the bullets already do.
6. **A "What is …?" section** opens a lesson whose main topic is new to the pupil (D2; the list is under The lessons). It holds the definitions, one example, a Watch out, a Try it and one new Quick Check. A figure is added only if it shows the idea plainly. The "Key idea" references are renumbered.
7. **David's sheet text stays as he wrote it.** Additions are marked `data-origin="added"`. A sheet bullet is moved only when it belongs in a new "What is …?" section.
8. **The summary under the title** is one or two full sentences on what the lesson lets the pupil do. No fragments.
9. **A lesson that continues an earlier one** names what it builds on in one sentence of its first why-paragraph ("In S6 you wrote complex numbers as a + bi.").
10. **Every new statement and answer is checked by hand.** A new Quick Check follows the bank's rules: a computed key, four distinct options, and a note on each wrong one.

| Instead of | Write |
| --- | --- |
| Each time an equation had no solution, mathematicians added new numbers. | The square of a real number is never negative, so x² = −1 has no real solution. |
| Cardano and Bombelli first calculated with square roots of negative numbers in the 1500s. | (nothing) |
| You calculate with complex numbers as with algebraic expressions such as 2 + 3x: treat i like a letter, and replace i² by −1 whenever it appears. The answer is again a complex number, written in the form a + bi. | Calculate with complex numbers as with expressions such as 2 + 3x: treat i like a letter, and replace i² by −1. |
| Each set solves an equation that the one before cannot. | Each set of numbers contains the one before it. |

### Layout rules

The layout is the pilot's, applied the same way to every section that has a figure or an explorer (369 of the 436 sections).

1. **The figure goes inside the section text,** right after the why-paragraph. In the template, the `idea()` call keeps no figure arguments, and the body calls `S.graph(…)` or `S.figure(…)` instead.
2. **From 761 px wide,** the figure sits on the right, at most 340 px wide. The bullets, the box, the examples, the Watch out and the Try it run beside it, then continue at full width below it. No column is left empty.
3. **On a phone,** the figure comes after the why-paragraph and before the bullets.
4. **Sections without a figure** (67) stay at full width, with the why-paragraph first.
5. **No layout code per lesson.** Every lesson uses the same styles in `s67-lesson.css`, as built for the pilot. A lesson that needs something else is raised with David first.
6. **The bullets keep the pilot's line spacing** (1.6 instead of 1.9), which comes with the layout.

### Check rules

A lesson counts as done only when all five checks pass.

1. **The lessons smoke** passes: one Quick Check per section, the bank keys, the syllabus lines and `data-origin` on every section.
2. **A new context check in the same smoke,** for each lesson already converted. It requires:
    - a why-paragraph first in every section, of at most 55 words;
    - the figure inside the text, with no figure argument left on `idea()`;
    - none of a short list of banned words ("mathematician", "invented", "discovered", "century", "history", "imagine").
3. **A maths check by hand** of every new statement, example and answer.
4. **A browser check** of the lesson at 1,280 px and 390 px, in light and dark mode:
    - no MathJax error, no raw TeX and no sideways scroll;
    - no section where the figure runs more than about 120 px below the text beside it (an empty strip).
5. **A read-through against the content rules,** sentence by sentence, before the batch goes to David.

### The lessons

The 74 other lessons have 436 sections: 436 why-paragraphs to write and 369 figures to move. Each course's counts:

| Course | Lessons | Sections | With a figure or explorer | Text only |
| --- | --- | --- | --- | --- |
| S6 3P | 14 | 91 | 74 | 17 |
| S7 3P | 11 | 63 | 52 | 11 |
| S6 5P (without the pilot) | 26 | 153 | 129 | 24 |
| S7 5P | 23 | 129 | 114 | 15 |
| **All** | **74** | **436** | **369** | **67** |

**"What is …?" sections (D2).** A lesson gets one when its main topic is new to the pupil: a new kind of object or idea that is not in the course's S4–S5 syllabus (4P before 3P, 6P before 5P) and not in an earlier S6–S7 lesson. A new member of a known family, such as a new kind of function, does not count. When the first section already defines the idea, its definition bullets move into the new section. Twenty-nine lessons qualify; two of them already open with such a section, so 27 new sections are written. The titles are working titles.

| Lesson | Course | New first section | Batch |
| --- | --- | --- | --- |
| `3p_rate_of_change` | S6 3P | What is a rate of change? | Calibration |
| `3p_derivative` | S6 3P | What is the derivative? | S6 3P |
| `3p_counting` | S6 3P | What is a counting problem? | S6 3P |
| `3p_combinations` | S6 3P | What is a combination? | S6 3P |
| `3p_random_variables` | S6 3P | What is a random variable? | S6 3P |
| `3p_binomial` | S6 3P | What is a binomial distribution? | S6 3P |
| `3p_natural_logarithm` | S7 3P | What is ln x? | Calibration |
| `3p_area_approximation` | S7 3P | already opens with one ("Why areas matter") | S7 3P |
| `3p_integration` | S7 3P | What is a primitive? | S7 3P |
| `3p_bivariate_statistics` | S7 3P | What is bivariate data? | S7 3P |
| `3p_continuous_distributions` | S7 3P | What is a continuous random variable? | S7 3P |
| `3p_hypothesis_testing` | S7 3P | What is a hypothesis test? | S7 3P |
| `5p_sequences` | S6 5P | What is a sequence? | Calibration |
| `5p_inverse_functions` | S6 5P | What is an inverse function? | S6 5P |
| `5p_limits` | S6 5P | already opens with one ("What a limit means") | S6 5P |
| `5p_derivative` | S6 5P | What is the derivative? | S6 5P |
| `5p_line_equations` | S6 5P | What is a vector equation of a line? | S6 5P |
| `5p_counting` | S6 5P | What is a counting problem? | S6 5P |
| `5p_combinations` | S6 5P | What is a combination? | S6 5P |
| `5p_random_variables` | S6 5P | What is a random variable? | S6 5P |
| `5p_binomial` | S6 5P | What is a binomial distribution? | S6 5P |
| `5p_primitives` | S7 5P | What is a primitive? | S7 5P |
| `5p_definite_integral` | S7 5P | What does a definite integral measure? | S7 5P |
| `5p_lines_3d` | S7 5P | What are coordinates in space? | S7 5P |
| `5p_vector_product` | S7 5P | What is the vector product? | S7 5P |
| `5p_planes_intersections` | S7 5P | What is the equation of a plane? | S7 5P |
| `5p_bivariate_statistics` | S7 5P | What is bivariate data? | S7 5P |
| `5p_continuous_distributions` | S7 5P | What is a continuous random variable? | S7 5P |
| `5p_normal_distribution` | S7 5P | What is the normal distribution? | S7 5P |

The other lessons continue a topic the pupil already knows. They get rule 9 of the content rules instead: one sentence naming what they build on.

**Section length.** Five sections are already over the 250-word guide (in `3p_functions_from_graphs`, `3p_test_errors`, `5p_function_study`, `5p_definite_integral` and `5p_improper_volumes`). If a why-paragraph of about 40 words counted, 89 sections would pass 250 words (decision D3).

### The plan

The layout goes to all lessons first, in one pass, because it is mechanical. The context follows in five batches, starting with a calibration batch of four lessons that David reviews before the rest.

1. **Phase 0: rules into the repo.** These rules become section 23 of the lessons plan. The context check goes into the lessons smoke, for a list of converted lessons that starts with the pilot. A script moves each figure from the `idea()` call into the section text.
2. **Phase 1: layout for all 74 lessons.** The script runs on every lesson. The figure goes to the top of the section text until the why-paragraph exists. Then the lessons smoke runs, and the browser check covers every lesson. *Gate: David looks at three lessons of his choice.*
3. **Phase 2: calibration batch.** One lesson per course gets its context, including three new "What is …?" sections. *Gate: David reviews all four, and the rules are adjusted to his comments.*
4. **Phases 3 to 6: the four courses,** one batch each, in the order of decision D1. Each batch is written, checked, then summarised for David lesson by lesson. *Gate: David spot-checks; a batch goes live once he agrees.*
5. **Phase 7: closing.** Two reviewer agents read every converted lesson, one against the content rules and one for the maths. Their findings are fixed. Then the full suite runs, the docs are updated and the laptop is synced. A commit follows only when David asks.

| Batch | Lessons | Sections (+ new) | What it holds |
| --- | --- | --- | --- |
| Calibration | 4 | 23 (+3) | `5p_sequences` (S6 5P), `3p_rate_of_change` (S6 3P) and `3p_natural_logarithm` (S7 3P), each with a "What is …?" section, and `5p_complex_numbers` (S7 5P, continues the pilot) |
| S7 5P | 22 | 123 (+8) | the rest of S7 5P |
| S7 3P | 10 | 58 (+4) | the rest of S7 3P |
| S6 5P | 25 | 149 (+7) | the rest of S6 5P |
| S6 3P | 13 | 83 (+5) | the rest of S6 3P |

The browser check needs a browser that the laptop's shell does not have. So the work is done in the cloud copy of the repo, as before, and every changed file is copied to the laptop after its batch. Each batch's files are checked against the laptop's copies before they are overwritten.

### Decisions for David

David took the five decisions on 8 December 2026: D1 (a), D2 (b), D3 (a), D4 (a) and D5 (a).

| # | Decision | Options | Chosen |
| --- | --- | --- | --- |
| D1 | Order of the four course batches | (a) S7 5P, S7 3P, S6 5P, S6 3P, as for the generators; (b) S6 first | **(a)** |
| D2 | Which lessons get a "What is …?" section | (a) the three that start with a method; (b) every lesson whose main topic is new to the pupil; (c) none | **(b)**: 27 lessons, listed under The lessons |
| D3 | Does the why-paragraph count toward the 250-word guide? | (a) no, like the Try it; (b) yes, and the sections that go over are split | **(a)** |
| D4 | When the layout changes | (a) all lessons at once, first; (b) each lesson with its context | **(a)** |
| D5 | The closing review | (a) two reviewer agents, one for the rules and one for the maths; (b) my own checks only | **(a)** |

### Risks and open points

The main risk is 436 paragraphs drifting into the vague, repeated text David objected to in the pilot.

- **Padding and repeats.** Mitigated by the 55-word cap, the banned-word check, the calibration batch and the closing review. Any paragraph that only restates a bullet is cut to one sentence.
- **An empty strip beside a tall explorer** when a section has little text. The browser check flags it; the fix is raised with David rather than solved with per-lesson styles.
- **Twenty-seven lessons gain a section,** so their progress rail counts one more step, and each needs a new Quick Check with notes on its wrong options.
- **Size.** About 17,000 new words over several sessions. Each batch stands on its own, so the work can pause between batches.
- **Laptop sync.** If the laptop is offline at the end of a batch, the batch's files wait in the chat until it is back.
- **Nothing is committed** until David asks; a commit per batch is possible.

### Phases 0 and 1 (2026-12-08)

- **Phase 0.** `scripts/s67_figure_into_text.py` moves each key idea's figure or explorer from the `idea()` call into the section text (right after the why-paragraph when there is one). It parses the call's arguments, changes nothing on a second run, and `--check` lists any idea still carrying a figure argument. The lessons smoke now checks, for every lesson but the fixture, that no section keeps its figure beside the text; and, for the lessons in `CONTEXT_DONE` (so far the pilot), that every section opens with a why-paragraph of at most 55 words with none of the banned words in it or in an added section. A test with made-up sections shows each check firing.
- **Phase 1.** The script moved 369 figures in 74 lessons (the pilot already had its 6 in the text; the fixture keeps the old form, so the macro's figure arguments stay tested). Every lesson was rendered before and after: the figures and the page text are identical, only the figures' place changed, and no two-column idea is left. The lessons smoke and the import smoke pass. Browser check of all 75 lessons at 1,280 px and 390 px in light and dark mode and at 820 px: no MathJax error, no raw TeX, no sideways scroll, no page error, and no section where the figure runs below the text beside it (375 floated figures). The narrowest text column beside a figure is 350 px.
- **New sheets.** The import tool still writes the figure into the `idea()` call (its smoke expects that form). After importing a sheet, run `scripts/s67_figure_into_text.py <slug>`; the lessons smoke fails until it is done.

### Phase 2: the calibration batch (2026-12-08)

David looked at the layout on 2026-12-08 ("looks fine, please start"). The four calibration lessons are in `CONTEXT_DONE`.

- **`5p_sequences` (S6 5P).** New section 1, "What is a sequence?": the sheet's definition bullet moved from its idea 1, the term and the index, a box, an example, a Watch out (u₃ is the fourth term when the list starts at u₀), a Try it and the Quick Check `term_index`. Why-paragraphs on the other four sections; a full-sentence summary.
- **`3p_rate_of_change` (S6 3P).** New section 1, "What is a rate of change?": change in y over change in x, the same everywhere on a line and not on a curve, its sign; Quick Check `rate_meaning`. The nine "Key idea" references in the text and the practice are renumbered. The summary is no longer a question.
- **`3p_natural_logarithm` (S7 3P).** New section 1, "What is ln x?": the sheet's two definition bullets and the first two lines of its box moved there; Quick Check `ln_meaning`. The sheet's idea 1 keeps the graph and the exact values and is retitled "The graph of ln x and exact values".
- **`5p_complex_numbers` (S7 5P, written in Phase 5).** Why-paragraphs only; the first names what S6 gave (rule 9). The bullet on alternating currents is removed (an application, content rule 3).
- **Style.** Bullets in a section with a why-paragraph and no figure also get the 1.6 line height; `s67-lesson.css` is loaded as `?v=4` (22,921 B).
- **Checks.** The lessons smoke passes with its context check on the five converted lessons (1,643 MCQs); the u8 a11y, zorp charm and hints ladder smokes pass (CSS budgets). Every new statement and answer was checked by hand. Browser check of the four lessons at 1,280 and 390 px, light and dark: no MathJax error, no raw TeX, no sideways scroll, no empty strip. Why-paragraphs are 22 to 42 words.
- **For David's review.** Whether the "What is …?" sections need a figure (they have none), the retitled ln section, and the length and tone of the why-paragraphs.

### Phase 3: the S7 5P batch (2026-12-09)

David approved the calibration batch on 2026-12-08: no figure is needed in a "What is …?" section, the ln retitle stands, and the why-paragraphs have the right length and tone. The other 22 S7 5P lessons are now in `CONTEXT_DONE`; with `5p_complex_numbers`, the whole S7 5P course is done.

- **Why-paragraphs only (14 lessons).** `5p_complex_roots`, `5p_arithmetic_geometric_sequences`, `5p_sums_of_terms`, `5p_functions_review`, `5p_composite_inverse`, `5p_trig_functions`, `5p_exp_log_functions`, `5p_limits_growth`, `5p_asymptotes`, `5p_function_study`, `5p_optimisation`, `5p_integration_techniques`, `5p_improper_volumes`, `5p_distances_angles_3d`. Each has a full-sentence summary where the old one was a list of topics.
- **`5p_primitives`.** New section 1, "What is a primitive?"; Quick Check `primitive_meaning`. The sheet's idea 1 is retitled "The family of primitives F + C".
- **`5p_definite_integral`.** New section 1, "What does a definite integral measure?": the bullet on the ends of the integral and the area moved there; Quick Check `integral_area`.
- **`5p_lines_3d`.** New section 1, "What are coordinates in space?": the bullet on the axes and the "coords" explorer moved there; Quick Check `space_point`. The bullet on navigation is removed (an application, content rule 3). The old idea 1 is retitled "Vectors in space: unit vectors, lengths and midpoints".
- **`5p_vector_product`.** New section 1, "What is the vector product?": the written idea 2's bullets on what u × v means, its "area" explorer, two box lines and its Watch out moved there; Quick Check `cross_length`. The old idea 2 is retitled "Testing for parallel vectors, and a vector perpendicular to two vectors" and has a new Watch out (u × v = 0 means parallel; u · v = 0 means perpendicular).
- **`5p_planes_intersections`.** New section 1, "What is a plane in space?" (working title "What is the equation of a plane?"); Quick Check `plane_equation`.
- **`5p_bivariate_statistics`.** New section 1, "What are bivariate data?" (plural, to agree with "data are"): the definition bullet moved there; Quick Check `bivariate_meaning`.
- **`5p_continuous_distributions`.** New section 1, "What is a continuous random variable?": the discrete-or-continuous bullet, the e-mail example and the Quick Check `continuous_rv` moved there. The old idea 1 is retitled "Probabilities as areas under a curve" and has a new example (a bus waiting time with a flat density: the probability is a rectangle's area) and a new Quick Check, `area_zero`.
- **`5p_normal_distribution`.** New section 1, "What is the normal distribution?": the bell-curve bullet and the central limit theorem bullet moved there (the second no longer opens with a question), and a new bullet says how μ and σ shape the curve; Quick Check `normal_shape`. The old idea 1 is retitled "Normal probabilities with the GDC".
- **Two "What is …?" sections have a figure.** In `5p_lines_3d` and `5p_vector_product` the explorer showed exactly what the moved bullets define, so it moved with them.
- **Fixes on the way.** The Quick Check solution of `primitive_meaning` had a prime inside a raw string and broke the bank's Python; it is fixed. Seven formula boxes separated two items with plain spaces, which the browser shows as one space; they now use an em space, as the imported sheets do. Four of these are outside this batch: `3p_conditional_probability`, `3p_functions_from_graphs`, `3p_natural_logarithm` and `3p_quadratic_functions`.
- **Checks.** The lessons smoke passes with its context check on 27 lessons (1,651 MCQs); the import and syllabus smokes pass. The stylesheet did not change, so the CSS budget smokes were not needed. Every new statement and answer was checked by hand. Browser check of the 22 lessons at 1,280 px (light and dark), 820 px and 390 px (light and dark): no MathJax error, no raw TeX, no sideways scroll, no page error, no empty strip. There are 131 why-paragraphs, of 13 to 43 words.
- **For David's review.** The spot-check gate before the S7 3P batch.

### Phase 4: the S7 3P batch (2026-12-09)

David said "please go ahead" after the S7 5P report. The ten other S7 3P lessons are now in `CONTEXT_DONE`; with `3p_natural_logarithm`, the whole S7 3P course is done.

- **Why-paragraphs only (6 lessons).** `3p_functions_review`, `3p_exponential_function`, `3p_exp_log_models`, `3p_area_approximation` (its section 1 already says why areas matter), `3p_integration_applications`, `3p_test_errors`. Each has a full-sentence summary.
- **`3p_integration`.** New section 1, "What is a primitive?", as in `5p_primitives`, with an eˣ example for 3P: the sheet's definition bullet moved there; Quick Check `prim_meaning`. The sheet's idea 1 is retitled "The family of primitives F + C".
- **`3p_bivariate_statistics`.** New section 1, "What are bivariate data?": the sheet's bullets on pairs of values and on the axes moved there; Quick Check `bivariate_meaning`. The sheet's idea 1 keeps the description and is retitled "Describing a scatter diagram".
- **`3p_continuous_distributions`.** New section 1, "What is a continuous random variable?", as in the 5P lesson: the first sentence of the sheet's first bullet moved there; Quick Check `continuous_meaning`. The sheet's idea 1 is retitled "Density functions: probabilities as areas"; its first bullet now starts with the density.
- **`3p_hypothesis_testing`.** New section 1, "What is a hypothesis test?": the sheet's first bullet moved there, with the idea of a test (assume the claim, then ask how likely the data are), an example with 9 heads in 10 tosses (probability 0.011) and Quick Check `test_idea`. The sheet's idea 1 keeps its title.
- **`5p_primitives`.** Its section 2 why-paragraph repeated the first bullet; it now has the same wording as section 2 of `3p_integration`.
- **Checks.** The lessons smoke passes with its context check on 37 lessons (1,655 MCQs). Every new statement and answer was checked by hand; the two binomial probabilities were computed. Browser check of the 10 lessons and `5p_primitives` at 1,280 px (light and dark), 820 px and 390 px (light and dark): no MathJax error, no raw TeX, no sideways scroll, no page error, no empty strip. There are 62 why-paragraphs, of 14 to 40 words.
- **For David's review.** The spot-check gate before the S6 5P batch.

### Phase 5: the S6 5P batch (2026-12-09)

David said "please go ahead" after the S7 3P report. The other 25 S6 5P lessons are now in `CONTEXT_DONE`; with the pilot and `5p_sequences`, the whole S6 5P course is done.

- **Why-paragraphs only (18 lessons).** `5p_functions_domain_range`, `5p_function_properties`, `5p_combining_functions`, `5p_graph_transformations`, `5p_rational_functions`, `5p_limits` (its section 1 already says what a limit means), `5p_differentiation_rules`, `5p_derivative_applications`, `5p_exp_log`, `5p_exp_log_methods`, `5p_vectors_distance`, `5p_circles`, `5p_intersecting_lines`, `5p_scalar_product`, `5p_projection_distances`, `5p_velocity_vectors`, `5p_binomial_theorem`, `5p_probability`. Each has a full-sentence summary.
- **`5p_inverse_functions`.** New section 1, "What is an inverse function?": the sheet's first bullet moved there, with f(2) = 7 meaning f⁻¹(7) = 2 and an example that undoes 2x + 3 step by step; Quick Check `inverse_meaning`.
- **`5p_derivative`.** New section 1, "What is the derivative?": the slope of the tangent, its sign, and the sheet's bullet on the rate of change at one instant (moved there); Quick Check `derivative_meaning`. The sheet's idea 1 is retitled "From the average rate of change to the derivative".
- **`5p_line_equations`.** New section 1, "What is a vector equation of a line?": the sheet's bullets on a point and a direction vector and on the parameter moved there, with the picture of a walker moving at constant velocity; Quick Check `line_meaning`. The sheet's idea 1 keeps its title, box, example and Try it.
- **`5p_counting`.** New section 1, "What is a counting problem?": counting instead of listing, listing small cases in a fixed order, and checking a rule on a small case; Quick Check `count_list`. The sheet's idea 1 defines no term, so nothing moved.
- **`5p_combinations`.** New section 1, "What is a combination?": the sheet's definition bullet and its swap test moved there, with "k! times fewer than the ordered choices"; Quick Check `combo_meaning`. The sheet's idea 1 is retitled "Calculating n choose k".
- **`5p_random_variables`.** New section 1, "What is a random variable?": the sheet's first bullet moved there, with the notation P(X = k) and two coins as the example; Quick Check `rv_meaning`.
- **`5p_binomial`.** New section 1, "What is a binomial distribution?": success or failure in repeated trials, the notation B(n, p) and a penalty example; Quick Check `binom_meaning`. The sheet's idea 1, "When is X binomial?", keeps the exact conditions, so nothing moved.
- **Checks.** The lessons smoke passes with its context check on 62 lessons (1,662 MCQs). Every new statement and answer was checked by hand. Browser check of the 25 lessons at 1,280 px (light and dark), 820 px and 390 px (light and dark): no MathJax error, no raw TeX, no sideways scroll, no page error, no empty strip. There are 156 why-paragraphs, of 11 to 40 words.
- **For David's review.** The spot-check gate before the S6 3P batch.

### Phase 6: the S6 3P batch (2026-12-09)

David said "please go ahead" after the S6 5P report. The other 13 S6 3P lessons are now in `CONTEXT_DONE`; with `3p_rate_of_change`, all 75 lessons have their context.

- **Why-paragraphs only (8 lessons).** `3p_functions_from_graphs`, `3p_quadratic_functions`, `3p_linear_inverse_exponential`, `3p_derivative_applications`, `3p_periodic_models`, `3p_probability_rules`, `3p_conditional_probability`, `3p_models_overview` (its summary was already full sentences and is kept). The others have a full-sentence summary.
- **`3p_derivative`.** New section 1, "What is the derivative?": the sheet's bullets on the slope of the tangent at x and on the derivative function moved there, with f(x) = x² as the example (slopes 2, 6 and −4, so f′(x) = 2x); Quick Check `derivative_function`. The sheet's idea 1 is retitled "Using f′: slopes, tangents and units".
- **`3p_counting`, `3p_combinations`, `3p_random_variables`, `3p_binomial`.** New sections 1 as in the S6 5P lessons, with 3P wording and their own Quick Checks (`count_list`, `combo_meaning`, `rv_meaning`, `binom_meaning`). In `3p_counting` the second Try it lists two-digit codes with repeats, and nothing moved; in `3p_combinations` the definition bullet and the swap test moved, and the sheet's idea 1 is retitled "Calculating n choose k"; in `3p_random_variables` the first bullet moved; in `3p_binomial` the sheet's idea 1 keeps the conditions and the formula.
- **Checks.** The lessons smoke passes with its context check on all 75 lessons (1,667 MCQs). Every new statement and answer was checked by hand. Browser check of the 13 lessons at 1,280 px (light and dark), 820 px and 390 px (light and dark): no MathJax error, no raw TeX, no sideways scroll, no page error, no empty strip. There are 88 why-paragraphs, of 11 to 40 words.
- **Next.** David's spot-check, then Phase 7: the two reviewer agents (content rules and maths) over all 75 lessons, the full suite, the docs and the laptop sync. Once every lesson is converted, the smoke can check the context of every lesson instead of a list.

### Phase 7: closing (2026-12-10)

David asked for the closing phase after the S6 3P batch. Nothing is committed.

- **Two independent reviewers (D5).** Each read a plain-text dump of everything the project added. The content reviewer checked the summaries, the why-paragraphs, the "What is …?" sections and the retitles against the content rules, comparing each why-paragraph with the full section. The maths reviewer recomputed every example, Try it answer and Quick Check, and checked every mathematical claim. Content: 28 must-fix, 74 should-fix, 26 nits. Maths: 2 must-fix, 15 should-fix, 30 nits; every Quick Check key was right.
- **What they found, and what changed.** All must-fix and should-fix findings are fixed (174 changes in 70 files), with the maths nits that make a statement exact:
  - Why-paragraphs that repeated a bullet of their section now give the reason instead.
  - Four wrong claims about earlier lessons: S6 already taught ln and tan (`5p_functions_review`), composition, inverses and the chain rule (`5p_composite_inverse`), the product, quotient and chain rules (`5p_function_study`), and y = a·bˣ (`3p_exponential_function`).
  - Misleading statements: shrinking terms do not make a sum settle (`5p_sums_of_terms`); a slanted asymptote needs a top of degree one more (`5p_asymptotes`); multiplying powers, not adding them, becomes adding logarithms (`5p_exp_log_functions`); an integral is an area only for a positive function (`5p_definite_integral`); a recursive rule does not give the 100th term at once (`5p_sequences`); a hypothesis test asks how likely a result at least this extreme is (`3p_hypothesis_testing`).
  - Why-paragraphs that were only a list of applications now give the idea (decibels, air traffic, tides, casinos).
  - Summaries that were lists of topics are full sentences (`5p_trig_functions`, `5p_distances_angles_3d`, `5p_function_study`, `5p_functions_review`, `3p_functions_review`).
  - Rule 9 links added where a lesson builds on the one before (`5p_projection_distances`, `3p_conditional_probability`, `5p_improper_volumes`, `5p_lines_3d`); "S4 and S5 found …" is now "In S4 and S5 you found …".
  - New terms in "What is …?" sections are bold where they first appear; apostrophes in added text are typographic.
  - Quick Checks: `inverse_meaning` now says that f has an inverse; in the 3P `bivariate_meaning` a list of daily temperatures (a time series) is replaced by noon temperatures in 30 towns.
  - Lessons David had already approved got small fixes too: `5p_sequences` (sections 2 to 4), `3p_rate_of_change` (sections 2 and 7, "large in size"), `3p_natural_logarithm` (section 3, "for x > 0"), `5p_complex_numbers` (sections 3 to 5) and the pilot ("a non-zero real number times i").
  - Left as they are: nits of taste, such as a summary that shares a phrase with the first why-paragraph.
- **The kinds map.** The new first sections moved the sheet's sections down by one in 28 lessons, which the kinds map smoke caught in the full suite. The map is renumbered, six kinds now practise the new section, and the other 22 new sections are in `SECTION_GAPS` (section 17 of the generators plan).
- **The lessons smoke** no longer keeps a list of converted lessons: every lesson must have its context.

