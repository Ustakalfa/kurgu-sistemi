# Ajanlar ve modeller

## 1. Kota piramidi

İş, onu yeterli kalitede yapan en ucuz katmana gider: **Yerel → Gemini/Codex → Claude**. Yerel modeller mekanik angaryayı; Gemini okuma, görme ve ilk taramayı; Codex uygulama ve araştırmayı; Claude yalnız karar, kısa brief, kullanıcı iletişimi ve son sözü üstlenir.

## 2. Ajanlar: kim, nerede, ne yapar?

| Ajan | Nerede | Yapar | Yapmaz |
|---|---|---|---|
| Claude (Opus) | Claude Code | Karar, kısa brief, kullanıcı iletişimi, marka/strateji son sözü, işaretli çıktı denetimi | Büyük dosya, log, transkript veya videoyu doğrudan okumaz; rutin uygulama yapmaz |
| Haiku alt ajanı | Claude Code | Kasa ve büyük genel kaynakları salt okunur tarayıp kısa özetler | Nihai karar vermez, özel içeriği depoya taşımaz |
| Gemini | Antigravity / `gemini-run` | Her video analizi; uzun belge/PDF/transkript; taslak; rakip/hesap analizi; içerik takvimi; teslim ilk taraması | Web araştırması ve FilmCraft yazımı yapmaz; son marka kararını vermez |
| Codex | `codex-run` | Kod, betik, Remotion/HyperFrames, bütün belge/wiki/index/log yazımı, web araştırması, tek-kol görsel, Claude tarafından yazılan onaylı Craft ailesi adımları | Kurgu planını kendiliğinden değiştirmez; onaysız export yapmaz |
| Yerel | Ollama / LM Studio | Temizleme, etiketleme, özet, çeviri ve uzun mekanik işler | Yaratıcı son sözü vermez |

### Claude alt ajanları

| Rol | İş | Sınır |
|---|---|---|
| Haiku | Genel kaynak/kasa okuma ve kısa özet | Salt okunur; özel içerik depoya taşınmaz |
| Explore | Kod tabanı ve bağımlılık keşfi | Kalıcı değişiklik yapmaz |
| general-purpose | Bağımsız, sınırlı araştırma ve doğrulama | Ana rota ve nihai karar onda değildir |

Alt ajanlar kanıt ve sınırları ana ajana döndürür. Aynı dosyada paralel yazma yapılmaz. Claude onaylı Craft planını ve adım dosyasını kendisi yazar; büyük kaynakları Gemini/Haiku özetler.

## 3. `codex-run` türleri

| Tür | Zincir | Efor | Ne zaman? |
|---|---|---|---|
| `basit` | gpt-6-luna → gpt-5.6-luna → gpt-6-sol | low | Tek, açık küçük iş |
| `hafif` | gpt-5.6-luna → gpt-6-luna → gpt-6-sol | low | Hızlı okuma/düzeltme |
| `orta` | gpt-5.6-terra → gpt-6-sol → gpt-5.6-sol | low | Birkaç dosyalı olağan dönüşüm |
| `ana` | gpt-6-sol → gpt-5.6-sol | low | Ana uygulama, kod ve belge |
| `ana2` | gpt-5.6-sol → gpt-6-sol | low | En çok bir eşzamanlı ikinci kol |
| `derin` | gpt-6-sol → gpt-5.6-sol | high | Zor hata ve mimari |
| `astra` | gpt-6-astra → gpt-6-sol | high | En zor mühendislik |

Salt incelemede `-s read-only`, yazmada `-s workspace-write` kullanılır. Kayıt `$HOME/.codex/codex-run-kullanim.csv` içindedir.

### Codex komut örnekleri ve denetim

