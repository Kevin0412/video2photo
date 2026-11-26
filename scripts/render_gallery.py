from pathlib import Path
import numpy as np
import cv2
from PIL import Image,ImageDraw
out=Path("render-output");out.mkdir(exist_ok=True)
preview=Path("docs/generated");preview.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(2021)
h,w=320,480
stars=rng.uniform([10,10],[w-10,h-10],(130,2))
frames=[]
for t in range(90):
    im=rng.normal(8,1.4,(h,w,3)).clip(0,255).astype(np.uint8)
    a=t*.0018
    for j,(x,y) in enumerate(stars):
        u,v=x-w/2,y-h/2
        xx=int(w/2+u*np.cos(a)-v*np.sin(a));yy=int(h/2+u*np.sin(a)+v*np.cos(a))
        if 0<=xx<w and 0<=yy<h:
            q=90+j%160
            cv2.circle(im,(xx,yy),1,(q,q,q),-1)
    frames.append(im)
data=np.asarray(frames,dtype=np.float32)
gray=data@np.array([.114,.587,.299],np.float32)
weights=(gray-gray.mean(0))**2+1e-10
weighted=(data*weights[...,None]).sum(0)/weights.sum(0)[...,None]
idx=gray.argmax(0)
maximum=data[idx,np.arange(h)[:,None],np.arange(w)[None,:]]
gallery=Image.new("RGB",(w*3,h+28),"#161b22");d=ImageDraw.Draw(gallery)
for i,(name,arr) in enumerate([("input",data[0]),("variance-weighted",weighted),("maximum",maximum)]):
    im=Image.fromarray(arr.clip(0,255).astype(np.uint8)[:,:,::-1])
    im.save(out/(name+".png"));gallery.paste(im,(i*w,0));d.text((i*w+10,h+6),name,fill="white")
gallery.save(preview/"preview.webp",quality=90)
