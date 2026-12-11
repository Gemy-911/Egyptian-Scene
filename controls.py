"""Keyboard handling and the on-screen controls panel.

Registered by main.py with glutKeyboardFunc / glutKeyboardUpFunc and
glutSpecialFunc / glutSpecialUpFunc:

    LEFT / RIGHT  hold to steer the boat; the steering speed builds up
                  while the key is held and coasts down when released
    W / S         increase / decrease camel caravan speed
    SPACE         pause / resume animations
    N             toggle day / night
    R             reset the whole scene (main.py does the actual reset)
    ESC           exit

This FreeGLUT build invokes the keyboard callback several times for a
single physical press (key-down, character translation and again right
after the key-up callback).  One-shot commands are therefore performed
on key *release*, where it fires exactly once; the press callback only
handles ESC.  Held LEFT/RIGHT keys are tracked separately as steering
input.  The boat converts that state into its own steering speed inside
nile.update().
"""

from OpenGL.GL import *
from OpenGL.GLUT import glutLeaveMainLoop, GLUT_KEY_LEFT, GLUT_KEY_RIGHT

import animation
import config
import drawing_utils as du

GOLD = (1.0, 0.85, 0.45)
WHITE = (1.0, 1.0, 1.0)

# --- held-key state -----------------------------------------------------
_held_left = False
_held_right = False


def reset_input():
    """Clear held keys (used by R reset / shutdown)."""
    global _held_left, _held_right
    _held_left = False
    _held_right = False
    animation.STATE.steer_input = 0


def _sync_steer_input():
    animation.STATE.steer_input = (1 if _held_right else 0) - (1 if _held_left else 0)


def handle_keyboard(key, x, y):
    """Key press: only ESC acts immediately.  Other commands wait for the
    matching key-up callback so they cannot fire twice per press."""
    k = key.decode("utf-8", errors="ignore").lower()
    if k == "\x1b":                      # ESC
        glutLeaveMainLoop()


def handle_keyboard_up(key, x, y):
    """Key release: perform the one-shot command exactly once."""
    k = key.decode("utf-8", errors="ignore").lower()
    if k == " ":
        animation.toggle_pause()
    elif k == "n":
        animation.toggle_night()
    elif k == "w":
        animation.adjust_camel_speed(+0.2)
    elif k == "s":
        animation.adjust_camel_speed(-0.2)
    elif k == "r":
        animation.STATE.reset_requested = True


def handle_special(key, x, y):
    """Key pressed: mark it held, then let the pressure build up."""
    global _held_left, _held_right
    if key == GLUT_KEY_LEFT:
        _held_left = True
    elif key == GLUT_KEY_RIGHT:
        _held_right = True
    _sync_steer_input()


def handle_special_up(key, x, y):
    """Key released: the steering speed now coasts down gradually."""
    global _held_left, _held_right
    if key == GLUT_KEY_LEFT:
        _held_left = False
    elif key == GLUT_KEY_RIGHT:
        _held_right = False
    _sync_steer_input()


def draw_controls_panel():
    """Small translucent panel (top-left) plus the scene title (top-right)."""
    panel_w, panel_h = 5.05, 1.02
    px = -config.CURRENT_HALF_W + 0.18
    py = config.CURRENT_HALF_H - panel_h - 0.18

    du.rect_corner(px, py, panel_w, panel_h, (0.05, 0.05, 0.10), alpha=0.38)
    du.polyline([(px, py), (px + panel_w, py), (px + panel_w, py + panel_h),
                 (px, py + panel_h), (px, py)], GOLD, width=1.5)

    status = "PAUSED" if animation.STATE.paused else "RUNNING"
    mode = "NIGHT" if animation.STATE.night else "DAY"
    du.draw_text(px + 0.15, py + panel_h - 0.30,
                 "< > Steer   W/S Camels   SPACE Pause", WHITE)
    du.draw_text(px + 0.15, py + panel_h - 0.62,
                 "N Day/Night   R Reset   ESC Exit", WHITE)
    du.draw_text(px + 0.15, py + panel_h - 0.94,
                 "%s   %s   Camel x%.1f" % (status, mode,
                                            animation.STATE.camel_speed_mult),
                 GOLD, large=True)

    title_x = config.CURRENT_HALF_W - 3.1
    du.draw_text(title_x, config.CURRENT_HALF_H - 0.45,
                 "EGYPTIAN SCENE", GOLD, large=True)