| Tür | Örnek |
|---|---|
| `basit` | `codex-run basit 'Başlıkları tara' -s read-only` |
| `hafif` | `codex-run hafif 'Yazım hatalarını düzelt' -s workspace-write` |
| `orta` | `codex-run orta 'Altyazı akışını güncelle' -s workspace-write` |
| `ana` | `codex-run ana 'Kurgu betiğini uygula' -s workspace-write` |
| `ana2` | `codex-run ana2 'Dönüştürme adımını tamamla' -s workspace-write` |
| `derin` | `codex-run derin 'Zamanlama hatasını çöz' -s workspace-write` |
| `astra` | `codex-run astra 'Render darboğazını incele' -s read-only` |

İkinci argüman tek prompt dizgesidir. `-s read-only` salt inceleme, `-s workspace-write` yazma içindir. Her model denemesi `$HOME/.codex/codex-run-kullanim.csv` dosyasına zaman, tür, model, efor, süre ve sonuç olarak kaydedilir. Zincir `$HOME/.config/kurgu-sistemi/modeller.env` üzerinden özelleştirilebilir. Ters tırnaklar kabukta komut çalıştırır; promptu tek tırnakla sarın veya güvenle kaçışlayın. `$(...)` ve değişken genişlemesini kontrol edin. Arka plan komutunun başlaması bitiş değildir: süreç kodu, çıktı, kullanım kaydı ve yazılan dosyaları denetleyin. Limit dışındaki hataları ayrı değerlendirin.

## 4. `gemini-run` türleri

| Tür | Zincir | İş |
|---|---|---|
| `hizli` | gemini-4-hydrogen-low → medium | Kısa sınama, sınıflama |
| `orta` | gemini-4-hydrogen-medium → high | Genel uzun bağlam |
| `video` | gemini-4-hydrogen-medium → high | Tam video ve zaman kodlu çözümleme |
| `belge` | gemini-4-hydrogen-medium → high | Uzun belge, PDF, transkript |
| `taslak` | gemini-4-hydrogen-medium → high | Senaryo, kanca, açıklama taslağı |
| `derin` | gemini-4-hydrogen-high → claude-opus-4-6-thinking | Derin sentez |
| `denetim` | gemini-4-hydrogen-high → claude-opus-4-6-thinking | Teslim öncesi ikinci göz |
| `claude` / `opus` | Sonnet/Opus zincirleri | Açıkça gereken özel Antigravity işi |

Uzun işten önce `gemini-run test` çalıştırılır. Zincir kota, limit veya boş yanıtla tükenirse video dışındaki iş `codex-run ana`ya geçer ve `codex-yedek` kaydı yazılır; `GEMINI_CODEX_YEDEK=0` bunu kapatır. Video asla metin yedeğiyle izlenmiş sayılmaz.

### Gemini komut ve video tarifi

| Tür | Örnek |
|---|---|
| `hizli` | `gemini-run hizli 'Dosyaları özetle' -d ./medya` |
| `orta` | `gemini-run orta 'Çelişkileri bul' -d ./belgeler` |
| `belge` | `gemini-run belge 'Sayfa atfıyla özetle' -d ./belgeler` |
| `taslak` | `gemini-run taslak 'Kanca taslağı yaz' -d ./medya` |
| `video` | `gemini-run video 'Sahneleri zaman koduyla anlat' -d ./medya` |
| `derin` | `gemini-run derin 'Ritmi değerlendir' -d ./medya` |
| `denetim` | `gemini-run denetim 'Teslimi tara' -d ./medya` |
| `claude` | `gemini-run claude 'Briefi denetle'` |
| `opus` | `gemini-run opus 'İki seçeneği kıyasla'` |

`-d` çalışma dizinini seçer. Video promptunda dosya yolu ve zaman kodu biçimi yazılır. Gerçek izleme, sahne ayrıntıları ve zaman kodlarıyla sınanır; salt metin özeti izleme sayılmaz. Zaman kodları FilmCraft çizelgesiyle karşılaştırılır. Kayıt `$HOME/.gemini/gemini-run-kullanim.csv` dosyasındadır. Yeni model/video erişimini küçük bir örnekle doğrulayın.

