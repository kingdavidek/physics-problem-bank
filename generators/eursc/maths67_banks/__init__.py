"""European School mathematics S6-S7: the lessons' MCQs, one module per lesson (Phase 4, 2026-11-28).

Each module `lesson_<slug>.py` sets ``SLUG`` (the lesson's slug in the map) and ``ITEMS`` (its Quick Checks, with
``quick=True``, and its practice questions). `load()` gathers them; `maths67_bank.BANKS` is built from it. The rules
for an item are in `maths67_bank`'s docstring; `scripts/test_eursc_maths67_lessons_smoke.py` checks every item.
"""
import importlib
import pkgutil
from collections import namedtuple

MCQ = namedtuple('MCQ', 'id tier stem options answer solution hint notes truth values wrong by_hand quick')


def mcq(id, tier, stem, options, answer, solution, hint='', notes=None, truth=None, values=None, wrong=None,
        by_hand='', quick=False):
    return MCQ(id, tier, stem, tuple(options), answer, solution, hint, dict(notes or {}), truth,
               tuple(values) if values else None, dict(wrong or {}), by_hand, quick)


def load():
    """{slug: items} for every lesson module of this package."""
    banks = {}
    for info in sorted(pkgutil.iter_modules(__path__), key=lambda i: i.name):
        if not info.name.startswith('lesson_'):
            continue
        module = importlib.import_module(f'{__name__}.{info.name}')
        if module.SLUG in banks:
            raise ValueError(f'two bank modules for {module.SLUG}')
        banks[module.SLUG] = tuple(module.ITEMS)
    return banks
