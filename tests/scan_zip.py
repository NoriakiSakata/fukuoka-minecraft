"""配布ZIPに個人の情報が入っていないか調べる。探す言葉は data/private_words.txt(1行に1つ。Gitに入れない)に書く"""
import zipfile,re,zlib,gzip,sys,os
from multiprocessing import Pool
from fukuoka.paths import D,DIST
Z=f'{DIST}/fukuoka-1block-1m.zip';W=['/Users/']+(open(f'{D}/private_words.txt').read().split() if os.path.exists(f'{D}/private_words.txt') else [])
P=re.compile('|'.join(map(re.escape,W)).encode(),re.I);OK={'README.txt','fukuoka-1block-1m/README.txt'}      # 説明文には作者のGitHubの場所が載っている
def f(n):
    b=zipfile.ZipFile(Z).read(n);c=0;h=0
    if n.endswith('.mca'):
        for i in range(1024 if b else 0):
            o=int.from_bytes(b[i*4:i*4+3],'big')*4096
            if o:
                l=int.from_bytes(b[o:o+4],'big');assert b[o+4]==2,b[o+4];h+=bool(P.search(zlib.decompress(b[o+5:o+4+l])));c+=1
    else: h=bool(P.search(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b))
    return n,c,h
if __name__=='__main__':
    with Pool(4) as p: r=p.map(f,zipfile.ZipFile(Z).namelist(),1)
    print('ファイル',len(r),'チャンク',sum(x[1] for x in r),'該当',[x[0] for x in r if x[2]]);sys.exit(any(x[2] and x[0] not in OK for x in r))
