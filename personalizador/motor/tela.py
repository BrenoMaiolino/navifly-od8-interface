# leitor proprio das telas DATAV1.0: janelas > controles, com retangulo x,y,w,h
import struct
def u(b,o): return struct.unpack_from('<I',b,o)[0]
def i(b,o): return struct.unpack_from('<i',b,o)[0]
NOME={0:'texto',1:'botao',2:'barra',3:'t3',4:'imagem',5:'janela',6:'lista'}
def nome(b,o):
    e=o
    while e+1<len(b) and (b[e] or b[e+1]) and e-o<160: e+=2
    return b[o:e].decode('utf-16le','replace')
def no(b,o,t,p,out,X=0,Y=0):
    r=o+(0x19c if t==0 else 0xd4)
    if r+16>len(b): return
    k=dict(o=o,t=NOME.get(t,'t%d'%t),n=nome(b,o+8),r=[i(b,r+4*j) for j in range(4)],p=p,tam=u(b,o)); k['a']=(X+k['r'][0],Y+k['r'][1]); out.append(k); k['top']=out[-1] if p is None else None
    if t in(1,5):
        c=o+(0xf4 if t==5 else 0x104); q=u(b,c); base=o+0x1d4 if t==5 else c+4
        if t==1:                                # botao: a tabela vai ate o primeiro filho
            f0=u(b,base+4); q=(f0-base)//8 if base<f0<len(b) and (f0-base)%8==0 and f0-base<80 else 0
        if 0<q<200:
            for j in range(q):
                a,f=u(b,base+8*j),u(b,base+8*j+4)
                if f<=o or f>=len(b) or a>9: break
                no(b,f,a,k['n'],out,*k['a'])
def ler(b):
    out=[];p=0x3c;L=u(b,0x14)
    while p+8<L:
        t,o=u(b,p),u(b,p+4)
        if t not in(5,6) or o<p or o>=L: break
        if t==5: no(b,o,5,None,out)
        p+=8
    return out
