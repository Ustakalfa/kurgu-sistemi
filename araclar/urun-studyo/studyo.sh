#!/bin/sh
set -eu
cd "$(dirname "$0")"
export HF_HUB_DISABLE_XET=1
export HF_HOME="$PWD/models/huggingface"
export U2NET_HOME="$PWD/models/rembg"
# Kullanım: ./studyo.sh GİRDİ ÇIKTI --tur urun|yiyecek|bina|ic-mekan [seçenekler]
exec "$PWD/venv/bin/python" "$PWD/studyo.py" "$@"
