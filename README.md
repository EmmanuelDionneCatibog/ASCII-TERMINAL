# ASCII TERMINAL (Webcam → ASCII)

This is a small Python program that captures your webcam feed in real time and renders it as ASCII art in the terminal.

## Setup

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```

## Run

```powershell
python .\\ascii_cam.py
```

Options:

- Use a different camera index: `python .\\ascii_cam.py --camera 1`
- Limit FPS: `python .\\ascii_cam.py --fps 15`
- Invert brightness: `python .\\ascii_cam.py --invert`
- Invert ASCII mapping: `python .\\ascii_cam.py --inverse-ramp`
- Mirror horizontally (selfie-style): `python .\\ascii_cam.py --mirror` (disable with `--no-mirror`)
- Custom character ramp: `python .\\ascii_cam.py --charset "$@B%8&WM#*oahkbdpqwmZO0QLCJUYX..."`

Exit with `Ctrl+C`.
