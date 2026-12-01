"""A revision sheet, read (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, section 4 step 1, and section 16).

Two kinds of sheet are read:

* the first examples (2026-11-16): a sheet with SMIL animations, and its answers in a separate solutions sheet;
* the interactive sheets (v2, 2026-11-28): one file with the key ideas (bullets, formula box, worked example, watch
  out, quick check, an interactive graph), the practice problems and, in Part 3, the worked solutions. The graphs are
  drawn by the page's own script (`graphs.py` ports it).

`read_pair` returns a `Pair`: the header (course, year, title, lede), the key ideas with their figures, the practice
questions with their parts, the answers at a glance and the worked solutions, each numbered as on the sheet. Nothing
is guessed: an element the reader does not know, a number out of sequence or a solution without its question goes
into `issues`, and the command stops on any issue unless told to go on.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import dom, mathml

# Instructions on how pupils work, or about the session: dropped (David's lesson rules), each one listed in the report.
INSTRUCTIONS = (
    r'lined paper', r'show (?:every|all) (?:your )?(?:step|working)s?', r'bring (?:this|the) sheet',
    r'next (?:session|lesson|class)', r'read each idea', r'watch (?:its|the|each) animation', r'before you start',
    r'your teacher', r'in pairs', r'with a partner', r'in class', r'at home', r'homework', r'print (?:this|the) sheet',
    r'hand (?:it )?in', r'self-check', r'tick each statement',
)
INSTRUCTION = re.compile(r'\b(?:%s)\b' % '|'.join(INSTRUCTIONS), re.I)
PART_WORDING = re.compile(r'\bPart\s*[123]\b', re.I)


@dataclass
class Figure:
    """A drawing saved in the page: an SVG, slimmed into its own file."""
    svg: dom.Node
    caption_anim: str = ''
    caption_still: str = ''
    caption: list = None          # figcaption nodes, when the caption is not split into animated and still


@dataclass
class Graph:
    """A graph the page's script draws: an explorer (`data-x`, interactive) or a scripted figure (`data-fig`)."""
    kind: str                     # 'explorer' | 'fig'
    name: str
    node: dom.Node
    caption: list = None


@dataclass
class Idea:
    number: int
    title: str
    body: list            # the idea's text: nodes of .itext without its heading
    figure: object        # Figure, Graph or None
    textonly: bool
    heading: dom.Node = None


@dataclass
class Question:
    number: int
    tag: str
    calc: bool
    body: list            # nodes of .qbody
    parts: list           # [(letter, part node)]
    lead: dom.Node = None  # the paragraph before the parts ("Differentiate:"), for MCQ stubs
    tag_node: dom.Node = None


@dataclass
class Solution:
    number: int
    skill: str
    body: list            # the solution's blocks in order (steps, answer, watch out, figures, ...), head left out
    answer: list          # the Answer box, if any
    watch: list           # the Watch out box, if any
    revisit: str
    calc: bool = False


@dataclass
class SheetFile:
    path: Path
    size: int
    sha256: str
    root: dom.Node


@dataclass
class Pair:
    sheet: SheetFile
    solutions: SheetFile          # the same file for a v2 sheet
    course: str = ''
    year: str = ''
    title: str = ''
    lede: str = ''
    ideas: list = field(default_factory=list)
    questions: list = field(default_factory=list)
    glance: dict = field(default_factory=dict)       # question number -> {letter or '': [nodes]}
    solved: list = field(default_factory=list)
    dropped: list = field(default_factory=list)      # (where, text) taken out: chrome, part intros, instructions
    issues: list = field(default_factory=list)
    interactive: bool = False
    script: str = ''                                  # the page's script (v2), ported by graphs.py
    v2: bool = False
    colours: tuple = ('', '')                         # the sheet's --accent and --alt, as colour families

    def files(self):
        return [self.sheet] if self.solutions is self.sheet else [self.sheet, self.solutions]


