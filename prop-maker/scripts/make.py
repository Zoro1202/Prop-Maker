"""Build a trusted recipe with Blender 4.5+, or validate and draft using Python alone."""
import argparse
from contextlib import contextmanager
import json
import math
from pathlib import Path
import runpy
import struct
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parent / "assets"))
from geometry import Kit, bounds


def options():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recipe", type=Path, default=HERE.parent / "assets" / "printshop.py")
    parser.add_argument("--out", type=Path, help="A new directory, never an existing project folder")
    parser.add_argument("--size", type=int, choices=(1024, 2048, 4096), default=4096)
    parser.add_argument("--seed", type=int, default=47)
    parser.add_argument("--samples", type=int, default=10)
    parser.add_argument("--skip-render", action="store_true")
    parser.add_argument("--lang", choices=("en", "ko"), default="en", help="Offline catalog language")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--validate-only", action="store_true")
    mode.add_argument("--draft-obj", action="store_true",
                      help="Write editable OBJ and base-color MTL files without Blender or UV baking")
    argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
    args = parser.parse_args(argv)
    if args.samples < 1:
        parser.error("--samples must be positive")
    if not args.validate_only and args.out is None:
        parser.error("Set --out to a new directory")
    return args


def load_recipe(path):
    path = path.resolve(strict=True)
    sys.path.insert(1, str(path.parent))
    recipe = runpy.run_path(str(path))
    kit = recipe["build"]()
    if not isinstance(kit, Kit):
        raise TypeError("Recipe build() must return geometry.Kit")
    for palette in kit.palettes.values():
        for params in palette.values():
            src = params.get("swatch")
            if not src:
                continue
            def resolve(name):
                return str((path.parent / name).resolve(strict=True))
            params["swatch"] = ({k: resolve(v) for k, v in src.items()}
                                if isinstance(src, dict) else resolve(src))
    return kit


def world(point):
    """Unity +Y up, -Z front to Blender +Z up. Reverse the face loops as well."""
    x, y, z = point
    return Vector((-x, -z, y))


def pbr(name, directory):
    material = bpy.data.materials.new("M_" + name)
    if bpy.app.version < (5, 0, 0):
        material.use_nodes = True
    material.use_backface_culling = True
    nodes = material.node_tree.nodes
    link = material.node_tree.links.new
    bsdf = nodes.get("Principled BSDF")

    def texture(suffix, y):
        image = bpy.data.images.load(str(directory / f"{name}_{suffix}.png"), check_existing=True)
        if suffix != "BaseColor":
            image.colorspace_settings.name = "Non-Color"
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = image
        tex.location = (-965, y)
        tex.extension = "EXTEND"
        return tex.outputs["Color"]

    link(texture("BaseColor", 470), bsdf.inputs["Base Color"])
    split = nodes.new("ShaderNodeSeparateColor")
    split.location = (-570, 120)
    link(texture("ORM", 135), split.inputs["Color"])
    link(split.outputs["Green"], bsdf.inputs["Roughness"])
    link(split.outputs["Blue"], bsdf.inputs["Metallic"])
    normal = nodes.new("ShaderNodeNormalMap")
    normal.location = (-570, -240)
    link(texture("Normal", -230), normal.inputs["Color"])
    link(normal.outputs["Normal"], bsdf.inputs["Normal"])
    group = bpy.data.node_groups.get("glTF Material Output")
    if group is None:
        group = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
        group.interface.new_socket(name="Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    ao = nodes.new("ShaderNodeGroup")
    ao.node_tree = group
    ao.location = (-320, -395)
    link(split.outputs["Red"], ao.inputs["Occlusion"])
    return material


def create_mesh(name, part, material, tiles, size):
    mesh = bpy.data.meshes.new(name + "_Geo")
    mesh.from_pydata([world(p) for p in part.verts], [], [f[::-1] for f in part.faces])
    mesh.update()
    if mesh.validate(verbose=False):
        raise ValueError("Blender had to repair geometry in " + name)
    coords, smooth_edges = [], {}
    for index, face in enumerate(mesh.polygons):
        if face.area < 1e-11:
            raise ValueError(f"{name} has a degenerate polygon at {index}")
        x, y, w, h = tiles[part.mats[index]]
        for u, v in reversed(part.uv[index]):
            if not (-1e-6 <= u <= 1.000001 and -1e-6 <= v <= 1.000001):
                raise ValueError(f"UV outside its tile on {name} face {index}")
            coords.extend(((x+.5+u*(w-1))/size, 1-(y+.5+(1-v)*(h-1))/size))
        face.use_smooth = part.smooth[index]
        if face.use_smooth:
            for edge in face.edge_keys:
                smooth_edges.setdefault(edge, []).append(face.normal.copy())
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", coords)
    for edge in mesh.edges:
        edge.use_seam = edge.key in (part.seams or part.profile_seams)
        normals = smooth_edges.get(edge.key)
        if normals and (len(normals) != 2 or normals[0].dot(normals[1]) < .66):
            edge.use_edge_sharp = True
    # An n-gon anywhere in a mesh can suppress tangent export. Keep the quad strips.
    if any(len(p.vertices) > 4 for p in mesh.polygons):
        bm = bmesh.new()
        try:
            bm.from_mesh(mesh)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts)>4],
                                  ngon_method="BEAUTY")
            bm.to_mesh(mesh)
        finally:
            bm.free()
    mesh.update()
    mesh.calc_loop_triangles()
    if any(t.area < 1.e-12 for t in mesh.loop_triangles):
        raise ValueError("Zero-area triangle in " + name)
    if material is not None:
        mesh.materials.append(material)
    return mesh


