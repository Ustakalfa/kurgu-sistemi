#!/bin/sh
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
DEPTH_DIR=${DEPTH_DIR:-$HOME/.local/share/kurgu-araclar/derinlik}
DEPTH_PYTHON=${DEPTH_PYTHON:-$DEPTH_DIR/venv/bin/python}
BLENDER_BIN=${BLENDER_BIN:-$(command -v blender || printf '%s' /Applications/Blender.app/Contents/MacOS/Blender)}
export BLENDER_BIN
[ "$#" -ge 2 ] || { echo 'Kullanım: sinema.sh GİRDİ ÇIKTI --mod nesne|sahne [seçenekler]' >&2; exit 2; }
WORK=$(mktemp -d "${TMPDIR:-/tmp}/sinema.XXXXXXXX")
trap 'rm -rf "$WORK"' EXIT HUP INT TERM
MODE=
NEXT=
CANLI=
CANLI_AYRI=
for ARG in "$@"; do
    if [ "$NEXT" = mod ]; then MODE=$ARG; NEXT=; continue; fi
    case "$ARG" in
        --mod) NEXT=mod ;;
        --mod=*) MODE=${ARG#--mod=} ;;
        --canli) CANLI=1 ;;
        --canli-ayri) CANLI_AYRI=1 ;;
    esac
done
if [ "$MODE" != model ]; then
    HF_HOME="$DEPTH_DIR/.hf-cache" HF_HUB_DISABLE_XET=1 "$DEPTH_PYTHON" "$HERE/sinema.py" "$@" --hazirla "$WORK"
fi
if [ -n "$CANLI" ] && [ -z "$CANLI_AYRI" ]; then
    python3 - "$HERE/sinema.py" "$@" --hazirlik "$WORK" > "$WORK/bridge.py" <<'PY'
import sys
from pathlib import Path
path, args = sys.argv[1], sys.argv[2:]
for i in (0, 1):
    args[i] = str(Path(args[i]).resolve())
print('import sys')
print('from pathlib import Path')
print('sys.argv = ' + repr([path, '--', *args]))
print("__file__ = " + repr(path))
print("__name__ = '__main__'")
print('exec(compile(Path(__file__).read_text(encoding="utf-8"), __file__, "exec"), globals())')
PY
    case " $* " in
        *" --onaysiz-render "*) trap - EXIT HUP INT TERM; "$HERE/canli/bin/blender-calistir" --render-bekle "$WORK/bridge.py" ;;
        *)
            rm -f "$HERE/canli/giden/sahne-hazir.json"
            trap - EXIT HUP INT TERM
            "$HERE/canli/bin/blender-calistir" "$WORK/bridge.py"
            READY="$HERE/canli/giden/sahne-hazir.json"
            DEADLINE=$(($(date +%s) + 600))
            while [ ! -f "$READY" ]; do
                [ "$(date +%s)" -lt "$DEADLINE" ] || { echo 'Sahne hazırlığı zaman aşımına uğradı' >&2; exit 1; }
                sleep 0.2
            done
            echo 'ONAY BEKLENİYOR: render için canli/bin/blender-render' ;;
    esac
elif [ -n "$CANLI" ] || [ -n "$CANLI_AYRI" ]; then
    "$BLENDER_BIN" --python "$HERE/sinema.py" -- "$@" --hazirlik "$WORK"
else
    "$BLENDER_BIN" -b --python "$HERE/sinema.py" -- "$@" --hazirlik "$WORK"
fi
