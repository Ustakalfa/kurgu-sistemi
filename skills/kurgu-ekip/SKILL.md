---
name: kurgu-ekip
description: "Video kurgu işinde ya da Codex, Gemini veya yerel modele iş devrederken kullan."
---

# Kurgu ekibi

Claude yalnız rota, kısa brief, kullanıcı iletişimi ve yaratıcı son karar sahibidir; büyük kaynakları Gemini veya Haiku özetler. Codex bütün uygulama, yazma ve web araştırmasını yapar. Gemini her videoyu izler, uzun belgeyi sindirir ve teslimi ilk tarar; web araştırması yapmaz. Yerel katman mekanik işi üstlenir. Claude onaylı planı ve bütün Craft ailesinin adım dosyasını yazar; Codex penceresiz CLI ile uygular. Kullanıcı canlı izlemek isterse Claude canlı MCP kullanır. Komut ve biçimler [Craft ailesi rehberindedir](../../docs/craft-ailesi.md).

## Codex'e brief ve devir

Brief dosyasında şu başlıkları doldur: **Görev**, **Kaynaklar**, **Yazılacak dosyalar**, **Yasaklar**, **Kontrol**, **Rapor biçimi**. Kaynakların gerçek yolunu ve izinli yazma alanını açıkça belirt. Brief'i tek tırnaklı heredoc ile dosyaya yaz; çift tırnaklı metindeki ters tırnak ve `$(...)` kabuk ikamesi tehlikelidir.

Claude Code Bash aracında `run_in_background` ile tek komut çalıştır:

```sh
cd <iş klasörü> && codex-run <tür> "$(cat brief.md)" -s workspace-write > log 2>&1
```

Salt okuma için `-s read-only` kullan. `basit` kısa yanıt, `hafif` okuma, `orta` sade yazma, `ana` kod ve analiz, `ana2` ikinci paralel iş, `derin` karmaşık iş; `astra` yalnız kullanıcı isterse. Zincirler `$HOME/.config/kurgu-sistemi/modeller.env` içindedir. İşe ara yoklama yapmadan bitiş bildirimini bekle. İptalde önce sarmalayıcı zsh, sonra alt `codex exec` sürecini durdur. Git işlemlerini Claude yapar; Codex sandbox'ı `.git` oluşturamaz.

## Video ve yerel metin

```sh
gemini-run video 'Zaman kodlu en iyi anları, ekrandaki yazıları ve ses sorunlarını listele.' -d <01-ham> > video-analiz.md 2> video-analiz.log
cat döküm.txt | yerel-run temizle - > döküm-temiz.txt
```

`gemini-run belge`, uzun belge/PDF/transkript; `taslak`, senaryo/kanca/açıklama; `denetim`, teslim ilk taraması içindir. Uzun işten önce `gemini-run test` çalıştır. Konu başına tek uzun Gemini işi aç; web aramasını Codex'e ver. Zincir tükenirse video dışı işler varsayılan olarak `codex-run ana`ya geçer ve `codex-yedek` kaydı yazılır. Video türü yedeklenmez. Her devri tek arka plan komutuyla başlat, yoklama yapmadan bitişi bekle.

## İş sırası

| Aşama | Sorumlu |
| --- | --- |
| `yeni-is` | Claude brief ve klasör |
| `cekim-kontrol` | Codex uygulama, Claude rapor denetimi |
| `gemini-run video` | Gemini izler, Claude bulguyu okur |
| Kurgu planı | Claude anlam haritası + kesit listesi; kullanıcı onayı zorunlu |
| Craft ailesi (Film, Effect, Sound, Vector, Pdf, Photo ve Launcher ile açılan diğerleri) | Claude plan/adım dosyası yazar; Codex CLI uygular; kullanıcı canlı izlerse Claude MCP |
| Renk | Claude adım dosyasını yazar; Codex CLI ile uygular ve ölçer; canlı izleme istenirse Claude MCP |
| Remotion marka katmanı | Codex; mevcut tasarım ve 4K |
| `.fcproj` teslim | Codex CLI ile kaydeder, uygulamada açık bırakır; export yok |
| Onay | Kullanıcı kontrol eder ve açıkça “al” der |
| 4K export | Yalnız kullanıcı “al” dedikten sonra Codex CLI; dikey 2160×3840 / yatay 3840×2160 |
| Ders kaydı | Claude; tarihli, kişisel bilgi temizlenmiş `not → kural` |

## Bitiş denetimi ve hata

Logu, gerçek dosyaları ve `collecting-worker-results` skill'ini incele. Türkçe karakter, boş dosya/yol, zaman kodu, 4K sekans, renk öncesi/sonrası ve `.fcproj` teslimini kontrol et. Düzeltmeyi aynı işçiye net brief ile geri ver. Teslimden önce `checking-delivery` uygula; kullanıcıya sonucu sormadan göster.

`codex-run` zinciri tümüyle limitteyse (çıkış 75) metin/analiz/okuma Gemini'ye geçebilir. Craft MCP/CLI ve kod/adım uygulamasını Claude ancak kullanıcıya haber verip onay aldıktan sonra devralır. Diğer hatalarda sonucu incele; sessiz devralma yapma. `gemini-run`/`agy` yoksa video izlemenin yapılamadığını açıkça bildir ve izlenmiş gibi karar verme. FilmCraft yoksa `.fcproj` teslimi yapılamadığını bildir. Görsel için `codex-img` tek üretimdir; varyantları yerelde türet, logo/görseli kodla çizme. Codex en çok iki kol, Gemini tek uzun iş, görsel tek kol kullanır; ağır yerel işler sırayla çalışır.

## Araç ve teslim devri

İşe `kurgu` menüsü, `kurgu durum` sağlık kontrolü ve `kurgu akis` ile başla. Konuşma için `ses-temizle` (highpass + DeepFilter + teslim-ses), sözsüz müzik için sormadan `muzik-uret` (yerel ACE-Step 1.5) kullanıp yerleştir. Blender canlı köprüsünde `blender-ac` → ekranda adım adım `blender-calistir`; `blender-render` yalnız kullanıcı onayından sonra. GPU işlerini tek tek sırala. HyperFrames `npx hyperframes check` / `snapshot` ile denetlenir, render onaydan sonra. Video hep 4K (dikey 2160×3840, yatay 3840×2160); onaylı exporttan sonra `teslim-ses` zorunlu ses kapısıdır (iki geçişli loudnorm + true-peak limiter, −14 LUFS / −1 dBTP, video kopyalanır). Ayrıntı: [araç kılavuzu](../../araclar/KULLANIM.md).
