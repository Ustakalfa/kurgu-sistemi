# Kurulum

> **Müşteri / yeni Mac kontrol listesi:** Homebrew → `kur-yeni-mac.sh` → ArtCraft Launcher ile Craft uygulamaları → `codex login` → Antigravity `agy` girişi → Ollama modelleri → `kurgu durum`.

## Hızlı kurulum ve A’dan Z’ye sıra (2026-12-09)

Klon hedefi: `KURGU_SISTEMI_KOK` varsa o; mevcut klon içinden çalıştırılırsa o klon; aksi halde `$HOME/kurgu-sistemi`. Tam güncelleme: `kurgu-guncelle --tam`.

```sh
git clone --recursive https://github.com/Ustakalfa/kurgu-sistemi.git "$HOME/kurgu-sistemi" && cd "$HOME/kurgu-sistemi" && ./kur-yeni-mac.sh --otomatik
```

Boş Mac’te önce Homebrew [resmî yönergesi](https://brew.sh/) ile kurulur; ardından bu komut kullanılır. `kur-yeni-mac.sh --otomatik` soru sormaz; en az 30 GB boş alan varsa modelleri kurar.

0. **Gereksinimler:** macOS, Apple Silicon, yönetici erişimi, boş disk ve internet; Homebrew'ü [resmî siteden](https://brew.sh/) kurun.
1. **Homebrew:** `brew bundle --file Brewfile`; zorunlu, kurgu, 3D ve font bölümlerini yükler.
2. **uv:** `./kurulum.sh --uv-araclar` auto-editor, DeepFilterNet, edge-tts, mflux ve scenedetect kurar.
3. **npm:** `./kurulum.sh --bagimliliklar` Codex, Claude Code ve repomix kurar. Remotion için `cd remotion && npm ci`; HyperFrames için `vendor/hyperframes` içindeki paket yönergesini izleyin.
4. **Uygulamalar:** FilmCraft, EffectCraft, SoundCraft, VectorCraft, PdfCraft, PhotoCraft ve ArtCraft Launcher uygulamalarını üreticinin resmî dağıtımından; Blender'ı Brewfile üzerinden; Antigravity'yi Google'ın resmî sayfasından; DaVinci Resolve'u Blackmagic Design, HandBrake'i handbrake.fr, OBS'yi obsproject.com, Obsidian'ı obsidian.md adresinden kurun. Windows LM Studio için lmstudio.ai kullanın. Uygulama paketlerinin lisanslı dağıtım adresleri depoda tutulmaz.
5. **Depo bağları:** `./kurulum.sh --skills --bin --araclar` becerileri, yürütücüleri ve kurgu araçlarını bağlar. FilmCraft, EffectCraft, SoundCraft, VectorCraft ve PdfCraft CLI dosyalarını ArtCraft Launcher `~/.local/bin/` altına kurar; PhotoCraft CLI uygulama paketindedir. `kurulum.sh` bulunan paket CLI dosyasını gerektiğinde bağlar.
6. **MCP:** `./kurulum.sh --mcp` altı Craft ailesinin canlı ve başsız sunucularını kullanıcı kapsamına kaydeder; mevcut kullanıcı kapsamı kayıtlarını kaldırıp yeniden ekler. [Craft MCP matrisi](craft-ailesi.md#craft-mcp-kurulum-matrisi-2026-12-09) adları ve portları gösterir. meta-ads isteğe bağlıdır; kendi hesabınızla bağlayın.
7. **Claude:** `config/claude-settings.ornek.json` statusLine ve SessionStart örneğidir. `hooks/` altındaki genel kancaları inceleyin. frontend-design, hookify, claude-md-management, claude-code-setup ve discernment-nudge eklentilerini resmî eklenti arayüzünden kurun. Kişisel marketplace ve Composio isteğe bağlıdır.
8. **Ajanlar:** Codex için `config/codex-config.ornek.toml`, Gemini için Antigravity girişi, Ollama için `brew services start ollama`, Windows için LM Studio yerel sunucusunu kullanın. [Ajanlar ve modeller](ajanlar-ve-modeller.md) görev paylaşımını açıklar.
9. **Modeller:** `./kurulum.sh --modeller` tek tek indirir. Tahmini alan: ACE-Step ~12 GB, Magenta ~1 GB, venv ~1.2 GB, RIFE ~0.9 GB, Real-ESRGAN ~120 MB, SAM2 ~180 MB. Kaynakların sürüm ve checksum değerini indirme öncesi resmî kaynakta doğrulayın.
10. **Doğrulama:** `kurgu durum` ve `./dogrula.sh`.
11. **Sorun giderme:** [Sorun giderme](sorun-giderme.md) ve aşağıdaki sık hata tablosuna bakın.

`./kur-yeni-mac.sh --otomatik` kurulum, model, doğrulama ve durum adımlarını raporlar. Mevcut sahibin makinesinde `--claude-md` genel Claude kuralını değiştireceği için önce kuru çıktısını inceleyin.

## Ayrıntılı kurulum ve geri alma notları

Bu rehber yeni bir macOS kurulumunu çalışır bir kurgu istasyonuna dönüştürür. Komutlar depodaki `kurulum.sh` ve `Brewfile` ile doğrulanmıştır; dış kaynağı depoda bulunmayan adımlar “doğrulanmadı” diye belirtilir.

## Ön koşullar

- Güncel macOS, yönetici erişimi ve yeterli boş disk.
- Apple Silicon için Homebrew'ün olağan yolu `/opt/homebrew`dür.
- Ağ bağlantısı; Node paketleri, modeller ve alt modüller indirilir.
- FilmCraft canlı köprüsü için 9876 numaralı yerel port boş olmalıdır.
- Ham medya ve model dosyaları için depo dışında alan ayırın.

## Sıfır Mac'ten kurulum

### 1. Komut satırı ve Homebrew

Önce Xcode Command Line Tools ve Homebrew'ü resmi Homebrew yönergesiyle kurun. Bu depoda Homebrew kurulum URL'si tutulmadığı için buraya uydurma bir komut konmamıştır. Ardından:


```sh
brew --version
```


### 2. Depoyu alt modüllerle alın


```sh
git clone --recursive https://github.com/Ustakalfa/kurgu-sistemi.git ~/kurgu-sistemi
cd ~/kurgu-sistemi
```


`https://github.com/Ustakalfa/kurgu-sistemi.git` genel depo adresidir. Sonradan eksik alt modül için:


```sh
git submodule update --init --recursive
```


### 3. Paketler


```sh
brew bundle --file Brewfile
```


Betik ayrıca `uv tool install edge-tts`, `uv tool install auto-editor`, `npm install -g @openai/codex`, iki Ollama modeli ve Whisper modelini kurar:


```sh
./kurulum.sh --bagimliliklar
```


Whisper modeli `~/.local/share/whisper-cpp/models/ggml-small.bin` yoluna indirilir. İndirme tamamlanmadan kesildiyse sıfır baytlı dosyayı kaldırıp adımı yeniden çalıştırın.

### 4. Claude Code

Claude Code, `./kurulum.sh --bagimliliklar` ile npm üzerinden kurulur. Kurulumdan sonra `claude --version` ve sağlayıcının standart giriş akışını kullanın. Giriş komutunun adı depoda doğrulanmadı.

### 5. Codex CLI


```sh
npm install -g @openai/codex
codex --version
codex login
```


`codex login` depodaki betikte çağrılmıyor; güncel CLI'da giriş davranışını `codex --help` ile doğrulayın.

Örnek ayarlar için `config/codex-config.ornek.toml` dosyasını inceleyin; kişisel `marketplaces` yollarını örneğe kopyalamayın, Codex uygulaması bunları oluşturur.
`gpt-6.2-sol` ChatGPT hesabıyla CLI'da çalışmaz; `codex-run` zincirleri modeli `-m` ile seçer.

### 6. Antigravity agy

Antigravity uygulamasını Google'ın resmî sayfasından kurun. Uygulama içinden Antigravity CLI'yı etkinleştirin; uygulamanın kurduğu CLI dizinindeki `agy` Mach-O ikilisini `$HOME/.local/bin/agy` yoluna yerleştirin veya sembolik bağlayın. `gemini-run` `$HOME/.local/bin` dizinini PATH başına ekler ve `agy` komutunu buradan bulur; uygulama paketinin sürüme göre değişebilen iç yolunu betiklere yazmayın.

İlk Google hesabı girişini `agy` komutunu etkileşimli çalıştırarak tamamlayın. Ardından kısa kota ve model sınaması yapın; bu test uzun işe başlamadan önce de kullanılır:


```sh
mkdir -p "$HOME/.local/bin"
~/.local/bin/agy
gemini-run test
```

`gemini-run test` kısa bir istem gönderir, yanıt veren modeli yazar ve başarıda 0, başarısızlıkta 1 döner. Kurulum betiği bu çağrıyı otomatik yapmaz.


### 7. Ollama


```sh
brew services start ollama
ollama pull qwen3.5:9b
ollama pull gemma4:e4b
ollama list
```


`yerel-run`, temizle için ilk modeli; diğer türler için ikinci modeli kullanır.

### 8. FilmCraft 0.17.1

ArtCraft Launcher üzerinden FilmCraft.app 0.17.1 sürümünü `/Applications/FilmCraft.app` konumuna kurun. İndirme URL'si depoda doğrulanmadı. `filmcraft-cli` dosyası `~/.local/bin/filmcraft-cli` olmalı ve çalıştırılabilir olmalıdır.

Canlı mod: `./kurulum.sh --bin --mcp` eksik kontrol anahtarını `umask 077` ve `openssl rand -hex 32` ile `~/.config/filmcraft/control-token` yolunda üretir (izin 600), iki başlatıcıyı `~/.local/bin/` altına bağlar. Anahtarı depoya veya kasaya kopyalamayın.


```sh
filmcraft-ac [proje.fcproj]
```


MCP kayıtları:


```sh
claude mcp add filmcraft -- "$HOME/.local/bin/filmcraft-kopru" mcp --bridge 127.0.0.1:9876
claude mcp add filmcraft-headless -- "$HOME/.local/bin/filmcraft-cli" mcp
```


### 8b. Diğer Craft uygulamaları

EffectCraft, SoundCraft, PhotoCraft, VectorCraft ve PdfCraft ayrı uygulamalardır; ArtCraft Launcher üzerinden kurulur (indirme adresleri depoda doğrulanmadı). CLI'ler `~/.local/bin/<uygulama>-cli` konumunda olmalıdır; doğrulanan sürümler [Sürümler](surumler.md) sayfasındadır. `./kurulum.sh --bin --mcp` eksik PhotoCraft kontrol anahtarını da `~/.config/photocraft/control-token` yolunda üretir. Canlı köprü:

```sh
craft-ac effect
```

`dogrula.sh` Craft CLI'leri çalışmazsa yalnız uyarı verir; FilmCraft sürümü beklenenden farklıysa da uyarı verir, hata saymaz.

### 8c. İsteğe bağlı gizlilik desenleri

Senkron ve doğrulama, depodaki genel desenlere (kullanıcı yolu, anahtar kalıpları) ek olarak `$HOME/.config/kurgu-sistemi/gizli-desenler.txt` dosyasındaki kişiye özel desenleri (müşteri, kişi, proje adları) de tarar. Dosya yoksa uyarı verilir. Biçim için `config/gizli-desenler.ornek.txt` dosyasına bakın; gerçek adları depoya yazmayın.

### 9. LUT ve yazı tipi

Sony S-Log3 teknik LUT dosyasını lisansına uygun şekilde kullanıcı LUT klasörüne koyun; kesin macOS hedef yolu bu depoda doğrulanmadı. FilmCraft içinden görünür olduğunu kontrol edin. Montserrat, Remotion'da `@remotion/google-fonts` ile yüklenir; sistem fontu zorunlu değildir.

### 10. Remotion


```sh
cd ~/kurgu-sistemi/remotion
npm ci
npm run tip
npm run studio
```


Doğrulanmış Node sürümleri için `remotion/NODE_SURUMU.md` dosyasına bakın.

## kurulum.sh seçenekleri

| Seçenek | Etki |
|---|---|
| `--kuru` | Komutları gösterir, çalıştırmaz; tek başına tüm bölümleri seçer |
| `--bagimliliklar` | Brewfile, uv araçları, Codex, Claude Code, repomix ve Whisper modeli; Ollama modelleri için ayrıca `--modeller` |
| `--uv-araclar` | uv araçlarını kurar |
| `--modeller` | Ollama ve diğer ağır modelleri kurar |
| `--temizle` | Sahip makinesi dışında yerel temiz kurulum uygular; model ayarını yedekleyerek günceller |
| `--araclar` | Kurgu araçlarını ve sarmalayıcılarını kurar |
| `--skills` | HARITA'daki uygun becerileri `~/.claude/skills/` altına sembolik bağlar; kişisel kasa skill’lerini yalnız `BEYIN_KASASI` varsa bağlar |
| `--kisisel-skills` | `bitirme-kocu` ve `fikir-bankasi` skill’lerini kasa koşulu olmadan bağlar |
| `--bin` | `bin/*` araçlarını `~/.local/bin/` altına sembolik bağlar |
| `--mcp` | kurulu Craft CLI’leri için canlı ve başsız MCP kayıtlarını kullanıcı kapsamına ekler |
| `--remotion` | `remotion/` içinde `npm ci` çalıştırır |
| `--claude-md` | `claude/CLAUDE.kurgu.md` işaretli bloğunu `~/.claude/CLAUDE.md` içine ekler veya günceller; diğer içeriği korur ve değişiklikte yedek alır |
| `--claude-md-kaldir` | yalnız işaretli kurgu bloğunu kaldırır; `--claude-md` ile birlikte kullanılamaz |
| `--guncelle-kancasi` | Claude Code SessionStart kancasını `~/.claude/settings.json` içine ekler; değişiklikten önce tarihli yedek alır |
| `--guncelle-kancasi-kaldir` | Yalnız güncelleme komutunu içeren kancayı kaldırır |
| `--hooks` | hookify kuruluysa `hooks/hookify.video-hatti.local.md` dosyasını proje `.claude/` dizinine bağlar; kurulu değilse bilgi verir |
| `--evet` | Genel değişiklikler için onay sorusunu atlar |
| `--hepsi` | temizle, bağımlılıklar, skills, bin, mcp, remotion, araçlar, Claude bloğu, hooks ve güncelleme kancasını seçer; kaldırmayı seçmez |

Seçeneksiz çağrı kullanım metniyle çıkar. `--kuru` ile Claude bloğunun önerilen farkı gösterilir. `--claude-md-kaldir` yalnız işaretli bloğu çıkarır; var olan diğer Claude kuralları korunur.

Var olan hedef farklıysa betik onu `~/.cache/kurgu-sistemi/yedek/<tarih>/` altına özgün adıyla taşır ve yeni sembolik bağ kurar.

## Doğrulama


```sh
./dogrula.sh
```


Betik shell ve Python sözdizimini, JSON dosyalarını, Remotion tip kontrolünü, araç self-testlerini, yasaklı metinleri ve sembolik bağları denetler. Sıfır çıkış kodu başarıdır.

## Güncelleme

```sh
kurgu-guncelle --tam
```

Komut henüz bağlı değilse mevcut klonda `./kur-yeni-mac.sh --otomatik` çalıştırın. Yerel değişiklik varsa hızlı çekme atlanır, kurulum devam eder. İşlem sonunda tek KURULUM RAPORU ve eksik insan adımları gösterilir.

## Kaldırma ve geri alma

Kurulum bağlantı kurduğu için hedef sembolik bağları elle kaldırmak geri alınabilir bir işlemdir; önce `ls -l` ile gerçekten bu depoya işaret ettiğini doğrulayın. Gerçek dosya ve klasör yedekleri `~/.cache/kurgu-sistemi/yedek/<tarih>/` altında tutulur; özgün adına taşımadan önce hedefin boş olduğundan emin olun. Eski sembolik bağlar bu dizinlerdeki `baglar.txt` dosyasına `<ad> -> <eski hedef>` olarak kaydedilir; ilgili hedef dizinde şu tek satırlık zsh döngüsüyle geri bağlanabilir: `while IFS= read -r satir; do ad=${satir%% -> *}; hedef=${satir#* -> }; ln -s -- "$hedef" "$ad"; done < baglar.txt`. Depo silinse bile Homebrew paketleri, Ollama modelleri ve npm/uv araçları otomatik kaldırılmaz.

## Sık hatalar

| Belirti | Neden | Çözüm |
|---|---|---|
| alt modül uyarısı | recursive clone yapılmadı | `git submodule update --init --recursive` |
| `agy` yok | dış araç kurulmadı | resmi kurulumla `~/.local/bin/agy` oluştur |
| Ollama yanıt vermiyor | servis kapalı | `brew services start ollama` |
| Whisper modeli yok | indirme yarım | model yolunu ve dosya boyutunu kontrol et |
| MCP bağlanmıyor | uygulama/port kapalı | `filmcraft-ac` ile başlat |
| `npm ci` kilit hatası | Node/lock uyumsuz | doğrulanmış Node sürümünü kullan |
| font ağdan yüklenmiyor | ağ veya önbellek | ilk kurulumu ağ varken çalıştır |
| komut eski sürüm | bağlantı başka hedefe gidiyor | `which` ve `ls -l` ile bağı denetle |


Model ayarları `~/.config/kurgu-sistemi/modeller.env` dosyasındadır; örnek `config/modeller.ornek.env`.
Depo sahibi kendi makinesinde `~/.config/kurgu-sistemi/sahip` dosyasını oluşturur; müşteri bu dosyayı oluşturmaz. Bu dosya varsa temizlik atlanır ve mevcut `modeller.env` korunur.

## Birden fazla Mac

Her Mac'te depoyu alt modülleriyle klonlayıp kurun:

```sh
git clone --recursive <depo-adresi> ~/kurgu-sistemi
cd ~/kurgu-sistemi
./kurulum.sh --hepsi
```

`--hepsi`, `~/.local/bin/kurgu-guncelle` bağını ve Claude Code SessionStart kancasını da kurar. Oturum açılırken araç en fazla 15 saniye içinde güncellemeyi dener; başarılı denemeler arasında 60 dakika bekler. İnternet veya uzak depo erişilemezse sessizce çıkar. Commit edilmemiş değişiklik varsa ya da yerel dal uzaktan ilerideyse çekmez; sessiz olmayan çağrıda uyarır. Elle hemen denemek için `kurgu-guncelle --zorla` çalıştırın. Yeni `bin/` veya `skills/HARITA.md` girdisi geldiyse önerilen bağlantıları `./kurulum.sh --skills --bin` ile gözden geçirin.

Değişiklikleri depoda yapıp commit ve push edin; diğer Mac'ler güncellemeyi oradan alır. Özel Kurgu Dersleri yalnız sahibinin ana Mac'inde kalır. Diğer Mac'ler depodaki genel dersleri kullanır; farklı ders dosyası için `KURGU_DERSLERI` ayarlanabilir.

