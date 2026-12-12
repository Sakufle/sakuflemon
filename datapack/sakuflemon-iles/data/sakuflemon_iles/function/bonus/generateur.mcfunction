scoreboard players set #prix sakuflemon.iles 20000
execute unless score @s sakuflemon.ile_ici matches 1.. run return run function sakuflemon_iles:acheter/refus {raison:"Place-toi sur ton île."}
execute store result storage sakuflemon:iles q.n int 1 run scoreboard players get @s sakuflemon.ile_ici
scoreboard players operation @s sakuflemon.ile_gere = @s sakuflemon.ile_ici
function sakuflemon_iles:bonus/generateur_m with storage sakuflemon:iles q
