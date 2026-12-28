"""博多駅の北側のロータリー(タクシー乗り場)に、観光用の馬と俊敏のポーションを置く。build_world.py から使う"""
X0, Z0, N = 4412, 701, 5                      # 囲いの北西の角、馬の数。1頭分は幅3×奥行3で、北側が開く
COLORS = (0, 1, 3, 4, 6)                      # 白、クリーム、茶、黒、こげ茶
def sign(x, z, turn, *t):
    m = ','.join(f'"{v}"' for v in (*t, '', '', '')[:4]); return f'setblock {x} 1 {z} dark_oak_sign[rotation={turn}]{{front_text:{{messages:[{m}],color:"white",has_glowing_text:1b}},is_waxed:1b}}'
def commands():
    x1 = X0+4*N
    yield f'fill {X0} 1 {Z0} {x1} 1 {Z0+4} dark_oak_fence'
    for i in range(N):
        x = X0+4*i+1; yield f'fill {x} 1 {Z0+1} {x+2} 1 {Z0+3} air'
        yield f'fill {x} 1 {Z0} {x+2} 1 {Z0} dark_oak_fence_gate[facing=north]'
        # 速さは、自然に生まれる馬のいちばん速い値(秒速約14ブロック)
        yield f'summon horse {x+1.5} 1 {Z0+2.5} {{Tame:1b,PersistenceRequired:1b,Variant:{COLORS[i]},Health:30f,Tags:["fukuoka_horse"],Rotation:[180f,0f],equipment:{{saddle:{{id:"minecraft:saddle",count:1}}}},attributes:[{{id:"minecraft:movement_speed",base:0.3375}},{{id:"minecraft:jump_strength",base:1.0}},{{id:"minecraft:max_health",base:30.0}}]}}'
    for i in range(N+1):
        for z in (Z0, Z0+4): yield f'setblock {X0+4*i} 2 {z} lantern'
    items = ','.join(f'{{Slot:{i}b,id:"minecraft:potion",count:1,components:{{"minecraft:potion_contents":{{potion:"minecraft:{"long" if i < 14 else "strong"}_swiftness"}}}}}}' for i in range(27))
    yield f'setblock {X0-3} 1 {Z0+2} chest[facing=north]{{Items:[{items}]}}'
    yield sign(X0-2, Z0+2, 8, '俊敏のポーション', '観光用です', 'ご自由にどうぞ')
    yield sign(X0-1, Z0, 8, '足の速い馬', '門を開けて', '右クリックで', '乗れます')
    yield sign(4424, 778, 12, '馬とポーション', 'タクシー乗り場', '右へ 約80m', '大通り側から')
AREA = ((4400, 696, 4440, 710), (4420, 776, 4428, 780))
