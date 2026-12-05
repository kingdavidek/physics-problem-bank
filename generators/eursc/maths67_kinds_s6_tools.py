"""Helpers shared by the S6 kinds (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md, Phase 4): drawn graphs (decision G8).

``graph_svg`` draws one or more curves on a grid with numbered axes, and dots at chosen points (filled: the point is
on the graph; open: it is not). ``panels_svg`` draws four small graphs numbered 1 to 4 for a "which graph" question.
Both are sized for a phone (``max-width:100%``), as the S7 drawings are.
"""
from __future__ import annotations

import math

from fractions import Fraction as F

_BOX = ('style="background:#f9f8f5;border-radius:8px;display:block;margin:0 auto;max-width:100%;" role="img" '
        'aria-label="{aria}"')
_INK, _CURVE, _CURVE2, _GRID = '#333', '#01696f', '#a13544', '#ddd'


def _tick(v):
    v = F(v).limit_denominator(1000)
    if v.denominator == 1:
        return str(v.numerator).replace('-', '−')
    return f'{float(v):g}'.replace('-', '−')


def _clip(pts, y_lo, y_hi):
    """Split a list of points into runs that stay inside [y_lo, y_hi] (a curve leaves the frame near an asymptote)."""
    runs, run = [], []
    for x, y in pts:
        if y is None or not math.isfinite(y) or y < y_lo - 0.02 * (y_hi - y_lo) or y > y_hi + 0.02 * (y_hi - y_lo):
            if len(run) > 1:
                runs.append(run)
            run = []
        else:
            run.append((x, y))
    if len(run) > 1:
        runs.append(run)
    return runs


def sample(fn, x_lo, x_hi, n=240):
    """[(x, fn(x))] on [x_lo, x_hi]; None where fn fails (outside the domain)."""
    out = []
    for i in range(n + 1):
        x = x_lo + (x_hi - x_lo) * i / n
        try:
            y = float(fn(x))
        except (ValueError, ZeroDivisionError, OverflowError):
            y = None
        out.append((x, y))
    return out


