"""Translate revision sheets into draft S6-S7 lessons (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, sections 4 and 16).

    python scripts/eursc_maths67_import.py SHEET.html [SHEET_Solutions.html] [--lesson SLUG] [--out DIR]
                                           [--no-round-trip] [--force]
    python scripts/eursc_maths67_import.py --all FOLDER [--only TEXT] [--no-round-trip]

A sheet is found in the manifest (`generators/eursc/maths67_syllabus.py`, SHEETS) by its SHA-256, and its routes
decide which lesson each key idea and question goes to. `--lesson` sends everything to one lesson instead (for a sheet
not yet in the manifest). An interactive (v2) sheet holds its own solutions; a first-example sheet comes with its
solutions sheet. `--all` translates every sheet in a folder and its subfolders (`--only` keeps the file names that
contain TEXT) and writes `summary.md` beside the drafts.

The drafts go to `Claude outputs/eursc_maths67_import/<sheet>/` (with --all, `.../<subfolder>/<sheet>/`) unless
`--out` says otherwise, laid out as in the repo:

    templates/eursc_maths67/<lesson>.html        the draft page, in the lesson format
    templates/eursc_maths67/figures/<name>.svg   each saved drawing, slimmed
    static/js/s67/<sheet>.js                     the sheet's graphs, ported (v2)
    <lesson>_bank_stubs.py                       MCQ stubs for the bank
    formulas.json                                every formula's TeX and its round-trip result
    report.md                                    what the authoring pass needs to know

Every formula is typeset again by MathJax 3.2.2 in Node (`npm install mathjax-full@3.2.2` in ~/mjnode, or set
S67_MATHJAX); `--no-round-trip` skips that, and the report then says the maths is unchecked. The run stops, writing
only the report, when the sheet holds something the reader does not recognise; `--force` writes the drafts anyway.
Exit status: 0 clean, 1 drafts written with points to check, 2 stopped.
"""
from __future__ import annotations

import argparse
import datetime
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))

from generators.eursc import maths67_syllabus as SY  # noqa: E402
from s67_import import draft, figures, graphs, mathml, sheet  # noqa: E402

CSS = ROOT / 'static' / 'css' / 's67-lesson.css'
FIGURE_MAX = 60_000
PAGE_MAX = 200_000
DEFAULT_OUT = ROOT / 'Claude outputs' / 'eursc_maths67_import'


def find_routes(pair, lesson=None):
    """(routes {slug: draft.Route}, the manifest entry or None, notes)."""
    notes = []
    entry = SY.sheet_by_hash(pair.sheet.sha256)
    if entry is None:
        named = next((s for s in SY.SHEETS if s.name == pair.sheet.path.name), None)
        if named is not None:
            notes.append(f'{pair.sheet.path.name} is in the manifest under its name, but its SHA-256 differs: '
                         'this is not the file the manifest records')
    elif entry.kind == 'solutions':
        notes.append(f'{pair.sheet.path.name} is a solutions sheet in the manifest; give the sheet first')
        entry = None
    if entry is not None and entry.kind == 'sheet':
        sol = SY.solutions_for(entry)
        if sol is None or sol.sha256 != pair.solutions.sha256:
            notes.append(f'{pair.solutions.path.name} is not the solutions sheet the manifest pairs with {entry.name}')
    if entry is not None:
        if (entry.course, entry.year) != (pair.course, pair.year):
            notes.append(f'the manifest says {entry.course} {entry.year}, the sheet\'s header {pair.course} {pair.year}')
    if lesson:
        meta = next((x for x in SY.LESSONS if x.slug == lesson), None)
        if meta is None:
            raise SystemExit(f'{lesson} is not a lesson of the map (generators/eursc/maths67_syllabus.py)')
        if (meta.course, meta.year) != (pair.course, pair.year):
            notes.append(f'{lesson} is a {meta.course} {meta.year} lesson; the sheet is {pair.course} {pair.year}')
        return {lesson: draft.Route(tuple(i.number for i in pair.ideas), tuple(q.number for q in pair.questions))}, \
            entry, notes
    if entry is None:
        raise SystemExit(f'{pair.sheet.path.name} (SHA-256 {pair.sheet.sha256[:12]}…, {pair.sheet.size} bytes) is not '
                         'in the manifest. Add the pair to SHEETS with its routes, or pass --lesson SLUG.')
    routes = {slug: draft.Route(r.ideas, r.questions, False, r.note) for slug, r in entry.routes.items()}
    routes.update({slug: draft.Route(r.ideas, r.questions, True, r.note) for slug, r in entry.held.items()})
    return routes, entry, notes


