"""European School mathematics S6-S7: the subject `eursc/maths67` (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, Phase 1).

Lesson first (decision D7): a lesson is registered as a topic once its page and its bank exist,
* the page `templates/eursc_maths67/<slug>.html`,
* the bank `maths67_bank.BANKS[<slug>]`, the lesson's MCQs (Quick Checks and practice questions).
The topic's generator serves the bank's practice questions by tier, so the topic page, the Practice Quiz, Quick
Test and set work run as for any other topic. Each lesson belongs to one course (D2), so nothing here depends on the
pupil's course: the 3P/5P setting only decides which course's lessons the Learn page shows.

Generated kinds (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 1). A lesson with kinds (``maths67_kinds``, and the
reused GCSE and S4/S5 slots of ``maths67_kinds_map.REUSE``) serves a band that mixes them with its bank (decision G6):
every kind of the tier, plus bank slots, each drawing one of the tier's bank questions at random, one for every two
kinds (so a quiz is mostly generated). A lesson with no kind keeps serving its bank exactly as before. In multiple
choice mode only the kinds whose questions have options join. Every multiple-choice question carries the notes on its
wrong options (the kind's named slips, or the bank's own notes) as server-only ``option_notes``.
"""
from __future__ import annotations

import math
import random
from pathlib import Path

from generators.eursc import maths67_bank as bank
from generators.eursc import maths67_kinds as kinds_registry
from generators.eursc import maths67_kinds_map as kinds_map
from generators.eursc import maths67_syllabus as syllabus
from generators.shared import option_notes
from generators.shared.utils import make_problem

LEVEL = 'eursc'
SUBJECT = 'maths67'
COURSES = syllabus.COURSES
# Until a pupil has chosen, the Learn page shows 5P, the larger course (as 6P for S4/S5).
DEFAULT_COURSE = '5p'
SHORT = {'3p': '3P', '5p': '5P'}
LABELS = {'3p': '3 periods', '5p': '5 periods'}
BLURBS = {
    '3p': 'Three maths lessons a week: functions, derivatives, probability and statistics, with technology.',
    '5p': 'Five maths lessons a week. Adds complex numbers, sequences, limits, vectors in 2D and 3D, and integration '
          'techniques.',
}
TIERS = ('foundational', 'intermediate', 'difficult')
TEMPLATES = Path(__file__).resolve().parents[2] / 'templates' / 'eursc_maths67'
FIXTURE = syllabus.Lesson('fixture', '3p', 's6', 'AN', 'The power rule (fixture)')


def normalize(value):
    """``'3p'`` or ``'5p'`` for a course name in any case, else None."""
    value = str(value or '').strip().lower()
    return value if value in COURSES else None


def template_name(slug):
    return f'eursc_maths67/{slug}.html'


def has_lesson(slug):
    return (TEMPLATES / f'{slug}.html').is_file() and bool(bank.BANKS.get(slug))


def _option_rows(item):
    return [f'{"ABCD"[i]}  {text}' for i, text in enumerate(item.options)]


def _bank_problem(slug, item):
    problem = make_problem(item.stem, item.solution, item.hint, item.tier, 1, LEVEL, SUBJECT, slug,
                           options=_option_rows(item), correct_answer='ABCD'[item.answer])
    notes = {item.options[i]: f'text:{text}' for i, text in (item.notes or {}).items() if 0 <= i < len(item.options)}
    return option_notes.with_notes(problem, notes)


def _make(slug, item):
    def _fn():
        return _bank_problem(slug, item)
    _fn.__name__ = f'{slug}_{item.id}'
    _fn._kind = 'mcq'
    return _fn


def practice_items(slug, tier):
    """The bank's practice questions of a tier (the Quick Checks stay on the lesson page)."""
    return [item for item in bank.BANKS.get(slug, ()) if item.tier == tier and not item.quick]


def _tier_items(slug, tier):
    items = practice_items(slug, tier)
    if items:
        return items
    order = sorted(TIERS, key=lambda t: abs(TIERS.index(t) - TIERS.index(tier)))
    for other in order:
        items = practice_items(slug, other)
        if items:
            return items
    return []