def load(path):
    path = Path(path)
    data = path.read_bytes()
    return SheetFile(path, len(data), hashlib.sha256(data).hexdigest(), dom.parse(data.decode('utf-8')))


def family(hex_colour):
    """A colour's family by its hue, for the Problem Bank token of the same family: '#047857' -> 'green'."""
    m = re.fullmatch(r'#?([0-9a-f]{6}|[0-9a-f]{3})', (hex_colour or '').strip().lower())
    if not m:
        return ''
    h = m.group(1)
    h = ''.join(c * 2 for c in h) if len(h) == 3 else h
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    hi, lo = max(r, g, b), min(r, g, b)
    if hi - lo < 0.08:
        return ''
    if hi == r:
        hue = (60 * (g - b) / (hi - lo)) % 360
    elif hi == g:
        hue = 60 * (b - r) / (hi - lo) + 120
    else:
        hue = 60 * (r - g) / (hi - lo) + 240
    for limit, name in ((15, 'red'), (65, 'amber'), (165, 'green'), (198, 'teal'), (232, 'blue'), (252, 'indigo'),
                        (290, 'violet'), (345, 'red'), (360, 'red')):
        if hue < limit:
            return name
    return ''


def _colours(root):
    css = ' '.join(n.text() for n in root.find_all('style'))
    found = []
    for var in ('--accent', '--alt'):
        m = re.search(r':root\s*\{[^}]*?%s\s*:\s*(#[0-9a-fA-F]{3,6})' % var, css)
        found.append(family(m.group(1)) if m else '')
    return tuple(found)


def text_of(node):
    """Readable text of a node with each formula written as [math]."""
    if isinstance(node, str):
        return node
    if node.tag == 'mjx-container':
        return '[math]'
    return ''.join(text_of(c) for c in node.children)


def clean(s):
    return re.sub(r'\s+', ' ', s).strip()


class _Reader:
    """Walks one file, marking what it has taken, so whatever is left can be reported."""

    def __init__(self, pair, sheet_file, label):
        self.pair = pair
        self.file = sheet_file
        self.label = label
        self.taken = set()
        body = sheet_file.root.find('body')
        self.body = body if body is not None else sheet_file.root

    def take(self, node):
        if node is not None:
            self.taken.add(id(node))
        return node

    def issue(self, text):
        self.pair.issues.append(f'{self.label}: {text}')

    def drop(self, node, why):
        if node is not None:
            self.take(node)
            text = clean(text_of(node))
            if text:
                self.pair.dropped.append((f'{self.label}, {why}', text))

    def chrome(self):
        """The parts every sheet has and no lesson keeps."""
        for node in self.body.find_all('svg'):
            if node.get('id') == 'MJX-SVG-global-cache' or (node.get('style') or '').replace(' ', '') == 'display:none;':
                self.take(node)
        for node in self.file.root.find_all(('style', 'title', 'head')):
            self.take(node)
        scripts = self.file.root.find_all('script')
        if scripts:
            self.pair.interactive = True
            for s in scripts:
                self.take(s)
            if len(scripts) > 1 or scripts[0].get('src'):
                self.issue(f'{len(scripts)} scripts, or one loaded from a file: the graphs port reads one inline script')
            self.pair.script = scripts[0].text()
        top = self.body.find(cls='top')
        if top is None:
            self.issue('no header (.top)')
        else:
            self.drop(top.find(cls='kind'), 'header')
            self.drop(top.find(cls='fields'), 'header')
            self.take(top)
        for cls in ('selfcheck', 'foot', 'seq', 'ican'):
            for node in self.body.find_all(cls=cls):
                self.drop(node, {'seq': 'the sheet series', 'ican': '"I can" list'}.get(cls, cls))
        for node in self.body.find_all('button'):
            self.drop(node, 'button')
        for node in self.body.find_all('a', cls='sollink'):
            self.take(node)
        return top

    def leftovers(self):
        """Text that sits in no part the reader took."""
        def walk(node, inside):
            inside = inside or id(node) in self.taken
            for c in node.children:
                if isinstance(c, dom.Node):
                    walk(c, inside)
                elif not inside and c.strip():
                    where = node.tag + ''.join('.' + k for k in node.classes())
                    self.issue(f'unrecognised content in <{where}>: {clean(c)[:70]!r}')
        walk(self.body, False)


