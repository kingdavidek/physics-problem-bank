"""European School maths syllabus map: resolve `generators/eursc/maths_syllabus.py` against the GCSE slots.

Phase 0 of docs/EURSC_MATHS_S4_S5_PLAN.md. `inventory()` generates every GCSE maths
practice slot and MCQ entry a few times and records its families and wording flags;
`resolve()` turns each syllabus line's references into slots; `check()` lists what is
wrong with the map; `report()` writes the slot-by-slot list (docs/EURSC_MATHS_REUSE.md).
"""
from __future__ import annotations

import collections
import re

from generators.eursc import maths_syllabus as SY

from . import coverage, harness, mcq
from .latex import plain

RUNS = 12
TIER_LETTER = {'foundational': 'f', 'intermediate': 'i', 'difficult': 'd'}
FLAGS = {
    # "foot" alone is the foot of a ladder; feet, ft, oz and lb count only after a number.
    'imperial': re.compile(r'\b(miles?|mph|inch(es)?|yards?|stones?|ounces?|gallons?|pints?)\b|\d ?(feet|ft|oz|lbs?)\b|pounds? \(lb\)', re.I),
    # A price in pence ("45p"), not an algebraic term ("-3p = 15", "2p + 1").
    'money_gbp': re.compile(r'£|\bpence\b|\bpenny\b|(?<![-+−×=(\w])\b\d+p\b(?!\s*[=+\-−×)^])|\bpounds\b(?! \(lb\))'),
    'standard_form': re.compile(r'standard form', re.I),
    'line_c': re.compile(r'mx ?\+ ?c\b|\bc is the y-intercept', re.I),
    'uk_context': re.compile(r'Year 1[01]\b|\bNHS\b|\bLondon\b|\bManchester\b|\bBirmingham\b|\bUK\b|Britain|\bVAT\b'),
    'gcse_word': re.compile(r'\bGCSE\b'),
    'bidmas': re.compile(r'\bBI[DM]MAS\b|\bBODMAS\b'),
    'bearing': re.compile(r'\bbearings?\b', re.I),
}


def _family(rec):
    f = rec['family']
    if f in ('alg', 'alg_form_expr') and rec['inputs'].get('task'):
        f = f'{f}:{rec["inputs"]["task"]}'
    return f


def _families(recs):
    return {_family(r) for r in recs if not r['family'].endswith('_drawn')}


def _text(p):
    parts = [p.get(k) for k in ('question', 'solution', 'hint', 'explanation', 'options', 'correct_answer')]
    return plain(' '.join(str(x) for x in parts if x))


def _flags(text):
    return {k for k, pat in FLAGS.items() if pat.search(text)}


def inventory(runs=RUNS):
    """Families and wording flags of every GCSE maths practice slot (keyed `slug/fn`) and MCQ entry."""
    practice = {}
    for s in harness.enumerate_slots():
        if s.mode != 'standard':
            continue
        e = practice.setdefault(s.key, {'slug': s.slug, 'fn': s.fn, 'tiers': set(), 'families': set(),
                                        'flags': collections.Counter(), 'runs': 0, 'raised': 0})
        e['tiers'].add(s.tier)
        for r in range(runs):
            try:
                p, recs = harness.generate(s, r)
            except Exception:
                e['raised'] += 1
                continue
            e['runs'] += 1
            e['families'] |= _families(recs)
            for f in _flags(_text(p)):
                e['flags'][f] += 1
    entries = []
    for slug in sorted(harness.topics()):
        for tier in harness.TIERS:
            if slug in mcq.BANK_REFS:
                pool, procs = coverage.dispatch_pool(slug, tier)
                for it in pool:
                    text = plain(' '.join(str(it.get(k, '')) for k in ('q', 'opts', 'sol', 'hint')))
                    entries.append({'slug': slug, 'tier': tier, 'kind': 'bank', 'id': mcq.item_digest(it),
                                    'q': plain(it.get('q', '')), 'raw_q': it.get('q', ''), 'families': set(),
                                    'flags': _flags(text)})
                for fn in procs:
                    p, recs = harness.generate_callable(slug, fn, 11)
                    entries.append({'slug': slug, 'tier': tier, 'kind': 'proc', 'id': fn.__name__, 'q': plain(p['question']),
                                    'families': _families(recs), 'flags': _flags(_text(p))})
            else:
                direct = mcq.direct_entries(slug, tier)
                for v in harness.topics()[slug]['variants_func'](tier, 'mcq') or []:
                    for e in direct.get(v.__name__) or [v]:
                        try:
                            p, recs = harness.generate_callable(slug, e, 11)
                        except Exception:
                            continue
                        entries.append({'slug': slug, 'tier': tier, 'kind': 'direct', 'id': f'{v.__name__}:{getattr(e, "__name__", "")}',
                                        'q': plain(p['question']), 'families': _families(recs), 'flags': _flags(_text(p))})
    return {'practice': practice, 'mcq': entries, 'runs': runs}


