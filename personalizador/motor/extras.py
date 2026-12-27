# letra do sistema, relogio do descanso e barra de volume: mesmos tamanhos e formatos do original, so muda o desenho
import struct,zlib,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
AQ=os.path.dirname(os.path.abspath(__file__))
LETRAS={'inter':('Inter_24pt-Medium.ttf',1),'montserrat':('Montserrat-SemiBold.ttf',1),'sora':('sora-700.ttf',1),'manrope':('manrope-700.ttf',1),'bebas':('BebasNeue-Regular.otf',1.22),'pixel':('Inter_24pt-Medium.ttf',1),
 'gotham':('Gotham-Medium.otf',1),'clash':('ClashGrotesk-Semibold.otf',1),'creato':('CreatoDisplay-Bold.otf',1),'filson':('FilsonProMedium.otf',1),'coolvetica':('coolvetica.regular.otf',1.05),'futura':('Futura.ttc',1),'avenir':('Avenir Next.ttc',1),'redonda':('SFNSRounded.ttf',1.05),'din':('DIN Alternate Bold.ttf',1.05),'dincond':('DIN Condensed Bold.ttf',1.2),'tusker':('TuskerGrotesk-3600Semibold.ttf',1.2),'impact':('Impact.ttf',1.05),'nord':('NORD-Medium.ttf',.95),'copper':('Copperplate.ttc',1),'menlo':('Menlo.ttc',1),'maquina':('AmericanTypewriter.ttc',1),'benguiat':('ITCBenguiatStdBoldCn.OTF',1.05),'cooper':('COOPBL.TTF',1),'marker':('MarkerFelt.ttc',1.05)}
NOMEL={'original':'Original','inter':'Inter','montserrat':'Montserrat','sora':'Sora','manrope':'Manrope','bebas':'Bebas Neue','pixel':'Pixel','gotham':'Gotham','clash':'Clash Grotesk','creato':'Creato','filson':'Filson','coolvetica':'Coolvetica','futura':'Futura','avenir':'Avenir','redonda':'Arredondada','din':'DIN','dincond':'DIN estreita','tusker':'Tusker','impact':'Impact','nord':'Nord','copper':'Copperplate','menlo':'Menlo','maquina':'Máquina de escrever','benguiat':'Benguiat','cooper':'Cooper','marker':'Marcador'}
LETRAS={k:v for k,v in LETRAS.items() if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'letras',v[0]))}   # so as fontes que estao na pasta letras; veja letras/LEIA-ME.md
NOMEL={k:v for k,v in NOMEL.items() if k=='original' or k in LETRAS}
ALT=30; TROCA=list(range(0x21,0x7f))+list(range(0xa1,0x180))
DT=np.dtype([('w','<u2'),('h','<u2'),('o','<u4')])
def abre_letra(b):                             # cabecalho de 24 bytes, tabela de 65536 caracteres e um desenho comprimido por caractere
    assert b[:8]=='VIFT'.encode('utf-16le') and struct.unpack_from('<I',b,12)[0]==24 and b[20]==ALT and b[21]==8; n=struct.unpack_from('<I',b,16)[0]
    T=np.frombuffer(zlib.decompress(b[24:24+n]),DT); return T,b[24+n:]
def desenho(T,r,c):
    w=int(T[c]['w'])
    if not w: return None
    g=zlib.decompress(r[int(T[c]['o']):int(T[c]['o'])+int(T[c]['h'])]); assert len(g)==w*ALT+1; return np.frombuffer(g,np.uint8)[:-1].reshape(ALT,w)
def _zip(d):                                   # menor compressao zlib comum entre as variantes padrao
    L=[]
    for e in(0,1,3,4): z=zlib.compressobj(9,zlib.DEFLATED,15,9,e); L.append(z.compress(d)+z.flush())
    return min(L,key=len)
def enxuga_letra(b):                           # mesmos desenhos, so melhor comprimidos (abre espaco para a letra nova)
    T,r=abre_letra(b); T=T.copy(); corpo=[]; p=0
    for c in np.nonzero(T['w'])[0]:
        o,h=int(T[c]['o']),int(T[c]['h']); z=r[o:o+h]; n=_zip(zlib.decompress(z)); z=n if len(n)<len(z) else z; T[c]=(T[c]['w'],len(z),p); corpo.append(z); p+=len(z)
    t=zlib.compress(T.tobytes(),9); return b[:16]+struct.pack('<I',len(t))+b[20:24]+t+b''.join(corpo)
def marca_letra(b):                            # toda letra com a marca zlib que a fabrica usa (78 da); o conteudo comprimido nao muda
    T,r=abre_letra(b); p0=len(b)-len(r); c=bytearray(b)
    for k in np.nonzero(T['w'])[0]:
        o=p0+int(T[k]['o']); assert c[o]==0x78 and not c[o+1]&0x20; c[o+1]=0xda
    return bytes(c)
def guarda(f,b):                               # grava inteiro de uma vez, para duas montagens juntas nao lerem pela metade
    t=f'{f}.{os.getpid()}.tmp'; open(t,'wb').write(b); os.replace(t,f)
def troca_letra(b,nome):                       # tons de cinza so ate caber no espaco da letra original
    g=f'{AQ}/letras/base_enxuta.vft'
    if not os.path.exists(g): guarda(g,enxuga_letra(b))
    e=open(g,'rb').read()
    pr=f'{AQ}/letras/pronta_{nome}.vft'
    if os.path.exists(pr): return marca_letra(open(pr,'rb').read())
    for tons in(256,32,16,8):
        n=_troca(e,nome,tons)
        if len(n)<=len(b): guarda(pr,n); return marca_letra(n)
    raise SystemExit('letra nao coube')
