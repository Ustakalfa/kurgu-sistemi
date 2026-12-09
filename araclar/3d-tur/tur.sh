#!/usr/bin/env bash
set -euo pipefail

usage() { echo "Kullanım: $0 <video.mp4> <is-adi> [--kare 150]" >&2; exit 2; }
[[ $# == 2 || $# == 4 ]] || usage
video=$1; name=$2; frames=150
if [[ $# == 4 ]]; then [[ $3 == --kare ]] || usage; frames=$4; fi
[[ -f $video && $name =~ ^[a-zA-Z0-9_-]+$ && $frames =~ ^[0-9]+$ && $frames -ge 3 ]] || usage
for tool in ffmpeg ffprobe; do command -v "$tool" >/dev/null || { echo "$tool eksik" >&2; exit 1; }; done
colmap=/opt/homebrew/bin/colmap
[[ -x $colmap ]] || { echo "COLMAP eksik: $colmap" >&2; exit 1; }
root=$(cd "$(dirname "$0")" && pwd)
brush="$root/bin/brush_app"
[[ -x $brush ]] || { echo "Brush eksik: $brush" >&2; exit 1; }
out="$root/isler/$name"
[[ ! -e $out ]] || { echo "İş klasörü zaten var: $out" >&2; exit 1; }
duration=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$video")
fps=$(awk -v n="$frames" -v d="$duration" 'BEGIN { if (d <= 0) exit 1; printf "%.9f", n/d }')
mkdir -p "$out/images" "$out/sparse" "$out/exports"
echo "Kareler çıkarılıyor: $frames kare, $fps fps"
ffmpeg -hide_banner -loglevel error -i "$video" -vf "fps=$fps,scale='if(gt(iw,ih),min(iw,1600),-2)':'if(gt(iw,ih),-2,min(ih,1600))'" -frames:v "$frames" -q:v 2 "$out/images/%05d.jpg"
actual=$(find "$out/images" -name '*.jpg' | wc -l | tr -d ' ')
[[ $actual -ge 3 ]] || { echo "Yeterli kare çıkarılamadı" >&2; exit 1; }
echo "COLMAP: özellik çıkarma, eşleştirme ve kamera çözümü"
"$colmap" feature_extractor --database_path "$out/database.db" --image_path "$out/images" --ImageReader.single_camera 1 --FeatureExtraction.use_gpu 0
"$colmap" sequential_matcher --database_path "$out/database.db" --FeatureMatching.use_gpu 0
"$colmap" mapper --database_path "$out/database.db" --image_path "$out/images" --output_path "$out/sparse"
[[ -d $out/sparse/0 ]] || { echo "COLMAP kamera modeli üretemedi; $out/sparse klasörünü inceleyin" >&2; exit 1; }
echo "Brush eğitimi başlıyor; çıktı: $out/exports"
"$brush" "$out" --total-steps 10000 --max-splats 2000000 --max-resolution 1600 --export-every 10000 --export-path "$out/exports" --export-name 'tur_{iter}.ply'
echo "Bitti. PLY: $out/exports/ (tarayıcıda SuperSplat ile açabilirsiniz: https://playcanvas.com/supersplat/editor)"
