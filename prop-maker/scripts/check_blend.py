"""Read-only topology check for a single prop created directly in Blender."""
import argparse
from math import ceil, isfinite, radians
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import _winding
from seam_uv import check_intersections
from surface import check_edges, check_surface


def missing_images(materials):
    """Check only file textures belonging to this selection, including node groups."""
    pending = [m.node_tree for m in materials if m and m.node_tree]
    seen, missing = set(), set()
    while pending:
        tree = pending.pop()
        if tree in seen:
            continue
        seen.add(tree)
        for node in tree.nodes:
            if node.type == "GROUP" and node.node_tree:
                pending.append(node.node_tree)
            image = getattr(node, "image", None)
            if image and image.source == "FILE" and not image.packed_file:
                path = Path(bpy.path.abspath(image.filepath, library=image.library))
                if not path.is_file():
                    missing.add(image.filepath or image.name)
    return sorted(missing)


def blocked_samples(body, leaf, axis, depth):
    """Probe through the leaf's central area against the fixed body in its rest pose."""
    if axis not in ("X", "Y", "Z") or not isfinite(depth) or depth <= 0:
        raise ValueError("Use one local axis X, Y or Z and a positive probe depth")
    normal = "XYZ".index(axis)
    u, v = [i for i in range(3) if i != normal]
    bounds = list(zip(*leaf.bound_box))
    lo, hi = Vector(tuple(map(min, bounds))), Vector(tuple(map(max, bounds)))
    offset = leaf.matrix_world.to_3x3().col[normal].normalized() * depth
    inverse = body.matrix_world.inverted()
    count = 0
    for x in (.2, .5, .8):
        for y in (.2, .5, .8):
            p = (lo + hi) * .5
            p[u], p[v] = lo[u] + x*(hi[u]-lo[u]), lo[v] + y*(hi[v]-lo[v])
            center = leaf.matrix_world @ p
            a = inverse @ (center-offset)
            b = inverse @ (center+offset)
            hit, _, _, _ = body.ray_cast(a, (b-a).normalized(), distance=(b-a).length)
            count += int(hit)
    return count


def swing_contact(body, leaf, axis, degrees):
    """Return the first sampled surface contact, rotating about the evaluated leaf origin."""
    if axis not in ("X","Y","Z") or not isfinite(degrees) or not 0 < abs(degrees) <= 360:
        raise ValueError("Use a local X, Y or Z axis and signed travel up to 360 degrees")
    def geometry(obj):
        mesh = obj.data
        mesh.calc_loop_triangles()
        return ([obj.matrix_world @ v.co for v in mesh.vertices],
                [tuple(t.vertices) for t in mesh.loop_triangles])

    fixed = BVHTree.FromPolygons(*geometry(body),all_triangles=True)
    points,faces = geometry(leaf)
    pivot = leaf.matrix_world.translation
    direction = leaf.matrix_world.to_3x3().col["XYZ".index(axis)].normalized()
    steps = ceil(abs(degrees))
    for i in range(steps+1):
        angle = degrees*i/steps
        rotation = Matrix.Rotation(radians(angle),3,direction)
        moved = [pivot + rotation @ (v-pivot) for v in points]
        if fixed.overlap(BVHTree.FromPolygons(moved,faces,all_triangles=True)):
            return angle
    return None


def audit(objects, body, moving=(), *, openings=(), swings=()):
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
    assembled, problems, materials = [], [], set()
    for name in names:
        obj = meshes[name].evaluated_get(graph)
        materials.update(slot.material for slot in obj.material_slots)
        mesh = obj.to_mesh()
        try:
            if not mesh.polygons or any(e.is_loose for e in mesh.edges):
                problems.append(f"{name}: empty mesh or loose edges")
                continue
            positions = [tuple(v.co) for v in mesh.vertices]
            faces = [tuple(f.vertices) for f in mesh.polygons]
            try:
                winding, shells = _winding(positions, faces)
            except ValueError as error:
                problems.append(f"{name}: {error}")
                continue
            if shells != 1:
                problems.append(f"{name}: {shells} separate shells. Rebuild the open boundaries.")
            if any(winding.values()):
                problems.append(f"{name}: inconsistent or inward face normals")
            try:
                check_surface(positions, faces, (), name)
                if shells == 1:
                    check_intersections(mesh)
            except ValueError as error:
                problems.append(str(error))
            assembled.append((name, [tuple(obj.matrix_world @ v.co) for v in mesh.vertices], faces))
        finally:
            obj.to_mesh_clear()
    # A split mesh can have thousands of contacts. Give one actionable example
    # per broken object before checking the interfaces of an intact assembly.
    for group in ([[part] for part in assembled] if problems else [assembled]):
        try:
            check_edges(group, tolerance=1e-7)
        except ValueError as error:
            problems.append(str(error))
    problems.extend(f"Missing texture: {path}" for path in missing_images(materials))
    for name, axis, depth in openings:
        if name not in moving:
            raise ValueError(f"{name}: --opening needs a leaf listed under --moving")
        blocked = blocked_samples(meshes[body].evaluated_get(graph), meshes[name].evaluated_get(graph),
                                  axis.upper(), float(depth))
        message = f"{name}: {blocked}/9 opening samples hit {body} along local {axis.upper()}"
        if blocked:
            problems.append(message)
        else:
            print(message)
    for name, axis, degrees in swings:
        if name not in moving:
            raise ValueError(f"{name}: --swing needs a part listed under --moving")
        angle = swing_contact(meshes[body].evaluated_get(graph),meshes[name].evaluated_get(graph),
                              axis.upper(),float(degrees))
        if angle is not None:
            problems.append(f"{name}: surface contact with {body} at {angle:g} degrees around {axis.upper()}")
        else:
            print(f"{name}: no sampled surface contact with {body} through {degrees} degrees around {axis.upper()}")
    if problems:
        raise ValueError("Prop audit failed\n" + "\n".join(problems))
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
    parser.add_argument("--opening", nargs=3, action="append", default=[], metavar=("LEAF","AXIS","DEPTH"),
                        help="Sample the body through a closed leaf, DEPTH Blender units each way")
    parser.add_argument("--swing", nargs=3, action="append", default=[], metavar=("PART","AXIS","DEGREES"),
                        help="Sample rotation around a local pivot axis against the body at most one degree apart")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    objects = (bpy.data.collections[args.collection].all_objects if args.collection
               else bpy.context.scene.objects)
    audit(objects, args.body, args.moving, openings=args.opening, swings=args.swing)
