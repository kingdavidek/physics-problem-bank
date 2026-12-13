"""Zorp antics, Phase 0: still sketches of the proposed faces and moves.

Plan: the Claude Doc "Zorp: more expressions and movements" (2026-12-11), Phase 0. Dev tool, not a smoke and not
served by the app. Every Zorp here is drawn by the app's own rig (partials/buddy.html, models/zorp_rig.py); a sketch
swaps the face parts, the pose, the antennae or the whole body's transform, and adds a few effects. Nothing in the
app changes. Writes docs/zorp_antics_sketches.html, a self-contained page with a pick list.

Run: python scripts/zorp_antics_sketches.py
"""
import copy
import html
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault('PB_TESTING', '1')
os.environ.setdefault('CORS_ORIGINS', 'https://app.example.com')
import app as A  # noqa: E402

OUT = ROOT / 'docs' / 'zorp_antics_sketches.html'
TPL = A.app.jinja_env.from_string(
    "{% from 'partials/buddy.html' import buddy_mascot %}"
    "{{ buddy_mascot(look=look, face=face, view=view, facing=facing, pose=pose) }}")
SLOTS = {'eyeL': 'zorp-slot--eyeL', 'eyeR': 'zorp-slot--eyeR', 'brows': 'zorp-slot--brows', 'mouth': 'zorp-slot--mouth',
         'cheeks': 'zorp-slot--cheeks', 'fx': 'zorp-slot--fx', 'fxface': 'zorp-slot--fx-face'}
INK = '#1c2430'          # pupils inside white eyes stay dark in both themes
YELLOW = '#f5b400'
GREY = '#94a3b8'
WIDE = '-14 -14 92 82'   # the view box of a move frame: room to jump, lean and fly


# ---------------------------------------------------------------- the rig
def render(face='nudge', pose=None, view=None, facing='r', look=None):
    with A.app.test_request_context('/'):
        return ET.fromstring(TPL.render(look=look, face=face, view=view, facing=facing, pose=pose).strip())


def has(el, cls):
    return cls in (el.get('class') or '').split()


def find(root, cls):
    return next((e for e in root.iter() if has(e, cls)), None)


def fill(el, svg):
    for c in list(el):
        el.remove(c)
    el.text = None
    for c in ET.fromstring('<g>' + svg + '</g>'):
        el.append(c)


def wrap(el, transform, **attrs):
    g = ET.Element('g', {'transform': transform, **attrs})
    for c in list(el):
        el.remove(c)
        g.append(c)
    el.append(g)
    return g


def inner(el):
    return ''.join(ET.tostring(c, encoding='unicode') for c in el)


