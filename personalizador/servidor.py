# Personalizador da NaviFly OD8: monta as telas de verdade a partir da copia do SEU radio.
# uso: python personalizador/servidor.py nordump.bin      (depois abra http://localhost:3091)
# So atende este computador e nunca escreve em cartao nem no radio.
import hashlib,http.server,base64,io,json,os,sys,subprocess,threading,tempfile,shutil,re,time
AQ=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(AQ); M=AQ+'/motor'; L=R+'/gerador/logos'; PORTA=int(os.environ.get('PORTA') or 3091)
INICIO='cd94b11e8e6185e938ccb6facb32c340e785b54fa40c0a64269c10130472de03'; TELAS='3daa9245a258c61906d00c0b94bfc7e05119fd21944d7102ab197931633de446'   # unica versao testada
def confere(f):                                # recusa radio de outra versao ou copia ja modificada
    d=open(f,'rb').read(); h=lambda b:hashlib.sha256(b).hexdigest()
    if len(d)!=1<<24: sys.exit(f'A copia tem {len(d)} bytes e deveria ter 16777216. Refaca a copia.')
    if h(d[:0x1a0000])!=INICIO: sys.exit('Este radio tem outra versao de sistema. NAO e compativel: nao instale.')
    if h(d[0x1a0000:0xf90000])!=TELAS: sys.exit('A interface desta copia nao e a de fabrica. Use a copia original do seu radio.')
    return os.path.abspath(f)
if len(sys.argv)!=2 or not os.path.isfile(sys.argv[1]): sys.exit('Use: python personalizador/servidor.py nordump.bin   (a copia original do seu radio)')
O=confere(sys.argv[1]); sys.path.insert(0,M)
import numpy as np
from PIL import Image,ImageDraw
import temas,extras,telas
TMP=tempfile.mkdtemp(prefix='personalizador_'); EX=TMP+'/extraido'
def extrai():                                  # abre o sistema da copia em uma pasta temporaria, apagada ao fechar
    from od8 import FS
    fs=FS(O)
    for k in fs.f: f=EX+k; os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'wb').write(fs.r(k))
extrai()
TR=threading.Lock(); FEITOS=[]; N=[0]
ICONES=sorted(f[:-4] for f in os.listdir(M+'/icones') if f.endswith('.png') and not f.startswith('.') and f not in('xis.png','caixa.png'))
MARCAS=['renault']+sorted(f[:-4] for f in os.listdir(L) if f.endswith('.png') and not f.startswith('.') and not f.endswith('_icone.png'))
CART=[(2,0x464,'Rádio','radio','收音机'),(3,0x858,'CarPlay','maca','CarPlay'),(5,0xc4c,'Centro','marca',None),(6,0x1040,'USB','usb','USB'),(7,0x1434,'Bluetooth','bt','蓝牙'),(9,0x1828,'SD','sd',None),(10,0x1c2c,'AV-IN','cam',None),(11,0x2020,'Ajustes','aj','设置'),(12,0x2414,'Espelhar','fone','手机互联'),(13,0x2808,'Música BT','nota','蓝牙音乐')]
V6=['grafite','preto','laranja','losango']; NV6={'grafite':'Grafite','preto':'Preto','laranja':'Laranja','losango':'Losango'}
CORES=('cor','mi','mia','tx','txa','ic','pan','num','corfundo')
def limpa(p):                                  # so passa o que existe na lista de opcoes
    E=lambda v,ls:v if v in ls else None; c3=lambda v:[max(0,min(255,int(x))) for x in v] if isinstance(v,list) and len(v)==3 else None; a={}
    tema=E(p.get('tema'),temas.TEMAS) or 'esportivo_preto'
    for k in CORES:
        v=c3(p.get(k))
        if v: a[k]=v
    for k,ls in(('fundo',temas.TEMAS),('letra',['original',*extras.LETRAS]),('relogio',extras.RELOGIOS),('volume',extras.VOLUMES),('traco',extras.TRACOS),('numeros',('normal','segmentos'))):
        v=E(p.get(k),ls)
        if v: a[k]=v
    if tema=='carro' and p.get('fundo') in['v6_'+n for n in V6]: a['fundov6']=p['fundo'][3:]
    if tema=='carro' and a.get('corfundo') and not a.get('fundo'): a['fundo']='simples'; a.pop('fundov6',None)
    a['versao']=re.sub(r'[^\w \-+.&!]','',str(p.get('versao') or ''))[:12].strip(); a['menu']=E(p.get('menu'),telas.MENUS) or ''; a['barra']=E(p.get('barra'),telas.BARRAS) or ''; a['trilho']=E(p.get('trilho'),telas.TRILHOS) or ''; a['botoes']=E(p.get('botoes'),telas.BOTOES) or ''
    a['descanso']='grande' if p.get('descanso')=='grande' else ''; a['frase']=re.sub(r"[^\w \-+.,&!?']",'',str(p.get('frase') or ''))[:36].strip()
    for k in('semesp','pix','telas','balanco'):
        if isinstance(p.get(k),bool): a[k]=p[k]
    r=p.get('radio') if isinstance(p.get('radio'),dict) else {}; a['radio']={'nomes':r.get('nomes') is True,**{k:E(r.get(k),ls) or '' for k,ls in(('estacoes',extras.ESTACOES),('regua',extras.REGUAS),('atras',extras.ATRAS))}}
    if isinstance(p.get('tamanho'),(int,float)): a['tamanho']=max(.7,min(1.15,float(p['tamanho'])))
    if isinstance(p.get('rel'),list) and len(p['rel'])==5: a['rel']=[c3(x) for x in p['rel']]
    ids={str(c[0]) for c in CART if c[0]!=5}; a['desenhos']={k:v for k,v in (p.get('desenhos') or {}).items() if k in ids and v in ICONES}
    a['nomes']={k:re.sub(r'[^\w \-+.&!]','',str(v))[:12].strip() for k,v in (p.get('nomes') or {}).items() if k in {c[4] for c in CART if c[4]}}; a['nomes']={k:v for k,v in a['nomes'].items() if v}
    if isinstance(p.get('destaque'),list): a['destaque']=[c[1] for c in CART if c[1] in p['destaque']]
    centro=re.sub(r'[^\w \-+.&!]','',str(p.get('centro') or ''))[:11].strip() or 'Clio Campus'
    return tema,a,centro,E(p.get('marca'),MARCAS) or 'renault',bool(p.get('h24',True))
