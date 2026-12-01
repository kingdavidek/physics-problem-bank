# Problem Bank API v1

Auth: **session cookie** (web + PWA on same origin) or **`Authorization: Bearer <token>`** (native apps).
All `/api/v1/*` errors return JSON: `{ "ok": false, "error": "...", "code": "..." }`.

## Health

| Method | Path | Auth |
|--------|------|------|
| GET | `/api/v1/health` | No |

Returns `{ "ok": true, "status": "up" }`.

## CORS (native / separate frontend)

Set env var **`CORS_ORIGINS`** to a comma-separated list of allowed browser origins, e.g.:

```
CORS_ORIGINS=https://app.example.com,http://localhost:5173
```

When set, `/api/*` responses include `Access-Control-Allow-Origin` for matching `Origin` headers, and `OPTIONS` preflight is supported. Credentials (cookies) are allowed for whitelisted origins.

Same-origin web and PWA do **not** need CORS.

## Authentication (M3)

| Method | Path | Auth | Notes |
|--------|------|------|-------|
| POST | `/api/v1/auth/register` | No | Rate limit: 10/day/IP |
| POST | `/api/v1/auth/login` | No | Rate limit: 30/day/IP. Per-account lock: 15 min after 10 failures. Always `Invalid email or password` |
| POST | `/api/v1/auth/logout` | Bearer | Revokes current token |
| GET | `/api/v1/auth/me` | Yes | Current user |
| GET | `/api/v1/auth/tokens` | Yes | List app sessions |
| DELETE | `/api/v1/auth/tokens/<id>` | Yes | Revoke one session. `404` if it is not yours |
| POST | `/api/v1/auth/revoke-all` | Yes | Optional `{ "keep_current": true }` |
| GET | `/api/v1/me/export` | Yes | JSON portable copy. Email must be verified. Rate limit 2/day. Web: `GET /me/export`. No `password_hash`; follows are handles only |

Example: `Authorization: Bearer pb_xxxxxxxx`

## Rate limits (daily, per user or IP)

| Action | Limit | Endpoints |
|--------|-------|-----------|
| Register | 10 | `POST /api/v1/auth/register` |
| Login | 30 | `POST /api/v1/auth/login` |
| Generate problem | 200 | `POST /api/v1/problems/generate` |
| Quick test start | 30 | `POST /api/v1/quicktest/start` |
| Lesson quiz start | 20 | `POST /api/v1/lesson-quiz/start` |
| Share question | 50 | `POST /api/v1/shared-questions`, web share form |
| Suggest question | 50 | `POST /api/v1/suggestions`, web suggest form |
| Report user | 20 | `POST /api/v1/users/<handle>/report` |
| Export data | 2 | `GET /api/v1/me/export`, `GET /me/export` |

Limited responses use HTTP **429** with `"code": "rate_limited"` and `"rate_limit_remaining": 0`.
Successful share/suggest/generate responses may include `"rate_limit_remaining"`.

Storage caps (not daily): saved problems 200, shared questions 200, recipient suggestion inbox 100.

## Catalog & generator

| Method | Path | Auth |
|--------|------|------|
| GET | `/api/v1/topics` | No |
| GET | `/api/v1/topics/<level>/<subject>/<topic>/lesson` | Optional |
| POST | `/api/v1/problems/generate` | Optional |

### Note on a wrong multiple-choice pick (Phase 4)

| Method | Path | Auth |
|--------|------|------|
| POST | `/api/v1/problems/option-note` | Optional |

Returns the one-sentence note for a wrong option of the GCSE maths multiple-choice question in the session (see `docs/GCSE_MATHS_HINTS.md` section 19). Practice grades in the browser, so the page calls this after a wrong pick. It reads only the session problem, never the request, and works for guests.

| Field | Required | Meaning |
|-------|----------|---------|
| `letter` | Yes | The picked option, `A` to `D` (any case) |
| `qid` | Yes | The tag the page printed as `data-note-qid` on `#mcq-options`; it names the question and options, never the key |

Success: `{"ok": true, "note": "..."}`. `note` is `""` when the picked option is the key, has no note, or the problem has none. Errors (`{"ok": false, "error": ..., "code": ...}`): 400 `invalid_payload`, 400 `invalid_letter`, 400 `session_required` (no question in the session, or it has no options), 403 `not_available` (a Quick Test or lesson-quiz question: those notes appear on the results page after grading, as `hint_message` or the Quick Test results line), 409 `session_mismatch` (stale `qid`), 429 `rate_limited` (300 a day per user or per IP hash). Nothing is stored or logged.

### Check typed answer (Phase 1)

| Method | Path | Auth |
|--------|------|------|
| POST | `/api/v1/problems/check` | Optional |

Marks a typed (free-response) answer correct or incorrect. Used by the generator, Quick Test, saved/shared/suggested question pages, and native clients.

#### Request body

```json
{
  "user_answer": "42",
  "correct_answer_raw": "42",
  "answer_type": "number",
  "level": "gcse",
  "subject": "maths",
  "topic": "bidmas",
  "difficulty": "foundational",
  "attempt_group_id": "g_optional",
  "part_index": 0,
  "part_total": 3
}
```

| Field | Required | Notes |
|-------|----------|-------|
| `user_answer` | Yes | What the learner typed |
| `correct_answer_raw` | Yes* | Canonical answer (see types below). \*Optional when session already has `last_problem_payload` with a graded problem — then the server uses the stored raw/type |
| `answer_type` | No | Defaults to `number`. Must match the stored type when session-bound |
| `level` / `subject` / `topic` / `difficulty` | No | When the caller is logged in, used to record practice history |
| `attempt_group_id` / `part_index` / `part_total` | No | Multipart field attempts (e.g. `number_fields`) |
| `hint_ladder` | No | `true` (a real boolean) asks for the hint ladder (GCSE maths practice page only, see below). Ignored for any other value, for a Quick Test question, for a lesson-quiz question (session `mode` `lesson`) and for any problem not bound to the session |
| `bigger_hint` | No | `true` when the page shows the bigger hint (rung 2). Counts for the Recovery badges only, and only on a question the server sent a hint for (see below) |
| `answer_seen` | No | `true` once the pupil has opened Show answer for this question. That question then earns no Recovery badge |

