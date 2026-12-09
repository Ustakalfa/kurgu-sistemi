import argparse
import os
import subprocess
import tempfile
import warnings
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent
os.environ['HF_HUB_DISABLE_XET'] = '1'
os.environ.setdefault('HF_HOME',str(ROOT/'models'/'huggingface'))
os.environ['U2NET_HOME'] = str(ROOT / 'models' / 'rembg')


def cutout(source, target):
    from rembg import new_session, remove
    session = new_session('birefnet-general', providers=['CPUExecutionProvider'])
    with Image.open(source) as im:
        remove(im.convert('RGB'), session=session).save(target)


def scene(prompt, output, width, height):
    exe = Path.home() / '.local/share/uv/tools/mflux/bin/mflux-generate-z-image-turbo'
    subprocess.run([str(exe), '--model', 'mflux-community/z-image-turbo-mflux-q8',
                    '--prompt', prompt, '--width', str(width), '--height', str(height),
                    '--output', str(output)], check=True, env=os.environ.copy())


def fit(im, size):
    w, h = im.size
    scale = max(size[0] / w, size[1] / h)
    im = im.resize((round(w * scale), round(h * scale)), Image.Resampling.LANCZOS)
    x, y = (im.width-size[0])//2, (im.height-size[1])//2
    return im.crop((x, y, x+size[0], y+size[1]))


def fit_exterior(im, size):
    """Keep the full street and roof; extend only the sky-side canvas."""
    w, h = im.size
    scale = min(size[0] / w, size[1] / h)
    im = im.resize((round(w*scale), round(h*scale)), Image.Resampling.LANCZOS)
    canvas = Image.new('RGB', size)
    x = (size[0]-im.width)//2
    y = size[1]-im.height
    canvas.paste(im, (x,y))
    # Edge pixels give the sky detector a plausible continuation above the photo.
    if y:
        strip = im.crop((0,0,im.width,1)).resize((im.width,y))
        canvas.paste(strip,(x,0))
    if x:
        # A soft background extension avoids turning cars and buildings into stripes.
        backdrop=im.resize(size,Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(45))
        canvas.paste(backdrop.crop((0,0,x,size[1])),(0,0))
        right=size[0]-x-im.width
        canvas.paste(backdrop.crop((size[0]-right,0,size[0],size[1])),(x+im.width,0))
    return canvas


def final_size(im, oran):
    if oran:
        return {'9:16': (2160, 3840), '16:9': (3840, 2160), '1:1': (2160, 2160),
                '4:5': (2160, 2700)}[oran]
    w, h = im.size
    if abs(w/h-1) < .12:
        return (2160, 2160)
    return (3840, 2160) if w > h else (2160, 3840)


