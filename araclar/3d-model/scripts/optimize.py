"""Run inside Blender: import, normalize, decimate, export and render a product."""
import bpy, bmesh, sys, os, json, math
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
canli = '--canli' in argv
if canli: argv.remove('--canli')
source, outdir, name, size_cm, target, route, keep_ground = argv
keep_ground = bool(int(keep_ground))
target = int(target)
size_m = float(size_cm) / 100.0

def hazirla():
    global meshes, lo, hi, before, after, rawglb, usdz, scene, camera, world, center_z, height
    os.makedirs(outdir, exist_ok=True)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)


def ice_aktar():
    global meshes, lo, hi, before, after, rawglb, usdz, scene, camera, world, center_z, height
    ext = os.path.splitext(source)[1].lower()
    if ext in ('.usd', '.usdz', '.usdc', '.usda'):
        bpy.ops.wm.usd_import(filepath=source)
    elif ext == '.obj':
        bpy.ops.wm.obj_import(filepath=source)
    elif ext in ('.glb', '.gltf'):
        bpy.ops.import_scene.gltf(filepath=source)
    elif ext == '.ply':
        bpy.ops.wm.ply_import(filepath=source)
    else:
        raise RuntimeError('Desteklenmeyen model: ' + ext)

    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    if not meshes:
        raise RuntimeError('Mesh bulunamadı')
    # Apply any parent transforms and make meshes independent of nonmesh hierarchy.
    for o in meshes:
        world = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = world
        if route == 'tek':
            # TripoSR treats the photographed face as a vertical front plane.
            # Product photos of tabletop objects need that face pointing upward.
            from mathutils import Matrix
            o.matrix_world = Matrix.Rotation(-math.pi / 2, 4, 'X') @ o.matrix_world
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    # GLB imports can duplicate vertices at every UV seam (or even each triangle).
    # Welding coincident positions keeps UV loops while allowing decimation to stay closed.
    for o in meshes:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()


def zemin_kes():
    global meshes, lo, hi, before, after, rawglb, usdz, scene, camera, world, center_z, height
    # Remove low, broad scan-table geometry while preserving the main product shell.
    # Inspect narrow height bands; a sudden footprint contraction near the bottom
    # identifies the top of a scanned support disk.
    if not keep_ground and route != 'tek':
        for o in meshes:
            if len(o.data.vertices) < 100: continue
            bpy.ops.object.select_all(action='DESELECT')
            o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
            zs = [v.co.z for v in o.data.vertices]
            low, high = min(zs), max(zs)
            height = high - low
            if height <= 0: continue
            bands = []
            for i in range(20):
                points = [v.co for v in o.data.vertices if low + height*i/20 <= v.co.z < low + height*(i+1)/20]
                if len(points) < 10: bands.append(None); continue
                bands.append((max(v.x for v in points)-min(v.x for v in points),
                              max(v.y for v in points)-min(v.y for v in points)))
            base = next((b for b in bands[:2] if b), None)
            cutoff = None
            if base:
                for i in range(1, 5):
                    b = bands[i]
                    if b and max(b[0]/max(base[0],1e-9), b[1]/max(base[1],1e-9)) < 0.72:
                        cutoff = low + height*i/20
                        break
            if cutoff is None: continue
            bm = bmesh.new(); bm.from_mesh(o.data)
            bmesh.ops.bisect_plane(bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                dist=1e-6, plane_co=(0,0,cutoff), plane_no=(0,0,1), clear_inner=True)
            # Drop isolated fragments, retaining the largest connected shell.
            seen=set(); groups=[]
            for v in bm.verts:
                if v in seen: continue
                group=[]; stack=[v]; seen.add(v)
                while stack:
                    q=stack.pop(); group.append(q)
                    for edge in q.link_edges:
                        other=edge.other_vert(q)
                        if other not in seen: seen.add(other); stack.append(other)
                groups.append(group)
            if groups:
                biggest=max(groups,key=len)
                bmesh.ops.delete(bm, geom=[v for g in groups if g is not biggest for v in g], context='VERTS')
            bm.to_mesh(o.data); bm.free(); o.data.update()
            print('Zemin kırpıldı:', o.name, 'eşik=', round(cutoff,5))



def bounds():
    pts = [o.matrix_world @ Vector(corner) for o in meshes for corner in o.bound_box]
    return Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))), \
           Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))


def olcekle():
    global meshes, lo, hi, before, after, rawglb, usdz, scene, camera, world, center_z, height
    lo, hi = bounds()
    longest = max(hi[i] - lo[i] for i in range(3))
    if longest <= 0: raise RuntimeError('Modelin boyutu sıfır')
    scale = size_m / longest
    for o in meshes: o.scale *= scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    lo, hi = bounds()
    offset = Vector((-(lo.x + hi.x)/2, -(lo.y + hi.y)/2, -lo.z))
    for o in meshes: o.location += offset
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)