def check_routes(pair, routes):
    notes = []
    ideas = Counter(n for r in routes.values() for n in r.ideas)
    asked = Counter(n for r in routes.values() for n in r.questions)
    for i in pair.ideas:
        if not ideas[i.number]:
            notes.append(f'key idea {i.number} is routed to no lesson')
    for q in pair.questions:
        if not asked[q.number]:
            notes.append(f'question {q.number} is routed to no lesson')
    for n in sorted(set(ideas) - {i.number for i in pair.ideas}):
        notes.append(f'the routes name key idea {n}, which the sheet does not have')
    for n in sorted(set(asked) - {q.number for q in pair.questions}):
        notes.append(f'the routes name question {n}, which the sheet does not have')
    return notes


def check_template(build, out_dir, slug):
    """The draft must at least compile as a Jinja template against the repo's partials."""
    try:
        import jinja2
    except ImportError:
        return ['jinja2 is not installed: the draft was not compiled']
    env = jinja2.Environment(loader=jinja2.FileSystemLoader([str(out_dir / 'templates'), str(ROOT / 'templates')]))
    try:
        env.get_template(f'eursc_maths67/{slug}.html')
    except jinja2.TemplateError as err:
        return [f'{slug}: the draft does not compile: {err}']
    template = build.lessons[slug].template
    missing = [name for name in re.findall(r"include 'eursc_maths67/figures/([\w-]+)\.svg'", template)
               + re.findall(r'figure_name="([\w-]+)"', template)
               if not (out_dir / 'templates' / 'eursc_maths67' / 'figures' / f'{name}.svg').is_file()]
    return [f'{slug}: figure {name} was not written' for name in missing]


def page_weight(build, out_dir, slug):
    """The page's own weight before compression: the draft and the figures it includes (the site's frame, about
    25 KB, comes on top; the graphs' script is a separate, cached file)."""
    template = build.lessons[slug].template
    size = len(template.encode('utf-8'))
    for name in re.findall(r"include 'eursc_maths67/figures/([\w-]+)\.svg'", template) + \
            re.findall(r'figure_name="([\w-]+)"', template):
        path = out_dir / 'templates' / 'eursc_maths67' / 'figures' / f'{name}.svg'
        size += path.stat().st_size if path.is_file() else 0
    return size


def port_graphs(build, out_dir):
    """The sheet's script as the site's static file, checked: names, page code, then `node --check`."""
    pair = build.pair
    explorers = sorted({n for lesson in build.lessons.values() for n in lesson.explorers})
    figs_used = sorted({n for lesson in build.lessons.values() for n in lesson.figs})
    build.port = graphs.port(pair.script, build.src, explorers, figs_used)
    notes = [f'graphs: {x}' for x in build.port.issues]
    if build.port.js:
        path = out_dir / 'static' / 'js' / 's67' / f'{build.src}.js'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(build.port.js, encoding='utf-8')
        result = graphs.check_syntax(path)
        build.port.checked = result or 'node --check: parses'
        if result and not result.startswith('not checked'):
            notes.append(f'graphs: the ported script does not parse: {result}')
    return notes


def run(sheet_path, solutions_path, out=None, lesson=None, round_trip=True, force=False):
    pair = sheet.read_pair(sheet_path, solutions_path)
    stopped = bool(pair.issues)
    routes, entry, route_notes = ({}, None, []) if pair.issues and not force else find_routes(pair, lesson)
    route_notes += check_routes(pair, routes) if routes else []
    out_dir = Path(out) if out else DEFAULT_OUT / pair.sheet.path.stem
    out_dir.mkdir(parents=True, exist_ok=True)
    build = draft.Build(pair, figures.css_classes(CSS.read_text(encoding='utf-8')),
                        src=graphs.source_id(pair.sheet.path.name))
    checks = []
    if not stopped or force:
        draft.convert_formulas(build, round_trip=round_trip)
        idea_home = {}
        for slug, route in routes.items():
            for n, number in enumerate((i.number for i in pair.ideas if i.number in route.ideas), 1):
                idea_home[number] = (slug, n)
        titles = {x.slug: x.title for x in SY.LESSONS}
        for slug, route in routes.items():
            draft.write_lesson(build, slug, route, titles.get(slug, slug), idea_home)
        if pair.interactive:
            checks += port_graphs(build, out_dir)
        draft.write(build, out_dir)
        for slug in build.lessons:
            checks += check_template(build, out_dir, slug)
            weight = page_weight(build, out_dir, slug)
            build.lessons[slug].weight = weight
            if weight + 25_000 > PAGE_MAX:
                checks.append(f'{slug}: about {(weight + 25_000) // 1000} KB with the site\'s frame, over the '
                              f'{PAGE_MAX // 1000} KB budget')
    text = report(build, entry, routes, route_notes + checks, round_trip, stopped, out_dir)
    (out_dir / 'report.md').write_text(text, encoding='utf-8')
    if stopped and not force:
        status = 2
    else:
        clean = not (route_notes or checks or pair.issues or build.warnings
                     or any(f.status != 'ok' for f in build.formulas.values())
                     or any(r.issues or r.bytes_after > FIGURE_MAX for _s, r in build.figures))
        status = 0 if clean else 1
    return build, out_dir, status


