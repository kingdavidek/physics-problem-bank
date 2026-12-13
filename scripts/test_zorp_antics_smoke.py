"""Zorp antics: the moves file, its table and its budget (plan "Zorp: more expressions and movements").

Run: python scripts/test_zorp_antics_smoke.py

Phase 2 (2026-12-11) adds static/js/zorp-antics.js: the twelve moves David picked at the Phase 0 gate (option (a) for Z1 to
Z7), the three small tap reactions and the AI helper's buffer loop, all beat clips of zorp-poses.js (pbZorp.beatClip). The
behaviour (faces from each move's context, positive endings, reduced-motion faces, the hat that flips, the buffer loop, the
cues, opacity limits) is checked by the antics scenarios of scripts/zorp_poses_harness.js, run by test_zorp_poses_smoke.py.
This smoke checks the static rules: the file registers through the hook only, its moves are the table's, its own cap, the hats
that may flip, the jitter limit, and where it is loaded. Phase 4 (checks and docs) extended it.

Phase 3 (2026-12-11) wires the moves in (answer runs, the lesson-complete rotation, milestones, results, the AI helper's wait, quiet-page
gags, taps): test_wiring_matches_the_table pins the file's limits and lists to models/zorp_rig.py, test_loaded_with_the_rig where it
loads, test_gags_never_sound and test_corner_stays_click_through the safety rules. The behaviour is in the harness scenarios.

Phase 4 (2026-12-11, checks and docs) adds test_accessibility (the plan's pass: reduced motion, no flashing, screen readers hear nothing
new, nothing focusable) and test_docs (docs/ZORP_EXPRESSIVENESS.md section 11, the ledger entries).
"""
import os

os.environ['PB_TESTING'] = '1'

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

ANTICS_JS = ROOT / 'static' / 'js' / 'zorp-antics.js'
POSES_JS = ROOT / 'static' / 'js' / 'zorp-poses.js'
SOUND_JS = ROOT / 'static' / 'js' / 'sound.js'
TEMPLATES = ROOT / 'templates'

# The plan's own cap for the new file ("about 12,000 B"); raise only by a dated entry, need plus about 10 percent.
ANTICS_JS_MAX_BYTES = 18_700   # 2026-12-11: RAISED 12_000 -> 18_700 in Phase 3 for the wiring (react plan, taps, quiet-page gags, the tap line; measured 16,925 B, need plus about 10 percent). Phase 2 measured 11,117 B (the plan's estimate held)


def _js():
    return ANTICS_JS.read_text(encoding='utf-8')


def test_budget():
    size = ANTICS_JS.stat().st_size
    print(f'  zorp-antics.js: {size:,} of {ANTICS_JS_MAX_BYTES:,} B (headroom {ANTICS_JS_MAX_BYTES - size:,})')
    assert size <= ANTICS_JS_MAX_BYTES, f'zorp-antics.js {size} B exceeds its cap {ANTICS_JS_MAX_BYTES}'


def test_registers_through_the_hook_only():
    js = _js()
    assert 'pb.register(' in js and 'window.pbZorp' in js
    # inert without the runtime, without zorp-poses.js (beatClip) and when loaded twice
    assert "typeof pb.register !== 'function'" in js and "typeof pb.beatClip !== 'function'" in js and "pb.hasClip('bonk')" in js
    for banned in ('innerHTML', 'setInterval', 'pbSound', 'lottie', 'gsap', 'jsdelivr', 'unpkg', 'requestAnimationFrame'):
        assert banned not in js, banned
    poses = POSES_JS.read_text(encoding='utf-8')
    assert poses.count('pb.beatClip = beatClip;') == 1, 'zorp-poses.js hands its beat clip maker to zorp-antics.js'


def test_moves_match_the_table():
    from models import zorp_rig

    js = _js()
    added = re.findall(r"^\s*add\('([a-z-]+)'", js, re.M)
    assert sorted(added) == sorted(zorp_rig.ANTIC_CLIPS), sorted(set(added) ^ set(zorp_rig.ANTIC_CLIPS))
    for name, (_, reduced) in zorp_rig.ANTIC_CLIPS.items():
        if name == 'buffer':
            assert re.search(r"add\('buffer', \{ dur: \d+, reducedFace: 'buffering', custom:", js)
            continue
        m = re.search(r"add\('" + re.escape(name) + r"', clip\(\{ (?:reduced: '([a-z-]+)', )?", js)
        assert m and (m.group(1) or '') == reduced, (name, m and m.group(1), reduced)
    # the twelve moves of the plan, plus the three small tap reactions and the end of the buffer loop
    plan = {'double-take', 'drumroll', 'robot-dance', 'moonwalk', 'spring-boing', 'zoom-by', 'zero-g', 'sneeze', 'static-zap',
            'bonk', 'hat-flip', 'buffer'}
    assert plan <= set(added) and set(added) - plan == {'giggle', 'googly-shake', 'deadpan-stare', 'buffer-done'}
    # only the hats that come off may flip
    m = re.search(r"var FLIP = /zorp-hat--\(([a-z|]+)\)\\b/;", js)
    assert m and tuple(m.group(1).split('|')) == zorp_rig.FLIP_HATS, m and m.group(1)
    assert 'quiff' not in m.group(1) and 'sprout' not in m.group(1)


