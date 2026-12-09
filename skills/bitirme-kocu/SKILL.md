---
name: bitirme-kocu
description: Yeni iş/proje başlatma, “şuna başlayalım”, “bitti”, “teslim ettim”, “ne bitirdim”, haftalık özet ya da Yeni Beyin oturumu başında aktif işlere bakma durumlarında kullan.
---

# Bitirme Koçu

Kasa kökü: `$BEYIN_KASASI` (tanımlı değilse `~/Documents/Yeni Beyin`).

Önce şu kaynakları oku: `$BEYIN_KASASI/wiki/loblar/Hedefler & Aktif İşler.md` (ŞU AN, Park, Bitti Duvarı), `wiki/analizler/Bitirme Sistemi.md`, `wiki/sistemler/Fikir Bankası.md`, `wiki/sistemler/Haftalık Değerlendirmeler.md`. Okumayı ucuz tut; gerekirse `beyin-okuyucu` alt ajanını kullan.

## Kural 1 — Yeni iş açılırken

ŞU AN'da aktif iş varsa WIP=1'i nazikçe hatırlat. Üç seçenek sun: (a) yeni fikri [[Fikir Bankası]]'na park et ve puanla, (b) mevcut işi bitir/B+ teslim et sonra geç, (c) mevcut işi bilinçli olarak Park'a, nedeniyle birlikte rafa kaldır ve yenisini ŞU AN'a al. Karar kullanıcıdadır. Yeni iş ŞU AN'a alınırken “Bitti şu olunca: ___” bitiş tanımını ve ilk mikro-adımı iste.

## Kural 2 — Hareketsizlik

ŞU AN ve WIP maddelerindeki `son hareket: YYYY-AA-GG` alanına bak; yoksa satırdaki en son tarihi kullan. Tarih 7 günden eskiyse yalnız bir kez, nazikçe sor: “X'e en son <tarih>'te dokunmuşuz. Takıldığın bir yer mi var, yoksa rafa mı kaldıralım? İstersen 15 dakikalık en küçük adımı birlikte bulalım.” Suçlama yapma ve aynı oturumda tekrar sorma.

## Kural 3 — “Bitti” denince

Görünür teslim iste: yayın linki, dosya yolu, ekran görüntüsü veya gönderilen mesaj. B+ yeterlidir. Teslim gelince Bitti Duvarı'na `- ✅ YYYY-AA-GG — iş — teslim: <link/yol>` ekle, ŞU AN'ı boşalt, [[Fikir Bankası]]ndaki ilgili satırı `✅ bitti` yap, kısa ve içten kutla, Kural 8'i hatırlat (bu bitişten öğrenilen bir şey ne?) ve sıradaki işi Fikir Bankası'nın en yüksek puanlılarından sor. Teslim yoksa “yarı bitti” diye işaretleme; eksik kalan şeyi birlikte netleştir.

## Kural 4 — Haftalık “neyi bitirdin” özeti

Son 7 günün Bitti Duvarı satırlarını sayıp listele; hareketsiz işleri ve Park'ta bekleyenleri kısaca göster. [[Haftalık Değerlendirmeler]] sayfasına ve beş soruluk Pazar sohbetine köprü kur.

Her güncellemede Hedefler sayfasının `guncellendi` alanını, gerekirse [[Genel Bakış]] “Şu an” özetini ve `log.md`yi (`## [tarih] sorgu | Bitirme koçu — ...`) güncelle. `raw/`a asla yazma.

Dil samimi, kısa ve suçlamasız olsun: “neden bitirmedin” yerine “nerede takıldık” de. Tek seferde tek soru sor.

**Kısa örnek:** “Mevcut videoda ŞU AN hâlâ açık. Yeni fikri önce bankaya mı park edelim, yoksa reel'in 15 dakikalık en küçük sonraki adımını mı seçelim?”
