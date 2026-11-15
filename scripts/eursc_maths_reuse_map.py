"""European School maths S4-S5 syllabus map: check it and write the slot-by-slot reuse list.

    python scripts/eursc_maths_reuse_map.py            # check and print the summary
    python scripts/eursc_maths_reuse_map.py --write    # also write docs/EURSC_MATHS_REUSE.md and the pools

The map is `generators/eursc/maths_syllabus.py`; the plan is docs/EURSC_MATHS_S4_S5_PLAN.md (Phase 0).
"""
import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))
os.chdir(ROOT)
os.environ.setdefault('PB_TESTING', '1')

from gcse_verify import eursc_syllabus as ES  # noqa: E402

DOC = ROOT / 'docs' / 'EURSC_MATHS_REUSE.md'
POOLS = ROOT / 'generators' / 'eursc' / 'maths_pools.py'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--write', action='store_true', help='write docs/EURSC_MATHS_REUSE.md and generators/eursc/maths_pools.py')
    ap.add_argument('--runs', type=int, default=ES.RUNS)
    args = ap.parse_args()
    inv = ES.inventory(args.runs)
    errors, warnings = ES.check(inv)
    for r in ES.summary(inv):
        print(f'{r["course"]} {r["year"]}: {r["lines"]} lines ({r["reuse_only"]} reuse only, {r["reuse_and_new"]} reuse and new, '
              f'{r["new_only"]} new only); {r["slots"]} GCSE slots, {r["mcq"]} MCQ entries, {r["flagged"]} need wording; '
              f'new kinds {" ".join(r["kinds"])}')
    for w in warnings:
        print('warning:', w)
    for e in errors:
        print('error:', e)
    if args.write:
        DOC.write_text(ES.report(inv), encoding='utf-8')
        POOLS.write_text(ES.pools_source(inv), encoding='utf-8')
        print('wrote', DOC.relative_to(ROOT), 'and', POOLS.relative_to(ROOT))
    print(f'{len(errors)} errors, {len(warnings)} warnings')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
