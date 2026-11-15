"""European School maths S4 and S5 (Phases 1 to 4 of docs/EURSC_MATHS_S4_S5_PLAN.md): reuse, the European School's
own kinds, wording, courses and the app.

Run: python scripts/test_eursc_maths_smoke.py [--runs N]

1. Registry: every built topic has its courses, a year per course in a built year, its syllabus lines, and a pool of
   at least MIN_SLOTS slots that the map gives that course: GCSE slots of its lines, and European School kinds that
   a line of that course and topic names (no course leaks).
2. Reuse: every reused practice slot of both courses, on every run, is exactly its GCSE twin (same seed) relabelled
   and reworded, and the GCSE engine re-solves it exactly as it re-solves the twin.
2b. The European School's own kinds (Phase 2): every practice slot and multiple-choice generator is re-solved by
   ``solvers_eursc_maths`` on every run (concept items, at most one per band, are exempt), and every note on a
   distractor is re-derived by its slip; at least NOTE_FLOOR of their distractors carry a verified note.
2c. Floors (Phases 2 to 4): every S4 and S5 band of both courses has at least PRACTICE_FLOOR practice slots of its own
   and MCQ_FLOOR multiple-choice kinds (a reviewed lower floor in MCQ_REVIEWED); every topic the map places in a built
   year is registered for that course; every new kind of an S4 or S5 line is written.
3. Multiple choice: every bank item and generator a band serves is re-solved after rewording as before it; every
   positional slot builds a well-formed question.
4. Wording (decision M2): no generated question, solution, hint, option or note shows GCSE wording
   (conventions.SCAN): pounds, pence, standard form, y = mx + c, miles, BIDMAS, GCSE, Year 10 or 11.
5. Hints: a wrong typed answer gets the same diagnosis as on the GCSE twin, reworded.
6. Courses: 6P until a course is chosen (decision M3); the app's question, topics page, tracks, set work, Quick Test
   and lesson quiz all follow the course; the question of the day leaves European School maths out (decision M6).
7. The checker takes euros and cents in a European School money question and refuses pounds and pence.
"""
import argparse
import os
import re
import sys
import tempfile
import uuid
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))
os.chdir(ROOT)
os.environ['PB_TESTING'] = '1'
os.environ.setdefault('CORS_ORIGINS', 'https://app.example.com')
os.environ.setdefault('PB_DB_PATH', str(Path(tempfile.mkdtemp(prefix='pb_eursc_maths_')) / 'smoke.db'))

from generators.eursc import maths as EM  # noqa: E402
from generators.eursc import maths_course as MC  # noqa: E402
from generators.eursc import maths_kinds as MK  # noqa: E402
from generators.eursc import maths_syllabus as SY  # noqa: E402
from generators.eursc.maths_pools import POOLS  # noqa: E402
from generators.shared import conventions  # noqa: E402
from generators.shared.answer_checkers import check_answer, problem_answer_form  # noqa: E402
from generators.shared.answer_units import problem_question_text  # noqa: E402
from generators.shared.misconceptions import diagnose  # noqa: E402
import importlib  # noqa: E402
import pkgutil  # noqa: E402

import gcse_verify  # noqa: E402
from gcse_verify import eursc_harness as EH  # noqa: E402

for _mod in pkgutil.iter_modules(gcse_verify.__path__):     # register every solver, as the GCSE verification does
    if _mod.name.startswith('solvers_'):
        importlib.import_module(f'gcse_verify.{_mod.name}')
from gcse_verify import mcq  # noqa: E402
from gcse_verify import mcq_notes as SLIPS  # noqa: E402
from gcse_verify import solvers_bank  # noqa: E402
from gcse_verify.engine import verify_problem  # noqa: E402
from gcse_verify.latex import plain  # noqa: E402

ISSUES = []
TALLY = Counter()

