"""
Build 10-question lesson quizzes (3 foundational, 4 intermediate, 3 difficult)
from a topic's lesson bank (mixed formats) or MCQ mode.
"""
import random
import re

from generators.shared.answer_checkers import (
    MAX_USER_ANSWER_LEN,
    check_answer,
    problem_answer_form,
    problem_answer_prereqs,
)
from generators.shared.answer_units import problem_question_text
from generators.shared.question_kind import quiz_kind
from generators.shared.variant_utils import mcq_source, reset_mcq_source

LESSON_QUIZ_MIX = (
    ("foundational", 3),
    ("intermediate", 4),
    ("difficult", 3),
)

_MAX_GENERATION_ATTEMPTS = 120
# GCSE maths quizzes also reject a question whose kind (generators/shared/question_kind.py: the question text with
# its numbers, names and letters replaced) is already in the quiz.  After this many attempts at one question the kind
# check is dropped for that question, so a band with few kinds still fills its slot (docs/GCSE_MATHS_VARIETY.md, 6).
_KIND_CHECK_ATTEMPTS = 60
# For the first attempts a GCSE maths quiz also refuses a second question from one generator (variant_utils.mcq_source),
# whose texts can differ in context words only ("pets" and "books"), unless every generator the band can draw from is
# already in the quiz.  After this many attempts only the kind (the text template) is checked.
_SOURCE_CHECK_ATTEMPTS = 30


def uses_kind_check(level, subject):
    """GCSE maths quizzes do not ask two questions of one kind (variety plan decision V7), nor do European School maths
    quizzes, built from the same slots (docs/EURSC_MATHS_S4_S5_PLAN.md, section 6), nor S6-S7 maths quizzes, whose
    generated kinds come round with new numbers (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 1); no other subject
    does."""
    return (level in ("gcse", "eursc") and subject == "maths") or (level, subject) == ("eursc", "maths67")


def _question_key(problem):
    """Normalized question text used to detect duplicate problems in one quiz."""
    q = problem.get("question") or ""
    return re.sub(r"\s+", " ", str(q).strip())


def is_lesson_quiz_problem(problem):
    """True if the problem can be graded as MCQ or as a typed session answer."""
    if not isinstance(problem, dict):
        return False
    if not str(problem.get("question") or "").strip():
        return False
    if problem.get("options") and problem.get("correct_answer"):
        return True
    if problem.get("correct_answer_raw") is not None and problem.get("answer_type"):
        return True
    return False


def _quiz_generation_mode(topic_config):
    """Prefer an explicit lesson bank; otherwise keep existing MCQ quizzes."""
    if topic_config.get("lesson_bank"):
        return "lesson"
    return "mcq"


def _call_generator(generator, difficulty, mode, variant_name=None):
    kwargs_list = []
    if variant_name:
        kwargs_list.append({"variant_name": variant_name})
    kwargs_list.extend(({}, {"variant_name": None}))
    last_error = None
    for extra in kwargs_list:
        try:
            return generator(difficulty, mode, **extra)
        except TypeError:
            try:
                return generator(difficulty, mode)
            except Exception as exc:
                last_error = exc
                continue
        except Exception as exc:
            last_error = exc
            continue
    if last_error:
        return None
    return None


def topic_supports_lesson_mcq(topic_config):
    """Return True if the topic generator can produce MCQ problems."""
    generator = topic_config["func"]
    for kwargs in ({}, {"variant_name": None}):
        try:
            problem = generator("foundational", "mcq", **kwargs)
        except TypeError:
            try:
                problem = generator("foundational", "mcq")
            except Exception:
                return False
        except Exception:
            return False
        else:
            if problem.get("options") and problem.get("correct_answer"):
                return True
    return False


