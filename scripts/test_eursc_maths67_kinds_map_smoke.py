"""European School maths S6-S7: the kinds map covers every line and section, at the floors, without leaks.

Checks `generators/eursc/maths67_kinds_map.py` (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 0) for every lesson
of the years mapped so far:
* kind numbers K1, K2, ... in order without gaps, names unique, tiers and answer formats known;
* every section a kind cites exists in the lesson, and every section is practised by a kind or listed in SECTION_GAPS;
* every line a kind names resolves to a line the lesson teaches, uses, goes back over or cites in a section, of the
  lesson's own course (nothing leaks from 5P into 3P), and every line of the lesson is named by a kind or a slot;
* the floors: at least 5 kinds of its own per lesson; per band at least 3 kinds, 2 of them typed, and one concept kind
  at most;
* the first wave (WAVE1) holds kinds of the lesson, one per section: as many as the lesson has sections outside
  SECTION_GAPS, and every such section practised by one of them;
* every reused slot exists (an S4/S5 kind function with that number, or a GCSE function) and serves the tiers given;
* `docs/EURSC_MATHS_S6_S7_KINDS_MAP.md` is up to date.
"""
import importlib
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))

import eursc_maths67_kinds_map as MAP  # noqa: E402
from generators.eursc import maths67_kinds_map as KM  # noqa: E402
from generators.eursc import maths67_syllabus as SY  # noqa: E402

ISSUES = []
NAME = re.compile(r'^[a-z][a-z0-9_]*$')


def issue(where, detail):
    ISSUES.append((where, detail))


def check_numbers():
    numbers = [row[0] for slug in KM.KINDS for row in KM.KINDS[slug]]
    expected = [f'K{i}' for i in range(1, len(numbers) + 1)]
    if numbers != expected:
        first = next(i for i, (a, b) in enumerate(zip(numbers + [''], expected + [''])) if a != b)
        issue('KINDS', f'kind numbers not K1, K2, ... in order: {numbers[first] if first < len(numbers) else "end"} '
                       f'where {expected[first] if first < len(expected) else "nothing"} was expected')
    names = Counter(row[1] for slug in KM.KINDS for row in KM.KINDS[slug])
    for name, n in names.items():
        if n > 1:
            issue(name, f'name used by {n} kinds')
        if not NAME.match(name):
            issue(name, 'name is not a lower-case identifier')


def check_lessons():
    slugs = {lesson.slug for lesson in MAP.mapped_lessons()}
    for slug in set(KM.KINDS) | set(KM.REUSE) | set(KM.SECTION_GAPS) | set(KM.WAVE1):
        if slug not in MAP.LESSONS:
            issue(slug, 'not a lesson')
        elif slug not in slugs:
            issue(slug, f'its year is not in MAPPED_YEARS {KM.MAPPED_YEARS}')
    for slug in sorted(slugs):
        check_lesson(MAP.LESSONS[slug])