def select(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.context.view_layer.update()


@contextmanager
def portable_fbx_paths():
    # Blender's Python FBX exporter writes both a relative path and a second
    # absolute copy even in RELATIVE mode. The temporary build folder is not
    # part of a distributable FBX.
    try:
        from io_scene_fbx import export_fbx_bin
    except ImportError:
        yield
        return
    original = getattr(export_fbx_bin, "_gen_vid_path", None)
    if original is None:
        yield
        return

    def reference(image, scene_data):
        _, relative = original(image, scene_data)
        location = Path(relative)
        if location.is_absolute() or location.parent != Path("../Textures"):
            raise ValueError("Expected a texture inside the package")
        return relative, relative

    export_fbx_bin._gen_vid_path = reference
    try:
        yield
    finally:
        export_fbx_bin._gen_vid_path = original


def export_fbx(objects, path):
    # Bake a change of basis once per shared mesh. Preserve object-space pivots.
    basis = Matrix.Rotation(-math.pi/2, 4, "X")
    originals = [(o, o.data, o.matrix_world.copy()) for o in objects]
    baked = {}
    try:
        for obj, data, xf in originals:
            if data not in baked:
                baked[data] = data.copy()
                baked[data].transform(basis)
                baked[data].update()
            obj.data = baked[data]
            obj.matrix_world = xf @ basis.transposed()
        select(objects)
        bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True, object_types={"MESH"},
            apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
            axis_forward="-Z", axis_up="Y", bake_space_transform=False,
            bake_anim=False, mesh_smooth_type="FACE", use_mesh_modifiers=False,
            use_triangles=False, use_tspace=True, path_mode="RELATIVE", embed_textures=False)
    finally:
        for obj, data, xf in originals:
            obj.data, obj.matrix_world = data, xf
        for tmp in baked.values():
            bpy.data.meshes.remove(tmp)
        bpy.context.view_layer.update()
    if not path.is_file() or path.stat().st_size < 256:
        raise ValueError(f"FBX export failed for {path.name}")
    if b".prop-build-" in path.read_bytes():
        raise ValueError(f"Temporary path in {path.name}")


def clear_objects():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for collection in list(bpy.data.collections):
        bpy.data.collections.remove(collection)


def instantiate(templates, collection, spec, prefix=""):
    angle = Matrix.Rotation(-math.radians(spec["yaw"]), 4, "Z")
    factor = spec["scale"]
    root = world(spec["p"])
    result = []
    for name, data, pivot in templates[spec["id"]]:
        obj = bpy.data.objects.new(prefix+name, data)
        collection.objects.link(obj)
        obj.location = root + angle @ (pivot * factor)
        obj.rotation_euler = angle.to_euler()
        obj.scale = (factor,)*3
        result.append(obj)
    bpy.context.view_layer.update()
    return result


def assemble(templates, row):
    collection = bpy.data.collections.new(row["id"])
    bpy.context.scene.collection.children.link(collection)
    if "items" not in row:
        spec = dict(id=row["id"], p=(0,0,0), yaw=0, scale=1)
        return instantiate(templates, collection, spec)
    result = []
    for j, spec in enumerate(row["items"]):
        result += instantiate(templates, collection, spec, f"{row['id'][:22]}_{j+1:03d}_")
    return result


def extent(objects):
    lo, hi = bounds(o.matrix_world @ Vector(p) for o in objects for p in o.bound_box)
    return Vector(lo), Vector(hi)


