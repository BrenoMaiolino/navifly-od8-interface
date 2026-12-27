# escolhas do personalizador (arquivo json em AJUSTE) aplicadas por cima de um tema; so mexe em desenho, cor e texto
import os,json,colorsys
import numpy as np
from PIL import Image
A=json.load(open(os.environ['AJUSTE'],encoding='utf-8')); t3=lambda c:tuple(int(x) for x in c)
CARTAO={'neon','retro','digital90','digital_ambar','couro'}                         # temas com cor propria no desenho: a cor gira junto
FUNDO=CARTAO|{'vidro','carbono','trilha','espaco','quadrinhos','branco'}
BRANCO=(255,255,255)
def troca(de,para):
    h0,s0,v0=colorsys.rgb_to_hsv(*[x/255 for x in de]); h1,s1,v1=colorsys.rgb_to_hsv(*[x/255 for x in para]); fs,fv=min(s1/max(s0,.05),1.6),min(max(v1/max(v0,.05),.35),1.3)
    def im(x):
        al=x.split()[3] if x.mode=='RGBA' else None; h,s,v=x.convert('RGB').convert('HSV').split(); g=int(round((h1-h0)*256)); sat=np.asarray(s).astype(float); val=np.asarray(v).astype(float); val=val*(1+(fv-1)*(sat/255))
        o=Image.merge('HSV',(h.point(lambda q:(q+g)%256),Image.fromarray((sat*fs).clip(0,255).astype(np.uint8)),Image.fromarray(val.clip(0,255).astype(np.uint8)))).convert('RGB')
        if al is not None: o=o.convert('RGBA'); o.putalpha(al)
        return o
    return im
def liga(TEMA,TEMAS,cartao,fundo):
    T=TEMAS[TEMA]; de=T['lar']; cor=t3(A['cor']) if A.get('cor') else None; muda=troca(de,cor) if cor else None
    if cor:
        px=lambda c:muda(Image.new('RGB',(1,1),tuple(c))).getpixel((0,0))
        def perto(c):
            h,s,_=colorsys.rgb_to_hsv(*[x/255 for x in c]); d=abs(h-colorsys.rgb_to_hsv(*[x/255 for x in de])[0]); return s>.3 and min(d,1-d)<.08
        for k in('mi','mia','tx','txa','ic','pan','num'):
            if k in T and (TEMA in CARTAO or perto(T[k])): T[k]=px(T[k])
        if 'rel' in T: T['rel']=tuple(cor if tuple(c)==tuple(de) else px(c) if TEMA in CARTAO or perto(c) else c for c in T['rel'])
        T['lar']=cor
    if cor and TEMA not in('painel','minimalista','neon','digital90'):   # cartao em destaque claro pede desenho escuro, e o contrario
        lum=.3*cor[0]+.59*cor[1]+.11*cor[2]; lm=lambda c:.3*c[0]+.59*c[1]+.11*c[2]
        for k in(('mia',) if TEMA=='porsche' else ('mia','txa')):
            if abs(lum-lm(T.get(k,BRANCO)))<75: T[k]=(18,20,26) if lum>128 else BRANCO
    for k in('mi','mia','tx','txa','ic','pan'):
        if A.get(k): T[k]=t3(A[k])
    if A.get('numeros')=='segmentos': T['num']=t3(A['num']) if A.get('num') else T.get('num',T['lar'])
    elif A.get('numeros')=='normal':
        T.pop('num',None)
        if A.get('num'): T['numcor']=t3(A['num'])
    elif A.get('num'): T['num' if 'num' in T else 'numcor']=t3(A['num'])
    for k in('semesp','pix'):
        if A.get(k) is not None: T[k]=1 if A[k] else 0
    if any((A.get('radio') or {}).values()): T['radio']=A['radio']
    T['fator']=A.get('tamanho') or 1
    if A.get('tamanho'): T['z']=tuple(max(24,int(x*A['tamanho'])) for x in T['z'])
    if any(A.get('rel') or []): T['rel']=tuple(t3(n) if n else c for n,c in zip(A['rel'],T.get('rel',((20,22,27),(82,88,100),BRANCO,BRANCO,(74,79,92)))))
    for k in('letra','relogio','volume','traco'):
        if A.get(k): T[k]=A[k]
    for k in('barra','versao','telas','balanco','descanso','frase','trilho','botoes'):
        if A.get(k): T[k]=A[k]
    if A.get('menu'): import telas; T['menu']=A['menu']; telas.cores_menu(T,A)
    T['desenhos']={int(k):v for k,v in (A.get('desenhos') or {}).items()}; T['nomes']=A.get('nomes') or {}
    if A.get('destaque') is not None: T['destaque']=[int(x) for x in A['destaque']]
    def c2(n,*a):
        if not(cor and n in CARTAO): return cartao(n,*a)
        T['lar']=de
        try: return muda(cartao(n,*a))
        finally: T['lar']=cor
    def f2(_):
        n=A.get('fundo') or TEMA; F=TEMAS[n]; base=de if n==TEMA else F['lar']; nova=t3(A['corfundo']) if A.get('corfundo') else cor if n==TEMA else None
        if not nova: return fundo(n)
        guarda=F['lar']; F['lar']=base if n in FUNDO else nova
        try: r=fundo(n)
        finally: F['lar']=guarda
        return troca(base,nova)(r) if n in FUNDO else r
    json.dump({**{k:list(T.get(k,BRANCO)) for k in('mi','mia','tx','txa','ic')},'cor':list(T['lar']),'pan':list(T.get('pan',(15,17,22))),'num':list(T.get('num',T.get('numcor',BRANCO))),'seg':'num' in T,'letra':T.get('letra') or 'original','relogio':T.get('relogio') or 'padrao','volume':T.get('volume') or ('' if TEMA=='carro' else 'reta'),'semesp':bool(T.get('semesp')),'pix':bool(T.get('pix')),'rel':[list(c) for c in T.get('rel',((20,22,27),(82,88,100),BRANCO,BRANCO,(74,79,92)))]},open(os.environ['AJUSTE']+'.cores','w'))
    return c2,f2
