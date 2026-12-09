#!/usr/bin/env python3
"""Görsel eşleştirme için ayrıntılı sahne ve 360 derece kamera videosu."""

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
    p.add_argument("cikti")
    p.add_argument("--kare", type=int, default=150)
    p.add_argument("--test", action="store_true")
    p.add_argument("--canli", action="store_true")
    return p.parse_args(argv)


def proc_material(name, base, kind="noise", scale=4.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    bsdf = n.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.58
    if kind == "brick":
        t = n.new("ShaderNodeTexBrick")
        t.inputs["Color1"].default_value = (*base, 1)
        t.inputs["Color2"].default_value = (base[0] * 0.35, base[1] * 0.35, base[2] * 0.35, 1)
        t.inputs["Mortar"].default_value = (0.03, 0.03, 0.035, 1)
        t.inputs["Scale"].default_value = scale
    else:
        t = n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = scale
        t.inputs["Detail"].default_value = 7.0
        ramp = n.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (base[0] * 0.18, base[1] * 0.18, base[2] * 0.18, 1)
        ramp.color_ramp.elements[1].color = (*base, 1)
        l.new(t.outputs["Fac"], ramp.inputs["Fac"])
        l.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        bump = n.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.22
        bump.inputs["Distance"].default_value = 0.12
        l.new(t.outputs["Fac"], bump.inputs["Height"])
        l.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return m
    l.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    l.new(t.outputs["Fac"], bsdf.inputs["Roughness"])
    return m


def add_box(name, loc, scale, mat, rot=0):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=(0, 0, rot))
    o = bpy.context.object
    o.name, o.scale = name, scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    b = o.modifiers.new("Kenar", "BEVEL")
    b.width, b.segments = 0.09, 3
    return o


