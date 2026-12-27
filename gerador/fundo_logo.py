# papel de parede com o contorno do logo na cor escolhida. uso: fundo_logo.py icone.png pasta
import sys,os,numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageOps,ImageChops
COR=tuple(int(x) for x in os.environ.get('COR','255,122,26').split(',')); L,OUT=sys.argv[1:]; W,H=1280,480; rnd=np.random.default_rng(4)
def grao(a): return Image.fromarray((a+rnd.normal(0,.9,(H,W,1))).clip(0,255).astype(np.uint8))
yy,xx=np.mgrid[0:H,0:W].astype(float)
def luz(cx,cy,rx,ry): return np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2))[...,None]
# losango
l=ImageOps.invert(Image.open(L).convert('L')); l=l.crop(l.point(lambda v:255 if v>40 else 0).getbbox()); z=min(1.62*H/l.height,.62*W/l.width); l=l.resize((round(l.width*z),round(l.height*z)),Image.LANCZOS)
m=Image.new('L',(W,H)); m.paste(l,(W//2-l.width//2+4,H//2-l.height//2)); bd=ImageChops.subtract(m.filter(ImageFilter.MaxFilter(5)),m.filter(ImageFilter.MinFilter(3))).filter(ImageFilter.GaussianBlur(.8)); br=bd.filter(ImageFilter.GaussianBlur(14))
a=np.zeros((H,W,3))+np.array((17,18,22))+luz(W*.5,H*.5,520,330)*np.array((20,21,25)); f,b,g=[np.asarray(q).astype(float)[...,None]/255 for q in(m,bd,br)]
lado=(xx/W)[...,None]; cor=np.array(COR)*(1-abs(lado-.5)*.5)
a=a+f*np.array((16,16,18))+b*cor*.44+g*cor*.42; grao(a).save(OUT+'/losango.jpg',quality=93)
