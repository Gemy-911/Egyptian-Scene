"""Shared configuration for the Egyptian Scene.

Coordinate system (used by every module):
    - World units, origin at the centre of the window.
    - x runs from -8.0 (left) to +8.0 (right)   -> WORLD_W = 16
    - y runs from -4.5 (bottom) to +4.5 (top)   -> WORLD_H = 9  (16:9)
    - On wider/narrower windows main.py widens CURRENT_HALF_W/H so the
      scene is never distorted; background modules draw a little past
      +/-8 so no cleared edge ever shows.
"""

WORLD_W = 16.0
WORLD_H = 9.0
HALF_W = WORLD_W / 2.0    # 8.0
HALF_H = WORLD_H / 2.0    # 4.5

# Updated by main.reshape() from the real window aspect ratio.
CURRENT_HALF_W = HALF_W
CURRENT_HALF_H = HALF_H

WINDOW_W = 1024
WINDOW_H = 576
WINDOW_TITLE = "Egyptian Scene - OpenGL"

# ---------------------------------------------------------------- colours
# Each palette is a plain dict of (r, g, b) tuples with values in 0..1.
DAY_PALETTE = {
    "sky_top":      (0.16, 0.38, 0.72),
    "sky_mid":      (0.45, 0.65, 0.90),
    "sky_horizon":  (1.00, 0.80, 0.52),
    "sun":          (1.00, 0.78, 0.25),
    "sun_core":     (1.00, 0.95, 0.65),
    "cloud":        (1.00, 0.98, 0.94),
    "cloud_shadow": (0.96, 0.85, 0.70),
    "dune_far":     (0.93, 0.72, 0.42),
    "sand_light":   (0.97, 0.85, 0.60),
    "sand":         (0.90, 0.68, 0.40),
    "sand_shadow":  (0.80, 0.56, 0.32),
    "pyramid_light": (0.93, 0.71, 0.40),
    "pyramid_dark":  (0.74, 0.52, 0.29),
    "stone_line":   (0.62, 0.42, 0.24),
    "water_far":    (0.25, 0.55, 0.80),
    "water_mid":    (0.12, 0.42, 0.72),
    "water_near":   (0.06, 0.30, 0.58),
    "wave":         (0.65, 0.85, 1.00),
    "sparkle":      (1.00, 0.88, 0.45),
    "palm_leaf":    (0.16, 0.52, 0.24),
    "palm_leaf_dark": (0.09, 0.38, 0.18),
    "trunk":        (0.45, 0.30, 0.16),
    "camel":        (0.76, 0.55, 0.32),
    "camel_dark":   (0.60, 0.40, 0.22),
    "camel_light":  (0.88, 0.68, 0.44),
}

NIGHT_PALETTE = {
    "sky_top":      (0.03, 0.05, 0.16),
    "sky_mid":      (0.10, 0.15, 0.36),
    "sky_horizon":  (0.28, 0.26, 0.48),
    "sun":          (0.92, 0.94, 0.85),   # the moon reuses these keys
    "sun_core":     (1.00, 1.00, 0.96),
    "cloud":        (0.20, 0.24, 0.42),
    "cloud_shadow": (0.14, 0.17, 0.32),
    "dune_far":     (0.32, 0.26, 0.34),
    "sand_light":   (0.42, 0.34, 0.36),
    "sand":         (0.36, 0.28, 0.32),
    "sand_shadow":  (0.26, 0.20, 0.26),
    "pyramid_light": (0.45, 0.38, 0.42),
    "pyramid_dark":  (0.32, 0.27, 0.34),
    "stone_line":   (0.20, 0.17, 0.24),
    "water_far":    (0.10, 0.20, 0.42),
    "water_mid":    (0.06, 0.14, 0.34),
    "water_near":   (0.03, 0.09, 0.24),
    "wave":         (0.40, 0.55, 0.85),
    "sparkle":      (0.85, 0.90, 1.00),
    "palm_leaf":    (0.08, 0.22, 0.16),
    "palm_leaf_dark": (0.05, 0.15, 0.11),
    "trunk":        (0.22, 0.16, 0.14),
    "camel":        (0.42, 0.32, 0.28),
    "camel_dark":   (0.30, 0.22, 0.20),
    "camel_light":  (0.54, 0.42, 0.36),
}


def get_palette(night=False):
    """Return the active colour palette."""
    return NIGHT_PALETTE if night else DAY_PALETTE


# ------------------------------------------------------------ initial state
INITIAL_CAMEL_SPEED = 1.0     # multiplier, W/S adjust it (0.3 .. 3.0)
CAMEL_BASE_SPEED = 0.55       # world units per second at multiplier 1.0
BOAT_BASE_SPEED = 0.45        # cruise speed (world units per second)
