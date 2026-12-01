"""The S6-S7 import tool (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, section 4; Phase 2, section 15).

Run on the sample pair in scripts/s67_import/sample/, which copies the structure of David's revision sheets with
MathJax 3.2.2 output:

* Maths: every formula converts to TeX and matches the recorded TeX. When MathJax for Node is installed, every one is
  typeset again and gives the sheet's MathML back, and so does a corpus of the constructs the sheets use.
* Figures: a heavy animation is slimmed within its budget and passes the frame check; a planted bent frame fails it;
  jumps, ids and number spacing survive; lists that do not interpolate are left alone.
* Reader: the header, ideas, questions, parts, answers at a glance and solutions are read and numbered; chrome and
  instructions are taken out and listed; planted faults (unknown content, a script, a missing solution) stop the run.
* Drafts: the tool writes a page that compiles and renders in the lesson format, figures that pass the lessons
  smoke's figure rules, MCQ stubs that are valid Python, and a report.
* Manifest: the routes are read from it, and a sheet it does not hold is refused without --lesson.
* The interactive sheet (v2, one file with its solutions and its script): read with its explorer, scripted figure,
  quick checks and answers at a glance; its script ported to a static file that builds only its own graphs, has no
  edit mode and parses (`node --check`, when Node is installed); planted faults in the script stop the port; the
  draft renders with the graph marks, the script tag, the sheet's colours and "Try it" for its quick checks.
"""
import json
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))
os.chdir(ROOT)
os.environ.setdefault('PB_TESTING', '1')
os.environ.setdefault('PB_ALLOW_DEV_SECRET', '1')
os.environ.setdefault('CORS_ORIGINS', 'https://app.example.com')
os.environ.setdefault('PB_DB_PATH', os.path.join(tempfile.mkdtemp(prefix='pb_s67i_'), 'smoke.db'))

import eursc_maths67_import as T  # noqa: E402
import test_eursc_maths67_lessons_smoke as LS  # noqa: E402
from s67_import import dom, figures, graphs, mathml, sheet  # noqa: E402

SAMPLE = ROOT / 'scripts' / 's67_import' / 'sample'
SHEET = SAMPLE / 'S6_M3_Sample_Revision.html'
SOLUTIONS = SAMPLE / 'S6_M3_Sample_Revision_Solutions.html'
V2 = SAMPLE / 'S6_M3_Z9_Sample_Interactive_v2.html'
ISSUES = []
# TeX the sheets use, typeset by MathJax and read back by the converter (run when MathJax for Node is installed)
CORPUS = (
    r"f(x) = x^n \;\Rightarrow\; f'(x) = n\,x^{n-1}", r'\lim_{h \to 0} \frac{f(x+h)-f(x)}{h}',
    r'\binom{n}{k} = \frac{n!}{k!\,(n-k)!}', r'\dbinom{5}{2}', r'\tbinom{n}{k}',
    r'(a+b)^n = \sum_{k=0}^{n} \binom{n}{k} a^{n-k} b^{k}', r'\displaystyle\sum_{k=0}^{n}\binom{n}{k}',
    r'n! = n \times (n-1) \times \cdots \times 2 \times 1', r'{}^{n}P_{r} = \frac{n!}{(n-r)!}', r"\big( x^2 \big)'",
    r'\Big[ x \Big]_0^1', r'\left( \frac{1}{2} \right)^3', r'\left. \frac{dy}{dx} \right|_{x=2}',
    r'\text{gradient} = \frac{\Delta y}{\Delta x}', r"f'(2) = 3 \cdot 2^2 = 12\ \checkmark", r'\checkmark',
    r'x \in \mathbb{R}', r'\sqrt{x} + \sqrt[3]{x}', r'\overline{AB} + \vec{v} + \hat{p} + \bar{x}',
    r'P(A \cap B) = P(A \mid B)\,P(B)', r"\begin{aligned} f(x) &= x^2 \\ f'(x) &= 2x \end{aligned}", r'\boxed{12}',
    r"f''(x) + f'''(x)", r'\sin x + \ln x + e^{x} + \max(a, b) + \log_2 8', r'a \quad b \qquad c \; d \: e \! f',
    r'\text{if } x > 0', r'|x| + \lvert y \rvert', r'{}_{n}C_{r} + C_n^k', r'40\%', r'\underbrace{x + x}_{2x}',
    r'\mathbf{v}', r'10^{-3}', r'\int_0^1 x\,dx', r'\begin{array}{c|c} x & y \\ \hline 1 & 2 \end{array}',
    r'\displaystyle \lim_{x\to 0}', r'\binom{10}{3} \times \binom{7}{2}', r'y = \dfrac{k}{x} \iff xy = k',
    r'a \implies b \impliedby c', r'a \Longleftrightarrow b', r'\lim\limits_{x \to a} f(x) = L', r'f(\square)',
    r'\sum\limits_{k=0}^{n} k',
    r'|f(x)| = \begin{cases} f(x) & \text{if } f(x) \ge 0 \\ -f(x) & \text{if } f(x) < 0 \end{cases}',
)


