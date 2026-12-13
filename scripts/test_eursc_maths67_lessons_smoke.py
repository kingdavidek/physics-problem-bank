"""European School maths S6-S7 lessons: the platform of docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md (Phase 1, section 14).

* The registry holds a lesson only once its page and bank exist; the subject is absent while none does.
* Every bank item's answer is recomputed with SymPy from the question (``truth``), no other option equals it, and each
  computable distractor comes out of its named mistake (``wrong``); practice banks are large enough for the quiz.
* Every animated figure has an animated and a still version; every figure has an accessible name, no script, only the
  drawing classes the stylesheet defines, and stays within 60 KB.
* Every lesson page (the fixture, registered here only, and every registered lesson) renders as the lesson format
  says: one rail step per section, four distinct options per Quick Check with notes on wrong options only, no
  pre-rendered MathJax, no in-class instructions, provenance on every block, within 200 KB; a real lesson names every
  syllabus line it teaches.
* The 3P/5P setting: a visitor's choice, the account's, the welcome track and the Learn page group; for every lesson
  the Practice Quiz, the practice page and the set-work catalogue serve the bank.
"""
import os
import re
import sys
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
os.environ.setdefault('PB_TESTING', '1')
os.environ.setdefault('PB_ALLOW_DEV_SECRET', '1')
os.environ.setdefault('CORS_ORIGINS', 'https://app.example.com')
os.environ.setdefault('PB_DB_PATH', os.path.join(tempfile.mkdtemp(prefix='pb_s67_'), 'smoke.db'))

import sympy as sp  # noqa: E402

from generators.eursc import maths67 as M  # noqa: E402
from generators.eursc import maths67_bank as B  # noqa: E402
from generators.eursc import maths67_syllabus as SY  # noqa: E402
from topic_registry import TOPICS, validate_topic_registry  # noqa: E402

ISSUES = []
FIGURES = ROOT / 'templates' / 'eursc_maths67' / 'figures'
CSS = ROOT / 'static' / 'css' / 's67-lesson.css'
JS = ROOT / 'static' / 'js' / 's67-lesson.js'
FIGURE_MAX = 60_000
CSS_MAX = 23_500           # s67-lesson.css, on demand (2026-11-21: 8,254 B; 2026-11-28, the interactive sheets: 21,502 B;
                           # 2026-12-07, the figure inside the text of a key idea: 22,897 B)
PAGE_MAX = 200_000
PRACTICE_MIN = 12          # decision D7: at least 12 practice questions beyond the Quick Checks, 3 per tier
TIER_MIN = 3
# instructions on how pupils work, and dates or weeks, never appear on a lesson (David's lesson rules)
FORBIDDEN = (r'your teacher', r'lined paper', r'bring this sheet', r'read each idea', r'\bweeks? \d', r'show every step',
             r'self-check')
# lessons whose problems count time in weeks (a unit, not a date): the week pattern is not checked on them
WEEKS_AS_UNIT = {'3p_models_overview': 'the virus outbreak and the website visitors are counted in weeks'}
# Context and layout (plan, sections 22 and 23; finished 2026-12-10). Every lesson but the fixture has its figures inside
# the text, opens every section with a why-paragraph of at most WHY_MAX words, and keeps its why-paragraphs and added
# sections free of the BANNED words (the story of how mathematics developed, history, "imagine").
WHY_MAX = 55
BANNED = (r'\bmathematicians?\b', r'\binvent', r'\bdiscover', r'\bcentur(?:y|ies)\b', r'\bhistor', r'\bimagine\b')
x, t, n, k, a, b = sp.symbols('x t n k a b')
NAMES = {'x': x, 't': t, 'n': n, 'k': k, 'a': a, 'b': b, 'diff': sp.diff, 'Eq': sp.Eq, 'solve': sp.solve,
         'Rational': sp.Rational, 'sqrt': sp.sqrt, 'binomial': sp.binomial, 'factorial': sp.factorial,
         'expand': sp.expand, 'pi': sp.pi, 'exp': sp.exp, 'log': sp.log, 'sin': sp.sin, 'cos': sp.cos, 'integrate': sp.integrate, 'oo': sp.oo,
         'Sum': sp.Sum, 'I': sp.I, 'simplify': sp.simplify, 'limit': sp.limit, 'tan': sp.tan,
         'asin': sp.asin, 'acos': sp.acos}