def _kb(n):
    return f'{n / 1000:.1f} KB'


def report(build, entry, routes, notes, round_trip, stopped, out_dir):
    pair = build.pair
    r = [f'# Import report: {pair.sheet.path.name}', '',
         f'Written by `scripts/eursc_maths67_import.py` on {datetime.date.today().isoformat()} into `{out_dir}`.', '']
    r += ['## The sheet' if pair.v2 else '## The pair', '',
          '| File | Size | SHA-256 | Formulas |', '|---|---|---|---|']
    for f in pair.files():
        r.append(f'| {f.path.name} | {f.size:,} B | `{f.sha256[:16]}…` | {len(mathml.formulas(f.root))} |')
    r += ['', f'- Course and year from the header: **{pair.course or "?"} {pair.year or "?"}**.',
          f'- Title: {pair.title or "?"}. Lede kept as the summary: {pair.lede or "(none)"}',
          f'- Key ideas: {len(pair.ideas)}; questions: {len(pair.questions)} '
          f'({sum(len(q.parts) for q in pair.questions)} parts); solutions: {len(pair.solved)}.',
          '- Manifest: ' + (f'found ({entry.name}, received {entry.received}).' if entry else
                            'not in the manifest (routed with --lesson).' if routes else 'not reached.'), '']
    if build.port is not None:
        p = build.port
        r += ['## Graphs', '',
              f'The sheet\'s script ({_kb(p.bytes_before)}) becomes `static/js/s67/{p.src}.js` ({_kb(len(p.js.encode()))})'
              f': {len(p.explorers)} explorers and {len(p.figs)} scripted figures defined, as on the sheet; only the '
              'page code is new (graphs marked `data-s67`, no edit mode, no print or open-all buttons). '
              f'Check: {p.checked or "not written"}.', '']
        r += [f'- {x}' for x in p.issues] + ([''] if p.issues else [])
    if pair.issues:
        r += ['## Stopped: what the reader does not recognise' if stopped else '## What the reader does not recognise',
              '', 'Each point needs a decision before this sheet can be translated: a change to the reader '
              '(`scripts/s67_import/sheet.py`) for a structure that is new, or a fix in the sheet.', '']
        r += [f'- {x}' for x in pair.issues] + ['']
    if notes:
        r += ['## Routing and checks', ''] + [f'- {x}' for x in notes] + ['']
    if routes:
        r += ['## Routes', '', '| Lesson | Key ideas | Questions | |', '|---|---|---|---|']
        for slug, route in routes.items():
            r.append(f'| `{slug}` | {", ".join(map(str, route.ideas)) or "–"} | '
                     f'{", ".join(map(str, route.questions)) or "–"} | {"held: " + route.note if route.held else ""} |')
        r.append('')
    if not build.formulas:
        return '\n'.join(r) + '\n'

    counts = Counter(f.status for f in build.formulas.values())
    r += ['## Maths', '',
          f'{len(build.formulas)} formulas converted to TeX. ' + (
              f'Typeset again by MathJax 3.2.2: {counts["ok"]} came back identical, {counts["flagged"]} did not.'
              if round_trip else 'Not typeset again (--no-round-trip): **the TeX is unchecked**.')
          + (f' {counts["unsupported"]} use MathML the converter does not know.' if counts['unsupported'] else ''), '']
    bad = [f for f in build.formulas.values() if f.status in ('flagged', 'unsupported')]
    if bad:
        r += ['Check each one by hand against the sheet (`formulas.json` has them all):', '',
              '| # | Where | TeX | Why |', '|---|---|---|---|']
        for f in bad:
            tex, why = f.tex.replace('|', '\\|'), f.detail[:80].replace('|', '/')
            r.append(f'| {f.n} | {f.where or f.file} | `{tex}` | {why} |')
        r.append('')

    r += ['## Figures', '', f'Budget {_kb(FIGURE_MAX)} each. The frame check compares the original and the slimmed '
          'animation at every original key time, just before and after it, and halfway to the next.', '',
          '| Figure | Before | After | Animations slimmed | Frames | Largest move / allowed | Points |',
          '|---|---|---|---|---|---|---|']
    for slug, res in build.figures:
        slimmed = [a for a in res.animations if not a.skipped]
        frames = f'{sum(a.before for a in slimmed)} → {sum(a.after for a in slimmed)}' if slimmed else '–'
        worst = max(slimmed, key=lambda a: a.deviation / a.allowed, default=None)
        move = f'{worst.deviation:.3f} / {worst.allowed:.3f}' if worst else '–'
        points = list(res.issues)
        if res.bytes_after > FIGURE_MAX:
            points.append('over budget: redraw by hand (plan, section 4, step 3)')
        skipped = [f'{a.attribute}: {a.skipped}' for a in res.animations if a.skipped]
        if skipped:
            points.append('kept as they are: ' + '; '.join(skipped))
        r.append(f'| `{res.name}` | {_kb(res.bytes_before)} | {_kb(res.bytes_after)} | {len(slimmed)} of '
                 f'{len(res.animations)} | {frames} | {move} | {"; ".join(points) or "ok"} |')
    r.append('')

    if build.classes_dropped or build.tags_unwrapped:
        r += ['## Markup the lesson format does not have', '',
              'Dropped from the text (a class) or unwrapped (an element). If one carries meaning, the stylesheet '
              'and `draft.CLASS_MAP` gain it after review.', '']
        r += [f'- class `{k}`: {v}' for k, v in sorted(build.classes_dropped.items())]
        r += [f'- element `<{k}>`: {v}' for k, v in sorted(build.tags_unwrapped.items())]
        r.append('')

    for slug, lesson in build.lessons.items():
        r += [f'## Lesson `{slug}`', '']
        if getattr(lesson, 'weight', None):
            r += [f'Page weight: about {(lesson.weight + 25_000) / 1000:.0f} KB before compression with the site\'s '
                  f'frame (the sheet was {pair.sheet.size / 1000:.0f} KB).', '']
        if lesson.sections:
            r += ['| Section | Title | Sheet idea | Words (maths left out) |', '|---|---|---|---|']
            r += [f'| {n} | {title} | {num} | {w}{" (thin)" if w < 80 else ""} |' for n, title, num, w in lesson.sections]
            r.append('')
        if lesson.cards:
            r.append('Practice cards: ' + ', '.join(f'{n} (sheet Q{q})' for n, q in lesson.cards) + '.')
        open_parts = [ref for ref, why in lesson.not_mcq if why in ('no short answer on the sheet', 'no answer')]
        verbs = [f'{ref} ({why})' for ref, why in lesson.not_mcq if ref not in open_parts]
        r.append(f'MCQ stubs: {lesson.stub_count} in `{slug}_bank_stubs.py`.'
                 + (' Not MCQs: ' + '; '.join(verbs) + '.' if verbs else '')
                 + (f' {len(open_parts)} parts have no short answer on the sheet (their solutions are steps only).'
                    if open_parts else ''))
        lines = SY.lines_for(slug)
        r += ['', f'Syllabus lines to cover ({len(lines)}); no section names them yet (`data-syllabus`, authoring pass):', '']
        r += [f'- `{line.id}` ({line.mode}) {line.text}' for line in lines]
        r.append('')

    removed = list(dict.fromkeys((w, s) for w, s, _done in build.instructions))
    r += ['## Taken out', '', 'Under David\'s lesson rules (no saying how pupils work, no session instructions, no '
          'weeks or dates) and the lesson format (no header fields, part headings, self-check or footer):', '']
    r += [f'- {where}: "{text}"' for where, text in pair.dropped]
    r += [f'- {where}: "{text}" (instruction)' for where, text in removed]
    r.append('')
    renamed = list(dict.fromkeys((w, a, b) for w, a, b in build.renamed))
    if renamed:
        r += ['## Renamed', '', 'Each section ends with the platform\'s Quick Check (an MCQ on the progress rail), so the '
              'sheet\'s own "Quick check" boxes are headed "Try it":', '']
        r += [f'- {where}: "{a}" → "{b}"' for where, a, b in renamed] + ['']
    if build.warnings:
        r += ['## Other points', ''] + [f'- {x}' for x in dict.fromkeys(build.warnings)] + ['']
    r += ['## Next', '', 'The routine of the plan, section 10: fix what is flagged above, write the Quick Checks and the '
          'bank from the stubs, the enrichment pass, then install the drafts and run the lessons smoke.', '']
    return '\n'.join(r) + '\n'