def issue(where, detail):
    ISSUES.append((where, detail))


# --- maths ------------------------------------------------------------------------------------------------------------
def check_maths():
    expected = json.loads((SAMPLE / 'expected_tex.json').read_text(encoding='utf-8'))
    got, entries = [], []
    for path in (SHEET, SOLUTIONS, V2):
        root = sheet.load(path).root
        for _container, math, display in mathml.formulas(root):
            try:
                tex = mathml.to_tex(math)
            except mathml.Unsupported as err:
                issue('maths', f'{path.name}: unsupported {err}')
                continue
            got.append([path.name, display, tex])
            entries.append((tex, display, math))
            if '{{' in tex or '{%' in tex or '{#' in tex:
                issue('maths', f'TeX a Jinja template would read as a tag: {tex}')
    if got != expected:
        diff = next((g, e) for g, e in zip(got + [None] * len(expected), expected + [None] * len(got)) if g != e)
        issue('maths', f'the sample converts differently from expected_tex.json: {diff}')
    if not mathml.mathjax_available():
        print('MathJax for Node is not installed (~/mjnode or S67_MATHJAX): the round trip is not run')
        return len(got), None
    back = mathml.round_trip(entries)
    for (tex, _d, _m), result in zip(entries, back):
        if result is not None:
            issue('round trip', f'{tex!r} does not give the sheet\'s MathML back')
    outs = mathml.tex_to_mml([(tex, False) for tex in CORPUS])
    corpus = []
    for tex, out in zip(CORPUS, outs):
        if out.startswith('ERROR'):
            issue('corpus', f'{tex!r}: {out}')
            continue
        math = dom.parse(out).find('math')
        try:
            corpus.append((mathml.to_tex(math), False, math))
        except mathml.Unsupported as err:
            issue('corpus', f'{tex!r}: unsupported {err}')
    for (tex, _d, _m), result in zip(corpus, mathml.round_trip(corpus)):
        if result is not None:
            issue('corpus', f'{tex!r} does not round-trip')
    if mathml.tex_to_mml([(r'\frac{1', False)])[0].startswith('ERROR') is False:
        issue('round trip', 'a TeX error is not reported as one')
    return len(got), len(corpus)


