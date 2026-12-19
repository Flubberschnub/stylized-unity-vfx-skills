"""Compare cast layouts, check for lost colours and follow the drawing of one moving part."""
import argparse
import json
import math
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

PICTURES = {".png", ".jpg", ".jpeg", ".webp"}


def sequence(folder):
    found = {}
    for path in Path(folder).iterdir():
        number = re.search(r"(\d+)$", path.stem)
        if path.suffix.lower() in PICTURES and number and path.is_file():
            index = int(number.group(1))
            if index in found:
                raise ValueError(f"Two files have frame number {index} in {folder}")
            found[index] = path
    if not found:
        raise ValueError(f"No numbered PNG, JPEG or WebP frames in {folder}")
    return sorted(found.items())


def selected(folder, frames):
    take = dict(sequence(folder))
    missing = sorted(set(frames) - take.keys())
    if missing:
        raise ValueError(f"Missing frames in {folder}: {missing}")
    return [(number, take[number]) for number in sorted(set(frames))] if frames else take.items()


def seeds(args):
    """Keep camera scale intact across four rows. Put labels outside the picture."""
    if len({p.resolve() for p in args.takes}) != 4:
        raise ValueError("Use four separate takes, including a fresh replay of A")
    if args.output.suffix.lower() != ".png" or args.width < 128:
        raise ValueError("Choose a .png output and a cell width of at least 128")
    takes = [selected(folder, args.frame) for folder in args.takes]
    with Image.open(takes[0][0][1]) as first:
        source = first.size
    left, top, width, height = args.crop or (0, 0, *source)
    if (min(left, top) < 0 or min(width, height) < 1 or
            left + width > source[0] or top + height > source[1]):
        raise ValueError(f"Keep the crop inside the {source[0]} x {source[1]} frames")
    w = min(args.width, width)
    h = max(1, round(w * height / width))
    pitch = max(w, 128) + 4
    sheet = Image.new("RGB", (pitch * len(takes[0]), (h + 24) * len(takes)), "#18191c")
    draw = ImageDraw.Draw(sheet)
    for row, (label, take) in enumerate(zip(("A", "B", "C", "A replay"), takes)):
        for col, (n, path) in enumerate(take):
            x, y = col * pitch + 2, row * (h + 24)
            with Image.open(path) as image:
                if image.size != source:
                    raise ValueError(f"Expected {source}, found {image.size} in {path}")
                part = image.crop((left, top, left + width, top + height))
                sheet.paste(part.convert("RGB").resize((w, h), Image.LANCZOS), (x, y + 22))
            draw.text((x + 2, y + 4), f"{label}  /  f{n}", fill="white")
    return sheet


def load(path):
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"), np.float32)