## 5. Yerel modeller ve üreticiler

| Araç/model | İş | Sınır |
|---|---|---|
| qwen3.5:9b | Döküm temizleme | Kaynakla karşılaştırılır |
| gemma4:e4b | Etiket, özet, çeviri | Yaratıcı son söz verilmez |
| LM Studio | Uzun mekanik yerel iş | Ağır üretimle eşzamanlı çalışmaz |
| ACE-Step / Magenta RT | Müzik | Tek ağır kol; yerleştirilir; kullanıcıya onay için dinletilmez |
| DeepFilterNet / `teslim-ses` | Ses temizliği/teslim | Ortam sesi yatağı bırakılmaz |
| whisper.cpp / mlx-whisper | Altyazı taslağı | Metin ve zamanlama denetlenir |
| Z-Image → SAM2 → Real-ESRGAN | Görsel, maske, büyütme | Tek üretim; varyant yerelde |
| RIFE | Ara kare | Hareket artefaktları taranır |

### Yerel komutlar ve görsel hattı

| Tür | Model | Örnek |
|---|---|---|
| `temizle` | qwen3.5:9b | `cat dokum.txt \| yerel-run temizle -` |
| `etiketle` | gemma4:e4b | `yerel-run etiketle 'Kısa metni sınıflandır'` |
| `ozet` | gemma4:e4b | `cat not.txt \| yerel-run ozet -` |
| `cevir` | gemma4:e4b | `yerel-run cevir 'Kısa metin'` |
| `serbest` | gemma4:e4b | `yerel-run serbest 'Tabloyu açıkla'` |

Yukarıdaki komutlarda `\|` tabloda gösterim içindir; kabukta `|` yazılır. `-` stdin okur. Kaynakla özet/çeviriyi karşılaştırın. `bge-m3` çok dilli arama ve benzerlik; `qwen3-embedding:0.6b` hafif embedding/indeksleme içindir. LM Studio Windows ortamında gemma-4-12b günlük, gemma-4-26b-a4b zor ve qwen3.6-35b-a3b kod işine ayrılabilir; kullanılabilirlik kurulumda doğrulanır.

`codex-img` tek istekten tek PNG üretir. `codex-img-batch` toplu çıktıda da tek ağır kol kullanır. `-r <referans>` yalnız erişilebilir, kullanım hakkı doğrulanmış dosyaya verilir. Temas tabakası tüm varyantların kompozisyon, yazı ve kenar kontrolü için incelenir; seçilen çıktı tam çözünürlükte ayrıca açılır. Kodla görsel çizilmez.

Yerel görsel sırası: mflux Z-Image q8 üretimi → SAM2 maske → Real-ESRGAN büyütme. Güncel mflux alt komutunu `mflux --help` ile doğrulayın; model adı kurulum betiğine sabitlenmez. 16 GB RAM'de Z-Image ve SAM2 eşzamanlı çalışmaz. SAM2 küçük nesnede yanılabilir; kenar kaynak karede kontrol edilir. Büyütme yeni ayrıntı kanıtı sayılmaz. RIFE ara karelerinde hareket kusurlarını tarayın.

## 6. Kurgu işinde adım adım görev paylaşımı

1. Çekirdek bilgi tabanı kuralı okunur; büyükse Gemini/Haiku özetler.
2. Gemini videonun tamamını izler ve zaman kodlu bulguları çıkarır.
3. Claude anlam haritası, anlatı kararı ve kesit listesini yazar.
4. Kullanıcı kesit listesini ve kurgu planını onaylar.
5. Claude onaylı Craft ailesi adım dosyasını yazar; Codex penceresiz CLI ile uygular. Kullanıcı canlı izlemek isterse Claude canlı MCP kullanır.
6. Codex Remotion/HyperFrames grafiklerini üretir; efekt kataloğu kullanılır.
7. Yerel hat müzik, ses ve altyazıyı tamamlar; renk/ışık için Claude adım dosyasını yazar, Codex CLI uygular ve ölçer.
8. Gemini tüm videoyu 2 saniyede bir kare, ses ve altyazıyla tarar; Codex teknik geri bildirim verir.
9. Claude yalnız işaretli yerleri inceler ve düzeltme kararını verir; Codex uygular.
10. Codex videoyla aynı adlı kapağı hazırlar. Proje açık kalır; kullanıcı “al” deyince 4K export alınır.

