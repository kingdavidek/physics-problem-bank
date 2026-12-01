"""Lesson-complete / ninja / master status and related badge keys."""
from calendar import monthrange
from datetime import datetime, timezone
import json

from models.lesson_steps import lesson_step_total
from topic_registry import TOPICS, iter_topics

QUIZ_LENGTH = 10
MASTER_MONTHS = 3
STATUS_TIERS = (5, 10, 20)

_SUBJECT_LABELS = {
    'maths': 'Maths',
    'maths67': 'Maths S6–S7',   # European School S6-S7 (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md)
    'physics': 'Physics',
    'cs': 'Computer Science',
    'chemistry': 'Chemistry',
    'science': 'Integrated Science',
}
_LEVEL_LABELS = {
    'gcse': 'GCSE',
    'alevel': 'A-Level',
    'myp': 'MYP',
    'eursc': 'European School',
}
_KIND_EMOJI = {
    'completed': '📘',
    'ninja': '🥷',
    'master': '👑',
}
_KIND_TIER = {
    'completed': 'bronze',
    'ninja': 'silver',
    'master': 'gold',
}
_TIER_EMOJI = {5: '🌱', 10: '🌳', 20: '🌟'}
_TIER_TIER = {5: 'bronze', 10: 'silver', 20: 'gold'}


def _parse_iso(value):
    if not value:
        return None
    text = str(value).replace('Z', '+00:00')
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _add_months(dt, months=MASTER_MONTHS):
    month_index = dt.month - 1 + months
    year = dt.year + month_index // 12
    month = month_index % 12 + 1
    day = min(dt.day, monthrange(year, month)[1])
    return dt.replace(year=year, month=month, day=day)


def is_perfect_quiz(score, total):
    total = int(total or 0)
    score = int(score or 0)
    return total >= QUIZ_LENGTH and score == total


def topic_badge_key(kind, level, subject, topic):
    return f'topic_{kind}:{level}:{subject}:{topic}'


def aggregate_badge_key(kind, count):
    return f'topics_{kind}_{count}'


def subject_badge_key(kind, level, subject):
    return f'subject_{kind}:{level}:{subject}'


def _topic_name(level, subject, topic):
    cfg = ((TOPICS.get(level) or {}).get(subject) or {}).get(topic) or {}
    return cfg.get('name') or str(topic).replace('_', ' ').title()


def _subject_title(level, subject):
    return (
        f"{_LEVEL_LABELS.get(level, str(level).title())} "
        f"{_SUBJECT_LABELS.get(subject, str(subject).title())}"
    )


REWARD_LINE_MAX = 80   # docs/ZORP_CHARM.md 3.3: a reward line is at most 80 characters


def _fit(text, fallback):
    """The line with the topic's name in it when it fits a reward line, else the name-free fallback."""
    return text if len(text) <= REWARD_LINE_MAX else fallback


_NEXT_KIND = {'completed': 'ninja', 'ninja': 'master', 'master': None}
_FAMILY = {
    'completed': 'topic_completed',
    'ninja': 'topic_ninja',
    'master': 'topic_master',
}


