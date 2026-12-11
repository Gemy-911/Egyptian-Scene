"""The Nile river and the traditional Felucca sailing boat.  Member 4.

The river is layered GL_QUADS bands with animated GL_LINES waves and
GL_POINTS sparkles.  The boat's hull is a triangle fan, the mast/yard
are lines, and the lateen sail is two shaded triangles.

Boat motion is game-style: the felucca cruises continuously to the
right at a steady speed, gently rocks/bobs, and can be steered with
LEFT/RIGHT.  Steering is its own independent speed: it builds up
gradually while a key is held (the longer the hold, the more
"pressure") and coasts back down to zero when released.  The boat
integrates that speed every frame, so the position is never set
directly.  When it sails off one side of the window it wraps around
and enters from the other side fully off-screen, so no turnaround is
ever seen.  No wake, reflection or shadow marks are drawn behind the
boat.
"""

import math

from OpenGL.GL import *

import animation
import config
import drawing_utils as du

BOAT_Y = -3.02
STEER_ACCEL = 4.0          # how fast steering speed builds while held (u/s^2)
STEER_MAX = 1.9            # cap on the steering speed (u/s)
STEER_RELEASE = 3.0        # how fast it coasts down when released (u/s^2)
WRAP_MARGIN = 1.6          # distance past the window edge before wrapping

# --- module-owned animation state ---------------------------------------
_boat_x = -4.0             # actual position of the boat
_steer_vel = 0.0           # independent steering speed added to the cruise
_phase = 0.0

_sparkles = [(-7.6 + 0.53 * i, -2.35 - 0.31 * (i % 6)) for i in range(30)]


def reset():
    global _boat_x, _steer_vel, _phase
    _boat_x = -4.0
    _steer_vel = 0.0
    _phase = 0.0


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def _wrap_limit():
    """Half the visible width plus a margin, so the boat is completely
    off-screen before it reappears on the opposite side."""
    return config.CURRENT_HALF_W + WRAP_MARGIN


def update(dt):
    global _boat_x, _steer_vel, _phase
    _phase += dt

    # --- steady cruise with a very gentle wind swell ----------------
    wind = 1.0 + 0.06 * math.sin(_phase * 0.5) \
               + 0.03 * math.sin(_phase * 1.3 + 1.0)
    cruise = config.BOAT_BASE_SPEED * wind

    # --- guidance is an independent speed, not a coordinate offset ---
    # While LEFT/RIGHT is held the steering speed accelerates gradually
    # toward the cap; on release it coasts back down to zero.  The boat
    # simply integrates (cruise + steer) every frame.
    steer = animation.STATE.steer_input
    if steer != 0:
        target = steer * STEER_MAX
        accel = STEER_ACCEL * dt
        if _steer_vel < target:
            _steer_vel = min(_steer_vel + accel, target)
        else:
            _steer_vel = max(_steer_vel - accel, target)
    else:
        coast = STEER_RELEASE * dt
        if abs(_steer_vel) <= coast:
            _steer_vel = 0.0
        else:
            _steer_vel -= math.copysign(coast, _steer_vel)

    _boat_x += (cruise + _steer_vel) * dt

    # --- wrap around the screen edges (invisible off-screen teleport)
    limit = _wrap_limit()
    while _boat_x > limit:
        _boat_x -= 2.0 * limit
    while _boat_x < -limit:
        _boat_x += 2.0 * limit


def draw():
    pal = config.get_palette(animation.STATE.night)
    hw = config.CURRENT_HALF_W + 0.6
    t = animation.STATE.elapsed

    # Layered water bands (GL_QUADS via rect_corner).
    du.rect_corner(-hw, -3.30, 2 * hw, 1.42, pal["water_far"])    # -3.30..-1.88
    du.rect_corner(-hw, -3.95, 2 * hw, 0.70, pal["water_mid"])
    du.rect_corner(-hw, -4.60, 2 * hw, 0.70, pal["water_near"])

    # Animated wave lines: short sine segments scrolling with time.
    for row, (wy, amp, speed, alpha) in enumerate((
            (-2.25, 0.05, 1.6, 0.95), (-2.85, 0.06, 2.2, 0.85),
            (-3.55, 0.07, 2.8, 0.75), (-4.15, 0.06, 3.4, 0.65))):
        pts = []
        x = -hw
        while x < hw:
            pts.append((x, wy + amp * math.sin(x * 2.1 + t * speed + row)))
            x += 0.35
        du.polyline(pts, pal["wave"], width=2.0, alpha=alpha)

    # Sun/moon sparkle on the water (GL_POINTS, twinkling).
    for i, (sx, sy) in enumerate(_sparkles):
        if math.sin(t * 3.0 + i * 1.7) > 0.25:
            du.point(sx, sy + 0.03 * math.sin(t * 2.0 + i), pal["sparkle"], size=3.0)

    _draw_boat(pal, t)

    # Foreground wavelets well below the hull (never touching the boat).
    pts = [(-hw + 0.35 * i,
            -3.62 + 0.05 * math.sin(-hw + 0.35 * i + t * 2.4))
           for i in range(int(2 * hw / 0.35) + 1)]
    du.polyline(pts, pal["wave"], width=2.0, alpha=0.8)


