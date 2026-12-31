"""The three pictures the globe needs besides the cities: the room that shines in the glass, the
wood of the base, and the shadow on the table.

    pip install bpy && python scripts/cities/surroundings.py
"""
import math
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / "public" / "textures"
sys.path.insert(0, str(HERE))
from kit import TAU, lin  # noqa: E402

# the outline of the wooden base: radius and height, from the brass collar down
BASE = [(0.80, -0.585), (0.905, -0.585), (0.945, -0.61), (0.958, -0.65), (0.94, -0.695), (0.915, -0.735), (0.915, -0.80),
        (0.945, -0.875), (1.0, -0.93), (1.05, -0.96), (1.072, -0.995), (1.068, -1.035), (1.045, -1.05)]


def fresh(samples: int, w: int, h: int):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 5
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.view_settings.view_transform = "Raw"
    settings = scene.render.image_settings
    settings.file_format, settings.color_mode, settings.color_depth = "OPEN_EXR", "RGB", "16"
    return scene


def paint(color, rough=0.8, glow=0.0):
    m = bpy.data.materials.new("paint")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = rough
    if glow:
        b.inputs["Emission Color"].default_value = lin(color)
        b.inputs["Emission Strength"].default_value = glow
    return m


def add(name, verts, faces, material, smooth=False):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(material)
    for f in mesh.polygons:
        f.use_smooth = smooth
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(thing)
    return thing


def box(x0, y0, z0, x1, y1, z1, material):
    verts = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    return add("box", verts, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], material)


def turned(name, profile, material, seg=96):
    verts = [(r * math.cos(TAU * i / seg), r * math.sin(TAU * i / seg), z) for r, z in profile for i in range(seg)]
    faces = [(j * seg + i, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg, j * seg + (i + 1) % seg)
             for j in range(len(profile) - 1) for i in range(seg)]
    return add(name, verts, faces, material, True)


def camera(place, turn, **settings):
    cam = bpy.data.cameras.new("camera")
    thing = bpy.data.objects.new("camera", cam)
    bpy.context.scene.collection.objects.link(thing)
    bpy.context.scene.camera = thing
    thing.location, thing.rotation_euler = place, turn
    for key, value in settings.items():
        setattr(cam, key, value)


def render() -> np.ndarray:
    """Render and hand back the picture as numbers, bottom row first."""
    scene = bpy.context.scene
    with tempfile.TemporaryDirectory() as tmp:
        scene.render.filepath = f"{tmp}/picture.exr"
        bpy.ops.render.render(write_still=True)
        image = bpy.data.images.load(scene.render.filepath)
        image.colorspace_settings.name = "Non-Color"
        w, h = image.size
        pixels = np.empty(w * h * 4, np.float32)
        image.pixels.foreach_get(pixels)
    return pixels.reshape(h, w, 4)[..., :3]


