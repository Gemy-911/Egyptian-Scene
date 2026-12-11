"""Sky, sun/moon, clouds and (at night) stars.  Member 3.

The sun travels along a shallow arc across the sky and wraps around.
At night the same arc carries the moon and GL_POINTS stars appear.
Clouds are groups of overlapping ellipses drifting to the right.
"""

import math
import random

from OpenGL.GL import *

import animation
import config
import drawing_utils as du

# --- module-owned animation state ---------------------------------------
_sun_progress = 0.18          # 0..1 along the sun's arc
SUN_SPEED = 0.016             # full crossing in ~60 seconds

_clouds = [  # (x, y, scale, speed)
    (-6.0, 3.45, 1.00, 0.14),
    (-2.0, 3.95, 0.70, 0.20),
    ( -0.8, 3.45, 1.05, 0.11),
    ( 6.6, 3.55, 0.60, 0.17),
    ( 7.2, 2.95, 0.60, 0.22),
    (-7.4, 2.75, 0.55, 0.19),
]

_rng = random.Random(42)
_stars = [(_rng.uniform(-8.2, 8.2), _rng.uniform(1.3, 4.4),
           _rng.uniform(1.5, 3.0)) for _ in range(90)]


def reset():
    global _sun_progress
    _sun_progress = 0.18


def update(dt):
    global _sun_progress
    _sun_progress = (_sun_progress + dt * SUN_SPEED) % 1.0
    moved = []
    for (x, y, s, v) in _clouds:
        x += v * dt
        if x - 2.2 * s > config.CURRENT_HALF_W + 0.5:
            x = -config.CURRENT_HALF_W - 2.2 * s
        moved.append((x, y, s, v))
    _clouds[:] = moved


def _sun_position():
    x = -7.0 + 14.0 * _sun_progress
    y = 1.35 + math.sin(math.pi * _sun_progress) * 2.45
    return x, y


def draw():
    pal = config.get_palette(animation.STATE.night)
    hw = config.CURRENT_HALF_W + 0.6
    hh = config.CURRENT_HALF_H + 0.6

    # Three-stop gradient sky (top -> mid -> horizon) as thin GL_QUADS.
    bands = 36
    y0, y1 = 1.05, hh
    band_h = (y1 - y0) / bands
    for i in range(bands):
        t = i / float(bands - 1)              # 0 at horizon, 1 at top
        if t < 0.5:
            col = du.lerp_color(pal["sky_horizon"], pal["sky_mid"], t * 2.0)
        else:
            col = du.lerp_color(pal["sky_mid"], pal["sky_top"], (t - 0.5) * 2.0)
        du.rect_corner(-hw, y0 + i * band_h, 2 * hw, band_h + 0.02, col)

    if animation.STATE.night:
        for (sx, sy, size) in _stars:          # GL_POINTS stars
            tw = 0.55 + 0.45 * math.sin(animation.STATE.elapsed * 2.0 + sx)
            du.point(sx, sy, (0.9, 0.93, 1.0), size=size, alpha=max(0.15, tw))

    _draw_sun_or_moon(pal)
    for (x, y, s, v) in _clouds:
        _draw_cloud(x, y, s, pal)


def _draw_sun_or_moon(pal):
    x, y = _sun_position()
    night = animation.STATE.night
    # Soft glow: translucent concentric circles.
    for r, a in ((0.85, 0.10), (0.62, 0.16), (0.45, 0.22)):
        du.circle(x, y, r, pal["sun"], alpha=a)
    du.circle(x, y, 0.34, pal["sun_core"])
    if night:
        # A few darker crater points on the moon.
        for dx, dy in ((-0.12, 0.08), (0.10, -0.06), (0.02, 0.16)):
            du.circle(x + dx, y + dy, 0.05, (0.75, 0.78, 0.80))
    else:
        # Short rotating sun rays (rotation is demonstrated here too).
        glPushMatrix()
        glTranslatef(x, y, 0.0)
        glRotatef(animation.STATE.elapsed * 8.0, 0.0, 0.0, 1.0)
        for i in range(8):
            glPushMatrix()
            glRotatef(i * 45.0, 0.0, 0.0, 1.0)
            du.line((0.40, 0.0), (0.56, 0.0), pal["sun"], width=2.5)
            glPopMatrix()
        glPopMatrix()


def _draw_cloud(x, y, s, pal):
    # Puffy cloud: shaded base, pale body, then round bumps on top.
    du.ellipse(x, y - 0.12 * s, 1.00 * s, 0.27 * s, pal["cloud_shadow"])
    du.ellipse(x, y, 1.00 * s, 0.30 * s, pal["cloud"])
    du.circle(x - 0.58 * s, y + 0.10 * s, 0.30 * s, pal["cloud"])
    du.circle(x - 0.18 * s, y + 0.22 * s, 0.40 * s, pal["cloud"])
    du.circle(x + 0.30 * s, y + 0.18 * s, 0.34 * s, pal["cloud"])
    du.circle(x + 0.68 * s, y + 0.08 * s, 0.26 * s, pal["cloud"])
