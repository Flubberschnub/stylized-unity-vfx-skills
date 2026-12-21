"""Sculpt a 3D smoke or dust sequence in Blender: lumps rise, holes tunnel through them, pieces separate.

blender --background --factory-startup --python-exit-code 1 --python smoke_sequence.py -- OUTPUT_FOLDER [options]

Writes an editable .blend, an FBX holding one mesh per step, side and top previews, and a JSON record."""
import argparse
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
import openvdb
from mathutils import Vector


def arguments():
    parser = argparse.ArgumentParser(prog="smoke_sequence.py", description="3D smoke sequence")
    parser.add_argument("folder", type=Path)
    parser.add_argument("--name", default="Smoke")
    parser.add_argument("--steps", type=int, default=12, help="Distinct shapes (4-48)")
    parser.add_argument("--form", choices=("plume", "roll"), default="plume", help="Rising cloud, or a low roll that travels along +X")
    parser.add_argument("--triangles", type=int, default=1800, help="Budget per step")
    parser.add_argument("--lobes", type=int, default=26)
    parser.add_argument("--rise", type=float, default=1.0)
    parser.add_argument("--spread", type=float, default=1.0)
    parser.add_argument("--open-at", type=float, default=.3, help="Share of life when the first holes open")
    parser.add_argument("--grid", type=int, default=96)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--no-preview", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if not 4 <= args.steps <= 48 or args.triangles < 100 or not 40 <= args.grid <= 192 or args.lobes < 3 \
            or not 0 <= args.open_at < .95 or min(args.rise, args.spread) <= 0:
        parser.error("Check steps, triangles, grid, lobes, --open-at, rise and spread")
    if (args.folder / f"{args.name}.blend").exists():
        parser.error("That folder already holds this sequence. Choose a new folder to keep the earlier take")
    return args


def noise(rng, grid, size):
    f = np.fft.fftfreq(grid) * grid
    square = f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2
    data = np.fft.ifftn(np.fft.fftn(rng.standard_normal((grid,) * 3)) * np.exp(-square / size ** 2)).real
    return (data / data.std()).astype(np.float32)