def issue(where, detail):
    ISSUES.append((where, detail))


def _eval(expr):
    # one namespace, so that a lambda or a comprehension in an expression sees the names too
    return eval(expr, {'__builtins__': {}, **NAMES})  # noqa: S307 - the bank's own expressions


def _norm(value):
    if isinstance(value, (set, frozenset, list, tuple)):
        return frozenset(tuple(sp.nsimplify(c) for c in v) if isinstance(v, tuple) else sp.nsimplify(v) for v in value)
    return sp.nsimplify(sp.sympify(value))


def _same(a, b):
    na, nb = _norm(a), _norm(b)
    if isinstance(na, frozenset) or isinstance(nb, frozenset) or na == nb:   # na == nb also covers oo, where oo - oo is nan
        return na == nb
    return sp.simplify(na - nb) == 0


def check_bank(slug, items):
    ids = [item.id for item in items]
    if len(ids) != len(set(ids)):
        issue(f'bank {slug}', 'an id is used twice')
    for item in items:
        where = f'bank {slug}/{item.id}'
        if item.tier not in M.TIERS:
            issue(where, f'tier {item.tier!r}')
        if len(item.options) != 4 or len(set(item.options)) != 4 or not 0 <= item.answer < 4:
            issue(where, 'not four distinct options with one answer')
            continue
        if item.answer in item.notes:
            issue(where, 'a note on the right option')
        if not item.solution:
            issue(where, 'no solution')
        if item.truth is None:
            if not item.by_hand:
                issue(where, 'no truth and no by_hand reason')
            continue
        if not item.values or len(item.values) != 4:
            issue(where, 'truth without four values')
            continue
        try:
            truth = _eval(item.truth)
            values = [_eval(v) for v in item.values]
        except Exception as exc:  # noqa: BLE001
            issue(where, f'cannot evaluate: {exc}')
            continue
        if not _same(truth, values[item.answer]):
            issue(where, f'the key {item.values[item.answer]} is not {truth}')
        for i, value in enumerate(values):
            if i != item.answer and _same(truth, value):
                issue(where, f'option {"ABCD"[i]} is also right')
        for i, expr in item.wrong.items():
            if not _same(_eval(expr), values[i]):
                issue(where, f'option {"ABCD"[i]} does not come from its mistake {expr}')
    practice = [item for item in items if not item.quick]
    if len(practice) < PRACTICE_MIN or any(sum(i.tier == tier for i in practice) < TIER_MIN for tier in M.TIERS):
        issue(f'bank {slug}', f'{len(practice)} practice questions, under {PRACTICE_MIN} or under {TIER_MIN} in a tier')
    if len(items) >= 8 and len({item.answer for item in items}) < 3:
        issue(f'bank {slug}', 'the right answers sit on fewer than three letters')


def check_registry():
    for slug in B.BANKS:
        if slug != M.FIXTURE.slug and M.lesson_meta(slug) is None:
            issue(f'bank {slug}', 'not a lesson of the map')
    entries = M.registry_entries()
    for slug in entries:
        if not M.has_lesson(slug):
            issue(f'registry {slug}', 'registered without its page or its bank')
    if M.FIXTURE.slug in entries:
        issue('registry', 'the fixture is registered for real')
    if bool(entries) != ('maths67' in TOPICS['eursc']):
        issue('registry', 'the subject is registered without lessons, or lessons are not registered')


def check_figures(folder=FIGURES):
    """Every figure of a folder (the lessons' own, or the import tool's drafts). A drawing without animation, such as
    a question's graph, needs no animated and still versions."""
    defined = set(re.findall(r'\.([a-zA-Z][\w-]*)', CSS.read_text(encoding='utf-8'))) | {'plot', 'animfig', 'anim', 'still'}
    for path in sorted(Path(folder).glob('*.svg')):
        svg = path.read_text(encoding='utf-8')
        where = f'figure {path.name}'
        if len(svg.encode('utf-8')) > FIGURE_MAX:
            issue(where, f'{len(svg.encode("utf-8"))} B, over {FIGURE_MAX}')
        animated = re.search(r'<animate|<set\b', svg) is not None
        if animated and ('class="anim"' not in svg or 'class="still"' not in svg):
            issue(where, 'no animated and still groups')
        if 'role="img"' not in svg or not re.search(r'aria-label="[^"]{12,}"', svg):
            issue(where, 'no role and accessible name')
        if re.search(r'<script|on\w+=|href="(?!#)', svg, re.I):
            issue(where, 'a script, an event handler or an outside link')
        used = {c for group in re.findall(r'class="([^"]+)"', svg) for c in group.split()}
        if used - defined:
            issue(where, f'classes the stylesheet does not define: {sorted(used - defined)}')


