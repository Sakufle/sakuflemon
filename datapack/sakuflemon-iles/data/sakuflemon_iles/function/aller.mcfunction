execute unless score @s sakuflemon.ile matches 1.. run return run tellraw @s {"text":"Tu n'as pas encore d'île. Achète-en une dans /iles !","color":"red"}
scoreboard players operation #i sakuflemon.iles = @s sakuflemon.ile
scoreboard players remove #i sakuflemon.iles 1
execute store result storage sakuflemon:iles a.i int 1 run scoreboard players get #i sakuflemon.iles
function sakuflemon_iles:aller_m with storage sakuflemon:iles a
function sakuflemon_iles:aller_tp with storage sakuflemon:iles t