def topic_supports_lesson_quiz(topic_config):
    """Capability detection: MCQ and/or typed lesson-bank problems."""
    mode = _quiz_generation_mode(topic_config)
    generator = topic_config["func"]
    problem = _call_generator(generator, "foundational", mode)
    if is_lesson_quiz_problem(problem):
        return True
    if mode != "mcq" and topic_supports_lesson_mcq(topic_config):
        return True
    return False


def _generate_quiz_problem(generator, variants_func, difficulty, seen_keys, rng=None, mode="mcq", seen_kinds=None):
    """Return one unique gradable quiz problem, or None if none found.

    ``seen_kinds`` (a set, GCSE maths only) also rejects a question of a kind already in the quiz until
    ``_KIND_CHECK_ATTEMPTS`` attempts have failed; the kind of the accepted question is added to it."""
    rng = rng or random
    check_sources = None
    for attempt in range(_MAX_GENERATION_ATTEMPTS):
        variant_name = None
        if seen_kinds is not None:
            reset_mcq_source()
        try:
            if variants_func:
                variants = variants_func(difficulty, mode)
                if variants and seen_kinds is not None and check_sources is None:
                    # a band whose every generator is already in the quiz cannot avoid one: do not spend attempts on it
                    possible = set().union(*(getattr(v, "_mcq_sources", None) or {None} for v in variants))
                    check_sources = any(src is None or ("source", src) not in seen_kinds for src in possible)
                if variants:
                    variant = rng.choice(variants)
                    variant_name = getattr(variant, "__name__", None)
                    problem = _call_generator(generator, difficulty, mode, variant_name)
                else:
                    problem = _call_generator(generator, difficulty, mode)
            else:
                problem = _call_generator(generator, difficulty, mode)
        except Exception:
            continue

        if not is_lesson_quiz_problem(problem):
            continue

        key = _question_key(problem)
        if key and key in seen_keys:
            continue
        kind = source = None
        if seen_kinds is not None:
            kind = quiz_kind(problem)
            if kind in seen_kinds and attempt < _KIND_CHECK_ATTEMPTS:
                continue
            source = mcq_source()
            if (source is not None and check_sources and ("source", source) in seen_kinds
                    and attempt < _SOURCE_CHECK_ATTEMPTS):
                continue

        out = dict(problem)
        out["difficulty"] = difficulty
        if variant_name and not out.get("variant_name"):
            out["variant_name"] = variant_name
        if key:
            seen_keys.add(key)
        if kind is not None:
            seen_kinds.add(kind)
        if source is not None:
            seen_kinds.add(("source", source))
        return out
    return None


def _generate_mcq_problem(generator, variants_func, difficulty, seen_keys, rng=None):
    """Return one unique MCQ problem dict, or None if none found."""
    problem = _generate_quiz_problem(
        generator, variants_func, difficulty, seen_keys, rng, mode="mcq"
    )
    if problem and problem.get("options") and problem.get("correct_answer"):
        return problem
    return None


def _fill_quiz_slot(
    generator, variants_func, difficulty, count, problems, seen_keys, rng=None, mode="mcq", seen_kinds=None
):
    """Append up to `count` unique problems for one difficulty band."""
    rng = rng or random
    added = 0
    # Mixed lesson banks: take one MCQ first when the band has one, so a random
    # 10-question draw cannot be typed-only (ES0 fixture has 1 MCQ in 5 items).
    if mode == "lesson":
        mcq = _generate_mcq_problem(
            generator, variants_func, difficulty, seen_keys, rng
        )
        if mcq:
            problems.append(mcq)
            added += 1
    while added < count:
        problem = _generate_quiz_problem(
            generator, variants_func, difficulty, seen_keys, rng, mode=mode, seen_kinds=seen_kinds
        )
        if not problem:
            break
        problems.append(problem)
        added += 1


def _is_mcq(problem):
    return bool(problem.get("options") and problem.get("correct_answer"))


