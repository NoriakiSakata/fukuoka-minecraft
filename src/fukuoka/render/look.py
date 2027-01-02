"""作り込んだ場所を、人の目の高さや上空から見た予想図にする。先に landmarks/build.py を実行しておく。
使い方: python3 main.py view <出力フォルダ> [名前…]"""
import json, math, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
from fukuoka.city import build as BC
from fukuoka.render.landmark import COL, GR
from fukuoka.render.shapes import hit, shape
X0, Z0, X1, Z1, YM = 4190, 520, 4800, 1010, 96; LOW = 8      # 地面より下も8マス描く
WX, WZ = X1-X0, Z1-Z0; SKY = (150, 190, 235)
CLEAR = {'glass', 'iron_bars', 'light_gray_stained_glass_pane', 'light_gray_stained_glass', 'light_blue_stained_glass', 'white_stained_glass', 'yellow_stained_glass', 'gray_stained_glass', 'white_stained_glass_pane'}; GLOW = {'sea_lantern', 'ochre_froglight', 'lantern', 'pearlescent_froglight', 'shroomlight'}
VIEW = {'bank': (4400.5, 2.7, 752.5, 220, 16), 'meiji': (4268.5, 28, 947.5, 358, -27), 'meiji_photo': (4275.5, 19.7, 885.5, 206, -30), 'meiji_steps': (4276.5, 9.7, 888.5, 243, -22), 'meiji_deck': (4267.5, 7.7, 935.5, 0, 4), 'meiji_lawn': (4266.5, 2.7, 924.5, 0, 8),
        'west': (4437.5, 14, 784.5, 285, 8), 'kitte': (4372.5, 6, 772.5, 146, 14), 'bus': (4420.5, 12, 818.5, 350, 8), 'bronze': (4424.5, 38, 640.5, 262, -8), 'chikushi_n': (4655.5, 2.7, 745.5, 12, 14), 'chikushi_s': (4656.5, 2.7, 690.5, 165, 14), 'chikushi_e': (4648.5, 2.7, 722.5, 88, 14),
        'entrance': (4429.5, 3.7, 779.5, 72, -4), 'entrance_e': (4462.5, 2.7, 769.5, 232, -8), 'deck': (4452.5, 13, 728.5, 160, 12), 'deck_n': (4456.5, 13.5, 668.5, 18, 8), 'deck_s': (4456.5, 11.7, 818.5, 178, 4),
        'hall': (4495.5, 2.7, 786.5, 262, 14), 'hall_top': (4494.5, 11.7, 790.5, 275, -14), 'lift': (4462.5, 2.7, 776.5, 130, 6), 'concourse': (4500.5, 2.7, 779.5, 88, 0), 'gate': (4540.5, 2.7, 781.5, 350, 0), 'gate_s': (4588.5, 2.7, 782.5, 155, 0), 'gate_c': (4514.5, 2.7, 783.5, 165, 0), 'passage': (4500.5, 2.7, 808.5, 90, 0), 'second': (4600.5, 8.7, 878.5, 355, 0), 'transfer': (4576.5, 3.7, 808.5, 90, 14), 'hikari': (4612.5, 8.7, 774.5, 232, 0), 'third': (4500.5, 15.7, 792.5, 80, 0),
        'hall3': (4480.5, 15.7, 764.5, 352, 8), 'platform': (4529.5, 8.7, 745.5, 165, 2), 'shinkansen': (4591.5, 15.7, 840.5, 8, 0),
        'plaza': (4402.5, 2.7, 782.5, 90, 10), 'air': (4363.5, 62, 738.5, 90, -23), 'pool': (4398.5, 20, 716.5, 48, -24), 'busterm': (4400.5, 12, 655.5, 32, 12), 'busterm_w': (4405.5, 66, 535.5, 128, -30), 'kitte_n': (4384.5, 12, 812.5, 142, 14), 'clock': (4428.5, 2.7, 722.5, 80, 30), 'north': (4436.5, 34, 618.5, 172, -14), 'taxi': (4440.5, 2.7, 698.5, 20, 6), 'rotary': (4392.5, 30, 636.5, 125, -18),
        'cross': (4412.5, 16, 797.5, 262, -16), 'cross_n': (4384.5, 26, 838.5, 356, -20), 'cross_w': (4392.5, 2.7, 772.5, 262, 2), 'taihaku': (4384.5, 30, 690.5, 335, -24), 'ekimae_w': (4240.5, 14, 779.5, 90, -10), 'east': (4690.5, 2.7, 716.5, 270, 14), 'east_high': (4692.5, 30, 736.5, 290, -14), 'south': (4392.5, 36, 832.5, 52, -16)}      # x, y, z, 方位(0=北 90=東), 仰角