def logos(p,D):                                # logos enviados na pagina: so PNG pequeno, regravado aqui
    o={}
    for k,v in ((p.get('radio') or {}).get('logos') or {}).items():
        if k not in '123456' or len(k)!=1 or not isinstance(v,str) or not v.startswith('data:image/png;base64,') or len(v)>60000: continue
        im=Image.open(io.BytesIO(base64.b64decode(v[22:],validate=True)),formats=['PNG'])
        if max(im.size)>128: continue
        im.convert('RGBA').save(f'{D}/logo{k}.png'); o[k]=f'{D}/logo{k}.png'
    return o
def roda(args,env):
    r=subprocess.run([sys.executable,'-X','utf8','-W','ignore',*args],env=env,capture_output=True,text=True,encoding='utf-8',timeout=240); return r.returncode,r.stdout+r.stderr
def monta(p):
    tema,a,centro,marca,h24=limpa(p)
    with TR:
        N[0]+=1; k=str(N[0]); D=f'{TMP}/{k}'; os.makedirs(D); a['radio']['logos']=logos(p,D); json.dump(a,open(D+'/a.json','w',encoding='utf-8'))
        env={**{k:v for k,v in os.environ.items() if k not in('COR','MARCA','LISTA')},'EXTRAIDO':EX,'PAREDES':M+'/fundos','ICONE':L+'/renault_icone.png','AJUSTE':D+'/a.json','TEMA':tema,'LISTA':'tema,grafite,preto,brilho','NOMEC':centro,'LETRA':'1','HORA24':'1' if h24 else '0','FUNDOS':'0'}
        if tema=='carro':
            l=['brilho' if n=='laranja' and a.get('cor') else n for n in V6]; f=a.get('fundov6'); f='brilho' if f=='laranja' and a.get('cor') else f
            env['LISTA']=','.join(['tema']+l[:4] if a.get('fundo') else ([f] if f else [])+[n for n in l if n!=f])
        if marca!='renault': env.update(MARCA=f'{L}/{marca}.png',ICONE=f'{L}/{marca}_icone.png')
        c,s=roda([M+'/montar.py',M,EX,'x',O,'x',D+'/n.bin'],env)
        if c: return {'erro':'Não consegui montar: '+s.strip().split('\n')[-1][:200]}
        q=json.load(open(D+'/a.json.cores')); env['COR']=','.join(map(str,q['cor'])); sobra=int(re.search(r'sobra (\d+)',s).group(1)); X=[None,None]
        def um(j,ar): X[j]=roda(ar,env)
        T=[threading.Thread(target=um,args=z) for z in((0,[M+'/comparar_com_original.py',M,O,D+'/n.bin']),(1,[M+'/todas.py',M,D+'/n.bin',D+'/x',D+'/t','16','0']))]; [t.start() for t in T]; [t.join() for t in T]
        if X[1][0]: return {'erro':'Não consegui desenhar as telas: '+X[1][1].strip().split('\n')[-1][:200]}
        shutil.rmtree(D+'/x',ignore_errors=True); ok=X[0][0]==0 and 'RESULTADO: SEM ERROS' in X[0][1]; FEITOS.append((k,p,ok))
        while len(FEITOS)>3: shutil.rmtree(f'{TMP}/{FEITOS.pop(0)[0]}',ignore_errors=True)
        return {'id':k,'ok':ok,'sobra':sobra,'cores':q,'grupos':json.load(open(D+'/t/lista.json')),'botoes':300,'falhas':[l for l in X[0][1].split('\n') if l.startswith('ERRO')][:4]}
