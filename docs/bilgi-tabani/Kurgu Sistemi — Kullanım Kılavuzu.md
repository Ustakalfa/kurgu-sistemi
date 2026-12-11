---
tur: konu
etiketler: [kurgu, kilavuz]
guncellendi: 2026-11-23
---

# Kurgu Sistemi — Kullanım Kılavuzu

Yerel kurgu hattının tek giriş noktası `kurgu` komutudur. İş akışı, araç listesinden değil; önce işi tanımlayıp sonra doğru hattı seçmekten başlar.

> [!important] Altın kurallar
> - Çıktı 4K'dır: dikey **2160×3840**, yatay **3840×2160**.
> - Export ve render yalnızca kullanıcının açık onayıyla alınır.
> - Blender'ın her adımı ekranda, canlı köprü üzerinden görünür.
> - 16 GB bellek sınırında GPU/ağır işler **tek tek** yürütülür.
> - Teslimden önce `teslim-ses` ve tüm dosyalarda tam teknik tarama zorunludur.
> - API anahtarı isteyen araç ya da hizmet kullanılmaz.

## Hızlı başlangıç

```sh
kurgu
kurgu durum
kurgu akis
kurgu yardim <araç>
```

- `kurgu`: tüm araçları, kısa iş tanımlarını ve örnek komutları gösterir.
- `kurgu durum`: hazır/eksik bileşenleri ve test kapsamını gösterir; üretim testi başlatmaz.
- `kurgu akis`: yaygın iş türlerinin kısa uçtan uca akışlarını gösterir.
- `kurgu yardim <araç>`: seçilen aracın parametrelerini ve kullanımını açar; örneğin `kurgu yardim sinema.sh`.

## Ne yapmak istiyorum? → araç

| İş | Komut / araç | Not |
| --- | --- | --- |
| Çekimi incelemek, sahne bulmak | `ffprobe`, `scenedetect`, `cekim-kontrol` | Önce teknik durumu ve seçilebilir anları görün. |
| Sessizlikleri ayıklamak, kesmek | `auto-editor`, `filmcraft-ac`, `filmcraft-cli` | FilmCraft canlı uygulamada çalışır. |
| Altyazı çıkarmak | `whisper-cli` | Model dosyası ayrıca seçilir. |
| Konuşma sesini temizlemek | `ses-temizle` | DeepFilter ile temizler ve teslim sesine yaklaştırır. |
| Müzik/jingle üretmek | `muzik-uret`, `jingle.sh` | Yerel, sözsüz müzik tercih edilir. |
| Kapak ya da ürün görseli | `mflux-generate-z-image-turbo`, `realesrgan-ncnn-vulkan`, `studyo.sh` | Son boyutta yazı okunurluğunu kontrol edin. |
| 3B ürün veya sinema planı | `urun3d.sh`, `blender-ac`, `sinema.sh` | Sahne canlı kurulur; render ayrı onay kapısıdır. |
| Efekt ve grafik | `effectcraft-cli`, `npx remotion`, `npx hyperframes` | API anahtarlı araç kullanmayın. |
| Sabitleme, takip, temizlik | `sabitle.sh`, `takip.py`, `temizle.sh` | Ağır işlemleri sıraya koyun. |
| Teslim denetimi | `teslim-ses`, `kanca-denetle`, `cekim-kontrol`, `ffprobe` | Her teslimde ses + tam tarama yapılır. |

## Tarifler

### Talking-head Reels

1. Çekimi ve klasörü tarayın.

   ```sh
   ffprobe girdi.mp4
   cekim-kontrol cekimler/
   ```

2. Sesi temizleyin ve sessizlikleri kaba kurgu için ayıklayın.

   ```sh
   ses-temizle girdi.mp4 -o temiz.mp4 --guc 80
   auto-editor temiz.mp4
   ```

3. FilmCraft'ı açıp kesimi canlı uygulamada tamamlayın.

   ```sh
   filmcraft-ac
   filmcraft-cli temiz.mp4
   ```

4. Altyazı/kancayı denetleyin; model yolunu kendi dosyanızla verin.

   ```sh
   whisper-cli -m model.bin -f ses.wav
   kanca-denetle "İlk satır | İkinci satır"
   ```

5. Kullanıcı 4K export onayını verdikten sonra teslim sesini uygulayın ve tarayın.

   ```sh
   teslim-ses export.mp4 -o teslim.mp4
   ffprobe teslim.mp4
   ```

### Uzun kayıttan shorts

1. Anlam haritası için sahneleri ve konuşma bloklarını çıkarın.

   ```sh
   scenedetect -i uzun-kayit.mp4 detect-content list-scenes
   auto-editor uzun-kayit.mp4
   ```

2. **Anlam haritasından bir short aday listesi hazırlayın ve kullanıcı onayı olmadan aday seçimini kesinleştirmeyin.** Onaylanan anları FilmCraft'ta açın.

   ```sh
   filmcraft-ac
   filmcraft-cli uzun-kayit.mp4
   ```

3. Her kısa video için altyazı ve kanca kontrolünü yapın.

   ```sh
   whisper-cli -m model.bin -f short-ses.wav
   kanca-denetle "Kanca satırı | Destek satırı"
   ```

