"""Camel caravan - the hierarchical-modeling centrepiece.  Member 5.

Each camel is a parent object translated (and scaled) as a whole; its
neck, head, tail and four two-segment legs are child components drawn
between glPushMatrix/glPopMatrix pairs and rotated relative to the
body, so the legs genuinely swing *about the hip/shoulder*.

The caravan walks to the right at CAMEL_BASE_SPEED multiplied by the
W/S speed setting, wrapping around when the leader leaves the scene.
"""

import math

from OpenGL.GL import *

import animation
import config
import drawing_utils as du

# (distance behind leader, ground y, scale, leg-phase offset)
CAMELS = [
    (0.0, -1.02, 1.00, 0.0),
    (2.35, -0.90, 0.84, 1.7),
    (4.55, -0.80, 0.70, 3.4),
]

# --- module-owned animation state ---------------------------------------
_leader_x = -1.5
_leg_phase = 0.0


def reset():
    global _leader_x, _leg_phase
    _leader_x, _leg_phase = -1.5, 0.0


def current_speed():
    return config.CAMEL_BASE_SPEED * animation.STATE.camel_speed_mult


def update(dt):
    global _leader_x, _leg_phase
    speed = current_speed()
    _leader_x += speed * dt
    _leg_phase += speed * dt * 5.2      # stride frequency follows speed
    if _leader_x - 5.6 > config.CURRENT_HALF_W:
        _leader_x = -config.CURRENT_HALF_W - 1.0


def draw():
    night = animation.STATE.night
    pal = config.get_palette(night)
    for (behind, gy, scale, phase0) in CAMELS:
        _draw_camel(_leader_x - behind, gy, scale, _leg_phase + phase0, pal, night)
    _draw_guide(_leader_x + 1.75, -1.02, pal, night, _leg_phase)


def _draw_leg(hip_x, hip_y, swing, bend, body_col, dark_col):
    """One two-segment leg: upper part rotates at the hip, the lower
    part rotates again at the knee (nested hierarchical transforms)."""
    w = 0.15
    glPushMatrix()
    glTranslatef(hip_x, hip_y, 0.0)
    glRotatef(swing, 0.0, 0.0, 1.0)
    du.rect(0.0, -0.24, w, 0.48, body_col)                 # upper leg
    glPushMatrix()
    glTranslatef(0.0, -0.48, 0.0)
    glRotatef(bend, 0.0, 0.0, 1.0)
    du.rect(0.0, -0.22, w * 0.8, 0.44, dark_col)           # lower leg
    du.rect(0.05, -0.46, 0.20, 0.08, dark_col)             # hoof
    glPopMatrix()
    glPopMatrix()


