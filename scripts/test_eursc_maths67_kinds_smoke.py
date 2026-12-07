"""European School maths S6-S7: the generated kinds and the bands that serve them (generators plan, Phase 1 on).

Run: python scripts/test_eursc_maths67_kinds_smoke.py [--runs N]

1. Registry: every registered kind names a row of the map (maths67_kinds_map.KINDS) and joins only that row's lesson,
   at tiers the row gives; together the functions of a K-number serve every tier of its row.
2. Every kind, at every tier it serves, on RUNS seeds (200 by default, as the plan asks):
   * labelled for its lesson (eursc/maths67/<slug>, the tier, source_slot), and free of markup and GCSE wording;
   * a typed answer: its type is the checker the map's format names, and its own key is accepted;
   * re-solved by scripts/gcse_verify/solvers_eursc_maths67.py (a concept question is exempt, one per band at most);
   * every named slip of a typed answer is what TYPED_SLIPS works out from the inputs, is not accepted as right, and
     has a note; every note on a wrong option is re-derived by mcq_notes.verify_option and has a text;
   * mutation: the same problem with a wrong key (a slip value, or another letter) fails the re-solve.
3. Bands: a lesson with kinds serves every kind of the tier, its reused slots, and one bank slot for every two kinds
   (multiple choice mode: the kinds with options only); a lesson with none serves its bank exactly as before.
4. Reused slots (maths67_kinds_map.REUSE): generated through the S6-S7 band, re-solved by the GCSE or S4/S5 engine, in
   S6-S7 wording.
5. Gates: the lesson-quiz kind check and the whole-pool Quick Test cover maths67; a wrong typed answer that is a named
   slip gets its note through the answer check and the graded message; a wrong option gets its note; S6 and S7 stay
   out of the question of the day (decision G7).
6. The app: the practice page serves a pilot lesson, the answer check returns a slip's note, and the topic page,
   Quick Test and lesson quiz open.
"""
import argparse
import contextlib
import importlib
import io
import math
import os
import pkgutil
import random
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))
os.chdir(ROOT)
os.environ['PB_TESTING'] = '1'
os.environ.setdefault('CORS_ORIGINS', 'https://app.example.com')
os.environ.setdefault('PB_DB_PATH', str(Path(tempfile.mkdtemp(prefix='pb_eursc_m67k_')) / 'smoke.db'))

from generators.eursc import maths67 as M  # noqa: E402
from generators.eursc import maths67_kinds as KR  # noqa: E402
from generators.eursc import maths67_kinds_map as KM  # noqa: E402
from generators.shared import option_notes, verify_hook  # noqa: E402
from generators.shared.answer_checkers import check_answer  # noqa: E402
from generators.shared.misconceptions import graded_message  # noqa: E402

import gcse_verify  # noqa: E402

for _mod in pkgutil.iter_modules(gcse_verify.__path__):     # register every solver, as the GCSE verification does
    if _mod.name.startswith('solvers_'):
        importlib.import_module(f'gcse_verify.{_mod.name}')
from gcse_verify import mcq_notes as SLIPS  # noqa: E402
from gcse_verify import mcq_notes_s67  # noqa: E402,F401  (the S6-S7 option slips)
from gcse_verify import solvers_eursc_maths67 as S67  # noqa: E402
S67.sympy = __import__('sympy')
from gcse_verify.engine import verify_problem  # noqa: E402

ISSUES = []
TALLY = Counter()
SCAN = re.compile(r'£|\bpence\b|\bGCSE\b|\bYear 1[01]\b|\*\*|(?<![\w\\])\*[A-Za-z]|\bbell-shaped\b|scatter graph', re.I)


def issue(check, where, detail):
    ISSUES.append((check, where, detail))


