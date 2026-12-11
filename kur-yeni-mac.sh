#!/usr/bin/env zsh
set -u
repo_url='https://github.com/Ustakalfa/kurgu-sistemi.git'
kuru=0; otomatik=0
for arg in "$@"; do
 case "$arg" in --otomatik) otomatik=1;; --kuru) kuru=1;; *) print -u2 "Bilinmeyen seçenek: $arg"; exit 1;; esac
done
[[ -n ${KURGU_SISTEMI_KOK:-} ]] && hedef=${KURGU_SISTEMI_KOK:A} || {
 betik=${0:A:h}
 [[ -f "$betik/kurulum.sh" && -f "$betik/KURULUM-CLAUDE.md" ]] && hedef=$betik || hedef="$HOME/kurgu-sistemi"
}
log="$HOME/.cache/kurgu-sistemi/kurulum-$(date +%Y%m%d-%H%M).log"
(( kuru )) || mkdir -p -- "${log:h}"
typeset -a basarili hatalar insanlar
basarili=(); hatalar=(); insanlar=()
yaz() { print -r -- "$*"; (( kuru )) || print -r -- "$*" >> "$log"; }
adim() {
 local ad=$1; shift
 yaz "ADIM: $ad — ${(q)@}"
 if (( kuru )); then basarili+=("$ad (kuru)"); return 0; fi
 local cikti durum
 cikti=$("$@" 2>&1); durum=$?
 print -r -- "$cikti" >> "$log"
 if (( durum )); then hatalar+=("$ad (log: $log; son satır: ${(f)cikti}[-1])"); return 1; fi
 basarili+=("$ad"); return 0
}
rapor() {
 yaz 'KURULUM RAPORU'
 for x in "${basarili[@]}"; do yaz "✓ $x"; done
 for x in "${hatalar[@]}"; do yaz "✗ $x"; done
 yaz 'TEMİZLİK'
 if [[ -f $log ]]; then
  while IFS= read -r satir; do yaz "$satir"; done < <(grep -E '^(TEMİZLİK ÖZETİ:|ELLE BAKILMALI:|UYARI: sahip makinesi:)' "$log" | tail -10)
 fi
 yaz 'İNSAN ADIMLARI'
 for x in "${insanlar[@]}"; do yaz "- $x"; done
 yaz "Log: $log"
}
if (( kuru )); then yaz "KURU DENEME: hedef=$hedef; indirme ve yazma yok"; fi
if ! command -v brew >/dev/null 2>&1; then
 insanlar+=("Homebrew kurulumu şifre ister; şu komutu Terminal'de çalıştırın: /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\"")
 if (( ! kuru )); then yaz "İNSAN ADIMI: ${insanlar[-1]}"; rapor; exit 10; fi
fi
if [[ ! -d "$hedef" ]]; then
 adim 'Depoyu klonla' git clone --recursive "$repo_url" "$hedef" || true
elif [[ -d "$hedef/.git" ]]; then
 if (( kuru )); then yaz 'ADIM: yerel değişiklik kontrolü ve hızlı güncelleme';
 elif [[ -n $(command git -C "$hedef" status --porcelain 2>/dev/null) ]]; then
  yaz 'UYARI: Yerel değişiklikler var; pull atlandı.'
 else
  adim 'Depoyu güncelle' git -C "$hedef" pull --ff-only || { hatalar[-1]=(); adim 'Depoyu güncelle (tekrar)' git -C "$hedef" pull --ff-only || true; }
 fi
 adim 'Alt modülleri güncelle' git -C "$hedef" submodule update --init --recursive || { hatalar[-1]=(); adim 'Alt modülleri güncelle (tekrar)' git -C "$hedef" submodule update --init --recursive || true; }
fi
if [[ ! -f "$hedef/kurulum.sh" ]] && (( ! kuru )); then hatalar+=("Kurulum betiği bulunamadı: $hedef"); rapor; exit 1; fi
adim 'Homebrew paketleri' brew bundle --file "$hedef/Brewfile" || true
adim 'Sistem kurulumu' "$hedef/kurulum.sh" --hepsi --evet || true
for node_bin in /opt/homebrew/opt/node@22/bin /usr/local/opt/node@22/bin; do
 [[ -d "$node_bin" ]] && { export PATH="$node_bin:$PATH"; break; }
done
bos=$(df -Pk "$HOME" 2>/dev/null | awk 'NR==2 {print $4+0}')
if (( kuru )); then yaz 'ADIM: disk alanı >= 30 GB ise modeller';
elif (( bos >= 30 * 1024 * 1024 )); then adim 'Modeller' "$hedef/kurulum.sh" --modeller --evet || true
else yaz "ATLANDI: Modeller için 30 GB boş alan yok (${bos} KB)."; fi
adim 'Doğrulama' env KURGU_DOGRULA_GITSIZ=1 "$hedef/dogrula.sh" || true
durum_komutu="$HOME/.local/bin/kurgu"
[[ -x "$durum_komutu" ]] || durum_komutu="$hedef/araclar/kurgu/kurgu"
adim 'Sistem durumu' "$durum_komutu" durum || true
if (( ! kuru )); then
 if ! command -v codex >/dev/null || ! codex login status >/dev/null 2>&1; then insanlar+=('codex login'); fi
 [[ ! -x "$HOME/.local/bin/agy" ]] && insanlar+=('Antigravity içinde agy girişi')
 for app in FilmCraft EffectCraft SoundCraft VectorCraft PdfCraft PhotoCraft; do [[ -d "/Applications/$app.app" ]] || insanlar+=("ArtCraft Launcher ile $app kurun"); done
 [[ -f $log ]] && grep -Fq 'MCP kaydı atlandı: claude komutu bulunamadı' "$log" && insanlar+=('MCP kaydı atlandı: claude komutu bulunamadı; Claude Code CLI kurup ./kurulum.sh --mcp --evet çalıştırın')
 insanlar+=('Claude Code’u yeniden başlatın (skill ve MCP kayıtları yeni oturumda yüklenir)')
fi
rapor
(( ${#hatalar} )) && exit 1
(( ${#insanlar} )) && exit 10
exit 0