def _number(text, what, reader):
    m = re.search(r'\d+', text or '')
    if not m:
        reader.issue(f'{what} without a number: {clean(text or "")[:40]!r}')
        return None
    return int(m.group())


def _figure(container, reader):
    """The figure of a key idea: a scripted graph, or a saved SVG drawing."""
    graph = container.find(cls='explorer')
    scripted = next((n for n in container.iter() if n.get('data-fig')), None)
    if graph is not None or scripted is not None:
        node = graph if graph is not None else scripted
        kind, name = ('explorer', node.get('data-x')) if graph is not None else ('fig', node.get('data-fig'))
        if not name:
            reader.issue('an explorer without its data-x name')
        reader.take(node)
        fig = Graph(kind, name or '', node)
        holder = node.closest('figure')
    else:
        svg = container.find('svg', cls='plot') or container.find('svg')
        if svg is None:
            return None
        reader.take(svg)
        fig = Figure(svg)
        holder = svg.closest('figure') or svg.parent
    cap = holder.find('figcaption') if holder is not None else None
    if cap is not None:
        reader.take(cap)
        anim, still = cap.find(cls='cap-anim'), cap.find(cls='cap-still')
        if isinstance(fig, Figure) and (anim is not None or still is not None):
            fig.caption_anim = clean(text_of(anim)) if anim else ''
            fig.caption_still = clean(text_of(still)) if still else ''
        else:
            fig.caption = cap.children
    if holder is not None and holder.tag == 'figure':
        reader.take(holder)
    return fig


def _sequence(numbers, what, reader):
    numbers = [n for n in numbers if n is not None]
    if numbers != list(range(1, len(numbers) + 1)):
        reader.issue(f'{what} numbered {numbers}, not 1 to {len(numbers)}')