PRACTICE_FLOOR = 4          # practice slots of its own in every band (Phases 2 and 3)
MCQ_FLOOR = 4               # multiple-choice kinds in every band: generators and computed bank items, concept items once
# Reviewed lower floors (section 13 of the plan): 6P S4 line A10 (indices and scientific notation) is served by reuse
# only, and the GCSE foundational number band has two multiple-choice entries on it.
MCQ_REVIEWED = {('6p', 'powers_scientific_notation', 'foundational'): 2}
NOTE_FLOOR = 0.60           # share of the European School generators' distractors with a verified note


def issue(check, where, detail):
    ISSUES.append((check, where, detail))


def wording(where, value):
    for path, hit in conventions.scan(value):
        issue('wording', where, f'{path}: {hit!r}')


def check_registry():
    topics = EH.topics()
    if not topics:
        issue('registry', 'eursc/maths', 'no topics registered')
    for slug, cfg in topics.items():
        for key in ('name', 'order', 'courses', 'placement', 'unit_code', 'unit_name', 'syllabus_ref', 'func',
                    'variants_func'):
            if key not in cfg:
                issue('registry', slug, f'missing {key}')
        for course in cfg['courses']:
            if cfg['placement'].get(course) not in EM.BUILT_YEARS:
                issue('registry', slug, f'{course} placed in {cfg["placement"].get(course)}, not a built year')
            if not cfg['syllabus_ref'].get(course):
                issue('registry', slug, f'no {course} syllabus lines')
            allowed = {k for t in EH.TIERS for k in POOLS[course].get(slug, {}).get('practice', {}).get(t, ())}
            allowed |= {f'eursc/{k.name}' for k in MK.all_kinds()
                        if k.topic == slug and k.mode == 'practice' and MK.serves(k, course)}
            names = set()
            for tier in EH.TIERS:
                for s in EM.practice_pool(course, slug, tier):
                    names.add(s.key)
                    if s.key not in allowed:
                        issue('course_leak', f'{course}/{slug}/{tier}', f'{s.key} is not in the {course} pool')
            if len(names) < EM.MIN_SLOTS:
                issue('registry', f'{course}/{slug}', f'{len(names)} slots (at least {EM.MIN_SLOTS})')
        for course in MC.COURSES:
            if course not in cfg['courses'] and SY.TOPIC_PLACEMENT[slug].get(course) in EM.BUILT_YEARS:
                n = len({s.key for t in EH.TIERS for s in EM._own_practice(course, slug, t)})
                if n >= EM.MIN_SLOTS:
                    issue('registry', f'{course}/{slug}', 'has enough slots but is not registered for the course')
    from topic_registry import validate_topic_registry
    try:
        validate_topic_registry()
    except Exception as exc:  # noqa: BLE001
        issue('registry', 'validate_topic_registry', str(exc)[:300])


_SVG_UID = re.compile(r'\bsk-([a-z]+)-\d+\b')     # models/svg_kit numbers its ids from a process-wide counter


def _same(a, b):
    """Equal problems, with the SVG ids that svg_kit numbers per drawing set aside."""
    if isinstance(a, str) and isinstance(b, str):
        return _SVG_UID.sub(r'sk-\1-N', a) == _SVG_UID.sub(r'sk-\1-N', b)
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    return a == b


def _typed_wrong(p):
    raw = p.get('correct_answer_raw')
    if raw is None or p.get('options') or (p.get('answer_type') or 'number') != 'number':
        return None
    try:
        return str(float(raw) + 1).rstrip('0').rstrip('.')
    except (TypeError, ValueError):
        return None


def _diagnosis(p, level, topic, answer):
    raw = str(p['correct_answer_raw'])
    form = problem_answer_form(p)
    q = problem_question_text(p)

    def accepts(text):
        return bool(check_answer('number', raw, text, form=form, question=q).get('correct'))
    result = check_answer('number', raw, answer, form=form, question=q)
    d = diagnose(p, answer, result, answer_type='number', correct_raw=raw, accepts=accepts, level=level,
                 subject='maths', topic=topic, form=form)
    return None if d is None else (d.rule_id, d.kind, d.message)


def _rules(slot):
    return SY.SLOT_RULES.get(EH.source(slot).key, ())