def wording(where, problem):
    for field in ('question', 'solution', 'hint'):
        text = str(problem.get(field) or '')
        m = SCAN.search(text)
        if m:
            issue('wording', where, f'{field} shows {m.group(0)!r}')
        if text.count(r'\(') != text.count(r'\)'):
            issue('wording', where, f'{field} has unbalanced \\( \\)')
        tag_like(where, field, text)
    for opt in problem.get('options') or []:
        m = SCAN.search(str(opt))
        if m:
            issue('wording', where, f'option shows {m.group(0)!r}')
        tag_like(where, 'option', str(opt))


_MATH = re.compile(r'\\\((.*?)\\\)', re.S)


def tag_like(where, field, text):
    """A '<' followed by a letter inside \\( \\) starts an HTML tag in the page: write '< x' with a space."""
    for m in _MATH.findall(text):
        if re.search(r'<[A-Za-z!/?]', m):
            issue('wording', where, f'{field} has {m[:40]!r}: a < before a letter is read as an HTML tag')


def generate(slug, kind, tier, seed):
    random.seed(seed)
    with contextlib.redirect_stdout(io.StringIO()):
        with verify_hook.recording() as sink:
            p = M._kind_problem(slug, kind, tier)
    return p, list(sink)


# ---------------------------------------------------------------------------------------------------------------------
# 1. Registry
# ---------------------------------------------------------------------------------------------------------------------

def check_registry():
    served = {}
    for kind in KR.all_kinds():
        row = KR.row(kind.k)
        if row[0] != kind.lesson:
            issue('registry', kind.key, f'joins {kind.lesson}, the map row is of {row[0]}')
        served.setdefault(kind.k, set()).update(t[0] for t in kind.tiers)
    for k, letters in served.items():
        want = set(KR.row(k)[5])
        if letters != want:
            issue('registry', k, f'serves tiers {"".join(sorted(letters))}, the map gives {KR.row(k)[5]}')
    TALLY['kinds'] = len(served)
    TALLY['kind_functions'] = len(KR.all_kinds())


# ---------------------------------------------------------------------------------------------------------------------
# 2. Every kind, every tier, every run
# ---------------------------------------------------------------------------------------------------------------------

def _mutated_key(p):
    """A copy of ``p`` with a wrong key: the first slip value, the key's value plus one, or another letter."""
    q = dict(p)
    if p.get('options'):
        letters = [str(o)[0] for o in p['options']]
        q['correct_answer'] = next(L for L in letters if L != p['correct_answer'])
        return q
    raw = str(p['correct_answer_raw'])
    value, sep, option = raw.partition('|')
    slips = p.get('answer_slips') or []
    if slips:
        wrong = str(slips[0][0]).split('|')[0]
    elif p.get('answer_type') == 'interval':
        wrong = value.replace('+oo', '100', 1) if '+oo' in value else value + ' U [100, 101]'
    elif value.strip() in ('oo', '+oo', '-oo'):
        wrong = '-oo' if not value.strip().startswith('-') else 'oo'
    else:
        try:
            wrong = S67.read_value(value) + 1
            wrong = str(wrong).replace('**', '^').replace('I', 'i').replace('log(', 'ln(').replace('exp(', 'e^(')
        except Exception:  # noqa: BLE001
            return None
    q['correct_answer_raw'] = wrong + (sep + option if sep else '')
    return q


