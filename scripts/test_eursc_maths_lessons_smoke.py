"""European School maths lessons (docs/EURSC_MATHS_S4_S5_PLAN.md, Phase 5): one lesson page per topic.

Run: python scripts/test_eursc_maths_lessons_smoke.py

1. Files: every registered European School maths topic has ``templates/eursc_maths_<slug>_lesson.html`` and no lesson
   names a topic that is not registered. Each extends base.html, uses the shared parts of
   ``templates/partials/eursc_maths_lesson.html`` (hero, practise) and has no inline style.
2. Syllabus: every lesson section names the syllabus lines it teaches (``data-syllabus``); together they cover every
   line of the topic in both courses, and name no other line. A section that one course only studies says so
   (``data-course`` and ``only()``), and holds only that course's lines.
3. Quick Checks: every section has at least one; each has the letters A to D in order, four distinct non-empty
   options, a ``data-correct`` letter among them and no length give-away; the keys are spread over the letters.
4. Text: no GCSE wording (``conventions.SCAN``), no talk about the lesson itself, balanced ``\\(`` and ``\\)``.
5. Pages: for a 4P pupil and a 6P pupil, the lesson renders with the course switch, its Quick Checks, the practice
   quiz and practise links, and marks the other course's sections.
"""
import os
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
os.environ['PB_TESTING'] = '1'
os.environ.setdefault('CORS_ORIGINS', 'https://app.example.com')
os.environ.setdefault('PB_DB_PATH', str(Path(tempfile.mkdtemp(prefix='pb_eursc_lessons_')) / 'smoke.db'))

from generators.eursc import maths_syllabus as SY  # noqa: E402
from generators.shared import conventions  # noqa: E402

ISSUES = []
TEMPLATES = ROOT / 'templates'
SECTION_RE = re.compile(r'<details class="lesson-section"([^>]*)>(.*?)</details>', re.S)
ATTR_RE = re.compile(r'data-(syllabus|course)="([^"]*)"')
BLOCK_RE = re.compile(r'<div class="mcq-inline" data-correct="([A-D])">(.*?)<p class="mcq-feedback"></p>', re.S)
BTN_RE = re.compile(r'<button class="btn mcq-btn" data-letter="([A-D])">(.*?)</button>', re.S)
META_RE = re.compile(r'\b(in|of) this (lesson|page|course|topic)\b|\bthis lesson\b|\byour teacher\b|\bin class\b|'
                     r'\bthe syllabus (says|asks|names)\b', re.I)


def issue(check, where, detail):
    ISSUES.append((check, where, detail))


def _text(src):
    src = re.sub(r'<script.*?</script>', ' ', src, flags=re.S)
    src = re.sub(r'{#.*?#}', ' ', src, flags=re.S)
    src = re.sub(r'{%.*?%}|{{.*?}}', ' ', src, flags=re.S)
    src = re.sub(r'<svg.*?</svg>', ' ', src, flags=re.S)
    return re.sub(r'<[^>]+>', ' ', src)


def _lines(slug):
    return {ln['id']: ln for ln in SY.LINES if ln['topic'] == slug}


def check_files(topics):
    for slug in topics:
        path = TEMPLATES / f'eursc_maths_{slug}_lesson.html'
        if not path.exists():
            issue('files', slug, 'no lesson page')
    for path in TEMPLATES.glob('eursc_maths_*_lesson.html'):
        slug = path.name[len('eursc_maths_'):-len('_lesson.html')]
        if slug not in topics:
            issue('files', path.name, 'names a topic that is not registered')