def _check_native_practice(slot, runs):
    native = EH.source(slot)
    TALLY['native_practice_slots'] += 1
    for r in range(runs):
        where = f'{slot.label}#{r}'
        try:
            p, recs = EH.generate(slot, r)
        except Exception as exc:  # noqa: BLE001
            issue('generate', where, repr(exc)[:300])
            continue
        TALLY['native_practice_problems'] += 1
        if p.get('level') != 'eursc' or p.get('topic') != slot.slug or p.get('course') != slot.course:
            issue('labels', where, f'labelled {p.get("level")}/{p.get("topic")}/{p.get("course")}')
        if p.get('source_slot') != native.key:
            issue('labels', where, f'source_slot {p.get("source_slot")!r}, expected {native.key!r}')
        wording(where, p)
        if not p.get('options') and (p.get('correct_answer_raw') is None or not p.get('answer_type')):
            issue('native', where, 'neither a typed answer nor options')
        if native.concept:
            TALLY['native_practice_concept'] += 1
            letters = [str(o).strip()[:1] for o in p.get('options') or []]
            if len(letters) < 2 or p.get('correct_answer') not in letters:
                issue('native', where, f'concept item with options {letters} and key {p.get("correct_answer")!r}')
            continue
        out = verify_problem(p, recs)
        TALLY[f'native_practice_{out.status}'] += 1
        if out.status != 'verified':
            issue('native_resolve', where, f'{out.status}: {out.findings[:2]}')


def check_practice(runs):
    for slot in EH.enumerate_slots():
        if slot.mode != 'standard':
            continue
        if EH.is_native(slot):
            _check_native_practice(slot, runs)
            continue
        TALLY['practice_slots'] += 1
        for r in range(runs):
            where = f'{slot.label}#{r}'
            try:
                p, recs = EH.generate(slot, r)
                g, grecs, expected = EH.twin(slot, r)
            except Exception as exc:  # noqa: BLE001
                issue('generate', where, repr(exc)[:300])
                continue
            TALLY['practice_problems'] += 1
            if not _same(p, expected):
                diff = sorted(k for k in set(p) | set(expected) if not _same(p.get(k), expected.get(k)))
                issue('twin', where, f'differs from its reworded GCSE twin in {diff}')
            if p.get('level') != 'eursc' or p.get('topic') != slot.slug or p.get('course') != slot.course:
                issue('labels', where, f'labelled {p.get("level")}/{p.get("topic")}/{p.get("course")}')
            wording(where, p)
            if recs != grecs:
                issue('twin', where, 'records differ from the GCSE twin')
            # the records name the question's own words (a group "Year 10 pupils"): they are read in its wording
            mine, theirs = verify_problem(p, conventions.eursc_value(recs, _rules(slot))), verify_problem(g, grecs)
            TALLY[f'practice_{mine.status}'] += 1
            if mine.status != theirs.status:
                issue('resolve', where, f'{mine.status} but the GCSE twin is {theirs.status}: {mine.findings[:2]}')
            wrong = _typed_wrong(p)
            if wrong is not None and r == 0:
                s = EH.source(slot)
                d_e, d_g = _diagnosis(p, 'eursc', s.gslug, wrong), _diagnosis(g, 'gcse', s.gslug, wrong)
                if (d_e is None) != (d_g is None) or (d_e and d_e[:2] != d_g[:2]):
                    issue('hints', where, f'diagnosis {d_e} but the GCSE twin gets {d_g}')
                elif d_e:
                    TALLY['hints_compared'] += 1
                    wording(where + ' hint', conventions.eursc_value(d_e[2]))


