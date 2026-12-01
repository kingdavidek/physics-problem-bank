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
import json
import os
import re
import sys
import tempfile
import uuid
from collections import Counter
from datetime import date, timedelta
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


def _without_svg_ids(problem):
    """A problem as text with the drawing kit's element ids (a process-wide counter: sk-arrow-666) made equal."""
    return re.sub(r'\b(sk-[a-z]+)-\d+', r'\1-N', json.dumps(problem, sort_keys=True, default=str))


# Content one course studies that the Phase 6 review found in the other course's pools (or in the wrong year): each
# (course, topic, pattern over practice slot keys, MCQ locators and native kind names) must match nothing.
LEAKS = (
    ('4p', 'roots_surds', r'1/\(√5 [-−] √3\)', 'conjugate denominators are 6P (4p.s4.A09)'),
    ('4p', 'calculations', r'recurring', 'recurring decimals are 6P (6p.s4.A05)'),
    ('4p', 'linear_models', r'_eq_diff_fractional_eq|_eq_diff_rearrange_fraction|_eq_inter_frac_eq|solve_fraction_equation',
     'equations with algebraic fractions are 6P (6p.s4.A13)'),
    ('4p', 'enlargement', r'_sc_i12_map_area|_sc_d14_scale_model_multi', 'area and volume factors are 4P S5'),
    ('4p', 'periodic_models', r'trig_solve', 'solving sin x = a is 6P (6p.s5.G04)'),
    ('4p', 'angles_radians', r'sin2_cos2', 'sin² x + cos² x = 1 is 6P (6p.s5.G03)'),
    ('4p', 'exponential_models', r'n22_first_year|n22_m_first_year', 'exponential inequalities are 6P (6p.s5.A09)'),
    ('4p', 'quadratic_models', r'_fn_d_multipart_quadratic_graph', 'completing the square is 6P'),
    ('6p', 'solid_geometry', r'_mens_diff_cone_(height_from_slant|slant_from_height)', 'no surface areas or volumes in 6P'),
    ('6p', 'power_equations', r'_gra_inter_06', 'zeros of a factored quadratic are 6P S5'),
    ('6p', 'coordinates_vectors', r'position vectors of points P and Q', 'the length of a vector is 6P S5'),
    ('4p', 'probability', r'gcse_prob_venn_conditional', 'conditional probability is S5'),
    ('6p', 'probability', r'gcse_prob_venn_conditional', 'conditional probability is S5'),
)


def check_leaks():
    for course, slug, pattern, why in LEAKS:
        pools = EM.POOLS[course][slug]
        names = [key for tier in pools['practice'].values() for key in tier]
        names += [f'{gslug} {loc}' for tier in pools['mcq'].values() for _kind, gslug, loc in tier]
        names += [k.name for tier in EH.TIERS for mode in ('practice', 'mcq') for k in MK.kinds_for(course, slug, tier, mode)]
        for name in names:
            if re.search(pattern, name):
                issue('leak', f'{course}/{slug}', f'{name[:80]}: {why}')


DAILY_TRACKS = ('gcse_maths', 'gcse_cs', 'alevel_physics', 'eursc_maths_s4_4p', 'eursc_maths_s4_6p',
                'eursc_maths_s5_4p', 'eursc_maths_s5_6p')


