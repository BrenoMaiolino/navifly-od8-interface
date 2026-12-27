# Monta o sistema novo em cima da copia original. So escreve em montagem/, nunca no radio nem no original.
import sys,glob,io,hashlib,os
exec(open(sys.argv[1]+'/monta.py').read())
sys.path.insert(0,S)
from od8 import FS,BASE,CAP
from textos import traduz
from PIL import ImageFilter
import colorsys
ORIG,PREV,SAIDA=sys.argv[4:7]
LAJ=(255,122,26); LAR=tuple(int(x) for x in os.environ.get('COR','255,122,26').split(','))   # opcoes: COR=r,g,b  MARCA=logo.png  ICONE=quadrado.png  NOMEC=nome no cartao  PAREDES=pasta
TEMA=os.environ.get('TEMA') or None; T_={}
if TEMA:
    from temas import TEMAS,cartao_tema,fundo_tema,segmento
    if os.environ.get('AJUSTE'):
        import ajuste; cartao_tema,fundo_tema=ajuste.liga(TEMA,TEMAS,cartao_tema,fundo_tema)
    T_=TEMAS[TEMA]; LAR=T_['lar']
if any(T_.get(k) for k in('menu','barra','versao','telas','balanco','trilho','botoes')): import telas
CLARO=sum(T_.get('mi',(255,)*3))<300; mold=lambda w,h,on,q:telas.menu(T_['menu'],w,h,on,LAR,CLARO) if T_.get('menu') else cartao_tema(TEMA,w,h,on,q)
TD=TEMA if TEMA!='carro' else None   # 'carro' = desenho da versao 6 instalada, com as escolhas por cima
PAN=T_.get('pan',(15,17,22)); MI,MIA,TX,TXA=[T_.get(k,(255,255,255)) for k in('mi','mia','tx','txa')]
ESC=lambda v,f=.66:v if LAR==LAJ else tuple(int(x*f) for x in LAR)
SELE=0x4c9eff if LAR==LAJ else sum(int(x+(255-x)*.38)<<(8*k) for k,x in enumerate(LAR))
DEST=T_.get('destaque',[0x858,0x2020]); ICO={0x464:(2,),0x858:(3,),0xc4c:(5,),0x1040:(6,),0x1434:(7,),0x1828:(8,9),0x1c2c:(10,),0x2020:(11,),0x2414:(12,),0x2808:(13,)}; IDEST=[k for o in DEST for k in ICO[o]]   # cartoes em destaque
MARCA=os.environ.get('MARCA') or None; ICONE=os.environ.get('ICONE') or None; NOMEC=os.environ.get('NOMEC','Clio Campus'); assert 1<=len(NOMEC)<=11
fs=FS(ORIG); d0=fs.d   # a versao do radio ja foi conferida em servidor.py
def tira(b):
    L=u(b,0x14); q=u(b,L); R=[]
    for k in range(q):
        o,s=u(b,L+4+8*k),u(b,L+8+8*k); do=u(b,o+20); R.append((b[o:do],b[do:do+s]))
    return L,q,R
