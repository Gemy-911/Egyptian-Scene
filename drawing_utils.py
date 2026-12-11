"""Reusable immediate-mode drawing helpers.

Every scene module draws through these helpers so the OpenGL primitives
required by the course (GL_POINTS, GL_LINES, GL_TRIANGLES, GL_QUADS and
GL_POLYGON) are used consistently everywhere.

All helpers take colours as (r, g, b) tuples with values in 0..1, plus an
optional alpha.  Points are (x, y) tuples in world coordinates.
"""

import math

from OpenGL.GL import *
from OpenGL.GLUT import glutBitmapCharacter, GLUT_BITMAP_9_BY_15, GLUT_BITMAP_8_BY_13


def lerp_color(c1, c2, t):
    """Linear interpolation between two colours."""
    return (c1[0] + (c2[0] - c1[0]) * t,
            c1[1] + (c2[1] - c1[1]) * t,
            c1[2] + (c2[2] - c1[2]) * t)


def set_color(color, alpha=1.0):
    if alpha < 1.0:
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    else:
        glDisable(GL_BLEND)
    glColor4f(color[0], color[1], color[2], alpha)


def quad(points, color, alpha=1.0):
    """Draw a GL_QUADS shape from exactly 4 points."""
    set_color(color, alpha)
    glBegin(GL_QUADS)
    for px, py in points:
        glVertex2f(px, py)
    glEnd()


def rect(cx, cy, w, h, color, alpha=1.0):
    """Axis-aligned rectangle centred on (cx, cy) using GL_QUADS."""
    hw, hh = w / 2.0, h / 2.0
    quad([(cx - hw, cy - hh), (cx + hw, cy - hh),
          (cx + hw, cy + hh), (cx - hw, cy + hh)], color, alpha)


def rect_corner(x, y, w, h, color, alpha=1.0):
    """Axis-aligned rectangle whose bottom-left corner is (x, y)."""
    quad([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], color, alpha)


def triangle(p1, p2, p3, color, alpha=1.0):
    """Draw a single GL_TRIANGLES triangle."""
    set_color(color, alpha)
    glBegin(GL_TRIANGLES)
    glVertex2f(*p1)
    glVertex2f(*p2)
    glVertex2f(*p3)
    glEnd()


def fan_triangles(points, color, centre=None):
    """Triangulate a (possibly concave) outline as a triangle fan.

    Used for hulls/bodies whose outline is not safe for GL_POLYGON.
    `centre` defaults to the centroid of the outline.
    """
    if centre is None:
        cx = sum(p[0] for p in points) / len(points)
        cy = sum(p[1] for p in points) / len(points)
        centre = (cx, cy)
    set_color(color)
    glBegin(GL_TRIANGLES)
    for i in range(len(points)):
        glVertex2f(*centre)
        glVertex2f(*points[i])
        glVertex2f(*points[(i + 1) % len(points)])
    glEnd()


def polygon(points, color, alpha=1.0):
    """Draw a convex shape with GL_POLYGON."""
    set_color(color, alpha)
    glBegin(GL_POLYGON)
    for px, py in points:
        glVertex2f(px, py)
    glEnd()


def ellipse(cx, cy, rx, ry, color, segments=28, alpha=1.0):
    """Filled ellipse approximated with a GL_POLYGON."""
    set_color(color, alpha)
    glBegin(GL_POLYGON)
    for i in range(segments):
        a = 2.0 * math.pi * i / segments
        glVertex2f(cx + rx * math.cos(a), cy + ry * math.sin(a))
    glEnd()


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, 32, alpha)


def half_disc(cx, cy, rx, ry, color):
    """Upper half of an ellipse (domes) as a GL_POLYGON."""
    pts = []
    steps = 16
    for i in range(steps + 1):
        a = math.pi * i / steps
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    polygon(pts, color)


def line(p1, p2, color, width=1.0, alpha=1.0):
    """Draw one GL_LINES segment."""
    set_color(color, alpha)
    glLineWidth(width)
    glBegin(GL_LINES)
    glVertex2f(*p1)
    glVertex2f(*p2)
    glEnd()
    glLineWidth(1.0)


def polyline(points, color, width=1.0, alpha=1.0):
    """Draw connected GL_LINES segments through `points`."""
    if len(points) < 2:
        return
    set_color(color, alpha)
    glLineWidth(width)
    glBegin(GL_LINES)
    for i in range(len(points) - 1):
        glVertex2f(*points[i])
        glVertex2f(*points[i + 1])
    glEnd()
    glLineWidth(1.0)


def point(x, y, color, size=3.0, alpha=1.0):
    """Draw a single GL_POINTS point (used for stars and sparkles)."""
    set_color(color, alpha)
    glPointSize(size)
    glBegin(GL_POINTS)
    glVertex2f(x, y)
    glEnd()
    glPointSize(1.0)


def vertical_gradient(x, y_bottom, w, h, top_color, bottom_color, bands=28):
    """Fill a rectangle with a smooth top-to-bottom colour gradient.

    Implemented as a stack of thin GL_QUADS whose colour is interpolated,
    which is how the sky gradient is built.
    """
    band_h = h / bands
    for i in range(bands):
        t = i / float(bands - 1)          # 0 at bottom, 1 at top
        col = lerp_color(bottom_color, top_color, t)
        y0 = y_bottom + i * band_h
        rect_corner(x, y0, w, band_h + 0.02, col)


def draw_text(x, y, text, color, large=False):
    """Draw a string with the GLUT bitmap font at world position (x, y)."""
    font = GLUT_BITMAP_9_BY_15 if large else GLUT_BITMAP_8_BY_13
    set_color(color)
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