def topic_badge_meta(key):
    """Display metadata for per-topic / aggregate keys not in the static catalog.

    E10 phase 4: also `blurb` (what you did), `how` (how to earn), `next` (the next badge key in the line, if any) and
    `family` (the badge stage's choreography). Texts are Zorp's voice, so they stay short (reward lines, 80 characters).
    """
    if not key:
        return None
    if key.startswith('topic_'):
        try:
            kind, level, subject, topic = key.split(':', 3)
        except ValueError:
            return None
        kind = kind[len('topic_'):]
        name = _topic_name(level, subject, topic)
        titles = {
            'completed': f'{name} lesson complete',
            'ninja': f'{name} ninja',
            'master': f'{name} master',
        }
        descriptions = {
            'completed': f'Finish every lesson checkpoint on {name}',
            'ninja': f'Complete the {name} lesson and score 10/10 on its quiz',
            'master': f'Reach {name} ninja, then two consecutive 10/10 quizzes',
        }
        blurbs = {
            'completed': _fit(f'You finished every lesson step on {name}.', 'You finished every lesson step on this topic.'),
            'ninja': _fit(f'You finished the lesson and aced the {name} quiz.', 'You finished the lesson and aced its quiz.'),
            'master': _fit(f'You scored 10 out of 10 twice in a row on {name}.', 'You scored 10 out of 10 twice in a row on it.'),
        }
        hows = {
            'completed': _fit(f'Finish every lesson step on {name}.', 'Finish every lesson step on this topic.'),
            'ninja': 'Finish the lesson, then score 10 out of 10 on its quiz.',
            'master': 'Reach ninja, then score 10 out of 10 on two quizzes in a row.',
        }
        if kind not in titles:
            return None
        nxt = _NEXT_KIND.get(kind)
        return {
            'title': titles[kind],
            'description': descriptions[kind],
            'blurb': blurbs[kind],
            'how': hows[kind],
            'next': topic_badge_key(nxt, level, subject, topic) if nxt else None,
            'family': _FAMILY[kind],
            'emoji': _KIND_EMOJI.get(kind, '★'),
            'tier': _KIND_TIER.get(kind, 'bronze'),
        }
    if key.startswith('subject_'):
        try:
            kind, level, subject = key.split(':', 2)
        except ValueError:
            return None
        kind = kind[len('subject_'):]
        title = _subject_title(level, subject)
        titles = {
            'completed': f'{title} complete',
            'ninja': f'{title} ninja',
            'master': f'{title} master',
        }
        if kind not in titles:
            return None
        return _subject_entry(kind, level, subject, title)
    return None


_SUBJECT_COPY = {
    'completed': ('You finished the lessons on every {t} topic.', 'Finish the lessons on every {t} topic.'),
    'ninja': ('You reached ninja on every {t} topic.', 'Reach ninja on every {t} topic.'),
    'master': ('You reached master on every {t} topic.', 'Reach master on every {t} topic.'),
}


def _subject_entry(kind, level, subject, title):
    blurb, how = _SUBJECT_COPY[kind]
    nxt = _NEXT_KIND.get(kind)
    return {
        'title': f'{title} {kind}' if kind != 'completed' else f'{title} complete',
        'description': f'Reach {kind} on every {title} topic',
        'blurb': blurb.format(t=title),
        'how': how.format(t=title),
        'next': subject_badge_key(nxt, level, subject) if nxt else None,
        'family': 'subject',
        'emoji': '🎓',
        'tier': 'gold',
    }


_AGG_COPY = {
    'completed': ('You finished the lessons on {n} topics.', 'Finish the lessons on {n} topics.'),
    'ninja': ('You reached ninja on {n} topics.', 'Reach ninja on {n} topics.'),
    'master': ('You reached master on {n} topics.', 'Reach master on {n} topics.'),
}


def catalog_extra_entries():
    """Global 5/10/20 and per-subject badges (not per-topic)."""
    entries = {}
    labels = {
        'completed': 'lessons complete',
        'ninja': 'topic ninjas',
        'master': 'topic masters',
    }
    for kind, label in labels.items():
        for i, count in enumerate(STATUS_TIERS):
            blurb, how = _AGG_COPY[kind]
            nxt_count = STATUS_TIERS[i + 1] if i + 1 < len(STATUS_TIERS) else None
            entries[aggregate_badge_key(kind, count)] = {
                'title': f'{count} {label}',
                'description': f'Reach {kind} status on {count} topics',
                'blurb': blurb.format(n=count),
                'how': how.format(n=count),
                'next': aggregate_badge_key(kind, nxt_count) if nxt_count else None,
                'family': _FAMILY[kind],
                'emoji': _TIER_EMOJI.get(count, '★'),
                'tier': _TIER_TIER.get(count, 'bronze'),
            }
    for level, subjects in TOPICS.items():
        if not isinstance(subjects, dict):
            continue
        for subject, topics in subjects.items():
            slugs = [slug for slug, _cfg in iter_topics(topics)]
            if not slugs:
                continue
            title = _subject_title(level, subject)
            for kind in ('completed', 'ninja', 'master'):
                entries[subject_badge_key(kind, level, subject)] = _subject_entry(kind, level, subject, title)
    return entries


