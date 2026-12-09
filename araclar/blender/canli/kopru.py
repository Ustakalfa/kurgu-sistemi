"""Açık Blender oturumunda dosya kuyruğundan Python çalıştırır."""
import contextlib
import io
import json
import math
from pathlib import Path
import shutil
import time
import traceback

import bpy
import mathutils

ROOT = Path(__file__).resolve().parent
for directory in ('gelen', 'giden', 'islenen'):
    (ROOT / directory).mkdir(exist_ok=True)


def _yaz(ad, ok, cikti='', hata=''):
    hedef = ROOT / 'giden' / ad
    gecici = hedef.with_suffix(hedef.suffix + '.tmp')
    gecici.write_text(json.dumps({'ok': ok, 'cikti': cikti, 'hata': hata}, ensure_ascii=False), encoding='utf-8')
    gecici.replace(hedef)


def canli_durum(metin):
    for window in bpy.context.window_manager.windows:
        try:
            window.workspace.status_text_set(metin)
        except Exception:
            pass
        for area in window.screen.areas:
            if area.type == 'VIEW_3D':
                area.header_text_set(metin)
            area.tag_redraw()


def canli_onay_bekle(fonksiyon):
    if not callable(fonksiyon):
        raise TypeError('Bekleyen render çağrılabilir olmalı')
    canli_goster('RENDERED')
    bpy.app.driver_namespace['claude_bekleyen_render'] = fonksiyon
    canli_durum('Sahne hazır — render için onay bekleniyor')
    _yaz('sahne-hazir.json', True, 'Sahne hazır — render için onay bekleniyor')


def canli_render_hata(hata):
    _yaz('render-bitti.json', False, '', hata)


def canli_adimlar(adimlar, bekleme=1.2, sonra=None):
    """Sahne adımlarını ayrı Blender zamanlayıcı çağrılarında yürüt."""
    if bekleme < 0:
        raise ValueError('bekleme negatif olamaz')
    adimlar = list(adimlar)
    index = 0

    def ilerle():
        nonlocal index
        try:
            if index < len(adimlar):
                etiket, fonksiyon = adimlar[index]
                canli_durum(f'Adım {index + 1}/{len(adimlar)} — {etiket}')
                fonksiyon()
                index += 1
                canli_durum(f'Adım {index}/{len(adimlar)} — {etiket}')
                return max(bekleme, 0.001)
            canli_durum('Sahne kurulumu tamamlandı')
            if sonra:
                sonra()
        except Exception:
            canli_durum('Sahne kurulumu sırasında hata oluştu')
            canli_render_hata(traceback.format_exc())
        return None

    bpy.app.timers.register(ilerle, first_interval=0.001)


def sahne_temizle():
    for scene in bpy.data.scenes:
        scene.camera = None
        scene.world = None
    for collection in (bpy.data.objects, bpy.data.meshes, bpy.data.curves,
                       bpy.data.materials, bpy.data.lights, bpy.data.cameras,
                       bpy.data.images, bpy.data.actions, bpy.data.worlds):
        for item in list(collection):
            try:
                collection.remove(item, do_unlink=True)
            except TypeError:
                collection.remove(item)


def canli_goster(mod='MATERIAL'):
    if mod not in ('MATERIAL', 'RENDERED'):
        raise ValueError('mod MATERIAL veya RENDERED olmalı')
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == 'VIEW_3D':
                area.spaces.active.shading.type = mod
                if window.scene.camera:
                    area.spaces.active.region_3d.view_perspective = 'CAMERA'
                area.tag_redraw()


_render_active = False


def canli_render(animasyon=True, bitince=None):
    global _render_active
    if _render_active:
        raise RuntimeError('Bir render zaten sürüyor')
    pencere_alan = next(((w, a) for w in bpy.context.window_manager.windows
                         for a in w.screen.areas if a.type == 'VIEW_3D'), None)
    if pencere_alan is None:
        raise RuntimeError('3D Viewport bulunamadı')
    for name in ('render-bitti.json', 'render-iptal.json'):
        (ROOT / 'giden' / name).unlink(missing_ok=True)

    def temizle():
        global _render_active
        _render_active = False
        for handler, fn in ((bpy.app.handlers.render_complete, tamam),
                            (bpy.app.handlers.render_cancel, iptal)):
            if fn in handler:
                handler.remove(fn)

    def tamam(_scene):
        temizle()
        output = io.StringIO()
        try:
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                if bitince:
                    bitince()
            _yaz('render-bitti.json', True, output.getvalue())
        except Exception:
            _yaz('render-bitti.json', False, output.getvalue(), traceback.format_exc())

    def iptal(_scene):
        temizle()
        _yaz('render-iptal.json', False, '', 'Render iptal edildi')

    bpy.app.handlers.render_complete.append(tamam)
    bpy.app.handlers.render_cancel.append(iptal)
    _render_active = True
    try:
        window, area = pencere_alan
        with bpy.context.temp_override(window=window, area=area):
            bpy.ops.render.render('INVOKE_DEFAULT', animation=animasyon)
    except Exception:
        temizle()
        raise


def _yokla():
    try:
        (ROOT / 'kalp').touch()
        for dosya in sorted((ROOT / 'gelen').glob('*.py')):
            output = io.StringIO()
            try:
                kod = dosya.read_text(encoding='utf-8')
                alan = {'__name__': '__canli__', '__file__': str(dosya),
                        'bpy': bpy, 'mathutils': mathutils, 'math': math, 'Path': Path,
                        'sahne_temizle': sahne_temizle, 'canli_goster': canli_goster,
                        'canli_render': canli_render, 'canli_render_hata': canli_render_hata,
                        'canli_adimlar': canli_adimlar, 'canli_onay_bekle': canli_onay_bekle, 'canli_durum': canli_durum}
                with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                    exec(compile(kod, str(dosya), 'exec'), alan)
                _yaz(dosya.stem + '.json', True, output.getvalue())
            except Exception:
                _yaz(dosya.stem + '.json', False, output.getvalue(), traceback.format_exc())
            finally:
                shutil.move(str(dosya), str(ROOT / 'islenen' / dosya.name))
            for window in bpy.context.window_manager.windows:
                for area in window.screen.areas:
                    area.tag_redraw()
    except Exception:
        traceback.print_exc()
    return 0.3


try:
    bpy.context.workspace.status_text_set('Claude köprüsü açık')
except Exception:
    pass
try:
    bpy.context.preferences.view.use_translate_new_dataname = False
except Exception:
    pass
bpy.app.timers.register(_yokla, first_interval=0.3, persistent=True)
