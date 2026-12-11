#!/usr/bin/env zsh
set -eu
repo=${0:A:h:h}
eski_home=$(mktemp -d)
trap 'rm -rf -- "$eski_home"' EXIT
export HOME="$eski_home"
mkdir -p "$HOME/.claude/skills/baska-skill" "$HOME/.local/bin" "$HOME/eski/kurgu-sistemi"
print -r -- 'dokunma' > "$HOME/.claude/skills/baska-skill/veri"
print -r -- 'dokunma' > "$HOME/.local/bin/baska-komut"
print -r -- '#!/bin/sh' > "$HOME/.local/bin/filmcraft-cli"
chmod +x "$HOME/.local/bin/filmcraft-cli"
git -C "$HOME/eski/kurgu-sistemi" init -q
git -C "$HOME/eski/kurgu-sistemi" remote add origin "$(git -C "$repo" remote get-url origin)"
mkdir -p "$HOME/eski/kurgu-sistemi/skills/kurgu-ustasi" "$HOME/eski/kurgu-sistemi/bin"
print -r -- eski > "$HOME/eski/kurgu-sistemi/skills/kurgu-ustasi/SKILL.md"
print -r -- eski > "$HOME/eski/kurgu-sistemi/bin/codex-run"
ln -s "$HOME/eski/kurgu-sistemi/skills/kurgu-ustasi" "$HOME/.claude/skills/kurgu-ustasi"
ln -s "$HOME/eski/kurgu-sistemi/bin/codex-run" "$HOME/.local/bin/codex-run"
ln -s "$HOME/eski/kurgu-sistemi/skills/yok" "$HOME/.claude/skills/kirik"
print -r -- '{"other":{"keep":true},"hooks":{"UserPromptSubmit":[{"hooks":[{"type":"command","command":"echo user"}]}]}}' > "$HOME/.claude/settings.json"
print -r -- 'Kullanıcı metni\n\n<!-- kurgu-sistemi:basla -->\neski\n<!-- kurgu-sistemi:bitis -->' > "$HOME/.claude/CLAUDE.md"
arac_hedef="$HOME/.local/share/kurgu-araclar"
mkdir -p "$arac_hedef/ace-step-1.5/checkpoints" "$arac_hedef/temizlik/.venv/bin" "$arac_hedef/deep-filter" "$arac_hedef/kendi-notum" "$HOME/.config/kurgu-sistemi"
print -r -- model > "$arac_hedef/ace-step-1.5/checkpoints/model.safetensors"
print -r -- config > "$arac_hedef/ace-step-1.5/checkpoints/config.json"
print -r -- python > "$arac_hedef/temizlik/.venv/bin/python"
print -r -- binary > "$arac_hedef/deep-filter/deep-filter-0.5.6-aarch64-apple-darwin"
print -r -- not > "$arac_hedef/kendi-notum/a.txt"
kaynak="$repo/araclar/temiz-kurulum.py"
goreli=${kaynak#"$repo/araclar/"}
print -r -- eski > "$arac_hedef/$goreli"
print -r -- eski > "$arac_hedef/eski-arac.py"
printf 'copy\t%s\t%s\n' "$arac_hedef/eski-arac.py" "$repo" > "$HOME/.config/kurgu-sistemi/kurulum-manifest.txt"
# Bu test yerel kurulum adımlarını çalıştırır; sistem paketleri kurulmaz.
"$repo/kurulum.sh" --temizle --skills --bin --araclar --mcp --claude-md --guncelle-kancasi --evet > "$HOME/ilk.log" 2>&1
grep -q 'claude mcp add' "$HOME/ilk.log"
for dosya in ace-step-1.5/checkpoints/model.safetensors ace-step-1.5/checkpoints/config.json temizlik/.venv/bin/python deep-filter/deep-filter-0.5.6-aarch64-apple-darwin kendi-notum/a.txt; do [[ -f "$arac_hedef/$dosya" ]]; done
cmp -s "$kaynak" "$arac_hedef/$goreli"
[[ ! -e "$arac_hedef/eski-arac.py" ]]
find "$HOME/.cache/kurgu-sistemi/yedek" -name eski-arac.py -type f | grep -q .
[[ $(readlink "$HOME/.claude/skills/kurgu-ustasi") == "$repo/skills/kurgu-ustasi" ]]
[[ $(readlink "$HOME/.local/bin/codex-run") == "$repo/bin/codex-run" ]]
[[ ! -L "$HOME/.claude/skills/kirik" ]]
[[ -f "$HOME/.claude/skills/baska-skill/veri" && -f "$HOME/.local/bin/baska-komut" ]]
[[ ! -d "$HOME/eski/kurgu-sistemi" ]]
find "$HOME/.cache/kurgu-sistemi/yedek" -path '*/eski/kurgu-sistemi' -type d | grep -q .
python3 - "$HOME" <<'PY'
import json, pathlib, sys
home = pathlib.Path(sys.argv[1])
data = json.loads((home/'.claude/settings.json').read_text())
assert data['other'] == {'keep': True}
assert data['hooks']['UserPromptSubmit'][0]['hooks'][0]['command'] == 'echo user'
assert 'kurgu-guncelle' in json.dumps(data['hooks'])
assert 'Kullanıcı metni' in (home/'.claude/CLAUDE.md').read_text()
PY
before=$(python3 - "$HOME" <<'PYHASH'
import hashlib, pathlib, sys
home=pathlib.Path(sys.argv[1]); h=hashlib.sha256()
for root in (home/'.claude',home/'.local/bin',home/'.config/kurgu-sistemi'):
 for p in sorted(root.rglob('*')):
  if p.is_symlink(): h.update(str(p).encode()+p.readlink().as_posix().encode())
  elif p.is_file(): h.update(str(p).encode()+p.read_bytes())
print(h.hexdigest())
PYHASH
)
"$repo/kurulum.sh" --temizle --skills --bin --araclar --claude-md --guncelle-kancasi --evet > "$HOME/ikinci.log" 2>&1
after=$(python3 - "$HOME" <<'PYHASH'
import hashlib, pathlib, sys
home=pathlib.Path(sys.argv[1]); h=hashlib.sha256()
for root in (home/'.claude',home/'.local/bin',home/'.config/kurgu-sistemi'):
 for p in sorted(root.rglob('*')):
  if p.is_symlink(): h.update(str(p).encode()+p.readlink().as_posix().encode())
  elif p.is_file(): h.update(str(p).encode()+p.read_bytes())
print(h.hexdigest())
PYHASH
)
[[ "$before" == "$after" ]]
print -r -- 'koru' > "$HOME/.config/kurgu-sistemi/sahip"
print -r -- 'özel model' > "$HOME/.config/kurgu-sistemi/modeller.env"
print -r -- 'sahip verisi' > "$arac_hedef/eski-arac.py"
once=$(find "$HOME/.claude" "$HOME/.local" "$HOME/.config/kurgu-sistemi" -type f -exec shasum {} + | shasum)
python3 "$repo/araclar/temiz-kurulum.py" clean > "$HOME/sahip.log" 2>&1
sonra=$(find "$HOME/.claude" "$HOME/.local" "$HOME/.config/kurgu-sistemi" -type f -exec shasum {} + | shasum)
[[ "$once" == "$sonra" ]]
grep -q 'sahip makinesi: temizlik atlandı' "$HOME/sahip.log"
"$repo/kurulum.sh" --temizle --evet > "$HOME/sahip-kurulum.log" 2>&1
[[ $(cat "$HOME/.config/kurgu-sistemi/modeller.env") == 'özel model' ]]
rm "$HOME/.config/kurgu-sistemi/sahip"
for i in {1..600}; do printf 'copy\t%s\t%s\n' "$arac_hedef/eski-$i" "$repo"; print -r -- eski > "$arac_hedef/eski-$i"; done > "$HOME/.config/kurgu-sistemi/kurulum-manifest.txt"
if python3 "$repo/araclar/temiz-kurulum.py" clean > "$HOME/sinir.log" 2>&1; then print -u2 '500 sınırı çalışmadı'; exit 1; fi
grep -q 'beklenmedik büyük temizlik' "$HOME/sinir.log"
[[ -f "$arac_hedef/eski-1" && -f "$arac_hedef/eski-600" ]]
if command -v claude >/dev/null; then print 'MCP: claude komutu mevcut; kurulum kayıtları denedi.'; else print 'MCP: claude komutu yok; kayıt denemesi atlandı.'; fi
print 'GEÇTİ: korunan araçlar, eski kopya, yedek, sahip koruması, 500 sınırı ve kanca.'
