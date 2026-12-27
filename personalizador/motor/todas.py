# desenha TODAS as telas: original (ingles) e montado (portugues). uso: todas.py montagem bin rotulo saida coluna parede
import sys,os,json
M,BIN,X,OUT,COL,PAR=sys.argv[1:7]; COL=int(COL); sys.path.insert(0,M)
from od8 import FS
fs=FS(BIN)
for k in fs.f:
    if k.startswith(('/apps/Data/','/apps/WallPaper/','/apps/Language/','/apps/CarPlay/')): os.makedirs(X+os.path.dirname(k),exist_ok=True); open(X+k,'wb').write(fs.r(k))
sys.argv=['',M,X,OUT]; exec(open(M+'/monta.py').read()); os.makedirs(OUT,exist_ok=True)
FN=lambda s:ImageFont.truetype(M+'/letras/Inter_24pt-Medium.ttf',s)
if os.environ.get('LETRA'): import extras; FN=extras.liga_previa(fs.r('/apps/Font30_8Bit.vft'))   # previa com a letra de verdade do radio
H24=os.environ.get('HORA24')=='1'; W=(255,255,255,255)
def lin(n): return [l.split('\t') for l in open(f'{X}/apps/Language/{n}.txt','rb').read().decode('utf-16').split('\n')]
ARQ=[f[:-4] for f in sorted(os.listdir(X+'/apps/Language')) if f.endswith('.txt') and not f.startswith('.')]
LG={}
for n in ARQ:
    LG[n]={}
    for p in lin(n)[1:]:
        if len(p)>16: LG[n].setdefault(p[1].strip('"').strip(),p[COL].strip('"') or p[2].strip('"'))
SEM={}
EX={'歌曲名':'Nome da música','艺术家':'Artista','专辑名':'Álbum','专辑':'Álbum','华为B199':'iPhone','连接中':'Conectando...','升级中...':'Atualizando...','内部卡':'Cartão interno'} if COL==16 else {'歌曲名':'Song','艺术家':'Artist','专辑名':'Album','专辑':'Album','华为B199':'iPhone','连接中':'Connecting...','升级中...':'Updating...','内部卡':'Internal Card'}
def tr(n,t):
    o=[('Setup','Setup'),('Bt','Bt'),('Radio','Radio'),('Player','Player'),('AuxIn','Video'),('Main','Main'),('Back','Video')]; pr=[a for q,a in o if n.startswith(q)]+['Link','Main','Setup','SystemBar','Player','Bt','Video','TipBox']
    for a in pr:
        if t.strip() in LG[a]: return LG[a][t.strip()]
    if t.strip() in EX: return EX[t.strip()]
    if any(ord(c)>0x2e80 for c in t): SEM.setdefault(n,[]).append(t)
    return t
VAL={'ViewShowStrLoc':'','ViewShowStrMainFreqNum':'87.50','ViewShowStrBand':'FM1'}
def quebra(d,t,f,w):
    L=['']
    for p in t.split(' '):
        if d.textlength((L[-1]+' '+p).strip(),font=f)<=w or not L[-1]: L[-1]=(L[-1]+' '+p).strip()
        else: L.append(p)
    return L
