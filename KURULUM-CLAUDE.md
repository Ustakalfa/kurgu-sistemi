# Claude Code için otomatik kurulum

| Kullanıcı der ki | Claude yapar |
|---|---|
| “bu repoyu kur”, “sistemi kur”, “kurgu sistemini kur” | Klon yoksa `git clone --recursive https://github.com/Ustakalfa/kurgu-sistemi.git "$HOME/kurgu-sistemi"`; sonra depoda `./kur-yeni-mac.sh --otomatik` |
| “güncelle”, “sistemi güncelle ve uygun hale getir” | `kurgu-guncelle --tam`; komut yoksa depoda `./kur-yeni-mac.sh --otomatik` |

`KURGU_SISTEMI_KOK` tanımlıysa o dizini kullan. Yoksa mevcut klonun içinde çalışıyorsan o klonu, diğer durumda `$HOME/kurgu-sistemi` dizinini kullan.

Kullanıcının kurulum/güncelleme isteği `~/.claude`, `~/.local/bin` ve `~/.config` değişikliklerine onaydır. Ek onay sorma. Uzun işi tek arka plan komutu olarak başlat; bitince KURULUM RAPORU ve logu oku.

Çıkış 10 ise İNSAN ADIMLARI listesini aynen ilet. Şifre, token ve hesap bilgisi isteme veya girme. Kullanıcı “tamam” dediğinde aynı komutu yeniden çalıştır.

Çıkış 1 ise logu oku; eksik brew paketi, yarım alt modül veya izin gibi düzeltilebilir sorunu giderip komutu yeniden çalıştır. En fazla iki yeniden deneme yap; sonra raporla.

Bitince Claude Code'u yeniden başlatmayı söyle: skill ve MCP kayıtları yeni oturumda yüklenir. Depo dışında “şu klasördeki videoyu kurgula” kabul testini öner.

`vendor/` içeriğini değiştirme. `modeller.env` dosyasını depodaki güncel örnekle değiştir; eski halini yedeğe al. `curl|bash` kullanma. API anahtarı isteyen araç kurma.

## Kurulumdan sonra

- Markayı `remotion/src/marka.ts` ve logo varlıklarında uyarlayın.
- 16 GB makinede ağır GPU işlerini tek tek çalıştırın.
- Nihai export yalnız kullanıcı “al” dediğinde yapılır.