def ucgen_azalt():
    global meshes, lo, hi, before, after, rawglb, usdz, scene, camera, world, center_z, height
    def tris(o): return sum(max(1, len(p.vertices)-2) for p in o.data.polygons)
    before = sum(tris(o) for o in meshes)
    if before > target:
        ratio = target / before
        for o in meshes:
            if tris(o) < 8: continue
            bpy.ops.object.select_all(action='DESELECT')
            o.select_set(True); bpy.context.view_layer.objects.active = o
            mod = o.modifiers.new('Urun3D poligon azaltma', 'DECIMATE')
            mod.ratio = ratio
            bpy.ops.object.modifier_apply(modifier=mod.name)
    after = sum(tris(o) for o in meshes)
    lo, hi = bounds()
    # Decimation can remove the original lowest vertex; seat the final mesh again.
    offset = Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
    for o in meshes: o.location += offset
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)

def doku_hazirla():
    global meshes, lo, hi, before, after, rawglb, usdz, scene, camera, world, center_z, height

    # Downscale source textures; keep material nodes and UVs for both formats.
    for image in bpy.data.images:
        if image.source == 'FILE' and image.has_data and max(image.size) > 2048:
            factor = 2048 / max(image.size)
            image.scale(max(1, round(image.size[0]*factor)), max(1, round(image.size[1]*factor)))
            image.pack()


def disa_aktar():
    global meshes, lo, hi, before, after, rawglb, usdz, scene, camera, world, center_z, height
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    rawglb = os.path.join(outdir, name + '-ham.glb')
    usdz = os.path.join(outdir, name + '.usdz')
    bpy.ops.export_scene.gltf(filepath=rawglb, export_format='GLB', use_selection=True,
        export_apply=True, export_image_format='AUTO')
    bpy.ops.wm.usd_export(filepath=usdz, selected_objects_only=True,
        export_materials=True, export_uvmaps=True, export_textures_mode='NEW',
        usdz_downscale_size='CUSTOM', usdz_downscale_custom_size=2048)

def studio_kur():
    global meshes, lo, hi, before, after, rawglb, usdz, scene, camera, world, center_z, height

    # Add a white studio only after export.
    bpy.ops.object.select_all(action='DESELECT')
    lo, hi = bounds()
    center_z = (lo.z + hi.z) / 2
    height = hi.z - lo.z
    camera_data = bpy.data.cameras.new('Poster camera')
    camera = bpy.data.objects.new('Poster camera', camera_data)
    bpy.context.collection.objects.link(camera)
    camera.location = (size_m*2.6, -size_m*3.3, size_m*2.1)
    look = Vector((0, 0, center_z)) - camera.location
    camera.rotation_euler = look.to_track_quat('-Z', 'Y').to_euler()
    camera_data.type = 'ORTHO'
    camera_data.ortho_scale = max(size_m*2.5, height*2.4)
    bpy.context.scene.camera = camera
    world = bpy.data.worlds.new('Beyaz studio')
    bpy.context.scene.world = world
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (1, 1, 1, 1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6
    for label, location, power, area in [
        ('Ana ışık', (size_m*2, -size_m*2, size_m*4), 10, size_m*3),
        ('Dolgu ışığı', (-size_m*2, -size_m, size_m*2), 5, size_m*2)]:
        data = bpy.data.lights.new(label, 'AREA'); data.energy = power; data.shape = 'DISK'; data.size = area
        ob = bpy.data.objects.new(label, data); bpy.context.collection.objects.link(ob); ob.location = location
        ob.rotation_euler = (Vector((0,0,center_z)) - ob.location).to_track_quat('-Z','Y').to_euler()
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 16
    scene.render.image_settings.file_format = 'PNG'
    scene.render.film_transparent = False
    scene.render.resolution_x = 1200; scene.render.resolution_y = 1200; scene.render.resolution_percentage = 100
    scene.render.filepath = os.path.join(outdir, 'poster.png')

def poster_render():
    global meshes, lo, hi, before, after, rawglb, usdz, scene, camera, world, center_z, height
    bpy.ops.render.render(write_still=True)


def olculeri_yaz():
    global meshes, lo, hi, before, after, rawglb, usdz, scene, camera, world, center_z, height
    with open(os.path.join(outdir, 'olculer.json'), 'w') as f:
        json.dump({'input_triangles': before, 'output_triangles': after,
            'dimensions_m': [hi[i]-lo[i] for i in range(3)],
            'raw_glb': rawglb, 'usdz': usdz}, f, indent=2)
    print('URUN3D_METRICS', json.dumps({'input_triangles':before,'output_triangles':after,'dimensions_m':[hi[i]-lo[i] for i in range(3)]}))

if canli:
    canli_adimlar([
        ('Sahne temizleniyor', hazirla),
        ('Ham tarama içe alındı', ice_aktar),
        ('Zemin kesildi', zemin_kes),
        (f'Ölçek {size_cm} cm ve yere oturtma', olcekle),
        ('Üçgen azaltma tamamlandı', ucgen_azalt),
        ('Doku hazırlandı', doku_hazirla),
        ('GLB ve USDZ dışa aktarıldı', disa_aktar),
        ('Poster stüdyosu kuruldu', studio_kur),
    ], sonra=lambda: canli_onay_bekle(lambda: canli_render(animasyon=False, bitince=olculeri_yaz)))
else:
    for stage in (hazirla, ice_aktar, zemin_kes, olcekle, ucgen_azalt,
                  doku_hazirla, disa_aktar, studio_kur, poster_render, olculeri_yaz):
        stage()
