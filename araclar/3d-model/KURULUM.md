# Ürün 3D modeli hattı

## Açık Blender'da adımlı çalışma

`./urun3d.sh /yol/model.glb urun --canli` optimizasyonu açık Blender oturumuna gönderir. `--video` da eklenirse video sahnesi aynı köprüde ayrıca kurulur. İçe aktarma, zemin kesme, ölçekleme, üçgen azaltma, doku, dışa aktarma ve sahne kurulumu Türkçe durum metinleriyle görünür. Poster ve video renderları onay kapısında durur; her aşama için **ayrı bir terminalde** `../blender/canli/bin/blender-render` çalıştırın. `urun3d.sh` render sonucu gelene kadar bekler; video istenmişse posterden sonra ikinci onay gerekir. Canlı oturum için ekranda Blender ve `../blender/canli` köprüsü gerekir. Arka plan yolu `--canli` verilmediğinde aynıdır.

Bu klasörde `./urun3d.sh <klasor|video|tek-foto|model> <is-adi> [--yol foto|tek] [--boyut-cm 12] [--ucgen 50000] [--detay medium] [--maske] [--zaman-asimi 120] [--zemin-tut] [--model-girdi dosya] [--video]` çalışır. İş adı ASCII harf, rakam, `_` veya `-` içerir. `--boyut-cm`, modelin **en uzun kenarını** santimetre olarak ayarlar; fiziksel ürün ölçüsünü girin. Çıktılar `cikti/<is-adi>/` içindedir. Fotoğraf yolunda `--zaman-asimi` dakika cinsindendir (varsayılan 120); süre dolunca Object Capture hata koduyla çıkar. `.processingComplete` başarıyla, `.requestError` ve `.processingCancelled` hata koduyla çıkar; kabuk hattı yalnızca başarılı işlemden sonra Blender adımlarına geçer. Varsayılan zemin temizliği Blender içinde alt geniş düzlemi z dilimlerinden saptayıp kırpar ve en büyük bağlı mesh bileşenini tutar; `--zemin-tut` bunu kapatır.

| Dosya | Kullanım |
| --- | --- |
| `<is-adi>.glb` | Web, `<model-viewer>`, Shopify/WooCommerce/Ikas/Ticimax özel sayfa alanları |
| `<is-adi>.usdz` | iPhone/iPad AR Quick Look |
| `poster.png` | Yüklenmeden önce görünen ürün görseli |
| `onizleme.html` | Sabit `@google/model-viewer` 4.4.0, kamera ve AR düğmesi |
| `olculer.json` | Üçgen sayısı, fiziksel boyut ve ara dosya yolları |
| `TASLAK.txt` | Yalnızca tek fotoğraftan çıkarılan tahmini model |

GLB, `gltf-transform` ile Draco ve WebP içerir; 5 MB üstündeyse dokular 2048'den 1024 piksele düşürülür. 5 MB hâlâ aşılırsa komut açıkça uyarır. `-ham.glb` sıkıştırılmamış ara sürümdür; platformun Draco/WebP uzantısını kabul etmediği durumlarda deneyin. USDZ, Blender'dan ayrı dışa aktarılır. Yüklemeden önce iki dosyayı da cihazda kontrol edin.

## Kurulum

macOS Apple Silicon, Blender 5.3, Xcode komut satırı araçları, FFmpeg, Node.js ve Python 3.12 ile denendi. Bu makinede ikili araçlar zaten kurulu. Temiz kurulum için:

```sh
cd ~/.local/share/kurgu-araclar/3d-model
brew install blender ffmpeg node uv
xcode-select --install
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements-mac.txt
npm install --no-save @gltf-transform/cli@4.5.1
./scripts/build-swift.sh
```

`torchmcubes` bu Mac için gerekli değil: vendordaki TripoSR, `scikit-image` CPU marching cubes kullanır. CUDA zorunlu bir modül kurulmaz. İlk tek fotoğraf çalışmasında TripoSR ağırlıkları (~1.6 GB) `.cache/huggingface` içine, küçük arka plan silme modeli `.cache/rembg` içine indirilir. Sonraki çalışmalarda önbellekten yüklenir.

### Tek fotoğraf modeli seçimi

