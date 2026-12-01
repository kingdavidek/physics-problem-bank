"""Question of the day: one difficult MCQ a day from each pupil's own course, with a friend mini leaderboard.

A pupil's question comes from their course, a "track" (GCSE Mathematics, GCSE Computer Science, A-Level Physics, or
European School S4/S5 Mathematics for 4 or 6 periods), chosen as ``daily_track_for`` says. Everyone on a track gets
the same question that day; friends on other tracks answer other questions, and the leaderboards compare each friend's
result on their own question (docs/EURSC_MATHS_S4_S5_PLAN.md, section 18). European School science has no track.
"""
import functools
import hashlib
import json
import random
import sqlite3
from datetime import date, datetime, timedelta, timezone

from generators.eursc import maths_course
from generators.shared.lesson_quiz import build_single_mcq, topic_supports_lesson_mcq
from models.social import (
    GUIDE_JSON_MAX,
    RECENT_PRACTISED_EVENTS,
    ensure_user_profile,
    maths_course_state,
    welcome_state,
)
from models.user import utc_now_iso
from topic_registry import TOPICS

QOTD_DIFFICULTY = 'difficult'
DEFAULT_TRACK = 'gcse_maths'
# The one site-wide question of the days before tracks: an answer saved without a track was given to it.
LEGACY_TRACK = 'all'
RECENT_DAYS = 28
# An S5 track also holds S4, but two days in three its question comes from an S5 topic.
OWN_YEAR_SHARE = 2 / 3
RECENT_SCAN = 400
_LEVEL_ORDER = ('gcse', 'alevel')
_LABELS = {('gcse', 'maths'): 'GCSE Mathematics', ('gcse', 'cs'): 'GCSE Computer Science',
           ('alevel', 'physics'): 'A-Level Physics'}


def current_day_key(today=None):
    if today is None:
        today = datetime.now(timezone.utc).date()
    elif isinstance(today, str):
        today = date.fromisoformat(today)
    return today.isoformat()


def qotd_window_day_keys(*, days=7, end_day=None):
    """UTC day_key strings for the last ``days`` days ending on ``end_day`` (inclusive)."""
    if end_day is None:
        end = datetime.now(timezone.utc).date()
    elif isinstance(end_day, str):
        end = date.fromisoformat(end_day)
    else:
        end = end_day
    count = max(1, int(days))
    return [(end - timedelta(days=offset)).isoformat() for offset in range(count - 1, -1, -1)]


def _day_seed(day_key):
    digest = hashlib.sha256(f'qotd-{day_key}'.encode('utf-8')).hexdigest()
    return int(digest[:8], 16)


def list_mcq_topic_paths():
    """The topics a friend challenge can be set on (GCSE and A-level), which were also the site-wide question's."""
    paths = []
    for level, subjects in TOPICS.items():
        for subject, topics in subjects.items():
            for slug, cfg in topics.items():
                if level == 'eursc':
                    continue
                if topic_supports_lesson_mcq(cfg):
                    paths.append((level, subject, slug, cfg))
    paths.sort()
    return paths


@functools.lru_cache(maxsize=None)
def _tracks():
    grouped = {}
    for level, subject, slug, cfg in list_mcq_topic_paths():
        grouped.setdefault((level, subject), []).append((level, subject, slug, cfg))
    order = sorted(grouped, key=lambda pair: (_LEVEL_ORDER.index(pair[0]) if pair[0] in _LEVEL_ORDER else 9,
                                              pair[1] != 'maths', pair[1]))
    out = {}
    for level, subject in order:
        key = f'{level}_{subject}'
        out[key] = {'key': key, 'level': level, 'subject': subject, 'year': None, 'course': None,
                    'label': _LABELS.get((level, subject), f'{level.upper()} {subject.title()}'),
                    'paths': tuple(grouped[(level, subject)])}
    maths = (TOPICS.get('eursc') or {}).get('maths') or {}
    for year in ('s4', 's5'):
        for course in maths_course.COURSES:
            # the year's topics and the earlier year's: an S5 pupil keeps practising S4
            paths = tuple(('eursc', 'maths', slug, cfg) for slug, cfg in sorted(maths.items())
                          if course in (cfg.get('courses') or ()) and cfg['placement'][course] <= year
                          and topic_supports_lesson_mcq(cfg))
            if paths:
                key = f'eursc_maths_{year}_{course}'
                out[key] = {'key': key, 'level': 'eursc', 'subject': 'maths', 'year': year, 'course': course,
                            'label': f'European School {year.upper()} Mathematics ({maths_course.LABELS[course]})',
                            'paths': paths}
    return out


