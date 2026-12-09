#!/usr/bin/env python3
"""BootsTAPIR ile videoda nokta takibi; koordinatlar özgün video piksellerindedir."""
import argparse
import csv
import json
import os
from pathlib import Path
import time
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent / "tapnet"))

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from tapnet.torch import tapir_model


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('video', type=Path)
    ap.add_argument('noktalar', nargs='?', type=Path, help='[{"kare":0,"x":100,"y":100}] JSON')
    ap.add_argument('--nokta', action='append', default=[], help='kare,x,y; tekrarlanabilir')
    ap.add_argument('--cozunurluk', type=int, choices=(256, 512), default=256)
    ap.add_argument('--cikti', type=Path, default=Path('test'))
    ap.add_argument('--checkpoint', type=Path, default=Path(__file__).resolve().parent / 'tapnet/bootstapir_checkpoint_v2.pt')
    args = ap.parse_args()
    t0 = time.monotonic()
    points = json.loads(args.noktalar.read_text()) if args.noktalar else []
    points += [dict(zip(('kare', 'x', 'y'), map(float, p.split(',')))) for p in args.nokta]
    if not points:
        ap.error('JSON veya en az bir --nokta gerekli')
    if not args.checkpoint.is_file():
        ap.error(f'Checkpoint bulunamadı: {args.checkpoint}')
    cap = cv2.VideoCapture(str(args.video))
    if not cap.isOpened():
        ap.error(f'Video açılamadı: {args.video}')
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    size = args.cozunurluk
    frames = []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frames.append(cv2.cvtColor(cv2.resize(frame, (size, size)), cv2.COLOR_BGR2RGB))
    cap.release()
    if not frames:
        ap.error('Videoda kare yok')
    query = []
    for p in points:
        t, x, y = int(p['kare']), float(p['x']), float(p['y'])
        if not (0 <= t < len(frames) and 0 <= x < width and 0 <= y < height):
            ap.error(f'Nokta sınır dışında: {p}')
        query.append([t, y * size / height, x * size / width])
    device = torch.device('mps' if torch.backends.mps.is_available() else 'cpu')
    print(f'Aygıt: {device}; kare: {len(frames)}; analiz: {size}x{size}', flush=True)
    model = tapir_model.TAPIR(pyramid_level=1)
    model.load_state_dict(torch.load(args.checkpoint, map_location='cpu', weights_only=True))
    model = model.to(device).eval()
    video = torch.from_numpy(np.stack(frames)).to(device).float().div_(255).mul_(2).sub_(1)[None]
    queries = torch.tensor(query, dtype=torch.float32, device=device)[None]
    with torch.inference_mode():
        output = model(video, queries)
        tracks = output['tracks'][0].cpu().numpy()
        visible = ((1 - torch.sigmoid(output['occlusion'][0])) *
                   (1 - torch.sigmoid(output['expected_dist'][0])) > 0.5).cpu().numpy()
    # TAPIR çıktısı [nokta, kare, x/y].
    tracks[..., 0] *= width / size
    tracks[..., 1] *= height / size
    args.cikti.mkdir(parents=True, exist_ok=True)
    records = []
    for pidx in range(len(query)):
        for fidx in range(len(frames)):
            records.append({'nokta': pidx, 'kare': fidx, 'x': float(tracks[pidx, fidx, 0]),
                            'y': float(tracks[pidx, fidx, 1]), 'gorunur': bool(visible[pidx, fidx])})
    (args.cikti / 'takip.json').write_text(json.dumps(records, ensure_ascii=False, indent=2))
    with (args.cikti / 'takip.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=('nokta', 'kare', 'x', 'y', 'gorunur'))
        writer.writeheader()
        writer.writerows(records)
    cap = cv2.VideoCapture(str(args.video))
    out = cv2.VideoWriter(str(args.cikti / 'onizleme.mp4'), cv2.VideoWriter_fourcc(*'mp4v'), fps, (width, height))
    if not out.isOpened():
        raise RuntimeError('Önizleme yazıcısı açılamadı')
    for fidx in range(len(frames)):
        ok, frame = cap.read()
        if not ok:
            break
        for pidx in range(len(query)):
            x, y = tracks[pidx, fidx]
            color = (0, 255, 0) if visible[pidx, fidx] else (0, 0, 255)
            cv2.circle(frame, (round(float(x)), round(float(y))), 9, color, 2)
            cv2.putText(frame, str(pidx), (round(float(x)) + 10, round(float(y))), cv2.FONT_HERSHEY_SIMPLEX, .7, color, 2)
        out.write(frame)
    cap.release()
    out.release()
    print(f'Bitti: {time.monotonic()-t0:.1f} sn; {args.cikti}', flush=True)


if __name__ == '__main__':
    main()
