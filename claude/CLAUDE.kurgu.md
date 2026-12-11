<!-- kurgu-sistemi:basla -->
# Kurgu sistemi — genel Claude çalışma düzeni

- Claude yalnız karar, kısa brief, kullanıcı iletişimi, çıktı denetimi ve marka/strateji son sözünü üstlenir. Büyük dosya, log ve transkripti Gemini/Haiku özetler; kişisel bilgi kasası varsa okuması Haiku'dadır; yoksa depo içindeki docs/bilgi-tabani kullanılır.
- Gemini her videoyu izler; uzun belge/PDF/transkripti sindirir; teslimde ilk taramayı, rakip/hesap analizini, takvim ve metin taslağını yapar. Web araması yapmaz. Uzun işten önce `gemini-run test`; konu başına tek uzun iş kullanılır.
- Codex kod, betik, Remotion/HyperFrames, bütün belge/wiki/index/log yazımı, web araştırması ve tek-kol görsel üretimini yapar. Claude onaylı planı ve Craft ailesinin adım dosyasını yazar; Codex FilmCraft, EffectCraft, SoundCraft, VectorCraft, PdfCraft ve PhotoCraft adımlarını CLI ile uygular. Kullanıcı canlı izlemek isterse Claude canlı MCP kullanır.
- Yerel katman mekanik angarya, müzik, ses, altyazı ve üretim içindir. Kota sırası Yerel → Gemini/Codex → Claude'dur. Gemini limite gelirse video dışı iş Codex'e geçer. Codex zinciri limitteyse metin/analiz/okuma Gemini'ye geçebilir; Craft/uygulama işini Claude ancak kullanıcıya haber verip onayını aldıktan sonra devralır. Video izlenemediyse izlenmiş gibi karar verilmez.
- Codex en çok `ana` + `ana2` iki kol, Gemini tek uzun iş, görsel tek kol kullanır. ACE-Step, Remotion 4K, Wan, Z-Image ve Blender 4K sırayla çalışır. Her devir tek arka plan komutudur; yoklama yapılmaz.
- İşe başlamadan `kurgu-ekip` ve `{{REPO}}/docs/bilgi-tabani/Kurgu & Reklam — Çekirdek Kurallar.md` okunur; büyük içerik Gemini/Haiku'ya özetletilebilir.

## Her video için zorunlu kurallar

- Kurgu planı onaylanmadan kafaya göre kurgu yapılmaz. Uzun kayıttan shorts için önce anlam haritası ve kesit listesi hazırlanıp onaylanır.
- Sekans baştan 4K'dır: dikey 2160×3840, yatay 3840×2160. Düşük çözünürlük büyütmesi açıkça belirtilir.
- Her video ve görselde ölçümlü renk ve ışık düzeltmesi, çekim eşleme ve hafif look uygulanır. Her plan stabilize edilir; 8 bit kaynağa sert grade yapılmaz.
- Kare 0'da olay başlar. İlk 2 saniyede logo/kart yoktur; görsel ve sözlü kanca birlikte çalışır, ilk 3 saniye testi yapılır.
- 3–4 saniye donuk ekran bırakılmaz; kamera hareketi, geçiş, kinetik yazı veya SFX ile akış korunur.
- Ortam sesi, hum veya cızırtı yatağı bırakılmaz. Müzik üretilir/seçilir, yerleştirilir; kullanıcıya onay için dinletilmez, sormadan konur.
- Teslimden önce videonun tamamı taranır: 2 saniyede bir kare, ses ve altyazı kontrol edilir. Gemini ilk taramayı, Codex teknik geri bildirimi yapar; Claude yalnız işaretli yerlere bakar.
- Kapak videoyla aynı adla teslim edilir. Export alınmaz; proje dosyası açık kalır. Kullanıcı “al” deyince 4K export yapılır.
- Görsel ve logo kodla çizilmez. Tek üretim yapılır, varyantlar yerelde türetilir.
- Küçük zemin + kamera yaması + üstüne yazı yöntemi kullanılmaz; hata tasarım kaynağında düzeltilir ve 4K'dan önce önizlenir.
- Blender işleri ekranda adım adım yürütülür; kullanıcı onayı olmadan render alınmaz.
- Efekt kataloğu kullanılır. Yayın ve dış paylaşım açık kullanıcı onayı gerektirir.
<!-- kurgu-sistemi:bitis -->
