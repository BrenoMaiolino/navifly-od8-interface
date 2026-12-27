# papel de parede desfocado na cor escolhida. uso: fundo_cor.py base.jpg saida.jpg r,g,b
import sys,numpy as np
from PIL import Image
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float).max(-1)/255; c=np.array([int(x) for x in sys.argv[3].split(',')],float); Image.fromarray((np.array((14,15,18))*(1-a[...,None])+c*a[...,None]*.8).clip(0,255).astype(np.uint8)).save(sys.argv[2],quality=93)
