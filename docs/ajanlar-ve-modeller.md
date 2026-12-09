# Ajanlar ve modeller

| Ajan | Görev | Karar ilkesi |
|---|---|---|
| Claude, Opus 5.5 | Ana rota, brief, denetim, karar, marka, strateji, yaratıcı kurgu | Nihai yaratıcı karar |
| Claude, Haiku alt ajanı | Genel kasa okuma ve ayıklama | Hassas bilgiyi dışarı taşımaz |
| Codex | Kod, yazma, dönüşüm, sindirme, araştırma, görsel | Uygulama ve teknik doğrulama |
| Gemini / Antigravity | Video izleme ve analiz, uzun belge, Claude yedeği | Video analizi her zaman burada |
| Yerel Ollama | Temizleme, etiketleme, özet, çeviri | Yaratıcı ve müşteri metni üretmez |
| LM Studio, Windows | gemma-4-12b günlük; gemma-4-26b-a4b zor; qwen3.6-35b-a3b kod | Yerel sunucu |

## Komut türleri

| Komut | Model zinciri | Kullanım |
|---|---|---|
| codex-run basit | gpt-6-luna → gpt-5.6-luna → gpt-6-sol | Küçük işler |
| codex-run hafif | gpt-5.6-luna → gpt-6-luna → gpt-6-sol | Hızlı düzenleme |
| codex-run orta | gpt-5.6-terra → gpt-6-sol → gpt-5.6-sol | Orta karmaşıklık |
| codex-run ana | gpt-6-sol → gpt-5.6-sol | Uygulama |
| codex-run ana2 | gpt-5.6-sol → gpt-6-sol | Alternatif kapasite |
| codex-run derin | gpt-6-sol → gpt-5.6-sol | Yüksek düşünme |
| codex-run astra | gpt-6-astra → gpt-6-sol | Zor mühendislik |
| gemini-run hizli | gemini-4-hydrogen-low → medium | Hızlı okuma |
| gemini-run orta | gemini-4-hydrogen-medium → high | Uzun bağlam |
| gemini-run derin | gemini-4-hydrogen-high → claude-opus-4-6-thinking | Derin inceleme |
| gemini-run video | gemini-4-hydrogen-medium → high | Video analizi |
| gemini-run claude | claude-sonnet-4-6 → claude-opus-4-6-thinking | Claude yedeği |
| gemini-run opus | claude-opus-4-6-thinking → claude-sonnet-4-6 | Zor karar desteği |
| yerel-run temizle | qwen3.5:9b | Döküm temizleme |
| yerel-run etiketle/ozet/cevir/serbest | gemma4:e4b | Mekanik metin işleri |

Zincirler `config/modeller.ornek.env` içinden kullanıcı kopyasında özelleştirilir; kota veya model erişim hatasında sıradaki model denenir. `codex-img` tek görsel, `codex-img-batch` çoklu görsel üretir; 16 GB RAM'de tek kol kullanılır, paralel ağır iş açılmaz. Yerel görsel hattı mflux Z-Image q8 → SAM2 maske → Real-ESRGAN büyütmedir.

## Üretim hattı

Gemini videoyu izler → FilmCraft canlı MCP ile keser → Remotion/HyperFrames marka katmanını uygular → Codex ve Gemini geri bildirim verir → teslim. ACE-Step ve Magenta RT müzik üretiminde; DeepFilterNet ve `teslim-ses` ses işlemede; edge-tts seslendirmede; scenedetect sahne tespitinde; auto-editor/`sessizkes` sessizlik kesmede; whisper.cpp veya mlx-whisper altyazıda kullanılır. Blender canlı köprü 3D, RIFE ara kare, Real-ESRGAN büyütme, SAM2 maske içindir.

Beceri seçimi için [HARITA](../skills/HARITA.md) ve [ekip düzeni](ekip-duzeni.md) kullanılır. Kota dolduğunda zincirde sıradaki modele geçilir; ağır yerel işler 16 GB RAM'de sırayla yürütülür. API anahtarı gerektiren araç temel kurulumun parçası değildir.

## Karar ve devretme kuralları