def _draw_camel(x, ground_y, scale, phase, pal, night):
    body = pal["camel"]
    dark = pal["camel_dark"]
    light = pal["camel_light"]
    t = animation.STATE.elapsed
    bob = 0.035 * math.sin(phase * 2.0)          # gentle body bob

    glPushMatrix()
    glTranslatef(x, ground_y + bob, 0.0)         # parent (whole camel)
    glScalef(scale, scale, 1.0)                  # distance scaling

    # Far-side legs first (darker), swinging opposite to the near legs.
    for hip_x, off in ((0.52, 0.0), (-0.52, math.pi)):
        swing = 30.0 * math.sin(phase + off)
        bend = -18.0 * max(0.0, -math.sin(phase + off)) - 4.0
        _draw_leg(hip_x, 0.82, swing, bend, dark, dark)

    # Tail: child of the body, swaying from its root at the rear.
    glPushMatrix()
    glTranslatef(-0.92, 1.22, 0.0)
    glRotatef(14.0 * math.sin(t * 2.2 + x), 0.0, 0.0, 1.0)
    du.rect(0.0, -0.26, 0.09, 0.52, dark)
    du.circle(0.0, -0.58, 0.09, dark)
    glPopMatrix()

    # Body + belly shading.
    du.ellipse(0.0, 1.05, 0.98, 0.50, body)
    du.ellipse(-0.05, 0.82, 0.82, 0.30, dark)
    du.ellipse(0.05, 1.10, 0.88, 0.42, body)

    # Hump and its saddle blanket.
    du.ellipse(-0.08, 1.47, 0.48, 0.32, body)
    blanket = [(-0.52, 1.28), (0.36, 1.28), (0.28, 0.98), (-0.44, 0.98)]
    du.polygon(blanket, (0.72, 0.20, 0.16) if not night else (0.45, 0.18, 0.20))
    du.polyline(blanket + [blanket[0]], (0.95, 0.80, 0.30), width=2.0)
    for bx, by in ((-0.40, 1.18), (-0.18, 1.18), (0.04, 1.18), (0.20, 1.18)):
        du.point(bx, by, (0.95, 0.85, 0.40), size=3.0)     # GL_POINTS studs

    # Neck: child component rotated up-forward from the shoulder.
    glPushMatrix()
    glTranslatef(0.80, 1.18, 0.0)
    glRotatef(-38.0 + 3.0 * math.sin(phase), 0.0, 0.0, 1.0)
    du.rect(0.0, 0.42, 0.34, 0.92, body)
    du.rect(-0.10, 0.42, 0.12, 0.92, dark)                 # shaded throat edge
    glPopMatrix()

    # Head: child of the neck end, with snout, ear, eye and jaw line.
    glPushMatrix()
    glTranslatef(1.22, 1.88, 0.0)
    glRotatef(-8.0 + 4.0 * math.sin(phase * 0.5 + 1.0), 0.0, 0.0, 1.0)
    du.ellipse(0.0, 0.0, 0.36, 0.23, body)
    du.ellipse(0.30, -0.07, 0.22, 0.15, light)            # snout
    du.triangle((-0.16, 0.14), (-0.04, 0.14), (-0.10, 0.30), dark)   # ear
    du.point(0.08, 0.06, (0.12, 0.09, 0.07), size=4.0)     # eye (GL_POINTS)
    du.line((0.18, -0.12), (0.42, -0.13), dark, width=1.5)           # jaw/mouth
    du.line((-0.05, -0.18), (0.05, -0.28), dark, width=1.5)          # chin strap
    glPopMatrix()

    # Near-side legs (front pair lighter), opposite phase to far legs.
    for hip_x, off in ((0.58, math.pi), (-0.58, 0.0)):
        swing = 30.0 * math.sin(phase + off)
        bend = -18.0 * max(0.0, -math.sin(phase + off)) - 4.0
        _draw_leg(hip_x, 0.82, swing, bend, body, dark)

    # Bridle rope from the head back to the saddle blanket.
    du.polyline([(1.35, 1.72), (0.80, 1.45), (0.30, 1.35)],
                (0.72, 0.20, 0.16) if not night else (0.5, 0.3, 0.3), width=1.8)
    glPopMatrix()


def _draw_guide(x, ground_y, pal, night, phase):
    """Human guide walking ahead of the lead camel, holding a rope."""
    robe = (0.16, 0.42, 0.62) if not night else (0.25, 0.32, 0.48)
    skin = (0.85, 0.62, 0.42) if not night else (0.55, 0.45, 0.38)
    turban = (0.95, 0.92, 0.85) if not night else (0.60, 0.58, 0.55)
    glPushMatrix()
    glTranslatef(x, ground_y, 0.0)
    # Rope back toward the lead camel's bridle (short, hand-height).
    du.line((-0.18, 1.02), (-1.15, 1.42), (0.55, 0.35, 0.20), width=1.8)
    # Walking legs below the robe hem.
    for off in (0.0, math.pi):
        swing = 0.30 * math.sin(phase + off)
        du.line((0.0, 0.50), (0.34 * math.sin(swing) * 2.2, 0.04),
                (0.70, 0.55, 0.40) if not night else (0.40, 0.36, 0.34), width=3.5)
    # Robe, head with turban, and the arm holding the rope.
    du.polygon([(-0.20, 0.48), (0.20, 0.48), (0.15, 1.08), (-0.15, 1.08)], robe)
    du.line((-0.10, 1.00), (-0.28, 1.06), skin, width=3.0)
    du.circle(0.0, 1.24, 0.15, skin)
    du.ellipse(0.0, 1.37, 0.19, 0.10, turban)
    glPopMatrix()