def check_daily_question():
    """Section 18: each pupil's question of the day comes from their own course (a track). A European School maths
    track holds its course's topics of its year and the earlier year, an S5 track drawing mostly S5; European School science has no track; friend
    challenges and the old site-wide question keep the GCSE and A-level pool."""
    from models import qotd as Q

    if any(level == 'eursc' for level, _subject, _slug, _cfg in Q.list_mcq_topic_paths()):
        issue('app', 'qotd', 'the friend-challenge pool includes a European School topic')
    tracks = Q.daily_tracks()
    if tuple(tracks) != DAILY_TRACKS:
        issue('app', 'qotd', f'the tracks are {list(tracks)}')
    if [key for key, _label in Q.track_choices()] != list(tracks):
        issue('app', 'qotd', 'the Daily switch does not list every track')
    for key, info in tracks.items():
        if (info['level'], info['subject']) == ('eursc', 'science') or not info['label']:
            issue('app', f'qotd {key}', 'a European School science track, or no label')
        if not info['course']:
            if any((level, subject) != (info['level'], info['subject']) for level, subject, *_rest in info['paths']):
                issue('app', f'qotd {key}', 'a topic of another subject')
            continue
        year, course = info['year'], info['course']
        want = {slug for slug, cfg in EH.topics().items() if course in cfg['courses'] and cfg['placement'][course] <= year}
        got = {slug for _level, _subject, slug, _cfg in info['paths']}
        if got != want:
            issue('app', f'qotd {key}', f'missing {sorted(want - got)}, extra {sorted(got - want)}')
        if f'{year.upper()} Mathematics ({MC.LABELS[course]})' not in info['label']:
            issue('app', f'qotd {key}', f'the label {info["label"]!r}')
    start, resolver = date.fromisoformat('2026-11-16'), MC._resolver
    for key in ('eursc_maths_s4_4p', 'eursc_maths_s5_4p', 'eursc_maths_s4_6p', 'eursc_maths_s5_6p'):
        info, years = tracks[key], Counter()
        for offset in range(40):
            day = (start + timedelta(days=offset)).isoformat()
            shown = {}
            for viewer in (None, '4p', '6p'):
                MC.set_resolver(lambda viewer=viewer: viewer)
                shown[viewer] = Q.track_question(day, key)
            MC.set_resolver(resolver)
            daily = shown[None]
            if len({_without_svg_ids(other['problem']) for other in shown.values()}) != 1:
                issue('app', f'qotd {key} {day}', 'the question depends on the viewer\'s course')
            if (daily['level'], daily['subject'], daily['course'], daily['track']) != ('eursc', 'maths', info['course'], key) \
                    or daily['track_label'] != info['label'] or daily['problem'].get('course') not in (None, info['course']):
                issue('app', f'qotd {key} {day}', f'{daily["topic"]} for {daily["course"]} ({daily["track_label"]!r})')
            cfg = EH.topics().get(daily['topic'])
            if not cfg or info['course'] not in cfg['courses']:
                issue('app', f'qotd {key} {day}', f'{daily["topic"]} is not a {info["course"]} topic')
                continue
            years[cfg['placement'][info['course']]] += 1
            for where, hit in conventions.scan(daily['problem']):
                issue('wording', f'qotd {key} {day} {where}', f'GCSE wording {hit!r}')
        expect = {'s4'} if info['year'] == 's4' else {'s4', 's5'}
        if set(years) != expect:
            issue('app', f'qotd {key}', f'40 days drew on {dict(years)}, not {sorted(expect)}')
        if info['year'] == 's5':
            # most days an S5 topic (Q.OWN_YEAR_SHARE); only the topic is drawn here, not the question
            days = [(start + timedelta(days=offset)).isoformat() for offset in range(365)]
            firsts = [Q._ordered_paths(info, day, Q._day_seed(f'{day}|{key}'))[0] for day in days]
            share = sum(cfg['placement'][info['course']] == 's5' for *_path, cfg in firsts) / len(days)
            if abs(share - Q.OWN_YEAR_SHARE) > 0.08:
                issue('app', f'qotd {key}', f'S5 topics on {share:.0%} of days, not about {Q.OWN_YEAR_SHARE:.0%}')
    for offset in range(20):
        day = (start + timedelta(days=offset)).isoformat()
        legacy = Q.get_daily_question(day_key=day)
        if legacy['level'] == 'eursc' or legacy['track'] != Q.LEGACY_TRACK:
            issue('app', f'qotd {day}', f'the old site-wide question is {legacy["level"]}/{legacy["topic"]}')
        if Q.track_question(day, 'gcse_maths')['level'] != 'gcse':
            issue('app', f'qotd {day}', 'the GCSE Mathematics track gave another level')


def _qotd_day(A, day):
    real = A.current_day_key
    A.current_day_key = lambda today=None: day
    return real


def _welcome(client, track):
    page = client.get('/welcome?step=level').get_data(as_text=True)
    client.post('/welcome/step', data={'csrf_token': _csrf(page), 'step': 'level', 'level': track})


def _switch(client, track):
    page = client.get('/qotd').get_data(as_text=True)
    return client.post('/qotd/track', data={'csrf_token': _csrf(page), 'track': track}, follow_redirects=True)


def _uid(A, handle):
    with A.get_db() as conn:
        return conn.execute('SELECT id FROM users WHERE handle = ?', (handle,)).fetchone()[0]


