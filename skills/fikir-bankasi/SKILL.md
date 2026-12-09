---
name: fikir-bankasi
description: “fikir:” ile başlayan mesaj, “şunu not al bir fikir”, “Gelen Kutusu'ndaki fikirleri işle”, “bugün ne çeksek / ne yapsak / ne üretsek” sorularında kullan; içerik fikri üretmek için değil, o iş için /fikir kullanılır.
---

# Fikir Bankası

Kasa kökü: `$BEYIN_KASASI` (tanımlı değilse `~/Documents/Yeni Beyin`).

Dosya: `$BEYIN_KASASI/wiki/sistemler/Fikir Bankası.md`.

## Ekleme akışı

Fikri tek cümleye indir; türünü belirle (içerik/iş/müzik, gerekirse yeni tür). Ön-puan için yerel modeli çalıştır:

```sh
yerel-run etiketle "Bu fikir için tek satır yaz: tür (içerik/iş/müzik) | etki 1-5 | kolaylık 1-5. Fikir: <metin>"
```

Son puanı Claude kendi değerlendirmesiyle verir. Yerel modelin önerisi bağlayıcı değildir; Türkçesi zayıf olduğundan açıklama metni yazdırma. Etki hedefe/gelire/kitleye katkıdır; kolaylık elde malzeme ve B+ hâliyle gereken saattir. Satırı puan sırasına uygun yere, bugün tarihi ve `💡 yeni` durumuyla ekle. Kullanıcı puana itiraz ederse onun puanını kullan.

Kullanıcıya tek satırla bildir: “Bankaya ekledim: <fikir> — puan X (etki a × kolaylık b). Şimdilik park; ŞU AN'daki iş: <iş>.”

## Gelen Kutusu

`$BEYIN_KASASI/Gelen Kutusu.md` içindeki `✍️ Yeni` ve `🅿️ Heyecan Park Yeri` altındaki fikir satırlarını sırayla işle. İşlenen fikri Gelen Kutusu'ndan sil. Fikir olmayan satırlara dokunma; onlar kasanın yakalananları işleme kuralındaki “yakalananları işle” akışına aittir.

## Bugün ne çeksek / yapsak?

Durumu `💡 yeni` veya `⭐ sırada` olan en yüksek puanlı üç fikri öner. “Ne çeksek” için içerik türünü öncele ve her fikir için ilk 15 dakikalık adımı ver. ŞU AN'da aktif iş varsa önce onu öner; bitirme-kocu ile uyumlu kal. Seçilen fikir ŞU AN'a alınırsa durumunu `🔨 yapılıyor` yap ve bitirme-kocu Kural 1'i uygula.

Pazar değerlendirmesinde `💡 yeni` satırlara hızlıca bak; eskiyen fikirleri `🗄️ rafta`ya al. Her değişiklikte sayfanın `guncellendi` alanını ve `log.md`yi kısa bir satırla güncelle.
