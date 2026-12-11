---
tur: rehber
etiketler: [video, yapay-zeka, kurgu, reklam, haklar, platformlar, bir müşteri projesi-studio-cs]
guncellendi: 2026-11-05
---

# Yapay Zekâ Destekli Video Üretimi (2026)

bir müşteri projesi Studio CS'nin gerçek video, tanıtım filmi ve reklamlarında yapay zekâyı nerede kullanacağını, nasıl denetleyeceğini ve hangi haklarla teslim edeceğini belirleyen çalışma rehberi. Araçların arayüzü ve koşulları sık değişir: bu sayfadaki tarihli bilgiler 30 Ekim 2026 anlık görünümüdür; müşteri üretiminde plan, bölge, lisans ve yayın paneli yeniden kontrol edilir. Mesaj, kanıt, marka vaadi ve ölçüm stratejisi için [Reklam Stratejisi ve Reklam Kreatifi](<Reklam Stratejisi ve Reklam Kreatifi.md>); araçlar arası iş bölümü için Yapay Zekâ İş Düzeni kullanılır.

## ⚡ Tek bakışta

1. AI'nın ilk görevi transkript, medya arama, kaba seçki, altyazı taslağı, ses temizliği ve yeniden kadrajdır; son anlatı, ritim ve iddia insan editördedir. [Uygulayıcı]
2. Ürünü, gerçek mekânı, manzarayı, müşteriyi veya sonucu kanıtlayan plan gerçek çekim olmalı. Sentetik atmosfer temsilî olarak kullanılabilir. [Uygulayıcı]
3. Master her zaman 4K: dikey **2160×3840**, yatay **3840×2160**. Modelin 720p/1080p çıktısı bu standardı kendiliğinden karşılamaz; büyütülen plan gerçek 4K ayrıntı sanılmamalı. [Stüdyo kuralı]
4. Her videoda ölçümlü renk düzeltme, hafif bir görünüm (`look`) ve önce/sonra karşılaştırması yapılır. AI Auto Color yalnız başlangıç önerisidir. [Stüdyo kuralı]
5. Kurgu bitince export alınmaz; `.fcproj` kaydedilir ve kullanıcı onayından sonra dikey 2160×3840 ya da yatay 3840×2160 4K master export alınır. 1080 yalnız platform yükleme türevidir. [Stüdyo kuralı]
6. Gerçek kişinin yüzü veya sesi yalnız açık, bilgilendirilmiş ve kullanım kapsamı yazılı rıza ile modellenir; sahte ürün deneyimi/tavsiyesi reklamı Türkiye'de yasaktır. [Kamu mevzuatı][Sağlayıcı sözleşmesi][1][15]
7. Türkiye'de reklamda insandan ayırt edilemeyen AI karakter ve ilgili önemli AI kullanımı açık, anlaşılır, ayırt edilebilir biçimde belirtilir; platform etiketi tek başına yeterli varsayılmaz. [Kamu mevzuatı][1]
8. YouTube'da gerçekçi ve anlamlı sentetik değişiklik açıklanır; senaryo yardımı, altyazı, görüntü büyütme (`upscale`) ve küçük renk düzeltmesi genellikle açıklama istemez. [Platform kuralı][2]
9. Meta, üçüncü taraf AI sinyallerini algılama ve etiketlemeyi kademeli duyurdu; bunun bölge ve hesapta çalıştığı test reklamıyla doğrulanır. TikTok gerçekçi AI içeriğin etiketlenmesini istiyor. [Platform kuralı][3][4]
10. Kling müşteri reklamında ancak güncel koşulların §3.1, §4.5 ve §4.6 hükümlerine uygun yazılı ticari kullanım ve etiketsiz kullanım yetkisi belgelendiğinde kullanılır; aksi halde plan dışıdır. [Sağlayıcı sözleşmesi][5][6]
11. Luma'da ticari hak üretim anındaki uygun ücretli plana bağlıdır; Runway ticari kullanımı genel olarak kısıtlamadığını söyler; ikisi de girdi hakkı ve veri gizliliği yerine geçmez. [Sağlayıcı sözleşmesi][7][8]
12. Yeni müşteri hattı Sora'ya dayanmaz; web/app ve API kapanış tarihleri resmî erişim teyidi gelene kadar yalnız ikincil kaynakta bildirilmiş kabul edilir. Eski çıktı, prompt ve izinler yerelde saklanır. Veo için 22 Ekim 2026'da kapananların Gemini API Veo 3.1 Preview uçları olduğu belirtilir; tüm Veo/Flow ürününün kapandığı sonucu çıkarılmaz. [Platform kuralı][9][10]
13. AI müzik, klon ses, fotogerçekçi avatar ve üçüncü taraf şablon ayrı lisans/etiket kontrolü ister. [Resmi/Uygulayıcı][2][15][16]
14. Varyasyonun değeri farklı ihtiyaç, vaat, kanıt ve anlatıcıyı sınamasıdır; aynı videonun yüzeysel kopyalarını çoğaltma. [Reklam Stratejisi ve Reklam Kreatifi](<Reklam Stratejisi ve Reklam Kreatifi.md>) [Uygulayıcı]
15. Her AI planı model, sürüm, plan, tarih, prompt, referans, kaynak hakkı ve müşteri onayıyla kaydedilir; kaynak işaretleri silinmez. [Uygulayıcı]

## Karar matrisi: neyi makineye, neyi editöre verelim?

| İş | AI'nın yararlı çıktısı | İnsanın son kararı ve yayın eşiği |
|---|---|---|
| Röportaj/podcast | Transkript, konuşmacı ayırma, dolgu ve sessizlik önerisi, metinle kaba kurgu | Bağlam, ironi, olumsuzluk, sayı, duygusal nefes, kişinin itibarı; cümleyi kaynağından dinle. |
| Uzun videodan Reels/Shorts | Aday an, 9:16 kadraj, altyazı taslağı | İlk saniyelerde bağlam, tek başına anlaşılma, payoff, yüz/ürün güvenli alanı. |
| Multicam | Aktif konuşmacı açısı | Reaksiyon, aks, bakış ve dramatik vurgu. |
| Ses | Gürültü/eko, seviye, ambience taslağı | Kulaklık, telefon ve mono dinlemesi; metalik artefakt, sibilans, final loudness. |
| Renk | İlk eşleme, maske ve izleme | Ölçümlü düzeltme; ten, ürün rengi, legal seviye ve önce/sonra. |
| Ürün kreatifi | Arka plan, hook, format ve crop varyasyonu | Packshot, geometri, renk, fiyat ve işlev gerçek ürünle aynı. |
| B-roll | Soyut metafor, geçiş, storyboard, imkânsız kamera hareketi | Gerçek yer/olay/kanıt izlenimi veriyorsa çek; fotogerçekçi temsilî görüntüyü belirt. |
| Avatar/UGC | İç taslak ve düşük riskli açıklayıcı sunum | Sahte müşteri yorumu, uzman veya gerçek kişi deneyimi üretme. |

**Kırmızı çizgi:** Sağlık, hukuk, finans, güvenlik ve siyaset alanında AI kişiyi gerçek uzman gibi sunma; çocuk, gizli kampanya, kimlik ve müşterinin yayınlanmamış ürününü veri koşulu onaylanmamış tüketici aracına yükleme. Kişi/marka hakları, yanıltıcı reklam ve hassas sektör kontrolü ayrı kapıdır. [Resmi/Uygulayıcı][1][15][17]

