"""The drafts the import tool writes (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, section 4 steps 4 to 7, and section 16).

For each lesson a sheet is routed to: a Jinja page in the lesson format (`templates/partials/eursc_maths67_lesson.html`),
its slimmed figures, its graphs' script (v2 sheets), and MCQ stubs for the bank. For the sheet: `report.md` and
`formulas.json`. The drafts mirror the repo's layout (`templates/eursc_maths67/...`, `static/js/s67/...`), so a
reviewed draft is installed by copying it.
"""
from __future__ import annotations

import datetime
import html
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import dom, figures, mathml
from .sheet import INSTRUCTION, Figure, Graph, clean, text_of

KEEP_TAGS = {'p', 'div', 'span', 'b', 'strong', 'i', 'em', 'u', 'sub', 'sup', 'br', 'ul', 'ol', 'li', 'table', 'thead',
             'tbody', 'tfoot', 'tr', 'th', 'td', 'caption', 'small', 'code', 'pre', 'a', 'h3', 'h4', 'hr', 'details',
             'summary', 'figure', 'figcaption', 'colgroup', 'col'}
INLINE_TAGS = {'i', 'b', 'em', 'strong', 'sub', 'sup', 'span', 'br'}
# the sheets' classes in the lesson stylesheet: most take the s67- prefix; these keep a name of their own
CLASS_MAP = {'parts': 's67-parts', 'inline-parts': 's67-parts--inline', 'pl': 'pl', 'm': 'm', 'part': 'part',
             'alt': 'alt', 'pre': 'pre', 'key': 's67-key', 'steps': 's67-steps', 'answer': 's67-answer',
             'watch': 's67-watch', 'calc': 's67-calc', 'explorer': 'explorer'}
KEEP_ATTRS = {'colspan', 'rowspan', 'start', 'style', 'title', 'aria-label', 'lang', 'role'}
NOT_MCQ = re.compile(r'\b(sketch|draw|prove|show that|explain|justify|describe|plot|shade|label|copy|complete the '
                     r'table|interpret|comment|why)\b', re.I)
WORD = re.compile(r"[A-Za-z][A-Za-z'’-]*")
QUICK_CHECK = re.compile(r'^\s*Quick check\s*\d*\s*$', re.I)
TRY_IT = 'Try it'


@dataclass
class Route:
    ideas: tuple = ()
    questions: tuple = ()
    held: bool = False
    note: str = ''


@dataclass
class Formula:
    n: int
    file: str
    tex: str = ''
    display: bool = False
    status: str = 'ok'          # ok | flagged | unsupported | unchecked
    detail: str = ''
    where: str = ''
    node: dom.Node = None


@dataclass
class Build:
    pair: object
    css_classes: set
    src: str = ''                                    # the sheet's id, for its graphs (graphs.source_id)
    formulas: dict = field(default_factory=dict)     # id(container) -> Formula
    figures: list = field(default_factory=list)      # (lesson, FigureResult)
    classes_dropped: dict = field(default_factory=dict)
    tags_unwrapped: dict = field(default_factory=dict)
    instructions: list = field(default_factory=list)  # (where, sentence, removed?)
    renamed: list = field(default_factory=list)       # (where, before, after)
    warnings: list = field(default_factory=list)
    lessons: dict = field(default_factory=dict)      # slug -> LessonDraft
    port: object = None                              # graphs.Port of the sheet's script


@dataclass
class LessonDraft:
    slug: str
    route: Route
    template: str = ''
    stubs: str = ''
    sections: list = field(default_factory=list)     # (n, title, sheet idea, words)
    cards: list = field(default_factory=list)        # (n, sheet question)
    figure_names: list = field(default_factory=list)
    explorers: list = field(default_factory=list)    # graph names the page uses
    figs: list = field(default_factory=list)
    stub_count: int = 0
    not_mcq: list = field(default_factory=list)
    weight: int = 0                                  # the page's own bytes with its figures (the command sets it)


