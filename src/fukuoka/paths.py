"""ファイルの置き場所。ほかのプログラムは、ここから読む"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = f'{ROOT}/data'                            # 元データと途中の結果(Gitに入れない)
FIGURES = f'{D}/figures'                      # 予想図や地図
SERVER = f'{D}/server'                        # サーバーを使う検査の設定と作業場所
ASSETS = f'{ROOT}/assets'                     # 看板の絵、地図の色、範囲の設定
DIST = f'{ROOT}/dist'                         # 配布ZIP(Gitに入れない)
PACKS = f'{DIST}/datapacks'                   # できたデータパック