# --- figures ----------------------------------------------------------------------------------------------------------
def check_figures():
    n = 300
    xs = [20 + 260 * i / (n - 1) for i in range(n)]
    cx = ';'.join(f'{x:.3f}' for x in xs)
    cy = ';'.join(f'{130 - (x - 20) ** 2 / 600:.3f}' for x in xs)
    op = ';'.join(f'{0.5 + 0.4 * ((i % 60) / 60):.4f}' for i in range(n))
    svg = (f'<svg class="plot animfig" viewBox="0 0 300 150" role="img" aria-label="a dot running along a curve">'
           f'<defs><marker id="arr"><path d="M0,0 L6,3 L0,6z" class="g-arrow"/></marker></defs><g class="anim">'
           f'<circle class="g-dot" r="3"><animate attributeName="cx" values="{cx}" dur="12s" repeatCount="indefinite"/>'
           f'<animate attributeName="cy" values="{cy}" dur="12s" repeatCount="indefinite"/>'
           f'<animate attributeName="opacity" values="{op}" dur="12s" repeatCount="indefinite"/></circle>'
           f'<path class="g-curve" d="M10.04.5 L20 20" marker-end="url(#arr)"><animate id="go" attributeName="d" '
           f'values="M10.04.5 L20 20;M10 1 L20 21;M10 2 L20 22" dur="3s"/></path>'
           f'<rect class="g-box" width="9" height="5"><animate attributeName="x" values="0;0;50;50" '
           f'keyTimes="0;0.5;0.5;1" begin="go.end" dur="4s"/></rect>'
           f'<text class="g-lbl"><animate attributeName="fill" values="red;blue" dur="2s"/>A</text>'
           f'<circle class="g-dot"><animate attributeName="r" values="1;3;1" calcMode="spline" '
           f'keySplines="0 0 1 1;0 0 1 1" dur="2s"/></circle></g><g class="still"><circle class="g-dot" r="3"/></g></svg>')
    node = dom.parse(svg).find('svg')
    known = figures.css_classes(LS.CSS.read_text(encoding='utf-8'))
    result = figures.slim(node, '3p_derivative_1', known)
    where = 'figure slimming'
    if not result.frame_check_ok or result.issues:
        issue(where, f'the frame check or the figure failed: {result.issues}')
    if result.bytes_after > result.bytes_before / 4:
        issue(where, f'{result.bytes_before} B only slimmed to {result.bytes_after} B')
    by_attr = {a.attribute: a for a in result.animations}
    if not by_attr['cx'].after == 2 or by_attr['cy'].after >= by_attr['cy'].before // 4:
        issue(where, f'a straight run or a curve is not slimmed: {by_attr["cx"]}, {by_attr["cy"]}')
    if by_attr['opacity'].deviation > figures.FINE[0] + 0.0005:
        issue(where, f'an opacity moved by {by_attr["opacity"].deviation}')
    if not by_attr['fill'].skipped or not by_attr['r'].skipped:
        issue(where, 'a colour list or a spline was changed')
    out = result.svg
    if 'keyTimes="0;0.5;0.5;1"' not in out:
        issue(where, 'a jump (a repeated key time) was lost')
    if 'id="s67-3p-derivative-1-arr"' not in out or 'url(#s67-3p-derivative-1-arr)' not in out \
            or 'begin="s67-3p-derivative-1-go.end"' not in out:
        issue(where, 'ids are not prefixed with their references')
    if 'd="M10 0.5 L20 20"' not in out or by_attr['d'].skipped:
        issue(where, 'two numbers ran together after rounding')
    if 'attributeName=' not in out or 'viewBox=' not in out:
        issue(where, "SVG's mixed-case names were not restored")
    # the check itself: a frame moved off the straight line is caught
    times = [i / 10 for i in range(11)]
    line = [[float(i)] for i in range(11)]
    if figures.compare(times, line, [0.0, 1.0], [[0.0], [10.0]]) > 1e-9:
        issue(where, 'a straight run reads as moved')
    line[5] = [6.0]
    if abs(figures.compare(times, line, [0.0, 1.0], [[0.0], [10.0]]) - 1.0) > 1e-9:
        issue(where, 'a bent frame is not caught')
    return result


