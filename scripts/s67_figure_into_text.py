"""Move each key idea's figure or explorer into its text (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, sections 22-23).

A key idea used to name its figure in the call, {% call S.idea(n, "Title", ..., graph=("explorer", "x", "sheet"),
caption="...") %}, and the macro drew it in a column beside the text. Now the call keeps no figure arguments and the
body calls S.graph(...) or S.figure(...) itself: first in the body, or right after the why-paragraph (.s67-why) when
there is one. s67-lesson.css then floats it on the right of the text from 761 px (the pilot, 5p_complex_numbers_intro).

    python scripts/s67_figure_into_text.py [--check] [slug ...]

Without slugs: every lesson in templates/eursc_maths67 except the fixture (which keeps the old form, so the macro's
figure arguments stay tested). --check changes nothing and lists the ideas that still carry a figure argument; it
exits 1 if there is one. Running it twice changes nothing the second time.
"""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LESSONS = ROOT / 'templates' / 'eursc_maths67'
FIGURE_ARGS = ('graph', 'figure_name', 'caption', 'caption_anim', 'caption_still', 'src')
CALL = re.compile(r'\{% call S\.idea\((?P<args>.*?)\) %\}\n', re.S)
WHY = re.compile(r'[ \t]*<div class="s67-why"[^\n]*\n')


def _segment(src, node):
    return ast.get_source_segment(src, node)


def convert_call(args):
    """(new call arguments, the figure line) for one idea() call, or None when it carries no figure argument."""
    src = f'f({args})'
    call = ast.parse(src, mode='eval').body
    kws = {k.arg: k for k in call.keywords}
    if not any(name in kws for name in FIGURE_ARGS):
        return None
    if 'graph' in kws and 'figure_name' in kws:
        raise ValueError('an idea with both graph= and figure_name=')
    keep = [_segment(src, a) for a in call.args]
    keep += [f'{k.arg}={_segment(src, k.value)}' for k in call.keywords if k.arg not in FIGURE_ARGS]
    caption = _segment(src, kws['caption'].value) if 'caption' in kws else None
    if 'graph' in kws:
        parts = [_segment(src, e) for e in kws['graph'].value.elts]
        if len(parts) == 2:
            parts.append(_segment(src, kws['src'].value) if 'src' in kws else '""')
        figure = f'{{{{ S.graph({", ".join(parts + ([caption] if caption else []))}) }}}}'
    else:
        named = [f'{n}={_segment(src, kws[n].value)}' for n in ('caption_anim', 'caption_still', 'caption') if n in kws]
        figure = f'{{{{ S.figure({", ".join([_segment(src, kws["figure_name"].value)] + named)}) }}}}'
    return ', '.join(keep), figure


def convert(text):
    """The lesson with every figure moved into its idea's text, and the number of ideas changed."""
    out, pos, changed = [], 0, 0
    for m in CALL.finditer(text):
        res = convert_call(m.group('args'))
        if res is None:
            continue
        args, figure = res
        body_start = m.end()
        why = WHY.match(text, body_start)
        insert_at = why.end() if why else body_start
        out.append(text[pos:m.start()])
        out.append('{% call S.idea(' + args + ') %}\n')
        out.append(text[body_start:insert_at])
        out.append('  ' + figure + '\n')
        pos = insert_at
        changed += 1
    out.append(text[pos:])
    return ''.join(out), changed


def remaining(text):
    return [m.group('args')[:60] for m in CALL.finditer(text) if convert_call(m.group('args')) is not None]


def main(argv):
    check = '--check' in argv
    slugs = [a for a in argv if not a.startswith('--')]
    paths = [LESSONS / f'{s}.html' for s in slugs] or sorted(p for p in LESSONS.glob('*.html') if p.stem != 'fixture')
    total = 0
    for path in paths:
        text = path.read_bytes().decode('utf-8')
        if check:
            left = remaining(text)
            total += len(left)
            for a in left:
                print(f'{path.stem}: idea({a}...) still has a figure argument')
            continue
        new, changed = convert(text)
        if changed:
            path.write_bytes(new.encode('utf-8'))
            print(f'{path.stem}: {changed} figure(s) moved into the text')
            total += changed
    if check:
        print(f'{total} idea(s) with a figure argument in {len(paths)} lesson(s)')
        return 1 if total else 0
    print(f'{total} figure(s) moved in {len(paths)} lesson(s)')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
