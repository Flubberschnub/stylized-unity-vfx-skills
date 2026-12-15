"""Package synchronized Unity captures into an offline HTML comparison."""
import argparse
import base64
import json
import math
import os
from pathlib import Path
import re
import struct
import tempfile

TEMPLATE = Path(__file__).with_name("viewer.html")
FORMATS = {".png", ".jpg", ".jpeg"}


def sequence(path):
    if path.is_file() and path.suffix.lower() in FORMATS:
        return [path]
    if not path.is_dir():
        raise ValueError(f"Expected an image or frame directory at {path}")
    frames = {}
    for item in path.iterdir():
        if not item.is_file() or item.suffix.lower() not in FORMATS:
            continue
        match = re.search(r"([0-9]+)$", item.stem)
        if not match:
            raise ValueError(f"Expected a frame number before the extension in {item}")
        index = int(match[1])
        if index in frames:
            raise ValueError(f"Two files have frame number {index} in {path}")
        frames[index] = item
    if not frames:
        raise ValueError(f"No PNG or JPEG frames in {path}")
    if max(frames) - min(frames) + 1 != len(frames):
        raise ValueError(f"Skipped frame numbers in {path}")
    return [frames[i] for i in sorted(frames)]


def header(data, path):
    """Read PNG IHDR or JPEG start-of-frame dimensions without a decoder."""
    if data.startswith(b"\x89PNG\r\n\x1a\n") and data[12:16] == b"IHDR" and len(data) >= 33:
        return "png", struct.unpack_from(">II", data, 16)
    if data.startswith(b"\xff\xd8"):
        pos = 2
        while pos + 9 <= len(data) and data[pos] == 255:
            marker = data[pos + 1]
            if marker == 255:
                pos += 1
                continue
            length = int.from_bytes(data[pos + 2:pos + 4], "big")
            if length < 2 or pos + 2 + length > len(data) or marker == 0xDA:
                break
            if marker in (0xC0, 0xC1, 0xC2) and length >= 8:
                h, w = struct.unpack_from(">HH", data, pos + 5)
                return "jpeg", (w, h)
            pos += 2 + length
    raise ValueError(f"Invalid PNG or unsupported JPEG header in {path}")


def registration(args, dimensions):
    sw, sh = dimensions
    x, y, w, h = 0, 0, sw, sh
    if args.crop is not None:
        try:
            x, y, w, h = map(int, args.crop.split(","))
        except ValueError:
            raise ValueError("Use --crop X,Y,W,H in integer pixels") from None
    if x < 0 or y < 0 or w <= 0 or h <= 0 or x+w > sw or y+h > sh:
        raise ValueError(f"Crop must lie within the {sw} x {sh} still")
    scale = args.scale if args.scale is not None else 1
    dx, dy = args.offset or (0, 0)
    if scale <= 0 or not all(map(math.isfinite, (scale, dx, dy))):
        raise ValueError("Use a finite positive scale and finite offsets")
    return dict(x=x, y=y, w=w, h=h, sw=sw, sh=sh, scale=scale, dx=dx, dy=dy)


def build(args):
    tracks = [sequence(args.before), sequence(args.after)]
    count = max(map(len, tracks))
    if count < 2 or any(len(track) not in (1, count) for track in tracks):
        raise ValueError("Use two equal length sequences or one still and a sequence")
    if not math.isfinite(args.fps) or args.fps <= 0:
        raise ValueError("FPS must be positive and finite")
    align = any(value is not None for value in (args.crop, args.scale, args.offset))
    if align and not any(len(track) == 1 for track in tracks):
        raise ValueError("Registration requires a single still and one sequence")
    cues = []
    for spec in args.cue:
        frame, _, label = spec.partition("=")
        if not frame.isdecimal() or not label.strip():
            raise ValueError(f"Expected FRAME=NAME, got {spec!r}")
        cues.append((int(frame), label.strip()))
    if not 0 <= args.start < count or any(i >= count for i, _ in cues):
        raise ValueError(f"Choose zero-based offsets from 0 to {count - 1}")
    target = args.output.resolve()
    if target.suffix.lower() != ".html" or target == TEMPLATE.resolve():
        raise ValueError("Choose an output .html file separate from viewer.html")
    prefix, suffix = TEMPLATE.read_text(encoding="utf-8").split("/*CAPTURES*/")
    info = dict(title=args.title, labels=args.labels, fps=args.fps,
                start=args.start, cues=sorted(cues), count=count)
    size = reg = None
    # Stream each encoded frame, then publish only after both tracks validate.
    with tempfile.NamedTemporaryFile("w", dir=target.parent, encoding="utf-8", delete=False) as out:
        temp = Path(out.name)
    try:
        with temp.open("w", encoding="utf-8") as out:
            out.write(prefix + json.dumps(info).replace("<", "\\u003c") + ";\nconst tracks = [")
            for track in tracks:
                out.write("[")
                for path in track:
                    data = path.read_bytes()
                    kind, dimensions = header(data, path)
                    if align and len(track) == 1:
                        reg = registration(args, dimensions)
                    else:
                        size = size or dimensions
                        if dimensions != size or 0 in size:
                            raise ValueError(f"Expected {size}, found {dimensions} in {path}")
                    out.write(f'"data:image/{kind};base64,{base64.b64encode(data).decode()}",\n')
                out.write("],")
            if reg and any(reg[d] >= limit or reg[d] + reg[extent]*reg["scale"] <= 0
                           for d, extent, limit in zip(("dx", "dy"), ("w", "h"), size)):
                raise ValueError("Registered still lies entirely outside the sequence frame")
            out.write(f"];\nconst width={size[0]}, height={size[1]}, reg={json.dumps(reg)};" + suffix)
        os.replace(temp, target)
    finally:
        temp.unlink(missing_ok=True)
    print(f"{target} ({count} frames at {args.fps:g} fps, {size[0]} x {size[1]})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, epilog=(
        "Use matching PNG/JPEG folders with consecutive numeric suffixes, or a still "
        "and a sequence. Both tracks start together at offset 0. Sizes must match unless "
        "registering a still. The HTML embeds every full image, even cropped-out areas."))
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True, help="Destination HTML file")
    parser.add_argument("--fps", type=float, required=True, help="Capture rate shared by both tracks")
    parser.add_argument("--title", default="Effect comparison")
    parser.add_argument("--labels", nargs=2, default=["Original", "Study"])
    parser.add_argument("--start", type=int, default=0, help="Initial paused frame offset")
    parser.add_argument("--cue", action="append", default=[], metavar="FRAME=NAME",
                        help="Add a jump button at a zero-based frame offset (repeatable)")
    parser.add_argument("--crop", metavar="X,Y,W,H",
                        help="Still source rectangle in pixels from top left (default whole image)")
    parser.add_argument("--scale", type=float, help="Output pixels per still pixel on both axes (default 1)")
    parser.add_argument("--offset", type=float, nargs=2, metavar=("DX", "DY"),
                        help="Place crop top left in output pixels, +right +down (default 0 0)")
    try:
        build(parser.parse_args())
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