def _draw_boat(pal, t):
    night = animation.STATE.night
    boat_x = _boat_x

    # Subtle, slow rock: two sine layers so it feels alive but stable.
    bob = 0.022 * math.sin(t * 1.9) + 0.010 * math.sin(t * 3.3 + 1.2)
    roll = 0.90 * math.sin(t * 1.3) + 0.35 * math.sin(t * 2.4 + 0.7)
    roll += _clamp(-_steer_vel * 1.5, -4.0, 4.0)      # bank into the steering

    sail_col = (0.97, 0.93, 0.82) if not night else (0.55, 0.56, 0.62)
    sail_shade = (0.88, 0.82, 0.66) if not night else (0.42, 0.43, 0.52)
    wood = (0.45, 0.28, 0.14) if not night else (0.30, 0.22, 0.18)
    wood_dark = (0.32, 0.19, 0.09) if not night else (0.22, 0.16, 0.13)

    glPushMatrix()
    glTranslatef(boat_x, BOAT_Y + bob, 0.0)       # translation
    glRotatef(roll, 0.0, 0.0, 1.0)                # gentle rock / lean

    # Hull: triangle fan over a boat outline (avoids concave GL_POLYGON).
    hull = [(-1.35, 0.28), (-1.10, -0.22), (-0.45, -0.38),
            (0.70, -0.38), (1.22, -0.12), (1.38, 0.28)]
    du.fan_triangles(hull, wood, centre=(0.0, 0.05))
    du.rect_corner(-1.35, 0.20, 2.73, 0.10, wood_dark)        # gunwale stripe
    du.line((-1.30, 0.02), (1.30, 0.02), sail_col, width=2.0) # painted stripe

    # Mast and long lateen yard.
    du.line((-0.10, 0.25), (-0.10, 1.95), wood_dark, width=3.5)
    du.line((-1.28, 0.62), (1.02, 2.18), wood_dark, width=3.0)

    # Sail: one clean lateen triangle split into lit/shadow halves by a
    # line from the peak to the midpoint of the foot.  The foot belly
    # breathes softly with the wind.
    tack = (1.18, 0.42)
    peak = (0.92, 2.08)
    clew = (-1.18, 0.78)
    belly = 0.04 * math.sin(t * 2.2)
    foot_mid = ((tack[0] + clew[0]) / 2.0, (tack[1] + clew[1]) / 2.0 + belly)
    du.triangle(tack, peak, foot_mid, sail_col)
    du.triangle(foot_mid, peak, clew, sail_shade)
    for f in (0.35, 0.70):
        on_foot = (tack[0] + (clew[0] - tack[0]) * f,
                   tack[1] + (clew[1] - tack[1]) * f + belly * (1.0 - abs(f - 0.5)))
        du.line(on_foot, peak, sail_shade, width=1.0)

    # Rigging.
    du.line((-0.10, 1.95), (1.30, 0.30), wood_dark, width=1.2)
    du.line((-0.10, 1.95), (-1.28, 0.30), wood_dark, width=1.2)
    du.line((1.02, 2.18), (1.30, 0.30), wood_dark, width=1.2)

    # Little red pennant at the masthead, rippling in the wind.
    wave = 0.10 * math.sin(t * 6.0)
    du.triangle((-0.10, 1.95), (0.28, 1.88 + wave), (-0.10, 1.80),
                (0.85, 0.22, 0.18))

    # Boatman at the stern.
    du.circle(-1.02, 0.62, 0.11, (0.85, 0.62, 0.42) if not night else (0.55, 0.45, 0.38))
    du.polygon([(-1.16, 0.28), (-0.88, 0.28), (-0.94, 0.54), (-1.10, 0.54)],
               (0.20, 0.45, 0.65) if not night else (0.20, 0.28, 0.45))
    du.line((-0.95, 0.50), (-0.70, 0.30), wood_dark, width=2.0)   # tiller arm

    glPopMatrix()