def export_board(templates, rows, key, dest, individual=False):
    clear_objects()
    result = []
    columns = min(6, math.ceil(math.sqrt(len(rows)*1.3)))
    offset_x, offset_y, deepest = 0., 0., 0.
    for index, row in enumerate(rows):
        if index and index % columns == 0:
            offset_x, offset_y = 0., deepest + .85
        group = assemble(templates, row)
        if individual:
            with portable_fbx_paths():
                export_fbx(group, dest / "Models" / (row["id"]+".fbx"))
        lo, hi = extent(group)
        shift = Vector((-offset_x-hi.x, -offset_y-hi.y, -lo.z))
        group[0].users_collection[0].instance_offset = shift
        for obj in group:
            obj.location += shift
        offset_x += hi.x-lo.x+.6
        deepest = max(deepest, offset_y + hi.y-lo.y)
        result += group
    select(result)
    glb = dest / "GLB" / (key+".glb")
    bpy.ops.export_scene.gltf(filepath=str(glb), use_selection=True, export_format="GLB",
        export_apply=False, export_animations=False, export_lights=False, export_cameras=False,
        export_vertex_color="NONE", export_tangents=True, export_normals=True,
        export_texcoords=True, export_yup=True, export_materials="EXPORT")
    with glb.open("rb") as file:
        magic, version, length, size, chunk = struct.unpack("<4sIII4s", file.read(20))
        doc = json.loads(file.read(size))
    if (magic, version, length, chunk) != (b"glTF", 2, glb.stat().st_size, b"JSON"):
        raise ValueError("Malformed GLB")
    if len(doc["nodes"]) != len(result) or len(doc["meshes"]) != len({o.data for o in result}):
        raise ValueError(f"Missing instance or duplicate geometry in {glb.name}")
    for mat in doc["materials"]:
        if not ("normalTexture" in mat and "occlusionTexture" in mat and
                "metallicRoughnessTexture" in mat["pbrMetallicRoughness"]):
            raise ValueError("Incomplete PBR channels in " + mat["name"])
    exported_vertices = {}
    for mesh in doc["meshes"]:
        positions = set()
        for p in mesh["primitives"]:
            if not {"TEXCOORD_0", "NORMAL", "TANGENT"} <= p["attributes"].keys():
                raise ValueError("Missing UV or tangent in " + mesh["name"])
            positions.add(p["attributes"]["POSITION"])
        # UV and normal splits can increase the actual GLB vertex count.
        exported_vertices[mesh["name"]] = sum(doc["accessors"][i]["count"] for i in positions)
    if individual:
        for row in rows:
            for part, (_, data, _) in zip(row["parts"], templates[row["id"]], strict=True):
                row["topology"][part]["glbVertices"] = exported_vertices[data.name]
    # Preserve the original PNG bytes for standalone .blend delivery. FBX and
    # Unity still use the external maps. A layout can reuse the packed images.
    for image in bpy.data.images:
        if image.source == "FILE" and image.filepath and not image.packed_file:
            filename = Path(image.filepath).name
            png = (dest / "Textures" / filename).read_bytes()
            image.filepath_raw = "//../Textures/" + filename
            image.pack(data=png, data_len=len(png))
    bpy.ops.object.select_all(action="DESELECT")
    lo, hi = extent(result)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != "VIEW_3D":
                continue
            view = area.spaces.active
            view.region_3d.view_distance = max(hi-lo)*1.42
            view.region_3d.view_location = (hi+lo)*.5
            view.region_3d.view_rotation = Vector((-.36,-1,-.55)).to_track_quat("-Z","Y")
            view.region_3d.view_perspective = "ORTHO"
            view.shading.color_type = "TEXTURE"
            view.overlay.show_floor = False
            view.overlay.show_axis_x = view.overlay.show_axis_y = False
    bpy.ops.wm.save_as_mainfile(filepath=str(dest / "Blender" / (key+".blend")),
                               compress=True, relative_remap=False)
    print(f"BOARD {key}: {len(result)} instances of {len(doc['meshes'])} meshes",flush=True)