def check_kind(kind, runs):
    for tier in kind.tiers:
        for run in range(runs):
            where = f'{kind.lesson}/{kind.key}/{tier[0]}#{run}'
            try:
                p, recs = generate(kind.lesson, kind, tier, 9173 * (run + 1) + hash(kind.key) % 1000)
            except Exception as exc:  # noqa: BLE001
                issue('generate', where, repr(exc)[:300])
                continue
            TALLY['problems'] += 1
            if (p.get('level'), p.get('subject'), p.get('topic'), p.get('difficulty')) != ('eursc', 'maths67',
                                                                                          kind.lesson, tier):
                issue('labels', where, f'{p.get("level")}/{p.get("subject")}/{p.get("topic")}/{p.get("difficulty")}')
            if p.get('source_slot') != kind.key:
                issue('labels', where, f'source_slot {p.get("source_slot")!r}')
            wording(where, p)
            if kind.concept:
                TALLY['concept'] += 1
                letters = [str(o)[0] for o in p.get('options') or []]
                if len(letters) < 3 or p.get('correct_answer') not in letters:
                    issue('concept', where, f'options {letters}, key {p.get("correct_answer")!r}')
                continue
            if kind.answer in KM.TYPED:
                check_typed(kind, p, recs, where)
            else:
                check_options(kind, p, recs, where)
            out = verify_problem(p, recs)
            TALLY[f'resolve_{out.status}'] += 1
            if out.status != 'verified':
                issue('resolve', where, f'{out.status}: {out.findings[:2]}')
                continue
            wrong = _mutated_key(p)
            if wrong is not None:
                TALLY['mutations'] += 1
                if verify_problem(wrong, recs).status == 'verified':
                    issue('mutation', where, f'a wrong key passes the solver: {wrong.get("correct_answer_raw") or wrong.get("correct_answer")!r}')


def check_typed(kind, p, recs, where):
    atype = p.get('answer_type')
    if atype not in KR.CHECKER[kind.answer]:
        issue('typed', where, f'answer_type {atype!r}, the map\'s {kind.answer!r} is marked by {KR.CHECKER[kind.answer]}')
        return
    raw = str(p.get('correct_answer_raw'))
    if not check_answer(atype, raw, raw.split('|')[0]).get('correct'):
        issue('typed', where, f'the key {raw!r} is not accepted by its own checker')
    family = recs[-1]['family'] if recs else ''
    for slip_raw, note_id in p.get('answer_slips') or []:
        TALLY['typed_slips'] += 1
        fn = S67.TYPED_SLIPS.get((note_id, family))
        if fn is None:
            issue('slip', where, f'no TYPED_SLIPS entry for ({note_id}, {family})')
            continue
        try:
            values = fn(recs[-1]['inputs'])
        except Exception as exc:  # noqa: BLE001
            issue('slip', where, f'{note_id}: the slip function fails ({exc!r})')
            continue
        picks = [v for v in values if isinstance(v, S67.core.Pick)]
        shown = None
        if not picks:
            try:
                shown = S67.read_value(slip_raw, complex_unit=True)
            except Exception as exc:  # noqa: BLE001
                issue('slip', where, f'{note_id}: slip value {slip_raw!r} unreadable ({exc})')
                continue
        if picks:                                   # a set, a function, a point: the slip's test on the shown value
            near = any(v.test(str(slip_raw)) for v in picks)
        elif atype == 'rounded':
            unit = float(str(slip_raw).split('|')[1])
            near = any(abs(complex(S67.sympy.N(shown - v))) <= unit * (1 + 1e-9) for v in values)
        else:
            near = any(S67.same(shown, v) for v in values)
        if not near:
            issue('slip', where, f'{note_id}: {slip_raw!r} is not what the slip gives ({values})')
        if check_answer(atype, raw, str(slip_raw)).get('correct'):
            issue('slip', where, f'{note_id}: the slip value {slip_raw!r} is accepted as right')
        if not option_notes.note_text(note_id):
            issue('slip', where, f'{note_id} has no note text')
        TALLY['typed_slips_verified'] += 1


def check_options(kind, p, recs, where):
    texts = {str(o)[0]: str(o)[3:] for o in p.get('options') or []}
    if len(texts) < 3 or len(set(texts.values())) != len(texts) or p.get('correct_answer') not in texts:
        issue('options', where, f'options {list(texts.values())}, key {p.get("correct_answer")!r}')
        return
    key_text = texts[p['correct_answer']]
    family = recs[-1]['family'] if recs else ''
    for text, note_id in (p.get('option_notes') or {}).items():
        TALLY['option_notes'] += 1
        ok, why = SLIPS.verify_option(note_id, family, recs[-1]['inputs'], text, key_text)
        if not ok:
            issue('note', where, f'{note_id} on {text!r}: {why}')
        if not option_notes.note_text(note_id):
            issue('note', where, f'{note_id} has no note text')