# --- maths ----------------------------------------------------------------------------------------------------------
def convert_formulas(build, round_trip=True):
    entries = []
    for sheet_file in build.pair.files():
        for container, math, display in mathml.formulas(sheet_file.root):
            f = Formula(len(build.formulas) + 1, sheet_file.path.name, display=display, node=math)
            try:
                f.tex = mathml.to_tex(math)
            except mathml.Unsupported as err:
                f.status, f.detail = 'unsupported', f'MathML the converter does not know: {err}'
                f.tex = clean(math.text())
            build.formulas[id(container)] = f
            if f.status == 'ok':
                entries.append(f)
    if not round_trip:
        for f in entries:
            f.status = 'unchecked'
        return
    results = mathml.round_trip([(f.tex, f.display, f.node) for f in entries])
    for f, result in zip(entries, results):
        if result is not None:
            f.status, f.detail = 'flagged', result if result.startswith('ERROR') else 'MathJax gives different MathML'


def tex_markup(f):
    tex = html.escape(f.tex, quote=False).replace('&gt;', '>')
    return ('\\[ %s \\]' % tex) if f.display else ('\\(%s\\)' % tex)


# --- text -------------------------------------------------------------------------------------------------------------
def _text(s):
    s = html.escape(s, quote=False)
    return re.sub(r'\{(?=[{%#])', '&#123;', s)


class Writer:
    """Turns sheet nodes into lesson markup, recording what it changes."""

    def __init__(self, build, lesson, where, fig_prefix='', sol_cards=None):
        self.build, self.lesson, self.where = build, lesson, where
        self.fig_prefix, self.fig_count = fig_prefix, 0
        self.sol_cards = sol_cards or {}

    def nodes(self, items):
        return ''.join(self.node(c) for c in items)

    def _classes(self, node):
        out = []
        for cls in node.classes():
            mapped = CLASS_MAP.get(cls, 's67-' + cls)
            if cls == 'inline-parts' and 'parts' not in node.classes():
                mapped = 's67-parts s67-parts--inline'
            if all(m in self.build.css_classes or m in ('pl', 'm', 'part', 'alt', 'pre', 'explorer')
                   for m in mapped.split()):
                out.append(mapped)
            else:
                self.build.classes_dropped[cls] = self.build.classes_dropped.get(cls, 0) + 1
        return out

    def node(self, c):
        b = self.build
        if isinstance(c, str):
            return _text(self._instructions(c))
        if c.tag == 'mjx-container':
            f = b.formulas.get(id(c))
            if f is None:
                b.warnings.append(f'{self.where}: a formula that was not converted')
                return ''
            f.where = f.where or f'{self.lesson.slug}, {self.where}'
            return tex_markup(f)
        if c.tag == 'svg':
            return self.figure(c) if self.fig_prefix != 'stub' else '[figure]'
        if c.tag in ('button', 'script', 'style', 'input') or (c.tag == 'a' and c.has_class('sollink')):
            return ''
        if c.get('data-x') or c.get('data-fig'):
            return self.graph(c)
        if c.tag == 'p' and c.has_class('qc-h') and QUICK_CHECK.match(text_of(c)):
            b.renamed.append((f'{self.lesson.slug}, {self.where}', clean(text_of(c)), TRY_IT))
            return '<p class="s67-qc-h"><b>%s</b></p>' % TRY_IT
        inner = self.nodes(c.children)
        if c.tag not in KEEP_TAGS:
            b.tags_unwrapped[c.tag] = b.tags_unwrapped.get(c.tag, 0) + 1
            return inner
        attrs = []
        classes = self._classes(c)
        if classes:
            attrs.append('class="%s"' % ' '.join(classes))
        for k, v in c.attrs.items():
            if k in KEEP_ATTRS and v is not None:
                attrs.append('%s="%s"' % (k, html.escape(v, quote=True)))
        if c.tag == 'a':
            href = c.get('href') or ''
            m = re.fullmatch(r'#sol-(\d+)', href)
            if m and int(m.group(1)) in self.sol_cards:
                attrs.append('href="#practice-%d"' % self.sol_cards[int(m.group(1))])
            else:
                b.warnings.append(f'{self.lesson.slug}, {self.where}: a link to {href or "nowhere"} kept as text')
                return inner
        open_tag = '<' + ' '.join([c.tag] + attrs) + '>'
        if c.tag in ('br', 'hr', 'col'):
            return open_tag
        if c.tag in ('p', 'li', 'div', 'span') and not inner.strip() and not c.kids():
            return ''
        return open_tag + inner + '</%s>' % c.tag

    def _instructions(self, s):
        if not INSTRUCTION.search(s):
            return s
        kept = []
        for sentence in re.split(r'(?<=[.!?])(\s+)', s):
            if sentence.strip() and INSTRUCTION.search(sentence):
                self.build.instructions.append((f'{self.lesson.slug}, {self.where}', clean(sentence), True))
            else:
                kept.append(sentence)
        return ''.join(kept)

    def figure(self, svg, name=None):
        """Slim a figure into its own file. Named: an idea's figure, placed by the idea macro. Unnamed: a drawing in
        a question or a solution, included where it stands."""
        inline = name is None
        if inline:
            self.fig_count += 1
            name = f'{self.lesson.slug}_{self.fig_prefix}' + (chr(96 + self.fig_count) if self.fig_count > 1 else '')
        result = figures.slim(svg, name, self.build.css_classes)
        self.lesson.figure_names.append(name)
        self.build.figures.append((self.lesson.slug, result))
        if inline:
            return "<figure class=\"s67-figure\">{%% include 'eursc_maths67/figures/%s.svg' %%}</figure>" % name
        return name

    def graph(self, node):
        """An explorer or a scripted figure: an empty mark the sheet's ported script fills in."""
        if node.get('data-x'):
            self.lesson.explorers.append(node.get('data-x'))
            return '<div class="explorer" data-x="%s" data-s67="%s"></div>' % (
                html.escape(node.get('data-x')), self.build.src)
        self.lesson.figs.append(node.get('data-fig'))
        classes = ' '.join(['s67-graph'] + [c for c in self._classes(node) if c != 's67-graph'])
        return '<div class="%s" data-fig="%s" data-s67="%s"></div>' % (classes, html.escape(node.get('data-fig')),
                                                                       self.build.src)