def test_limits():
    js = _js()
    # the buffer jitter stays within 2 px (1 px each way) and the loop ends by itself
    jit = re.search(r"var JIT = (\[.*?\]);", js).group(1)
    xs = [abs(float(x)) for x in re.findall(r"translate\((-?[\d.]+)(?:px)?,", jit)]
    assert xs and max(xs) <= 1, xs
    loop = int(re.search(r"var LOOP = (\d+);", js).group(1))
    assert loop <= 30_000, loop
    assert 'rt.after(inst, LOOP' in js and 'iterations: LOOP / 600' in js
    # cues only through the beat engine (start() plays them when the caller asks), and only the two the plan named
    assert sorted(set(re.findall(r"cue: '([a-z]+)'", js))) == ['beep', 'boing']
    sound = SOUND_JS.read_text(encoding='utf-8')
    assert re.search(r"\n    beep: \[\['triangle'", sound) and re.search(r"\n    boing: \[\['sine'", sound)


def test_loaded_with_the_rig():
    """Phase 3: base.html loads the moves with the other Zorp files, under the same guard, after zorp-poses.js (it hands over beatClip)
    and before zorp-around.js and celebrate.js (they ask hasClip when they start). The styleguide gallery uses that copy."""
    users = sorted(p.relative_to(TEMPLATES).as_posix() for p in TEMPLATES.rglob('*.html') if "js/zorp-antics.js')" in p.read_text(encoding='utf-8'))
    assert users == ['base.html'], users
    base = (TEMPLATES / 'base.html').read_text(encoding='utf-8')
    tag = "js/zorp-antics.js') }}?v=2\" defer></script>"
    assert base.count(tag) == 1
    guard = base.rfind('{% if', 0, base.index(tag))
    assert base[guard:base.index('%}', guard) + 2] == '{% if current_user.is_authenticated or guide_preview_mode or zorp_motion_demo %}'
    assert base.index("js/zorp-poses.js')") < base.index(tag) < base.index("js/celebrate.js')") < base.index("js/zorp-around.js')")
    sg = (TEMPLATES / 'styleguide.html').read_text(encoding='utf-8')
    assert 'id="zorp-antics"' in sg and "look={'hat': 'beanie'}" in sg
    for name in ('double-take', 'hat-flip', 'buffer', 'buffer-done', 'deadpan-stare'):
        assert f"'{name}'" in sg, name


def _int(js, name):
    return int(re.search(r"var " + name + r" = (\d+);", js).group(1))


def _list(js, name):
    return tuple(re.findall(r"'([a-z_-]+)'", re.search(r"var " + name + r" = \[([^\]]*)\];", js).group(1)))


def test_wiring_matches_the_table():
    from models import zorp_rig

    js = _js()
    L = zorp_rig.ANTIC_LIMITS
    assert (_int(js, 'GAG_WAIT'), _int(js, 'GAG_GAP'), _int(js, 'TAP'), _int(js, 'TAP_RUN')) == (L['gag_wait_ms'], L['gag_gap_ms'], L['tap_ms'], L['tap_run_ms'])
    assert _list(js, 'QUIET') == zorp_rig.QUIET_PAGES and 'index' not in zorp_rig.QUIET_PAGES, 'the home page holds practice: no gags'
    assert _list(js, 'GAGS') == zorp_rig.GAG_CLIPS and _list(js, 'SMALL') == zorp_rig.TAP_SMALL and _list(js, 'DANCES') == zorp_rig.DANCES
    for run, clip in zorp_rig.ANSWER_RUN.items():
        assert f"run === {run}) swap('{clip}')" in js, (run, clip)
    assert "kind === 'milestone' && p.clip === 'flex') swap('double-take')" in js
    # the answer run comes from celebrate.js and reaches the hook through react()
    cel = (ROOT / 'static' / 'js' / 'celebrate.js').read_text(encoding='utf-8')
    # declared at 0, back to 0 on a wrong answer and on a finished lesson
    assert "{ run: answerRun }" in cel and cel.count('answerRun = 0;') == 3 and 'answerRun += 1;' in cel
    core = (ROOT / 'static' / 'js' / 'zorp-motion.js').read_text(encoding='utf-8')
    assert 'reactHook(kind, now, opts)' in core
    # the AI helper's wait and the results drumroll (zorp-around.js) fall back to the old clips without this file
    around = (ROOT / 'static' / 'js' / 'zorp-around.js').read_text(encoding='utf-8')
    assert "z.hasClip('buffer')" in around and "z.hasClip('buffer-done') ? 'buffer-done' : 'nod'" in around
    assert "z.hasClip('drumroll')" in around and "pct() >= 90) z.play('double-take'" in around