# ---------------------------------------------------------------------------------------------------------------------
# 3 and 4. Bands and reused slots
# ---------------------------------------------------------------------------------------------------------------------

def check_bands():
    built = KR.lessons_with_kinds()
    for slug in sorted({lesson.slug for lesson in M.syllabus.LESSONS if M.has_lesson(lesson.slug)}):
        for tier in M.TIERS:
            fns = M.band(slug, tier)
            names = [f.__name__ for f in fns]
            items = M._tier_items(slug, tier)
            kinds = M.lesson_kinds(slug, tier) if slug in built else []
            if not kinds:
                want = [f'{slug}_{item.id}' for item in items]
                if names != want:
                    issue('band', f'{slug}/{tier}', 'a band with no kind no longer serves its bank as before')
                continue
            n_bank = sum('.bank' in n for n in names)
            want_bank = min(len(items), max(1, math.ceil(len(kinds) / 2))) if kinds else 0
            if len(fns) - n_bank != len(kinds) or n_bank != want_bank:
                issue('band', f'{slug}/{tier}', f'{len(fns) - n_bank} kinds and {n_bank} bank slots for {len(kinds)} '
                                               f'kinds ({want_bank} bank slots expected)')
            mcq = M.band(slug, tier, 'mcq')
            for f in mcq:
                src = getattr(f, '_source', None)
                if src is not None and src.answer not in M.OPTION_ANSWERS:
                    issue('band', f'{slug}/{tier}/mcq', f'{f.__name__} has no options')
            TALLY['bands_with_kinds'] += 1


