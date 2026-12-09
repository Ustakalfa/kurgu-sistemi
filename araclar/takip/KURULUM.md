# Kurulum ve kullanım

## Gyroflow ve sabitleme

- Resmi kaynak: https://github.com/gyroflow/gyroflow/releases ; macOS uygulaması GPL-3.0, ücretsiz.
- `brew install --cask gyroflow` denendi. Bu makinede Homebrew'ün `/opt/homebrew/Cellar`, kilit ve önbellek dizinlerine yazma izni olmadığından **kurulmadı**. Elle kurulum: resmi sürümler sayfasından en son macOS DMG dosyasını indirip uygulamayı Applications klasörüne taşıyın. Homebrew izinleri kullanıcı tarafından düzeltilirse aynı cask komutu yeniden çalıştırılabilir.
- `ffmpeg -filters | grep vidstab` sonucu: `vidstab` yok. `deshake` mevcut. `./sabitle.sh girdi.mov cikti.mov [--guc]` bu filtreyi seçer; özgün kare boyutunu korur ve kenarları gizlemek için normalde %3, `--guc` ile %8 yakınlaştırır. Ses akışı kopyalanır. Kısa 640×360 kesitte çıktı çözünürlüğü 640×360 olarak doğrulandı.

## BootsTAPIR

Kaynak kod: https://github.com/google-deepmind/tapnet . Resmi README'nin "License and Disclaimer" bölümü, depo yazılımının ve README'den bağlantı verilen BootsTAPIR dahil tüm ön eğitimli checkpointlerin **Apache License 2.0** altında olduğunu açıkça belirtir. Kullanılan PyTorch ağırlığı: https://storage.googleapis.com/dm-tapnet/bootstap/bootstapir_checkpoint_v2.pt . TAP-Vid veri etiketlerinin CC-BY-4.0 lisansı bu checkpoint için geçerli değildir. Ticari olmayan bir checkpoint indirilmedi.

Yerel ortam Apple Silicon için ayrı `venv` altında UV ile kuruldu. Tekrarlamak için:

```sh
UV_CACHE_DIR=./.uv-cache UV_PYTHON_INSTALL_DIR=./.uv-python uv venv venv --python 3.11
UV_CACHE_DIR=./.uv-cache uv pip install --python venv/bin/python torch numpy opencv-python einshape dm-tree
curl -L --fail -o tapnet/bootstapir_checkpoint_v2.pt https://storage.googleapis.com/dm-tapnet/bootstap/bootstapir_checkpoint_v2.pt
```

Kullanım:

```sh
venv/bin/python takip.py video.mp4 --nokta 0,1920,1080 --cozunurluk 256 --cikti sonuc
venv/bin/python takip.py video.mp4 noktalar.json --cozunurluk 512 --cikti sonuc
```

JSON örneği: `[{"kare": 0, "x": 1920, "y": 1080}]`. Çıktılar `takip.json`, `takip.csv` ve `onizleme.mp4`. Koordinatlar özgün videonun piksellerindedir. Model video karelerini seçilen kare boyutuna yeniden boyutlandırır ve varsa PyTorch MPS kullanır. Uzun 4K videolarda önce kısa bir kesit almak önerilir: model tüm kareleri birlikte belleğe yükler, önizleme de özgün çözünürlükte yazılır. 512 px çözünürlük daha fazla bellek ve zaman kullanır.

## Disk, süre ve sorunlar

- Ölçülen disk kullanımı: checkpoint dahil `tapnet` 231 MiB; `venv` 724 MiB; UV önbelleği 728 MiB; indirilen Python 71 MiB. Önbellek kurulumdan sonra silinebilir.
- Test girdisi `test/girdi.mp4`: `takip-4k.mp4` dosyasının ilk 3 saniyesinden 640×360 kesit. `test/` içinde takip sonuçları ve işlem süresi kaydedildi: 75 kare, 256×256 analiz, 10.97 saniye toplam (`test/takip.log`). `test/takip.json`, `test/takip.csv` ve 640×360 `test/onizleme.mp4` üretildi.
- Gyroflow Homebrew izinleri nedeniyle kurulmadı. `vidstab` filtresi olmadığından sabitleme `deshake` yoluyla çalışır.
- Bu oturumda `torch.backends.mps.is_built()` doğru, `is_available()` yanlış döndü. Duman testi CPU üzerinde çalıştı; MPS hızlanması doğrulanamadı.
- MPS işlem uyumsuzluğu yaşanırsa `PYTORCH_ENABLE_MPS_FALLBACK=1` ile yeniden deneyin; CPU işlemleri çok yavaş olabilir.

Özellik tabanlı sabitleme: `venv/bin/python stabil.py girdi.mov cikti.mov [--yaricap 30] [--kirpma 1.08] [--analiz 960]`.
FFmpeg ile 16 bit RGB okunur; çıktı ProRes 422 HQ, 10 bit ve kaynak FPS değerindedir.
İşlem sonunda 540 px gri kare farkı ve yörünge standart sapması yazdırılır.
