#!/usr/bin/env python3
"""Şeffaf bir ürün PNG'sinden stüdyo dönüş videosu üretir (Blender içinde çalışır)."""

import argparse
import math
import os
import shutil
import subprocess
import sys
import tempfile

import bpy
from mathutils import Vector


def args():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("girdi")
    p.add_argument("cikti")
    p.add_argument("--sure", type=float, default=4.0)
    p.add_argument("--oran", default="9:16")
    p.add_argument("--test", action="store_true")
    p.add_argument("--canli", action="store_true")
    return p.parse_args(argv)


def material(name, color, metallic=0.0, roughness=0.5):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return m


def look_at(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()


def add_area(name, location, energy, size, color):
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.shape, data.size, data.color = energy, "DISK", size, color
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    look_at(obj, (0, 0, 1.6))
    return obj


def set_eevee(scene):
    """Blender 4.x/5.x motor enum farkını karşıla."""
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = engine
            return
        except TypeError:
            pass
    raise RuntimeError("EEVEE motoru bulunamadı")


def _kurulum(a):
    if a.sure <= 0:
        raise ValueError("--sure sıfırdan büyük olmalı")
    try:
        rw, rh = (int(x) for x in a.oran.split(":"))
        if rw <= 0 or rh <= 0:
            raise ValueError
    except ValueError as e:
        raise ValueError("--oran W:H biçiminde olmalı (ör. 9:16)") from e
    source, output = os.path.abspath(a.girdi), os.path.abspath(a.cikti)
    if not os.path.isfile(source):
        raise FileNotFoundError(source)
    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)

    sahne_temizle() if a.canli else bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.frame_start, scene.frame_end = 1, max(2, round(a.sure * 30))
    if a.test:
        scene.render.resolution_x, scene.render.resolution_y = 270, 480
        scene.render.resolution_percentage = 100
        # Test talebi: Metal'a bağlı kalmadan Cycles CPU.
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 8
        scene.cycles.use_denoising = False
    else:
        long_edge = 3840
        if rh >= rw:
            scene.render.resolution_y = long_edge
            scene.render.resolution_x = round(long_edge * rw / rh)
        else:
            scene.render.resolution_x = long_edge
            scene.render.resolution_y = round(long_edge * rh / rw)
        try:
            set_eevee(scene)
        except Exception:
            scene.render.engine = "CYCLES"
            scene.cycles.device = "CPU"
            scene.cycles.samples = 64
    frame_dir = tempfile.mkdtemp(prefix="urun-donus-")
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = os.path.join(frame_dir, "frame_")
    scene.render.film_transparent = False
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.look = "AgX - Medium High Contrast"

    world = bpy.data.worlds.new("Koyu Stüdyo")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.008, 0.012, 0.02, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.18
    scene.world = world

    # Hafif yansıtıcı sonsuz hissi veren geniş zemin.
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    floor = bpy.context.object
    floor.name = "Yansıtıcı koyu zemin"
    floor.data.materials.append(material("Zemin", (0.018, 0.024, 0.035), 0.3, 0.2))
    bevel = floor.modifiers.new("Yumuşak kenar", "BEVEL")
    bevel.width, bevel.segments = 0.08, 3

    if a.canli: yield "Zemin hazır"
    image = bpy.data.images.load(source, check_existing=False)
    iw, ih = image.size
    product_h = 3.7
    product_w = product_h * iw / ih
    bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, product_h / 2 + 0.035), rotation=(math.pi / 2, 0, 0))
    product = bpy.context.object
    product.name = "Alfa ürün"
    product.scale = (product_w / 2, product_h / 2, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mat = bpy.data.materials.new("Ürün PNG alfa")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.interpolation = "Linear"
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = 0.42
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "DITHERED"
    product.data.materials.append(mat)

    if a.canli: yield "Ürün ve doku hazır"
    add_area("Ana softbox", (-4.2, -3.8, 6.0), 850, 4.5, (1.0, 0.84, 0.7))
    add_area("Dolgu", (4.3, -2.4, 3.7), 620, 3.5, (0.64, 0.78, 1.0))
    add_area("Kenar", (0.5, 2.2, 5.2), 900, 2.8, (0.72, 0.84, 1.0))

    if a.canli: yield "Işıklar hazır"
    cam_data = bpy.data.cameras.new("Kamera")
    cam = bpy.data.objects.new("Kamera", cam_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    cam.data.lens = 56
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = product
    cam.data.dof.aperture_fstop = 6.0
    target = (0, 0, product_h * 0.53)
    for frame, degrees, radius in ((1, -15, 7.0), ((scene.frame_end + 1) // 2, 0, 6.65), (scene.frame_end, 15, 6.25)):
        angle = math.radians(degrees)
        cam.location = (radius * math.sin(angle), -radius * math.cos(angle), 2.25 + 0.10 * math.cos(angle))
        look_at(cam, target)
        cam.keyframe_insert("location", frame=frame)
        cam.keyframe_insert("rotation_euler", frame=frame)
    if a.canli:
        canli_goster('RENDERED')
        def tamamla():
            try:
                subprocess.run([
                    "/opt/homebrew/bin/ffmpeg", "-y", "-hide_banner", "-loglevel", "warning",
                    "-framerate", "30", "-i", os.path.join(frame_dir, "frame_%04d.png"),
                    "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le",
                    "-vendor", "apl0", output,
                ], check=True)
            finally:
                shutil.rmtree(frame_dir, ignore_errors=True)
        canli_onay_bekle(lambda: canli_render(animasyon=True, bitince=tamamla))
        return
    print(f"RENDER: {output} ({scene.render.resolution_x}x{scene.render.resolution_y}, {scene.frame_end} kare, {scene.render.engine})")
    try:
        bpy.ops.render.render(animation=True)
        subprocess.run([
            "/opt/homebrew/bin/ffmpeg", "-y", "-hide_banner", "-loglevel", "warning",
            "-framerate", "30", "-i", os.path.join(frame_dir, "frame_%04d.png"),
            "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le",
            "-vendor", "apl0", output,
        ], check=True)
    finally:
        shutil.rmtree(frame_dir, ignore_errors=True)


def main():
    a = args()
    if a.canli:
        akim = _kurulum(a)
        def ilerle():
            try:
                etiket = next(akim)
                canli_durum(etiket)
                return 1.2
            except StopIteration:
                return None
            except Exception:
                import traceback
                canli_render_hata(traceback.format_exc())
                return None
        bpy.app.timers.register(ilerle, first_interval=0.001)
    else:
        for _ in _kurulum(a):
            pass


if __name__ == "__main__":
    main()