def save(name, rgb: np.ndarray, quality: int):
    h, w = rgb.shape[:2]
    image = bpy.data.images.new(name, w, h)
    image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(np.dstack([rgb, np.ones((h, w))]).astype(np.float32).ravel())
    image.filepath_raw = str(OUT / f"{name}.webp")
    image.file_format = "WEBP"
    image.save(quality=quality)
    print(name, (OUT / f"{name}.webp").stat().st_size // 1024, "KB")


def room():
    """A room seen all around from the globe's place in it. Its windows are what shines in the glass."""
    fresh(48, 1024, 512)
    wall, frame, floor = paint("#D8D2C8"), paint("#F4F1EA", 0.5), paint("#7A5A3E", 0.5)
    box(-4, -4, -1.2, 4, 4, -1.1, floor)
    box(-4, -4, 2.6, 4, 4, 2.7, paint("#EFECE6"))
    for x0, y0, x1, y1 in ((-4, 3.9, 4, 4), (-4, -4, -3.9, 4), (3.9, -4, 4, 4), (-4, -4, 4, -3.9)):
        box(x0, y0, -1.2, x1, y1, 2.6, wall)

    def window(x, y, turn, w, h, z, sky, across, up):
        place = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z")
        parts = [(-w / 2, 0.0, 0, w / 2, 0.02, h, sky)]
        parts += [(-w / 2 - 0.08 + i * w / across, -0.05, -0.08, -w / 2 + i * w / across, 0.04, h + 0.08, frame) for i in range(across + 1)]
        parts += [(-w / 2 - 0.08, -0.05, -0.08 + j * h / up, w / 2, 0.04, j * h / up, frame) for j in range(up + 1)]
        for part in parts:
            thing = box(*part)
            thing.matrix_world = place @ thing.matrix_world

    window(-3.86, -1.5, math.pi / 2, 2.6, 2.3, -0.1, paint("#DCE9F7", 1, 17), 3, 2)
    window(2.4, -3.86, math.pi, 1.3, 1.9, 0.2, paint("#E8EEF5", 1, 7), 2, 2)
    box(-1.6, 3.5, -1.1, 1.4, 3.88, 1.3, paint("#6B4A34", 0.6))
    for i in range(12):
        book = ("#B3473B", "#2F5D77", "#D9A441", "#5B7F4C", "#8A5A83")[i % 5]
        box(-1.5 + i * 0.24, 3.44, 0.2, -1.33 + i * 0.24, 3.6, 0.75 + 0.1 * (i % 3), paint(book))
    camera((0, 0, 0), (math.pi / 2, 0, 0), type="PANO", panorama_type="EQUIRECTANGULAR")
    # brightness on a log scale, so eight bits can hold a window 40 times brighter than the walls
    light = np.clip(render(), 0, 40)
    save("room", np.log2(1 + light * 12) / np.log2(1 + 40 * 12), 92)


def wood():
    """The grain of the turned base, unrolled: around it left to right, down its curve bottom to top."""
    scene = fresh(4, 64, 64)
    seg, along = 256, [0.0]
    for a, b in zip(BASE, BASE[1:]):
        along.append(along[-1] + math.dist(a, b))
    verts = [(r * math.sin(TAU * i / seg), r * math.cos(TAU * i / seg), z) for r, z in BASE for i in range(seg + 1)]
    row = seg + 1
    faces = [(j * row + i, j * row + i + 1, (j + 1) * row + i + 1, (j + 1) * row + i) for j in range(len(BASE) - 1) for i in range(seg)]
    material = paint("#808080")
    base = add("base", verts, faces, material)
    uv = base.data.uv_layers.new(name="uv")
    for loop in base.data.loops:
        j, i = divmod(loop.vertex_index, row)
        uv.data[loop.index].uv = (i / seg, along[j] / along[-1])
    tree = material.node_tree
    node = lambda kind, **values: [n := tree.nodes.new(kind), [n.inputs[k].__setattr__("default_value", v) for k, v in values.items()]][0]
    where = node("ShaderNodeTexCoord")
    stretch = node("ShaderNodeMapping", Scale=(0.5, 2.4, 8.5))
    grain = node("ShaderNodeTexNoise", Scale=3.4, Detail=10, Distortion=1.1)
    pores = node("ShaderNodeTexNoise", Scale=26, Detail=6)
    tint = node("ShaderNodeValToRGB")
    stops = tint.color_ramp.elements
    stops[0].position, stops[0].color = 0.28, lin("#24130A")
    stops[1].position, stops[1].color = 0.74, lin("#8E5732")
    stops.new(0.5).color = lin("#5B321C")
    both = node("ShaderNodeMixRGB")
    both.blend_type = "MULTIPLY"
    both.inputs[0].default_value = 0.35
    for a, b in ((where.outputs["Object"], stretch.inputs[0]), (stretch.outputs[0], grain.inputs["Vector"]), (stretch.outputs[0], pores.inputs["Vector"]),
                 (grain.outputs[0], tint.inputs[0]), (tint.outputs[0], both.inputs[1]), (pores.outputs[0], both.inputs[2]),
                 (both.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])):
        tree.links.new(a, b)
    target = bpy.data.images.new("wood", 2048, 256)
    slot = node("ShaderNodeTexImage")
    slot.image = target
    tree.nodes.active = slot
    bpy.context.view_layer.objects.active = base
    base.select_set(True)
    scene.render.engine = "CYCLES"
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=4)
    target.filepath_raw, target.file_format = str(OUT / "wood.webp"), "WEBP"
    target.save(quality=86)
    print("wood", (OUT / "wood.webp").stat().st_size // 1024, "KB")


def shadow():
    """How much light the globe takes from the table, seen from straight above."""
    scene = fresh(128, 512, 512)
    base = turned("base", BASE + [(0, -1.05)], paint("#6A4228"))
    # the ball lets most of the light through: a light veil, not a solid
    veil = bpy.data.materials.new("veil")
    veil.use_nodes = True
    tree = veil.node_tree
    tree.nodes.clear()
    clear = tree.nodes.new("ShaderNodeBsdfTransparent")
    clear.inputs[0].default_value = (0.72, 0.72, 0.72, 1)
    tree.links.new(clear.outputs[0], tree.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    ball = turned("ball", [(1.035 * math.sin(q * math.pi / 48), -1.035 * math.cos(q * math.pi / 48)) for q in range(49)], veil)
    base.visible_camera = ball.visible_camera = False
    cloth = paint("#808080", 1)
    cloth.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0
    add("table", [(-30, -30, -1.05), (30, -30, -1.05), (30, 30, -1.05), (-30, 30, -1.05)], [(0, 1, 2, 3)], cloth)
    scene.world = bpy.data.worlds.new("world")
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes["Background"]
    sky.inputs[0].default_value, sky.inputs[1].default_value = (1, 1, 1, 1), 0.62
    lamp = bpy.data.lights.new("sun", "AREA")
    lamp.size, lamp.energy = 2.6, 430
    sun = bpy.data.objects.new("sun", lamp)
    scene.collection.objects.link(sun)
    sun.location = (5.2, 5.6, 6.6)
    sun.rotation_euler = (Vector((0, 0, -1)) - sun.location).to_track_quat("-Z", "Y").to_euler()
    sun.visible_camera = False
    camera((0, 0, 6), (0, 0, math.pi), type="ORTHO", ortho_scale=7)
    with_globe = render().mean(-1)
    base.hide_render = ball.hide_render = True
    without = render().mean(-1)
    dark = 1 - np.clip(with_globe / np.maximum(without, 1e-4), 0, 1)
    y, x = np.mgrid[0:512, 0:512]
    fade = np.clip((1 - np.hypot(x - 255.5, y - 255.5) / 256) / 0.35, 0, 1)
    dark = np.clip(dark * fade * fade * (3 - 2 * fade), 0, 1) ** 0.8
    save("shadow", np.repeat(dark[..., None], 3, -1), 90)


if __name__ == "__main__":
    room()
    wood()
    shadow()