## Kurgu araçları ve sınırları

### Premiere Pro

Media Intelligence doğal dille görüntü, transkript ve metadata araması; Text-Based Editing konuşma montajı; Enhance Speech diyalog temizliği; Remix müzik süresi uyarlaması; Generative Extend klip/ambiyans ucuna kısa uzantı; 2026 Generative Media Tool timeline içinde referansla üretim sağlar. [Resmi][11][12][13] Bunlar sahne seçimini hızlandırır. Yüzün konuşmasını veya ürünün kritik ayrıntısını uzatmak yanlış hareket üretebilir. Adobe'nin Generative Extend belgelerinde 360p–4K kaynak, 12–60 fps, 30 fps üstü kaynakta 30 fps üretim, 8-bit SDR uzantı, konuşma üretmeme ve müzik/çok kanallı ses sınırlamaları yer alır. HDR/10-bit çekimde uzantı ayrı shot olarak renk, grain, hareket ve codec açısından incelenir. Hız değiştirilmiş ve nested/multicam akışlarında bilinen sınırlamalar vardır. Kaynak transkript/XML/AAF güvenli kopyasını üretken işlemden önce sakla. [Resmi][12][14]

### DaVinci Resolve 20/21

Resolve 20 IntelliScript senaryoyu transkriptle eşleyip ilk timeline ve alternatif take katmanları, Multicam SmartSwitch aktif konuşmacı önerisi, Animated Subtitles ve Audio Assistant ilk ses düzeni verir. Resolve 21 IntelliSearch, Speech Generator, CineFocus, yüz/lekeleri düzenleyen araçlar, SlateID, UltraSharpen ve Motion Deblur ekler. Studio ile ücretsiz sürümün özellikleri aynı değildir; metin tabanlı kurgu ve birçok Neural Engine aracı Studio gerektirir. [Resmi][18][19][20] Voice Convert/Speech Generator'ın kısa örnekle ses oluşturabilmesi rıza yerine geçmez. Smart Reframe'in ürün ve yüz kadrajı, Magic Mask kenar titremesi, Auto Color'ın ten/ürün sadakati ve Audio Assistant'ın nihai miks kararı insan kontrolünden geçer.

### Descript, CapCut, Opus Clip ve benzerleri

Descript konuşma ve ekran kaydı ağırlıklı metinle revizyon için; CapCut hızlı sosyal şablon ve altyazı için; Opus Clip/Vizard/Submagic uzun kayıttan aday kısa klip havuzu için uygundur. [Uygulayıcı][21] `Virality score` başarı garantisi değil, aday sıralama sinyalidir. [Efsane?] CapCut şablon, font, stok ve müzik hakları tek paket sanılmamalı; Materials License Agreement'da kullanım türü ve müzik dağıtım kapsamı müşteri işi için okunmalı. [Sağlayıcı sözleşmesi][22] Türkçe altyazı desteğine ilişkin kaynaklar tutarsızdır: aracı 60 saniyelik özel isim/sayı/şive içeren kliple dene. Otomatik altyazıda ad, fiyat, olumsuzluk, noktalama ve satır kırımı iki gözle düzeltilir; en fazla iki satır stüdyo tercihidir, evrensel platform kuralı değildir. [Uygulayıcı]

## Üretken video modeli seçimi

| Model/servis | 30.10.2026 durumu ve uygun iş | Hak/veri ve sınır |
|---|---|---|
| Google Veo 3.1 / Flow | API belgesi Veo özelliklerini listeler; Flow/GA/Omni erişimi ve 4K/1080 için süre ile uzatma sınırı hesapta doğrulanıp teklif kartına yazılır. Atmosfer, metafor, ön görselleştirme. [Platform kuralı][10][23] | **Yalnız Gemini API Veo 3.1 Preview** uçlarının 22.10.2026'da kapandığı bildirilmiştir; buradan tüm Veo/Flow ürününün kapandığı ya da Flow erişiminin kesin sürdüğü sonucu çıkarılmaz. Google planı ve ticari şartlar proje anında teyit edilir; SynthID kaynak işareti korunur. |
| Gemini Omni Flash 1.1 | Flow yardımında 4/6/8/10 sn; standart 720p, taslak 360p; referans ve video düzenleme seçenekleri. [Resmi][23] | Türkiye/bölge erişimi ve ticari sözleşme teyit edilmedi. Sabit fiyat/kota burada verilmez. |
| OpenAI Sora 2 | Yeni müşteri üretim hattında dayanılacak araç değildir; web/app ve API kapanış tarihleri resmî erişim teyidi gelene kadar yalnız ikincil kaynakta bildirilmiş sayılır. [Sağlayıcı beyanı][9] | Eski çıktı, prompt, izin ve üretim anındaki şartlar yerelde arşivlenir. OpenAI `/sora/` sayfası bu denetimde 403 verdi; bu erişim kısıtı tek başına kapanış tarihi kanıtı değildir. |
| Runway | Image-to-video, storyboard, varyasyon, mevcut görüntü düzenleme. Model/plan süresi değişir. [Resmi][7] | Ticari kullanım genel olarak serbest; girdinin hakları kullanıcıda. Genel şartlarda veri/çıktı kullanım lisansı bulunduğundan gizli müşteri işi için plan/sözleşme teyidi. [Resmi][24] |
| Luma Dream Machine | Hızlı konsept ve B-roll; süre/çözünürlük modele göre değişir. | Free/Lite kişisel ve filigranlı; Plus/Unlimited/Enterprise döneminde üretilen çıktı ticari. Sonradan abonelik yükseltmek eski üretime hak eklemez. [Resmi][8][25] |
| Kling | Hareket kontrolü ve deneme varyasyonları. | Müşteri reklamında ancak güncel koşulların §3.1/§4.5/§4.6 hükümlerine uygun yazılı ticari kullanım ve etiketsiz kullanım yetkisi belgelenirse kullanılır; aksi halde plan dışıdır. [Sağlayıcı sözleşmesi][5][6] |
| Seedance/Dreamina, TikTok Symphony | Platform içi fikir, storyboard ve kısa dikey reklam taslağı. [Resmi][26] | Ünlü/telifli karakter/oyuncu benzerliği prompt'una girme; oyuncu avatarı lisans kapsamını ayrıca oku. 2026 telif itirazları ikincil kaynaktır. [Uygulayıcı][27] |

> ⚠️ Çelişki: Google'ın API belgesi **Gemini API Veo 3.1 Preview uçlarının** 22 Ekim'de kapandığını bildirirken Flow yardımı model seçeneklerini listeler. Bunlar farklı dağıtım yüzeyleridir; ürünün tümü kapanmış ya da Flow erişimi kesin sürüyormuş gibi yazılamaz. GA/Omni ve Flow erişimi hesapta doğrulanır. [Platform kuralı][10][23]

> ⚠️ Çelişki: Kling yardım/ücretli plan anlatımındaki ticari kullanım ile Kling genel koşullarının §3.1(d,e) ve §4.6 yazılı izin şartı çatışır. Genel koşulların açık reklam yasağı, pazarlama sayfasından daha güvenilir ve bağlayıcı kabul edilir; yazılı istisna/sözleşme gelene dek ücretli reklamda kullanılmaz. [Resmi][5][6]

