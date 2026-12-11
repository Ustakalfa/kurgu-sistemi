#!/usr/bin/env zsh
set -euo pipefail
kok="$HOME/.local/share/kurgu-araclar"
mkdir -p "$kok"
# Ollama istemcisi sunucuya yanıt vermiyorsa servisi başlat.
if ! ollama list >/dev/null 2>&1; then
 brew services start ollama >/dev/null 2>&1 || { ollama serve > "$kok/ollama.log" 2>&1 & }
 for (( saniye=0; saniye<20; saniye++ )); do
  ollama list >/dev/null 2>&1 && break
  sleep 1
 done
 ollama list >/dev/null 2>&1 || { print -u2 "Ollama 20 saniyede hazır olmadı"; exit 1; }
fi
# 16 GB bellek: her işi tamamlayıp sıradakine geç.
for model in qwen3.5:9b gemma4:e4b bge-m3 qwen3-embedding:0.6b; do
 ollama list | grep -Fq "$model" || ollama pull "$model"
done
if [[ ! -x "$kok/venv/bin/python" ]]; then uv venv --python 3.12 "$kok/venv"; fi
uv pip install --python "$kok/venv/bin/python" opencv-python colour-science numpy librosa soundfile mido pretty_midi 'git+https://github.com/facebookresearch/sam2.git'
if [[ ! -x "$kok/magenta-venv/bin/python" ]]; then uv venv --python 3.12 "$kok/magenta-venv"; fi
uv pip install --python "$kok/magenta-venv/bin/python" 'magenta-rt[mlx]'
dogrula_sha() {
 local dosya="$1" beklenen="$2" gercek bozuk
 gercek=$(shasum -a 256 "$dosya" | awk '{print $1}') || return 1
 if [[ "$gercek" != "$beklenen" ]]; then
  bozuk="$dosya.bozuk"
  while [[ -e "$bozuk" ]]; do bozuk+=".1"; done
  mv "$dosya" "$bozuk"
  print -u2 "SHA-256 uyuşmazlığı: $dosya → $bozuk (beklenen $beklenen, bulunan $gercek)"
  return 1
 fi
 print "SHA-256 doğrulandı: $dosya"
}
mkdir -p "$kok/sam2-modeller"
sam="$kok/sam2-modeller/sam2.1_hiera_small.pt"
[[ -s "$sam" ]] || curl -fL --retry 3 -o "$sam" 'https://dl.fbaipublicfiles.com/segment_anything_2/092824/sam2.1_hiera_small.pt'
dogrula_sha "$sam" 6d1aa6f30de5c92224f8172114de081d104bbd23dd9dc5c58996f0cad5dc4d38
if [[ ! -d "$kok/ace-step-1.5" ]]; then
 print -u2 'ACE-Step 1.5 kaynak dizinini resmi upstream kaynaktan bu konuma yerleştirin:'
 print -u2 "$kok/ace-step-1.5"
else
 (cd "$kok/ace-step-1.5" && uv sync && uv run acestep-download --dir "$kok/ace-step-1.5/checkpoints" && uv run acestep-download --dir "$kok/ace-step-1.5/checkpoints" --model acestep-5Hz-lm-0.6B --skip-main)
fi
for ad in realesrgan rife; do
 mkdir -p "$kok/$ad"
 if [[ ! -e "$kok/$ad/.indirildi" ]]; then
  if [[ $ad == realesrgan ]]; then depo=xinntao/Real-ESRGAN; surum=v0.2.5.0; else depo=nihui/rife-ncnn-vulkan; surum=''; fi
  if [[ $ad == realesrgan ]]; then
   zip="$kok/$ad/realesrgan-ncnn-vulkan-20220424-macos.zip"
   ozet=e0ad05580abfeb25f8d8fb55aaf7bedf552c375b5b4d9bd3c8d59764d2cc333a
  else
   zip="$kok/$ad/rife-ncnn-vulkan-20221029-macos.zip"
   ozet=4a63a1f3c9c715773c57d2ee51df1b315ed20cd6c63103e45c483ecc4400b595
  fi
  [[ -s "$zip" ]] || (cd "$kok/$ad" && gh release download ${=surum} -R "$depo" -p "${zip:t}" --skip-existing)
  dogrula_sha "$zip" "$ozet"
  (cd "$kok/$ad" && unzip -n -q "$zip")
  touch "$kok/$ad/.indirildi"
 fi
done
[[ -d "$kok/vsco2-ce" ]] || print 'VSCO2 CE: resmi kaynaktan elle edinin: https://github.com/sgossner/VSCO-2-CE'
[[ -d "$kok/lucide" ]] || { mkdir -p "$kok/lucide"; (cd "$kok/lucide" && gh release download -R lucide-icons/lucide -p 'lucide-icons-*.zip' --skip-existing); }
[[ -d "$HOME/Models/z-image-loras" ]] || mkdir -p "$HOME/Models/z-image-loras"
print 'mflux Z-Image q8: model ilk çalıştırmada indirilebilir; mflux yardımındaki güncel model adını doğrulayın.'