def strip(args):
    """Crop one part at a constant apparent size so only a change of drawing is left to see."""
    marks = np.array(sorted(args.at), float)
    if len(marks) < 2 or len(set(marks[:, 0])) != len(marks) or (marks[:, 3] <= 0).any():
        raise ValueError("Mark the part with --at on two or more different frames, each with a positive size")
    frames = [(n, p) for n, p in sequence(args.frames) if marks[0, 0] <= n <= marks[-1, 0]]
    if len(frames) < 2:
        raise ValueError("Fewer than two frames between the first and last mark")
    count = min(args.count, len(frames))
    chosen = [frames[round(i * (len(frames) - 1) / (count - 1))] for i in range(count)]
    cell = args.cell
    columns = min(count, 8)
    sheet = Image.new("RGB", (columns * cell, math.ceil(count / columns) * cell))
    for i, (number, path) in enumerate(chosen):
        x, y, size = (float(np.interp(number, marks[:, 0], marks[:, c])) for c in (1, 2, 3))
        half = size / 2
        with Image.open(path) as image:
            part = image.convert("RGB").crop(tuple(round(v) for v in (x - half, y - half, x + half, y + half)))
        place = ((i % columns) * cell, (i // columns) * cell)
        sheet.paste(part.resize((cell, cell), Image.LANCZOS), place)
        ImageDraw.Draw(sheet).text((place[0] + 5, place[1] + 4), str(number), fill="yellow")
    return sheet, [n for n, _ in chosen]


def region(text, shape_):
    height, width = shape_[:2]
    if not text:
        return np.ones((height, width), bool)
    kind, _, values = text.partition(":")
    numbers = [float(v) for v in values.split(",")]
    if not all(map(math.isfinite, numbers)):
        raise ValueError("Use finite region coordinates")
    y, x = np.ogrid[:height, :width]
    if kind == "rect" and len(numbers) == 4:
        left, top, w, h = numbers
        if w <= 0 or h <= 0 or left < 0 or top < 0 or left + w > width or top + h > height:
            raise ValueError(f"Use a positive rectangle entirely inside the {width} x {height} picture")
        mask = (x >= left) & (x < left + w) & (y >= top) & (y < top + h)
    elif kind == "ring" and len(numbers) == 4:
        cx, cy, inner, outer = numbers
        if not 0 <= inner < outer or outer > min(cx, cy, width - cx, height - cy):
            raise ValueError(f"Use 0 <= inner < outer and a ring entirely inside the {width} x {height} picture")
        distance = np.hypot(x - cx, y - cy)
        mask = (distance >= inner) & (distance <= outer)
    else:
        raise ValueError("Use rect:LEFT,TOP,WIDTH,HEIGHT or ring:X,Y,INNER,OUTER")
    if not mask.any():
        raise ValueError(f"{text} misses the picture")
    return mask


def lab(rgb):
    c = np.asarray(rgb, np.float32) / 255
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    xyz = c @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]], np.float32)
    f = xyz / np.array([.9505, 1, 1.089], np.float32)
    f = np.where(f > .008856, np.cbrt(f), 7.787 * f + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def colour(text):
    value = text.lstrip("#")
    if not re.fullmatch(r"[0-9a-fA-F]{6}", value):
        raise ValueError("Write each tone as name=#RRGGBB and each ignored color as #RRGGBB")
    return [int(value[i:i + 2], 16) for i in (0, 2, 4)]


def shares(picture, mask, names, targets, reach):
    """Targets after the named tones are background. They leave the total instead of joining a tone."""
    distance = np.linalg.norm(lab(picture[mask])[:, None] - targets[None], axis=2)
    nearest, near = distance.argmin(axis=1), distance.min(axis=1) <= reach
    effect = ~(near & (nearest >= len(names)))
    if not effect.any():
        return dict({n: 0.0 for n in names}, other=0.0, counted=0.0)
    result = {n: round(100 * float((near & (nearest == i))[effect].mean()), 1) for i, n in enumerate(names)}
    result["other"] = round(100 * float((~near)[effect].mean()), 1)
    result["counted"] = round(100 * float(effect.mean()), 1)
    return result


def tones(args):
    names, colours = [], []
    for item in args.tone:
        name, _, value = item.partition("=")
        names.append(name)
        colours.append(colour(value))
    if len(set(names)) != len(names) or {"other", "counted", ""} & set(names):
        raise ValueError("Give each tone its own name, other than 'other' or 'counted'")
    targets = lab(np.array(colours + [colour(v) for v in args.ignore or []], np.float32))
    art = load(args.concept)
    report = dict(reach=args.reach, concept=shares(art, region(args.concept_region, art.shape), names, targets, args.reach),
                  samples=[])
    for number, path in selected(args.frames, args.frame or []):
        picture = load(path)
        found = shares(picture, region(args.film_region, picture.shape), names, targets, args.reach)
        report["samples"].append(dict(frame=number, **found))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    grid = commands.add_parser("seeds", help="Compare three casts and a new replay of the first as a PNG")
    grid.add_argument("takes", type=Path, nargs=4, help="Four folders in order A B C A-replay")
    grid.add_argument("--frame", type=int, action="append", required=True, help="Frame number to compare. Repeat for more")
    grid.add_argument("--width", type=int, default=384, help="Maximum width per image in pixels")
    grid.add_argument("--crop", type=int, nargs=4, metavar=("LEFT", "TOP", "WIDTH", "HEIGHT"),
                      help="Same crop in source pixels for every frame")
    grid.add_argument("-o", "--output", type=Path, required=True, help="New .png path")
    s = commands.add_parser("strip", help="Follow one part through the take as a contact strip")
    s.add_argument("frames", type=Path, help="Folder of numbered frames from a locked camera")
    s.add_argument("output", type=Path, help="New .png path")
    s.add_argument("--at", nargs=4, type=float, action="append", required=True, metavar=("FRAME", "X", "Y", "SIZE"),
                   help="Centre and size of the part at one frame, in pixels. Repeat. Add marks where it speeds up or slows")
    s.add_argument("--count", type=int, default=8)
    s.add_argument("--cell", type=int, default=240)
    t = commands.add_parser("tones", help="Share of each named colour in the concept and in the take")
    t.add_argument("concept", type=Path)
    t.add_argument("frames", type=Path)
    t.add_argument("--tone", action="append", required=True, help="name=#RRGGBB, sampled from the concept")
    t.add_argument("--concept-region", help="rect:LEFT,TOP,WIDTH,HEIGHT or ring:X,Y,INNER,OUTER in concept pixels")
    t.add_argument("--film-region", help="The matching region in frame pixels")
    t.add_argument("--frame", type=int, action="append", help="Only this frame number. Repeat for more")
    t.add_argument("--ignore", action="append", metavar="#RRGGBB", help="Background color to leave out of the total. Repeat for more")
    t.add_argument("--reach", type=float, default=14, help="Largest Lab distance that still counts as the tone")
    t.add_argument("-o", "--output", type=Path, help="Also write the report as JSON")
    args = parser.parse_args()
    try:
        if args.output and args.output.exists():
            raise ValueError("Choose a new output filename to keep the earlier take")
        if args.command == "seeds":
            seeds(args).save(args.output)
            print(args.output)
            return
        if args.command == "strip":
            if args.count < 2 or args.cell < 32:
                raise ValueError("Use a --count of at least 2 and a --cell of at least 32")
            sheet, chosen = strip(args)
            sheet.save(args.output)
            print(f"{args.output} (frames {', '.join(map(str, chosen))})")
            return
        report = tones(args)
        if args.output:
            args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print("concept ", report["concept"])
    for sample in report["samples"]:
        print(f"{sample['frame']:>7} ", {k: v for k, v in sample.items() if k != "frame"})


if __name__ == "__main__":
    main()
