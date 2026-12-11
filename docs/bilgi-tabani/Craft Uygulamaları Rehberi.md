---
tur: kavram
etiketler: [kurgu, filmcraft, effectcraft, soundcraft, photocraft, vectorcraft, araclar]
guncellendi: 2026-11-19
---

# Craft uygulamaları: video kurgu ekibi için kullanım rehberi

> **Canlı izleme kuralı — 19 Kasım 2026 (kullanıcı kararı):** Craft ailesindeki her kurgu ve tasarım işi **canlı modda, uygulama ekranda açık** yapılır; kullanıcı her adımı anlık izler. Başta `craft-ac <film|effect|sound|photo|vector>` (FilmCraft: `filmcraft-ac proje.fcproj`) ile aç ve öne getir; düzenlemeleri canlı köprüden (MCP `filmcraft`, diğerlerinde `--bridge`) parça parça gönder. `filmcraft-headless` ve köprüsüz arka plan `*-cli run` toplu işleri kullanılmaz (yalnız ölçüm/inceleme ya da kullanıcı açıkça isterse). Export yine yalnız onayla.

> **Sürüm güncellemesi — 5 Kasım 2026:** FilmCraft 0.17.1, EffectCraft 0.21.1, SoundCraft 0.17.1, PhotoCraft 0.20.2, VectorCraft 0.21.1 ve PdfCraft 0.18.2. Önceki 31 Ekim testleri tarihsel kayıt olarak aşağıda korunur.

## Tur 3 özeti (5 Kasım 2026)

- “Bir Nokta” denetimi araç rolünü düzeltti: **yazı/hareketli grafik Remotion'da, ışık/efekt GLSL shader'da** üretilir. EffectCraft metin ve uzun ışık sahnesinin ana aracı değildir; hız gereken kısa alfa/glow katmanında yardımcıdır.
- DeepFilterNet'in Python sürümü macOS'ta `torchaudio.backend`/`DataLoader` nedeniyle çalışmıyor. Güvenilir yol resmî Rust 0.5.6 ikilisidir; giriş 16-bit olmalıdır.
- FilmCraft ana çizelgedir: sahneler ProRes 422 HQ 4K25, işlemler tek `run` + `file.save`, A1'de yalnız final miks; renk LUT'u yalnız çekime uygulanır.
- Ayrıntılı matris, kalite kapıları ve açık sorunlar: [Sinema Kalitesi Sistemi](<Sinema Kalitesi Sistemi.md>).

> İnceleme tarihi: 31 Ekim 2026. Bu rehber `storytold` GitHub kuruluşundaki `main` dalı, açık issue’lar ve FilmCraft `v0.10.0`–`v0.15.0` sürüm notları salt okunarak hazırlanmıştır. Belgeler salt okundu; kurulum ve testler ayrı bölümde kaydedildi. Komut kimlikleri yalnız kaynakta görülen adlarla yazılmıştır.

## Kurulum durumu ve doğrulama (31 Ekim 2026)

| Uygulama | Kurulu sürüm | CLI durumu |
|---|---|---|
| FilmCraft | 0.15.0 | `~/.local/bin/filmcraft-cli` 0.15.0 |
| EffectCraft | 0.19.0 | `~/.local/bin/effectcraft-cli` 0.19.0; SHA256 doğrulandı |
| SoundCraft | 0.15.0 | `~/.local/bin/soundcraft-cli` 0.15.0; SHA256 doğrulandı |
| PhotoCraft | 0.18.0 | `~/.local/bin/photocraft-cli` → uygulama içindeki CLI sembolik bağı; 948 komut |
| VectorCraft | 0.19.0 | `~/.local/bin/vectorcraft-cli` 0.19.0; SHA256 doğrulandı |
| PdfCraft | 0.16.1 | Kurulu |
| ArtCraft Launcher | 0.11.1 | Kurulu |

Bu sürümlerin tamamı 31 Ekim 2026 itibarıyla GitHub'daki en son sürümdür. DaVinci Resolve kaldırılmıştır; CapCut 9.5.0 kurulu durur.

FilmCraft CLI resmî GitHub sürümünden 0.10.0 → 0.15.0 güncellendi; SHA256 ve imza doğrulandı. Eski sürüm `~/.local/bin/filmcraft-cli.yedek-0.10.0` konumunda. Komut sayısı 701 → 711; on yeni komut eklendi, kaldırılan yok. EffectCraft 0.19.0, SoundCraft 0.15.0 ve VectorCraft 0.19.0 resmî sürümleri de SHA256 doğrulamasıyla `~/.local/bin` konumuna kuruldu ve yerel CLI tarifleriyle test edildi.

**Headless test:** `file.newProject` + `file.saveAs`, `file.import`, 3840×2160/25 fps `file.newSequence`, iki `timeline.place`, ripple `timeline.delete`, `sequence.setWorkArea`, `sequence.duplicateFrames`, `file.save`, kare render ve 1 saniyelik 4K25 ProRes export geçti. Son export 4,3 saniye sürdü; `prores`, `yuv422p10le`, 3840×2160, 25/1 doğrulandı.

**Tek çalışma dersi:** Ayrı CLI çağrıları arasında durum korunmaz. `filmcraft-cli --project p.fcproj import` tek başına projeyi kaydetmez. Çok adımlı işi tek `run script.jsonl` çağrısında yürütüp sonunda `file.save` kullan.

**Canlı bağlantı:** FilmCraft 0.13'ten itibaren uygulama ve CLI aynı `FILMCRAFT_CONTROL_TOKEN` değerini (64 hex) almadıkça kontrol sunucusu kapalıdır. Eski `open -a FilmCraft --args --control 9876` + `filmcraft-cli mcp --bridge` düzeni `control authentication failed` verir. Anahtar `~/.config/filmcraft/control-token` konumunda, izin 600; değeri kasaya veya depoya yazılmaz. `~/.local/bin/filmcraft-ac [proje.fcproj|medya]` uygulamayı anahtarla ve `--control 9876` ile açar (`FILMCRAFT_PORT` portu değiştirir). `~/.local/bin/filmcraft-kopru` CLI'yı anahtarla çalıştırır. Kullanıcı kapsamındaki Claude MCP `filmcraft`: `filmcraft-kopru mcp --bridge 127.0.0.1:9876`. Canlı `inspect` ve `ui_screenshot` çalıştı; anahtarsız deneme reddedildi. Yeni ayar yeni Claude oturumlarında geçerlidir. MCP `ui_screenshot` parametreleri `max_side`, `panel`; `path` yoktur, görüntü base64 döner. Kurgu kararı için Kurgu Ustalığı Rehberi ve Kurgu Dersleri de okunur.

## Uygulamalı test sonuçları (31 Ekim 2026)

### FilmCraft 0.15.0

- Çok adımlı güvenilir tarif tek `run` içinde `file.newProject` → içe aktarma → 3840×2160/25 fps, 48 kHz sekans → yerleştirme → `file.saveAs` zinciridir; ayrı çağrılar belleği paylaşmaz.
- Uçtan uca testte ana video kaynak sesi kapalı olarak V1'e, EffectCraft alfa V2'ye, VectorCraft alfa yeni V3 izine, SoundCraft miksi A1'e yerleştirildi.
- EffectCraft ve VectorCraft ProRes 4444 katmanları videonun üstünde doğru alfa kompoziti verdi; 960×540 denetim kareleri yaklaşık 0,7–0,85 saniyede oluştu.
- `timeline.delete` ripple, çalışma alanı, yinelenen kare denetimi, kayıt, kare render ve 4K25 ProRes dışa aktarma testleri geçti.
- Canlı mod yalnız uygulama ve CLI aynı `FILMCRAFT_CONTROL_TOKEN` değerini aldığında açılır; anahtarsız bağlantı reddedilir ve anahtar kasaya yazılmaz.

### EffectCraft 0.19.0

- `--empty run --commands ... --save-as ...` tarifiyle 4K25/6 sn kompozisyon, Türkçe başlık, keyframe, Easy Ease, blur, glow, grain, precomp ve expression üretildi.
- 308 efekt ve sekiz metin animasyonu preseti listelendi; `fadeUpCharacters` harf bazlı selector, opacity ve position ile gerçek projede çalıştı.
- Maske koordinatları comp-space değil layer-space'tir; komut başarılı görünse de ilk maske yazıyı kesti, `render-frame` denetimiyle düzeltildi.
- ProRes 4444 alfa çıktı 3840×2160, 25 fps, 6 sn ve `yuva444p12le` olarak doğrulandı; opak ProRes 422 HQ ile H.264 çıktıları da geçti.
- Lottie dışa aktarma Noise/Glow ve adjustment layer'ı taşımaz; metin animasyonu `textAsShapes` ile statik bake olur.
- Tek teslimde doğrudan `render` daha sade; seri teslimde durum ve log görünürlüğü için render queue uygundur, fakat aynı output ayarını ikinci kez vermek “nothing to change” hatası üretir.

### SoundCraft 0.15.0

