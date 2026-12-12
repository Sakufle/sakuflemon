scoreboard players operation #i sakuflemon.iles = #n sakuflemon.iles
scoreboard players remove #i sakuflemon.iles 1
execute store result storage sakuflemon:iles c.i int 1 run scoreboard players get #i sakuflemon.iles
function sakuflemon_iles:slots/lire_m with storage sakuflemon:iles c