def check_mcq(runs):
    seen = set()
    for (course, slug, tier), rows in EH.mcq_entries().items():
        for kind, gslug, loc, entry in rows:
            where = f'eursc/{course}/{slug}/{tier}: {kind} {gslug} {str(loc)[:50]!r}'
            if entry is None:
                issue('mcq_entry', where, 'the pool names an entry the GCSE band no longer has')
                continue
            key = (kind, gslug, tier, loc)
            if key in seen:
                continue
            seen.add(key)
            TALLY['mcq_entries'] += 1
            if callable(entry):
                for r in range(runs):
                    seed = 7919 * (r + 1) + len(seen)
                    p, recs = EH.harness.generate_callable(gslug, entry, seed)
                    reworded = conventions.eursc_value(p)
                    wording(where, {k: reworded.get(k) for k in ('question', 'solution', 'hint', 'options')})
                    a, b = verify_problem(reworded, conventions.eursc_value(recs)), verify_problem(p, recs)
                    TALLY[f'mcq_{a.status}'] += 1
                    if a.status != b.status:
                        issue('mcq_resolve', where, f'{a.status} after rewording, {b.status} before: {a.findings[:2]}')
            else:
                reworded = conventions.eursc_value(entry)
                wording(where, {k: reworded.get(k) for k in ('q', 'opts', 'sol', 'hint')})
                digest = mcq.item_digest(entry)
                for m in mcq.item_structure_errors(reworded):
                    issue('mcq_structure', where, m)
                if digest in solvers_bank.SPECS:
                    a = mcq.verify_static(reworded, digest=digest).status
                    TALLY[f'mcq_bank_{a}'] += 1
                    if a != mcq.verify_static(entry).status:
                        issue('mcq_resolve', where, f'bank item {a} after rewording')
                else:
                    TALLY['mcq_bank_pinned'] += 1
    _check_native_mcq(runs)
    for slot in EH.enumerate_slots():
        if slot.mode != 'mcq':
            continue
        TALLY['mcq_slots'] += 1
        for r in range(runs):
            where = f'{slot.label}#{r}'
            try:
                p, _recs = EH.generate(slot, r)
            except Exception as exc:  # noqa: BLE001
                issue('generate', where, repr(exc)[:300])
                continue
            letters = [str(o).strip()[:1] for o in p.get('options') or []]
            if len(letters) < 3 or p.get('correct_answer') not in letters:
                issue('mcq_structure', where, f'options {letters} with key {p.get("correct_answer")!r}')
            if p.get('level') != 'eursc' or p.get('topic') != slot.slug or p.get('course') != slot.course:
                issue('labels', where, f'labelled {p.get("level")}/{p.get("topic")}/{p.get("course")}')
            wording(where, p)


def _check_native_mcq(runs):
    seen_entries, seen_items = set(), set()
    for (course, slug, tier), (procs, items) in EH.native_mcq_entries().items():
        concept = [i for i in items if i.get('concept')]
        for item in items:
            where = f'eursc/{course}/{slug}/{tier}: concept item {item.get("q", "")[:50]!r}'
            if (course, slug, tier, item.get('q')) in seen_items:
                continue
            seen_items.add((course, slug, tier, item.get('q')))
            TALLY['native_mcq_concept_items'] += 1
            for m in mcq.item_structure_errors(item):
                issue('mcq_structure', where, m)
            wording(where, {k: item.get(k) for k in ('q', 'opts', 'sol', 'hint')})
        del concept
        for entry in procs:
            key = (course, slug, tier, entry.__name__)
            if key in seen_entries:
                continue
            seen_entries.add(key)
            TALLY['native_mcq_entries'] += 1
            for r in range(runs + 2):
                where = f'eursc/{course}/{slug}/{tier}/mcq/{entry.__name__}#{r}'
                try:
                    p, recs, notes = EH.generate_native_mcq(course, slug, tier, entry, 4111 * (r + 1) + len(seen_entries))
                except Exception as exc:  # noqa: BLE001
                    issue('generate', where, repr(exc)[:300])
                    continue
                wording(where, p)
                out = verify_problem(p, recs)
                TALLY[f'native_mcq_{out.status}'] += 1
                if out.status != 'verified':
                    issue('native_resolve', where, f'{out.status}: {out.findings[:2]}')
                texts = {str(o)[0]: str(o)[3:] for o in p.get('options') or []}
                key_text = texts.get(p.get('correct_answer'))
                TALLY['native_distractors'] += max(len(texts) - 1, 0)
                for text, note_id in notes.items():
                    if text not in texts.values() or text == key_text:
                        issue('native_note', where, f'{note_id} on a missing option or on the key ({text!r})')
                        continue
                    ok, why = SLIPS.verify_option(note_id, recs[-1]['family'], recs[-1]['inputs'], text, key_text)
                    TALLY['native_notes_verified' if ok else 'native_notes_unverified'] += 1
                    if not ok:
                        issue('native_note', where, f'{note_id} on {text!r}: {why}')
    total = TALLY['native_distractors']
    share = TALLY['native_notes_verified'] / max(total, 1)
    if share < NOTE_FLOOR:
        issue('native_note', 'coverage', f'{TALLY["native_notes_verified"]} of {total} distractors verified ({share:.0%}), '
                                         f'floor {NOTE_FLOOR:.0%}')


