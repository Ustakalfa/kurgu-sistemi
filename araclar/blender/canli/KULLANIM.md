# Blender canlı köprüsü

`canli/bin/blender-ac [sahne.blend]` köprü yoksa arayüzlü Blender açar. Açık köprüye kod göndermek için:

```sh
canli/bin/blender-calistir -c "bpy.ops.mesh.primitive_cube_add(); print('Küp eklendi')"
canli/bin/blender-calistir -c "bpy.ops.object.light_add(type='AREA', location=(2, -3, 5)); bpy.context.object.data.energy=800"
canli/bin/blender-calistir betik.py
```

Kodda `bpy`, `mathutils`, `math`, `Path`, `sahne_temizle()`, `canli_goster('MATERIAL'|'RENDERED')`, `canli_adimlar([(etiket, fonksiyon), ...], bekleme=1.2, sonra=None)` ve `canli_render(animasyon=True, bitince=...)` hazırdır. Adım çalıştırıcı her fonksiyonu ayrı zamanlayıcı çağrısında yürütür, durum metnini ve görünümü yeniler; hata olursa `giden/render-bitti.json` dosyasına yazar. `--render-bekle` render sonucunu, `--zaman-asimi 600` saniye sınırını belirler. Çıktılar `canli/giden/`, işlenmiş kodlar `canli/islenen/` altındadır.

Ürün dönüşü:

```sh
./sinema.sh urun.glb test/urun-canli.mp4 --mod model --onizleme --canli
```

`--canli` aynı Blender oturumunu kullanır; sahne adım adım kurulur, kamera görünümünde kısa animasyon önizlemesi oynar ve onay bekler. `canli/bin/blender-render` komutu bekleyen renderı başlatır; `--zaman-asimi SN` ile bekleme sınırı ayarlanır. `--onaysiz-render` eski doğrudan render davranışını açar. `--adim-bekleme SN` adımların arasındaki süreyi belirler; `0` beklemeyi kaldırır. Eski ayrı pencere davranışı için `--canli-ayri` kullanın. `--kapat` yalnızca ayrı pencere modunda çalışır. Blender yolu için `BLENDER_BIN` ayarlanabilir.

`./urun-donus.sh girdi.png cikti.mov --canli` ve `./yorunge-video.sh cikti.mp4 --canli` aynı köprüde adımlı kurulum ve render onayı kullanır.
