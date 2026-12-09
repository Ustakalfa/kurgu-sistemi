# Surge XT marka jingle hattı

## Kurulum

macOS, Surge XT VST3 ve Python 3.12 gerekir. Bu klasörde:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install pedalboard mido pyloudnorm numpy scipy soundfile
```

Surge XT önce `/Library/Audio/Plug-Ins/VST3`, ardından `~/Library/Audio/Plug-Ins/VST3` altında aranır. Vital kullanılmaz.

## Kullanım

```sh
./jingle.sh cikti.wav --tempo 110 --ton C --sure 5 --karakter sicak
```

Karakterler: `sicak`, `enerjik`, `kurumsal`. Ton kromatik nota adıdır (`C`, `C#`, `Db` vb.). Çıktının yanında `cikti.mid` ile `_melodi.wav`, `_akor.wav`, `_bas.wav` stemleri oluşur. Tüm WAV dosyaları stereo 48 kHz 24 bit PCM'dir.

MIDI motifini mido üretir; üç ayrı Surge XT VST3 oturumu seslendirir. Fabrika `.fxp` presetleri pedalboard VST3 `load_preset` tarafından desteklenmediğinde parametre tabanlı ses kullanılır ve bu durum terminale yazılır. Son miks pyloudnorm ile yaklaşık -14 LUFS'a getirilir; limiter ve 4 kat örneklemeli tepe kontrolü -1 dBTP tavanını korur. Çok yoğun materyalde tepe tavanı nedeniyle LUFS hedefinden sapma olabilir. Sessiz veya geçersiz render hata koduyla durur.
