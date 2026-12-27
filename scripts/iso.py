"""ブロックの配置から立体図と色を作る部品"""
from PIL import Image
C = dict(grass_block=(110, 150, 70), dirt=(120, 85, 60), smooth_stone=(160, 160, 160), gray_concrete=(62, 66, 70), light_gray_concrete=(142, 142, 135), white_concrete=(212, 217, 218), polished_andesite=(132, 135, 134), cyan_terracotta=(87, 91, 91),
 smooth_sandstone=(220, 208, 160), light_gray_terracotta=(135, 107, 98), polished_diorite=(196, 196, 198), white_terracotta=(210, 178, 161), bricks=(151, 98, 83), terracotta=(152, 94, 67), stone_bricks=(122, 121, 122), water=(60, 95, 200), stone=(125, 125, 125),
 blue_stained_glass=(40, 62, 130), cyan_stained_glass=(55, 105, 125), gray_stained_glass=(58, 64, 70), light_blue_stained_glass=(90, 140, 185), light_gray_stained_glass=(125, 135, 140), purple_concrete=(255, 0, 255))

def render(vol, W, H, TOP, nm, S=3, low=0):
    # 南東の上空から見た等角図。手前の列ほど後に描く
    im = Image.new('RGB', ((W+H)*S+20, (W+H)*S//2+TOP*S+30), (200, 222, 240)); px = im.load(); g = lambda x, y, z: vol[y][z*W+x] if 0 <= x < W and 0 <= z < H and y in vol else 0
    col = {k: C[n] for k, n in nm.items() if n != 'air'}; sh = lambda c, m: tuple(int(v*m) for v in c)
    for d in range(W+H-1):
        for x in range(max(0, d-H+1), min(W, d+1)):
            z = d-x; sx = (x-z+H)*S+5; by = (x+z)*S//2+TOP*S+10
            for y in range(low, TOP+1):
                k = g(x, y, z)
                if not k: continue
                t, r, l = not g(x, y+1, z), not g(x+1, y, z), not g(x, y, z+1)
                if not (t or r or l): continue
                c = col[k]; sy = by-y*S
                if t:
                    q = c if (x+z+y) % 2 else sh(c, .97)
                    for v in range(S):
                        for u in range(-v*2-1, v*2+1):
                            if abs(u) <= S: px[sx+u, sy+v-S//2] = q
                if l:
                    q = sh(c, .82)
                    for u in range(-S, 0):
                        for v in range(S+1): px[sx+u, sy+v+(u+S)//2] = q
                if r:
                    q = sh(c, .62)
                    for u in range(0, S):
                        for v in range(S+1): px[sx+u, sy+v+(S-u)//2] = q
    return im
