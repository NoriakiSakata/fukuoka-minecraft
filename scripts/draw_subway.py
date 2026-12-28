"""地下鉄の駅の立体図を描く。先に build_subway.py を実行しておく。使い方: python3 scripts/draw_subway.py"""
import os, sys, json
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{R}/scripts')
from iso import render,C as COL
E={tuple(b[:3]):b[3].split('[')[0] for b in json.load(open(f'{R}/data/subway_expect.json'))['blocks']}
extra={'glass':(200,225,235),'sea_lantern':(235,245,230),'smooth_quartz':(236,230,223),'smooth_quartz_stairs':(225,215,205),'andesite':(136,136,137),'yellow_concrete':(240,175,21),'red_concrete':(142,33,33),'orange_concrete':(224,97,1),'light_blue_concrete':(36,137,199),'purple_concrete':(100,32,156),'rail':(120,100,70),'powered_rail':(200,160,40),'redstone_block':(170,25,10),'gold_block':(250,210,60),'emerald_block':(40,200,90),'dispenser':(90,90,90),'stone_button':(100,100,100),'polished_blackstone_button':(40,35,45),'oak_sign':(160,130,80),'oak_wall_sign':(160,130,80)}
COL.update(extra)
os.makedirs(f'{R}/data/figures', exist_ok=True)
def cut(x0,x1,z0,z1,y0,y1,out,S=6):
    names=['air']+sorted(COL);ids={n:i for i,n in enumerate(names)};w,h=x1-x0,z1-z0;vol={}
    for y in range(0,y1-y0+1):
        vol[y]=bytearray(ids[E.get((x,y+y0,z),'air')] for z in range(z0,z1) for x in range(x0,x1))
    render(vol,w,h,y1-y0,{i:n for n,i in ids.items()},S,0).save(out)
cut(2482,2550,590,601,-21,-14,f'{R}/data/figures/subway_platform.png',8)
cut(2470,2540,560,612,-12,-9,f'{R}/data/figures/subway_concourse.png',7)
