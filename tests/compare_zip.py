"""2つの配布ZIPを、すべてのブロックで比べる。違う場所を数える。使い方: python3 tests/compare_zip.py 前.zip 今.zip"""
import zipfile,zlib,sys,struct,collections
from multiprocessing import Pool
A,B=sys.argv[1:3]
def nbt(b):
    p=[0]
    F={1:'>b',2:'>h',3:'>i',4:'>q',5:'>f',6:'>d'}
    def u(f): v=struct.unpack_from(f,b,p[0])[0];p[0]+=struct.calcsize(f);return v
    def s(): n=u('>H');v=b[p[0]:p[0]+n].decode('utf8','replace');p[0]+=n;return v
    def v(t):
        if t in F: return u(F[t])
        if t==8: return s()
        if t in(7,11,12): n=u('>i');k={7:'b',11:'i',12:'Q'}[t];r=struct.unpack_from(f'>{n}{k}',b,p[0]);p[0]+=struct.calcsize(f'>{n}{k}');return r
        if t==9: e=u('>b');return [v(e) for _ in range(u('>i'))]
        d={}
        while (e:=u('>b')): k=s();d[k]=v(e)
        return d
    u('>b');s();return v(10)
def secs(raw):
    o={}
    d=nbt(raw)
    for q in d['sections']:
        bs=q.get('block_states')
        if bs: o[q['Y']]=(bs['palette'],bs.get('data'))
    return (d['xPos'],d['zPos']),o,sorted(map(repr,d.get('block_entities',[])))
def cells(x):
    if not x: return ['minecraft:air']*4096
    P=[p if isinstance(p,str) else p[''] if list(p)==[''] else repr(sorted(p.items(),key=str)) for p in x[0]]
    if not x[1]: return [P[0]]*4096
    n=max(4,(len(P)-1).bit_length());k=64//n;m=(1<<n)-1
    return [P[(x[1][i//k]>>(i%k*n))&m] for i in range(4096)]
def chunks(z,n):
    b=z.read(n);o={}
    for i in range(1024 if b else 0):
        q=int.from_bytes(b[i*4:i*4+3],'big')*4096
        if q: l=int.from_bytes(b[q:q+4],'big');o[i]=zlib.decompress(b[q+5:q+4+l])
    return o
def f(n):
    a,b=zipfile.ZipFile(A),zipfile.ZipFile(B)
    if n not in a.namelist() or n not in b.namelist(): return n,0,['片方だけ'],0
    ca,cb=chunks(a,n),chunks(b,n);D=[];be=0
    if ca.keys()!=cb.keys(): D.append(('チャンクの数',len(ca),len(cb)))
    for i in ca.keys()&cb.keys():
        (x,z),p,e1=secs(ca[i]);_,q,e2=secs(cb[i]);be+=e1!=e2
        for y in p.keys()|q.keys():
            if p.get(y)==q.get(y): continue
            for k,(u,v) in enumerate(zip(cells(p.get(y)),cells(q.get(y)))):
                if u!=v: D.append((x*16+k%16,y*16+k//256,z*16+k//16%16,u,v))
    return n,len(ca),D,be
if __name__=='__main__':
    N=sorted({n for z in(A,B) for n in zipfile.ZipFile(z).namelist() if n.endswith('.mca') and '/region/' in n})
    with Pool(4) as p: R=p.map(f,N,1)
    D=[d for r in R for d in r[2]];print('領域',len(N),'チャンク',sum(r[1] for r in R),'違うブロック',len(D),'中身の違うチャンク',sum(r[3] for r in R))
    P=[d for d in D if len(d)==5]
    if P: print('範囲',[(min(d[i] for d in P),max(d[i] for d in P)) for i in range(3)])
    for (u,v),n in collections.Counter((d[3][:70],d[4][:70]) for d in P).most_common(12): print(n,u,'→',v)
    print('区画ごと',sorted(collections.Counter((d[0]//32*32,d[2]//32*32) for d in P).items()))
    print('ほか',[d for d in D if len(d)!=5][:5])
    sys.exit(bool(D))