# --- the reader -------------------------------------------------------------------------------------------------------
def check_reader():
    pair = sheet.read_pair(SHEET, SOLUTIONS)
    where = 'reader'
    if pair.issues:
        issue(where, f'the sample reads with issues: {pair.issues}')
    if (pair.course, pair.year, pair.title) != ('3p', 's6', 'The derivative'):
        issue(where, f'header read as {pair.course} {pair.year} {pair.title!r}')
    if 'Part 1' in pair.lede or not pair.lede.startswith('The derivative measures'):
        issue(where, f'lede {pair.lede!r}')
    if [i.number for i in pair.ideas] != [1, 2] or pair.ideas[0].figure is None or pair.ideas[1].figure is not None:
        issue(where, 'key ideas or their figures')
    if [q.number for q in pair.questions] != [1, 2, 3] or [len(q.parts) for q in pair.questions] != [3, 2, 0] \
            or [q.calc for q in pair.questions] != [False, True, False]:
        issue(where, 'questions, parts or calc markers')
    if sorted(pair.glance) != [1, 2, 3] or sorted(pair.glance[1]) != ['a', 'b', 'c'] or list(pair.glance[3]) != ['']:
        issue(where, f'answers at a glance {[(k, sorted(v)) for k, v in pair.glance.items()]}')
    def steps(sol):
        ol = next((c for c in sol.body if isinstance(c, dom.Node) and c.has_class('steps')), None)
        return len(ol.kids()) if ol is not None else 0
    if [s.number for s in pair.solved] != [1, 2, 3] or [steps(s) for s in pair.solved] != [6, 4, 2]:
        issue(where, 'solutions or their steps')
    dropped = ' | '.join(text for _w, text in pair.dropped)
    for text in ('Weeks 5–6', 'lined paper', 'Bring this sheet', 'Read each idea', 'Part 1 recaps', 'I can'):
        if text not in dropped:
            issue(where, f'{text!r} is not taken out')
    # planted faults
    text = SHEET.read_text(encoding='utf-8')
    faults = {
        'unknown content': text.replace('<h2 class="part-h practice">', '<aside class="tip">Remember the chain rule.'
                                        '</aside><h2 class="part-h practice">'),
        'a script': text.replace('</body>', '<script>var g = 1;</script></body>'),
        'a gap in the ideas': text.replace('Key idea 2', 'Key idea 3'),
    }
    with tempfile.TemporaryDirectory() as tmp:
        for name, planted in faults.items():
            path = Path(tmp) / f'{name.replace(" ", "_")}.html'
            path.write_text(planted, encoding='utf-8')
            if not sheet.read_pair(path, SOLUTIONS).issues:
                issue(where, f'planted fault not caught: {name}')
        sols = SOLUTIONS.read_text(encoding='utf-8')
        cut = sols[:sols.index('<section class="sol"><div class="sol-h"><span class="qn">3')] + '</main></body></html>'
        path = Path(tmp) / 'cut.html'
        path.write_text(cut, encoding='utf-8')
        found = sheet.read_pair(SHEET, path).issues
        if not any('question 3 has no solution' in x for x in found):
            issue(where, 'a missing solution is not caught')
    return pair


# --- the drafts -------------------------------------------------------------------------------------------------------
def check_drafts():
    where = 'drafts'
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        build, out_dir, status = T.run(SHEET, SOLUTIONS, out, lesson='3p_derivative',
                                       round_trip=mathml.mathjax_available())
        expected = 0 if mathml.mathjax_available() else 1      # unchecked maths is a point to check
        if status != expected:
            issue(where, f'exit status {status}, expected {expected}: see the report')
        page = out / 'templates' / 'eursc_maths67' / '3p_derivative.html'
        figs = out / 'templates' / 'eursc_maths67' / 'figures'
        report = (out / 'report.md').read_text(encoding='utf-8')
        stubs = (out / '3p_derivative_bank_stubs.py').read_text(encoding='utf-8')
        if not page.is_file() or sorted(p.name for p in figs.glob('*.svg')) != ['3p_derivative_1.svg',
                                                                              '3p_derivative_q2.svg']:
            issue(where, 'the page or its figures were not written')
            return
        before = len(LS.ISSUES)
        LS.check_figures(figs)
        for w, d in LS.ISSUES[before:]:
            issue(where, f'{w}: {d}')
        compile(stubs, 'stubs', 'exec')
        if stubs.count("mcq('q") != 4 or 'Q2(b): "Sketch"' not in stubs or 'Q3: "explain"' not in stubs:
            issue(where, 'MCQ stubs: four expected, with Q2(b) and Q3 listed as not MCQs')
        for text in ('## Maths', '## Figures', '## Lesson `3p_derivative`', '`3p.s6.AN14`', 'Show every step'):
            if text not in report:
                issue(where, f'the report has no {text!r}')
        json.loads((out / 'formulas.json').read_text(encoding='utf-8'))
        render(page, out)
        # a sheet the manifest does not hold is refused without --lesson
        pair = sheet.read_pair(SHEET, SOLUTIONS)
        try:
            T.find_routes(pair)
            issue(where, 'a sheet outside the manifest was routed without --lesson')
        except SystemExit:
            pass
        _r, _e, notes = T.find_routes(pair, '5p_counting')
        if not any('5p s6 lesson' in n for n in notes):
            issue(where, 'a lesson of the other course is not reported')


