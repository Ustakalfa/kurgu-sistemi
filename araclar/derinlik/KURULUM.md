# Depth Anything V2 Small parallax kurulumu

Bu klasörde yalnızca [`depth-anything/Depth-Anything-V2-Small-hf`](https://huggingface.co/depth-anything/Depth-Anything-V2-Small-hf) kullanılır (Apache-2.0). Base, Large ve Giant ağırlıkları indirilmedi. Model kodda sabittir; başka bir model seçme parametresi yoktur.

## Kurulum

```sh
cd ~/.local/share/kurgu-araclar/derinlik
UV_CACHE_DIR=.uv-cache uv venv --python /opt/homebrew/bin/python3.12 venv
UV_CACHE_DIR=.uv-cache uv pip install --python venv/bin/python torch transformers pillow opencv-python numpy huggingface_hub
```

Python 3.12, PyTorch, Transformers, OpenCV ve sistemdeki `ffmpeg` kullanılır. Model ilk çalıştırmada `.hf-cache` altına iner. `HF_HUB_DISABLE_XET=1` betik içinde de ayarlanır. MPS varsa otomatik seçilir, yoksa CPU kullanılır.

## Kullanım

```sh
HF_HOME=.hf-cache HF_HUB_DISABLE_XET=1 venv/bin/python parallax.py girdi.png \
  --cikti test/push.mov --derinlik test/derinlik.png \
  --hareket push --sure 5 --fps 30 --guc 0.35
```

`--hareket`: `push`, `pan`, `orbit`. `--guc`: 0–1. `--genlik`: 0.1–4 arası hareket genliği (varsayılan 1.0). `--codec prores` ProRes 422 HQ üretir; varsayılan `h264` yüksek kalite H.264 `.mov` üretir. `--isleme-genisligi` varsayılan 720'dir: katmanlar bu çözünürlükte hesaplanır ve ffmpeg Lanczos ile 2160×3840'e ölçekler. Bu nedenle gerçek ayrıntı 4K değildir. Girdi ortadan 9:16 kadraja kırpılır. Derinlik göreli bir tahmindir; kenar doldurma yeni sahne bilgisi yaratmaz.

## 22 Kasım 2026 duman testi

İstenen `~/Movies/Isler` klasörü bulunamadı; `~/Movies` altında da PNG yoktu. Örnek bir PNG ile beş saniyelik `push` testi yapılabilir:

- Video (`test/push.mov`): H.264, 2160×3840, 30 fps, 150 kare, 5.000 sn; 7,222,766 bayt.
- Derinlik haritası (`test/derinlik.png`): yaklaşık 214 KiB.
- Derinlik çıkarımı ve ilk model indirme: 155.5 sn. Toplam çalışma: 163.8 sn. Bu süreler ilk indirmeyi içerir; sıcak önbellek süresi ölçülmedi.
- Disk: `venv` 835 MiB, `.uv-cache` 848 MiB, `.hf-cache` 102 MiB, `test` 7.2 MiB (`du -sh`). `uv` paket kurulumu 5 dk 01 sn sürdü.
- Bu terminal oturumunda `torch.backends.mps.is_available()` yanlış döndü; test CPU üzerinde çalıştı. M4/MPS performansı doğrulanmadı.

`test-run.log` çalışma kaydını içerir. `ffprobe` video özelliklerini doğruladı. ProRes seçeneği ve diğer hareketler bu duman testinde çalıştırılmadı.

## 22 Kasım 2026 sınıf karesi testi

`k6-sinif.png` girdisiyle `push`, `pan` ve `orbit` modları CPU üzerinde `--guc 0.5` ile çalıştırıldı. `cv2.remap` öncesinde iki koordinat haritası da her mod için `float32` türüne çevrildi; üç çalıştırma da hatasız tamamlandı.

| Mod | Video | 0, 2.5, 4.9 sn temas görseli |
| --- | --- | --- |
| push | sinif-push.mov (`test/sinif-push.mov`) | sinif-push-temas.jpg (`test/sinif-push-temas.jpg`) |
| pan | sinif-pan.mov (`test/sinif-pan.mov`) | sinif-pan-temas.jpg (`test/sinif-pan-temas.jpg`) |
| orbit | sinif-orbit.mov (`test/sinif-orbit.mov`) | sinif-orbit-temas.jpg (`test/sinif-orbit-temas.jpg`) |

Derinlik haritası (`test/sinif-derinlik.png`). `ffprobe` her videoda 2160×3840, 30 fps, 150 kare ve 5.000 sn doğruladı. Temas görselleri üç adet 360 px genişliğinde kareyi yan yana gösterir. Görsel incelemede üç modda da belirgin kenar yırtılması veya bozulma görülmedi; hediye ve masa kenarlarında hafif yumuşama mevcut.

## Ek çıktılar (2026-11-22)

İsteğe bağlı olarak `--derinlik-video yol.mov`, ana görüntüyle aynı kırpma, remap ve Lanczos ölçeklemeyi kullanan; yakın alanları beyaz gösteren 2160×3840 ProRes 422 HQ (`prores_ks`, profil 3, `yuv422p10le`) derinlik videosu yazar. `--on-plan yol.mov` ise bükülmüş derinlik değeri `--esik` (varsayılan `0.6`) veya üzerindeki piksellerden alfa üretir ve RGB görüntüyle birlikte ProRes 4444 (`prores_ks`, profil 4, `yuva444p12le`) olarak yazar. Alfa maskesi işlem çözünürlüğünde 2 px içeri daraltılır, 3 px Gauss ile yumuşatılır ve ana video gibi Lanczos ile büyütülür.

```sh
HF_HOME=.hf-cache HF_HUB_DISABLE_XET=1 venv/bin/python parallax.py girdi.png \
  --derinlik-video test/derinlik-bukulmus.mov \
  --on-plan test/on-plan.mov --esik 0.6
```

Dikis duzeltmesi 2026-11-22.