def _parse(ref):
    neg = ref.startswith('-')
    r = ref[1:] if neg else ref
    if '~' in r:
        slug, arg = r.split('~', 1)
        return neg, 'bank', slug, arg
    if '/' in r.split(':', 1)[0]:
        slug, arg = r.split('/', 1)
        return neg, 'fn', slug, arg
    slug, arg = r.split(':', 1)
    return neg, 'family', slug, arg


def match(ref, inv):
    """(practice slot keys, MCQ entry indexes) that one reference names (ignores the leading '-')."""
    _, kind, slug, arg = _parse(ref)
    keys, idx = set(), set()
    if kind == 'family':
        keys = {k for k, e in inv['practice'].items() if e['slug'] == slug and arg in e['families']}
        idx = {i for i, m in enumerate(inv['mcq']) if m['slug'] == slug and arg in m['families']}
    elif kind == 'fn':
        if f'{slug}/{arg}' in inv['practice']:
            keys = {f'{slug}/{arg}'}
        idx = {i for i, m in enumerate(inv['mcq']) if m['slug'] == slug and m['kind'] == 'direct' and m['id'].split(':')[0] == arg}
    else:
        rx = re.compile(arg, re.I)
        idx = {i for i, m in enumerate(inv['mcq']) if m['slug'] == slug and m['kind'] == 'bank' and rx.search(m['q'])}
    return keys, idx


def excluded(inv):
    """(practice slot keys, MCQ entry indexes) that ``SY.EXCLUDED`` keeps out of every European School pool."""
    keys, idx = set(), set()
    for ref in SY.EXCLUDED:
        k, i = match(ref, inv)
        keys |= k
        idx |= i
    return keys, idx


def resolve(line, inv, *, with_excluded=False):
    """(practice slot keys, MCQ entry indexes) that serve ``line``; ``SY.EXCLUDED`` is left out unless asked for."""
    keys, idx, drop_k, drop_i = set(), set(), set(), set()
    if not with_excluded:
        drop_k, drop_i = excluded(inv)
        drop_k, drop_i = set(drop_k), set(drop_i)
    for ref in line['reuse']:
        k, i = match(ref, inv)
        if ref.startswith('-'):
            drop_k |= k
            drop_i |= i
        else:
            keys |= k
            idx |= i
    return keys - drop_k, idx - drop_i


