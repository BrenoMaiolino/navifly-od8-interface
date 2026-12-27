# gera os roteiros do cartao (testar / instalar / voltar) e simula cada um. uso: cartao.py original novo pasta
import sys,struct,zlib,hashlib,re,os
O,N,C=sys.argv[1:4]; A,B=open(O,'rb').read(),open(N,'rb').read(); H=lambda b:hashlib.sha256(b).hexdigest()
INI,TAM=0x1a0000,0xdf0000; FIM=INI+TAM                       # so a area das telas (ROOTFS); inicializacao e ajustes salvos nunca sao gravados
assert len(A)==len(B)==1<<24 and A[:INI]==B[:INI] and A[FIM:]==B[FIM:]
LIV=FIM-0x10000; assert len(set(A[LIV:FIM]))==1 and len(set(B[LIV:FIM]))==1, 'bloco de teste nao esta livre'   # ultimo bloco de 64 KB, sem uso
def scr(t,nome,tempo=0x6a430000):
    p=struct.pack('>II',len(t),0)+t; h=struct.pack('>7I4B32s',0x27051956,0,tempo,len(p),0,0,zlib.crc32(p),5,0x1a,6,0,nome); return h[:4]+struct.pack('>I',zlib.crc32(h))+h[8:]+p
COM=f'''setenv buf 0x40400000
setenv chk 0x41400000
setenv tmp 0x42600000
setenv result falhou
setenv etapa
setenv sha256
setenv atual
setenv depois
setenv error "memoria nao encontrada"
if sf probe 0; then
	setenv error "erro de leitura"
	if sf read ${{chk}} 0 0x1000000; then
		hash sha256 ${{chk}} 0x1000000 sha256
		hash sha256 ${{chk}} {INI:#x} inicio
		setexpr tela ${{chk}} + {INI:#x}
		hash sha256 ${{tela}} {TAM:#x} atual
		setenv error "este nao e o radio certo, nada foi gravado"
		if test "${{inicio}}" = "{H(A[:INI])}"; then
			@
		fi
	fi
fi
env export -t ${{tmp}} result error etapa sha256 atual depois
setexpr filesize ${{filesize}} - 1
fatwrite mmc 0:1 ${{tmp}} ARQ.log ${{filesize}}
'''
def grava(alvo,arq):
    return f'''setenv error "arquivo do cartao com defeito, nada foi gravado"
			setenv etapa conferindo
			if fatload mmc 0:1 ${{buf}} {arq} {TAM:#x}; then
				hash sha256 ${{buf}} {TAM:#x} lido
				if test "${{lido}}" = "{alvo}"; then
					for vez in 1 2 3; do
						if test "${{result}}" != "ok"; then
							setenv etapa gravando
							setenv error "a gravacao nao conferiu"
							sf update ${{buf}} {INI:#x} {TAM:#x}
							if sf read ${{chk}} {INI:#x} {TAM:#x}; then
								hash sha256 ${{chk}} {TAM:#x} depois
								if test "${{depois}}" = "{alvo}"; then
									setenv result ok
									setenv error
									setenv etapa pronto
								fi
							fi
						fi
					done
				fi
			fi'''
TESTE=f'''setenv error "nao consegui salvar a copia no cartao"
			if fatwrite mmc 0:1 ${{chk}} copia2.bin 0x1000000; then
				setenv error "a segunda copia veio diferente da primeira"
				if test "${{atual}}" = "{H(A[INI:FIM])}"; then
					setenv etapa "teste de gravacao em bloco vazio"
					setenv error "nao grava pelo cartao"
					setexpr livre ${{chk}} + {LIV:#x}
					mw.b ${{buf}} 0xa5 0x10000
					hash sha256 ${{buf}} 0x10000 quero
					sf update ${{buf}} {LIV:#x} 0x10000
					sf read ${{tmp}} {LIV:#x} 0x10000
					hash sha256 ${{tmp}} 0x10000 veio
					sf update ${{livre}} {LIV:#x} 0x10000
					sf read ${{buf}} {INI:#x} {TAM:#x}
					hash sha256 ${{buf}} {TAM:#x} depois
					if test "${{veio}}" = "${{quero}}"; then
						setenv error "o bloco de teste nao voltou ao que era"
						if test "${{depois}}" = "${{atual}}"; then
							setenv result ok
							setenv error
							setenv etapa pronto
						fi
					fi
				fi
			fi'''
R={'1_TESTAR':(COM.replace('@',TESTE).replace('ARQ','teste'),{}),
   '2_INSTALAR':(COM.replace('@',grava(H(B[INI:FIM]),'novo.bin')).replace('ARQ','instalar'),{'novo.bin':B[INI:FIM]}),
   '3_VOLTAR_FABRICA':(COM.replace('@',grava(H(A[INI:FIM]),'fabrica.bin')).replace('ARQ','voltar'),{'fabrica.bin':A[INI:FIM]})}