def render_html(out, slug='3p_derivative'):
    """The draft page as the app serves it, with the draft registered for this smoke only."""
    import jinja2

    import app as A
    from generators.eursc import maths67 as M
    from generators.eursc import maths67_bank as B
    from topic_registry import TOPICS
    saved = (A.app.jinja_env.loader, dict(TOPICS['eursc'].get('maths67', {})), B.BANKS.get(slug))
    A.app.jinja_env.loader = jinja2.ChoiceLoader([jinja2.FileSystemLoader(str(out / 'templates')), saved[0]])
    A.app.jinja_env.cache = {}
    TOPICS['eursc'].setdefault('maths67', {})[slug] = M._entry(M.lesson_meta(slug), 0)
    B.BANKS[slug] = B.BANKS['fixture']
    try:
        r = A.app.test_client().get(f'/topic/eursc/maths67/{slug}')
        html = r.get_data(as_text=True)
    finally:
        A.app.jinja_env.loader = saved[0]
        A.app.jinja_env.cache = {}
        TOPICS['eursc']['maths67'] = saved[1]
        if not saved[1]:
            del TOPICS['eursc']['maths67']
        if saved[2] is None:
            B.BANKS.pop(slug, None)
        else:
            B.BANKS[slug] = saved[2]
    return r.status_code, html


def render(page, out):
    where = 'draft page'
    status, html = render_html(out)
    if status != 200:
        issue(where, f'status {status}')
        return
    body = html[html.find('<main'):]
    if 'mjx-container' in html or body.count('\\(') != body.count('\\)') or body.count('\\[') != body.count('\\]'):
        issue(where, 'pre-rendered MathJax or unbalanced delimiters')
    sections = re.findall(r'<details class="lesson-section[^>]*>', html)
    cards = re.findall(r'<section class="s67-card"[^>]*>', html)
    if len(sections) != 2 or len(cards) != 3 or any('data-origin="sheet"' not in s for s in sections + cards):
        issue(where, f'{len(sections)} sections and {len(cards)} cards, each from the sheet, expected 2 and 3')
    if body.count('<svg class="plot') != 2 or 'animate attributeName="cx"' in body and 'keyTimes' not in body:
        issue(where, 'the figures are not inline')
    text = re.sub(r'<[^>]+>', ' ', body).lower()
    for pattern in LS.FORBIDDEN:
        if re.search(pattern, text):
            issue(where, f'an instruction or a week is left: {pattern}')
    if 'href="#idea-2"' not in html or 'Step-by-step solution' not in html:
        issue(where, 'the solution reveals or the links back to the ideas')
    if len(html.encode('utf-8')) > LS.PAGE_MAX:
        issue(where, f'{len(html.encode("utf-8"))} B, over {LS.PAGE_MAX}')