> ⚠️ Çelişki: IntelliScript'in bulunamadığı yönündeki denetim notuna karşı Blackmagic'in Resolve 20 özellik kılavuzu özelliği doğruluyor; birincil ürün kılavuzu esas alınır. `/products/davinciresolve/ai` adresi bu denetimde ürün ana sayfasına yönlendiği için tek başına özellik kanıtı sayılmaz. [Sağlayıcı belgesi][18][19][20]

### Aynı brief ile model testi

Aynı referans kare, shot brief ve yasak listesiyle her modelden en az üç örnek üret. Prompt'ta özne, eylem, mekân, kamera, ışık, süre ve istenmeyen öğeleri yaz. Beş alanda 1–5 puan ver: ürün sadakati, fizik/doğallık, yüz/el, kamera niyeti, kurguya bağlanabilirlik. Logoyu ve okunacak yazıyı mümkünse katman birleştirmede (`compositing`) ekle. `Kabul edilen saniye / üretilen saniye` ile verimi, kredi + insan QC saatiyle gerçek maliyeti ölç. Model/sürüm/plan/tarih/seed/prompt/referans/ham çıktı ve lisans ekran görüntüsünü sakla. [Uygulayıcı]

### B-roll'ü master'a bağlama

Gerçek ürün packshot'ını ve gerçek mekânı çek. AI'ya atmosfer, arka plan dokusu, soyut geçiş veya storyboard ver; izleyicinin "bu konutun manzarası" diye algılayacağı sentetik planı kullanma. Image-to-video için onaylı başlangıç karesi ve gerekiyorsa insan tasarımı son kare kullan. Jenerasyonun tamamını tutmak zorunda değilsin; temiz birkaç kare match cut, cutaway veya parallax için yeterli olabilir. Planlar arasında grain, motion blur, lens distortion, black level, white balance ve shutter hissini eşleştir. Ürünün üzerindeki yazı, logo, eller, dişler, gözler, yansıma, gölge ve mekânsal sürekliliği kare kare denetle. [Uygulayıcı]

## Yapay zekâ seslendirme, dublaj ve klon

ElevenLabs'te ücretsiz plan ticari lisans sağlamaz; ücretli planda ticari kullanım mümkündür, fakat ses örneğini kullanma hakkı ayrıca gerekir. [Resmi][15][16] Türkçe destek ibaresi yayın kalitesi kanıtı değildir. Aynı 30–60 saniyelik metni iki veya üç modelde kör dinlet: marka ve ilçe adı, 2026 gibi tarih, fiyat, yüzde, URL, `de/da`, soru vurgusu ve yabancı kelime olsun. Telefon hoparlörü ve kulaklıkta telaffuz, ritim, sibilans ve metalik artefaktları değerlendir. Müşteriye ses seçimi demosunu onaylat; metin değişiminin yeniden üretim maliyetini teklifte göster. [Uygulayıcı]

Gerçek ses/yüz için izin belgesinde kişi ve kaynak kayıt, model üretme yetkisi, marka/ürün, metin sınıfı, mecra/ülke/dil/süre, ücretli (`paid`) kullanım, yeni metin/dublaj/türev yetkisi, her script onayı, hassas sektör ve rakip yasağı, saklama/silme, sözleşme sonu reklamlar, ücret/yenileme ve ihlal sorumluluğu yazmalı. ElevenLabs yaşayan kişinin sesini izinsiz klonlamayı ve yanıltıcı onayı yasaklar; kaynak işaretlerini kaldırma. [Sağlayıcı sözleşmesi][15] Kendi sesini YouTube voice-over için klonlamak beyan gerektirmeyen örnekler arasında olsa da müşteri kullanım kaydına işlenir. [Platform kuralı][2] Türkçe model kalitesi için bağımsız 2026 kıyası yok; "v4 her dilde en iyi" iddiası doğrulanmadı.

## 🏷️ Platform yapay zekâ etiketleme tablosu

| Yüzey | Ne zaman beyan/etiket? | İşlem ve nüans | Kaynak |
|---|---|---|---|
| Instagram/Facebook organik | Fotogerçekçi video veya gerçekçi ses dijital üretilmiş/anlamlı değiştirilmişse. | Üretici beyanı ve otomatik sinyaller; `AI info`. Yalnız küçük düzenlemenin etiketi farklı konumda olabilir. Metadata'yı silme. | [Resmi][28] |
| Meta reklam | Meta araçlarıyla tamamen üretilen/önemli düzenlenen; üçüncü taraf AI sinyallerinin algılanması ve etiketlenmesi kademeli duyuruldu. | Bölge ve hesapta test reklamıyla doğrula; `About this ad` içindeki `AI info` görünümünü kaydet. Standart ticari reklam için ayrı evrensel "AI toggle" varlığı doğrulanmadı. | [Platform kuralı][3] |
| TikTok organik | Gerçekçi AI sahnesi/kişi veya anlamlı düzenleme. | Gönderi AI etiketi/içerik içi not; C2PA ile otomatik etiket olabilir ve geri alınamayabilir. Küçük filtre, renk, gürültü için genelde gerekmez. | [Resmi][4][29] |
| TikTok Shop/reklam | Gerçekçi AI için beyan; ürün ve kişi yanıltması ayrıca yasak. | Gerçek kişinin sahte onayı, sahte uzman, ürünün boyut/renk/malzeme/sonucunu değiştirme yok. Symphony üretimi otomatik etiketlenebilir. Türkiye reklam beyanı ayrıca incelenir. | [Resmi][30][26] |
| YouTube uzun/Shorts | Gerçek kişinin yapmadığı söz/eylem, değiştirilmiş gerçek olay/yer, olmamış gerçekçi sahne; videonun odağı AI müzikse. | Studio `AI use` beyanı tek başına para kazanma/öneri cezası değildir; özgünlük, yeniden kullanılan içerik, telif ve reklam uygunluğu ayrıca denetlenir. Senaryo, altyazı, büyütme, küçük renk düzeltmesi ve kendi sesini klonlama örneklerinde genelde gerekmez. | [Platform kuralı][2][17][31][32] |
| Türkiye reklamı (tüm mecralar) | Tüketiciyi önemli etkileyen AI kullanımı ve insandan ayırt edilemeyen dijital karakter. | Açık, anlaşılır ve ayırt edilebilir Türkçe beyan; gerçek kişinin sahte deneyim/tavsiyeli dijital kopyası yasak. Platform etiketi tek başına yeterli sayılmamalı. | [Resmi][1] |

Meta'nın eski yardım metnindeki "üçüncü taraf araca etiket yok" bilgisi 1 Haziran 2026 duyurusuyla eskidi. Yeni resmî duyuru daha güvenilir. [3] YouTube'un Mayıs 2026 etiket konumu değişikliği YouTube blogundan, YPP'nin `repetitious` → `inauthentic` adı ise 15 Temmuz 2025 açıklamasından gelir. [31][32] TikTok'un 24 Eylül 2026 Topluluk Kuralları yürürlüğü kendi sayfasından teyit edilir; AI etiketine ayrı bir "21 Temmuz reklam kuralı" iddiası resmî olarak doğrulanmadı. [4]