def _mcq_kinds(course, slug, tier):
    bank, procs = EM._mcq_band(course, slug, tier)
    return len(procs) + len([b for b in bank if not b.get('concept')]) + (1 if any(b.get('concept') for b in bank) else 0)


def check_floors():
    """Phases 2 to 4: every placed topic registered, every band at its floor, at most one concept slot in a band,
    every new kind of an S4 or S5 line written."""
    topics = EH.topics()
    for slug, place in SY.TOPIC_PLACEMENT.items():
        for course, year in place.items():
            if year in EM.BUILT_YEARS and course not in topics.get(slug, {}).get('courses', ()):
                issue('registry', f'{course}/{slug}', f'placed in {year} but not registered for {course}')
    for slug, cfg in topics.items():
        for course in cfg['courses']:
            year = cfg['placement'][course]
            if year not in EM.BUILT_YEARS:
                continue
            for tier in EH.TIERS:
                where = f'{course}/{slug}/{tier}'
                own = EM._own_practice(course, slug, tier)
                TALLY[f'bands_{year}'] += 1
                if len(own) < PRACTICE_FLOOR:
                    issue('floor', where, f'{len(own)} practice slots of its own, floor {PRACTICE_FLOOR}')
                concept = [s.__name__ for s in own if getattr(s, 'concept', False)]
                if len(concept) > 1:
                    issue('floor', where, f'{len(concept)} concept slots ({concept}); a band holds at most one')
                floor = MCQ_REVIEWED.get((course, slug, tier), MCQ_FLOOR)
                n = _mcq_kinds(course, slug, tier)
                if n < floor:
                    issue('floor', where, f'{n} multiple-choice kinds, floor {floor}')
                elif (course, slug, tier) in MCQ_REVIEWED and n >= MCQ_FLOOR:
                    issue('floor', where, f'{n} multiple-choice kinds: the reviewed lower floor is no longer needed')
    written = {(k.n, k.topic) for k in MK.all_kinds()}
    for ln in SY.LINES:
        if ln['year'] not in EM.BUILT_YEARS:
            continue
        for n in ln['new']:
            TALLY['line_kinds'] += 1
            if (n, ln['topic']) not in written:
                issue('kinds', ln['id'], f'{n} ({SY.NEW_KINDS[n][0][:50]}) is named here but not written for {ln["topic"]}')
    for k in MK.all_kinds():
        if not MK.line_courses(k.n, k.topic):
            issue('kinds', k.name, f'{k.n} is registered for {k.topic}, but no line of that topic names it')


def check_course_default():
    MC.set_resolver(None)
    try:
        if MC.current_course() != '6p' or MC.chosen_course() is not None:
            issue('course', 'default', f'with no choice the course is {MC.current_course()} (6p expected)')
        with MC.course('4p'):
            if MC.current_course() != '4p':
                issue('course', 'context', 'course("4p") is not seen')
        topic = next(s for s, cfg in EH.topics().items() if cfg['courses'] == ('6p',))
        with MC.course('4p'):
            if EM.course_for(topic) != '6p':
                issue('course', topic, 'a 6P-only topic asked for under 4P does not fall back to 6P')
    finally:
        import app  # noqa: F401  (re-registers the request resolver)
        MC.set_resolver(app._request_maths_course)


