execute store result score #ms fukuoka run stopwatch query fukuoka:pilot 1000
forceload remove 2432 544 2607 895
forceload remove 2608 544 2735 895
scoreboard players set #busy fukuoka 0
tellraw @a [{"text": "完成しました。3389コマンド、", "color": "green"}, {"score": {"name": "#ms", "objective": "fukuoka"}}, {"text": "ミリ秒"}]