- Güvenilir oturum tarifi `script ... --save proje.scraft`; ayrı çalıştırmada `--in` gerekir ve izler sıra numarasıyla değil kalıcı kimlikle hedeflenir.
- Video içe aktarma görüntüye ek olarak ayrı bir ses izi oluşturur; kaynak sesi mikse katmamak için `mix.mute {"tracks":[8],"value":true}` kullanıldı.
- Düzeltilmiş konuşma zinciri: 80 Hz high-pass; 50 Hz notch (`q:8`); expander/gate (`threshold:-45`, `ratio:4`, `range:20`, `release:150`); de-esser (`freq:6500`, `threshold:-30`, `range:8`); compressor (`threshold:-24`, `ratio:3`, `attack:5`, `release:120`, `makeup:4`).
- Maximizer varsayılan `threshold:0` ile kazanç yükseltmez; çalışan ayar `threshold:-8`, `ceiling:-1.2`, `release:60` oldu. `threshold:-10` ise −12,2 LUFS ile fazla yüksek çıktı.
- Müzik −6 dB temel seviyede, konuşma boyunca −18 dB otomasyonla tutuldu; sonuç −13,9 LUFS-I, LRA 6,3 ve −2,8 dB tepe olarak ölçüldü.
- SoundCraft'ta denoise/spectral eklentisi yoktur; geniş bant gürültü önce başka araçla temizlenir. Ağır 50 Hz uğultuda iki kademeli high-pass ve `q:10` notch denenir.
- Final 48 kHz/24-bit WAV olarak alınır; FilmCraft'ta özgün sesler susturulup miks zaman sıfırına hizalanır ve çıktı yeniden loudness ölçümünden geçirilir.

### PhotoCraft 0.18.0

- `~/.local/bin/photocraft-cli` uygulama içindeki çalıştırılabilir dosyaya sembolik bağdır; `run` içindeki komutlar tek çağrıda uygulanıp `.pcraft`, PSD veya raster çıktı verir.
- 3840×2160 kapakta degrade dolgu, gömülü smart object kare, curves/vibrance, düzenlenebilir Türkçe başlık, dış kontur, gölge, vinyet ve unsharp mask çalıştı.
- Türkçe `Çağrı Işığı Öğün Şükür İğne` metni Helvetica Neue katmanında korunup `type.info` ile doğrulandı.
- `--params` ilgili `--cmd` seçeneğinden önce gelir; JPEG kalitesi `--quality 90` ile verilir.
- Batch tarifi `[id, params]` çiftlerini kabul etti ve üç kareyi başarıyla küçülttü; son okunurluk yine dışa aktarılan PNG/JPEG üzerinde gözle denetlenmelidir.
- Uçtan uca hatta FilmCraft karesi PNG alınarak PhotoCraft'ta kapak üretildi; PhotoCraft kapak, V1/V2/V3 ve A1 teslim hattının görsel teslim yüzeyidir.

### VectorCraft 0.19.0

- Tek `run --commands` tarifinde 4K şeffaf artboard, degrade rozet, kontur, pathfinder, Türkçe metin ve outline üretildi; proje, SVG, PDF ve PNG dışa aktarıldı.
- Kontur kalınlığı `stroke.set {"weight":...}` ile verilir; sezgisel `stroke.setWidth` komutu yoktur.
- Pathfinder sonrası yeni `$N.ids` sonucu hedeflenmelidir; eski nesne kimlikleri artık güvenilir değildir.
- `type.createOutlines` 69 nesneli glyph/path yapısı üretti, fakat metni düzenlenemez kıldı; canlı metinli kaynak sürüm ayrıca saklanır.
- `dither:true` degrade SVG/PDF içinde raster clip'e dönüşür; saf vektör ve EffectCraft animasyonu için dither kapatılır.
- Şeffaf PNG 3840×2160 RGBA, EffectCraft üzerinden çıkan köprü videosu ProRes 4444 `yuva444p12le` olarak doğrulandı ve FilmCraft V3 izinde doğru kompozitlendi.

## Derin tur 2 (31 Ekim 2026)

Bu bölümdeki sonuçlar gerçek çıktı ve ölçüme dayanır; yalnız komutun kabul edilmesi görsel ya da işitsel doğrulama sayılmaz. Yerel erişim anahtarlarının değeri okunmadı ve kayda alınmadı.

### Canlı modlar

| Uygulama | Port | Anahtar / bağlantı | Doğrulanan araçlar |
|---|---:|---|---|
| FilmCraft | 9876 | Yerel anahtar dosyasıyla başlatılan `filmcraft-kopru`; anahtarsız bağlantı reddedilir | Köprü, inceleme ve ekran görüntüsü |
| EffectCraft | 9877 | `effectcraft-cli mcp --bridge 9877` | 36 araç; ekran görüntüsü aracı `screenshot` |
| SoundCraft | 7801 | `soundcraft-cli mcp --connect 7801` | 17 araç; `execute` için parametre adı `command`; ses içe aktarma her zaman yeni ize gider |
| PhotoCraft | 7878 | Yerel anahtar dosyasıyla `--control-token-file`; anahtarsız bağlantı reddedilir | 26 araç; arayüz Türkçe |
| VectorCraft | 7979 | `vectorcraft-cli mcp --connect 127.0.0.1:7979` | 33 araç; yeni belge `file.new`; pencere örtülüyse `render_preview` kullan |

### Renk düzeltme: dürüst ölçümler

Orta görüntü alanında referansa göre ortalama mutlak kanal farkı düzeltmeden önce R 21,4 / G 18,6 / B 24,3 (en büyük fark 42) iken, düzeltme sonrasında R 7,9 / G 3,0 / B 10,5 (en büyük fark 25) oldu. Look sonrasında R 9,5 / G 2,9 / B 11,2; doygunluk 22,1'den 15,1'e indi (referans 13,7). Siyah kenar nötr: 6/5/6. Büyük iyileşme var; ancak hedef olan kanal başına <6 kırmızı ve mavide sağlanmadı. Renk kararı ortalama renk yerine aynı karede bölge/piksel farkıyla ölçülmeli; ince ayar için RGB eğrileri gerekir.

### Türkçe altyazı hattı

Bu FilmCraft derlemesinde `transcript.generate` yoktur; Whisper özelliği derlenmemiştir. Çalışan hat: yerel Whisper ile Türkçe ses → UTF-8 SRT → FilmCraft `captions.import`. 35 saniyelik konuşmada Whisper 13 saniye sürdü; 58 kelimede bir hata ile kelime hata oranı %1,7, Türkçe karakterler doğruydu. FilmCraft SRT içe/dışa aktarımı da doğrulandı. İlk altyazı sessizlikten başlayabildiği için başlangıçlar `silencedetect` ile hizalanmalı; kelime zamanları için Whisper'ın tam JSON çıktısı kullanılmalı.

### EffectCraft

- **Senkron yazı:** 33 kelimelik testte zamanlama en çok 1 kare, ortalama 0,455 kare saptı. Görsel düzen tek tek kelime katmanlarıyla zayıf kaldı; doğru yaklaşım tek metin katmanı ve kelime bazlı range selector içeren text animator'dır. Varsayılan 72 px Inter, 4K için küçüktür; punto açıkça verilmelidir.
- **3D:** Kartlar, kamera, ışık ve alan derinliği çalıştı; 4 saniyelik 4K render 55,24 saniye sürdü. Gelişmiş 3D işaretine değil, renderdaki parallax'a güvenin.
- **Takip:** Nokta takibi 58–63 px hata verdi; FilmCraft maske takibi daha da kötüydü (yaklaşık 1.670 px). Hareket takibi şimdilik güvenilir değildir; elle düzeltme anahtar kareleri gerekir.
- **Şablon ve vektör:** `.ectemplate` çalışır fakat FilmCraft `.fcgt` şablonuna dönüşmez. Katmanlı SVG, EffectCraft'a tek katman gelir; bağımsız animasyon için nesneleri ayrı SVG olarak dışa aktarın.
- **Efekt doğrulama listesi:** Görsel olarak doğrulananlar Lens Flare, CC Light Rays, CC Light Sweep, Glow, Add Grain, Fractal Noise, Turbulent Noise, Turbulent Displace, CC Lens, Camera Lens Blur, Shadow/Highlight ve Advanced Spill Suppressor'dır. Diğer efektler yalnız kabul edilmiş olabilir. Sentetik yeşil perde testinde Key Light başarısız oldu.
- **Render süresi:** 4K25, 6 saniye, ProRes 4444 alfa renderı yaklaşık 107 saniye (gerçek zamanın yaklaşık 18 katı) sürdü. Uzun grafiklerde süre planlanmalı; önizlemede çeyrek çözünürlük kullanılmalıdır.

### Ses temizliği hattı

