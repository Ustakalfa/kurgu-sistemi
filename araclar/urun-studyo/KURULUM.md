# Yerel katalog ve emlak fotoğraf stüdyosu

`./studyo.sh GİRDİ ÇIKTI --tur urun|yiyecek|bina|ic-mekan` komutunu kullanın. Girdi ve çıktı dosya yollarıdır. `venv` içinde Pillow, OpenCV, NumPy ve rembg BiRefNet gerekir. Z-Image üretimi Metal gerektirir; bu ortamda denenmedi.

## Ürün ve yiyecek

```sh
./studyo.sh urun.png ilan.png --tur urun --sahne-gorsel sahne.png --yansima .3 --renk-eslestirme .35
./studyo.sh kahve.png kahve-ilan.png --tur yiyecek --sahne-tarif 'sıcak mutfak masası'
```

Sahne görseli veya tarifi zorunludur. Tarif alt üçte yüzey, üstte boşluk, doğal pencere ışığı, sığ alan derinliği ve yazısız kompozisyon ister. Yiyecek tarifine ahşap, mermer veya keten yüzey eklenir. BiRefNet kesimi, alt maske kenarından zemine yerleştirilir. İki gölge, ışık sarması, sınırlı LAB renk eşleştirme ve kenar parlaması uygulanır. `--yansima` 0–1 aralığındadır; varsayılan ürün .3, yiyecek 0. Yansıma kısa ve soluktur. Küçük kaynak büyütülmez ve uyarı verilir; bu durumda hedeflenen %55–65 konu doluluğu sağlanamayabilir. `--yalniz-ayir` yalnız saydam kesimi kaydeder.

## Bina

```sh
./studyo.sh bina-dis.png bina-ilan.png --tur bina --gok-gorsel gok.png
./studyo.sh bina-dis.png aksam.png --tur bina --gok-tarif 'turuncu bulutlu akşam göğü' --sanal-aksam
```

Gökyüzü ADE20K için eğitilmiş `nvidia/segformer-b4-finetuned-ade-512-512` modelinin `sky` sınıfıyla bulunur. İlk kullanımda ağırlıklar `HF_HUB_DISABLE_XET=1` ile indirilip `models/segformer-b4-finetuned-ade-512-512` içine kaydedilir; sonraki çalıştırmalar yerel dosyaları kullanır. `venv` içinde `torch`, `transformers` ve `pymatting` gerekir. MPS varsa kullanılır, yoksa CPU kullanılır. Model kenarında trimap ve closed-form alfa matting, yaprak aralarındaki gök alanlarını da kapsar; `estimate_foreground_ml` karışık sınır renklerini arındırır. Kaynağın en-boy oranı varsayılan olarak korunur; `--oran` verilirse istenen oran kullanılır. Akşam tonlaması bütün görünen cephelere uygulanır; algılanan pencere bölgelerinin yaklaşık yarısına cam dokusunu koruyan sıcak gradyan, hafif bloom ve cephe yansıması eklenir. Karmaşık cephe ve koyu camlarda otomatik pencere algısı eksik kalabilir.

## İç mekân

```sh
./studyo.sh daire-salon.png salon-ilan.png --tur ic-mekan
./studyo.sh daire-salon.png salon-aksam.png --tur ic-mekan --sanal-aksam
```

Uzun dikey çizgilerden yatay kayma tahminiyle perspektif düzeltme, pozlama, beyaz dengesi, vurgu sıkıştırma, gölge açma ve hafif netlik uygulanır. Akşam seçeneği parlak pencere bölgelerine akşam tonu verir.

`--oran 9:16|16:9|1:1|4:5` çıkış oranını seçer; verilmezse kaynak yönü kullanılır. Dikey 2160×3840, yatay 3840×2160, kare 2160×2160; 4:5 seçeneği 2160×2700'dür. Son rötuş hafif vinyet, ince gren ve konuya sınırlı keskinlik içerir.