def look_at(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()


def set_eevee(scene):
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = engine
            return
        except TypeError:
            pass
    raise RuntimeError("EEVEE motoru bulunamadı")


def _kurulum(a):
    if a.kare < 2:
        raise ValueError("--kare en az 2 olmalı")
    output = os.path.abspath(a.cikti)
    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
    sahne_temizle() if a.canli else bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.frame_start, s.frame_end = 1, a.kare
    s.render.fps = 30
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1280, 720, 100
    if a.test:
        s.render.engine = "CYCLES"
        s.cycles.device = "CPU"
        s.cycles.samples = 4
        s.cycles.use_denoising = False
        s.render.resolution_percentage = 50  # hızlı CPU testi: 640x360
    else:
        try:
            set_eevee(s)
        except Exception:
            s.render.engine = "CYCLES"
            s.cycles.device = "CPU"
            s.cycles.samples = 48
    frame_dir = tempfile.mkdtemp(prefix="yorunge-video-")
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.filepath = os.path.join(frame_dir, "frame_")
    s.view_settings.look = "AgX - Medium High Contrast"

    concrete = proc_material("Beton noise", (0.36, 0.39, 0.42), "noise", 5)
    brick = proc_material("Tuğla", (0.42, 0.13, 0.055), "brick", 7)
    blue = proc_material("Mavi boya", (0.045, 0.18, 0.42), "noise", 8)
    yellow = proc_material("Sarı boya", (0.68, 0.38, 0.035), "noise", 12)
    metal = proc_material("Eskimiş metal", (0.18, 0.22, 0.24), "noise", 18)

    if a.canli: yield "Malzemeler hazır"
    add_box("Zemin", (0, 0, -0.3), (7.5, 7.5, 0.3), concrete)
    # Alçak bölme duvarları: doku sağlar, 360° yörüngede kamerayı kapatmaz.
    add_box("Arka duvar", (0, 5.2, 0.8), (4.8, 0.18, 0.8), brick)
    add_box("Yan duvar", (-5.2, 0, 0.8), (0.18, 4.8, 0.8), concrete)
    add_box("Kasa A", (-2.1, 0.4, 0.75), (1.25, 1.0, 0.75), blue, 0.18)
    add_box("Kasa B", (1.1, 1.8, 0.55), (0.8, 1.2, 0.55), yellow, -0.25)
    add_box("Kasa C", (2.5, -1.2, 1.0), (1.0, 0.8, 1.0), brick, 0.42)
    add_box("İnce blok", (-0.2, -2.4, 1.35), (0.55, 1.0, 1.35), metal, -0.12)
    for i, (x, y, r, h) in enumerate(((-3.7, -2.4, .55, 1.8), (3.8, 2.4, .75, 1.25), (0.2, .0, .45, 2.2))):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=h, location=(x, y, h / 2))
        o = bpy.context.object
        o.name = f"Dokulu silindir {i+1}"
        o.data.materials.append((yellow, metal, blue)[i])
        bevel = o.modifiers.new("Kenar", "BEVEL")
        bevel.width, bevel.segments = .07, 3
    bpy.ops.mesh.primitive_torus_add(major_radius=1.25, minor_radius=.18, location=(0.2, 0, 2.7), rotation=(math.pi/2, 0, 0))
    bpy.context.object.data.materials.append(yellow)

    if a.canli: yield "Nesneler hazır"
    world = bpy.data.worlds.new("Dünya")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.025, 0.035, 0.055, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = .25
    s.world = world
    for name, loc, energy, size, color in (
        ("Ana", (-4, -4, 7), 1300, 4, (1, .78, .58)),
        ("Mavi dolgu", (5, -1, 5), 1000, 3, (.4, .62, 1)),
        ("Arka", (1, 5, 5), 1200, 2.5, (1, .35, .18)),
    ):
        d = bpy.data.lights.new(name, "AREA")
        d.energy, d.shape, d.size, d.color = energy, "DISK", size, color
        o = bpy.data.objects.new(name, d)
        bpy.context.collection.objects.link(o)
        o.location = loc
        look_at(o, (0, 0, 1.2))

    if a.canli: yield "Işıklar hazır"
    target = bpy.data.objects.new("Bakış hedefi", None)
    bpy.context.collection.objects.link(target)
    target.location = (0, 0, 1.1)
    pivot = bpy.data.objects.new("Yörünge merkezi", None)
    bpy.context.collection.objects.link(pivot)
    camdata = bpy.data.cameras.new("Kamera")
    cam = bpy.data.objects.new("Kamera", camdata)
    bpy.context.collection.objects.link(cam)
    s.camera = cam
    cam.parent = pivot
    cam.location = (10.5, -10.5, 5.4)
    cam.data.lens = 42
    con = cam.constraints.new("TRACK_TO")
    con.target, con.track_axis, con.up_axis = target, "TRACK_NEGATIVE_Z", "UP_Y"
    # Sürümler arası Action/F-Curve API farkına girmeden tam doğrusal dönüş.
    curve = pivot.driver_add("rotation_euler", 2)
    curve.driver.expression = f"{2 * math.pi / (a.kare - 1):.15f}*(frame-1)"
    if a.canli:
        canli_goster('RENDERED')
        def tamamla():
            try:
                subprocess.run([
                    "/opt/homebrew/bin/ffmpeg", "-y", "-hide_banner", "-loglevel", "warning",
                    "-framerate", "30", "-i", os.path.join(frame_dir, "frame_%04d.png"),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", output,
                ], check=True)
            finally:
                shutil.rmtree(frame_dir, ignore_errors=True)
        canli_onay_bekle(lambda: canli_render(animasyon=True, bitince=tamamla))
        return
    print(f"RENDER: {output} ({s.render.resolution_x * s.render.resolution_percentage // 100}x{s.render.resolution_y * s.render.resolution_percentage // 100}, {a.kare} kare, {s.render.engine})")
    try:
        bpy.ops.render.render(animation=True)
        subprocess.run([
            "/opt/homebrew/bin/ffmpeg", "-y", "-hide_banner", "-loglevel", "warning",
            "-framerate", "30", "-i", os.path.join(frame_dir, "frame_%04d.png"),
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", output,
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
