"""Fallback 4K vertical turntable, called by urun3d.sh inside Blender."""
import bpy
import math
import os
import sys
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
canli = '--canli' in argv
if canli: argv.remove('--canli')
source, output_dir = argv

def hazirla():
    global meshes, points, lo, hi, height, center, camera_data, camera, world, scene
    os.makedirs(output_dir, exist_ok=True)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

def ice_aktar():
    global meshes, points, lo, hi, height, center, camera_data, camera, world, scene
    bpy.ops.import_scene.gltf(filepath=source)
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    if not meshes:
        raise RuntimeError('Video için mesh bulunamadı')

def olculeri_bul():
    global meshes, points, lo, hi, height, center, camera_data, camera, world, scene
    points = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector([min(p[i] for p in points) for i in range(3)])
    hi = Vector([max(p[i] for p in points) for i in range(3)])
    height = max((hi - lo)[:])
    center = (lo + hi) / 2

def kamera_kur():
    global meshes, points, lo, hi, height, center, camera_data, camera, world, scene
    camera_data = bpy.data.cameras.new('Dönüş kamerası')
    camera = bpy.data.objects.new('Dönüş kamerası', camera_data)
    bpy.context.collection.objects.link(camera)
    bpy.context.scene.camera = camera
    camera_data.type = 'ORTHO'
    camera_data.ortho_scale = height * 2.6

def ortam_kur():
    global meshes, points, lo, hi, height, center, camera_data, camera, world, scene
    world = bpy.data.worlds.new('Stüdyo')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (.8, .8, .8, 1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value = .7
    bpy.context.scene.world = world

def isiklari_kur():
    global meshes, points, lo, hi, height, center, camera_data, camera, world, scene
    for pos, energy, size in [((2, -2, 4), 500, 4), ((-2, 1, 3), 300, 3)]:
        light_data = bpy.data.lights.new('Yumuşak ışık', 'AREA')
        light_data.energy = energy
        light_data.size = size
        light = bpy.data.objects.new('Yumuşak ışık', light_data)
        bpy.context.collection.objects.link(light)
        light.location = center + Vector(pos) * height
        light.rotation_euler = (center - light.location).to_track_quat('-Z', 'Y').to_euler()

def render_ayarla():
    global meshes, points, lo, hi, height, center, camera_data, camera, world, scene
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 8
    scene.render.resolution_x = 2160
    scene.render.resolution_y = 3840
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.film_transparent = False

def kareleri_render_et():
    for frame in range(72):
        angle = 2 * math.pi * frame / 72
        camera.location = center + Vector((math.sin(angle) * height * 3.8,
                                           -math.cos(angle) * height * 3.8,
                                           height * 1.3))
        camera.rotation_euler = (center - camera.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(output_dir, f'{frame:04d}.png')
        bpy.ops.render.render(write_still=True)

if canli:
    canli_adimlar([
        ('Sahne temizleniyor', hazirla),
        ('Ürün modeli içe alındı', ice_aktar),
        ('Ölçek ve merkez belirlendi', olculeri_bul),
        ('Dönüş kamerası kuruldu', kamera_kur),
        ('Stüdyo ortamı kuruldu', ortam_kur),
        ('Işıklar yerleştirildi', isiklari_kur),
        ('Video render ayarları hazır', render_ayarla),
    ], sonra=lambda: canli_onay_bekle(render_baslat))
else:
    for stage in (hazirla, ice_aktar, olculeri_bul, kamera_kur,
                  ortam_kur, isiklari_kur, render_ayarla, kareleri_render_et):
        stage()

def render_baslat():
    def kare_ayarla(scene):
        frame = scene.frame_current
        angle = 2 * math.pi * frame / 72
        camera.location = center + Vector((math.sin(angle) * height * 3.8,
                                           -math.cos(angle) * height * 3.8,
                                           height * 1.3))
        camera.rotation_euler = (center - camera.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = output_dir + os.sep
    scene.frame_start = 0
    scene.frame_end = 71
    bpy.app.handlers.frame_change_pre.append(kare_ayarla)
    kare_ayarla(scene)
    def bitir():
        import subprocess
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-framerate', '24', '-i', os.path.join(output_dir, '%04d.png'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', os.path.join(os.path.dirname(output_dir), 'donus-4k-dikey.mp4')], check=True)
        if kare_ayarla in bpy.app.handlers.frame_change_pre:
            bpy.app.handlers.frame_change_pre.remove(kare_ayarla)
    canli_render(animasyon=True, bitince=bitir)
