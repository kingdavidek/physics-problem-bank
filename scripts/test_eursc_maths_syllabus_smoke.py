"""European School maths S4-S5: the syllabus map is complete and the reuse list is current.

Checks `generators/eursc/maths_syllabus.py` against the GCSE maths slots: every syllabus
line is served by GCSE slots or a numbered new kind, every reference names a slot or an
MCQ entry, topic placements and course tags agree, and docs/EURSC_MATHS_REUSE.md and the European School pools
(generators/eursc/maths_pools.py) are what `python scripts/eursc_maths_reuse_map.py --write` would write today.
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))
os.chdir(ROOT)
os.environ.setdefault('PB_TESTING', '1')

from gcse_verify import eursc_syllabus as ES  # noqa: E402
from generators.eursc import maths_syllabus as SY  # noqa: E402

DOC = ROOT / 'docs' / 'EURSC_MATHS_REUSE.md'
POOLS = ROOT / 'generators' / 'eursc' / 'maths_pools.py'


def main():
    inv = ES.inventory()
    errors, warnings = ES.check(inv)
    for w in warnings:
        print('warning:', w)
    for e in errors:
        print('FAIL:', e)
    if DOC.read_text(encoding='utf-8') != ES.report(inv):
        errors.append('stale')
        print('FAIL: docs/EURSC_MATHS_REUSE.md is out of date: run python scripts/eursc_maths_reuse_map.py --write')
    if not POOLS.exists() or POOLS.read_text(encoding='utf-8') != ES.pools_source(inv):
        errors.append('stale pools')
        print('FAIL: generators/eursc/maths_pools.py is out of date: run python scripts/eursc_maths_reuse_map.py --write')
    rows = ES.summary(inv)
    print(f'{len(SY.LINES)} syllabus lines, {len(SY.NEW_KINDS)} new kinds; '
          + '; '.join(f'{r["course"]} {r["year"]}: {r["slots"]} slots, {r["new_only"]} lines new only' for r in rows))
    if errors:
        sys.exit(1)
    print('eursc maths syllabus smoke: OK')


if __name__ == '__main__':
    main()
