import argparse
import os
import sys
import time
from shutil import get_terminal_size


def _enable_windows_vt_mode() -> None:
    if os.name != "nt":
        return
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)) == 0:
            return
        ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
        new_mode = mode.value | ENABLE_VIRTUAL_TERMINAL_PROCESSING
        kernel32.SetConsoleMode(handle, new_mode)
    except Exception:
        return


def frame_to_ascii(
    gray_frame, cols: int, rows: int, charset: str, invert: bool, inverse_ramp: bool
) -> str:
    import cv2

    if invert:
        gray_frame = 255 - gray_frame

    # Characters are typically taller than they are wide; compensate.
    # If the output looks vertically "compressed", increase this factor (closer to 1.0).
    target_h = max(1, int(rows * 1))
    target_w = max(1, cols)
    resized = cv2.resize(gray_frame, (target_w, target_h), interpolation=cv2.INTER_AREA)

    ramp = charset[::-1] if inverse_ramp else charset
    ramp_len = max(1, len(ramp))

    lines = []
    for y in range(resized.shape[0]):
        row = resized[y]
        # Map 0..255 -> 0..ramp_len-1
        line_chars = [ramp[(int(px) * (ramp_len - 1)) // 255] for px in row]
        lines.append("".join(line_chars))
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Webcam to ASCII in terminal (press Ctrl+C to exit).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--camera", type=int, default=0, help="Camera index")
    parser.add_argument("--fps", type=float, default=30.0, help="Target FPS")
    parser.add_argument(
        "--charset",
        type=str,
        default=" .:-=+*#%@",
        help="Character ramp, dark->light (best for black terminals)",
    )
    parser.add_argument(
        "--inverse-ramp",
        action="store_true",
        help="Reverse the character ramp (light->dark)",
    )
    parser.add_argument("--invert", action="store_true", help="Invert brightness mapping")
    parser.add_argument(
        "--mirror",
        action=argparse.BooleanOptionalAction,
        default=False,
        help="Mirror horizontally (selfie-style)",
    )
    args = parser.parse_args()

    _enable_windows_vt_mode()

    try:
        import cv2
    except Exception as e:
        print(
            "Missing dependency: opencv-python.\n"
            "Install with: pip install -r requirements.txt",
            file=sys.stderr,
        )
        return 2

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        print(f"Could not open camera index {args.camera}.", file=sys.stderr)
        return 2

    # Try to reduce latency.
    try:
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    except Exception:
        pass

    target_dt = 1.0 / max(1e-6, args.fps)
    last = 0.0

    # Clear screen once, then use home cursor for fast redraw.
    sys.stdout.write("\x1b[2J")
    sys.stdout.flush()

    try:
        while True:
            t0 = time.perf_counter()
            ok, frame = cap.read()
            if not ok:
                continue

            if args.mirror:
                frame = cv2.flip(frame, 1)

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            term = get_terminal_size(fallback=(120, 40))
            cols = max(20, term.columns)
            rows = max(10, term.lines - 1)

            ascii_art = frame_to_ascii(
                gray,
                cols=cols,
                rows=rows,
                charset=args.charset,
                invert=args.invert,
                inverse_ramp=args.inverse_ramp,
            )
            sys.stdout.write("\x1b[H")
            sys.stdout.write(ascii_art)
            sys.stdout.write("\n")
            sys.stdout.flush()

            # Simple FPS limiter.
            dt = time.perf_counter() - t0
            sleep_for = target_dt - dt
            if sleep_for > 0:
                time.sleep(sleep_for)
            last = t0
    except KeyboardInterrupt:
        return 0
    finally:
        cap.release()


if __name__ == "__main__":
    raise SystemExit(main())