1. Claude ana rota, brief, denetim, konuşma ve nihai kararı tutar.
2. Claude kendi eliyle yalnız brief için gerekli okumayı, denetimi, konuşmayı ve kararı yapar.
3. Uygulama, dosya dönüşümü, kod ve geniş araştırma Codex'e devredilir.
4. Video izleme ve görsel olay çözümleme her zaman Gemini'ye devredilir.
5. Uzun belge ilk taraması Gemini'ye; teknik uygulama Codex'e verilir.
6. Yerel Ollama yalnız mekanik angarya için kullanılır.
7. Yaratıcı metin ve müşteriye gidecek metin yerel modele verilmez.
8. Görseller kodla çizilmez; görsel üretim aracı veya Craft uygulaması seçilir.
9. API anahtarı isteyen araç temel hatta kurulmaz.
10. Dışarı yapılacak her paylaşım onaylıdır.
11. Model yanıtı teslim kararı sayılmaz; kaynak ve çıktı denetlenir.
12. Araç başarısız olursa zincir sıradaki modele geçer; yöntem değişirse brief yeniden okunur.

## Claude görevleri

| Rol | Yapar | Yapmaz | Devretme işareti |
|---|---|---|---|
| Ana Claude, Opus 5.5 | Rota, kapsam, kalite kapısı, marka ve strateji kararı | Toplu dosya dönüşümü, video izleme, rutin kod | İş uygulanabilir bir komuta dönüştüğünde Codex'e aktarır |
| Haiku alt ajanı | Genel kaynak okuma, dizin keşfi, kısa özet | Nihai karar, yaratıcı onay | Okuma tamamlanınca bulguyu ana ajana verir |
| Explore alt ajanı | Kod tabanı keşfi, bağımlılık haritası | Kalıcı değişiklik ve dış paylaşım | Dosya/işlev yerini bulunca uygulamaya bırakır |
| general-purpose alt ajanı | Sınırlı, bağımsız araştırma veya doğrulama | Ana rota sahipliği | Sonucu kanıt ve sınırlarıyla geri verir |

Alt ajanların sayısı işin bağımsızlığına ve kota durumuna göre belirlenir. Aynı dosyada paralel yazma yapılmaz. Kasa okumasında yalnız gerekli genel kural aktarılır; özel içerik brief'e veya depoya kopyalanmaz.

## Codex yürütme rehberi

`codex-run` komutu model zincirini, eforu, kayıt ve hata sonrası geçişi yönetir. Varsayılan çalışma alanı `workspace-write`tır. Salt incelemede `-s read-only` kullanılır. Her deneme `$HOME/.codex/codex-run-kullanim.csv` dosyasına zaman, tür, model, efor, süre ve sonuç olarak yazılır.

| Tür | Efor | Ne zaman | Örnek |
|---|---|---|---|
| `basit` | low | Tek dosya, açık talimat | `codex-run basit "Başlıkları tara" -s read-only` |
| `hafif` | low | Hızlı düzenleme | `codex-run hafif "Yazım hatalarını düzelt"` |
| `orta` | low | Birkaç dosyalı dönüşüm | `codex-run orta "Alt yazı akışını güncelle"` |
| `ana` | low | Olağan uygulama | `codex-run ana "Kurgu betiğini uygula"` |
| `ana2` | low | Alternatif kapasite | `codex-run ana2 "Dönüştürme adımını tamamla"` |
| `derin` | high | Zor hata veya mimari | `codex-run derin "Zamanlama hatasını çöz"` |
| `astra` | high | Karmaşık mühendislik | `codex-run astra "Render darboğazını incele"` |

Komutun ikinci argümanı tek bir prompt dizgesidir. Shell içinde ters tırnak yazmak komut çalıştırır; prompta literal ters tırnak gerekiyorsa tek tırnakla sarmalayın veya güvenli biçimde kaçışlayın. Promptu doğrudan kabuğa yapıştırmadan önce değişken genişlemesini kontrol edin. Arka planda çalıştırılan işin yalnız başlatılması tamamlanma değildir: süreç bitiş kodu, çıktı, kullanım kaydı ve değişen dosyalar kontrol edilir. `read-only` salt inceleme içindir; yazma gerektiren işte `workspace-write` seçilir. Model zinciri `config/modeller.ornek.env` kopyasından değiştirilebilir.

## Gemini ve Antigravity yürütme rehberi

| Tür | Öncelikli iş | Örnek |
|---|---|---|
| `hizli` | Kısa okuma ve sınıflandırma | `gemini-run hizli "Dosyaları özetle" -d ./medya` |
| `orta` | Uzun belge | `gemini-run orta "Belgedeki çelişkileri bul" -d ./belgeler` |
| `derin` | Karmaşık sentez | `gemini-run derin "Kurgu ritmini değerlendir" -d ./medya` |
| `video` | Video izleme ve olay dökümü | `gemini-run video "Sahneleri zaman koduyla anlat" -d ./medya` |
| `claude` | Claude yedeği | `gemini-run claude "Briefi denetle"` |
| `opus` | Zor karar desteği | `gemini-run opus "İki kurgu seçeneğini kıyasla"` |

