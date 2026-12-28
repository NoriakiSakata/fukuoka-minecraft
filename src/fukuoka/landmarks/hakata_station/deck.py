"""博多口の外の2階デッキ。landmarks/hakata_station/build.py から使う。JR博多シティの公式フロアガイドの並びに合わせ、
駅ビルの正面ぞいに、北は道路をまたいで博多バスターミナル、南はKITTE博多までつなぐ。
広場から上るエスカレーターは2か所。幅、高さ、上り口の正確な位置、両隣の建物の中の部屋は推定。"""
from fukuoka.landmarks.hakata_station.interior import put
F2 = 9; WIDE = 6
ESC = ((768, True), (828, False))          # 上り口の中心のZ、ガラス屋根があるか
BUS, KITTE = '7b532f7', '96db5ba'

def deck(V, jr, by, sub, wall):
    west = {}
    for x, z in jr: west[z] = min(x, west.get(z, 9999))
    f = lambda z: west[min(max(z, 634), 836)]
    pick = lambda k: next(b['cells'] for i, b in by.items() if i.startswith(k))
    bus, kit = set(pick(BUS)), set(pick(KITTE)); N, S = f(0)-4, f(999)-4      # 両端の入口の中心のX
    zn = max(z for x, z in bus if x == N); zs = min(z for x, z in kit if x == S)
    side = lambda z: f(z)-WIDE-(3 if 748 <= z <= 762 else 2 if z in (747, 763) else 0)          # 植木のある、丸くふくらんだ所
    D = {(x, z) for z in range(zn+1, zs) for x in range(side(z), f(z))}-set(jr)-bus-kit
    solid = set(jr) | bus | kit; hole = {(x, z) for c, _ in ESC for z in range(c-1, c+2) for x in (side(z), side(z)-1)}
    keep = ('white_concrete', 'light_gray_concrete')                        # 大屋根の柱と、正面の柱は残す
    for x, z in sorted(D):
        rim = any((x+a, z+b) not in D and (x+a, z+b) not in solid for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        V[x, F2, z] = 'light_gray_concrete' if rim else 'sea_lantern' if x == f(z)-3 and z % 8 == 0 else 'smooth_stone'
        if (x, z) not in sub: V[x, F2-1, z] = 'light_gray_concrete' if rim else 'ochre_froglight' if x == f(z)-3 and z % 8 == 4 else 'smooth_stone'
        for y in range(F2+1, F2+4):
            if V.get((x, y, z)) not in keep: V[x, y, z] = 'air'
        if rim and (x, z) not in hole: V[x, F2+1, z] = 'glass'
        elif x == side(z)+1 and 748 <= z <= 762: V[x, F2, z] = 'dirt'; V[x, F2+1, z] = 'azalea_leaves[persistent=true]'
    for z in range(640, 836, 12):                                           # 下の柱
        x = side(z)+1
        if all(V.get((x, y, z), 'air') == 'air' for y in range(1, F2-1)) and (x, z) not in sub and all(abs(z-c) > 3 for c, _ in ESC): put(V, x, 1, z, x, F2-2, z, 'light_gray_concrete')
    # エスカレーター。広場から東へ、半ブロックずつ上る
    for c, roof in ESC:
        for i in range(18):
            x, h = side(c)-18+i, 1.5+i/2; n = int(h); half = h % 1 == .5
            for z in range(c-2, c+3):
                e = abs(z-c) == 2; V[x, n-1, z] = 'light_gray_concrete' if e else 'polished_deepslate'
                put(V, x, n, z, x, n+3, z, 'air')
                if e: put(V, x, n, z, x, n+half, z, 'glass')
                elif half: V[x, n, z] = 'polished_deepslate_slab[type=bottom]' if z != c else 'smooth_stone_slab[type=bottom]'
                if roof and i < 17: V[x, n+4, z] = 'white_concrete' if i == 0 or e and i % 4 == 0 else 'light_blue_stained_glass'
            if roof and i % 4 == 0 and i < 17:
                for z in (c-2, c+2): put(V, x, n, z, x, n+3, z, 'white_concrete')
        x = side(c)-18
        for z in range(c-1, c+2): V[x-1, 0, z] = 'yellow_terracotta'
        if roof: wall(x-1, 5, c, 'west', '↑', '2階デッキ', 'バスターミナル', 'KITTE博多')
        wall(f(c)-1, 11, c, 'west', '', '広場へ', '↓')
    # 両隣の建物の2階の入口と、小さな部屋
    for c, z0, s, cells in ((N, zn, -1, bus), (S, zs, 1, kit)):
        for a in range(-5, 6):
            for k in range(0, 10):
                x, z = c+a, z0+s*k
                if (x, z) not in cells: continue
                out = abs(a) == 5 or k == 9 or k == 0; door = k == 0 and abs(a) <= 1
                V[x, F2, z] = 'smooth_quartz'; V[x, F2+5, z] = 'sea_lantern' if a % 3 == 0 and k % 3 == 1 else 'white_concrete'
                for y in range(F2+1, F2+5): V[x, y, z] = 'air' if not out or door and y < F2+4 else 'light_gray_stained_glass' if k == 0 and abs(a) < 5 else 'smooth_quartz'
        n = ('', '博多バスターミナル', '2階') if s < 0 else ('', 'KITTE博多', '2階')
        wall(c+3, 12, z0-s, 'south' if s < 0 else 'north', *n)
        wall(c, 12, z0+s*8, 'south' if s < 0 else 'north', '', 'ここから先は', 'ありません')
    wall(f(790)-1, 11, 792, 'west', '← バスターミナル', '', 'KITTE博多 →')
    print('2階デッキ', len(D), '入口', (N, zn), (S, zs))
    return dict(bus=(N, F2+1, zn-4), kitte=(S, F2+1, zs+4))
