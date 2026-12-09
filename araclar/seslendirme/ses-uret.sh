#!/usr/bin/env bash
set -euo pipefail
if (( $# < 3 )); then echo 'Kullanım: ses-uret.sh <voxcpm|chatterbox> <metin.txt> <cikti.wav> [--ref referans.wav] [--tarif "ses tarifi"] [--dil tr|ar]' >&2; exit 2; fi
ROOT="$(cd "$(dirname "$0")" && pwd)"
MOTOR="$1"; TEXT="$2"; OUT="$3"; shift 3
REF=''; DESC=''; LANG=tr
while (( $# )); do
  case "$1" in
    --ref|--tarif|--dil) (( $# >= 2 )) || { echo "Eksik değer: $1" >&2; exit 2; }; case "$1" in --ref) REF="$2";; --tarif) DESC="$2";; --dil) LANG="$2";; esac; shift 2;;
    *) echo "Bilinmeyen seçenek: $1" >&2; exit 2;;
  esac
done
[[ -f "$TEXT" ]] || { echo "Metin bulunamadı: $TEXT" >&2; exit 2; }
[[ "$LANG" == tr || "$LANG" == ar ]] || { echo 'Dil tr veya ar olmalı' >&2; exit 2; }
[[ -z "$REF" || -f "$REF" ]] || { echo "Referans bulunamadı: $REF" >&2; exit 2; }
case "$MOTOR" in voxcpm) PY="$ROOT/voxcpm-venv/bin/python";; chatterbox) PY="$ROOT/chatterbox-venv/bin/python";; *) echo "Bilinmeyen motor: $MOTOR" >&2; exit 2;; esac
export HF_HUB_DISABLE_XET=1 HF_HOME="$ROOT/.cache/huggingface"
mkdir -p "$(dirname "$OUT")"
"$PY" "$ROOT/uret.py" "$MOTOR" "$TEXT" "$OUT" "$REF" "$DESC" "$LANG"