#### Session binding

When the browser (or client) has a recent generator / Quick Test / saved problem in session (`last_problem_payload`) **with** `correct_answer_raw`, the server:

1. Grades against the **stored** raw and type (not the client’s copy of the answer key).
2. Rejects a mismatched `correct_answer_raw` or `answer_type` with HTTP **403** and `"code": "session_mismatch"` (`"error": "Problem mismatch"`).
3. Allows a **partial field** check for `number_fields`: client may send one field’s raw plus that field’s `answer_type` if the value appears in the stored multipart string (`|` or `\x1e` separated).

Without a graded problem in session, `correct_answer_raw` is required in the body.

#### Success response

```json
{
  "ok": true,
  "correct": true,
  "normalized_user": "42",
  "normalized_correct": "42",
  "feedback": "Correct!",
  "practice_streak": 3
}
```

| Field | Notes |
|-------|-------|
| `correct` | Whether the answer matched |
| `normalized_user` / `normalized_correct` | Canonical forms used for comparison |
| `feedback` | Short human-readable message |
| `practice_streak` | Present when logged in |
| `hint` | `{"kind": "misconception", "id": "gen.sign"}`; with `hint_ladder` also `{"kind": "misconception" or "nudge", "rung": 1, "text": "..." (nudge only), "bigger": "..." or ""}`. Present only on a wrong GCSE maths answer bound to the session problem when one slip is recognised (see below); `feedback` then holds the message. Never stored, logged or counted. |

**Named slip (GCSE maths, `docs/GCSE_MATHS_HINTS.md` Phase 1).** For a session-bound GCSE maths problem, a wrong typed answer that matches exactly one likely slip (sign, a factor of 10, 100 or 1000, a percentage written as a decimal or the reverse, wrong accuracy, a last-place near miss or rounding the wrong way, a reciprocal, a swapped pair, one root only, an angle fact) gets a short message in `feedback` in place of the bare "Not quite" line, and the `hint` field above. Messages name the slip and the step to fix, never the corrected value. A correct bearing typed without its leading zero (`45` for `045`) gets a one-line note in `feedback` (no `hint` field). Requests that carry their own `correct_answer_raw` with no session problem are never diagnosed. Phase 2 adds topic slips for single-value answers in mensuration, Pythagoras, trigonometry, percentages, fractions, decimals, number, order of operations, ratio and compound measures: they read a server-only `answer_record` held in the session problem (never sent to the client, never in a request or a database row), and a topic message wins over a generic one on the same value; two different topic messages on one value give no message. The response shape is unchanged. Nothing is added to attempts, activity events, cohort stats or logs.

