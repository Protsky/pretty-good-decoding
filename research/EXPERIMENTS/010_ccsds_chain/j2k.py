"""JPEG 2000 progressivo (OpenJPEG via Pillow) come avversario forte di CCSDS 122 (CCSDS 122.0-B-2 §2.1: CCSDS 122 scambia
prestazioni di compressione con complessita' minore rispetto a JPEG2000). Codifica a numero di byte dato, con strati di qualita'
cosi' che un prefisso del flusso dia un'immagine piu' grezza."""
import io, numpy as np
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=True
def encode(im, nbytes, layers=1):
    """im: uint8 HxWx3. Ritorna bytes <= nbytes (strati con rapporti geometrici fino al budget)."""
    raw=im.size; lo,hi=1.,1e6; best=None
    for _ in range(30):
        r=(lo*hi)**.5; rates=[r*2**(layers-1-i) for i in range(layers)]   # dal piu' compresso al meno compresso
        b=io.BytesIO(); Image.fromarray(im).save(b,'JPEG2000',quality_mode='rates',quality_layers=rates,irreversible=True,num_resolutions=6,progression='LRCP',no_jp2=True,mct=1)   # mct=1: trasformazione di colore (Pillow la spegne di default)   # flusso J2K nudo: niente contenitore JP2
        d=b.getvalue()
        if len(d)<=nbytes: best=d; hi=r
        else: lo=r
        if best is not None and nbytes-len(best)<max(8,nbytes*.01): break
    return best
def decode(d, shape):
    """decodifica anche un prefisso; se impossibile ritorna None"""
    try:
        x=np.asarray(Image.open(io.BytesIO(d)).convert('RGB'))
        return x if x.shape==shape else None
    except Exception: return None