def check_reuse(runs):
    for slug, rows in KM.REUSE.items():
        if slug not in KR.lessons_with_kinds():
            continue
        for row in rows:
            kind = M._Reused(row[0], row[4])
            for letter in row[3]:
                tier = KM.TIERS[letter]
                for run in range(max(3, runs // 10)):
                    where = f'{slug}/{row[0]}/{letter}#{run}'
                    try:
                        p, recs = generate(slug, kind, tier, 7919 * (run + 1))
                    except Exception as exc:  # noqa: BLE001
                        issue('reuse', where, repr(exc)[:300])
                        continue
                    TALLY['reused_problems'] += 1
                    wording(where, p)
                    out = verify_problem(p, recs)
                    TALLY[f'reused_{out.status}'] += 1
                    if out.status != 'verified':
                        issue('reuse', where, f'{out.status}: {out.findings[:2]}')


# ---------------------------------------------------------------------------------------------------------------------
# 5 and 6. Gates and the app
# ---------------------------------------------------------------------------------------------------------------------

def _typed_with_slip():
    for kind in KR.all_kinds():
        if kind.answer in KM.TYPED:
            for seed in range(40):
                p, _recs = generate(kind.lesson, kind, kind.tiers[0], seed)
                if p.get('answer_slips'):
                    return p
    return None


def check_gates():
    from generators.shared.lesson_quiz import uses_kind_check
    from generators.shared.whole_pool import uses_whole_pool
    from models import qotd
    if not uses_kind_check('eursc', 'maths67') or not uses_whole_pool('eursc', 'maths67'):
        issue('gates', 'quiz', 'maths67 lacks the kind check or the whole-pool draw')
    if not uses_kind_check('eursc', 'maths') or uses_kind_check('eursc', 'science'):
        issue('gates', 'quiz', 'the kind check moved for another subject')
    p = _typed_with_slip()
    if p is not None:
        slip_raw, note_id = p['answer_slips'][0]
        message = graded_message(p, str(slip_raw), level='eursc', subject='maths67', topic=p['topic'])
        if message != option_notes.note_text(note_id):
            issue('gates', 'graded message', f'slip {slip_raw!r} gave {message!r}')
        if graded_message(p, p['correct_answer_raw'].split('|')[0], level='eursc', subject='maths67',
                          topic=p['topic']):
            issue('gates', 'graded message', 'a right answer got a message')
    for kind in KR.all_kinds():
        if kind.mode == 'mcq':
            for seed in range(20):
                p, _recs = generate(kind.lesson, kind, kind.tiers[0], seed)
                notes = p.get('option_notes') or {}
                if notes:
                    text, note_id = next(iter(notes.items()))
                    letter = next(str(o)[0] for o in p['options'] if str(o)[3:] == text)
                    if option_notes.picked_note(p, letter) != option_notes.note_text(note_id):
                        issue('gates', 'option note', f'{kind.key}: the picked note is not the slip\'s')
                    break
    paths = qotd.list_mcq_topic_paths()
    if any(subject == 'maths67' for _level, subject, _slug, _cfg in paths):
        issue('gates', 'question of the day', 'an S6-S7 lesson can be a friend challenge')
    if any(t.get('subject') == 'maths67' for t in qotd._tracks().values()):
        issue('gates', 'question of the day', 'an S6-S7 track exists (decision G7)')


def _csrf(html):
    m = re.search(r'name="csrf_token" value="([^"]+)"', html)
    return m.group(1) if m else ''


def check_app():
    import app as A
    client = A.app.test_client()
    sample = _typed_with_slip()
    if sample is None:
        return
    slug = sample['topic']
    for path in (f'/topic/eursc/maths67/{slug}', f'/lesson-quiz/eursc/maths67/{slug}'):
        if client.get(path, follow_redirects=True).status_code != 200:
            issue('app', path, 'page missing')
    if 'free-response-row--s67' not in client.get(f'/lesson-quiz/eursc/maths67/{slug}/question').get_data(as_text=True):
        TALLY['app_quiz_first_question_mcq'] += 1      # the first question drawn had options: no typed row to see
    stored = {}
    for _ in range(40):
        page = client.get('/').get_data(as_text=True)
        r = client.post('/', data={'csrf_token': _csrf(page), 'level': 'eursc', 'subject': 'maths67', 'topic': slug,
                                   'mode': 'standard', 'difficulty': 'foundational'})
        with client.session_transaction() as sess:
            stored = (sess.get('last_problem_payload') or {}).get('problem') or {}
        if r.status_code != 200:
            issue('app', 'practice', f'status {r.status_code}')
            return
        if stored.get('answer_slips'):
            break
    if not stored.get('answer_slips'):
        issue('app', 'practice', f'no generated typed question in 40 draws of {slug}')
        return
    TALLY['app_practice'] += 1
    slip_raw, note_id = stored['answer_slips'][0]
    body = client.post('/api/v1/problems/check', json={'user_answer': str(slip_raw)},
                       headers={'Accept': 'application/json'}).get_json() or {}
    if body.get('ok') is not True or body.get('correct') or body.get('feedback') != option_notes.note_text(note_id):
        issue('app', 'check', f'a slip answer got {body}')
    body = client.post('/api/v1/problems/check', json={'user_answer': stored['correct_answer_raw'].split('|')[0]},
                       headers={'Accept': 'application/json'}).get_json() or {}
    if body.get('correct') is not True:
        issue('app', 'check', f'the key is not accepted through the app: {body}')
    r = client.post('/quicktest/start', data={'csrf_token': _csrf(client.get('/').get_data(as_text=True)),
                                              'level': 'eursc', 'subject': 'maths67', 'topic': slug,
                                              'mode': 'standard', 'difficulty': 'foundational'})
    if r.status_code != 302 or client.get('/quicktest').status_code != 200:
        issue('app', 'quicktest', f'start status {r.status_code}')


# Phase 7 (decision D5): two tiers of a kind must not draw the same question. Strict since Phase 7 closed
# (2026-12-06): a pair that matches fails the smoke. A kind with one honest level serves fewer tiers in the map
# (decision D2) rather than repeating itself, so ONE_LEVEL_OK is empty.
STRICT_TIERS = True
TIER_SAME = 0.9          # a pair of tiers is the same when this share of the draws match word for word
TIER_DRAWS = 20
ONE_LEVEL_OK = {}        # K-number -> the reason two of its tiers may match (none: see the comment above)
TIER_REPORT = []


def _question_of(out):
    if isinstance(out, dict):
        return out.get('q'), tuple((out.get('extra') or {}).get('options') or ())
    return out[0], tuple(out[4])


def check_tiers(only):
    for kind in KR.all_kinds():
        if (only and kind.lesson not in only) or len(kind.tiers) < 2:
            continue
        draws = {}
        for tier in kind.tiers:
            draws[tier] = []
            for d in range(TIER_DRAWS):
                random.seed(5000 + d)
                with contextlib.redirect_stdout(io.StringIO()):
                    draws[tier].append(_question_of(kind.fn(tier)))
        tiers = list(kind.tiers)
        for a, b in zip(tiers, tiers[1:]):
            same = sum(x == y for x, y in zip(draws[a], draws[b])) / TIER_DRAWS
            TALLY['tier_pairs'] += 1
            if same >= TIER_SAME and kind.k not in ONE_LEVEL_OK:
                TALLY['tier_pairs_same'] += 1
                detail = f'{a} and {b} draw the same question in {same:.0%} of {TIER_DRAWS} draws'
                if STRICT_TIERS:
                    issue('tiers', f'{kind.lesson}/{kind.key}', detail)
                else:
                    TIER_REPORT.append(f'TIERS {kind.lesson}/{kind.key}: {detail}')


def check_py311():
    """Every S6-S7 kinds, solver and option-slip module parses under Python 3.11: no backslash inside an f-string's
    replacement field (Phase 6 review: four S6 5P modules had one). Python 3.12+ tokenizes f-strings, so the fields can
    be read; an older Python finds the same thing when it imports the modules."""
    if sys.version_info < (3, 12):
        return
    import tokenize
    files = sorted((ROOT / 'generators' / 'eursc').glob('maths67_kinds*.py'))
    files += sorted((ROOT / 'scripts' / 'gcse_verify').glob('solvers_eursc67*.py'))
    files += [ROOT / 'scripts' / 'gcse_verify' / n for n in ('solvers_eursc_maths67.py', 'mcq_notes_s67.py')]
    for path in files:
        depth = []
        with open(path, encoding='utf-8') as fh:
            for tok in tokenize.generate_tokens(fh.readline):
                if tok.type == tokenize.FSTRING_START:
                    depth.append(0)
                elif tok.type == tokenize.FSTRING_END:
                    depth.pop()
                elif depth and tok.type == tokenize.OP and tok.string in '{}':
                    depth[-1] += 1 if tok.string == '{' else -1
                elif depth and depth[-1] > 0 and tok.type == tokenize.STRING and '\\' in tok.string:
                    issue('py311', f'{path.name}:{tok.start[0]}', 'a backslash inside an f-string field (Python 3.11 '
                                                                  'cannot parse it)')
        TALLY['py311_files'] += 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--runs', type=int, default=200)
    ap.add_argument('--lessons', default='', help='comma-separated lesson slugs: check only their kinds (development)')
    args = ap.parse_args()
    runs = args.runs
    only = {s for s in args.lessons.split(',') if s}
    check_registry()
    check_py311()
    check_tiers(only)
    for kind in KR.all_kinds():
        if not only or kind.lesson in only:
            check_kind(kind, runs)
    check_bands()
    check_reuse(runs)
    check_gates()
    check_app()
    for line in TIER_REPORT:
        print(line)
    for check, where, detail in ISSUES[:80]:
        print(f'FAIL [{check}] {where}: {detail}')
    if len(ISSUES) > 80:
        print(f'... and {len(ISSUES) - 80} more')
    print(', '.join(f'{k} {v}' for k, v in sorted(TALLY.items())))
    if ISSUES:
        sys.exit(1)
    print('eursc maths S6-S7 kinds smoke: OK')


if __name__ == '__main__':
    main()