def read_sheet(pair, reader):
    top = reader.chrome()
    pill = top.find(cls='pill') if top is not None else None
    m = re.search(r'S\s*([67])\b.*?\b([35])\s*P\b', text_of(pill) if pill else '', re.I)
    if m:
        pair.year, pair.course = 's' + m.group(1), m.group(2) + 'p'
        reader.take(pill)
    else:
        reader.issue(f'the header pill does not name an S6/S7 course: {clean(text_of(pill)) if pill else None!r}')
    h1 = reader.body.find('h1')
    title = clean(text_of(h1)) if h1 else ''
    number = re.match(r'^\d+\s*[·.:]\s*', title)     # "5 · The Derivative Function": the series number goes
    if number:
        pair.dropped.append((f'{reader.label}, title', number.group().strip()))
    pair.title = title[number.end():] if number else title
    reader.take(h1)
    lede = reader.body.find(cls='lede')
    if lede is not None:
        reader.take(lede)
        kept = []
        for sentence in re.split(r'(?<=[.!?])\s+', clean(text_of(lede))):
            if PART_WORDING.search(sentence) or INSTRUCTION.search(sentence):
                pair.dropped.append((f'{reader.label}, lede', sentence))
            elif sentence:
                kept.append(sentence)
        pair.lede = ' '.join(kept)
    for h in reader.body.find_all('h2', cls='part-h'):
        reader.take(h)
    for p in reader.body.find_all(cls='part-intro'):
        reader.drop(p, 'part intro')

    for section in reader.body.find_all('section', cls='idea'):
        reader.take(section)
        itext = section.find(cls='itext')
        head = section.find(cls='ih')
        if itext is None or head is None:
            reader.issue('a key idea without .itext or .ih')
            continue
        n = _number(text_of(head.find(cls='inum')), 'a key idea', reader)
        title = clean(text_of(head.find('h3'))) if head.find('h3') else ''
        body = [c for c in itext.children if c is not head]
        outside = [k for k in section.kids() if k is not itext]
        figure = None
        if outside:
            holder = dom.Node('#group')
            holder.children = outside
            figure = _figure(holder, reader)
            if figure is None or len([k for k in outside if k.tag in ('figure', 'svg', 'div')]) > 1:
                reader.issue(f'key idea {n}: {len(outside)} blocks beside the text, where one figure is expected')
        pair.ideas.append(Idea(n, title, body, figure, figure is None, head.find('h3')))
    _sequence([i.number for i in pair.ideas], 'key ideas', reader)

    for li in reader.body.find_all('li', cls='q'):
        reader.take(li)
        head, body = li.find(cls='qhead'), li.find(cls='qbody')
        if head is None or body is None:
            reader.issue('a question without .qhead or .qbody')
            continue
        n = _number(text_of(head.find(cls='qn')), 'a question', reader)
        tag = clean(text_of(head.find(cls='tag'))) if head.find(cls='tag') else ''
        parts = []
        seen = set()
        for ul in body.find_all('ul', cls='parts') + body.find_all(cls='inline-parts'):
            if id(ul) in seen:
                continue
            seen.add(id(ul))
            for part in ul.kids():
                pl = part.find(cls='pl')
                letter = re.search(r'[a-z]', text_of(pl)) if pl else None
                if letter:
                    parts.append((letter.group(), part))
        first = body.kids()[0] if body.kids() else None
        lead = first if first is not None and first.tag == 'p' else None
        pair.questions.append(Question(n, tag, head.find(cls='calc') is not None, body.children, parts, lead,
                                       head.find(cls='tag')))
    _sequence([q.number for q in pair.questions], 'questions', reader)
    for grid in reader.body.find_all(cls='qgrid'):
        reader.take(grid)
    for h in reader.body.find_all('h3', cls='more-h'):
        if h.closest('section') is None:
            reader.drop(h, 'a heading between the practice problems')      # "More practice": the cards run on


def _split_parts(cell):
    """An answers-at-a-glance cell split at its (a), (b), ... labels: {letter or '': [nodes]}."""
    out, letter = {}, ''
    for c in cell.children:
        label = re.fullmatch(r'\s*\(([a-z])\)\s*', text_of(c)) if isinstance(c, dom.Node) and c.tag in ('b', 'strong') \
            else None
        if label:
            letter = label.group(1)
            out.setdefault(letter, [])
            continue
        out.setdefault(letter, []).append(c)
    if '' in out and not ''.join(text_of(c) for c in out['']).strip() and len(out) > 1:
        del out['']
    return out


def _split_semicolons(cell):
    """A v2 glance cell, "24; 36": its answers in order, split at the semicolons of its text."""
    groups, cur = [], []
    for c in cell.children:
        if isinstance(c, str) and ';' in c:
            pieces = c.split(';')
            cur.append(pieces[0])
            for piece in pieces[1:]:
                groups.append(cur)
                cur = [piece]
        else:
            cur.append(c)
    groups.append(cur)
    return [g for g in groups if clean(''.join(text_of(x) for x in g))]


def _glance(table, pair, reader):
    reader.take(table)
    for tr in table.find_all('tr'):
        cells = [c for c in tr.kids() if c.tag in ('td', 'th')]
        if len(cells) < 2 or not re.fullmatch(r'\s*Q?\s*\d+\s*', text_of(cells[0])):
            continue
        n = int(re.search(r'\d+', text_of(cells[0])).group())
        if any(re.fullmatch(r'\s*\(([a-z])\)\s*', text_of(c)) for c in cells[-1].kids() if c.tag in ('b', 'strong')):
            pair.glance[n] = _split_parts(cells[-1])
        else:
            pair.glance[n] = {'': cells[-1].children, '#': _split_semicolons(cells[-1])}


