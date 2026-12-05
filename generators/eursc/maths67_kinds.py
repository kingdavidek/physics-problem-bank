"""European School maths S6-S7: the registry of question kinds (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 1).

A kind is written for a row of the map (`maths67_kinds_map.KINDS`): its K-number names the lesson it joins, its
syllabus lines, the tiers it may serve and its answer format. The decorators below take the K-number and check the
function against that row when it registers, so a kind cannot join another lesson, a tier its row does not give, or
the wrong mode:

* ``@practice_kind('K3')``: ``fn(tier)`` returns ``maths_kinds_common.practice(...)`` (a typed answer, its
  ``answer_type`` the checker the map's format names) or ``choice(...)`` (a pick from fixed options). A row whose
  format is ``concept`` registers with ``concept=True``: a definition or method question no solver can work out again
  (at most one per band, as S4/S5).
* ``@mcq_kind('K13')``: ``fn(tier)`` returns the 6-tuple ``(q, s, hint, marks, options, letter)``, its wrong options
  computed slips with notes (``maths_kinds_common.opts`` / ``sopts``, note ids ``k67.*`` from ``maths67_notes``).

``tiers`` defaults to the row's tiers; a K-number may have several functions (one per tier, say), and the coverage
smoke checks that together they serve every tier of the row. Each kind records its inputs with ``record('m67_...')``
for ``scripts/gcse_verify/solvers_eursc_maths67.py``, which works the answer out again from them.

The domain modules are imported on first use; the lessons with no kind yet keep serving their banks unchanged.
"""
from __future__ import annotations

import functools
from typing import NamedTuple

from generators.eursc import maths67_kinds_map as KM

TIER_LETTERS = KM.TIERS
MODES = ('practice', 'mcq')
# Domain modules, phase by phase (2a: S7 5P, 3a: S7 3P, 2b/3b: the S7 second wave, 4a: S6 5P, ...).
MODULES = ('maths67_kinds_s7_5p_algebra', 'maths67_kinds_s7_5p_analysis', 'maths67_kinds_s7_5p_geometry',
           'maths67_kinds_s7_5p_stats', 'maths67_kinds_s7_3p_analysis', 'maths67_kinds_s7_3p_stats',
           'maths67_kinds_s7_5p_analysis2', 'maths67_kinds_s7_3p_analysis2', 'maths67_kinds_s6_5p_algebra',
           'maths67_kinds_s6_5p_functions', 'maths67_kinds_s6_5p_calculus',
           'maths67_kinds_s6_5p_geometry', 'maths67_kinds_s6_5p_probability')

# The checker each typed answer format is marked with; the map's own list (ANSWERS) says the same in words.
CHECKER = {
    'num': ('number', 'fraction'), 'approx': ('rounded',), 'gdc': ('rounded',), 'exact': ('exact_value',),
    'pi': ('pi_multiple',), 'expr': ('expression',), 'pt': ('point',), 'vec': ('vector', 'vector3'),
    'list': ('exact_list',), 'cplx': ('complex',), 'intv': ('interval',), 'lim': ('limit',), 'dir': ('direction',),
    'plane': ('plane',),
}

_ROWS = {row[0]: (slug,) + row for slug, rows in KM.KINDS.items() for row in rows}


class Kind(NamedTuple):
    k: str                  # 'K3'
    lesson: str             # the lesson slug of the map row
    tiers: tuple            # full tier names
    mode: str               # one of MODES
    fn: object
    answer: str             # the map row's answer format
    concept: bool = False

    @property
    def name(self):
        return self.fn.__name__

    @property
    def key(self):
        return f'{self.k}/{self.name}'


_REGISTRY: list = []


def row(k):
    """The map row of a K-number: (lesson, K, name, sections, lines, tiers, answer, what)."""
    if k not in _ROWS:
        raise ValueError(f'{k} is not a kind of maths67_kinds_map.KINDS')
    return _ROWS[k]


def _register(k, tiers, mode, concept=False):
    lesson, _k, _name, _secs, _lines, map_tiers, answer, _what = row(k)
    tiers = tiers or map_tiers
    if any(t not in map_tiers for t in tiers):
        raise ValueError(f'{k}: tiers {tiers!r} are not all among the map\'s {map_tiers!r}')
    if answer in ('mcq', 'svg') and mode != 'mcq':
        raise ValueError(f'{k}: the map gives it multiple choice ({answer}); register it with @mcq_kind')
    if answer == 'concept' and not (mode == 'practice' and concept):
        raise ValueError(f'{k}: the map marks it concept; register it with @practice_kind(..., concept=True)')
    if answer in KM.TYPED and mode != 'practice':
        raise ValueError(f'{k}: the map gives it a typed answer ({answer}); register it with @practice_kind')
    full = tuple(TIER_LETTERS[c] for c in tiers)

    def deco(fn):
        _REGISTRY.append(Kind(k, lesson, full, mode, fn, answer, concept))
        return fn
    return deco


def practice_kind(k, tiers=None, *, concept=False):
    return _register(k, tiers, 'practice', concept)


def mcq_kind(k, tiers=None):
    return _register(k, tiers, 'mcq')


@functools.lru_cache(maxsize=None)
def all_kinds():
    """Every registered kind (the domain modules are imported on first use)."""
    import importlib
    for mod in MODULES:
        importlib.import_module(f'generators.eursc.{mod}')
    return tuple(_REGISTRY)


@functools.lru_cache(maxsize=None)
def kinds_for(lesson, tier, mode=None):
    """The kinds of one lesson and tier, in registry order (``mode`` None: both modes)."""
    return tuple(k for k in all_kinds() if k.lesson == lesson and tier in k.tiers and (mode is None or k.mode == mode))


def lessons_with_kinds():
    return {k.lesson for k in all_kinds()}