def zorp(base='nudge', pose=None, view=None, facing='r', look=None, take=None, ant=None, root=None, hat=None,
         ghost=None, air=None, zig=False, before='', after='', vb='0 0 64 64', **parts):
    """One Zorp. `take` copies slots from other presets; parts (eyeL, eyeR, eyes, brows, mouth, cheeks, fx, fxface)
    replace slots with new art ('' clears one); `ant` turns the antennae (degrees, left and right); `root` and `hat`
    transform the body and the hat; `ghost` adds a faint copy offset by that transform; `before` and `after` are
    extra art behind and in front of Zorp, in the 64 x 64 coordinates; `air` (an x offset) leaves a small shadow on the
    ground while Zorp is in the air; `zig` draws frizzy zigzag antennae."""
    svg = render(base, pose, view, facing, look)
    for slot, preset in (take or {}).items():
        src = find(render(preset, pose, view, facing, look), SLOTS[slot])
        dst = find(svg, SLOTS[slot])
        if src is not None and dst is not None:
            fill(dst, inner(src))
    if 'eyes' in parts:
        e = parts.pop('eyes')
        parts.setdefault('eyeL', e[0] if isinstance(e, tuple) else e)
        parts.setdefault('eyeR', e[1] if isinstance(e, tuple) else e)
    for slot, art in parts.items():
        el = find(svg, SLOTS[slot])
        if el is not None and art is not None:
            fill(el, art)
    if zig:
        for cls, d in (('buddy-antenna--l', 'M24 16L20.4 13.8 22.6 11.6 18.6 9.4 20.6 7.6 16.4 5.6'),
                       ('buddy-antenna--r', 'M40 16L43.6 13.8 41.4 11.6 45.4 9.4 43.4 7.6 47.6 5.6')):
            el = find(svg, cls)
            el.find('path').set('d', d)
            el.find('path').set('stroke-linejoin', 'round')
    if ant:
        for cls, a, x in (('buddy-antenna--l', ant[0], 24), ('buddy-antenna--r', ant[1], 40)):
            el = find(svg, cls)
            if el is not None and a:
                wrap(el, f'rotate({a} {x} 16)')
    if hat:
        el = find(svg, 'zorp-hatride')
        if el is not None:
            wrap(el, hat)
    body = find(svg, 'buddy-root')
    if air is not None:
        find(svg, 'buddy-shadow').set('style', 'display:none')
        before = (f'<ellipse cx="{32 + air}" cy="61.4" rx="9" ry="1.2" fill="var(--ink-800)" opacity=".1"/>') + before
    if root:
        wrap(body, root)
    if ghost:
        g = ET.Element('g', {'transform': ghost, 'opacity': '.28'})
        g.append(copy.deepcopy(body))
        svg.insert(0, g)
    for art, pos in ((before, 0), (after, None)):
        if art:
            for c in ET.fromstring('<g>' + art + '</g>'):
                svg.insert(0, c) if pos == 0 else svg.append(c)
    svg.set('viewBox', vb)
    svg.attrib.pop('aria-hidden', None)
    svg.set('aria-hidden', 'true')
    return ET.tostring(svg, encoding='unicode')


# ---------------------------------------------------------------- new parts (eyes in eye coordinates)
def sclera(r):
    return f'<circle r="{r}" fill="#fff" stroke="{INK}" stroke-width=".9"/>'


def pupil(x, y, r):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{INK}"/>'


def mirror(art):
    return f'<g transform="scale(-1 1)">{art}</g>'


