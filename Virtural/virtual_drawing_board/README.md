# Virtual Drawing Board

A simple virtual drawing board built with Python 3.11 and Tkinter.

Features:
- Freehand drawing
- Color picker
- Brush size slider
- Eraser mode
- Undo last stroke
- Clear canvas
- Save drawing to PNG

Requirements:
- Python 3.11
- Pillow

Install:

```bash
python -m pip install -r requirements.txt
```

Run:

```bash
python virtual_drawing_board/app.py
```

Camera finger-draw mode:

1. Install the extra dependencies from `requirements.txt`.
2. Run the camera drawing script:

```bash
python virtual_drawing_board/camera_draw.py
```

Controls while camera window is focused:
- `q` — quit
- `c` — clear canvas
- `s` — save canvas to PNG
- `u` — undo last stroke
- `e` — toggle eraser
- `[` / `]` — decrease/increase brush size
- `1`/`2`/`3`/`4` — preset colors

Use a pinch gesture (index finger tip + thumb tip close together) to draw.