def daily_tracks():
    """``{key: track}`` for every track with a daily question, in the order the Daily page lists them. The track keys
    are the welcome picker's (``app._welcome_tracks``). Read-only: the dicts are shared."""
    return _tracks()


def track_choices():
    """``[(key, label)]`` for the Daily page's switch."""
    return [(key, info['label']) for key, info in daily_tracks().items()]


def _ordered_paths(info, day_key, seed):
    """The topics of a track in the order a day tries them: from a day-seeded start, one year first on a European
    School S5 track (S5 with ``OWN_YEAR_SHARE``, else S4), then the other year if none of the first one builds."""
    paths = info['paths']
    if info['course'] and info['year'] != 's4':
        own = [path for path in paths if path[3]['placement'][info['course']] == info['year']]
        earlier = [path for path in paths if path[3]['placement'][info['course']] != info['year']]
        if own and earlier:
            draw = _day_seed(f'{day_key}|{info["key"]}|year') / 0xFFFFFFFF
            first, then = (own, earlier) if draw < OWN_YEAR_SHARE else (earlier, own)
            start = seed % len(first)
            return first[start:] + first[:start] + then
    start = seed % len(paths)
    return list(paths[start:]) + list(paths[:start])


def track_question(day_key, track):
    """The question of ``day_key`` on ``track`` (``LEGACY_TRACK``: the old site-wide one), freshly generated. What
    pupils see comes from ``daily_question``, which stores it."""
    if track == LEGACY_TRACK:
        paths, course, label, seed = list_mcq_topic_paths(), None, '', _day_seed(day_key)
        if paths:
            start = seed % len(paths)
            paths = paths[start:] + paths[:start]
    else:
        info = daily_tracks().get(track)
        if info is None:
            raise ValueError('unknown_track')
        course, label = info['course'], info['label']
        seed = _day_seed(f'{day_key}|{track}')
        paths = _ordered_paths(info, day_key, seed)
    if not paths:
        raise ValueError('no_mcq_topics')
    rng_state = random.getstate()
    try:
        random.seed(seed)
        for level, subject, topic, cfg in paths:
            if course:
                with maths_course.course(course):
                    problem = build_single_mcq(level, subject, topic, cfg, difficulty=QOTD_DIFFICULTY, rng=random)
            else:
                problem = build_single_mcq(level, subject, topic, cfg, difficulty=QOTD_DIFFICULTY, rng=random)
            if problem and problem.get('options') and problem.get('correct_answer'):
                return {
                    'day_key': day_key,
                    'track': track,
                    'track_label': label,
                    'level': level,
                    'subject': subject,
                    'topic': topic,
                    'topic_name': cfg.get('name', topic.replace('_', ' ').title()),
                    'course': course,
                    'problem': problem,
                    'seed': seed,
                }
        raise ValueError('no_mcq_topics')
    finally:
        random.setstate(rng_state)


def get_daily_question(*, day_key=None):
    """The old site-wide question of ``day_key`` (GCSE and A-level topics), freshly generated."""
    return track_question(day_key or current_day_key(), LEGACY_TRACK)


