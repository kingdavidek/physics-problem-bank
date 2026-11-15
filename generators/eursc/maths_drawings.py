"""Drawings for the European School maths kinds (docs/EURSC_MATHS_S4_S5_PLAN.md, Phase 2), on models/svg_kit.

* ``frequency_histogram``: equal class widths, frequency on the vertical axis (both syllabuses, S4; GCSE histograms
  use frequency density).
* ``proportion_graph``: the graph of a direct (a line through the origin) or an inverse (a hyperbola) proportion with
  one marked point whose coordinates are printed beside it.
* ``intercept_figure``: two lines from O cut by AA' and BB', with the given lengths printed beside their parts
  (the intercept theorem and its converse; labelled not to scale).
* ``flowchart`` (Phase 3): a flowchart with one question, either a branch or a loop back.
* ``periodic_graph`` (Phase 3): y = a·sin(bx) + d or cos over degrees, with dashed lines at the maximum, the midline
  and the minimum.
"""
from __future__ import annotations

from models.svg_kit import FONT_FAMILY, FONT_SIZE, FONT_WEIGHT, PALETTE, _text, shape_label, svg


def _axes(PL, PT, pw, ph, W, PR, p):
    return [
        f'<line x1="{PL}" y1="{PT + ph}" x2="{W - PR}" y2="{PT + ph}" stroke="{p["ink_muted"]}" stroke-width="1.5"/>',
        f'<line x1="{PL}" y1="{PT}" x2="{PL}" y2="{PT + ph}" stroke="{p["ink_muted"]}" stroke-width="1.5"/>',
    ]


def _y_label(text, PT, ph, p):
    cy = PT + ph // 2
    return (f'<text x="14" y="{cy}" fill="{p["ink_muted"]}" font-size="{FONT_SIZE}" font-weight="{FONT_WEIGHT}" '
            f'font-family="{FONT_FAMILY}" transform="rotate(-90,14,{cy})" text-anchor="middle">{text}</text>')


