#!/usr/bin/env python3
"""Depth Anything V2 Small ve Blender ile genel sinematik hero planı."""
import argparse
import math
from pathlib import Path
import random
import shutil
import subprocess
import sys

PRESETS = {
    # lens (mm), hareket, kabartı, ana ışık rengi, saniye
    'urun': (62, 'orbit', .75, (1, .82, .68), 6),
    'mucevher': (78, 'orbit', .65, (1, .76, .54), 6),
    'yiyecek-icecek': (54, 'dolly-in', .63, (1, .69, .45), 6),
    'yiyecek': (54, 'dolly-in', .63, (1, .69, .45), 6),
    'bina': (42, 'tilt-yukari', .42, (1, .77, .59), 6),
    'ic-mekan': (40, 'dolly-in', .44, (1, .87, .75), 6),
    'mekan': (45, 'yanal', .42, (1, .79, .65), 6),
    'magaza': (45, 'yanal', .42, (1, .79, .65), 6),
    'portre': (75, 'orbit', .32, (1, .84, .76), 6),
    'logo': (70, 'dolly-in', .24, (.72, .83, 1), 6),
}
PALETTES = {
    'urun':'#101c32', 'mucevher':'#101c32',
    'yiyecek-icecek':'#261a13', 'yiyecek':'#261a13',
    'bina':'#182533', 'ic-mekan':'#24232a',
    'mekan':'#152723', 'magaza':'#152723',
    'portre':'#281b21', 'logo':'#11162b',
}
RATIOS = {'9:16': (2160, 3840), '16:9': (3840, 2160), '1:1': (2160, 2160), '4:5': (2160, 2700)}

