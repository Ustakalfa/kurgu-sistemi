#!/bin/sh
set -eu
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
case " $* " in
  *" --canli "*) exec "$SCRIPT_DIR/canli/bin/blender-betik" "$SCRIPT_DIR/urun_donus.py" "$@" ;;
  *) exec "$SCRIPT_DIR/sinema.sh" "$@" --mod nesne --tur urun ;;
esac