VIEW |= {'yatai_bridge': (3370.5, 4.7, 700.5, 98, 3), 'yatai_path': (3396.5, 3.2, 693.5, 122, 10), 'yatai_front': (3421.5, 2.7, 720.5, 35, 6), 'yatai_mid': (3427.5, 2.7, 720.5, 128, 5), 'yatai_plaza': (3500.5, 2.7, 772.5, 300, 6), 'yatai_air': (3372.5, 30, 716.5, 88, -26)}
NAKASU = (3300, 600, 3640, 900)               # 屋台街の予想図で使う範囲
KAWA = (3270, 600, 3760, 990)                 # 春吉橋とキャナルシティの予想図で使う範囲。名前は kawa_ で始める
VIEW |= {'kawa_bridge': (3352.5, 2.7, 687.5, 124, 4), 'kawa_plaza': (3331.5, 2.7, 692.5, 72, 0), 'kawa_yatai': (3415.5, 2.7, 710.5, 128, 4), 'kawa_canal': (3430.5, 4, 850.5, 92, 7), 'kawa_drum': (3572.5, 2.7, 826.5, 122, 20)}
OHORI = (130, 690, 810, 1610)                 # 大濠公園の予想図で使う範囲。名前は ohori_ で始める
VIEW |= {'ohori_ukimido': (394.5, 4.7, 985.5, 312, -4), 'ohori_kangetsu': (343.5, 5, 838.5, 140, -6), 'ohori_shogetsu': (418.5, 4, 1049.5, 165, -8), 'ohori_chason': (410.5, 5, 1284.5, 60, -8), 'ohori_satsuki': (300.5, 6, 1422.5, 45, -12), 'ohori_boathouse': (404.5, 6, 848.5, 40, -6), 'ohori_boathouse_in': (424.5, 2.7, 815.5, 95, 0), 'ohori_restaurant': (424.5, 6.7, 815.5, 100, 0), 'ohori_swan': (389.5, 4, 842.5, 340, -10), 'ohori_cafe': (603.5, 3, 1086.5, 22, 0), 'ohori_cafe_in': (614.5, 2.7, 1064.5, 165, 0), 'ohori_terrace': (485.5, 3, 1510.5, 140, 0), 'ohori_terrace_in': (492.5, 2.7, 1525.5, 85, 0), 'ohori_takaratei': (652.5, 3, 1241.5, 125, 2), 'ohori_kiosk': (342.5, 3, 838.5, 300, 0), 'ohori_museum_s': (736.5, 5, 1474.5, 0, 4), 'ohori_museum_n': (712.5, 6, 1326.5, 172, 4), 'ohori_museum_in': (736.5, 2.7, 1428.5, 0, 0), 'ohori_noh': (308.5, 3, 788.5, 275, 4), 'ohori_noh_in': (258.5, 3.5, 772.5, 270, 0), 'ohori_garden': (657.5, 2.7, 1466.5, 180, 2), 'ohori_garden_air': (650.5, 34, 1590.5, 5, -40), 'ohori_kujira': (588.5, 14, 936.5, 0, -16), 'ohori_donguri': (244.5, 5, 1110.5, 118, -6), 'ohori_jogging': (684.5, 2.7, 1235.5, 355, 0), 'ohori_air': (430.5, 40, 1010.5, 350, -22)}
VIEW |= {'roof_shrine': (4497.5, 58.7, 738.5, 0, 0), 'roof_path': (4498.5, 58.7, 782.5, 355, 4), 'roof_plaza': (4504.5, 58.7, 802.5, 300, 3), 'roof_terrace': (4478.5, 63.7, 808.5, 345, -6), 'roof_air': (4522.5, 69, 812.5, 315, -22), 'roof_trains': (4520.5, 58.7, 785.5, 0, -6), 'front_trees': (4400.5, 9, 768.5, 35, -4)}
VIEW |= {'kitte_photo': (4374.5, 5, 802.5, 137, 20), 'kitte_plaza': (4424.5, 2.7, 802.5, 178, 26), 'kitte_low': (4388.5, 2.7, 834.5, 118, 8), 'kitte_air': (4350.5, 66, 806.5, 122, -20)}
AKA = (2300, 60, 3250, 760)                  # 赤煉瓦文化館と周りの街並みの予想図で使う範囲。名前は aka_ で始める
VIEW |= {'aka_front': (2834.5, 4, 367.5, 226, 17), 'aka_door': (2843.5, 5, 385.5, 257, 13), 'aka_north': (2811.5, 4, 361.5, 168, 14), 'aka_nw': (2799.5, 3, 368.5, 145, 18), 'aka_signal': (2823.5, 2.7, 379.5, 335, 14), 'aka_signal2': (2777.5, 2.7, 349.5, 62, 12), 'aka_torii': (2801.5, 2.7, 366.5, 175, 8), 'aka_air': (2838.5, 27, 366.5, 228, -30), 'aka_back': (2801.5, 24, 411.5, 38, -28), 'aka_yard': (2838.5, 7, 408.5, 292, -2), 'aka_cross': (2838.5, 44, 392.5, 330, -42),
         'aka_town': (2862, 27, 338, 224, -14), 'aka_town_bridge': (2814, 39, 388, 46, -25), 'aka_town_west': (2660, 24, 440, 55, -16), 'aka_town_dome': (2834, 23, 371, 225, -8),
         'aka_genkan': (2823.5, 4.7, 387.5, 255, 0), 'aka_office': (2826.5, 4.7, 397.5, 330, -4), 'aka_cafe': (2813.5, 4.7, 385.5, 330, 0), 'aka_hall': (2818.5, 4.7, 390.2, 290, 14), 'aka_hall2': (2817.5, 10.7, 391.5, 325, 5), 'aka_meeting': (2826.5, 10.7, 397.5, 320, -3), 'aka_basement': (2826.5, .7, 396.5, 320, -3), 'aka_tower': (2818.8, 16.6, 384.8, 60, 0)}