def check_lesson(lesson):
    slug = lesson.slug
    secs = MAP.sections(slug)
    rows = MAP.rows(slug)
    if not secs:
        issue(slug, 'no sections found in the template')
    covered, named = set(), set()
    for r in rows:
        where = f'{slug} {r["ref"]}'
        if not r['tiers'] or any(t not in KM.TIERS for t in r['tiers']) or r['tiers'] != ''.join(
                t for t in 'fid' if t in r['tiers']):
            issue(where, f'tiers {r["tiers"]!r} are not a run of f, i, d')
        if r['answer'] not in KM.ANSWERS:
            issue(where, f'unknown answer format {r["answer"]!r}')
        if not r['sections']:
            issue(where, 'cites no section')
        for n in r['sections']:
            if n not in secs:
                issue(where, f'section {n} is not in the lesson')
            covered.add(n)
        if not r['lines']:
            issue(where, 'names no line')
        for short in r['lines']:
            lid = MAP.resolve(slug, short)
            if lid is None:
                issue(where, f'line {short} is not one the lesson teaches, uses, reviews or cites')
                continue
            if not lid.startswith(lesson.course + '.'):
                issue(where, f'line {lid} is of another course')
            named.add(lid)
        what = r['what']
        if not what or what.endswith('.') or any(c in what for c in '*`') or re.search(r'</?[a-z]', what):
            issue(where, 'the description is empty, ends with a full stop, or carries markup')
    gaps = KM.SECTION_GAPS.get(slug, {})
    for n in sorted(set(secs) - covered - set(gaps)):
        issue(slug, f'section {n} ({secs[n][0]}) is practised by no kind and not listed in SECTION_GAPS')
    for line in SY.lines_for(slug):
        if line.id not in named:
            issue(slug, f'line {line.id} is named by no kind or slot')
    first = KM.WAVE1.get(slug, ())
    own_refs = {r['ref'] for r in rows if not r['reuse']}
    for k in first:
        if k not in own_refs:
            issue(slug, f'first wave names {k}, which is not a kind of this lesson')
    # a section in SECTION_GAPS (since 2026-12: a lesson's "What is …?" section) has no kind, so no first-wave kind
    practised = [n for n in secs if n not in gaps]
    if len(first) != len(set(first)) or len(first) != len(practised):
        issue(slug, f'first wave has {len(first)} kinds for {len(practised)} sections (one per section not in SECTION_GAPS)')
    first_secs = {n for r in rows if r['ref'] in first for n in r['sections']}
    for n in sorted(set(practised) - first_secs):
        issue(slug, f'section {n} has no first-wave kind')
    own = [r for r in rows if not r['reuse']]
    if len(own) < KM.FLOOR_LESSON:
        issue(slug, f'{len(own)} kinds of its own, under the floor of {KM.FLOOR_LESSON}')
    for t, (total, typed, concept) in MAP.band_counts(slug).items():
        if total < KM.FLOOR_BAND:
            issue(slug, f'band {t}: {total} kinds, under the floor of {KM.FLOOR_BAND}')
        if typed < KM.FLOOR_TYPED:
            issue(slug, f'band {t}: {typed} typed kinds, under the floor of {KM.FLOOR_TYPED}')
        if concept > 1:
            issue(slug, f'band {t}: {concept} concept kinds, more than one')


def check_reuse():
    from generators.eursc import maths_kinds as MK
    eursc = {}
    for kind in MK.all_kinds():
        eursc.setdefault((kind.n, kind.name), set()).update(kind.tiers)
    for slug, reused in KM.REUSE.items():
        for ref, _secs, _lines, tiers, _answer, _what, _wording in reused:
            where = f'{slug} {ref}'
            source, _, path = ref.partition(':')
            if source == 'eursc':
                n, _, name = path.partition('/')
                served = eursc.get((n, name))
                if served is None:
                    issue(where, 'no S4/S5 kind function with that number and name')
                elif any(KM.TIERS[t] not in served for t in tiers):
                    issue(where, f'the slot does not serve tiers {tiers}')
            elif source == 'gcse':
                module, _, name = path.partition('/')
                try:
                    mod = importlib.import_module(f'generators.gcse.{module}')
                except ImportError:
                    issue(where, f'no GCSE module {module}')
                    continue
                if not callable(getattr(mod, name, None)):
                    issue(where, f'no function {name} in generators.gcse.{module}')
            else:
                issue(where, 'reference is not eursc:N../fn or gcse:module/fn')


def check_doc():
    if not MAP.DOC.exists() or MAP.DOC.read_text(encoding='utf-8') != MAP.render():
        issue(str(MAP.DOC.relative_to(ROOT)), 'out of date: run scripts/eursc_maths67_kinds_map.py')


def main():
    check_numbers()
    check_lessons()
    check_reuse()
    check_doc()
    for where, detail in ISSUES:
        print(f'FAIL {where}: {detail}')
    lessons = MAP.mapped_lessons()
    kinds = sum(len(KM.KINDS.get(lesson.slug, ())) for lesson in lessons)
    reuse = sum(len(KM.REUSE.get(lesson.slug, ())) for lesson in lessons)
    print(f'{len(lessons)} lessons mapped ({", ".join(KM.MAPPED_YEARS)}), {kinds} kinds, {reuse} reused slots')
    if ISSUES:
        sys.exit(1)
    print('eursc maths S6-S7 kinds map smoke: OK')


if __name__ == '__main__':
    main()