def graph_svg(curves, x_lo, x_hi, y_lo, y_hi, *, x_step=1, y_step=1, dots=(), dashed=(), labels=('x', 'y'),
              aria='A graph', size=(420, 340)):
    """``curves``: lists of (x, y) points; ``dots``: (x, y, filled); ``dashed``: ('v', x) or ('h', y) lines."""
    W, H = size
    PL, PR, PT, PB = 40, 24, 16, 30

    def sx(x):
        return PL + (x - x_lo) / (x_hi - x_lo) * (W - PL - PR)

    def sy(y):
        return H - PB - (y - y_lo) / (y_hi - y_lo) * (H - PT - PB)
    out = []
    xs = [x_lo + i * x_step for i in range(int(round((x_hi - x_lo) / x_step)) + 1)]
    ys = [y_lo + i * y_step for i in range(int(round((y_hi - y_lo) / y_step)) + 1)]
    for x in xs:
        out.append(f'<line x1="{sx(x):.1f}" y1="{PT}" x2="{sx(x):.1f}" y2="{H - PB}" stroke="{_GRID}"/>')
    for y in ys:
        out.append(f'<line x1="{PL}" y1="{sy(y):.1f}" x2="{W - PR}" y2="{sy(y):.1f}" stroke="{_GRID}"/>')
    ax_y = sy(0) if y_lo <= 0 <= y_hi else H - PB
    ax_x = sx(0) if x_lo <= 0 <= x_hi else PL
    out.append(f'<line x1="{PL}" y1="{ax_y:.1f}" x2="{W - PR}" y2="{ax_y:.1f}" stroke="{_INK}" stroke-width="1.3"/>')
    out.append(f'<line x1="{ax_x:.1f}" y1="{PT}" x2="{ax_x:.1f}" y2="{H - PB}" stroke="{_INK}" stroke-width="1.3"/>')
    for x in xs:
        if x != 0:
            out.append(f'<text x="{sx(x):.1f}" y="{min(ax_y + 14, H - 4):.1f}" font-size="11" text-anchor="middle" '
                       f'fill="{_INK}">{_tick(x)}</text>')
    for y in ys:
        if y != 0:
            out.append(f'<text x="{ax_x - 5:.1f}" y="{sy(y) + 4:.1f}" font-size="11" text-anchor="end" fill="{_INK}">'
                       f'{_tick(y)}</text>')
    out.append(f'<text x="{ax_x - 5:.1f}" y="{ax_y + 14:.1f}" font-size="11" text-anchor="end" fill="{_INK}">0</text>')
    out.append(f'<text x="{W - PR + 6}" y="{ax_y + 4:.1f}" font-size="12" fill="{_INK}" font-style="italic">'
               f'{labels[0]}</text>')
    out.append(f'<text x="{ax_x + 6:.1f}" y="{PT + 10}" font-size="12" fill="{_INK}" font-style="italic">{labels[1]}</text>')
    for kind, v in dashed:
        if kind == 'v':
            out.append(f'<line x1="{sx(v):.1f}" y1="{PT}" x2="{sx(v):.1f}" y2="{H - PB}" stroke="{_CURVE2}" '
                       f'stroke-width="1.4" stroke-dasharray="6,4"/>')
        else:
            out.append(f'<line x1="{PL}" y1="{sy(v):.1f}" x2="{W - PR}" y2="{sy(v):.1f}" stroke="{_CURVE2}" '
                       f'stroke-width="1.4" stroke-dasharray="6,4"/>')
    for pts in curves:
        for run in _clip(pts, y_lo, y_hi):
            path = ' '.join(f'{sx(x):.1f},{sy(min(max(y, y_lo), y_hi)):.1f}' for x, y in run)
            out.append(f'<polyline points="{path}" fill="none" stroke="{_CURVE}" stroke-width="2.4"/>')
    for x, y, filled in dots:
        fill = _CURVE if filled else '#f9f8f5'
        out.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="4.5" fill="{fill}" stroke="{_CURVE}" stroke-width="2"/>')
    box = _BOX.format(aria=aria)
    return (f'<div style="text-align:center;margin:10px 0;"><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'{box}>{"".join(out)}</svg></div>')


def panels_svg(panels, x_lo, x_hi, y_lo, y_hi, *, x_step=1, y_step=1, aria='Four graphs numbered 1 to 4', dots=None):
    """Four small graphs in a 2 × 2 grid, numbered 1 to 4 (numbers, so that they are not confused with the letters of
    the options, which are shuffled); ``panels``: four lists of curves (lists of points); ``dots``: four lists of
    (x, y) points drawn as filled dots (the points of a sequence)."""
    W, H, G = 200, 160, 12
    PL, PR, PT, PB = 22, 8, 18, 18

    def frame(ox, oy, curves, label, pts_dots=()):
        def sx(x):
            return ox + PL + (x - x_lo) / (x_hi - x_lo) * (W - PL - PR)

        def sy(y):
            return oy + H - PB - (y - y_lo) / (y_hi - y_lo) * (H - PT - PB)
        out = [f'<rect x="{ox}" y="{oy}" width="{W}" height="{H}" rx="6" fill="#fff" stroke="#ccc"/>']
        xs = [x_lo + i * x_step for i in range(int(round((x_hi - x_lo) / x_step)) + 1)]
        ys = [y_lo + i * y_step for i in range(int(round((y_hi - y_lo) / y_step)) + 1)]
        for x in xs:
            out.append(f'<line x1="{sx(x):.1f}" y1="{oy + PT}" x2="{sx(x):.1f}" y2="{oy + H - PB}" stroke="{_GRID}"/>')
        for y in ys:
            out.append(f'<line x1="{ox + PL}" y1="{sy(y):.1f}" x2="{ox + W - PR}" y2="{sy(y):.1f}" stroke="{_GRID}"/>')
        ax_y = sy(0) if y_lo <= 0 <= y_hi else oy + H - PB
        ax_x = sx(0) if x_lo <= 0 <= x_hi else ox + PL
        out.append(f'<line x1="{ox + PL}" y1="{ax_y:.1f}" x2="{ox + W - PR}" y2="{ax_y:.1f}" stroke="{_INK}"/>')
        out.append(f'<line x1="{ax_x:.1f}" y1="{oy + PT}" x2="{ax_x:.1f}" y2="{oy + H - PB}" stroke="{_INK}"/>')
        for x in xs:
            if x != 0 and (x - x_lo) % (2 * x_step) == 0:
                out.append(f'<text x="{sx(x):.1f}" y="{min(ax_y + 11, oy + H - 3):.1f}" font-size="9" '
                           f'text-anchor="middle" fill="{_INK}">{_tick(x)}</text>')
        for y in ys:
            if y != 0 and (y - y_lo) % (2 * y_step) == 0:
                out.append(f'<text x="{ax_x - 3:.1f}" y="{sy(y) + 3:.1f}" font-size="9" text-anchor="end" '
                           f'fill="{_INK}">{_tick(y)}</text>')
        for pts in curves:
            for run in _clip(pts, y_lo, y_hi):
                path = ' '.join(f'{sx(x):.1f},{sy(min(max(y, y_lo), y_hi)):.1f}' for x, y in run)
                out.append(f'<polyline points="{path}" fill="none" stroke="{_CURVE}" stroke-width="2"/>')
        for x, y in pts_dots:
            out.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="3.6" fill="{_CURVE}"/>')
        out.append(f'<text x="{ox + 8}" y="{oy + 14}" font-size="13" font-weight="bold" fill="{_INK}">{label}</text>')
        return ''.join(out)
    dots = dots or [[], [], [], []]
    body = ''.join(frame((k % 2) * (W + G), (k // 2) * (H + G), panels[k], str(k + 1), dots[k]) for k in range(4))
    TW, TH = 2 * W + G, 2 * H + G
    box = _BOX.format(aria=aria)
    return (f'<div style="text-align:center;margin:10px 0;"><svg width="{TW}" height="{TH}" viewBox="0 0 {TW} {TH}" '
            f'{box}>{body}</svg></div>')
