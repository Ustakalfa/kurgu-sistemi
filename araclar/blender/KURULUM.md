# Sinema: genel hero planı

`sinema.sh GİRDİ ÇIKTI --mod model|nesne|sahne` Blender ile 30 fps reklam planı üretir. Varsayılan süre **6 saniye**. Dikey `--oran 9:16` 2160×3840, yatay `--oran 16:9` 3840×2160 piksel üretir. Normal çıktı ProRes 422 HQ `.mov`, `--onizleme` dörtte bir boyutta H.264 `.mp4`, `--test` CPU Cycles ile uzun kenarı 480 piksel H.264 `.mp4` üretir. `--test` ayrıca `test/sinema-<girdi-adı>-temas.jpg` altı kareli temas tabakasını yazar. Çıktı uzantısını seçilen codec ile eşleştirin.

Blender 5.x, `ffmpeg` ve nesne/sahne modları için `~/.local/share/kurgu-araclar/derinlik/venv` içindeki Depth Anything V2 Small gerekir. `--mod model` derinlik ağına ihtiyaç duymaz. Farklı kurulum yolları için `BLENDER_BIN`, `DEPTH_DIR`, `DEPTH_PYTHON` ortam değişkenlerini kullanın.

## Canlı render

`--canli` mevcut Blender köprüsünü kullanır (gerekirse arayüzlü Blender açar). Sahne kurulumu 3D Viewport'ta Türkçe durum metinleriyle adım adım görünür. Kamera kurulduktan sonra görünüm kameraya ve render önizlemesine geçer; animasyon yaklaşık 3 saniye oynatılıp ilk kareye döner. Ardından animasyon render penceresinde izlenir. Adımlar arası bekleme varsayılan 1,2 saniyedir; `--adim-bekleme 0` beklemeyi kaldırır. Render tamamlanınca video (ve `--test` için temas tabakası) hazırlanır, terminale `BİTTİ` yazılır. İş bitene kadar beklenir ve Blender açık kalır. Köprünün doğrudan kullanımı için [canli/KULLANIM.md](canli/KULLANIM.md) dosyasına bakın. Eski ayrı pencere davranışı `--canli-ayri` ile seçilir; `--canli-ayri --kapat` başarılı bitişten 3 saniye sonra Blender'ı kapatır.

```sh
./sinema.sh urun.glb test/urun-canli.mp4 --mod model --onizleme --canli
```

## Modlar

- `--mod model`: GLB, GLTF, OBJ, USD, USDZ ağını içe alır, yere oturtur ve gerçek 3D dönüş sağlar. `--yay 360` tam turdur; örneğin `--yay 120` seçilen yayı döndürür. Üç ışık, hareketli şerit ışık, parlak zemin, gölge ve hafif yükselen kamera kullanılır. Alan ışıklarının parlak yüzeyde doğrudan görünürlüğü kapalıdır; ürünün aydınlatması ve zemindeki ürün yansıması korunur.
- `--mod nesne`: Gerçek alfa kanalı olan kesilmiş PNG gerekir. Derinlikten yoğun 2.5D ağ çıkarır; yaklaşık 32° kamera yayı, yanal kayma, yaklaşma ve hafif nesne salınımı kullanır. Koyu arka yüz ve açı sınırı kenarları saklar. Parlak zemin, gölge, gradyan fon ve bokeh içerir. Alan ışıklarının zemindeki doğrudan yansıması kapalıdır.
- `--mod sahne`: Tam PNG/JPG/WebP fotoğrafı derinliğe göre kabartır. Derinlik sıçramalarındaki yüzleri keser ve arkaya fotoğraf dolgusu koyar. `--hareket dolly-in|yanal|orbit|tilt-yukari` seçilebilir. `--kadraj-x -1…1` dikey planda konuyu sola/sağa alır. `--isik-huzmesi`, `--isik-gecisi`, `--buhar` isteğe bağlıdır.

`--tur` ışık rengi, fon paleti, lens, kabartı, süre ve varsayılan hareketi seçer: `urun`, `mucevher`, `yiyecek-icecek`, `bina`, `ic-mekan`, `mekan`, `portre`, `logo`. `magaza` ve `yiyecek` takma adları da geçerlidir. `--sure` saniyeyi, `--arka-renk '#101c32'` fon paletini değiştirir. `--oran 1:1` ve `4:5` de kullanılabilir.

## Claude kabuğunda önizleme ve 4K

```sh
cd ~/.local/share/kurgu-araclar/blender
./sinema.sh ~/.local/share/kurgu-araclar/urun-studyo/test/ayrik.png test/mucevher-onizleme.mp4 --mod nesne --tur mucevher --onizleme
./sinema.sh ~/.local/share/kurgu-araclar/urun-studyo/test/ayrik.png test/mucevher-4k.mov --mod nesne --tur mucevher --oran 9:16
./sinema.sh ~/.local/share/kurgu-araclar/ornek-girdiler/bina-dis.png test/bina-4k.mov --mod sahne --tur bina --oran 16:9 --hareket tilt-yukari --isik-gecisi
```

## Her tür için örnek

```sh
./sinema.sh urun.glb test/urun-360.mov --mod model --tur urun --yay 360
./sinema.sh yuzuk.usdz test/yuzuk-120.mov --mod model --tur mucevher --yay 120
./sinema.sh urun-kesim.png test/urun.mov --mod nesne --tur urun
./sinema.sh yemek.png test/yemek.mov --mod sahne --tur yiyecek-icecek --buhar --isik-gecisi --oran 16:9
./sinema.sh bina-dis.png test/bina.mov --mod sahne --tur bina --hareket tilt-yukari --oran 16:9
./sinema.sh daire-salon.png test/salon.mov --mod sahne --tur ic-mekan --hareket dolly-in --isik-huzmesi --oran 16:9
./sinema.sh restoran.png test/mekan.mov --mod sahne --tur mekan --hareket yanal --oran 16:9
./sinema.sh portre-kesim.png test/portre.mov --mod nesne --tur portre
./sinema.sh logo-kesim.png test/logo.mov --mod nesne --tur logo --arka-renk '#152742'
```

Eski `urun-donus.sh GİRDİ ÇIKTI` çağrısı nesne/ürün ayarına yönlenir. Metal aygıtı varsa normal render EEVEE ışın izleme ve 128 örnek kullanır; Metal yoksa CPU Cycles 96 örneğe geçer ve çok daha uzun sürer. İkisinde de AgX ve motion blur açıktır; Cycles denoiser açıktır. Test render CPU Cycles, 12 örnek ve denoiser kullanır. 4K çözünürlük düşük çözünürlüklü fotoğrafa yeni ayrıntı eklemez. Tek fotoğrafla gerçek yan/arka geometri üretilemez; tam 360° dönüş için model modu gerekir.

Yatay bir tam fotoğraftan dikey plan üretirken kadraj merkezden daralır; kenardaki konu kesilebilir. `--kadraj-x 0.5` kadrajı sağa taşıyabilir. Dikey sahne için kaynağın dikey hazırlanması daha iyi sonuç verir.

## Canlı render onayı

`sinema.sh ... --canli` sahneyi açık Blender’da adım adım kurar ve animasyon önizlemesinden sonra durur. Hazır durumunda `canli/giden/sahne-hazir.json` oluşur. Renderı yalnızca `canli/bin/blender-render` başlatır; `--zaman-asimi SN` bekleme süresini ayarlar. Eski otomatik davranış için `--onaysiz-render` kullanın.

`urun-donus.sh` ve `yorunge-video.sh` için `--canli` açık köprüde adımlı kurulum ve aynı onay komutunu kullanır.