def _practised(A, uid, *topics):
    """Activity rows as practice writes them: (level, subject, topic), newest last."""
    from models.social import ACTIVITY_QUESTION_GENERATED
    from models.user import utc_now_iso

    with A.get_db() as conn:
        for level, subject, topic in topics:
            conn.execute('INSERT INTO user_activity_events (user_id, event_type, payload_json, created_at) '
                         'VALUES (?, ?, ?, ?)', (uid, ACTIVITY_QUESTION_GENERATED,
                                                 json.dumps({'level': level, 'subject': subject, 'topic': topic}),
                                                 utc_now_iso()))
        conn.commit()


def check_daily_page(A):
    """Section 18 in the app: the welcome track decides (a maths track follows the course), then recent practice,
    then GCSE Mathematics; the Daily switch overrides; an answered day keeps its question; an answer saved before
    tracks keeps the old site-wide question; friends on other courses share one board."""
    from models import qotd as Q
    from topic_registry import TOPICS

    welcome = {t['key'] for t in A._welcome_tracks()}
    for key in DAILY_TRACKS:
        if key not in welcome and key != 'alevel_physics':
            issue('app', 'qotd', f'the track {key} is not a welcome track')
    day = '2026-11-18'
    real = _qotd_day(A, day)
    try:
        # a 4P S4 pupil from the welcome: an S4 4P question; the 6P course moves it to S4 6P
        client = A.app.test_client()
        first = 'qa' + uuid.uuid4().hex[:8]
        _register(client, first)
        _welcome(client, 'eursc_maths_s4_4p')
        uid = _uid(A, first)
        api = client.get('/api/v1/qotd/today').get_json() or {}
        with A.get_db() as conn:
            daily = Q.daily_question(conn, day_key=day, track='eursc_maths_s4_4p')
            stored = conn.execute('SELECT COUNT(*) FROM qotd_track_questions WHERE day_key = ? AND track = ?',
                                  (day, 'eursc_maths_s4_4p')).fetchone()[0]
        if api.get('track') != 'eursc_maths_s4_4p' or api.get('question_html') != daily['problem'].get('question') \
                or stored != 1:
            issue('app', 'qotd welcome', f'track {api.get("track")}, {stored} stored')
        html = client.get('/qotd').get_data(as_text=True).replace('&#39;', "'")
        if daily['topic_name'] not in html or 'European School S4 Mathematics (4 periods)' not in html \
                or '<option value="eursc_maths_s4_4p" selected>' not in html:
            issue('app', 'qotd page', 'the topic, the track label or the selected track is not shown')
        _choose(client, '6p')
        with A.get_db() as conn:
            if Q.daily_track_for(conn, uid) != 'eursc_maths_s4_6p':
                issue('app', 'qotd course', f'after choosing 6P the track is {Q.daily_track_for(conn, uid)}')
        # the switch: refused for a track without a daily question (smokes skip CSRF); else kept, and the question
        # follows
        _switch(client, 'eursc_s3')
        with A.get_db() as conn:
            if Q.daily_track_for(conn, uid) != 'eursc_maths_s4_6p':
                issue('app', 'qotd switch', 'a switch to a science track was saved')
        _switch(client, 'eursc_maths_s5_6p')
        api = client.get('/api/v1/qotd/today').get_json() or {}
        if api.get('track') != 'eursc_maths_s5_6p':
            issue('app', 'qotd switch', f'after the switch the question is from {api.get("track")}')
        # answered on the form's track, even after a switch in another tab; then the day keeps that question
        page = client.get('/qotd').get_data(as_text=True)
        _switch(client, 'gcse_maths')
        with A.get_db() as conn:
            shown = Q.daily_question(conn, day_key=day, track='eursc_maths_s5_6p')
        client.post('/qotd', data={'csrf_token': _csrf(page), 'track': 'eursc_maths_s5_6p',
                                   'answer': shown['problem']['correct_answer']})
        api = client.get('/api/v1/qotd/today').get_json() or {}
        if not (api.get('answered') and api.get('correct')) or api.get('track') != 'eursc_maths_s5_6p':
            issue('app', 'qotd answer', f'{api.get("answered")}, {api.get("correct")}, {api.get("track")}')
        done = _switch(client, 'gcse_cs').get_data(as_text=True)
        api = client.get('/api/v1/qotd/today').get_json() or {}
        if api.get('track') != 'eursc_maths_s5_6p' or 'From tomorrow' not in done:
            issue('app', 'qotd answered', f'an answered day now shows {api.get("track")}')
        # a European School science pupil: GCSE Mathematics, then the subject practised most, in its course and year
        other = A.app.test_client()
        second = 'qb' + uuid.uuid4().hex[:8]
        _register(other, second)
        _welcome(other, 'eursc_s3')
        uid2 = _uid(A, second)
        with A.get_db() as conn:
            if Q.daily_track_for(conn, uid2) != 'gcse_maths':
                issue('app', 'qotd science', f'a science pupil with no practice gets {Q.daily_track_for(conn, uid2)}')
        science = next(iter(TOPICS['eursc']['science']))
        s5_4p = next(s for s, cfg in EH.topics().items() if '4p' in cfg['courses'] and cfg['placement']['4p'] == 's5')
        s4_4p = next(s for s, cfg in EH.topics().items() if '4p' in cfg['courses'] and cfg['placement']['4p'] == 's4')
        _practised(A, uid2, *[('eursc', 'science', science)] * 5)
        with A.get_db() as conn:
            if Q.daily_track_for(conn, uid2) != 'gcse_maths':
                issue('app', 'qotd science', f'science practice gives {Q.daily_track_for(conn, uid2)}')
        _choose(other, '4p')
        _practised(A, uid2, ('eursc', 'maths', s4_4p), ('eursc', 'maths', s5_4p), ('gcse', 'cs', 'algorithms'))
        with A.get_db() as conn:
            if Q.daily_track_for(conn, uid2) != 'eursc_maths_s5_4p':
                issue('app', 'qotd recent', f'maths practice in S4 and S5 4P gives {Q.daily_track_for(conn, uid2)}')
        _practised(A, uid2, *[('gcse', 'cs', 'algorithms')] * 3)
        with A.get_db() as conn:
            if Q.daily_track_for(conn, uid2) != 'gcse_cs':
                issue('app', 'qotd recent', f'more computer science practice gives {Q.daily_track_for(conn, uid2)}')
        # one board: the friend on another course is on it
        with A.get_db() as conn:
            conn.execute("INSERT INTO follows (follower_id, following_id, created_at) VALUES (?, ?, '2026-11-18T00:00:00')",
                         (uid2, uid))
            conn.commit()
        api = other.get('/api/v1/qotd/today').get_json() or {}
        page = other.get('/qotd').get_data(as_text=True)
        with A.get_db() as conn:
            mine = Q.daily_question(conn, day_key=day, track=api.get('track') or 'gcse_cs')
        other.post('/qotd', data={'csrf_token': _csrf(page), 'track': api.get('track'),
                                  'answer': mine['problem']['correct_answer']})
        with A.get_db() as conn:
            board = {row['handle'] for row in Q.friend_qotd_leaderboard(conn, uid2, day)}
            tracks = {row[0] for row in conn.execute('SELECT track FROM qotd_attempts WHERE day_key = ? AND user_id IN (?, ?)',
                                                     (day, uid, uid2))}
        if board != {first, second} or tracks != {'eursc_maths_s5_6p', api.get('track')}:
            issue('app', 'qotd board', f'board {sorted(board)}, tracks {sorted(map(str, tracks))}')
        # an answer saved before tracks (no track): the old site-wide question, and the page still works
        third = 'qc' + uuid.uuid4().hex[:8]
        old = A.app.test_client()
        _register(old, third)
        with A.get_db() as conn:
            conn.execute("INSERT INTO qotd_attempts (user_id, day_key, correct, answer, answered_at) "
                         "VALUES (?, ?, 0, 'A', '2026-11-18T00:00:00')", (_uid(A, third), day))
            conn.commit()
            legacy = Q.get_daily_question(day_key=day)
        api = old.get('/api/v1/qotd/today').get_json() or {}
        if api.get('track') != Q.LEGACY_TRACK or api.get('topic') != legacy['topic'] or old.get('/qotd').status_code != 200:
            issue('app', 'qotd legacy', f'an answer saved before tracks shows {api.get("track")}/{api.get("topic")}')
    finally:
        A.current_day_key = real


