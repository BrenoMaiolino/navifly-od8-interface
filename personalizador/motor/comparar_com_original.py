# compara a versao nova com a de fabrica: tudo que nao e desenho, cor ou texto tem de ser igual. uso: comparar_com_original.py montagem original novo
import sys,struct,hashlib,zlib,os
_c=tuple(int(x) for x in os.environ.get('COR','255,122,26').split(',')); SELE=0x4c9eff if _c==(255,122,26) else sum(int(x+(255-x)*.38)<<(8*k) for k,x in enumerate(_c)); NOMEC=os.environ.get('NOMEC','Clio Campus')
M,O,N=sys.argv[1:4]; sys.path.insert(0,M)
from od8 import FS,BASE
from tela import ler,u
a,n=FS(O),FS(N); A,B=open(O,'rb').read(),open(N,'rb').read(); erro=[]
def ok(c,t): print(('OK    ' if c else 'ERRO  ')+t); erro.extend([] if c else [t])
ok(len(A)==len(B)==0x1000000,'tamanho 16 MB igual')
ok(A[:0x1a0000]==B[:0x1a0000],'inicializacao e nucleo do sistema identicos (0 a 1,6 MB)')
ok(A[0xf90000:]==B[0xf90000:],'ajustes salvos, chave do CarPlay e abertura do Clio identicos')
LT='/apps/Font30_8Bit.vft'; import extras; lt=n.r(LT)!=a.r(LT)
if lt: q=extras.confere_letra(a.r(LT),n.r(LT)); ok(q>0,f'letra trocada: {q} letras e numeros abrem no mesmo formato; os outros caracteres identicos')
P=[k for k in a.f if not(lt and k==LT) and not k.startswith(('/apps/Data/','/apps/Language/','/apps/WallPaper/','/apps/Preview/','/apps/UI')) and not k.endswith('.png')]
ok(all(n.r(k)==a.r(k) and n.f[k]==a.f[k] for k in P),f'{len(P)} arquivos de programa, driver, fonte e configuracao identicos e no mesmo endereco')
ok(all(A[BASE+a.f[k][0]:BASE+a.f[k][0]+a.f[k][1]]==B[BASE+n.f[k][0]:BASE+n.f[k][0]+n.f[k][1]] for k in P),'os mesmos arquivos, byte a byte na memoria')
R=sorted((v[0],v[0]+v[1],k) for k,v in n.f.items()); ok(all(x[1]<=y[0] for x,y in zip(R,R[1:])) and R[-1][1]<=0xdf0000,'nenhum arquivo por cima de outro nem fora da area')
bot=cor=0; mov=[]; fun=[]; nom=[]; outros=[]; img=0
for k in sorted(a.f):
    if not(k.startswith('/apps/Data/') and k.endswith('.data')): continue
    x,y=a.r(k),n.r(k); L=u(x,0x14); ok(L==u(y,0x14),k+' cabecalho') if L!=u(y,0x14) else None
    X,Y=ler(x),ler(y); perm=set()
    NC=[u(x,o+0x114)+0x1b0 for o in(0x464,0x858,0xc4c,0x1040,0x1434,0x1828,0x1c2c,0x2020,0x2414,0x2808)] if k.endswith('/Main.data') else []   # cor do nome dos 10 cartoes
    if len(X)!=len(Y): outros.append((k,'qtd de controles')); continue
    for p,q in zip(X,Y):
        bot+=p['t']=='botao'; e='SetupMenu' in k and ('ViewShowButtonSetupPreview' in(p['n'],p['p']) or 'ViewShowButtonSetupLanguage' in(p['n'],p['p']))
        if p['r'][:2]!=q['r'][:2] or (p['r']!=q['r'] and not e): mov.append((k,p['n'],p['r'],q['r']))
        if e: s=p['o']+(0x19c if p['t']=='texto' else 0xd4)+8; perm|=set(range(s,s+8))
        if p['n']!=q['n'] or p['t']!=q['t'] or p['p']!=q['p']: nom.append((k,p['n']))
        if p['t']=='botao' and u(x,p['o']+0xf8)!=u(y,q['o']+0xf8): fun.append((k,p['n']))
    for p in range(0,L,4):                      # todo o resto do cabecalho da tela
        if x[p:p+4]!=y[p:p+4]:
            if k.endswith('/Radio.data') and y[p:p+4]==b'\xff\xff\xff\0' and x[p:p+4] in(b'\0\xff\0\0',b'\xff\0\0\0') and any(z['t']=='texto' and z['n'].startswith('ViewShowStrSubFreq') and p-z['o'] in(0x1b4,0x1b8) for z in X): cor+=1; continue   # texto branco na estacao escolhida
            if k.endswith('/Radio.data') and u(x,p)==16 and any(z['t']=='imagem' and p==z['o']+0x104 for z in X):   # figura de cada estacao salva
                j=u(y,p); g=lambda v,n_:v[u(v,L+4+8*n_)+4:u(v,L+4+8*n_)+16]; ok(u(x,L)<=j<u(y,L) and g(y,j)==g(x,16),f'radio: figura da estacao trocada por outra do mesmo tamanho (imagem {j})'); continue
            if x[p:p+4]==b'\0\0\xff\0' and y[p:p+4]==struct.pack('<I',SELE): cor+=1
            elif p in perm: pass
            elif p in NC and u(y,p)<=0xffffff: cor+=1
            elif k.endswith('/Main.data') and 0xf48<=p<0xf60 and y[0xf48:0xf5e].decode('utf-16le').rstrip('\0')==NOMEC and x[0xf5e:0xf60]==y[0xf5e:0xf60]: pass   # nome do cartao, pedido dele
            else: outros.append((k,hex(p),u(x,p),u(y,p)))
    if k.endswith('/ScreenSaver.data') and x[:L]!=y[:L]:   # so pode mudar o fundo da janela, para uma imagem nova de tela inteira
        d=[p for p in range(0,L,4) if x[p:p+4]!=y[p:p+4]]; ok(d==[0x140] and u(x,0x140)==0xffffffff and u(y,0x140)==4 and u(y,L)==5 and struct.unpack_from('<4I',y,u(y,L+4+32))==(24,1280,480,2),'descanso de tela: so o fundo da janela mudou, para uma imagem de 1280x480; os ponteiros seguem no mesmo quadro')
    q,r=u(x,L),u(y,L)
    if q!=r: outros.append((k,'imagens',q,r))
    for j in range(r):
        o,s=u(y,L+4+8*j),u(y,L+8+8*j); hs,w,h,f=struct.unpack_from('<4I',y,o); do=u(y,o+20); z=zlib.decompress(y[do:do+s]); img+=1
        if j<q:
            o1=u(x,L+4+8*j); assert y[o:o+16]==x[o1:o1+16],(k,j); z1=zlib.decompress(x[u(x,o1+20):u(x,o1+20)+u(x,L+8+8*j)]); assert len(z)==len(z1),(k,j)