def resolve_step_total(level, subject, topic, step_total, completed_keys=None):
    """Use stored step_total when set; otherwise fall back to the lesson template."""
    stored = int(step_total or 0)
    if stored > 0:
        return stored
    canonical = lesson_step_total(level, subject, topic)
    if canonical > 0:
        return canonical
    return 0


def compute_topic_status(completed_keys, step_total, quizzes, now=None):
    """Return status flags for one topic.

    Lesson complete = every lesson checkpoint done (step_total > 0).
    Ninja = lesson complete and at least one 10/10 quiz.
    Master = ninja plus two consecutive 10-question perfects; active for
    3 months after the qualifying quiz, extended by later 10/10s in-window.
    """
    now = now or datetime.now(timezone.utc)
    keys = [k for k in (completed_keys or []) if k]
    total_steps = int(step_total or 0)
    lesson_complete = total_steps > 0 and len(keys) >= total_steps
    progress = 0.0
    if total_steps > 0:
        progress = min(1.0, len(keys) / float(total_steps))

    qualifying = []
    for quiz in quizzes or []:
        q_total = int(quiz.get('total') or 0)
        if q_total < QUIZ_LENGTH:
            continue
        dt = _parse_iso(quiz.get('created_at'))
        if dt is None:
            continue
        qualifying.append((dt, is_perfect_quiz(quiz.get('score'), q_total)))

    has_perfect = any(perfect for _dt, perfect in qualifying)
    ninja = bool(lesson_complete and has_perfect)

    master_expires = None
    master_ever = False
    streak = 0
    for dt, perfect in qualifying:
        in_window = master_expires is not None and dt <= master_expires
        if in_window:
            if perfect:
                master_expires = _add_months(dt, MASTER_MONTHS)
            streak = 1 if perfect else 0
            continue
        if perfect:
            streak += 1
        else:
            streak = 0
        if streak >= 2:
            master_ever = True
            master_expires = _add_months(dt, MASTER_MONTHS)

    master_active = bool(
        ninja
        and master_expires is not None
        and now <= master_expires
    )
    if not ninja:
        master_active = False

    if master_active:
        mastery = 1.0
    elif ninja:
        mastery = 0.67
    elif lesson_complete:
        mastery = 0.34
    else:
        mastery = round(0.34 * progress, 3)

    return {
        'lesson_complete': lesson_complete,
        'ninja': ninja,
        'master_ever': bool(ninja and master_ever),
        'master_active': master_active,
        'master_expires_at': master_expires.isoformat() if master_expires and master_active else None,
        'mastery': mastery,
        'step_total': total_steps,
        'completed_count': len(keys),
        # E11 Phase 4: perfect 10-question quizzes in a row at the end (the mastery path's "one more 10/10 in a row")
        'perfect_run': streak,
    }