SQUEEZE = '<path class="zk" d="M-2.4 -1.9l3.2 1.9-3.2 1.9" stroke-width="1.6" stroke-linejoin="round"/>'
RING = '<circle r="3" class="zk" stroke-width="1.5" stroke-dasharray="12.5 6.3"/><circle cy="-3" r="1" class="zf"/>'
E = {
    'pop': sclera(4.6) + pupil(0, 0, 1.05),
    'bulge': sclera(5.3) + pupil(0, .3, .95),
    'googly': (sclera(4.5) + pupil(-1.5, 1.9, 2.1), sclera(4.5) + pupil(1.6, -1.5, 2.1)),
    'googly2': (sclera(4.5) + pupil(1.7, 1.4, 2.1), sclera(4.5) + pupil(-1.2, 1.9, 2.1)),
    'cross': (sclera(3.9) + pupil(1.7, .4, 1.7), sclera(3.9) + pupil(-1.7, .4, 1.7)),
    'deadpan': '<path class="zf" d="M-2.7 -.3h5.4a2.7 2.5 0 0 1 -5.4 0z"/><path class="zk" d="M-3.5 -.4h7" stroke-width="1.5"/>',
    'side': '<path class="zf" d="M-.9 -.4h4.4a2.2 2.4 0 0 1 -4.4 0z"/><path class="zk" d="M-3.3 -.5h6.8" stroke-width="1.4"/>',
    'glance': '<ellipse cx="1" cy=".2" rx="2.6" ry="3.2" class="zf"/><circle cx="1.9" cy="-.9" r=".85" fill="#fff"/>',
    'ring': (RING, f'<g transform="rotate(150)">{RING}</g>'),
    'ring2': (f'<g transform="rotate(120)">{RING}</g>', f'<g transform="rotate(270)">{RING}</g>'),
    'huge': '<ellipse rx="3.3" ry="4.1" class="zf"/><circle cx="1.1" cy="-1.5" r="1.35" fill="var(--brand-50)"/>'
            '<circle cx="-1.1" cy="1.5" r=".6" fill="var(--brand-50)"/>',
    'squeeze': (SQUEEZE, mirror(SQUEEZE)),
}
# mouths and brows (face coordinates)
TONGUE = 'fill="var(--zorp-rouge, var(--streak-300))"'
M = {
    'jaw': f'<ellipse cx="32" cy="47.2" rx="3.8" ry="5.1" class="zf"/><ellipse cx="32" cy="50.4" rx="2.4" ry="1.3" {TONGUE}/>',
    'line': '<path class="zk" d="M28.2 45.2h7.6" stroke-width="1.7"/>',
    'sly': '<path class="zk" d="M25.6 43.2q6.8 6.6 13.2-1.6" stroke-width="1.8"/><path class="zk" d="M37.5 41.1l1.7.7" stroke-width="1.4"/>',
    'tongue': f'<path class="zk" d="M27.8 44.4h8.4" stroke-width="1.7"/><path d="M31.2 44.6h4.4v1.7a2.2 2.2 0 0 1-4.4 0z" {TONGUE} '
              'stroke="var(--ink-800)" stroke-width=".9"/>',
    'achoo': '<ellipse cx="32" cy="45.6" rx="4.3" ry="3.4" class="zf"/>',
    'dot': '<ellipse cx="32" cy="45.4" rx="1.3" ry="1.1" class="zf"/>',
}
B = {
    'angled': '<path class="zk" d="M22.4 29.4l6.6 2.5" stroke-width="1.7"/><path class="zk" d="M41.6 29.4l-6.6 2.5" stroke-width="1.7"/>',
    'scheme': '<path class="zk" d="M22.2 29.2l6.6 2.4" stroke-width="1.7"/><path class="zk" d="M35 28.4q3.4-2.8 6.8-.6" stroke-width="1.7"/>',
    'high': '<path class="zk" d="M22.6 27.6q3.4-2.6 6.6-.4" stroke-width="1.6"/><path class="zk" d="M41.4 27.6q-3.4-2.6-6.6-.4" stroke-width="1.6"/>',
}
EXCLAIM = '<path class="zk" d="M54 5.6v9" stroke-width="2.8"/><circle cx="54" cy="20" r="1.6" class="zf"/>'
QUESTION = '<path class="zk" d="M50.8 10q0-4.4 3.8-4.4t3.8 3.6q0 2.4-3.8 4v2" stroke-width="2.2"/><circle cx="54.6" cy="19.8" r="1.4" class="zf"/>'
FX = {
    'interrobang': f'<g transform="translate(-3 0)">{EXCLAIM}</g><g transform="translate(5 0)">{QUESTION}</g>',
    'speed-l': '<g opacity=".55"><path class="zk" d="M-6 27h10" stroke-width="1.5"/><path class="zk" d="M-11 34h14" stroke-width="1.5"/>'
               '<path class="zk" d="M-6 41h10" stroke-width="1.5"/></g>',
    'speed-in': '<g opacity=".55"><path class="zk" d="M2 27h7" stroke-width="1.5"/><path class="zk" d="M0 34h9" stroke-width="1.5"/>'
                '<path class="zk" d="M2 41h7" stroke-width="1.5"/></g>',
    'speed-r': '<g opacity=".55"><path class="zk" d="M60 27h10" stroke-width="1.5"/><path class="zk" d="M61 34h14" stroke-width="1.5"/>'
               '<path class="zk" d="M60 41h10" stroke-width="1.5"/></g>',
    'sparks': f'<path d="M19 6L23 2.4 27 7 31 2.4 35 7 39 2.4 43 6.4" fill="none" stroke="{YELLOW}" stroke-width="1.4" '
              'stroke-linejoin="round" stroke-linecap="round"/>',
    'dust': f'<g fill="{GREY}" opacity=".6"><circle cx="12.5" cy="59.6" r="2.7"/><circle cx="7.8" cy="57.6" r="1.8"/>'
            '<circle cx="51.5" cy="59.6" r="2.7"/><circle cx="56.2" cy="57.6" r="1.8"/></g>',
    'edge': f'<path d="M64 0v62" stroke="{GREY}" stroke-width="2.4" stroke-linecap="round"/>',
    'table': f'<path d="M-8 62.2h80" stroke="{GREY}" stroke-width="2.2" stroke-linecap="round"/>',
    'impact': f'<g stroke="{YELLOW}" stroke-width="1.6" stroke-linecap="round"><path d="M66 24l4-3"/><path d="M67 32h5"/><path d="M66 40l4 3"/></g>',
    'beep': '<path class="zk" d="M53 9q2.2 2.2 0 4.4" stroke-width="1.3"/><path class="zk" d="M56.4 7q3.8 4.4 0 8.8" stroke-width="1.3"/>',
    'taps-r': '<g class="zk" stroke-width="1.3"><path class="zk" d="M50 57l-1.4-2.6"/><path class="zk" d="M54.6 56.6l.4-2.9"/>'
              '<path class="zk" d="M58.4 58l1.8-2.2"/></g>',
    'taps-l': '<g><path class="zk" d="M14 57l1.4-2.6" stroke-width="1.3"/><path class="zk" d="M9.4 56.6l-.4-2.9" stroke-width="1.3"/>'
              '<path class="zk" d="M5.6 58l-1.8-2.2" stroke-width="1.3"/></g>',
    'spray': '<g fill="var(--brand-700)"><circle cx="43" cy="45.5" r="1.6"/><circle cx="48" cy="42.5" r="1.2"/>'
             '<circle cx="47.5" cy="49.5" r="1.3"/><circle cx="52.5" cy="45.8" r="1"/><circle cx="53" cy="40" r=".8"/>'
             '<circle cx="52" cy="51.5" r=".8"/></g><g stroke="var(--brand-700)" stroke-width="1.3" stroke-linecap="round">'
             '<path d="M56.5 45.5h4"/><path d="M56 39l3.4-2"/><path d="M56 52l3.4 2"/></g>',
    'rub': '<path class="zk" d="M45 15.5q3-1.4 4.6.6" stroke-width="1.2"/><path class="zk" d="M46.6 11.6q3-1.4 4.6.6" stroke-width="1.2"/>',
    'ding': f'<g stroke="{YELLOW}" stroke-width="1.5" stroke-linecap="round"><path d="M32 -2v-4"/><path d="M24 0l-2.5-3"/>'
            '<path d="M40 0l2.5-3"/></g>',
}
UP = (36, -36)        # antennae straight up
FRIZZ = (-18, 18)


