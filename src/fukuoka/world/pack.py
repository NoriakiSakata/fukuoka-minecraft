"""world/build.py で作ったワールドを、配布用のZIPにする。使い方: python3 -m fukuoka.world.pack <作業フォルダ/world>
出力: dist/fukuoka-1block-1m.zip(公開用のリポジトリには入れない)"""
import gzip, io, os, struct, sys, zipfile
from PIL import Image
from fukuoka.paths import ASSETS, DIST
DIR = 'fukuoka-1block-1m'; NAME = '福岡の街 1ブロック=1m'
NUM = {1: 'b', 2: 'h', 3: 'i', 4: 'q', 5: 'f', 6: 'd'}; ARR = {7: 'b', 11: 'i', 12: 'q'}

class R:                                      # NBTを型つきのまま読む。値は (型, 中身)
    def __init__(s, b): s.b, s.p = b, 0
    def u(s, f): v = struct.unpack_from('>'+f, s.b, s.p)[0]; s.p += struct.calcsize('>'+f); return v
    def s(s): n = s.u('H'); s.p += n; return s.b[s.p-n:s.p]
    def v(s, t):
        if t in NUM: return s.u(NUM[t])
        if t == 8: return s.s()
        if t in ARR: n = s.u('i'); f = f'>{n}{ARR[t]}'; s.p += struct.calcsize(f); return list(struct.unpack_from(f, s.b, s.p-struct.calcsize(f)))
        if t == 9: k = s.u('b'); return (k, [s.v(k) for _ in range(s.u('i'))])
        d = {}
        while k := s.u('b'): n = s.s().decode(); d[n] = (k, s.v(k))
        return d
def st(b): return struct.pack('>H', len(b))+b
def enc(t, v):
    if t in NUM: return struct.pack('>'+NUM[t], v)
    if t == 8: return st(v)
    if t in ARR: return struct.pack('>i', len(v))+b''.join(struct.pack('>'+ARR[t], x) for x in v)
    if t == 9: return struct.pack('>bi', v[0], len(v[1]))+b''.join(enc(v[0], x) for x in v[1])
    return b''.join(struct.pack('>b', k)+st(n.encode())+enc(k, x) for n, (k, x) in v.items())+b'\0'