def cod(im,cab,z):
    hs,w,h,f=struct.unpack('<4I',cab[:16]); assert im.size==(w,h); a=np.asarray(im.convert('RGBA')).astype(int); st=(w*BPP[f]+3)&~3; out=np.zeros((h,st),np.uint8); r,g,bl,al=[a[...,k] for k in range(4)]
    if f==1: px=np.stack([bl,g,r,al],-1)
    else:
        v=((r*31+127)//255<<11)|((g*63+127)//255<<5)|((bl*31+127)//255); px=[v&255,v>>8]+([(al*31+127)//255] if f==3 else []); px=np.stack(px,-1)
    out[:,:w*BPP[f]]=px.astype(np.uint8).reshape(h,-1); raw=out.tobytes(); velho=zlib.decompress(z); assert len(velho)>=len(raw); return zlib.compress(raw+velho[len(raw):],9)
def refaz(b,novas,extra=()):
    L,q,R=tira(b); R+=list(extra); q=len(R); tab=b[:L]+struct.pack('<I',q); corpo=b''; p=L+4+8*q; T=b''
    for k,(cab,z) in enumerate(R):
        if novas.get(k) is not None: z=cod(novas[k],cab,z)
        T+=struct.pack('<II',p,len(z)); do=p+len(cab); corpo+=cab[:20]+struct.pack('<I',do)+cab[24:]+z; p=do+len(z)
    return tab+T+corpo
def tema(im,painel=True):
    a=np.asarray(im).astype(float)/255; r,g,b,al=[a[...,k] for k in range(4)]; mx=a[...,:3].max(-1); mn=a[...,:3].min(-1); c=mx-mn; s=np.where(mx>0,c/np.maximum(mx,1e-6),0)
    hh=np.where(c<1e-6,0,np.where(mx==r,((g-b)/np.maximum(c,1e-6))%6,np.where(mx==g,(b-r)/np.maximum(c,1e-6)+2,(r-g)/np.maximum(c,1e-6)+4)))*60
    m=(s>.2)&(hh>160)&(hh<290)&(al>0); esc=m&(mx<.5)&(s<.62); pal=m&~esc&(s<.45); viv=m&~esc&~pal
    if m.sum()<4: return None
    o=a.copy(); k=mx*(1-s)            # parte branca da cor continua branca
    for n,v in enumerate(LAR): o[...,n]=np.where(viv,k+(np.maximum(mx,.62)-k)*(v/255),np.where(esc,mx*(.44,.48,.58)[n],np.where(pal,mx*(.30,.32,.37)[n],o[...,n])))
    if painel and im.width>200 and im.height>150 and viv.mean()>.5: o[viv,:3]=np.array(PAN)/255   # painel grande: escuro, nao laranja
    return Image.fromarray((o.clip(0,1)*255+.5).astype(np.uint8),'RGBA')
def ambar(im):                                 # barras douradas de fabrica (equalizador e tela) na cor do tema
    a=np.asarray(im).astype(float)/255; mx=a[...,:3].max(-1); mn=a[...,:3].min(-1); r,g,b=[a[...,k] for k in range(3)]; c=np.maximum(mx-mn,1e-6); h=((g-b)/c)*60; m=(mx==r)&(h>18)&(h<62)&((mx-mn)/np.maximum(mx,1e-6)>.35)&(a[...,3]>0)
    if m.sum()<4: return None
    o=a.copy(); w=mn/np.maximum(mx,1e-6)
    for n,v in enumerate(LAR): o[...,n]=np.where(m,np.clip(mx*1.15,0,1)*(w+(1-w)*v/255),o[...,n])
    return Image.fromarray((o.clip(0,1)*255+.5).astype(np.uint8),'RGBA')
def cartao(w,h,r,cor1,cor2,m=0):
    k=4; q=Image.new('L',(w*k,h*k)); ImageDraw.Draw(q).rounded_rectangle((m*k,m*k,(w-m)*k-1,(h-m)*k-1),r*k,fill=255); q=q.resize((w,h),Image.LANCZOS)
    t=np.linspace(0,1,h)[:,None,None]; g=(np.array(cor1)[None,None]*(1-t)+np.array(cor2)[None,None]*t); g=np.repeat(g,w,1); g[...,3]=g[...,3]*np.asarray(q)/255; return Image.fromarray(g.astype(np.uint8),'RGBA')
def icone(n,w,h,t,cor=(255,255,255),dx=0,alt=None,topo=None):
    if cor==(255,255,255): cor=T_.get('ic',cor)
    i=Image.open(MARCA if MARCA and n=='renault' else f'{S}/icones/{n}.png').convert('RGBA').resize((t,t),Image.LANCZOS); p=i.split()[3]
    if T_.get('pix') and t>=60: p=p.resize((t//4,t//4),Image.BOX).point(lambda v:255 if v>96 else 0).resize((t,t),Image.NEAREST)
    if T_.get('traco') and t>=60: import extras; p=extras.traco(p,T_['traco'])
    a=Image.new('RGBA',(t,t),cor+(255,)); a.putalpha(p); o=Image.new('RGBA',(w,h),cor+(0,)); o.paste(a,(min(max((w-t)//2+dx,0),w-t),(min(h,alt or h)-t)//2 if topo is None else min(max(topo,0),min(h,alt or h)-t))); return o
def pinta(R,c,k,lg,cr):                        # mesmo relogio, nas cores do tema
    f,bo,nu,po,lo=cr; z=R[0].width; n=[Image.new('RGBA',(z,z),(0,0,0,0)) for _ in R]; D=[ImageDraw.Draw(x) for x in n]; D[0].ellipse((6,6,z-7,z-7),fill=f+(255,),outline=bo+(255,),width=12)
    for q in range(12):
        if q%3: v=np.pi*q/6; D[0].line((c+366*np.sin(v),c-366*np.cos(v),c+418*np.sin(v),c-418*np.cos(v)),fill=nu+(255,),width=16)
    fn=ImageFont.truetype(f'{S}/letras/Inter_24pt-Medium.ttf',184)
    for t,x,y in(('12',0,-332),('3',350,0),('6',0,332),('9',-350,0)): D[0].text((c+x,c+y),t,font=fn,fill=nu+(255,),anchor='mm')
    n[0].paste(lo+(255,),(int(c-135),int(c-135)),lg.split()[3])
    for j in(1,2): a=Image.new('RGBA',(z,z),po+(0,)); a.putalpha(R[j].split()[3]); n[j]=a
    n[3]=R[3]; return n
def relogio(tam=None):                                 # mesmo quadro de 227x227 do original; o programa gira os 3 ponteiros em volta do centro
    z,k=227,4; c=z*k/2; R=[Image.new('RGBA',(z*k,z*k),(0,0,0,0)) for _ in range(4)]; D=[ImageDraw.Draw(x) for x in R]
    D[0].ellipse((6,6,z*k-7,z*k-7),fill=(20,22,27,255),outline=(82,88,100,255),width=9)
    for q in range(12):
        if q%3==0: continue                    # no lugar destes tracos vao os numeros grandes
        v=np.pi*q/6; D[0].line((c+372*np.sin(v),c-372*np.cos(v),c+424*np.sin(v),c-424*np.cos(v)),fill=(235,238,243,255),width=16)
    fn=ImageFont.truetype(f'{S}/letras/Inter_24pt-Medium.ttf',184)
    for t,x,y in(('12',0,-338),('3',356,0),('6',0,338),('9',-356,0)): D[0].text((c+x,c+y),t,font=fn,fill=(255,255,255,255),anchor='mm')
    lg=Image.open(MARCA or f'{S}/icones/renault.png').convert('RGBA').resize((270,270),Image.LANCZOS); R[0].paste((74,79,92,255),(int(c-135),int(c-135)),lg.split()[3])
    D[1].rounded_rectangle((c-19,c-225,c+19,c+40),19,fill=(255,255,255,255)); D[2].rounded_rectangle((c-13,c-345,c+13,c+44),13,fill=(255,255,255,255))
    D[3].rounded_rectangle((c-5,c-372,c+5,c+76),5,fill=LAR+(255,)); D[3].ellipse((c-24,c-24,c+24,c+24),fill=LAR+(255,))
    if 'rel' in T_: R=pinta(R,c,k,lg,T_['rel'])
    return [x.resize((tam or z,)*2,Image.LANCZOS) for x in R]
def icn(n,w,h,t,cor=(255,255,255)): return icone(n,w,h,t,cor)
def barra_nova(I):                             # icones da barra de cima e do painel de arrastar, no traco do menu
    t={}; C=(108,114,126)
    for k,n,z,cor in((2,'casa',36,None),(3,'casa',36,C),(4,'usb',19,None),(5,'voltar',36,None),(6,'voltar',36,C),(7,'sol',36,None),(8,'lua',34,None),(9,'bt',27,None),(10,'bt',27,C),(11,'som',38,None),(13,'janelas',34,None),(14,'janelas',34,C),(15,'sd',20,None),(31,'sol',36,None),(32,'som',36,None)): t[k]=icn(n,*I[k].size,min(z,*I[k].size),cor or (255,255,255))
    for k,n,z,cor in((4,'usb',27,(255,255,255)),(9,'bt',34,(255,255,255)),(10,'bt',34,C),(15,'sd',26,(255,255,255))):   # imagens estreitas: desenha maior e corta so a sobra vazia dos lados
        w,h=I[k].size; a=icn(n,z,z,z,cor); b=a.split()[3].getbbox()
        while b[2]-b[0]>w or b[3]-b[1]>h: z-=1; a=icn(n,z,z,z,cor); b=a.split()[3].getbbox()
        o=Image.new('RGBA',(w,h),cor+(0,)); o.paste(a.crop(b),((w-b[2]+b[0])//2,(h-b[3]+b[1])//2)); t[k]=o
    t[12]=icn('caixa',*I[12].size,38); t[12].alpha_composite(icn('xis',*I[12].size,38,(255,70,60)))
    for k in(19,21,23,25,27):                  # apertado: disco laranja com o mesmo icone
        w,h=I[k].size; q=4; a=Image.new('RGBA',(w*q,h*q),LAR+(0,)); ImageDraw.Draw(a).ellipse((2*q,2*q,(w-2)*q-1,(h-2)*q-1),fill=LAR+(255,)); a=a.resize((w,h),Image.LANCZOS); a.alpha_composite(I[k-1]); t[k]=a
    return t
def radio_novo(I):
    t={}; w,h=I[0].size; q=4; a=Image.new('RGBA',(w*q,h*q),(255,255,255,0)); d=ImageDraw.Draw(a)
    for n in range(0,46):                      # escala de sintonia: tracos finos, um maior a cada cinco
        x=(12+n*11.5)*q; g=n%5==0; d.line((x,(h/2-(15 if g else 8))*q,x,(h/2+(15 if g else 8))*q),fill=(255,255,255,235) if g else (170,176,188,190),width=(3 if g else 2)*q)
    t[0]=a.resize((w,h),Image.LANCZOS); w,h=I[1].size; a=Image.new('RGBA',(w*q,h*q),LAR+(0,)); d=ImageDraw.Draw(a); d.rounded_rectangle((w*q/2-15*q,5*q,w*q/2+15*q,(h-5)*q),15*q,fill=LAR+(70,)); d.rounded_rectangle((w*q/2-5*q,3*q,w*q/2+5*q,(h-3)*q),5*q,fill=LAR+(255,)); t[1]=a.resize((w,h),Image.LANCZOS)
    for k in(3,5): a=Image.new('RGBA',I[k].size,LAR+(255,)); a.putalpha(I[k].split()[3]); t[k]=a
    for k,n in((6,'estereo'),(8,'previa'),(10,'busca'),(12,'antena')): t[k]=icn(n,36,28,28,LAR); t[k+1]=icn(n,36,28,28,(120,126,138))
    t[12],t[13]=t[13],t[12]                    # neste par o aceso e o segundo
    t[14]=cartao(152,67,12,(20,23,30,225),(20,23,30,225)); t[15]=cartao(152,67,12,LAR+(255,),ESC((190,76,10))+(255,)); t[16]=icn('radio',44,44,34); t[17]=cartao(*I[17].size,0,(12,14,18,215),(12,14,18,215)); t[18]=cartao(*I[18].size,0,LAR+(255,),ESC((190,76,10))+(255,))
    for k,n in((19,'previa'),(20,'antena'),(21,'estereo'),(22,'busca'),(23,'faixa')): t[k]=icn(n,*I[k].size,46)
    a=np.asarray(I[24]).astype(float); h=a.shape[0]; y=np.abs(np.linspace(-1,1,h))[:,None]; o=a.copy()
    for n in range(3): o[...,n]=LAR[n]*(.55+.45*(1-y))
    o[...,3]=a[...,3]*np.where(np.arange(h)[:,None]<h*.5,.8,.9); t[24]=Image.fromarray(o.clip(0,255).astype(np.uint8),'RGBA'); return t
def mesmo_png(v,n):                            # mesmos blocos do original e mesmo tamanho em bytes, so o desenho muda
    def bl(b):
        p=8; r=[]
        while p<len(b): z=struct.unpack('>I',b[p:p+4])[0]; r.append((b[p+4:p+8],b[p+8:p+8+z])); p+=12+z
        return r
    mk=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)); A,B=bl(v),bl(n); assert A[0]==B[0]
    ini=v[:8]+b''.join(mk(t,d) for t,d in A if t not in(b'IDAT',b'IEND')); dad=b''.join(d for t,d in B if t==b'IDAT'); fim=mk(b'IEND',b''); falta=len(v)-len(ini)-len(fim)-12-len(dad); assert falta>=20,falta
    o=ini+mk(b'IDAT',dad)+mk(b'tEXt',b'Comment\0'+b' '*(falta-20))+fim; assert len(o)==len(v); assert np.array_equal(np.asarray(Image.open(io.BytesIO(o))),np.asarray(Image.open(io.BytesIO(n)))); return o
NOVO={}
def cores(b):                                  # azul do item selecionado -> laranja claro (guardado como BGR em cada texto)
    c=bytearray(b); q=0; L=u(b,0x14); p=0x3c
    while p<L-16:                              # bloco de 4 cores do texto: normal, apertado, selecionado, apagado
        v=struct.unpack_from('<4I',b,p)
        if v[0]==0xffffff and v[3]==0x3c3c3c and 0xff0000 in v[1:3]:
            for j in(1,2):
                if v[j]==0xff0000: struct.pack_into('<I',c,p+4*j,SELE); q+=1
            p+=16
        else: p+=4
    return bytes(c),q
NC=0
FORA={'CarPlay','AndroidAuto','AirPlay','AndroidWireless'}
for f in sorted(k for k in fs.f if k.startswith('/apps/Data/') and k.endswith('.data')):
    n=f.split('/')[-1][:-5]; b=fs.r(f); I=imgs(b); t={}
    b0=b; b,q=cores(b); NC+=q
    if not I or n in FORA:
        if q: NOVO[f]=b
        continue
    if n=='Main':
        t[0]=Image.new('RGBA',I[0].size,(0,0,0,0))                 # deixa aparecer o papel de parede escolhido
        MN=TD or T_.get('menu')
        if MN: larj_,lg_=[mold(*I[k].size,True,q) for k,q in((1,'p'),(4,'g'))]
        t[1]=cartao(*I[1].size,20,(16,18,24,205),(16,18,24,205)); t[4]=cartao(*I[4].size,26,(16,18,24,205),(16,18,24,205))
        DX={}; ESP={8:(90,108),9:(90,108)}                  # espaco real que o radio reserva para cada icone (corta o que passar)
        for o in(0x464,0x858,0xc4c,0x1040,0x1434,0x1828,0x1c2c,0x2020,0x2414,0x2808):
            j=u(b,o+0x10c); ESP[u(b,j+0x104)]=(u(b,j+0xdc),u(b,j+0xe0)); DX[u(b,j+0x104)]=(u(b,o+0xdc)-u(b,j+0xdc))//2-u(b,j+0xd4)
        for k,(ic,z) in {2:('radio',84),3:('maca',84),5:('renault',114),6:('usb',78),7:('bt',86),8:('rel',84),9:('sd',84),10:('cam',44),11:('aj',156),12:('fone',82),13:('nota',90)}.items():
            ic=T_.get('desenhos',{}).get(k,ic)
            if MN:                             # icone do tamanho do tema, centralizado na altura do desenho
                g=k in(5,11); z=min(T_['z'][g] if k!=10 else 44,*I[k].size,*ESP[k][:2]); y0,cy=(55,T_.get('cy',(98,146))[1]) if g else (50,T_.get('cy',(98,146))[0]); t[k]=icone(ic,*I[k].size,z,cor=MIA if k in IDEST else MI,dx=DX.get(k,0),alt=ESP[k][1],topo=round(cy-z/2-y0)); continue
            t[k]=icone(ic,*I[k].size,min(int(z*T_.get('fator',1)),*I[k].size,*[v-4 for v in ESP[k][:2] if v<min(I[k].size)]),cor=MIA if k in IDEST else MI,dx=DX.get(k,0),alt=ESP[k][1])
    elif n=='VolumeBar' and (T_.get('volume') or TD and os.environ.get('AJUSTE')):
        import extras; t=extras.volume(T_.get('volume') or 'reta',I,LAR,PAN,lambda ic,z:icone(ic,z,z,z))
    elif n=='ScreenSaver' and (T_.get('descanso') or T_.get('frase')):   # a janela, que nao tinha fundo, passa a usar a imagem nova (n. 4), como outras telas do proprio radio
        import extras; from temas import segmento; nr=T_.get('relogio','padrao'); cr=T_.get('rel',((20,22,27),(82,88,100),(255,)*3,(255,)*3,(74,79,92))); RG=relogio(908) if nr=='padrao' else extras.relogio(nr,cr,LAR,Image.open(MARCA or f'{S}/icones/renault.png').convert('RGBA'),segmento,908); o4,FD=extras.descanso(RG,nr,T_.get('descanso')=='grande',T_.get('frase') or '',T_.get('letra'),LAR,(255,255,255),cr[1])
        assert len(I)==4 and all(x.size==(227,227) for x in I) and u(b,0x5c+0xe4)==0xffffffff; cab=struct.pack('<6I',24,1280,480,2,3,0); c=bytearray(refaz(b,dict(enumerate(o4)),[(cab,cod(FD,cab,zlib.compress(bytes(2560*480))))])); struct.pack_into('<I',c,0x5c+0xe4,4); NOVO[f]=bytes(c); continue
    elif n=='ScreenSaver' and T_.get('relogio','padrao')!='padrao':
        import extras; from temas import segmento; t=dict(enumerate(extras.relogio(T_['relogio'],T_.get('rel',((20,22,27),(82,88,100),(255,)*3,(255,)*3,(74,79,92))),LAR,Image.open(MARCA or f'{S}/icones/renault.png').convert('RGBA'),segmento))); assert len(I)==4 and all(x.size==(227,227) for x in I)
    elif n=='ScreenSaver': t=dict(enumerate(relogio())); assert len(I)==4 and all(x.size==(227,227) for x in I)
    else:
        SBN=barra_nova(I) if n=='SystemBar' else {}; RDN=radio_novo(I) if n=='Radio' else {}
        for k,im in enumerate(I):
            if im is None: continue
            if n in('SetupRadioArea','SetupLanguage') and not(im.width>600 and im.height>300): continue   # bandeiras ficam iguais
            t[k]=tema(im,n!='SetupBalance')
            if TD and n.startswith('Setup'): t[k]=ambar(im) if t[k] is None else t[k]
            if n in('Radio','RadioRds') and im.size==(152,67): t[k]=cartao(152,67,12,(20,23,30,225),(20,23,30,225))
            if n=='SystemBar' and k in SBN: t[k]=SBN[k]
            if n=='Radio' and k in RDN: t[k]=RDN[k]
            if 'num' in T_:                    # numeros grandes em sete segmentos
                q='0.987654321'[k-25] if n=='Radio' and 25<=k<=35 else '0123456789:'[k-33] if n=='SystemBar' and 33<=k<=43 else None
                if q: t[k]=segmento(q,*im.size,T_['num'])
            if 'numcor' in T_ and (n=='Radio' and 25<=k<=35 or n=='SystemBar' and 33<=k<=43): t[k]=Image.new('RGBA',im.size,T_['numcor']+(0,)); t[k].putalpha(im.convert('RGBA').split()[3])
            if T_.get('semesp') and n in('Radio','RadioRds') and im.size==(393,158): t[k]=Image.new('RGBA',im.size,(0,0,0,0))   # sem as barras de espectro
            if TD and n in('Radio','RadioRds') and im.size==(152,67): t[k]=cartao_tema(TEMA,152,67,n=='Radio' and k==15,'r')
            if TD and n=='Radio' and k==17: t[k]=cartao(*im.size,0,PAN+(215,),PAN+(215,))
            if n.startswith('Setup') and im.width>600 and im.height>300: t[k]=Image.new('RGBA',im.size,PAN+(255,))
    if n=='Main':                              # nada muda de lugar nem de funcao: so o cartao do CarPlay aponta para uma imagem laranja nova
        t={k:v for k,v in t.items() if v is not None}
        if MN: t[1],t[4]=mold(*I[1].size,False,'p'),mold(*I[4].size,False,'g')
        L,q,R=tira(b); cab,z=R[1]; assert q==14 and u(b,0x858+0xf8)==520
        larj=cartao(*I[1].size,20,LAR+(255,),ESC((168,62,6))+(255,)); cg,zg=R[4]; lg=cartao(*I[4].size,26,LAR+(255,),ESC((168,62,6))+(255,)); assert u(b,0x2020+0xf8)==672
        if MN: larj,lg=larj_,lg_
        b=refaz(b,t,[(cab,cod(larj,cab,z)),(cg,cod(lg,cg,zg))]); c=bytearray(b)   # CarPlay e Ajustes em laranja
        for x in DEST:
            g=x in(0xc4c,0x2020)
            for o in(0xe4,0xe8): assert u(b,x+o)==(4 if g else 1); struct.pack_into('<I',c,x+o,q+g)
        AA,CC='AndroidAuto'.encode('utf-16le'),NOMEC.encode('utf-16le').ljust(22,b'\0'); assert len(AA)==len(CC) and b.count(AA)==1 and b[0xf48:0xf48+22]==AA; c[0xf48:0xf48+22]=CC   # so o nome escrito no cartao; a funcao 521 nao muda
        for o in(0x464,0x858,0xc4c,0x1040,0x1434,0x1828,0x1c2c,0x2020,0x2414,0x2808):   # cor do nome de cada cartao
            p=u(b,o+0x114)+0x1b0; k=TXA if o in DEST else TX; assert u(b,p)==0xffffff; struct.pack_into('<I',c,p,k[0]|k[1]<<8|k[2]<<16)
        NOVO[f]=bytes(c); assert np.array_equal(np.asarray(imgs(NOVO[f])[q]).shape,np.asarray(larj).shape); continue
    t={k:v for k,v in t.items() if v is not None}
    if any(T_.get(k) for k in('barra','versao','telas','balanco','trilho','botoes')): telas.aplica(n,I,t,T_,LAR,PAN,MARCA,cartao,ambar)
    if n=='VolumeBar' and T_.get('volume')=='degraus': import extras; t=extras.volume_icone(t,I,lambda ic,z:icone(ic,z,z,z))
    EST=[]
    if n=='Radio' and T_.get('radio'):
        import extras; rt,EST=extras.radio(T_['radio'],I,LAR,T_.get('ic',(255,)*3),T_.get('letra','original'),lambda ic,z:icone(ic,z,z,z)); t.update(rt)
        if EST: t[16]=EST[0]
    if n=='Radio':                             # estacao escolhida: cartao laranja com texto branco
        c=bytearray(b)
        for z in ler(b):
            if z['t']=='texto' and z['n'].startswith('ViewShowStrSubFreq'):
                for p,v in((0x1b4,0xff00),(0x1b8,0xff)): assert u(b,z['o']+p)==v; struct.pack_into('<I',c,z['o']+p,0xffffff)
        b=bytes(c)
    if t and EST:                              # cada estacao com a sua figura: 5 imagens novas do mesmo tamanho; os botoes nao mudam
        cab,z=tira(b)[2][16]; c=bytearray(refaz(b,t,[(cab,cod(x,cab,z)) for x in EST[1:]])); g=[k['o']+0x104 for k in ler(b) if k['t']=='imagem' and u(b,k['o']+0x104)==16]; assert len(g)==6
        for j,p in enumerate(g[1:]): struct.pack_into('<I',c,p,len(I)+j)
        NOVO[f]=bytes(c)
    elif t: NOVO[f]=refaz(b,t)
    elif q: NOVO[f]=b
    # sem mudanca nenhuma, o refeito tem de abrir igual ao original
    A,B=imgs(refaz(b,{})),I; assert all((x is None)==(y is None) and (x is None or np.array_equal(x,y)) for x,y in zip(A,B)),n
def jpg(im):
    o=io.BytesIO(); im.convert('RGB').resize((1280,480),Image.LANCZOS).save(o,'JPEG',quality=88,subsampling=2,progressive=False); return o.getvalue()
def brilho():
    y,x=np.mgrid[0:480,0:1280]; g=np.exp(-((x-1040)/620)**2-((y-430)/300)**2)[...,None]; return Image.fromarray((np.array((14,15,18.))+np.array(LAR,float)*g*.42).clip(0,255).astype(np.uint8))
F=lambda n:fundo_tema(TEMA) if n=='tema' else brilho() if n=='brilho' else Image.open(f"{os.environ.get('PAREDES') or PREV+'/fundos'}/{n}.jpg").convert('RGB')
def gira(im,g):
    h,s,v=im.convert('HSV').split(); return Image.merge('HSV',(h.point(lambda x:(x+g)%256),s,v)).convert('RGB')
PAREDE=os.environ.get('LISTA','grafite,preto,laranja,losango,clio').split(',')
for k,n in enumerate(PAREDE): NOVO[f'/apps/WallPaper/{k}.jpg']=jpg(Image.new('RGB',(1280,480)) if n=='preto' else F(n))
def enxuga(b):                                 # so portugues: ele entra tambem no lugar do ingles (idioma em uso no radio) e do chines
    L=b.decode('utf-16').split('\n')
    for k in range(1,len(L)):
        p=L[k].split('\t')
        if len(p)>17 and p[16].strip('\" \r'): p[2]=p[3]=p[16]
        if len(p)>17: L[k]='\t'.join(x if (q in(0,1,2,3,16) or q>=len(p)-1) else '' for q,x in enumerate(p))
    return b'\xff\xfe'+'\n'.join(L).encode('utf-16le')
if T_.get('letra','original')!='original':
    import extras; f='/apps/Font30_8Bit.vft'; NOVO[f]=extras.troca_letra(fs.r(f),T_['letra'])
# icone que aparece dentro do CarPlay e volta para a multimidia: logo da Renault, mesmo tamanho e mesmos cantos
for z in(120,180,256):
    f=f'/apps/CarPlay/icon_{z}x{z}.png'; v=Image.open(io.BytesIO(fs.r(f))); assert v.size==(z,z) and v.mode=='RGBA'
    a=Image.open(ICONE or PREV+'/icone_renault.png').convert('RGB').resize((z,z),Image.LANCZOS).convert('RGBA'); a=a.convert('L').point(lambda x:(x+8)//17*17).convert('RGBA'); a.putalpha(v.split()[3]); o=io.BytesIO(); a.save(o,'PNG',optimize=True); NOVO[f]=mesmo_png(fs.r(f),o.getvalue())
rel=[]
for f in [k for k in fs.f if k.startswith('/apps/Language/')]:
    b,n,x=traduz(f.split('/')[-1],fs.r(f)); rel.append((f.split('/')[-1],n))
    if T_.get('nomes') and f.endswith('/Main.txt'):        # nomes dos cartoes escolhidos no personalizador
        L=b.decode('utf-16').split('\n')
        for k,l in enumerate(L):
            p=l.split('\t')
            if len(p)>17 and p[1].strip('" ') in T_['nomes']: p[16]=T_['nomes'][p[1].strip('" ')]; L[k]='\t'.join(p)
        b=b'\xff\xfe'+'\n'.join(L).encode('utf-16le')
    if T_.get('versao') and f.endswith('/Setup.txt'):      # texto da tela Versao
        L=b.decode('utf-16').split('\n'); g=[k for k,l in enumerate(L) if l.split('\t')[1:2]==['版本：']]; assert len(g)==1; p=L[g[0]].split('\t'); assert len(p)>17; import extras; w=extras.Letra(extras.troca_letra(fs.r('/apps/Font30_8Bit.vft'),T_['letra']) if T_.get('letra','original')!='original' else fs.r('/apps/Font30_8Bit.vft')); v='Versão: '+T_['versao']; p[16]=v if w.faixa(v).shape[1]<=198 else T_['versao']; L[g[0]]='\t'.join(p); b=b'\xff\xfe'+'\n'.join(L).encode('utf-16le')
    NOVO[f]=enxuga(b)
print('cores de selecao trocadas',NC)
print('textos corrigidos',sum(n for _,n in rel),rel)
# esconde 'Tema do menu' (os outros menus saem) e 'Idioma' (so ha portugues) sem mover os outros
f='/apps/Data/SetupMenu.data'; c=bytearray(NOVO[f])
for z in ler(NOVO[f]):
    o=z['o']+(0x19c if z['t']=='texto' else 0xd4)
    if 'ViewShowButtonSetupPreview' in(z['n'],z['p']) or 'ViewShowButtonSetupLanguage' in(z['n'],z['p']): struct.pack_into('<2i',c,o+8,0,0)
NOVO[f]=bytes(c)
# ---- remontagem: mesmo indice, mesmos nomes; so muda onde/tamanho dos arquivos trocados
out=bytearray(d0); ent={}
def w(o,z,path):
    p,e=BASE+o,BASE+o+z
    while p<e:
        a,b,x,rl,at,nl,_=struct.unpack('<IIIHHHH',d0[p:p+20])
        if not rl: break
        full=path+'/'+d0[p+20:p+20+nl].decode('latin1')
        if at&1: w(a,b,full)
        else: ent[full]=p
        p+=rl
w(fs.root,fs.rl,'')
SAI=[k for k in fs.f if k.startswith(('/apps/UI2/','/apps/UI3/','/apps/UI4/','/apps/UI5/','/apps/UI6/')) or (k.startswith('/apps/WallPaper/') and k not in NOVO) or k in tuple(f'/apps/Preview/{q}.jpg' for q in range(2,7))]
assert all(fs.f[k][3]==0 for k in SAI)
livre=sorted([BASE+fs.f[k][0],(fs.f[k][1]+3)&~3] for k in SAI); J=[]
for a,z in livre:
    if J and J[-1][0]+J[-1][1]==a: J[-1][1]+=z
    else: J.append([a,z])
tot=sum(z for _,z in J)
for a,z in J: out[a:a+z]=b'\0'*z
loc={}
for f,b in sorted(NOVO.items(),key=lambda x:-len(x[1])):
    a,z,x,at=fs.f[f]; assert at==0,f
    if len(b)<=z: o=BASE+a; out[o:o+z]=b+b'\0'*(z-len(b))
    else:
        s=min((q for q in J if q[1]>=len(b)),key=lambda q:q[1]); o=s[0]; out[o:o+len(b)]=b; g=(len(b)+3)&~3; s[0]+=g; s[1]-=g
    loc[f]=(o-BASE,len(b)); struct.pack_into('<III',out,ent[f],o-BASE,len(b),len(b))
# tira do indice os arquivos e pastas retirados, sem deixar buraco
tirou=0
def compacta(o,z,path):
    global tirou
    p,e=BASE+o,BASE+o+z; fica=[]
    while p<e:
        a,b,x,rl,at,nl,_=struct.unpack('<IIIHHHH',bytes(out[p:p+20])); assert rl
        full=path+'/'+bytes(out[p+20:p+20+nl]).decode('latin1'); reg=bytearray(out[p:p+rl]); p+=rl
        if at&1:
            nz=compacta(a,b,full)
            if nz==0 and b: tirou+=1; continue
            struct.pack_into('<I',reg,4,nz)
            if x==b: struct.pack_into('<I',reg,8,nz)
        elif full in SAI: tirou+=1; continue
        fica.append(bytes(reg))
    j=b''.join(fica); out[BASE+o:e]=j+b'\0'*(z-len(j)); return len(j)
nz=compacta(fs.root,fs.rl,''); n0=struct.unpack_from('<I',out,BASE+16)[0]; print('itens no indice',n0,'->',n0-tirou); struct.pack_into('<I',out,BASE+12,nz); struct.pack_into('<I',out,BASE+16,n0-tirou)
open(SAIDA,'wb').write(out)
# ---- conferencia
n=FS(SAIDA); assert set(n.f)==set(fs.f)-set(SAI) and len(out)==len(d0)
for k in n.f:
    esp=NOVO.get(k) if k in NOVO else fs.r(k); assert n.r(k)==esp,k
assert out[:0x1a0000]==d0[:0x1a0000] and out[0xf90000:]==d0[0xf90000:]
prog=[k for k in fs.f if k.endswith(('.mod','.axf','.drv','.plg'))]; assert all(n.r(k)==fs.r(k) and n.f[k]==fs.f[k] for k in prog)
print('trocados',len(NOVO),'| arquivos retirados',len(SAI),tot,'bytes | sobra',sum(z for _,z in J),'| programas intactos',len(prog),'| inicio e ajustes salvos intactos')
print('sha256',hashlib.sha256(out).hexdigest())
print('idioma: ',sum(len(fs.r(k)) for k in fs.f if '/Language/' in k),'->',sum(len(n.r(k)) for k in n.f if '/Language/' in k))
