"""European School maths S6-S7: the syllabus map and the lesson list hold together.

Checks `generators/eursc/maths67_syllabus.py` (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, sections 13 and 16): every
syllabus line has an id of the right form, numbered without gaps, and exactly one lesson that teaches it, of its own
course, year and domain; every lesson teaches or uses at least one line (a review lesson goes back over the earlier
year's); the lessons of a course and year are listed together, each course's slugs carry its prefix; the sheets'
routes name lessons and lines that exist, send every part somewhere, and give each lesson at most one sheet.
"""
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from generators.eursc import maths67_syllabus as SY  # noqa: E402

ID = re.compile(r'^(3p|5p)\.(s6|s7)\.(AL|AN|GE|SP)(\d\d)$')
MODES = {'core', 'tech', 'explore'}
ISSUES = []


def issue(where, detail):
    ISSUES.append((where, detail))


def check_lines():
    ids = Counter(line.id for line in SY.LINES)
    for lid, n in ids.items():
        if n > 1:
            issue(lid, f'used {n} times')
    lessons = {lesson.slug: lesson for lesson in SY.LESSONS}
    numbers = defaultdict(list)
    for line in SY.LINES:
        m = ID.match(line.id)
        if not m:
            issue(line.id, 'id is not <course>.<year>.<domain><nn>')
            continue
        course, year, domain, nn = m.groups()
        numbers[(course, year, domain)].append(int(nn))
        lesson = lessons.get(line.lesson)
        if lesson is None:
            issue(line.id, f'no lesson {line.lesson}')
        elif (lesson.course, lesson.year) != (course, year):
            issue(line.id, f'taught in {line.lesson}, a {lesson.course} {lesson.year} lesson')
        if line.mode not in MODES:
            issue(line.id, f'mode {line.mode!r}')
        if not line.text.strip() or not line.block.strip():
            issue(line.id, 'no text or block')
    for key, nums in numbers.items():
        if nums != list(range(1, len(nums) + 1)):
            issue('.'.join(key), f'numbered {nums}, not 1 to {len(nums)} in order')
    # 3P has no algebra or geometry; 5P has all four domains in each year
    for course, year, domain in numbers:
        if course == '3p' and domain in ('AL', 'GE'):
            issue(f'{course}.{year}.{domain}', 'the 3-period syllabus has no such domain')
    for year in SY.YEARS:
        for domain in SY.DOMAINS:
            if ('5p', year, domain) not in numbers:
                issue(f'5p.{year}.{domain}', 'no line')


def check_lessons():
    slugs = Counter(lesson.slug for lesson in SY.LESSONS)
    for slug, n in slugs.items():
        if n > 1:
            issue(slug, f'listed {n} times')
    taught = Counter(line.lesson for line in SY.LINES)
    seen, last = set(), None
    prefixes = {(lesson.course, lesson.year): f'{lesson.course}.{lesson.year}.' for lesson in SY.LESSONS}
    ids = {line.id for line in SY.LINES}
    for slug, also in SY.ALSO.items():
        lesson = next((x for x in SY.LESSONS if x.slug == slug), None)
        if lesson is None:
            issue(slug, 'ALSO names a lesson that is not in the plan')
            continue
        for lid in also:
            if lid not in ids or not lid.startswith(prefixes[(lesson.course, lesson.year)]):
                issue(slug, f'also uses {lid}, not a line of its course and year')
            elif lid in SY.TEACHES.get(slug, ()):
                issue(slug, f'teaches and also uses {lid}')
    for slug, review in SY.REVIEW.items():
        lesson = next((x for x in SY.LESSONS if x.slug == slug), None)
        if lesson is None or lesson.year != 's7':
            issue(slug, 'a review lesson that is not an S7 lesson of the plan')
            continue
        for lid in review.split():
            if lid not in ids or not lid.startswith(f'{lesson.course}.s6.'):
                issue(slug, f'reviews {lid}, not an S6 line of its course')
    for lesson in SY.LESSONS:
        key = (lesson.course, lesson.year)
        if key != last:
            if key in seen:
                issue(lesson.slug, f'{lesson.course} {lesson.year} lessons are not listed together')
            seen.add(key)
            last = key
        if not lesson.slug.startswith(lesson.course + '_'):
            issue(lesson.slug, f'a {lesson.course} lesson without the {lesson.course}_ prefix')
        if lesson.domain not in SY.DOMAINS:
            issue(lesson.slug, f'domain {lesson.domain!r}')
        if not taught[lesson.slug] and not SY.ALSO.get(lesson.slug) and not SY.REVIEW.get(lesson.slug):
            issue(lesson.slug, 'teaches and uses no syllabus line')
        domains = {line.id.split('.')[2][:2] for line in SY.lines_for(lesson.slug)}
        if domains and domains != {lesson.domain}:
            issue(lesson.slug, f'domain {lesson.domain}, lines from {sorted(domains)}')
    for course in SY.COURSES:
        for year in SY.YEARS:
            if not SY.lessons_for(course, year):
                issue(f'{course} {year}', 'no lesson')