def _register(client, handle):
    page = client.get('/register').get_data(as_text=True)
    client.post('/register', data={'csrf_token': _csrf(page), 'email': f'{handle}@example.com', 'handle': handle,
                                   'password': 'password123', 'confirm_password': 'password123', 'age_confirm': '1'},
                follow_redirects=True)


def _choose(client, course):
    page = client.get('/topics').get_data(as_text=True)
    client.post('/eursc/maths/course', data={'csrf_token': _csrf(page), 'course': course, 'next': '/topics'})


def _shown_course(client):
    group = client.get('/topics').get_data(as_text=True)
    return '4p' if '(4 periods)' in group else '6p' if '(6 periods)' in group else None


def check_course_accounts(A):
    """Phase 6 review: a signed-in pupil's own course decides, a visitor's choice is kept for a new account, nothing is
    handed to the next pupil on a shared browser, and the course switch cannot redirect off the site."""
    from models.social import get_maths_course
    from models.user import User

    with A.app.test_request_context('/'):
        for bad in ('/\t/evil.example', '//evil.example', '/\\evil', 'https://evil.example', '/a\nb'):
            if A._safe_redirect_target(bad, 'topics_index') != '/topics':
                issue('app', 'redirect', f'{bad!r} is accepted as a redirect target')
    client = A.app.test_client()
    _choose(client, '4p')                                  # a visitor chooses 4P, then registers
    first = 'ca' + uuid.uuid4().hex[:8]
    _register(client, first)
    with A.get_db() as conn:
        uid = User.get_by_handle(conn, first).id if hasattr(User, 'get_by_handle') else conn.execute(
            'SELECT id FROM users WHERE handle = ?', (first,)).fetchone()[0]
        if get_maths_course(conn, uid) != '4p':
            issue('app', 'course', f'a visitor\'s 4P choice was not kept for the new account: {get_maths_course(conn, uid)}')
    _choose(client, '6p')
    client.post('/logout', data={'csrf_token': _csrf(client.get('/').get_data(as_text=True))})
    with client.session_transaction() as sess:
        if 'eursc_maths_course' in sess:
            issue('app', 'course', 'the course stays in the session after logout')
    second = 'cb' + uuid.uuid4().hex[:8]
    other = A.app.test_client()
    _register(other, second)
    _choose(other, '4p')
    page = client.get('/login').get_data(as_text=True)
    client.post('/login', data={'csrf_token': _csrf(page), 'email': f'{second}@example.com', 'password': 'password123'},
                follow_redirects=True)
    if _shown_course(client) != '4p':
        issue('app', 'course', f'a shared browser shows {_shown_course(client)} to a 4P pupil after a 6P pupil')


