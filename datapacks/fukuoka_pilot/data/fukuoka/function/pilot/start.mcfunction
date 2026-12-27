scoreboard objectives add fukuoka dummy
execute if score #busy fukuoka matches 1 run return run tellraw @a {"text": "いま作業中です。終わるまで待ってください", "color": "yellow"}
scoreboard players set #busy fukuoka 1
scoreboard players set #try fukuoka 0
tellraw @a {"text": "天神の試作を始めます(418チャンクを読み込み中)", "color": "yellow"}
forceload add 2432 544 2607 895
forceload add 2608 544 2735 895
schedule function fukuoka:pilot/build_wait 20t