def T(x, y):
    return f'translate({x} {y})'


def R(a, cx=32, cy=36):
    return f'rotate({a} {cx} {cy})'


def S(sx, sy, cx=32, cy=60):
    return f'translate({cx} {cy}) scale({sx} {sy}) translate({-cx} {-cy})'


# ---------------------------------------------------------------- the ten faces
FACES = [
    dict(id='F1', name='jaw-drop', near='wow', look='Pin-point pupils in white eyes, brows high, the mouth hanging open to the chin',
         where='Big reveals: a badge, a score of 90 % or more, a streak milestone',
         z=dict(base='wow', eyes=E['pop'], brows=B['high'], mouth=M['jaw'], ant=UP)),
    dict(id='F2', name='double-take', near='curious', look='Eyes bulging out of the plate, antennae shooting up, a small closed mouth, "!?"',
         where='The snap-back beat of the double-take move',
         z=dict(base='wow', eyes=E['bulge'], brows='', mouth=M['dot'], fx=FX['interrobang'], ant=UP)),
    dict(id='F3', name='mischief', near='smug', look='Round eyes glancing sideways, one brow down and one up, a sly lopsided grin',
         where='Just before a reveal (the drumroll), a friend challenge',
         z=dict(base='smug', eyes=E['glance'], brows=B['scheme'], mouth=M['sly'])),
    dict(id='F4', name='side-eye', near='confused', look='Both eyes sliding sideways under heavy lids, one brow up, a smirk',
         where='Tours ("a mysterious button..."), playful tips',
         z=dict(base='qotd_nudge', eyes=E['side'], take={'mouth': 'smug'})),
    dict(id='F5', name='hyped', near='joy', look='Huge shiny eyes, a big grin with the tongue out, speed lines',
         where='Three or five correct answers in a row',
         z=dict(base='joy', eyes=E['huge'], cheeks='', fx='', after=FX['speed-in'])),
    dict(id='F6', name='buffering', near='thinking', look='Each eye is a small loading ring, mouth flat',
         where='The AI helper thinking; a slow load',
         z=dict(base='nudge', eyes=E['ring'], take={'mouth': 'weak_topic'})),
    dict(id='F7', name='deadpan', near='sleepy', look='Half-closed flat eyes, no brows, a flat line mouth',
         where="Zorp's own gags only: the beat after a gag fails",
         z=dict(base='sleepy', eyes=E['deadpan'], mouth=M['line'])),
    dict(id='F8', name='googly', near='oops', look='Big white eyes with loose pupils pointing different ways',
         where="Zorp's own gags only: after a bonk or a spin; tap reactions",
         z=dict(base='oops', eyes=E['googly'], brows='')),
    dict(id='F9', name='cross-eyed', near='dizzy', look='Pupils meeting in the middle, tongue out, stars circling',
         where="Zorp's own gags only: after a bonk; many taps in a row",
         z=dict(base='dizzy', eyes=E['cross'], mouth=M['tongue'])),
    dict(id='F10', name='startled', near='oops', look='Eyes popped, antennae straight up, a tiny "o" mouth, an exclamation mark, body stretched',
         where="Zorp's own gags only: the first beat of a sneeze or a hat flip",
         z=dict(base='wow', eyes=E['pop'], brows=B['high'], take={'mouth': 'curious'}, ant=UP, root=S(.95, 1.05))),
]
FZ = {f['name']: f['z'] for f in FACES}