ACROS = (2660, 440, 3090, 890)                # アクロス福岡の予想図で使う範囲。名前は acros_ で始める
VIEW |= {'acros_park': (2908.5, 3, 706.5, 341, 14), 'acros_garden': (2925.5, 30, 672.5, 325, 0), 'acros_ne': (2938.5, 14, 492.5, 236, 14), 'acros_nw': (2784.5, 3, 512.5, 122, 24), 'acros_sw': (2812.5, 3, 664.5, 25, 20), 'acros_se': (2962.5, 4, 632.5, 292, 18),
         'acros_gate': (2895.5, 2.7, 640.5, 341, 14), 'acros_climb': (2897.5, 3, 624.5, 40, 8), 'acros_view': (2851.5, 63.7, 545.5, 172, -12), 'acros_atrium': (2873.5, 2.7, 579.5, 335, 24), 'acros_north': (2836.5, 3, 509.5, 160, 6), 'acros_deck': (2851.5, 66, 533.5, 165, -22), 'acros_stairs': (2872.5, 34, 636.5, 318, -4), 'acros_top': (2851.5, 90, 640.5, 5, -38),
         'acros_lawn': (2911.5, 3, 712.5, 345, 10), 'acros_fountain': (2952.5, 3.2, 722.5, 170, 4), 'acros_fountain2': (2976.5, 5, 757.5, 312, 0), 'acros_plaza': (2944.5, 3, 622.5, 245, 2), 'acros_corner': (2833.5, 3, 643.5, 118, 2), 'acros_river': (2952.5, 3, 624.5, 160, 2), 'acros_west': (2846.5, 3, 712.5, 70, 2), 'acros_toilet': (2953.5, 3, 655.5, 115, 2), 'acros_in_stage': (2897.1, 4, 578.6, 344.2, 4), 'acros_in_seats': (2888.1, 3, 546.8, 164.2, 6), 'acros_in_lobby': (2904.8, 5, 606.0, 344.2, 6), 'acros_in_atrium': (2880.6, 2.7, 579.1, 305.6, 22), 'acros_in_comm': (2863.8, 1.7, 585.9, 199.2, 0), 'acros_in_congress': (2836.0, 22, 594.3, 344.2, -8), 'acros_in_southhall': (2880.0, 1.7, 599.0, 344.2, 12), 'acros_hall': (2868.5, 20, 706.5, 285, 12), 'acros_hall2': (2844.5, 3, 640.5, 215, 22), 'acros_hallw': (2718.5, 20, 742.5, 90, 12), 'acros_hosp': (2905.5, 24, 712.5, 175, 12), 'acros_bank': (2952.5, 34, 690.5, 78, -6), 'acros_meiji': (2745.5, 8, 530.5, 78, 0), 'acros_eru': (2868.5, 5, 775.5, 255, 5), 'acros_cross': (2868.5, 22, 806.5, 330, -22), 'acros_turf': (2700.5, 24, 768.5, 60, -10), 'acros_ramp': (2915.5, 9, 768.5, 330, -18)}
