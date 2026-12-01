"""The sheets' animated figures, slimmed (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, section 4, step 3).

A sheet's SMIL value lists hold a frame for every few hundredths of a second. `slim` rounds each list and drops every
frame that a straight line between its neighbours gives back within the attribute's tolerance, then rewrites
`keyTimes`. `check` then plays the original and the slimmed animation side by side, numerically: at every original
key time, just before and after it, and halfway to the next, the two must agree within the tolerance and the rounding.
SMIL's linear interpolation is exact arithmetic, so this compares every frame a browser can draw without needing one.

Lists that do not interpolate as numbers (discrete, paced or spline timing, colours, paths whose commands change) are
left as they are and reported.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import dom

NUM = re.compile(r'[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?')
# (tolerance, decimals) by attribute: user units for geometry, much finer for opacities and scales
GEOMETRY = (0.3, 1)
FINE = (0.005, 3)
TOLERANCE = {'opacity': FINE, 'fill-opacity': FINE, 'stroke-opacity': FINE, 'offset': FINE, 'stop-opacity': FINE}
GEOMETRIC = {'x', 'y', 'x1', 'y1', 'x2', 'y2', 'cx', 'cy', 'r', 'rx', 'ry', 'width', 'height', 'd', 'points', 'dx',
             'dy', 'font-size', 'stroke-width', 'stroke-dashoffset', 'stroke-dasharray', 'startOffset', 'path'}
STATIC_ROUNDED = {'d', 'points', 'x', 'y', 'x1', 'y1', 'x2', 'y2', 'cx', 'cy', 'r', 'rx', 'ry', 'width', 'height',
                  'transform'}
ANIMATIONS = ('animate', 'animatetransform', 'animatemotion')


def tolerance(node):
    attr = node.get('attributename', '')
    if node.tag == 'animatetransform':
        return FINE if node.get('type', 'translate') == 'scale' else GEOMETRY
    if node.tag == 'animatemotion':
        return GEOMETRY
    if attr in TOLERANCE:
        return TOLERANCE[attr]
    return GEOMETRY if attr in GEOMETRIC else FINE


def fmt(v, dp):
    s = f'{v:.{dp}f}'
    if '.' in s:
        s = s.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def split_list(text):
    items = [v.strip() for v in text.split(';')]
    return items[:-1] if items and items[-1] == '' else items


def frames(values):
    """[(template, [numbers])] for a value list, or None when the frames do not share one template."""
    out = []
    for v in values:
        nums = [float(m) for m in NUM.findall(v)]
        template = NUM.sub('#', v.replace(',', ' ').strip())
        template = re.sub(r'\s+', ' ', template)
        while '##' in template:
            template = template.replace('##', '# #')
        out.append((template, nums))
    if not out or any(t != out[0][0] or len(n) != len(out[0][1]) for t, n in out) or not out[0][1]:
        return None
    return out


def fill(template, nums, dp):
    while '##' in template:
        template = template.replace('##', '# #')
    it = iter(nums)
    return re.sub('#', lambda _m: fmt(next(it), dp), template)


def renumber(text, dp):
    """Every number in an attribute rounded to dp decimals, with a space wherever two numbers would run together."""
    def one(m):
        s = fmt(float(m.group()), dp)
        before = text[m.start() - 1] if m.start() else ''
        return (' ' + s) if (before.isdigit() or before == '.') and not s.startswith('-') else s
    return NUM.sub(one, text)


def key_times(node, n):
    """The key times as numbers and as written (an even spacing when the sheet gives none)."""
    kt = node.get('keytimes')
    if kt:
        tokens = split_list(kt)
        if len(tokens) != n:
            return None, None
        return [float(t) for t in tokens], tokens
    times = [i / (n - 1) for i in range(n)] if n > 1 else [0.0]
    return times, [fmt(t, 6) for t in times]


def _deviation(times, vecs, a, b, k):
    ta, tb = times[a], times[b]
    s = (times[k] - ta) / (tb - ta)
    return max(abs(vk - (va + (vb - va) * s)) for vk, va, vb in zip(vecs[k], vecs[a], vecs[b]))


def _simplify(times, vecs, lo, hi, tol, keep):
    """Ramer-Douglas-Peucker on one stretch without repeated times: marks the frames to keep."""
    stack = [(lo, hi)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        worst, at = -1.0, None
        for k in range(a + 1, b):
            d = _deviation(times, vecs, a, b, k)
            if d > worst:
                worst, at = d, k
        if worst > tol:
            keep.add(at)
            stack.append((a, at))
            stack.append((at, b))


def simplify(times, vecs, tol):
    keep = {0, len(times) - 1}
    # a repeated key time is a jump: both frames stay, and each side is simplified on its own
    cuts = [0]
    for i in range(1, len(times)):
        if times[i] == times[i - 1]:
            keep.update((i - 1, i))
            cuts.extend((i - 1, i))
    cuts.append(len(times) - 1)
    for lo, hi in zip(cuts[::2], cuts[1::2]):
        if hi > lo:
            _simplify(times, vecs, lo, hi, tol, keep)
    return sorted(keep)


def value_at(times, vecs, t, side=+1):
    """SMIL linear interpolation at time t (0..1); at a repeated time, side picks the frame after (+1) or before (-1)."""
    n = len(times)
    if t <= times[0]:
        return vecs[0]
    if t >= times[-1]:
        return vecs[-1]
    hits = [i for i in range(n) if times[i] == t]
    if hits:
        return vecs[hits[-1] if side > 0 else hits[0]]
    for i in range(n - 1):
        if times[i] < t < times[i + 1]:
            s = (t - times[i]) / (times[i + 1] - times[i])
            return [a + (b - a) * s for a, b in zip(vecs[i], vecs[i + 1])]
    return vecs[-1]


def compare(times, vecs, new_times, new_vecs):
    """The largest difference between two animations over every moment that matters."""
    moments = []
    for i, t in enumerate(times):
        moments += [(t, -1), (t, +1)]
        if i + 1 < len(times):
            moments.append(((t + times[i + 1]) / 2, +1))
    worst = 0.0
    for t, side in moments:
        a = value_at(times, vecs, t, side)
        b = value_at(new_times, new_vecs, t, side)
        worst = max(worst, max(abs(x - y) for x, y in zip(a, b)))
    return worst


@dataclass
class Animation:
    where: str
    attribute: str
    before: int
    after: int
    deviation: float = 0.0
    allowed: float = 0.0
    skipped: str = ''

    @property
    def ok(self):
        return bool(self.skipped) or self.deviation <= self.allowed + 1e-9


@dataclass
class FigureResult:
    name: str
    bytes_before: int
    bytes_after: int = 0
    animations: list = field(default_factory=list)
    classes: set = field(default_factory=set)
    issues: list = field(default_factory=list)
    svg: str = ''

    @property
    def frame_check_ok(self):
        return all(a.ok for a in self.animations)


def slim_animation(node, where):
    values = node.get('values')
    attr = node.get('attributename') or node.get('type') or node.tag
    if values is None:
        return Animation(where, attr, 0, 0, skipped='no value list (from/to)')
    items = split_list(values)
    mode = node.get('calcmode', 'paced' if node.tag == 'animatemotion' else 'linear')
    if mode != 'linear':
        return Animation(where, attr, len(items), len(items), skipped=f'{mode} timing')
    parsed = frames(items)
    if parsed is None:
        return Animation(where, attr, len(items), len(items), skipped='frames that do not interpolate as numbers')
    tol, dp = tolerance(node)
    times, tokens = key_times(node, len(items))
    if times is None:
        return Animation(where, attr, len(items), len(items), skipped='keyTimes and values differ in length')
    template = parsed[0][0]
    original = [n for _t, n in parsed]
    rounded = [[round(v, dp) for v in vec] for vec in original]
    keep = simplify(times, rounded, tol)
    new_vecs = [rounded[i] for i in keep]
    node.attrs['values'] = ';'.join(fill(template, v, dp) for v in new_vecs)
    node.attrs['keytimes'] = ';'.join(tokens[i] for i in keep)
    written = [float(tokens[i]) for i in keep]
    result = Animation(where, attr, len(items), len(keep), allowed=tol + 0.5 * 10 ** -dp)
    result.deviation = compare(times, original, written, new_vecs)
    return result


def _round_static(node):
    for key in STATIC_ROUNDED & set(node.attrs):
        value = node.attrs[key]
        if value is None:
            continue
        fine = key == 'transform' and ('scale' in value or 'matrix' in value)
        node.attrs[key] = renumber(value, 3 if fine else 1)


def _strip_blank(node):
    if node.tag in ('text', 'tspan', 'textpath', 'title', 'desc'):
        return
    node.children = [c for c in node.children if isinstance(c, dom.Node) or c.strip()]
    for c in node.kids():
        _strip_blank(c)


def _prefix_ids(svg, prefix):
    ids = {n.get('id'): f'{prefix}-{n.get("id")}' for n in [svg] + list(svg.iter()) if n.get('id')}
    if not ids:
        return
    names = '|'.join(map(re.escape, sorted(ids, key=len, reverse=True)))
    pattern = re.compile(r'(url\(#|^#)(%s)(?![\w-])(\))?' % names)
    timing = re.compile(r'(?<![\w-])(%s)(?=\.(?:begin|end|repeat|click))' % names)
    for n in [svg] + list(svg.iter()):
        for k, v in list(n.attrs.items()):
            if v is None:
                continue
            if k == 'id':
                n.attrs[k] = ids[v]
            elif k in ('begin', 'end'):
                n.attrs[k] = timing.sub(lambda m: ids[m.group(1)], v)
            elif '#' in v:
                n.attrs[k] = pattern.sub(lambda m: m.group(1) + ids[m.group(2)] + (m.group(3) or ''), v)


def slim(svg, name, known_classes=(), label=None):
    """Slim one figure (an <svg> Node, changed in place) and return its FigureResult, with the SVG text."""
    before = len(svg.html().encode('utf-8'))
    result = FigureResult(name, before)
    for i, node in enumerate(n for n in svg.iter() if n.tag in ANIMATIONS):
        result.animations.append(slim_animation(node, f'{node.tag} {i + 1} ({node.parent.tag})'))
    for node in [svg] + list(svg.iter()):
        if node.tag not in ANIMATIONS:
            _round_static(node)
        result.classes.update(node.classes())
        if node.tag in ('script', 'foreignobject', 'style') or any(k.startswith('on') for k in node.attrs):
            result.issues.append(f'a <{node.tag}> or an event handler inside the figure')
        for k, v in node.attrs.items():
            if k in ('href', 'xlink:href') and v and not v.startswith('#'):
                result.issues.append(f'an outside link ({v[:40]})')
    _strip_blank(svg)
    _prefix_ids(svg, 's67-' + name.replace('_', '-'))
    if label and not svg.get('aria-label'):
        svg.attrs['aria-label'] = label
    svg.attrs.setdefault('role', 'img')
    if not svg.get('aria-label'):
        result.issues.append('no aria-label')
    animated = any(n.tag in ANIMATIONS for n in svg.iter())
    groups = {c for n in svg.iter() for c in n.classes()}
    if animated and not {'anim', 'still'} <= groups:
        result.issues.append('animated, but without both an .anim and a .still group')
    unknown = sorted(c for c in result.classes - set(known_classes) - {'plot', 'animfig', 'anim', 'still'})
    if known_classes and unknown:
        result.issues.append('classes the stylesheet does not define: ' + ', '.join(unknown))
    svg.attrs.setdefault('xmlns', 'http://www.w3.org/2000/svg')
    result.svg = svg.html() + '\n'
    result.bytes_after = len(result.svg.encode('utf-8'))
    for a in result.animations:
        if not a.ok:
            result.issues.append(f'{a.where} {a.attribute}: moved {a.deviation:.3f}, allowed {a.allowed:.3f}')
    return result


def css_classes(css_text):
    return set(re.findall(r'\.([a-zA-Z][\w-]*)', css_text))