def prepare_models(kit, manifest, args, temp):
    """Unwrap and bake each family once, using each shared mesh just once."""
    import seam_uv
    templates = {key: [] for key in kit.props}
    assets = {r["id"]:r for r in manifest["assets"]}
    for row in manifest["atlases"]:
        name = row["id"]
        palette = kit.palettes[name]
        if kit.unwrap:
            import rebake
            source, tiles = atlas.source_tiles(palette, args.size, args.seed)
        else:
            tiles = atlas.bake(name, palette, temp, args.size, args.seed)
            row["tiles"] = tiles
        shared = {}
        reports = []
        for prop in kit.props.values():
            if prop.family != name:
                continue
            for part in prop.parts:
                obj_name = prop.key if len(prop.parts)==1 else prop.key+"_"+part.name
                key = id(part.verts)
                if key not in shared:
                    shared[key] = create_mesh(obj_name, part, None, tiles, args.size)
                data = shared[key]
                templates[prop.key].append((obj_name, data, world(part.pivot)))
                reports.append((data,assets[prop.key]["topology"][part.name]))
        meshes = list(shared.values())
        for mesh in meshes:
            seam_uv.check_intersections(mesh)
        if kit.unwrap:
            if not meshes:
                raise ValueError(f"Unused UV family {name}")
            seam_uv.unfold(meshes, args.size)
            stats = seam_uv.inspect(meshes)
            for mesh,part in reports:
                part.update(stats[mesh])
            row.update(uvMode="seams", uvArea=round(sum(s["uvArea"] for s in stats.values()),6),
                       uvIslands=sum(s["uvIslands"] for s in stats.values()))
            print(f'UV {name} {row["uvIslands"]} islands, {row["uvArea"]:.1%} coverage',flush=True)
            seam_uv.diagram(meshes, row, temp)
            packed = rebake.transfer(meshes, source)
            atlas.write_packed(name, packed, temp)
            del source, packed
        material = pbr(name, temp / "Textures")
        for mesh in meshes:
            mesh.materials.append(material)
    return templates


@contextmanager
def new_output(dest):
    """Publish only a completed tree, without writing into an existing folder."""
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(f"Choose a new output path, already exists: {dest}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".prop-build-", dir=dest.parent) as folder:
        temp = Path(folder) / "pack"
        temp.mkdir()
        yield temp
        if dest.exists() or dest.is_symlink():
            raise FileExistsError(dest)
        temp.rename(dest)
    print("OK", dest, flush=True)


def build(args):
    kit = load_recipe(args.recipe)
    manifest = kit.manifest(args.size)
    print("RECIPE", kit.slug, len(kit.props), "assets", len(kit.clusters), "layouts", flush=True)
    if args.validate_only:
        print("Checked joints, closed shells, 3D edge overlaps and T-junctions.")
        print("Blender checks UV0 during export." if kit.unwrap else "Tile mode reuses UVs.")
        for row in manifest["assets"]:
            tiles = ", ".join(row["normalDetails"]) or "-"
            print(row["id"], row["size"], row["triangles"], "triangles | detail tiles", tiles)
            for name, info in row["topology"].items():
                source = " / shares " + info["sharedWith"] if "sharedWith" in info else ""
                joint = info.get("joint")
                if joint:
                    source += f' / {joint["type"]} at {row["pivots"][name]}'
                    if "axis" in joint:
                        source += f' along {joint["axis"]}'
                print(f'  {name}: {info["shells"]} closed shell(s), {info["patches"]} patches, '
                      f'{info["vertices"]} source vertices, {info["triangles"]} triangles{source}')
        return
    dest = args.out.absolute()
    if args.draft_obj:
        from draft_obj import write
        with new_output(dest) as temp:
            write(kit, temp)
        return
    if not bpy.app.background:
        raise RuntimeError("Run from a separate Blender --background process")
    if kit.slug.lower()=="layouts" and kit.clusters:
        raise ValueError("Use a slug other than layouts so the two boards have distinct names")
    with new_output(dest) as temp:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.context.scene.unit_settings.system = "METRIC"
        for child in ("Models", "Textures", "GLB", "Blender", "Previews"):
            (temp / child).mkdir()
        templates = prepare_models(kit, manifest, args, temp)
        export_board(templates, manifest["assets"], kit.slug, temp, individual=True)
        if kit.clusters:
            export_board(templates, kit.clusters, "Layouts", temp)
        if not args.skip_render:
            from portraits import render
            for row in manifest["assets"] + manifest["clusters"]:
                clear_objects()
                objects = assemble(templates, row)
                render(objects, world(row["view"]).normalized(), row,
                       temp / "Previews" / (row["id"]+".png"), args.samples)
        (temp / "Manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2, allow_nan=False)+"\n", encoding="utf-8")
        catalog.write(temp, manifest, language=args.lang)


if __name__ == "__main__":
    config = options()
    if not (config.validate_only or config.draft_obj):
        try:
            import bpy
        except ModuleNotFoundError as error:
            if error.name != "bpy":
                raise
            raise SystemExit("Run the full export with Blender --background --python make.py -- "
                             "or add --draft-obj to the Python command for an editable shape draft.")
        import bmesh
        from mathutils import Matrix, Vector
        import atlas
        import catalog
    build(config)