**Türkiye'de video içine örnek beyan:** `Bu reklamda yapay zekâ ile oluşturulmuş görüntüler kullanılmıştır.` / `Bu reklamdaki sunucu yapay zekâ ile oluşturulmuş dijital karakterdir.` / `Temsilî görüntüdür; yapay zekâ ile üretilmiştir.` Bunlar mevzuatın zorunlu tek kalıbı değildir. İlk görünümde mobilde okunur, kontrastlı ve yeterli süre tutulması stüdyo tercihidir; resmî piksel/saniye eşiği bulunmadı. Sesli avatar reklamında sesli beyan da düşünülür. [Uygulayıcı]

## Türkiye'de hak, reklam ve veri sınırı

Resmî Gazete, 1 Temmuz 2026, sayı 33297'de yayımlanan değişikliğin 1 Ağustos 2026'da yürürlüğe girdiği Bakanlık duyurusunda belirtilir. Ticaret Bakanlığı, ayırt edilemeyen dijital karakterin açık beyanını ve gerçek kişinin AI kopyasıyla gerçeğe aykırı deneyim/tavsiye reklamının yasaklığını açıklar. Hedefli reklamda kriter bilgisi ve çocukların profillemeyle hedeflenmesine ilişkin hükümler de vardır; influencer reklam işaretleri ayrıca uygulanır. [Kamu mevzuatı][1][33] Resmî Gazete bağlantısı bu denetimde zaman aşımına uğradı; sayı ve madde ayrıntıları erişilebilir birincil metinden yeniden kontrol edilir. Yapay karakteri gerçek müşteri, doktor, avukat veya emlak danışmanı gibi göstermek hem güven hem mevzuat riski doğurur. Hak, veri ve iddia kontrolünü müşteri ile yazılı kapat.

Ticari kullanım izni, çıktı üzerinde telif koruması, benzersizlik, üçüncü kişi haklarının temizliği veya reklam iddiasının doğruluğu demek değildir. ABD Copyright Office'in 2025 raporu yalnız prompt'un tek başına insan yazarlığı oluşturmadığını; insan seçimi/düzenlemesi ve algılanabilir yaratıcı katkının olay bazında değerlendirildiğini açıklar. Türkiye'de AI çıktı eser sahipliği için bu notlarda kesin birincil karar yok. [Resmi][34] Luma çıktının benzerlerinin oluşabileceğini belirtir. [Resmi][25] AB'ye yayınlanan işte AI Act madde 50 şeffaflık yükümlülükleri ve geçiş tarihleri ayrıca hukuk kontrolüne girer; notlardaki ceza tavanı ve erteleme ayrıntıları birincil metinle doğrulanmadığı için burada kesin sayı verilmez. [Uygulayıcı][35]

## AI ile kreatif test ve platform araçları

Meta Advantage+ creative statik varlıklardan video, Ads Creative Studio'da hook, ses, süre, overlay, altyazı ve son sahne varyasyonu sunuyor; katalog videosu ve bazı agent özellikleri beta/hesaba bağlı. [Resmi][36] Meta'nın 2026 beta performans yüzdeleri sağlayıcının kendi örneklemidir; bir müşteri projesi müşterilerine eşik veya garanti olarak taşınmaz. [Resmi/Veri][37] TikTok Symphony Assistant trend/top ad/script araştırması, Symphony Agent brief → içgörü → storyboard → video taslağı, Creative Studio avatar/dublaj seçenekleri sağlar; Türkçe giriş/çıkış ve Türkiye erişimi hesapta doğrulanmalı. [Resmi][26][38] Trend veya Top Ads'i kopyalamak marka özgünlüğü sağlamaz.

Test hücresi bir ana değişken taşır: hook (problem/sonuç/merak/sosyal kanıt), görsel mekanizma (gerçek demo/creator/stilize B-roll), vaat, CTA veya süre. Örnek matris 3 hook × 2 gövde × 2 CTA = 12 kombinasyon; düşük bütçede önce hook, sonra gövde, sonra CTA. Bu sayı platform eşiği değil, deney tasarımı örneğidir. Control kreatifi kilitle, varyasyonları `KAMPANYA_H1_B2_C1_AI-BROLL_v03` gibi kimlikle ayır, otomatik platform varyasyonlarının asset raporunu iste. Aynı anda oyuncu, müzik, teklif, süre ve CTA değişirse sonucu AI etkisi diye yorumlama. [Uygulayıcı]

Önceden hedef ve karar metriği yaz: ilk saniye tutma, izlenme, CTR, nitelikli mesaj, CVR, CPA, rezervasyon veya satış. Düşük CPM/yüksek CTR tek başına başarı değildir. [Reklam Stratejisi ve Reklam Kreatifi](<Reklam Stratejisi ve Reklam Kreatifi.md>) metrik tanımlarını ve atıf sorunlarını açar. Kazanan AI taslağı yüksek bütçeli ölçek için gerekirse gerçek çekimle yeniden üret. Satıcı bloglarındaki "AI UGC insan UGC'yi geçti" veya tersi yüzdeleri bağımsız kanıt sayma. [Efsane?]

## İzleyici tepkisi: sayıların kapsamı

Bentley–Gallup'un 2026 ABD yetişkinleri çalışmasında reklamlarda AI kullanımına %49 olumsuz, %19 olumlu bakıldı; fikir/ilk taslak desteği %75 kabul edilebilir, AI kişi veya sese %62 karşı. [Veri][39] IAB'nin genç ABD tüketicileri ve reklam yöneticileri araştırmasında tüketici ile yönetici beklentisi arasında fark var; AI beyanının satın alma davranışını her zaman bozduğu sonucu çıkmıyor. [Veri][40] Kantar/Affectiva görünür yapaylığın dikkat dağıtması ile doğal bütünleşmenin farklı etkilerini buldu; Capgemini'de beyan beklentisi ve sentetik influencer güvensizliği öne çıktı. [Veri][41][42] Raptive'ın ABD'de 3.000 kişi temelli satıcı araştırması AI sanılan içerikte güven/özgünlük/duygusal bağ kaybı bildirir; deneyin yöntem ayrıntıları ve Türkiye aktarılabilirliği sınırlı. [Veri, satıcı][43] Akademik deneyler beyanın yenilik algısını artırıp özgünlük veya güveni düşürebildiğini gösteriyor; bağlamlar farklı. [Veri][44][45] Dolayısıyla insan tanıklığına dayanan planda gerçek insan, stilize fikirde AI kullanımı makul bir çalışma hipotezidir; Türkiye için ölçülmüş kural değildir. [Uygulayıcı]

## 🛠️ Stüdyo iş akışına yapay zekâ reçetesi

### 1. Brief ve hak kapısı

Müşteriye AI kullanım izni/kapsamı, yüklenebilir veri, gerçek ürün/kişi/yer iddiaları, sektör kısıtı ve beyan onayını yazılı sor. Her sahneye `ÇEK / STOK / AI-ASSIST / AI-ALTERED / AI-FULL` etiketi koy. Gizli prototip, çocuk, kimlik ve yayınlanmamış kampanya görselini eğitim/saklama koşulları onaylanmamış araca aktarma. Onaylı araç kartında sözleşme sürümü ve son kontrol tarihi, sağlayıcı, hesap/plan, ücretli reklam hakkı, girdinin eğitimde kullanımı ve vazgeçme seçeneği, saklama/silme, alt işleyen/ülke, referans izni, müşteri onayı ve sorumlu kişi ayrı alanlardır. Kişisel verinin yurt dışına aktarımı için KVKK m.9 uygunluğunu hukukçuya yazılı teyit ettir. [Kamu mevzuatı][24][48]