def run_all(folder, only=None, round_trip=True, force=False):
    """Every sheet of a folder (and its subfolders); a summary of the lot."""
    folder = Path(folder)
    rows = []
    for path in sorted(folder.rglob('*.html')):
        if only and only not in path.name:
            continue
        sub = path.parent.relative_to(folder)
        out_dir = DEFAULT_OUT / sub / path.stem
        try:
            build, out_dir, status = run(path, None, out_dir, None, round_trip, force)
        except SystemExit as err:
            rows.append((str(sub), path.name, '–', 'not run', str(err), '', '', ''))
            print(f'{path.name}: not run: {err}')
            continue
        counts = Counter(f.status for f in build.formulas.values())
        lessons = ', '.join(f'`{s}`' for s in build.lessons) or '–'
        weight = max((getattr(x, 'weight', 0) or 0 for x in build.lessons.values()), default=0)
        maths = f'{counts["ok"]}/{len(build.formulas)}' + (f', {counts["flagged"]} flagged' if counts['flagged'] else '') \
            + (f', {counts["unsupported"]} unsupported' if counts['unsupported'] else '')
        port = build.port
        graph = f'{len(port.explorers)} ({"ok" if not port.issues and port.checked.endswith("parses") else "check"})' \
            if port is not None else '–'
        rows.append((str(sub), path.name, lessons, {0: 'clean', 1: 'points to check', 2: 'stopped'}[status], maths,
                     graph, f'{path.stat().st_size // 1000} → {(weight + 25_000) // 1000} KB' if weight else '',
                     f'[report]({(out_dir / "report.md").relative_to(DEFAULT_OUT).as_posix()})'))
        print(f'{path.name}: {rows[-1][3]}; maths {maths}; graphs {graph}')
    summary = ['# Import summary', '', f'Written by `scripts/eursc_maths67_import.py --all` on '
               f'{datetime.date.today().isoformat()} from `{folder}`.', '',
               '| Folder | Sheet | Lesson | Result | Maths (round trip) | Explorers | Weight | |',
               '|---|---|---|---|---|---|---|---|']
    summary += ['| ' + ' | '.join(row) + ' |' for row in rows]
    DEFAULT_OUT.mkdir(parents=True, exist_ok=True)
    name = 'summary.md' if not only else 'summary_%s.md' % re.sub(r'\W+', '_', only)
    (DEFAULT_OUT / name).write_text('\n'.join(summary) + '\n', encoding='utf-8')
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('sheet', nargs='?')
    ap.add_argument('solutions', nargs='?')
    ap.add_argument('--all', metavar='FOLDER', help='translate every sheet in FOLDER and its subfolders')
    ap.add_argument('--only', help='with --all: only the file names that contain this text')
    ap.add_argument('--lesson', help='send every part to this lesson (a sheet not in the manifest)')
    ap.add_argument('--out', help='where the drafts go')
    ap.add_argument('--no-round-trip', action='store_true', help='do not typeset the TeX again')
    ap.add_argument('--force', action='store_true', help='write the drafts even when the reader stops')
    args = ap.parse_args(argv)
    if not args.no_round_trip and not mathml.mathjax_available():
        raise SystemExit('MathJax for Node is not installed: npm install mathjax-full@3.2.2 in ~/mjnode, or set '
                         'S67_MATHJAX; --no-round-trip runs without it')
    if args.all:
        rows = run_all(args.all, args.only, not args.no_round_trip, args.force)
        print(f'{len(rows)} sheet(s); summary: {DEFAULT_OUT / "summary.md"}')
        return 0 if all(row[3] == 'clean' for row in rows) else 1
    if not args.sheet:
        ap.error('give a sheet, or --all FOLDER')
    build, out_dir, status = run(args.sheet, args.solutions, args.out, args.lesson, not args.no_round_trip, args.force)
    counts = Counter(f.status for f in build.formulas.values())
    print(f'{build.pair.sheet.path.name}: {len(build.pair.ideas)} key ideas, {len(build.pair.questions)} questions, '
          f'{len(build.formulas)} formulas ({counts["ok"]} round-tripped, {counts["flagged"]} flagged, '
          f'{counts["unsupported"]} unsupported, {counts["unchecked"]} unchecked), {len(build.figures)} figures, '
          f'{len(build.lessons)} draft lesson(s)')
    print({0: 'clean', 1: 'drafts written; points to check', 2: 'stopped'}[status] + f': {out_dir / "report.md"}')
    return status


if __name__ == '__main__':
    sys.exit(main())