def daily_question(conn, *, day_key=None, track=DEFAULT_TRACK):
    """The question of ``day_key`` on ``track`` as every pupil on it sees it: generated once, stored in
    ``qotd_track_questions`` and read back from then on.

    Generating it again on each request is not safe: a few generators, and the European School maths pools (built
    lazily), give a different question for the same day depending on what the process built before and on its hash
    seed, so two requests or two workers could show different questions and mark a pupil against the other one's key
    (docs/EURSC_MATHS_S4_S5_PLAN.md, section 17)."""
    day_key = day_key or current_day_key()
    query = 'SELECT payload FROM qotd_track_questions WHERE day_key = ? AND track = ?'
    row = conn.execute(query, (day_key, track)).fetchone()
    if row is None:
        daily = track_question(day_key, track)
        conn.execute(
            'INSERT OR IGNORE INTO qotd_track_questions (day_key, track, payload, created_at) VALUES (?, ?, ?, ?)',
            (day_key, track, json.dumps(daily, sort_keys=True), utc_now_iso()),
        )
        conn.commit()
        row = conn.execute(query, (day_key, track)).fetchone()
    return json.loads(row[0])


def _guide(conn, user_id):
    row = conn.execute('SELECT guide_json FROM user_profile_settings WHERE user_id = ?', (user_id,)).fetchone()
    try:
        data = json.loads((row['guide_json'] if row else '') or '{}')
    except (TypeError, ValueError):
        data = {}
    return data if isinstance(data, dict) else {}


def _maths_track(year, course):
    key = f'eursc_maths_{year}_{course}'
    return key if key in daily_tracks() else None


def _recent_track(conn, user_id, course):
    """The track of the subject the pupil practised most in the last ``RECENT_DAYS`` days, or None. For European
    School maths: the pupil's course, in the latest year (S4 or S5) of the topics they practised."""
    since = (datetime.now(timezone.utc) - timedelta(days=RECENT_DAYS)).replace(microsecond=0).isoformat()
    marks = ','.join('?' * len(RECENT_PRACTISED_EVENTS))
    rows = conn.execute(
        f'''SELECT payload_json FROM user_activity_events
            WHERE user_id = ? AND created_at >= ? AND event_type IN ({marks})
            ORDER BY created_at DESC, id DESC LIMIT ?''',
        (user_id, since, *RECENT_PRACTISED_EVENTS, RECENT_SCAN),
    ).fetchall()
    maths = (TOPICS.get('eursc') or {}).get('maths') or {}
    counts, years = {}, set()
    for row in rows:
        try:
            payload = json.loads(row['payload_json'] or '{}')
        except (TypeError, ValueError):
            continue
        if not isinstance(payload, dict):
            continue
        level, subject = payload.get('level'), payload.get('subject')
        if (level, subject) == ('eursc', 'maths'):
            cfg = maths.get(payload.get('topic') or '')
            if cfg and course in (cfg.get('courses') or ()):
                years.add(cfg['placement'][course])
            key = 'eursc_maths'
        else:
            key = f'{level}_{subject}'
            if key not in daily_tracks():
                continue  # European School science, and subjects without a daily question
        counts[key] = counts.get(key, 0) + 1
    if not counts:
        return None
    best = max(counts, key=lambda key: (counts[key], key == DEFAULT_TRACK))
    if best == 'eursc_maths':
        return _maths_track(max(years) if years else 's4', course)
    return best


def daily_track_for(conn, user_id):
    """The track of a pupil's daily question: the one they chose on the Daily page; else their welcome track (a
    European School maths track follows the course they take now); else the subject they practised most in the last
    ``RECENT_DAYS`` days; else ``DEFAULT_TRACK``. A European School science pupil falls through to the later rules."""
    if not user_id:
        return DEFAULT_TRACK
    data = _guide(conn, user_id)
    chosen = data.get('daily_track')
    if isinstance(chosen, str) and chosen in daily_tracks():
        return chosen
    course = maths_course_state(data) or maths_course.DEFAULT_COURSE
    welcome = welcome_state(data).get('level')
    if welcome in daily_tracks():
        info = daily_tracks()[welcome]
        if info['course']:
            return _maths_track(info['year'], course) or welcome
        return welcome
    return _recent_track(conn, user_id, course) or DEFAULT_TRACK


