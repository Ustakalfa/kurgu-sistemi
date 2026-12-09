# Blender Canlı Sistemi

Blender üretim hattı, ürün ve sahne işlerini açık Blender penceresinde adım adım kurar. Kullanıcı işlemleri izler; render için açık onay verir.

## Ne işe yarar?

- Ürün modelleme, stüdyo görseli ve dönüş videosu hazırlama.
- `sinema.sh` modlarıyla sinema sahnesi kurma.
- `urun3d.sh` ile tarama veya 3B model optimizasyonu.

## Çalışma kuralı

- Bütün Blender işlemleri açık pencerede görünür yürütülür.
- Kullanıcı onay vermeden render alınmaz. Varsayılan akışta onay kapısı vardır.
- Ekransız (`-b`) çalıştırma yalnız kullanıcı açıkça isterse kullanılır.
- GPU kullanan işler tek tek yürütülür.

## Mimari ve komutlar

`araclar/blender/canli/kopru.py`, `bpy.app.timers` ile yaklaşık 0,3 saniyede bir `canli/gelen/*.py` kuyruğunu işler. Sonuçları `giden/*.json` içine yazar; `kalp` dosyası oturumun çalıştığını bildirir. Bu çalışma dosyaları depoya alınmaz.

`blender-ac` açık Blender oturumunu başlatır. `blender-calistir betik.py` bir adımı oturuma gönderir. Onaydan sonra `blender-render` bekleyen renderı başlatır. Bu komutlar `~/.local/bin` altında exec sarmalayıcılarıdır; sembolik bağlantı kullanılmaz, çünkü kök yol çözümlemesi bozulur.

Ortak yardımcılar: `canli_adimlar`, `canli_goster`, `canli_render`, `canli_onay_bekle`, `sahne_temizle`. Temel seçenekler: `--canli`, `--canli-ayri`, `--onaysiz-render`, `--adim-bekleme`. Onay kapısını kaldıran seçenek yalnız açık kullanıcı talebiyle kullanılmalıdır.

## Bilinen tuzaklar

- Türkçe arayüzde `use_translate_new_dataname=False` kullanın. Aksi durumda düğüm adları çevrilip `KeyError` doğabilir. Düğümleri mümkünse türe göre bulun.
- Köprü bağlamında `bpy.context.object` olmayabilir; etkin nesneyi `view_layer.objects.active` üzerinden seçin.
- Cycles Metal ilk çalışmada `MTLCompilerService` derlemesi için birkaç dakika bekleyebilir. Bu sırada köprü yanıtı gecikebilir.
- Render sırasında viewport `RENDERED` görünümünde kalırsa GPU yükü artar; `SOLID` görünümüne alın.

## Doğrulama

Önce `blender-ac` ile pencerenin ve köprünün açıldığını görün. Küçük bir betiği `blender-calistir` ile gönderin ve sahnedeki değişikliği gözleyin. Render isteyen adımda onay kapısını, sonra `blender-render` komutunu ayrı ayrı doğrulayın. Kaynaklar ve ayrıntılar: [Blender araç kılavuzu](../araclar/blender/canli/KULLANIM.md).
