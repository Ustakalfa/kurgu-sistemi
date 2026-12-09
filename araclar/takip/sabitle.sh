#!/usr/bin/env bash
set -euo pipefail
if [[ $# -lt 2 || $# -gt 3 || ( $# -eq 3 && $3 != --guc ) ]]; then
  echo 'Kullanım: sabitle.sh girdi.mov cikti.mov [--guc]' >&2; exit 2
fi
in=$1; out=$2; strong=0
[[ ${3:-} == --guc ]] && strong=1
[[ -f $in ]] || { echo "Girdi bulunamadı: $in" >&2; exit 1; }
command -v ffmpeg >/dev/null || { echo 'ffmpeg gerekli' >&2; exit 1; }
zoom=3; shakiness=5; smoothing=15
if (( strong )); then zoom=8; shakiness=10; smoothing=30; fi
if ffmpeg -hide_banner -filters 2>/dev/null | grep vidstabdetect >/dev/null && ffmpeg -hide_banner -filters 2>/dev/null | grep vidstabtransform >/dev/null; then
  transform=$(mktemp "${TMPDIR:-/tmp}/sabitle.XXXXXX.trf")
  trap 'rm -f "$transform"' EXIT
  ffmpeg -hide_banner -y -i "$in" -vf "vidstabdetect=shakiness=$shakiness:accuracy=15:result=$transform" -f null -
  vf="vidstabtransform=input=$transform:smoothing=$smoothing:optzoom=1:zoom=$zoom:interpol=bicubic"
elif ffmpeg -hide_banner -filters 2>/dev/null | grep deshake >/dev/null; then
  # deshake, çözünürlüğü koruyarak kenarları aynalar; ardından yakınlaştırma kenar payını örter.
  IFS=, read -r w h < <(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$in")
  sw=$(( (w * (100 + zoom) / 100 + 1) / 2 * 2 ))
  sh=$(( (h * (100 + zoom) / 100 + 1) / 2 * 2 ))
  vf="deshake=rx=64:ry=64:edge=mirror,scale=${sw}:${sh},crop=${w}:${h}"
else
  echo 'Ne vidstab ne de deshake filtresi bulundu.' >&2; exit 1
fi
ffmpeg -hide_banner -y -i "$in" -vf "$vf" -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a copy "$out"
