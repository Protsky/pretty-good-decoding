"""Insieme di prova: 24 immagini NON usate per addestrare contesti o ALF (vedi train.py/alf.py)."""
import os, numpy as np, skimage
from PIL import Image
D=os.path.join(os.path.dirname(skimage.__file__),'data'); H=os.environ.get('PGD_IMAGES',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))   # cartella che contiene nasa/ (default: research/BENCHMARKS)
SK=['astronaut','chelsea','camera','motorcycle_right','cell','clock_motion','page','text','microaneurysms','phantom','color','chessboard_RGB']
NASA=[f'nasa/gibs_{r}_{d}.png' for r in('sahara','alpi','australia','mare') for d in('2025-07-12','aqua')]+[f'nasa/mars_{z}_MGS_M.png' for z in('5_14_20','5_17_40','6_30_50')]+['nasa/moon_5_14_20_LRO_W.png']
def names(): return SK+NASA
def load(n,size=256):
    p=f'{D}/{n}.png' if n in SK else os.path.join(H,n)
    if n in SK and not os.path.exists(p):
        for e in('.jpg','.tif','.gif'):
            if os.path.exists(f'{D}/{n}{e}'): p=f'{D}/{n}{e}'
    im=Image.open(p).convert('RGB'); w,h=im.size; m=min(w,h)
    return np.asarray(im.crop(((w-m)//2,(h-m)//2,(w+m)//2,(h+m)//2)).resize((size,size),Image.LANCZOS))
