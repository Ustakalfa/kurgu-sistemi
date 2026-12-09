#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
BLENDER="${BLENDER_BIN:-$(command -v blender || printf '%s' /Applications/Blender.app/Contents/MacOS/Blender)}"
if [[ $# -lt 2 ]]; then
  echo 'Kullanım: urun3d.sh <foto-klasörü|video|tek-foto|model> <is-adi> [--yol foto|tek] [--boyut-cm 12] [--ucgen 50000] [--video] [--canli] [--detay preview|reduced|medium|full|raw] [--maske] [--zaman-asimi dk] [--model-girdi dosya] [--zemin-tut]' >&2
  exit 2
fi
INPUT="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
NAME="$2"; shift 2
[[ "$NAME" =~ ^[a-zA-Z0-9_-]+$ ]] || { echo 'İş adı yalnızca harf, rakam, _ ve - içerebilir.' >&2; exit 2; }
ROUTE=auto; SIZE=12; TRIS=50000; VIDEO=0; CANLI=0; DETAIL=medium; MASK=0; TIMEOUT=120; KEEP_GROUND=0; MODEL_INPUT=
while (($#)); do
  case "$1" in
    --yol) ROUTE="${2:?}"; shift 2;;
    --boyut-cm) SIZE="${2:?}"; shift 2;;
    --ucgen) TRIS="${2:?}"; shift 2;;
    --detay) DETAIL="${2:?}"; shift 2;;
    --maske) MASK=1; shift;;
    --zaman-asimi) TIMEOUT="${2:?}"; shift 2;;
    --model-girdi) MODEL_INPUT="${2:?}"; shift 2;;
    --zemin-tut) KEEP_GROUND=1; shift;;
    --video) VIDEO=1; shift;;
    --canli) CANLI=1; shift;;
    *) echo "Bilinmeyen seçenek: $1" >&2; exit 2;;
  esac
done
if [[ -n "$MODEL_INPUT" ]]; then
  MODEL_INPUT="$(cd "$(dirname "$MODEL_INPUT")" && pwd)/$(basename "$MODEL_INPUT")"
  [[ -f "$MODEL_INPUT" ]] || { echo "Model girdisi yok: $MODEL_INPUT" >&2; exit 2; }
  INPUT="$MODEL_INPUT"; ROUTE=model
fi
[[ -e "$INPUT" ]] || { echo "Girdi yok: $INPUT" >&2; exit 2; }
[[ "$SIZE" =~ ^[0-9]+([.][0-9]+)?$ && "$TRIS" =~ ^[0-9]+$ && "$TIMEOUT" =~ ^[0-9]+([.][0-9]+)?$ ]] || { echo 'Boyut ve üçgen sayısı pozitif sayı olmalı.' >&2; exit 2; }
awk -v n="$SIZE" 'BEGIN { exit !(n > 0) }' || { echo 'Boyut sıfırdan büyük olmalı.' >&2; exit 2; }
((TRIS > 0)) || { echo 'Üçgen sayısı sıfırdan büyük olmalı.' >&2; exit 2; }
OUT="$ROOT/cikti/$NAME"; mkdir -p "$OUT"
EXT="${INPUT##*.}"; EXT="$(printf %s "$EXT" | tr "[:upper:]" "[:lower:]")"
MODEL="$INPUT"
if [[ "$ROUTE" == auto ]]; then
  case "$EXT" in
    jpg|jpeg|png|heic|tif|tiff) ROUTE=tek;;
    obj|glb|gltf|usd|usdz|usdc|usda|ply) ROUTE=model;;
    *) ROUTE=foto;;
  esac
fi
[[ "$ROUTE" == foto || "$ROUTE" == tek || "$ROUTE" == model ]] || { echo "Geçersiz yol: $ROUTE" >&2; exit 2; }
if [[ "$ROUTE" != tek ]]; then rm -f "$OUT/TASLAK.txt"; fi
if [[ "$ROUTE" == foto ]]; then
  [[ -x "$ROOT/bin/objecapture" ]] || "$ROOT/scripts/build-swift.sh"
  ARGS=("$INPUT" "$OUT/$NAME-capture.usdz" --detay "$DETAIL" --zaman-asimi "$TIMEOUT")
  ((MASK == 0)) || ARGS+=(--maske)
  "$ROOT/bin/objecapture" "${ARGS[@]}"
  MODEL="$OUT/$NAME-capture.usdz"
elif [[ "$ROUTE" == tek ]]; then
  [[ -x "$ROOT/.venv/bin/python" ]] || { echo 'TripoSR ortamı bulunamadı; KURULUM.md içindeki kurulumu çalıştırın.' >&2; exit 1; }
  mkdir -p "$OUT/triposr"
  HF_HOME="$ROOT/.cache/huggingface" REMBG_HOME="$ROOT/.cache/rembg" HF_HUB_DISABLE_XET=1 "$ROOT/.venv/bin/python" "$ROOT/vendor/TripoSR/run.py" "$INPUT" --device cpu --output-dir "$OUT/triposr" --mc-resolution 128 --model-save-format glb
  MODEL="$OUT/triposr/0/mesh.glb"
  [[ -f "$MODEL" ]] || { echo 'TripoSR mesh.glb üretmedi.' >&2; exit 1; }
  printf 'TASLAK: Tek fotoğraftan üretilmiştir; görünmeyen yüzler tahmindir. Ürün yayını öncesi modeli kontrol edin.\n' > "$OUT/TASLAK.txt"
  echo 'UYARI: Tek fotoğraf modeli taslak/önizleme kalitesindedir; görünmeyen yüzler tahmindir.' >&2