def _csrf(html):
    m = re.search(r'name="csrf_token" value="([^"]+)"', html)
    return m.group(1) if m else ''


def check_app():
    import app as A
    from models.qotd import list_mcq_topic_paths
    from models.social import get_maths_course, merge_guide_json, set_maths_course
    from models.user import User

    six_only = sorted(s for s, cfg in EH.topics().items() if cfg['courses'] == ('6p',))
    shared = next(s for s, cfg in EH.topics().items() if cfg['courses'] == ('4p', '6p'))
    client = A.app.test_client()
    html = client.get('/topics').get_data(as_text=True)
    if 'European School Mathematics (6 periods)' not in html or 'Which maths course do you take?' not in html:
        issue('app', '/topics', 'no 6P group with the course question before a choice')
    token = _csrf(html)
    r = client.post('/eursc/maths/course', data={'csrf_token': token, 'course': '4p', 'next': '/topics'})
    if r.status_code != 302:
        issue('app', '/eursc/maths/course', f'status {r.status_code}')
    html = client.get('/topics').get_data(as_text=True)
    group = html[html.find('id="topics-eursc-maths"'):]
    group = group[:group.find('</section>')]
    if '(4 periods)' not in group or 'Which maths course' in group:
        issue('app', '/topics', 'the 4P choice is not shown as the course switch')
    for slug in six_only:
        if f'/topic/eursc/maths/{slug}"' in group:
            issue('app', '/topics', f'the 6P-only topic {slug} shows under 4P')
    if client.get(f'/topic/eursc/maths/{shared}').status_code != 200:
        issue('app', f'/topic/eursc/maths/{shared}', 'topic page missing')
    if client.get(f'/lesson-quiz/eursc/maths/{shared}').status_code != 200:
        issue('app', f'/lesson-quiz/eursc/maths/{shared}', 'lesson quiz missing')
    page = client.get('/').get_data(as_text=True)
    r = client.post('/', data={'csrf_token': _csrf(page), 'level': 'eursc', 'subject': 'maths', 'topic': shared,
                               'mode': 'standard', 'difficulty': 'foundational'})
    with client.session_transaction() as sess:
        stored = (sess.get('last_problem_payload') or {}).get('problem') or {}
    if r.status_code != 200 or stored.get('course') != '4p' or stored.get('level') != 'eursc':
        issue('app', 'practice', f'status {r.status_code}, stored course {stored.get("course")!r}')
    wording('practice page problem', stored)
    body = client.post('/api/v1/problems/check', json={'user_answer': '0.123456'},
                       headers={'Accept': 'application/json'}).get_json() or {}
    if body.get('ok') is not True:
        issue('app', 'check', f'answer check failed: {body}')
    r = client.post('/quicktest/start', data={'csrf_token': _csrf(client.get('/').get_data(as_text=True)),
                                              'level': 'eursc', 'subject': 'maths', 'topic': shared,
                                              'mode': 'standard', 'difficulty': 'foundational'})
    if r.status_code != 302 or '/quicktest' not in r.headers.get('Location', ''):
        issue('app', 'quicktest', f'start status {r.status_code} {r.headers.get("Location")}')
    else:
        if client.get('/quicktest').status_code != 200:
            issue('app', 'quicktest', 'no question page')
    # tracks: one per (year, course); a track's topics follow its course
    keys = {t['key']: t for t in A._welcome_tracks()}
    for key in ('eursc_maths_s4_4p', 'eursc_maths_s4_6p', 'eursc_maths_s5_4p', 'eursc_maths_s5_6p', 'eursc_s1'):
        if key not in keys:
            issue('app', 'welcome', f'no track {key}')
    for year in EM.BUILT_YEARS:
        key = f'eursc_maths_{year}_4p'
        if key in keys and set(six_only) & A._welcome_topic_slugs(keys[key]):
            issue('app', 'welcome', f'the {year.upper()} 4P track offers a 6P-only topic')
    # set work: the teacher's course decides; a 6P-only topic is refused for 4P
    used = []
    real = EM.course_for

    def spy(slug):
        used.append(real(slug))
        return used[-1]
    EM.course_for = spy
    try:
        with A.app.test_request_context('/'):
            for course in ('4p', '6p'):
                used.clear()
                problems, _mode = A._freeze_class_work_problems('eursc', 'maths', shared, 'standard', 'foundational', 5,
                                                                course=course)
                if len(problems) != 5 or set(used) != {course}:
                    issue('app', 'set work', f'{course}: {len(problems)} problems, generated for {set(used)}')
                wording('set work', problems)
            for slug in six_only:
                try:
                    A._freeze_class_work_problems('eursc', 'maths', slug, 'standard', 'foundational', 5, course='4p')
                    issue('app', 'set work', f'{slug} was set for 4P')
                except ValueError:
                    pass
    finally:
        EM.course_for = real
    catalogue = [(i['topic'], i.get('course')) for i in A._live_catalogue_topics() if i['level'] == 'eursc' and i['subject'] == 'maths']
    for slug in six_only:
        if (slug, '4p') in catalogue or (slug, '6p') not in catalogue:
            issue('app', 'set work catalogue', f'{slug}: {[c for s, c in catalogue if s == slug]}')
    if ('eursc', 'maths') not in A.GENERATOR_LAUNCH_PATHS:
        issue('app', 'launch', 'eursc/maths is not a launch path')
    if any(level == 'eursc' for level, _subject, _slug, _cfg in list_mcq_topic_paths()):
        issue('app', 'qotd', 'the question of the day includes a European School topic (decision M6)')
    # a pupil's choice is kept in guide_json and survives a Guide merge
    with A.get_db() as conn:
        handle = 'em' + uuid.uuid4().hex[:8]
        uid = User.create(conn, f'{handle}@example.com', handle, 'password123').id
        set_maths_course(conn, uid, '4p')
        row = conn.execute('SELECT guide_json FROM user_profile_settings WHERE user_id = ?', (uid,)).fetchone()
        merged = merge_guide_json(row['guide_json'], {'origin': True})
        conn.execute('UPDATE user_profile_settings SET guide_json = ? WHERE user_id = ?', (merged, uid))
        conn.commit()
        if get_maths_course(conn, uid) != '4p':
            issue('app', 'settings', 'the course is lost after a Guide merge')