def jstr(s):
    """A Jinja string literal (Jinja reads backslash escapes)."""
    return '"%s"' % s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ')


def words(nodes):
    return len(WORD.findall(clean(''.join(text_of(n) for n in nodes)).replace('[math]', ' ')))


def _indent(markup, pad='  '):
    return '\n'.join(pad + line if line.strip() else line for line in markup.strip().splitlines())


def _caption(build, lesson, where, text_nodes, inline=False):
    """Text for a macro argument (a title, a caption): maths as TeX; with inline, the italics and bold kept."""
    if not text_nodes:
        return ''
    nodes = [c for c in text_nodes if not (isinstance(c, dom.Node) and c.has_class('calc'))]
    markup = Writer(build, lesson, where).nodes(nodes)
    if inline:
        markup = re.sub(r'<(/?)([a-z0-9]+)[^>]*>', lambda m: m.group(0) if m.group(2) in INLINE_TAGS else '', markup)
        return clean(markup)
    return clean(html.unescape(re.sub(r'<[^>]+>', '', markup)))


def _figure_captions(fig, build, lesson, where):
    """Captions keep their maths as TeX: read them again from the figure's figcaption."""
    holder = fig.svg.closest('figure') or fig.svg.parent
    cap = holder.find('figcaption') if holder is not None else None
    if cap is None:
        return fig.caption_anim, fig.caption_still
    anim, still = cap.find(cls='cap-anim'), cap.find(cls='cap-still')
    a = _caption(build, lesson, where, anim.children) if anim else ''
    s = _caption(build, lesson, where, still.children) if still else _caption(build, lesson, where, cap.children)
    return a, s


# --- the lesson page --------------------------------------------------------------------------------------------------
def _revisit(text, idea_sections, lesson_titles):
    """'Revisit key ideas 1 and 2' as links to this lesson's sections; ideas taught elsewhere are named."""
    numbers = [int(n) for n in re.findall(r'\d+', re.sub(r'^.*?\bkey ideas?\b', '', text, flags=re.I))] \
        if re.search(r'\bkey ideas?\b', text, re.I) else []
    if not numbers:
        return '', [text] if text else []
    links, elsewhere = [], []
    for n in numbers:
        if n in idea_sections:
            links.append('<a href="#idea-%d">%d</a>' % (idea_sections[n], idea_sections[n]))
        else:
            elsewhere.append(n)
    out = ''
    if links:
        out = 'Uses key idea%s %s' % ('s' if len(links) > 1 else '',
                                      ', '.join(links[:-1]) + (' and ' if len(links) > 1 else '') + links[-1])
    notes = [f'revisit names key idea {n}, taught in {lesson_titles.get(n, "another lesson")}' for n in elsewhere]
    return out, notes