def _ensure_typed(generator, variants_func, problems, seen_keys, rng):
    """A mixed lesson bank must give a mixed quiz (docs/EUROPEAN_SCHOOL_SCIENCE.md "Mixed quiz design").

    The MCQ-first rule in _fill_quiz_slot stops a typed-only draw; this is its mirror. Before it, about
    1 seeded draw in 100 was MCQ-only for most eursc/science banks (science_lab: seeds 13 and 20;
    test_es2_science_lab_smoke.py failed with random.seed(200) or (275)). Swaps the last MCQ of one band
    for a typed problem of the same band; leaves the quiz as it is if the bank has no typed variant.
    """
    if not problems or not all(_is_mcq(p) for p in problems):
        return
    for difficulty in ("intermediate", "difficult", "foundational"):
        idx = [i for i, p in enumerate(problems) if p.get("difficulty") == difficulty]
        if not idx:
            continue
        for _ in range(40):
            problem = _generate_quiz_problem(
                generator, variants_func, difficulty, seen_keys, rng, mode="lesson"
            )
            if not problem:
                break
            if not _is_mcq(problem):
                seen_keys.discard(_question_key(problems[idx[-1]]))
                problems[idx[-1]] = problem
                return
            seen_keys.discard(_question_key(problem))


def build_single_mcq(level, subject, topic, topic_config, *, difficulty='difficult', rng=None):
    """One MCQ at ``difficulty``, or None if the topic cannot produce one."""
    rng = rng or random
    problem = _generate_mcq_problem(
        topic_config['func'],
        topic_config.get('variants_func'),
        difficulty,
        set(),
        rng,
    )
    if problem:
        problem['difficulty'] = difficulty
    return problem


_KIND_CHECK_BUILDS = 6
# Generator calls one GCSE maths quiz may spend on redrawing (all builds together): a band that cannot avoid a repeated
# kind must not cost six full builds of a slow generator.  Deterministic (a count, not a clock).
_KIND_CHECK_BUDGET = 400


def _repeats(problems):
    """How many questions of one quiz repeat a kind already asked (``quiz_kind``)."""
    kinds = [quiz_kind(p) for p in problems]
    return len(kinds) - len(set(kinds))


def build_lesson_quiz(level, subject, topic, topic_config, *, seed=None):
    """
    Build 10 shuffled quiz problems: 3 foundational, 4 intermediate, 3 difficult.

    Topics with ``lesson_bank`` draw from mixed lesson-mode generators
    ({options, correct_answer} or {correct_answer_raw, answer_type, ...}).
    Other topics keep the existing MCQ-only bank.
    No two questions in the quiz share the same question text, and a GCSE maths
    quiz does not ask two questions of one kind (see ``uses_kind_check``).
    Optional seed produces a reproducible quiz (for friend challenges).
    """
    rng = random.Random(seed) if seed is not None else random
    if not uses_kind_check(level, subject):
        return _build_lesson_quiz_once(level, subject, topic, topic_config, rng)
    # The kind check is greedy, so a band can be left with only kinds the quiz already has; draw again (the same
    # seeded stream, so a seed still gives one quiz) rather than hand out a repeat, and keep the best build.
    calls = [0]
    best = None
    for _ in range(_KIND_CHECK_BUILDS):
        problems = _build_lesson_quiz_once(level, subject, topic, topic_config, rng, calls)
        score = (-len(problems), _repeats(problems))
        if best is None or score < best[0]:
            best = (score, problems)
        if score[1] == 0 or calls[0] >= _KIND_CHECK_BUDGET:
            break
    return best[1]


