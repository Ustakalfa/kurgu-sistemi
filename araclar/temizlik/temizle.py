#!/usr/bin/env python3
"""SAM 2.1 maskeleme, sabit kamera referansı ve LaMa/OpenCV video temizleme."""
import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np
import torch

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent
MODEL = ROOT / 'modeller/lama_fp32.onnx'
SAM = BASE / 'sam2-modeller/sam2.1_hiera_small.pt'


def parse():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('video', type=Path)
    p.add_argument('cikti', type=Path)
    p.add_argument('--nokta', required=True, help='kare,x,y (0 tabanlı kare)')
    p.add_argument('--kutu', help='x1,y1,x2,y2')
    p.add_argument('--yontem', choices=['lama', 'opencv'], default='lama')
    p.add_argument('--cihaz', choices=['auto','cpu','mps'], default='auto', help='SAM çalıştırma aygıtı')
    p.add_argument('--lama-boyut', type=int, default=512, help='LaMa kırpım uzun kenar sınırı')
    p.add_argument('--analiz', type=int, default=640, help='SAM uzun kenar sınırı')
    p.add_argument('--maske-kaydet', action='store_true', help='Her karenin maskesini çıktı yanındaki maske/ dizinine kaydet')
    p.add_argument('--genislet', type=int, default=12, help='Maske genişletme, özgün piksel')
    p.add_argument('--aski-uzat', type=int, default=45, help='Maskenin üst orta kısmını yukarı uzat, piksel')
    p.add_argument('--referans', action=argparse.BooleanOptionalAction, default=True)
    p.add_argument('--zamansal', type=float, default=.25)
    a = p.parse_args()
    a.nokta = tuple(map(int, a.nokta.split(',')))
    if len(a.nokta) != 3: p.error('--nokta kare,x,y olmalı')
    if a.kutu:
        a.kutu = tuple(map(int, a.kutu.split(',')))
        if len(a.kutu) != 4: p.error('--kutu x1,y1,x2,y2 olmalı')
    if not a.video.is_file(): p.error('Video bulunamadı')
    if a.analiz < 16 or a.genislet < 0 or a.aski_uzat < 0: p.error('--analiz en az 16, genişletmeler en az 0 olmalı')
    if not SAM.is_file(): p.error('SAM modeli bulunamadı')
    if a.yontem == 'lama' and not MODEL.is_file(): p.error(f'LaMa modeli bulunamadı: {MODEL}')
    return a


def lama_session():
    import onnxruntime as ort
    return ort.InferenceSession(str(MODEL), providers=['CPUExecutionProvider'])


