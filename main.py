import cv2
import numpy as np

def _make_demo_frame(t: int, w: int = 640, h: int = 480) -> np.ndarray:
    """Generate a rich animated synthetic test scene (no webcam needed)."""
    y, x = np.mgrid[0:h, 0:w]
    bg = np.zeros((h, w, 3), dtype=np.uint8)
    bg[:, :, 0] = np.clip(30 + 60 * np.sin(x * 0.01 + t * 0.05), 0, 255)
    bg[:, :, 1] = np.clip(45 + 70 * np.cos(y * 0.012 - t * 0.03), 0, 255)
    bg[:, :, 2] = np.clip(70 + 80 * np.sin((x + y) * 0.008 + t * 0.04), 0, 255)
    cx = int(w * 0.5 + np.sin(t * 0.12) * 140)
    cy = int(h * 0.5 + np.cos(t * 0.09) * 80)
    cv2.circle(bg, (cx, cy), 65, (25, 220, 255), -1)
    cv2.circle(bg, (cx, cy), 40, (255, 100, 30), -1)
    cv2.rectangle(bg, (60, 80), (190, 210), (40, 200, 40), -1)
    cv2.rectangle(bg, (w - 200, h - 180), (w - 60, h - 60), (220, 50, 180), -1)
    return bg


def _open_source(args):
    import os
    if args.demo:
        return None, None
    if args.input:
        if not os.path.exists(args.input):
            raise FileNotFoundError(f"Input path not found: {args.input}")
        img = cv2.imread(args.input)
        if img is not None:
            return None, img
        cap = cv2.VideoCapture(args.input)
        if not cap.isOpened():
            raise RuntimeError(f"Failed to open video input: {args.input}")
        return cap, None
    cap = cv2.VideoCapture(args.camera)
    return cap, None


def _run_loop(args, title: str, process_fn, key_fn=None):
    cap, static_img = _open_source(args)
    frame_idx = 0
    last_out = None
    is_full = bool(getattr(args, "fullscreen", False))
    if not args.headless:
        cv2.namedWindow(title, cv2.WINDOW_NORMAL)
        if is_full:
            cv2.setWindowProperty(title, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    try:
        while True:
            if static_img is not None:
                frame = static_img.copy()
            elif cap is not None and cap.isOpened():
                ok, frame = cap.read()
                if not ok:
                    break
            else:
                frame = _make_demo_frame(frame_idx)

            out = process_fn(frame, frame_idx)
            last_out = out
            frame_idx += 1

            if args.save_frame and frame_idx >= args.max_frames:
                cv2.imwrite(args.save_frame, out)
                break
            if args.max_frames and frame_idx >= args.max_frames:
                break
            if not args.headless:
                cv2.imshow(title, out)
                key = cv2.waitKey(1 if static_img is None else 30) & 0xFF
                if key in (ord("q"), 27):
                    break
                if key == ord("f"):
                    is_full = not is_full
                    cv2.setWindowProperty(
                        title,
                        cv2.WND_PROP_FULLSCREEN,
                        cv2.WINDOW_FULLSCREEN if is_full else cv2.WINDOW_NORMAL,
                    )
                if key == ord("s"):
                    cv2.imwrite(f"{title.lower().replace(' ', '_')}_{frame_idx}.png", out)
                if key_fn is not None:
                    key_fn(key)
    finally:
        if cap is not None:
            cap.release()
        if not args.headless:
            cv2.destroyAllWindows()
    if args.save_frame and last_out is not None and frame_idx < args.max_frames:
        cv2.imwrite(args.save_frame, last_out)


def _base_parser(desc: str):
    import argparse
    p = argparse.ArgumentParser(description=desc)
    p.add_argument("--camera", type=int, default=0, help="Webcam index")
    p.add_argument("--input", type=str, default=None, help="Path to image or video")
    p.add_argument("--demo", action="store_true", help="Run built-in synthetic demo")
    p.add_argument("--headless", action="store_true", help="Disable GUI window")
    p.add_argument("--max-frames", type=int, default=0, help="Stop after N frames (0=unlimited)")
    p.add_argument("--save-frame", type=str, default=None, help="Save final frame to PNG")
    p.add_argument("--fullscreen", action="store_true", help="Open display window in fullscreen")
    return p


def main():
    args = _base_parser("Motion blade fruit slicer").parse_args()
    rng = np.random.default_rng(11)
    state = {"prev": None, "fruits": [], "score": 0}

    def process(frame, idx):
        h, w = frame.shape[:2]
        gray = cv2.GaussianBlur(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (9, 9), 0)
        motion = np.zeros_like(gray)
        if state["prev"] is not None and state["prev"].shape == gray.shape:
            _, motion = cv2.threshold(cv2.absdiff(state["prev"], gray), 24, 255, cv2.THRESH_BINARY)
        state["prev"] = gray

        if idx % 18 == 0:
            state["fruits"].append([float(rng.integers(80, w - 80)), float(h - 10),
                                    float(rng.uniform(-3, 3)), float(rng.uniform(-14, -10)),
                                    (int(rng.integers(60, 255)), int(rng.integers(60, 255)), int(rng.integers(60, 255)))])
        out = frame.copy()
        alive = []
        for fx, fy, vx, vy, col in state["fruits"]:
            fx += vx
            fy += vy
            vy += 0.35
            ix, iy = int(fx), int(fy)
            if 20 < ix < w - 20 and 20 < iy < h - 20:
                patch = motion[iy - 18:iy + 18, ix - 18:ix + 18]
                if patch.size and np.count_nonzero(patch) > 120:
                    state["score"] += 10
                    cv2.circle(out, (ix, iy), 34, (255, 255, 255), 3)
                    continue
            if fy < h + 40:
                cv2.circle(out, (ix, iy), 22, col, -1)
                cv2.circle(out, (ix, iy), 22, (255, 255, 255), 2)
                alive.append([fx, fy, vx, vy, col])
        state["fruits"] = alive
        cv2.putText(out, f"SLICE SCORE: {state['score']}  [r] reset", (14, 34),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 255, 255), 2, cv2.LINE_AA)
        return out

    def on_key(k):
        if k == ord("r"):
            state["score"] = 0

    _run_loop(args, "CV Ninja Fruit Slice", process, on_key)

if __name__ == "__main__":
    main()
