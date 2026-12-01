"""European School mathematics S6-S7: the subject `eursc/maths67` (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, Phase 1).

Lesson first (decision D7): a lesson is registered as a topic once its page and its bank exist,
* the page `templates/eursc_maths67/<slug>.html`,
* the bank `maths67_bank.BANKS[<slug>]`, the lesson's MCQs (Quick Checks and practice questions).
The topic's generator serves the bank's practice questions by tier, so the topic page, the Practice Quiz, Quick
Test and set work run as for any other topic. Each lesson belongs to one course (D2), so nothing here depends on the
pupil's course: the 3P/5P setting only decides which course's lessons the Learn page shows.
"""
from __future__ import annotations

import random
from pathlib import Path

from generators.eursc import maths67_bank as bank
from generators.eursc import maths67_syllabus as syllabus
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


def _make(slug, item):
    def _fn():
        return make_problem(item.stem, item.solution, item.hint, item.tier, 1, LEVEL, SUBJECT, slug,
                            options=_option_rows(item), correct_answer='ABCD'[item.answer])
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


def variants_for(slug):
    def variants(difficulty, mode='lesson'):
        tier = difficulty if difficulty in TIERS else 'foundational'
        return [_make(slug, item) for item in _tier_items(slug, tier)]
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