def lama_fill(session, image, mask, limit):
    h, w = image.shape[:2]
    if session.get_inputs()[0].shape[-2:] == [512, 512]: limit = min(limit, 512)
    # Girdi boyutları 8 katı olmalı; tam kare yerine nesne çevresi işlenir.
    ys, xs = np.where(mask > 0)
    if not len(xs): return image
    pad = max(96, int(max(xs.max()-xs.min(), ys.max()-ys.min())*.75))
    x0, x1 = max(0, xs.min()-pad), min(w, xs.max()+pad+1)
    y0, y1 = max(0, ys.min()-pad), min(h, ys.max()+pad+1)
    crop = image[y0:y1,x0:x1]
    cm = mask[y0:y1,x0:x1]
    ch, cw = crop.shape[:2]
    if max(ch,cw)>limit:
        ratio=limit/max(ch,cw)
        crop=cv2.resize(crop,(max(8,round(cw*ratio)),max(8,round(ch*ratio))),interpolation=cv2.INTER_AREA)
        cm=cv2.resize(cm,(crop.shape[1],crop.shape[0]),interpolation=cv2.INTER_NEAREST)
    ch2,cw2=crop.shape[:2]
    fixed = session.get_inputs()[0].shape[-2:] == [512, 512]
    nw, nh = (512, 512) if fixed else (max(32, (cw2+31)//32*32), max(32, (ch2+31)//32*32))
    rgb = cv2.cvtColor(cv2.copyMakeBorder(crop,0,nh-ch2,0,nw-cw2,cv2.BORDER_REFLECT_101), cv2.COLOR_BGR2RGB)
    mm = cv2.copyMakeBorder(cm,0,nh-ch2,0,nw-cw2,cv2.BORDER_CONSTANT)
    inp = np.transpose(rgb.astype(np.float32)/255, (2,0,1))[None]
    m = (mm.astype(np.float32)/255)[None,None]
    inp *= (1-m)  # Model kartı: maskeli RGB alanı sıfır; maske 1=doldur.
    inputs = session.get_inputs()
    feed = {inputs[0].name: np.concatenate([inp,m],axis=1)} if len(inputs)==1 else {inputs[0].name:inp, inputs[1].name:m}
    out = session.run(None, feed)[0]
    if not np.isfinite(out).all(): raise RuntimeError('LaMa çıktısında sonlu olmayan değer var')
    # Carve FP32 çıktısı 0–255; eski birleşik girişli int8 çıktı 0–1.
    out = np.transpose(out[0],(1,2,0))
    out = np.rint(np.clip(out if len(inputs)==2 else out*255,0,255)).astype(np.uint8)
    patch = cv2.cvtColor(out[:ch2,:cw2],cv2.COLOR_RGB2BGR)
    if (ch2,cw2)!=(ch,cw): patch=cv2.resize(patch,(cw,ch),interpolation=cv2.INTER_CUBIC); cm=cv2.resize(cm,(cw,ch),interpolation=cv2.INTER_NEAREST)
    result = image.copy()
    result[y0:y1,x0:x1][cm>0] = patch[cm>0]
    return result


def main():
    a = parse()
    device = ('mps' if torch.backends.mps.is_available() else 'cpu') if a.cihaz=='auto' else a.cihaz
    if device=='mps' and not torch.backends.mps.is_available(): raise RuntimeError('MPS kullanılamıyor')
    cap = cv2.VideoCapture(str(a.video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    width, height = int(cap.get(3)), int(cap.get(4))
    frames=[]
    while True:
        ok, frame=cap.read()
        if not ok: break
        frames.append(frame)
    cap.release()
    if not frames: raise RuntimeError('Boş video')
    fi,x,y=a.nokta
    if not (0<=fi<len(frames) and 0<=x<width and 0<=y<height): raise ValueError('Nokta sınır dışında')
    x0,y0,x1,y1=0,0,width,height
    if a.kutu:
        bx0,by0,bx1,by1=a.kutu
        if not (0<=bx0<bx1<=width and 0<=by0<by1<=height and bx0<=x<bx1 and by0<=y<by1):
            raise ValueError('Kutu veya nokta sınır dışında')
        cx,cy=(bx0+bx1)/2,(by0+by1)/2
        side=max(bx1-bx0,by1-by0)*5
        x0=max(0,int(cx-side/2)); x1=min(width,int(cx+side/2))
        y0=max(0,int(cy-side/2)); y1=min(height,int(cy+side/2))
    rw,rh=x1-x0,y1-y0
    scale=min(1.,a.analiz/max(rw,rh))
    sw,sh=max(16,round(rw*scale)),max(16,round(rh*scale))
    sx,sy=sw/rw,sh/rh
    print(f'{len(frames)} kare; {width}x{height}; SAM kırpımı ({x0},{y0})-({x1},{y1}) → {sw}x{sh}; {device}',flush=True)
    from sam2.build_sam import build_sam2_video_predictor
    with tempfile.TemporaryDirectory(prefix='temizlik-') as tmp:
        for i,frame in enumerate(frames): cv2.imwrite(f'{tmp}/{i:05d}.jpg',cv2.resize(frame[y0:y1,x0:x1],(sw,sh)),[cv2.IMWRITE_JPEG_QUALITY,95])
        predictor=build_sam2_video_predictor('configs/sam2.1/sam2.1_hiera_s.yaml',str(SAM),device=device)
        state=predictor.init_state(tmp,offload_video_to_cpu=True,offload_state_to_cpu=True)
        box=np.array([(a.kutu[0]-x0)*sx,(a.kutu[1]-y0)*sy,(a.kutu[2]-x0)*sx,(a.kutu[3]-y0)*sy],dtype=np.float32) if a.kutu else None
        points=np.array([[(x-x0)*sx,(y-y0)*sy]],dtype=np.float32)
        predictor.add_new_points_or_box(state,fi,1,points=points,labels=np.array([1],dtype=np.int32),box=box)
        masks=[None]*len(frames)
        def gather(reverse):
            for idx,ids,logits in predictor.propagate_in_video(state,start_frame_idx=fi,reverse=reverse):
                if 1 in ids:
                    small=(logits[ids.index(1),0].cpu().numpy()>0).astype(np.uint8)*255
                    masks[idx]=np.zeros((height,width),np.uint8)
                    masks[idx][y0:y1,x0:x1]=cv2.resize(small,(rw,rh),interpolation=cv2.INTER_NEAREST)
        gather(False)
        if fi: gather(True)
        del predictor,state
    kernel=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*a.genislet+1,2*a.genislet+1))
    empty=[i for i,m in enumerate(masks) if m is None or not np.any(m)]
    if empty: raise RuntimeError(f'SAM boş maske üretti; kareler: {empty}. Nokta/kutuyu kontrol edin.')
    if a.aski_uzat:
        for m in masks:
            bx,by,bw,bh=cv2.boundingRect(m)
            cx=bx+bw//2; half=max(5,bw//9)
            cv2.rectangle(m,(max(0,cx-half),max(0,by-a.aski_uzat)),
                          (min(width-1,cx+half),min(height-1,by+max(1,bh//8))),255,-1)
    masks=[cv2.dilate(m,kernel) for m in masks]
    if a.maske_kaydet:
        mask_dir=a.cikti.parent/'maske'
        mask_dir.mkdir(parents=True,exist_ok=True)
        for i,m in enumerate(masks):
            if not cv2.imwrite(str(mask_dir/f'{i:05d}.png'),m): raise RuntimeError('Maske yazılamadı')
    # Yalnız durağan kamera için referans; örneklenen karelerin maskesiz piksellerinin medyanı.
    reference=None
    if a.referans:
        ids=np.linspace(0,len(frames)-1,min(len(frames),31),dtype=int)
        samples=np.stack([np.where(masks[i][...,None]>0,np.nan,cv2.resize(frames[i],(width,height)).astype(np.float32)) for i in ids])
        with np.errstate(all='ignore'): reference=np.nanmedian(samples,axis=0)
        del samples
    session=lama_session() if a.yontem=='lama' else None
    a.cikti.parent.mkdir(parents=True,exist_ok=True)
    raw=Path(tempfile.mktemp(suffix='.mp4',prefix='temizlik-',dir=str(a.cikti.parent)))
    writer=cv2.VideoWriter(str(raw),cv2.VideoWriter_fourcc(*'mp4v'),fps,(width,height))
    if not writer.isOpened(): raise RuntimeError('Video yazıcısı açılamadı')
    prev=None
    for i,(frame,mask) in enumerate(zip(frames,masks)):
        print(f'{i+1}/{len(frames)} maske={cv2.countNonZero(mask)} piksel',flush=True)
        filled=frame.copy()
        missing=mask.copy()
        if reference is not None:
            valid=np.isfinite(reference[...,0]) & (mask>0)
            filled[valid]=reference[valid].astype(np.uint8)
            missing[valid]=0
        if missing.any():
            filled=lama_fill(session,filled,missing,a.lama_boyut) if session else cv2.inpaint(filled,missing,5,cv2.INPAINT_TELEA)
        if prev is not None and a.zamansal>0:
            blend=cv2.addWeighted(filled,1-a.zamansal,prev,a.zamansal,0)
            filled[mask>0]=blend[mask>0]
        # Sadece maske pikselleri özgün kareye yapıştırılır.
        output=frame.copy(); output[mask>0]=filled[mask>0]
        writer.write(output);prev=output
    writer.release()
    cmd=['ffmpeg','-y','-loglevel','error','-i',str(raw),'-i',str(a.video),'-map','0:v:0','-map','1:a?','-c:v','libx264','-preset','fast','-crf','18','-c:a','copy','-shortest',str(a.cikti)]
    subprocess.run(cmd,check=True)
    raw.unlink()
    print(f'Bitti: {a.cikti}',flush=True)

if __name__=='__main__': main()