def check_sheets():
    lessons = {lesson.slug: lesson for lesson in SY.LESSONS}
    ids = {line.id for line in SY.LINES}
    homes = Counter()
    for sheet in SY.SHEETS:
        if sheet.kind not in ('sheet', 'solutions', 'lesson'):
            issue(sheet.name, f'kind {sheet.kind!r}')
        if not re.fullmatch(r'[0-9a-f]{64}', sheet.sha256) or sheet.size <= 0:
            issue(sheet.name, 'no SHA-256 or size')
        if sheet.kind == 'solutions':
            if sheet.routes or sheet.held:
                issue(sheet.name, 'a solutions sheet routes parts: its solutions follow their questions')
            continue
        if sheet.name in SY.SUPERSEDED:
            if sheet.routes or sheet.held:
                issue(sheet.name, 'a superseded sheet still routes parts')
            continue
        if sheet.kind == 'lesson' and not sheet.routes:
            issue(sheet.name, 'an interactive sheet routed to no lesson')
        seen = {'ideas': [], 'questions': []}
        for slug, route in list(sheet.routes.items()) + list(sheet.held.items()):
            homes[slug] += 1
            lesson = lessons.get(slug)
            if lesson is None:
                issue(sheet.name, f'routed to {slug}, which is not a lesson')
            elif (lesson.course, lesson.year) != (sheet.course, sheet.year):
                issue(sheet.name, f'a {sheet.course} {sheet.year} sheet routed to {slug}')
            if not isinstance(route, SY.Route) or not all(isinstance(v, int) for v in route.ideas + route.questions):
                issue(sheet.name, f'the route to {slug} is not a Route of numbers')
                continue
            if not route.ideas and not route.questions:
                issue(sheet.name, f'the route to {slug} sends nothing')
            seen['ideas'] += route.ideas
            seen['questions'] += route.questions
            for ref in re.findall(r'\b(?:3p|5p)\.s[67]\.[A-Z]{2}\d\d\b', route.note):
                if ref not in ids:
                    issue(sheet.name, f'the route to {slug} names {ref}, which is not a line')
        for what, numbers in seen.items():
            if len(numbers) != len(set(numbers)):
                issue(sheet.name, f'{what} routed twice: {sorted(n for n in set(numbers) if numbers.count(n) > 1)}')
            if numbers and sorted(set(numbers)) != list(range(1, max(numbers) + 1)):
                issue(sheet.name, f'{what} {sorted(set(numbers))} leave a gap: every part goes to a lesson')
        if sheet.kind == 'sheet' and SY.solutions_for(sheet) is None:
            issue(sheet.name, 'a sheet without its solutions')
    # one lesson per sheet (D3 as revised on 2026-11-28)
    for slug, n in homes.items():
        if n > 1:
            issue(slug, f'{n} sheets routed to one lesson')
    for name, by in SY.SUPERSEDED.items():
        if not any(s.name == name for s in SY.SHEETS):
            issue(name, 'superseded, but not in the manifest')
        for other in re.findall(r'[\w]+\.html', by):
            if not any(s.name == other for s in SY.SHEETS):
                issue(name, f'superseded by {other}, which is not in the manifest')
    pairs = Counter((s.name.replace('_Solutions', ''), s.kind) for s in SY.SHEETS if s.kind != 'lesson')
    for (name, kind), n in pairs.items():
        other = 'solutions' if kind == 'sheet' else 'sheet'
        if (name, other) not in pairs:
            issue(name, f'a {kind} without its {other}')


def main():
    check_lines()
    check_lessons()
    check_sheets()
    for where, detail in ISSUES:
        print(f'FAIL {where}: {detail}')
    per = Counter(line.id[:5] for line in SY.LINES)
    lessons = Counter(f'{lesson.course}.{lesson.year}' for lesson in SY.LESSONS)
    with_sheet = {slug for sheet in SY.SHEETS for slug in list(sheet.routes) + list(sheet.held)}
    print(f'{len(with_sheet)} lessons with a sheet, {len(SY.LESSONS) - len(with_sheet)} to write')
    print(f'{len(SY.LINES)} syllabus lines, {len(SY.LESSONS)} lessons, {len(SY.SHEETS)} sheet files; '
          + '; '.join(f'{k}: {per[k]} lines, {lessons[k]} lessons' for k in sorted(per)))
    if ISSUES:
        sys.exit(1)
    print('eursc maths S6-S7 syllabus smoke: OK')


if __name__ == '__main__':
    main()