def check(inv):
    """Errors in the map (an empty list means Phase 0's done-when holds) and warnings."""
    errors, warnings = [], []
    topics = harness.topics()
    ids = [ln['id'] for ln in SY.LINES]
    for d in {i for i in ids if ids.count(i) > 1}:
        errors.append(f'{d}: duplicate line id')
    used_kinds = collections.defaultdict(set)
    placed = collections.defaultdict(set)
    for ln in SY.LINES:
        lid, course, year = ln['id'], ln['course'], ln['year']
        if not re.fullmatch(r'(4p|6p)\.(s4|s5)\.[AGS]\d\d', lid):
            errors.append(f'{lid}: malformed id')
        place = SY.TOPIC_PLACEMENT.get(ln['topic'])
        if place is None:
            errors.append(f'{lid}: unknown topic {ln["topic"]}')
        elif place.get(course) != year:
            errors.append(f'{lid}: topic {ln["topic"]} is placed in {place.get(course)} for {course}, not {year}')
        placed[(ln['topic'], course)].add(year)
        for ref in ln['reuse']:
            neg, kind, slug, arg = _parse(ref)
            if slug not in topics:
                errors.append(f'{lid}: {ref}: no GCSE topic {slug}')
                continue
            if slug in SY.NOT_OFFERED:
                errors.append(f'{lid}: {ref}: {slug} is listed as not offered')
            if kind == 'bank' and slug not in mcq.BANK_REFS:
                errors.append(f'{lid}: {ref}: {slug} has no MCQ bank')
            k, i = match(ref, inv)
            if not k and not i:
                errors.append(f'{lid}: {ref}: names nothing')
        keys, _ = resolve(ln, inv)
        if not keys and not ln['new']:
            errors.append(f'{lid}: no reused slot and no new kind')
        for n in ln['new']:
            if n not in SY.NEW_KINDS:
                errors.append(f'{lid}: unknown new kind {n}')
            elif course not in SY.NEW_KINDS[n][1]:
                errors.append(f'{lid}: {n} is not tagged for {course}')
            used_kinds[n].add(course)
    for topic, place in SY.TOPIC_PLACEMENT.items():
        for course, year in place.items():
            if year not in placed.get((topic, course), ()):
                errors.append(f'topic {topic}: no {course} line in {year}')
    for n, (_, courses) in SY.NEW_KINDS.items():
        for c in courses:
            if c not in used_kinds.get(n, ()):
                errors.append(f'{n}: tagged for {c} but no {c} line uses it')
    for ref, reason in SY.EXCLUDED.items():
        k, i = match(ref, inv)
        if not k and not i:
            errors.append(f'EXCLUDED {ref}: names nothing')
        if len(reason) < 12:
            errors.append(f'EXCLUDED {ref}: give the reason')
    from generators.shared.conventions import SLOT_RULE_NAMES
    for key, rules in SY.SLOT_RULES.items():
        if key not in inv['practice']:
            errors.append(f'SLOT_RULES {key}: no such GCSE slot')
        for rule in rules:
            if rule not in SLOT_RULE_NAMES:
                errors.append(f'SLOT_RULES {key}: unknown rule {rule}')
    for topic in SY.TOPIC_PLACEMENT:
        if topic not in SY.TOPIC_NAMES or topic not in SY.TOPIC_DOMAIN:
            errors.append(f'topic {topic}: no name or domain')
    for key, e in inv['practice'].items():
        if e['raised']:
            warnings.append(f'{key}: raised in {e["raised"]} of {e["raised"] + e["runs"]} runs')
    return errors, warnings


def pools(inv):
    """The European School pools the map gives: ``{course: {topic: {'practice': {tier: (slot, ...)}, 'mcq': {tier:
    (entry, ...)}}}}``. A practice slot is ``'gcse topic/function'`` and is called with the tier it sits in (a GCSE
    function that is a slot in two tiers sits in both). An MCQ entry is ``(kind, gcse topic, locator)``: a bank item
    by its question text, a procedural generator by name, a direct-topic entry as ``'slot:entry'``. Excluded slots
    and items are left out; a course gets a topic only where its own lines name the slots (no course leaks)."""
    out = {}
    for course in SY.COURSES:
        topics = {}
        for ln in SY.LINES:
            if ln['course'] != course:
                continue
            keys, idx = resolve(ln, inv)
            t = topics.setdefault(ln['topic'], {'practice': {tr: set() for tr in harness.TIERS},
                                                'mcq': {tr: set() for tr in harness.TIERS}})
            for k in keys:
                for tier in inv['practice'][k]['tiers']:
                    t['practice'][tier].add(k)
            for i in idx:
                m = inv['mcq'][i]
                loc = m['raw_q'] if m['kind'] == 'bank' else m['id']
                t['mcq'][m['tier']].add((m['kind'], m['slug'], loc))
        out[course] = {topic: {mode: {tier: tuple(sorted(v)) for tier, v in per.items()} for mode, per in t.items()}
                       for topic, t in topics.items()}
    return out


