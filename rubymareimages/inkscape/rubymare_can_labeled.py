
import bpy
import math
import os

# Clear scene
bpy.ops.wm.read_factory_settings(use_empty=True)

# === Parameters ===
can_radius = 0.033
can_height = 0.122
lid_thickness = 0.002
bevel_width = 0.0015
label_image_path = bpy.path.abspath("//label_for_blender.svg")  # Make sure it's in the same folder

# === Create Can Body ===
bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=can_radius, depth=can_height, location=(0, 0, can_height / 2))
can = bpy.context.active_object
can.name = "Can_Body"

# Apply bevel
bpy.ops.object.modifier_add(type='BEVEL')
can.modifiers["Bevel"].width = bevel_width
can.modifiers["Bevel"].segments = 5
bpy.ops.object.modifier_apply(modifier="Bevel")

# === Add Lid ===
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=can_radius * 0.99, depth=lid_thickness, location=(0, 0, can_height + lid_thickness / 2))
lid = bpy.context.active_object
lid.name = "Can_Lid"

# === Add Bottom ===
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=can_radius * 0.94, depth=lid_thickness * 2, location=(0, 0, lid_thickness))
bottom = bpy.context.active_object
bottom.name = "Can_Bottom"

# === Pop Tab ===
bpy.ops.mesh.primitive_torus_add(major_radius=0.006, minor_radius=0.0012, location=(0.012, 0, can_height + lid_thickness + 0.001))
tab_ring = bpy.context.active_object
tab_ring.name = "Tab_Ring"

bpy.ops.mesh.primitive_cube_add(size=0.004, location=(0.012, 0, can_height + lid_thickness + 0.001))
tab_connector = bpy.context.active_object
tab_connector.name = "Tab_Connector"
tab_connector.scale[0] = 0.5
tab_connector.scale[2] = 0.25

bpy.ops.object.select_all(action='DESELECT')
tab_ring.select_set(True)
tab_connector.select_set(True)
bpy.context.view_layer.objects.active = tab_ring
bpy.ops.object.join()
tab_ring.name = "Can_Tab"

# === Create Material for Can Body ===
mat = bpy.data.materials.new(name="Can_Label_Metal")
mat.use_nodes = True
nodes = mat.node_tree.nodes
links = mat.node_tree.links
bsdf = nodes.get("Principled BSDF")
bsdf.inputs["Metallic"].default_value = 1
bsdf.inputs["Roughness"].default_value = 0.25

# Add texture image
tex_image = nodes.new("ShaderNodeTexImage")
if os.path.exists(label_image_path):
    tex_image.image = bpy.data.images.load(label_image_path)
    links.new(tex_image.outputs["Color"], bsdf.inputs["Base Color"])

# Assign material to can
can.data.materials.append(mat)

# === UV Unwrap Can for Label ===
bpy.context.view_layer.objects.active = can
bpy.ops.object.select_all(action='DESELECT')
can.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.uv.cylinder_project(direction='VIEW_ON_EQUATOR', align='POLAR_ZX', scale_to_bounds=True)
bpy.ops.object.mode_set(mode='OBJECT')

# === Add Ground Plane ===
bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0))
ground = bpy.context.active_object
ground.name = "Studio_Background"

# === Add Light ===
light_data = bpy.data.lights.new(name="Key_Light", type='AREA')
light = bpy.data.objects.new(name="Key_Light", object_data=light_data)
bpy.context.collection.objects.link(light)
light.location = (0.2, -0.2, 0.4)
light.data.energy = 1000

# === Add Camera ===
cam_data = bpy.data.cameras.new("Camera")
cam = bpy.data.objects.new("Camera", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (0, -0.3, 0.15)
cam.rotation_euler = (1.2, 0, 0)
bpy.context.scene.camera = cam
