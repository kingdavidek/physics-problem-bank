"""Write the readable kinds map of European School maths S6-S7 (generators plan, Phase 0).

Reads `generators/eursc/maths67_kinds_map.py`, resolves each kind's sections and syllabus lines against the lessons,
and writes `docs/EURSC_MATHS_S6_S7_KINDS_MAP.md`. `--check` only compares: it exits 1 when the file is out of date.
`scripts/test_eursc_maths67_kinds_map_smoke.py` imports the helpers below.

    python scripts/eursc_maths67_kinds_map.py [--check]
"""
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from generators.eursc import maths67_kinds_map as KM  # noqa: E402
from generators.eursc import maths67_syllabus as SY  # noqa: E402

DOC = ROOT / 'docs' / 'EURSC_MATHS_S6_S7_KINDS_MAP.md'
IDEA = re.compile(r'S\.idea\((\d+),\s*"([^"]*)",\s*syllabus="([^"]*)"')
LESSONS = {lesson.slug: lesson for lesson in SY.LESSONS}


def sections(slug):
    """{number: (title, cited line ids)} of a lesson's key-idea sections."""
    text = (ROOT / 'templates' / 'eursc_maths67' / f'{slug}.html').read_text(encoding='utf-8')
    return {int(n): (title, tuple(cited.split())) for n, title, cited in IDEA.findall(text)}


def known_lines(slug):
    """The lines a kind of this lesson may name: the lesson's own, then those its sections cite."""
    ids = [line.id for line in SY.lines_for(slug)]
    for _title, cited in sections(slug).values():
        ids += [lid for lid in cited if lid not in ids]
    return ids


def resolve(slug, short):
    """The full id of a short line id (`AN06`) for a lesson, or None when it names no line the lesson may use."""
    found = [lid for lid in known_lines(slug) if lid == short or lid.endswith('.' + short)]
    return found[0] if len(found) == 1 else None


def rows(slug):
    """The lesson's kinds and reused slots as dicts, kinds first."""
    out = []
    first = set(KM.WAVE1.get(slug, ()))
    for k, name, secs, lines, tiers, answer, what in KM.KINDS.get(slug, ()):
        out.append(dict(ref=k, name=name, sections=secs, lines=lines.split(), tiers=tiers, answer=answer, what=what,
                        reuse=False, wording='', wave=1 if k in first else 2))
    for ref, secs, lines, tiers, answer, what, wording in KM.REUSE.get(slug, ()):
        out.append(dict(ref=ref, name=ref.split('/')[-1], sections=secs, lines=lines.split(), tiers=tiers,
                        answer=answer, what=what, reuse=True, wording=wording, wave=1))
    return out


def mapped_lessons():
    return [lesson for lesson in SY.LESSONS if lesson.year in KM.MAPPED_YEARS]


def band_counts(slug, wave=2):
    """{tier letter: (kinds, typed kinds, concept kinds)} with the reused slots counted; wave=1 counts the first
    wave only."""
    out = {}
    for t in 'fid':
        band = [r for r in rows(slug) if t in r['tiers'] and r['wave'] <= wave]
        out[t] = (len(band), sum(r['answer'] in KM.TYPED for r in band), sum(r['answer'] == 'concept' for r in band))
    return out


def _short(lid):
    return lid.split('.', 2)[2] if lid.count('.') == 2 else lid