def check_v2():
    where = 'v2 sheet'
    pair = sheet.read_pair(V2)
    if pair.issues or not (pair.v2 and pair.interactive) or pair.solutions is not pair.sheet:
        issue(where, f'read with issues, or not as one interactive file: {pair.issues}')
    if (pair.course, pair.year, pair.title, pair.colours) != ('3p', 's6', 'The Slope of a Line', ('green', 'violet')):
        issue(where, f'header {pair.course} {pair.year} {pair.title!r}, colours {pair.colours}')
    if 'Part' in pair.lede:
        issue(where, f'lede {pair.lede!r}')
    first, second = pair.ideas
    if not (isinstance(first.figure, sheet.Graph) and (first.figure.kind, first.figure.name) == ('explorer', 'slope')
            and second.figure is None and second.textonly):
        issue(where, 'the explorer of key idea 1, or the text-only key idea 2')
    if [len(q.parts) for q in pair.questions] != [2, 0] or [q.calc for q in pair.questions] != [False, True]:
        issue(where, 'questions, parts or calc markers')
    if [s.number for s in pair.solved] != [1, 2] or sorted(pair.glance[1]) != ['a', 'b'] or list(pair.glance[2]) != ['']:
        issue(where, f'solutions or the glance split: {[(k, sorted(v)) for k, v in pair.glance.items()]}')
    dropped = ' | '.join(text for _w, text in pair.dropped)
    for text in ('I can', 'More practice', 'The slope of a line', 'Print with solutions', 'Open all', '5 ·'):
        if text not in dropped:
            issue(where, f'{text!r} is not taken out')
    # the graphs port
    port = graphs.port(pair.script, 's6_m3_z9', ['slope'], ['dots'])
    if port.issues or port.explorers != ['slope'] or port.figs != ['dots']:
        issue(where, f'port: {port.issues}, explorers {port.explorers}, figures {port.figs}')
    if 'data-s67="s6_m3_z9"' not in port.js or 'editMode' in port.js or 'data-sols' in port.js \
            or not port.js.rstrip().endswith('})();'):
        issue(where, 'the ported script keeps the sheet\'s page code, or does not mark its graphs')
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'x.js'
        path.write_text(port.js, encoding='utf-8')
        result = graphs.check_syntax(path)
        if result and not result.startswith('not checked'):
            issue(where, f'the ported script does not parse: {result}')
    planted = {
        'extra page code': pair.script.replace('function editMode(){', 'function share(){}\nfunction editMode(){'),
        'no init': pair.script.replace('function init(){', 'function start(){'),
    }
    for name, script in planted.items():
        if not graphs.port(script, 's6_m3_z9', ['slope']).issues:
            issue(where, f'planted fault not caught: {name}')
    if not graphs.port(pair.script, 's6_m3_z9', ['slope', 'missing']).issues:
        issue(where, 'an explorer the script does not define is not caught')
    # the draft, rendered
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        build, _out, status = T.run(V2, None, out, lesson='3p_derivative', round_trip=mathml.mathjax_available())
        if status != (0 if mathml.mathjax_available() else 1):
            issue(where, f'exit status {status}: {(out / "report.md").read_text(encoding="utf-8")[:600]}')
        js = out / 'static' / 'js' / 's67' / 's6_m3_z9.js'
        template = (out / 'templates' / 'eursc_maths67' / '3p_derivative.html').read_text(encoding='utf-8')
        if not js.is_file() or 'graph=("explorer", "slope", "s6_m3_z9")' not in template \
                or 'S.practise(graphs=("s6_m3_z9",))' not in template or 'Quick check' in template:
            issue(where, 'the draft lacks its graph, its script or its renamed quick checks')
        code, html = render_html(out)
        if code != 200:
            issue(where, f'draft page status {code}')
            return
        for needle in ('<div class="explorer" data-x="slope" data-s67="s6_m3_z9"></div>',
                       'data-fig="dots" data-s67="s6_m3_z9"', '/static/js/s67/s6_m3_z9.js?v=2',
                       'class="lesson-shell s67-lesson s67-acc-green s67-alt-violet"', '<b>Try it</b>',
                       'class="s67-ans"', 'href="#practice-1"', '<figcaption>Move <i>a</i>'):
            if needle not in html:
                issue(where, f'the rendered draft has no {needle!r}')
        if re.search(r'<script(?![^>]*\bsrc=)[^>]*>(?!\s*</script>)', html[html.find('<main'):]):
            issue(where, 'an inline script in the lesson body (the site\'s CSP refuses it)')


def main():
    formulas, corpus = check_maths()
    fig = check_figures()
    check_reader()
    check_drafts()
    check_v2()
    for where, detail in ISSUES:
        print(f'FAIL {where}: {detail}')
    trip = f'round trip and a {corpus}-formula corpus' if corpus is not None else 'no round trip'
    print(f'{formulas} sample formulas ({trip}); figure {fig.bytes_before:,} B → {fig.bytes_after:,} B')
    if ISSUES:
        sys.exit(1)
    print('eursc maths S6-S7 import smoke: OK')


if __name__ == '__main__':
    main()