### Uygulama ve teslim sırası

- scenedetect sahne sınırları için işaret üretir; yanlış kesim gözle kontrol edilir.
- whisper.cpp veya mlx-whisper döküm ve altyazı taslağı üretir; yerel model yalnız mekanik temizlik yapar.
- Claude anlam haritası, kesit listesi, onaylı plan ve Craft adım dosyalarını yazar.
- Codex FilmCraft, EffectCraft, SoundCraft, VectorCraft, PdfCraft ve PhotoCraft CLI adımlarını uygular.
- Remotion/HyperFrames grafik katmanını üretir; alfa ve marka kontrol edilir.
- DeepFilterNet ses gürültüsünü temizler; edge-tts seslendirmede telaffuz ve ton denetlenir.
- ACE-Step veya Magenta RT müzik üretir; müzik seçilip yerleştirilir, kullanıcıya onay için dinletilmez.
- Gemini son videoyu baştan sona zaman koduyla tarar; Codex teknik QC yapar.
- Claude işaretli yerleri inceler ve son kararı verir; export yalnız kullanıcı “al” dediğinde yapılır.
- Çözünürlük, kare hızı, alfa, ses ve eksik medya export sonrasında doğrulanır.

## 7. Limitler ve önlemler

| Limiti ne yer? | Önlem |
|---|---|
| Büyük dosya/log/transkript okuma | Gemini veya Haiku özetler; Claude özeti okur |
| Video ve ilk kalite taraması | Gemini tam tarar; Claude işaretli yeri görür |
| Çok küçük devir | İlişkili işleri tek kısa briefte birleştir |
| Yinelenen Gemini uzun işleri | Konu başına tek uzun iş; önce kısa test |
| Antigravity kilidi | İşi Codex'e geçir; Claude'a geri taşıma |
| Ağır yerel eşzamanlılık | ACE-Step, Remotion 4K, Wan, Z-Image, Blender 4K'yı sırala |

Codex zincirinin tamamı limit/kota nedeniyle biterse `codex-run` 75 döner. Metin, analiz ve okuma Gemini’ye geçebilir. Craft MCP/CLI, kod ve adım uygulamasını Claude ancak kullanıcıya haber verip açık onay aldıktan sonra devralır.

## 8. Paralel ve kota kuralları

- Codex en çok iki kol kullanır: `ana` ve `ana2`; aynı dosyaya eşzamanlı yazılmaz.
- Görsel üretimi tek koldur; görsel/logo kodla çizilmez, varyant yerelde türetilir.
- Aynı anda birden fazla uzun Gemini işi açılmaz. Web araması Gemini'ye verilmez.
- Her devir tek arka plan komutudur; ara yoklama yapılmaz.
- Gemini limitinde video dışı iş Codex'e gider; video açık hata verir. Codex limitinde metin işi Gemini’ye geçebilir; Craft/uygulama için Claude devri kullanıcı onayı gerektirir.
- Ağır yerel işler 16 GB bellekte sırayla yürür; çıktı ve günlük denetlenir.

### 16 GB RAM ve kota sırası

- Önce video analizi, sonra görsel/model üretimi, sonra render yapılır.
- ACE-Step, Remotion 4K, Wan, Z-Image ve Blender 4K sırayla çalışır.
- 4K render sırasında gereksiz yerel model sunumları durdurulur.
- ACE-Step yaklaşık 12 GB, Magenta ortamı yaklaşık 1 GB, genel venv yaklaşık 1,2 GB disk kullanır.
- RIFE yaklaşık 0,9 GB, Real-ESRGAN yaklaşık 120 MB, SAM2 yaklaşık 180 MB'dir.
- Ağır indirmeler yalnız `./kurulum.sh --modeller` açıkça seçildiğinde başlar.
- Zincirde bütün modeller başarısızsa iş tamamlanmış sayılmaz; kayıt ve çıkış kodu incelenir.

