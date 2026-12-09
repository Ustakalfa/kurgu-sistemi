#!/bin/sh
set -eu
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
export PYTHONPATH="$SCRIPT_DIR/.venv/lib/python3.12/site-packages${PYTHONPATH:+:$PYTHONPATH}"
exec $HOME/.local/share/kurgu-araclar/venv/bin/python "$SCRIPT_DIR/temizle.py" "$@"