def _answers(build, lesson, where, q, sol):
    """The 'Answers' reveal: the answers at a glance, else the solution's Answer box."""
    glance = build.pair.glance.get(q.number, {})
    w = Writer(build, lesson, where)
    if glance:
        parts = [('<b>(%s)</b> ' % letter if letter else '') + w.nodes(nodes).strip()
                 for letter, nodes in glance.items() if letter != '#']
        return ' '.join(p for p in parts if p.strip())
    if sol is not None and sol.answer:
        text = w.nodes(sol.answer).strip()
        return re.sub(r'^<b>\s*Answers?:?\s*</b>\s*', '', text)
    return ''


def write_lesson(build, slug, route, title, idea_home):
    """The draft page of one lesson. idea_home: sheet idea number -> (lesson slug, section number)."""
    pair = build.pair
    lesson = LessonDraft(slug, route)
    build.lessons[slug] = lesson
    ideas = [i for i in pair.ideas if i.number in route.ideas]
    questions = [q for q in pair.questions if q.number in route.questions]
    solutions = {s.number: s for s in pair.solved}
    sol_cards = {q.number: n for n, q in enumerate(questions, 1)}
    out = []
    names = ', '.join(str(i.number) for i in ideas) or 'none'
    asked = ', '.join(str(q.number) for q in questions) or 'none'
    files = ' and '.join(f.path.name for f in pair.files())
    out.append('{#- Draft of %s, written by scripts/eursc_maths67_import.py on %s from %s.\n'
               '    Sheet key ideas %s; sheet questions %s%s. Not reviewed: before it goes live it needs its Quick\n'
               '    Checks, data-syllabus on every section and card, and the authoring pass (plan, sections 5, 6, 10). -#}'
               % (slug, datetime.date.today().isoformat(), files, names, asked,
                  ' (held for this lesson)' if route.held else ''))
    out.append('{% extends "base.html" %}')
    out.append('{% import "partials/eursc_maths67_lesson.html" as S with context %}')
    out.append('{% block title %}{{ topic_cfg.name }} – European School Mathematics{% endblock %}\n')
    acc, alt = pair.colours
    palette = ''.join(f' s67-{kind}-{fam}' for kind, fam, default in (('acc', acc, 'indigo'), ('alt', alt, 'amber'))
                      if fam and fam != default)
    out.append('{%% block content %%}\n<div class="lesson-shell s67-lesson%s">\n' % palette)
    out.append('{{ S.hero(%s) }}\n' % jstr(pair.lede or title))

    for n, idea in enumerate(ideas, 1):
        where = f'idea {idea.number}'
        w = Writer(build, lesson, where, fig_prefix=f'{n}x', sol_cards=sol_cards)
        heading = _caption(build, lesson, where, idea.heading.children) if idea.heading is not None else idea.title
        args = [str(n), jstr(heading)]
        fig = idea.figure
        if isinstance(fig, Figure):
            name = f'{slug}_{n}'
            w.figure(fig.svg, name)
            if fig.caption is not None:
                args += ['figure_name=%s' % jstr(name),
                         '\n               caption=%s' % jstr(_caption(build, lesson, where, fig.caption, True))]
            else:
                cap_anim, cap_still = _figure_captions(fig, build, lesson, where)
                args += ['figure_name=%s' % jstr(name), '\n               caption_anim=%s' % jstr(cap_anim),
                         '\n               caption_still=%s' % jstr(cap_still)]
        elif isinstance(fig, Graph):
            (lesson.explorers if fig.kind == 'explorer' else lesson.figs).append(fig.name)
            args += ['graph=(%s, %s, %s)' % (jstr(fig.kind), jstr(fig.name), jstr(build.src)),
                     '\n               caption=%s' % jstr(_caption(build, lesson, where, fig.caption or [], True))]
        if n == 1:
            args.append('open=True')
        body = w.nodes(idea.body)
        lesson.sections.append((n, heading, idea.number, words(idea.body)))
        out.append('{#- sheet key idea %d. TODO: syllabus="…", checks=("…",) -#}' % idea.number)
        call = ', '.join(args).replace(', \n', ',\n')
        out.append('{%% call S.idea(%s) %%}\n%s\n{%% endcall %%}\n' % (call, _indent(_pretty(body))))

    if questions:
        out.append('{{ S.practice_heading() }}\n')
    idea_sections = {num: sec for num, (home, sec) in idea_home.items() if home == slug}
    lesson_titles = {num: home for num, (home, _sec) in idea_home.items() if home != slug}
    for n, q in enumerate(questions, 1):
        where = f'question {q.number}'
        w = Writer(build, lesson, where, fig_prefix=f'q{n}', sol_cards=sol_cards)
        tag = _caption(build, lesson, where, q.tag_node.children) if q.tag_node is not None else q.tag
        sol = solutions.get(q.number)
        calc = q.calc or (sol is not None and sol.calc)
        args = [str(n), jstr(tag)] + (['calc=True'] if calc else [])
        body = w.nodes(q.body)
        lesson.cards.append((n, q.number))
        parts = ['{#- sheet question %d -#}' % q.number, '{%% call S.card(%s) %%}' % ', '.join(args),
                 _indent(_pretty(body))]
        answers = _answers(build, lesson, where, q, sol)
        if answers:
            parts.append('  {%% call S.reveal("Answers") %%}<p>%s</p>{%% endcall %%}' % answers)
        if sol is not None:
            ws = Writer(build, lesson, f'solution {q.number}', fig_prefix=f's{n}', sol_cards=sol_cards)
            parts.append('  {% call S.reveal("Step-by-step solution") %}')
            if sol.skill:
                parts.append('  <p class="s67-skill">%s</p>' % _text(sol.skill))
            parts.append(_indent(_pretty(ws.nodes(sol.body)), '  '))
            revisit, notes = _revisit(sol.revisit, idea_sections, lesson_titles)
            for note in notes:
                build.warnings.append(f'{slug}, card {n}: {note}')
            if revisit:
                parts.append('  <p class="s67-revisit">%s.</p>' % revisit)
            parts.append('  {% endcall %}')
        parts.append('{% endcall %}\n')
        out.append('\n'.join(parts))
    graphs = (build.src,) if (lesson.explorers or lesson.figs) else ()
    out.append('</div>\n\n{{ S.practise(%s) }}\n{%% endblock %%}\n'
               % (('graphs=(%s,)' % jstr(build.src)) if graphs else ''))
    lesson.template = '\n'.join(out)
    lesson.stubs = write_stubs(build, lesson, ideas, questions, sol_cards)
    return lesson