def smooth_min(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


class Cloud:
    def __init__(self, args):
        rng = np.random.default_rng(args.seed)
        self.args, self.half = args, 2.0
        axis = np.linspace(-self.half, self.half, args.grid, dtype=np.float32)
        self.x, self.y, self.z = np.meshgrid(axis, axis, axis + self.half - .12, indexing="ij")
        self.size = float(axis[1] - axis[0])
        self.broad, self.lumps = noise(rng, args.grid, 5), noise(rng, args.grid, 10)
        n = args.lobes
        # Spread the lobes over a dome with the golden angle, then break the symmetry.
        order = (np.arange(n) + .5) / n
        self.turn = np.arange(n) * 2.39996 + rng.normal(0, .35, n)
        self.up = np.clip(1.02 * (1 - order) + rng.normal(0, .07, n), .04, 1)
        self.out = np.sqrt(np.clip(1 - self.up ** 2, .02, 1)) * rng.uniform(.75, 1.2, n)
        self.bulk = rng.uniform(.2, .4, n) * (1.12 - .3 * order)
        self.lift, self.late = rng.uniform(.65, 1.3, n), rng.uniform(0, .2, n)
        self.lean = rng.uniform(-.16, .16, 2)

    def ball(self, x, y, z, r):
        return np.sqrt((self.x - x) ** 2 + (self.y - y) ** 2 + (self.z - z) ** 2) - r

    def distance(self, t):
        a = self.args
        pace = 1 - (1 - t) ** 2.4
        if a.form == "roll":
            # A low bank, long across the direction of travel and tallest behind its front.
            front, size = -.8 + 1.35 * pace * a.spread, .24 + .13 * pace
            middle = .2 + .16 * pace * a.rise
            across = np.clip(self.y / (1.25 * a.spread), -1, 1)
            field = np.sqrt((self.x - front + .35 * across ** 2) ** 2 + (self.z - middle) ** 2
                            + (np.maximum(0, np.abs(self.y) - 1.1 * a.spread)) ** 2) - size
        else:
            size, middle = .3 + .36 * pace, .34 + (.32 * pace + .5 * t) * a.rise
            field = self.ball(self.lean[0] * t, self.lean[1] * t, middle, size)
        for i in range(a.lobes):
            own = float(np.clip((t - self.late[i]) / (1 - self.late[i]), 0, 1))
            grow = .5 + .62 * (1 - (1 - own) ** 2.4)
            r = self.bulk[i] * grow * (1.1 - .25 * t)
            if a.form == "roll":
                y = (2 * ((i * .618) % 1) - 1) * 1.2 * a.spread
                x = front - .35 * (y / (1.25 * a.spread)) ** 2 + size * .95 * math.cos(self.turn[i] - 2.6 * t)
                z = middle + size * .95 * abs(math.sin(self.turn[i] - 2.6 * t)) * self.lift[i] * a.rise
                r *= .8
            else:
                wide = size * (1.02 + .5 * t * self.lift[i])
                angle = self.turn[i] + .3 * t
                x, y = (math.cos(angle) * self.out[i] * wide * a.spread, math.sin(angle) * self.out[i] * wide * a.spread)
                z = middle + (self.up[i] * 1.15 - .28) * wide * (1 + .25 * t * a.rise)
            field = smooth_min(self.ball(x, y, z, r), field, .05)
        shift = round(t * a.grid * .1)
        field += .022 * np.roll(self.lumps, shift, 2)
        # The holes climb more slowly than the cloud, so they cut new places instead of riding along.
        caves = .62 * np.roll(self.broad, shift // 2, 2) + .66 * np.roll(self.lumps, -shift, 0)
        open_ = max(0.0, (t - a.open_at) / (1 - a.open_at))
        cut = (caves - (1.95 - 2.35 * open_ ** .75)) * .13
        if open_ > 0:
            field = -smooth_min(-field, -cut, .03)
        # Shrink what is left piece by piece. The sequence should not end on a solid cloud.
        field += .085 * max(0.0, (t - .78) / .22) ** 1.5
        return np.maximum(field, .015 - self.z)


def mesh_of(cloud, t, name, budget):
    field = openvdb.FloatGrid(1.0)
    field.copyFromArray(cloud.distance(t).astype(np.float32))
    points, triangles, quads = field.convertToPolygons(isovalue=0.0, adaptivity=0.0)
    if not len(points):
        return None
    points = points * cloud.size + np.array([-cloud.half, -cloud.half, -.12])
    data = bpy.data.meshes.new(name)
    data.from_pydata(points.tolist(), [], [[int(i) for i in f] for f in (*triangles, *quads)])
    item = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(item)
    work = bmesh.new()
    work.from_mesh(data)
    bmesh.ops.recalc_face_normals(work, faces=work.faces)
    # Crumbs cost triangles and read as noise. Keep pieces that are visible at playing distance.
    unseen, crumbs = set(work.verts), []
    while unseen:
        stack, island = [unseen.pop()], []
        while stack:
            v = stack.pop()
            island.append(v)
            for e in v.link_edges:
                other = e.other_vert(v)
                if other in unseen:
                    unseen.remove(other)
                    stack.append(other)
        if len(island) < 40:
            crumbs += island
    bmesh.ops.delete(work, geom=crumbs, context="VERTS")
    work.to_mesh(data)
    work.free()
    if not data.polygons:
        bpy.data.objects.remove(item)
        return None
    bpy.context.view_layer.objects.active = item
    relax = item.modifiers.new("Round", "SMOOTH")
    relax.factor, relax.iterations = .5, 2
    data.calc_loop_triangles()
    reduce = item.modifiers.new("Budget", "DECIMATE")
    reduce.ratio = min(1.0, budget / max(1, len(data.loop_triangles)))
    for modifier in ("Round", "Budget"):
        with bpy.context.temp_override(object=item, active_object=item, selected_objects=[item]):
            bpy.ops.object.modifier_apply(modifier=modifier)
    item.data.shade_smooth()
    return item


def pieces(data):
    work = bmesh.new()
    work.from_mesh(data)
    unseen, total = set(work.verts), 0
    while unseen:
        total += 1
        stack = [unseen.pop()]
        while stack:
            for e in stack.pop().link_edges:
                for v in e.verts:
                    if v in unseen:
                        unseen.remove(v)
                        stack.append(v)
    # Closed surfaces: holes through the mass = pieces - (V - E + F) / 2
    tunnels = total - (len(work.verts) - len(work.edges) + len(work.faces)) // 2
    work.free()
    return total, max(0, tunnels)


def toon(name, dark, middle, light):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    nodes.clear()
    chain = [nodes.new(kind) for kind in ("ShaderNodeBsdfDiffuse", "ShaderNodeShaderToRGB", "ShaderNodeValToRGB",
                                           "ShaderNodeEmission", "ShaderNodeOutputMaterial")]
    for a, b in zip(chain, chain[1:]):
        links.new(a.outputs[0], b.inputs[0])
    ramp = chain[2].color_ramp
    ramp.interpolation = "CONSTANT"
    ramp.elements[0].color = dark
    ramp.elements[1].position, ramp.elements[1].color = .42, light
    ramp.elements.new(.12).color = middle
    return material


def stage():
    scene = bpy.context.scene
    floor = toon("Preview floor", (.018, .022, .03, 1), (.022, .027, .036, 1), (.03, .036, .047, 1))
    bpy.ops.mesh.primitive_plane_add(size=60)
    bpy.context.object.name = "Preview floor"
    bpy.context.object.data.materials.append(floor)
    sun = bpy.data.objects.new("Preview sun", bpy.data.lights.new("Preview sun", "SUN"))
    sun.data.energy, sun.rotation_euler = 3.2, (math.radians(46), 0, math.radians(38))
    camera = bpy.data.objects.new("Preview camera", bpy.data.cameras.new("Preview camera"))
    camera.data.lens = 50
    scene.collection.objects.link(sun)
    scene.collection.objects.link(camera)
    scene.camera = camera
    scene.world = bpy.data.worlds.new("Preview")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.02, .026, .036, 1)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = scene.render.resolution_y = 256
    scene.view_settings.view_transform = "Standard"
    return camera


def board(camera, items, path):
    scene, shots = bpy.context.scene, []
    for position in ((0, -6.4, 1.7), (0, -2.9, 6.0)):
        camera.location = position
        camera.rotation_euler = (Vector((0, 0, 1.0)) - Vector(position)).to_track_quat("-Z", "Y").to_euler()
        row = []
        for item in items:
            for other in items:
                other.hide_render = other is not item
            scene.render.filepath = str(path.with_name("_shot.png"))
            bpy.ops.render.render(write_still=True)
            image = bpy.data.images.load(scene.render.filepath)
            image.colorspace_settings.name = "Non-Color"
            row.append(np.array(image.pixels[:], np.float32).reshape(256, 256, 4))
            bpy.data.images.remove(image)
        shots.append(np.concatenate(row, 1))
    path.with_name("_shot.png").unlink()
    picture = np.concatenate(shots[::-1], 0)
    sheet = bpy.data.images.new("Sheet", picture.shape[1], picture.shape[0])
    sheet.colorspace_settings.name = "Non-Color"
    sheet.pixels[:] = picture.ravel()
    sheet.filepath_raw, sheet.file_format = str(path), "PNG"
    sheet.save()
    for item in items:
        item.hide_render = False


def main():
    args = arguments()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    args.folder.mkdir(parents=True, exist_ok=True)
    cloud, items, record = Cloud(args), [], []
    material = toon("Smoke", (.05, .028, .035, 1), (.16, .1, .1, 1), (.42, .31, .26, 1))
    for i in range(args.steps):
        item = mesh_of(cloud, i / (args.steps - 1), f"{args.name}_{i:02d}", args.triangles)
        if item is None:
            break
        item.data.materials.append(material)
        item.data.calc_loop_triangles()
        islands, tunnels = pieces(item.data)
        record.append(dict(step=i, triangles=len(item.data.loop_triangles), pieces=islands, holes_through=tunnels))
        items.append(item)
    if len(items) < 4:
        raise SystemExit("The cloud vanished too early. Lower --open-at or raise the grid")
    for item in items:
        item.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(args.folder / f"{args.name}.fbx"), use_selection=True, object_types={"MESH"},
                             apply_scale_options="FBX_SCALE_UNITS", mesh_smooth_type="OFF", bake_anim=False,
                             axis_forward="-Z", axis_up="Y", bake_space_transform=True)
    if not args.no_preview:
        board(stage(), items, args.folder / f"{args.name}_preview.png")
    bpy.ops.wm.save_as_mainfile(filepath=str(args.folder / f"{args.name}.blend"))
    report = dict(seed=args.seed, form=args.form, steps=len(items), asked_steps=args.steps, samples=record)
    (args.folder / f"{args.name}.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("SMOKE", json.dumps(report))


main()