def check_checker():
    """European School money answers (section 5): euros and cents accepted, pounds and pence refused."""
    from generators.shared.answer_units import strip_units
    cents_q = 'Customer 1 pays 356 cents and customer 2 pays 583 cents. Find the price of one apple, in cents.'
    euro_q = '7 notebooks cost €23.80. How much do 19 notebooks cost?'
    cases = ((cents_q, '29 cents', True), (cents_q, '29', True), (cents_q, '29p', False),
             (euro_q, '€64.60', True), (euro_q, '64.60 euros', True), (euro_q, '£64.60', False))
    for q, typed, ok in cases:
        clean, refusal = strip_units('number', typed, question=q)
        if (refusal is None) != ok:
            issue('checker', typed, f'{"refused" if refusal else "accepted"} for {q[-40:]!r}: {refusal}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--runs', type=int, default=3)
    args = ap.parse_args()
    check_registry()
    check_checker()
    check_course_default()
    check_floors()
    check_practice(args.runs)
    check_mcq(max(2, args.runs - 1))
    check_app()
    print(', '.join(f'{k} {v}' for k, v in sorted(TALLY.items())))
    by = Counter(c for c, _, _ in ISSUES)
    for check, where, detail in ISSUES[:60]:
        print(f'FAIL [{check}] {where}: {detail}')
    if ISSUES:
        print('issues by check:', dict(by))
        sys.exit(1)
    print('eursc maths smoke: OK')


if __name__ == '__main__':
    main()