### 2. Üretim ve kurgu kapısı

Klasör: `01_SOURCE / 02_TRANSCRIPTS / 03_AI_INPUT / 04_AI_OUTPUT_RAW / 05_APPROVED / 06_LICENSE_CONSENT / 07_MASTERS`. Her üretimi model, sürüm, tarih, plan, prompt, referans hak sahibi, seed, onaylayan ile kaydet. AI planını ayrı track/renk etiketi üzerinde tut. Kurgu FilmCraft/Remotion veya NLE'de yapılıyorsa onaylı gerçek ürün ve marka katmanını sentetik arka plana katman birleştirme ile bağla. Renk ölçümü, önce/sonra, ses QC ve 4K master standardını tüm varyantlara uygula. [Uygulayıcı]

### 3. Onay ve teslim kapısı

| Kapı | Sahip | Durma nedeni |
|---|---|---|
| Brief/hak | Yapımcı ve hesap yöneticisi | Girdi hakkı, izin, iddia kanıtı yok |
| Görsel | Kıdemli editör/art director | Ürün, anatomi, fizik, planlar arası süreklilik (`continuity`) veya 4K kalite kusuru |
| Ses | Sesçi ve Türkçe kontrol | Klon izni, telaffuz veya miks hatası |
| Hukuk/platform | Yapımcı, gerektiğinde hukukçu | Dijital kopya yasağı, beyan, lisans veya sektör kuralı |
| Müşteri | Yetkili müşteri | Yazılı master/beyan onayı yok |
| Upload | Sosyal/performance uzmanı | Platform etiketi, açıklama veya doğru dosya eksik |

Kurgu bittiğinde `.fcproj` kaydedilir ve yalnız inceleme dosyası dolaştırılır; **dikey 2160×3840 veya yatay 3840×2160 onaylı 4K export** ancak kullanıcı ve iç kapılar kapanınca alınır. HD master/render yoktur; 1080 yalnız platform yükleme türevidir. Her videoda ölçümlü renk düzeltme, hafif görünüm ve önce/sonra kontrolü tamamlanır. Teslim paketinde master, platform varyantları, AI kullanım kaydı, rıza ve lisans kanıtı, onay kaydı ve export hash'i olsun. C2PA/Content Credentials mümkünse koru; platform etiketi ayrıca uygula. Kurgu Ustalığı Rehberi [Stüdyo kuralı]

### 4. Pilot ve ölçüm

İlk 30 gün düşük riskli transkript, medya arama, altyazı taslağı, reframe ve iç storyboard/B-roll denemesiyle başla. İş türü bazında kaba kurgu saati, altyazı düzeltme oranı, üretilen/kabul edilen AI saniyesi, jenerasyon kredisi, QC saati, müşteri revizyonu ve etiket hatasını kaydet. `AI maliyeti = abonelik/kredi payı + başarısız üretim + insan saati + hak/uyum + revizyon payı`. `AI ile %X hızlandık` ancak aynı iş türünde karşılaştırmalı kayıt varsa [Veri] olur. [Uygulayıcı]

### Teklif ve fiyatlama

Strateji/kreatif yön, gerçek çekim, AI geliştirme, post, hak/uyum, format ve hook varyasyonları, başarısız üretim/retake havuzu, avatar/ses kullanım süresi ve paid media kapsamını ayrı kalemleştir. Sabit kapsam (hero + belirli varyasyon ve revizyon), haftalık test sprinti, aylık öğrenme retainer'ı veya temel üretim + gerçekleşen kredi/saat hibriti kullanılabilir. "AI ucuzladı" diye otomatik indirim verme; hız, seçenek ve teslim sorumluluğunu fiyatla. Sözleşmede AI opt-out, model/sağlayıcı değişimi, benzersizlik garantisi verilmemesi, müşteri asset hakkı, revizyon sınırı, zorunlu beyan ve prompt/ham dosya teslim kapsamı olsun. [Uygulayıcı]

## 🎬 Kurgu masasında kontrol listesi

- [ ] Brief'te AI kapsamı, gerçek iddia ve yasak veri açık.
- [ ] Kaynak görüntü, ses ve referansın hak sahibi kayıtlı; sağlayıcı planı ticari işe uygun.
- [ ] Kişi yüzü/sesi varsa kapsamlı yazılı rıza dosyada; sahte deneyim/tavsiye yok.
- [ ] AI planları track, shot listesi ve kullanım kaydında ayrı işaretli.
- [ ] Ürün geometrisi, renk, yazı, logo, fiyat ve teklif gerçek kanıtla eşleşiyor.
- [ ] El, diş, göz, yansıma, gölge, fizik ve continuity kare kare kontrol edildi.
- [ ] Türkçe özel adlar, sayı, olumsuzluk ve altyazı kaynak sesle doğrulandı.
- [ ] Grain, fps, motion blur, shutter, black level, ambiyans eşleşti.
- [ ] Ölçümlü renk düzeltme ve önce/sonra kaydı her videoda var.
- [ ] Dikey 2160×3840 / yatay 3840×2160 master ve büyütülen AI planın kalite incelemesi tamam.
- [ ] Türkiye beyanı ve Meta/TikTok/YouTube etiket gereksinimi her varyantta incelendi.
- [ ] Alkol satan mekânın görüntü/metninde alkol görünmüyor, adı geçmiyor.
- [ ] Müşteri yazılı master ve beyan onayı verdi; ardından onaylı 4K export alındı.
- [ ] Prompt, model/plan tarihi, ham üretim, lisans/consent, master hash'i arşivlendi.

## 🧭 Bizim işlere uygulama

| İş | Somut AI kullanımı | İnsan kanıtı ve sınır |
|---|---|---|
| **bir müşteri projesi Studio CS** | Shot log, transkript, müşteri revizyonlarını metinle toplama, iç previs; referans kareden soyut geçiş; kampanya varyasyon kayıt sistemi. | Stüdyonun portföyündeki gerçek çekim, ölçümlü color önce/sonra ve onaylı 4K teslim görünür kalsın. |
| **bir müşteri projesi** | Yemek/alkolsüz servis/müzik için metin taslağı; gerçek mekân çekiminin altyazısı. | Alkol görünmez, adı geçmez: şişe, bardak, etiket, menü, arka plan ve sentetik plan da denetlenir. Meyhane Pazarlamasında Hukuki Sınırlar (Türkiye, 2026) ön kontrolü. |
| **bir müşteri projesi** | Uzun çekimden aday komik/öğretici anlar, otomatik 9:16 ve altyazı taslağı; hook hipotezleri. | İroni, kişiler arası bağlam ve markalı söz insan dinlemesinde; otomatik kırpma yüzleri kesmemeli. |
| **bir müşteri projesi** | Transkriptle bölüm logu, konu/alıntı arama, Shorts adayı, ses temizliği ve çok kameralı ilk seçki. | Konuğun sözünü anlamı değiştirecek biçimde kesme; AI konuk sesi/yüzü oluşturma; yazılı konuk izni. |
| **bir müşteri projesi** | Gerçek etkinlik çekimine jenerik açılış/previs, programdan format varyasyonları. | Gerçekte olmayan kalabalık, sahne, sanatçı veya deneyim görüntüsü vaat diye kullanılmaz. |
| **bir müşteri projesi** | Çekilmiş park videosundan aile/ekip/farklı aktivite hook'ları ve dikey kadraj. | Gerçek parkur, güvenlik ekipmanı, yaş/süre koşulu ve deneyim çekimle kanıtlanır; yapay risk/başarı sahnesi yok. |
| **bir müşteri projesi** | Gerçek portföy çekiminde transkript, kadraj, altyazı, sanal mobilya konsepti yalnız açık temsilî işaretle. | Manzara, metrekare, kat, cephe, gün ışığı ve konutun fiziksel durumu sentetik değiştirilmez; danışman avatarı gerçek danışman diye sunulmaz. |