def pools_source(inv):
    """Python source of generators/eursc/maths_pools.py (written by ``eursc_maths_reuse_map.py --write``)."""
    data = pools(inv)
    lines = ['"""European School maths pools, generated from generators/eursc/maths_syllabus.py. Do not edit by hand.',
             '',
             'Written by `python scripts/eursc_maths_reuse_map.py --write`; scripts/test_eursc_maths_syllabus_smoke.py fails',
             'while it is stale. See scripts/gcse_verify/eursc_syllabus.pools for the shape.',
             '"""',
             '',
             'POOLS = {']
    for course in sorted(data):
        lines.append(f'    {course!r}: {{')
        for topic in sorted(data[course]):
            lines.append(f'        {topic!r}: {{')
            for mode in ('practice', 'mcq'):
                lines.append(f'            {mode!r}: {{')
                for tier in harness.TIERS:
                    items = data[course][topic][mode][tier]
                    lines.append(f'                {tier!r}: (')
                    lines.extend(f'                    {item!r},' for item in items)
                    lines.append('                ),')
                lines.append('            },')
            lines.append('        },')
        lines.append('    },')
    lines.append('}')
    return '\n'.join(lines) + '\n'


def summary(inv):
    """Per course and year: lines, how they are served, distinct slots, MCQ entries, flagged slots."""
    rows = []
    for course in SY.COURSES:
        for year in SY.YEARS:
            lines = [ln for ln in SY.LINES if ln['course'] == course and ln['year'] == year]
            slots, entries, flagged = set(), set(), set()
            reuse_only = both = new_only = 0
            for ln in lines:
                k, i = resolve(ln, inv)
                slots |= k
                entries |= i
                flagged |= {s for s in k if _wording(inv['practice'][s])}
                if k and ln['new']:
                    both += 1
                elif k:
                    reuse_only += 1
                else:
                    new_only += 1
            kinds = sorted({n for ln in lines for n in ln['new']}, key=_kind_order)
            rows.append({'course': course, 'year': year, 'lines': len(lines), 'reuse_only': reuse_only, 'reuse_and_new': both,
                         'new_only': new_only, 'slots': len(slots), 'mcq': len(entries), 'flagged': len(flagged), 'kinds': kinds})
    return rows


def _kind_order(n):
    m = re.fullmatch(r'N(\d+)(b?)', n)
    return (int(m.group(1)), m.group(2))


def _wording(e):
    return sorted(f for f in e['flags'] if f in SY.WORDING)


def unused(inv):
    """GCSE practice slots no line reuses, by topic (topics in NOT_OFFERED counted apart)."""
    used = set()
    for ln in SY.LINES:
        used |= resolve(ln, inv)[0]
    out = collections.defaultdict(list)
    for key, e in inv['practice'].items():
        if key not in used:
            out[e['slug']].append(e['fn'])
    return out


