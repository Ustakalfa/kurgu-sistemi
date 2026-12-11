# Kurgu sistemi ana kılavuzu

Tek giriş: `./kurgu/kurgu` veya `./kurgu/kurgu yardim`. Bir araç için `./kurgu/kurgu yardim sinema.sh`; hafif envanter için `./kurgu/kurgu akis`, `./kurgu/kurgu durum`, makine çıktısı için `./kurgu/kurgu durum --json`.

## İşe göre sistem haritası

| İş | Araç ve ayrıntılı belge |
|---|---|
| Medya inceleme, sahne bulma | `ffprobe`, `scenedetect`, `beyin-ara`; komut örnekleri `kurgu` menüsünde |
| Kesim ve kurgu | FilmCraft (`filmcraft-cli`, `filmcraft-ac`, `filmcraft-kopru`), `auto-editor`, `ffmpeg` |
| Altyazı | `whisper-cli` ile konuşma çözümleme; model yolunu ayrıca sağlayın |
| Grafik ve efekt | Remotion (`npx remotion`), HyperFrames (`npx hyperframes`), EffectCraft (`effectcraft-cli`) |
| Ses ve müzik | `ses/ses-temizle`, `muzik/muzik-uret`, [Ses teslimi](teslim/KULLANIM.md), [jingle](muzik/KURULUM.md), [seslendirme](seslendirme/KURULUM.md), `edge-tts`, SoundCraft |
| Görsel ve kapak | `mflux-generate-z-image`, `mflux-generate-z-image-turbo`, RealESRGAN (`realesrgan/README_macos.md` yerelde oluşturulur), PhotoCraft, [ürün stüdyosu](urun-studyo/KURULUM.md) |
| 3D ve hareket | [Blender sinema](blender/KURULUM.md), [canlı köprü](blender/canli/KULLANIM.md), [ürün 3D](3d-model/KURULUM.md), [3D tur](3d-tur/KURULUM.md), [derinlik](derinlik/KURULUM.md) |
| Takip ve sabitleme | [Takip/sabitleme](takip/KURULUM.md) |
| Nesne temizleme | `temizlik/temizle.sh`; [Video temizlik](temizlik/KURULUM.md) |
| Teslim öncesi kontrol | [teslim-ses](teslim/KULLANIM.md), `cekim-kontrol`, `kanca-denetle` |
| Yardımcı ekip | `codex-run`, `codex-img`, `gemini-run`, `yerel-run` |

## Tipik akışlar

### Konuşan kişi Reels

1. `ffprobe girdi.mp4; cekim-kontrol cekimler/`
2. `ses/ses-temizle girdi.mp4; auto-editor girdi.mp4`
3. `filmcraft-ac; filmcraft-cli ile kesim`
4. `whisper-cli -m model.bin -f ses.wav; kanca-denetle "İlk satır | İkinci satır"`
5. `Kullanıcı onayıyla 2160×3840 export; teslim/teslim-ses girdi.mp4 -o teslim.mp4; ffprobe teslim.mp4 ve tam tarama`

### Uzun kayıttan shorts

1. `scenedetect -i girdi.mp4 detect-content list-scenes; auto-editor girdi.mp4`
2. `filmcraft-ac; filmcraft-cli ile seçilen anları düzenle`
3. `whisper-cli, kanca-denetle, teslim/teslim-ses ve ffprobe adımlarını her kısa video için uygula`

### Ürün tanıtımı / Blender

1. `3d-model/urun3d.sh model.glb urun --canli veya urun-studyo/studyo.sh urun.png ilan.png --tur urun`
2. `blender/canli/bin/blender-ac; blender/sinema.sh urun.glb cikti.mov --mod model --canli`
3. `Onaydan sonra blender/canli/bin/blender-render; filmcraft-cli ile birleştir`
4. `teslim/teslim-ses girdi.mov -o teslim.mov; ffprobe ve tam tarama`

### Kapak

1. `mflux-generate-z-image-turbo ile kapak.png üret; realesrgan-ncnn-vulkan -i kapak.png -o buyuk.png`
2. `Son boyutta yazı okunurluğunu denetle`

### Müzik

1. `muzik/muzik-uret "sıcak caz, piyano" muzik.wav --sure 30 veya muzik/jingle.sh cikti.wav --tempo 110 --ton C --sure 5 --karakter sicak`
2. `Konuşmayla dengele; teslim/teslim-ses girdi.mp4 -o teslim.mp4`

### Teslim

1. `Kullanıcı onayıyla 4K export/render: dikey 2160×3840, yatay 3840×2160`
2. `teslim/teslim-ses girdi.mp4 -o teslim.mp4`
3. `ffprobe teslim.mp4; cekim-kontrol teslimler/; tüm dosyalarda tam tarama`

## Yeni komutlar

- `ses/ses-temizle girdi.mp4 -o temiz.mp4 --guc 80`: yüksek geçiren filtre, DeepFilter ve teslim ses ayarı uygular. WAV için de geçerlidir; `--guc` 0–100 arasıdır.
- `muzik/muzik-uret "sıcak caz, piyano" muzik.wav --sure 30 --bpm 100 --sozsuz`: ACE-Step 1.5 ile MPS üzerinde, yerel modellerden sözsüz müzik üretir. GPU çalıştırması Claude kendi kabuğunda test edecek.
- `~/.local/bin` sarmalayıcıları Claude kuracak: `ses-temizle` → `exec "$HOME/.local/share/kurgu-araclar/ses/ses-temizle" "$@"`; `muzik-uret` → `exec "$HOME/.local/share/kurgu-araclar/muzik/muzik-uret" "$@"`.

## Çalışma kuralları

- Video çıktısı hep 4K: dikey **2160×3840**, yatay **3840×2160**.
- Dışa aktarma ve render yalnızca kullanıcı onayıyla yapılır.
- Blender adımları ekranda görünür; canlı köprü ve ayrı render onayı kullanılır.
- GPU kullanan işler aynı anda çalıştırılmaz.
- Teslimden önce `teslim-ses` ve tüm dosyaların teknik/tam taraması yapılır.
- API anahtarı isteyen araç veya hizmet kullanılmaz. `edge-tts` ağ kullanabilir; çevrimdışı iş için yerel seslendirmeyi seçin.

## Bilinen sınırlar

- `kurgu durum` ağır model, GPU ve render çalıştırmaz. “Hazır” dosya ve izinlerin mevcut olduğu anlamına gelir; uçtan uca üretim doğrulaması değildir. `--json` alanlarında test kapsamı görünür.
- `whisper-cli` için model dosyası kullanıcı tarafından seçilir; araç tek başına altyazı oluşturmaz.
- [Seslendirme](seslendirme/KURULUM.md) belgesinde model önbelleğinin eksik olabileceği ve Metal testinin tamamlanmadığı belirtilir.
- [Takip](takip/KURULUM.md) belgesindeki eski kurulum notuna karşın, mevcut envanterde `/Applications/Gyroflow.app` var; uygulama işlevsel olarak açılıp sınanmadı. `sabitle.sh` FFmpeg `deshake` filtresini kullanır.
- [Ürün 3D](3d-model/KURULUM.md) tek fotoğraftan yalnızca tahmini model üretir. Tam 360° için çok açılı çekim veya gerçek model gerekir.