fi
run_canli() {
  local script="$1"; shift
  local bridge
  bridge="$(mktemp "${TMPDIR:-/tmp}/urun3d-canli.XXXXXXXX.py")"
  python3 - "$bridge" "$script" "$@" <<'PY'
import sys
from pathlib import Path
target, script, *args = sys.argv[1:]
Path(target).write_text('import sys\nfrom pathlib import Path\n'
    + 'sys.argv = ' + repr([script, '--', *args, '--canli']) + '\n'
    + '__file__ = ' + repr(script) + '\n'
    + "exec(compile(Path(__file__).read_text(encoding='utf-8'), __file__, 'exec'), globals())\n", encoding='utf-8')
PY
  rm -f "$ROOT/../blender/canli/giden/sahne-hazir.json"
  "$ROOT/../blender/canli/bin/blender-calistir" --render-bekle --zaman-asimi 86400 "$bridge"
  local result=$?
  rm -f "$bridge"
  return "$result"
}
if ((CANLI)); then
  echo 'Canlı poster hazırlanıyor; onay kapısında ayrı terminalde ../blender/canli/bin/blender-render çalıştırın.'
  run_canli "$ROOT/scripts/optimize.py" "$MODEL" "$OUT" "$NAME" "$SIZE" "$TRIS" "$ROUTE" "$KEEP_GROUND"
else
  "$BLENDER" -b --factory-startup -t 4 --python "$ROOT/scripts/optimize.py" -- "$MODEL" "$OUT" "$NAME" "$SIZE" "$TRIS" "$ROUTE" "$KEEP_GROUND"
fi
RAW="$OUT/$NAME-ham.glb"; GLB="$OUT/$NAME.glb"
GLTF_TRANSFORM="$ROOT/node_modules/.bin/gltf-transform"
[[ -x "$GLTF_TRANSFORM" ]] || { echo 'gltf-transform eksik. KURULUM.md içindeki npm kurulumunu çalıştırın.' >&2; exit 1; }
"$GLTF_TRANSFORM" optimize "$RAW" "$GLB" --compress draco --texture-compress webp --texture-size 2048
if [[ $(stat -f%z "$GLB") -ge 5242880 ]]; then
  echo 'GLB 5 MB üzerinde; dokular 1024 piksele indiriliyor.' >&2
  "$GLTF_TRANSFORM" optimize "$RAW" "$GLB" --compress draco --texture-compress webp --texture-size 1024
fi
if ((VIDEO)); then
  if ((CANLI)); then
    echo 'Canlı video hazırlanıyor; onay kapısında ayrı terminalde ../blender/canli/bin/blender-render çalıştırın.'
    run_canli "$ROOT/scripts/video.py" "$GLB" "$OUT/video-frames"
  else
  CINEMA="$ROOT/../blender/sinema.sh"
  if [[ -x "$CINEMA" ]]; then
    "$CINEMA" "$GLB" "$OUT/donus-4k-dikey.mov" --mod model --oran 9:16 --sure 3 --yay 360
    ffmpeg -hide_banner -loglevel error -y -i "$OUT/donus-4k-dikey.mov" -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart "$OUT/donus-4k-dikey.mp4"
    rm "$OUT/donus-4k-dikey.mov"
  else
    "$BLENDER" -b --factory-startup -t 4 --python "$ROOT/scripts/video.py" -- "$GLB" "$OUT/video-frames"
    ffmpeg -hide_banner -loglevel error -y -framerate 24 -i "$OUT/video-frames/%04d.png" -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart "$OUT/donus-4k-dikey.mp4"
  fi
  fi
fi
cp "$ROOT/onizleme.html" "$OUT/onizleme.html"
sed -i '' "s/URUN_ADI/$NAME/g" "$OUT/onizleme.html"
if [[ "$ROUTE" == tek ]]; then sed -i '' 's/<!-- TASLAK -->/<p class="draft">Tek fotoğraftan taslak model · Görünmeyen yüzler tahminidir.<\/p>/' "$OUT/onizleme.html"; fi
[[ -s "$GLB" && -s "$OUT/$NAME.usdz" && -s "$OUT/poster.png" ]] || { echo 'Çıktılardan biri eksik veya boş.' >&2; exit 1; }
echo "GLB: $GLB ($(stat -f%z "$GLB") bayt); USDZ: $OUT/$NAME.usdz; poster: $OUT/poster.png"
"$ROOT/.venv/bin/python" -c 'import json,sys; d=json.load(open(sys.argv[1])); print("Üçgen:",d["output_triangles"],"(girdi:",d["input_triangles"],")")' "$OUT/olculer.json"
if [[ $(stat -f%z "$GLB") -ge 5242880 ]]; then echo 'UYARI: GLB 5 MB hedefini aştı.' >&2; fi