## 9. İş → ajan hızlı karar tablosu

| İş | İlk sorumlu | Kalite kapısı |
|---|---|---|
| Kısa brief | Claude | Kapsam |
| Marka kararı | Claude | Son söz |
| Strateji kararı | Claude | Son söz |
| Kullanıcı iletişimi | Claude | Açık onay |
| Kasa okuma | Haiku | Veri taşınmaması |
| Büyük log özeti | Gemini | Kaynak izi |
| Uzun belge | Gemini `belge` | Codex yazımı |
| PDF sindirme | Gemini `belge` | Sayfa atfı |
| Transkript sindirme | Gemini `belge` | Kaynak kıyası |
| Video izleme | Gemini `video` | Zaman kodu |
| Teslim ilk taraması | Gemini `denetim` | Tam video |
| Senaryo taslağı | Gemini `taslak` | Claude tonu |
| Kanca taslağı | Gemini `taslak` | İlk 3 saniye |
| Açıklama taslağı | Gemini `taslak` | Claude kararı |
| Rakip/hesap analizi | Gemini | Kaynak kapsamı |
| Web araştırması | Codex | Kaynak doğrulama |
| İçerik takvimi | Gemini | Claude önceliği |
| Kod/betik | Codex `ana` | Test |
| Zor mimari | Codex `astra` | Test/inceleme |
| Belge/wiki/index/log | Codex | Doğruluk |
| Craft ailesi toplu uygulama | Codex | Onaylı adım dosyası |
| Craft ailesi canlı çalışma | Claude | Kullanıcı izler |
| Anlam haritası | Claude | Kullanıcı onayı |
| Kesit listesi | Claude | Kullanıcı onayı |
| Motion grafik | Codex | 4K önizleme |
| Görsel üretimi | Codex, tek kol | Tam çözünürlük |
| Kapak | Codex | Video ile aynı ad |
| Döküm temizleme | Yerel | Kaynak kıyası |
| Altyazı | Yerel araçlar | Tam zaman taraması |
| Ses temizleme | Yerel araçlar | Hum/cızırtı yok |
| Müzik | Yerel üretici | Yerleştirilmiş dinleme |
| Renk/ışık | FilmCraft/ölçüm | Scopes ve önce/sonra |
| Blender | Canlı köprü | Onaysız render yok |
| Export | Uygulayıcı | Kullanıcının “al” onayı |

Beceri seçimi için [HARITA](../skills/HARITA.md), uygulama düzeni için [ekip düzeni](ekip-duzeni.md) kullanılır.

### Sık kullanılan 15 beceri

| Beceri | İş |
|---|---|
| `kurgu-ekip` | Görev paylaşımı |
| `sinema-kalitesi` | Teknik kapılar |
| `filmcraft-kurgu` | Kurgu komutları |
| `motion-graphics` | Motion ve kompozisyon |
| `hyperframes-audio` | Ses oturumu |
| `hyperframes-creative` | Vektör varlık |
| `avenox-thumbnail` | Kapak ve katmanlı görsel |
| `remotion-docs` | PDF işi |
| `remotion-best-practices` | Kod tabanlı motion |
| `embedded-captions` | Konuşma ve SRT |
| `remotion-captions` | Temizleme ve teslim |
| `hyperframes-cli` | 3D sahne |
| `sinema-kalitesi` | LUT ve renk denetimi |
| `music-to-video` | Müzik üretimi |
| `checking-delivery` | Son kurgu denetimi |

Adlar [HARITA](../skills/HARITA.md) ile eşleştirilir; eksik beceri otomatik kurulmaz.
