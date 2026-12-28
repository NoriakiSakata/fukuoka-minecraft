"""博多駅前の道路に建てる案内板。images/board.png を額縁の地図(24×13枚)にして、build_world.py から使う"""
import gzip, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from pack_world import enc, st
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLS, SIGN, ROWS = 24, 4, 13                  # 上の4段が看板、下の9段が地図
OX, OZ = -576, -320                           # 地図の左上の座標。1ドット=2ブロック(ゲームの地図の縮尺1)
X, Z0, Y0 = 4397, 769, 3                      # 壁のX、地図の北の端、地図の下の端。駅のある東向き

def maps(im):
    """案内板の絵を、番号ごとの地図のデータにする。中心の位置はゲームが作る地図と同じ区切り"""
    assert im.mode == 'P' and im.size == (COLS*128, ROWS*128)
    for i in range(COLS*ROWS):
        c, r = i % COLS, i//COLS; b = im.crop((c*128, r*128, c*128+128, r*128+128)).tobytes()
        x, z = (OX+c*256+128, OZ+(r-SIGN)*256+128) if r >= SIGN else (0, 0)
        yield i, {'dimension': (8, b'minecraft:overworld'), 'xCenter': (3, x), 'zCenter': (3, z), 'scale': (1, int(r >= SIGN)), 'trackingPosition': (1, 0),
                  'unlimitedTracking': (1, 0), 'locked': (1, 1), 'colors': (7, struct.unpack('16384b', b)), 'banners': (9, (0, [])), 'frames': (9, (0, []))}
def save(d, n, v):
    nbt = b'\x0a'+st(b'')+enc(10, {'data': (10, v), 'DataVersion': (3, 5141)}); p = f'{d}/{n}.dat'
    open(p+'.new', 'wb').write(gzip.compress(nbt, mtime=0)); os.replace(p+'.new', p)
def write_maps(world, im):
    """地図の絵をワールドの保存データとして書く。サーバーが止まっているときに呼ぶ"""
    d = f'{world}/data/minecraft/maps'; os.makedirs(d, exist_ok=True)
    for n, v in maps(im): save(d, n, v)
    save(d, 'last_id', {'map': (3, COLS*ROWS-1)})   # 遊ぶ人が新しく作る地図が、案内板の絵を上書きしないように

def frames():
    """(x, y, z, 向き, 地図の番号)。表は看板と地図、裏は看板だけ"""
    for i in range(COLS*ROWS):
        c, r = i % COLS, i//COLS; y = Y0+ROWS-1-r
        yield X+1, y, Z0+COLS-1-c, 5, i
        if r < SIGN: yield X-1, y, Z0+c, 4, i

def commands():
    a, b, t = Z0-1, Z0+COLS, Y0+ROWS
    yield f'fill {X} {Y0-1} {a} {X} {t} {b} smooth_quartz'
    yield f'fill {X} {Y0} {Z0} {X} {t-1} {b-1} gray_concrete'
    yield f'fill {X} 1 {a} {X} 1 {b} polished_andesite'
    for z in range(a, b+1, 5): yield f'setblock {X} {t} {z} sea_lantern'
    for x in (X-1, X+1): yield f'fill {x} 1 {a} {x} 1 {b} flowering_azalea_leaves[persistent=true]'
    for x, y, z, f, i in frames():
        yield f'summon glow_item_frame {x} {y} {z} {{Pos:[{x+.5},{y+.5},{z+.5}],block_pos:[I;{x},{y},{z}],Facing:{f}b,Fixed:1b,Invisible:1b,Tags:["fukuoka_board"],Item:{{id:"minecraft:filled_map",count:1,components:{{"minecraft:map_id":{i}}}}}}}'
AREA = f'{X-2} {Z0-1} {X+2} {Z0+COLS}'