def _solution(node, pair, reader):
    reader.take(node)
    head = node.find(cls='sol-h')
    if head is None:
        reader.issue('a solution without .sol-h')
        return
    n = _number(text_of(head.find(cls='qn') or head), 'a solution', reader)
    skill = clean(text_of(head.find(cls='skill'))) if head.find(cls='skill') else ''
    body = []
    for c in node.children:
        if c is head or (isinstance(c, dom.Node) and (c.has_class('restate') or c.has_class('revisit'))):
            continue
        body.append(c)
    answer, watch, revisit = node.find(cls='answer'), node.find(cls='watch'), node.find(cls='revisit')
    pair.solved.append(Solution(n, skill, body, answer.children if answer else [], watch.children if watch else [],
                                clean(text_of(revisit)) if revisit else '', head.find(cls='calc') is not None))
    if not pair.v2 and answer is None:
        reader.issue(f'solution {n} has no answer box')


def read_solutions(pair, reader, own_chrome=True):
    if own_chrome:
        reader.chrome()
        for node in reader.body.find_all(('h1', 'h2')):
            reader.take(node)
    for table in reader.body.find_all('table', cls='glance'):
        holder = table.closest('details')
        if holder is not None and holder.has_class('sol') and holder.find(cls='qn') is None:
            reader.take(holder)                              # v2: "Answers at a glance" folded in its own details
            if holder.find('summary') is not None:
                reader.take(holder.find('summary'))
        _glance(table, pair, reader)
    for node in reader.body.find_all(('section', 'details'), cls='sol'):
        if node.find(cls='qn') is None and node.find('table', cls='glance') is not None:
            continue
        _solution(node, pair, reader)
    section = reader.body.find('section', cls='solutions')
    if section is not None:
        reader.take(section)
        for node in section.kids():
            if node.tag == 'h2':
                reader.take(node)
    reader.leftovers()


def read_pair(sheet_path, solutions_path=None):
    """A sheet and its solutions sheet, or a v2 sheet that holds its own solutions (solutions_path None or equal)."""
    sheet_file = load(sheet_path)
    one_file = solutions_path is None or Path(solutions_path).resolve() == Path(sheet_path).resolve()
    pair = Pair(sheet_file, sheet_file if one_file else load(solutions_path))
    reader = _Reader(pair, pair.sheet, pair.sheet.path.name)
    pair.v2 = one_file
    pair.colours = _colours(sheet_file.root)
    read_sheet(pair, reader)
    if one_file:
        if not pair.interactive and reader.body.find(cls='sol') is None:
            reader.issue('no solutions in this file, and no solutions sheet given')
        read_solutions(pair, reader, own_chrome=False)
    else:
        if pair.interactive:
            reader.issue('a page with a script, given with a separate solutions sheet: an interactive sheet holds its '
                         'own solutions, a first-example sheet has no script')
        reader.leftovers()
        read_solutions(pair, _Reader(pair, pair.solutions, pair.solutions.path.name))
    asked = {q.number: q for q in pair.questions}
    for s in pair.solved:
        if s.number not in asked:
            pair.issues.append(f'solution {s.number} has no question')
    _sequence([s.number for s in pair.solved], 'solutions', reader)
    for n in sorted(set(asked) - {s.number for s in pair.solved}):
        pair.issues.append(f'question {n} has no solution')
    if not pair.v2:
        for n in sorted(set(asked) - set(pair.glance)):
            pair.issues.append(f'question {n} is not in the answers at a glance')
    # a v2 glance row gives the answers in order: one per part when the counts agree
    for n, row in pair.glance.items():
        if '#' in row:
            q = asked.get(n)
            answers = row.pop('#')
            if q is not None and q.parts and len(answers) == len(q.parts):
                del row['']
                for (letter, _part), nodes in zip(q.parts, answers):
                    row[letter] = nodes
    return pair


def formula_count(pair):
    return sum(len(mathml.formulas(f.root)) for f in pair.files())
