"""Lay out every frame of a take, count how long its light stays, compare casts, check colours and follow one part."""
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


def frames(args):
    """Every picture between two frames, one block per take, in reading order. This is where a pop or a stall shows."""
    if args.output.suffix.lower() not in (".png", ".jpg") or args.width < 64 or args.columns < 1:
        raise ValueError("Choose a .png or .jpg output, a --width of at least 64 and at least one column")
    labels = args.label or [folder.resolve().name for folder in args.takes]
    if len(labels) != len(args.takes):
        raise ValueError("Give one --label per take, or none")
    blocks, source = [], None
    for folder in args.takes:
        block = []
        for number, path in span(folder, args):
            with Image.open(path) as image:
                source = source or image.size
                if image.size != source:
                    raise ValueError(f"Expected {source}, found {image.size} in {path}")
                left, top, width, height = args.crop or (0, 0, *source)
                if min(left, top) < 0 or min(width, height) < 1 or left + width > source[0] or top + height > source[1]:
                    raise ValueError(f"Keep the crop inside the {source[0]} x {source[1]} frames")
                w = min(args.width, width)
                part = image.convert("RGB").crop((left, top, left + width, top + height))
                block.append((number - args.zero, part.resize((w, max(1, round(w * height / width))), Image.LANCZOS)))
        blocks.append(block)
    w, h = blocks[0][0][1].size
    columns = min(args.columns, len(blocks[0]))
    tall = math.ceil(len(blocks[0]) / columns) * (h + 4) + 20
    sheet = Image.new("RGB", (columns * (w + 4) - 4, len(blocks) * tall), "#18191c")
    draw = ImageDraw.Draw(sheet)
    for i, (label, block) in enumerate(zip(labels, blocks)):
        draw.text((4, i * tall + 4), label, fill="white")
        for j, (number, picture) in enumerate(block):
            x, y = (j % columns) * (w + 4), i * tall + 20 + (j // columns) * (h + 4)
            sheet.paste(picture, (x, y))
            draw.text((x + 5, y + 4), str(number), fill="white", stroke_width=1, stroke_fill="black")
    return sheet


def light(args):
    """How much of each picture is bright, above the quietest one. Down to a tenth of the peak it still counts as light."""
    report = []
    for folder in args.takes:
        shown = []
        for number, path in span(folder, args):
            picture = load(path)
            bright = picture[region(args.region, picture.shape)] @ np.array([.299, .587, .114], np.float32) >= args.level
            shown.append((number - args.zero, 100 * float(bright.mean())))
        rest = min(share for _, share in shown)
        shown = [(number, share - rest) for number, share in shown]
        peak = max(share for _, share in shown)
        lit = [number for number, share in shown if peak and share >= .1 * peak]
        report.append(dict(take=str(folder), first=lit[0] if lit else None, last=lit[-1] if lit else None, lit=len(lit),
                           strong=sum(bool(peak) and share >= .5 * peak for _, share in shown), peak=round(peak, 2),
                           shares={number: round(share, 2) for number, share in shown}))
    return report


def span(folder, args):
    if args.first > args.last:
        raise ValueError("Put --first before --last")
    return selected(folder, range(args.first, args.last + 1))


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
    every = commands.add_parser("frames", help="Lay out every picture between two frames, one block per take")
    lamp = commands.add_parser("light", help="Count for how many frames the light of each take is on screen")
    for command in (every, lamp):
        command.add_argument("takes", type=Path, nargs="+", help="Folders of numbered frames, the earlier version first")
        command.add_argument("--first", type=int, required=True, help="First frame number")
        command.add_argument("--last", type=int, required=True, help="Last frame number")
        command.add_argument("--zero", type=int, default=0, help="Frame number to count from, such as the start of the attack")
    every.add_argument("--label", action="append", help="Name of a take. Repeat, one per take")
    every.add_argument("--columns", type=int, default=7)
    every.add_argument("--width", type=int, default=360, help="Maximum width per image in pixels")
    every.add_argument("--crop", type=int, nargs=4, metavar=("LEFT", "TOP", "WIDTH", "HEIGHT"),
                       help="Same crop in source pixels for every frame")
    every.add_argument("-o", "--output", type=Path, required=True, help="New .png or .jpg path")
    lamp.add_argument("--region", help="rect:LEFT,TOP,WIDTH,HEIGHT or ring:X,Y,INNER,OUTER in frame pixels")
    lamp.add_argument("--level", type=float, default=170, help="Brightness from 0 to 255 that counts as light")
    lamp.add_argument("-o", "--output", type=Path, help="Also write the report as JSON")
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
        if args.command in ("seeds", "frames"):
            (seeds if args.command == "seeds" else frames)(args).save(args.output)
            print(args.output)
            return
        if args.command == "light":
            report = light(args)
            if args.output:
                args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
            for take in report:
                print(f"{take['take']}: light on {take['lit']} frames, from {take['first']} to {take['last']}, "
                      f"{take['strong']} of them at half its peak or more")
                print("  ", " ".join(f"{number}:{share:g}" for number, share in take["shares"].items()))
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