# cartao unico: confere o arquivo de fabrica, marca o cartao como usado e so entao instala. Com a marca, sempre volta ao de fabrica
UNICO=f'''setenv error "arquivo de fabrica com defeito no cartao, nada foi gravado"
			setenv etapa conferindo
			setenv modo voltar_fabrica
			setenv arq fabrica.bin
			setenv alvo {H(A[INI:FIM])}
			if fatload mmc 0:1 ${{buf}} fabrica.bin {TAM:#x}; then
				hash sha256 ${{buf}} {TAM:#x} lido
				if test "${{lido}}" = "${{alvo}}"; then
					if fatload mmc 0:1 ${{tmp}} usado.txt 0x1; then
						setenv reg volta.log
					else
						mw.b ${{tmp}} 0x31 0x1
						if fatwrite mmc 0:1 ${{tmp}} usado.txt 0x1; then
							setenv modo instalar
							setenv arq novo.bin
							setenv alvo {H(B[INI:FIM])}
						fi
					fi
					'''+grava('${alvo}','${arq}').replace('\n','\n\t\t')+'''
				fi
			fi'''
R['CARTAO_UNICO']=(COM.replace('@',UNICO).replace('ARQ.log','${reg}').replace('setenv result falhou','setenv result falhou\nsetenv reg resultado.log',1).replace('result error etapa','modo result error etapa').replace('setenv etapa\n','setenv etapa\nsetenv modo\n',1),{'novo.bin':B[INI:FIM],'fabrica.bin':A[INI:FIM]})
# ---- simulador do pedaco da linguagem usado aqui
class Sim:
    def __init__(s,flash,card,falha=None): s.f=bytearray(flash); s.c=dict(card); s.m=bytearray(0x4000000); s.e={}; s.falha=falha; s.w=[]; s.n=0
    def v(s,t): return re.sub(r'\$\{(\w+)\}',lambda m:s.e.get(m[1],''),t)
    def cmd(s,l):
        a=[s.v(x[1:-1]) if x[0]=='"' else s.v(x) for x in re.findall(r'"[^"]*"|\S+',l)]; I=lambda x:int(x,16); M=lambda x:I(x)-0x40000000
        if a[0]=='setenv': s.e[a[1]]=' '.join(a[2:]) if len(a)>2 else ''; return True
        if a[0]=='setexpr': s.e[a[1]]=hex(I(a[2])+(I(a[4]) if a[3]=='+' else -I(a[4])))[2:]; return True
        if a[0]=='test': return (a[1]==a[3])==(a[2]=='=')
        if a[0]=='echo': return True
        if a[0]=='hash': s.e[a[4]]=H(s.m[M(a[2]):M(a[2])+I(a[3])]); return True
        if a[0]=='mw.b': s.m[M(a[1]):M(a[1])+I(a[3])]=bytes([I(a[2])])*I(a[3]); return True
        if a[:2]==['sf','probe']: return s.falha!='sem memoria'
        if a[:2]==['sf','read']: assert I(a[3])+I(a[4])<=1<<24; s.m[M(a[2]):M(a[2])+I(a[4])]=s.f[I(a[3]):I(a[3])+I(a[4])]; return True
        if a[:2]==['sf','update']:
            o,z=I(a[3]),I(a[4]); assert o%0x10000==0 and z%0x10000==0 and o>=INI and o+z<=FIM,'GRAVARIA FORA DA AREA'; s.n+=1; s.w.append((o,z)); d=bytearray(s.m[M(a[2]):M(a[2])+z])
            if s.falha=='nao grava': return False
            if s.falha=='grava errado 1x' and s.n==1: d[1000]^=255
            if s.falha=='energia caiu': s.f[o:o+z//2]=d[:z//2]; raise EOFError
            s.f[o:o+z]=d; return True
        if a[0]=='fatload':
            d=s.c.get(a[4]); 
            if d is None: return False
            d=d[:I(a[5])]; s.m[M(a[3]):M(a[3])+len(d)]=d; return True
        if a[0]=='fatwrite': s.u=a[4]; s.c[a[4]]=bytes(s.m[M(a[3]):M(a[3])+I(a[5])]); return True
        if a[:2]==['env','export']: t=''.join(f'{k}={s.e[k]}\n' for k in a[4:] if s.e.get(k)).encode()+b'\0'; s.m[M(a[3]):M(a[3])+len(t)]=t; s.e['filesize']=hex(len(t))[2:]; return True
        raise SystemExit('comando desconhecido: '+l)
    def run(s,L,i=0,on=True):
        while i<len(L):
            l=L[i].strip()
            if l in('fi','done','else'): return i
            if l.startswith('if '):
                c=on and s.cmd(l[3:].split(';')[0]); i=s.run(L,i+1,c)
                if L[i].strip()=='else': i=s.run(L,i+1,on and not c)
            elif l.startswith('for '):
                k,vs=re.match(r'for (\w+) in (.*?);',l).groups(); j=i
                for x in vs.split(): s.e[k]=x; j=s.run(L,i+1,on)
                i=j
            elif l and on: s.cmd(l)
            i+=1
        return i
def roda(n,flash,card=None,falha=None):
    t,arqs=R[n]; s=Sim(flash,arqs if card is None else card,falha)
    try: s.run(t.split('\n'))
    except EOFError: pass
    u=getattr(s,'u',''); return s,(s.c[u].decode() if u.endswith('.log') else '(sem registro)').replace('\n',' | ')
def diz(c,t): print(('OK   ' if c else 'ERRO ')+t); assert c
a2=bytearray(A); a2[FIM+300000]^=1                           # os ajustes salvos mudam com o uso e nao podem atrapalhar
b2=B[:FIM]+bytes(a2[FIM:]); outro=bytearray(A); outro[5000]^=1
s,l=roda('1_TESTAR',a2); diz('result=ok' in l and s.f==a2 and s.c['copia2.bin']==a2,'testar: faz a 2a copia, testa gravar e deixa o radio igual'); print('     ',l[:170])
s,l=roda('1_TESTAR',a2,falha='nao grava'); diz('result=falhou' in l and s.f==a2,'testar: se nao grava, avisa e nada muda')
s,l=roda('2_INSTALAR',a2); diz('result=ok' in l and s.f==b2,'instalar: fica exatamente o sistema novo, com os ajustes dele preservados')
s,l=roda('2_INSTALAR',outro); diz('radio certo' in l and not s.w,'instalar em outro radio: recusa e nao grava')
s,l=roda('2_INSTALAR',a2,card={'novo.bin':B[INI:FIM-9]+b'x'*9}); diz('com defeito' in l and not s.w,'cartao com arquivo estragado: recusa e nao grava')
s,l=roda('2_INSTALAR',a2,card={}); diz('com defeito' in l and not s.w,'cartao sem o arquivo: recusa e nao grava')
s,l=roda('2_INSTALAR',a2,falha='grava errado 1x'); diz('result=ok' in l and s.f==b2 and s.n==2,'gravacao com erro: confere, repete e corrige')
s,l=roda('2_INSTALAR',a2,falha='energia caiu'); meio=bytes(s.f); diz(meio not in(bytes(a2),b2) and meio[:INI]==A[:INI],'energia cai no meio: inicializacao continua intacta')
s,l=roda('3_VOLTAR_FABRICA',meio); diz('result=ok' in l and s.f==a2,'voltar depois da queda de energia: recupera o de fabrica')
s,l=roda('3_VOLTAR_FABRICA',b2); diz('result=ok' in l and s.f==a2,'voltar depois de instalar: fica igual ao de fabrica'); 
PASTA=lambda n:{'CARTAO_UNICO':'2_INSTALAR'}.get(n,n)
U='CARTAO_UNICO'
s,l=roda(U,a2); diz('modo=instalar' in l and 'result=ok' in l and s.f==b2,'cartao unico, 1a vez: instala o novo'); print('     ',l[:90])
s2,l=roda(U,bytes(s.f),card=s.c); diz('modo=voltar_fabrica' in l and 'result=ok' in l and s2.f==a2 and b'modo=instalar' in s2.c['resultado.log'] and b'voltar' in s2.c['volta.log'],'cartao unico, 2a vez: volta ao de fabrica'); print('     ',l[:90])
s3,l=roda(U,bytes(s2.f),card=s2.c); diz('modo=voltar_fabrica' in l and s3.f==a2,'cartao unico, 3a vez em diante: continua no de fabrica')
s,l=roda(U,a2,falha='energia caiu'); s2,l=roda(U,bytes(s.f),card=s.c); diz(s.f!=a2 and 'voltar_fabrica' in l and 'result=ok' in l and s2.f==a2,'cartao unico, energia cai na instalacao: na proxima vez recupera o de fabrica')
s,l=roda(U,a2,card={'novo.bin':B[INI:FIM],'fabrica.bin':b'x'*TAM}); diz(not s.w and 'usado.txt' not in s.c,'cartao unico sem volta garantida (fabrica estragado): nao instala')
s,l=roda(U,a2,card={'novo.bin':b'x'*TAM,'fabrica.bin':A[INI:FIM]}); diz(not s.w and s.f==a2,'cartao unico com o novo estragado: nao grava')
s,l=roda(U,a2,falha='grava errado 1x'); diz('result=ok' in l and s.f==b2,'cartao unico com erro de gravacao: repete e corrige')
s,l=roda(U,outro); diz(not s.w,'cartao unico em outro radio: nao grava')
for n,(t,arqs) in R.items():
    if n not in('1_TESTAR','CARTAO_UNICO'): continue
    os.makedirs(f'{C}/{PASTA(n)}',exist_ok=True); open(f'{C}/{PASTA(n)}/nordump.scr','wb').write(scr(t.encode(),n.encode()))
    for k,x in arqs.items(): open(f'{C}/{PASTA(n)}/{k}','wb').write(x)
    print(n,[(k,os.path.getsize(f'{C}/{PASTA(n)}/{k}')) for k in sorted(os.listdir(f'{C}/{PASTA(n)}')) if not k.startswith('.')])
