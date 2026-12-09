# teslim-ses

`teslim-ses girdi.mp4|mov [-o cikti] [--hedef -14] [--tepe -1] [--olc]`

`--olc` yalnız ölçüm tablosunu basar. Varsayılan hedef -14 LUFS, true peak üst sınırı -1 dBTP'dir. Düzeltme gerekirse çıktı, girdiyle aynı klasörde `<ad>-teslim.<uzantı>` olarak oluşturulur. Girdi ve mevcut çıktı dosyaları korunur. MP4 ses AAC 320k, MOV ses 24 bit PCM olarak yazılır; video kopyalanır.

Çıkış kodu 0 başarı, 1 ölçüm, kodlama veya teslim sınırı hatasıdır. `ffmpeg` ve `ffprobe` PATH üzerinde bulunmalıdır.

Sarmalayıcı bu ortamda `~/.local/bin` yazma izni olmadığı için `teslim-ses-sarmalayici` dosyası olarak hazırlandı. Kurulum: `install -m 755 teslim-ses-sarmalayici ~/.local/bin/teslim-ses`.
