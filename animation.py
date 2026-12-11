"""Central animation state and clock.

main.py owns the GLUT timer.  On every tick it computes a frame-rate
independent delta time and (unless paused) calls each module's
update(dt).  This module only holds the shared *settings* a module may
need while updating/drawing itself:

    elapsed          - seconds of animation time (drives bobbing, waves...)
    paused           - SPACE toggles this; updates stop, drawing continues
    night            - N toggles day / night palettes
    camel_speed_mult - W/S adjust this (multiplies the caravan speed)
    steer_input      - -1/0/+1 from the held LEFT/RIGHT keys; nile.py
                       converts it into a gradually changing steering speed
    reset_requested  - set by the R key; main.py performs the real reset
                       (it is the only module that knows every scene module)

Scene objects keep their own positions inside their own module, so each
of the seven team members can animate their part independently.
"""

import config


class AnimationState:
    def __init__(self):
        self.reset()

    def reset(self):
        self.elapsed = 0.0
        self.paused = False
        self.night = False
        self.camel_speed_mult = config.INITIAL_CAMEL_SPEED
        # -1 = LEFT held, 0 = none, +1 = RIGHT held.  The boat turns this
        # into its own steering *speed* (nile.py), not a position offset.
        self.steer_input = 0
        self.reset_requested = False


STATE = AnimationState()


def reset_state():
    STATE.reset()
    STATE.reset_requested = False


def toggle_pause():
    STATE.paused = not STATE.paused


def toggle_night():
    STATE.night = not STATE.night


def adjust_camel_speed(delta):
    """W increases (+0.2), S decreases (-0.2); clamped to a sane range."""
    STATE.camel_speed_mult = max(0.3, min(3.0, STATE.camel_speed_mult + delta))
