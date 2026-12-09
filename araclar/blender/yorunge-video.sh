#!/bin/sh
set -eu
if [ "$#" -lt 1 ]; then
  echo "Kullanım: $0 <cikti.mp4> [--kare 150] [--test]" >&2
  exit 2
fi
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
BLENDER_BIN=${BLENDER_BIN:-/Applications/Blender.app/Contents/MacOS/Blender}
case " $* " in
  *" --canli "*) exec "$SCRIPT_DIR/canli/bin/blender-betik" "$SCRIPT_DIR/yorunge_video.py" "$@" ;;
  *) exec "$BLENDER_BIN" -b --python "$SCRIPT_DIR/yorunge_video.py" -- "$@" ;;
esac