def render():
    out = ['# European School mathematics, S6 and S7: the kinds map (Phase 0)', '',
           'Written by `scripts/eursc_maths67_kinds_map.py` from `generators/eursc/maths67_kinds_map.py`; do not edit by '
           'hand. Plan: `docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md` (decisions G1 to G8; the S7 map in section 6, the S6 '
           'map in section 11). '
           f'Mapped so far: {", ".join(y.upper() for y in KM.MAPPED_YEARS)}.', '',
           'Each lesson gets numbered question kinds (K1, K2, ...), each written for one or more syllabus lines and for '
           'the sections of the lesson it practises, at the tiers it serves (f foundational, i intermediate, '
           'd difficult). Reused GCSE and S4/S5 slots are listed under their lesson. The lesson\'s bank stays in the '
           'practice pool beside them (G6).', '',
           'The **first wave** (column 1) is one kind per section, built first; the kinds marked 2 follow '
           '(David, 2026-12-02, for S7; the same rule for S6). Reused slots join with the first wave.', '',
           '## Answer formats', '', '| Code | The pupil gives | Checker |', '|---|---|---|']
    for code, (text, checker) in KM.ANSWERS.items():
        out.append(f'| `{code}` | {text} | {checker} |')
    out += ['', '## Totals', '',
            '| Course and year | Lessons | Kinds | First wave | Typed | Multiple choice | Reused slots |',
            '|---|---|---|---|---|---|---|']
    for course in SY.COURSES[::-1]:
        for year in KM.MAPPED_YEARS:
            lessons = SY.lessons_for(course, year)
            kinds = [r for lesson in lessons for r in rows(lesson.slug) if not r['reuse']]
            reuse = [r for lesson in lessons for r in rows(lesson.slug) if r['reuse']]
            typed = sum(r['answer'] in KM.TYPED for r in kinds)
            first = sum(r['wave'] == 1 for r in kinds)
            out.append(f'| {year.upper()} {course.upper()} | {len(lessons)} | {len(kinds)} | {first} | {typed} | '
                       f'{len(kinds) - typed} | {len(reuse)} |')
    answers = Counter(r['answer'] for lesson in mapped_lessons() for r in rows(lesson.slug))
    out += ['', 'By answer format: ' + ', '.join(f'`{a}` {answers[a]}' for a in KM.ANSWERS if answers[a]) + '.', '']
    for course in SY.COURSES[::-1]:
        for year in KM.MAPPED_YEARS:
            out += [f'## {year.upper()} {course.upper()}', '']
            for lesson in SY.lessons_for(course, year):
                out += _lesson(lesson)
    return '\n'.join(out).rstrip() + '\n'


def _lesson(lesson):
    secs = sections(lesson.slug)
    bands = band_counts(lesson.slug)
    first = band_counts(lesson.slug, wave=1)
    out = [f'### `{lesson.slug}`: {lesson.title}', '',
           'Lines: ' + '; '.join(f'{_short(line.id)} {line.text}' for line in SY.lines_for(lesson.slug)) + '.', '',
           'Sections: ' + '; '.join(f'{n} {title}' for n, (title, _c) in sorted(secs.items())) + '.', '',
           'Bands (kinds, of which typed): ' + ', '.join(f'{t} {bands[t][0]} ({bands[t][1]})' for t in 'fid')
           + '; first wave ' + ', '.join(f'{t} {first[t][0]} ({first[t][1]})' for t in 'fid') + '.',
           '', '| Kind | Wave | Sections | Lines | Tiers | Answer | The question |', '|---|---|---|---|---|---|---|']
    for r in rows(lesson.slug):
        ref = f'reused `{r["ref"]}`' if r['reuse'] else f'{r["ref"]} `{r["name"]}`'
        what = r['what'] + (f' (wording: {r["wording"]})' if r['reuse'] and r['wording'] != 'none' else '')
        out.append(f'| {ref} | {r["wave"]} | {", ".join(map(str, r["sections"]))} | {" ".join(r["lines"])} | '
                   f'{r["tiers"]} | `{r["answer"]}` | {what} |')
    gaps = KM.SECTION_GAPS.get(lesson.slug, {})
    for n, why in sorted(gaps.items()):
        out.append(f'\nSection {n} has no kind: {why}')
    return out + ['']


def main():
    text = render()
    if '--check' in sys.argv:
        if not DOC.exists() or DOC.read_text(encoding='utf-8') != text:
            print(f'{DOC.relative_to(ROOT)} is out of date: run scripts/eursc_maths67_kinds_map.py')
            sys.exit(1)
        print(f'{DOC.relative_to(ROOT)} is up to date')
        return
    DOC.write_text(text, encoding='utf-8')
    print(f'wrote {DOC.relative_to(ROOT)} ({len(text.splitlines())} lines)')


if __name__ == '__main__':
    main()