## 🧪 Efsane mi gerçek mi

| İddia | Durum | Kanıt |
|---|---|---|
| "AI etiketi her zaman erişim/geliri düşürür." | Efsane? | YouTube beyanın tek başına para kazanma ve öneriyi kısıtlamadığını söyler; reklam dönüşümü bağlama bağlı. [2][31][44] |
| "AI ile yapılmış her YouTube videosu para kazanamaz." | Yanlış | Sorun AI aracı değil, seri/şablon `inauthentic content`; 15.07.2025 politika netleştirmesi. [17][32] |
| "Ticari kullanım hakkı = telif ve benzersizlik garantisi." | Yanlış | Sağlayıcı izni, üçüncü kişi hakları ve insan yazarlığı ayrı. [7][25][34] |
| "Ücretli Kling planı reklam için kesin yeterli." | Çelişkili | Genel şart §3.1 ve §4.6 yazılı izin istiyor. [5][6] |
| "Veo tamamen 22 Ekim 2026'da kapandı." | Yanlış | Gemini API Preview uçları kapandı; Flow Veo listeliyor. [10][23] |
| "Sora hâlâ müşteri işi için güncel araç." | Yanlış | OpenAI 26.04.2026 ürün kapanışını duyurdu. [9] |
| "AI'dan çıkan 720p dosya 4K master'da doğal 4K ayrıntıdır." | Yanlış | Upscale piksel sayısını büyütür; kaynak ayrıntısını doğrulamaz. [Uygulayıcı] |
| "Virality score başarıyı garanti eder." | Efsane? | Bağımsız tahmin geçerliği bulunmadı; kendi hesap testinde ölç. |
| "AI UGC her zaman insan UGC'den ucuz dönüşüm getirir." | Efsane? | Satıcı karşılaştırmaları yöntem ve kategori bakımından karışık; bağımsız Türkiye verisi yok. [39][40][43] |
| "Platform etiketi Türkiye reklam beyanını tek başına tamamlar." | Doğrulanmadı | Bakanlık açık/ayırt edilebilir beyan der; platform toggle'ına eşdeğerlik açıklaması bulunmadı. [1] |

## 🕰️ Değişiklik takvimi

| Tarih | Değişiklik | Uygulama |
|---|---|---|
| 05.04.2024; 2024 sonbaharı | Meta AI içerik etiketleme yaklaşımı, `AI info` adlandırması/görünürlük düzeni. [28] | Organik gönderinin beyanını kontrol et. |
| 09.05.2024 | TikTok dış araçların C2PA işaretinden otomatik AI etiketi uygulamaya başladı. [29] | Metadata'yı silme. |
| 03.02.2025 → 01.06.2026 | Meta reklam AI etiketi kendi araçlarından üçüncü taraf sinyallerine genişledi. [3] | `About this ad` ve fotogerçekçi insan etiket konumunu kontrol et. |
| 15.07.2025 | YouTube YPP `repetitious` adı `inauthentic content` oldu. [32] | Seri şablon varyasyonlarını özgün hikâyeyle ayır. |
| 30.09.2025 → 26.04.2026 | Sora 2 tanıtıldı; Sora ürünü kapandı. [9] | Yeni müşteri pipeline'ından çıkar. |
| 01.07.2026 → 01.08.2026 | Türkiye reklam yönetmeliği yayımlandı ve AI/dijital kopya hükümleri yürürlüğe girdi. [1][33] | Beyan ve yasak deneyim/tavsiye denetimi. |
| 22.06.2026 | TikTok Symphony Agent/Creative Studio yeni üretim akışları duyurdu. [26][38] | Hesap erişimini ve avatar haklarını kontrol et. |
| 24.09.2026 | TikTok Topluluk Kuralları'nın 2026 sürümü yürürlüğe girdi. [4] | Gerçekçi AI gönderi beyanını yeniden değerlendir. |
| 22.10.2026 | Gemini API Veo 3.1 Preview uçları kapandı. [10] | Omni veya GA uçlarına göç; Flow durumunu ayrı izle. |

## ❓ Açık sorular

1. Kling'in ücretli plan/yazılı izin çatışması: sağlayıcıdan müşteri reklamı, süre, ülke, paid media ve marka işareti için yazılı yanıt al; gelene kadar yayınlama.
2. Google Flow/Omni'nin Türkiye erişimi, ticari çıktı hakkı ve tazminatı: ilgili hesapta ürün/plan koşullarının tarihli ekran görüntüsünü ve sözleşmeyi sakla.
3. Meta'da üçüncü taraf AI reklam etiketi ve yeni kreatif özellikler Türkiye hesabında nasıl görünüyor? İç test reklamının `About this ad` ekranını ve asset raporunu kaydet.
4. Türkiye beyanının kesin font, saniye ve konum standardı yayımlandı mı? Kaynak bulunmadı; kampanya hukukçusuna örnek master üzerinden sor.
5. Türkçe ses modellerinde telaffuz ve dinleyici kabulü: aynı metinle kör panel, hata sayısı ve maliyet/retake oranı ölç.
6. AI etiketinin yerel reklam sonuçlarına etkisi: aynı vaat/gerçek kanıt ve benzer bütçeli, etikete uygun kreatifleri karşılaştır; etiket gizleme deneyi yapma.
7. Hangi AI planlar gerçek çekimle kıyaslandığında kabul ediliyor? Onaylanan/üretilen saniye ve müşteri revizyonu tut.
8. TikTok Symphony avatarlarında Türkçe ve kullanım hakları; CapCut varlıklarının paid/başka platform lisansı: panel ve resmî sözleşmeyle iş bazında doğrula.
9. AB'ye yayınlanacak kampanyalarda AI Act madde 50'nin somut beyan/işaretleme ve geçiş tarihi: AB hukuk metni ve yerel danışmanla teyit et; ikincil ceza tavanlarını burada kullanma.
10. Türkiye'de AI eser sahipliği, RTÜK kuralı, TBMM kanun teklifi ve ilk Reklam Kurulu uygulamaları: birincil karar/metin bulunmadan kesin hüküm yazma.

## 🔬 Saha karşılaştırması (Ekim 2026)

[Uygulayıcı, sponsorlu] bir müşteri projesi’nün aynı promptla yaptığı dört testte Seedance 2.5 aksiyon ve sıvıda; FLUX 3 oyunculuk ve kalabalıkta birinci seçildi.
FLUX 3 referans görselle çalışmıyor; ilk/ara/son kare veya yazıdan video kullanıyor.
Modeller bazen gerçek oyuncuyu birebir üretebiliyor; ticari işte benzerlik riski kontrol edilmeli.
Ayrıntı ve yöntemin sınırları: bir müşteri projesi.

