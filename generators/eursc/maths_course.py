"""The European School maths course (4P or 6P) a question is generated for (docs/EURSC_MATHS_S4_S5_PLAN.md, section 6).

One subject, ``eursc/maths``, serves two syllabuses. Its generators read the course from here:

* ``with course('4p'):`` sets it for the code inside (tests, the verification, set work: the teacher picks the
  course when setting work);
* otherwise the resolver the app registers (``set_resolver``) reads the pupil's choice (their settings, or the
  session for a visitor);
* otherwise 6P (decision M3: until a pupil has chosen, show 6P). That fallback is logged.

Like ``variant_utils.whole_pool``, the context variable draws no random number and changes nothing else.
"""
from __future__ import annotations

import contextvars
import logging

COURSES = ('4p', '6p')
DEFAULT_COURSE = '6p'
SHORT = {'4p': '4P', '6p': '6P'}
LABELS = {'4p': '4 periods', '6p': '6 periods'}
# One line on each course for the question pupils answer once (decision M3).
BLURBS = {
    '4p': 'Four maths lessons a week. Quadratics and growth with technology; no vectors or logarithms.',
    '6p': 'Six maths lessons a week. Adds vectors, logarithms, the quadratic formula and more trigonometry.',
}

_COURSE = contextvars.ContextVar('eursc_maths_course', default=None)
_resolver = None
_log = logging.getLogger(__name__)


def normalize(value):
    """``'4p'`` or ``'6p'`` for a course name in any case, else None."""
    value = str(value or '').strip().lower()
    return value if value in COURSES else None


class course:
    """``with course('4p'):`` makes European School maths generate for that course."""

    def __init__(self, value):
        value = normalize(value)
        if value is None:
            raise ValueError('course must be 4p or 6p')
        self.value = value

    def __enter__(self):
        self._token = _COURSE.set(self.value)
        return self

    def __exit__(self, *exc):
        _COURSE.reset(self._token)
        return False


def set_resolver(fn):
    """Register ``fn() -> '4p' | '6p' | None``: the pupil's own choice, read when no ``course()`` is set."""
    global _resolver
    _resolver = fn


def chosen_course():
    """The course set by ``course()`` or chosen by the pupil, or None when neither is known."""
    value = _COURSE.get()
    if value:
        return value
    if _resolver is not None:
        try:
            return normalize(_resolver())
        except Exception:  # noqa: BLE001 - a broken resolver must not stop a question being generated
            _log.exception('eursc maths course resolver failed')
    return None


def current_course():
    """The course to generate for: ``chosen_course()``, else 6P (decision M3, logged)."""
    value = chosen_course()
    if value:
        return value
    _log.info('eursc maths: no course chosen, using %s', DEFAULT_COURSE)
    return DEFAULT_COURSE
