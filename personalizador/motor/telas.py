# menu novo, icones de todas as telas, assinatura da versao e barra preta: mesmos tamanhos do original, so muda o desenho
import os,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import extras
AQ=os.path.dirname(os.path.abspath(__file__)); G=json.load(open(AQ+'/icones_telas.json'))
MENUS={'':'Do tema','apps':'Aplicativos','circulos':'Círculos','vidro':'Vidro','colunas':'Colunas','contorno':'Contorno','etiqueta':'Etiqueta'}; FORA_COR=('apps','circulos','contorno')
B=(255,255,255); esc=lambda c,f:tuple(int(v*f) for v in c); cla=lambda c,f:tuple(int(v+(255-v)*f) for v in c); lum=lambda c:.3*c[0]+.59*c[1]+.11*c[2]
def _ret(w,h,cx,r,q=4,borda=0):                # mascara de retangulo arredondado (ou so a borda)
    m=Image.new('L',(w*q,h*q),0); d=ImageDraw.Draw(m); x=[v*q for v in cx]; x[2]-=1; x[3]-=1
    if borda: d.rounded_rectangle(x,r*q,outline=255,width=round(borda*q))
    else: d.rounded_rectangle(x,r*q,fill=255)
    return m.resize((w,h),Image.LANCZOS)
def _grad(w,h,a,b,y0=0,y1=None):
    y1=h if y1 is None else y1; t=((np.arange(h)-y0)/max(1,y1-y0)).clip(0,1)[:,None,None]; g=np.array(a,float)[None,None]*(1-t)+np.array(b,float)[None,None]*t; return Image.fromarray(np.repeat(g,w,1).clip(0,255).astype(np.uint8),'RGBA')
def _poe(o,g,m): g=g.copy(); g.putalpha(Image.fromarray((np.asarray(g.split()[3]).astype(float)*np.asarray(m)/255).astype(np.uint8))); o.alpha_composite(g)
def menu(e,w,h,on,L,claro=False):              # 197x274 (icone em 98) e 295x373 (icone em 146); o nome fica embaixo
    o=Image.new('RGBA',(w,h),(0,0,0,0)); gd=w>250; cy=146 if gd else 98; f=(250,250,252) if claro else (18,20,26); f2=(226,229,235) if claro else (38,42,52); li=(20,22,28) if claro else B; so=lambda c,a:Image.new('RGBA',(w,h),tuple(c)+(a,)); L2=esc(L,.62)
    if e=='apps':
        z=196 if gd else 138; c=(w/2-z/2,cy-z/2,w/2+z/2,cy+z/2); s=_ret(w,h,(c[0],c[1]+7,c[2],c[3]+7),z*.25).filter(ImageFilter.GaussianBlur(7)); _poe(o,so((0,0,0),110),s); _poe(o,_grad(w,h,cla(L,.18)+(255,) if on else f2+(248,),esc(L,.74)+(255,) if on else f+(248,),c[1],c[3]),_ret(w,h,c,z*.25)); _poe(o,so(li,70 if on else 40),_ret(w,h,c,z*.25,borda=1.6))
    elif e=='circulos':
        z=206 if gd else 148; c=(w/2-z/2,cy-z/2,w/2+z/2,cy+z/2)
        if on: _poe(o,so(L,150),_ret(w,h,c,z/2).filter(ImageFilter.GaussianBlur(9)))
        _poe(o,_grad(w,h,cla(L,.12)+(255,),esc(L,.76)+(255,),c[1],c[3]) if on else so(f,225),_ret(w,h,c,z/2)); _poe(o,so(cla(L,.5) if on else li,200 if on else 95),_ret(w,h,c,z/2,borda=3))
    elif e=='vidro':
        r=30 if gd else 24; m=_ret(w,h,(1,1,w-1,h-1),r); _poe(o,so((10,12,16),70),m); _poe(o,_grad(w,h,(L if on else li)+(235 if on else 62,),(L2 if on else li)+(205 if on else 14,)),m); _poe(o,_grad(w,h,B+(60,),B+(0,),0,h*.42),m); _poe(o,_grad(w,h,li+(190,),li+(45,)),_ret(w,h,(1,1,w-1,h-1),r,borda=1.8))
    elif e=='colunas':
        m=_ret(w,h,(0,0,w,h),6); _poe(o,_grad(w,h,(L if on else f)+(60 if on else 40,),(esc(L,.8) if on else f)+(250 if on else 225,)),m); _poe(o,so(L if not on else B,255),_ret(w,h,(w*.5-(34 if gd else 24),h-14,w*.5+(34 if gd else 24),h-9),2.5)) ; _poe(o,_grad(w,h,li+(0,),li+(70,)),_ret(w,h,(0,0,w,h),6,borda=1.3))
    elif e=='contorno':
        r=34 if gd else 26; c=(5,5,w-5,h-5)
        if on: _poe(o,so(L,170),_ret(w,h,c,r,borda=6).filter(ImageFilter.GaussianBlur(5))); _poe(o,so(L,38),_ret(w,h,c,r))
        else: _poe(o,so(f,120),_ret(w,h,c,r))
        _poe(o,so(L if on else li,255 if on else 105),_ret(w,h,c,r,borda=3.4 if on else 2))
    elif e=='etiqueta':
        r=24 if gd else 18; m=_ret(w,h,(0,0,w,h),r); y=262 if gd else 180; _poe(o,_grad(w,h,f2+(235,),f+(235,),0,y),m); k=np.asarray(m).copy(); k[:y]=0; _poe(o,_grad(w,h,cla(L,.08)+(255,),esc(L,.78)+(255,),y,h) if on else so(li,26),k); 
        if on: _poe(o,so(L,255),_ret(w,h,(1,1,w-1,h-1),r,borda=3))
    return o