def salva(k,nome):
    f=next((x for x in FEITOS if x[0]==k),None)
    if not f or not f[2]: return {'erro':'Essa montagem não está mais disponível. Mude algo e tente de novo.'}
    s=re.sub(r'[^\w\- ]','',nome).strip()[:40] or 'Sem nome'; b=f'{AQ}/modelos/{s}'
    if os.path.exists(b+'.json') : b+=time.strftime(' %d-%m %Hh%M%S')
    n=os.path.basename(b); json.dump(f[1],open(b+'.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    c,t=roda([R+'/gerador/cartao.py',O,f'{TMP}/{k}/n.bin',f'{R}/saida/{n}'],dict(os.environ))   # prepara e simula os arquivos do cartao
    return {'erro':'A simulação do cartão falhou. Não instale.'} if c else {'nome':n,'pasta':f'saida/{n}'}
def salvos(): return [{'nome':f[:-5],'p':json.load(open(f'{AQ}/modelos/{f}',encoding='utf-8'))} for f in sorted(os.listdir(AQ+'/modelos')) if f.endswith('.json') and not f.startswith('.')]
def minis():                                   # figuras pequenas das opcoes
    D=TMP+'/mini'; os.makedirs(D); T0,b=extras.abre_letra(open(EX+'/apps/Font30_8Bit.vft','rb').read()); orig=open(EX+'/apps/Font30_8Bit.vft','rb').read(); br=(255,255,255); lg=Image.open(M+'/icones/renault.png').convert('RGBA'); cr=((20,22,27),(110,116,128),br,br,(74,79,92)); L_=(255,122,26)
    def letra(n): l=extras.Letra(orig if n=='original' else extras.troca_letra(orig,n)); m=Image.fromarray(l.faixa('Rádio 15:19')); a=Image.new('RGBA',m.size,br+(0,)); a.putalpha(m); a.save(f'{D}/letra_{n}.png')
    def tema(n): f=temas.fundo_tema(n).crop((230,120,790,470)).convert('RGBA'); f.alpha_composite(temas.cartao_tema(n,192,269,False,'p'),(50,45)); f.alpha_composite(temas.cartao_tema(n,192,269,True,'p'),(310,45)); f.convert('RGB').resize((224,140),Image.LANCZOS).save(f'{D}/tema_{n}.jpg',quality=88)
    def rel(n):
        I=extras.relogio('numeros' if n=='padrao' else n,cr,L_,lg,temas.segmento); a=Image.new('RGBA',(227,227),(0,0,0,255))
        if n=='padrao':
            d=ImageDraw.Draw(a); d.ellipse((2,2,225,225),fill=cr[0]+(255,),outline=cr[1]+(255,),width=3); F=extras.ImageFont.truetype(M+'/letras/Inter_24pt-Medium.ttf',46)
            for t,x,y in(('12',113,30),('3',202,113),('6',113,197),('9',25,113)): d.text((x,y),t,font=F,fill=br,anchor='mm')
            I[0]=Image.new('RGBA',(227,227),(0,0,0,0))
        a.alpha_composite(I[0]); [a.alpha_composite(I[q].rotate(-g,Image.BICUBIC)) for q,g in((1,304.8),(2,57.5),(3,210))]; a.convert('RGB').resize((114,114),Image.LANCZOS).save(f'{D}/relogio_{n}.jpg',quality=90)
    def vol(n):
        t=extras.volume(n,[Image.new('RGBA',s) for s in((769,63),(20,25),(25,25),(587,50),(587,50),(50,50))],L_,(16,18,22),lambda ic,z:Image.open(f'{M}/icones/{ic}.png').convert('RGBA').resize((z,z),Image.LANCZOS)); t=extras.volume_icone(t,[Image.new('RGBA',s) for s in((769,63),(20,25),(25,25))],lambda ic,z:Image.open(f'{M}/icones/{ic}.png').convert('RGBA').resize((z,z),Image.LANCZOS)) if n=='degraus' else t; a=Image.new('RGBA',(769,63),(66,72,84,255)); a.alpha_composite(t[0]); a.alpha_composite(t[1],(31,19)); a.alpha_composite(t[3],(80,6)); a.alpha_composite(t[4].crop((0,0,300,50)),(80,6)); a.alpha_composite(t[5],(80+275,6)); a.convert('RGB').resize((385,32),Image.LANCZOS).save(f'{D}/volume_{n}.jpg',quality=90)
    def ico(n): Image.open(f'{M}/icones/{n}.png').convert('RGBA').resize((72,72),Image.LANCZOS).save(f'{D}/icone_{n}.png')
    def mar(n): Image.open(M+'/icones/renault.png' if n=='renault' else f'{L}/{n}.png').convert('RGBA').resize((72,72),Image.LANCZOS).save(f'{D}/marca_{n}.png')
    def tra(n): p=Image.open(M+'/icones/radio.png').convert('RGBA').resize((72,72),Image.LANCZOS).split()[3]; p=extras.traco(p,n) if n else p; a=Image.new('RGBA',(72,72),br+(0,)); a.putalpha(p); a.save(f'{D}/traco_{n or "normal"}.png')
    for n in V6: (Image.new('RGB',(224,140)) if n=='preto' else Image.open(f'{M}/fundos/{n}.jpg').convert('RGB').crop((230,65,790,415)).resize((224,140),Image.LANCZOS)).save(f'{D}/tema_v6_{n}.jpg')
    shutil.copyfile(AQ+'/volume_original.jpg',D+'/volume_original.jpg')
    def men(n):
        a=Image.open(f'{M}/fundos/grafite.jpg').convert('RGB').crop((230,120,790,470)).convert('RGBA')
        for x,on,ic in((50,False,'radio'),(310,True,'maca')):
            T={'menu':n,'lar':L_}; telas.cores_menu(T,{}); c=telas.menu(n,197,274,on,L_) if n else temas.cartao_tema('simples',197,274,on,'p'); a.alpha_composite(c,(x,38)); a.alpha_composite(telas.fig(ic,84,T['mia'] if on and n else br),(x+56,94))
        a.convert('RGB').resize((224,140),Image.LANCZOS).save(f'{D}/menu_{n or "tema"}.jpg',quality=88)
    for n in telas.MENUS: men(n)
    OB={}
    def orig_barra():                          # controles e botoes como estao no carro
        if not OB:
            for k in(28,29): OB[k]=Image.new('RGBA',(947,54),(0,0,0,0)); ImageDraw.Draw(OB[k]).rounded_rectangle((2,21,943,32),6,fill=(br if k==28 else L_)+(255,))
            OB[30]=Image.new('RGBA',(38,54),(0,0,0,0)); ImageDraw.Draw(OB[30]).ellipse((0,8,37,45),fill=br+(255,))
            for j,n in enumerate(('foto','energia','som','bt','equalizador')):
                for on in(0,1):
                    o=Image.new('RGBA',(336,336),(0,0,0,0)); d=ImageDraw.Draw(o); d.ellipse((8,8,327,327),fill=L_+(255,)) if on else None; d.ellipse((58,58,278,278),outline=br+(190,),width=5); o=o.resize((84,84),Image.LANCZOS); o.alpha_composite(telas.fig(n,30,br),(27,27)); OB[18+2*j+on]=o
        return OB
    def pai(b,tr,bt,f):                        # miniatura da barra de arrastar
        a=telas.fundo_barra(b,L_) if b else Image.new('RGBA',(1280,480),(52,53,56,255)); d=ImageDraw.Draw(a); t={**(telas.trilhos(tr,L_) if tr else {}),**(telas.botoes(bt,L_,br,br) if bt else {})}; t=t if tr and bt else {**orig_barra(),**t}; F=extras.ImageFont.truetype(M+'/letras/Inter_24pt-Medium.ttf',60); d.text((78,102),'14:20',font=F,fill=br,anchor='lm')
        for j,x in enumerate(telas.CXS): a.alpha_composite(t[18+2*j+(j==3)],(x-42,182))
        for y,w in((335,660),(415,280)): a.alpha_composite(t[28],(169,y-27)); a.alpha_composite(t[29].crop((0,0,w,54)),(169,y-27)); a.alpha_composite(t[30],(169+w-19,y-27))
        a=a.crop((180,300,820,450)) if f[0]=='t' else a.crop((20,160,740,290)) if f[0]=='b' else a; a.convert('RGB').resize((320,round(320*a.height/a.width)),Image.LANCZOS).save(f'{D}/{f}.jpg',quality=88)
    for n in telas.BARRAS: pai(n,'','','p_'+(n or 'original'))
    for n in telas.TRILHOS: pai('preto',n,'','t_'+(n or 'original'))
    for n in telas.BOTOES: pai('preto','',n,'b_'+(n or 'original'))
    for f,ls in((tema,temas.TEMAS),(letra,['original',*extras.LETRAS]),(rel,extras.RELOGIOS),(vol,extras.VOLUMES),(ico,ICONES),(mar,MARCAS),(tra,extras.TRACOS)): [f(n) for n in ls]
def opcoes(): return {'temas':[[n,t['nome'],list(t['lar'])] for n,t in temas.TEMAS.items()],'letras':list(extras.NOMEL.items()),'fundosv6':[['v6_'+k,n] for k,n in NV6.items()],'relogios':list(extras.RELOGIOS.items()),'volumes':list(extras.VOLUMES.items()),'menus':list(telas.MENUS.items()),'barras':list(telas.BARRAS.items()),'trilhos':list(telas.TRILHOS.items()),'botoes':list(telas.BOTOES.items()),'reguas':list(extras.REGUAS.items()),'atras':list(extras.ATRAS.items()),'estacoes':list(extras.ESTACOES.items()),'tracos':list(extras.TRACOS.items()),'icones':ICONES,'marcas':MARCAS,'cartoes':[dict(k=c[0],o=c[1],nome=c[2],icone=c[3],chave=c[4]) for c in CART]}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def ok(s): return s.headers.get('Host') in(f'localhost:{PORTA}',f'127.0.0.1:{PORTA}') and s.headers.get('Origin') in(None,f'http://localhost:{PORTA}',f'http://127.0.0.1:{PORTA}')
    def manda(s,c,b,t='application/json; charset=utf-8'):
        b=json.dumps(b,ensure_ascii=False).encode() if not isinstance(b,bytes) else b; s.send_response(c); s.send_header('Content-Type',t); s.send_header('Content-Length',str(len(b))); s.send_header('Cache-Control','no-store'); s.end_headers(); s.wfile.write(b)
    def do_GET(s):
        if not s.ok(): return s.manda(403,{'erro':'só neste computador'})
        c=s.path.split('?')[0]
        if c=='/': return s.manda(200,open(AQ+'/index.html','rb').read(),'text/html; charset=utf-8')
        if c=='/opcoes': return s.manda(200,opcoes())
        if c=='/salvos': return s.manda(200,salvos())
        m=re.fullmatch(r'/t/(\d+)/(\w+)\.jpg',c); f=f'{TMP}/{m[1]}/t/{m[2]}_0.jpg' if m else None; m2=re.fullmatch(r'/mini/([\w-]+\.(?:png|jpg))',c); f=f'{TMP}/mini/{m2[1]}' if m2 else f
        if f and os.path.isfile(f): return s.manda(200,open(f,'rb').read(),'image/png' if f.endswith('png') else 'image/jpeg')
        s.manda(404,{'erro':'não achei'})
    def do_POST(s):
        if not s.ok() or not (s.headers.get('Content-Type') or '').startswith('application/json') or int(s.headers.get('Content-Length') or 0)>400000: return s.manda(403,{'erro':'pedido recusado'})
        try:
            p=json.loads(s.rfile.read(int(s.headers['Content-Length'])))
            s.manda(200,monta(p) if s.path=='/montar' else salva(str(p.get('id')),str(p.get('nome') or '')) if s.path=='/salvar' else {'erro':'não achei'})
        except Exception as e: s.manda(200,{'erro':f'{type(e).__name__}: {e}'[:200]})
if __name__=='__main__':
    minis(); print(f'Personalizador em http://localhost:{PORTA}',flush=True)
    try: http.server.ThreadingHTTPServer(('127.0.0.1',PORTA),H).serve_forever()
    finally: shutil.rmtree(TMP,ignore_errors=True)