# ---------------------------------------------------------------------------------------------------------------------
# Generated kinds and reused slots (Phase 1 of the generators plan)
# ---------------------------------------------------------------------------------------------------------------------

OPTION_ANSWERS = ('mcq', 'svg', 'concept')     # the map's formats whose questions have options
# Reused slots: the tier a slot is called at, where the lesson needs another than its band's (the S4/S5 exact values
# use radians from the intermediate tier on), and the words that change for S6-S7.
REUSE_SOURCE_TIER = {'eursc:N35/n35_m_exact': 'intermediate'}
REUSE_WORDS = {
    'gcse': (('Scatter graph', 'Scatter diagram'), ('scatter graph', 'scatter diagram')),
    'eursc:N54/n54_rule': (('bell-shaped (normally distributed)', 'normally distributed'),
                           ('Bell-shaped (normally distributed)', 'Normally distributed'),
                           ('are bell-shaped', 'are normally distributed')),
}


class _Reused:
    """A GCSE or S4/S5 slot that joins an S6-S7 lesson as it is (decision G3), with the map row's wording."""

    def __init__(self, ref, answer):
        self.ref, self.answer = ref, answer
        self.mode = 'mcq' if answer in OPTION_ANSWERS else 'practice'
        source, _, path = ref.partition(':')
        self.source = source
        self.name = path.split('/')[-1]
        self.k = f'R-{source}-{path.split("/")[0]}'          # R-eursc-N20, R-gcse-maths_num_stats_prob_rat

    @property
    def key(self):
        return self.ref

    def words(self):
        return REUSE_WORDS.get(self.ref) or REUSE_WORDS.get(self.source) or ()

    def call(self, tier):
        tier = REUSE_SOURCE_TIER.get(self.ref, tier)
        if self.source == 'eursc':
            from generators.eursc import maths_kinds as MK
            n = self.ref.split(':', 1)[1].split('/')[0]
            fn = next(k.fn for k in MK.all_kinds() if k.n == n and k.name == self.name)
            return fn(tier)
        import importlib
        module = self.ref.split(':', 1)[1].split('/')[0]
        mod = importlib.import_module(f'generators.gcse.{module}')
        out = getattr(mod, self.name)()
        if self.mode == 'practice' and isinstance(out, tuple) and len(out) == 5:
            # a GCSE typed slot (q, s, hint, marks, answer): its topic's own converter gives the answer fields
            convert = next(getattr(mod, n) for n in dir(mod) if n.endswith('_problem_from_output'))
            made = convert(out, tier)
            base = {'question', 'solution', 'hint', 'difficulty', 'marks', 'topic_url', 'topic_name', 'level',
                    'subject', 'topic'}
            return {'q': made['question'], 's': made['solution'], 'hint': made['hint'], 'marks': made['marks'],
                    'extra': {k: v for k, v in made.items() if k not in base}}
        return out


def _reword(text, words):
    for old, new in words:
        text = text.replace(old, new)
    return text


def _kind_problem(slug, kind, tier):
    """One problem of a kind (or a reused slot), labelled with the lesson, carrying its wrong options' notes."""
    with option_notes.capture() as notes:
        out = kind.call(tier) if isinstance(kind, _Reused) else kind.fn(tier)
    words = kind.words() if isinstance(kind, _Reused) else ()
    if isinstance(out, dict):                      # practice(...) or choice(...)
        extra = dict(out['extra'])
        if words and extra.get('options'):
            extra['options'] = [_reword(o, words) for o in extra['options']]
        problem = make_problem(_reword(out['q'], words), _reword(out['s'], words), _reword(out['hint'], words), tier,
                               out['marks'], LEVEL, SUBJECT, slug, **extra)
    else:
        q, sol, hint, marks, opts, letter = out if len(out) == 6 else (*out[:4], out[4]['options'], out[4]['correct'])
        problem = make_problem(_reword(q, words), _reword(sol, words), _reword(hint, words), tier, marks, LEVEL, SUBJECT,
                               slug, options=[_reword(o, words) for o in opts], correct_answer=letter)
    problem = option_notes.with_notes(problem, {_reword(t, words): n for t, n in dict(notes).items()})
    if problem.get('answer_slips'):
        # a slip that some inputs make equal to the key is no slip for this question: its checker would accept it
        from generators.shared.answer_checkers import check_answer
        raw, atype = str(problem['correct_answer_raw']), problem['answer_type']
        problem['answer_slips'] = [pair for pair in problem['answer_slips']
                                   if not check_answer(atype, raw, str(pair[0]).split('|')[0]).get('correct')]
    problem['source_slot'] = kind.key
    return problem