def _sections(html):
    """Each key-idea section's markup: from its opening tag to the next section, or to the practice. A section holds
    other <details> (the "Try it" answers), so it cannot be cut at the first </details>."""
    starts = [m.start() for m in re.finditer(r'<details class="lesson-section', html)]
    end = html.find('id="practice"')
    end = end if end > 0 else len(html)
    return [html[a + len('<details class="lesson-section'):b] for a, b in zip(starts, starts[1:] + [end])]


def _words(fragment):
    """Words of a page fragment, a formula counting as one."""
    text = re.sub(r'\\\(.*?\\\)', ' X ', fragment, flags=re.S)
    return re.findall(r"[^\W\d_][\w'’-]*|\d+(?:[.,]\d+)?|X", re.sub(r'<[^>]+>', ' ', text))


def check_context(where, slug, sections):
    """The layout and the context of every lesson (plan, sections 22 and 23)."""
    for i, section in enumerate(sections, 1):
        if '<div class="s67-idea">' in section:
            issue(where, f'section {i} has its figure beside the text, not in it (scripts/s67_figure_into_text.py)')
        body = section[section.find('<div class="s67-itext">') + len('<div class="s67-itext">'):]
        why = re.match(r'\s*<div class="s67-why"[^>]*>(.*?)</div>', body, re.S)
        if not why:
            issue(where, f'section {i} does not open with a why-paragraph')
            continue
        words = len(_words(why.group(1)))
        if words > WHY_MAX:
            issue(where, f'section {i}: why-paragraph of {words} words, over {WHY_MAX}')
        added = why.group(1) + (section if 'data-origin="added"' in section.split('>', 1)[0] else '')
        text = re.sub(r'<[^>]+>', ' ', added).lower()
        for pattern in BANNED:
            if re.search(pattern, text):
                issue(where, f'section {i}: banned wording {pattern} in its context')


def check_lesson_page(A, slug):
    client = A.app.test_client()
    r = client.get(f'/topic/eursc/maths67/{slug}')
    html = r.get_data(as_text=True)
    where = f'lesson {slug}'
    if r.status_code != 200:
        issue(where, f'status {r.status_code}')
        return
    if len(html.encode('utf-8')) > PAGE_MAX:
        issue(where, f'{len(html.encode("utf-8"))} B, over {PAGE_MAX}')
    if 's67-lesson' not in html or 's67-lesson.css' not in html or 's67-lesson.js' not in html:
        issue(where, 'not in the S6-S7 lesson format')
    if 'mjx-container' in html:
        issue(where, 'pre-rendered MathJax left in the page')
    body = html[html.find('<main'):]
    if body.count('\\(') != body.count('\\)') or body.count('\\[') != body.count('\\]'):
        issue(where, 'unbalanced maths delimiters')
    sections = _sections(html)
    if not sections:
        issue(where, 'no section')
    for i, section in enumerate(sections, 1):
        checks = section.count('class="mcq-inline"')
        if checks != 1:
            issue(where, f'section {i} has {checks} Quick Checks: the rail counts one per section')
        if 'data-origin=' not in section.split('>', 1)[0]:
            issue(where, f'section {i} has no data-origin')
    for card in re.findall(r'<section class="s67-card"[^>]*>', html):
        if 'data-origin=' not in card:
            issue(where, 'a practice card without data-origin')
    for block in re.findall(r'<div class="mcq-inline"(.*?)</div>', html, re.S):
        item_id = re.search(r'data-item="([^"]+)"', block)
        letters = re.findall(r'data-letter="([A-D])"', block)
        options = re.findall(r'<button[^>]*class="btn mcq-btn"[^>]*>(.*?)</button>', block, re.S)
        correct = re.search(r'data-correct="([A-D])"', block)
        if len(letters) != 4 or len(set(options)) != 4 or not correct or correct.group(1) not in letters:
            issue(where, f'Quick Check {item_id and item_id.group(1)}: not four distinct options with a key')
            continue
        item = B.quick_check(slug, item_id.group(1))
        if correct.group(1) != 'ABCD'[item.answer]:
            issue(where, f'Quick Check {item.id}: the page key is not the bank key')
        noted = set(re.findall(r'data-letter="([A-D])" data-note=', block))
        if correct.group(1) in noted or noted != {'ABCD'[i] for i in item.notes}:
            issue(where, f'Quick Check {item.id}: notes on the wrong options only, all of them shown')
    text = re.sub(r'<[^>]+>', ' ', body).lower()
    for pattern in FORBIDDEN:
        if pattern == r'\bweeks? \d' and slug in WEEKS_AS_UNIT:
            continue
        if re.search(pattern, text):
            issue(where, f'in-class instruction or date: {pattern}')
    lesson = M.lesson_meta(slug)
    named = {lid for group in re.findall(r'data-syllabus="([^"]+)"', html) for lid in group.split()}
    lines = {line.id: line for line in SY.LINES}
    for lid in named:
        line = lines.get(lid)
        if line is None or not (lid.startswith(f'{lesson.course}.{lesson.year}.') or lid in SY.review_lines(slug)):
            issue(where, f'names {lid}, not a line of {lesson.course} {lesson.year} (nor one it reviews)')
    if slug != M.FIXTURE.slug:
        check_context(where, slug, sections)
        tags = [section.split('>', 1)[0] for section in sections] + re.findall(r'<section class="s67-card"[^>]*>', html)
        if any('data-syllabus=' not in tag for tag in tags):
            issue(where, 'a section or a practice card without data-syllabus')
        for line in SY.lines_for(slug):
            if line.id not in named:
                issue(where, f'{line.id} is named by no section')