def tela(n,fundo,so=None,fora=(),sel=()):
    b=open(f'{X}/apps/Data/{n}.data','rb').read(); I=imgs(b); im=fundo.copy(); d=ImageDraw.Draw(im); vis=True; T=[]; j=-1
    def cola(q,x,y):
        if q is not None and q<len(I) and I[q]:
            a=I[q]
            if x+a.width<=0 or y+a.height<=0: return
            if x<0 or y<0: a=a.crop((max(0,-x),max(0,-y),a.width,a.height)); x,y=max(x,0),max(y,0)
            if x<1280 and y<480 and a.width and a.height: im.alpha_composite(a,(x,y))
    for k in ler(b):
        x,y=k['a']; w,h=k['r'][2:]; o=k['o']
        if k['p'] is None: j+=1; vis=(so is None or j in so) and j not in fora
        if not vis or (w<=0 or h<=0): continue
        if k['t'] in('janela','botao'): cola(u(b,o+(0xe8 if k['n'] in sel else 0xe4)),x,y)
        elif k['t']=='imagem': cola(1 if n=='VolumeBar' and os.environ.get('LETRA') else u(b,o+0x104),x,y)
        elif k['t']=='barra':
            q=[u(b,o+c) for c in(0xe4,0xe8,0xec,0xf0)]; cola(q[0],x,y)
            f=I[q[1]] if q[1]<len(I) else None
            if f and q[1]!=q[0]:
                v=w>=h; c=f.crop((0,0,f.width//2,f.height)) if v else f.crop((0,f.height//2,f.width,f.height)); im.alpha_composite(c,(max(x,0),max(y,0)+(0 if v else f.height//2)))
            t=I[q[2]] if q[2]<len(I) else None
            if t and max(t.size)<90: cx,cy=(x+w//2,y+h//2); im.alpha_composite(t,(max(0,cx-t.width//2),max(0,cy-t.height//2)))
        if k['t']=='texto': T.append((k,nome(b,o+0xd4),u(b,o+0x1c8),u(b,o+(0x1b8 if k['p'] in sel else 0x1b0))))
    for k,t,fl,c in T:
        x,y=k['a']; w,h=k['r'][2:]; t=VAL.get(k['n'],tr(n,t)); f=FN(24)
        if n=='Radio' and k['n']=='ViewShowStrMainFreqNum':   # o radio escreve a frequencia grande com estas imagens
            Z=[I['0.987654321'.index(q)+25] for q in t]; px=x+(w-sum(q.width for q in Z))//2
            for q in Z: im.alpha_composite(q,(px,y)); px+=q.width
            continue
        cor=(c&255,(c>>8)&255,(c>>16)&255,255)
        if not t: continue
        L=quebra(d,t,f,w) if fl&0x10 and w>0 else [t]
        if len(L)==1 and not fl&0x10 and d.textlength(t,font=f)>w>0: COMP.append((n,t,int(d.textlength(t,font=f)),w))
        for r,l in enumerate(L):
            yy=y+h/2+(r-(len(L)-1)/2)*29 if fl&4 else y+14+r*29
            xx,a=(x+w/2,'mm') if fl&1 else (x+w,'rm') if fl&2 else (x,'lm'); d.text((xx,yy),l,font=f,fill=cor,anchor=a)
    return im
COMP=[]
pv=Image.open(__import__('os').environ['EXTRAIDO']+'/apps/Preview/1.jpg').convert('RGBA')
def barra(im,t):
    b=pv.crop((0,0,1280,46)); d=ImageDraw.Draw(b); d.rectangle((95,0,520,46),fill=b.getpixel((400,8))); d.text((106,23),t,font=FN(25),fill=W,anchor='lm')
    if os.environ.get('LETRA'): d.rectangle((560,0,740,46),fill=b.getpixel((400,8))); d.text((632,24),'15:19' if H24 else '03:19 PM',font=FN(24),fill=W,anchor='mm')
    if COL==16:                                # icones novos, lidos do arquivo montado
        z=b.getpixel((400,8))
        for k,cx,cy,w in((2,62,24,40),(4,894,26,24),(7,935,26,40),(11,1017,25,40),(13,1147,24,44),(5,1227,23,44)): d.rectangle((cx-w//2,0,cx+w//2,46),fill=z); a=SB[k]; o=Image.new('RGBA',(1280,60),(0,0,0,0)); o.paste(a,(cx-a.width//2,max(0,cy-a.height//2))); b.alpha_composite(o.crop((0,0,1280,46)))
    im.paste(b,(0,0)); return im
wp=Image.open(f'{X}/apps/WallPaper/{PAR}.jpg').convert('RGBA'); PT=Image.new('RGBA',(1280,480),(0,0,0,255)); GRID=[]
def salva(n,im): im.convert('RGB').save(f'{OUT}/{n}.jpg',quality=88); GRID.append(n)
S_=lambda t:LG['SystemBar'].get(t,LG['Setup'].get(t,LG['Main'].get(t,t)))

A=sys.argv; CORES=([int(q) for q in __import__('os').environ['FUNDOS'].split(',')] if 'FUNDOS' in __import__('os').environ else [0,1,2,3,4]) if COL==16 else [0]
G=[('Menu e barra',['menu1','menu2','painel','volume']),('Rádio',['Radio']),('CarPlay e Android',['icone','CarPlay','AndroidAuto','Phonelink','MainLink','AirPlay','AndroidWireless']),
('Bluetooth',['BtMusic','BtDial','BtBook','BtBookSearch','BtRecord','BtTalk','BtSetup']),('Mídia e câmera',['PlayerAudio','PlayerList','PlayerVideo','PlayerPhoto','AuxIn']),
('Ajustes',['SetupBasic','SetupRestaurar','SetupRadioArea','SetupWheel','SetupPassword','SetupAudio','SetupBalance','SetupVideo','SetupWallPaper','SetupScreenSaver','SetupTime','SetupVersion','ajustes2']),
('Outras',['ScreenSaver','SetupLogo','SetupUpdate','SetupUpdateApp','SetupScreenLearn','SetupGain'])]
NM=dict(icone='Ícone que volta para a multimídia, dentro do CarPlay',menu1='Menu, página 1',menu2='Menu, página 2',painel='Barra de arrastar',volume='Barra de volume',Radio='Rádio',CarPlay='Espera do CarPlay',AndroidAuto='Espera do Android Auto',Phonelink='Espelhar celular',MainLink='Tipo de conexão',AirPlay='Espelhar iPhone sem fio',AndroidWireless='Espelhar Android sem fio',BtMusic='Música Bluetooth',BtDial='Discar',BtBook='Contatos',BtBookSearch='Buscar contato',BtRecord='Chamadas',BtTalk='Em chamada',BtSetup='Conexão Bluetooth',PlayerAudio='Música do USB ou SD',PlayerList='Lista de arquivos',PlayerVideo='Vídeo',PlayerPhoto='Fotos',AuxIn='Ajuste de imagem da câmera e AV',SetupBasic='Básico',SetupRestaurar='Restaurar padrão',SetupRadioArea='Região do rádio',SetupWheel='Botões do volante',SetupPassword='Senha da fábrica',SetupAudio='Som',SetupBalance='Balanço',SetupVideo='Tela',SetupWallPaper='Papel de parede',SetupScreenSaver='Descanso de tela',SetupLanguage='Idioma',SetupTime='Relógio',SetupVersion='Versão',ajustes2='Lista de ajustes, final',ScreenSaver='Relógio do descanso de tela',SetupLogo='Imagem da abertura',SetupUpdate='Atualização',SetupUpdateApp='Atualizando',SetupScreenLearn='Aprender botões',SetupGain='Volumes por fonte')
SEL={'SetupBasic':'Basic','SetupRestaurar':'Basic','SetupRadioArea':'RadioArea','SetupWheel':'Wheel','SetupPassword':'Password','SetupAudio':'EQ','SetupBalance':'EQ','SetupVideo':'Video','SetupWallPaper':'WallPaper','SetupScreenSaver':'ScreenSaver','SetupLanguage':'Language','SetupTime':'Time','SetupVersion':'Version'}
PRETO=('CarPlay','AndroidAuto','AirPlay','AndroidWireless','AuxIn','PlayerVideo','PlayerPhoto','ScreenSaver','SetupUpdateApp')
IM=lambda n:imgs(open(f'{X}/apps/Data/{n}.data','rb').read()); MA=IM('Main'); SB=IM('SystemBar'); P1=lambda t:LG['Main'].get(t) or t
ING=lambda n:[l.split('\t') for l in open(__import__('os').environ['EXTRAIDO']+f'/apps/Language/{n}.txt','rb').read().decode('utf-16').split('\n')]   # nome em ingles vem do original
PAR_=lambda n:{a[2]:b[COL] for a,b in zip(ING(n)[1:],lin(n)[1:]) if len(a)>16 and len(b)>16}
EN,ES,ET=PAR_('Main'),PAR_('SystemBar'),PAR_('Setup')
BT=(0x464,0x858,0xc4c,0x1040,0x1434,0x1828,0x1c2c,0x2020,0x2414,0x2808)
def menu(im,pg):                                # posicoes, imagens e nomes lidos do proprio arquivo do menu
    b=open(f'{X}/apps/Data/Main.data','rb').read(); im.alpha_composite(MA[0],(0,48)); d=ImageDraw.Draw(im)
    for o in BT[5*pg:5*pg+5]:
        x,y=i(b,o+0xd4)-1280*pg,97+i(b,o+0xd8); im.alpha_composite(MA[u(b,o+0xe4)],(x,y)); c,t=o+u(b,o+0x10c)-o,u(b,o+0x114)
        im.alpha_composite(MA[9 if o==0x1828 else u(b,c+0x104)],(x+i(b,c+0xd4),y+i(b,c+0xd8))); tx,ty,w,h=[i(b,t+0x19c+4*q) for q in range(4)]; d.text((x+tx+w/2,y+ty+h/2),'SD' if o==0x1828 else LG['Main'].get(nome(b,t+0xd4),nome(b,t+0xd4)),font=FN(24),fill=(lambda c:(c&255,c>>8&255,c>>16&255,255))(u(b,t+0x1b0)),anchor='mm')
    return barra(im,EN['Menu'])
def icone_cp(im):                               # simulacao da tela do CarPlay: so o nosso icone e real
    d=ImageDraw.Draw(im)
    for q in range(8):
        x,y=190+(q%4)*262,72+(q//4)*204
        if q==5: a=Image.open(f'{X}/apps/CarPlay/icon_120x120.png').convert('RGBA'); im.alpha_composite(a,(x,y))
        else: d.rounded_rectangle((x,y,x+119,y+119),27,fill=(58,61,67,255))
    return im
def painel(im):
    a=SB[16].copy(); a.putalpha(a.split()[3].point(lambda v:v*225//255)); im=menu(im,0); im.alpha_composite(a); d=ImageDraw.Draw(im); barra(im,EN['Menu'])
    sem,mes,dia=(ES['Sat'],ES['M '].strip(),ES['D'].strip()); 
    if min(min(p[:3]) for p in SB[33].getdata() if p[3]>200)<200:          # tema com numeros de segmentos: o relogio usa as imagens do arquivo
        px=78
        for q in '14:20': z=SB[33+'0123456789:'.index(q)]; im.alpha_composite(z,(px,74)); px+=z.width
    else: d.text((78,98),'14:20',font=FN(54),fill=W,anchor='lm')
    d.text((115,146),f'{sem}   12{mes[:1]} 26{dia[:1]}',font=FN(23),fill=W,anchor='lm')
    for n,(x,t) in enumerate(((112,'WallPaper'),(374,'TFT'),(634,'Mute'),(887,'BT'),(1133,'EQ'))): im.alpha_composite(SB[18+2*n+(1 if n==3 else 0)],(x-42,182)); d.text((x,280),ES[t],font=FN(23),fill=W,anchor='mm')
    for y,k,v,t in((335,31,.70,'70'),(415,32,.30,'10')):
        im.alpha_composite(SB[k],(84,y-SB[k].height//2)); im.alpha_composite(SB[28],(169,y-27)); w=int(947*v); im.alpha_composite(SB[29].crop((0,0,w,54)),(169,y-27)); b=SB[30]; im.alpha_composite(b,(169+w-19,y-27)); d.text((1160,y),t,font=FN(23),fill=W,anchor='lm')
    return im
def lateral(im,sel,rola=0):
    b=open(f'{X}/apps/Data/SetupMenu.data','rb').read(); a=tela('SetupMenu',Image.new('RGBA',(1280,480),(0,0,0,0)),sel=('ViewShowButtonSetup'+sel,) if sel else ())
    im.alpha_composite(a); return im
import tela as TL
def lateral(im,sel):                            # rola a lista ate o item escolhido aparecer
    g=globals(); L0=ler(open(f'{X}/apps/Data/SetupMenu.data','rb').read()); y=max([k['a'][1] for k in L0 if k['n']=='ViewShowButtonSetup'+sel] or [0]); r=max(0,y-380) if sel!='Fim' else 400
    v=g['ler']; g['ler']=lambda b:[dict(k,a=(k['a'][0],k['a'][1]-(r if k['p'] is not None else 0))) for k in L0]
    try: a=tela('SetupMenu',Image.new('RGBA',(1280,480),(0,0,0,0)),sel=('ViewShowButtonSetup'+sel,))
    finally: g['ler']=v
    a.paste((0,0,0,0),(354,0,1280,480)); a.paste((0,0,0,0),(0,0,1280,54)); im.alpha_composite(a); return im
def faz(n,f):
    if n=='icone': return icone_cp(PT.copy())
    if n in('menu1','menu2'): return menu(f,int(n[-1])-1)
    if n=='painel': return painel(f)
    if n=='ScreenSaver':                        # hora de exemplo 10:09:35, girando os ponteiros como o radio faz
        im=PT.copy(); R=IM('ScreenSaver'); q=u(open(f'{X}/apps/Data/ScreenSaver.data','rb').read(),0x5c+0xe4); im.alpha_composite(R[q].convert('RGBA'),(0,0)) if q<len(R) else None; im.alpha_composite(R[0],(507,124))
        for q,a in((1,304.8),(2,57.5),(3,210)): im.alpha_composite(R[q].rotate(-a,Image.BICUBIC),(507,124))
        return im
    if n=='volume': return tela('VolumeBar',menu(f,0))
    if n=='ajustes2': return barra(lateral(f,'Fim'),ES['Setup'])
    q='SetupBasic' if n=='SetupRestaurar' else n; kw={'SetupBasic':dict(fora=(1,2)),'SetupRestaurar':dict(so=(0,2)),'PlayerPhoto':dict(fora=(1,)),'AuxIn':dict(so=(1,2))}.get(n,{})
    if n=='Radio': kw=dict(sel=('ViewShowButtonSubFreq1',))
    im=tela(q,PT if n in PRETO else f,**kw); d=ImageDraw.Draw(im)
    if n=='PlayerAudio': im.alpha_composite(IM('PlayerAudio')[0].convert('RGBA'),(253,80))   # disco que o programa desenha
    if n=='SetupVideo':
        for y,t in((131,'Brightness:'),(180,'Contrast:'),(234,'Saturation:')): d.text((376,y),ET[t],font=FN(24),fill=W,anchor='lm')
    if n=='SetupWallPaper':
        for k in range(4):
            a=Image.open(f'{X}/apps/WallPaper/{k}.jpg').resize((286,128)); x,y=409+(k%2)*330,125+(k//2)*160; im.paste(a,(x+2,y+2)); d.rectangle((x,y,x+289,y+131),outline=(255,190,60) if k==CUR else (200,205,215),width=2)
    if n=='SetupLanguage':
        J=IM('SetupLanguage')
        for k in range(6):
            y=92+k*56; d.line((354,y+53,1280,y+53),fill=(70,74,84))
            q=(3,23,5,9,12,14)[k]; im.alpha_composite(J[q],(420,y+10))
    if n in SEL: im=lateral(im,SEL[n])
    elif n.startswith('Setup') and n!='SetupUpdateApp': im=lateral(im,'Password')
    t={'Radio':EN['Radio'],'BtMusic':EN['BT Music'],'Phonelink':EN['PhoneLink'],'MainLink':EN['PhoneLink'],'PlayerAudio':ES['Music'],'PlayerList':ES['Files'],'AuxIn':'AV-IN'}.get(n,ES['BT'] if n.startswith('Bt') else NM[n] if COL==16 and n.startswith('Setup') else {'SetupAudio':'Sound'}.get(n,'Setup'))
    return im if n in PRETO and n!='AuxIn' or n=='SetupUpdateApp' else barra(im,t)
for CUR in CORES:
    f=Image.open(f'{X}/apps/WallPaper/{CUR}.jpg').convert('RGBA')
    for _,L in G:
        for n in L: faz(n,f.copy()).convert('RGB').save(f'{OUT}/{n}_{CUR}.jpg',quality=88)
json.dump([[g,[[n,NM[n]] for n in L]] for g,L in G],open(OUT+'/lista.json','w'),ensure_ascii=False)
print(sum(len(L) for _,L in G),'telas; sem traducao',SEM,'; largo',sorted(set(COMP)))
