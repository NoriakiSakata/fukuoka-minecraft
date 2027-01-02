"""1階の店の割り付け。公式の商店街マップ(2026年12月)の、区画ごとの店の種類と並びの順番。店の幅は図にないので、等分した推定。
店の名前は出さず、種類だけを書く。並びは東から西"""
SWEET, FOOD, TEA, MEAL, NOODLE, CHINA, SUSHI, CAFE = ('お菓子', 'sweets'), ('食品', 'sweets'), ('お茶', 'sweets'), ('食堂', 'set_meal'), ('うどん', 'set_meal'), ('中華', 'ramen'), ('海鮮', 'sushi'), ('喫茶', 'cafe')
WEAR, LADY, SUIT, KIMONO, SHOE, BAG, CLOTH = ('服', 'select'), ('きれいめ/の服', 'elegant'), ('紳士服', 'tailor'), ('着物', 'kimono'), ('くつ', 'clothes'), ('かばん', 'goods'), ('服地', 'linen')
BOOK, PEN, GOODS, IMPORT, JEWEL, WATCH, GLASS, PHONE, UMBRELLA, KNIFE, DRUG, ART, MUSIC, CONV = ('本', 'books'), ('本と/文房具', 'books'), ('雑貨', 'goods'), ('輸入雑貨', 'goods'), ('宝石', 'goods'), ('時計', 'goods'), ('めがね', 'goods'), ('携帯電話', 'goods'), ('かさ', 'goods'), ('刃物', 'goods'), ('くすり', 'beauty'), ('ギャラリー', 'crafts'), ('CDと/楽器', 'music'), ('コンビニ', 'sweets')
# (東西の範囲, 南北の範囲, 店の並び)
ROWS = [
    ((84.5, 121.5), (-21, -7.5), (SWEET, JEWEL, LADY, ART, MEAL, KIMONO)),              # 北通り① 北側
    ((84.5, 121.5), (.1, 10.5), (DRUG, GLASS, GOODS, PEN, BAG)),                       # 北通り① 南側
    ((84.5, 121.5), (10.5, 20.8), (PHONE, SUIT, LADY, WEAR, GOODS)),                    # 南通り④ 北側
    ((84.5, 121.5), (29.3, 41), (CAFE, GLASS, GOODS, PHONE, CAFE)),                     # 南通り④ 南側
    ((38.2, 70.6), (-21, -7.5), (CAFE, WEAR, BAG, SHOE, KIMONO)),                       # 北通り② 北側
    ((46, 70.6), (.1, 10.5), (LADY, BAG, SWEET, GOODS)),                                # 北通り② 南側
    ((21.5, 38.2), (-22, -7), (NOODLE, DRUG, CAFE)),                                    # 北通り③ 北側
    ((22.2, 46), (.1, 10.5), (UMBRELLA, CLOTH, ART, LADY)),                             # 北通り③ 南側
    ((-.5, 21.5), (-22.5, -7), (MEAL, WEAR, IMPORT)),                                   # 北通り⑦ 北側
    ((-.5, 19.2), (.1, 10.5), (JEWEL, MEAL, FOOD)),                                     # 北通り⑦ 南側
    ((46, 70.6), (10.5, 20.8), (BOOK, CAFE, SHOE)),                                     # 南通り⑤ 北側
    ((22.2, 46), (10.5, 20.8), (SHOE, WATCH, LADY, GOODS)),                             # 南通り⑥ 北側
    ((-.5, 19.2), (10.5, 20.8), (CAFE, TEA, FOOD)),                                     # 南通り⑦ 北側
    ((46, 70.6), (29.3, 40), (CAFE, KNIFE, SUSHI, BAG)),                                # 南通り⑤ 南側
    ((22.2, 46), (29.3, 40), (MEAL, MUSIC, SWEET, CHINA)),                              # 南通り⑥ 南側
    ((-.5, 8), (29.3, 40), (CONV,))]                                                    # 南通り⑦ 南側。東どなりは社員食堂への階段