def check_source(slug):
    path = TEMPLATES / f'eursc_maths_{slug}_lesson.html'
    src = path.read_text(encoding='utf-8')
    where = path.name
    for needle in ('{% extends "base.html" %}', 'import "partials/eursc_maths_lesson.html" as L with context',
                   'class="lesson-shell"', 'L.hero(', 'L.practise()'):
        if needle not in src:
            issue('files', where, f'missing {needle!r}')
    if re.search(r'\sstyle="|<style', src):
        issue('files', where, 'inline style')
    lines = _lines(slug)
    covered = set()
    sections = SECTION_RE.findall(src)
    if len(sections) < 3:
        issue('sections', where, f'{len(sections)} sections')
    letters = Counter()
    for attrs, body in sections:
        a = dict(ATTR_RE.findall(attrs))
        ids = a.get('syllabus', '').split()
        title = re.sub(r'\s+', ' ', _text(body.split('</summary>')[0])).strip()[:50]
        if not ids:
            issue('syllabus', where, f'section {title!r} names no syllabus line')
        for lid in ids:
            if lid not in lines:
                issue('syllabus', where, f'section {title!r} names {lid}, not a line of {slug}')
            covered.add(lid)
        only = a.get('course')
        if only:
            if f"L.only('{only}')" not in body:
                issue('syllabus', where, f'section {title!r} is {only} only but does not say so')
            for lid in ids:
                if lid in lines and lines[lid]['course'] != only:
                    issue('syllabus', where, f'section {title!r} is {only} only but teaches {lid}')
        blocks = BLOCK_RE.findall(body)
        if not blocks:
            issue('quickcheck', where, f'section {title!r} has no Quick Check')
        for correct, block in blocks:
            buttons = BTN_RE.findall(block)
            texts = [re.sub(r'\s+', ' ', t).strip() for _, t in buttons]
            if [b for b, _ in buttons] != ['A', 'B', 'C', 'D']:
                issue('quickcheck', where, f'{title!r}: letters {[b for b, _ in buttons]}')
                continue
            if not all(texts) or len({t.lower() for t in texts}) != 4:
                issue('quickcheck', where, f'{title!r}: options {texts}')
            key = texts['ABCD'.index(correct)]
            longest_wrong = max(len(t) for t in texts if t != key)
            if len(key) > 2.5 * longest_wrong and len(key) - longest_wrong > 25:
                issue('quickcheck', where, f'{title!r}: the key {key!r} is much the longest option')
            letters[correct] += 1
    for lid in sorted(set(lines) - covered):
        issue('syllabus', where, f'{lid} ({lines[lid]["text"][:60]}) is taught by no section')
    total = sum(letters.values())
    if total >= 4 and (max(letters.values()) > max(2, round(0.5 * total)) or len(letters) < 3):
        issue('quickcheck', where, f'keys bunched on one letter: {dict(letters)}')
    text = _text(src)
    hit = conventions.SCAN.search(text)
    if hit:
        issue('wording', where, f'GCSE wording {hit.group(0)!r}')
    hit = META_RE.search(text)
    if hit:
        issue('wording', where, f'talks about itself: {hit.group(0)!r}')
    if src.count('\\(') != src.count('\\)'):
        issue('wording', where, f"{src.count(chr(92) + '(')} \\( against {src.count(chr(92) + ')')} \\)")
    return src, total


def _csrf(html):
    m = re.search(r'name="csrf_token" value="([^"]+)"', html)
    return m.group(1) if m else ''


def check_pages(topics):
    import app as A
    for course in ('4p', '6p'):
        client = A.app.test_client()
        page = client.get('/topics').get_data(as_text=True)
        client.post('/eursc/maths/course', data={'csrf_token': _csrf(page), 'course': course, 'next': '/topics'})
        for slug, cfg in topics.items():
            if not (TEMPLATES / f'eursc_maths_{slug}_lesson.html').exists():
                continue                        # reported by check_files
            where = f'{course} /topic/eursc/maths/{slug}'
            r = client.get(f'/topic/eursc/maths/{slug}')
            if r.status_code != 200:
                issue('page', where, f'status {r.status_code}')
                continue
            html = r.get_data(as_text=True)
            src = (TEMPLATES / f'eursc_maths_{slug}_lesson.html').read_text(encoding='utf-8')
            shell = html[html.find('class="lesson-shell"'):]
            if 'class="lesson-shell"' not in html or 'maths-course-switch' not in html:
                issue('page', where, 'no lesson shell or no course switch')
            if html.count('mcq-inline') != src.count('class="mcq-inline"'):
                issue('page', where, 'the Quick Checks do not all render')
            if f'/lesson-quiz/eursc/maths/{slug}' not in html or f'topic={slug}' not in html:
                issue('page', where, 'no practice quiz or practise link')
            others = [c for c in re.findall(r'data-course="(4p|6p)"', src) if c != course]
            if course in cfg['courses'] and shell.count(' course only.</p>') != len(others):
                issue('page', where, f"{len(others)} sections of the other course, {shell.count(' course only.</p>')} marked")
            if course not in cfg['courses'] and 'This topic is in the' not in shell:
                issue('page', where, 'the other course\'s topic is not marked')
            hit = conventions.SCAN.search(re.sub(r'<[^>]+>', ' ', shell))
            if hit:
                issue('wording', where, f'GCSE wording {hit.group(0)!r} on the page')


def main():
    from topic_registry import TOPICS
    topics = TOPICS['eursc']['maths']
    check_files(topics)
    checks = 0
    for slug in topics:
        if (TEMPLATES / f'eursc_maths_{slug}_lesson.html').exists():
            checks += check_source(slug)[1]
    check_pages(topics)
    by = Counter(c for c, _, _ in ISSUES)
    for check, where, detail in ISSUES[:60]:
        print(f'FAIL [{check}] {where}: {detail}')
    if ISSUES:
        print('issues by check:', dict(by))
        sys.exit(1)
    print(f'eursc maths lessons smoke: OK ({len(topics)} lessons, {checks} Quick Checks, both courses rendered)')


if __name__ == '__main__':
    main()