def face(name, **more):
    return {**FZ[name], **more}


# ---------------------------------------------------------------- the twelve moves (key frames)
def fr(caption, **z):
    return (caption, z)


HAT = {'hat': 'beanie'}
MOVES = [
    dict(id='M1', name='double-take', length='1.0 s', reduced='jaw-drop', where='Badge reveal; quiz score of 90 % or more', frames=[
        fr('glances at the reveal', base='nudge', view='three-quarter', take={'eyeL': 'confused', 'eyeR': 'confused'}),
        fr('looks back at you', base='nudge'),
        fr('snaps back', **face('double-take', root=T(0, -4), air=0)),
        fr('jaw drops', **face('jaw-drop'))]),
    dict(id='M2', name='drumroll', length='1.2 s', reduced='mischief', where='Before the results ring counts up', frames=[
        fr('taps the card edge', **face('mischief', pose='point-down', before=FX['table'], after=FX['taps-r'])),
        fr('faster...', **face('mischief', pose='point-down', facing='l', before=FX['table'], after=FX['taps-l'])),
        fr('faster!', **face('mischief', pose='point-down', root=T(0, 1), before=FX['table'], after=FX['taps-r'] + FX['beep'])),
        fr('ta-da', base='grin', pose='shrug-hi', before=FX['table'])]),
    dict(id='M3', name='robot-dance', length='1.8 s', reduced='grin', where='Lesson complete (rotates with the dance and the moonwalk)', frames=[
        fr('arm up, stiff', base='grin', pose='flex', root=R(-4), after=FX['beep']),
        fr('snap', base='grin', pose='flex', facing='l', root=R(4)),
        fr('point', base='grin', pose='point-r', root=T(2, 0), after=FX['beep']),
        fr('beep boop', base='grin', pose='victory', ant=(-10, 10))]),
    dict(id='M4', name='moonwalk', length='1.6 s', reduced='grin', where='Lesson complete (rotation)', frames=[
        fr('glides backwards...', base='smug', view='side', pose='dance-a', root=T(12, 0)),
        fr('...while stepping forwards', base='smug', view='side', pose='dance-b', root=T(2, 0), fx=FX['speed-r']),
        fr('still going', base='smug', view='side', pose='dance-a', root=T(-9, 0), fx=FX['speed-r']),
        fr('spin, pose', base='grin', pose='fist-up')]),
    dict(id='M5', name='spring-boing', length='1.1 s', reduced='hyped', where='3 correct in a row; tap reaction', frames=[
        fr('squash', base='determined', pose='crouch', root=S(1.16, .8)),
        fr('BOING', **face('hyped', after='', root=T(0, -12) + ' ' + S(.86, 1.16), air=0)),
        fr('bounce', **face('hyped', after='', root=T(0, -5) + ' ' + S(.95, 1.05), air=0)),
        fr('settle', base='grin', root=S(1.06, .95))]),
    dict(id='M6', name='zoom-by', length='1.2 s', reduced='hyped', where='5 correct in a row', frames=[
        fr('ready', **face('hyped', after='', pose='crouch')),
        fr('zoom out', **face('hyped', after='', fx=FX['speed-l'], root=T(20, 0) + ' ' + R(10))),
        fr('back in from the other side', **face('hyped', after='', fx=FX['speed-l'], root=T(-12, 0) + ' ' + R(10))),
        fr('tada', **face('hyped', after='', pose='fist-up'))]),
    dict(id='M7', name='zero-g', length='2.0 s', reduced='grin', where='Rare gag on quiet pages', frames=[
        fr('floats up', base='curious', pose='float', root=T(0, -8), air=0),
        fr('turning over', base='curious', pose='float', fx='', root=T(0, -9) + ' ' + R(90), air=0),
        fr('...upside down', **face('deadpan', pose='float', root=T(0, -6) + ' ' + R(180), air=0)),
        fr('thud', **face('googly', pose='crouch', root=S(1.14, .84), after=FX['dust'])),
        fr('grin', base='grin')]),
    dict(id='M8', name='sneeze', length='1.4 s', reduced='grin', where='Rare gag on quiet pages', frames=[
        fr('an itch', **face('startled')),
        fr('ah... ah...', base='curious', take={'eyeL': 'sleep', 'eyeR': 'sleep'}, brows=B['high'], fx='',
           root=R(-7) + ' ' + S(.92, 1.08)),
        fr('CHOO: recoil (Newton 3)', base='nudge', eyes=E['squeeze'], mouth=M['achoo'], ant=(-14, -4),
           root=T(-7, 0) + ' ' + R(9) + ' ' + S(1.06, .94), after=FX['spray']),
        fr('googly', **face('googly')),
        fr('all good', base='grin')]),
    dict(id='M9', name='static-zap', length='1.2 s', reduced='grin', where='Rare gag on quiet pages', frames=[
        fr('rubs his head', base='curious', pose='wave-hi', fx='', after=FX['rub']),
        fr('ZAP', **face('startled', ant=FRIZZ, zig=True, after=FX['sparks'])),
        fr('frizzy...', **face('deadpan', ant=(-12, 12), zig=True)),
        fr('grin', base='grin')]),
    dict(id='M10', name='bonk', length='1.6 s', reduced='grin', where='Rare gag on quiet pages; 5th tap in a row', frames=[
        fr('hops', base='determined', pose='crouch', before=FX['edge']),
        fr('wheee', base='grin', root=T(8, -8) + ' ' + R(10), air=6, before=FX['edge']),
        fr('BONK', base='nudge', eyes=E['squeeze'], mouth=M['line'], root=T(11, 0) + ' ' + S(.84, 1.06, 53, 36),
           before=FX['edge'], after=FX['impact']),
        fr('stars', **face('cross-eyed', root=T(3, 0), before=FX['edge'])),
        fr('shakes it off', base='grin', before=FX['edge'])]),
    dict(id='M11', name='hat-flip', length='1.4 s', reduced='skipped', where='Rare gag on quiet pages, only with a wardrobe hat', frames=[
        fr('the hat flips up', **face('startled', look=HAT, hat=T(0, -12) + ' ' + R(-30, 32, 10))),
        fr('spins', **face('startled', look=HAT, root=None, hat=T(0, -18) + ' ' + R(170, 32, 10))),
        fr('lands askew', **face('deadpan', look=HAT, hat=R(26, 32, 12) + ' ' + T(3, 1))),
        fr('straightened', base='grin', look=HAT, pose='wave-hi')]),
    dict(id='M12', name='buffer', length='loops', reduced='buffering', where='While the AI helper thinks', frames=[
        fr('buffering...', **face('buffering')),
        fr('a tiny jitter (2 px)', **face('buffering', eyes=E['ring2'], ghost=T(2, 0))),
        fr('still thinking', **face('buffering', eyes=E['ring2'])),
        fr('ding: answer ready', base='soft-smile', after=FX['ding'])]),
]
TAPS = [
    dict(id='T1', name='boing', caption='1st tap: a little boing', z=face('hyped', after='', root=T(0, -6) + ' ' + S(.92, 1.08), air=0)),
    dict(id='T2', name='giggle', caption='a giggle wiggle', z=dict(base='laugh', root=R(-10))),
    dict(id='T3', name='googly shake', caption='a googly shake', z=face('googly', eyes=E['googly2'], ghost=T(-2.5, 0))),
    dict(id='T4', name='bonk', caption='5th tap in a row: bonk', z=face('cross-eyed')),
    dict(id='T5', name='deadpan', caption='10th tap: a deadpan stare', z=face('deadpan'), bubble="I'm a bot, but that tickles."),
]
SUGAR = [
    ('Lesson complete', 'love', dict(base='love'), 'a grin and a new dance', dict(base='grin', pose='victory'),
     'Hearts leave the everyday lesson.'),
    ('Correct answer', 'joy (rosy cheeks)', dict(base='joy'), 'joy without the rosy cheeks', dict(base='joy', cheeks=''),
     'Same face, less blush.'),
    ('Milestone', 'aww (goo-goo eyes)', dict(base='aww'), 'jaw-drop', FZ['jaw-drop'], 'Surprise instead of melting.'),
    ('Zorp thanked', 'bashful (blush steam)', dict(base='bashful'), 'a wink', dict(base='wink'), 'Cool about it.'),
    ('100-day streak, 100th lesson', 'aww-teary', dict(base='aww-teary'), 'kept, now rare', dict(base='aww-teary'),
     'The sweet faces stay for the biggest moments.'),
]
DECISIONS = [
    ('Z1', 'How much wackiness', ['Medium: celebrations, taps and rare gags on quiet pages', 'A little: celebrations and taps only',
                                  'A lot: gags also on lesson pages, between sections']),
    ('Z2', 'The sugar diet', ['Hearts, goo-goo eyes and tears only for the biggest milestones', "Keep today's sweet faces, add the new ones"]),
    ('Z3', 'Tap reactions', ['Yes, building up with repeated taps', 'No']),
    ('Z4', 'Bot humour (buffering eyes, robot dance, beeps)', ['Yes', 'No: more creature than machine']),
    ('Z5', 'Physics gags', ['Generic gags on quiet pages', 'Also gags that match the topic, later']),
    ('Z6', 'Sound for the new moves', ['Only the robot beeps and the boing, when celebration sounds are on', 'No new sounds']),
    ('Z7', 'Voice', ['A small copy pass: up to 10 new drier, sillier lines', 'Moves and faces only']),
]


