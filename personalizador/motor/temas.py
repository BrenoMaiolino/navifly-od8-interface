import os
# temas do menu: so mudam desenhos e cores; tamanho das imagens, posicao e funcao dos botoes ficam iguais
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageChops,ImageFont
BR=(255,255,255); PR=(22,25,32)
# lar=cor principal  mi/mia=icone do menu normal/destaque  tx/txa=nome normal/destaque  ic=icones das outras telas  pan=paineis  cy=altura do icone  z=tamanho  rel=(fundo,borda,numeros,ponteiros,logo)
TEMAS={
'carro':dict(nome='Clio Campus',lar=(255,122,26),z=(84,114)),
'simples':dict(nome='Simples',lar=(255,122,26),z=(84,114)),
'gta':dict(nome='GTA V',lar=(98,186,84),mia=(8,20,8),txa=(8,20,8),z=(78,118),cy=(100,152),pan=(12,14,16),relogio='radar',volume='cartao',rel=((10,16,12),(98,186,84),BR,BR,(44,78,46))),
'vidro':dict(nome='Vidro',lar=(142,92,255),z=(76,118)),
'painel':dict(nome='Painel de carro',lar=(255,98,20),z=(64,104),cy=(97,146),rel=((12,13,16),(255,98,20),BR,BR,(58,62,72))),
'neon':dict(nome='Neon',lar=(255,40,150),z=(76,118),pan=(14,8,28),rel=((14,8,28),(0,220,255),(0,220,255),BR,(84,40,120))),
'retro':dict(nome='Retrô',lar=(214,132,10),mi=(255,176,48),mia=(26,15,2),tx=(255,176,48),txa=(26,15,2),ic=(255,190,84),pan=(20,13,4),z=(78,120),pix=1,rel=((20,13,4),(255,176,48),(255,176,48),(255,206,120),(96,60,12))),
'esportivo':dict(nome='Esportivo',lar=(216,166,52),mia=(14,20,44),txa=(14,20,44),pan=(10,16,38),z=(78,120),rel=((10,16,38),(216,166,52),BR,(216,166,52),(44,60,112))),
'minimalista':dict(nome='Minimalista',lar=(232,48,48),mia=(255,70,66),z=(84,128),pan=(12,12,14),rel=((0,0,0),(46,48,54),BR,BR,(40,42,48))),
'branco':dict(nome='Branco',lar=(0,112,232),mi=PR,tx=PR,z=(78,120),pan=(24,30,42),rel=((243,245,248),(255,255,255),PR,PR,(196,203,214))),
'losango':dict(nome='Losango',lar=(238,190,0),mia=(24,20,4),txa=(24,20,4),z=(74,112),cy=(100,150),rel=((18,19,22),(238,190,0),BR,BR,(62,60,44))),
'digital90':dict(nome='Digital anos 90',lar=(0,206,156),mi=(96,255,214),mia=(255,190,48),tx=(96,255,214),txa=(255,190,48),ic=(120,255,220),pan=(3,16,15),z=(72,112),num=(96,255,214),rel=((3,13,12),(0,206,156),(96,255,214),(255,190,48),(12,78,64))),
'esportivo_laranja':dict(nome='Esportivo laranja',lar=(255,112,16),mia=(14,20,44),txa=(14,20,44),pan=(10,16,38),z=(78,120),rel=((10,16,38),(255,112,16),BR,(255,112,16),(44,60,112))),
'esportivo_grafite':dict(nome='Esportivo grafite',lar=(255,104,14),pan=(16,17,19),z=(78,120),rel=((16,17,19),(255,104,14),BR,(255,104,14),(70,74,82))),
'esportivo_preto':dict(nome='Esportivo preto',lar=(255,104,14),pan=(0,0,0),z=(78,120),rel=((0,0,0),(255,104,14),BR,(255,104,14),(48,48,50))),
'porsche':dict(nome='Porsche',lar=(213,16,30),pan=(14,14,16),z=(52,88),cy=(98,139),rel=((8,8,9),(176,180,188),BR,BR,(44,45,50))),
'digital_ambar':dict(nome='Digital âmbar',lar=(255,146,16),mi=(255,176,52),mia=(30,15,0),tx=(255,176,52),txa=(30,15,0),ic=(255,186,76),pan=(18,10,1),z=(76,116),pix=1,semesp=1,num=(255,170,40),rel=((14,8,1),(255,146,16),(255,170,40),(255,206,120),(92,54,8))),
'carbono':dict(nome='Carbono',lar=(222,28,40),pan=(17,18,20),z=(76,116),rel=((17,18,20),(150,156,166),BR,BR,(66,70,78))),
'couro':dict(nome='Couro',lar=(196,112,44),mi=(255,236,206),mia=(46,24,10),tx=(255,236,206),txa=(46,24,10),ic=(255,236,206),pan=(36,20,12),z=(76,116),rel=((244,232,210),(150,86,36),(62,34,16),(62,34,16),(214,190,154))),
'trilha':dict(nome='Trilha',lar=(136,164,44),mia=(18,24,8),txa=(18,24,8),pan=(22,27,18),z=(76,116),rel=((22,27,18),(136,164,44),BR,BR,(66,78,44))),
'espaco':dict(nome='Espaço',lar=(36,140,255),pan=(8,12,30),z=(74,114),cy=(100,150),rel=((8,12,30),(36,140,255),BR,BR,(40,58,110))),
'quadrinhos':dict(nome='Quadrinhos',lar=(232,36,48),mi=(16,16,20),tx=(16,16,20),pan=(18,34,92),z=(80,122),rel=((255,214,40),(16,16,20),(16,16,20),(16,16,20),(236,168,20))),
}
Q=4
def segmento(ch,w,h,cor,Z=8,sai=None):                  # numero de sete segmentos, com os apagados bem fracos
    a=Image.new('RGBA',(w*Z,h*Z),cor+(0,)); m=Image.new('L',a.size,0); d=ImageDraw.Draw(m)
    if ch in '.:':
        for y in((h-10,) if ch=='.' else (h*.34,h*.64)): d.rectangle(((w/2-3)*Z,y*Z,(w/2+3)*Z,(y+6)*Z),fill=255)
    else:
        lig={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abcdfg'}[ch]; e=5; x0,x1,y0,y1=4,w-4,4,h-4; ym=h/2; g=.7
        def hz(y): return [(x0+g+e/2,y),(x0+g+e,y-e/2),(x1-g-e,y-e/2),(x1-g-e/2,y),(x1-g-e,y+e/2),(x0+g+e,y+e/2)]
        def vt(x,a_,b_): return [(x,a_+g),(x+e/2,a_+g+e/2),(x+e/2,b_-g-e/2),(x,b_-g),(x-e/2,b_-g-e/2),(x-e/2,a_+g+e/2)]
        l,r,t,b=x0+e/2,x1-e/2,y0+e/2,y1-e/2; F=dict(a=hz(t),g=hz(ym),d=hz(b),f=vt(l,t,ym),b=vt(r,t,ym),e=vt(l,ym,b),c=vt(r,ym,b))
        for k,pt in F.items(): d.polygon([(px*Z,py*Z) for px,py in pt],fill=255 if k in lig else 30)
    a.putalpha(m); return a.resize(sai or (w,h),Image.LANCZOS)
def _carbono(w,h,e,k=5):
    y,x=np.mgrid[0:h*e,0:w*e]; s=k*e; q=((x//s)+(y//s))%4<2; t=np.where(q,(x%s)/s,(y%s)/s); return np.where(q,30+22*t,17+12*t)
def _fig(w,h): a=Image.new('RGBA',(w*Q,h*Q),(0,0,0,0)); return a,ImageDraw.Draw(a)
def _fim(a,w,h): return a.resize((w,h),Image.LANCZOS)
def _q(p): return [tuple(v*Q for v in x) for x in p]
def _grad(w,h,m,c1,c2,op=255):
    t=np.linspace(0,1,h*Q)[:,None,None]; g=np.array(c1,float)*(1-t)+np.array(c2,float)*t; g=np.broadcast_to(g,(h*Q,w*Q,3)); return Image.fromarray(np.dstack([g,np.asarray(m).astype(float)*op/255]).astype(np.uint8),'RGBA')
def _esc(c,f): return tuple(int(v*f) for v in c)
def _clar(c,f): return tuple(int(v+(255-v)*f) for v in c)
def cartao_tema(n,w,h,on,tipo):               # tipo: 'p' cartao pequeno, 'g' grande, 'r' estacao do radio
    T=TEMAS[n]; L=T['lar']; a,d=_fig(w,h); m=Image.new('L',a.size); md=ImageDraw.Draw(m); r={'p':22,'g':28,'r':12}[tipo]; W,H=w*Q,h*Q
    def rr(e=0,**k): d.rounded_rectangle((e*Q,e*Q,W-1-e*Q,H-1-e*Q),max(r-e,2)*Q,**k)
    if n=='gta':                               # placa preta do jogo, estrelas de procurado e as barras verde e azul
        md.rounded_rectangle((2*Q,2*Q,W-2*Q,H-2*Q),6*Q,fill=255); a=_grad(w,h,m,_clar(L,.18) if on else (8,9,11),_esc(L,.74) if on else (18,20,24),255 if on else 222); d=ImageDraw.Draw(a); d.rounded_rectangle((2*Q,2*Q,W-2*Q,H-2*Q),6*Q,outline=((226,255,214) if on else (128,134,142))+(255,),width=int(1.6*Q))
        if tipo!='r':
            g=tipo=='g'; e,r0=(33,13) if g else (24,9)
            for k in range(5):
                cx,cy=w/2+(k-2)*e,(34 if g else 24); ch=k<(5 if on else 3 if g else 2); P=[((cx+np.sin(np.pi*j/5)*(r0 if j%2==0 else r0*.42))*Q,(cy-np.cos(np.pi*j/5)*(r0 if j%2==0 else r0*.42))*Q) for j in range(10)]; d.polygon(P,fill=((14,30,14,255) if on else (255,255,255,255)) if ch else (255,255,255,46))
            y0=h-(26 if g else 20); x0,x1=18,w-18; xm=w/2; al=9 if g else 7
            for xa,xb,c,v in((x0,xm-3,(104,204,96) if not on else (12,40,14),.82),(xm+3,x1,(70,150,214) if not on else (18,70,110),.55)): d.rectangle((xa*Q,y0*Q,xb*Q,(y0+al)*Q),fill=_esc(c,.34)+(255,)); d.rectangle((xa*Q,y0*Q,(xa+(xb-xa)*v)*Q,(y0+al)*Q),fill=c+(255,))
    elif n=='vidro':
        md.rounded_rectangle((Q,Q,W-Q,H-Q),r*Q,fill=255); a=_grad(w,h,m,(104,92,176),(66,70,150),248) if tipo=='r' and not on else _grad(w,h,m,_clar(L,.25) if on else BR,L if on else (190,200,255),(248 if tipo=='r' else 225) if on else 52); d=ImageDraw.Draw(a); rr(1,outline=(255,255,255,150 if on else 105),width=int(1.5*Q))
        b=Image.new('L',a.size); ImageDraw.Draw(b).ellipse((-W*.3,-H*.55,W*1.1,H*.34),fill=34); b=ImageChops.multiply(b,m); a.alpha_composite(Image.merge('RGBA',[Image.new('L',a.size,255)]*3+[b]))
    elif n=='painel' and tipo!='r':
        cx,cy,rd=(w/2,97,84) if tipo=='p' else (w/2,146,132); f=lambda x:((cx-x)*Q,(cy-x)*Q,(cx+x)*Q,(cy+x)*Q)
        d.ellipse(f(rd),fill=(9,10,13,235),outline=(74,79,90,255),width=2*Q); g0,g1=135,405; fim=g1 if on else g0+(g1-g0)*.34
        d.arc(f(rd-6),g0,g1,fill=(52,56,66,255),width=5*Q); d.arc(f(rd-6),g0,fim,fill=L+(255,),width=5*Q)
        for k in range(28):
            v=np.radians(g0+(g1-g0)*k/27); c0,s0=np.cos(v),np.sin(v); z=(12 if k%3==0 else 7)*(1 if tipo=='p' else 1.4); x0=rd-15; d.line(((cx+c0*x0)*Q,(cy+s0*x0)*Q,(cx+c0*(x0-z))*Q,(cy+s0*(x0-z))*Q),fill=(L if on else (188,194,205))+(255,),width=int((2.4 if k%3==0 else 1.4)*Q))
    elif n=='neon':
        c=L if on else (0,205,255); e=9 if tipo!='r' else 6; b=Image.new('L',a.size); ImageDraw.Draw(b).rounded_rectangle((e*Q,e*Q,W-e*Q,H-e*Q),r*Q,outline=255,width=int(3.4*Q)); lz=b.filter(ImageFilter.GaussianBlur(4.2*Q)).point(lambda v:min(255,int(v*2.1)))
        md.rounded_rectangle((e*Q,e*Q,W-e*Q,H-e*Q),r*Q,fill=255); a=_grad(w,h,m,_esc(L,.62) if on else (12,8,30),(40,6,48) if on else (12,8,30),225 if on else 190); g=Image.new('RGBA',a.size,c+(0,)); g.putalpha(lz); a.alpha_composite(g); g=Image.new('RGBA',a.size,_clar(c,.45)+(0,)); g.putalpha(b); a.alpha_composite(g)
    elif n=='retro':
        c=(255,176,48); e=3
        if on and tipo!='r':
            d.rectangle((e*Q,e*Q,W-e*Q,H-e*Q),fill=(255,176,48,255))
            for y in range(0,h,3): d.line((e*Q,y*Q,W-e*Q,y*Q),fill=(214,138,24,255),width=Q)
        else: d.rectangle((e*Q,e*Q,W-e*Q,H-e*Q),fill=(150,88,0,255) if on else (18,11,2,225),outline=(150,98,20,255),width=2*Q); 
        z=(26 if tipo!='r' else 12)*Q
        for x0,y0,sx,sy in((e*Q,e*Q,1,1),(W-e*Q,e*Q,-1,1),(e*Q,H-e*Q,1,-1),(W-e*Q,H-e*Q,-1,-1)):
            for x1,y1 in((x0+sx*z,y0),(x0,y0+sy*z)): d.line((x0,y0,x1,y1),fill=c+(255,),width=5*Q)
    elif n.startswith('esportivo'):
        k={'p':24,'g':30,'r':9}[tipo]; pt=_q([(k,2),(w-2,2),(w-k,h-2),(2,h-2)]); md.polygon(pt,fill=255); a=_grad(w,h,m,_clar(L,.2) if on else (66,69,76) if n=='esportivo_grafite' else (0,0,0) if n=='esportivo_preto' else (30,42,86),_esc(L,.72) if on else (24,25,28) if n=='esportivo_grafite' else (0,0,0) if n=='esportivo_preto' else (11,17,42),255 if on or n=='esportivo_preto' else 235)
        y,x=np.mgrid[0:H,0:W]; t=(((x//(5*Q))+(y//(5*Q)))%2)*(9 if on else 0 if n=='esportivo_preto' else 12); q=Image.fromarray((t*(np.asarray(m)>0)).astype(np.uint8)); a.alpha_composite(Image.merge('RGBA',[Image.new('L',a.size,255)]*3+[q])); d=ImageDraw.Draw(a)
        if n=='esportivo_preto' and not on: d.line(pt+pt[:2],fill=(62,62,64,255),width=int(1.4*Q),joint='curve')
        f=lambda y:k-(k-2)*(y-2)/(h-4); hh=h-2; d.polygon(_q([(f(hh-7),hh-7),(w-k+(k-2)*7/(h-4),hh-7),(w-k,hh),(2,hh)]),fill=((255,255,255) if on else L)+(255,))
    elif n=='minimalista':
        if tipo=='r': d.rounded_rectangle((0,0,W-1,H-1),8*Q,fill=(17,17,20,255)); d.rounded_rectangle((8*Q,H-6*Q,W-8*Q,H-3*Q),2*Q,fill=(L if on else (92,96,106))+(255,))
        else: y=(240 if tipo=='p' else 326); z=(34 if on else 13)*(1 if tipo=='p' else 1.4); d.rounded_rectangle(((w/2-z)*Q,y*Q,(w/2+z)*Q,(y+4)*Q),2*Q,fill=(L if on else (120,125,136))+(255,))
    elif n=='branco':
        md.rounded_rectangle((3*Q,2*Q,W-3*Q,H-6*Q),r*Q,fill=255); sb=Image.new('L',a.size); ImageDraw.Draw(sb).rounded_rectangle((3*Q,5*Q,W-3*Q,H-2*Q),r*Q,fill=110); a.putalpha(sb.filter(ImageFilter.GaussianBlur(2*Q)))
        c=((_clar(L,.16),L) if on else ((40,48,64),(34,41,55)) if tipo=='r' else ((255,255,255),(226,230,237))); a.alpha_composite(_grad(w,h,m,*c))
    elif n=='losango':
        if tipo=='r': k=16; pt=[(k,2),(w-k,2),(w-2,h/2),(w-k,h-2),(k,h-2),(2,h/2)]
        else: k=.22*h; pt=[(w/2,2),(w-3,k),(w-3,h-k),(w/2,h-2),(3,h-k),(3,k)]
        md.polygon(_q(pt),fill=255); a=_grad(w,h,m,_clar(L,.18) if on else (42,43,48),_esc(L,.8) if on else (15,16,19),255 if on else 232); ImageDraw.Draw(a).line(_q(pt+pt[:2]),fill=((255,240,170) if on else (150,128,40))+(255,),width=int(2.4*Q),joint='curve')
    elif n=='digital90':                       # visor verde com barra de segmentos, como os paineis digitais da epoca
        c=(255,170,30) if on else (0,206,156); rr(2,fill=(46,26,2,255) if on and tipo!='r' else (0,92,70,255) if on else (2,14,13,240),outline=c+(255,),width=int((2.4 if on else 1.4)*Q))
        if tipo!='r':
            y0,al,n0,mx=(232,24,13,9) if tipo=='p' else (324,32,17,12); lg=(w-44)/n0
            for k in range(n0):
                f=(255,64,40) if k>=n0-3 else (255,190,48) if on else (0,230,172); x0=22+k*lg; s=al*(.45+.55*k/(n0-1)); d.rectangle((x0*Q,(y0+al-s)*Q,(x0+lg-3)*Q,(y0+al)*Q),fill=f+(255 if on or k<n0*.4 else 52,))
            for x0,x1 in((22,40),(w-40,w-22)): d.rectangle((x0*Q,16*Q,x1*Q,19*Q),fill=c+(255,))
    elif n=='porsche' and tipo!='r':           # relogio de painel classico: aro cromado, numeros brancos e ponteiro vermelho
        g=tipo=='g'; cx,cy,rd=(w/2,97,94) if not g else (w/2,138,135); f=lambda v:((cx-v)*Q,(cy-v)*Q,(cx+v)*Q,(cy+v)*Q)
        yy,xx=np.mgrid[0:H,0:W]; ang=np.arctan2(yy-cy*Q,xx-cx*Q); br=(150+70*np.cos(2*ang+1.2)+30*np.cos(5*ang)).clip(50,240); ds=np.hypot(xx-cx*Q,yy-cy*Q)/Q; al=np.clip((rd-ds)*Q,0,1); a=Image.fromarray(np.dstack([br,br*1.0,br*1.03,al*255]).clip(0,255).astype(np.uint8),'RGBA'); d=ImageDraw.Draw(a)
        d.ellipse(f(rd-4),fill=(6,6,7,255)); fa=(L if on else (13,13,15)); d.ellipse(f(rd-6),fill=fa+(255,)); d.ellipse(f(rd*.56),fill=(_esc(L,.74) if on else (22,22,25))+(255,))
        nm,g0,g1=(9,135,405) if g else (7,135,405); r1=rd-10
        if not on: d.arc(f(r1),g0+(g1-g0)*(nm-2)/(nm-1),g1,fill=(222,24,34,255),width=int(4*Q))
        for k in range((nm-1)*5+1):
            v=np.radians(g0+(g1-g0)*k/((nm-1)*5)); c0,s0=np.cos(v),np.sin(v); mj=k%5==0; z=(10 if mj else 5)*(1.35 if g else 1); d.line(((cx+c0*r1)*Q,(cy+s0*r1)*Q,(cx+c0*(r1-z))*Q,(cy+s0*(r1-z))*Q),fill=(255,255,255,255),width=int((2.4 if mj else 1.1)*Q))
        fn=ImageFont.truetype(os.path.dirname(os.path.abspath(__file__))+'/letras/Inter_24pt-Medium.ttf',int((25 if g else 15)*Q)); rn=r1-(31 if g else 20)
        for k in range(nm): v=np.radians(g0+(g1-g0)*k/(nm-1)); d.text(((cx+np.cos(v)*rn)*Q,(cy+np.sin(v)*rn)*Q),str(k),font=fn,fill=(255,255,255,255),anchor='mm')
        v=np.radians(g0+(g1-g0)*(.80 if on else .29)); c0,s0=np.cos(v),np.sin(v); ri,ro=rd*.56,r1-3; e=2.6 if g else 2; d.polygon([((cx+c0*ri-s0*e)*Q,(cy+s0*ri+c0*e)*Q),((cx+c0*ro-s0*.8)*Q,(cy+s0*ro+c0*.8)*Q),((cx+c0*ro+s0*.8)*Q,(cy+s0*ro-c0*.8)*Q),((cx+c0*ri+s0*e)*Q,(cy+s0*ri-c0*e)*Q)],fill=((255,255,255) if on else (236,30,38))+(255,))
    elif n=='porsche': rr(1,fill=(L if on else (14,14,16))+(255,),outline=((255,170,170) if on else (150,154,162))+(255,),width=int(1.8*Q))
    elif n=='digital_ambar':                   # a moldura e um numero gigante de visor: seis segmentos acesos
        c=(255,150,20); e,gp,o=(9,3,8) if tipo!='r' else (4,2,3); x0,x1,y0,y1,ym=o,w-o,o,h-o,h/2; d.rectangle((0,0,W,H),fill=(9,5,0,236))
        if on: d.rectangle(((x0+e+gp)*Q,(y0+e+gp)*Q,(x1-e-gp)*Q,(y1-e-gp)*Q),fill=(255,158,30,255) if tipo!='r' else (150,82,0,255))
        def hz(y): return [(x0+gp+e/2,y),(x0+gp+e,y-e/2),(x1-gp-e,y-e/2),(x1-gp-e/2,y),(x1-gp-e,y+e/2),(x0+gp+e,y+e/2)]
        def vt(x,a_,b_): return [(x,a_+gp),(x+e/2,a_+gp+e/2),(x+e/2,b_-gp-e/2),(x,b_-gp),(x-e/2,b_-gp-e/2),(x-e/2,a_+gp+e/2)]
        l,r_,t,b=x0+e/2,x1-e/2,y0+e/2,y1-e/2; S6=[hz(t),hz(b)]+([vt(l,t,ym),vt(r_,t,ym),vt(l,ym,b),vt(r_,ym,b)] if tipo!='r' else [vt(l,t,b),vt(r_,t,b)]); lz=Image.new('L',a.size); dl=ImageDraw.Draw(lz)
        for z in S6: dl.polygon(_q(z),fill=255)
        g=Image.new('RGBA',a.size,c+(0,)); g.putalpha(lz.filter(ImageFilter.GaussianBlur(3.4*Q)).point(lambda v:int(v*.6))); a.alpha_composite(g); d=ImageDraw.Draw(a)
        for z in S6: d.polygon(_q(z),fill=((255,206,110) if on else c)+(255,))
    elif n=='carbono':
        md.rounded_rectangle((2*Q,2*Q,W-2*Q,H-2*Q),r*Q*.6,fill=255); g=_carbono(w,h,Q,6)[...,None]*np.array((1,1.02,1.08))
        a=_grad(w,h,m,_clar(L,.12),_esc(L,.55)) if on else Image.fromarray(np.dstack([g.clip(0,255),np.asarray(m)]).astype(np.uint8),'RGBA'); d=ImageDraw.Draw(a); rr(2,outline=((255,150,150) if on else (134,140,150))+(255,),width=2*Q)
        if tipo!='r':
            for x0 in(17,w-17):
                for y0 in(17,h-17): d.ellipse(((x0-5)*Q,(y0-5)*Q,(x0+5)*Q,(y0+5)*Q),fill=(172,178,188,255),outline=(60,64,72,255),width=Q); d.line(((x0-3)*Q,(y0-3)*Q,(x0+3)*Q,(y0+3)*Q),fill=(60,64,72,255),width=int(1.4*Q))
    elif n=='couro':
        md.rounded_rectangle((2*Q,2*Q,W-2*Q,H-2*Q),r*Q,fill=255); a=_grad(w,h,m,(226,150,80) if on else (104,58,32),(186,106,42) if on else (66,34,18)); q=np.random.default_rng(3).normal(0,1,(h*2,w*2)); q=np.asarray(Image.fromarray(((q*40)+128).clip(0,255).astype(np.uint8)).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))).astype(float)-128
        z=np.asarray(a).astype(float); z[...,:3]+=q[...,None]*.9; a=Image.fromarray(z.clip(0,255).astype(np.uint8),'RGBA'); d=ImageDraw.Draw(a); rr(2,outline=(34,16,8,255),width=int(1.6*Q)); e=9 if tipo!='r' else 6; c=(255,240,214,255) if on else (226,176,116,255); rk=max(r-e,4)
        for (xa,ya,xb,yb) in((e+rk,e,w-e-rk,e),(e+rk,h-e,w-e-rk,h-e),(e,e+rk,e,h-e-rk),(w-e,e+rk,w-e,h-e-rk)):
            cp=max(abs(xb-xa),abs(yb-ya)); nn=max(int(cp/11),1)
            for k in range(nn): u0,u1=(k+.18)/nn,(k+.82)/nn; d.line(((xa+(xb-xa)*u0)*Q,(ya+(yb-ya)*u0)*Q,(xa+(xb-xa)*u1)*Q,(ya+(yb-ya)*u1)*Q),fill=c,width=int(2.2*Q))
        for cx,cy,g0 in((e+rk,e+rk,180),(w-e-rk,e+rk,270),(w-e-rk,h-e-rk,0),(e+rk,h-e-rk,90)):
            for k in range(2): d.arc(((cx-rk)*Q,(cy-rk)*Q,(cx+rk)*Q,(cy+rk)*Q),g0+8+k*45,g0+37+k*45,fill=c,width=int(2.2*Q))
    elif n=='trilha':
        k={'p':26,'g':34,'r':12}[tipo]; pt=[(k,2),(w-k,2),(w-2,k),(w-2,h-k),(w-k,h-2),(k,h-2),(2,h-k),(2,k)]; md.polygon(_q(pt),fill=255); a=_grad(w,h,m,_clar(L,.2) if on else (62,70,50),_esc(L,.8) if on else (36,42,30),255 if on else 240); d=ImageDraw.Draw(a); d.line(_q(pt+pt[:2]),fill=((228,244,150) if on else (112,126,80))+(255,),width=int(2.6*Q),joint='curve')
        if tipo!='r':
            for k in range(5): x0=w/2-46+k*19; y0=h-22; d.polygon(_q([(x0,y0),(x0+9,y0),(x0+16,y0+8),(x0+7,y0+8)]),fill=((28,36,10) if on else L)+(255,))
            for x0 in(k and 26,w-26): d.ellipse(((x0-4)*Q,18*Q,(x0+4)*Q,26*Q),fill=(20,24,14,255))
    elif n=='espaco':
        rk=(w/2-3 if tipo!='r' else h/2-2); md.rounded_rectangle((3*Q,3*Q,W-3*Q,H-3*Q),rk*Q,fill=255); a=_grad(w,h,m,_clar(L,.22) if on else (50,64,128),_esc(L,.5) if on else (12,17,46),250 if on else 226); d=ImageDraw.Draw(a); d.rounded_rectangle((3*Q,3*Q,W-3*Q,H-3*Q),rk*Q,outline=((176,220,255) if on else (112,136,222))+(255,),width=int(1.8*Q))
        if tipo!='r':
            rg=np.random.default_rng(w+on); 
            for _ in range(16): x0,y0,s=rg.uniform(30,w-30),rg.uniform(26,h-26),rg.uniform(.5,1.3); d.ellipse(((x0-s)*Q,(y0-s)*Q,(x0+s)*Q,(y0+s)*Q),fill=(255,255,255,120))
    elif n=='quadrinhos':
        s=(8 if tipo!='r' else 4); pt=[(3,6),(w-s-5,3),(w-s-3,h-s-6),(6,h-s-3)]; d.polygon(_q([(x+s,y+s) for x,y in pt]),fill=(10,10,14,255)); md.polygon(_q(pt),fill=255); b=_grad(w,h,m,*(((250,64,66),L) if on else ((36,66,160),(30,56,140)) if tipo=='r' else ((255,255,255),(255,244,206))))
        dm=Image.new('L',a.size); dd=ImageDraw.Draw(dm); e=11
        if tipo!='r':
            for k in range(int(w/e)+2):
                for j in range(int(h/e)+2):
                    y0=j*e; s0=max(0,(y0/h-.42))*6.2; x0=k*e+(j%2)*e/2
                    if s0>.4: dd.ellipse(((x0-s0)*Q,(y0-s0)*Q,(x0+s0)*Q,(y0+s0)*Q),fill=70 if on else 105)
        g=Image.new('RGBA',a.size,((120,0,16) if on else (255,176,30))+(0,)); g.putalpha(ImageChops.multiply(dm,m)); b.alpha_composite(g); a.alpha_composite(b); ImageDraw.Draw(a).line(_q(pt+pt[:2]),fill=(10,10,14,255),width=int((4.4 if tipo!='r' else 3)*Q),joint='curve')
    else: rr(0,fill=(L if on else (20,23,30))+(255 if on else 225,))      # painel, estacao do radio
    return _fim(a,w,h)
def fundo_tema(n):
    W,H=1280,480; L=np.array(TEMAS[n]['lar'],float); y,x=np.mgrid[0:H,0:W].astype(float); rnd=np.random.default_rng(7); luz=lambda cx,cy,rx,ry:np.exp(-(((x-cx)/rx)**2+((y-cy)/ry)**2))[...,None]; a=np.zeros((H,W,3)); C=np.array
    def risca(f,blur=0):
        im=Image.new('L',(W*2,H*2)); f(ImageDraw.Draw(im)); im=im.resize((W,H),Image.LANCZOS); im=im.filter(ImageFilter.GaussianBlur(blur)) if blur else im; return np.asarray(im).astype(float)[...,None]/255
    if n in('simples','carro'): a=C((16,17,20.))+luz(300,60,760,360)*C((26,27,31))+luz(1100,460,600,260)*L*.10
    elif n=='gta':                             # por do sol com morros, predios e palmeiras (desenho proprio)
        t=np.clip(y/360,0,1)[...,None]; a=C((44,26,84.))*(1-t)+C((226,92,96))*t; t2=np.clip((y-190)/170,0,1)[...,None]; a=a*(1-t2)+C((255,176,84))*t2; so=np.clip(92-np.hypot(x-880,y-270),0,1)[...,None]; a=a+luz(880,270,330,190)*C((90,56,10)); a=a*(1-so)+C((255,232,170))*so
        mr=330-34*np.sin(x[0]/150+.6)-20*np.sin(x[0]/61+2)-8*np.sin(x[0]/23); a=np.where((y>mr)[...,None],C((104,48,86.)),a)
        def pr(d):
            q=np.random.default_rng(11); px=0
            while px<W:
                lp=int(q.integers(24,62)); hp=int((q.integers(40,96) if not 420<px<800 else q.integers(90,200))*(.9)); d.rectangle((px*2,(430-hp)*2,(px+lp)*2,H*2),fill=255)
                if hp>120: d.rectangle(((px+lp/2-1)*2,(430-hp-24)*2,(px+lp/2+1)*2,(430-hp)*2),fill=255)
                px+=lp+int(q.integers(0,7))
        p1=risca(pr); a=a*(1-p1)+C((46,24,58.))*p1; jn=((x%9<3)&(y%13<4)&(rnd.random((H//13+1,W//9+1))[(y//13).astype(int),(x//9).astype(int)]>.62))[...,None]; a=np.where(jn&(p1>.9)&(y<425)[...,None],C((236,170,92.)),a)
        def pm(d):
            for bx,by,al,tb in((92,470,300,40),(212,476,214,-26),(1196,472,318,-46),(1078,478,206,22)):
                tx,ty=bx+tb,by-al; n0=26
                for j in range(n0): u0,u1=j/n0,(j+1)/n0; gx=lambda u:bx+tb*u*u; d.line((gx(u0)*2,(by-al*u0)*2,gx(u1)*2,(by-al*u1)*2),fill=255,width=int((9-4*u0)*2))
                for g_ in(-172,-148,-120,-92,-62,-34,-8,18,-196,162):
                    r_=np.radians(g_); lf=al*.36; Pq=[(tx+np.cos(r_)*lf*s_,ty+np.sin(r_)*lf*s_+lf*.62*s_*s_) for s_ in np.linspace(0,1,13)]
                    for j,(qx,qy) in enumerate(Pq[:-1]): nx,ny=Pq[j+1]; e_=lf*.17*np.sin(np.pi*min(1,(j+1.5)/13))+1; d.polygon([(qx*2,(qy-1)*2),(nx*2,(ny-1)*2),(nx*2,(ny+e_)*2),(qx*2,(qy+e_*.8)*2)],fill=255)
        p2=risca(pm); ch=np.clip((y-440)/30,0,1)[...,None]; a=a*(1-ch)+C((12,8,18.))*ch; a=a*(1-p2)+C((10,7,16.))*p2; a=a*(1-.45*luz(640,240,560,190))
    elif n=='vidro': a=C((16,14,42.))+luz(180,60,420,300)*C((96,40,190))+luz(1080,430,460,300)*C((10,110,170))+luz(720,20,340,190)*C((190,50,130))+luz(560,470,380,170)*C((40,60,190)); a*=.78
    elif n=='painel':
        a=C((13,14,17.))+luz(640,520,760,300)*C((34,20,12)); f=lambda d:[d.arc((1280-z,1010-z,1280+z,1010+z),180,360,fill=200,width=3) for z in range(420,1500,150)]; b=risca(f); a=a+b*C((30,31,36))+risca(f,7)*L*.10
    elif n=='neon':
        hz=300; a=C((13,6,34.))+luz(640,hz,620,150)*C((120,16,110)); so=((x-640)**2+(y-hz+10)**2<150**2)&(y<hz)&~((y>hz-95)&((y-hz+95)%19<6)); t=np.clip((y-150)/150,0,1)[...,None]; a=np.where(so[...,None],(C((255,190,60))*(1-t)+C((255,40,150))*t)*.62,a)
        def g(d):
            for k in range(-30,31): d.line((1280+k*36,hz*2,1280+k*300,H*2),fill=210,width=3)
            for k in range(1,14): yy=hz*2+(H-hz)*2*(k/13)**2.1; d.line((0,yy,W*2,yy),fill=210,width=3)
            d.line((0,hz*2,W*2,hz*2),fill=255,width=4)
        a=np.where((y>=hz)[...,None],C((10,5,26.)),a)+risca(g)*C((0,140,190))*.75+risca(g,5)*C((0,150,220))*.6
    elif n=='retro': a=C((13,8,2.))+luz(640,240,760,330)*C((30,18,4)); a=a*(np.where((y%4<1)|(x%4<1),.55,1.12))[...,None]
    elif n.startswith('esportivo'):
        if n=='esportivo_preto':                  # so preto, com as faixas laranja
            u_=x+y*.45
            for c0,z in((930,46),(1000,14)): a=np.where(((u_>c0+90)&(u_<c0+90+z))[...,None],L*.9,a)
            return Image.fromarray(a.clip(0,255).astype(np.uint8))
        pt=n=='esportivo_grafite'; a=C((15,16,18.))+luz(300,90,620,320)*C((34,35,38)) if pt else C((11,17,44.))+luz(300,90,620,320)*C((16,26,66)); u_=x+y*.45
        for c0,z,c in((930,46,L),(1000,14,L),(1036,120,(52,54,60) if pt else (20,32,84)),(330,8,(120,124,132) if pt else (60,80,150))): a=np.where(((u_>c0+90)&(u_<c0+90+z))[...,None],C(c,float)*.8,a)
    elif n=='minimalista': a=C((9,9,11.))+luz(640,-60,900,260)*C((26,27,31))
    elif n=='branco': a=C((52,64,86.))+luz(260,40,700,380)*C((66,80,104))+luz(1120,470,560,320)*C((0,38,86)); a*=.62
    elif n=='losango':
        a=C((17,18,20.))
        def f(d):
            for k in range(-2,16):
                for j in range(-1,5): cx,cy=k*190+(j%2)*95,j*250+60; d.polygon([(cx,cy-155),(cx+82,cy),(cx,cy+155),(cx-82,cy)],outline=230,width=4)
        a=a+risca(f)*C((34,31,16))+luz(640,240,520,260)*C((30,25,6))+risca(f)*luz(640,240,420,220)*L*.26
    elif n=='digital90':
        a=C((2,9,9.))+luz(640,300,760,280)*C((0,24,20)); gr=((x%40<1)|(y%40<1))[...,None]; a=a+gr*C((0,20,17)); im=Image.new('RGB',(W*2,H*2)); d=ImageDraw.Draw(im)
        for k in range(64):
            t=k/63; h0=(70+210*t**1.7); x0=(24+k*19.4)*2; c=(230,44,30) if k>=52 else (240,170,30) if k>=44 else (0,200,152); d.polygon([(x0,(H-14)*2),(x0+26,(H-14)*2),(x0+26,(H-14-h0)*2),(x0,(H-14-h0+4)*2)],fill=tuple(int(v*(.30 if k<38 else .16)) for v in c))
        a=a+np.asarray(im.resize((W,H),Image.LANCZOS)).astype(float); a*=np.where(y%3<1,.72,1.06)[...,None]
    elif n=='porsche':
        q=np.asarray(Image.fromarray((rnd.normal(128,40,(H,W))).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1))).astype(float)[...,None]-128; a=(C((26,26,28.))+q*.30)*(.5+.7*luz(640,150,820,300))
        cx,cy=640,250; rr_=np.maximum(((x-cx)/655)**2,0)+((y-cy)/212)**2+.0*x; dn=(rr_<1)[...,None]; bd=np.clip(1-np.abs(np.sqrt(rr_)-1)*70,0,1)[...,None]; a=np.where(dn,C((7,7,8.))+luz(640,250,560,170)*C((9,9,10)),a); a=a*(1-bd)+bd*(C((74,76,82.))*(.55+.75*luz(640,40,620,120)))
    elif n=='digital_ambar':
        a=C((9,5,0.))+luz(640,250,700,260)*C((15,8,0)); im=Image.new('RGBA',(W,H),(0,0,0,0)); px=40
        for ch in '8888:88': z=segmento(ch,30 if ch!=':' else 14,48,(255,150,20),8,(200 if ch!=':' else 70,340)); im.alpha_composite(z,(px,96)); px+=z.width+(-6 if ch!=':' else -10)
        a=a+np.asarray(im.split()[3]).astype(float)[...,None]/255*C((255,150,20.))*.085; a*=np.where((y%3<1)|(x%3<1),.70,1.10)[...,None]
    elif n=='carbono': a=_carbono(W,H,1,9)[...,None]*C((.92,.94,1.))*(.55+.75*luz(640,160,720,330))+luz(1180,470,420,170)*C((70,4,10))+luz(90,470,360,150)*C((46,2,8))
    elif n=='couro':
        q=np.asarray(Image.fromarray((rnd.normal(128,40,(H,W))).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0))).astype(float)[...,None]-128; a=(C((80,43,24.))+q*C((.62,.42,.3)))*(.42+.62*luz(640,210,760,330))
        def f(d):
            for yy in(66,H-12):
                for k in range(0,W,17): d.line(((k+3)*2,yy*2,(k+13)*2,yy*2),fill=255,width=6)
        b=risca(f); a=a*(1-.5*np.roll(b,2,0))*(1-b)+b*C((214,160,100))*.8
    elif n=='trilha':
        t=sum(A*np.sin(x/p+f1)*np.cos(y/q+f2) for A,p,q,f1,f2 in((1.,210,130,.4,1.1),(.6,95,170,2.,.3),(.42,150,62,1.2,2.4),(.25,60,80,.7,.9))); v=(t*5.2)%1; ln=np.clip(1-np.minimum(v,1-v)/.05,0,1)[...,None]; a=C((26,32,20.))+luz(260,120,560,300)*C((26,32,12))+luz(1100,430,520,260)*C((34,26,8))+t[...,None]*C((4,5,2.))+ln*C((40,48,24))
    elif n=='espaco':
        a=C((5,7,20.))+luz(300,120,520,260)*C((28,16,74))+luz(900,60,480,240)*C((6,34,86))+luz(620,430,600,170)*C((30,8,52)); st=Image.new('L',(W*2,H*2)); d=ImageDraw.Draw(st)
        for _ in range(420): x0,y0,s=rnd.uniform(0,W*2),rnd.uniform(0,H*2),rnd.choice((1,1,1,1.6,2.4)); d.ellipse((x0-s,y0-s,x0+s,y0+s),fill=int(rnd.uniform(70,255)))
        a=a+np.asarray(st.resize((W,H),Image.LANCZOS)).astype(float)[...,None]*C((.8,.86,1.))
        cx,cy,rp=1130,560,250; ds=np.hypot(x-cx,y-cy); lz=np.clip(((x-cx)*-.55+(y-cy)*-.83)/rp,-.1,1)[...,None]; fx=(np.sin((y+x*.25)/13)*.5+.5)[...,None]; pl=(C((214,104,46))*(1-fx*.35)+C((120,40,50))*fx*.35)*(.10+.72*lz); al=np.clip(rp-ds,0,1)[...,None]; a=a*(1-al)+pl*al+np.exp(-np.clip(ds-rp,0,None)/13)[...,None]*(ds>rp)[...,None]*C((120,60,34))*.7
    elif n=='quadrinhos':
        an=np.arctan2(y-300,x-640); r0=(np.sin(an*16)>0)[...,None]; a=np.where(r0,C((26,56,150.)),C((18,40,116.))); e=16; gx=(x+(y//e%2)*e/2)%e-e/2; gy=y%e-e/2; s0=np.clip((np.hypot(x-640,(y-300)*1.5)-300)/90,0,6.4); a=np.where((np.hypot(gx,gy)<s0)[...,None],a*.52,a)
    return Image.fromarray((a+rnd.normal(0,.9,(H,W,1))).clip(0,255).astype(np.uint8))
