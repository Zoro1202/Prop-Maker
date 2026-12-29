"""Read-only topology check for a single prop created directly in Blender."""
import argparse
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import _winding
from seam_uv import check_intersections
from surface import check_edges, check_surface


def audit(objects, body, moving=()):
    """Compare the evaluated meshes with the planned body and moving objects."""
    names = [body, *moving]
    if len(names) != len(set(names)):
        raise ValueError("List the fixed body and each moving object exactly once")
    meshes = {}
    for obj in objects:
        if obj.instance_type != "NONE" or obj.type in {"CURVE", "SURFACE", "FONT", "META", "CURVES"}:
            raise ValueError(f"{obj.name}: realize instances and convert geometry in an audit copy")
        if obj.type == "MESH":
            meshes[obj.name] = obj
    missing = sorted(set(names)-meshes.keys())
    extra = sorted(meshes.keys()-set(names))
    if missing or extra:
        raise ValueError(f"Missing meshes {missing}. Unplanned meshes {extra}. "
                         "Connect fixed features to the body through shared loops.")
    graph = bpy.context.evaluated_depsgraph_get()
    assembled = []
    for name in names:
        obj = meshes[name].evaluated_get(graph)
        mesh = obj.to_mesh()
        try:
            if not mesh.polygons or any(e.is_loose for e in mesh.edges):
                raise ValueError(f"{name}: empty mesh or loose edges")
            positions = [tuple(v.co) for v in mesh.vertices]
            faces = [tuple(f.vertices) for f in mesh.polygons]
            winding, shells = _winding(positions, faces)
            if shells != 1:
                raise ValueError(f"{name}: {shells} separate shells. Rebuild the open boundaries.")
            if any(winding.values()):
                raise ValueError(f"{name}: inconsistent or inward face normals")
            check_surface(positions, faces, (), name)
            check_intersections(mesh)
            assembled.append((name, [tuple(obj.matrix_world @ v.co) for v in mesh.vertices], faces))
        finally:
            obj.to_mesh_clear()
    check_edges(assembled, tolerance=1e-7)
    for name, vertices, faces in assembled:
        role = "fixed" if name == body else "moving"
        print(f"{name} ({role}) | 1 connected shell | {len(vertices)} vertices | "
              f"{sum(len(f)-2 for f in faces)} triangles")
    print(f"PASS {len(names)} planned mesh(es), no overlapping edges in the current pose")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collection", help="Limit the audit to one prop collection and its children")
    parser.add_argument("--body", required=True, help="Name of the fixed mesh")
    parser.add_argument("--moving", nargs="+", default=[], help="Names of independently moving meshes")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    objects = (bpy.data.collections[args.collection].all_objects if args.collection
               else bpy.context.scene.objects)
    audit(objects, args.body, args.moving)
