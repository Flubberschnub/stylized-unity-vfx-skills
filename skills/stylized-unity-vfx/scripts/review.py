"""Register a concept to a constant-rate Unity capture and inspect the decoded motion."""
import argparse
import base64
import json
import math
from pathlib import Path

import cv2
import numpy as np


def register(art, art_anchor, film_anchor, crop):
    ax, ay, reference = art_anchor
    fx, fy, measured = film_anchor
    x, y, width, height = crop
    if min(reference, measured) <= 0 or not all(map(math.isfinite, art_anchor + film_anchor)):
        raise ValueError("Each anchor needs finite X, Y and a positive length")
    scale = measured / reference
    transform = np.array([[scale, 0, fx - x - scale * ax],
                          [0, scale, fy - y - scale * ay]])
    if scale <= 0 or not np.isfinite(transform).all():
        raise ValueError("Invalid anchor scale or translation")
    # Keep the validity mask independent of color. Black artwork is still artwork.
    mask = cv2.warpAffine(np.ones(art.shape[:2], np.uint8), transform,
                          (width, height), flags=cv2.INTER_NEAREST).astype(bool)
    if not mask.any():
        raise ValueError("The registered concept misses the film crop")
    aligned = cv2.warpAffine(art, transform, (width, height), borderMode=cv2.BORDER_REPLICATE)
    aligned[~mask] = (49, 42, 37)
    return aligned, mask, transform.tolist()


def coverage(image, mask):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    saturation, value = hsv[:, :, 1][mask], hsv[:, :, 2][mask]
    return {
        "value_p10_50_90": np.percentile(value, [10, 50, 90]).round(2).tolist(),
        "vivid_pct": round(100 * float(((saturation >= 90) & (value >= 110)).mean()), 3),
        "bright_pct": round(100 * float((value >= 235).mean()), 3),
    }


def preview(image, size):
    reduced = cv2.resize(image, size, interpolation=cv2.INTER_AREA)
    ok, data = cv2.imencode(".webp", reduced, [cv2.IMWRITE_WEBP_QUALITY, 93])
    if not ok:
        raise ValueError("Preview encoding needs OpenCV with WebP support")
    return "data:image/webp;base64," + base64.b64encode(data).decode("ascii")


def measure(args, capture):
    fps = capture.get(cv2.CAP_PROP_FPS)
    if not math.isfinite(fps) or fps <= 0:
        raise ValueError("Cannot read the clip frame rate")
    for _ in range(args.start):
        if not capture.grab():
            raise ValueError("Start is outside the clip")
    art = cv2.imdecode(np.fromfile(args.art, np.uint8), cv2.IMREAD_COLOR)
    if art is None:
        raise ValueError("Supply a decodable, flattened concept image")
    ok, frame = capture.read()
    if not ok:
        raise ValueError(f"Missing frame {args.start}")
    h, w = frame.shape[:2]
    x, y, cw, ch = crop = args.crop or (0, 0, w, h)
    if min(x, y) < 0 or min(cw, ch) < 1 or x + cw > w or y + ch > h:
        raise ValueError(f"Choose a crop within the {w} x {h} film")
    fixed, mask, matrix = register(art, args.art_anchor, args.film_anchor, crop)
    width = min(cw, args.width)
    size = (width, max(1, round(width * ch / cw)))
    report = dict(source=args.clip.name, concept=args.art.name, decoded_size=[w, h],
                  fps=fps, first=args.start, key=args.start + args.key, crop=crop,
                  viewer_size=size, art_to_crop=matrix, valid_pct=round(100 * float(mask.mean()), 3),
                  reference=coverage(fixed, mask), samples=[])
    frames = []
    previous = None
    for number in range(args.start, args.start + args.count):
        if number != args.start:
            ok, frame = capture.read()
            if not ok or frame.shape[:2] != (h, w):
                raise ValueError(f"Missing or resized frame {number}")
        region = frame[y:y + ch, x:x + cw]
        sample = dict(frame=number, seconds=round(number / fps, 6), **coverage(region, mask))
        if previous is not None:
            # Count a pixel once even if more than one channel crosses the threshold.
            delta = cv2.absdiff(region, previous).max(axis=2)
            sample["exact_repeat"] = not delta.any()
            sample["changed_8_pct"] = round(100 * float((delta > 8).mean()), 4)
        previous = region.copy()
        frames.append(preview(region, size))
        report["samples"].append(sample)
    return report, [[preview(fixed, size)], frames]


def save(args, report, tracks):
    # The two previews are already in the same pixel grid. No second transform in the viewer.
    width, height = report["viewer_size"]
    info = dict(title="Concept and motion", labels=["Concept", "Motion"], fps=report["fps"],
                first=args.start, start=args.key, cues=[[args.key, "Key pose"]], count=args.count)
    template = Path(__file__).with_name("viewer.html").read_text(encoding="utf-8")
    head, tail = template.split("/*CAPTURES*/")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as page:
        page.write(head + json.dumps(info) + ";\nconst tracks = ")
        json.dump(tracks, page)
        page.write(f";\nconst width={width}, height={height}, reg=null;" + tail)
    with args.output.with_suffix(".json").open("x", encoding="utf-8") as data:
        json.dump(report, data, indent=2, allow_nan=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("art", type=Path)
    parser.add_argument("clip", type=Path)
    parser.add_argument("output", type=Path, help="New .html path, also writes a .json report")
    for option in ("--art-anchor", "--film-anchor"):
        parser.add_argument(option, nargs=3, type=float, required=True, metavar=("X", "Y", "LENGTH"))
    parser.add_argument("--start", type=int, default=0, help="First source frame, zero based")
    parser.add_argument("--count", type=int, default=48, help="Frames to decode (1–360)")
    parser.add_argument("--key", type=int, default=0, help="Key pose relative to --start")
    parser.add_argument("--crop", type=int, nargs=4, metavar=("X", "Y", "W", "H"), help="Film pixels")
    parser.add_argument("--width", type=int, default=800, help="Maximum preview width (32–1920)")
    args = parser.parse_args()
    if not args.art.is_file() or not args.clip.is_file():
        parser.error("Supply an existing local concept image and movie")
    if args.output.suffix.lower() != ".html" or args.output.exists() or args.output.with_suffix(".json").exists():
        parser.error("Choose new filenames for both the HTML and its JSON report")
    if args.start < 0 or not 0 <= args.key < args.count <= 360 or not 32 <= args.width <= 1920:
        parser.error("Check start, frame count, relative key pose and preview width")
    try:
        capture = cv2.VideoCapture(str(args.clip))
        try:
            if not capture.isOpened():
                raise ValueError("Cannot open the clip. Check OpenCV video support")
            report, tracks = measure(args, capture)
        finally:
            capture.release()
        save(args, report, tracks)
    except (ValueError, OSError, cv2.error) as exc:
        parser.error(str(exc))
    repeats = sum(s.get("exact_repeat", False) for s in report["samples"])
    print(f"{args.output} ({args.count} frames at {report['fps']:g} fps, {repeats} exact repeat pairs)")


if __name__ == "__main__":
    main()