def test_gags_never_sound():
    js = _js()
    fire = js[js.index('    function fire()'):js.index('    function wire()')]
    assert "pb.play(g, { el: el, ifIdle: true });" in fire and 'cue' not in fire, 'a gag on a quiet page never makes a sound'
    assert "rt.level() !== 'full'" in fire, 'gags only at full motion'
    tap = js[js.index('    function tap()'):js.index('    var gag =')]
    assert "rt.level() === 'off'" in tap and "cue: clip === 'spring-boing'" in tap, 'a tap may boing (the sound rules still decide)'


def test_corner_stays_click_through():
    """Only the corner Zorp's body takes a tap; the face box keeps pointer-events: none (chrome.css), so links under it still work."""
    js = _js()
    wire = js[js.index('    function wire()'):]
    assert "el.querySelector('.buddy-body')" in wire and "body.style.pointerEvents = 'auto'" in wire
    assert wire.count('pointerEvents') == 1
    css = (ROOT / 'static' / 'css' / 'chrome.css').read_text(encoding='utf-8')
    block = css[css.index('.study-buddy-face {'):css.index('}', css.index('.study-buddy-face {'))]
    assert 'pointer-events: none' in block


def test_accessibility():
    """Phase 4 accessibility pass, the static half (the harness checks the behaviour: reduced and off show still faces, gags only at full
    motion, opacity at most three changes a second, the buffer jitter within 2 px)."""
    js = _js()
    # screen readers hear nothing new: no live region, no role, no focus, and the one line Zorp shows is hidden from them
    for banned in ('aria-live', "setAttribute('role'", 'tabIndex', 'tabindex', '.focus(', 'aria-label'):
        assert banned not in js, banned
    say = js[js.index('    function say(text)'):js.index('    function tap()')]
    assert "setAttribute('aria-hidden', 'true')" in say and 'app-toast' in say
    # no flashing: the only CSS animation the antics add is the loading-ring turn, rotation only, cancelled by reduced and off
    css = (ROOT / 'static' / 'css' / 'motion.css').read_text(encoding='utf-8')
    assert '.zorp-rg { animation: zorp-orbit' in css and 'opacity' not in css[css.index('@keyframes zorp-orbit'):css.index('@keyframes zorp-orbit') + 60]
    for level in ('reduced', 'off'):
        assert f'html[data-motion="{level}"] .buddy-mascot .zorp-rg' in css
    # opacity tracks (o, sh) are the only opacity the moves animate; every one is listed with its times so the harness can count them
    assert js.count(' o: [[') == 1 and js.count(' sh: [[') == 1
    # motion off: taps do nothing; gags need full motion (also the OS setting, through rt.level())
    assert "rt.level() === 'off'" in js and "rt.level() !== 'full'" in js


def test_docs():
    doc = (ROOT / 'docs' / 'ZORP_EXPRESSIVENESS.md').read_text(encoding='utf-8')
    assert '## 11. Antics' in doc
    sec = doc[doc.index('## 11. Antics'):]
    for name in ('zorp-antics.js', 'ANTIC_CLIPS', 'GAG_ONLY', 'ANTIC_LIMITS', 'QUIET_PAGES', 'canFlipHat', 'test_zorp_antics_smoke.py'):
        assert name in sec, name
    ledger = (ROOT / 'docs' / 'ZORP_CHARM.md').read_text(encoding='utf-8')
    for phase in ('Zorp antics Phase 1', 'Zorp antics Phase 2', 'Zorp antics Phase 3', 'Zorp antics Phase 4'):
        assert f'**Measured ({phase}, 2026-12-11' in ledger, phase


def main():
    test_budget()
    test_registers_through_the_hook_only()
    test_moves_match_the_table()
    test_limits()
    test_loaded_with_the_rig()
    test_wiring_matches_the_table()
    test_gags_never_sound()
    test_corner_stays_click_through()
    test_accessibility()
    test_docs()
    print('Zorp antics smoke (Phases 2 to 4) passed.')


if __name__ == '__main__':
    main()
