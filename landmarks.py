"""Pyramids of Giza and the Great Sphinx.  Member 2.

Each pyramid is built from two shaded triangular faces (lit / shadow)
with GL_LINES stone courses drawn over them.  The Sphinx combines
polygons, ellipses and lines into body, paws, chest and a front-facing
head wearing the striped nemes headdress.
"""

import math

from OpenGL.GL import *

import animation
import config
import drawing_utils as du

BASE_Y = 0.95      # pyramids and Sphinx stand on the horizon plateau


def draw():
    pal = config.get_palette(animation.STATE.night)
    _draw_pyramid(apex_x=-5.35, apex_y=3.28, left_x=-7.30, front_x=-4.85,
                  right_x=-3.45, pal=pal)
    _draw_pyramid(apex_x=-2.45, apex_y=2.72, left_x=-4.05, front_x=-2.30,
                  right_x=-0.90, pal=pal)
    _draw_pyramid(apex_x=-0.85, apex_y=1.94, left_x=-1.55, front_x=-0.75,
                  right_x=0.20, pal=pal)
    _draw_sphinx(cx=2.45, base_y=BASE_Y, scale=0.92, pal=pal)


def _stone_courses(apex, left, front, right, pal):
    """Horizontal stone-block lines interpolated across both faces."""
    rows = 7
    for i in range(1, rows):
        t = i / float(rows)                       # 0 at apex, 1 at base
        y = apex[1] + (BASE_Y - apex[1]) * t
        lx = apex[0] + (left[0] - apex[0]) * t
        fx = apex[0] + (front[0] - apex[0]) * t
        rx = apex[0] + (right[0] - apex[0]) * t
        du.line((lx, y), (fx, y), pal["stone_line"], width=1.0)
        du.line((fx, y), (rx, y), pal["stone_line"], width=1.0)
        # short vertical joints, staggered per row
        if i % 2 == 0:
            du.line(((lx + fx) / 2, y - 0.06), ((lx + fx) / 2, y + 0.06),
                    pal["stone_line"])
            du.line(((fx + rx) / 2, y - 0.06), ((fx + rx) / 2, y + 0.06),
                    pal["stone_line"])


def _draw_pyramid(apex_x, apex_y, left_x, front_x, right_x, pal):
    apex = (apex_x, apex_y)
    left = (left_x, BASE_Y)
    front = (front_x, BASE_Y)
    right = (right_x, BASE_Y)
    # Lit left face, shadowed right face (GL_TRIANGLES).
    du.triangle(apex, left, front, pal["pyramid_light"])
    du.triangle(apex, front, right, pal["pyramid_dark"])
    # Silhouette outline so the pyramid never blends into the sand.
    du.polyline([left, apex, right], pal["stone_line"], width=2.0)
    du.line(left, right, pal["stone_line"], width=2.0)
    _stone_courses(apex, left, front, right, pal)
    # Front arris edge + bright capstone.
    du.line(apex, front, pal["stone_line"], width=2.0)
    cap_h = 0.16 * (apex_y - BASE_Y) / 2.85
    du.triangle(apex, (apex_x - 0.14, apex_y - cap_h), (apex_x + 0.14, apex_y - cap_h),
                (1.0, 0.90, 0.55) if not animation.STATE.night else (0.6, 0.55, 0.5))


def _draw_sphinx(cx, base_y, scale, pal):
    stone = pal["pyramid_light"]
    dark = pal["pyramid_dark"]
    line_col = pal["stone_line"]
    night = animation.STATE.night

    glPushMatrix()
    glTranslatef(cx, base_y, 0.0)
    glScalef(scale, scale, 1.0)                   # demo: scaling transform

    # Plinth
    du.rect_corner(-2.0, -0.18, 4.0, 0.36, dark)
    du.line((-2.0, 0.18), (2.0, 0.18), line_col, width=2.0)

    # Body (side profile, head to the left) - darker than the chest/head
    # so the silhouette separates from the pale sand behind it.
    body_pts = [(-1.20, 0.18), (-1.05, 1.02), (0.75, 1.10),
                (1.55, 0.72), (1.72, 0.18)]
    du.polygon(body_pts, dark)
    du.polyline(body_pts + [body_pts[0]], line_col, width=2.0)
    # Hindquarter haunch (lighter inset ellipse with its own outline arc)
    du.ellipse(1.12, 0.58, 0.50, 0.44, stone)
    du.polyline([(0.72, 0.95), (1.05, 0.62), (1.05, 0.30)], line_col, width=1.5)

    # Front paws stretched forward along the plinth
    du.polygon([(-1.85, 0.18), (-1.05, 0.18), (-1.05, 0.52), (-1.78, 0.52)], stone)
    for tx in (-1.72, -1.52, -1.32):              # toe grooves
        du.line((tx, 0.20), (tx, 0.50), line_col)

    # Chest rising to the head
    chest = [(-1.28, 0.45), (-1.22, 1.30), (-0.55, 1.36), (-0.62, 0.45)]
    du.polygon(chest, stone)
    du.polyline(chest + [chest[0]], line_col, width=2.0)

    # Nemes headdress behind the face: trapezoid with blue/gold stripes.
    nemes = [( -1.62, 2.42), (-0.28, 2.42), (-0.38, 1.30), (-1.52, 1.30)]
    du.polygon(nemes, (0.16, 0.30, 0.62) if not night else (0.12, 0.16, 0.34))
    stripe_gold = (0.95, 0.75, 0.30) if not night else (0.45, 0.38, 0.22)
    for i in range(1, 7):                          # horizontal stripes, clipped by hand
        t = i / 7.0
        y = 2.42 - t * 1.12
        half = 0.67 - 0.10 * t
        du.line((-0.95 - half, y), (-0.95 + half, y), stripe_gold, width=2.5)

    # Ears peeking out at the sides of the headdress
    du.triangle((-1.52, 2.05), (-1.34, 2.08), (-1.44, 1.82), stone)
    du.triangle((-0.38, 2.05), (-0.56, 2.08), (-0.46, 1.82), stone)
    # Face (front-facing oval on the profile body - stylised cartoon Sphinx)
    du.ellipse(-0.95, 1.95, 0.40, 0.52, pal["pyramid_light"])
    face_edge = [(-0.95 + 0.40 * math.cos(math.radians(a)),
                  1.95 + 0.52 * math.sin(math.radians(a))) for a in range(0, 360, 20)]
    du.polyline(face_edge + [face_edge[0]], line_col, width=1.8)
    # Uraeus on the brow
    du.triangle((-1.03, 2.42), (-0.87, 2.42), (-0.95, 2.58), stripe_gold)
    # Eyes, brows, nose, mouth
    for ex in (-1.13, -0.77):
        du.line((ex - 0.08, 2.06), (ex + 0.08, 2.06), (0.15, 0.12, 0.10), width=1.8)
        du.point(ex, 2.02, (0.15, 0.12, 0.10), size=3.0)
        du.line((ex - 0.10, 2.16), (ex + 0.10, 2.18), (0.15, 0.12, 0.10), width=1.2)
    du.line((-0.95, 2.00), (-0.99, 1.82), line_col, width=1.8)      # nose
    du.line((-1.07, 1.68), (-0.83, 1.68), line_col, width=1.8)      # mouth
    # False beard
    du.rect(-0.95, 1.38, 0.16, 0.26, (0.16, 0.30, 0.62) if not night else (0.12, 0.16, 0.34))

    # Weathering cracks on the body
    du.line((-0.2, 0.85), (0.05, 0.55), line_col)
    du.line((0.5, 0.95), (0.62, 0.70), line_col)
    glPopMatrix()
