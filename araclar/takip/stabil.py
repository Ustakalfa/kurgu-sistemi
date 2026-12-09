#!/usr/bin/env python3
"""Özellik tabanlı, iki geçişli ProRes video sabitleyici."""
import argparse
import json
import math
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

import cv2
import numpy as np


def probe(path):
    p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                        '-show_entries', 'stream=width,height,avg_frame_rate,nb_frames',
                        '-of', 'json', str(path)], capture_output=True, text=True, check=True)
    s = json.loads(p.stdout)['streams'][0]
    return int(s['width']), int(s['height']), s['avg_frame_rate']


def reader(path):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-i', str(path), '-map', '0:v:0',
                             '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-'],
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=1024*1024)


def frames(proc, width, height):
    size = width * height * 6
    while True:
        data = bytearray(size)
        view = memoryview(data)
        pos = 0
        while pos < size:
            n = proc.stdout.readinto(view[pos:])
            if not n:
                if pos:
                    raise RuntimeError('Eksik video karesi')
                return
            pos += n
        yield np.frombuffer(data, dtype='<u2').reshape(height, width, 3)


def gray(frame, width):
    h, w = frame.shape[:2]
    small = cv2.resize(frame, (width, round(h*width/w)), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor((small >> 8).astype(np.uint8), cv2.COLOR_RGB2GRAY)


def motion(prev, current, fallback):
    pts = cv2.goodFeaturesToTrack(prev, maxCorners=400, qualityLevel=0.01, minDistance=20)
    if pts is None or len(pts) < 8:
        return fallback.copy()
    nxt, ok, _ = cv2.calcOpticalFlowPyrLK(prev, current, pts, None)
    if nxt is None or ok is None:
        return fallback.copy()
    valid = ok.ravel() == 1
    if valid.sum() < 8:
        return fallback.copy()
    mat, inliers = cv2.estimateAffinePartial2D(pts[valid], nxt[valid], method=cv2.RANSAC)
    if mat is None or inliers is None or inliers.sum() < 6:
        return fallback.copy()
    return np.array([mat[0, 2], mat[1, 2], math.atan2(mat[1, 0], mat[0, 0])], dtype=np.float64)


def smooth(path, radius):
    if radius == 0 or len(path) < 2:
        return path.copy()
    # symmetric yansıtma, uç kareyi iki kez saymaz
    padded = np.pad(path, ((radius, radius), (0, 0)), mode='reflect')
    sums = np.vstack((np.zeros((1, 3)), np.cumsum(padded, axis=0)))
    return (sums[2*radius+1:] - sums[:-(2*radius+1)]) / (2*radius+1)


def metrics_update(state, frame):
    g = gray(frame, min(540, frame.shape[1]))
    if state['prev'] is not None:
        state['diff'].append(float(cv2.absdiff(g, state['prev']).mean()))
        state['steps'].append(motion(state['prev'], g, state['last']))
        state['last'] = state['steps'][-1]
    state['prev'] = g


def metric_state():
    return {'prev': None, 'diff': [], 'steps': [], 'last': np.zeros(3)}


def metric_result(state):
    if not state['steps']:
        return 0.0, 0.0
    track = np.cumsum(np.vstack((np.zeros(3), state['steps'])), axis=0)
    return float(np.mean(state['diff'])), float(np.linalg.norm(np.std(track[:, :2], axis=0)))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('girdi', type=Path)
    ap.add_argument('cikti', type=Path)
    ap.add_argument('--yaricap', type=int, default=30)
    ap.add_argument('--kirpma', type=float, default=1.08)
    ap.add_argument('--analiz', type=int, default=960)
    a = ap.parse_args()
    if a.yaricap < 0 or a.kirpma < 1 or a.analiz < 32:
        ap.error('yaricap >= 0, kirpma >= 1, analiz >= 32 olmalı')
    if a.girdi.resolve() == a.cikti.resolve():
        ap.error('Girdi ve çıktı ayrı dosyalar olmalı')
    t0 = time.monotonic()
    w, h, fps = probe(a.girdi)
    aw = min(w, a.analiz)
    proc = reader(a.girdi)
    steps = []
    previous = None
    last = np.zeros(3)
    for frame in frames(proc, w, h):
        g = gray(frame, aw)
        if previous is not None:
            last = motion(previous, g, last)
            steps.append(last)
        previous = g
    if proc.wait() != 0:
        raise RuntimeError('FFmpeg girdi okuma başarısız')
    if previous is None:
        raise RuntimeError('Video boş')
    path = np.cumsum(np.vstack((np.zeros(3), steps)), axis=0)
    correction = smooth(path, a.yaricap) - path
    # Düzeltme, özgün kareden hedef kareye dönüşüm olarak uygulanır.
    encoder = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo',
                                '-pix_fmt', 'rgb48le', '-s', f'{w}x{h}', '-r', fps,
                                '-i', '-', '-c:v', 'prores_ks', '-profile:v', '3',
                                '-pix_fmt', 'yuv422p10le', str(a.cikti)],
                               stdin=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=1024*1024)
    proc = reader(a.girdi)
    src_metric, dst_metric = metric_state(), metric_state()
    cx, cy = (w-1)/2, (h-1)/2
    zoom = np.array([[a.kirpma, 0, (1-a.kirpma)*cx],
                     [0, a.kirpma, (1-a.kirpma)*cy], [0, 0, 1]], dtype=np.float64)
    try:
        for i, frame in enumerate(frames(proc, w, h)):
            metrics_update(src_metric, frame)
            dx, dy, da = correction[i]
            c, s = math.cos(da), math.sin(da)
            transform = np.array([[c, -s, dx*w/aw], [s, c, dy*w/aw], [0, 0, 1]])
            matrix = (zoom @ transform)[:2].astype(np.float32)
            output = cv2.warpAffine(frame, matrix, (w, h), flags=cv2.INTER_LINEAR,
                                    borderMode=cv2.BORDER_CONSTANT)
            metrics_update(dst_metric, output)
            encoder.stdin.write(output.tobytes())
    except BrokenPipeError:
        encoder.stdin.close()
        err = encoder.stderr.read().decode(errors='replace')
        encoder.wait()
        proc.terminate()
        proc.stdout.close()
        proc.wait()
        raise RuntimeError('FFmpeg kodlayıcı pipe kapattı: ' + err[-2000:]) from None
    finally:
        if not encoder.stdin.closed:
            encoder.stdin.close()
    err = encoder.stderr.read().decode(errors='replace')
    if proc.wait() != 0 or encoder.wait() != 0:
        raise RuntimeError('FFmpeg başarısız: ' + err[-2000:])
    source_diff, source_std = metric_result(src_metric)
    result_diff, result_std = metric_result(dst_metric)
    print(f'Girdi: gri fark ortalaması {source_diff:.3f}; yörünge std {source_std:.3f} px')
    print(f'Çıktı: gri fark ortalaması {result_diff:.3f}; yörünge std {result_std:.3f} px')
    print(f'Süre: {time.monotonic()-t0:.1f} sn; kare: {len(correction)}; fps: {Fraction(fps)}')


if __name__ == '__main__':
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f'Hata: {exc}', file=sys.stderr)
        sys.exit(1)