def _pretty(markup):
    """One block element per line, so the draft reads and diffs well."""
    return re.sub(r'(?<!^)(<(?:p|ul|ol|li|div|table|tr|figure|details)\b)', r'\n\1', markup).replace('\n\n', '\n')


# --- MCQ stubs --------------------------------------------------------------------------------------------------------
def pystr(s):
    if "'" not in s and not s.endswith('\\'):
        return "r'%s'" % s
    if '"' not in s and not s.endswith('\\'):
        return 'r"%s"' % s
    return repr(s)


def _plain(markup):
    """Markup reduced to the stem's form: TeX kept, tags dropped, entities read."""
    return clean(html.unescape(re.sub(r'<[^>]+>', ' ', markup)))


def _stub(lines, ident, stem, answer, quick=False, note=''):
    lines.append(f"    mcq('{ident}', 'TODO', {pystr(stem)},")
    lines.append(f"        ({pystr(answer)}, r'TODO', r'TODO', r'TODO'), 0,")
    lines.append("        r'TODO: the solution, from the sheet',")
    lines.append("        notes={1: r'TODO', 2: r'TODO', 3: r'TODO'}, truth=None, by_hand='TODO'"
                 + (', quick=True' if quick else '') + '),')


def _answer_parts(text):
    """'(a) 120 (b) 60' -> {'a': '120', 'b': '60'}."""
    pieces = re.split(r'\(([a-z])\)\s*', text)
    return {pieces[i]: pieces[i + 1].strip(' ;,') for i in range(1, len(pieces) - 1, 2)}