4. Her onaylı 4K export için sesi normalleştirin ve teknik taramayı tekrarlayın.

   ```sh
   teslim-ses short-export.mp4 -o short-teslim.mp4
   ffprobe short-teslim.mp4
   ```

### Ürün tanıtımı (Blender canlı)

1. Ürün modelini veya stüdyo görselini hazırlayın.

   ```sh
   urun3d.sh model.glb urun --canli
   # veya
   studyo.sh urun.png ilan.png --tur urun
   ```

2. Blender'ı açık, görünür köprüde başlatın ve sahneyi adım adım kurun.

   ```sh
   blender-ac
   sinema.sh urun.glb onizleme.mp4 --mod model --onizleme --canli
   ```

3. Ekrandaki sahne ve animasyon önizlemesini inceleyin; render için kullanıcı onayı alın.

   ```sh
   # Sahne-hazır durumunda: kullanıcı onayı beklenir
   ```

4. Onaydan sonra bekleyen renderı başlatın, ardından kurguyla birleştirin.

   ```sh
   blender-render
   filmcraft-cli render.mov
   ```

5. Teslim sesini ve tam taramayı yapın.

   ```sh
   teslim-ses render.mov -o teslim.mov
   ffprobe teslim.mov
   ```

### Kapak

1. Yerel görsel üretin.

   ```sh
   mflux-generate-z-image-turbo --prompt "Ürünü öne çıkaran temiz kapak" --output kapak.png
   ```

2. Gerekirse büyütün.

   ```sh
   realesrgan-ncnn-vulkan -i kapak.png -o kapak-buyuk.png
   ```

3. Son hedef boyutta yazı ve kontrast okunurluğunu denetleyin.

   ```sh
   ffprobe kapak-buyuk.png
   ```

### Müzik

1. Ağır yerel modelin ilk hazırlanması yaklaşık 5 dakika sürebilir; bu sırada başka GPU işi başlatmayın. Sözsüz, 15 saniyelik taslağı üretin.

   ```sh
   muzik-uret "sıcak caz, piyano, hafif ritim" muzik.wav --sure 15 --bpm 100 --sozsuz
   ```

2. Konuşma altındaki seviyeyi dengeleyin ve video teslim sesini uygulayın.

   ```sh
   teslim-ses girdi.mp4 -o teslim.mp4
   ```

### Ses temizleme

1. Gürültü azaltma gücünü seçerek sesi temizleyin; `--guc` 0–100 arasıdır.

   ```sh
   ses-temizle girdi.mp4 -o temiz.mp4 --guc 80
   ```

2. Çıktıyı teslim standardında ölçün.

   ```sh
   teslim-ses temiz.mp4 --olc
   ```

### Teslim kontrolü

1. Kullanıcı 4K export/render için açıkça onay verdiyse doğru yönü dışa aktarın.

   ```sh
   # Dikey: 2160×3840 | Yatay: 3840×2160
   ```

2. Ses standardını uygulayın: hedef −14 LUFS, true peak üst sınırı −1 dBTP.

   ```sh
   teslim-ses export.mp4 -o teslim.mp4
   ```

3. Kancayı, çekimleri ve teslim dosyasını tam tarayın.

   ```sh
   kanca-denetle "İlk satır | İkinci satır"
   cekim-kontrol teslimler/
   ffprobe teslim.mp4
   ```

## Bilinen sınırlar

- FilmCraft'ın true-peak sonucu teslim standardı yerine geçmez; export sonrasında mutlaka `teslim-ses` çalıştırın.
- Metal ilk derlemede bekleme yaşanabilir; GPU işlerini tek tek çalıştırın.
- Yerel hatta Türkçe vokal üretimi yoktur; `muzik-uret` sözsüz kullanım içindir.
- EffectCraft'ta keying ve takip özelliği yoktur.
- Renk düzeltmede ΔE hedefi henüz yerleşmiş/doğrulanmış değildir; görsel kontrol ve ölçüm birlikte gerekir.

## Kurulum ve güncelleme

Depo: [github.com/Ustakalfa/kurgu-sistemi](https://github.com/Ustakalfa/kurgu-sistemi). Araçları kurmak ve güncel bileşenleri kuru çalıştırmayla görmek için:

```sh
./kurulum.sh --araclar
./senkronla.sh --kuru
```

GitHub'a gönderim yapılmaz; `push` yalnızca kullanıcı aynı mesajda açıkça **“push et”** derse yapılır.

## İlgili

[Blender Canlı Sistemi](<../Blender Canlı Sistemi.md>) · Kurgu Dersleri · [Craft Uygulamaları Rehberi](<Craft Uygulamaları Rehberi.md>) · [Sinema Kalitesi Sistemi](<Sinema Kalitesi Sistemi.md>) · [Kurgu Efekt Kataloğu](<../Kurgu Efekt Kataloğu.md>) · [Kurgu & Reklam — Çekirdek Kurallar](<Kurgu & Reklam — Çekirdek Kurallar.md>) · Geliştirilen Sistemler · Müzik & Yaratım
