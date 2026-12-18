"""Fusion style: migrate brush-form statistics of 雾锁山门 onto 钟齐志莽行书 skeleton.
No uniform noise: clustered, direction-following dry-brush bundles + multi-scale edge erosion.
"""
import os, sys, hashlib
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import vtracer

WORK = r"E:/龔禧發财Work buddy/2026-12-18-11-21-30/work"
OUT  = os.environ.get("FUSION_OUT", r"E:/龔禧發财Work buddy/2026-12-18-11-21-30/deliverables/zm7_fusion")
ZM   = os.environ.get("FUSION_BASE", "C:/Users/龚建辉/.workbuddy/skills/chinese-font-generator/font-library/ZhiMangXing-Regular.ttf")
TAG  = os.environ.get("FUSION_TAG", "zm")
REF  = r"E:/龔禧發财Work buddy/2026-12-18-11-21-30/deliverables/清理后_雾锁山门.png"
os.makedirs(OUT, exist_ok=True)
os.makedirs(WORK + "/fusion7", exist_ok=True)

def seed(cp, k=0):
    return int(hashlib.md5(f"fusion{cp}-{k}".encode()).hexdigest()[:8], 16)

def render(font_path, zh, CAN=1000, SZ=800):
    f=ImageFont.truetype(font_path, SZ)
    im=Image.new('L',(CAN,CAN),0); d=ImageDraw.Draw(im)
    bb=d.textbbox((0,0),zh,font=f); tw,th=bb[2]-bb[0],bb[3]-bb[1]
    d.text(((CAN-tw)//2-bb[0],(CAN-th)//2-bb[1]),zh,font=f,fill=255)
    return np.array(im)

def ref_stats():
    """Measure 雾锁山门 brush width + edge roughness as 0..1 style coefficients."""
    a=np.array(Image.open(REF).convert('L'))
    m=(a<128).astype(np.uint8)
    # keep large glyph components only
    n,lab,st,_=cv2.connectedComponentsWithStats(m,8)
    clean=np.zeros_like(m)
    for i in range(1,n):
        if st[i,cv2.CC_STAT_AREA]>=400: clean[lab==i]=1
    dist=cv2.distanceTransform(clean,cv2.DIST_L2,5)
    core=dist[dist>1]
    width=float(np.median(core))*2 if core.size else 8.0
    cnts,_=cv2.findContours((clean*255).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    per=float(sum(cv2.arcLength(c,True) for c in cnts))
    rough=float(np.clip(per/(clean.sum()*0.06+1)-1.0,0,1))
    # reference skeleton stroke width relative to glyph height
    ys,xs=np.where(clean); gh=ys.max()-ys.min()+1
    ratio=width/gh if gh else 0.05
    print(f"[ref] stroke width~{width:.1f}px  glyph height~{gh}px  width/height~{ratio:.3f}  rough~{rough:.3f}")
    return ratio, rough

def lowfreq(h,w,rng,scale):
    """Smooth random field, values 0..1."""
    small=rng.integers(0,256,(max(2,h//scale),max(2,w//scale)),dtype=np.uint8)
    f=cv2.resize(small,(w,h),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
    return cv2.GaussianBlur(f,(0,0),scale/3)

def tangent_field(g):
    gf=g.astype(np.float64)/255
    gx=cv2.Sobel(gf,cv2.CV_64F,1,0,ksize=3); gy=cv2.Sobel(gf,cv2.CV_64F,0,1,ksize=3)
    Jxx=cv2.GaussianBlur(gx*gx,(0,0),3); Jyy=cv2.GaussianBlur(gy*gy,(0,0),3); Jxy=cv2.GaussianBlur(gx*gy,(0,0),3)
    a=0.5*np.arctan2(2*Jxy,Jxx-Jyy)+np.pi/2   # stroke direction
    coh=np.sqrt((Jxx-Jyy)**2+4*Jxy**2)/(Jxx+Jyy+1e-6)
    return a,coh

def fuse(g, cp, ksz, dry, ragged, ref_ratio, ref_rough):
    rng=np.random.default_rng(seed(cp))
    h,w=g.shape
    ksz=max(3,min(15,ksz|1))
    work=cv2.dilate(g,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(ksz,ksz)))
    dist=cv2.distanceTransform(work,cv2.DIST_L2,5)
    a,coh=tangent_field(work)
    field=lowfreq(h,w,rng,28)          # clustering: where ink runs dry
    fine=lowfreq(h,w,rng,7)
    out=work.copy()

    # A. multi-scale edge erosion (natural ragged contour)
    erosion=(0.4+4.5*field*ref_rough*ragged+1.2*fine)*ragged
    out[(dist<erosion)&(work>0)]=0

    # B. clustered, direction-following dry-brush bundles
    core=(dist>7)&(coh>0.12)&(work>0)
    ys,xs=np.where(core)
    nb=int(16*dry)
    for _ in range(nb):
        if len(xs)==0: break
        i=int(rng.integers(0,len(xs))); x,y=int(xs[i]),int(ys[i])
        if field[y,x]<0.42: continue          # dry only in high-field clusters
        base=a[y,x]+float(rng.normal(0,0.10))
        ns=int(rng.integers(4,9))             # strands per bundle (wider sheet-like dry brush)
        spread=float(rng.uniform(2.5,6.5))
        wd=float(rng.uniform(1.3,3.2))
        L=int(rng.integers(60,190))
        for s in range(ns):
            off=(s-(ns-1)/2)*spread
            nx,ny=-np.sin(base),np.cos(base)
            xx=x+nx*off; yy=y+ny*off
            ang=base+float(rng.normal(0,0.05))
            for t in range(L):
                ang+=float(rng.normal(0,0.035))
                xx+=np.cos(ang); yy+=np.sin(ang)
                if xx<2 or xx>w-3 or yy<2 or yy>h-3: break
                ix,iy=int(xx),int(yy)
                if dist[iy,ix]<5: break
                r=wd*(1.0-(t/L)**1.3)*(0.55+0.8*field[iy,ix])
                cv2.circle(out,(ix,iy),max(0,int(r)),0,-1)

    # cleanup specks (keep real flying-white fragments)
    num,lab,st,_=cv2.connectedComponentsWithStats((out>0).astype(np.uint8),8)
    clean=np.zeros_like(out)
    for i in range(1,num):
        if st[i,cv2.CC_STAT_AREA]>=70: clean[lab==i]=255
    return clean

def save_png(g,path):
    Image.fromarray(np.where(g>0,0,255).astype(np.uint8)).save(path)

if __name__=='__main__':
    chars=sys.argv[1] if len(sys.argv)>1 else '枯笔苍劲江湖风'
    ratio,rough=ref_stats()
    variants={
      'F1':dict(ksz=3,dry=0.55,ragged=0.7),
      'F2':dict(ksz=7,dry=0.9,ragged=1.0),
      'F3':dict(ksz=11,dry=1.25,ragged=1.3),
    }
    for zh in chars:
        cp=ord(zh); g=render(ZM,zh)
        for name,p in variants.items():
            o=fuse(g,cp,ref_ratio=ratio,ref_rough=rough,**p)
            save_png(o,f'{WORK}/fusion7/{TAG}_{name}_{cp:04X}.png')
    # contact sheet: rows=variants, cols=chars
    cw,ch=210,240; cols=list(variants.keys())
    sheet=Image.new('RGB',(cw*len(chars),ch*len(cols)),'white'); d=ImageDraw.Draw(sheet)
    for j,name in enumerate(cols):
        for i,zh in enumerate(chars):
            im=Image.open(f'{WORK}/fusion7/{TAG}_{name}_{ord(zh):04X}.png').convert('RGB').resize((195,195))
            sheet.paste(im,(i*cw+7,j*ch+35))
            if j==0: d.text((i*cw+90,8),zh,fill=(0,0,0))
            d.text((i*cw+7,j*ch+18),name,fill=(0,0,0))
    sheet.save(OUT+'/7字融合小样_三档.png')
    print('saved',OUT+'/7字融合小样_三档.png')