def parse():
    argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('girdi', type=Path)
    p.add_argument('cikti', type=Path)
    p.add_argument('--mod', choices=['model', 'nesne', 'sahne'], required=True)
    p.add_argument('--tur', choices=PRESETS, default='urun')
    p.add_argument('--oran', choices=RATIOS, default='9:16')
    p.add_argument('--hareket', choices=['dolly-in', 'yanal', 'orbit', 'tilt-yukari', 'yukari-tilt'])
    p.add_argument('--sure', type=float)
    p.add_argument('--yay', type=float, default=360, help='Model dönüş açısı; 360 tam tur')
    p.add_argument('--kadraj-x', type=float, default=0, help='Sahne kadrajını yatay kaydırma (-1…1)')
    p.add_argument('--arka-renk')
    p.add_argument('--isik-gecisi', action='store_true')
    p.add_argument('--isik-huzmesi', action='store_true')
    p.add_argument('--buhar', action='store_true')
    p.add_argument('--onizleme', action='store_true')
    p.add_argument('--test', action='store_true')
    p.add_argument('--canli', action='store_true', help='Blender arayüzünde canlı render')
    p.add_argument('--adim-bekleme', type=float, default=1.2, metavar='SN', help='Canlı köprüde sahne adımları arası saniye')
    p.add_argument('--onaysiz-render', action='store_true', help='Canlı köprüde onay beklemeden render al')
    p.add_argument('--canli-ayri', action='store_true', help='Ayrı Blender penceresinde canlı render')
    p.add_argument('--kapat', action='store_true', help='Canlı render bitince Blender’ı 3 saniye sonra kapat')
    p.add_argument('--hazirla', type=Path, help=argparse.SUPPRESS)
    p.add_argument('--hazirlik', type=Path, help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    a.hareket = a.hareket or PRESETS[a.tur][1]
    a.sure = a.sure if a.sure is not None else PRESETS[a.tur][4]
    a.arka_renk = a.arka_renk or PALETTES[a.tur]
    if a.hareket == 'yukari-tilt': a.hareket = 'tilt-yukari'
    if not a.girdi.is_file(): p.error(f'Girdi yok: {a.girdi}')
    if a.mod == 'model' and a.girdi.suffix.lower() not in ('.glb','.gltf','.obj','.usd','.usdz'):
        p.error('Model için GLB/GLTF/OBJ/USD/USDZ gerekli')
    if a.mod != 'model' and a.girdi.suffix.lower() not in ('.png','.jpg','.jpeg','.webp'):
        p.error('Nesne/sahne için PNG/JPG/WebP gerekli')
    if a.mod == 'nesne' and a.girdi.suffix.lower() != '.png': p.error('Nesne için şeffaf PNG gerekli')
    if a.adim_bekleme < 0: p.error('--adim-bekleme negatif olamaz')
    if not 0 < a.sure <= 60: p.error('--sure 0–60 aralığında olmalı')
    if not 0 < a.yay <= 360: p.error('--yay 0–360 aralığında olmalı')
    if not -1 <= a.kadraj_x <= 1: p.error('--kadraj-x -1…1 aralığında olmalı')
    if a.test and a.onizleme: p.error('--test ve --onizleme birlikte olamaz')
    if len(a.arka_renk.lstrip('#')) != 6 or any(c not in '0123456789abcdefABCDEF' for c in a.arka_renk.lstrip('#')):
        p.error('--arka-renk altı haneli HEX olmalı')
    return a

def prepare(a):
    if a.mod == 'model':
        a.hazirla.mkdir(parents=True, exist_ok=True)
        return
    import cv2
    import numpy as np
    import torch
    from PIL import Image, ImageOps
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation
    a.hazirla.mkdir(parents=True, exist_ok=True)
    rgba = ImageOps.exif_transpose(Image.open(a.girdi)).convert('RGBA')
    if a.mod == 'nesne':
        bbox = rgba.getchannel('A').getbbox()
        if bbox is None: raise ValueError('Nesne PNG tamamen saydam')
        pad = round(max(bbox[2]-bbox[0], bbox[3]-bbox[1])*.035)
        rgba = rgba.crop((max(0,bbox[0]-pad),max(0,bbox[1]-pad),
                          min(rgba.width,bbox[2]+pad),min(rgba.height,bbox[3]+pad)))
        raw = np.array(rgba)
        if raw[:,:,3].min() == 255: raise ValueError('Nesne girdisi gerçek alfa kesimi olmalı')
        raw[:,:,3] = cv2.GaussianBlur(cv2.erode(raw[:,:,3], np.ones((3,3),np.uint8)), (0,0), .55)
        rgba = Image.fromarray(raw)
        rgba.save(a.hazirla/'renk.png')
        flat = Image.new('RGB', rgba.size, (128,128,128))
        flat.paste(rgba, mask=rgba.getchannel('A'))
    else:
        flat = rgba.convert('RGB')
        flat.save(a.hazirla/'renk.png')
        edge=np.asarray(flat)
        px,py=round(flat.width*.3),round(flat.height*.3)
        padded=cv2.copyMakeBorder(edge,py,py,px,px,cv2.BORDER_REPLICATE)
        Image.fromarray(padded).save(a.hazirla/'arka.png')
    flat.thumbnail((1024,1024), Image.Resampling.LANCZOS)
    if a.mod == 'nesne':
        mask = rgba.getchannel('A').resize(flat.size, Image.Resampling.LANCZOS)
        mask.save(a.hazirla/'alfa.png')
    device = 'mps' if torch.backends.mps.is_available() else 'cpu'
    model_id = 'depth-anything/Depth-Anything-V2-Small-hf'
    print(f'Derinlik: {model_id}, {device}', flush=True)
    processor = AutoImageProcessor.from_pretrained(model_id)
    model = AutoModelForDepthEstimation.from_pretrained(model_id).to(device).eval()
    batch = processor(images=flat, return_tensors='pt').to(device)
    with torch.inference_mode(): pred = model(**batch).predicted_depth
    dep = torch.nn.functional.interpolate(pred.unsqueeze(1), size=(flat.height, flat.width), mode='bicubic', align_corners=False)[0,0].float().cpu().numpy()
    vals = dep[np.asarray(mask) > 32] if a.mod == 'nesne' else dep
    lo, hi = np.percentile(vals, [2,98])
    dep = np.clip((dep-lo)/max(hi-lo, 1e-6), 0, 1).astype(np.float32)
    dep = cv2.GaussianBlur(dep, (0,0), 3.0 if a.mod == 'nesne' else 1.2)
    if a.mod == 'nesne':
        # Distance from the eroded silhouette suppresses relief before the alpha edge.
        alpha_arr=np.asarray(mask)
        eroded=cv2.erode((alpha_arr>128).astype(np.uint8),np.ones((7,7),np.uint8))
        distance=cv2.distanceTransform(eroded,cv2.DIST_L2,5)
        fade=np.clip(distance/max(8,min(flat.size)*.065),0,1)
        fade=fade*fade*(3-2*fade)
        dep=.5+(cv2.GaussianBlur(dep,(0,0),5)-.5)*fade
    cv2.imwrite(str(a.hazirla/'derinlik.png'), np.uint8(dep*255+.5))
    print('Derinlik hazır', flush=True)

def render(a):
    if a.canli and not a.canli_ayri:
        return _adimli_render(a, render_model_adimlari if a.mod == 'model' else fotograf_adimlari)
    return _normal_render(a)

def _adimli_render(a, olustur):
    import bpy
    durum = {}
    akim = olustur(a, durum)
    etiketler = (MODEL_ADIMLARI if a.mod == 'model' else FOTOGRAF_ADIMLARI)
    def baslat():
        sc, rw, rh = durum['sonuc']
        _animasyon_onizle(sc, lambda: finish_render(a, sc, rw, rh) if a.onaysiz_render else canli_onay_bekle(lambda: finish_render(a, sc, rw, rh)))
    canli_adimlar([(etiket, lambda: next(akim)) for etiket in etiketler],
                  bekleme=a.adim_bekleme, sonra=baslat)

def _kurulum_gorunumu():
    import bpy
    from mathutils import Euler, Vector
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == 'VIEW_3D':
                space = area.spaces.active
                space.shading.type = 'MATERIAL'
                region = space.region_3d
                region.view_perspective = 'PERSP'
                region.view_location = Vector((0, 0, 1.7))
                region.view_distance = 6
                region.view_rotation = Euler((math.radians(67), 0, math.radians(-25)), 'XYZ').to_quaternion()
                area.tag_redraw()

def _animasyon_onizle(sc, sonra):
    import bpy
    pencere_alan = next(((w, area) for w in bpy.context.window_manager.windows
                         for area in w.screen.areas if area.type == 'VIEW_3D'), None)
    if pencere_alan is None:
        raise RuntimeError('Animasyon önizlemesi için 3D Viewport bulunamadı')
    window, area = pencere_alan
    sc.frame_set(1)
    with bpy.context.temp_override(window=window, area=area):
        bpy.ops.screen.animation_play()
    def bitir():
        try:
            if window.screen.is_animation_playing:
                with bpy.context.temp_override(window=window, area=area):
                    bpy.ops.screen.animation_cancel(restore_frame=False)
            sc.frame_set(1)
            sonra()
        except Exception:
            import traceback
            canli_render_hata(traceback.format_exc())
        return None
    bpy.app.timers.register(bitir, first_interval=min(3.0, (sc.frame_end-sc.frame_start+1)/sc.render.fps))

FOTOGRAF_ADIMLARI = ('Sahne temizleniyor', 'Render ayarları hazırlanıyor', 'Dünya ve malzemeler hazırlanıyor',
                    'Düz fotoğraf ağı oluşturuluyor', 'Kabartma %25', 'Kabartma %50', 'Kabartma %75', 'Kabartma %100', 'Doku ve ürün yerleştiriliyor', 'Fon, zemin ve ekler kuruluyor',
                    'Işıklar yerleştiriliyor', 'Kamera ve animasyon hazırlanıyor')
MODEL_ADIMLARI = ('Sahne temizleniyor', 'Render ayarları hazırlanıyor', 'Dünya ve malzemeler hazırlanıyor',
                 'Model tel kafes içe aktarılıyor', 'Model katı görünüme geçiyor', 'Model yere oturtuluyor', 'Model ölçekleniyor %25', 'Model ölçekleniyor %50', 'Model ölçekleniyor %75', 'Model ölçekleniyor %100', 'Model malzemeleri gösteriliyor', 'Fon ve zemin kuruluyor', 'Işıklar yerleştiriliyor',
                 'Kamera ve animasyon hazırlanıyor')

def _normal_render(a):
    durum = {}
    olustur = render_model_adimlari if a.mod == 'model' else fotograf_adimlari
    for _ in olustur(a, durum):
        pass
    sc, rw, rh = durum['sonuc']
    finish_render(a, sc, rw, rh)

def fotograf_adimlari(a, durum):
    import bpy
    try:
        bpy.context.preferences.view.use_translate_new_dataname = False
    except Exception:
        pass
    from mathutils import Vector
    if a.canli and not a.canli_ayri: sahne_temizle()
    else: bpy.ops.wm.read_factory_settings(use_empty=True)
    if a.canli and not a.canli_ayri: _kurulum_gorunumu()
    yield
    sc = bpy.context.scene
    sc.render.fps = 30
    sc.frame_start, sc.frame_end = 1, max(2,round(a.sure*30))
    rw,rh = RATIOS[a.oran]
    if a.test:
        if a.oran == '9:16': rw,rh = 270,480
        else:
            factor = 480/max(rw,rh)
            rw,rh = round(rw*factor),round(rh*factor)
        sc.render.engine = 'CYCLES'
        sc.cycles.device = 'CPU'
        sc.cycles.samples = 12
        sc.cycles.use_denoising = True
    else:
        if a.onizleme: rw,rh = round(rw/4),round(rh/4)
        prefs=bpy.context.preferences.addons['cycles'].preferences; prefs.get_devices(); devices=prefs.devices
        if any(d.type=='METAL' for d in devices):
            sc.render.engine = 'BLENDER_EEVEE'
            sc.eevee.taa_render_samples = 64 if a.onizleme else 128
            sc.eevee.use_raytracing = True
            sc.eevee.ray_tracing_method = 'SCREEN'
        else:
            sc.render.engine='CYCLES'; sc.cycles.device='CPU'
            sc.cycles.samples=32 if a.onizleme else 96
            sc.cycles.use_denoising=True
    sc.render.use_motion_blur = not a.test
    sc.render.motion_blur_shutter = .35
    sc.render.resolution_x, sc.render.resolution_y = rw,rh
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except TypeError: pass
    yield
    world = bpy.data.worlds.new('Koyu ortam')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (.03,.04,.07,1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value = .6
    sc.world = world
    def look(obj, point): obj.rotation_euler = (Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()
    def basic(name, rgb, metallic=0, roughness=.5):
        m=bpy.data.materials.new(name); m.use_nodes=True
        p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Base Color'].default_value=(*rgb,1)
        p.inputs['Metallic'].default_value=metallic
        p.inputs['Roughness'].default_value=roughness
        return m
    def image_mat(name, image, self_lit=.75):
        m=bpy.data.materials.new(name); m.use_nodes=True
        n=m.node_tree.nodes; l=m.node_tree.links; n.clear()
        out=n.new('ShaderNodeOutputMaterial'); tex=n.new('ShaderNodeTexImage'); tex.image=image
        diffuse=n.new('ShaderNodeBsdfPrincipled'); diffuse.inputs['Roughness'].default_value=.8
        glow=n.new('ShaderNodeEmission'); glow.inputs['Strength'].default_value=1
        lit=n.new('ShaderNodeMixShader'); lit.inputs[0].default_value=self_lit
        alpha_mix=n.new('ShaderNodeMixShader'); transparent=n.new('ShaderNodeBsdfTransparent')
        l.new(tex.outputs['Color'],diffuse.inputs['Base Color'])
        l.new(tex.outputs['Color'],glow.inputs['Color'])
        l.new(diffuse.outputs[0],lit.inputs[1]); l.new(glow.outputs[0],lit.inputs[2])
        l.new(tex.outputs['Alpha'],alpha_mix.inputs[0])
        l.new(transparent.outputs[0],alpha_mix.inputs[1]); l.new(lit.outputs[0],alpha_mix.inputs[2])
        l.new(alpha_mix.outputs[0],out.inputs['Surface'])
        if hasattr(m,'surface_render_method'): m.surface_render_method='DITHERED'
        return m
    def emit(name, rgb, strength, opacity=1):
        m=bpy.data.materials.new(name); m.use_nodes=True
        n=m.node_tree.nodes; l=m.node_tree.links; n.clear()
        o=n.new('ShaderNodeOutputMaterial'); e=n.new('ShaderNodeEmission')
        e.inputs['Color'].default_value=(*rgb,1); e.inputs['Strength'].default_value=strength
        if opacity >= 1: l.new(e.outputs[0],o.inputs['Surface'])
        else:
            t=n.new('ShaderNodeBsdfTransparent'); x=n.new('ShaderNodeMixShader')
            x.inputs[0].default_value=opacity
            l.new(t.outputs[0],x.inputs[1]); l.new(e.outputs[0],x.inputs[2]); l.new(x.outputs[0],o.inputs['Surface'])
            if hasattr(m,'surface_render_method'): m.surface_render_method='DITHERED'
        return m
    def light(name, pos, power, size, col, target):
        d=bpy.data.lights.new(name,'AREA'); d.energy=power; d.shape='DISK'; d.size=size; d.color=col
        o=bpy.data.objects.new(name,d); bpy.context.collection.objects.link(o); o.location=pos; look(o,target)
        o.visible_glossy=False
        return o
    yield
    img=bpy.data.images.load(str(a.hazirlik/'renk.png'))
    backimg=bpy.data.images.load(str(a.hazirlik/'arka.png')) if a.mod=='sahne' else None
    depimg=bpy.data.images.load(str(a.hazirlik/'derinlik.png'))
    alphaimg=bpy.data.images.load(str(a.hazirlik/'alfa.png')) if a.mod=='nesne' else None
    dw,dh=depimg.size; pixels=list(depimg.pixels[:])
    apixels=list(alphaimg.pixels[:]) if alphaimg else None
    def d(i,j,nx,ny):
        x=min(dw-1,round(i*(dw-1)/nx)); y=min(dh-1,round(j*(dh-1)/ny))
        return pixels[4*(y*dw+x)]
    def alpha(i,j,nx,ny):
        if apixels is None: return 1
        x=min(dw-1,round(i*(dw-1)/nx)); y=min(dh-1,round(j*(dh-1)/ny))
        return apixels[4*(y*dw+x)]
    iw,ih=img.size; aspect=iw/ih; preset=PRESETS[a.tur]
    height=3.6 if a.mod=='nesne' else 4.5
    width=min(5.6,height*aspect) if a.mod=='nesne' else height*aspect
    zcenter=height/2+(.05 if a.mod=='nesne' else 0)
    nx=max(110,min(400,round((300 if a.mod=='nesne' else 150)*aspect)))
    ny=max(150,min(470,round(nx/aspect)))
    verts=[]; uvcoords=[]; faces=[]
    for j in range(ny+1):
        v=j/ny
        for i in range(nx+1):
            u=i/nx; depth=d(i,j,nx,ny)
            rim=min(i/max(1,nx*.06),(nx-i)/max(1,nx*.06),j/max(1,ny*.06),(ny-j)/max(1,ny*.06),1)
            relief=preset[2]*(depth-.5)*(rim if a.mod=='sahne' else 1)
            verts.append(((u-.5)*width,-relief,zcenter+(v-.5)*height))
            uvcoords.append((u,v))
    for j in range(ny):
        for i in range(nx):
            ids=(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i)
            if a.mod=='nesne' and max(alpha(k%(nx+1),k//(nx+1),nx,ny) for k in ids) < .02: continue
            if a.mod=='sahne' and max(d(k%(nx+1),k//(nx+1),nx,ny) for k in ids)-min(d(k%(nx+1),k//(nx+1),nx,ny) for k in ids)>.11: continue
            faces.append(ids)
    mesh=bpy.data.meshes.new('Derinlik ağı'); mesh.from_pydata(verts,[],faces); mesh.update()
    layer=mesh.uv_layers.new()
    for poly in mesh.polygons:
        for li in poly.loop_indices: layer.data[li].uv=uvcoords[mesh.loops[li].vertex_index]
        poly.use_smooth=True
    photo=bpy.data.objects.new('Kabartmalı fotoğraf',mesh); bpy.context.collection.objects.link(photo)
    if a.canli and not a.canli_ayri:
        depths=[v.co.y for v in mesh.vertices]
        for v in mesh.vertices: v.co.y=0
        for window in bpy.context.window_manager.windows:
            for area in window.screen.areas:
                if area.type=='VIEW_3D': area.spaces.active.overlay.show_wireframes=True
        yield
        for fraction in (.25,.5,.75,1):
            for v, depth in zip(mesh.vertices,depths): v.co.y=depth*fraction
            mesh.update()
            yield
        for window in bpy.context.window_manager.windows:
            for area in window.screen.areas:
                if area.type=='VIEW_3D': area.spaces.active.overlay.show_wireframes=False
    photo.data.materials.append(image_mat('Foto doku',img,.82 if a.mod=='sahne' else .58))
    if a.mod=='nesne':
        rear_mesh=mesh.copy()
        for vertex in rear_mesh.vertices: vertex.co.y += .10
        rear=bpy.data.objects.new('Koyu kapalı arka yüz',rear_mesh); bpy.context.collection.objects.link(rear)
        rear_mat=basic('Koyu arka yüz',(.025,.032,.05),.2,.4)
        tex=rear_mat.node_tree.nodes.new('ShaderNodeTexImage'); tex.image=img
        rear_mat.node_tree.links.new(tex.outputs['Alpha'],rear_mat.node_tree.nodes['Principled BSDF'].inputs['Alpha'])
        rear_mesh.materials.clear(); rear_mesh.materials.append(rear_mat)
        pivot=bpy.data.objects.new('Nesne salınım ekseni',None); bpy.context.collection.objects.link(pivot)
        pivot.location=(0,0,zcenter-.14)
        photo.parent=pivot; photo.location.z=-zcenter
        rear.parent=pivot; rear.location.z=-zcenter
        for frame,angle in ((1,-5),(round(sc.frame_end*.5),4),(sc.frame_end,-3)):
            pivot.rotation_euler=(0,math.radians(angle*.35),math.radians(angle))
            pivot.keyframe_insert('rotation_euler',frame=frame)
    yield
    if a.mod=='sahne':
        bpy.ops.mesh.primitive_plane_add(size=2,location=(0,.25,zcenter),rotation=(math.pi/2,0,0))
        back=bpy.context.view_layer.objects.active; back.name='Kesik kenar dolgusu'; back.scale=(width*.8,height*.8,1)
        back.data.materials.append(image_mat('Arka foto',backimg,.9))
    else:
        bg=tuple((int(a.arka_renk.lstrip('#')[i:i+2],16)/255)**2.2 for i in (0,2,4))
        bpy.ops.mesh.primitive_plane_add(size=2,location=(0,2.5,2.4),rotation=(math.pi/2,0,0))
        back=bpy.context.view_layer.objects.active; back.name='Derin gradyan fon'; back.scale=(18,11,1)
        m=bpy.data.materials.new('Gradyan'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear()
        o=n.new('ShaderNodeOutputMaterial'); e=n.new('ShaderNodeEmission'); t=n.new('ShaderNodeTexCoord'); s=n.new('ShaderNodeSeparateXYZ'); r=n.new('ShaderNodeValToRGB')
        r.color_ramp.elements[0].color=(*[c*.35 for c in bg],1)
        r.color_ramp.elements[1].color=(*[min(1,c*2+.02) for c in bg],1)
        l.new(t.outputs['Generated'],s.inputs[0]); l.new(s.outputs['Y'],r.inputs[0]); l.new(r.outputs['Color'],e.inputs['Color']); l.new(e.outputs[0],o.inputs['Surface'])
        back.data.materials.append(m)
        bpy.ops.mesh.primitive_cube_add(size=2,location=(0,1.1,2.5))
        haze=bpy.context.view_layer.objects.active; haze.name='Hafif arka sis'; haze.scale=(7,.8,4.5)
        hm=bpy.data.materials.new('Mavi atmosfer'); hm.use_nodes=True
        hn=hm.node_tree.nodes; hl=hm.node_tree.links; hn.clear()
        ho=hn.new('ShaderNodeOutputMaterial'); hv=hn.new('ShaderNodeVolumePrincipled')
        hv.inputs['Color'].default_value=(.42,.58,.85,1); hv.inputs['Density'].default_value=.008
        hl.new(hv.outputs['Volume'],ho.inputs['Volume']); haze.data.materials.append(hm)
        bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,0))
        floor=bpy.context.view_layer.objects.active; floor.name='Cilalı yansıtıcı zemin'; floor.scale=(15,15,1)
        floor.data.materials.append(basic('Grafit cila',tuple(c*.45+.01 for c in bg),.8,.13))
        # Radyal temas gölgesi, gerçek gölgeyle birlikte zemine oturtur.
        bpy.ops.mesh.primitive_plane_add(size=2,location=(0,-.02,.008))
        shadow=bpy.context.view_layer.objects.active; shadow.name='Temas gölgesi'; shadow.scale=(width*.8,width*.28,1)
        sm=bpy.data.materials.new('Yumuşak gölge'); sm.use_nodes=True; n=sm.node_tree.nodes; l=sm.node_tree.links; n.clear()
        o=n.new('ShaderNodeOutputMaterial'); tex=n.new('ShaderNodeTexCoord'); vec=n.new('ShaderNodeVectorMath'); vec.operation='DISTANCE'; vec.inputs[1].default_value=(.5,.5,0)
        ramp=n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color=(1,1,1,.55); ramp.color_ramp.elements[1].color=(1,1,1,0)
        trans=n.new('ShaderNodeBsdfTransparent'); dark=n.new('ShaderNodeEmission'); dark.inputs['Color'].default_value=(0,0,0,1); mix=n.new('ShaderNodeMixShader')
        l.new(tex.outputs['Generated'],vec.inputs[0]); l.new(vec.outputs['Value'],ramp.inputs[0]); l.new(ramp.outputs['Alpha'],mix.inputs[0]); l.new(trans.outputs[0],mix.inputs[1]); l.new(dark.outputs[0],mix.inputs[2]); l.new(mix.outputs[0],o.inputs['Surface'])
        shadow.data.materials.append(sm)
        rng=random.Random(17)
        for k in range(22):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=4,radius=1,location=(rng.uniform(-width*.9,width*.9),rng.uniform(.55,2.2),rng.uniform(.2,height*1.2)))
            dot=bpy.context.view_layer.objects.active; dot.name='Bokeh'; size=rng.uniform(.015,.05); dot.scale=(size,)*3
            dot.data.materials.append(emit(f'Bokeh {k}',(1,.67,.38),2,.2))
    if a.isik_huzmesi:
        bm=bpy.data.meshes.new('Huzme ağı'); bm.from_pydata([(-width*.5,-.36,height*1.2),(-width*.25,-.36,height*1.2),(width*.25,-.36,.1),(-width*.25,-.36,.1)],[],[(0,1,2,3)]); bm.update()
        beam=bpy.data.objects.new('Pencere ışık huzmesi',bm); bpy.context.collection.objects.link(beam)
        beam.data.materials.append(emit('Huzme', (1,.7,.38),.7,.09))
    if a.buhar:
        rng=random.Random(44)
        for k in range(16):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=4,radius=1,location=(rng.uniform(-width*.25,width*.25),-.4,rng.uniform(height*.3,height*.65)))
            p=bpy.context.view_layer.objects.active; p.name='Buhar'; sz=rng.uniform(.025,.065); p.scale=(sz,)*3
            p.data.materials.append(emit(f'Buhar {k}',(.75,.8,.95),.8,.17))
            p.keyframe_insert('location',frame=1); p.location.z+=.45; p.keyframe_insert('location',frame=sc.frame_end)
    yield
    target=(a.kadraj_x*width*.35 if a.mod=='sahne' else 0,0,height*(.60 if a.tur=='bina' else .53))
    key=light('Ana softbox',(-width*.8,-3,height*1.3),250 if a.mod=='nesne' else 180,4,preset[3],target)
    light('Soğuk dolgu',(width*.8,-2,height*.8),140 if a.mod=='nesne' else 110,3.2,(.57,.74,1),target)
    light('Kenar ışığı',(0,.8,height*1.3),260 if a.mod=='nesne' else 220,2.1,(.7,.82,1),target)
    sweep=light('Parlama şeridi',(-width*.8,-1,height),380 if a.mod=='nesne' else 300,.25,(1,.92,.7),target)
    sweep.data.shape='RECTANGLE'; sweep.data.size=.18; sweep.data.size_y=height
    sweep.keyframe_insert('location',frame=1); sweep.location.x=width*.8; sweep.keyframe_insert('location',frame=sc.frame_end)
    if a.isik_gecisi:
        key.data.color=(.54,.68,1); key.data.energy=500; key.data.keyframe_insert('color',frame=1); key.data.keyframe_insert('energy',frame=1)
        key.data.color=(1,.68,.44); key.data.energy=1100; key.data.keyframe_insert('color',frame=sc.frame_end); key.data.keyframe_insert('energy',frame=sc.frame_end)
    yield
    cd=bpy.data.cameras.new('Kamera'); cam=bpy.data.objects.new('Kamera',cd); bpy.context.collection.objects.link(cam); sc.camera=cam
    focus=bpy.data.objects.new('Odak noktası',None); bpy.context.collection.objects.link(focus); focus.location=target
    cd.lens=preset[0]; cd.dof.use_dof=True; cd.dof.focus_object=focus; cd.dof.aperture_fstop=11 if a.mod=='sahne' else 8
    if a.mod=='nesne': radius=max(14,width*5.1)
    elif rh>rw: radius=max(4.4,height*preset[0]/41)
    else: radius=max(5.7,width*1.25)
    for frame,t in ((1,0),(sc.frame_end,1)):
        if a.mod=='nesne':
            angle=math.radians(-5+10*t)
            cam.location=(radius*math.sin(angle)+width*.055*(2*t-1),-radius*math.cos(angle)*(1-.20*t),height*(.53+.035*t))
            look(cam,(0,0,target[2]+height*.015*t))
        elif a.mod=='sahne' and a.tur in ('yiyecek','yiyecek-icecek'):
            cam.location=(width*.055*(2*t-1),-radius*(1-.16*t),height*.56)
            look(cam,(target[0]+width*.025*(2*t-1),0,target[2]))
        elif a.hareket=='dolly-in': cam.location=(width*.12*(2*t-1),-radius*(1-.18*t),height*.56); look(cam,target)
        elif a.hareket=='yanal':
            cam.location=(width*.24*(2*t-1),-radius*(.93-.05*t),height*.56)
            look(cam,(target[0]+width*.09*(2*t-1),0,target[2]))
        elif a.hareket=='tilt-yukari': cam.location=(0,-radius*(1-.10*t),height*(.40+.18*t)); look(cam,(target[0],0,target[2]+height*.13*t))
        else:
            angle=math.radians(-5+10*t)
            cam.location=(radius*math.sin(angle),-radius*math.cos(angle),height*.56); look(cam,target)
        cam.keyframe_insert('location',frame=frame); cam.keyframe_insert('rotation_euler',frame=frame)
    durum['sonuc'] = (sc,rw,rh)
    canli_goster('RENDERED') if a.canli and not a.canli_ayri else None
    yield

def render_model_adimlari(a, durum):
    import bpy
    from mathutils import Vector
    if a.canli and not a.canli_ayri: sahne_temizle()
    else: bpy.ops.wm.read_factory_settings(use_empty=True)
    if a.canli and not a.canli_ayri: _kurulum_gorunumu()
    yield
    sc=bpy.context.scene
    sc.frame_start=1; sc.frame_end=max(2,round(a.sure*30)); sc.render.fps=30
    rw,rh=RATIOS[a.oran]
    if a.test:
        scale=480/max(rw,rh); rw,rh=round(rw*scale),round(rh*scale)
        sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=12; sc.cycles.use_denoising=True
    else:
        if a.onizleme: rw,rh=round(rw/4),round(rh/4)
        prefs=bpy.context.preferences.addons['cycles'].preferences; prefs.get_devices(); devices=prefs.devices
        if any(d.type=='METAL' for d in devices):
            sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=64 if a.onizleme else 128
            sc.eevee.use_raytracing=True; sc.eevee.ray_tracing_method='SCREEN'
        else:
            sc.render.engine='CYCLES'; sc.cycles.device='CPU'
            sc.cycles.samples=32 if a.onizleme else 96; sc.cycles.use_denoising=True
    sc.render.resolution_x=rw; sc.render.resolution_y=rh; sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'
    sc.render.use_motion_blur=not a.test; sc.render.motion_blur_shutter=.35
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
    yield
    world=bpy.data.worlds.new('Koyu stüdyo'); world.use_nodes=True
    world.node_tree.nodes['Background'].inputs['Color'].default_value=(.025,.035,.065,1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value=.7; sc.world=world
    def aim(obj,p): obj.rotation_euler=(Vector(p)-obj.location).to_track_quat('-Z','Y').to_euler()
    def mat(name,c,metal=0,rough=.4):
        m=bpy.data.materials.new(name); m.use_nodes=True; bs=m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=(*c,1); bs.inputs['Metallic'].default_value=metal
        bs.inputs['Roughness'].default_value=rough; return m
    yield
    old=set(bpy.data.objects)
    ext=a.girdi.suffix.lower()
    if ext in ('.glb','.gltf'): bpy.ops.import_scene.gltf(filepath=str(a.girdi))
    elif ext=='.obj': bpy.ops.wm.obj_import(filepath=str(a.girdi),forward_axis='NEGATIVE_Y',up_axis='Z')
    else: bpy.ops.wm.usd_import(filepath=str(a.girdi))
    # USD içe aktarıcı, kaynağın zaman aralığını sahneye yazabiliyor.
    sc.frame_start=1; sc.frame_end=max(2,round(a.sure*30)); sc.render.fps=30
    imported=[o for o in bpy.data.objects if o not in old]
    meshes=[o for o in imported if o.type=='MESH']
    if not meshes: raise ValueError('Modelde işlenebilir ağ bulunamadı')
    if a.canli and not a.canli_ayri:
        for obj in meshes: obj.display_type='WIRE'
        yield
        for obj in meshes: obj.display_type='SOLID'
        yield
    points=[o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mins=[min(p[i] for p in points) for i in range(3)]; maxs=[max(p[i] for p in points) for i in range(3)]
    span=[maxs[i]-mins[i] for i in range(3)]
    if max(span)<1e-6: raise ValueError('Model boyutları sıfır')
    factor=3.3/max(span)
    root=bpy.data.objects.new('Dönüş ekseni',None); bpy.context.collection.objects.link(root)
    offset=bpy.data.objects.new('Model merkezleme',None); bpy.context.collection.objects.link(offset); offset.parent=root
    for obj in imported:
        if obj.parent not in imported:
            matrix=obj.matrix_world.copy(); obj.parent=offset; obj.matrix_world=matrix
    offset.location=(-(mins[0]+maxs[0])/2,-(mins[1]+maxs[1])/2,-mins[2])
    if a.canli and not a.canli_ayri:
        yield
        for fraction in (.25,.5,.75,1):
            root.scale=(factor*fraction,)*3
            yield
    else:
        root.scale=(factor,)*3
    root.location=(0,0,.025)
    if a.canli and not a.canli_ayri:
        for obj in meshes: obj.display_type='TEXTURED'
        yield
    height=span[2]*factor; width=max(span[0],span[1])*factor
    target=(0,0,max(.55,height*.55))
    for frame,angle in ((1,0),(sc.frame_end,a.yay)):
        root.rotation_euler.z=math.radians(angle); root.keyframe_insert('rotation_euler',frame=frame)
    action=root.animation_data.action
    curves=action.fcurves if hasattr(action,'fcurves') else action.layers[0].strips[0].channelbags[0].fcurves
    for fc in curves:
        for k in fc.keyframe_points: k.interpolation='LINEAR'
    if not (a.canli and not a.canli_ayri): yield
    bg=tuple((int(a.arka_renk.lstrip('#')[i:i+2],16)/255)**2.2 for i in (0,2,4))
    bpy.ops.mesh.primitive_plane_add(size=2,location=(0,4,2.5),rotation=(math.pi/2,0,0))
    back=bpy.context.view_layer.objects.active; back.name='Derin stüdyo fonu'; back.scale=(15,9,1)
    back.data.materials.append(mat('Koyu fon',tuple(c*.32+.012 for c in bg)))
    bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,0))
    floor=bpy.context.view_layer.objects.active; floor.name='Cilalı yansıma zemini'; floor.scale=(12,12,1)
    floor.data.materials.append(mat('Koyu grafit cila',tuple(c*.38+.012 for c in bg),.82,.12))
    def light(name,pos,power,size,color):
        data=bpy.data.lights.new(name,'AREA'); data.energy=power; data.shape='DISK'; data.size=size; data.color=color
        obj=bpy.data.objects.new(name,data); bpy.context.collection.objects.link(obj); obj.location=pos; aim(obj,target); obj.visible_glossy=False; return obj
    yield
    key=light('Ana softbox',(-3,-4,height+2),950,4,PRESETS[a.tur][3])
    light('Mavi dolgu',(3,-2,height*.8+1),650,3,(.52,.72,1))
    light('Arka kenar ışığı',(1,3,height+1),1250,2.2,(.75,.87,1))
    strip=light('Gezen parlama şeridi',(-3,-2,height+1),1600,.2,(1,.88,.68))
    strip.data.shape='RECTANGLE'; strip.data.size=.16; strip.data.size_y=max(3,height*1.5)
    strip.keyframe_insert('location',frame=1); strip.location.x=3; strip.keyframe_insert('location',frame=sc.frame_end)
    if a.isik_gecisi:
        key.data.color=(.58,.73,1); key.data.keyframe_insert('color',frame=1)
        key.data.color=(1,.67,.42); key.data.keyframe_insert('color',frame=sc.frame_end)
    yield
    camdata=bpy.data.cameras.new('Hero kamera'); cam=bpy.data.objects.new('Hero kamera',camdata)
    bpy.context.collection.objects.link(cam); sc.camera=cam
    camdata.lens=PRESETS[a.tur][0]; camdata.dof.use_dof=True
    focus=bpy.data.objects.new('Odak',None); bpy.context.collection.objects.link(focus); focus.location=target
    camdata.dof.focus_object=focus; camdata.dof.aperture_fstop=7.1
    radius=max(12 if rh>rw else 7.5,width*(4.8 if rh>rw else 2.6))
    for frame,t in ((1,0),(sc.frame_end,1)):
        ang=math.radians(-8+16*t)
        cam.location=(radius*math.sin(ang),-radius*math.cos(ang)*(1-.08*t),target[2]+height*(.12+.08*t))
        aim(cam,target); cam.keyframe_insert('location',frame=frame); cam.keyframe_insert('rotation_euler',frame=frame)
    durum['sonuc'] = (sc,rw,rh)
    canli_goster('RENDERED') if a.canli and not a.canli_ayri else None
    yield

def finish_render(a,sc,rw,rh):
    import bpy
    a.cikti.parent.mkdir(parents=True,exist_ok=True)
    frames=a.hazirlik/'kareler'; frames.mkdir(exist_ok=True)
    sc.render.filepath=str(frames/'kare_')
    print(f'RENDER {rw}x{rh}, {sc.frame_end} kare, {sc.render.engine}',flush=True)
    if a.canli and not a.canli_ayri:
        def start_bridge_render():
            try:
                canli_render(animasyon=True, bitince=lambda: complete_render(a,sc,frames))
            except Exception:
                import traceback
                canli_render_hata(traceback.format_exc())
            return None
        bpy.app.timers.register(start_bridge_render, first_interval=1.5)
        return
    if not bpy.app.background:
        def completed(_scene):
            bpy.app.handlers.render_complete.remove(completed)
            bpy.app.handlers.render_cancel.remove(cancelled)
            complete_render(a,sc,frames)

        def cancelled(_scene):
            bpy.app.handlers.render_complete.remove(completed)
            bpy.app.handlers.render_cancel.remove(cancelled)
            print('RENDER İPTAL EDİLDİ',flush=True)

        def start_render():
            for window in bpy.context.window_manager.windows:
                for area in window.screen.areas:
                    if area.type == 'VIEW_3D':
                        area.spaces.active.region_3d.view_perspective = 'CAMERA'
                        area.spaces.active.shading.type = 'RENDERED'
            window = bpy.context.window
            area = next((area for area in window.screen.areas if area.type == 'VIEW_3D'), None)
            if area is None:
                raise RuntimeError('Canlı render için 3D Viewport bulunamadı')
            bpy.app.handlers.render_complete.append(completed)
            bpy.app.handlers.render_cancel.append(cancelled)
            with bpy.context.temp_override(window=window, area=area):
                bpy.ops.render.render('INVOKE_DEFAULT', animation=True)
            return None

        bpy.app.timers.register(start_render, first_interval=1.5)
        return
    bpy.ops.render.render(animation=True)
    complete_render(a,sc,frames)

def complete_render(a,sc,frames):
    import bpy
    ffmpeg=shutil.which('ffmpeg') or '/opt/homebrew/bin/ffmpeg'
    codec=['-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p'] if a.test or a.onizleme else ['-c:v','prores_ks','-profile:v','3','-pix_fmt','yuv422p10le']
    subprocess.run([ffmpeg,'-y','-hide_banner','-loglevel','error','-framerate','30','-i',str(frames/'kare_%04d.png'),*codec,str(a.cikti)],check=True)
    if a.test:
        contact=Path(__file__).parent/'test'/f'sinema-{a.girdi.stem}-temas.jpg'; contact.parent.mkdir(exist_ok=True)
        step=(sc.frame_end-1)/5
        filt='+'.join(f'eq(n\\,{round(k*step)})' for k in range(6))
        subprocess.run([ffmpeg,'-y','-hide_banner','-loglevel','error','-framerate','30','-i',str(frames/'kare_%04d.png'),'-vf',f"select='{filt}',scale=270:-2,tile=3x2:nb_frames=6:padding=6:margin=6",'-frames:v','1',str(contact)],check=True)
        print(f'TEMAS {contact}',flush=True)
    print(f'BİTTİ {a.cikti}',flush=True)
    if a.canli and not a.canli_ayri:
        shutil.rmtree(a.hazirlik, ignore_errors=True)
    if a.canli_ayri and a.kapat and not bpy.app.background:
        def quit_after_render():
            bpy.ops.wm.quit_blender()
            return None
        bpy.app.timers.register(quit_after_render, first_interval=3.0)

if __name__=='__main__':
    a=parse()
    if a.hazirla: prepare(a)
    elif a.hazirlik: render(a)
    else: raise SystemExit('sinema.sh üzerinden çalıştırın')
