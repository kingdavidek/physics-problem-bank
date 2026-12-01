"""The European School's own question kinds (docs/EURSC_MATHS_S4_S5_PLAN.md, section 4 and Phase 2).

A kind the GCSE bank does not have (N1 to N71) is written here, in European School wording from the start, in three
domain modules: ``maths_kinds_algebra``, ``maths_kinds_geometry`` and ``maths_kinds_stats``. Each function is tagged
with the kind it serves, the European School topics it joins and the tiers it fits:

* ``@practice_kind('N12', 'polynomials', 'fid')``: ``fn(tier)`` returns ``maths_kinds_common.practice(...)`` (a typed
  answer) or ``choice(...)`` (a pick from fixed options). ``concept=True`` marks a definition or method question that
  the verification cannot re-solve (N11, N43, N66, N67); a band holds at most one.
* ``@mcq_kind('N12', 'polynomials', 'fid')``: ``fn(tier)`` returns the GCSE 6-tuple ``(q, s, hint, marks, options,
  letter)``, its wrong options computed slips with notes.
* ``@concept_items('N43', 'data_collection', 'fid')``: ``fn(tier)`` returns fixed multiple-choice items marked
  ``concept`` (``variant_utils`` keeps them to the band's last slot, as GCSE does with definitions).

A kind joins a (course, topic) only where a syllabus line of that course and topic names it
(``maths_syllabus.LINES``), so no kind leaks into the other course. ``courses=('6p',)`` keeps one function to a
course where the two syllabuses ask for different depths of the same kind (4P has (x + 1)ⁿ only, 6P (a + b)ⁿ).
``generators/eursc/maths.py`` adds the kinds to the pools; ``scripts/gcse_verify/solvers_eursc_maths.py`` re-solves
every computed one from its record.
"""
from __future__ import annotations

import functools
from typing import NamedTuple

from generators.eursc import maths_syllabus as SY

TIER_LETTERS = {'f': 'foundational', 'i': 'intermediate', 'd': 'difficult'}
MODES = ('practice', 'mcq', 'concept_items')
MODULES = ('maths_kinds_algebra', 'maths_kinds_geometry', 'maths_kinds_stats',          # Phase 2 (S4)
           'maths_kinds_algebra_s5', 'maths_kinds_geometry_s5', 'maths_kinds_stats_s5',  # Phase 3 (S5)
           'maths_kinds_algebra_6p', 'maths_kinds_geometry_6p', 'maths_kinds_stats_6p',  # Phase 4 (6P-only S5)
           'maths_kinds_review')                                                          # Phase 6 (review gaps)


class Kind(NamedTuple):
    n: str                  # 'N12'
    topic: str              # a European School topic slug
    tiers: tuple            # full tier names
    mode: str               # one of MODES
    fn: object
    concept: bool = False
    courses: tuple = ()     # empty: every course whose lines name the kind

    @property
    def name(self):
        return self.fn.__name__


_REGISTRY: list = []


def _register(n, topics, tiers, mode, concept=False, courses=()):
    if n not in SY.NEW_KINDS:
        raise ValueError(f'{n} is not a kind of maths_syllabus.NEW_KINDS')
    topics = (topics,) if isinstance(topics, str) else tuple(topics)
    full = tuple(TIER_LETTERS[c] for c in tiers)

    def deco(fn):
        for topic in topics:
            if topic not in SY.TOPIC_PLACEMENT:
                raise ValueError(f'{fn.__name__}: unknown topic {topic}')
            _REGISTRY.append(Kind(n, topic, full, mode, fn, concept, tuple(courses)))
        return fn
    return deco


def practice_kind(n, topics, tiers='fid', *, concept=False, courses=()):
    return _register(n, topics, tiers, 'practice', concept, courses)


def mcq_kind(n, topics, tiers='fid', *, courses=()):
    return _register(n, topics, tiers, 'mcq', courses=courses)


def concept_items(n, topics, tiers='fid', *, courses=()):
    return _register(n, topics, tiers, 'concept_items', True, courses)


@functools.lru_cache(maxsize=None)
def all_kinds():
    """Every registered kind (the domain modules are imported on first use)."""
    import importlib
    for mod in MODULES:
        importlib.import_module(f'generators.eursc.{mod}')
    return tuple(_REGISTRY)


@functools.lru_cache(maxsize=None)
def line_courses(n, topic):
    """The courses with a syllabus line in ``topic`` that names kind ``n``."""
    return tuple(c for c in ('4p', '6p')
                 if any(ln['course'] == c and ln['topic'] == topic and n in ln['new'] for ln in SY.LINES))


def serves(kind, course):
    """True when ``kind`` is served to ``course``: a line of that course and topic names it, and the function is not
    kept to the other course."""
    return course in line_courses(kind.n, kind.topic) and (not kind.courses or course in kind.courses)


@functools.lru_cache(maxsize=None)
def kinds_for(course, topic, tier, mode):
    """The kinds of one (course, topic, tier) in one mode, in registry order."""
    return tuple(k for k in all_kinds() if k.topic == topic and k.mode == mode and tier in k.tiers and serves(k, course))