PARCO = (2360, 530, 2660, 790)                # 福岡パルコの予想図で使う範囲。名前は parco_ で始める
VIEW |= {'parco_cross': (2548.5, 3, 578.5, 226, 18), 'parco_east': (2587.2, 6, 656.6, 279.2, 14), 'parco_new': (2476.5, 3, 579.7, 214.2, 18), 'parco_street': (2490.6, 2.6, 666.5, 342.2, 14), 'parco_low': (2532.6, 2.6, 597.4, 234, 10), 'parco_air': (2549.5, 72, 553.5, 214, -34),
         'parco_f1': (2500.1, 1.7, 611, 157, 2), 'parco_b1': (2522.7, -3.3, 655.2, 319, 0), 'parco_tunnel': (2490.3, -3.3, 665.6, 342.2, 3), 'parco_void': (2518.1, 9.7, 644.1, 328, 8), 'parco_bridge': (2486, 17.7, 626, 287, 0), 'parco_court': (2524.4, 2.2, 667.2, 55.6, 8), 'parco_chara': (2519.2, 29.7, 631.1, 109.1, -3), 'parco_ramen': (2513.5, -3.3, 626.6, 330.9, 2), 'parco_music': (2518.7, 21.7, 669, 132, 0)}
SHIN = (2356, 640, 2530, 790)                 # 新天町の予想図で使う範囲。名前は shin_ で始める
VIEW |= {'shin_clock': (2461.0, 2.6, 715.0, 318.7, 24), 'shin_clock_near': (2457.4, 1.8, 700.0, 255.3, 38), 'shin_kita': (2437.5, 2.6, 690.5, 255.3, 6), 'shin_minami': (2383.8, 2.6, 734.2, 75.3, 6), 'shin_dome': (2460.7, 2.6, 731.6, 345.3, 14), 'shin_sazan': (2419.4, 3, 747.6, 284.4, 10), 'shin_air': (2498.8, 70, 750.6, 308.4, -42), 'shin_canteen': (2410.8, 9.2, 738.5, 266.6, -6)}
A = None
def region(r):
    global X0, Z0, X1, Z1, WX, WZ; X0, Z0, X1, Z1 = r; WX, WZ = X1-X0, Z1-Z0
def world():
    names = ['air']; ids = {'air': 0}; v = bytearray(WX*WZ*YM)
    def n(b):
        if shape(b) is None: b = b.split('[')[0]
        if b not in ids: ids[b] = len(names); names.append(b)
        return ids[b]
    g, _ = BC.ground_raster()
    for z in range(WZ):
        for x in range(WX):
            k = g[(z+Z0)*4880+x+X0]; v[(LOW*WZ+z)*WX+x] = n(GR[k])
            for y in range(LOW): v[(y*WZ+z)*WX+x] = n('water' if k in (BC.WATER, BC.BRIDGE) and y else 'dirt')
    for b in BC.load_buildings(g):
        w, r, f = ((n('light_gray_concrete'), n('smooth_stone'), n('gray_stained_glass')), (n('white_terracotta'), n('smooth_stone'), n('gray_stained_glass')), (n('stone_bricks'), n('smooth_stone'), n('gray_stained_glass')))[int(b['id'][5:9], 16) % 3]
        for x, z in b['cells']:
            if X0 <= x < X1 and Z0 <= z < Z1:
                for y in range(1, min(b['h'], YM-1-LOW)+1): v[((y+LOW)*WZ+z-Z0)*WX+x-X0] = r if y == b['h'] else f if y % 4 in (2, 3) and (x+z) % 5 else w
    street = json.load(open(f'{BC.D}/street_expect.json')); lens = [[x, y, z, f'lens_{b}[face={f}]'] for x, y, z, f, b in street.get('frames', [])]
    for x, y, z, b in json.load(open(f'{BC.D}/subway_expect.json'))['blocks']+street['blocks']+lens+json.load(open(f'{BC.D}/landmark_expect.json'))['blocks']:
        if X0 <= x < X1 and Z0 <= z < Z1 and 0 <= y+LOW < YM: v[((y+LOW)*WZ+z-Z0)*WX+x-X0] = 0 if b.startswith('light[') else n(b)
    return bytes(v), names