TEXT = """福岡の街 1ブロック=1m(Minecraft Java版の配布マップ v1.1.0)

NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.
Minecraft公式の製品ではありません。MojangおよびMicrosoftの承認を受けておらず、関係もありません。

■ 遊び方
対象は Java版 26.4.1 です。データパックもコマンドも要りません。
1. このZIPを展開します。
2. 「fukuoka-1block-1m」フォルダを、マイクラの saves フォルダに入れます。
   Windows: %APPDATA%\\.minecraft\\saves
   macOS:   ~/Library/Application Support/minecraft/saves
3. マイクラを起動し、シングルプレイの一覧から「福岡の街 1ブロック=1m」を開きます。
博多駅の正面から始まります。目の前の大きな案内板に、街の地図があります。後ろが博多駅です。
クリエイティブモードなので、ジャンプを2回押すと飛べます。

■ 馬と俊敏のポーション
博多駅の北側、タクシーの待機場の中に、鞍つきの足の速い馬が5頭います。
門を開け、何も持たずに馬を右クリックすると乗れます。降りるときはスニークです。
となりのチェストに、俊敏のポーション(8分用と、短いけれどもっと速い1分30秒用)があります。

■ 案内板の地図
街のブロックを真上から見た、マイクラの地図です。建物を変えても、絵は自動では変わりません。
変えたあとの街で描き直す方法は、次のページにあります。
https://github.com/NoriakiSakata/fukuoka-minecraft/blob/main/docs/build.md

■ 地下鉄
ホームの壁にある緑のブロックの上のボタンでトロッコを呼びます。
乗ったら、金のブロックの上のボタンで出発します。次の駅で自動で止まります。
駅は、博多、中洲川端、天神、大濠公園の4つです。

■ エレベーター
博多駅の博多口にあります。「上り」か「下り」の看板がある入口から水の柱に入ると、水の流れで運ばれます。
1階、2階、屋上で、前に歩くと外へ出られます。

■ 実際の街と違うところ
博多駅前の道路は、車線と横断歩道を実際の並びに合わせました。街路樹、信号機、車の位置は推定です。
天神のワンビルに接する4本の通りも、車線と横断歩道を航空写真に合わせました。東と南の細い通りの車道の幅は推定です。
中洲の屋台街は、春吉橋の南から清流公園までの川沿いです。18軒の軒数と並び方は福岡市の屋台MAP(2026年7月)、大きさは市の規則に合わせました。品書きと色、裏の2棟のホテルの窓は推定です。実在の店の名前は使っていません。
春吉橋と、南どなりの橋上広場は、福岡国道事務所の資料(2022年3月)の長さと幅に合わせました。ベンチと照明の位置は推定です。
キャナルシティは、川から見える外側だけを作りました。輪郭とホテルの高さはPLATEAU、棟ごとの高さと壁の色は写真から読み取った推定です。名前、ロゴ、看板の文字は入れていません。
地面は平らで、博多駅の一部などを除いて、建物は外側だけです。
博多駅と周りの20棟ほどは、公開されている写真や資料を参考に外観を合わせました。寸法や窓の間隔などは推定です。
そのほかの壁や窓の色、木や花、地下鉄の駅の造りは創作です。企業のロゴや看板は作っていません。
データは2024年度(駅と線路は2022年度)のものです。西日本シティビルと明治公園は、公開資料から足しました。

■ 出典
国土交通省 PLATEAU(https://www.mlit.go.jp/plateau/)
「3D都市モデル(Project PLATEAU)福岡市(2024年度)」と、同2022年度の関連データセットを加工して作成。
国土交通省や福岡市が作成したものではありません。
博多駅前と天神のワンビルの周りの道路の線と、中洲の屋台街の岸の位置、キャナルシティの棟の分かれ方は、国土地理院の空中写真(全国最新写真)を見て決めました。
このマップを使って作ったものを公開するときは、上の出典と、加工したものであることを書いてください。

作り方と設計図: https://github.com/NoriakiSakata/fukuoka-minecraft
"""

def main(w):
    r = R(gzip.open(f'{w}/level.dat').read()); assert r.u('b') == 10; root = r.s(); top = r.v(10); d = top['Data'][1]
    assert enc(10, top) == r.b[3+len(root):], 'NBTを同じ形に書き戻せない'
    d['LevelName'] = (8, NAME.encode()); d['allowCommands'] = (1, 1); dp = d['DataPacks'][1]
    dp['Disabled'] = (9, (8, [x for x in dp['Disabled'][1][1] if not x.startswith(b'file/')]))
    level = gzip.compress(b'\x0a'+st(root)+enc(10, top), mtime=0)
    im = Image.open(f'{ASSETS}/landmark_hakata_front.png').convert('RGB'); h = im.height
    f = io.BytesIO(); im.crop(((im.width-h)//2, 0, (im.width+h)//2, h)).resize((64, 64), Image.LANCZOS).save(f, 'PNG')
    os.makedirs(f'{DIST}', exist_ok=True); out = f'{DIST}/{DIR}.zip'; text = '\ufeff'+TEXT.replace('\n', '\r\n')
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        z.writestr('README.txt', text); z.writestr(f'{DIR}/README.txt', text)
        z.writestr(f'{DIR}/level.dat', level); z.writestr(f'{DIR}/icon.png', f.getvalue())
        for base, _, fs in os.walk(w):
            rel = os.path.relpath(base, w)
            if rel.split(os.sep)[0] in ('datapacks', 'players', 'board_backup'): continue        # 作るための部品と、遊んだ人の記録、案内板の控えは入れない
            for n in sorted(fs):
                p = f'{base}/{n}'
                if n in ('level.dat', 'level.dat_old', 'session.lock', '.DS_Store') or not os.path.getsize(p): continue
                z.write(p, os.path.normpath(f'{DIR}/{rel}/{n}'))
    print(out, '%.1f MB' % (os.path.getsize(out)/1e6))
if __name__ == '__main__': main(sys.argv[1])