def _kind_fn(slug, kind, tier):
    def _fn():
        return _kind_problem(slug, kind, tier)
    _fn.__name__ = f'{slug}.{kind.k}.{kind.name}.{tier[0]}'
    _fn._kind = 'mcq' if kind.answer in OPTION_ANSWERS else 'typed'
    _fn._randomizable = True
    _fn._fixed_stem = False
    _fn._source = kind
    return _fn


def _bank_slot(slug, tier, n, items):
    def _fn():
        return _bank_problem(slug, random.choice(items))
    _fn.__name__ = f'{slug}.bank{n}.{tier[0]}'
    _fn._kind = 'mcq'
    _fn._randomizable = True
    _fn._fixed_stem = False
    return _fn


def lesson_kinds(slug, tier):
    """The generated kinds and reused slots of one lesson and tier (registry order, then the map's reuse rows)."""
    out = list(kinds_registry.kinds_for(slug, tier))
    letter = tier[0]
    built = set(kinds_registry.lessons_with_kinds())
    if slug in built:
        for ref, _secs, _lines, tiers, answer, _what, _wording in kinds_map.REUSE.get(slug, ()):
            if letter in tiers:
                out.append(_Reused(ref, answer))
    return out


def band(slug, tier, mode='lesson'):
    """The variant callables of one band: the bank alone for a lesson with no kind, else its kinds and bank slots."""
    items = _tier_items(slug, tier)
    found = lesson_kinds(slug, tier)
    if mode == 'mcq':
        found = [k for k in found if k.answer in OPTION_ANSWERS]
    if not found:
        return [_make(slug, item) for item in items]
    fns = [_kind_fn(slug, k, tier) for k in found]
    if items:
        fns += [_bank_slot(slug, tier, n, items) for n in range(min(len(items), max(1, math.ceil(len(found) / 2))))]
    return fns


def variants_for(slug):
    def variants(difficulty, mode='lesson'):
        tier = difficulty if difficulty in TIERS else 'foundational'
        return band(slug, tier, mode)
    return variants


def generator_for(slug):
    variants = variants_for(slug)

    def generate(difficulty, mode='lesson', variant_name=None, rng=None):
        fns = variants(difficulty, mode)
        if not fns:
            raise ValueError(f'no questions in the {slug} bank')
        if variant_name:
            named = [fn for fn in fns if fn.__name__ == variant_name]
            if named:
                return named[0]()
        return (rng or random).choice(fns)()
    return generate


def _entry(lesson, order):
    lines = [line.id for line in syllabus.lines_for(lesson.slug)]
    return {
        'name': lesson.title,
        'order': order,
        'courses': (lesson.course,),
        'placement': {lesson.course: lesson.year},
        'syllabus_ref': {lesson.course: lines},
        'unit_code': lesson.domain,
        'unit_name': syllabus.DOMAINS[lesson.domain],
        'func': generator_for(lesson.slug),
        'variants_func': variants_for(lesson.slug),
        'lesson_bank': True,
    }


def registry_entries():
    """``TOPICS['eursc']['maths67']``: every lesson of the map whose page and bank exist, in syllabus order."""
    out = {}
    for order, lesson in enumerate(syllabus.LESSONS, start=1):
        if has_lesson(lesson.slug):
            out[lesson.slug] = _entry(lesson, order)
    return out


def fixture_entry():
    """The fixture lesson's registry entry. Only the lessons smoke registers it (Phase 1)."""
    return _entry(FIXTURE, 0)


def lesson_meta(slug):
    """The map's lesson for a slug (the fixture included), or None."""
    if slug == FIXTURE.slug:
        return FIXTURE
    return next((lesson for lesson in syllabus.LESSONS if lesson.slug == slug), None)


def syllabus_lines(slug):
    return list(syllabus.lines_for(slug))