def cores_menu(T,A):                           # cor do icone e do nome combinando com o desenho novo
    e=T['menu']; L=T['lar']; b=T.get('mi',B)
    if e in('contorno','etiqueta') and not A.get('mia'): T['mia']=L
    elif not A.get('mia'): T['mia']=(18,20,26) if lum(L)>172 else B
    if e in('apps','circulos') and not A.get('tx') and lum(T.get('tx',B))<140: T['tx']=B      # nome fica sobre o papel de parede
    if not A.get('txa'): T['txa']=B if e=='contorno' else T.get('tx',B) if e in FORA_COR else (18,20,26) if lum(L)>172 else B
    T['cy']=(98,146); T['z']=tuple(round(v*T.get('fator',1)) for v in((74,112) if e in('apps','circulos') else (84,124)))
_C={}
def fig(n,z,cor,al=255,marca=None):
    k=(n,z,cor,al,marca)
    if k not in _C:
        i=Image.open(marca if n=='renault' and marca else f'{AQ}/icones/{n}.png').convert('RGBA').resize((z,z),Image.LANCZOS); a=Image.new('RGBA',(z,z),tuple(cor)+(0,)); a.putalpha(i.split()[3].point(lambda v:v*al//255)); _C[k]=a
    return _C[k]
def vinil(z,L,marca):                          # disco com o simbolo no meio; o radio pode girar esta imagem
    q=4; c=z*q/2; a=Image.new('RGBA',(z*q,z*q),(0,0,0,0)); d=ImageDraw.Draw(a); ci=lambda r,**k:d.ellipse((c-r,c-r,c+r,c+r),**k); R=c-2; ci(R,fill=(17,18,21,255)); 
    for j in range(16): ci(R*(.97-.034*j),outline=(44,46,52,255) if j%4 else (66,69,77,255),width=3)
    y,x=np.mgrid[0:z*q,0:z*q]; v=np.arctan2(y-c,x-c); br=(np.cos(2*(v+.7)).clip(0,1)**14*52); h=np.hypot(x-c,y-c)<R; g=Image.new('RGBA',a.size,B+(0,)); g.putalpha(Image.fromarray((br*h).astype(np.uint8))); a.alpha_composite(g); d=ImageDraw.Draw(a); ci(R*.42,fill=tuple(L)+(255,)); ci(R*.42,outline=(12,13,16,255),width=5); t=round(R*.56); a.alpha_composite(fig('renault',t,B if lum(L)<172 else (18,20,26),marca=marca),(round(c-t/2),round(c-t/2))); return a.resize((z,z),Image.LANCZOS)
def celular(w,h,ic,con,on,L,ic_cor):
    o=Image.new('RGBA',(w,h),(0,0,0,0)); c=(5,4,w-5,h-4); _poe(o,_grad(w,h,(40,44,54,240),(16,18,23,240)),_ret(w,h,c,24)); 
    if on: _poe(o,Image.new('RGBA',(w,h),tuple(L)+(60,)),_ret(w,h,c,24))
    _poe(o,Image.new('RGBA',(w,h),(tuple(L) if on else (150,156,168))+(255,)),_ret(w,h,c,24,borda=3.4 if on else 2.4)); _poe(o,Image.new('RGBA',(w,h),(150,156,168,255)),_ret(w,h,(w/2-19,16,w/2+19,22),3)); o.alpha_composite(fig(ic,82,ic_cor),((w-82)//2,82)); o.alpha_composite(fig(con,38,tuple(L) if on else B),((w-38)//2,206)); return o
def balanco(I,L,pan):                          # carro visto de cima (imagem ), com a frente para cima e a cabine embaixo da area da bolinha
    assert [I[k].size for k in(0,1,2,3,7)]==[(990,440),(225,225),(20,20),(71,49),(49,71)]
    e=.232; c=Image.open(AQ+'/carro_de_cima.png').convert('RGB'); cx,cy=900,469; c=c.crop((10,50,1658,888)); cx-=10; cy-=50; w,h=c.size; c=c.rotate(-90,expand=True); X,Y=h-cy,cx; c=c.resize((round(h*e),round(w*e)),Image.LANCZOS)
    a=np.asarray(c).astype(float)/255; v=(a.max(-1)**.78)[...,None]; a=a/np.maximum(a.max(-1,keepdims=True),1e-6)*v if tuple(L)==(255,122,26) else np.array(L,float)/255*v+(1-np.array(L,float)/255)*((a[...,1:2]-.55)/.45).clip(0,1)*.7
    p=Image.new('RGB',(990,440),tuple(pan)); x,y=round(376.5-X*e),round(209.5-Y*e); b=np.asarray(p).astype(float)/255; k=np.zeros_like(b); H=min(440-max(y,0),c.height+min(y,0)); k[max(y,0):max(y,0)+H,x:x+c.width]=a[-min(y,0):-min(y,0)+H]; o=Image.fromarray(((1-(1-b)*(1-k.clip(0,1)))*255+.5).astype(np.uint8)).convert('RGBA'); t={0:o}
    q=4; m=Image.new('RGBA',(225*q,225*q),B+(0,)); d=ImageDraw.Draw(m); z=225*q-1; u=30*q
    d.line((z/2,10*q,z/2,z-10*q),fill=B+(85,),width=q); d.line((10*q,z/2,z-10*q,z/2),fill=B+(85,),width=q)
    for sx in(0,1):
        for sy in(0,1): X0,Y0=(z-2*q if sx else 2*q),(z-2*q if sy else 2*q); d.line((X0,Y0+(-u if sy else u),X0,Y0,X0+(-u if sx else u),Y0),fill=B+(215,),width=3*q,joint='curve')
    t[1]=m.resize((225,225),Image.LANCZOS); g=Image.new('RGBA',(80,80),B+(0,)); d=ImageDraw.Draw(g); d.ellipse((1,1,78,78),fill=(12,13,16,255)); d.ellipse((8,8,71,71),fill=B+(255,)); t[2]=g.resize((20,20),Image.LANCZOS)
    for k in range(3,11):                      # setas brancas com sombra; apertada fica na cor do tema
        s=I[k].split()[3]; a=Image.new('RGBA',I[k].size,(0,0,0,0)); a.putalpha(s.filter(ImageFilter.GaussianBlur(3)).point(lambda v:min(255,int(v*1.1)))); f=Image.new('RGBA',I[k].size,(B if k%2 else tuple(L))+(0,)); f.putalpha(s); a.alpha_composite(f); t[k]=a
    return t
BARRAS={'':'Original','preto':'Preto','cartoes':'Cartões','clio':'Silhueta do carro','raiox':'Carro por dentro','degrade':'Degradê','neon':'Neon','esportiva':'Esportiva','vidro':'Vidro'}
TRILHOS={'':'Original','fina':'Fina','grossa':'Grossa','cheia':'Cheia','blocos':'Blocos','pontos':'Pontos','esportiva':'Esportiva','neon':'Neon'}
BOTOES={'':'Original','cheio':'Círculo cheio','quadro':'Quadrado','limpo':'Só o ícone','contorno':'Contorno'}
CXS=(112,374,634,887,1133)
def fundo_barra(e,L):                          # 1280x480; hora em cima, 5 botoes no meio (centro em y 224) e 2 controles (y 335 e 415)
    W,H=1280,480; o=Image.new('RGBA',(W,H),(0,0,0,255)); L=tuple(L); q=2; C=[(20,60,600,160)]+[(x-112,172,x+112,300) for x in CXS]+[(20,310,1260,450)]; C=[(max(8,a),b,min(1272,c),d) for a,b,c,d in C]
    if e=='cartoes':
        for c in C[1:]: _poe(o,Image.new('RGBA',(W,H),(30,32,39,255)),_ret(W,H,c,22,q)); _poe(o,Image.new('RGBA',(W,H),B+(26,)),_ret(W,H,c,22,q,borda=1.5))
    elif e in('clio','esportiva'):
        if e=='esportiva':
            m=Image.new('L',(W*q,H*q),0); d=ImageDraw.Draw(m)
            for k,(x,w) in enumerate(((760,70),(850,34),(904,14))): d.polygon([((x+w+130)*q,0),((x+130)*q,0),((x-200)*q,H*q),((x-200+w)*q,H*q)],fill=(255,150,90)[k])
            m=m.resize((W,H),Image.LANCZOS); f=np.linspace(1,.16,H)[:,None]; _poe(o,Image.new('RGBA',(W,H),L+(255,)),Image.fromarray((np.asarray(m)*f*np.where(np.arange(H)[:,None]>164,.42,1)).astype(np.uint8)))
        s=Image.open(AQ+'/silhueta.png').convert('L'); s=s.crop(s.point(lambda v:255 if v>60 else 0).getbbox()); w=430 if e=='clio' else 0
        if w: s=s.resize((w,round(w*s.height/s.width)),Image.LANCZOS); a=Image.new('RGBA',s.size,L+(0,)); a.putalpha(s); o.alpha_composite(a,(800,164-s.height)); ImageDraw.Draw(o).line((20,167,1260,167),fill=L+(255,),width=2)
    elif e=='raiox':                           # a imagem do carro visto de cima, bem escura, atras de tudo
        c=Image.open(AQ+'/carro_de_cima.png').convert('L').crop((10,50,1658,888)); c=c.resize((1180,round(1180*c.height/c.width)),Image.LANCZOS); y=(c.height-H)//2; m=Image.new('L',(W,H),0); m.paste(c.crop((0,y,1180,y+H)),(50,0)); _poe(o,Image.new('RGBA',(W,H),L+(255,)),m.point(lambda v:int(v*.36)))
    elif e=='degrade': o=_grad(W,H,(0,0,0,255),esc(L,.62)+(255,),90,H)
    elif e=='neon':
        for c in C[1:]: _poe(o,Image.new('RGBA',(W,H),L+(210,)),_ret(W,H,c,20,q,borda=5).filter(ImageFilter.GaussianBlur(5))); _poe(o,Image.new('RGBA',(W,H),cla(L,.45)+(255,)),_ret(W,H,c,20,q,borda=2))
    elif e=='vidro':
        y,x=np.mgrid[0:H,0:W]; g=np.exp(-((x-1080)/520)**2-((y-60)/300)**2)[...,None]; g2=np.exp(-((x-160)/460)**2-((y-430)/260)**2)[...,None]; o=Image.fromarray((np.array((20,23,31.))+np.array(L,float)*g*.42+np.array((70,86,120.))*g2*.6).clip(0,255).astype(np.uint8)).convert('RGBA')
        for c in C[1:]: _poe(o,_grad(W,H,B+(52,),B+(14,),c[1],c[3]),_ret(W,H,c,24,q)); _poe(o,Image.new('RGBA',(W,H),B+(84,)),_ret(W,H,c,24,q,borda=1.4))
    o.putalpha(255); return o
def trilhos(e,L):                              # 28 trilho e 29 parte cheia (947x54), 30 botao (38x54)
    q=4; w,h=947,54; L=tuple(L); x0,x1=8,939; fr=(74,78,88); O=(255,)
    def b(on):
        a=Image.new('RGBA',(w*q,h*q),(0,0,0,0)); d=ImageDraw.Draw(a); c=(L if on else fr)+O; al={'fina':4,'grossa':24,'cheia':44,'neon':4}.get(e)
        if al: d.rounded_rectangle((x0*q,(27-al/2)*q,x1*q,(27+al/2)*q),al/2*q,fill=c if e!='neon' else (cla(L,.55) if on else esc(L,.34))+O)
        elif e=='blocos':
            for k in range(40): u=(x1-x0)/40; d.rounded_rectangle(((x0+k*u+1)*q,16*q,(x0+(k+1)*u-4)*q,38*q),3*q,fill=c)
        elif e=='pontos':
            for k in range(47): r=5.4 if on else 3.6; x=x0+6+k*(x1-x0-12)/46; d.ellipse(((x-r)*q,(27-r)*q,(x+r)*q,(27+r)*q),fill=c)
        elif e=='esportiva':
            for k in range(36): u=(x1-x0-12)/36; x=x0+k*u; d.polygon([((x+12)*q,13*q),((x+u+7)*q,13*q),((x+u-5)*q,41*q),(x*q,41*q)],fill=c)
        if e=='neon' and on: g=Image.new('RGBA',a.size,L+(0,)); g.putalpha(a.split()[3].filter(ImageFilter.GaussianBlur(4*q)).point(lambda v:min(255,int(v*2.2)))); g.alpha_composite(a); a=g
        return a.resize((w,h),Image.LANCZOS)
    a=Image.new('RGBA',(38*q,h*q),(0,0,0,0)); d=ImageDraw.Draw(a); bo=lambda r,c:d.ellipse(((19-r)*q,(27-r)*q,(19+r)*q,(27+r)*q),fill=tuple(c)+O)
    if e in('blocos','esportiva'): d.rounded_rectangle((16*q,6*q,22*q,48*q),3*q,fill=B+O)
    elif e=='neon':
        bo(8,B); g=Image.new('RGBA',a.size,L+(0,)); g.putalpha(a.split()[3].filter(ImageFilter.GaussianBlur(4*q)).point(lambda v:min(255,int(v*2.2)))); g.alpha_composite(a); a=g
    else: r={'fina':10,'grossa':16,'cheia':18,'pontos':12}[e]; bo(r,B); (bo(r*.45,L) if e!='cheia' else None)
    return {28:b(0),29:b(1),30:a.resize((38,h),Image.LANCZOS)}
def botoes(e,L,ic,mia):                        # 18-27: papel de parede, apagar tela, mudo, bluetooth e som; o segundo de cada par e o ligado/apertado
    t={}; L=tuple(L)
    for j,n in enumerate(('foto','energia','som','bt','equalizador')):
        for on in(0,1):
            o=Image.new('RGBA',(84,84),(0,0,0,0)); c=(3,3,81,81); r=39 if e in('cheio','contorno') else 22
            if e in('cheio','quadro'): _poe(o,_grad(84,84,cla(L,.12)+(255,),esc(L,.76)+(255,)) if on else _grad(84,84,(66,70,81,255),(43,46,55,255)),_ret(84,84,c,r))
            elif e=='contorno': (_poe(o,Image.new('RGBA',(84,84),L+(70,)),_ret(84,84,c,r)) if on else None); _poe(o,Image.new('RGBA',(84,84),(L if on else B)+(255 if on else 190,)),_ret(84,84,c,r,borda=3))
            z=56 if e=='limpo' else 44; k=(mia if e in('cheio','quadro') else L) if on else ic; o.alpha_composite(fig(n,z,tuple(k)),((84-z)//2,)*2); t[18+2*j+on]=o
    return t
def aplica(n,I,t,T,L,pan,marca,cartao,ambar):
    ic=T.get('ic',B); mia=(18,20,26) if lum(L)>172 else B
    if n=='SystemBar':
        assert I[16].size==(1280,480) and I[28].size==I[29].size==(947,54) and I[30].size==(38,54) and all(I[k].size==(84,84) for k in range(18,28))
        if T.get('barra'): t[16]=fundo_barra(T['barra'],L)
        if T.get('trilho'): t.update(trilhos(T['trilho'],L))
        if T.get('botoes'): t.update(botoes(T['botoes'],L,ic,mia))
    if n=='SetupVersion' and T.get('versao'):  # assinatura no espaco vazio de baixo do painel
        im=(t.get(0) or I[0]).convert('RGBA').copy(); w,h=im.size; s=Image.open(AQ+'/silhueta.png').convert('L'); s=s.crop(s.point(lambda v:255 if v>60 else 0).getbbox()); s=s.resize((330,round(330*s.height/s.width)),Image.LANCZOS); a=Image.new('RGBA',s.size,tuple(L)+(0,)); a.putalpha(s); im.alpha_composite(a,(60,334-s.height//2))
        d=ImageDraw.Draw(im); arq=extras.LETRAS.get(T.get('letra'),extras.LETRAS['inter'])[0]; z=62; f=ImageFont.truetype(f'{AQ}/letras/{arq}',z)
        while f.getlength(T['versao'])>440: z-=2; f=ImageFont.truetype(f'{AQ}/letras/{arq}',z)
        d.text((440,334),T['versao'],font=f,fill=ic+(255,),anchor='lm'); t[0]=im
    if n=='SetupBalance' and T.get('balanco'): t.update(balanco(I,L,pan)); return
    if not T.get('telas'): return
    for k,im in enumerate(I):
        if im is None: continue
        w,h=im.size; a=ambar(im) if n.startswith('Setup') or n in('AuxIn','AuxIn2') else None
        if a is not None and n!='SetupBalance': t[k]=a
        if n in('PlayerAudio','PlayerVideo','PlayerPhoto') and (w,h)==(1280,82): t[k]=cartao(w,h,0,pan+(225,),pan+(245,)); ImageDraw.Draw(t[k]).line((0,1,w,1),fill=tuple(L)+(200,),width=2)
        g=G.get(f'{n}:{k}')
        if not g: continue
        tp=g[0]; o=Image.new('RGBA',(w,h),(255,255,255,0))
        if tp=='fig':                          # mesmo lugar e quase o mesmo tamanho do desenho antigo
            nome,cor,al=g[1],{'n':ic,'s':L,'d':mia,'v':(70,214,110),'r':(255,74,66)}[g[2]],g[3]; b=im.split()[3].point(lambda v:255 if v>60 else 0).getbbox(); z=min(round(max(b[2]-b[0],b[3]-b[1])*g[4]),w,h); x=min(max(round((b[0]+b[2]-z)/2),0),w-z); y=min(max(round((b[1]+b[3]-z)/2),0),h-z); o.alpha_composite(fig(nome,z,tuple(cor),al,marca),(x,y))
        elif tp=='num':
            c=tuple(L if g[2] else ic); f=ImageFont.truetype(f"{AQ}/letras/{extras.LETRAS.get(T.get('letra'),extras.LETRAS['inter'])[0]}",44*4); r=Image.new('RGBA',(w*4,h*4),c+(0,)); d=ImageDraw.Draw(r); q=(w*2-41*4,h*2-41*4,w*2+41*4,h*2+41*4); d.ellipse(q,fill=c+(70 if g[2] else 20,),outline=c+(255 if g[2] else 75,),width=7); b=d.textbbox((0,0),g[1],font=f); hz=d.textbbox((0,0),'0',font=f); d.text((w*2-(b[0]+b[2])/2,h*2-((b[1]+b[3])/2 if g[1] in '*+' else (hz[1]+hz[3])/2)),g[1],font=f,fill=c+(255,)); o=r.resize((w,h),Image.LANCZOS)
        elif tp=='anel': o=_anel(w,h,L if g[1]=='n' else B)
        elif tp=='tecla': o=cartao(w,h,9,(L if g[1] else (44,48,58))+(255,),(esc(L,.7) if g[1] else (30,33,41))+(255,)); (o.alpha_composite(fig(g[2],34,B if not g[1] else mia),((w-34)//2,(h-34)//2)) if len(g)>2 else None)
        elif tp=='toque': o=cartao(w,h,0,tuple(L)+(0,),tuple(L)+(120,))
        elif tp=='bloco': o.alpha_composite(cartao(w,h,16,(L if g[2] else (58,62,73))+(255,),(esc(L,.68) if g[2] else (38,41,50))+(255,))); o.alpha_composite(fig(g[1],54,mia if g[2] else (150,155,166)),((w-54)//2,(h-54)//2))
        elif tp=='cel': o=celular(w,h,g[1],g[2],g[3],L,B)
        elif tp=='vinil': o=Image.new('RGBA',(w,h),(0,0,0,0)); z=min(w,h); o.alpha_composite(vinil(z,L,marca),((w-z)//2,(h-z)//2))
        t[k]=o
def _anel(w,h,c):
    z=min(w,h)-8; q=((w-z)/2,(h-z)/2,(w+z)/2,(h+z)/2); o=Image.new('RGBA',(w,h),(0,0,0,0)); _poe(o,Image.new('RGBA',(w,h),tuple(c)+(48,)),_ret(w,h,q,z/2)); _poe(o,Image.new('RGBA',(w,h),tuple(c)+(255,)),_ret(w,h,q,z/2,borda=3)); return o
