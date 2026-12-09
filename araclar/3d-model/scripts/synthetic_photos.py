"""Render a textured ceramic mug from 60 views at three elevations for Object Capture."""
import bpy
import math
import os
import sys
from mathutils import Vector

out = sys.argv[sys.argv.index('--') + 1]
os.makedirs(out, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

ceramic = bpy.data.materials.new('Benekli turkuaz seramik')
ceramic.use_nodes = True
nodes = ceramic.node_tree.nodes
links = ceramic.node_tree.links
bsdf = nodes.get('Principled BSDF')
bsdf.inputs['Roughness'].default_value = .3
noise = nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value = 52
noise.inputs['Detail'].default_value = 3
ramp = nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = (.015, .17, .2, 1)
ramp.color_ramp.elements[1].color = (.16, .61, .58, 1)
links.new(noise.outputs['Fac'], ramp.inputs[0])
links.new(ramp.outputs[0], bsdf.inputs['Base Color'])

cream = bpy.data.materials.new('Krem çizgiler')
cream.use_nodes = True
cream.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (.88, .69, .37, 1)

# Closed profile: outer wall, rolled lip, inner wall, inside base, underside.
profile = [(.0, .0), (.048, .0), (.053, .006), (.056, .13),
           (.054, .137), (.047, .137), (.045, .129), (.043, .012), (.0, .012)]
segments = 64
verts = [(r * math.cos(2 * math.pi * i / segments),
          r * math.sin(2 * math.pi * i / segments), z)
         for r, z in profile for i in range(segments)]
faces = []
for j in range(len(profile) - 1):
    for i in range(segments):
        a = j * segments + i
        b = j * segments + (i + 1) % segments
        faces.append((a, b, b + segments, a + segments))
mesh = bpy.data.meshes.new('Fincan gövdesi')
mesh.from_pydata(verts, [], faces)
mesh.update()
cup = bpy.data.objects.new('Dokulu kupa', mesh)
bpy.context.collection.objects.link(cup)
cup.data.materials.append(ceramic)
for poly in cup.data.polygons:
    poly.use_smooth = True

bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=12,
    location=(.09, 0, .077), rotation=(math.pi / 2, 0, 0),
    major_radius=.04, minor_radius=.009)
bpy.context.object.name = 'Kulp'
bpy.context.object.data.materials.append(ceramic)
for z in (.025, .035, .105, .115):
    bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=6,
        location=(0, 0, z), major_radius=.054, minor_radius=.0009)
    bpy.context.object.data.materials.append(cream)

floor_mat = bpy.data.materials.new('Mat gri fon')
floor_mat.diffuse_color = (.55, .56, .56, 1)
bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, -.003))
bpy.context.object.data.materials.append(floor_mat)
world = bpy.data.worlds.new('Yumuşak stüdyo')
bpy.context.scene.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (.8, .8, .8, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = .5
for pos, power, size in [((.35, -.3, .5), 15, .4), ((-.3, .2, .4), 8, .3)]:
    data = bpy.data.lights.new('Softbox', 'AREA')
    data.energy = power
    data.size = size
    light = bpy.data.objects.new('Softbox', data)
    bpy.context.collection.objects.link(light)
    light.location = pos
    light.rotation_euler = (Vector((0, 0, .075)) - light.location).to_track_quat('-Z', 'Y').to_euler()

camera_data = bpy.data.cameras.new('Kamera')
camera = bpy.data.objects.new('Kamera', camera_data)
bpy.context.collection.objects.link(camera)
bpy.context.scene.camera = camera
camera_data.type = 'PERSP'
camera_data.lens = 55
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 4
scene.render.resolution_x = 960
scene.render.resolution_y = 720
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 90
scene.render.threads_mode = 'FIXED'
scene.render.threads = 4
for row, elevation in enumerate((.04, .12, .23)):
    for i in range(20):
        angle = 2 * math.pi * (i + row / 3) / 20
        camera.location = (.35 * math.cos(angle), .35 * math.sin(angle), elevation)
        camera.rotation_euler = (Vector((0, 0, .075)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(out, f'photo_{row * 20 + i:03d}.jpg')
        bpy.ops.render.render(write_still=True)
        print(f'PHOTO {row * 20 + i + 1}/60', flush=True)