def _troca(b,nome,tons):
    arq,cresce=LETRAS[nome]; T,r=abre_letra(b); T=T.copy(); K=8
    H=desenho(T,r,ord('H')); y=np.nonzero(H.max(1)>90)[0]; topo,base=int(y[0]),int(y[-1])+1; cap=(base-topo)*cresce
    f=ImageFont.truetype(f'{AQ}/letras/{arq}',400); bb=f.getbbox('H',anchor='ls'); f=ImageFont.truetype(f'{AQ}/letras/{arq}',round(400*cap*K/-bb[1]))
    am='aeiosrndtmculpãçAPMRCB0123456789'; larg=sum(int(T[ord(c)]['w']) for c in am)/(sum(f.getlength(c) for c in am)/K); sx=min(1,larg*1.02)   # nunca mais larga que a original: nome nenhum e cortado
    vazio=bytes(f.getmask('\uffff')); novo={}
    for c in TROCA:
        if not T[c]['w']: continue
        ch=chr(c); m=f.getmask(ch)
        if bytes(m)==vazio or not m.size[0]: continue
        w=int(np.clip(round(f.getlength(ch)/K*sx),2,40)); a=Image.new('L',(max(int(round(w*K/sx)),1),ALT*K)); ImageDraw.Draw(a).text((0,base*K),ch,font=f,fill=255,anchor='ls')
        if nome=='pixel': w=max(2,round(w/2)*2); a=a.resize((w//2,ALT//2),Image.BOX).point(lambda v:255 if v>104 else 0).resize((w,ALT),Image.NEAREST)
        else: a=a.resize((w,ALT),Image.LANCZOS).point(lambda v:round(round(v/255*(tons-1))*255/(tons-1)))
        novo[c]=(w,_zip(np.asarray(a).astype(np.uint8).tobytes()+b'\0'))
    corpo=[]; p=0
    for c in range(65536):
        if not T[c]['w']: continue
        o,h=int(T[c]['o']),int(T[c]['h']); w,z=novo.get(c,(int(T[c]['w']),r[o:o+h])); T[c]=(w,len(z),p); corpo.append(z); p+=len(z)
    t=zlib.compress(T.tobytes(),9); return b[:16]+struct.pack('<I',len(t))+b[20:24]+t+b''.join(corpo)
def confere_letra(a,b):                        # tudo que nao e letra latina tem de continuar igual
    A,ra=abre_letra(a); B,rb=abre_letra(b); q=0
    if not np.array_equal(A['w']>0,B['w']>0) or B['w'].max()>40: return -1
    if any(rb[int(o):int(o)+2]!=b'\x78\xda' for o in B['o'][B['w']>0]): return -1   # marca diferente da de fabrica
    for c in np.nonzero(B['w'])[0]:
        c=int(c)
        if c in _TR: desenho(B,rb,c); q+=1
        elif A[c]['w']!=B[c]['w'] or not np.array_equal(desenho(A,ra,c),desenho(B,rb,c)): return -1
    return q
_TR=set(TROCA)
class Letra:                                   # usada na previa: escreve com os desenhos que estao no arquivo do radio
    M={}
    def __init__(s,b): s.T,s.r=abre_letra(b); s.c={}
    def g(s,ch):
        if ch not in s.c: s.c[ch]=desenho(s.T,s.r,ord(ch)) if ord(ch)<65536 else None
        return s.c[ch]
    def faixa(s,t): L=[g for g in(s.g(c) for c in t) if g is not None]; return np.concatenate(L,1) if L else np.zeros((ALT,1),np.uint8)
class Corpo:
    def __init__(s,l,z): s.l,s.e=l,z/24
def liga_previa(b):
    l=Letra(b); D=ImageDraw.ImageDraw; tx,tl=D.text,D.textlength
    def text(s,xy,t,fill=None,font=None,anchor=None,**k):
        if not isinstance(font,Corpo): return tx(s,xy,t,fill=fill,font=font,anchor=anchor,**k)
        m=Image.fromarray(font.l.faixa(t)); w,h=max(1,round(m.width*font.e)),round(ALT*font.e); m=m.resize((w,h),Image.LANCZOS) if font.e!=1 else m; a=anchor or 'la'
        x=xy[0]-(w/2 if a[0]=='m' else w if a[0]=='r' else 0); y=xy[1]-(h/2 if a[1]=='m' else 0); s.bitmap((round(x),round(y)),m,fill=fill)
    def textlength(s,t,font=None,**k): return font.l.faixa(t).shape[1]*font.e if isinstance(font,Corpo) else tl(s,t,font=font,**k)
    D.text,D.textlength=text,textlength; return lambda z:Corpo(l,z)
# ---------------------------------------------------------------- relogio do descanso (227x227; o programa gira hora, minuto e segundo)
RELOGIOS={'padrao':'Clássico','numeros':'12 números','minimo':'Mínimo','contagiros':'Conta-giros','piloto':'Piloto','losango':'Losango','radar':'Radar','orbita':'Órbita','visor':'Visor digital'}
def relogio(nome,cr,L,logo,segmento,tam=227):
    fu,bo,nu,po,lo=[tuple(x) for x in cr]; k=4; z=227*k; c=z/2; R=[Image.new('RGBA',(z,z),(0,0,0,0)) for _ in range(4)]; D=[ImageDraw.Draw(x) for x in R]; O=lambda v:v+(255,); sn=lambda q,n:(np.sin(2*np.pi*q/n),-np.cos(2*np.pi*q/n))
    FN=lambda s:ImageFont.truetype(f'{AQ}/letras/Montserrat-SemiBold.ttf',s)
    disco=lambda d,r,**a:d.ellipse((c-r,c-r,c+r,c+r),**a)
    def risco(d,q,n,r0,r1,cor,w): s,o=sn(q,n); d.line((c+s*r0,c+o*r0,c+s*r1,c+o*r1),fill=O(cor),width=w)
    def pont(d,r,w,cor,cauda=40,ponta=None): d.polygon([(c-w,c+cauda),(c-w*(ponta or .8),c-r+w),(c,c-r),(c+w*(ponta or .8),c-r+w),(c+w,c+cauda)],fill=O(cor))
    def marca(t,cor): g=logo.resize((t,t),Image.LANCZOS); R[0].paste(O(cor),(int(c-t/2),int(c-t/2)),g.split()[3])
    def seg(r=372,w=5): D[3].rounded_rectangle((c-w,c-r,c+w,c+76),w,fill=O(L)); disco(D[3],22,fill=O(L))
    if nome=='numeros':
        disco(D[0],446,fill=O(fu),outline=O(bo),width=12)
        for q in range(60): risco(D[0],q,60,(404 if q%5 else 392),426,nu if q%5==0 else bo,10 if q%5==0 else 5)
        for q in range(1,13): s,o=sn(q,12); D[0].text((c+s*322,c+o*322),str(q),font=FN(104),fill=O(nu),anchor='mm')
        marca(190,lo); pont(D[1],205,20,po); pont(D[2],318,14,po); seg()
    elif nome=='minimo':
        for q in range(12): s,o=sn(q,12); r=20 if q%3==0 else 9; D[0].ellipse((c+s*414-r,c+o*414-r,c+s*414+r,c+o*414+r),fill=O(L if q==0 else nu if q%3==0 else bo))
        D[1].rounded_rectangle((c-15,c-230,c+15,c+15),15,fill=O(po)); D[2].rounded_rectangle((c-9,c-372,c+9,c+9),9,fill=O(po)); D[3].line((c,c-400,c,c+60),fill=O(L),width=6); disco(D[3],20,fill=O(L))
    elif nome=='contagiros':
        disco(D[0],446,fill=O(fu),outline=O(bo),width=14); f=(c-404,c-404,c+404,c+404); D[0].arc(f,180,270,fill=(226,30,40,255),width=30)
        for q in range(60): risco(D[0],q,60,(376 if q%5 else 340),418,nu,14 if q%5==0 else 6)
        for q in range(1,13): s,o=sn(q,12); D[0].text((c+s*280,c+o*280),str(q),font=FN(88),fill=O((255,92,92) if q in(10,11) else nu),anchor='mm')
        marca(150,lo); pont(D[1],215,26,po,60,.12); pont(D[2],345,20,po,70,.1); pont(D[3],408,10,L,96,.2); disco(D[3],44,fill=(26,27,31,255),outline=O(L),width=9)
    elif nome=='piloto':
        disco(D[0],446,fill=O(fu),outline=O(bo),width=20)
        for q in range(60): risco(D[0],q,60,(396 if q%5 else 372),424,nu,16 if q%5==0 else 6)
        D[0].polygon([(c-46,c-366),(c+46,c-366),(c,c-286)],fill=O(L))
        for q in(2,3,4,6,8,9,10): s,o=sn(q,12); D[0].text((c+s*304,c+o*304),str(q),font=FN(120),fill=O(nu),anchor='mm')
        for d,r,w in((D[1],220,34),(D[2],352,24)): d.polygon([(c-8,c+30),(c-w,c-r*.55),(c,c-r),(c+w,c-r*.55),(c+8,c+30)],fill=O(po)); d.polygon([(c-w*.5,c-r*.53),(c,c-r*.86),(c+w*.5,c-r*.53),(c,c-r*.3)],fill=O(fu))
        seg(388,4)
    elif nome=='losango':
        P=lambda e:[(c,c-446+e),(c+330-e*.8,c),(c,c+446-e),(c-330+e*.8,c)]; D[0].polygon(P(0),fill=O(bo)); D[0].polygon(P(20),fill=O(fu)); D[0].line(P(62)+P(62)[:1],fill=O(lo),width=7)
        for t,x,y in(('12',0,-300),('3',216,0),('6',0,300),('9',-216,0)): D[0].text((c+x,c+y),t,font=FN(112),fill=O(nu),anchor='mm')
        pont(D[1],160,20,po); pont(D[2],250,14,po); D[3].rounded_rectangle((c-5,c-262,c+5,c+60),5,fill=O(L)); disco(D[3],26,fill=O(L))
    elif nome=='radar':                        # o segundo e uma varredura de luz
        disco(D[0],446,fill=O(fu),outline=O(bo),width=12)
        for r in(150,290,400): disco(D[0],r,outline=O(lo),width=5)
        for q in range(4): risco(D[0],q,8,-430,430,lo,4)
        for q in range(12): risco(D[0],q,12,(388 if q%3 else 360),430,nu,9 if q%3 else 18)
        y,x=np.mgrid[0:z,0:z]; an=(np.degrees(np.arctan2(x-c,-(y-c))))%360; at=(360-an)%360; al=np.where((np.hypot(x-c,y-c)<430)&(at<70),(1-at/70)**1.5*170,0); R[3]=Image.fromarray(np.dstack([np.full((z,z),v) for v in L]+[al]).astype(np.uint8),'RGBA'); d=ImageDraw.Draw(R[3]); d.line((c,c,c,c-430),fill=O(L),width=7); disco(d,20,fill=O(L))
        pont(D[1],215,22,po); pont(D[2],335,14,po)
    elif nome=='orbita':                       # cada ponteiro e um planeta girando na sua orbita
        for r in(190,300,410): disco(D[0],r,outline=O(bo),width=6)
        for q in range(12): s,o=sn(q,12); D[0].ellipse((c+s*410-9,c+o*410-9,c+s*410+9,c+o*410+9),fill=O(nu))
        marca(170,lo)
        for d,r,t,cor in((D[1],190,52,po),(D[2],300,38,po),(D[3],410,24,L)): d.ellipse((c-t,c-r-t,c+t,c-r+t),fill=O(cor)); d.line((c,c-r+t+4,c,c-r+t+30),fill=O(cor),width=8)
    elif nome=='visor':                        # moldura quadrada e numeros de sete segmentos
        D[0].rounded_rectangle((8,8,z-9,z-9),70,fill=O(fu),outline=O(bo),width=12)
        for q in range(60):
            s,o=sn(q,60); e=404/max(abs(s),abs(o)); g=(34 if q%5==0 else 16)/max(abs(s),abs(o)); D[0].line((c+s*e,c+o*e,c+s*(e-g),c+o*(e-g)),fill=O(nu if q%5==0 else lo),width=12 if q%5==0 else 7)
        def alg(t,x,y):
            A=[segmento(q,30,48,nu,8,(76,122)) for q in t]; [a.putalpha(a.split()[3].point(lambda v:0 if v<70 else v)) for a in A]; px=c+x-sum(a.width for a in A)/2
            for a in A: R[0].alpha_composite(a,(int(px),int(c+y-61))); px+=a.width
        for t,x,y in(('12',0,-292),('3',318,0),('6',0,292),('9',-318,0)): alg(t,x,y)
        D[1].rectangle((c-16,c-200,c+16,c+30),fill=O(po)); D[2].rectangle((c-11,c-312,c+11,c+30),fill=O(po)); D[3].rectangle((c-5,c-330,c+5,c+60),fill=O(L)); D[3].rectangle((c-22,c-22,c+22,c+22),fill=O(L))
    return [x.resize((tam,tam),Image.LANCZOS) if tam!=908 else x for x in R]
def descanso(R,nome,gd,frase,letra,L,nu,bo):   # R = 4 desenhos de 908; devolve os 4 de 227 e o fundo 1280x480 (mostrador maior e frase)
    q=2; cx,cy=620.5*q,237.5*q; r=(172 if gd else 113.5)*q; F=Image.new('RGB',(1280*q,480*q)); d=ImageDraw.Draw(F); fo=lambda z:ImageFont.truetype(f"{AQ}/letras/{LETRAS.get(letra,LETRAS['inter'])[0]}",round(z*q)); fixo=nome in('orbita','radar')
    if gd:
        z=round((113.5*q if fixo else r)*2); a=R[0].resize((z,z),Image.LANCZOS); F.paste(a,(round(cx-z/2),round(cy-z/2)),a)
        if fixo:                               # nestes o ponteiro acompanha o desenho: o mostrador cresce com um anel de horas em volta
            d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=tuple(bo),width=3*q)
            for n in range(1,13): v=np.pi*n/6; d.text((cx+142*q*np.sin(v),cy-142*q*np.cos(v)),str(n),font=fo(30),fill=tuple(nu),anchor='mm')
        else:                                  # ponteiros do maior tamanho que cabe no quadro que o radio gira
            y,x=np.mgrid[0:908,0:908]; h=np.hypot(x-453.5,y-453.5); mr=max(h[np.asarray(R[k].split()[3])>30].max() for k in(1,2,3)); s=max(1,min(449/mr,r/q/113.5)); t=round(908*s/2)*2; c=(t-908)//2; R=[R[0]]+[i.resize((t,t),Image.LANCZOS).crop((c,c,c+908,c+908)) for i in R[1:]]
    if frase:
        T=frase.upper(); z=30
        while True:
            f=fo(z); e=z*q*.2; w=sum(f.getlength(c)+e for c in T)-e
            if w<=1100*q or z<=14: break
            z-=1
        x=cx-w/2; y=cy+r+(35 if gd else 48)*q
        for c in T: d.text((x,y),c,font=f,fill=tuple(nu),anchor='ls' if 0 else 'lm'); x+=f.getlength(c)+e
    F=F.resize((1280,480),Image.LANCZOS); o=[i.resize((227,227),Image.LANCZOS) for i in R]
    if gd: o[0]=F.crop((507,124,734,351)).convert('RGBA')   # o centro vem do mesmo fundo: sem emenda e sem rastro dos ponteiros
    return o,F
# ---------------------------------------------------------------- barra que aparece ao mexer no volume
VOLUMES={'reta':'Reta','pilula':'Arredondada','cartao':'Cantos suaves','blocos':'Blocos','fina':'Fina','grossa':'Grossa','clio':'Carro na estrada','losango':'Losango','degraus':'Degraus','rampa':'Rampa','vu':'Medidor de som','ondas':'Ondas','esportiva':'Esportiva','neon':'Neon','vidro':'Vidro','cheia':'Cheia','pontos':'Pontos','sintonia':'Sintonia'}
def volume_novo(nome,I,L,pan,icone):           # mesmas 6 pecas; o radio mostra a parte cheia ate o ponto do volume
    q=4; X0,X1=13,573; L=tuple(L); pan=tuple(pan); B=(255,255,255); cl=lambda c,f:tuple(int(v+(255-v)*f) for v in c); es=lambda c,f:tuple(int(v*f) for v in c); V=lambda w,h:Image.new('RGBA',(w*q,h*q),(0,0,0,0)); fim=lambda a,w,h:a.resize((w,h),Image.LANCZOS); t={}
    def brilho(a,c,b,f): m=a.split()[3].filter(ImageFilter.GaussianBlur(b*q)).point(lambda v:min(255,int(v*f))); g=Image.new('RGBA',a.size,c+(0,)); g.putalpha(m); g.alpha_composite(a); return g
    a=V(769,63); d=ImageDraw.Draw(a); caixa=lambda r,al,bo:d.rounded_rectangle((q,q,768*q,62*q),r*q,fill=pan+(al,),outline=bo,width=round(1.5*q))
    if nome=='vidro':
        y=np.linspace(0,1,63*q)[:,None]; g=np.zeros((63*q,769*q,4)); g[...,:3]=255; g[...,3]=np.where(y<.5,88-70*y,30+26*y); m=V(769,63); ImageDraw.Draw(m).rounded_rectangle((q,q,768*q,62*q),30*q,fill=(255,)*4); g[...,3]*=np.asarray(m)[...,3]/255; b=V(769,63); ImageDraw.Draw(b).rounded_rectangle((q,q,768*q,62*q),30*q,fill=(8,9,12,120)); b.alpha_composite(Image.fromarray(g.astype(np.uint8),'RGBA')); ImageDraw.Draw(b).rounded_rectangle((q,q,768*q,62*q),30*q,outline=B+(150,),width=round(1.5*q)); a=b
    elif nome=='neon': caixa(31,232,L+(255,))
    elif nome=='esportiva': d.polygon([(26*q,q),(768*q,q),(743*q,62*q),(q,62*q)],fill=pan+(240,)); d.line([(q,62*q),(743*q,62*q)],fill=L+(255,),width=3*q)
    elif nome=='sintonia': caixa(8,240,(150,120,84,255))
    elif nome=='cheia': caixa(31,240,cl(pan,.2)+(255,))
    else: caixa({'vu':8,'clio':18,'degraus':14,'rampa':14}.get(nome,31),238,cl(pan,.2)+(255,))
    t[0]=fim(a,769,63); n=28; e=(X1-X0)/n; fr=cl(pan,.24)
    def barra(on):
        a=V(587,50); d=ImageDraw.Draw(a); c=L if on else fr; O=(255,)
        if nome=='clio':                       # asfalto com faixa; o percorrido fica na cor do tema
            d.rounded_rectangle((X0*q,33*q,X1*q,43*q),3*q,fill=(L if on else (58,61,69))+O)
            for k in range(20): d.rounded_rectangle(((X0+6+k*28)*q,37.2*q,(X0+20+k*28)*q,38.8*q),q,fill=(B if on else (150,154,164))+O)
        elif nome=='losango': d.rounded_rectangle((X0*q,22*q,X1*q,28*q),3*q,fill=c+O); [d.polygon([((X0+k*70)*q,17*q),((X0+k*70+6)*q,25*q),((X0+k*70)*q,33*q),((X0+k*70-6)*q,25*q)],fill=c+O) for k in range(1,8)]
        elif nome=='degraus':
            for k in range(n): h=6+32*k/(n-1); d.rounded_rectangle(((X0+k*e+1)*q,(44-h)*q,(X0+(k+1)*e-4)*q,44*q),2.5*q,fill=(tuple(int(u+(v-u)*k/(n-1)) for u,v in zip(cl(L,.45),L)) if on else fr)+O)
        elif nome=='rampa': d.polygon([(X0*q,42*q),(X1*q,8*q),(X1*q,42*q)],fill=c+O); d.line([(X0*q,42*q),(X1*q,42*q)],fill=c+O,width=3*q)
        elif nome=='vu':
            for k in range(40): w=(X1-X0)/40; z=(46,204,96) if k<24 else (250,196,20) if k<33 else (240,52,48); d.rectangle(((X0+k*w)*q,11*q,(X0+(k+1)*w-3)*q,39*q),fill=(z if on else es(z,.24))+O)
        elif nome=='ondas':
            for k in range(70): w=(X1-X0)/70; h=7+15*abs(np.sin(k*.47)*np.cos(k*.19+.6))+5*abs(np.sin(k*1.7)); d.rounded_rectangle(((X0+k*w)*q,(25-h*.85)*q,(X0+k*w+4.6)*q,(25+h*.85)*q),2.3*q,fill=c+O)
        elif nome=='esportiva':
            for k in range(24): w=(X1-X0-14)/24; x=X0+k*w; d.polygon([((x+14)*q,9*q),((x+w+9)*q,9*q),((x+w-5)*q,41*q),(x*q,41*q)],fill=((L if k<19 else (236,44,44)) if on else fr)+O)
        elif nome=='neon':
            d.rounded_rectangle((X0*q,23*q,X1*q,27*q),2*q,fill=(cl(L,.55) if on else es(L,.32))+O)
            if on: a=brilho(a,L,4,2.2)
        elif nome=='vidro':
            d.rounded_rectangle((X0*q,16*q,X1*q,34*q),9*q,fill=(L+O) if on else (0,0,0,90))
            if on: d.rounded_rectangle(((X0+6)*q,18*q,(X1-6)*q,23*q),2.5*q,fill=cl(L,.38)+O)
        elif nome=='cheia': d.rounded_rectangle((3*q,3*q,584*q,47*q),22*q,fill=(L if on else cl(pan,.14))+O)
        elif nome=='pontos':
            for k in range(n+1): r=5.2 if on else 3.6; x=X0+4+k*(X1-X0-8)/n; d.ellipse(((x-r)*q,(25-r)*q,(x+r)*q,(25+r)*q),fill=c+O)
        elif nome=='sintonia':
            for k in range(57): x=X0+k*(X1-X0)/56; g=k%7==0; d.line((x*q,(12 if g else 19)*q,x*q,38*q),fill=(cl(L,.25) if on else (142,134,122) if g else (92,88,82))+O,width=round((2.6 if g else 1.6)*q))
            d.line((X0*q,38*q,X1*q,38*q),fill=(L if on else (92,88,82))+O,width=2*q)
        return fim(a,587,50)
    t[3],t[4]=barra(0),barra(1); a=V(50,50); d=ImageDraw.Draw(a); bola=lambda r,c:d.ellipse(((25-r)*q,(25-r)*q,(25+r)*q,(25+r)*q),fill=c+(255,))
    if nome=='clio':                           # a silhueta vira o botao, andando para a direita
        g=Image.open(AQ+'/silhueta.png').convert('L'); g=g.crop(g.point(lambda v:255 if v>60 else 0).getbbox()).transpose(Image.FLIP_LEFT_RIGHT); w=49*q; h=round(w*g.height/g.width); g=g.resize((w,h),Image.LANCZOS); y=33*q-h+q; cor=Image.new('RGBA',a.size,B+(0,)); m=Image.new('L',a.size,0); m.paste(g,((a.width-w)//2,y)); cor.putalpha(m)
        k=Image.new('L',a.size,0); kd=ImageDraw.Draw(k); x=(a.width-w)//2; kd.polygon([(x+w*u,y+h*v) for u,v in((.02,.9),(.03,.5),(.14,.15),(.36,.02),(.6,.06),(.76,.45),(.97,.66),(.985,.92))],fill=255); fu=Image.new('RGBA',a.size,(14,15,19,0)); fu.putalpha(k); a.alpha_composite(fu); a.alpha_composite(cor); d=ImageDraw.Draw(a)
        for u in(.245,.79): X,Y,r=x+w*u,y+h*.93,5.3*q; d.ellipse((X-r,Y-r,X+r,Y+r),fill=(18,19,23,255),outline=B+(255,),width=round(1.5*q)); d.ellipse((X-q,Y-q,X+q,Y+q),fill=B+(255,))
    elif nome=='losango': bola(21,pan); d.ellipse((4*q,4*q,46*q,46*q),outline=L+(255,),width=round(2.4*q)); g=icone('renault',26); a.alpha_composite(g.resize((26*q,26*q),Image.LANCZOS),(12*q,12*q))
    elif nome in('degraus','vu','esportiva'): d.rounded_rectangle((22.5*q,4*q,27.5*q,46*q),2.5*q,fill=B+(255,))
    elif nome=='rampa': bola(11,B); bola(4.5,L)
    elif nome=='ondas': d.rounded_rectangle((23*q,3*q,27*q,47*q),2*q,fill=B+(255,))
    elif nome=='neon': bola(8,B); a=brilho(a,L,4,2.4)
    elif nome=='vidro': bola(15,B); d.ellipse((12*q,12*q,38*q,38*q),outline=(200,204,212,255),width=q)
    elif nome=='cheia': bola(18,B)
    elif nome=='pontos': bola(11,B); bola(6,L)
    elif nome=='sintonia': d.rounded_rectangle((23.6*q,2*q,26.4*q,48*q),1.4*q,fill=cl(L,.5)+(255,)); a=brilho(a,L,2.6,1.9)
    t[5]=fim(a,50,50)
    for k in(1,2):
        a=Image.new('RGBA',I[k].size,(255,255,255,0)); g=icone('som',20); a.alpha_composite(g,(0,2)); d=ImageDraw.Draw(a); d.line((3,22,21,3),fill=(255,70,60,255),width=3) if k==2 else None; t[k]=a
    return t
def volume(nome,I,L,pan,icone):                # 0 fundo 769x63, 1/2 nota, 3 trilho, 4 parte cheia, 5 botao
    q=4; t={}; assert [x.size for x in I]==[(769,63),(20,25),(25,25),(587,50),(587,50),(50,50)]
    if nome not in('reta','pilula','cartao','blocos','fina','grossa'): return volume_novo(nome,I,L,pan,icone)
    def fig(w,h,f): a=Image.new('RGBA',(w*q,h*q),(0,0,0,0)); f(ImageDraw.Draw(a)); return a.resize((w,h),Image.LANCZOS)
    cl=lambda c,f:tuple(int(v+(255-v)*f) for v in c); r={'reta':0,'pilula':31,'cartao':16,'blocos':14,'fina':31,'grossa':31}[nome]; bd=cl(pan,.22)
    t[0]=fig(769,63,lambda d:d.rounded_rectangle((0,0,769*q-1,63*q-1),r*q,fill=tuple(pan)+(236,),outline=bd+(255,),width=int(1.4*q))) if r else fig(769,63,lambda d:d.rectangle((0,0,769*q,63*q),fill=tuple(pan)+(236,)))
    al={'reta':8,'pilula':12,'cartao':12,'blocos':20,'fina':4,'grossa':26}[nome]; x0,x1=13,573; y0=25-al/2
    def barra(c):
        def f(d):
            if nome=='blocos':
                n=28; e=(x1-x0)/n
                for k in range(n): d.rounded_rectangle(((x0+k*e+1)*q,y0*q,(x0+(k+1)*e-3)*q,(y0+al)*q),3*q,fill=tuple(c)+(255,))
            else: d.rounded_rectangle((x0*q,y0*q,x1*q,(y0+al)*q),(al/2 if nome!='reta' else 2)*q,fill=tuple(c)+(255,))
        return fig(587,50,f)
    t[3]=barra(cl(pan,.24)); t[4]=barra(L); rb={'reta':9,'pilula':13,'cartao':12,'blocos':0,'fina':9,'grossa':17}[nome]
    t[5]=fig(50,50,(lambda d:(d.ellipse(((25-rb)*q,(25-rb)*q,(25+rb)*q,(25+rb)*q),fill=(255,255,255,255)),d.ellipse(((25-rb*.42)*q,(25-rb*.42)*q,(25+rb*.42)*q,(25+rb*.42)*q),fill=tuple(L)+(255,)))) if rb else (lambda d:d.rounded_rectangle((21*q,8*q,29*q,42*q),4*q,fill=(255,255,255,255))))
    for k in(1,2):
        a=Image.new('RGBA',I[k].size,(255,255,255,0)); g=icone('som',20); a.alpha_composite(g,(0,(25-20)//2)); d=ImageDraw.Draw(a)
        if k==2: d.line((3,22,21,3),fill=(255,70,60,255),width=3)
        t[k]=a
    return t

def volume_icone(t,I,icone,z=44):              # icone grande desenhado no fundo; a peca 1 fica vazia e a 2 (mudo) vira so o risco, no meio dele
    assert I[0].size==(769,63) and I[1].size==(20,25) and I[2].size==(25,25); f=(t.get(0) or I[0]).convert('RGBA').copy(); f.alpha_composite(icone('som',z),(round(43.5-z/2),round(32-z/2))); t[0]=f
    t[1]=Image.new('RGBA',(20,25),(255,255,255,0)); q=4; a=Image.new('RGBA',(100,100),(255,60,50,0)); d=ImageDraw.Draw(a)
    for c,w in(((14,15,19,255),26),((255,60,50,255),14)): d.line((13,87,87,13),fill=c,width=w); r=w/2-.5; [d.ellipse((x-r,y-r,x+r,y+r),fill=c) for x,y in((13,87),(87,13))]
    t[2]=a.resize((25,25),Image.LANCZOS); return t

# ---------------------------------------------------------------- estilo dos icones do menu
TRACOS={'':'Normal','grosso':'Traço grosso','contorno':'Só contorno','disco':'No círculo','quadro':'No quadrado'}
def traco(p,e):
    from PIL import ImageChops
    t=p.width; g=p.resize((t*4,t*4),Image.LANCZOS)
    if e=='grosso': g=g.filter(ImageFilter.GaussianBlur(t*.035)).point(lambda v:max(0,min(255,(v-34)*6)))
    elif e=='contorno': b=g.point(lambda v:255 if v>127 else 0); n=max(3,int(t*.13))|1; g=ImageChops.subtract(b.filter(ImageFilter.MaxFilter(n)),b)
    else:
        m=Image.new('L',g.size,0); d=ImageDraw.Draw(m); q=t*4; d.ellipse((0,0,q-1,q-1),fill=255) if e=='disco' else d.rounded_rectangle((q*.04,q*.04,q*.96,q*.96),q*.2,fill=255)
        z=int(q*(.60 if e=='disco' else .66)); i=Image.new('L',g.size,0); i.paste(g.resize((z,z),Image.LANCZOS),((q-z)//2,(q-z)//2)); g=ImageChops.subtract(m,i)
    return g.resize((t,t),Image.LANCZOS)
# ---------------------------------------------------------------- tela do radio
REGUAS={'':'Atual','antiga':'Rádio antigo','linha':'Linha fina','barras':'Barrinhas'}; ATRAS={'':'Barras','clio':'Silhueta do carro','nada':'Nada'}; ESTACOES={'':'Radinho','numeros':'Números 1 a 6','logos':'Logos'}
def clio(w,h,cor):                             # silhueta (branco sobre preto), na cor do tema e bem apagada
    g=Image.open(AQ+'/silhueta.png').convert('L'); g=g.crop(g.point(lambda v:255 if v>60 else 0).getbbox()); e=min((w-8)/g.width,(h-8)/g.height); g=g.resize((round(g.width*e),round(g.height*e)),Image.LANCZOS)
    m=Image.new('L',(w,h),0); m.paste(g,((w-g.width)//2,(h-g.height)//2)); o=Image.new('RGBA',(w,h),tuple(cor)+(0,)); o.putalpha(m.point(lambda v:int(v*.34))); return o
def regua(e,L):                                # 0 regua 542x72, 1 ponteiro 40x72
    q=4; w,h=542,72; a=Image.new('RGBA',(w*q,h*q),(255,255,255,0)); d=ImageDraw.Draw(a); p=Image.new('RGBA',(40*q,h*q),tuple(L)+(0,)); cl=lambda f:tuple(int(v+(255-v)*f) for v in L)
    def luz(x0,x1,y0,y1,b,f):
        m=Image.new('L',p.size,0); ImageDraw.Draw(m).rounded_rectangle((x0*q,y0*q,x1*q,y1*q),3*q,fill=255); g=Image.new('RGBA',p.size,tuple(L)+(0,)); g.putalpha(m.filter(ImageFilter.GaussianBlur(b*q)).point(lambda v:min(255,int(v*f)))); p.alpha_composite(g)
    if e=='antiga':                            # mostrador iluminado por tras, com agulha
        cr=(255,236,204); y,x=np.mgrid[0:h*q,0:w*q]; g=np.exp(-((y/(h*q)-.5)/.42)**2)*(.75+.25*np.exp(-((x/(w*q)-.5)/.38)**2)); m=Image.new('L',a.size,0); ImageDraw.Draw(m).rounded_rectangle((4*q,5*q,(w-8)*q,(h-5)*q),10*q,fill=255); base=np.array(cl(.25),float)*g[...,None]*.46+np.array((20,15,11.)); a=Image.fromarray(np.dstack([base.clip(0,255),np.asarray(m)*.93]).astype(np.uint8),'RGBA'); d=ImageDraw.Draw(a); d.rounded_rectangle((4*q,5*q,(w-8)*q,(h-5)*q),10*q,outline=cl(.35)+(150,),width=int(1.5*q))
        for n in range(46): X=(12+n*11.5)*q; g_=n%5==0; [d.line((X,y0*q,X,y1*q),fill=cr+(255 if g_ else 170,),width=int((2.6 if g_ else 1.5)*q)) for y0,y1 in((13,27 if g_ else 21),(h-(27 if g_ else 21),h-13))]
        d.line((12*q,h/2*q,(w-12)*q,h/2*q),fill=cr+(90,),width=q); luz(17,23,6,66,5,1.25); luz(18.6,21.4,4,68,1.4,1.3); ImageDraw.Draw(p).rounded_rectangle((18.7*q,3*q,21.3*q,69*q),1.3*q,fill=cl(.55)+(255,))
    elif e=='linha':
        d.rounded_rectangle((12*q,34*q,(w-12)*q,38*q),2*q,fill=(255,255,255,120))
        for n in range(0,46,5): X=(12+n*11.5)*q; d.ellipse((X-4*q,32*q,X+4*q,40*q),fill=(255,255,255,235))
        luz(12,28,28,44,4,.8); dp=ImageDraw.Draw(p); dp.ellipse((9*q,25*q,31*q,47*q),fill=tuple(L)+(255,)); dp.ellipse((15*q,31*q,25*q,41*q),fill=(255,255,255,255))
    elif e=='barras':
        for n in range(46): X=12+n*11.5; z=9+15*abs(np.sin(n*.55))*(.55+.45*abs(np.cos(n*.21))); d.rounded_rectangle(((X-2.6)*q,(36-z)*q,(X+2.6)*q,(36+z)*q),2.6*q,fill=(255,255,255,205 if n%5==0 else 110))
        luz(15,25,6,66,3.5,.9); ImageDraw.Draw(p).rounded_rectangle((15.5*q,4*q,24.5*q,68*q),4.5*q,fill=tuple(L)+(255,))
    return a.resize((w,h),Image.LANCZOS),p.resize((40,h),Image.LANCZOS)
def radio(o,I,L,cor,letra,icone):              # devolve {imagem:desenho} e a lista das 6 figuras das estacoes
    t={}; arq=LETRAS.get(letra,LETRAS['inter'])[0]; assert [I[k].size for k in(0,1,16,24)]==[(542,72),(40,72),(44,44),(393,158)]
    if o.get('regua'): t[0],t[1]=regua(o['regua'],L)
    if o.get('atras')=='clio': t[24]=clio(393,158,L)
    elif o.get('atras')=='nada': t[24]=Image.new('RGBA',(393,158),(0,0,0,0))
    if o.get('nomes'):
        f=ImageFont.truetype(f'{AQ}/letras/{arq}',(16 if letra!='bebas' else 19)*4)
        for k,ic,tx in((23,'faixa','Banda'),(21,'estereo','Estéreo'),(22,'busca','Buscar'),(19,'previa','Prévia'),(20,'antena','Local')):
            w,h=I[k].size; a=Image.new('RGBA',(w*4,h*4),tuple(cor)+(0,)); ImageDraw.Draw(a).text((w*2,53*4),tx,font=f,fill=tuple(cor)+(255,),anchor='mm'); a=a.resize((w,h),Image.LANCZOS); g=icone(ic,34); a.alpha_composite(g,((w-34)//2,7)); t[k]=a
    E=[]
    if o.get('estacoes'):
        f=ImageFont.truetype(f'{AQ}/letras/{arq}',(28 if letra!='bebas' else 34)*4)
        for n in range(1,7):
            lg=(o.get('logos') or {}).get(str(n)) if o['estacoes']=='logos' else None; a=Image.new('RGBA',(176,176),(0,0,0,0))
            if lg:
                g=Image.open(lg).convert('RGBA'); g.thumbnail((176,176),Image.LANCZOS); m=Image.new('L',(176,176),0); ImageDraw.Draw(m).rounded_rectangle((0,0,175,175),34,fill=255); a.paste(g,((176-g.width)//2,(176-g.height)//2)); a.putalpha(Image.fromarray(np.minimum(np.asarray(a.split()[3]),np.asarray(m))))
            else: d=ImageDraw.Draw(a); d.rounded_rectangle((6,6,169,169),38,fill=(0,0,0,96),outline=(255,255,255,70),width=5); d.text((88,90),str(n),font=f,fill=(255,255,255,255),anchor='mm')
            E.append(a.resize((44,44),Image.LANCZOS))
    return t,E