def color_match(rgb, bg, strength):
    if strength <= 0:
        return rgb
    lab = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    target = cv2.cvtColor(bg.astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    for c in (1, 2):
        lab[..., c] += (target[..., c].mean()-lab[..., c].mean()) * strength * .42
    lab[..., 0] += (target[..., 0].mean()-lab[..., 0].mean()) * strength * .12
    return cv2.cvtColor(np.uint8(np.clip(lab, 0, 255)), cv2.COLOR_LAB2RGB).astype(np.float32)


def place(fg_path, bg_path, size, match=.35, reflection=.25):
    bg = np.array(fit(Image.open(bg_path).convert('RGB'), size), dtype=np.uint8)
    fg = Image.open(fg_path).convert('RGBA')
    box = fg.getchannel('A').getbbox()
    if not box:
        raise ValueError('Konu maskesi boş')
    fg = fg.crop(box)
    scale = min(size[0]*.61/fg.width, size[1]*.61/fg.height)
    if scale > 1:
        warnings.warn(f'Küçük kaynak ({fg.width}x{fg.height}) büyütülmedi; konu karede küçük kalabilir.', stacklevel=2)
    scale = min(1, scale)
    fg = fg.resize((max(1,round(fg.width*scale)), max(1,round(fg.height*scale))), Image.Resampling.LANCZOS)
    rgba = np.asarray(fg)
    alpha = rgba[..., 3].astype(np.float32)/255
    x = (size[0]-fg.width)//2
    # The lowest substantial alpha row, ignoring isolated mask noise, defines contact.
    rows = (alpha > .75).sum(axis=1)
    bottom = int(np.where(rows > max(2, fg.width*.005))[0][-1]) if np.any(rows > max(2, fg.width*.005)) else fg.height-1
    ground = round(size[1]*.79)
    contact_band = alpha[max(0,bottom-max(3,round(fg.height*.025))):bottom+1]
    contact_x = float((contact_band * np.arange(fg.width)[None,:]).sum() / max(contact_band.sum(),1))
    y = ground-bottom
    floor_y = min(size[1]-1, max(0,ground))
    floor = bg[max(0,floor_y-round(size[1]*.05)):min(size[1],floor_y+round(size[1]*.05))]
    rgb = color_match(rgba[..., :3], floor, match)
    left, right = floor[:, :max(1,floor.shape[1]//3)].mean(), floor[:, -max(1,floor.shape[1]//3):].mean()
    direction = 1 if left > right else -1
    light_color = np.mean(floor, axis=(0,1))
    edge = np.minimum(cv2.distanceTransform((alpha>.15).astype(np.uint8), cv2.DIST_L2, 3), 30)/30
    side = np.linspace(-1, 1, fg.width)[None, :]
    wrap = (1-edge)*np.maximum(0, side*direction)*.10
    rgb = np.clip(rgb + wrap[...,None]*light_color, 0, 255)
    canvas = bg.astype(np.float32)
    # Narrow contact and broad light-directed cast shadow.
    for radius, thick, opacity, blur, offset in [(.27,.009,.62,.006,0),(.57,.047,.20,.045,-direction*.10)]:
        sh = np.zeros(size[::-1], np.uint8)
        cx = int(x+contact_x+fg.width*offset)
        cv2.ellipse(sh,(cx,ground),(max(2,int(fg.width*radius)),max(2,int(fg.width*thick))),0,0,360,255,-1)
        sh = cv2.GaussianBlur(sh,(0,0),max(2,fg.width*blur))
        canvas *= (1-sh[...,None].astype(np.float32)/255*opacity)
    if reflection > 0:
        # Reflection starts at the contact line and fades over a short floor distance.
        reflected = np.flipud(rgba[:bottom+1])
        limit = min(reflected.shape[0],size[1]-ground-1,round(fg.height*.16))
        if limit > 0:
            fade = np.linspace(1,0,limit,dtype=np.float32)**2
            ra = reflected[:limit,:,3].astype(np.float32)/255 * fade[:,None] * reflection*.18
            strip = canvas[ground+1:ground+1+limit,x:x+fg.width]
            if strip.shape[:2] == ra.shape:
                strip[:] = strip*(1-ra[...,None])+reflected[:limit,:,:3]*ra[...,None]
    x0,y0=max(0,x),max(0,y)
    x1,y1=min(size[0],x+fg.width),min(size[1],y+fg.height)
    a=alpha[y0-y:y1-y,x0-x:x1-x,None]
    canvas[y0:y1,x0:x1]=canvas[y0:y1,x0:x1]*(1-a)+rgb[y0-y:y1-y,x0-x:x1-x]*a
    subject=np.zeros(size[::-1],np.uint8)
    subject[y0:y1,x0:x1]=np.uint8(a[...,0]*255)
    return np.uint8(np.clip(canvas,0,255)),subject


def guided_mask(guide, alpha, radius=5, eps=.006):
    """Edge-aware refinement of a soft sky alpha at detection resolution."""
    gray=cv2.cvtColor(guide,cv2.COLOR_RGB2GRAY).astype(np.float32)/255
    box=lambda x: cv2.boxFilter(x,-1,(radius*2+1,radius*2+1),normalize=True)
    mean_i,mean_p=box(gray),box(alpha)
    a=(box(gray*alpha)-mean_i*mean_p)/(box(gray*gray)-mean_i*mean_i+eps)
    b=mean_p-a*mean_i
    return np.clip(box(a)*gray+box(b),0,1)


def sky_mask(image):
    """ADE20K sky segmentation, then a narrow image-guided trimap."""
    import torch
    from transformers import SegformerImageProcessor, SegformerForSemanticSegmentation
    model_dir=ROOT/'models'/'segformer-b4-finetuned-ade-512-512'
    model_id='nvidia/segformer-b4-finetuned-ade-512-512'
    if not (model_dir/'config.json').exists():
        model_dir.mkdir(parents=True,exist_ok=True)
        SegformerImageProcessor.from_pretrained(model_id).save_pretrained(model_dir)
        SegformerForSemanticSegmentation.from_pretrained(model_id).save_pretrained(model_dir)
    processor=SegformerImageProcessor.from_pretrained(model_dir)
    model=SegformerForSemanticSegmentation.from_pretrained(model_dir).eval()
    device='mps' if torch.backends.mps.is_available() else 'cpu'
    model.to(device)
    full_h,full_w=image.shape[:2]
    scale=1024/max(full_h,full_w)
    infer=cv2.resize(image,(round(full_w*scale),round(full_h*scale)),
                     interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_CUBIC)
    h,w=infer.shape[:2]
    inputs=processor(images=Image.fromarray(infer),return_tensors='pt',do_resize=False)
    with torch.inference_mode():
        logits=model(pixel_values=inputs['pixel_values'].to(device)).logits
    sky_id=next(int(k) for k,v in model.config.id2label.items() if v.lower()=='sky')
    label=logits.argmax(1)[0].byte().cpu().numpy()
    semantic=cv2.resize((label==sky_id).astype(np.uint8),(w,h),interpolation=cv2.INTER_NEAREST)
    del model,logits
    # Preserve the model's disconnected sky patches among leaves. Only the
    # model boundary is uncertain; definite building pixels stay foreground.
    radius=5
    kernel=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*radius+1,2*radius+1))
    inner=cv2.erode(semantic,kernel)>0
    outer=cv2.dilate(semantic,kernel)>0
    trimap=np.full((h,w),.5,np.float64)
    trimap[inner]=1
    trimap[~outer]=0
    from pymatting import estimate_alpha_cf
    alpha=estimate_alpha_cf(infer.astype(np.float64)/255,trimap).astype(np.float32)
    alpha=guided_mask(infer,alpha,radius=3,eps=.0005)
    alpha[inner]=1
    alpha[~outer]=0
    alpha=cv2.resize(alpha,(full_w,full_h),interpolation=cv2.INTER_LINEAR)
    return np.clip(guided_mask(image,alpha,radius=5,eps=.0005),0,1)


def decontaminate_sky_edge(src, mask):
    """Estimate clean foreground RGB for mixed sky/foreground pixels."""
    from pymatting import estimate_foreground_ml
    h,w=src.shape[:2]
    scale=min(1,1024/max(h,w))
    size=(round(w*scale),round(h*scale))
    small=cv2.resize(src,size,interpolation=cv2.INTER_AREA)
    alpha=cv2.resize(mask,size,interpolation=cv2.INTER_AREA)
    clean=estimate_foreground_ml(small.astype(np.float64)/255,1-alpha.astype(np.float64))
    clean=cv2.resize((clean*255).astype(np.float32),(w,h),interpolation=cv2.INTER_LINEAR)
    band=((mask>.001)&(mask<.999)).astype(np.float32)
    return src.astype(np.float32)*(1-band[...,None])+clean*band[...,None]

def make_sky(size, evening=False):
    w,h=size
    top=np.array([18,30,78] if evening else [47,119,197],np.float32)
    bottom=np.array([244,123,71] if evening else [178,211,230],np.float32)
    t=np.linspace(0,1,h,dtype=np.float32)[:,None,None]
    return np.uint8(np.clip(np.broadcast_to(top[None,None,:]*(1-t)+bottom[None,None,:]*t,(h,w,3)),0,255))


def exterior(source, size, sky_path=None, evening=False):
    original=Image.open(source).convert('RGB')
    source_mask=np.uint8(np.clip(sky_mask(np.array(original))*255,0,255))
    src=np.array(fit_exterior(original,size))
    mask=np.array(fit_exterior(Image.fromarray(source_mask).convert('RGB'),size))[...,0].astype(np.float32)/255
    sky=np.array(fit(Image.open(sky_path).convert('RGB'),size)) if sky_path else make_sky(size,evening)
    if evening and sky_path:
        sky=np.uint8(np.clip(sky.astype(np.float32)*.18+make_sky(size,True).astype(np.float32)*.82,0,255))
    result=decontaminate_sky_edge(src,mask)
    if evening:
        result=result*.574+np.array([3,9,24],np.float32)
        gray=cv2.cvtColor(src,cv2.COLOR_RGB2GRAY)
        hsv=cv2.cvtColor(src,cv2.COLOR_RGB2HSV)
        dark=((gray<145)&(hsv[...,1]<140)&(mask<.03)).astype(np.uint8)
        n,labels,stats,_=cv2.connectedComponentsWithStats(dark,8)
        rng=np.random.default_rng(2700)
        windows=[]
        for i in range(1,n):
            x,y,w,h,area=stats[i]
            if y<size[1]*.10 or y>size[1]*.82 or w<9 or h<13 or w>size[0]*.055 or h>size[1]*.16: continue
            if not .25<w/h<2.3 or area<.38*w*h: continue
            if mask[y:y+h,x:x+w].mean()>.02: continue
            windows.append((x,y,w,h))
        # Light half the detected glazing, including windows on neighboring facades.
        rng.shuffle(windows)
        windows=windows[:round(len(windows)*.5)]
        lit=np.zeros(gray.shape,np.float32)
        reflection=np.zeros(gray.shape,np.float32)
        for x,y,w,h in windows:
            pad=max(1,round(min(w,h)*.10))
            x0,y0,x1,y1=x+pad,y+pad,x+w-pad,y+h-pad
            if x1<=x0 or y1<=y0: continue
            yy,xx=np.mgrid[0:y1-y0,0:x1-x0]
            u=xx/max(1,x1-x0-1); v=yy/max(1,y1-y0-1)
            # Curtains at the sides, dark sill and a soft interior light source.
            center=np.exp(-((u-.55)/.38)**2-((v-.38)/.55)**2)
            curtain=np.minimum(1,np.minimum(u,1-u)*9)
            glass=(.42+.58*center)*curtain*(.65+.35*(1-v))
            lit[y0:y1,x0:x1]=np.maximum(lit[y0:y1,x0:x1],glass.astype(np.float32))
            halo=np.zeros((h,w),np.float32)
            cv2.rectangle(halo,(pad,pad),(w-pad-1,h-pad-1),1,-1)
            reach=max(2,round(min(w,h)*.9))
            bx0,by0=max(0,x-reach),max(0,y-reach)
            bx1,by1=min(size[0],x+w+reach),min(size[1],y+h+reach)
            patch=np.zeros((by1-by0,bx1-bx0),np.float32)
            patch[y-by0:y-by0+h,x-bx0:x-bx0+w]=halo
            reflection[by0:by1,bx0:bx1]+=cv2.GaussianBlur(patch,(0,0),max(2,min(w,h)*.45))*.22
        # A glass tint retains the source frame, mullions and interior texture.
        result=result*(1-lit[...,None]*.85)+np.array([255,194,112])*lit[...,None]*.85
        bloom=cv2.GaussianBlur(lit,(0,0),max(2,size[0]*.0025))*.16
        warm=np.clip(reflection+bloom,0,.25)*(1-mask)
        result=result*(1-warm[...,None])+np.array([255,170,90])*warm[...,None]
        # Warm pools around the entrance and under the street lamp.
        yy,xx=np.ogrid[:size[1],:size[0]]
        pools=np.zeros(gray.shape,np.float32)
        for cx,cy,rx,ry in ((.38,.85,.12,.11),(.045,.82,.095,.14)):
            pools+=np.exp(-2*((xx-size[0]*cx)**2/(size[0]*rx)**2+(yy-size[1]*cy)**2/(size[1]*ry)**2))*.24
        pools=np.clip(pools,0,.3)*(1-mask)
        result=result*(1-pools[...,None])+np.array([255,160,70])*pools[...,None]
    else:
        result=result*.96+np.mean(sky.reshape(-1,3),axis=0)*.04
    result=result*(1-mask[...,None])+sky*mask[...,None]
    return np.uint8(np.clip(result,0,255)),np.uint8((1-mask)*255)


def straighten(image):
    gray=cv2.cvtColor(image,cv2.COLOR_RGB2GRAY)
    edges=cv2.Canny(gray,60,150)
    lines=cv2.HoughLinesP(edges,1,np.pi/180,threshold=90,minLineLength=image.shape[0]*.13,maxLineGap=15)
    slopes=[]
    if lines is not None:
        for x1,y1,x2,y2 in lines.reshape(-1,4):
            dx,dy=x2-x1,y2-y1
            if abs(dy)>abs(dx)*2.5:
                slopes.append((dx/dy,abs(dy)))
    if len(slopes)<2:
        return image
    slopes=sorted(slopes,key=lambda s:s[1],reverse=True)[:30]
    lean=np.average([s[0] for s in slopes],weights=[s[1] for s in slopes])
    if abs(lean)<.006 or abs(lean)>.12:
        return image
    h,w=image.shape[:2]
    matrix=np.float32([[1,-lean,lean*h/2],[0,1,0]])
    return cv2.warpAffine(image,matrix,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)


def interior(source,size,evening=False):
    src=np.array(fit(Image.open(source).convert('RGB'),size))
    src=straighten(src)
    lab=cv2.cvtColor(src,cv2.COLOR_RGB2LAB)
    l,a,b=cv2.split(lab)
    # Gray-world white balance with bounded corrections.
    a=np.uint8(np.clip(a.astype(np.float32)+np.clip(128-a.mean(),-9,9),0,255))
    b=np.uint8(np.clip(b.astype(np.float32)+np.clip(128-b.mean(),-9,9),0,255))
    l=l.astype(np.float32)
    l=np.where(l>185,185+(l-185)*.55,l)
    l=np.where(l<100,l*.77+23,l)
    l=np.clip(l*1.035,0,255).astype(np.uint8)
    result=cv2.cvtColor(cv2.merge((l,a,b)),cv2.COLOR_LAB2RGB).astype(np.float32)
    if evening:
        bright=(cv2.cvtColor(src,cv2.COLOR_RGB2GRAY)>205).astype(np.uint8)
        n,labels,stats,_=cv2.connectedComponentsWithStats(bright,8)
        win=np.zeros(bright.shape,np.float32)
        for i in range(1,n):
            x,y,w,h,area=stats[i]
            if area>bright.size*.003 and w>h*.3:
                win[labels==i]=.8
        win=cv2.GaussianBlur(win,(0,0),size[0]*.002)
        result=result*(1-win[...,None])+np.array([67,69,111])*win[...,None]
    sharp=cv2.detailEnhance(np.uint8(np.clip(result,0,255)),sigma_s=6,sigma_r=.08)
    return sharp,np.ones(src.shape[:2],np.uint8)*255


def finish(image,subject):
    h,w=image.shape[:2]
    # Work in strips to keep 4K peak memory bounded.
    result=image.copy()
    for y in range(0,h,256):
        stop=min(h,y+256)
        row=result[y:stop].astype(np.float32)
        yy=np.linspace(y/h*2-1,stop/h*2-1,stop-y,dtype=np.float32)[:,None]
        xx=np.linspace(-1,1,w,dtype=np.float32)[None,:]
        factor=np.clip(1-.055*(xx*xx+yy*yy),.90,1)
        row*=factor[...,None]
        result[y:stop]=np.uint8(np.clip(row,0,255))
    # Sharpen only the masked subject, using its bounding rectangle.
    points=cv2.findNonZero((subject>100).astype(np.uint8))
    if points is not None:
        x,y,bw,bh=cv2.boundingRect(points)
        crop=result[y:y+bh,x:x+bw]
        blur=cv2.GaussianBlur(crop,(0,0),1.0)
        detail=cv2.addWeighted(crop,1.18,blur,-.18,0)
        a=(subject[y:y+bh,x:x+bw].astype(np.float32)/255*.6)[...,None]
        result[y:y+bh,x:x+bw]=np.uint8(np.clip(crop*(1-a)+detail*a,0,255))
    rng=np.random.default_rng(7)
    for y in range(0,h,256):
        stop=min(h,y+256)
        noise=rng.normal(0,1.0,(stop-y,w,1)).astype(np.float32)
        result[y:stop]=np.uint8(np.clip(result[y:stop].astype(np.float32)+noise,0,255))
    return result


def main():
    p=argparse.ArgumentParser(description='Yerel katalog ve emlak fotoğraf stüdyosu')
    p.add_argument('girdi',type=Path)
    p.add_argument('cikti',type=Path)
    p.add_argument('--tur',choices=['urun','yiyecek','bina','ic-mekan'],default='urun')
    group=p.add_mutually_exclusive_group()
    group.add_argument('--sahne-gorsel',type=Path)
    group.add_argument('--sahne-tarif')
    p.add_argument('--gok-gorsel',type=Path)
    p.add_argument('--gok-tarif',default='clean blue sky with soft clouds')
    p.add_argument('--sanal-aksam',action='store_true')
    p.add_argument('--yansima',type=float)
    p.add_argument('--renk-eslestirme',type=float,default=.35)
    p.add_argument('--oran',choices=['9:16','16:9','1:1','4:5'])
    p.add_argument('--yalniz-ayir',action='store_true')
    args=p.parse_args()
    source=args.girdi.expanduser()
    if not source.is_file(): p.error(f'Girdi bulunamadı: {source}')
    for path in (args.sahne_gorsel,args.gok_gorsel):
        if path and not path.expanduser().is_file(): p.error(f'Görsel bulunamadı: {path}')
    if args.tur in ('urun','yiyecek') and not args.yalniz_ayir and not (args.sahne_gorsel or args.sahne_tarif):
        p.error('Ürün/yiyecek için --sahne-gorsel veya --sahne-tarif gerekli')
    if args.yansima is not None and not 0<=args.yansima<=1: p.error('--yansima 0-1 aralığında olmalı')
    if not 0<=args.renk_eslestirme<=1: p.error('--renk-eslestirme 0-1 aralığında olmalı')
    output=args.cikti.expanduser()
    output.parent.mkdir(parents=True,exist_ok=True)
    if args.yalniz_ayir:
        cutout(source,output);return
    with Image.open(source) as im:
        size=final_size(im,args.oran)
        if args.tur=='bina' and not args.oran:
            size=(round(2160*im.width/im.height),2160) if im.width>=im.height else (2160,round(2160*im.height/im.width))
    with tempfile.TemporaryDirectory(prefix='studyo-') as tmp:
        tmp=Path(tmp)
        if args.tur in ('urun','yiyecek'):
            fg=tmp/'cutout.png';cutout(source,fg)
            bg=args.sahne_gorsel.expanduser() if args.sahne_gorsel else tmp/'scene.png'
            if not args.sahne_gorsel:
                base=args.sahne_tarif
                if args.tur=='yiyecek': base+='; rustic wood, marble or linen table surface'
                prompt=(base+'. Horizontal supporting surface in lower third, empty space above, '
                        'natural window light, shallow depth of field, no text, no logo, no objects in center.')
                scene(prompt,bg,768,1024)
            image,subject=place(fg,bg,size,args.renk_eslestirme,
                                args.yansima if args.yansima is not None else (.3 if args.tur=='urun' else 0))
        elif args.tur=='bina':
            sky=args.gok_gorsel.expanduser() if args.gok_gorsel else None
            if not sky:
                sky=tmp/'sky.png';scene(args.gok_tarif+', sky only, no buildings, no text',sky,1024,576)
            image,subject=exterior(source,size,sky,args.sanal_aksam)
        else:
            image,subject=interior(source,size,args.sanal_aksam)
        Image.fromarray(finish(image,subject)).save(output)


if __name__=='__main__': main()