## 📚 Kaynaklar

Kaynak türleri güven düzeyini eşitlemez: `[Kamu mevzuatı]`, `[Platform kuralı]`, `[Sağlayıcı sözleşmesi]`, `[Satıcı/organizatör beyanı]`, `[Bağımsız veri]` ve `[Uygulayıcı]` ayrı okunur. Aşağıdaki eski `[Resmi]` kayıtlar kaynak sahibini gösterir; tek başına kamu mevzuatı anlamına gelmez.

1. Ticari Reklam Yönetmeliği değişikliği duyurusu — T.C. Ticaret Bakanlığı — 01.07.2026 — https://www.ticaret.gov.tr/haberler/ticaret-bakanligi-tarafindan-ticari-reklam-ve-haksiz-ticari-uygulamalar-yonetmeliginde-yapilan-degisikliklerle-tuketicilerin-aldatici-reklam-ve-ticari-uygulamalara-karsi-korunmasi-guclendiriliyor — [Kamu mevzuatı] — C/Cl
2. Disclosing use of GenAI content — YouTube Help — erişim 30.10.2026 — https://support.google.com/youtube/answer/14328491 — [Resmi] — C/Cl
3. Expanding GenAI Transparency for Meta's Ads Products — Meta — 03.02.2025, güncelleme 01.06.2026 — https://about.fb.com/news/2025/02/gen-ai-transparency-metas-ads-products/ — [Resmi] — C/Cl
4. Integrity and Authenticity, Community Guidelines — TikTok — sürüm 24.09.2026 — https://www.tiktok.com/community-guidelines/en/integrity-authenticity — [Resmi] — Cl
5. Kling AI Terms of Service / User Policy — Kling — 21.04.2026 — https://kling.ai/docs/user-policy — [Sağlayıcı sözleşmesi] — C/Cl
6. Kling AI Assistance — Kling — erişim 30.10.2026 — https://kling.ai/explore/kling_ai_assistance — [Resmi] — C
7. Commercial use of Runway content — Runway Help — erişim 30.10.2026 — https://help.runwayml.com/hc/en-us/articles/21668707517587-Can-I-use-the-content-I-made-in-Runway-for-commercial-purposes — [Resmi] — C
8. Dream Machine Guide: Licensing — Luma — 28.05.2025 — https://lumalabs.ai/learning-hub/licensing — [Resmi] — C/Cl
9. Sora 2 is here; kapanış tarihi bu denetimde doğrudan teyit edilemedi — OpenAI — 30.09.2025 — https://openai.com/index/sora-2/ — [Sağlayıcı beyanı] — C/Cl
10. Generate videos with Veo 3.1 in Gemini API — Google AI — güncelleme 22.10.2026 — https://ai.google.dev/gemini-api/docs/veo — [Resmi] — C/Cl
11. What's new in Premiere on desktop — Adobe — 2025–2026 — https://helpx.adobe.com/premiere/desktop/whats-new/whats-new.html — [Resmi] — C
12. Generative Extend overview — Adobe — 09.09.2026 — https://helpx.adobe.com/premiere/desktop/edit-projects/edit-with-generative-ai/generative-extend-overview.html — [Resmi] — C
13. Generative Media Tool overview — Adobe — 09.09.2026 — https://helpx.adobe.com/premiere/desktop/edit-projects/edit-with-generative-ai/generative-media-tool-overview.html — [Resmi] — C
14. Generative Extend known issues — Adobe — 02.04.2026 — https://helpx.adobe.com/premiere/desktop/troubleshooting/limitations-and-known-issues/generative-extend-known-issues.html — [Resmi] — C
15. Prohibited Use Policy — ElevenLabs — erişim 30.10.2026 — https://elevenlabs.io/use-policy — [Resmi] — C/Cl
16. ElevenLabs Pricing — ElevenLabs — erişim 30.10.2026 — https://elevenlabs.io/pricing — [Resmi] — Cl
17. YouTube channel monetization policies — YouTube Help — erişim 30.10.2026 — https://support.google.com/youtube/answer/1311392 — [Resmi] — C/Cl
18. DaVinci Resolve 20 New Features Guide — Blackmagic Design — 2025 — https://documents.blackmagicdesign.com/au/SupportNotes/DaVinci_Resolve_20_New_Features_Guide.pdf — [Resmi] — C
19. DaVinci Resolve 21 Features — Blackmagic Design — 14.04.2026 — https://www.blackmagicdesign.com/media/release/20260414-01 — [Resmi] — C
20. DaVinci Resolve AI features — Blackmagic Design — erişim 30.10.2026; adres ürün ana sayfasına yönleniyor, özellik kanıtı için [18][19] kullanılır — https://www.blackmagicdesign.com/products/davinciresolve/ai — [Sağlayıcı belgesi] — Cl
21. Meet Underlord — Descript — erişim 30.10.2026 — https://www.descript.com/blog/article/descript-season-6-meet-underlord — [Resmi] — Cl
22. Materials License Agreement — CapCut — 22.01.2026 sürümü, erişim 30.10.2026 — https://www.capcut.com/material-license-agreement — [Resmi] — Cl
23. Learn about Google Flow models & supported features — Google Flow Help — erişim 30.10.2026 — https://support.google.com/flow/answer/16352836?hl=en — [Resmi] — Cl
24. Terms of Use — Runway — erişim 30.10.2026 — https://runway.com/terms-of-use — [Sağlayıcı sözleşmesi] — Cl
25. Terms of Service — Luma — 14.05.2026 — https://lumalabs.ai/legal/tos — [Resmi] — Cl
26. Meet TikTok Symphony — TikTok for Business — 22.06.2026 — https://ads.tiktok.com/business/en-US/blog/tiktok-symphony-ai-creative-suite — [Resmi] — C/Cl
27. Disney–ByteDance Seedance cease-and-desist — The Wrap — 2026 — https://www.thewrap.com/industry-news/public-policy-legal/disney-bytedance-seedance-cease-and-desist/ — [Uygulayıcı] — Cl
28. Our approach to labeling AI-generated content — Meta — 05.04.2024, güncelleme 23.10.2025 — https://about.fb.com/news/2024/04/metas-approach-to-labeling-ai-generated-content-and-manipulated-media/ — [Resmi] — C
29. Partnering to advance AI transparency — TikTok Newsroom — 09.05.2024 — https://newsroom.tiktok.com/partnering-with-our-industry-to-advance-ai-transparency-and-literacy — [Resmi] — C
30. AI-Generated Content Restrictions and Requirements — TikTok Shop Seller University — erişim 30.10.2026 — https://seller-us.tiktok.com/university/essay?knowledge_id=491489038501663&lang=en — [Resmi] — Cl
31. Improving AI labels for viewers and creators — YouTube Blog — 27.05.2026 — https://blog.youtube/news-and-events/improving-ai-labels-viewers-creators/ — [Resmi] — C
32. Response to creator questions about YPP policies — YouTube — 10.07.2025 — https://support.google.com/youtube/blog/356734251/response-to-creator-questions-about-ypp-policies-july-2025 — [Resmi] — C
33. Resmî Gazete, 1 Temmuz 2026, sayı 33297 — T.C. Resmî Gazete — bağlantı 30.10.2026 denetiminde zaman aşımına uğradı — https://www.resmigazete.gov.tr/eskiler/2026/07/20260701-9.htm — [Kamu mevzuatı; erişim doğrulanamadı] — Cl
34. Copyright and Artificial Intelligence, Part 2 — U.S. Copyright Office — 29.01.2025 — https://www.copyright.gov/ai/Copyright-and-Artificial-Intelligence-Part-2-Copyrightability-Report.pdf — [Resmi] — Cl
35. EU AI Act transparency obligations analysis — Ropes & Gray — 2026 — https://www.ropesgray.com/en/insights/viewpoints/2026/08/102nfqm/you-talkin-to-me-operationalising-the-eu-ai-acts-transparency-obligations — [Uygulayıcı] — Cl
36. Advertising Week New York 2026 AI creative capabilities — Meta — 10.2026 — https://about.fb.com/ltam/news/2026/10/advertising-week-new-york-2026-nuevas-capacidades-de-ia-para-guiar-campanas-y-llegar-a-los-clientes/ — [Resmi] — C
37. AI video generation beta results — Meta — 03.2026 — https://about.fb.com/ltam/news/2026/03/del-comercio-a-la-cultura-como-la-ia-impulsa-la-conexion-personalizada-y-el-crecimiento-a-lo-largo-del-funnel/amp/ — [Resmi/Veri, satıcı] — C
38. Introducing Symphony Agent — TikTok for Business — 22.06.2026 — https://ads.tiktok.com/business/en-US/blog/symphony-agent — [Resmi] — C
39. Americans Aren't Sold on Businesses Using AI in Advertising — Gallup — 19.08.2026 — https://news.gallup.com/poll/713222/americans-aren-sold-businesses-using-advertising.aspx — [Veri] — C
40. The AI Ad Gap Widens — IAB — 15.01.2026 — https://www.iab.com/insights/the-ai-gap-widens/ — [Veri] — C
41. Rethinking AI-Generated Advertising — Kantar — 2026 — https://www.kantar.com/north-america/inspiration/advertising-media/rethinking-ai-generated-advertising — [Veri] — C
42. What matters to today's consumer 2026 — Capgemini Research Institute — 01.2026 — https://www.capgemini.com/wp-content/uploads/2026/01/Final-Web-Version-Report-Consumer-Trends-2026.pdf — [Veri] — C
43. The AI stink is real — Raptive — 2025 — https://raptive.com/blog/the-ai-stink-is-real-and-its-costing-brands/ — [Veri, satıcı] — Cl
44. Service ads in the era of generative AI — Journal of Retailing and Consumer Services — 05.2025 — https://www.sciencedirect.com/science/article/pii/S0969698925000104 — [Veri] — C
45. Consumer Responses to AI Disclosure Labels — Shi & Jiang, SAGE Open — 01.02.2026 — https://journals.sagepub.com/doi/10.1177/21582440261417793 — [Veri] — C
46. More ways to spot, shape and understand AIGC — TikTok Newsroom — 24.11.2025 — https://newsroom.tiktok.com/more-ways-to-spot-shape-and-understand-ai-generated-content?lang=en-GB — [Resmi] — C
47. TikTok shares more ways to spot and understand AIGC — TikTok Newsroom — 10.03.2026 — https://newsroom.tiktok.com/tiktok-ssa-shares-more-ways-to-spot-shape-and-understand-ai-generated-content?lang=en-ZA — [Resmi] — Cl
48. Kişisel Verileri Koruma Kanunu ve Kurum kaynakları — KVKK — erişim 30.10.2026 — https://www.kvkk.gov.tr/ — [Kamu mevzuatı] — C/Cl/G

