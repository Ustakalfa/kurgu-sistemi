---
tur: rehber
etiketler: [kurgu, sinema-kalitesi, remotion, filmcraft, ses, renk, kalite-kontrol]
guncellendi: 2026-11-05
---

# Sinema Kalitesi Sistemi

Kamerasız “Bir Nokta” gövde gösterisi ve araç testlerinden çıkan üretim standardı. Amaç, çalışan ilk çıktıyı teslim saymak değil; sahne devri, hareket, renk, alfa, ses ve okunurluğu ölçerek gösteri kalitesine taşımaktır.

## Araç seçim matrisi

| İş | Ana araç | Durum / sınır |
|---|---|---|
| Ana kurgu, renk, gren, teslim | FilmCraft 0.17.1 | Güvenilir merkez; işlemleri tek `run` içinde yap, sonda `file.save` kullan. |
| Yazı ve hareketli grafik | Remotion | Birincil seçim; EffectCraft metinde taşma, satır kırma ve vurgu kaybı yaşattı. |
| Işık ve efekt | Remotion GLSL shader (`ThreeCanvas` + `ShaderMaterial`) | EffectCraft ışık huzmesinden daha temiz; EffectCraft yalnız hızlı, kısa alfa/glow katmanında yardımcıdır. |
| Ses oturumu ve miks | SoundCraft 0.17.1 | FilmCraft A1'e yalnız son miks; stemler `.scraft` oturumunda kalır. |
| Vektör | VectorCraft 0.21.1 | Şekil üretimi için; hareket Remotion'da. |
| Raster/kapak | PhotoCraft 0.20.2 | Kapak ve durağan raster işlerinde. |
| Ses temizleme | DeepFilterNet 0.5.6 resmî Rust ikilisi | Güvenilir; giriş 16-bit olmalı. Python sürümü macOS'ta çalışmıyor. |
| Kesim bulma | PySceneDetect | Testte 0 kare hata; güvenilir. |
| Renk eşleme | `renk_olc.py` + `renk_lut.py` | 33³ LUT ile çözüm; yalnız kazanç eğrisi siyah noktayı düzeltmez. |
| Kişi maskeleme | SAM 2.1 | Kişide güvenilir; küçük nesne/nokta takibinde kullanılmaz. |
| Büyütme | Real-ESRGAN | Yalnız durağan görsel; videoda kullanılmaz. |
| Kare artırma | RIFE | Hızlı; kalite gözle henüz doğrulanmadı. |
| Müzik | ACE-Step 1.5 | Sözsüz kullanılabilir; Türkçe vokal anlaşılmaz. |
| Alternatif müzik | Magenta RT small | Güvenilir ama CC BY 4.0 atıf ister; “Bir Nokta” yayını için seçilen müzik bu değildir. |

## Birleştirme hattı

1. Sahneleri ProRes 422 HQ, 4K, 25 fps üret; FilmCraft ana çizelgesinde `timeline.place` ile uç uca yerleştir.
2. FilmCraft işlemlerini tek `run` içinde tamamla ve `file.save` ile kaydet. Revizyonda `media.replaceFootage` kullan; eski etiket kalabileceği için gerçek yolu `media.status` ile doğrula.
3. Yazı/hareketli grafiği Remotion'da, ışık/efekti shader ile üret. Alfa gerekiyorsa açık zemin üstünde saçak testi yapmadan onaylama.
4. FilmCraft A1'de yalnız son miks bulunsun; VO, müzik ve SFX stemleri SoundCraft oturumunda ayrı kalsın.
5. Renk LUT'unu yalnız çekime uygula; bütün filme ortak görünüm için `contrast +10`, `blacks -20` başlangıcını ölçerek kullan.
6. Açılış kartında altyazı gösterme; grafik katmanlarını ayrı video izlerinde çakıştırma.
7. Her sahne devrinde A'nın son karesi ile B'nin ilk karesini `gecis.jpg` temas tabakasında karşılaştır.
8. Kullanıcı onayı gelmeden teslim export'u alma.

## Kalite kontrol listesi

