#!/usr/bin/env zsh
set -u
setopt pipe_fail null_glob
repo=${0:A:h}
kuru=0; evet=0; bag=0; skills=0; bin=0; mcp=0; remotion=0; araclar=0; claude_md=0; claude_md_kaldir=0; hooks=0; guncelle_kancasi=0; guncelle_kancasi_kaldir=0; uv_araclar=0; modeller=0; kisisel_skills=0; temizle=0
kullanim() { print 'Kullanım: ./kurulum.sh [--kuru] [--evet] [--bagimliliklar] [--uv-araclar] [--modeller] [--skills] [--kisisel-skills] [--bin] [--mcp] [--remotion] [--araclar] [--claude-md] [--claude-md-kaldir] [--hooks] [--guncelle-kancasi] [--guncelle-kancasi-kaldir] [--temizle] [--hepsi]'; }
for arg in "$@"; do
 case $arg in
 --kuru) kuru=1;; --temizle) temizle=1;; --evet) evet=1;; --bagimliliklar) bag=1;; --uv-araclar) uv_araclar=1;; --modeller) modeller=1;; --skills) skills=1;; --kisisel-skills) kisisel_skills=1; skills=1;; --bin) bin=1;; --mcp) mcp=1;; --remotion) remotion=1;; --araclar) araclar=1;; --claude-md) claude_md=1;; --claude-md-kaldir) claude_md_kaldir=1;; --hooks) hooks=1;; --guncelle-kancasi) guncelle_kancasi=1;; --guncelle-kancasi-kaldir) guncelle_kancasi_kaldir=1;; --hepsi) temizle=1; bag=1; skills=1; bin=1; mcp=1; remotion=1; araclar=1; claude_md=1; hooks=1; guncelle_kancasi=1;; *) kullanim; exit 2;; esac
done
if (( claude_md && claude_md_kaldir )); then print -u2 "--claude-md ile --claude-md-kaldir birlikte kullanılamaz."; exit 2; fi
if (( guncelle_kancasi && guncelle_kancasi_kaldir )); then print -u2 "Güncelleme kancası ekleme ve kaldırma birlikte kullanılamaz."; exit 2; fi
if (( ! (bag+skills+bin+mcp+remotion+araclar+claude_md+claude_md_kaldir+hooks+guncelle_kancasi+guncelle_kancasi_kaldir+uv_araclar+modeller+temizle) )); then
 if (( kuru )); then temizle=1; bag=1; skills=1; bin=1; mcp=1; remotion=1; araclar=1; claude_md=1; hooks=1; guncelle_kancasi=1; else kullanim; exit 2; fi
fi
if [[ $(uname -s) != Darwin ]]; then
 print -u2 'Bu kurulum yalnız macOS içindir. Linux desteklenmiyor; docs/kurulum.md içindeki elle adımlara bakın.'; exit 1
fi
if (( ! kuru && ! $+commands[brew] )); then
 print -u2 'Homebrew yok. Resmî Homebrew kurulum yönergesindeki komutu inceleyip kendiniz çalıştırın: https://brew.sh/'; exit 1
fi
if [[ ! -f "$repo/vendor/avenoxskills/skills/avenox-video/SKILL.md" ]]; then
 if (( kuru )); then print 'Gerekli: git submodule update --init --recursive';
 else command git -C "$repo" submodule update --init --recursive || exit 1; fi
fi
if (( ! kuru && ! evet && (skills || bin || mcp || araclar || claude_md || claude_md_kaldir || hooks || guncelle_kancasi || guncelle_kancasi_kaldir) )); then
 print -n 'Genel kullanıcı ayarları (~/.claude/skills, ~/.local/bin, Claude MCP, ~/.claude/CLAUDE.md hookify kuralı ve ~/.claude/settings.json kancası) değişecek. Onaylıyor musunuz? [e/H] '
 read -r yanit
 [[ $yanit == e || $yanit == E ]] || { print 'Kurulum iptal edildi.'; exit 1; }
fi
model_ayar="$HOME/.config/kurgu-sistemi/modeller.env"
sahip_dosyasi="$HOME/.config/kurgu-sistemi/sahip"
if [[ -f $sahip_dosyasi ]] && (( temizle )); then
 print 'UYARI: sahip makinesi: temizlik atlandı'
fi
if (( temizle )); then
 python3 "$repo/araclar/temiz-kurulum.py" clean $([[ $kuru == 1 ]] && print -- --dry) || exit 1