def set_daily_track(conn, user_id, track):
    """Targeted update of the ``daily_track`` key in guide_json: the pupil's choice on the Daily page."""
    if track not in daily_tracks():
        raise ValueError('unknown_track')
    ensure_user_profile(conn, user_id)
    data = _guide(conn, user_id)
    data['daily_track'] = track
    dumped = json.dumps(data, separators=(',', ':'))
    if len(dumped) > GUIDE_JSON_MAX:
        raise ValueError('guide_json too large')
    conn.execute('UPDATE user_profile_settings SET guide_json = ? WHERE user_id = ?', (dumped, user_id))
    conn.commit()


def viewer_daily(conn, user_id, *, day_key=None):
    """(the question ``user_id`` sees on ``day_key``, their answer or None). Once answered, the question stays the one
    they answered, whatever their track is now; an answer saved before tracks was given to the old site-wide one."""
    day_key = day_key or current_day_key()
    attempt = get_user_attempt(conn, user_id, day_key) if user_id else None
    if attempt:
        return daily_question(conn, day_key=day_key, track=attempt.get('track') or LEGACY_TRACK), attempt
    return daily_question(conn, day_key=day_key, track=daily_track_for(conn, user_id)), None


def get_user_attempt(conn, user_id, day_key):
    row = conn.execute(
        '''
        SELECT user_id, day_key, correct, answer, answered_at, track
        FROM qotd_attempts
        WHERE user_id = ? AND day_key = ?
        ''',
        (user_id, day_key),
    ).fetchone()
    return dict(row) if row else None


def viewer_week_dots(conn, user_id, *, end_day=None):
    """The viewer's own Daily answers for the last 7 UTC days, oldest first (E10 phase 7: the Daily week strip).

    Each dot is {date, label, state, is_today}; state is 'studied' (answered) or 'missed' (not yet), the names the
    streak strip's styles already use. Answered means any answer, right or wrong."""
    keys = qotd_window_day_keys(days=7, end_day=end_day)
    marks = ','.join('?' * len(keys))
    rows = conn.execute(
        f'SELECT day_key FROM qotd_attempts WHERE user_id = ? AND day_key IN ({marks})',
        (user_id, *keys),
    ).fetchall()
    answered = {row['day_key'] for row in rows}
    dots = []
    for i, key in enumerate(keys):
        dots.append({
            'date': key,
            'label': date.fromisoformat(key).strftime('%a')[0],
            'state': 'studied' if key in answered else 'missed',
            'is_today': i == len(keys) - 1,
        })
    return dots


def record_qotd_answer(conn, user_id, day_key, answer, correct, track=None):
    """Save a pupil's answer to the question of ``day_key`` on ``track`` (None: the old site-wide question)."""
    existing = get_user_attempt(conn, user_id, day_key)
    if existing:
        raise ValueError('already_answered')
    conn.execute(
        '''
        INSERT INTO qotd_attempts (user_id, day_key, correct, answer, answered_at, track)
        VALUES (?, ?, ?, ?, ?, ?)
        ''',
        (user_id, day_key, 1 if correct else 0, (answer or '').strip().upper()[:1], utc_now_iso(), track),
    )
    conn.commit()


def _qotd_participants(conn, viewer_id):
    viewer = conn.execute(
        'SELECT id, handle FROM users WHERE id = ?',
        (viewer_id,),
    ).fetchone()
    following = conn.execute(
        '''
        SELECT u.id, u.handle
        FROM follows f
        JOIN users u ON u.id = f.following_id
        WHERE f.follower_id = ?
        ''',
        (viewer_id,),
    ).fetchall()
    participants = {viewer['id']: viewer['handle']} if viewer else {}
    for row in following:
        participants[row['id']] = row['handle']
    return participants