- [ ] Canvas kullanan her Remotion sahnesinde `getContext('2d', {willReadFrequently:true})` ve `useLayoutEffect` var; yalnız tek kare değil video kareleri de izlendi.
- [ ] Parlaklık 0,5 saniyede 150→940 gibi sıçramıyor; geçiş en az 1 saniyeye yayılıyor ve saf beyaza çıkmıyor.
- [ ] Vurucu cümle ekranda en az 2,5 saniye okunaklı kalıyor.
- [ ] Her sahnenin son karesi ile sonraki sahnenin ilk karesi konum, ölçek, renk ve ışık bakımından eşleşiyor.
- [ ] Renk aynı kaynak zamanında piksel/bölge farkıyla ölçüldü; LUT yalnız ilgili çekime uygulandı.
- [ ] Alfa katmanı hem siyah hem beyaz zeminde kontrol edildi; açık saçak varsa kullanılmadı.
- [ ] Güvenli alan, metin taşması, font yüklenmesi, logo keskinliği ve 4K boş/eski kareler denetlendi.
- [ ] Final miks yaklaşık −14 LUFS ve tepe en çok −1 dBFS; stemler oturumda ayrı.
- [ ] Gerçekçi sentetik görüntü yayında [K7] beyanından geçti; müzik lisansı ve atıf koşulu doğrulandı.
- [ ] Kullanıcı onayı var; onaydan önce export yok.

## Araç durumları

- **Güvenilir:** FilmCraft ana çizelge; DeepFilterNet Rust; PySceneDetect; kişi için SAM 2.1; sözsüz ACE-Step; Magenta RT small.
- **Sınırlı:** EffectCraft kısa alfa/glow; RIFE (görsel kalite doğrulanmadı); Real-ESRGAN yalnız durağan görsel; LUT ölçümü eşik çevresinde yeniden kontrol ister.
- **Kullanılamaz:** DeepFilterNet Python sürümü macOS'ta; Real-ESRGAN video büyütmede; SAM 2.1 küçük nesne/nokta takibinde; ACE-Step Türkçe vokalde.
- **Ortam sınırı:** Codex sandbox'ında Chrome/Metal isteyen Remotion, Real-ESRGAN, RIFE, Magenta ve ACE-Step renderı çalışmaz; Codex kod yazar, dış ortam render eder.

## Dersler

- İlk çalışan kod gösteri kalitesi değildir; font, kontrast, yazı boyutu, sürekli dönüşüm ve flaş için kareye bakarak düzeltme turları gerekir.
- Bundle'dan render, düzenleme sürerken onaylı sahneleri korur; beş sahne yaklaşık altı dakika sürebilir.
- Renk için kanal başına histogram eşlemeli 33³ LUT, yalnız kazanç eğrisinden daha doğrudur.
- Sahneler tek tek iyi görünse bile kesintisiz film hissini son/ilk kare eşleşmesi belirler.

## Açık sorunlar

- Remotion ProRes 4444, FilmCraft'ta açık zemin üstünde yaklaşık 35/255 alfa saçağı üretebiliyor; premultiplication yorumu çözülmedi.
- Renk QC sonucu ΔE2000 2,011 ile eşik olan 2'nin hemen üstünde; siyah kenar farkı da hedefin üstünde.
- Maske/nokta takibi küçük nesnelerde güvenilir değil; gerçek ön plan maskeleri eksik kalabilir.
- RIFE kalitesi gözle doğrulanmadı; tam sekans taraması yapılmadı.
- Türkçe yapay vokal kullanılabilir değil; Sonniss paket lisansı ayrıca doğrulanmalı.

## Kullanıcı kararları

- **AI video yok.** Yerel ya da üretken AI video, görüntü üretim hattının parçası yapılmayacak.
- **AI müzik var.** Sözsüz müzik üretilebilir; “Bir Nokta” için Magenta değil, MIT lisanslı ACE-Step müzik kullanılacak.
- Yazı/hareketli grafik Remotion'da; ışık/efekt shader'da. EffectCraft yalnız kısa yardımcı katman olabilir.
- Yayın ve export kullanıcı onayına bağlıdır.

## Bağlantılar

[Craft Uygulamaları Rehberi](<Craft Uygulamaları Rehberi.md>) · Kurgu Dersleri · [Kurgu & Reklam — Çekirdek Kurallar](<Kurgu & Reklam — Çekirdek Kurallar.md>) · Müzik Kütüphanesi · Yapay Zekâ İş Düzeni
