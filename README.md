# 🇪🇬 Egyptian Scene – OpenGL Project

An interactive 2D animated Egyptian landscape built **entirely with
OpenGL primitives** (Python + PyOpenGL + GLUT/FreeGLUT) — no images,
no Pygame/Tkinter/Turtle. Every object is drawn programmatically.

## Run it

```bash
pip install -r requirements.txt
python main.py
```

> Requires FreeGLUT to be installed and on the system path (on Windows,
> PyOpenGL usually finds the bundled copy; if you get
> `OpenGL.error.PlatformError: ... freeglut ...`, install FreeGLUT and
> add its folder to `PATH`).

## Controls

| Key | Action |
|---|---|
| ← / → | Hold to steer — steering speed builds up gradually and coasts down on release |
| W / S | Increase / decrease camel caravan speed |
| SPACE | Pause / resume animations |
| N | Toggle Day / Night |
| R | Reset the whole scene |
| ESC | Exit |

A status panel inside the window shows the current mode, pause state
and camel speed.

## What's in the scene

- **Sky** – gradient sky, animated sun (moon at night), drifting
  clouds, twinkling GL_POINTS stars at night.
- **Landmarks** – three pyramids with lit/shadow faces and stone
  courses, the Great Sphinx with nemes headdress.
- **Desert** – dunes, sand plain, rocks, shrubs, a small village.
- **Caravan** – three camels + a walking guide, walking to the right.
- **Life** – palm trees, flapping birds, the Nile with animated
  waves, sparkles and a Felucca that cruises continuously, wraps
  off-screen at one edge and re-enters from the other (no visible
  turnaround).  Steering is a separate speed that accelerates while
  ←/→ are held and coasts down when released; the hull banks into it.
  No wake or shadow marks behind the boat.

## Modules (team of 7)

| Member | Module | Responsibility |
|---|---|---|
| 1 | `environment.py` | dunes, sand, rocks, shrubs, village |
| 2 | `landmarks.py` | pyramids + Sphinx |
| 3 | `sky.py` | sky gradient, sun/moon, clouds, stars |
| 4 | `nile.py` | river waves + Felucca boat |
| 5 | `camels.py` | hierarchical camel caravan |
| 6 | `details.py` | palms, birds, foreground reeds |
| 7 | `main.py` | GLUT setup, projection, callbacks, integration |

Shared infrastructure: `config.py` (world size, palettes, constants),
`drawing_utils.py` (reusable primitive helpers), `animation.py`
(central clock + pause/night/speed/boat state), `controls.py`
(keyboard callbacks + on-screen panel).

Every scene module exposes `draw()` and, if animated, `update(dt)`
and `reset()` — no module creates its own window.

## Computer Graphics concepts demonstrated

- **Primitives:** `GL_POINTS` (stars, sparkles, studs), `GL_LINES`
  (waves, rigging, stone courses), `GL_TRIANGLES` (pyramid faces,
  sails), `GL_QUADS` (sky bands, water bands, panels), `GL_POLYGON`
  (ellipses, bodies, headdress).
- **Transformations:** `glTranslatef` (boat, camels, palms),
  `glRotatef` (camel legs/neck, palm fronds, sun rays, boat tilt),
  `glScalef` (Sphinx, distant camels).
- **Animation:** GLUT timer (`glutTimerFunc`, 16 ms) with
  delta-time updates, `GLUT_DOUBLE | GLUT_RGB` + `glutSwapBuffers()`.
- **Interaction:** `glutKeyboardFunc` (W/S, SPACE, N, R, ESC) and
  `glutSpecialFunc` (LEFT/RIGHT).
- **Hierarchical modeling:** camels — body → neck → head, and
  hip → upper leg → knee → lower leg, all with
  `glPushMatrix`/`glPopMatrix`.
- **Viewing:** orthographic projection (`glOrtho`) with aspect-ratio
  preserving reshape; world is 16×9 units (x: −8…8, y: −4.5…4.5).

## Coordinate system

World units with the origin at the window centre:
x ∈ [−8, 8] left→right, y ∈ [−4.5, 4.5] bottom→top.
Layer order (back → front): sky, birds, desert/village, landmarks,
camels, palms (their trunks occlude the caravan), foreground reeds,
Nile/boat, HUD panel.
