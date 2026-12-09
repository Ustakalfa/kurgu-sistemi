# Kurgu Efekt Kataloğu

> [!important] Karar (2026-11-09)
> Bundan sonra kurgularda bu efektler de kullanılır: ajans, müşteri ve kişisel işlerde.
> **İstisna:** sade/dinî ton isteyen seriler bu kuralın dışında tutulabilir; orada bu efektler kullanılmaz, iş sakin tonunda kalır.

**Not:** `/effect` adında hazır bir komut ya da skill yok. Bu liste bir **efekt dilidir**; efektler mevcut hatla kurulur. Çekirdek Kurallar kartı gereği önce Craft ailesi gelir: FilmCraft (zoom, lean-in, slow-push, renk), EffectCraft (ışık, parlama, kısa katman). Craft'ın karşılamadığı yerde Remotion (cam kartlar, tier-list, sayaçlar, kinetik altyazı) ve HyperFrames (text-behind-subject, kinetik yazı) kullanılır. Yazıyı kişinin arkasına almak ve spotlight için SAM maskesi, 3B nesneler için Three.js ya da HyperFrames kullanılır. ⚠️ işaretli efektler daha ağırdır, hazırlık ister.

**Ölçü:** her videoya hepsi konmaz. Bir videoda içeriğe göre **2-4 efekt** seçilir; efekt bir anlamı taşımıyorsa konmaz.

## 1. Kanıt ve sayılar

| Efekt | Ne yapar | Örnek kullanım | Nasıl yapılır | Ağırlık |
|---|---|---|---|---|
| kallaway-split | Klip bir karta iner, sayılar kafanın arkasında grafik olarak yükselir | `kallaway-split "En çok izlenen 5 reelim" Reel1:1,2M \| Reel2:640K \| ...` (gerçek verilerle) | SAM maske + Remotion grafik, FilmCraft'ta birleştirme | — |
| kallaway-split intro | ChatRender sohbet girişiyle açılış | `kallaway-split intro ile` | Remotion sohbet arayüzü + kart geçişi | ⚠️ |
| over-the-shoulder | Omuz üstünden Önce/Sonra kartları | `over-the-shoulder` | SAM maske + Remotion kartlar | ⚠️ |
| glass-widgets | Cam istatistik, grafik ve takip kartı | `glass-widgets` | Remotion (blur arka plan, cam kart) | ⚠️ |
| glass-graph | Artarak sayan sayı, cam kart ve grafik | `glass-graph "Bu ayki izlenme" 1.204'ten 412K'ya` · `glass-graph "Takipçi" 12K'dan 85K'ya renk #FF542D` | Remotion sayaç + çizgi grafik | — |
| tier-list | S'den D'ye sıralama tablosu | `tier-list "AI video araçları" S: Kling \| A: Veo, Runway \| B: Pika \| C: Luma \| D: Hailuo` · `tier-list "Görsel üretim araçları" S: Midjourney \| A: Flux, Nano Banana \| B: Ideogram` | Remotion tablo + logo yerleşimi | ⚠️ |

## 2. Yazı ve altyazı

| Efekt | Ne yapar | Örnek kullanım | Nasıl yapılır | Ağırlık |
|---|---|---|---|---|
| backdrop-word | Dev kelime harf harf arkana düşer | `backdrop-word "ONLARCA"` · `backdrop-word "PROMPT" serif font` | SAM maske + HyperFrames/Remotion harf animasyonu | ⚠️ |
| text-behind | Dev kelime vücudun arkasından yükselir | `text-behind "YAPAY ZEKA"` · `text-behind "BEDAVA" çıkış blow` (kameraya savrulur) · `text-behind "ŞOK" çıkış drop` (yükselir, bulanıklaşarak düşer) | HyperFrames text-behind-subject, SAM maske | — |
| kinetic-caption | Vurgulu, kelime zamanlı altyazı | `kinetic-caption "_Bunu bilmeyen_ / KAYBEDİYOR" editorial üstte` · `kinetic-caption podcast stili beyaz göğüs hizasında, kelime zamanlarıyla` · `kinetic-caption "_Sadece_ / 3 ADIM" altta, drop çıkışı` · `kinetic-caption "_Herkes bunu_ / YANLIŞ YAPIYOR" kafanın arkasında, blow çıkışı` | Remotion/HyperFrames + whisper kelime zamanları | — |

İtalik `_..._` kısım küçük, ince satırdır; büyük harfli kısım vurgudur. Konuşan kafa dikeyde altyazı yeri için [Kurgu Dersleri](Kurgu%20Dersleri.md)'ndeki eğitim kanalı kuralına (alttan ~%18) uyulur.

