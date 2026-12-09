# Yerel TTS kurulumu

Tarih: 22 Kasım 2026. Makine: Apple M4, 16 GB RAM, arm64. Sistem Python'u değiştirilmedi. Her iki motor için `uv` ile Python 3.12.15 ortamı oluşturuldu.

## Kurulan yollar

- `voxcpm-venv`: `mlx-audio==0.6.7`, `mlx-community/VoxCPM2-8bit` hedef modeli. Ayrıca [VoxCPM2 MLX portu](https://github.com/hbasrisahin/VoxCPM2) `sources/VoxCPM2-MLX` içine klonlandı ve aynı venv'e kuruldu. Temel proje: [OpenBMB/VoxCPM](https://github.com/OpenBMB/VoxCPM).
- `chatterbox-venv`: `mlx-audio==0.6.7` ve `chatterbox-tts` kuruldu; `mlx-community/chatterbox-multilingual-v3` hedef modeli. MLX portunda varsayılan ses koşulları (`conds.safetensors`) yok; referans verilmediğinde [resmi Chatterbox Multilingual](https://github.com/resemble-ai/chatterbox) MPS/CPU yoluna geçecek şekilde betik yazıldı. Resmi `example_for_mac.py` içindeki `torch.load(map_location=...)` düzeltmesi kullanıldı.
- HF indirmelerinde `HF_HUB_DISABLE_XET=1`; önbellek `.cache/huggingface`. `uv` önbelleği `.cache/uv`.

## Kullanım

```bash
./ses-uret.sh voxcpm metin.txt cikti.wav --tarif 'Sıcak, sakin kadın anlatıcı' --dil tr
./ses-uret.sh chatterbox metin.txt cikti.wav --dil tr
./ses-uret.sh chatterbox metin.txt cikti.wav --ref referans.wav --dil ar
```

`--tarif` VoxCPM2 ses tasarımında uygulanır. Chatterbox bu seçeneği desteklemez. VoxCPM2 dili metinden otomatik belirler; `--dil` Chatterbox için kullanılır.

## Duman testi ve sınırlama

Test metni: “Bazen en ağır yük, kimseye anlatamadığımız şeydir.”

| Deneme | Sonuç | İşlem süresi |
|---|---|---:|
| VoxCPM2, sıcak ve sakin otuzlu yaşlarda kadın | Başarısız, WAV yok: `No Metal device available` | 1,65 sn (ilk port denemesi) |
| VoxCPM2, sıcak ve vakur kırklı yaşlarda erkek | Başarısız, WAV yok: `No Metal device available` | 0,20 sn (8 bit mlx-audio) |
| Chatterbox varsayılan ses | Ağırlık indirme aşamasında; WAV henüz yok | Ölçüm devam ediyor |

Bu Codex terminal oturumu MLX/Metal aygıtına erişemiyor. Bu yüzden VoxCPM2 model yükleme aşamasına geçemiyor. Yerel bir Terminal oturumunda Metal erişimi varsa aynı betiklerle yeniden denenebilir. Hata kayıtları `logs/` içindedir. WAV dosyası oluşturulmadıysa bu kurulum tamamlanmış bir duman testi sayılmaz.

## Disk boyutu ve indirmeler

Son ölçüm: `voxcpm-venv` 462 MB, `chatterbox-venv` 1,2 GB, `sources` 304 KB, `.cache/uv` 1,4 GB ve `.cache/huggingface` 830 MB. Son iki önbellek indirme sürdüğü için büyüyor. Özellikle HF ağırlıkları henüz tam değil; yerel model kurulumu tamamlanmış sayılmaz. `test/` içinde yalnızca metin dosyası bulunuyor.