`temizle.sh`: ffmpeg ile 70 Hz high-pass, 50/100 Hz bandreject ve `anlmdn`; ardından SoundCraft'ta expander/gate, 50/100 Hz notch içeren 7 bant EQ, de-esser ve compressor; son olarak `loudnorm` (−14 LUFS, −1 dBTP hedefi). Ölçülen sonuç: gürültü tabanı −40,3'ten −60,4 dB'e, konuşma −23,5'ten −14,1 LUFS'e geldi; tepe −1,4 dB, gürültüye göre iyileşme yaklaşık 29 dB. `arnndn` model gerektirdiğinden denenmedi; AU eklentisi doğrulanmadı. DeepFilterNet için Python yolu güvenilir değildir; macOS'ta çalışan ve doğrulanan çözüm resmî Rust 0.5.6 ikilisidir (`deep-filter-0.5.6-aarch64-apple-darwin`) ve 16-bit giriş ister.

### PhotoCraft şablon kapak ve VectorCraft

PhotoCraft'ta akıllı nesne ve düzenlenebilir metin kullanan `.pcraft` şablonla üç kapak üretildi; mekanizma toplu küçük resim için yeterli, tasarım henüz sadedir. `select.subject` ve Refine Edge çalıştı ama maske doğruluğu ölçülmedi. YouTube JPEG 69 KB; Instagram için 1080×1350 ve 1080×1920 çıktılar alındı. VectorCraft'ta SVG şekil adlarını korudu ve raster `<image>` içermedi; ancak EffectCraft'a aktarıldığında ayrı katmanlara bölünmez.

### Güvenilir / Sınırlı / Kullanılamaz

| Özellik | Durum | Not |
|---|---|---|
| FilmCraft çoklu kamera ses senkronu | Güvenilir | 1,32 sn kayma 33 kareyle, 0 hata bulundu. |
| Renk nötrleştirme | Sınırlı | Büyük iyileşme var; RGB kanal hedefi henüz tutmadı. |
| FilmCraft yerleşik transkript | Kullanılamaz | Bu derlemede Whisper yok. |
| Whisper → SRT → FilmCraft | Güvenilir | Türkçe karakterler ve SRT aktarımı doğrulandı. |
| Kelime senkronu | Sınırlı | Zamanı iyi; tek katmanlı tasarım tarifi eksik. |
| EffectCraft 3D | Güvenilir | Kamera parallax'ı ve DOF renderda görüldü. |
| Otomatik hareket/maske takibi | Kullanılamaz | Testlerde hata pratik kullanım eşiğinin üstünde. |
| Efekt ve keying | Sınırlı | Seçilmiş efektler görünür; keying başarısız, çoğu efekt görsel doğrulanmadı. |
| ProRes 4444 alfa render | Güvenilir | Biçim doğrulandı; süre yüksek. |
| Ses temizleme hattı | Güvenilir | Gürültü, LUFS ve tepe ölçümleriyle doğrulandı. |
| PhotoCraft şablon kapak | Sınırlı | Şablon çalışır; seçim maskesi ve veri seti toplu üretimi ölçülmedi. |
| VectorCraft SVG → EffectCraft | Sınırlı | Vektör kalır, fakat ayrı katmanlara ayrılmaz. |

### Açık kalanlar

Tek metin katmanı + animator ile kelime yazısı tasarım tarifi; RGB eğrileriyle renk ince ayarı; güvenilir hareket takibi; gerçek görüntü üstünde efekt doğrulaması; PhotoCraft veri setiyle toplu kapak; dereverb ve maske doğruluk ölçümü.

Tam otomasyon tarifleri kurgu-sistemi deposunda `sablonlar/craft-tarifler/`, ayrıntılı uygulama rehberi `docs/craft-ailesi.md` konumundadır.

## 0. Mimariyi doğru anlamak

Beş uygulamanın ortak modeli şudur: kullanıcı masaüstü arayüzünde aynı belgeyi görür; Claude ise motorun kararlı komut kayıt defterini CLI, JSON-lines kontrol kanalı veya MCP üzerinden çağırır. Headless MCP kendi belgesini bellekte açar; canlı köprü modu ise açık masaüstü uygulamasına bağlanır, böylece insan değişiklikleri anında görür. UI’ye özgü tıklama, sürükleme, menü ve ekran görüntüsü araçları genel olarak yalnız köprü modunda vardır.

Güvenli ekip standardı:

1. Her MCP sunucusunu yalnız proje klasörüne `--automation-read-root` ve çıktı klasörüne `--automation-write-root` vererek açın (FilmCraft’ın incelenen CLI’sında bu kök bayrakları görünmüyor; diğerlerinde belgeli).
2. Claude önce `command_list`/`list_commands`, sonra `doc_inspect`/`inspect_*`, sonra düzenleme komutu, en son `render_preview`/ekran görüntüsü ile doğrulama yapsın.
3. Canlı uygulama köprüleri loopback’tir. FilmCraft ve PhotoCraft ayrıca bearer/session token ister. Portu LAN’a açmayın.
4. Headless belge ile GUI’deki belge aynı süreç değildir. Kullanıcının izlemesi gerekiyorsa mutlaka masaüstünü `--control PORT` ile açıp MCP’yi o porta bağlayın.

Kaynaklar: her deponun README’sindeki “Built for agents”; `filmcraft/crates/automation/src/server.rs`; `effectcraft/docs/mcp.md`; `soundcraft/docs/mcp.md`; `photocraft/book/src/automation/mcp.md`; `vectorcraft/docs/mcp.md`.

---

## 1. FilmCraft — kurgu, renk ve teslim (Premiere Pro karşılığı)

### Ne işe yarar?

Saf Rust, profesyonel doğrusal olmayan kurgu uygulamasıdır. Source/Program monitörleri, çok izli timeline, üç nokta kurgu, ripple/roll/slip/slide/rate-stretch, nested sequence, renk paneli, efektler, altyazı ve temel/ileri ses miksini aynı projede toplar. Premiere Pro sınıfı ana kurgu merkezidir. Proje uzantısı `.fcproj`; format örnekleri `crates/format/tests/fixtures/*.fcproj` içinde görülür.

### Biçimler, 4K/25 fps ve alfa

- İçe aktarma: MP4/MOV, Matroska/WebM, AVI, MXF, MPEG-TS/PS, Ogg; H.264, HEVC, ProRes (422 Proxy–4444 XQ decode), VP8/VP9/AV1, DNxHD/DNxHR, MPEG-2/1, MJPEG; AAC/Opus/PCM/MP3/FLAC/ALAC/Vorbis/AC-3; PNG/JPEG/GIF/WebP/TIFF/BMP, animasyonlu GIF/APNG/WebP ve görüntü dizileri. RAW ve E-AC-3 yoktur.
- Medya dışa aktarma (`file.exportMedia`): H.264, HEVC (donanım yoluna bağlı), ProRes, DNxHR, APV, MJPEG, MXF OP1a/OP-Atom, PNG/TIFF/BMP/JPEG/TGA/DPX/EXR dizileri, GIF, WAV/AIFF/AAC/FLAC. README, GUI hızlı teslim listesinde ProRes 422 HQ’yu vurgular; komut şeması ayrıca `proresProfile: proxy|lt|standard|hq|4444|4444xq` ve `alpha:true` kabul eder.
- Timeline interchange: FCP 7 XML, FCPXML 1.9–1.11, OpenTimelineIO, CMX 3600 EDL, AAF ve OMF 2.0 içe/dışa aktarma.
- 4K/25 fps: `file.newSequence {width:3840,height:2160,fps:25}` ve `file.exportMedia {width:3840,height:2160,fps:25}` doğrudan desteklenir. Her kare hızı tam tamsayı tick matematiğiyle tutulur.
- Şeffaf hareketli grafik teslimi: `format:"prores", proresProfile:"4444" veya "4444xq", alpha:true`. Bu seçenek komut şemasında vardır; 4K/25 fps ile birlikte kullanılabilir.

Kaynaklar: `filmcraft/README.md` “Formats and codecs”, “Export”, “Interchange”; `filmcraft/crates/engine/src/commands.rs` satırlarında `file.newSequence` ve `file.exportMedia` şemaları; `filmcraft/crates/format`.

### CLI ve MCP

- CLI alt komut ailesi (kaynakta görülen kullanım): `commands`, `inspect`, `import`, `exec`, `export`, `render`, `mcp`; ortak seçenekler arasında `--project`, `--save`, `--save-as`, `--demo`, `--bridge`, `--compact` bulunur. Komut kataloğunun çalıştırılabilir kaynak doğrusu `filmcraft-cli commands`’dır.
- Headless MCP: `filmcraft-cli mcp --demo` (veya proje seçeneğiyle).
- Canlı uygulama: `filmcraft --control 9876`; sonra `filmcraft-cli mcp --bridge 127.0.0.1:9876`. `FILMCRAFT_CONTROL_TOKEN` aynı 64 hex token olmalıdır.
- MCP çekirdek araçları: `command_list`, `command_run`, `command_batch`, `doc_inspect`, `render_preview`; ayrıca `project_inspect`, `sequence_inspect`, `media_import`, `render_frame`. Köprüde `ui_inspect`, `ui_elements`, `ui_click`, `ui_drag`, `ui_key`, `ui_type`, `ui_screenshot`, `ui_control`.
- Kaynaklar: `filmcraft://document`, `filmcraft://commands`.

