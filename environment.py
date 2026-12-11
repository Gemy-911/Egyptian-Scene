"""Desert environment: dunes, sand plain, rocks, shrubs, village.  Member 1.

Static scenery (no update/reset needed): drawn after the sky and before
the landmarks so the pyramids and Sphinx sit *on* this ground.
"""

import math

import animation
import config
import drawing_utils as du

# y of the horizon plateau the pyramids/Sphinx stand on.
GROUND_TOP = 0.98
BANK_TOP = -1.88          # sand strip meets the Nile here

ROCKS = [  # (x, y, size, seed-ish variation)
    (-7.3, 0.55, 0.34), (-5.9, -0.55, 0.26), (4.55, 0.30, 0.30),
    (6.9, -0.75, 0.38), (-1.8, 0.45, 0.20), (0.9, -1.35, 0.24),
    (-6.6, -1.45, 0.30),
]

SHRUBS = [(-6.9, -0.4), (-3.4, -1.5), (1.8, 0.35), (4.9, -1.45),
          (7.4, 0.15), (-0.6, -0.85), (3.1, -0.6)]


def draw():
    pal = config.get_palette(animation.STATE.night)
    hw = config.CURRENT_HALF_W + 0.6

    # Distant dune ridge behind the pyramids.
    ridge = [(-hw, 0.92)]
    for x in range(-8, 10):
        ridge.append((float(x), 1.12 + 0.14 * math.sin(x * 1.3)))
    ridge.append((hw, 0.92))
    du.polygon(ridge, pal["dune_far"])

    # Main sand plain: three bands give a cheap lit/shaded falloff.
    du.polygon([(-hw, GROUND_TOP), (hw, GROUND_TOP),
                (hw, -0.55), (-hw, -0.55)], pal["sand_light"])
    du.polygon([(-hw, -0.55), (hw, -0.55),
                (hw, -1.28), (-hw, -1.28)], pal["sand"])
    du.polygon([(-hw, -1.28), (hw, -1.28),
                (hw, BANK_TOP), (-hw, BANK_TOP)], pal["sand_shadow"])

    # Gentle dune shading curves on the plain (shallow arcs, +/-0.15).
    for (x0, y0) in ((-7.5, 0.15), (-2.5, -0.75), (2.5, 0.05), (6.0, -0.95)):
        pts = [(x0 + 0.22 * i, y0 - 0.15 * math.sin(math.pi * i / 8.0))
               for i in range(9)]
        du.polyline(pts, pal["sand_shadow"], width=2.0)

    _draw_village(pal)
    for (x, y, s) in ROCKS:
        _draw_rock(x, y, s, pal)
    for (x, y) in SHRUBS:
        _draw_shrub(x, y, pal)


def _draw_rock(x, y, s, pal):
    pts = [(x - s, y), (x - 0.55 * s, y + 0.75 * s), (x + 0.25 * s, y + s),
           (x + s, y + 0.35 * s), (x + 0.8 * s, y)]
    du.polygon(pts, (0.55, 0.44, 0.36) if not animation.STATE.night else (0.30, 0.26, 0.28))
    du.line((x - 0.55 * s, y + 0.75 * s), (x + 0.25 * s, y + s),
            pal["sand_light"], width=2.0)


def _draw_shrub(x, y, pal):
    green = pal["palm_leaf_dark"]
    for dx, dy in ((-0.16, 0.16), (0.0, 0.24), (0.16, 0.16), (-0.08, 0.10), (0.09, 0.11)):
        du.line((x, y), (x + dx, y + dy), green, width=1.8)
    for dx, dy in ((-0.17, 0.18), (0.01, 0.26), (0.17, 0.18)):
        du.point(x + dx, y + dy, pal["palm_leaf"], size=2.5)


def _draw_village(pal):
    """Small Egyptian village on the right side of the plain."""
    wall = (0.97, 0.90, 0.74) if not animation.STATE.night else (0.42, 0.38, 0.40)
    wall2 = (0.93, 0.80, 0.60) if not animation.STATE.night else (0.35, 0.31, 0.35)
    roof = (0.74, 0.34, 0.18) if not animation.STATE.night else (0.30, 0.18, 0.20)
    door = (0.40, 0.24, 0.12)
    base_y = 0.52

    # House 1 (flat roof, palm-beam ends) - brown outlines keep the
    # pale walls from blending into the pale sand band behind them.
    out = roof
    du.rect_corner(5.15, base_y, 1.05, 0.72, wall)
    du.polyline([(5.15, base_y), (6.20, base_y), (6.20, base_y + 0.72),
                 (5.15, base_y + 0.72), (5.15, base_y)], out, width=1.8)
    du.rect_corner(5.08, base_y + 0.72, 1.19, 0.10, roof)
    du.rect_corner(5.55, base_y, 0.26, 0.46, door)

    # House 2 (domed, terracotta dome)
    du.rect_corner(6.35, base_y, 0.95, 0.58, wall2)
    du.polyline([(6.35, base_y), (7.30, base_y), (7.30, base_y + 0.58),
                 (6.35, base_y + 0.58), (6.35, base_y)], out, width=1.8)
    du.half_disc(6.82, base_y + 0.58, 0.48, 0.42, roof)
    du.half_disc(6.82, base_y + 0.58, 0.36, 0.30, wall)
    du.rect_corner(6.68, base_y, 0.26, 0.40, door)

    # Small tower / minaret behind the houses
    du.rect_corner(7.45, base_y, 0.34, 1.35, wall2)
    du.polyline([(7.45, base_y), (7.79, base_y), (7.79, base_y + 1.35),
                 (7.45, base_y + 1.35), (7.45, base_y)], out, width=1.8)
    du.half_disc(7.62, base_y + 1.35, 0.26, 0.34, roof)

    # Window openings: (x, y, w, h).  Day glass and the night glow use
    # the exact same rectangles, so the light always fits the window.
    windows = (
        (5.30, base_y + 0.48, 0.16, 0.16),   # house 1
        (7.02, base_y + 0.32, 0.16, 0.18),   # house 2 (right of the door)
        (7.56, base_y + 0.95, 0.12, 0.24),   # minaret
    )
    glass_day = (0.25, 0.35, 0.55)
    glass_night = (1.0, 0.82, 0.36)          # warm lamplight
    for (wx, wy, ww, wh) in windows:
        # Frame drawn around (never over) the opening.
        du.rect_corner(wx - 0.02, wy - 0.02, ww + 0.04, wh + 0.04, out)
        # The glass fills the opening exactly; at night the same rectangle
        # is filled with warm lamplight, so the glow matches the window.
        du.rect_corner(wx, wy, ww, wh,
                       glass_night if animation.STATE.night else glass_day)

    # Low wall in front of the village.
    du.rect_corner(5.05, base_y - 0.16, 2.75, 0.16, wall2)