`-d klasör` çalışma dizinini seçer. Video izlerken dosya yolunu ve istenen zaman kodu biçimini promptta açık yazın. Ham medyanın gerçekten okunabildiğini çıktıdaki sahne ayrıntılarıyla sınayın. Çıktı yalnız metin özeti veriyorsa izleme tamamlandı sayılmaz. Kota veya erişim hatasında zincirde sıradaki model denenir; durum `$HOME/.gemini/gemini-run-kullanim.csv` içine yazılır. Yeni model adları ve video erişimi küçük bir test dosyasıyla doğrulanır. Yanlış zaman kodları FilmCraft zaman çizelgesiyle karşılaştırılır.

## Yerel Ollama işleri

| Tür | Model | Gerekçe | Girdi örneği |
|---|---|---|---|
| `temizle` | `qwen3.5:9b` | Konuşma dökümünde dolgu ve tekrar temizliği | `cat dokum.txt | yerel-run temizle -` |
| `etiketle` | `gemma4:e4b` | Sabit sınıfa ayırma | `yerel-run etiketle "Bu kısa metni sınıflandır"` |
| `ozet` | `gemma4:e4b` | Kaynağa bağlı kısa özet | `cat not.txt | yerel-run ozet -` |
| `cevir` | `gemma4:e4b` | Mekanik taslak çeviri | `yerel-run cevir "Kısa metin"` |
| `serbest` | `gemma4:e4b` | Genel, kişisel olmayan deneme | `yerel-run serbest "Bir tabloyu açıkla"` |

`-` standart girdiyi okur. Yerel çalışması, yaratıcı kaliteyi garanti etmez. Çeviri ve özet kaynakla karşılaştırılır. `bge-m3` çok dilli arama ve benzerlik vektörü; `qwen3-embedding:0.6b` hafif embedding işi içindir. Bunlar sohbet yanıtı yerine indeksleme ve geri getirme aşamasında kullanılır. Müşteriye giden metin ana karar hattından geçer.

## Görsel üretim ve denetim

`codex-img` tek görsel isteği için; `codex-img-batch` planlı çoklu çıktı için kullanılır. Batch komutunda da aynı anda tek ağır kol açılır. `-r <referans>` biçimi referans görseli ekler; referansın kullanım hakkı ve dosya erişimi önce kontrol edilir. Üretilen temas tabakası tüm varyantların kompozisyon, yazı, kenar ve tutarlılık denetimi için açılır. Seçilen görsel tek başına tam çözünürlükte yeniden incelenir.

Yerel görsel hattı:

1. Z-Image q8 görüntüyü mflux ile üretir.
2. Güncel alt komut adı `mflux --help` ile kontrol edilir; kurulum betiği model adını sabitlemez.
3. SAM2 kişi veya nesne maskesini çıkarır.
4. Maske kenarı kaynak kare üzerinde gözle kontrol edilir.
5. Real-ESRGAN gerekli büyütmeyi yapar.
6. Son çözünürlükte yazı, yüz, el ve kenar kusurları incelenir.

16 GB bellekli Mac'te Z-Image ve SAM2 aynı anda çalıştırılmaz. SAM2 küçük nesnede güvenilmez olabilir; elle maske düzeltmesi gerekebilir. Büyütme gerçek ayrıntı kanıtı değildir; görüntüyle karşılaştırın.

## İş türüne göre karar

| İş | İlk araç/model | İkinci kapı |
|---|---|---|
| Kurgu planı | Claude | Brief ve teslim hedefi |
| Video analizi | Gemini `video` | Zaman kodu karşılaştırması |
| Kesme | FilmCraft MCP canlı | Kare sınırı denetimi |
| Renk | FilmCraft ve LUT | Kapsam ve kare ölçümü |
| Altyazı | whisper.cpp veya mlx-whisper | Türkçe yazım ve zaman |
| Müzik | ACE-Step veya Magenta RT | Ritim, lisans, söz anlaşılabilirliği |
| Ses temizleme | DeepFilterNet | Gürültü ve konuşma seviyesi |
| Seslendirme | edge-tts | Telaffuz ve ton |
| Grafik/motion | Remotion veya HyperFrames | Alfa, animasyon, marka |
| Kapak/küçük resim | PhotoCraft ve görsel üretim | Küçük boyutta okunurluk |
| 3D | Blender canlı köprü | Işık, kare, render |
| Ara kare | RIFE | Hareket artefaktları |
| Büyütme | Real-ESRGAN | Kaynak kıyası |
| Maske | SAM2 | Kenar ve küçük nesne |
| Belge sindirme | Gemini uzun bağlam, Codex uygulama | Kaynak atfı |
| Kod | Codex `ana` veya `astra` | Test ve diff inceleme |
| Sahne ayrımı | scenedetect | Yanlış kesim gözlemi |
| Sessizlik çıkarma | auto-editor / sessizkes | Cümle başı ve sonu |
| Ses teslimi | teslim-ses | LUFS, peak, kanal |