## 3. Kamera, ışık ve renk

| Efekt | Ne yapar | Örnek kullanım | Nasıl yapılır | Ağırlık |
|---|---|---|---|---|
| spotlight | Işıklar söner, arkada parlayan kelime | `spotlight "ODAK"` · `spotlight "GİZLİ" mavi` · `spotlight kelimesiz` | SAM maske + EffectCraft/Remotion parlama | — |
| lean-in | Tek kelimede sert yakınlaşma | `lean-in "inanılmaz" kelimesinde` · `lean-in zoom 1.12` (yumuşak yakınlaşma) | FilmCraft ölçek anahtar karesi, kelime zamanına oturtulur | — |
| slow-push | Yavaş sinematik yaklaşma | `slow-push zoom 1.2` | FilmCraft ölçek anahtar karesi | — |
| locked-on | Yüze kilitlenen çerçeve, kamera kişiyi takip eder | `locked-on "HEDEF"` | Yüz takibi + Remotion çerçeve katmanı | — |
| color-grade | LOG görüntüden sinematik renge geçiş, üstünde Önce/Sonra | `color-grade` | FilmCraft Lumetri, ölçümlü düzeltme sonrası geçiş | — |
| grade | Hazır renk görünümü | `grade moody` · `grade bw` · `grade warm` · `grade cool` · `grade pop` | FilmCraft Lumetri; önce ölçümle düzeltme (Çekirdek Kurallar: ölçümlü renk düzeltme) | — |

## 4. 3B ve derinlik

| Efekt | Ne yapar | Örnek kullanım | Nasıl yapılır | Ağırlık |
|---|---|---|---|---|
| prop-3d | Kadraja giren 3B nesne | `prop-3d clock 6 saat` (akrebi 6 saat ilerler) · `prop-3d coin` · `prop-3d trophy` · `prop-3d phone ekran: <ekran görüntüsü yolu>` (ekranında gerçek görüntü) · `prop-3d check` (✓) · `prop-3d x` (✗) | Three.js/HyperFrames 3B sahne, şeffaf katman | ⚠️ |
| carousel-spin | Reel kapakları kişinin etrafında atlıkarınca gibi döner | `carousel-spin <reel kapakları klasörü>` | Three.js/HyperFrames + SAM maske (önde/arkada) | ⚠️ |
| orbit | Reel kapakları kafanın etrafında yörüngede | `orbit <reel kapakları klasörü>` | Three.js/HyperFrames + SAM maske | ⚠️ |

## 5. Kişi, açılış ve çerçeve

| Efekt | Ne yapar | Örnek kullanım | Nasıl yapılır | Ağırlık |
|---|---|---|---|---|
| freeze-frame | Görüntü donar, sticker çerçeve ve isim etiketi çıkar | `freeze-frame "Örnek Kişi" "Unvan"` | FilmCraft kare dondurma + SAM kesim + Remotion etiket | ⚠️ |
| name-tag | Alt köşeden kayan isim etiketi | `name-tag "Örnek Kişi" "@ornekhesap"` | Remotion alt bant | — |
| silhouette-intro | Krem silüetle açılış | `silhouette-intro` | SAM maske + düz renk silüet, açılışta açılır | — |
| window-cards | Retro pencereler, imleç birine tıklar | `window-cards başlıklar: Kling \| Veo \| Sora \| Runway` | Remotion pencere ve imleç animasyonu | — |
| bottom-fade | Alt kısım kararır, yazı daha iyi okunur | `bottom-fade` · `bottom-fade + kinetic-caption "_İşte_ / SONUÇ" altta` | FilmCraft/Remotion degrade katman | — |

## Ne zaman hangisi

- **Kanıt ya da sayı anı:** kallaway-split, glass-graph, glass-widgets.
- **Kanca kelimesi:** text-behind, backdrop-word, lean-in.
- **Vurgu cümlesi:** kinetic-caption (gerekiyorsa önce bottom-fade).
- **Gizem, ifşa:** spotlight.
- **Açılış ve kişi tanıtımı:** silhouette-intro, freeze-frame + name-tag.
- **Araç karşılaştırması:** tier-list, window-cards.
- **Sakin, sinematik an:** slow-push, grade.

## Bağlar

[Kurgu Dersleri](Kurgu%20Dersleri.md) · [Kurgu Taktikleri Kütüphanesi](Kurgu%20Taktikleri%20Kütüphanesi.md) · Çekirdek Kurallar kartı · Kaynak Havuzu · [Craft ailesi](craft-ailesi.md) · Sinema Kalitesi Sistemi
