# Apple M4 / 16 GB için 3D tur hattı

## Durum

- Brush resmi [v0.3.0 macOS arm64 sürümü](https://github.com/ArthurBrussee/brush/releases/tag/v0.3.0) `bin/brush_app` konumuna indirildi. Yayınlanan SHA-256 değeriyle eşleşti: `65b2631398c839be3c1d4d7160fe2326389dec87830aac0710985e6690a1048c`.
- `/opt/homebrew/bin/colmap -h` ve `bin/brush_app --help` başarılı çalıştı. FFmpeg ve ffprobe mevcut. Tam görüntü işleme ve eğitim, gerçek video bulunmadığından **denenmedi**.
- Brush macOS arm64 paketi bulunduğu için Cargo derlemesi veya OpenSplat kurulumu gerekmedi.

## Kullanım

Telefonla sabit bir nesne/alan çevresinde yavaşça dönerek 20–40 saniyelik video çekin. Işık ve odak sabit olsun; hareket bulanıklığını ve hareketli insanları azaltın. Videoyu bu klasöre kopyalayın:

```bash
./tur.sh cekim.mp4 ornek-is
./tur.sh cekim.mp4 ornek-is-200 --kare 200
```

İş adı yalnızca harf, sayı, `_` ve `-` içerebilir. Aynı iş adıyla ikinci kez çalıştırılmaz; farklı ad seçin. `isler/<is-adi>/images` kareleri, `database.db` eşleşmeleri, `sparse/0` kamera modelini, `exports/tur_10000.ply` beklenen 3DGS sonucunu içerir. Brush son dosyayı üretmezse eğitim günlüğünü ve `exports/` klasörünü inceleyin.

Betik FFmpeg ile video süresine göre eşit zaman aralıklı en çok 150 kare çıkarır, görüntü uzun kenarını en çok 1600 piksele indirir. COLMAP CPU SIFT özellik çıkarma, ardışık eşleştirme ve `mapper` çalıştırır. Ardından Brush görüntü arayüzü açmadan 10.000 adım eğitim yapar ve PLY dışa aktarır. Brush için `--max-splats 2000000` sınırı, 16 GB birleşik bellekte başlangıç ayarıdır; garanti değildir. Bellek yetmezse betikte sınırı ve kare sayısını düşürün. Kamera çözümü başarısızsa ışık, örtüşme ve sahne dokusunu iyileştirerek yeni video çekin.

PLY dosyasını tarayıcıda [SuperSplat Editor](https://playcanvas.com/supersplat/editor) ile açabilirsiniz. Bu üçüncü taraf web uygulamasına dosya yüklemeden önce veri gizliliği koşullarını değerlendirin. [Brush web görüntüleyicisi](https://brush-viewer.com/) de bir seçenektir; PLY uyumluluğu bu kurulumda denenmedi.

## 4K dikey kamera uçuşu

Araştırılan yerel yol: [KIRI 3DGS Render Blender eklentisi](https://github.com/Kiri-Innovation/3dgs-render-blender-addon) PLY içe aktarma, animasyon ve render sunduğunu belirtiyor. Blender ve eklenti burada kurulmadı; bu iş akışı **doğrulanmadı**. Eklentiyi kurup PLY'yi içe aktarın, kamerayı sahne içinde bir eğri boyunca anahtar karelerle hareket ettirin, çıktı çözünürlüğünü **2160 × 3840** ve kare hızını örneğin 30 fps yapın. Önce kısa düşük çözünürlüklü kare dizisi alın; sonuç uygunsa PNG kare dizisini 4K render edin ve yerel FFmpeg ile kodlayın:

```bash
ffmpeg -framerate 30 -i 'kareler/%04d.png' -c:v libx265 -pix_fmt yuv420p -crf 20 ucus-4k-dikey.mp4
```

Blender eklentisinin Apple M4/Metal üzerinde 4K render başarımı ve Brush PLY uyumluluğu **doğrulanmadı**. Bu çözünürlükte bellek baskısı veya çok uzun render süresi olabilir. Brush CLI yardımında kamera yolu/video dışa aktarımı görünmüyor; bu nedenle Brush içi kayıt bu kurulumda önerilmiyor.

## Disk, lisans ve sınırlar

- Brush ikilisi yaklaşık 40 MB sıkıştırılmıştır; kareler, COLMAP veritabanı ve PLY toplamı çekime göre birkaç GB olabilir. Başlamadan önce en az **10 GB boş alan** ayırmak makul bir tahmindir, kesin gereksinim değildir.
- [Brush](https://github.com/ArthurBrussee/brush/blob/v0.3.0/LICENSE): Apache-2.0. [COLMAP](https://github.com/colmap/colmap/blob/main/COPYING.txt): BSD tarzı lisans. [FFmpeg](https://ffmpeg.org/legal.html): derleme seçeneklerine göre LGPL/GPL; yerel derlemenin ayrıntılarını `ffmpeg -L` ile kontrol edin. [Blender](https://www.blender.org/about/license/): GPL. KIRI eklentisinin lisansını kurmadan önce deposundan ayrıca kontrol edin.
- 16 GB birleşik bellek ve Metal performansı veri kümesine bağlıdır. Tek çevre turu kapalı/örtülü yüzeyleri yaratmaz. Videodan kamera bulma ve eğitim burada gerçek veriyle doğrulanmadı. Bir sonraki gerçek test için kullanıcıdan telefonla çekilmiş 20–40 saniyelik, nesnenin veya alanın etrafında dönülen video gerekir.
