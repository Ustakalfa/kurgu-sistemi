# Video temizlik

Lisans: Apache

## Kurulum

Bu klasörde `./temizle.sh` çalışır. Hazır SAM 2.1 modeli ve üst dizindeki Python ortamını kullanır. LaMa ONNX modeli `modeller/lama_fp32.onnx` (yaklaşık 208 MB), yerel `onnxruntime` paketleri `.venv` içindedir. İnternet API'si gerekmez. `ffmpeg` gerekir.

Yeniden kurulum gerekirse:

```sh
UV_CACHE_DIR=/private/tmp/uv-temizlik uv venv --python $HOME/.local/share/kurgu-araclar/venv/bin/python .venv
UV_CACHE_DIR=/private/tmp/uv-temizlik uv pip install --python .venv/bin/python onnxruntime
HF_HUB_DISABLE_XET=1 curl -L --fail https://huggingface.co/Carve/LaMa-ONNX/resolve/main/lama_fp32.onnx -o modeller/lama_fp32.onnx
```

## Kullanım

```sh
./temizle.sh video.mp4 sonuc.mp4 --nokta '0,500,350' --kutu 450,300,560,420 --yontem lama
```

`--nokta` sıfır tabanlı `kare,x,y` biçimindedir; kutu ilk işaretlenen karedeki nesneye oturmalıdır. `--yontem opencv` hızlı klasik doldurmadır. `--no-referans` hareketli kamera veya arka plan için kullanılır. `--analiz 640` SAM çözünürlüğünü, `--lama-boyut 512` LaMa kırpımının en uzun kenarını ayarlar (CPU duman testinde 256). `--genislet 12` maskeyi özgün piksellerde büyütür. `--aski-uzat 45` varsayılan olarak maskenin üst orta bölümünü 45 piksel yukarı uzatır; askı yoksa `--aski-uzat 0` kullanılır. `--zamansal 0.25` karışım oranıdır.

Kutu verilirse SAM, kutu merkezli ve kutunun en uzun kenarının 5 katı genişliğindeki bölgeyi izler; `--analiz` bu kırpımın uzun kenar sınırıdır. Nesne kırpım dışına çıkarsa daha geniş bir kutu veya kutusuz daha yüksek `--analiz` kullanın. `--maske-kaydet` her kare için çıktı dosyasının yanındaki `maske/00000.png` biçiminde özgün çözünürlüklü maskeler yazar. Her karede maskelenen piksel sayısı loglanır; SAM boş maske üretirse işlem hata ile durur.
`--cihaz cpu` SAM'i CPU'da zorlar; varsayılan `auto` varsa MPS kullanır.

Sabit kamerada maskelenmemiş piksellerin kareler arası medyanı önceliklidir; açık kalan yerler LaMa ile doldurulur. Çıktıda yalnız maske bölgesi değiştirilir. Hareketli kamerada medyan hayalet iz oluşturabilir; `--no-referans` kullanın. SAM izleme sapabilir; özellikle örtüşme, benzer nesneler ve ekrandan çıkış sorunludur. LaMa kare bazlıdır; zamansal karışım titremeyi azaltır ama video düzeyinde tutarlılığı garanti etmez.

M4/16 GB için uzun klipleri parçalara bölün. 720p/18 kare CPU duman testi yaklaşık 50 saniye sürdü; medyan kapalı LaMa testi yaklaşık 75 saniye sürdü. Model yaklaşık 208 MB, yerel ONNX bağımlılıkları yaklaşık 70 MB; geçici JPEG kareler, ham video ve bellekteki kareler ek yer kullanır. Tam kareler belleğe alındığından uzun 4K videolar 16 GB sınırını aşabilir. 4K için kısa parçalar kullanın; LaMa nesne çevresini kırpar ve varsayılan 512 piksel sınırını aşan kırpımı küçültüp sonucu maske bölgesine büyütür. Bu durumda ince doku kaybolabilir.

## Claude kabuğunda gerçek test

```sh
cd ~/.local/share/kurgu-araclar/temizlik
./temizle.sh /tam/yol/video.mp4 /tam/yol/temiz.mp4 --nokta '0,500,350' --kutu 450,300,560,420 --yontem lama
```

## Kaynak

Varsayılan FP32 model: https://huggingface.co/Carve/LaMa-ONNX . `image` girişi RGB float32 `[1,3,512,512]`, 0–1; `mask` girişi `[1,1,512,512]`, 1=doldur. Çıktı RGB 0–255'tir; tekrar 255 ile çarpılmaz. Önceki int8 modelin birleşik dört kanallı giriş ve 0–1 çıkış sözleşmesi farklıdır. Kırpım 512×512'ye yansıtmalı kenar dolgusu ile tamamlanır.

## Duman testi

`test/once.mp4`, `test/sonra.mp4`, `test/temas.jpg` üretildi. 3 saniye, 720p, 6 fps; `ffmpeg testsrc2` üzerinde hareketli kırmızı kutu. CPU üzerinde medyan referansla kutu silindi. Test komutu: `./temizle.sh test/once.mp4 test/sonra.mp4 --nokta 0,270,330 --kutu 200,270,340,410 --yontem lama --lama-boyut 256`. Medyan kapalı LaMa yolu da çalıştırıldı; test deseninde belirgin dolgu izi bıraktığı için son örnekte referans açık bırakıldı.

## Gerçek 4K kısa test (2026-11-23)

`test/gercek/tek_kare_test.py` ilk kareden 4K ara görüntüleri `ara-*.png` olarak üretir. Tam video komutu:

```sh
./temizle.sh test/gercek/kisa.mp4 test/gercek/kisa-temiz.mp4 --nokta 0,2488,1912 --kutu 2440,1860,2540,1965 --yontem lama --no-referans --cihaz cpu
```

`test/gercek/kontrol.jpg` sonuç kontrol karesidir.
İlk, orta ve son kare görsel olarak kontrol edildi: düğme ve üst askı görünmüyor; dolgu çevredeki koyu kot dokusuna yakın. Tek kare testinde maskenin tüm metal kenarı kapsaması gerekir; dar maske metal halkanın yeniden üretilmesine yol açtı.