ok(not mov,f'{bot} botoes: nenhuma posicao mudou {mov[:3]}'); ok(not fun,'nenhuma funcao de botao mudou'); ok(not nom,'nenhum nome ou ligacao de controle mudou')
print('      ',img,'imagens abrem, com o mesmo tamanho e formato das originais;',cor,'cores de texto trocadas'); print('       outras diferencas nas telas:',outros)
# botoes do menu principal, um a um
x,y=a.r('/apps/Data/Main.data'),n.r('/apps/Data/Main.data')
for o in(0x464,0x858,0xc4c,0x1040,0x1434,0x1828,0x1c2c,0x2020,0x2414,0x2808): (lambda y: ok(x[o:o+0xe4]==y[o:o+0xe4] and x[o+0xec:o+0x3f4]==y[o+0xec:o+0x3f4],f'menu: botao funcao {u(x,o+0xf8)}, posicao {struct.unpack_from("<4i",x,o+0xd4)}, imagem do cartao {u(x,o+0xe4)} -> {u(y,o+0xe4)}'))((lambda z:[z.__setitem__(slice(p,p+4),x[p:p+4]) for p in [u(x,q+0x114)+0x1b0 for q in(0x464,0x858,0xc4c,0x1040,0x1434,0x1828,0x1c2c,0x2020,0x2414,0x2808)]] and bytes(z))(bytearray(y[:0xf48]+x[0xf48:0xf5e]+y[0xf5e:])))
for k in a.f:
    if '/Language/' in k:
        X,Y=[g.decode('utf-16').split('\n') for g in(a.r(k),n.r(k))]; assert len(X)==len(Y) and all(len(p.split('\t'))==len(q.split('\t')) and p.split('\t')[:2]==q.split('\t')[:2] for p,q in zip(X,Y)),k
print('OK    12 arquivos de texto: mesmas linhas, colunas e chaves')
print('       retirados:',len(set(a.f)-set(n.f)),'| acrescentados:',len(set(n.f)-set(a.f))); print('sha256 novo',hashlib.sha256(B).hexdigest()); print('RESULTADO:','SEM ERROS' if not erro else erro)