def _build_lesson_quiz_once(level, subject, topic, topic_config, rng, calls=None):
    generator = topic_config["func"]
    if calls is not None:                      # count generator calls (the redraw budget above)
        inner = generator

        def generator(*args, **kwargs):
            calls[0] += 1
            return inner(*args, **kwargs)
    variants_func = topic_config.get("variants_func")
    mode = _quiz_generation_mode(topic_config)
    problems = []
    seen_keys = set()
    seen_kinds = set() if uses_kind_check(level, subject) else None

    for difficulty, count in LESSON_QUIZ_MIX:
        _fill_quiz_slot(
            generator, variants_func, difficulty, count, problems, seen_keys, rng, mode=mode,
            seen_kinds=seen_kinds,
        )

    if len(problems) < 10:
        for difficulty in ("foundational", "intermediate", "difficult"):
            _fill_quiz_slot(
                generator,
                variants_func,
                difficulty,
                10 - len(problems),
                problems,
                seen_keys,
                rng,
                mode=mode,
                seen_kinds=seen_kinds,
            )
            if len(problems) >= 10:
                break

    if len(problems) < 10 and mode != "mcq":
        for difficulty in ("foundational", "intermediate", "difficult"):
            _fill_quiz_slot(
                generator,
                variants_func,
                difficulty,
                10 - len(problems),
                problems,
                seen_keys,
                rng,
                mode="mcq",
            )
            if len(problems) >= 10:
                break

    if not problems:
        raise ValueError(f"No lesson-quiz problems available for {level}/{subject}/{topic}")

    if mode == "lesson":
        _ensure_typed(generator, variants_func, problems, seen_keys, rng)
    rng.shuffle(problems)
    return problems[:10]


def build_lesson_mcq_quiz(level, subject, topic, topic_config, *, seed=None):
    """MCQ-only quiz (friend challenges). Mixed lesson banks use :func:`build_lesson_quiz`."""
    forced = dict(topic_config)
    forced['lesson_bank'] = False
    return build_lesson_quiz(level, subject, topic, forced, seed=seed)


def _user_answer_text(user_answer):
    if isinstance(user_answer, dict):
        user_answer = user_answer.get("user_answer")
    if user_answer is None:
        return ""
    text = str(user_answer).strip()
    if len(text) > MAX_USER_ANSWER_LEN:
        return text[:MAX_USER_ANSWER_LEN]
    return text


def grade_lesson_quiz_problem(problem, user_answer):
    """
    Grade one lesson-quiz answer against the saved session problem.

    Never uses a client-supplied answer key. Overall quiz scoring stays
    one point per fully correct question.
    """
    user = _user_answer_text(user_answer)
    if problem.get("options") and problem.get("correct_answer"):
        letter = user.upper()[:1]
        correct_letter = (problem.get("correct_answer") or "").strip().upper()[:1]
        ok = bool(letter and correct_letter and letter == correct_letter)
        return {
            "user_answer": letter,
            "correct": ok,
            "score": 1 if ok else 0,
            "score_total": 1,
        }

    raw = problem.get("correct_answer_raw")
    answer_type = problem.get("answer_type") or "number"
    if raw is None:
        return {
            "user_answer": user,
            "correct": False,
            "score": 0,
            "score_total": 1,
        }

    try:
        result = check_answer(
            answer_type,
            raw,
            user,
            form=problem_answer_form(problem),
            subject=problem.get("answer_subject"),
            labels=problem.get("answer_labels"),
            prereqs=problem_answer_prereqs(problem),
            # The units the question asks for come from the saved session problem only, as on the practice page.
            question=problem_question_text(problem),
        )
    except ValueError:
        return {
            "user_answer": user,
            "correct": False,
            "score": 0,
            "score_total": 1,
        }

    score_total = int(result.get("score_total") or 1)
    if result.get("score") is not None:
        score = int(result["score"])
    else:
        score = score_total if result.get("correct") else 0
    ok = bool(result.get("correct"))
    return {
        "user_answer": user,
        "correct": ok,
        "score": score,
        "score_total": score_total,
        "feedback": result.get("feedback"),
    }


def lesson_quiz_problems_are_mixed(problems):
    """True when at least one question is typed rather than MCQ."""
    for problem in problems or []:
        if not (problem.get("options") and problem.get("correct_answer")):
            return True
    return False