def check_topics_jump(html):
    """/topics lists each curriculum's subjects at the top, one link per section, the European School row with both
    of its subjects; u4.js scrolls to the section and shows only the filtered curriculum's row."""
    sections = re.findall(r'<section class="topic-group[^"]*" data-level="([a-z]+)" id="(topics-[a-z]+-[a-z0-9]+)"', html)
    links = re.findall(r'<a class="pill pill--surface topics-jump-link" href="#(topics-[a-z]+-[a-z0-9]+)"', html)
    if not sections or links != [section_id for _level, section_id in sections]:
        issue('app', '/topics', f'subject links {links} do not match the sections {[i for _l, i in sections]}')
    row = re.search(r'data-jump-level="eursc">(.*?)</div>', html, re.S)
    if not row or 'Integrated Science' not in row.group(1) or 'Mathematics' not in row.group(1):
        issue('app', '/topics', 'the European School row does not list science and maths')
    js = (ROOT / 'static/js/u4.js').read_text(encoding='utf-8')
    if '.topics-jump-link[data-jump-target]' not in js or 'row.dataset.jumpLevel === level' not in js:
        issue('app', '/topics', 'u4.js does not scroll the subject links or filter their rows')


def check_app():
    import app as A
    from models.social import get_maths_course, merge_guide_json, set_maths_course
    from models.user import User

    six_only = sorted(s for s, cfg in EH.topics().items() if cfg['courses'] == ('6p',))
    shared = next(s for s, cfg in EH.topics().items() if cfg['courses'] == ('4p', '6p'))
    client = A.app.test_client()
    html = client.get('/topics').get_data(as_text=True)
    if 'European School Mathematics (6 periods)' not in html or 'Which maths course do you take?' not in html:
        issue('app', '/topics', 'no 6P group with the course question before a choice')
    check_topics_jump(html)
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
    check_daily_question()
    check_daily_page(A)
    check_course_accounts(A)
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
    check_leaks()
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
