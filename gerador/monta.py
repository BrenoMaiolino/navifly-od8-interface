import sys,struct,zlib,glob,os
S,E,OUT=sys.argv[1:4]; sys.path.insert(0,S)
from tela import ler,u,i,nome
import numpy as np
from PIL import Image,ImageDraw,ImageFont
BPP={1:4,2:2,3:3}
def imgs(b):
    L=u(b,0x14); R=[]
    for k in range(u(b,L)):
        o,s=u(b,L+4+8*k),u(b,L+8+8*k); hs,w,h,f,_,do=struct.unpack('<6I',b[o:o+24])
        try:
            raw=zlib.decompress(b[do:do+s]); st=(w*BPP[f]+3)&~3; a=np.frombuffer(raw[:st*h],np.uint8).reshape(h,st)[:,:w*BPP[f]].reshape(h,w,BPP[f])
            if f==1: c=a[...,[2,1,0,3]]
            else:
                v=a[...,0].astype(int)|(a[...,1].astype(int)<<8); c=np.stack([(v>>11)*255//31,((v>>5)&63)*255//63,(v&31)*255//31,(np.minimum(a[...,2].astype(int),31)*255//31) if f==3 else np.full_like(v,255)],-1).astype(np.uint8)
            R.append(Image.fromarray(c.copy(),'RGBA'))
        except Exception: R.append(None)
    return R
