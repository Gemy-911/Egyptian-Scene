"""Egyptian Scene - main application (Member 7: integration & controls).

Initialises GLUT/OpenGL, sets up the orthographic projection, registers
the display / timer / keyboard / reshape callbacks and draws the scene
in layers:

    sky -> birds -> desert & village -> pyramids & Sphinx ->
    camel caravan -> palms (in front of the caravan) -> reeds ->
    Nile & boat -> controls panel

Run:  python main.py
Keys: LEFT/RIGHT boat | W/S camel speed | SPACE pause | N day/night |
      R reset | ESC exit
"""

import time

from OpenGL.GL import *
from OpenGL.GLUT import *

import animation
import camels
import config
import controls
import details
import environment
import landmarks
import nile
import sky

ALL_MODULES = (sky, environment, landmarks, nile, camels, details)
_last_time = None


# ------------------------------------------------------------------- setup
def init_gl():
    glClearColor(0.16, 0.38, 0.72, 1.0)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)


def reshape(width, height):
    """Orthographic projection that always preserves the 16:9 world."""
    if height == 0:
        height = 1
    glViewport(0, 0, width, height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    aspect = width / float(height)
    world_aspect = config.WORLD_W / config.WORLD_H
    if aspect > world_aspect:        # wider window: widen the view
        view_h = config.WORLD_H
        view_w = view_h * aspect
    else:                            # taller window: heighten the view
        view_w = config.WORLD_W
        view_h = view_w / aspect
    config.CURRENT_HALF_W = view_w / 2.0
    config.CURRENT_HALF_H = view_h / 2.0
    glOrtho(-view_w / 2.0, view_w / 2.0, -view_h / 2.0, view_h / 2.0, -1.0, 1.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


# ------------------------------------------------------------------ update
def do_reset():
    animation.reset_state()
    controls.reset_input()
    for mod in ALL_MODULES:
        reset_fn = getattr(mod, "reset", None)
        if reset_fn is not None:
            reset_fn()


def timer(value):
    global _last_time
    now = time.time()
    if _last_time is None:
        _last_time = now
    dt = min(now - _last_time, 0.05)     # clamp tab-switch spikes
    _last_time = now

    if animation.STATE.reset_requested:
        do_reset()

    if not animation.STATE.paused:
        animation.STATE.elapsed += dt
        for mod in ALL_MODULES:          # static modules simply lack update()
            update_fn = getattr(mod, "update", None)
            if update_fn is not None:
                update_fn(dt)

    glutPostRedisplay()
    glutTimerFunc(16, timer, 0)          # ~60 fps, double-buffered


# ------------------------------------------------------------------- draw
def display():
    glClear(GL_COLOR_BUFFER_BIT)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    sky.draw()
    details.draw_birds()
    environment.draw()                   # dunes, sand, village, rocks
    landmarks.draw()                     # pyramids + Sphinx
    camels.draw()                        # caravan on the sand behind the bank
    details.draw_palms()                 # palms stand on the near bank, so
                                         # their trunks occlude the caravan
    details.draw_foreground()            # bank reeds (far bank, behind boat)
    nile.draw()                          # river + felucca sails in front of reeds
    controls.draw_controls_panel()

    glutSwapBuffers()                    # GLUT_DOUBLE


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(config.WINDOW_W, config.WINDOW_H)
    glutInitWindowPosition(40, 30)
    glutCreateWindow(config.WINDOW_TITLE.encode("utf-8"))

    init_gl()
    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutKeyboardFunc(controls.handle_keyboard)
    glutKeyboardUpFunc(controls.handle_keyboard_up)
    glutSpecialFunc(controls.handle_special)          # LEFT / RIGHT press
    glutSpecialUpFunc(controls.handle_special_up)     # LEFT / RIGHT release
    glutTimerFunc(16, timer, 0)

    glutMainLoop()


if __name__ == "__main__":
    main()
