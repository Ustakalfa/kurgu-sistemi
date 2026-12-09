#!/usr/bin/env python3
"""Depth Anything V2 Small ile tek görselden dikey 2.5D video."""
import argparse
import os
import subprocess
import time
from pathlib import Path

os.environ['HF_HUB_DISABLE_XET'] = '1'
import cv2
import numpy as np
import torch
from PIL import Image, ImageOps
from transformers import AutoImageProcessor, AutoModelForDepthEstimation

MODEL = 'depth-anything/Depth-Anything-V2-Small-hf'

def main():
    p = argparse.ArgumentParser()
    p.add_argument('girdi', type=Path)
    p.add_argument('--cikti', type=Path, default=Path('test/push.mov'))
    p.add_argument('--derinlik', type=Path, default=Path('test/derinlik.png'))
    p.add_argument('--hareket', choices=['push', 'pan', 'orbit'], default='push')
    p.add_argument('--sure', type=float, default=5)
    p.add_argument('--fps', type=int, default=30)
    p.add_argument('--guc', type=float, default=0.35)
    p.add_argument('--genlik', type=float, default=1.0)
    p.add_argument('--codec', choices=['h264', 'prores'], default='h264')
    p.add_argument('--isleme-genisligi', type=int, default=720)
    p.add_argument('--derinlik-video', type=Path,
                   help='Bükülmüş gri tonlamalı derinlik videosu (ProRes 422 HQ)')
    p.add_argument('--on-plan', type=Path,
                   help='Alfalı ön plan videosu (ProRes 4444)')
    p.add_argument('--esik', type=float, default=.6,
                   help='Ön plan derinlik eşiği (varsayılan: 0.6)')
    a = p.parse_args()
    if not a.girdi.is_file() or a.girdi.suffix.lower() not in ('.png','.jpg','.jpeg'):
        p.error('Girdi mevcut bir PNG/JPG olmalı')
    if (a.sure <= 0 or a.fps <= 0 or not 0 <= a.guc <= 1 or not 0.1 <= a.genlik <= 4
            or a.isleme_genisligi < 360 or not 0 <= a.esik <= 1):
        p.error('Süre/fps pozitif, güç ve eşik 0-1, genlik 0.1-4, işleme genişliği en az 360 olmalı')
    a.cikti.parent.mkdir(parents=True, exist_ok=True)
    a.derinlik.parent.mkdir(parents=True, exist_ok=True)
    for yol in (a.derinlik_video, a.on_plan):
        if yol:
            yol.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    pil = ImageOps.exif_transpose(Image.open(a.girdi)).convert('RGB')
    device = 'mps' if torch.backends.mps.is_available() else 'cpu'
    print(f'Model: {MODEL}; aygıt: {device}', flush=True)
    processor = AutoImageProcessor.from_pretrained(MODEL)
    model = AutoModelForDepthEstimation.from_pretrained(MODEL).to(device).eval()
    inputs = processor(images=pil, return_tensors='pt').to(device)
    with torch.inference_mode():
        pred = model(**inputs).predicted_depth
    depth = torch.nn.functional.interpolate(pred.unsqueeze(1), size=(pil.height,pil.width), mode='bicubic', align_corners=False)[0,0].float().cpu().numpy()
    lo, hi = np.percentile(depth, [2,98])
    depth = np.clip((depth-lo)/max(hi-lo,1e-6),0,1).astype(np.float32)
    depth = cv2.GaussianBlur(depth,(0,0),2)
    cv2.imwrite(str(a.derinlik), np.uint8(depth*255))
    print(f'Derinlik süresi: {time.perf_counter()-t0:.1f} sn', flush=True)
    w = a.isleme_genisligi
    h = round(w*16/9)
    # Dikey merkezi kırpma; görüntüyü esnetmeden kadrajı doldurur.
    target = 9/16
    iw, ih = pil.size
    if iw/ih > target:
        nw = int(ih*target); x=(iw-nw)//2; box=(x,0,x+nw,ih)
    else:
        nh = int(iw/target); y=(ih-nh)//2; box=(0,y,iw,y+nh)
    rgb = np.asarray(pil.crop(box).resize((w,h),Image.Resampling.LANCZOS))
    dep = cv2.resize(depth[box[1]:box[3],box[0]:box[2]],(w,h),interpolation=cv2.INTER_AREA)
    dep = cv2.GaussianBlur(dep,(0,0),1.2)
    # Her derinlik bandının örtülmüş arka planını bir kez doldur.
    bands=[]
    for low, high in [(0,.25),(.25,.5),(.5,.75),(.75,1.01)]:
        mask=np.uint8((dep>=low)&(dep<high))*255
        mask=cv2.dilate(mask,np.ones((5,5),np.uint8),iterations=1)
        mask=cv2.GaussianBlur(mask,(0,0),.7)
        holes=cv2.bitwise_not(np.uint8(mask>8)*255)
        filled=cv2.inpaint(rgb,holes,5,cv2.INPAINT_TELEA)
        bands.append((filled,mask,(low+high)/2))
    xs,ys=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    frames=max(1,round(a.sure*a.fps))
    if a.codec=='prores':
        enc=['-c:v','prores_ks','-profile:v','3','-pix_fmt','yuv422p10le']
    else:
        enc=['-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart']
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w}x{h}','-framerate',str(a.fps),'-i','-', '-vf','scale=2160:3840:flags=lanczos',*enc,str(a.cikti)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    depth_proc = None
    foreground_proc = None
    if a.derinlik_video:
        depth_cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo',
                   '-pixel_format','gray','-video_size',f'{w}x{h}',
                   '-framerate',str(a.fps),'-i','-',
                   '-vf','scale=2160:3840:flags=lanczos',
                   '-c:v','prores_ks','-profile:v','3','-pix_fmt','yuv422p10le',
                   str(a.derinlik_video)]
        depth_proc=subprocess.Popen(depth_cmd,stdin=subprocess.PIPE)
    if a.on_plan:
        foreground_cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo',
                        '-pixel_format','rgba','-video_size',f'{w}x{h}',
                        '-framerate',str(a.fps),'-i','-',
                        '-vf','scale=2160:3840:flags=lanczos',
                        '-c:v','prores_ks','-profile:v','4','-pix_fmt','yuva444p12le',
                        str(a.on_plan)]
        foreground_proc=subprocess.Popen(foreground_cmd,stdin=subprocess.PIPE)
    try:
        for i in range(frames):
            t=i/max(frames-1,1)
            # Yakın katmanlar daha çok yer değiştirir; kamera hareketi yumuşak başlar/biter.
            e=t*t*(3-2*t)
            out=None
            warped_depth=None
            for band_index,(filled,mask,z) in enumerate(bands):
                strength=a.guc*(.2+.8*z)
                g=a.genlik
                if a.hareket=='push':
                    zoom=1+0.30*strength*g*e; dx=60*strength*g*e; dy=-35*strength*g*e
                elif a.hareket=='pan':
                    zoom=1.10+0.03*strength*g*e; dx=150*strength*g*(e-.5); dy=0
                else:
                    zoom=1.12+0.10*strength*g*np.sin(np.pi*e); dx=140*strength*g*np.sin(np.pi*(e-.5)); dy=-20*strength*g*np.sin(np.pi*e)
                mx=np.asarray((xs-w/2)/zoom+w/2-dx,dtype=np.float32)
                my=np.asarray((ys-h/2)/zoom+h/2-dy,dtype=np.float32)
                layer=cv2.remap(filled,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
                depth_layer=None
                if warped_depth is not None or depth_proc or foreground_proc:
                    depth_layer=cv2.remap(dep,mx,my,cv2.INTER_LINEAR,
                                          borderMode=cv2.BORDER_REFLECT)
                if band_index == 0:
                    # En uzak katman arka planı tamamen kaplar; alfa boşlukları siyah olmaz.
                    out=layer.astype(np.float32)
                    if depth_layer is not None:
                        warped_depth=depth_layer
                alpha=cv2.remap(mask,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)/255.
                alpha=cv2.GaussianBlur(alpha,(0,0),.6)
                alpha3=alpha[:,:,None]
                out=out*(1-alpha3)+layer*alpha3
                if warped_depth is not None:
                    warped_depth=warped_depth*(1-alpha)+depth_layer*alpha
            proc.stdin.write(np.uint8(np.clip(out,0,255)).tobytes())
            if depth_proc:
                # Derinlik değeri arttıkça (yakınlaştıkça) beyaza gider.
                depth_proc.stdin.write(np.uint8(np.clip(warped_depth*255,0,255)).tobytes())
            if foreground_proc:
                mask=np.uint8(warped_depth >= a.esik)*255
                # Eşik sınırını içeri alıp yumuşatmak, öndeki nesne çevresinde hale bırakmaz.
                mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
                mask=cv2.erode(mask,np.ones((5,5),np.uint8),iterations=1)
                mask=cv2.GaussianBlur(mask,(0,0),3)
                rgba=np.dstack((np.uint8(np.clip(out,0,255)),mask))
                foreground_proc.stdin.write(rgba.tobytes())
            if (i+1)%30==0: print(f'Kare {i+1}/{frames}',flush=True)
    except BrokenPipeError:
        raise RuntimeError('ffmpeg erken kapandı')
    finally:
        proc.stdin.close()
        if depth_proc:
            depth_proc.stdin.close()
        if foreground_proc:
            foreground_proc.stdin.close()
    processes=[('ana video',proc),('derinlik video',depth_proc),('ön plan video',foreground_proc)]
    for ad, process in processes:
        if process and process.wait()!=0:
            raise RuntimeError(f'{ad} ffmpeg çıkış kodu {process.returncode}')
    print(f'Toplam süre: {time.perf_counter()-t0:.1f} sn; çıktı: {a.cikti}',flush=True)
if __name__=='__main__': main()
