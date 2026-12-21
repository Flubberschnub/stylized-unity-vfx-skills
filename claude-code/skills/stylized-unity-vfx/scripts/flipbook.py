"""Draw packed VFX flipbook sheets, or estimate how many different cells an existing sheet holds.

Packing: red = mass, green = hot edge or inner light, blue = detached pieces. Cells run left to right,
top row first. Import as linear data (sRGB off), Clamp, with mipmaps only if the minified cells stay clean."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Field:
    """Tiling noise that also loops in time, so a held sheet has no seam in either."""

    def __init__(self, rng, width, height, long, tall, steps=1):
        shape = (max(1, steps), height, width)
        f = [np.fft.fftfreq(n) * n for n in shape]
        spectrum = np.exp(-((f[2][None, None] / long) ** 2 + (f[1][None, :, None] / tall) ** 2
                            + (f[0][:, None, None] / 2.2) ** 2))
        data = np.fft.ifftn(np.fft.fftn(rng.standard_normal(shape)) * spectrum).real
        self.data = ((data - data.mean()) / data.std()).astype(np.float32)

    def at(self, step, shift=0.0):
        frame = self.data[step % len(self.data)]
        return np.roll(frame, round(shift * frame.shape[1]), axis=1)


def shards(shape, parts):
    """Sharp lozenges. Each part is x, y, length, thickness, turn in cell units."""
    height, width = shape
    out = np.zeros(shape, bool)
    for x, y, length, thick, turn in parts:
        if length < .002 or thick < .002:
            continue
        x0, x1 = int((x - length) * width) - 1, int((x + length) * width) + 2
        y0, y1 = int((y - length) * height) - 1, int((y + length) * height) + 2
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(width, x1), min(height, y1)
        if x0 >= x1 or y0 >= y1:
            continue
        v, u = np.mgrid[y0:y1, x0:x1]
        dx, dy = u / width - x, v / height - y
        c, s = np.cos(turn), np.sin(turn)
        out[y0:y1, x0:x1] |= np.abs(dx * c + dy * s) / length + np.abs(dy * c - dx * s) / thick < 1
    return out


def hold(rng, count, width, height):
    """Looping surface of a sustained beam or stream: long sliding shapes with darker cuts."""
    slow, quick = Field(rng, width, height, 5, 11, count), Field(rng, width, height, 13, 26, count)
    for k in range(count):
        t = k / count
        a, b = slow.at(k, t), quick.at(k, 2 * t)
        body = a * .8 + b * .45
        mass = body > .62
        light = (body > 1.15) | ((b > 1.55) & (a > -.2))
        chips = (quick.at(k, 3 * t + .4) > 2.05) & ~mass
        yield mass, light & ~chips, chips


def contact(rng, count, width, height):
    """Blades that open fast from the bottom edge, fold over, then tear into strips. For ends and impacts."""
    x = np.arange(width)[None] / width
    v = 1 - (np.arange(height)[:, None] + .5) / height
    tear, cut = Field(rng, width, height, 12, 7), Field(rng, width, height, 9, 4)
    n = 12
    place = (np.arange(n) + rng.uniform(-.42, .42, n)) / n
    size, speed, phase = rng.uniform(.3, 1, n) ** .8, rng.uniform(.6, 1.4, n), rng.uniform(0, 1, n)
    lean, near, far = rng.normal(0, .07, n), rng.uniform(.012, .03, n), rng.uniform(.035, .085, n)
    for k in range(count):
        t = k / max(1, count - 1)
        rough = tear.at(0, t * .35)
        mass, light = np.zeros((height, width), bool), np.zeros((height, width), bool)
        reach = np.zeros(width)
        for i in range(n):
            # Each blade keeps its own clock, so the crown never pulses as one shape.
            beat = (t * 2.2 * speed[i] + phase[i] * .4) % 1 if t < .62 else min(1, .5 + (t - .62) * 1.5)
            tall = .92 * size[i] * ease(0, .2, beat) * (1 - .7 * ease(.45, 1, beat)) * ease(0, .05, t + .02)
            if tall < .03:
                continue
            q = v / tall
            spine = place[i] + (lean[i] * (1 + 2 * beat)) * q ** 2 + .012 * rough
            away = (x - spine + .5) % 1 - .5
            taper = np.clip(1 - q, 0, 1)
            left, right = near[i] * taper, far[i] * taper ** 1.5
            blade = (q < 1) & (away > -left) & (away < right)
            # Light sits on one side and in a torn inner cut. It is not an outline.
            glow = blade & ((away < -.35 * left) | ((cut.at(0, t * .5 + phase[i]) > 1.25) & (q < .75)))
            light = (light & ~blade) | glow
            mass |= blade
            reach = np.maximum(reach, tall * (np.abs(away[-1]) < far[i]))
        gone = rough * .5 + v * 1.15 - 2.9 + 3.6 * ease(.5, 1, t) > 0
        mass &= ~gone
        pieces = (rough > 1.45) & (v > reach * .8) & (v < reach + .2) & (reach > 0) & (t > .08) & ~mass
        if k == count - 1:
            mass, pieces = np.zeros_like(mass), np.zeros_like(pieces)
        yield mass, light & mass, pieces


def release(rng, count, width, height):
    """One-shot breakup: holes travel along the body, islands detach, shrink and drift at their own pace."""
    fine, wide = Field(rng, width * 2, height, 22, 13), Field(rng, width * 2, height, 46, 26)
    y = (np.arange(height)[:, None] + .5) / height * 2 - 1
    x = np.arange(width)[None] / width
    n = 130
    home, side = rng.uniform(.02, .98, n), rng.uniform(.12, .88, n)
    length, thick = rng.uniform(.012, .05, n), rng.uniform(.02, .06, n)
    pull, rise = rng.uniform(.15, .5, n), rng.normal(0, .12, n)
    life, turn = rng.uniform(.16, .46, n), rng.normal(0, .3, n)
    for k in range(count):
        t = k / max(1, count - 1)
        a, b = fine.at(0, -t * .13)[:, :width], wide.at(0, -t * .3)[:, :width]
        front = -.42 + 1.95 * t
        keep = (x - front) * 3 + .62 * (a * .62 + b * .4) - .3 * np.abs(y) ** 3
        mass = (keep > 0) & (np.abs(y) < .8 + .08 * a)
        parts = []
        for i in range(n):
            age = t - (home[i] + .42) / 1.95
            if 0 <= age < life[i]:
                left = (1 - age / life[i]) ** .7
                parts.append((home[i] - pull[i] * (1 - np.exp(-3 * age)), side[i] + rise[i] * age,
                              length[i] * left, thick[i] * left, turn[i]))
        loose = shards((height, width), parts) & ~mass
        if k == count - 1:
            mass, loose = np.zeros_like(mass), np.zeros_like(loose)
        yield mass, mass & (keep < .42), loose


def pressure(rng, count, width, height):
    """One dust wave. The rim rushes outward, opens unevenly and sheds thin wisps."""
    x = (np.arange(width)[None] + .5) * 2 / width - 1
    y = (np.arange(height)[:, None] + .5) * 2 / height - 1
    radius, angle = np.hypot(x, y), np.arctan2(y, x)

    # Integer harmonics join across the angle seam. Keep the same lobes as the front travels.
    def lobes(*frequencies):
        return sum(np.sin(angle * n + rng.uniform(0, 2 * np.pi)) for n in frequencies) / len(frequencies)

    warp, weight = lobes(3, 5, 9), lobes(4, 7, 13)
    curl, tear, grain = lobes(8, 15, 19), lobes(14, 27, 35), lobes(41, 57, 73)
    for k in range(count):
        t = k / (count - 1)
        travel = 1 - (1 - t) ** 2
        front = (.21 + .64 * travel) * (1 + .04 * warp + .017 * curl)
        depth = (front - radius) / (.05 + .085 * travel)
        # A thin leading edge folds into thicker, torn pockets on the inside.
        fold = np.sin(depth * 11 + 4 * curl + 3 * t * weight + tear)
        shape = depth + .10 * curl + .07 * tear + .035 * grain
        opening = ease(.1, 1, t)
        density = .58 + .43 * weight + .23 * tear + .17 * fold + .12 * grain - .82 * opening
        mass = (shape > .18 * opening) & (shape < density)
        light = mass & (shape < .11 + .18 * opening) & (curl + weight > .1)
        # Low-coverage strands lag the crest. Only their local tips curl back.
        tail = shape - .38 * weight - t * .22
        brush = np.sin(14 * tail + 3 * curl + .6 * grain)
        loose = (shape > .26) & (tail < 1.4) & ~mass
        loose &= (.44 * brush + .6 * tear + .32 * grain + .22 * curl - .22 * tail >
                  .32 + .60 * opening + .27 * (1 - travel))
        if k == count - 1:
            mass, light, loose = [np.zeros_like(mass) for _ in range(3)]
        yield mass, light, loose


KINDS = {"hold": hold, "contact": contact, "release": release, "pressure": pressure}


def tint(cell, colours):
    data = np.asarray(cell, np.float32) / 255
    out = np.full(data.shape[:2] + (3,), 14, np.float32)
    for i in range(3):
        out = out * (1 - data[..., i:i + 1]) + np.array(colours[i], np.float32) * data[..., i:i + 1]
    return Image.fromarray(out.round().astype(np.uint8))


def cells_of(sheet, columns, rows, count):
    w, h = sheet.width // columns, sheet.height // rows
    return [sheet.crop(((k % columns) * w, (k // columns) * h, (k % columns + 1) * w, (k // columns + 1) * h))
            for k in range(count)]


def inspect(cells, loop):
    """Changes are relative to the larger drawing, so a small accent is judged like a large mass."""
    small = [np.asarray(c.resize((96, max(1, round(96 * c.height / c.width))), Image.BOX), np.float32) / 255 for c in cells]
    cover = [float(s.max(axis=2).mean()) for s in small]

    def change(a, b):
        top = float(np.maximum(small[a], small[b]).sum())
        return 0.0 if top < 1e-3 else float(np.abs(small[a] - small[b]).sum()) / top

    steps = [change(i, i + 1) for i in range(len(small) - 1)]
    # A held pose or a return to an earlier drawing (A, B, A) only counts once.
    distinct = []
    for i, c in enumerate(cover):
        if c > 5e-4 and all(change(j, i) > .08 for j in distinct):
            distinct.append(i)
    edge = max(float(np.concatenate([np.asarray(c, np.float32)[[0, -1]].max(axis=(1, 2)),
                                     np.asarray(c, np.float32)[:, [0, -1]].max(axis=(0, 2))]).max()) for c in cells)
    report = dict(cells=len(cells), distinct_drawings=len(distinct), repeated_steps=sum(s < .005 for s in steps),
                  median_change_pct=round(100 * float(np.median(steps)), 1) if steps else 0.0,
                  empty_last_cell=cover[-1] < 5e-4, touches_cell_edge=edge > 8)
    if loop and len(cells) > 2:
        seam = change(len(small) - 1, 0)
        report["loop_seam_change_pct"] = round(100 * seam, 1)
        report["loop_seam_ok"] = seam <= 1.6 * float(np.median(steps)) + .02
    return report


def preview(cells, path, colours):
    chosen = [cells[round(i * (len(cells) - 1) / 7)] for i in range(8)] if len(cells) > 8 else cells
    w = 240
    h = max(1, round(w * cells[0].height / cells[0].width))
    board = Image.new("RGB", (w * len(chosen), h * 2), (14, 14, 18))
    for i, cell in enumerate(chosen):
        board.paste(cell.resize((w, h), Image.LANCZOS), (i * w, 0))
        board.paste(tint(cell, colours).resize((w, h), Image.LANCZOS), (i * w, h))
        ImageDraw.Draw(board).text((i * w + 4, 3), str(cells.index(cell)), fill="white")
    board.save(path)


def hexes(text):
    values = [v.lstrip("#") for v in text.split(",")]
    if len(values) != 3:
        raise argparse.ArgumentTypeError("Give three colours: mass,light,pieces")
    try:
        return [[int(v[i:i + 2], 16) for i in (0, 2, 4)] for v in values]
    except ValueError as error:
        raise argparse.ArgumentTypeError("Write colours as #RRGGBB") from error


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, function in KINDS.items():
        c = commands.add_parser(name, help=function.__doc__)
        c.add_argument("output", type=Path, help="New .png path. Also writes a preview and a JSON record")
        c.add_argument("--count", type=int, default={"hold": 96, "contact": 80, "release": 48, "pressure": 12}[name])
        c.add_argument("--columns", type=int, default=4 if name == "pressure" else 8)
        c.add_argument("--cell", type=int, nargs=2, default=(256, 256 if name == "pressure" else 128), metavar=("W", "H"))
        c.add_argument("--gutter", type=int, default=2, help="Empty pixels at the cell border (0 for a tiling hold)")
        c.add_argument("--seed", type=int, default=1)
        tint_default = "#998F83,#DACDBF,#736D66" if name == "pressure" else "#1E6EEB,#EAFBFF,#8FDCFF"
        c.add_argument("--tint", type=hexes, default=hexes(tint_default), help="Preview only: mass,light,pieces")
    c = commands.add_parser("check", help="Estimate the distinct cells in any sheet, including a bought one")
    c.add_argument("sheet", type=Path)
    c.add_argument("--columns", type=int, required=True)
    c.add_argument("--rows", type=int, required=True)
    c.add_argument("--count", type=int, help="Used cells, if the last row is short")
    c.add_argument("--loop", action="store_true", help="Also compare the last cell with the first")
    args = parser.parse_args()
    try:
        if args.command == "check":
            with Image.open(args.sheet) as image:
                # Show transparent drawings by their alpha. A packed pack may keep coverage in another file.
                picture = image.convert("RGBA")
            flat = Image.new("RGBA", picture.size, (0, 0, 0, 255))
            flat.alpha_composite(picture)
            total = args.columns * args.rows
            count = total if args.count is None else args.count
            if (min(args.columns, args.rows) < 1 or not 2 <= count <= total
                    or picture.width % args.columns or picture.height % args.rows):
                raise ValueError("Check the grid and the used cell count")
            print(json.dumps(inspect(cells_of(flat.convert("RGB"), args.columns, args.rows, count), args.loop), indent=2))
            return
        w, h = args.cell
        if args.count < 4 or args.columns < 1 or min(w, h) < 32 or not 0 <= args.gutter < min(w, h) // 4:
            raise ValueError("Check the count, columns, cell size and gutter")
        rows = -(-args.count // args.columns)
        if args.output.suffix.lower() != ".png" or args.output.exists():
            raise ValueError("Choose a new .png filename to keep the earlier sheet")
        if max(args.columns * w, rows * h) > 8192:
            raise ValueError("That sheet is over 8192 pixels. Use smaller cells or fewer frames")
        big = (w * 2, h * 2)
        sheet = Image.new("RGB", (args.columns * w, rows * h))
        cells = []
        for k, masks in enumerate(KINDS[args.command](np.random.default_rng(args.seed), args.count, *big)):
            data = np.stack([np.broadcast_to(m, (big[1], big[0])) for m in masks], -1).astype(np.uint8) * 255
            cell = Image.fromarray(data).resize((w, h), Image.BOX)
            if args.gutter:
                clean = Image.new("RGB", (w, h))
                g = args.gutter
                clean.paste(cell.crop((g, g, w - g, h - g)), (g, g))
                cell = clean
            cells.append(cell)
            sheet.paste(cell, ((k % args.columns) * w, (k // args.columns) * h))
        sheet.save(args.output)
        preview(cells, args.output.with_name(args.output.stem + "_preview.png"), args.tint)
        record = dict(kind=args.command, seed=args.seed, columns=args.columns, rows=rows, count=args.count,
                      cell=[w, h], gutter=args.gutter, channels=dict(r="mass", g="light", b="pieces"),
                      loop=args.command == "hold", **inspect(cells, args.command == "hold"))
        args.output.with_suffix(".json").write_text(json.dumps(record, indent=2), encoding="utf-8")
        print(json.dumps(record))
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    sys.exit(main())