[Hunyuan3D-2mini](https://github.com/Tencent-Hunyuan/Hunyuan3D-2) 0.6B şekil modeli sunuyor ve ana proje macOS desteği belirtiyor. Ancak aynı deponun doku rasterizer kurulumu [CUDA uzantısı](https://github.com/Tencent-Hunyuan/Hunyuan3D-2/blob/main/hy3dgen/texgen/custom_rasterizer/setup.py) içeriyor. [Hunyuan3D-2.1](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1) 3.3B şekil modeli ve daha ağır bir doku hattı kullanıyor; resmi kurulum CUDA 12.4 PyTorch ile test edilmiş ve [gereksinimlerde `cupy-cuda12x`](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1/blob/main/requirements.txt) var. Bu makinede `torch.backends.mps.is_available()` sonucu `False`; iki modelin MPS üzerinde şekil+doku yolunu burada doğrulayamadım ve CUDA bağımlılıklarını kurmadım. [TripoSR](https://github.com/VAST-AI-Research/TripoSR) CPU üzerinde bu ortamda çalıştığı için `--yol tek` onu kullanır. Çıktı yalnızca taslaktır.

## Kullanım

```sh
# A: aynı ürünün 20–200 ayrı fotoğrafı veya bir video
./urun3d.sh /yol/urun-fotograflari fincan --yol foto --detay medium --maske --boyut-cm 12
./urun3d.sh /yol/urun-donusu.mp4 fincan-video --yol foto --boyut-cm 12

# B: tek kareden tahmini taslak
./urun3d.sh ~/.local/share/kurgu-araclar/ornek-girdiler/kahve.png kahve-taslak --yol tek --boyut-cm 12

# C: eldeki OBJ, GLB, GLTF, PLY veya USD ailesi modeli
./urun3d.sh /yol/model.glb urun --boyut-cm 18 --ucgen 50000

# Mevcut Object Capture USDZ çıktısından devam (Object Capture yeniden çalışmaz)
./urun3d.sh cikti/sentetik-kupa/sentetik-kupa-capture.usdz sentetik-kupa-temiz --model-girdi cikti/sentetik-kupa/sentetik-kupa-capture.usdz --boyut-cm 14

# Zemini özellikle korumak için --zemin-tut ekleyin.

# İsteğe bağlı 2160 × 3840, 360° dikey dönüş videosu
./urun3d.sh /yol/model.glb urun-video --video
```

`--video`, `../blender/sinema.sh --mod model` varsa onu kullanır; yoksa `scripts/video.py` ile Blender kareleri oluşturup FFmpeg ile MP4 yapar. Tam 4K render uzun ve disk tüketimi yüksek olabilir. Bu oturumda tam video renderı çalıştırılmadı.

Önizlemeyi `file://` ile değil HTTP üzerinden açın:

```sh
cd cikti/kahve-taslak
python3 -m http.server 8000
# Tarayıcı: http://localhost:8000/onizleme.html
```

## Telefonla çekim

1. Ürünü mat ve sade bir zemine koyun. Telefon lensini temizleyin; pozlama ve odağı kilitleyin. Yumuşak, sabit ışık kullanın; sert gölge ve yansımayı azaltın.
2. Döner tabla kullanıyorsanız ürünü **20 konumda** çevirin; kamera yüksekliğini alçak, orta ve yüksek olmak üzere **3 kez** değiştirin. Böylece yaklaşık **60 farklı açı** elde edilir. Ürün kadrajın çoğunu kaplasın, her kare net olsun. Arka plan sabit ve düz renkli olsun; tabla üzerindeki işaretler ürüne göre hareket etmesin.
3. Alternatif olarak ürün sabitken kamera ile etrafında dolaşın. Fotogrametri eşleştirmesi döner tablaya göre daha güvenilir olabilir. Üst, yan ve erişilebiliyorsa alt yüzü görün; gizlenen yüzleri ayrıca çekin. Yakın açılar arasında yeterli örtüşme bırakın.
4. Video için yavaş, sabit hızda en az 10 saniye çekin. Araç FFmpeg ile saniyede 2 kare alır ve keskinlik skoruna göre bulanıkları ayıklar. 20–200 kullanılabilir kare gerekir. Görüntü çok hızlı akarsa fotoğraf yolunu tercih edin.
5. Parlak metal, ayna yüzeyi, saydam cam, ince tel, yumuşak tüy ve tamamen desensiz yüzeyler Object Capture için zordur. Geçici mat kaplama veya desenli geçici işaretler yardımcı olabilir; ürünün satış görseline uygunluğu için son dokuya geri dönmek gerekebilir. Tek fotoğraf yolu görünmeyen yüzleri **tahmin eder** ve gerçek ürün ölçüsü/şekli yerine geçmez.

## Siteye ekleme

- **Shopify:** Ürün → Medya bölümüne GLB'yi yükleyin; desteklenen temada 3D gösterimini kontrol edin. Yerel ürün medyası GLB/USDZ kabul eder. Yüklenen optimize GLB reddedilirse `-ham.glb` deneyin; dosya boyutunu ve görüntüyü yeniden kontrol edin. [Shopify ürün medya türleri](https://help.shopify.com/en/manual/products/product-media/product-media-types), [3D model rehberi](https://help.shopify.com/en/partners/manage-clients-stores/creating-media/3d-models/creating-3d-models).
- **WooCommerce:** Tema ürün sayfasına `<model-viewer>` bileşeni ekleyin veya GLB destekleyen bir 3D/AR eklentisi kullanın. Üç dosyayı aynı HTTPS klasöründe sunun ve `src`, `ios-src`, `poster` yollarını ürün URL'lerine çevirin. [WooCommerce Arty 3D Viewer](https://woocommerce.com/products/arty-3d-viewer/).
- **Ikas / Ticimax:** Temanın özel HTML/JS veya ürün içerik alanı izin veriyorsa `onizleme.html` içindeki `<script>` ve `<model-viewer>` kodunu ürün şablonuna taşıyın; GLB/USDZ/poster için herkese açık HTTPS URL'leri kullanın. Tema HTML'i temizliyorsa tema geliştiricisi/özel uygulama entegrasyonu gerekir. Bu iki platformda yerel GLB yükleme davranışı bu oturumda doğrulanmadı.
- **iPhone AR:** `ios-src` herkese açık HTTPS USDZ'ye işaret etmeli. Gerçek iPhone'da AR düğmesini, ölçeği ve yere oturmayı kontrol edin. [model-viewer AR belgeleri](https://modelviewer.dev/examples/augmentedreality/).

## Süreler ve doğrulama durumu

| Aşama | Yaklaşık süre / bu oturum |
| --- | --- |
| 60 fotoğraf çekimi | 10–20 dk; sentetik 60 açılı kupa renderı yaklaşık 3 dk |
| Object Capture | Donanım ve detaya göre 10–60+ dk; **bu Codex oturumunda desteklenmedi** (`PhotogrammetrySession.isSupported == false`) |
| Tek fotoğraf TripoSR CPU | İlk model indirimi yaklaşık 2–3 dk; önbellekle işleme ve mesh birkaç saniye; Blender ve poster birkaç saniye |
| GLB/USDZ/poster | Model karmaşıklığına göre saniyeler–dakikalar |
| 4K dikey video | 72–90 kare için makineye göre dakikalar–saatler; 540×960 kısa önizleme (6 kare) başarılı. 2160×3840 iki karelik deneme CPU süresi nedeniyle ilk kare bitmeden durduruldu; tam 4K çıktı doğrulanmadı. |

Object Capture Metal erişimi olan Claude kabuğunda 60 sentetik fotoğrafla çalıştı ve 25.000 üçgenli `cikti/sentetik-kupa/sentetik-kupa-capture.usdz` dosyasını üretti; eski ikili dosyayı yazdıktan sonra askıda kaldı ve elle sonlandırıldı. Swift çıkış ve zaman aşımı düzeltmesi burada derlendi, ancak Metal olmadığı için yeni ikilinin Object Capture işlemi burada doğrulanamadı. Mevcut USDZ ile Blender hattı çalıştırıldı; `cikti/sentetik-kupa-temiz/` altında GLB, USDZ, poster ve önizleme üretildi. Poster görsel olarak incelendi; kupa altındaki geniş zemin diski görünmüyor. Metal erişimi olan **Claude kabuğunda** yeni ikiliyi uçtan uca doğrulamak için:

```sh
cd ~/.local/share/kurgu-araclar/3d-model
./scripts/build-swift.sh
./urun3d.sh test/synthetic-photos sentetik-kupa --yol foto --detay reduced --boyut-cm 14
```

Tek fotoğraf çıktısı `TASLAK.txt` ve önizleme uyarısıyla işaretlenir. Gerçek fotoğraflı ürün için yüzey, kulp, alt yüz, renk ve AR ölçüsü insan gözüyle onaylanmadan yayına alınmamalıdır.
