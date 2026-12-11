"""Palm trees, birds and foreground details.  Member 6.

Palm fronds are drawn with glRotatef around the crown (each frond is a
tapered, drooping chain of quads).  Birds are GL_LINES whose wings
flap with sin(animation time).  Foreground reeds/rocks sit on the
river bank in front of the water.
"""

import math

from OpenGL.GL import *

import animation
import config
import drawing_utils as du

PALMS = [  # (x, base_y, height, lean_degrees)
    (-7.15, -1.82, 2.85,  6.0),
    (-1.75, -1.86, 2.15, -5.0),
    ( 3.75, -1.84, 2.55,  4.0),
    ( 7.25, -1.80, 3.05, -7.0),
]

# --- module-owned animation state ---------------------------------------
_birds = [  # (x, y, speed, flap_phase, scale)
    (-5.0, 2.55, 0.42, 0.0, 1.00),
    (-6.2, 2.85, 0.36, 1.3, 0.80),
    (-4.1, 2.95, 0.48, 2.6, 0.70),
    ( 2.0, 2.70, 0.38, 0.8, 0.90),
    ( 3.4, 3.05, 0.33, 2.0, 0.65),
]


def reset():
    global _birds
    _birds[:] = [(-5.0, 2.55, 0.42, 0.0, 1.00), (-6.2, 2.85, 0.36, 1.3, 0.80),
                 (-4.1, 2.95, 0.48, 2.6, 0.70), (2.0, 2.70, 0.38, 0.8, 0.90),
                 (3.4, 3.05, 0.33, 2.0, 0.65)]


def update(dt):
    moved = []
    for (x, y, v, ph, s) in _birds:
        x += v * dt
        if x > config.CURRENT_HALF_W + 1.0:
            x = -config.CURRENT_HALF_W - 1.0
        moved.append((x, y, v, ph, s))
    _birds[:] = moved


def draw_palms():
    pal = config.get_palette(animation.STATE.night)
    for (x, y, h, lean) in PALMS:
        _draw_palm(x, y, h, lean, pal)


def draw_birds():
    night = animation.STATE.night
    col = (0.55, 0.58, 0.68) if night else (0.20, 0.22, 0.32)
    t = animation.STATE.elapsed
    for (x, y, v, ph, s) in _birds:
        flap = 0.20 * s * (0.6 + 0.4 * math.sin(t * 9.0 + ph))
        bob = 0.08 * math.sin(t * 2.0 + ph)
        # Two wing segments per side (GL_LINES) + body.
        du.line((x, y + bob), (x - 0.34 * s, y + bob + flap), col, width=2.2)
        du.line((x, y + bob), (x + 0.34 * s, y + bob + flap), col, width=2.2)
        du.line((x - 0.34 * s, y + bob + flap),
                (x - 0.48 * s, y + bob + flap * 0.75), col, width=2.2)
        du.line((x + 0.34 * s, y + bob + flap),
                (x + 0.48 * s, y + bob + flap * 0.75), col, width=2.2)
        du.point(x, y + bob, col, size=3.0)


def draw_foreground():
    """Reeds and grass tufts along the far river bank.

    main.py draws these *before* nile.py, so the Felucca always sails
    in front of the reeds — the grass never paints over the boat.
    """
    pal = config.get_palette(animation.STATE.night)
    green = pal["palm_leaf"]
    dark = pal["palm_leaf_dark"]
    t = animation.STATE.elapsed
    for gx in (-7.6, -5.2, -2.4, 1.4, 4.6, 7.5):
        sway = 0.05 * math.sin(t * 1.8 + gx)
        for dx, hh in ((-0.14, 0.42), (-0.05, 0.58), (0.05, 0.50), (0.14, 0.38)):
            du.line((gx + dx, -1.95), (gx + dx + sway, -1.95 + hh),
                    green if hh > 0.45 else dark, width=2.0)
        du.point(gx, -1.38, dark, size=3.0)


def _draw_palm(x, y, height, lean, pal):
    trunk_col = pal["trunk"]
    leaf = pal["palm_leaf"]
    leaf_dark = pal["palm_leaf_dark"]
    t = animation.STATE.elapsed

    glPushMatrix()
    glTranslatef(x, y, 0.0)
    glRotatef(lean, 0.0, 0.0, 1.0)                  # gentle lean
    # Segmented trunk: stacked quads with a ring line at each joint.
    seg_h = height / 7.0
    for i in range(7):
        off = 0.05 * i
        wdt = 0.20 - 0.012 * i
        du.rect(off, seg_h * (i + 0.5), wdt, seg_h + 0.03, trunk_col)
        du.line((off - wdt / 2, seg_h * i), (off + wdt / 2, seg_h * i),
                pal["sand_shadow"], width=1.5)
    crown_x, crown_y = 0.32, height

    # Dates cluster under the crown.
    du.circle(crown_x + 0.12, crown_y - 0.28, 0.10, (0.85, 0.55, 0.15))
    du.circle(crown_x - 0.10, crown_y - 0.30, 0.09, (0.80, 0.50, 0.12))

    # Fronds: rotate around the crown.  Angles stay in the upper fan
    # (no straight-down fronds, which read as a starburst); each frond
    # still droops at its tip through the segment bending below.
    sway = 1.5 * math.sin(t * 1.2 + x)
    frond_angles = (205.0, 165.0, 128.0, 95.0, 62.0, 28.0, -8.0, -38.0)
    for i, base_angle in enumerate(frond_angles):
        glPushMatrix()
        glTranslatef(crown_x, crown_y, 0.0)
        glRotatef(base_angle + sway, 0.0, 0.0, 1.0)
        length = 1.28
        col = leaf if i % 2 == 0 else leaf_dark
        # Tapered drooping frond: 3 quads shrinking and bending down.
        px, py, ang = 0.0, 0.0, 0.0
        for j in range(3):
            seg = length / 3.0
            nx = px + seg * math.cos(math.radians(ang))
            ny = py + seg * math.sin(math.radians(ang))
            wdt = 0.085 * (1.0 - 0.30 * j)
            # perpendicular width offsets
            perp = math.radians(ang + 90.0)
            ox, oy = wdt * math.cos(perp), wdt * math.sin(perp)
            du.quad([(px - ox, py - oy), (px + ox, py + oy),
                     (nx + ox * 0.7, ny + oy * 0.7), (nx - ox * 0.7, ny - oy * 0.7)], col)
            px, py = nx, ny
            ang -= 22.0                               # droop
        glPopMatrix()
    glPopMatrix()