49. “YAPAY ZEKALAR YARIŞIYOR: İnanılmaz Oyunculuk Yapan Model!” — bir müşteri projesi — YouTube — 31.10.2026 — https://www.youtube.com/watch?v=QaEi-uuhI3o — [Uygulayıcı, sponsorlu] — bir müşteri projesi

## Bağlantılar

Merkez: [Kurgu & Reklam Kaynak Havuzu](<Kurgu & Reklam Kaynak Havuzu.md>) · zanaat: Kurgu Ustalığı Rehberi · Kurgu Dersleri · [Kurgu Zanaatı ve Retention Kurgusu](<Kurgu Zanaatı ve Retention Kurgusu.md>) · strateji: [Reklam Stratejisi ve Reklam Kreatifi](<Reklam Stratejisi ve Reklam Kreatifi.md>) · platformlar: [Instagram Reels Stratejisi (2026)](<Instagram Reels Stratejisi (2026).md>) · [TikTok Stratejisi (2026)](<TikTok Stratejisi (2026).md>) · [YouTube Shorts Stratejisi (2026)](<YouTube Shorts Stratejisi (2026).md>) · [YouTube Uzun Video Stratejisi (2026)](<YouTube Uzun Video Stratejisi (2026).md>) · üretim: [Tanıtım Filmi ve Yerel İşletme Videosu](<Tanıtım Filmi ve Yerel İşletme Videosu.md>) · [Görsel Paket — Küçük Resim, Altyazı, Renk ve Stil](<Görsel Paket — Küçük Resim, Altyazı, Renk ve Stil.md>) · [Ses, Müzik, Haklar ve Çekim İzinleri (Türkiye)](<Ses, Müzik, Haklar ve Çekim İzinleri (Türkiye).md>) · pazar: [Türkiye Pazarı ve Yerel Vakalar (2026)](<Türkiye Pazarı ve Yerel Vakalar (2026).md>) · iş düzeni: Yapay Zekâ İş Düzeni · lob: ilgili konu.

## 🔍 Denetim notu (2026-10-30)

- Uygulanan 10 madde: **10, 12, 25, 26, 27, 28, 29, 30, 38, 39**.
- 10: Kling müşteri reklamı için §3.1/§4.5/§4.6 temelli yazılı ticari ve etiketsiz kullanım yetkisi kapısı eklendi.
- 12: 4K sekans/master, ölçümlü renk + hafif görünüm + önce/sonra, `.fcproj`, kullanıcı onayı ve yalnız yükleme türevi olarak 1080 akışı kesinleştirildi.
- 25–29: Veo/Flow belirsizliği, Meta'nın kademeli etiketi, Sora'nın teyitsiz kapanış tarihleri ve yerel arşivi, tarihli araç/veri kartı ile KVKK m.9 kapısı ve YouTube'un bağımsız özgünlük/telif/reklam kontrolleri işlendi.
- 30: Blackmagic AI adresinin ana ürüne yönlendiği kaydedildi; özellik iddiaları [18][19] ile sınırlandı. Resmî Gazete zaman aşımı ve OpenAI 403 erişimi kırık bağlantı diye sunulmadı.
- 38–39: “Resmî Gazete, 1 Temmuz 2026, sayı 33297” biçimi kullanıldı; denetçi adları gövdedeki çelişki anlatımından çıkarıldı, kaynak türleri ayrıldı ve ilk jargon kullanımları Türkçeleştirildi.
- Bilerek uygulanmayan kabul/belirsiz madde yoktur. Sayfa dışındaki hükümler, kullanıcı kapsamı gereği uygulanmadı.
