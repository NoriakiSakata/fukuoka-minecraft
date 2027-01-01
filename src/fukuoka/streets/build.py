"""作り込んだ通りのデータパックを作る。使い方: python3 main.py build street
先に city/build.py を実行しておく。街と地下鉄のあと、ランドマークの前に使う。重なる所は、あとから作るランドマークが勝つ。"""
import json
from fukuoka.city import build as C
from fukuoka.landmarks.common import NBT, V
from fukuoka.paths import D
from fukuoka.streets.fukuokaeki_dori import build as fukuokaeki_dori
from fukuoka.streets.hakata_ekimae import build as hakata_ekimae
from fukuoka.streets.haruyoshi_bridge import build as haruyoshi_bridge
from fukuoka.streets.nakasu_yatai import build as nakasu_yatai
from fukuoka.streets.shiyakusho_dori import build as shiyakusho_dori
from fukuoka.streets.showa_dori import build as showa_dori
from fukuoka.streets.signals import FRAMES, summons
from fukuoka.streets.tenjin import build as tenjin
from fukuoka.world.datapack import write
PARTS = (hakata_ekimae.ekimae, nakasu_yatai.yatai, haruyoshi_bridge.bridge, tenjin.tenjin, showa_dori.showa_dori, shiyakusho_dori.shiyakusho_dori, fukuokaeki_dori.fukuokaeki_dori)      # 新しい通りを足すときは、ここに加える

def main():
    g, _ = C.ground_raster(); B = C.load_buildings(g); view = {}
    for f in PARTS: view |= f(B, g)
    for p in json.load(open(f'{D}/subway_expect.json'))['blocks']: V.pop(tuple(p[:3]), None)       # 地下鉄の入口にゆずる
    X = {f'view/{k}': [f'tp @s {x} {y} {z} {r} {p}'] for k, (x, y, z, r, p) in view.items()}
    info = write(V, NBT, 'street', 'street', '博多駅前と天神と昭和通りと市役所通りと福岡駅通りの道路と春吉橋と中洲の屋台街', '福岡市 博多駅前と天神と昭和通りと市役所通りと福岡駅通りの道路と春吉橋と中洲の屋台街 (非公式 / PLATEAU 福岡市2024年度を加工)', X, '博多駅前と天神と昭和通りと市役所通りと福岡駅通りの道路と春吉橋と中洲の屋台街が完成しました。/function fukuoka:street/view/tenjin や view/yatai で見に行けます', entities=summons())
    json.dump(dict(blocks=[[*k, v] for k, v in V.items()], view=view, frames=[[*k, *v] for k, v in FRAMES.items()]), open(f'{D}/street_expect.json', 'w')); print(info)
if __name__ == '__main__': main()
