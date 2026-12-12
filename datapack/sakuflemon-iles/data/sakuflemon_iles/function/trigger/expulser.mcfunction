scoreboard players operation #cible sakuflemon.iles = @s sakuflemon.ile_expulser
scoreboard players set @s sakuflemon.ile_expulser 0
execute store result storage sakuflemon:iles q.n int 1 run scoreboard players get @s sakuflemon.ile_gere
function sakuflemon_iles:trigger/expulser_m with storage sakuflemon:iles q