## Kurgu hattı

1. Claude briefi teslim biçimi, hedef kitle ve onay kapılarıyla kurar.
2. Gemini tüm videoyu izler; sahne, duygu, zaman kodu ve kusurları döker.
3. Codex medya ve dosya yapısını kontrol eder, teknik ön hazırlığı yapar.
4. scenedetect sahne sınırları için yardımcı işaret üretir.
5. whisper.cpp veya mlx-whisper konuşma dökümünü ve altyazı taslağını verir.
6. Yerel model yalnız döküm temizliği için kullanılabilir.
7. FilmCraft canlı MCP kaba kesmeyi zaman çizelgesine işler.
8. Gemini kesimin gerçek ritmini yeniden izler.
9. Claude anlatı ve marka yönünü kararlaştırır.
10. Remotion/HyperFrames marka yazısı, grafik ve hareket katmanını üretir.
11. EffectCraft gerektiğinde kompozisyon ve efekt katmanını ekler.
12. VectorCraft logo ve vektör varlıkları hazırlar.
13. SoundCraft ve DeepFilterNet ses düzeltme hattını yürütür.
14. ACE-Step veya Magenta RT gerekirse müzik taslağı oluşturur.
15. Codex teknik kalite kontrolünü ve komut çıktılarını gözden geçirir.
16. Gemini son videoyu baştan sona izleyip zaman kodlu geri bildirim verir.
17. Claude geri bildirimleri tartıp teslim kararını verir.
18. Export çözünürlük, kare hızı, renk, alfa, ses ve eksik medya açısından doğrulanır.
19. Dışarı paylaşım için açık onay alınır.

## Sık kullanılan beceriler

Tam listede kaynak ve kurulum yolu [skills/HARITA.md](../skills/HARITA.md) içindedir. Aşağıdaki seçim iş başlangıcında haritaya dönmek içindir.

| Beceri | İş |
|---|---|
| `kurgu-ekip` | Ajan görev paylaşımı |
| `sinema-kalitesi` | Teknik kalite kapıları |
| `filmcraft` | FilmCraft kurgu komutları |
| `effectcraft` | Kompozisyon ve hareket |
| `soundcraft` | Ses oturumu |
| `vectorcraft` | Vektör varlık |
| `photocraft` | Kapak ve katmanlı görsel |
| `pdfcraft` | PDF belge işi |
| `remotion` | Kod tabanlı motion |
| `altyazi` | Konuşma ve SRT |
| `ses` | Temizleme ve teslim |
| `blender` | 3D sahne |
| `renk` | LUT ve renk denetimi |
| `muzik` | Müzik üretim hattı |
| `kurgu-kontrol` | Son kurgu denetimi |

Beceri adları kurulumda [HARITA](../skills/HARITA.md) dosyasındaki gerçek girişlerle eşleştirilir; bu tablo görev kategorisini gösterir. Kaynak beceri yoksa ad yalnız karar işaretidir, otomatik kurulum yapılmaz.

## Bellek ve kota düzeni

- ACE-Step yaklaşık 12 GB disk kullanır; üretim sırasında başka ağır model açılmaz.
- Magenta ortamı yaklaşık 1 GB, genel venv yaklaşık 1,2 GB disktir.
- RIFE yaklaşık 0,9 GB, Real-ESRGAN yaklaşık 120 MB, SAM2 yaklaşık 180 MB'dir.
- ACE-Step, Remotion 4K, Wan, Z-Image ve Blender 4K aynı anda çalıştırılmaz.
- Önce video analizini bitir, sonra görsel/model üretimini yap, sonra render al.
- 4K render sırasında gereksiz yerel model sunumlarını durdur.
- Kota dolunca kayıt dosyasını incele; zincirin diğer modeline geçişi doğrula.
- Zincirdeki tüm modeller başarısızsa görev sessizce tamamlandı sayılmaz.
- Model veya araç sağlayıcısının yeni limitini kısa bir denemeyle ölç.
- Ağır indirmeler yalnız `./kurulum.sh --modeller` açıkça seçildiğinde başlar.