def report(inv):
    """Markdown text of docs/EURSC_MATHS_REUSE.md."""
    errors, warnings = check(inv)
    out = ['# European School mathematics S4 and S5: slot-by-slot reuse list', '',
           'Generated by `python scripts/eursc_maths_reuse_map.py --write` from `generators/eursc/maths_syllabus.py` '
           f'against the GCSE maths slots ({inv["runs"]} runs per slot). Do not edit by hand. The plan is '
           '`docs/EURSC_MATHS_S4_S5_PLAN.md` (Phase 0, section 11).', '',
           'Each syllabus line lists the GCSE practice slots that serve it (`topic/function`, with the GCSE tiers f, i, d '
           'where the function is a slot), the number of GCSE multiple-choice entries that serve it, the new kinds it needs '
           '(plan section 4), and notes. A flag after a slot means the slot needs the European School wording branch before '
           'it can be used (section 5 of the plan): ' + '; '.join(f'**{k}** {v}' for k, v in SY.WORDING.items()) + '.', '',
           f'Map check: {len(errors)} errors, {len(warnings)} warnings.', '']
    out += ['## Summary', '', '| Course | Year | Lines | Reuse only | Reuse and new | New only | GCSE slots | MCQ entries | Slots needing wording |',
            '|---|---|---|---|---|---|---|---|---|']
    for r in summary(inv):
        out.append(f'| {r["course"].upper()} | {r["year"].upper()} | {r["lines"]} | {r["reuse_only"]} | {r["reuse_and_new"]} | '
                   f'{r["new_only"]} | {r["slots"]} | {r["mcq"]} | {r["flagged"]} |')
    out.append('')
    for course in SY.COURSES:
        for year in SY.YEARS:
            out += [f'## {course.upper()} {year.upper()}', '']
            for ln in [x for x in SY.LINES if x['course'] == course and x['year'] == year]:
                keys, idx = resolve(ln, inv)
                out.append(f'### {ln["id"]} · `{ln["topic"]}`')
                out.append('')
                out.append(ln['text'] + '.')
                out.append('')
                if keys:
                    by = collections.defaultdict(list)
                    for k in sorted(keys):
                        e = inv['practice'][k]
                        tiers = ''.join(TIER_LETTER[t] for t in harness.TIERS if t in e['tiers'])
                        flag = ' ⚑' + ','.join(_wording(e)) if _wording(e) else ''
                        by[e['slug']].append(f'{e["fn"]} {tiers}{flag}')
                    out.append(f'* Slots ({len(keys)}): ' + '; '.join(f'**{s}** ' + ', '.join(v) for s, v in sorted(by.items())))
                else:
                    out.append('* Slots: none')
                if idx:
                    kinds = collections.Counter(inv['mcq'][i]['kind'] for i in idx)
                    mflag = sorted({f for i in idx for f in inv['mcq'][i]['flags'] if f in SY.WORDING})
                    out.append(f'* MCQ entries: {len(idx)} (' + ', '.join(f'{v} {k}' for k, v in sorted(kinds.items())) + ')'
                               + (f', some need wording: {", ".join(mflag)}' if mflag else ''))
                if ln['new']:
                    out.append('* New: ' + '; '.join(f'{n} {SY.NEW_KINDS[n][0]}' for n in ln['new']))
                for label, key in (('Limit', 'limit'), ('Technology', 'tech'), ('Check on the printed page', 'check')):
                    if ln[key]:
                        out.append(f'* {label}: {ln[key]}')
                out.append('')
    out += ['## Excluded', '', 'Slots and bank items a line names but no European School pool serves '
            '(`EXCLUDED` in the map):', '']
    for ref, reason in SY.EXCLUDED.items():
        k, i = match(ref, inv)
        out.append(f'* `{ref}` ({len(k)} slot{"s" if len(k) != 1 else ""}, {len(i)} MCQ entr{"ies" if len(i) != 1 else "y"}): {reason}')
    out.append('')
    out += ['## GCSE slots not reused', '', 'Practice slots no line names, by GCSE topic. Topics left out on purpose: '
            + ', '.join(f'`{t}`' for t in SY.NOT_OFFERED) + '.', '']
    for slug, fns in sorted(unused(inv).items()):
        tag = ' (not offered)' if slug in SY.NOT_OFFERED else ''
        out.append(f'* **{slug}**{tag} ({len(fns)}): ' + ', '.join(sorted(fns)))
    out.append('')
    if errors or warnings:
        out += ['## Map check', ''] + [f'* error: {e}' for e in errors] + [f'* warning: {w}' for w in warnings] + ['']
    return '\n'.join(out)