def topic_status_map(conn, user_id, now=None):
    """(level, subject, topic) → status dict for topics with lesson or quiz data."""
    now = now or datetime.now(timezone.utc)
    lessons = {}
    lesson_cols = {
        row[1] for row in conn.execute('PRAGMA table_info(lesson_progress)').fetchall()
    }
    step_select = ', step_total' if 'step_total' in lesson_cols else ''
    rows = conn.execute(
        f'''
        SELECT level, subject, topic, completed_keys_json{step_select}
        FROM lesson_progress
        WHERE user_id = ?
        ''',
        (user_id,),
    ).fetchall()
    for row in rows:
        raw = row['completed_keys_json'] or '[]'
        try:
            keys = json.loads(raw)
        except (TypeError, ValueError):
            keys = []
        if not isinstance(keys, list):
            keys = []
        step_total = 0
        if 'step_total' in row.keys():
            step_total = int(row['step_total'] or 0)
        level = row['level']
        subject = row['subject']
        topic = row['topic']
        cleaned_keys = [k for k in keys if isinstance(k, str) and k.strip()]
        lessons[(level, subject, topic)] = {
            'completed_keys': cleaned_keys,
            'step_total': resolve_step_total(
                level,
                subject,
                topic,
                step_total,
                cleaned_keys,
            ),
        }

    quizzes = {}
    # 2026-11-12 (E11, David's decision on the plan's section 12 question): a Quick Test (is_quicktest, its score is marks) neither
    # makes a ninja or a master nor breaks a run of 10/10s; only the topic's lesson quiz counts, as the badge copy says ("its quiz")
    quiz_cols = {row[1] for row in conn.execute('PRAGMA table_info(quiz_attempts)').fetchall()}
    not_quick = ' AND is_quicktest = 0' if 'is_quicktest' in quiz_cols else ''
    quiz_rows = conn.execute(
        f'''
        SELECT level, subject, topic, score, total, created_at
        FROM quiz_attempts
        WHERE user_id = ? AND is_retry = 0{not_quick}
        ORDER BY created_at ASC, id ASC
        ''',
        (user_id,),
    ).fetchall()
    for row in quiz_rows:
        key = (row['level'], row['subject'], row['topic'])
        quizzes.setdefault(key, []).append({
            'score': row['score'],
            'total': row['total'],
            'created_at': row['created_at'],
        })

    out = {}
    for key in set(lessons) | set(quizzes):
        lesson = lessons.get(key) or {}
        out[key] = compute_topic_status(
            lesson.get('completed_keys') or [],
            lesson.get('step_total') or 0,
            quizzes.get(key) or [],
            now=now,
        )
    return out


def subject_slugs_for_badges():
    subjects = []
    for level, subjects_map in TOPICS.items():
        if not isinstance(subjects_map, dict):
            continue
        for subject, topics in subjects_map.items():
            slugs = [slug for slug, _cfg in iter_topics(topics)]
            if slugs:
                subjects.append((level, subject, slugs))
    return subjects


def gcse_subject_slugs():
    """Backward-compatible alias for GCSE subject badge groups."""
    return [
        item for item in subject_slugs_for_badges()
        if item[0] == 'gcse'
    ]


def milestone_keys_for_statuses(statuses):
    """Badge keys that should be awarded for the given status map."""
    keys = []
    counts = {'completed': 0, 'ninja': 0, 'master': 0}
    for (level, subject, topic), status in statuses.items():
        if status.get('lesson_complete'):
            counts['completed'] += 1
            keys.append(topic_badge_key('completed', level, subject, topic))
        if status.get('ninja'):
            counts['ninja'] += 1
            keys.append(topic_badge_key('ninja', level, subject, topic))
        if status.get('master_ever'):
            counts['master'] += 1
            keys.append(topic_badge_key('master', level, subject, topic))
    for kind, n in counts.items():
        for threshold in STATUS_TIERS:
            if n >= threshold:
                keys.append(aggregate_badge_key(kind, threshold))
    for level, subject, slugs in subject_slugs_for_badges():
        for kind, flag in (('completed', 'lesson_complete'), ('ninja', 'ninja'), ('master', 'master_ever')):
            if any(group and all(statuses.get((level, subject, slug), {}).get(flag) for slug in group)
                   for group in course_slug_groups(level, subject, slugs)):
                keys.append(subject_badge_key(kind, level, subject))
    return keys


def course_slug_groups(level, subject, slugs):
    """The topic lists whose completion completes the subject: one per course for European School maths (a pupil
    completes their own course, docs/EURSC_MATHS_S4_S5_PLAN.md section 6), else the subject's whole list."""
    topics = (TOPICS.get(level) or {}).get(subject) or {}
    courses = sorted({c for slug in slugs for c in (topics.get(slug) or {}).get('courses', ())})
    if not courses:
        return [slugs]
    return [[slug for slug in slugs if c in (topics.get(slug) or {}).get('courses', ())] for c in courses]


def evaluate_topic_milestones(conn, user_id, award_fn, now=None):
    """Award newly earned topic-status badges. ``award_fn`` is ``_award_milestone``."""
    statuses = topic_status_map(conn, user_id, now=now)
    earned = []
    for key in milestone_keys_for_statuses(statuses):
        if award_fn(conn, user_id, key):
            earned.append(key)
    return earned
