"""Turn the miniatures into web models.

    pip install bpy && npm install && python scripts/cities/export.py delhi mumbai   (or no names, for all)

Each city is scaled to stand inside a ball of radius 1. The soft shading in its corners is worked
out here, once, and stored with the paint, so the browser only has to add the sun.
"""
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import bpy  # first: it brings bmesh and mathutils with it
import bmesh  # noqa: I001

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
from kit import lin  # noqa: E402
from places import PLACES  # noqa: E402

FLOOR = -0.44  # height of the ground inside the ball
LIGHTS = [lin("#FFE9B8"), lin("#FFC14A")]  # paint that glows when the smog is thick
WATER = [lin(c) for c in ("#3C7C88", "#6F8577", "#2F7F92", "#5E7F78", "#3F8C8E", "#2F86A0", "#3F8C82", "#3E8C96", "#3E7F86")]
near = lambda a, b, gap: all(abs(p - q) < gap for p, q in zip(a[:3], b[:3]))


def fit(bm, radius):
    """Scale the city to the ball and pull in anything that would poke through the glass."""
    for v in bm.verts:
        v.co *= 0.895 / radius
        v.co.z += FLOOR
        if v.co.length > 0.985 and v.co.z < FLOOR + 0.03:  # the rim of the ground follows the curve
            r = math.hypot(v.co.x, v.co.y)
            pull = math.sqrt(max(1e-6, 0.985**2 - v.co.z**2)) / r
            v.co.x *= pull
            v.co.y *= pull
        elif v.co.length > 0.978:
            v.co *= 0.978 / v.co.length


def build(name: str) -> bpy.types.Object:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model, radius = PLACES[name]()
    fit(model.bm, radius)
    # short edges give the baked shading corners to live on
    for _ in range(5):
        long = [e for e in model.bm.edges if e.calc_length() > 0.085]
        if not long:
            break
        bmesh.ops.subdivide_edges(model.bm, edges=long, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(model.bm, faces=model.bm.faces[:], quad_method="BEAUTY")
    mesh = bpy.data.meshes.new(name)
    model.bm.to_mesh(mesh)
    city = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(city)
    bpy.context.view_layer.objects.active = city
    city.select_set(True)
    return city


def shade(mesh):
    """Bake how much sky each corner sees, then pack paint, shading, metal, water and lamps together."""
    material = bpy.data.materials.new("paint")
    material.use_nodes = True
    mesh.materials.append(material)
    sky = mesh.color_attributes.new("sky", "BYTE_COLOR", "CORNER")
    mesh.color_attributes.active_color = sky
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 48
    scene.world = bpy.data.worlds.new("world")
    scene.world.light_settings.distance = 0.42
    bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")

    n = len(mesh.loops)
    seen, paint = [0.0] * (n * 4), [0.0] * (n * 4)
    mesh.color_attributes["sky"].data.foreach_get("color_srgb", seen)
    mesh.color_attributes["paint"].data.foreach_get("color", paint)
    flat = [False] * n
    for face in mesh.polygons:
        if face.normal.z > 0.9:
            for i in face.loop_indices:
                flat[i] = True

    color, flags = [], []
    for i in range(n):
        *rgb, a = paint[i * 4 : i * 4 + 4]
        color += [max(c, 0) ** (1 / 2.2) for c in rgb] + [seen[i * 4]]
        water = flat[i] and any(near(rgb, w, 0.004) for w in WATER)
        lamp = any(near(rgb, c, 0.01) for c in LIGHTS)
        flags += [min(1, max(0, 1 - a)), 0.5 if water else 1.0 if lamp else 0.0]
    final = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    uv = mesh.uv_layers.new(name="flags")
    final.data.foreach_set("color", color)
    uv.data.foreach_set("uv", flags)
    for old in ("sky", "paint"):
        mesh.color_attributes.remove(mesh.color_attributes[old])
    mesh.color_attributes.active_color = mesh.color_attributes["Color"]
    mesh.color_attributes.render_color_index = 0


def save(city, name: str):
    city.rotation_euler = (0, 0, math.pi)  # the front faces the viewer
    bpy.ops.object.transform_apply(rotation=True)
    with tempfile.TemporaryDirectory() as tmp:
        raw = f"{tmp}/{name}.glb"
        bpy.ops.export_scene.gltf(
            filepath=raw, export_format="GLB", use_selection=True, export_materials="PLACEHOLDER", export_normals=True,
            export_texcoords=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_yup=True,
        )
        out = ROOT / "public" / "models" / f"{name}.glb"
        subprocess.run(["npx", "gltfpack", "-i", raw, "-o", str(out), "-cc", "-kn", "-kv", "-vp", "13", "-vn", "7", "-vc", "8", "-vt", "4"],
                       check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
    print(f"{name}: {len(city.data.polygons)} triangles, {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    for name in sys.argv[1:] or PLACES:
        city = build(name)
        shade(city.data)
        save(city, name)
