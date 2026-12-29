"""Neutral studio previews for the prop and layout library, independent of the deliverable scenes."""
import bpy
from mathutils import Vector
import numpy as np


def framed(objects, eye, rotation, aspect):
    # Fit to projected vertices so long diagonal props occupy their thumbnail.
    points = []
    for obj in objects:
        data = np.empty(3*len(obj.data.vertices), dtype=np.float32)
        obj.data.vertices.foreach_get("co", data)
        matrix = np.asarray(obj.matrix_world)
        points.append(data.reshape(-1,3) @ matrix[:3,:3].T + matrix[:3,3])
    vertices = np.vstack(points)
    axes = np.array([rotation.col[0], rotation.col[1], eye])
    projected = vertices @ axes.T
    low, high = projected.min(axis=0), projected.max(axis=0)
    center = Vector(((high+low)*.5) @ axes)
    width, height, depth = high-low
    return center, max(width, height*aspect)*1.13, max(width,height,depth), vertices[:,2].min()


def light(name, center, offset, color, scale, energy, radius):
    data = bpy.data.lights.new(name, "AREA")
    data.shape = "DISK"
    data.energy = energy*scale**2
    data.size = radius*scale
    data.color = color
    obj = bpy.data.objects.new(name, data)
    obj.location = center+Vector(offset)*scale
    obj.rotation_euler = (center-obj.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(obj)


def panel(location, normal, size, tint):
    bpy.ops.mesh.primitive_plane_add(size=size, location=location)
    obj = bpy.context.object
    obj.rotation_euler = Vector(normal).to_track_quat("Z", "Y").to_euler()
    obj.visible_shadow = False
    material = bpy.data.materials.get(tint)
    if not material:
        color = (.116,.161,.184) if tint == "Floor" else (.083,.116,.133)
        material = bpy.data.materials.new(tint)
        if bpy.app.version < (5, 0, 0):
            material.use_nodes = True
        bsdf = material.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (*color,1)
        bsdf.inputs["Roughness"].default_value = .88
    obj.data.materials.append(material)


def render(objects, eye, row, output, samples):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.cycles.adaptive_threshold = .065
    scene.view_settings.view_transform = "Khronos PBR Neutral"
    scene.view_settings.exposure = -1.19
    if not scene.world:
        scene.world = bpy.data.worlds.new("Studio")
    if bpy.app.version < (5, 0, 0):
        scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (.66,.78,.99,1)
    bg.inputs["Strength"].default_value = .52
    width, height = (1520,1100) if "items" in row else (1080,960)
    data = bpy.data.cameras.new("Studio")
    camera = bpy.data.objects.new("Camera", data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.rotation_euler = (-eye).to_track_quat("-Z","Y").to_euler()
    center, width_world, span, bottom = framed(objects, eye, camera.rotation_euler.to_matrix(), width/height)
    data.type = "ORTHO"
    data.ortho_scale = width_world
    data.clip_start = max(.00001, span*.0001)
    data.clip_end = max(5.,span*40)
    camera.location = center+eye*span*3.3
    if eye.z > .045:
        panel((center.x,center.y,bottom-.0001), (0,0,1), span*90, "Floor")
        if row["mount"] == "wall" and eye.y > 0:
            panel((center.x,-.0006,center.z), (0,1,0), span*60, "Backdrop")
    else:
        panel(center-eye*span*.81, eye, span*25, "Backdrop")
    scale = max(.02,span*.49)
    light("Rim",center,(2.1,-3.1,4.9),(1,.90,.76),scale,720,4)
    light("Fill",center,(-3.7,.8,3.1),(.74,.87,1),scale,458,3.6)
    light("Softbox",center,(.42,4.1,4.42),(1,.95,.87),scale,830,3.4)
    light("Edge",center,(4,1.4,.82),(.82,.93,1),scale,202,2.6)
    if eye.z < 0:
        light("Lower fill",center,(1.1,2.8,-3.61),(.84,.92,1),scale,415,3.2)
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    # Images shared outside the authoring folder must not expose the .blend path.
    scene.render.use_stamp_filename = False
    scene.render.use_stamp_note = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 25
    scene.render.filepath = str(output)
    bpy.ops.render.render(write_still=True)
    if not output.is_file():
        raise RuntimeError(f"Missing preview {output.name}")