def init(v, names, r):
    global A; region(r); base = [n.split('[')[0] for n in names]; A = v, [COL.get(n, (255, 0, 255)) for n in base], [n in CLEAR and not n.endswith('_bars') for n in base], [n in GLOW or n.endswith('lantern') or n.startswith('lens_') for n in base], [shape(n) for n in names]
def ray(o, d):
    v, col, clear, glow, form = A; p = [int(math.floor(a)) for a in (o[0]-X0, o[1]+LOW, o[2]-Z0)]; f = (o[0]-X0, o[1]+LOW, o[2]-Z0); s = [1 if a > 0 else -1 for a in d]; T = [abs(1/a) if a else 1e9 for a in d]
    t = [((c+1-q) if a > 0 else (q-c))*k for c, q, a, k in zip(p, f, d, T)]; ax = 0; acc = [0, 0, 0]; k = 1.0; last = 0; dist = 0; R = (WX, YM, WZ)
    for _ in range(620):
        ax = t.index(min(t)); dist = t[ax]; t[ax] += T[ax]; p[ax] += s[ax]
        if not 0 <= p[ax] < R[ax]:
            if ax == 1 and s[1] > 0 or ax != 1: break
            break
        b = v[(p[1]*WZ+p[2])*WX+p[0]]
        if not b: last = 0; continue
        if form[b]:                          # 細い形は、マスの中で当たるかを調べる
            t0 = dist; q = hit(form[b], [f[i]+d[i]*t0-p[i] for i in range(3)], d)
            if q is None: last = 0; continue
            if q[1] >= 0: ax = q[1]
            dist += q[0]
        elif clear[b] and b == last: continue
        m = 1.1 if glow[b] else (.78, 1, .64)[ax]; m *= .97 if sum(p) % 2 else 1.0; fog = min(.5, dist/700); q = [min(255, a*m)*(1-fog)+w*fog for a, w in zip(col[b], SKY)]
        if clear[b]: acc = [a+c*k*.55 for a, c in zip(acc, q)]; k *= .45; last = b; continue
        return bytes(int(a+c*k) for a, c in zip(acc, q))
    return bytes(int(a+c*k) for a, c in zip(acc, SKY))
def row(a):
    j, w, h, (x, y, z, yaw, pit) = a; yw, p = math.radians(yaw), math.radians(pit); k = math.tan(math.radians(37)); o = []
    for i in range(w):
        u = (i+.5-w/2)/(h/2)*k; v = -(j+.5-h/2)/(h/2)*k; f = math.cos(p)-v*math.sin(p); up = math.sin(p)+v*math.cos(p)
        o.append(ray((x, y, z), (f*math.sin(yw)+u*math.cos(yw), up, -f*math.cos(yw)+u*math.sin(yw))))
    return b''.join(o)
if __name__ == '__main__':
    out = sys.argv[1]; names = sys.argv[2:] or list(VIEW); w, h = 960, 600
    for r, head in (((X0, Z0, X1, Z1), ''), (NAKASU, 'yatai'), (KAWA, 'kawa'), (OHORI, 'ohori'), (AKA, 'aka'), (ACROS, 'acros'), (PARCO, 'parco'), (SHIN, 'shin')):
        group = [n for n in names if (n.startswith(head) if head else not n.startswith(('yatai', 'kawa', 'ohori', 'aka', 'acros', 'parco', 'shin')))]
        if not group: continue
        region(r); v, nm = world(); print('色のないブロック', sorted({n.split('[')[0] for n in nm}-{*COL, 'air'}))
        with ProcessPoolExecutor(4, initializer=init, initargs=(v, nm, r)) as ex:
            for n in group: Image.frombytes('RGB', (w, h), b''.join(ex.map(row, [(j, w, h, VIEW[n]) for j in range(h)], chunksize=20))).save(f'{out}/look_{n}.png')
