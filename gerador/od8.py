import struct,os,zlib,lzma,sys
BASE,CAP=0x1a0000,0xdf0000
class FS:
    def __init__(s,p):
        s.d=open(p,'rb').read(); d=s.d
        s.root,s.rl,s.n,s.dl,s.datalen,s.cap=struct.unpack('<6I',d[BASE+8:BASE+32]); s.f={}; s.w(s.root,s.rl,'')
        s.start=min(f[0] for f in s.f.values()); s.end=max(f[0]+f[1] for f in s.f.values())
    def w(s,o,z,path):
        p,e=BASE+o,BASE+o+z
        while p<e:
            a,b,u,rl,at,nl,x=struct.unpack('<IIIHHHH',s.d[p:p+20])
            if not rl: break
            n=s.d[p+20:p+20+nl].decode('latin1'); full=path+'/'+n
            if at&1: s.w(a,b,full)
            else: s.f[full]=(a,b,u,at)
            p+=rl
    def r(s,k): a,b,_,_=s.f[k]; return s.d[BASE+a:BASE+a+b]