# ---------------------------------------------------------------- the page
def esc(s):
    return html.escape(s, quote=True)


def z(spec, vb=None):
    spec = dict(spec)
    if vb:
        spec['vb'] = vb
    return zorp(**spec)


def pick(pid, label):
    return (f'<label class="pk"><input type="checkbox" data-pick="{pid}" checked> Build {esc(label)}</label>')


def face_card(f):
    return (f'<article class="card"><div class="art"><span class="big">{z(f["z"])}</span><span class="sm">{z(f["z"])}</span>'
            f'<span class="was">{z(dict(base=f["near"]))}<small>today: {esc(f["near"])}</small></span></div>'
            f'<h3><span class="id">{f["id"]}</span> {esc(f["name"])}</h3><p>{esc(f["look"])}.</p>'
            f'<p class="where">{esc(f["where"])}.</p>{pick(f["id"], f["name"])}</article>')


def move_row(m):
    frames = ''.join(f'<figure>{z(spec, WIDE)}<figcaption>{esc(cap)}</figcaption></figure>' for cap, spec in m['frames'])
    return (f'<article class="move"><header><h3><span class="id">{m["id"]}</span> {esc(m["name"])}</h3>'
            f'<p>{esc(m["length"])} · reduced motion: {esc(m["reduced"])} · {esc(m["where"])}</p>{pick(m["id"], m["name"])}</header>'
            f'<div class="strip">{frames}</div></article>')