def _qotd_visible_participant_ids(conn, viewer_id, participants):
    ids = list(participants.keys())
    if not ids:
        return []
    opted_in = {uid: True for uid in ids}
    placeholders = ','.join('?' * len(ids))
    try:
        rows = conn.execute(
            f'''
            SELECT user_id, show_accuracy_leaderboard
            FROM user_profile_settings
            WHERE user_id IN ({placeholders})
            ''',
            ids,
        ).fetchall()
        for row in rows:
            opted_in[row['user_id']] = bool(row['show_accuracy_leaderboard'])
    except sqlite3.OperationalError:
        pass
    return [uid for uid in ids if uid == viewer_id or opted_in.get(uid, True)]


def friend_qotd_leaderboard(conn, viewer_id, day_key=None):
    day_key = day_key or current_day_key()
    participants = _qotd_participants(conn, viewer_id)
    if not participants:
        return []

    placeholders = ','.join('?' * len(participants))
    rows = conn.execute(
        f'''
        SELECT u.id AS user_id, u.handle, a.correct, a.answered_at
        FROM qotd_attempts a
        JOIN users u ON u.id = a.user_id
        WHERE a.day_key = ? AND a.user_id IN ({placeholders})
        ORDER BY a.correct DESC, a.answered_at ASC, u.handle COLLATE NOCASE ASC
        ''',
        (day_key, *participants.keys()),
    ).fetchall()

    ranked = []
    for index, row in enumerate(rows, start=1):
        ranked.append({
            'rank': index,
            'user_id': row['user_id'],
            'handle': row['handle'],
            'correct': bool(row['correct']),
            'answered_at': row['answered_at'],
            'is_viewer': row['user_id'] == viewer_id,
        })
    return ranked


def friend_qotd_week_leaderboard(conn, viewer_id, *, days=7, end_day=None):
    """Viewer + follows ranked by correct QOTD answers over the last ``days`` UTC days."""
    day_keys = qotd_window_day_keys(days=days, end_day=end_day)
    participants = _qotd_participants(conn, viewer_id)
    if not participants:
        return []

    visible_ids = _qotd_visible_participant_ids(conn, viewer_id, participants)
    if not visible_ids:
        return []

    day_placeholders = ','.join('?' * len(day_keys))
    user_placeholders = ','.join('?' * len(visible_ids))
    rows = conn.execute(
        f'''
        SELECT user_id, day_key, correct, answered_at
        FROM qotd_attempts
        WHERE day_key IN ({day_placeholders}) AND user_id IN ({user_placeholders})
        ''',
        (*day_keys, *visible_ids),
    ).fetchall()

    stats = {
        user_id: {
            'correct_days': 0,
            'answered_days': 0,
            'earliest_answered_at': None,
        }
        for user_id in visible_ids
    }
    for row in rows:
        user_id = row['user_id']
        if user_id not in stats:
            continue
        stats[user_id]['answered_days'] += 1
        if row['correct']:
            stats[user_id]['correct_days'] += 1
        answered_at = row['answered_at']
        if answered_at:
            prev = stats[user_id]['earliest_answered_at']
            if prev is None or answered_at < prev:
                stats[user_id]['earliest_answered_at'] = answered_at

    ranked = []
    days_in_window = len(day_keys)
    for user_id in visible_ids:
        item = stats[user_id]
        ranked.append({
            'user_id': user_id,
            'handle': participants[user_id],
            'correct_days': item['correct_days'],
            'answered_days': item['answered_days'],
            'days_in_window': days_in_window,
            'is_viewer': user_id == viewer_id,
            '_earliest': item['earliest_answered_at'] or '9999',
        })

    ranked.sort(key=lambda item: (
        -item['correct_days'],
        -item['answered_days'],
        item['_earliest'],
        item['handle'].lower(),
    ))
    for index, item in enumerate(ranked, start=1):
        item['rank'] = index
        del item['_earliest']
    return ranked