def _csrf(html):
    m = re.search(r'name="csrf_token" value="([^"]+)"', html)
    return m.group(1) if m else ''


def _register(client, handle):
    page = client.get('/register').get_data(as_text=True)
    client.post('/register', data={'csrf_token': _csrf(page), 'email': f'{handle}@example.com', 'handle': handle,
                                   'password': 'password123', 'confirm_password': 'password123', 'age_confirm': '1'},
                follow_redirects=True)


def check_course_setting(A):
    from models.social import get_maths67_course, get_maths_course

    visitor = A.app.test_client()
    page = visitor.get('/topics').get_data(as_text=True)
    group = page[page.find('id="topics-eursc-maths67"'):]
    group = group[:group.find('</section>')]
    shown = set(re.findall(r'/topic/eursc/maths67/(\w+)', group))
    if 'Until you choose, you see the 5-period course.' not in group or any(
            M.lesson_meta(slug).course != '5p' for slug in shown):
        issue('learn page', f'no course question before a choice, or a 3P lesson shown under 5P: {sorted(shown)}')
    if visitor.post('/eursc/maths67/course', data={'csrf_token': _csrf(page), 'course': '7p'}).status_code != 400:
        issue('course', 'an unknown course is accepted')
    visitor.post('/eursc/maths67/course', data={'csrf_token': _csrf(page), 'course': '3p', 'next': '/topics'})
    page = visitor.get('/topics').get_data(as_text=True)
    group = page[page.find('id="topics-eursc-maths67"'):]
    group = group[:group.find('</section>')]
    if '/topic/eursc/maths67/fixture' not in group or '(3 periods)' not in group:
        issue('learn page', 'the 3P choice does not show the 3P lesson')
    if 'href="#topics-eursc-maths67"' not in page:
        issue('learn page', 'no subject link to the S6-S7 group')
    # the visitor's choice is kept for the new account; the S4/S5 course is untouched
    handle = 's67' + uuid.uuid4().hex[:8]
    _register(visitor, handle)
    with A.get_db() as conn:
        uid = conn.execute('SELECT id FROM users WHERE handle = ?', (handle,)).fetchone()[0]
        if get_maths67_course(conn, uid) != '3p' or get_maths_course(conn, uid) is not None:
            issue('course', f'after sign-up: S6-S7 {get_maths67_course(conn, uid)}, S4-S5 {get_maths_course(conn, uid)}')
    # the welcome track sets the S6-S7 course, not the S4-S5 one
    tracks = {track['key']: track for track in A._welcome_tracks()}
    if 'eursc_maths67_s6_3p' not in tracks or 'S6 Mathematics (3 periods)' not in tracks['eursc_maths67_s6_3p']['label']:
        issue('welcome', f'no eursc_maths67_s6_3p track: {sorted(k for k in tracks if "maths67" in k)}')
    other = A.app.test_client()
    second = 's67' + uuid.uuid4().hex[:8]
    _register(other, second)
    page = other.get('/welcome?step=level').get_data(as_text=True)
    other.post('/welcome/step', data={'csrf_token': _csrf(page), 'step': 'level', 'level': 'eursc_maths67_s6_3p'})
    with A.get_db() as conn:
        uid2 = conn.execute('SELECT id FROM users WHERE handle = ?', (second,)).fetchone()[0]
        if get_maths67_course(conn, uid2) != '3p' or get_maths_course(conn, uid2) is not None:
            issue('welcome', 'the S6-S7 track did not set the S6-S7 course alone')
    other.post('/logout', data={'csrf_token': _csrf(other.get('/').get_data(as_text=True))})
    with other.session_transaction() as sess:
        if 'eursc_maths67_course' in sess:
            issue('course', 'the S6-S7 course stays in the session after logout')