fi
if [[ ! -f $sahip_dosyasi ]] && { (( temizle )) || [[ ! -f $model_ayar ]]; } && { [[ ! -f $model_ayar ]] || ! cmp -s -- "$repo/config/modeller.ornek.env" "$model_ayar"; }; then
 print "Model ayarı: $repo/config/modeller.ornek.env → $model_ayar"
 if (( ! kuru )); then
  mkdir -p -- "${model_ayar:h}"
  if [[ -f $model_ayar ]]; then
   model_yedek="$HOME/.cache/kurgu-sistemi/yedek/$(date +%Y%m%d-%H%M%S)/.config/kurgu-sistemi/modeller.env"
   mkdir -p -- "${model_yedek:h}"; cp -p -- "$model_ayar" "$model_yedek" || exit 1
   print "Yedek: $model_yedek"
  fi
  cp -- "$repo/config/modeller.ornek.env" "$model_ayar" || exit 1
 fi
fi
# Yalnız bu depoya işaret eden kırık bağları kaldır.
if (( skills || bin )); then
 for dizin in "$HOME/.claude/skills" "$HOME/.local/bin"; do
  [[ -d $dizin ]] || continue
  for bag_link in "$dizin"/*(N@); do
   [[ -e $bag_link ]] && continue
   hedef_bag=$(readlink "$bag_link")
   [[ $hedef_bag == "$repo"/* ]] || continue
   print "Kırık depo bağı kaldır: $bag_link"
   (( kuru )) || rm -- "$bag_link"
  done
 done
fi
yedek_kok="$HOME/.cache/kurgu-sistemi/yedek"
yedek_tarihi=$(date '+%Y%m%d-%H%M%S')
run() { print -r -- "Komut: ${(q)@}"; (( kuru )) || "$@"; }
bagla() {
 local kaynak hedef ad yedek eski_hedef yedek_dizin
 kaynak=$1; hedef=$2; ad=${hedef:t}
 [[ -e $kaynak ]] || { print -u2 "Kaynak yok: $kaynak"; return 1; }
 if [[ -L $hedef && ${hedef:A} == ${kaynak:A} ]]; then print "Zaten bağlı: $hedef"; return 0; fi
 if [[ -L $hedef ]]; then
  eski_hedef=$(readlink "$hedef")
  yedek_dizin="$yedek_kok/$yedek_tarihi/${${hedef:h}#$HOME/}"
  print "Bağ yedeği: $hedef kaldırılacak; $ad -> $eski_hedef → $yedek_dizin/baglar.txt"
  if (( ! kuru )); then
   mkdir -p -- "$yedek_dizin"
   print -r -- "$ad -> $eski_hedef" >> "$yedek_dizin/baglar.txt"
   rm -- "$hedef"
  fi
 elif [[ -e $hedef ]]; then
  yedek_dizin="$yedek_kok/$yedek_tarihi/${${hedef:h}#$HOME/}"
  yedek="$yedek_dizin/$ad"
  while [[ -e $yedek || -L $yedek ]]; do yedek+="-1"; done
  print "Yedek: $hedef → $yedek"
  if (( ! kuru )); then mkdir -p -- "$yedek_dizin"; mv -- "$hedef" "$yedek"; fi
 fi
 print "Bağla: $hedef → $kaynak"
 if (( ! kuru )); then mkdir -p -- "${hedef:h}"; ln -s -- "$kaynak" "$hedef"; fi
}
# İşaretli genel kuralları korunan metnin içinde güncelle/sil.
claude_md_duzenle() {
 local hedef="$HOME/.claude/CLAUDE.md" yeni eski
 yeni=$(mktemp) || return 1
 if [[ -f $hedef ]]; then cp -- "$hedef" "$yeni" || return 1; else : > "$yeni"; fi
 python3 - "$yeni" "$repo/claude/CLAUDE.kurgu.md" "$claude_md_kaldir" "$repo" <<'PYCLAUDE'
from pathlib import Path
import sys
path, source, remove = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
repo = sys.argv[4]
text = path.read_text()
start, end = '<!-- kurgu-sistemi:basla -->', '<!-- kurgu-sistemi:bitis -->'
if text.count(start) != text.count(end) or text.count(start) > 1:
    raise SystemExit('Claude kural işaretleri bozuk; dosya değiştirilmedi.')
if start in text:
    a, b = text.index(start), text.index(end) + len(end)
    if b <= a: raise SystemExit('Claude kural işaretleri ters; dosya değiştirilmedi.')
    text = (text[:a].rstrip() + '\n' + text[b:].lstrip()).strip()
if not remove:
    text = (text.rstrip() + '\n\n' + source.read_text().replace('{{REPO}}', repo).strip()).strip()
path.write_text(text + '\n' if text else '')
PYCLAUDE
 local durum=$?
 if (( durum )); then rm -f -- "$yeni"; return $durum; fi
 if (( kuru )); then
  print "Claude genel kural farkı: $hedef"
  if [[ -f $hedef ]]; then diff -u --label "$hedef (mevcut)" --label "$hedef (önerilen)" "$hedef" "$yeni" || true; else diff -u --label "$hedef (mevcut)" --label "$hedef (önerilen)" /dev/null "$yeni" || true; fi
 else
  if [[ -f $hedef ]] && cmp -s -- "$hedef" "$yeni"; then print "Claude kuralları zaten güncel: $hedef"
  else
   mkdir -p -- "${hedef:h}"
   if [[ -f $hedef ]]; then
    local yedek="$yedek_kok/$yedek_tarihi/${hedef#$HOME/}"
    while [[ -e $yedek ]]; do yedek+="-1"; done
    mkdir -p -- "${yedek:h}"; cp -- "$hedef" "$yedek" || return 1
    print "Yedek: $yedek"
   fi
   cp -- "$yeni" "$hedef" || return 1
   print "Claude kuralları güncellendi: $hedef"
  fi
 fi
 rm -f -- "$yeni"
}
if (( claude_md || claude_md_kaldir )); then claude_md_duzenle || exit 1; fi
guncelle_kancasi_duzenle() {
 local hedef="$HOME/.claude/settings.json" yeni yedek
 if (( guncelle_kancasi_kaldir )) && [[ ! -f $hedef ]]; then print "Claude kancası zaten yok: $hedef"; return 0; fi
 yeni=$(mktemp) || return 1
 if ! python3 "$repo/araclar/kanca.py" "$hedef" "$HOME/.local/bin/kurgu-guncelle --sessiz" $([[ $guncelle_kancasi_kaldir == 1 ]] && print -- --kaldir) > "$yeni"; then
  rm -f -- "$yeni"; return 1
 fi
 if (( kuru )); then
  print "Claude SessionStart kanca farkı: $hedef"
  if [[ -f $hedef ]]; then diff -u --label "$hedef (mevcut)" --label "$hedef (önerilen)" "$hedef" "$yeni" || true
  else diff -u --label "$hedef (mevcut)" --label "$hedef (önerilen)" /dev/null "$yeni" || true; fi
 elif [[ -f $hedef ]] && cmp -s -- "$hedef" "$yeni"; then
  print "Claude kancası zaten güncel: $hedef"
 else
  mkdir -p -- "${hedef:h}" || return 1
  if [[ -f $hedef ]]; then
   yedek="$yedek_kok/$yedek_tarihi/${hedef#$HOME/}"
   while [[ -e $yedek ]]; do yedek+="-1"; done
   mkdir -p -- "${yedek:h}"; cp -- "$hedef" "$yedek" || return 1
   print "Yedek: $yedek"
  fi
  cp -- "$yeni" "$hedef" || return 1
  print "Claude kancası güncellendi: $hedef"
 fi
 rm -f -- "$yeni"
}
if (( guncelle_kancasi || guncelle_kancasi_kaldir )); then guncelle_kancasi_duzenle || exit 1; fi
if (( hooks )); then
 if [[ -d "$HOME/.claude/plugins/cache/claude-code-plugins/hookify" ]]; then
  bagla "$repo/hooks/hookify.video-hatti.local.md" "$repo/.claude/hookify.video-hatti.local.md" "$repo/.claude/hooks-yedek"
 else
  print 'hookify eklentisi yok; /plugin ile kurulabilir'
 fi
fi
if (( bag )); then
 run brew bundle --file "$repo/Brewfile"
 for node_bin in /opt/homebrew/opt/node@22/bin /usr/local/opt/node@22/bin; do
  [[ -d $node_bin ]] && { export PATH="$node_bin:$PATH"; break; }
 done
 run npm install -g @openai/codex @anthropic-ai/claude-code repomix
 uv_araclar=1
 model="$HOME/.local/share/whisper-cpp/models/ggml-small.bin"
 if [[ ! -s $model ]]; then
  print "Model indir: $model"
  if (( ! kuru )); then mkdir -p -- "${model:h}"; curl -fL --retry 3 'https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.bin' -o "$model"; fi
 fi
fi
if (( uv_araclar )); then
 for paket in auto-editor==29.3.1 deepfilternet==0.5.6 edge-tts==7.3.1 mflux==0.24.0 "scenedetect[opencv]==0.7.2"; do run uv tool install --python 3.12 "$paket"; done
fi
if (( modeller )); then
 run "$repo/araclar/kur-modeller.sh"
fi
if (( skills )); then
 while IFS='|' read -r _ ad kaynak _; do
  ad=${${ad## }%% }; kaynak=${${kaynak## }%% }
  [[ $kaynak == skills/* || $kaynak == vendor/* ]] || continue
  if [[ $ad == bitirme-kocu || $ad == fikir-bankasi ]] && (( ! kisisel_skills )) && [[ -z ${BEYIN_KASASI:-} || ! -d $BEYIN_KASASI ]]; then
   print "$ad: atlandı (kişisel kasa skill'i)"
   continue
  fi
  bagla "$repo/$kaynak" "$HOME/.claude/skills/$ad" "$HOME/.claude/skills-yedek"
 done < "$repo/skills/HARITA.md"
fi
if (( bin || mcp )); then
 anahtar="$HOME/.config/filmcraft/control-token"
 if [[ ! -f $anahtar ]]; then
  print "FilmCraft kontrol anahtarı oluştur: $anahtar"
  if (( ! kuru )); then
   (umask 077; mkdir -p -- "${anahtar:h}"; openssl rand -hex 32 > "$anahtar") || exit 1
   chmod 600 "$anahtar" || exit 1
  fi
 fi
fi
if (( bin || mcp )); then
 photo_anahtar="$HOME/.config/photocraft/control-token"
 if [[ ! -f $photo_anahtar ]]; then
  print "PhotoCraft kontrol anahtarı oluştur: $photo_anahtar"
  if (( ! kuru )); then
   (umask 077; mkdir -p -- "${photo_anahtar:h}"; openssl rand -hex 32 > "$photo_anahtar") || exit 1
   chmod 600 "$photo_anahtar" || exit 1
  fi
 fi
fi
if (( bin )); then for kaynak in "$repo"/bin/*; do bagla "$kaynak" "$HOME/.local/bin/${kaynak:t}" "$HOME/.local/bin-yedek"; done; fi
if (( bin || mcp )); then
 for ad in filmcraft effectcraft soundcraft vectorcraft pdfcraft photocraft; do
  case "$ad" in
   filmcraft) uygulama=FilmCraft;; effectcraft) uygulama=EffectCraft;; soundcraft) uygulama=SoundCraft;;
   vectorcraft) uygulama=VectorCraft;; pdfcraft) uygulama=PdfCraft;; photocraft) uygulama=PhotoCraft;;
  esac
  hedef_cli="$HOME/.local/bin/$ad-cli"
  kaynak="/Applications/$uygulama.app/Contents/MacOS/$ad-cli"
  if [[ -x $hedef_cli ]]; then
   :
  elif [[ -x $kaynak ]]; then
   bagla "$kaynak" "$hedef_cli" "$HOME/.local/bin-yedek"
  else
   print -u2 "$ad-cli yok: ArtCraft Launcher'dan $uygulama'i kurun"
  fi
 done
fi
if (( mcp )); then
 claude_komut=$(command -v claude 2>/dev/null)
 if [[ -z $claude_komut ]]; then
  for aday in "$HOME/.local/bin/claude" "$HOME/.claude/local/claude" "$HOME/.npm-global/bin/claude" /opt/homebrew/bin/claude /usr/local/bin/claude; do
   [[ -x $aday ]] && { claude_komut=$aday; break; }
  done
 fi
 if [[ -z $claude_komut ]]; then print -u2 "MCP kaydı atlandı: claude komutu bulunamadı"; fi
 if (( ! bin )); then
  bagla "$repo/bin/filmcraft-ac" "$HOME/.local/bin/filmcraft-ac" "$HOME/.local/bin-yedek"
  bagla "$repo/bin/filmcraft-kopru" "$HOME/.local/bin/filmcraft-kopru" "$HOME/.local/bin-yedek"
 fi
 mcp_ekle() {
  local ad="$1"; shift
  if (( ! kuru )) && "$claude_komut" mcp get "$ad" >/dev/null 2>&1; then
   run "$claude_komut" mcp remove --scope user "$ad" || return 1
  fi
  run "$claude_komut" mcp add --scope user "$ad" -- "$@"
 }
 [[ -n $claude_komut && -x "$HOME/.local/bin/filmcraft-cli" ]] && { mcp_ekle filmcraft "$HOME/.local/bin/filmcraft-kopru" mcp --bridge 127.0.0.1:9876; }
 [[ -n $claude_komut && -x "$HOME/.local/bin/filmcraft-cli" ]] && { mcp_ekle filmcraft-headless "$HOME/.local/bin/filmcraft-cli" mcp; }
 [[ -n $claude_komut && -x "$HOME/.local/bin/effectcraft-cli" ]] && { mcp_ekle effectcraft "$HOME/.local/bin/effectcraft-cli" mcp --bridge 9877; }
 [[ -n $claude_komut && -x "$HOME/.local/bin/effectcraft-cli" ]] && { mcp_ekle effectcraft-headless "$HOME/.local/bin/effectcraft-cli" mcp --autosave; }
 [[ -n $claude_komut && -x "$HOME/.local/bin/soundcraft-cli" ]] && { mcp_ekle soundcraft "$HOME/.local/bin/soundcraft-cli" mcp --connect 7801; }
 [[ -n $claude_komut && -x "$HOME/.local/bin/soundcraft-cli" ]] && { mcp_ekle soundcraft-headless "$HOME/.local/bin/soundcraft-cli" mcp; }
 [[ -n $claude_komut && -x "$HOME/.local/bin/vectorcraft-cli" ]] && { mcp_ekle vectorcraft "$HOME/.local/bin/vectorcraft-cli" mcp; }
 [[ -n $claude_komut && -x "$HOME/.local/bin/vectorcraft-cli" ]] && { mcp_ekle vectorcraft-headless "$HOME/.local/bin/vectorcraft-cli" mcp --headless; }
 [[ -n $claude_komut && -x "$HOME/.local/bin/pdfcraft-cli" ]] && { mcp_ekle pdfcraft "$HOME/.local/bin/pdfcraft-cli" mcp; }
 [[ -n $claude_komut && -x "$HOME/.local/bin/photocraft-cli" ]] && { mcp_ekle photocraft "$HOME/.local/bin/photocraft-cli" mcp --bridge 127.0.0.1:7878 --control-token-file "$HOME/.config/photocraft/control-token"; }
 [[ -n $claude_komut && -x "$HOME/.local/bin/photocraft-cli" ]] && { mcp_ekle photocraft-headless "$HOME/.local/bin/photocraft-cli" mcp; }
else
 print 'MCP isteğe bağlı: --mcp veya --hepsi ile claude mcp add çalışır.'
fi
if (( araclar )); then
 hedef_kok="$HOME/.local/share/kurgu-araclar"
 for kaynak in "$repo"/araclar/**/*(.N); do
  goreli=${kaynak#$repo/araclar/}
  [[ $goreli == kanca.py || $goreli == */__pycache__/* || $goreli == __pycache__/* || $goreli == *.pyc || ${goreli:t} == .DS_Store ]] && continue
  hedef="$hedef_kok/$goreli"
  if [[ -f $hedef ]] && cmp -s -- "$kaynak" "$hedef"; then continue; fi
  if [[ -e $hedef || -L $hedef ]]; then
   yedek="$yedek_kok/$yedek_tarihi/${hedef#$HOME/}"
   while [[ -e $yedek || -L $yedek ]]; do yedek+="-1"; done
   print "Yedek: $hedef → $yedek"
   if (( ! kuru )); then mkdir -p -- "${hedef:h}"; mkdir -p -- "${yedek:h}"; cp -p -- "$hedef" "$yedek" || exit 1; fi
  fi
  print "Kopyala: $kaynak → $hedef"
  if (( ! kuru )); then mkdir -p -- "${hedef:h}"; cp -p -- "$kaynak" "$hedef" || exit 1; fi
 done
 for esleme in kurgu:kurgu/kurgu teslim-ses:teslim/teslim-ses ses-temizle:ses/ses-temizle muzik-uret:muzik/muzik-uret blender-ac:blender/canli/bin/blender-ac blender-calistir:blender/canli/bin/blender-calistir blender-render:blender/canli/bin/blender-render; do
  ad=${esleme%%:*}; yol=${esleme#*:}
  hedef="$HOME/.local/bin/$ad"
  icerik=$(printf '#!/bin/sh\nexec "$HOME/.local/share/kurgu-araclar/%s" "$@"\n' "$yol")
  if [[ -f $hedef && ! -L $hedef ]] && [[ "$(cat "$hedef")" == "${icerik%$'\n'}" ]]; then continue; fi
  if [[ -e $hedef || -L $hedef ]]; then
   yedek="$yedek_kok/$yedek_tarihi/${hedef#$HOME/}"
   while [[ -e $yedek || -L $yedek ]]; do yedek+="-1"; done
   print "Yedek: $hedef → $yedek"
   if (( ! kuru )); then mkdir -p -- "${yedek:h}"; cp -p -- "$hedef" "$yedek" || exit 1; fi
  fi
  print "Sarmalayıcı: $hedef → $yol"
  if (( ! kuru )); then mkdir -p -- "${hedef:h}"; print -r -- "$icerik" > "$hedef"; chmod +x "$hedef"; fi
 done
 print 'Ağır modeller için ayrıca --modeller kullanın.'
fi
if (( remotion )); then
 for node_bin in /opt/homebrew/opt/node@22/bin /usr/local/opt/node@22/bin; do
  [[ -d $node_bin ]] && { export PATH="$node_bin:$PATH"; break; }
 done
 print 'Remotion: npm ci'; (( kuru )) || (cd "$repo/remotion" && npm ci)
fi
if (( bag || kuru )); then
print '\nBağımlılık raporu:'
for komut in ffmpeg whisper-cli node python3 uv ollama agy codex filmcraft-cli edge-tts auto-editor gh; do
 if command -v "$komut" >/dev/null 2>&1; then surum=$("$komut" --version 2>&1 | head -1); print "VAR $komut: $surum"; else print "YOK $komut"; fi
done
[[ -d /Applications/FilmCraft.app ]] && print 'VAR FilmCraft.app' || print 'YOK FilmCraft.app'
if command -v ollama >/dev/null 2>&1; then ollama list 2>/dev/null | head -4; fi
print 'Node uyumluluğu: remotion/NODE_SURUMU.md (22.23.3 ve 24.22.0 doğrulanmış).'

fi
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) print -u2 'UYARI: ~/.local/bin PATH içinde değil. ~/.zshrc dosyanıza şu satırı ekleyin: export PATH="$HOME/.local/bin:$PATH"' ;; esac
print '\nELLE YAPILACAKLAR (ayrıntı: docs/kurulum.md):'
for ad in filmcraft effectcraft soundcraft vectorcraft pdfcraft photocraft; do
 case "$ad" in
  filmcraft) uygulama=FilmCraft;; effectcraft) uygulama=EffectCraft;; soundcraft) uygulama=SoundCraft;;
  vectorcraft) uygulama=VectorCraft;; pdfcraft) uygulama=PdfCraft;; photocraft) uygulama=PhotoCraft;;
 esac
 [[ -x "$HOME/.local/bin/$ad-cli" || -x "/Applications/$uygulama.app/Contents/MacOS/$ad-cli" ]] || print -r -- "- $uygulama: ArtCraft Launcher'dan kurun ($ad-cli eksik)."
done
command -v agy >/dev/null 2>&1 || print -r -- '- agy: Antigravity uygulamasında CLI’yı etkinleştirip hesabınızla etkileşimli giriş yapın.'
print -r -- '- Gemini: ağ ve kota kullanan kısa doğrulamayı elle `gemini-run test` ile yapın.'
[[ -f "$HOME/.codex/auth.json" ]] || print -r -- '- Codex: codex login ile giriş yapın.'
[[ -d "$HOME/.claude" ]] || print -r -- '- Claude: resmî giriş akışını tamamlayın.'
print -r -- '- Sony LUT: resmî LUT dosyasını edinip FilmCraft içinde tanıtın.'
print -r -- '- Montserrat: Remotion yüklemesini doğrulayın; gerekirse yazı tipini kurun.'
[[ -n "$(find "$repo/remotion/public/sfx" -type f -name '*.wav' -print -quit 2>/dev/null)" ]] || print -r -- '- SFX WAV: lisanslı ses dosyalarını remotion/public/sfx içine ekleyin.'

if (( ! kuru )); then python3 "$repo/araclar/temiz-kurulum.py" manifest || exit 1; fi