Kaynaklar: `filmcraft/.mcp.json`; `apps/filmcraft-cli/src/args.rs`; `crates/automation/src/server.rs`; `docs/control-protocol.md`; `crates/automation/src/bridge.rs`.

### Kurgu ekibinin kullanacağı doğrulanmış komutlar

Aşağıdaki örnekler MCP `command_run` mantığındaki `id + params` çiftidir. CLI eşleniği `filmcraft-cli exec <id> '<JSON>' --project proje.fcproj --save` biçimindedir.

| Komut kimliği | Temel parametreler | Kısa örnek |
|---|---|---|
| `file.newProject` | `name?` | `file.newProject {"name":"Belgesel"}` |
| `file.import` | `paths[]`, `bin?`, `imageSequence?`, `replace?` | `file.import {"paths":["/proje/medya/A001.mov"]}` |
| `file.newSequence` | `name,width,height,fps,sampleRate,video,audio,mix` | `file.newSequence {"name":"MASTER_4K25","width":3840,"height":2160,"fps":25,"sampleRate":48000}` |
| `project.inspect` | `{}` | Proje ağacı ve item kimliklerini alır. |
| `sequence.inspect` | `item?` | `sequence.inspect {"item":42}` |
| `timeline.place` | `item|items,track,audioTrack,time|seconds|frame,insert,sourceIn,duration,video,audio` | `timeline.place {"item":7,"track":"V1","audioTrack":"A1","seconds":0,"sourceIn":{"seconds":2},"duration":{"seconds":6}}` |
| `timeline.move` | `moves[{clip,track,time}],insert?,linked?,copy?` | `timeline.move {"moves":[{"clip":87,"track":"V2","time":2540160000000}]}` |
| `timeline.trim` | `clip,edge,mode,delta|deltaFrames,linked?` | `timeline.trim {"clip":87,"edge":"out","mode":"ripple","deltaFrames":-12}` |
| `timeline.razor` | `time,track?,clip?` | `timeline.razor {"time":2540160000000,"track":"V1"}` |
| `timeline.delete` | `clips[]|clip,ripple?` | `timeline.delete {"clips":[87],"ripple":true}` |
| `sequence.lift` | mevcut In/Out ve hedef izler | `sequence.lift {}` |
| `sequence.extract` | mevcut In/Out ve hedef izler | `sequence.extract {}` |
| `clip.speedDuration` | `clips?,speed,reverse,ripple,interpolation` | `clip.speedDuration {"clips":[87],"speed":50,"interpolation":"opticalFlow"}` |
| `clip.audioGain` | `clips?,mode,db,relative?` | `clip.audioGain {"clips":[88],"mode":"normalizeMax","db":-1}` |
| `effects.list` | filtre/keşif | Efekt ve parametre kimliklerini önce buradan al. |
| `effects.apply` | `clips?,effect` | `effects.apply {"clips":[87],"effect":"gaussian_blur"}` |
| `effects.setParam` | `clip,effect,param,value,time?,keyframe?` | `effects.setParam {"clip":87,"effect":"motion","param":"scale","value":110}` |
| `effects.addKeyframe` | `clip,effect,param,mask?,time?` | `effects.addKeyframe {"clip":87,"effect":"motion","param":"scale","time":2540160000000}` |
| `markers.add` | `target,time,name,comment,color,durationFrames` | `markers.add {"target":"program","name":"VFX","comment":"logo değişecek","durationFrames":25}` |
| `file.exportOtio` | `path` | `file.exportOtio {"path":"/proje/handoff/master.otio"}` |
| `file.exportOmf` | `path,sequence?,audio,audioFormat,sampleRate,bitDepth,trimAudio,handles,renderAudioEffects,breakoutToMono` | `file.exportOmf {"path":"/proje/handoff/ses.omf","audio":"separate","audioFormat":"wav","bitDepth":"24","handles":120}` |
| `file.exportAaf` | OMF’ye ek olarak video mixdown seçenekleri | `file.exportAaf {"path":"/proje/handoff/ses.aaf","audio":"separate","audioFormat":"wav","renderAudioEffects":true}` |
| `file.exportMedia` | `path,format,width,height,fps,quality,alpha,proresProfile,audio,range,wait…` | `file.exportMedia {"path":"/proje/out/master_4k25.mov","format":"prores","proresProfile":"4444","alpha":true,"width":3840,"height":2160,"fps":25,"audio":true,"wait":true}` |
| `jobs.list` / `jobs.cancel` | `{}` / iş kimliği | `jobs.cancel {"job":12}` |
| `file.saveAs` | `path` | `file.saveAs {"path":"/proje/edit/master.fcproj"}` |

Kaynak: `filmcraft/crates/engine/src/commands.rs` (komut kayıtları ve parametre metinleri); `v0.15.0` (`timeline.delete`, time object desteği).

### FilmCraft 0.15 ile eklenen komutlar

Parametreler `filmcraft-cli describe <id>` ile doğrulandı. `timeline.delete` yukarıdaki temel tabloda da yer alır.

| Komut kimliği | Temel parametreler | İşlev |
|---|---|---|
| `captions.duplicate` | `captions?`, `delta` (ticks) veya `deltaFrames` | Altyazıları zaman farkıyla çoğaltır. |
| `history.clear` | `{}` | Geçmişi temizler. |
| `history.deleteRedoable` | `{}` | Yeniden yapılabilir adımları siler. |
| `sequence.duplicateFrames` | `{}` | Yinelenen kareleri listeler. |
| `sequence.setWorkArea` | `start,end` (ticks) | Çalışma aralığını belirler. |
| `sequence.setWorkAreaIn` / `sequence.setWorkAreaOut` | `time?` (ticks), `frame?`, `seconds?`, `timecode?` | Çalışma aralığının giriş/çıkışını belirler. |
| `sequence.showDuplicateFrameMarkers` | `on?` | Yinelenen kare işaretlerini gösterir. |
| `sequence.workAreaBar` | `show?` | Çalışma alanı çubuğunu gösterir. |
| `timeline.delete` | `clips?` / `clip?`, `ripple?` | Klipleri siler; ripple boşluğu kapatır. |



### Bilinen sınırlar / açık sorunlar

