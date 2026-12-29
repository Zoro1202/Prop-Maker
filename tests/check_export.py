"""Run under Blender 4.5+ with -- PATH_TO_PRINTSHOP_OUTPUT. Read-only."""
import json
from pathlib import Path
import shutil
import struct
import sys
import tempfile

import bpy
import bmesh

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"prop-maker"/"scripts"))
import seam_uv

root = Path(sys.argv[-1]).resolve()
doc = json.loads((root/"Manifest.json").read_text(encoding="utf-8"))
row = doc["atlases"][0]
assert row["uvMode"] == "seams"
assert (root/"UV"/(row["id"]+".svg")).is_file()
bpy.ops.wm.open_mainfile(filepath=str(root/"Blender"/"printshop.blend"))
objects = list(bpy.context.scene.objects)
meshes = list(dict.fromkeys(o.data for o in objects))
assert len(objects) == 9 and len(meshes) == 6
assert len({o.data for o in objects if "Wheel" in o.name}) == 1
for mesh in meshes:
    mesh.calc_loop_triangles()
    assert len(mesh.uv_layers)==1 and mesh.uv_layers[0].name=="UVMap"
    assert len(mesh.materials)==1 and sum(e.use_seam for e in mesh.edges)>0
    bm = bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(v.is_manifold for v in bm.verts)
    connected = [next(iter(bm.verts))]
    seen = set(connected)
    for v in connected:
        for e in v.link_edges:
            other = e.other_vert(v)
            if other not in seen:
                seen.add(other)
                connected.append(other)
    assert len(seen)==len(bm.verts) and bm.calc_volume(signed=True)>0, mesh.name
    bm.free()

marks = {mesh:sum(e.use_seam for e in mesh.edges) for mesh in meshes}
report = seam_uv.inspect(meshes)
assert all(marks[m]==data["seamEdges"] for m,data in report.items())
assert abs(sum(data["uvArea"] for data in report.values())-row["uvArea"])<.000002
assert sum(data["uvIslands"] for data in report.values())==row["uvIslands"]
for pack in ("printshop","Layouts"):
    with (root/"GLB"/(pack+".glb")).open("rb") as f:
        length = struct.unpack("<4sIII4s",f.read(20))[3]
        glb = json.loads(f.read(length))
    for model in glb["meshes"]:
        for prim in model["primitives"]:
            attrs = prim["attributes"]
            assert {"TEXCOORD_0","NORMAL","TANGENT"}<=attrs.keys() and "TEXCOORD_1" not in attrs
    if pack == "printshop":
        by_node = {node["name"]: glb["meshes"][node["mesh"]] for node in glb["nodes"]}
        for asset in doc["assets"]:
            for part, stats in asset["topology"].items():
                name = asset["id"] if len(asset["parts"]) == 1 else asset["id"]+"_"+part
                primitives = by_node[name]["primitives"]
                assert len(primitives) == 1
                position = primitives[0]["attributes"]["POSITION"]
                assert stats["glbVertices"] == glb["accessors"][position]["count"], name
print(f'PASS {len(meshes)} connected meshes, {row["uvIslands"]} UV islands, {row["uvArea"]:.1%} coverage')

# A recipient may receive only the editable Blender file.
with tempfile.TemporaryDirectory() as tmp:
    standalone = Path(tmp)/"only"
    standalone.mkdir()
    for pack in ("printshop", "Layouts"):
        target = standalone/(pack+".blend")
        shutil.copyfile(root/"Blender"/target.name, target)
        bpy.ops.wm.open_mainfile(filepath=str(target))
        images = [i for i in bpy.data.images if i.source=="FILE" and i.filepath]
        assert len(images)==3
        for image in images:
            assert image.filepath.startswith("//")
            assert not Path(bpy.path.abspath(image.filepath)).is_file()
            assert image.packed_file, image.name
            assert image.packed_file.data == (root/"Textures"/Path(image.filepath).name).read_bytes()
            assert tuple(image.size) == (row["size"],row["size"])
        print(f"PASS {pack} reopens with all three PBR images embedded")
