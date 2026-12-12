scoreboard players operation #i sakuflemon.iles = #choix sakuflemon.iles
scoreboard players remove #i sakuflemon.iles 1
execute store result storage sakuflemon:iles c.i int 1 run scoreboard players get #i sakuflemon.iles
function sakuflemon_iles:generer/charger_m with storage sakuflemon:iles c
function sakuflemon_iles:generer/forceload_m with storage sakuflemon:iles s
schedule function sakuflemon_iles:generer/verifier 40t