def write_stubs(build, lesson, ideas, questions, sol_cards=None):
    """MCQ stubs for the bank (plan, section 4 step 6): each key idea's quick check items (candidates for the section's
    Quick Check), then one per practice part with a short answer."""
    pair = build.pair
    solutions = {s.number: s for s in pair.solved}
    lines = ['"""MCQ stubs for %s, from %s (import tool, %s). Rewrite each stem to stand alone, write the three' % (
        lesson.slug, pair.sheet.path.name, datetime.date.today().isoformat()),
        'distractors from named mistakes (the Watch out first), then truth, values and wrong; move the finished items',
        'into generators/eursc/maths67_bank.py (plan, section 5)."""', 'from generators.eursc.maths67_bank import mcq',
        '', 'STUBS = (']
    for n, idea in enumerate(ideas, 1):
        w = Writer(build, lesson, f'stub idea {idea.number}', fig_prefix='stub', sol_cards=sol_cards)
        qc = next((c for c in idea.body if isinstance(c, dom.Node) and c.has_class('qc')), None)
        items = qc.find('ol').kids() if qc is not None and qc.find('ol') is not None else []
        if items:
            lines.append(f'    # section {n} (sheet key idea {idea.number}): its quick check, candidates for the Quick Check')
        for k, li in enumerate(items, 1):
            ans = li.find('details')
            stem = _plain(w.nodes([c for c in li.children if c is not ans]))
            answer = _plain(w.nodes([c for c in ans.children if not (isinstance(c, dom.Node) and c.tag == 'summary')])) \
                if ans is not None else ''
            if NOT_MCQ.search(stem) or not answer:
                lesson.not_mcq.append((f'idea {idea.number} check {k}', 'open answer' if answer else 'no answer'))
                lines.append(f'    # check {k}: "{stem[:60]}…" has an open answer; a step of it may fit.')
                continue
            lesson.stub_count += 1
            _stub(lines, f's{n}_check{k}', stem, answer, quick=True)
    for q in questions:
        w = Writer(build, lesson, f'stub {q.number}', fig_prefix='stub', sol_cards=sol_cards)
        glance = pair.glance.get(q.number, {})
        sol = solutions.get(q.number)
        watch = re.sub(r'^watch out:?\s*', '', _plain(w.nodes(sol.watch)) if sol and sol.watch else '', flags=re.I)
        boxed = _answer_parts(_plain(w.nodes(sol.answer))) if sol is not None and sol.answer else {}
        parts = q.parts or [('', None)]
        for letter, part in parts:
            text = _plain(w.nodes([c for c in part.children if not (isinstance(c, dom.Node) and c.has_class('pl'))])) \
                if part is not None else ''
            lead = _plain(w.nodes(q.lead.children)) if q.lead is not None else ''
            stem = clean(f'{lead} {text}') if part is not None else _plain(w.nodes(q.body))
            answer_nodes = glance.get(letter) or (glance.get('') if not letter or len(glance) == 1 else None)
            answer = _plain(w.nodes(answer_nodes)) if answer_nodes else boxed.get(letter, '')
            if not answer and not letter and sol is not None and sol.answer:
                answer = re.sub(r'^answers?:?\s*', '', _plain(w.nodes(sol.answer)), flags=re.I)
            ref = f'Q{q.number}' + (f'({letter})' if letter else '')
            if NOT_MCQ.search(stem):
                lesson.not_mcq.append((ref, NOT_MCQ.search(stem).group(1)))
                lines.append(f'    # {ref}: "{NOT_MCQ.search(stem).group(1)}", not an MCQ; stays as practice. A Quick '
                             'Check on one key step may fit.')
                continue
            if not answer:
                lesson.not_mcq.append((ref, 'no short answer on the sheet'))
                lines.append(f'    # {ref}: no short answer on the sheet.')
                continue
            lesson.stub_count += 1
            lines.append(f'    # {ref}' + (f' — watch out: {watch}' if watch else ''))
            _stub(lines, f'q{q.number}{letter}', stem, answer)
    lines.append(')')
    return '\n'.join(lines) + '\n'


# --- writing it all out -----------------------------------------------------------------------------------------------
def write(build, out_dir):
    out_dir = Path(out_dir)
    pages = out_dir / 'templates' / 'eursc_maths67'
    figs = pages / 'figures'
    figs.mkdir(parents=True, exist_ok=True)
    for slug, lesson in build.lessons.items():
        (pages / f'{slug}.html').write_text(lesson.template, encoding='utf-8')
        (out_dir / f'{slug}_bank_stubs.py').write_text(lesson.stubs, encoding='utf-8')
    for _slug, result in build.figures:
        (figs / f'{result.name}.svg').write_text(result.svg, encoding='utf-8')
    if build.port is not None and build.port.js:
        js_dir = out_dir / 'static' / 'js' / 's67'
        js_dir.mkdir(parents=True, exist_ok=True)
        (js_dir / f'{build.src}.js').write_text(build.port.js, encoding='utf-8')
    rows = [{'n': f.n, 'file': f.file, 'where': f.where, 'display': f.display, 'tex': f.tex, 'status': f.status,
             'detail': f.detail} for f in build.formulas.values()]
    (out_dir / 'formulas.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding='utf-8')
    return out_dir