def tap_card(t):
    bubble = f'<span class="bubble">{esc(t["bubble"])}</span>' if t.get('bubble') else ''
    return f'<figure class="tap">{z(t["z"], WIDE)}{bubble}<figcaption><span class="id">{t["id"]}</span> {esc(t["caption"])}</figcaption></figure>'


def sugar_row(r):
    moment, was, wz, now, nz, note = r
    return (f'<tr><th scope="row">{esc(moment)}</th><td><span class="mini">{z(wz)}</span>{esc(was)}</td>'
            f'<td><span class="mini">{z(nz)}</span>{esc(now)}</td><td>{esc(note)}</td></tr>')


def decision(d):
    zid, q, opts = d
    radios = ''.join(f'<label><input type="radio" name="{zid}" value="{"abc"[i]}"{" checked" if i == 0 else ""}> '
                     f'({"abc"[i]}) {esc(o)}{" <em>recommended</em>" if i == 0 else ""}</label>' for i, o in enumerate(opts))
    return f'<fieldset><legend><span class="id">{zid}</span> {esc(q)}</legend>{radios}</fieldset>'


def tokens_css():
    motion = (ROOT / 'static' / 'css' / 'motion.css').read_text(encoding='utf-8')
    return motion


def build():
    hero = ''.join(f'<span class="h">{z(f["z"])}<small>{esc(f["name"])}</small></span>' for f in FACES)
    parts = {'MOTION': tokens_css(), 'HERO': hero,
             'FACES': ''.join(face_card(f) for f in FACES),
             'MOVES': ''.join(move_row(m) for m in MOVES),
             'TAPS': ''.join(tap_card(t) for t in TAPS),
             'SUGAR': ''.join(sugar_row(r) for r in SUGAR),
             'DECISIONS': ''.join(decision(d) for d in DECISIONS)}
    page = PAGE
    for k, v in parts.items():
        page = page.replace(f'@@{k}@@', v)
    assert '@@' not in page
    return page


PAGE = open(Path(__file__).with_name('zorp_antics_sketches_page.html'), encoding='utf-8').read()

if __name__ == '__main__':
    OUT.write_text(build(), encoding='utf-8')
    print(f'wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size:,} B)')