**Hint ladder (Phase 3).** When the request carries `"hint_ladder": true`, the problem is a GCSE maths problem bound to the session (not a Quick Test or lesson-quiz question), the answer is wrong and the checker could read it, `hint` is the ladder: `kind` is `misconception` (the message is already `feedback`; `id` is the rule) or `nudge` (`text` is rung 1: the topic or family line, else the problem's own hint when it is short and does not show the key, else a plain default), `rung` is always 1, and `bigger` is rung 2, a method step from the stored worked solution: the first step that does not repeat the question or show the key (also an algebraic key written in LaTeX, a root shown by a factor, the number of a list, assignment or graph-reading key), with any worked-out number at its end cut off (`240 × 12/100 = 28.8` becomes `240 × 12/100`); empty when that leaves no method, for an ordering proof, or when no step qualifies, so the page offers to open Show answer straight away. The page keeps the rung in memory only and unlocks its Show answer drawer after rung 2 or a correct answer. Pacing, not security: the page already carries the solution. Nothing is stored.

**Recovery badges (E11 Phase 2, since 2026-11-11).** For a logged-in pupil, a check on the session problem (not a Quick Test or lesson-quiz question) can record one private activity event per question: `retry_correct` for a right answer after a wrong try, and `hint_correct` for a right answer after the bigger hint (`bigger_hint: true`) of a question the server sent a hint for. Each event holds the level, subject and topic only, earns no effort points and is never in a feed. A check with `answer_seen: true` closes the question: it records nothing from then on. Badges earned this way arrive in `new_milestones` as usual.

**`POST /api/v1/generator/mcq-answer` with `retry: true`.** The page sends the answer chosen after Try again this way. It is checked against the session problem and counts for the Recovery badges (`answer_seen` as above), but it is not recorded as an attempt, so the first answer stays the one in the stats. The response is `{"ok": true, "correct": ..., "correct_answer": "B"}` (no `attempt_id`, no cohort line), plus `new_milestones` when a badge was earned.

When the checker accepts an equivalent form (e.g. `6/8` for `3/4`, `2√5` for surd answers, `6:10` for `3:5`), `normalized_user` differs from what the student typed. The free-response UI appends **“Equivalent forms accepted.”** to the success feedback in that case. Input placeholders come from each problem’s `answer_format_hint` when set.

#### Error responses

| HTTP | `code` | When |
|------|--------|------|
| 400 | `invalid_payload` | Body is not a JSON object |
| 400 | `missing_fields` | Empty `user_answer`, or missing `correct_answer_raw` with no session problem |
| 400 | `unknown_answer_type` | Unsupported `answer_type` |
| 400 | `invalid_correct_answer` | Stored/raw answer could not be parsed |
| 403 | `session_mismatch` | Client raw/type does not match session problem |

#### Supported `answer_type` values (Phase 1)

| Type | `correct_answer_raw` format | User input examples |
|------|----------------------------|---------------------|
| `number` | `42`, `1/2`, `-3.5` | Same; fractions and decimals accepted when equivalent |
| `fraction` | `3/4` or `num\|den` e.g. `3\|4` | `3/4`, `6/8`, `1 1/2` (mixed), `0.75` (decimal equivalent) |
| `standard_form` | `coeff\|exp` e.g. `3.2\|5` | Coefficient + power of 10 fields |
| `number_pair` | `a\|b` | Two numeric fields |
| `number_list` | `1,2,3` | Comma-separated numbers |
| `power` | `base\|index` e.g. `2\|10` | Base ^ index |
| `number_fields` | `v1\|v2\|…` (or `\x1e` sep when a value contains `\|`) | One field per label; optional per-field Check |
| `ratio` | `a\|b` | `a:b` (equivalent ratios OK) |
| `ratio_exact` | `a\|b` | `a:b` must match exactly (not simplified) |
| `linear_equation` | `m\|c` e.g. `2\|3` for \(y = 2x + 3\) | `y = 2x + 3` |
| `linear` | `3` or `x=3` (one-variable solution) | `3`, `x = 3`, `x=-2`; fractions/decimals when equivalent |
| `quadratic_roots` | `3,-2` or `{3,-2}` (sorted set) | Two (or more) root fields when there are multiple solutions; order ignored; equivalent fractions OK. Single field only for one-root edge cases. |
| `vector` | `x\|y` e.g. `3\|4` (top \| bottom) | `(3, 4)`, `3, 4`, `3\|4`, column matrix notation; fractions/decimals when equivalent |
| `keyword` | e.g. `positive` | Case-insensitive keyword / alias match |
| `number_estimate` | `centre~tol` e.g. `10~2` | Estimate within tolerance |
| `bearing` | `045` | `45`, `045`, `045°` |
| `pi_multiple` | coefficient of π e.g. `4`, `1/2` | `4`, `4π`, `0.5` |
| `surd` | `coeff\|radicand` e.g. `1\|113`, `2\|5` | `√113`, `2√5` |
| `binary` | `width\|bits` e.g. `8\|10010110` (`0\|…` = no fixed width) | Binary digits |
| `hex` | `width\|hex` e.g. `0\|FF` | Hex digits (case-insensitive) |
| `completed_square` | `kind\|v1\|v2\|…` e.g. `scaled\|3\|4\|-9` for \(y = 3((x+4)^2-9)\) | Fixed template with integer blanks: `plus` \((x+p)^2+k\), `minus` \((x-p)^2+k\), `scaled` \(a((x+p)^2+k)\), `expand` \(x^2+bx+c\) |

Phase 2 adds dedicated `fraction` and SymPy-backed `surd` types; ungraded conceptual variants omit `correct_answer_raw` and do not show the Check UI. Phase 3 adds `linear` (one-variable equation solutions), `quadratic_roots` (order-independent root sets via SymPy), and `vector` (column vectors with flexible `(x, y)` input). Simultaneous linear topics (`simultaneous_equations`, `graphical_simultaneous_equations`) use `number_pair` for `(x, y)` solutions, `linear` when only one variable is requested, and `number_fields` for two intersection points. The quadratics cluster (`completing_the_square`, `quadratic_simultaneous_equations`) reuses those types for numeric roots, turning points, and full `(x, y)` solution pairs; completed-square **form** variants use structured `completed_square` blanks (only show-that proofs stay ungraded). `changing_the_subject` uses the `algebraic` checker for rearranged formulae; `functions` uses `number`, `linear`, `quadratic_roots`, and `number_fields` for numeric evaluation and solving (inverse/composite-rule algebra and multipart exam-style variants stay ungraded). General `algebra` practice uses `linear`, `quadratic_roots`, `number_pair`, `number`, and `algebraic` for equations, expansions, factorisation, simultaneous pairs, and rearranging formulae. `algebraic_fractions` uses stacked `algebraic_fraction` fields for single-fraction answers (equivalent forms accepted), plus `algebraic`, `linear`, and `number` where the simplified result is not a fraction. `vectors` uses `vector`, `number_pair`, `surd`, `number`, `keyword`, `vector_combo`, `vector_pair`, Plan B `number_fields` scaffolds for geometry proofs, and Plan C `proof_steps` banks for worded conceptual / triangle-inequality proofs. `trigonometry` uses `number` for lengths and angles, `fraction` and `algebraic_fraction` for exact trig values, `surd` for exact surds, `keyword` for yes/no, and a Plan B `number_fields` scaffold for the \(\sin^2 30+\cos^2 30\) identity. `transformations` uses `number_fields` for image coordinates (six boxes for P′Q′R′), `number` for scale factors and areas, `number_pair` for centres, `keyword` for transformation type, and `algebraic` fields for symbolic coordinate rules; “describe the transformation” and conceptual proof variants stay ungraded. `constructions_loci` uses `number` for scale-drawing lengths, intersection counts, locus radii, and sector areas, and `number_fields` for multipart numeric answers (e.g. incircle / triangle centres); construction-step and descriptive locus variants stay ungraded. `geometry_angles` proof variants (triangle sum, cyclic quad, exterior-angle sum) use Plan B `number_fields` scaffolds. `sequences` pure theorem proofs (sum of odds, divisibility, recurring decimals) use Plan C `proof_steps` banks. Show-that identities and express-in-terms questions use Plan A checkpoints or Plan B scaffolds (when the stem already states the result): grade intermediate steps / the simplified result with existing checkers rather than free-text proof marking. Plan C `proof_steps` answers are selected step ids from a shuffled bank (`orderFlag|id1|id2|…`); order may or may not matter.
## Quick Test (M4)

| Method | Path |
|--------|------|
| POST | `/api/v1/quicktest/start` |
| GET | `/api/v1/quicktest/<session_id>/question` |
| POST | `/api/v1/quicktest/<session_id>/answer` |
| GET | `/api/v1/quicktest/<session_id>/results` |

## Lesson quiz (M4b)

10-question mixed-difficulty quiz (MCQ and typed formats). GCSE Maths/CS MCQ quizzes plus topics with a mixed lesson bank (`eursc/science` when registered).

| Method | Path |
|--------|------|
| POST | `/api/v1/lesson-quiz/start` |
| GET | `/api/v1/lesson-quiz/<session_id>/question` |
| POST | `/api/v1/lesson-quiz/<session_id>/answer` |
| GET | `/api/v1/lesson-quiz/<session_id>/results` |

Each entry of `results.problems` for a wrong typed GCSE maths answer may carry `hint_message` (the generic slip line, built when the results are fetched; never in a question or answer response). Logged-in users get `attempt_id` and `attempt_url` when the quiz completes. Lesson metadata includes `lesson_quiz_api` when available.

## Lesson progress

**Preferred (mobile / Bearer):**

| Method | Path |
|--------|------|
| GET | `/api/v1/me/lesson-progress` |
| GET | `/api/v1/me/lesson-progress/<level>/<subject>/<topic>` |
| POST | `/api/v1/me/lesson-progress` |
| DELETE | `/api/v1/me/lesson-progress/<level>/<subject>/<topic>` |

**Legacy (web lesson JS only):** `GET/POST /api/lesson-progress` — requires session + CSRF. Responses include `Deprecation: true` header; use v1 for new clients.

## Weak topics (G1)

Topics ranked by quiz and generator MCQ struggle signals (logged-in only).

| Method | Path |
|--------|------|
| GET | `/api/v1/me/weak-topics` |

Query: `limit` (1–20, default 8), optional `lookback_days` (only count attempts within N days).

Response includes `weak_topics[]` with `level`, `subject`, `topic`, `topic_label`, `weakness_score`, `reasons`, `quiz_average_pct`, `mcq_accuracy_pct`, `quiz_attempts`, `mcq_attempts`, `best_quiz_pct`, `last_practised`, `topic_url`, and `lesson_quiz_url` when a lesson quiz exists.

## Revision queue (G3)

Rule-based spaced revision queue built on top of weak topics (logged-in only). The queue is synced from the latest weak-topic analysis every time it's read — there's no background job. New weak topics get a due date based on how weak they currently look (worse recent accuracy → sooner due date); topics that stop being weak are dropped automatically.

| Method | Path |
|--------|------|
| GET | `/api/v1/me/revision-queue` |
| POST | `/api/v1/me/revision-queue/dismiss` |
| POST | `/api/v1/me/revision-queue/complete` |

**GET** query: `limit` (1–20, default 3), `due_only` (default `1` — only items due today or overdue; pass `0` for the full queue including items snoozed into the future).

Response: `revision_queue[]` with `level`, `subject`, `topic`, `topic_label`, `priority`, `reason`, `due_at`, `due_date`, `last_completed_at`, `topic_url`, and `lesson_quiz_url` when a lesson quiz exists.

**POST** `dismiss` / `complete` body: `{ "level": ..., "subject": ..., "topic": ... }`. `dismiss` ("not now") snoozes the item a few days; `complete` ("done") snoozes it further and records `last_completed_at`. Both return `404 not_found` if the topic isn't currently in the user's queue (e.g. it's no longer weak).

The profile page shows the top 3 due-today items in a "Due today" widget with the same actions.

## Wrong-answer reflections (G4)

Optional student notes after a wrong Check or MCQ answer (logged-in only). Reflections can link to a practice attempt when the client received `attempt_id` from the check or mcq-answer APIs.

| Method | Path |
|--------|------|
| POST | `/api/v1/me/reflections` |
| GET | `/api/v1/me/reflections` |
| GET | `/api/v1/me/reflections/<id>` |

**POST** body: `{ "level", "subject", "topic", "source" }` required (`source`: `check` or `mcq`); plus at least one of `prompt_type` or non-empty `reflection_text`. Optional: `difficulty`, `attempt_id` (must belong to the logged-in user).

`prompt_type` values: `calculation_error`, `misread_question`, `forgot_formula`, `guessed`, `other`. `reflection_text` max 500 characters.

Response `201`: `{ "ok": true, "reflection": { ... } }` with `id`, `topic_label`, `topic_url`, `attempt_id`, `prompt_type`, `reflection_text`, `created_at`.

**GET** query: `limit` (1–100, default 20), `before_id` (cursor), optional `topic` filter, optional `prompt_type` chip filter.

**Check / MCQ APIs** now include `attempt_id` in the JSON response when a practice attempt is recorded (logged-in, valid topic). Retries with `record_attempt: false` do not return a new `attempt_id`.

After a wrong answer on the website (logged-in, generator / Quick Test / saved / shared practice with topic context), an optional **“What tripped you up?”** panel appears with quick-reason chips, optional free text, **Save note**, and **Not now**. Chip-only saves are one click when the text box is empty.

## Cohort stats (G5)

Anonymous aggregate difficulty for the **exact question** on screen (same stem + mark-scheme key). No individual student data is exposed. Stats appear only after at least **20** attempts on that question instance.

Returned on **`POST /api/v1/problems/check`** and **`POST /api/v1/generator/mcq-answer`** (when the session holds the matching generated problem):

```json
"cohort": {
  "wrong_pct": 68.0,
  "sample_size": 142,
  "min_sample_size": 20
}
```

The website shows a muted line such as: *About 68% of students got this wrong (142 attempts).* Below the minimum sample size, `cohort` is omitted.

## Skill gaps and reflections (G6)

Cross-topic roll-up of wrong-answer reflection chips (logged-in only), plus profile history.

| Method | Path |
|--------|------|
| GET | `/api/v1/me/skill-gaps` |
| GET | `/api/v1/me/reflections` (extended) |

**Skill gaps** query: `limit` (1–20, default 6), optional `lookback_days` (default 90). A gap appears when the same `prompt_type` has at least **2** reflections in the lookback window.

Response `skill_gaps[]`: `prompt_type`, `label`, `reflection_count`, `topic_count`, `last_reflected_at`, `overlaps_weak_topic` (true when any linked topic is also in weak-topics), and `topics[]` with `topic_label`, `topic_url`, `lesson_quiz_url`, `is_weak_topic`, `reflection_count`.

**Reflections list** adds query `prompt_type` (chip filter, same values as G4). Items include `prompt_type_label`.

Profile page: **Skill patterns** section (when gaps exist) and **My reflections** with filter chips (`?reflection_type=`).

## Revision planner (G7)

Exam-date study schedule from weak topics (logged-in only). Spreads scoped weak topics across calendar days from **today** through the day **before** the exam (max **2 topics/day**, up to **180** days ahead).

| Method | Path |
|--------|------|
| GET | `/api/v1/me/revision-plan` |
| PUT | `/api/v1/me/revision-plan` |
| DELETE | `/api/v1/me/revision-plan` |

**PUT** body: `{ "level", "subject", "exam_date" }` (`exam_date`: `YYYY-MM-DD`, today or future).

Response `revision_plan`: `exam_date`, `days_remaining`, `study_day_count`, `topics_scheduled`, `weak_topic_count`, `sessions[]` (`plan_date`, `topics[]` with `topic_label`, `topic_url`, `lesson_quiz_url`, `reasons`, weakness metadata).

Profile page: **Exam revision plan** section with date/scope form and day-by-day schedule. Web form: `POST /profile/revision-plan` (CSRF); `action=clear` removes the plan. The Subject `<select>` lists every level/subject pair (`data-level`) and is filtered client-side when Level changes (`initRevisionPlanForm` in `site.js`). Invalid pairs are rejected: web form flashes an error and does not save; `PUT` returns `400 invalid_topic`.

## Quiz history (G2)

Paginated lesson quiz and generator MCQ history for the logged-in user.

| Method | Path |
|--------|------|
| GET | `/api/v1/me/quiz-attempts` |
| GET | `/api/v1/me/quiz-attempts/<id>` |
| GET | `/api/v1/me/mcq-attempts` |
| GET | `/api/v1/me/mcq-attempts/<id>` |

Query (list endpoints): `limit` (1–100, default 20), `before_id` (cursor — pass last item’s `id` for the next page).

**Quiz attempt list** items include `id`, `level`, `subject`, `topic`, `topic_label`, `score`, `total`, `score_pct`, `created_at`, `has_review`, `topic_url`, `review_url`.

**Quiz attempt detail** adds `questions[]` (when stored): each has `index`, `question_html`, `options`, `user_answer`, `correct`, `correct_answer`, `solution_html`, etc. Older attempts without stored problems return `has_review: false` and an empty `questions` array.

**MCQ attempt** items include `user_answer`, `correct_answer`, `correct`, `mode`, `difficulty`, `topic_url`.

Pagination: responses include `next_before_id` (null when no more pages).

## Saved problems, social, moderation

See prior phases. Pagination: `?limit=&before_id=` on feed and notifications. Notification `kind` values include `suggestion_received`, `new_follower`, `challenge_received`, `challenge_complete`, `study_pair_invite`, `class_invite`, and `milestone_earned` (a badge earned, one notification per badge — this is where badge celebrations live now; see the buddy prompt note below for why it moved off the corner widget).

`GET /api/v1/feed` (auth) also returns `qotd_challenge`: today’s `@problem_bot` card on `filter=all` with no `before_id`, or `null`. The card is synthetic (not an activity-event `id`). Web `/feed` shows the same card. Feed items include `actor_avatar` (`face`, `bg`, `extra`); the QOTD card includes `avatar`.

`GET /api/v1/search` also matches **lesson body keywords** (FTS5) as well as topic name/slug/group. The index covers `topics_data.py` metadata and stripped `*_lesson.html` pages. Name/slug hits rank first (`"via": "title"`); other lesson-text hits use `"via": "keywords"`. Topic rows include 1-based `"rank"` (name matches first, then keyword relevance). User rows include `avatar`.

`GET`/`PATCH /api/v1/me/settings` include `avatar: { face, bg, extra }` and `guide: { v, origin, tours, rewards }` (E6 A5). PATCH accepts avatar as that object, or `avatar_face` / `avatar_bg` / `avatar_extra`. Unknown emoji/colours fall back to the default 🙂 on `#eef6fc`. No image upload. Avatar extras 🎓/🎧/⭐ require milestones `topics_10`, `questions_25`, and `streak_7` respectively (E5.5); locked selections are rejected server-side (existing wearers are grandfathered). Public profiles (`GET /api/v1/users/<handle>/profile`) and `GET /api/v1/me/gamification` friend leaderboard rows also include `avatar`. PATCH `guide` is a merge (omit it to leave flags unchanged). `origin` is a boolean; `tours` / `rewards` are objects of boolean flags. Invalid flag names are dropped. Settings **Replay intro** is a web form (`action=replay_guide_intro`), not a separate API. Guide flags are in the settings row of a data export and are erased with the account.

`GET`/`PATCH /api/v1/me/settings` also carry three display preferences, stored with the other profile settings and returned only to their owner (never in public profiles, friends views or any API another user can read): `theme_preference` (`system` default, `light`, `dark`; error code `invalid_theme`), `motion_preference` (`system` default, `reduced`, `off`; `invalid_motion`) and `zorp_sound` (`off` default, `celebrations`; `invalid_zorp_sound`). E11 Phase 1 (2026-11-10) adds two more of the same kind: `celebration_mode` (`full` default, `big` for badges and level-ups only full screen, `small` for corner cards only; `invalid_celebration_mode`) and `perfect_as_card` (boolean, default `false`: a 10/10 lesson quiz shows as a corner card; the 10/10 stage's "Show these as a small card" link sets it). A fourth, `zorp_outfit` (E10 phase 6b), is Zorp's wardrobe choice: `null` when the pupil never chose (Zorp keeps his automatic look), otherwise an object of the non-default slots, for example `{"hat": "beanie"}` (slots `colour`, `antenna`, `feet`, `mouth`, `hat`, `shoes`). `PATCH` takes an object, or `null` to go back to the automatic look; an unknown slot or value answers `400` with `invalid_outfit`, and an item the pupil has not unlocked with their badges answers `400` with `locked_item` (the whole `PATCH` is refused). It is owner-only like the other display settings. A value outside the list answers `400` with `{ ok: false, error, code }` and nothing is saved. `chatter` is defined in code for a later phase but is never accepted: it is rejected like any junk value, and a stored unknown value reads back as `off`. `zorp_sound` only has an effect with full motion (the web client plays Zorp's cues only when the motion level is `full`); it is separate from `sound_enabled`, which covers the answer tones.

`GET /api/v1/me/buddy` (auth) returns `{ ok, buddy }`, where `buddy` is **nullable**: `{ type, message, detail, face, action_url, action_label, actions, topic, task_mark, friend_handle? }` or `null` when nothing currently applies (the bubble is not permanently on). Types, in priority order: `celebrate` (quiz today), `streak_risk` (streak would break tomorrow), `weak_topic` (G1), `friend_challenge` (follows ≥1 person, no challenge sent in 7 days — links to followed friend's profile). (`milestone`, `qotd_nudge` and the `nudge` fallback were removed — badges now surface via the notification bell instead, see below.) Optional query `level`, `subject`, `topic` is the page the widget is on (the widget also sends `X-PB-Buddy-Path` and the API falls back to the Referer). On that weak topic's lesson/generator page, `actions` is **Practise MCQ**, **Take a quiz** (when a lesson quiz exists), and a `stay` action **Keep learning** (the topic is not repeated in the label since E9 Phase 3). Off that page, weak topic has a single **Practise this** link. `task_mark` is an opaque string (quiz/QOTD/lesson-progress/MCQ-count derived, ÷5 for MCQs, plus the UTC date) — clients should treat any change in it as "a new task was done since the last prompt", nothing more; it is not meant to be parsed. After a persisted generator MCQ on the current topic, the client dispatches `pb-buddy-refetch` and the widget updates in place. `GET /api/v1/build-info` returns `{ buddy_embed, study_buddy_js }` version strings for cache debugging. The web widget is non-blocking.

**Web-client quiet rule (not part of the API contract, `static/js/study-buddy.js`):** a single `pb-buddy-quiet` localStorage key (`{until, mark}`) gates the corner bubble. Clicking the bubble's primary action or any secondary link sets a 10-minute quiet window; "Not now" / the `stay` action sets 30 minutes. A bubble is shown again only once the window has passed **and** the server's `task_mark` has changed since the window was set — an ignored bubble otherwise keeps showing (by design) until the user clicks something in it. Only the speech card follows this rule; a small face-only Zorp stays visible in the corner throughout (except during a quiz or on `/welcome`) so answer reactions and the idle animation keep working.

`GET /api/v1/me/gamification` includes `friend_accuracy_leaderboard`: friends-only weekly lesson-quiz + generator-MCQ accuracy (`accuracy_pct`, `earned`/`possible`). `show_accuracy_leaderboard` (settings, default true) hides you from other people’s accuracy boards. Web: `/leaderboard/friends?board=accuracy`. **No global ranking.** `milestones` items are `{key, title, description, blurb, how, family, emoji, tier, earned_at, next_title, next_how}` (E10 phase 4; `accuracy_top_friend` is now titled "Sharp week"). Any successful JSON object response that earned a badge also carries `new_milestones` (display data per badge: `key, title, blurb, family, emoji, tier, next_title, next_how`) and the header `X-PB-Milestones`; badges earned on a redirect or error wait in the session and show on the next page. Catalog includes QOTD badges (`qotd_first`, `qotd_7`), `questions_50`, and friends-only `accuracy_top_friend` (E5.2 — awarded only at rank 1 with ≥2 scored friends and ≥10 answered questions in the week). Also includes `qotd_leaderboard` (today) and `qotd_week_leaderboard` (last 7 UTC days).

`GET /api/v1/qotd/today` is a **difficult** MCQ from the user's own course: `track` and `track_label` name it (`all` and an empty label for the old site-wide question, on a day answered before tracks; `docs/EURSC_MATHS_S4_S5_PLAN.md` section 18). `POST /api/v1/qotd/today/answer` takes an optional `track`, the one the question was shown for; without it the answer is marked on the user's track now. Solution HTML and `correct_answer` are omitted until the user has answered. `POST /api/v1/qotd/today/answer` records the attempt for the friend mini-leaderboard and the study streak only — it does **not** write generator MCQ history or topic activity. After a wrong answer the JSON includes `solution_html` (same idea as the generator “Show Answer” panel).

`GET /api/v1/qotd/week/leaderboard` (auth) returns `{ ok, day_keys, leaderboard }` for the last 7 UTC days (override with `?days=` and `?end_day=YYYY-MM-DD`). Rows: `{ rank, user_id, handle, correct_days, answered_days, days_in_window, is_viewer }`, sorted by correct days, then answered days, then earliest answer time, then handle. Respects `show_accuracy_leaderboard` (same opt-out as the accuracy board). Web: `/qotd?board=week`.

`GET /api/v1/me/gamification` includes `study_streak.freeze_available` and `study_streak.freeze_used_dates` (last 7 UTC days). Profile streak card shows "❄️ 1 skip available this week" when a freeze is unused. Buddy `streak_risk` copy is softer when a freeze is available.

### Planned additions (not implemented)

Document these here when they ship — specs live in `docs/ENGAGEMENT_E5.md`:

- `POST /api/v1/me/push/subscribe`, `DELETE /api/v1/me/push/subscription` — blocked on production HTTPS (E5.7)

The generator endpoints gain a `real_world` value for `mode` when `docs/REAL_WORLD_QUESTIONS.md` is implemented; the request/response shape is otherwise unchanged from `standard`.

### G8 teacher / class mode (Phase 1–6 complete)

Soft teacher flag, classes, join codes, roster, T0–T2 dashboards, frozen set-work, handle invites, audit log, CSV export. **Student Leave is not implemented.** There is **no** `POST /api/v1/me/classes/<id>/leave`. T3 free-text reflections are never in teacher payloads. Set-work uses the **live** generator catalogue (`GENERATOR_LAUNCH_PATHS`); A-Level / Physics / MYP are not added as a side effect. Handle invite still requires the student to accept after disclosure — **no silent add**.

| Method | Path | Auth | Notes |
|--------|------|------|--------|
| GET | `/api/v1/me/teacher` | Yes | `{ enabled, enabled_at, class_count, active_member_cap }` |
| POST | `/api/v1/me/teacher/enable` | Yes | Idempotent. Same login; student app stays |
| GET | `/api/v1/teacher/classes` | Yes | Teacher only (`403 teacher_required` otherwise). `?include_archived=0` hides archived |
| POST | `/api/v1/teacher/classes` | Yes | `{ name, level?, subject? }`. `org_id` is rejected. `201` + class |
| GET | `/api/v1/teacher/classes/<id>` | Yes | Owner only; others `404` |
| POST | `/api/v1/teacher/classes/<id>/rotate-code` | Yes | Owner, not archived |
| POST | `/api/v1/teacher/classes/<id>/archive` | Yes | Sets `archived_at`; pending invites are cancelled |
| GET | `/api/v1/teacher/classes/<id>/roster` | Yes | Owner only; others `404`. Handles, never emails. Includes `aggregates` (T0), per-member `last_active`, `quiz_count_7d`, and `pending_invites` |
| POST | `/api/v1/teacher/classes/<id>/members/<student_id>/remove` | Yes | Owner only; others `404` |
| GET | `/api/v1/teacher/classes/<id>/progress` | Yes | T0 class aggregates. Owner only; others `404` |
| GET | `/api/v1/teacher/classes/<id>/students/<student_id>/progress` | Yes | T1 named progress + T2 skill-gap chips + that student’s set-work n/X. Active member of this class; others `404`. Never `reflection_text` |
| GET | `/api/v1/teacher/classes/<id>/assignments` | Yes | Owner only; others `404` |
| POST | `/api/v1/teacher/classes/<id>/assignments` | Yes | Live catalogue `{ level, subject, topic, difficulty, mode, count (1–20) }`. `{ preview: true }` returns stripped stems + `preview_id`. Assign with `{ preview_id, student_ids[] }` or `{ all: true }`, or generate-and-assign in one POST. Graded later from stored JSON. Owner only |
| GET | `/api/v1/teacher/classes/<id>/assignments/<id>` | Yes | Stems + per-recipient n/X and scores. No answer keys. Owner only |
| GET | `/api/v1/teacher/classes/<id>/invites` | Yes | Pending handle invites. Owner only |
| POST | `/api/v1/teacher/classes/<id>/invites` | Yes | `{ handle }`. Creates a pending invite; does **not** add to the roster. `201`. `404 user_not_found` / `403 blocked` / `409 already_member` / `already_invited` / `400 invite_limit`. Re-inviting after decline still counts toward the 40 pending cap. Pending invites older than 14 days cannot be accepted (same window as retention prune) |
| POST | `/api/v1/teacher/classes/<id>/invites/<invite_id>/cancel` | Yes | Owner only |
| GET | `/api/v1/teacher/classes/<id>/audit` | Yes | Recent class actions (cap 200). Handles, never emails. Owner only |
| GET | `/api/v1/teacher/classes/<id>/roster.csv` | Yes | Roster CSV. Handles, never emails. Owner only |
| GET | `/api/v1/teacher/classes/<id>/assignments.csv` | Yes | Set-work scores CSV. Handles, never emails. Owner only |
| GET | `/api/v1/me/classes` | Yes | Classes the student has joined plus pending `invites`. Includes join `disclosure`. `can_leave` is always `false` |
| POST | `/api/v1/me/classes/join` | Yes | `{ code, disclosed: true }`. Missing disclosure → `400 join_disclosure_required`. Archived or blocked codes → `404 invalid_join_code` |
| GET | `/api/v1/me/class-invites` | Yes | Pending handle invites for the current user, with `disclosure` |
| POST | `/api/v1/me/class-invites/<id>/accept` | Yes | `{ disclosed: true }`. Missing disclosure → `400 join_disclosure_required`. Recipient only |
| POST | `/api/v1/me/class-invites/<id>/decline` | Yes | Recipient only |
| GET | `/api/v1/me/class-work` | Yes | Frozen sets assigned to the current user while they are an **active** member. `can_reroll` / `can_leave` always `false` |
| GET | `/api/v1/me/class-work/<assignment_id>` | Yes | Frozen items. Strips `correct_answer` / `correct_answer_raw` / solution until that item is server-graded. Active member and recipient only |
| POST | `/api/v1/me/class-work/<assignment_id>/answer` | Yes | `{ index, user_answer }`. Client `correct_answer` / `correct_answer_raw` are ignored. Grades from stored `problems_json`. The returned `class_work.problems[i]` of a wrong typed GCSE maths answer may carry `hint_message` (generic slip line, only after grading, never stored) |

Class JSON: `id`, `name`, `level`, `subject`, `org_id` (always `null`), `join_code` (teacher payloads only), `join_code_rotated_at`, `created_at`, `archived_at`, `active_member_cap` (`40`), `active_member_count`.

Student class JSON: `id`, `name`, `level`, `subject`, `teacher_handle`, `joined_at`, `archived_at`, `can_leave` (`false`). No join code.

Roster member JSON: `student_id`, `handle`, `status`, `joined_at`, `removed_at`, `last_active`, `quiz_count_7d`. Never email.

T0 `aggregates`: `student_count`, `avg_quiz_pct`, `students_with_quizzes`, `quiz_attempts_7d`, `mcq_attempts_7d`, `top_weak_topics[]`, `set_work` (`available` once any assignment exists; `assigned` / `complete` recipient counts). Roster only — not a public ranking.

T1+T2 `progress`: `student_id`, `handle`, `weak_topics`, `recent_quizzes` (score/total/topic/date only), `lessons` (completed step counts), `due_today_count`, `skill_gaps` (chip labels, not free text), `set_work` (n/X and scores for this class).

Web: `/teacher/classes`, `/teacher/classes/<id>/roster` (invite by handle + CSV + activity log), `/teacher/classes/<id>/students/<id>`, `/teacher/classes/<id>/assignments` (preview then assign), `/teacher/classes/<id>/assignments/<id>` (n/X + scores), `/teacher/classes/<id>/audit`, `/teacher/classes/<id>/roster.csv`, `/teacher/classes/<id>/assignments.csv`, `/classes` (join after checkbox, accept/decline invites; no Leave), `/class-work`, `/class-work/<id>`.

Not in this track: student Leave, T3 to teachers.

`GET /api/v1/me/export` includes `teacher: { enabled, enabled_at, classes, assignments_created, invites_sent, class_audit }` (join codes for classes you own; assignment metadata without answer keys or other students’ emails; audit handles only), `classes_joined` (no join codes), `class_work` (your answers and scores, not stored answer keys), and `class_invites_received`. Account deletion cascades `teacher_profiles`, `classes`, `class_memberships`, `class_assignments`, `class_assignment_recipients`, `class_assignment_previews`, and `class_invites`. `class_audit_events.actor_id` is SET NULL; `subject_handle` matching the deleted handle is scrubbed.

## Error codes

| Code | HTTP | Meaning |
|------|------|---------|
| `auth_required` | 401 / 403 | Login or token required |
| `invalid_credentials` | 401 | Wrong email/password |
| `invalid_token` | 401 | Bad or revoked Bearer token |
| `validation_error` | 400 | Register validation failed (`fields` object) |
| `email_taken` | 409 | Register: email in use |
| `handle_taken` | 409 | Register: handle in use |
| `rate_limited` | 429 | Daily limit exceeded |
| `not_found` | 404 | Resource missing |
| `user_not_found` | 404 | Handle not found |
| `topic_not_found` | 404 | Invalid topic path |
| `lesson_not_found` | 404 | No lesson for topic |
| `quiz_not_available` | 404 | Topic has no lesson MCQ quiz |
| `forbidden` | 403 | Not allowed (e.g. quick test session) |
| `blocked` | 403 | User blocked |
| `not_accessible` | 403 | Share visibility |
| `profile_private` | 403 | Profile hidden |
| `invalid_json` | 400 | Body not JSON object |
| `invalid_field` | 400 | Bad field value |
| `invalid_payload` | 400 | Malformed request |
| `missing_fields` | 400 | Required fields absent |
| `invalid_action` | 400 | Bad generate/quicktest action |
| `invalid_difficulty` | 400 | Unknown difficulty |
| `invalid_visibility` | 400 | Bad visibility value |
| `invalid_topic` | 400 | Topic validation failed |
| `self_follow` / `self_block` / `self_report` / `self_suggest` | 400 | Self-action |
| `query_too_short` | 400 | Search query < 2 chars |
| `no_problem` | 400 | No generated problem to save/share |
| `no_variant` | 400 | Nothing to reroll |
| `reroll_failed` | 400 | Reroll error |
| `generate_failed` | 500 | Generator error |
| `server_error` | 500 | Unhandled exception |
| `method_not_allowed` | 405 | Wrong HTTP method |
| `finished` / `not_finished` | 400 | Quick test state |
| `share_limit` | 400 | 200 shared questions cap |
| `saved_limit` | 400 | 200 saved problems cap |
| `inbox_limit` | 400 | Recipient inbox full |
| `invalid_csrf` | 403 | Legacy lesson-progress CSRF |
| `teacher_required` | 403 | Teacher endpoints before enable |
| `class_limit` | 400 | Too many active classes |
| `class_archived` | 400 | Teacher action on an archived class (rotate, assign, invite) |
| `join_disclosure_required` | 400 | Join without confirming disclosure |
| `invalid_join_code` | 404 | Unknown, archived, or unusable join code |
| `self_join` | 400 | Teacher joining their own class |
| `already_member` | 409 | Already an active member |
| `class_full` | 400 | Active member cap (40) reached |
| `invalid_count` | 400 | Set-work question count not in 1–20 |
| `no_recipients` | 400 | Assign without students or empty roster |
| `not_in_class` | 400 | Assign to someone not an active member |
| `assignment_limit` | 400 | Too many assignments on one class |
| `already_answered` | 400 | Class-work item already graded |
| `already_complete` | 400 | Frozen set already finished |
| `invalid_index` | 400 | Class-work question index out of range |
| `invite_limit` | 400 | 40 live pending invites on the class |
| `invite_not_pending` | 409 | Invite already answered or past 14 days |

Success shape: `{ "ok": true, ... }`.

## PWA (M2)

| Asset | Path |
|-------|------|
| Manifest | `/manifest.webmanifest` |
| Service worker | `/sw.js` |
| Offline page | `/offline` |

Deploy notes: `docs/DEPLOY.md`.