def check_practice(A, slug):
    from generators.shared.lesson_quiz import build_lesson_quiz, is_lesson_quiz_problem

    cfg = TOPICS['eursc']['maths67'][slug]
    quiz = build_lesson_quiz('eursc', 'maths67', slug, cfg, seed=7)
    # a question is multiple choice, or (since the generators' Phase 1, a lesson with kinds) a typed answer with a key
    if len(quiz) != 10 or any(not is_lesson_quiz_problem(p) for p in quiz):
        issue(f'quiz {slug}', f'{len(quiz)} questions, or one that cannot be graded')
    quick = {item.stem for item in B.BANKS[slug] if item.quick}
    if any(p['question'] in quick for p in quiz):
        issue(f'quiz {slug}', 'a Quick Check repeated in the Practice Quiz')
    client = A.app.test_client()
    if client.get(f'/lesson-quiz/eursc/maths67/{slug}', follow_redirects=True).status_code != 200:
        issue(f'quiz {slug}', 'no Practice Quiz page')
    if client.get(f'/?level=eursc&subject=maths67&topic={slug}').status_code != 200:
        issue(f'practice {slug}', 'no practice page')
    with A.app.test_request_context('/'):
        labels = [i['label'] for i in A._live_catalogue_topics() if i['subject'] == 'maths67' and i['topic'] == slug]
    lesson = M.lesson_meta(slug)
    if labels != [f"{cfg['name']} ({lesson.year.upper()} {lesson.course.upper()})"]:
        issue(f'set work {slug}', f'catalogue labels {labels}')


def check_assets():
    js = JS.read_text(encoding='utf-8')
    for needle in ('pauseAnimations', 'IntersectionObserver', 'prefers-reduced-motion', 'aria-pressed', 'data-note'):
        if needle not in js:
            issue('s67-lesson.js', f'no {needle}')
    css = CSS.read_text(encoding='utf-8')
    if CSS.stat().st_size > CSS_MAX:
        issue('s67-lesson.css', f'{CSS.stat().st_size} B, over {CSS_MAX}')
    for var in ('--paper', '--ink', '--accent', '--alt', '--good', '--warn', 'prefers-reduced-motion', '@media print'):
        if var not in css:
            issue('s67-lesson.css', f'no {var}')


def main():
    check_registry()
    for slug, items in B.BANKS.items():
        check_bank(slug, items)
    check_figures()
    check_assets()
    # the fixture, registered for this smoke only
    TOPICS['eursc'].setdefault('maths67', {})[M.FIXTURE.slug] = M.fixture_entry()
    validate_topic_registry()
    import app as A
    lessons = [M.FIXTURE.slug] + [slug for slug in TOPICS['eursc']['maths67'] if slug != M.FIXTURE.slug]
    for slug in lessons:
        check_lesson_page(A, slug)
        check_practice(A, slug)
    check_course_setting(A)
    for where, detail in ISSUES:
        print(f'FAIL {where}: {detail}')
    items = sum(len(v) for v in B.BANKS.values())
    print(f'{len(lessons)} lesson page(s) (the fixture included), {items} bank MCQs, '
          f'{len(list(FIGURES.glob("*.svg")))} figure(s)')
    if ISSUES:
        sys.exit(1)
    print('eursc maths S6-S7 lessons smoke: OK')


if __name__ == '__main__':
    main()
