#!/usr/bin/env python3
"""Kurgu sisteminin sahip olduğu kurulum öğelerini güvenle uzlaştır."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent.parent
HOME = Path.home()
MANIFEST = HOME / '.config/kurgu-sistemi/kurulum-manifest.txt'
BACKUPS = HOME / '.cache/kurgu-sistemi/yedek'
NOW = dt.datetime.now()
BACKUP = BACKUPS / NOW.strftime('%Y%m%d-%H%M%S')
OWNER = HOME / '.config/kurgu-sistemi/sahip'
WRAPPERS = {'kurgu', 'teslim-ses', 'muzik-uret', 'ses-temizle', 'blender-ac', 'blender-calistir', 'blender-render'}
SKILLS = {p.name for p in (ROOT / 'skills').iterdir() if p.is_dir()} | {'bitirme-kocu', 'fikir-bankasi'}
for line in (ROOT / 'skills/HARITA.md').read_text().splitlines():
    cols = [x.strip() for x in line.split('|')]
    if len(cols) > 3 and cols[2].startswith(('skills/', 'vendor/')):
        SKILLS.add(cols[1])
BINS = {p.name for p in (ROOT / 'bin').iterdir() if p.is_file()} | WRAPPERS
MCP = json.loads((ROOT / 'config/claude-mcp.ornek.json').read_text())['mcpServers']


def inside(path, root):
    try:
        path.resolve(strict=False).relative_to(root.resolve())
        return True
    except ValueError:
        return False


def origin(path):
    result = subprocess.run(['git', '-C', str(path), 'remote', 'get-url', 'origin'], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else ''


def clones():
    current = origin(ROOT)
    if not current:
        return []
    found = []
    frontier = [(HOME, 0)]
    while frontier:
        folder, depth = frontier.pop()
        if depth >= 3:
            continue
        try:
            children = list(folder.iterdir())
        except OSError:
            continue
        for child in children:
            if not child.is_dir() or child.is_symlink() or child.name in {'Library', '.cache', '.local', '.git', 'node_modules'}:
                continue
            if (child / '.git').exists() and child.resolve() != ROOT.resolve() and origin(child) == current:
                found.append(child)
            elif depth < 2:
                frontier.append((child, depth + 1))
    return found


def records():
    if not MANIFEST.exists():
        return []
    return [line.split('\t', 2) for line in MANIFEST.read_text().splitlines() if '\t' in line]


def desired():
    result = set()
    for line in (ROOT / 'skills/HARITA.md').read_text().splitlines():
        cols = [x.strip() for x in line.split('|')]
        if len(cols) > 3 and cols[2].startswith(('skills/', 'vendor/')) and (ROOT / cols[2]).exists():
            result.add(HOME / '.claude/skills' / cols[1])
    result.update(HOME / '.local/bin' / p.name for p in (ROOT / 'bin').iterdir() if p.is_file())
    result.update(HOME / '.local/bin' / x for x in WRAPPERS)
    result.update(HOME / '.local/share/kurgu-araclar' / p.relative_to(ROOT / 'araclar') for p in (ROOT / 'araclar').rglob('*') if p.is_file() and p.name not in {'kanca.py', '.DS_Store'} and '__pycache__' not in p.parts and p.suffix != '.pyc')
    result.add(HOME / '.config/kurgu-sistemi/modeller.env')
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['clean', 'manifest'])
    ap.add_argument('--dry', action='store_true')
    args = ap.parse_args()
    if args.mode == 'manifest':
        entries = []
        for path in sorted(desired()):
            if path.is_symlink() and (inside(path, ROOT) or path.name.endswith('-cli')):
                entries.append(f'symlink\t{path}\t{os.readlink(path)}')
            elif path.is_file() and (str(path).startswith(str(HOME / '.local/share/kurgu-araclar')) or path.name in WRAPPERS or path.name == 'modeller.env'):
                entries.append(f'copy\t{path}\t{ROOT}')
        claude = HOME / '.claude/CLAUDE.md'
        if claude.exists() and '<!-- kurgu-sistemi:basla -->' in claude.read_text():
            entries.append(f'block\t{claude}\tkurgu-sistemi')
        settings = HOME / '.claude/settings.json'
        if settings.exists() and 'kurgu-guncelle' in settings.read_text():
            entries.append(f'hook\t{settings}\tkurgu-guncelle')
        if shutil.which('claude'):
            for name in MCP:
                result = subprocess.run(['claude', 'mcp', 'get', name], capture_output=True)
                if result.returncode == 0:
                    entries.append(f'mcp\t{name}\t{MCP[name]["command"]}')
        MANIFEST.parent.mkdir(parents=True, exist_ok=True)
        MANIFEST.write_text('\n'.join(entries) + '\n')
        print(f'Manifest: {MANIFEST} ({len(entries)} kayıt)')
        return
    if OWNER.exists():
        print('sahip makinesi: temizlik atlandı')
        return
    old = clones()
    expected = desired()
    owned = set()
    tools = HOME / '.local/share/kurgu-araclar'
    for row in records():
        if len(row) >= 2 and row[0] in {'symlink', 'copy'}:
            path = Path(row[1])
            if inside(path, HOME) and path != MANIFEST:
                if inside(path, tools):
                    # Yalnız eski manifestteki, depodan kalkmış kopyalar temizlenir.
                    if row[0] == 'copy' and path not in expected:
                        owned.add(path)
                else:
                    owned.add(path)
    for folder, names in ((HOME / '.claude/skills', SKILLS), (HOME / '.local/bin', BINS)):
        if folder.exists():
            for path in folder.iterdir():
                if path.name in names or (path.is_symlink() and any(inside(path, root) for root in [ROOT, *old])):
                    owned.add(path)
    # Depodaki mevcut kopyalar kurulum sırasında üstüne yazılır; tarama gerekmez.
    counts = {'symlink': 0, 'file': 0, 'clone': 0}
    old_links = {}
    for folder in (HOME / '.claude/skills', HOME / '.local/bin'):
        if folder.exists():
            for path in folder.iterdir():
                if path.is_symlink():
                    for root in old:
                        if inside(path, root):
                            old_links[path] = ROOT / path.resolve(strict=False).relative_to(root.resolve())
                            break
    candidates = []
    for path in sorted(owned):
        if path.is_symlink() or path.exists():
            if not path.is_symlink() and (path not in expected or (path == HOME / '.config/kurgu-sistemi/modeller.env' and path.read_bytes() != (ROOT / 'config/modeller.ornek.env').read_bytes())):
                candidates.append(path)
    model = HOME / '.config/kurgu-sistemi/modeller.env'
    if model.exists() and model not in owned and model.read_bytes() != (ROOT / 'config/modeller.ornek.env').read_bytes():
        candidates.append(model)
    total = len(candidates) + len(old)
    if total > 500:
        print(f'beklenmedik büyük temizlik, elle bakın: {total} öğe')
        for path in candidates[:20]:
            print(f'TEMİZLİK adayı: {path}')
        for path in old[:max(0, 20 - len(candidates))]:
            print(f'TEMİZLİK klon adayı: {path}')
        raise SystemExit(1)
    def remove(path, kind):
        counts[kind] += 1
        print(f'TEMİZLİK {kind}: {path}')
        if args.dry:
            return
        if path.is_symlink():
            path.unlink()
        else:
            target = BACKUP / path.relative_to(HOME)
            target.parent.mkdir(parents=True, exist_ok=True)
            while target.exists():
                target = target.with_name(target.name + '-1')
            shutil.move(str(path), str(target))
    for path in sorted(owned):
        if not path.exists() and not path.is_symlink():
            continue
        if path.is_symlink():
            target = path.resolve(strict=False)
            if path in expected and target.exists() and inside(target, ROOT):
                continue
            if path in expected or any(inside(path, root) for root in old) or not path.exists():
                remove(path, 'symlink')
        elif path not in expected or (path == HOME / '.config/kurgu-sistemi/modeller.env' and path.read_bytes() != (ROOT / 'config/modeller.ornek.env').read_bytes()):
            remove(path, 'file')
    if model.exists() and model.read_bytes() != (ROOT / 'config/modeller.ornek.env').read_bytes() and model not in owned:
        remove(model, 'file')
    for path, replacement in old_links.items():
        if replacement.exists() and not path.exists() and not path.is_symlink():
            print(f'TEMİZLİK yenile: {path} → {replacement}')
            if not args.dry:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.symlink_to(replacement)
    for root in old:
        remove(root, 'clone')
    settings = HOME / '.claude/settings.json'
    if settings.exists():
        data = json.loads(settings.read_text())
        changed = False
        if isinstance(data, dict):
            for event, groups in list((data.get('hooks') or {}).items()):
                kept = []
                for group in groups:
                    entries = []
                    for entry in group.get('hooks', []):
                        command = entry.get('command', '')
                        owned_command = 'kurgu-guncelle' in command or any(str(root) in command for root in old)
                        if owned_command:
                            changed = True
                            print(f'TEMİZLİK kanca: {event}: {command}')
                        else:
                            entries.append(entry)
                    if entries:
                        kept.append(dict(group, hooks=entries))
                if kept:
                    data['hooks'][event] = kept
                else:
                    data['hooks'].pop(event, None)
            if not data.get('hooks'):
                data.pop('hooks', None)
        if changed and not args.dry:
            backup = BACKUP / settings.relative_to(HOME)
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(settings, backup)
            settings.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    claude = HOME / '.claude/CLAUDE.md'
    if claude.exists() and 'kurgu' in claude.read_text().lower() and '<!-- kurgu-sistemi:basla -->' not in claude.read_text():
        print(f'ELLE BAKILMALI: {claude} (işaretsiz kurgu kuralı)')
    if not args.dry and BACKUPS.exists():
        for path in BACKUPS.iterdir():
            try:
                stamp = dt.datetime.strptime(path.name, '%Y%m%d-%H%M%S')
            except ValueError:
                continue
            if (NOW - stamp).days > 30 and path.is_dir():
                shutil.rmtree(path)
    size = sum(p.stat().st_size for p in BACKUP.rglob('*') if p.is_file()) if BACKUP.exists() else 0
    print(f'TEMİZLİK ÖZETİ: {counts}; yedek={BACKUP}; boyut={size} bayt; modeller korundu')


if __name__ == '__main__':
    main()