def frequency_histogram(lows, width, freqs, *, x_label='Class intervals', title='Histogram', max_width=460):
    """Bars of equal width ``width`` starting at each of ``lows``; each bar's height is its frequency (labelled)."""
    W, H = 460, 310
    PL, PR, PT, PB = 62, 22, 32, 52
    pw, ph = W - PL - PR, H - PT - PB
    top = max(freqs)
    step = 2 if top <= 12 else 5 if top <= 30 else 10
    y_max = ((top + step - 1) // step) * step
    lo, hi = lows[0], lows[-1] + width
    p = PALETTE

    def sx(v):
        return PL + (v - lo) / (hi - lo) * pw

    def sy(v):
        return PT + ph - v / y_max * ph

    def body(_ids):
        parts = _axes(PL, PT, pw, ph, W, PR, p)
        for low, f in zip(lows, freqs):
            x0, x1 = sx(low), sx(low + width)
            parts.append(f'<rect x="{x0:.0f}" y="{sy(f):.0f}" width="{x1 - x0:.0f}" height="{PT + ph - sy(f):.0f}" '
                         f'fill="{p["brand"]}" opacity="0.85" stroke="{p["surface"]}" stroke-width="1"/>')
            parts.append(shape_label((x0 + x1) / 2, sy(f) - 6, f))
            parts.append(shape_label(x0, PT + ph + 18, low))
        parts.append(shape_label(sx(hi), PT + ph + 18, hi))
        for v in range(0, y_max + 1, step):
            parts.append(f'<line x1="{PL - 4}" y1="{sy(v):.0f}" x2="{PL}" y2="{sy(v):.0f}" stroke="{p["ink_muted"]}"/>')
            parts.append(_text(PL - 7, sy(v) + 4, v, fill=p['ink_muted'], anchor='end'))
        parts.append(shape_label(W // 2, H - 8, x_label))
        parts.append(_y_label('Frequency', PT, ph, p))
        return ''.join(parts)

    desc = (f'Histogram with equal class widths of {width}: '
            + ', '.join(f'{low} to {low + width}: {f}' for low, f in zip(lows, freqs)) + '.')
    return svg(W, H, title=title, desc=desc, body=body, max_width=max_width, variant='chart')


def intercept_figure(ratio, labels, *, title='Two lines cut by two parallel lines', max_width=380):
    """Two lines from O; A, B on the upper one and A', B' on the lower one, with AA' and BB' drawn. ``ratio`` is OA/OB
    (the points are placed with it on both lines, so the figure looks the same whether or not the lines are parallel:
    it is labelled not to scale). ``labels`` maps 'OA', 'AB', "OA'" and "A'B'" to the text printed beside that part."""
    import math as _m
    W, H = 380, 230
    ox, oy, L = 28, 118, 320
    up, down = _m.radians(-24), _m.radians(20)
    p = PALETTE

    def at(angle, t):
        return ox + L * t * _m.cos(angle), oy + L * t * _m.sin(angle)

    A, B = at(up, ratio), at(up, 1)
    A2, B2 = at(down, ratio), at(down, 1)

    def body(_ids):
        parts = []
        for end in (at(up, 1.06), at(down, 1.06)):
            parts.append(f'<line x1="{ox}" y1="{oy}" x2="{end[0]:.1f}" y2="{end[1]:.1f}" stroke="{p["ink_muted"]}" stroke-width="1.5"/>')
        for P, Q in ((A, A2), (B, B2)):
            parts.append(f'<line x1="{P[0]:.1f}" y1="{P[1]:.1f}" x2="{Q[0]:.1f}" y2="{Q[1]:.1f}" stroke="{p["brand"]}" stroke-width="2"/>')
        for (x, y), name, dy in ((A, 'A', -10), (B, 'B', -10), (A2, "A'", 20), (B2, "B'", 20)):
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{p["ink"]}"/>')
            parts.append(_text(x, y + dy, name, fill=p['ink'], anchor='middle'))
        parts.append(_text(ox - 10, oy + 5, 'O', fill=p['ink'], anchor='middle'))

        def mid(P, Q, dy):
            return (P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2 + dy
        spots = {'OA': mid((ox, oy), A, -12), 'AB': mid(A, B, -12), "OA'": mid((ox, oy), A2, 20), "A'B'": mid(A2, B2, 20)}
        for key, text in labels.items():
            x, y = spots[key]
            parts.append(_text(x, y, text, fill=p['measure'], anchor='middle'))
        parts.append(_text(W - 8, H - 8, 'Not drawn to scale', fill=p['ink_muted'], anchor='end'))
        return ''.join(parts)

    desc = ('Two lines meet at O. A and B lie on one line, A prime and B prime on the other; the segments AA prime and '
            'BB prime join them. ' + '; '.join(f'{k} = {v}' for k, v in labels.items()) + '.')
    return svg(W, H, title=title, desc=desc, body=body, max_width=max_width, variant='chart')


def proportion_graph(kind, k, point, *, x_max, y_max, title=None, max_width=360):
    """y = kx (``kind`` 'direct') or y = k/x ('inverse') for 0 < x <= x_max, with ``point`` = (a, b) marked."""
    W, H = 360, 300
    PL, PR, PT, PB = 48, 18, 18, 42
    pw, ph = W - PL - PR, H - PT - PB
    p = PALETTE
    a, b = point

    def sx(v):
        return PL + v / x_max * pw

    def sy(v):
        return PT + ph - min(v, y_max) / y_max * ph

    def body(_ids):
        parts = _axes(PL, PT, pw, ph, W, PR, p)
        if kind == 'direct':
            x_end = min(x_max, y_max / k)
            parts.append(f'<line x1="{sx(0):.0f}" y1="{sy(0):.0f}" x2="{sx(x_end):.1f}" y2="{sy(k * x_end):.1f}" '
                         f'stroke="{p["brand"]}" stroke-width="2.5"/>')
        else:
            x0 = k / y_max
            pts = [x0 + (x_max - x0) * i / 60 for i in range(61)]
            path = 'M' + ' L'.join(f'{sx(x):.1f},{sy(k / x):.1f}' for x in pts)
            parts.append(f'<path d="{path}" fill="none" stroke="{p["brand"]}" stroke-width="2.5"/>')
        parts.append(f'<circle cx="{sx(a):.1f}" cy="{sy(b):.1f}" r="5" fill="{p["measure"]}"/>')
        parts.append(_text(sx(a) + 8, sy(b) - 8, f'({a}, {b})', fill=p['ink'], anchor='start'))
        for v in (0, x_max // 2, x_max):
            parts.append(shape_label(sx(v), PT + ph + 18, v))
        for v in (y_max // 2, y_max):
            parts.append(_text(PL - 7, sy(v) + 4, v, fill=p['ink_muted'], anchor='end'))
        parts.append(shape_label(W - PR - 4, PT + ph + 34, 'x', anchor='end'))
        parts.append(_text(PL - 30, PT + 10, 'y', fill=p['ink_muted'], anchor='start'))
        return ''.join(parts)

    shape = 'a straight line through the origin' if kind == 'direct' else 'a curve that falls as x grows'
    return svg(W, H, title=title or 'Graph of a proportion', desc=f'The graph is {shape}; the point ({a}, {b}) is marked.',
               body=body, max_width=max_width, variant='chart')


def _box(x, y, w, h, text, p, shape='rect'):
    """A flowchart box centred on (x, y): 'rect' (a step), 'round' (start, end), 'para' (input, output), 'diamond'."""
    if shape == 'diamond':
        pts = f'{x},{y - h / 2} {x + w / 2},{y} {x},{y + h / 2} {x - w / 2},{y}'
        outline = f'<polygon points="{pts}" fill="{p["surface"]}" stroke="{p["brand"]}" stroke-width="2"/>'
    elif shape == 'para':
        k = 10
        pts = f'{x - w / 2 + k},{y - h / 2} {x + w / 2 + k},{y - h / 2} {x + w / 2 - k},{y + h / 2} {x - w / 2 - k},{y + h / 2}'
        outline = f'<polygon points="{pts}" fill="{p["surface"]}" stroke="{p["brand"]}" stroke-width="2"/>'
    else:
        r = h / 2 if shape == 'round' else 4
        outline = (f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="{r}" fill="{p["surface"]}" '
                   f'stroke="{p["brand"]}" stroke-width="2"/>')
    return outline + _text(x, y + 5, text, fill=p['ink'])


def _arrow(points, ids, p):
    path = 'M' + ' L'.join(f'{a:.0f},{b:.0f}' for a, b in points)
    return (f'<path d="{path}" fill="none" stroke="{p["ink_muted"]}" stroke-width="1.5" '
            f'marker-end="url(#{ids["arrow"]})"/>')


def flowchart(kind, steps, *, title='Flowchart', max_width=360):
    """A flowchart drawn from top to bottom. ``steps`` is the text of each box:

    * ``kind`` 'branch': input, step, question, the step on Yes (drawn to the right), output. The No path goes
      straight down to the output.
    * ``kind`` 'loop': input, step, question, output. The No path goes back up to the step.
    """
    p = PALETTE
    W, cx, gap, bh = 360, 150, 66, 36
    if kind == 'branch':
        inp, step, question, yes_step, out = steps
        rows = ['Start', inp, step, question, out, 'End']
    else:
        inp, step, question, out = steps
        rows = ['Start', inp, step, question, out, 'End']
    H = 30 + gap * (len(rows) - 1) + 30
    ys = [30 + gap * i for i in range(len(rows))]
    shapes = ['round', 'para', 'rect', 'diamond', 'para', 'round']

    def body(ids):
        parts = []
        for i in range(len(rows) - 1):
            parts.append(_arrow([(cx, ys[i] + (30 if shapes[i] == 'diamond' else bh / 2)),
                                 (cx, ys[i + 1] - (30 if shapes[i + 1] == 'diamond' else bh / 2))], ids, p))
        for y, text, shape in zip(ys, rows, shapes):
            w, h = (180, 60) if shape == 'diamond' else (150 if shape != 'round' else 90, bh)
            parts.append(_box(cx, y, w, h, text, p, shape))
        qy = ys[3]
        if kind == 'branch':
            bx, by = 290, qy + gap / 2
            parts.append(_arrow([(cx + 90, qy), (bx, qy), (bx, by - bh / 2)], ids, p))
            parts.append(_text(cx + 104, qy - 8, 'Yes', fill=p['ink_muted'], anchor='start'))
            parts.append(_box(bx, by, 120, bh, yes_step, p))
            parts.append(_arrow([(bx, by + bh / 2), (bx, ys[4]), (cx + 76, ys[4])], ids, p))
            parts.append(_text(cx + 8, qy + 46, 'No', fill=p['ink_muted'], anchor='start'))
        else:
            lx = cx - 120
            parts.append(_arrow([(cx - 90, qy), (lx, qy), (lx, ys[2]), (cx - 76, ys[2])], ids, p))
            parts.append(_text(cx - 98, qy - 8, 'No', fill=p['ink_muted'], anchor='end'))
            parts.append(_text(cx + 8, qy + 46, 'Yes', fill=p['ink_muted'], anchor='start'))
        return ''.join(parts)

    if kind == 'branch':
        desc = (f'Flowchart: start; {inp}; {step}; {question} If yes: {yes_step}, then {out}. If no: {out} directly; end.')
    else:
        desc = f'Flowchart: start; {inp}; {step}; {question} If no, go back to "{step}". If yes: {out}; end.'
    return svg(W, H, title=title, desc=desc, body=body, max_width=max_width, variant='chart')


def periodic_graph(a, b, d, *, fn='sin', x_max=360, title='Graph of a periodic function', max_width=460):
    """y = a·sin(b·x) + d (or cos) for 0 ≤ x ≤ x_max degrees, with grid lines at the maximum, the midline and the
    minimum, and the x axis marked every 90°/b."""
    import math as _m
    W, H = 460, 280
    PL, PR, PT, PB = 52, 16, 20, 40
    pw, ph = W - PL - PR, H - PT - PB
    p = PALETTE
    top, bottom = d + abs(a), d - abs(a)
    y_hi = max(top, 0) + 1
    y_lo = min(bottom, 0) - 1

    def sx(v):
        return PL + v / x_max * pw

    def sy(v):
        return PT + (y_hi - v) / (y_hi - y_lo) * ph

    f = _m.sin if fn == 'sin' else _m.cos

    def body(_ids):
        parts = []
        for v in sorted({top, d, bottom, 0}):
            dash = '' if v == 0 else ' stroke-dasharray="4 4"'
            parts.append(f'<line x1="{PL}" y1="{sy(v):.1f}" x2="{W - PR}" y2="{sy(v):.1f}" stroke="{p["ink_muted"]}" '
                         f'stroke-width="{1.5 if v == 0 else 1}"{dash}/>')
            parts.append(_text(PL - 7, sy(v) + 4, _num_label(v), fill=p['ink_muted'], anchor='end'))
        parts.append(f'<line x1="{PL}" y1="{PT}" x2="{PL}" y2="{PT + ph}" stroke="{p["ink_muted"]}" stroke-width="1.5"/>')
        step = 90 / b
        k = 0
        while k * step <= x_max + 1e-9:
            x = k * step
            parts.append(f'<line x1="{sx(x):.1f}" y1="{sy(0) - 4:.1f}" x2="{sx(x):.1f}" y2="{sy(0) + 4:.1f}" stroke="{p["ink_muted"]}"/>')
            parts.append(_text(sx(x), PT + ph + 18, f'{_num_label(x)}°', fill=p['ink_muted']))
            k += 1
        pts = [i * x_max / 240 for i in range(241)]
        path = 'M' + ' L'.join(f'{sx(x):.1f},{sy(a * f(_m.radians(b * x)) + d):.1f}' for x in pts)
        parts.append(f'<path d="{path}" fill="none" stroke="{p["brand"]}" stroke-width="2.5"/>')
        parts.append(_text(W - PR - 4, PT + ph + 34, 'x', fill=p['ink_muted'], anchor='end'))
        return ''.join(parts)

    desc = (f'A wave between {_num_label(bottom)} and {_num_label(top)}, centred on {_num_label(d)}, drawn for x from 0° '
            f'to {x_max}°, with the x axis marked every {_num_label(90 / b)}°.')
    return svg(W, H, title=title, desc=desc, body=body, max_width=max_width, variant='chart')


def _num_label(v):
    v = float(v)
    return str(int(v)) if v.is_integer() else f'{v:g}'