- Depo “young and moving fast”; profesyonel işte test kopyası ve günlük ara teslim şarttır.
- Premiere `.prproj` açma ve Premiere eklenti uyumluluğu açık taleptir: issue #978 ve #325. OTIO/FCPXML/AAF/OMF kullanın.
- WebM dışa aktarma açık talep (#2336); README mevcut dışa aktarmalarda WebM’i saymaz.
- GPU decode/effects/export kapsamı hâlâ toplu geliştirme konusu (#30); platforma göre donanım encode/decode matrisi değişir.
- AI Object Mask açık talep (#406); otomatik altyazı da açık talep (#1154). Mevcut speech/transcript kabiliyeti paket özelliğine bağlı olabilir.

---

## 2. EffectCraft — hareketli grafik ve kompozit (After Effects karşılığı)

> **Kurulum notu:** EffectCraft CLI 0.19.0 `~/.local/bin` konumunda kurulu, SHA256 doğrulanmış ve aşağıdaki temel komutlar yerel tariflerle test edilmiştir.

### Ne işe yarar ve biçimler

Kompozisyon, layer, keyframe, expression, maske, 3D kamera/ışık, 308 efekt ve render queue sunan After Effects sınıfı uygulamadır. Yerel proje `.ecproj`, sürümlü okunabilir JSON’dur. AEP ve AE SDK eklentileri desteklenmez.

İçe aktarma: video/ses/still/image sequence; katmanlı PSD; PDF, Illustrator/PDF ve EPS; SVG/vektör; Lottie `.json`/`.lottie`. Dışa aktarma: H.264 MP4; ProRes MOV (Proxy–4444 XQ, alfa); HEVC Main/Main10; AV1 MP4; VP9/AV1 WebM (VP9 alfa, Opus); PNG/JPEG/TIFF/Targa/32-bit EXR dizileri; GIF; WAV/AIFF; Lottie. 4K/25 kompozisyon `comp.new` ile, render output module ile korunur; ProRes 4444/4444 XQ alfa, README’de açıkça belirtilir.

Kaynak: `effectcraft/README.md` “What EffectCraft is”, “Export”; `docs/footage.md`; `crates/engine/src/cmd/file.rs`, `comp.rs`, `render_queue.rs`, `lottie.rs`.

### CLI ve MCP

- Örneklenen CLI: `set`, `render`, `exec`, `mcp` (ayrıca proje/kompozisyon inceleme ve render queue akışları). Örnek: `effectcraft-cli render --comp Main --out main.mp4`; `effectcraft-cli exec file.exportLottie '{...}' main.ecproj`.
- Headless: `effectcraft-cli mcp`.
- Canlı: `effectcraft --control 9877`; `effectcraft-cli mcp --bridge 9877`.
- MCP çekirdeği: `command_list`, `command_run`, `command_batch`, `doc_inspect`, `render_preview`; eski fakat hâlâ listelenen adlar `list_commands`, `execute_command`, `batch`. Köprüde `ui_click`, `ui_key`, `ui_type`, `ui_drag`, `ui_set`, `script_ui`, `control` ve ekran/UI araçları.
- Dosya erişim kökleri headless modda kullanılabilir; köprüde UI sürme araçları köklerle kısıtlı modda reddedilir.

Kaynak: `effectcraft/README.md`; `effectcraft/docs/mcp.md`; `docs/control-protocol.md`; `crates/automation/src/bridge.rs`.

### Doğrulanmış komutlar (10+)

| Komut | Parametre özeti | Örnek |
|---|---|---|
| `file.newProject` | `{}` | `file.newProject {}` |
| `file.open` | `path` | `file.open {"path":"intro.ecproj"}` |
| `file.import` | `paths[], sequence?, alphabetical?, frameRate?, importAs?, layer?, page?, addToComp?, newComp?, background?` | `file.import {"paths":["logo.psd"],"importAs":"compositionLayerSizes"}` |
| `comp.new` | ad, boyut, fps, süre gibi kompozisyon ayarları | `comp.new {"name":"TITLE_4K25","width":3840,"height":2160,"frameRate":25,"duration":10}` |
| `comp.open` | `comp:id|name` | `comp.open {"comp":"TITLE_4K25"}` |
| `comp.workArea` | `start?,end?,set?` | `comp.workArea {"start":0,"end":8}` |
| `layer.newText` | metin ve layer özellikleri | `layer.newText {"text":"BÖLÜM 1","name":"Baslik"}` |
| `layer.newSolid` | `name?,color?,width?,height?,pixelAspect?` | `layer.newSolid {"name":"BG","color":"#101018","width":3840,"height":2160}` |
| `layer.addItem` | footage item, comp, zaman/index/konum | `layer.addItem {"item":"logo.png","time":0}` |
| `layer.rename` | `layer?,name` | `layer.rename {"layer":"#1","name":"Logo"}` |
| `layer.timing` | layer ve zaman işlemi | `layer.timing {"layers":["Logo"],"op":"trimOut","time":5}` |
| `layer.precompose` | layer listesi, ad ve taşıma seçeneği | `layer.precompose {"layers":["Logo","Baslik"],"name":"LowerThird"}` |
| `prop.get` | `layer?,path|prop,time?` | `prop.get {"layer":"Logo","path":"transform/position","time":0}` |
| `prop.set` | `layer?,path|prop,value,time?,keyframe?` | `prop.set {"layer":"Logo","path":"transform/position","value":[400,900],"time":0}` |
| `prop.addKey` | `layer?,path|prop,time?,timeBase?,value?` | `prop.addKey {"layer":"Logo","path":"transform/opacity","time":1,"value":100}` |
| `keys.easyEase` | `which?:both|in|out` | `keys.easyEase {"which":"both"}` |
| `renderQueue.add` | `comp?` ve template/output seçenekleri | `renderQueue.add {"comp":"TITLE_4K25"}` |
| `renderQueue.setOutputModule` | `item?|index?` + output module ayarları | ProRes 4444 alfa output module seçilir. |
| `renderQueue.setOutput` | `item?|index?,path` | `renderQueue.setOutput {"index":1,"path":"/proje/vfx/title_alpha.mov"}` |
| `renderQueue.render` | `wait?:bool` | `renderQueue.render {"wait":true}` |
| `file.exportLottie` | `comp,path` + uyumluluk seçenekleri | `file.exportLottie {"comp":"TITLE_4K25","path":"title.json"}` |

Kaynak: `effectcraft/crates/engine/src/cmd/{file,comp,layer,prop,render_queue,lottie}.rs`.

### FilmCraft köprüsü

Belgelenmiş bir “Dynamic Link” veya `.ecproj`’yi doğrudan FilmCraft layer’ı olarak bağlama yoktur. Güvenilir köprü render’dır:

1. EffectCraft’ta 3840×2160, 25 fps comp oluştur.
2. ProRes 4444/4444 XQ + alpha MOV render et.
3. FilmCraft `file.import` ile MOV’u al; `timeline.place` ile V2/V3’e yerleştir.
4. Revizyonda aynı dosyaya kontrollü replace yerine versiyonlu çıktı (`title_v003.mov`) ve FilmCraft relink/replace kullanmak daha güvenlidir.

### Sınırlar / issue’lar

- README açıkça alpha, tam prodüksiyona önerilmiyor; görsel fidelity testleri küçük comp’larda yoğunlaşıyor.
- `.aep` desteği yok ve açık talep (#190). AE/OFX eklenti uyumluluğu talepleri #327/#322/#1845.
- Linux/Windows etkileşimleri macOS kadar test edilmiş değil; native Wayland dosya sürükle-bırak çalışmıyor, File > Import veya XWayland kullanılır.
- Gradient Fill kontrolleriyle ilgili açık hata #911; UI/workflow parity listesi #1072.

---

## 3. SoundCraft — ses kurgu ve miks (Pro Tools karşılığı)

> **Kurulum notu:** SoundCraft CLI 0.15.0 `~/.local/bin` konumunda kurulu, SHA256 doğrulanmış ve gerçek Türkçe konuşmalı miks tarifiyle test edilmiştir.

### Ne işe yarar ve biçimler

Kayıt, klip düzenleme, çok izli miks, plugin insert/send, otomasyon, MIDI, video referansı ve bounce sunan Pro Tools temiz-oda karşılığıdır. Yerel oturum `.scraft` JSON ve yanında `Audio Files/` klasörüdür.

- İçe: WAV/BWF/RF64/BW64, AIFF/AIFC, FLAC, MP3, Ogg, AAC/M4A, ALAC, CAF; MP4/MOV ses ve referans video; Standard MIDI.
- Dışa/bounce: WAV, AIFF, FLAC; 16/24/32-float, dither/normalize; MIDI; MusicXML ve SVG nota. Video ile bounce yok.
- Kritik sınır: PTX/PTF yok; AAF ve OMF hem read hem write “yok”. Başka `.scraft`tan Import Session Data kısmidir.

Kaynak: `soundcraft/README.md` “Audio files/Bounce/Status”; `docs/file-format-parity.md`.

### CLI ve MCP

- CLI: `info`, `convert`, `catalog`, `session`, `run`, `app`, `mcp` aileleri. Canlı çağrı örneği: `soundcraft-cli app --port 7801 mix.volume '{"track":"VO","db":-3}'`. Headless zincir: `soundcraft-cli run --demo --cmd '...' --bounce out.wav`.
- Headless MCP: `soundcraft-cli mcp` veya `--demo`; canlı: `soundcraft --control 7801`, sonra `soundcraft-cli mcp --connect 7801`. Uygulama `--control 0` ile boş port seçip `SOUNDCRAFT_CONTROL_PORT=…` yazabilir.
- MCP: `list_commands`, `execute`, `batch`, `inspect_session`, `new_session`, `open_session`, `save_session`, `import_audio`, `bounce_mix`, `parity`; köprüde `screenshot`, `ui_inspect`, `ui_set`, `menu_invoke`, `click`, `drag`, `key`.
- Kaynaklar: `soundcraft://session`, `soundcraft://commands`.

Kaynak: `soundcraft/docs/{cli,mcp,control-protocol}.md`; `apps/soundcraft-cli/src`.

### Doğrulanmış komutlar (10+)

| Komut | Parametreler | Örnek |
|---|---|---|
| `session.new` | `name?,sample_rate?,bit_depth?,template?` | `session.new {"name":"Belgesel Mix","sample_rate":48000,"bit_depth":24}` |
| `session.open` | `path` | `session.open {"path":"/proje/audio/mix.scraft"}` |
| `session.save_as` | `path,replace?` | `session.save_as {"path":"/proje/audio/mix_v01.scraft"}` |
| `session.inspect` | `detail?:summary|full` | `session.inspect {"detail":"full"}` |
| `file.import_audio` | `path`, hedef track/zaman seçenekleri | `file.import_audio {"path":"/proje/stems/VO.wav","track":"VO","at":{"seconds":0}}` |
| `file.import_video` | `path` | `file.import_video {"path":"/proje/ref/picture_ref.mp4"}` |
| `track.new` | `count,name,format,type` ailesi | `track.new {"count":1,"name":"VO","format":"Mono"}` |
| `track.rename` | `track,name` | `track.rename {"track":12,"name":"VO Clean"}` |
| `clip.place_source` | `source,track,at,start,length` ailesi | Kaynak sesi belirtilen track/zamana yerleştirir. |
| `clip.gain` | `clips?,db|delta_db` | `clip.gain {"clips":[33],"delta_db":-2.5}` |
| `mix.volume` | `tracks?,db:-144..12|delta_db` | `mix.volume {"tracks":["VO"],"db":-3}` |
| `mix.pan` | `tracks?,pan:-1..1,index?` | `mix.pan {"tracks":["Ambience"],"pan":-0.25}` |
| `mix.insert` | `track?,slot?,plugin,params?` | `mix.insert {"track":"VO","slot":0,"plugin":"parametric_eq"}` |
| `mix.insert_param` | `track?,slot,param,value` | `mix.insert_param {"track":"VO","slot":0,"param":"high_pass_hz","value":80}` |
| `mix.send` | `track?,slot,bus` ailesi | `mix.send {"track":"VO","slot":0,"bus":"Reverb"}` |
| `mix.send_level` | `track?,slot,db?,pan?,mute?,pre_fader?` | `mix.send_level {"track":"VO","slot":0,"db":-18}` |
| `automation.set_point` | `track?,param,at,value` | `automation.set_point {"track":"Music","param":"volume","at":{"seconds":12},"value":-9}` |
| `automation.write_range` | `track?,param,start?,end?,value` | `automation.write_range {"track":"Music","param":"volume","start":{"seconds":10},"end":{"seconds":14},"value":-12}` |
| `file.bounce_mix` | `path,format,bit_depth,start?,end?,source?,normalize?,dither?,fold_down?` | `file.bounce_mix {"path":"/proje/out/mix.wav","format":"wav","bit_depth":"24","normalize":false,"dither":true}` |
| `file.bounce_stems` | `dir,format,bit_depth,start?,end?,dither?,fold_down?` | `file.bounce_stems {"dir":"/proje/out/stems","format":"wav","bit_depth":"24"}` |

Kaynak: `soundcraft/crates/engine/src/cmd/{file,track,clip,mix,transport,query}.rs`.

### FilmCraft köprüsü: bugün gerçekten çalışan yöntem

SoundCraft henüz AAF/OMF okuyamadığı için FilmCraft `file.exportAaf`/`file.exportOmf` çıktısını doğrudan SoundCraft’a veremezsiniz. Bugünkü güvenli yöntem:

1. FilmCraft’tan referans H.264 MP4 (burn-in timecode tercihen) ve başlangıcı aynı olan WAV stem’ler çıkarın.
2. SoundCraft `file.import_video` ile picture reference, `file.import_audio` ile VO/DIA/MUSIC/SFX stem’lerini aynı 0 noktasına alın.
3. Miks sonrası `file.bounce_mix` ile 48 kHz/24-bit WAV üretin.
4. FilmCraft `file.import` + `timeline.place` ile yeni miks WAV’ını A1’e koyun; eski temp mix’i disable/mute edin.

FilmCraft’ın AAF/OMF’si başka DAW’lar için geçerli bir post handoff’tur; SoundCraft hazır olana kadar bu iki iddiayı karıştırmayın.

### Sınırlar / issue’lar

- README’ye göre pre-alpha ve gerçek iş yerine geçme tahmini yaklaşık %40. Ses arayüzü/buffer seçimi ve MIDI controller recording eksik.
- AAF/OMF/PTX yok (`docs/file-format-parity.md`; açık PTX önerisi #528).
- Linux JACK/PipeWire ihtiyacı açık #196; audio driver seçimi #213.
- VST2/LADSPA/LV2 açık talep #30; mevcut belgeli plugin yolları CLAP, VST3 ve AU’dur.
- Video bounce yok; HEVC/AV1 ve DNx/MXF video import yok.

---

## 4. PhotoCraft — kapak/thumbnail/raster tasarım (Photoshop karşılığı)

### İşlev ve biçimler

Katman, maske, adjustment layer, layer style, type, vektör şekiller, brush, smart object/filter ve gerçek PSD/PSB round-trip sağlayan Photoshop karşılığıdır. Yerel biçim `.pcraft`.

Katmanlı PSD/PSB ve TIFF okur/yazar; OpenRaster okur/yazar; PDN3, XCF, KRA ve Affinity belgelerini okur; SVG açar/yerleştirir. Düz PNG, JPEG, TIFF, WebP, GIF, BMP, TGA, ICO, QOI, PNM, EXR, HDR, FITS; HEIC read-only, AVIF opsiyonel write-only; JPEG XL yok. 4K kapak için `3840×2160` belge/crop/export sıradan piksel boyutudur; fps/video kavramı yoktur.

Kaynak: `photocraft/README.md`; `book/src/formats/{overview,pcraft,psd-psb,raster-formats,svg}.md`.

### CLI ve MCP

- CLI: `convert`, `info`, `run`, `batch`, `droplet`, `commands`, `mcp`, `serve`.
- Headless: `photocraft-cli mcp --automation-read-root /proje --automation-write-root /proje/out`.
- Canlı: `photocraft --control 7878` (kökleri ve token’ı masaüstünde yapılandır); `photocraft-cli mcp --bridge 127.0.0.1:7878 --control-token-file …`.
- Ortak MCP araçları: `command_list`, `command_run`, `command_batch`, `doc_inspect`, `render_preview`; belgeli eski ad `doc_render_preview` de listelenir. Kaynaklar `photocraft://document`, `photocraft://commands`. Köprüde ayrıca belge/UI inceleme, pointer/keyboard/screenshot araçları vardır.

### Doğrulanmış komutlar (5+)

| Komut | Parametreler | Örnek |
|---|---|---|
| `file.openAs` | `path,as?` | `file.openAs {"path":"cover.psd","as":"psd"}` |
| `file.placeEmbedded` | `path,scale?,fit?,smartObject?,center?` | `file.placeEmbedded {"path":"logo.svg","fit":true,"smartObject":true}` |
| `file.placeLinked` | `path,scale?,fit?,center?` | `file.placeLinked {"path":"portrait.png","center":[1920,1080]}` |
| `image.imageSize` | genişlik/yükseklik/yüzde, çözünürlük, resample | 3840×2160’e yeniden boyutlandırma için kullanılır. |
| `image.canvasSize` | genişlik/yükseklik, relative, anchor, extension | 16:9 güvenli alan büyütme/küçültme. |
| `image.crop` | `x,y,width,height,angle?,delete?,contentAware?,resolution?,resample?` | `image.crop {"x":0,"y":0,"width":3840,"height":2160,"delete":true}` |
| `layer.renameLayer` | `layer?,name` | `layer.renameLayer {"name":"Başlık"}` |
| `layer.align.horizontalCenters` | seçili layerlar / hizalama hedefi | `layer.align.horizontalCenters {}` |
| `file.export.layersToFiles` | `dir,format,prefix,visibleOnly,trim,quality…` | `file.export.layersToFiles {"dir":"/proje/out/layers","format":"png","trim":true}` |
| `file.saveACopy` | `path,quality?,layers?,tiffLayers?,…` | `file.saveACopy {"path":"/proje/out/cover.png"}` |
| `file.export.colorLookupTables` | `path?,size,title?,scope,layers?` | `file.export.colorLookupTables {"path":"/proje/out/look.cube","size":33}` |

Kaynak: `photocraft/crates/engine/src/cmd/file_cmds.rs`; `image_cmds.rs`; `layer_multi_cmds.rs`; README CLI örneği ayrıca `filter.sharpen.smartSharpen` ve `layer.newAdjustmentLayer.curves` kimliklerini doğrular.

### Sınırlar / issue’lar

- Early alpha. PSD yeniden yazımı görsel olarak çok yüksek corpus uyumu verse de byte-identical değildir; desteklenmeyen ham bloklar taşınır.
- Frame-animation timeline açık geliştirme #3263; video kapağı için statik iş akışı varsayın.
- Native Wayland file drag/drop yok (#386); File > Open/Place kullanın.
- Generative Fill/Expand açık talep #41; mevcut “AI” seçme araçları yerel modeller/özellik derlemelerine bağlıdır.

---

## 5. VectorCraft — logo, ikon ve vektör grafik (Illustrator karşılığı)

> **Kurulum notu:** VectorCraft CLI 0.19.0 `~/.local/bin` konumunda kurulu, SHA256 doğrulanmış ve aşağıdaki temel komutlar yerel tariflerle test edilmiştir.

### İşlev ve biçimler

Pen/Direct Selection, Pathfinder, Shape Builder, gradients, appearance, type, artboards, live effects ve exact curve booleans sunan Illustrator karşılığıdır. Yerel `.vectorcraft` (eski `.drawcraft` da açılır), JSON; template `.vctemplate`.

SVG/SVGZ ve PDF/PDF-uyumlu `.ai` import/export; EPS, DXF, EMF/WMF import/export; PNG/JPEG/WebP/GIF/TIFF/BMP/TGA raster export; layered PSD export, PSD/PSB merged-image import; Affinity import read-only. Gerçek `.ai` proprietary editing datası ve CDR yazımı yoktur.

Kaynak: `vectorcraft/README.md`; `docs/mcp.md` araç tablosu; `crates/engine/src/cmd/fileio`.

### CLI ve MCP

- CLI: `mcp`, `run`, `bench`; örnek `vectorcraft-cli run --in art.vectorcraft --export out.pdf`.
- Headless: `vectorcraft-cli mcp --headless`. Bayraksız çalıştırma önce `127.0.0.1:7979` dener, yoksa headless’a düşer.
- Canlı: `vectorcraft --control 7979`; `vectorcraft-cli mcp --connect 127.0.0.1:7979`. Sunucu uygulamadan önce açıldıysa sonradan otomatik bağlanmaz; MCP sürecini yeniden başlatın.
- MCP çekirdeği: `command_list`, `command_run`, `command_batch`, `doc_inspect`, `render_preview`; geniş araçlar `list_commands`, `run_command`, `inspect_document`, `select_tool`, `pointer_gesture`, `draw_path`, `draw_shape`, `set_paint`, `open_file`, `save_file`, `export`, `add_text`, `apply_effect`, `pathfinder`, `transform`, `undo`, `redo`. Köprüde `inspect_ui`, `type_text`, `answer_dialog`, `invoke_menu`, `open_panel`, window screenshot.

### Doğrulanmış komutlar (5+)

| Komut | Parametreler | Örnek |
|---|---|---|
| `document.open` | `path` + format seçenekleri | `document.open {"path":"logo.svg"}` |
| `shape.rectangle` | `x,y,width,height,radius?,rotation?` | `shape.rectangle {"x":0,"y":0,"width":3840,"height":2160}` |
| `shape.ellipse` | `x,y,width,height,rotation?` | `shape.ellipse {"x":120,"y":120,"width":400,"height":400}` |
| `shape.star` | `cx,cy,radius1,radius2,points,rotation?` | `shape.star {"cx":500,"cy":500,"radius1":200,"radius2":90,"points":5}` |
| `path.create` | anchor/path verisi ve paint | SVG path verisinden özgün logo yolu üretir. |
| `text.create` | text, konum/kutu, font, size, fill | Başlık veya alt bant vektör yazısı üretir. |
| `object.transform` | `ids?,dx?,dy?,rotate?,scale…` ailesi | `object.transform {"ids":[12],"dx":40,"dy":0,"scale":1.2}` |
| `object.group` | seçili/ids | `object.group {}` |
| `object.align` | yön/hedef/ids seçenekleri | `object.align {"axis":"horizontalCenters","to":"artboard"}` |
| `document.export` | `path?,format,scale?,artboard?,range?,selection?,outlineText?,options?` | `document.export {"path":"/proje/out/logo.svg","format":"svg","outlineText":true}` |

Kaynak: `vectorcraft/crates/engine/src/cmd/fileio/commands.rs`, `create.rs`, `object/commands.rs`; `docs/mcp.md`.

### Sınırlar / issue’lar

- Alpha; günlük illüstrasyon güçlü olsa da `.ai` katman yapısı round-trip güvenilirliği sınırlıdır ve scripting eksiktir.
- CDR uyumluluğu/yazımı yok (#1665, #3090).
- Windows multi-monitor dialog/menu davranışı açık hata #2391; Snap to Grid #1816.
- Native Wayland drag/drop ve kalem davranışı sınırlı; XWayland öneriliyor.
- Affinity importunda effect/adjustment/brush boşlukları #666.

---

## 6. Kısa bakış: yardımcı depolar

### LightCraft

Lightroom karşılığıdır: fotoğraf kütüphanesi ve non-destructive RAW geliştirme. Video ekibi için DNG/CR2/CR3/ARW/NEF/RAF/RW2/PEF/ORF ingest, geniş gamut 32-bit float geliştirme, maske, batch export ve contact sheet yararlıdır. `.lightcraft` benzeri bir tek-belge yerine kütüphane/catalog yaklaşımı vardır. MCP headless ve `lightcraft --control 7980` + `lightcraft-cli mcp --connect 127.0.0.1:7980` canlı köprüsü belgeli. Ham fotoğraf → PhotoCraft kapak aşamasının ön işlemcisi olarak düşünün. Kaynak: `lightcraft/README.md`, `docs/mcp.md`.

### craft-launcher

Craft uygulamalarını keşfetme, kurma, güncelleme ve başlatma merkezi; erken alpha. Üretim projesinin veya komut/MCP köprüsünün parçası değildir. Ekip bilgisayarlarında sürüm sabitleme ve güncelleme için operasyonel araçtır. Bu görev kurulum istemediğinden hiçbir launcher işlemi yapılmadı. Kaynak: `craft-launcher/README.md`.

### craft-skills

README “agentic development of craft apps için shared skills corpus” der; fakat incelenen `main` ağaçta yalnız `README.md` vardır. Kullanılabilir FilmCraft/EffectCraft/SoundCraft iş akışı beceri metni bulunamadı. Dolayısıyla Claude için hazır prodüksiyon skill’i varmış gibi varsayılmamalı. Kaynak: `craft-skills/README.md` ve depo ağacı.

### craft-ai-integrations

Craft ailesinin ortak AI runtime katmanıdır: provider/connection/model/tool routing, secret store, consent, job, egui widget; OpenAI-compatible, BFL, Vertex, Seedance, ArtCraft, ComfyUI, SAM 3/SAM 2.1 adapterları. Uygulama kontrol MCP’si değildir; yaratıcı uygulamaların AI araçlarını besleyen kütüphanedir. README gerçek hosted servislerin, macOS/Linux keychain’lerinin ve uygulama içi adoption’ın henüz doğrulanmadığını açıkça söyler; prodüksiyon kontrol düzlemi yerine deneysel AI altyapısı olarak ele alın. Kaynak: `craft-ai-integrations/README.md`, `docs/STATUS.md`.

---

## 7. FilmCraft v0.10.0 → v0.15.0 sürüm yenilikleri

Aşağıdaki liste her sürümün **bütün yayın notları okunarak**, kullanıcıya/ajans otomasyonuna etkisi olan değişiklikler gruplanarak çıkarılmıştır. Salt CI/refactor/dependency maddeleri “altyapı” altında özetlenmiştir; güvenlik maddelerinin kapsamı özellikle korunmuştur.

### v0.10.0

- Grafik/text: outer stroke fill kapalıyken doğru ring; handle cursor düzeltmeleri; monitörde text caret taşıma; seçili karakter sürüklemeleri tek undo; Properties’ten caption text/in-out; Essential Graphics stopwatch animasyonu; Text panel Graphics sekmesi.
- Timeline/UI: multicam komut enablement; source waveform zoom; Audio Clip Mixer responsive/scroll; interface zoom reset; panel floating konumu; track renk etiketleri; Effects panel klasör girintisi; UI animasyonlarını kapatma.
- Efekt/render: Lens Blur hızlanması; Basic 3D render-scale perspektifi; graph keyframe drop konumu; `.cube/.3dl` doğrulama; preview dosyalarının yerinde okunması; thumbnail LRU sınırı.
- Agent/CLI/MCP: derin dotted parametre reddi; sayısal `--seconds/--scale` doğrulama; background export `jobs.list/jobs.cancel` yönlendirmesi; `doc_inspect` active sequence yarış düzeltmesi.
- Format/güvenlik: SDR export `colr`; TTML tick-rate; hostile Matroska/MXF/AAF ve recursive Matroska sınırları; per-channel cube shaper domain; CFB marker export performansı; Almanca UI; multicam source/merge timeline selection desteği.

### v0.11.0

- Cmd-Q artık macOS’ta kaydetmeyi sorar; autosave gerçek zamana göre döner.
- CLI `file.exportMedia` süreç çıkmadan render’ı bekler.
- AAF/OMF import embedded audio mevcut dosyayı ezmez.
- Audio output hata sonrası yeniden açılır.
- Bozuk MP4 audio’nun süre boyu sessizlik ayırması ve AV1/MPEG-2 hostile input kaynakları sertleştirilir.
- MCP async file I/O; CLI/dev-tool path/arg güvenliği; download HTTPS zorunluluğu; CI/README altyapı iyileştirmeleri.

### v0.12.0

- TTML offset zamanı integer hanesizse reddedilir.
- TTS negatif para ve “a.m.” normalizasyonu düzelir.
- `localhost` ile yalnız başlayan başka host’ların file URL hostu yanlış düşürülmez.
- Paket `.desktop` MimeType satırı düzeltilir.

### v0.13.0

- Renk: Fujifilm F-Log, F-Log2, F-Log2 C ve F-Gamut/F-Gamut C.
- Kontrol güvenliği: desktop control için session-token zorunlu; pointer input sınırları/defaultları; idle timeout slotları bırakılır; screenshot izolasyonu.
- Parametre/parse güvenliği: `effects.setParam` hard range; hex color/timecode/SCC/XML/WebVTT/TTML sıkı doğrulama.
- Geniş hostile-input sertleştirmesi: AVI/AV1/APV/DNG/DNx/EXR/H.264/HEVC/ISOBMFF/Matroska/MPEG/Ogg/Opus/ProRes/VP8/VP9/MXF/AAF/OMF/caption/text/render/speech/tts/proxy/export/project yollarında allocation, traversal, recursion ve karmaşıklık limitleri; atomik çıktı rezervasyonu ve dosya güveni.
- Kurgu: caption razor, Option-drag duplicate, copy/cut/paste; work-area bar; rolling trim limit; duplicate frame markers; transition cut drag; normal trim sonrası transition sınırı; farklı ayarlı parçaların through-edit sayılmaması.
- UI: uzun timeline menüsü scroll; clip’i New Item’a atıp sequence; Text panel caption playhead takibi; History redo temizleme; Audio Track Mixer show/hide ve meter input komutları; transparency grid.
- Medya: animated WebP import; export H.265/AV1 donanım yokluğunu açıklar; audio meters Stop sonrası susar; open-GOP ve decoder/cache iyileştirmeleri.
- Build/release: nextest, FreeBSD, imzalama araç hash/pin, craft-media/craft-fonts entegrasyonu ve geniş CI altyapı geçişi.

### v0.14.0

- Trim/linked edit: Trim Mode bağlı audioyu picture ile seçer/düzenler; Alt edge yalnız seçili tarafı trimler; linked side enablement.
- Lift/Extract kaldırılan aralığı clipboard’a koyar; Close Gap seçimsizken sequence gap’lerini kapatır; Unlink karma selection’ı düzeltir.
- Mask vertex multi-select/move; typewriter transition grid/caret; text IME preedit.
- `effects.apply` uygulanan clip/index/effect listesini döndürür; `effects.setParam` kabul edilen aralığı raporlar; Transform auto point merkezi düzelir.
- Export: PNG sequence alfa kapalıyken RGB; `maxThreads`; H.264 yaklaşık %20 hızlanma; uncompressed QuickTime raw RGB/2vuy/v210 decode; OTIO nested sınırı; FCPXML boş ref düzeltmesi; caption/MCC ve TTML sınırları.
- 10-bit YCbCr normalizasyonu; frame worker/cache salımı; preview klasörü yalnız gerektiğinde; `.cube` quoted `#`.
- egui 0.37, shared docking/combobox/module layout; startup self-update; Linux Wayland’da drag/drop için XWayland varsayılanı; Fransızca tamamlanır; güvenlik/CI bakım işleri.

### v0.15.0

- Agent/headless: `timeline.place` `sourceIn` ve `duration` için time object kabul eder; `timeline.delete` alias; `effects.addKeyframe` out-point explicit time’ı korur ve sonucu bildirir; control server hata nedeni açıklanır.
- Export: fast-start MP4; one-frame In/Out uyarısı; GIF binary transparency; caption export format sorusu; export bitince decoder frame cache/plane pool salımı.
- Timeline/UI: grouped clips birlikte seçilir; Program Monitor Snap Motion drag’e uygulanır; Effect Controls font/style dropdown; effect panel drop doğru clip’e gider; Duplicate kaynak bin’e koyar; uzun stereo Synchronize Audio; Track Mixer Read sırasında hareket eden fader seviyesini korur.
- Güvenlik/doğruluk: Symphonia panic containment; non-PCM WAVE_FORMAT_EXTENSIBLE reddi; non-finite color reddi; SCC range; kısa caption trim; `.cube` BOM; file-offline delete yalnız bağlı medyayı siler; uzun proje adlarında atomic temp adı kısalır.
- Performans/platform: CPU monitor vectorized sRGB ve opaque fast path; rotation chroma copy azaltma; wgpu OpenGL’siz concurrent setup deadlock düzeltmesi; WebCodecs hata sonrası açık kalır; cache custom location içinde kendi klasörünü kullanır.
- Grafik/text: template width scaling; strikethrough. Güncelleme ağı erişimi, ikon/renk, macOS dil bildirimleri, FreeBSD/Flatpak/release altyapısı.

Kaynak: GitHub release etiketleri `filmcraft/v0.10.0`, `v0.11.0`, `v0.12.0`, `v0.13.0`, `v0.14.0`, `v0.15.0`.

---

## 8. Önerilen uçtan uca iş akışı

### 1) Ham video ve fotoğraf ingest

- Video: FilmCraft `file.import`; `project.inspect` ile item kimliklerini kaydet; proxy gerekiyorsa komut kataloğunda proxy komutlarını keşfet.
- RAW/still: LightCraft’ta develop + export; kapak için PhotoCraft’a PNG/TIFF/PSD gönder.
- Ana timeline: `file.newSequence {width:3840,height:2160,fps:25,sampleRate:48000}`.

### 2) Kaba kurgu

- `timeline.place`, `timeline.move`, `timeline.trim`, `timeline.razor`, `timeline.delete`.
- Her sahneye `markers.add`; değişiklikten sonra `sequence.inspect` ve `render_preview`.
- İlk picture-lock referansı: `file.exportMedia` ile 4K veya hafif H.264 MP4; timecode burn-in gerekiyorsa ilgili export/effect komutunu önce `command_list` ile doğrula.

### 3) Ses temizliği ve miks

- FilmCraft’tan senkron başlangıçlı WAV stem’ler + H.264 picture ref.
- SoundCraft: `session.new`, `track.new`, `file.import_video`, `file.import_audio`, `clip.gain`, `mix.insert`, `mix.volume`, `automation.write_range`.
- `file.bounce_mix` → 48 kHz/24-bit WAV. FilmCraft `file.import` + `timeline.place`.
- AAF/OMF’yi SoundCraft’a göndermeyin: şu an okunmuyor.

### 4) Hareketli grafik/VFX

- EffectCraft `comp.new` (3840×2160/25), `file.import`, `layer.*`, `prop.set`/`prop.addKey`, `keys.easyEase`.
- `renderQueue.*` ile ProRes 4444/4444 XQ + alpha MOV.
- FilmCraft `file.import`, `timeline.place` (V2/V3); `effects.setParam` Motion/Opacity ile yerleştirme.

### 5) Kapak görseli ve vektör varlık

- VectorCraft: `shape.*`, `path.create`, `text.create`, `document.export` ile SVG/PNG logo.
- PhotoCraft: `file.placeEmbedded`, layer/adjustment komutları, `image.crop` 3840×2160, `file.saveACopy` PNG/JPEG ve katmanlı `.pcraft`/PSD master.

### 6) 4K/25 teslim

- FilmCraft’ta `sequence.inspect` ile 3840×2160/25 doğrula.
- Master: ProRes HQ (normal teslim) veya şeffaf gerekiyorsa ProRes 4444/4444 XQ + `alpha:true`; review/upload için H.264 fast-start MP4.
- Örnek: `file.exportMedia {"path":"master_4k25.mov","format":"prores","proresProfile":"hq","width":3840,"height":2160,"fps":25,"audio":true,"range":"entire","wait":true}`.
- `jobs.list`, dosya sonucu, ardından `render_preview` ve insan gözüyle GUI kontrolü.

---

## 9. Kaynak indeksi

| İddia alanı | Birincil kaynak |
|---|---|
| FilmCraft özellik/codec/export/interchange | `storytold/filmcraft/README.md` |
| FilmCraft proje biçimi | `filmcraft/crates/format/src`, `crates/format/tests/fixtures/*.fcproj` |
| FilmCraft komut id/parametreleri | `filmcraft/crates/engine/src/commands.rs` |
| FilmCraft CLI/MCP/köprü | `apps/filmcraft-cli/src/{args,main}.rs`, `.mcp.json`, `crates/automation/src/{server,bridge}.rs`, `docs/control-protocol.md` |
| FilmCraft sürümleri | GitHub release etiketleri `v0.10.0` … `v0.15.0` |
| EffectCraft özellik/format/sınır | `effectcraft/README.md`, `docs/{footage,gaps,target-app-parity}.md` |
| EffectCraft komut/MCP | `crates/engine/src/cmd/*.rs`, `docs/mcp.md`, `docs/control-protocol.md` |
| SoundCraft format/sınır | `soundcraft/README.md`, `docs/file-format-parity.md`, `docs/gaps.md` |
| SoundCraft komut/MCP | `crates/engine/src/cmd/*.rs`, `docs/{cli,mcp,control-protocol}.md` |
| PhotoCraft format | `photocraft/README.md`, `book/src/formats/*.md` |
| PhotoCraft komut/MCP | `crates/engine/src/cmd/*.rs`, `book/src/automation/{cli,mcp}.md` |
| VectorCraft format/komut/MCP | `vectorcraft/README.md`, `docs/mcp.md`, `crates/engine/src/cmd/*.rs` |
| Yardımcı depolar | `lightcraft/README.md`, `craft-launcher/README.md`, `craft-skills/README.md`, `craft-ai-integrations/README.md` |
| Açık sorunlar | İlgili GitHub issue numaraları (31 Ekim 2026 itibarıyla açık) |

## Son karar

Bu takım için en sağlam merkez FilmCraft’tır. EffectCraft → FilmCraft köprüsü alfa kanallı render, SoundCraft ↔ FilmCraft köprüsü şimdilik referans video + WAV stem, PhotoCraft/VectorCraft → FilmCraft köprüsü ise PNG/TIFF/SVG’nin gerekiyorsa rasterize edilmiş çıktısıdır. Depolar aynı aileden olsa da “proje dosyasını canlı bağlama” düzeyinde ortak bir dynamic-link sistemi belgelenmemiştir. Claude bütün uygulamalarda komut id’lerini runtime katalogdan tekrar doğrulamalı; kullanıcı da köprü modundaki GUI’den görsel/işitsel sonucu onaylamalıdır.

## Bağlantılar

Kurgu Ustalığı Rehberi · Kurgu Dersleri · [Kurgu & Reklam Kaynak Havuzu](<Kurgu & Reklam Kaynak Havuzu.md>) · Yapay Zekâ İş Düzeni · Müzik & Yaratım · ilgili konu
