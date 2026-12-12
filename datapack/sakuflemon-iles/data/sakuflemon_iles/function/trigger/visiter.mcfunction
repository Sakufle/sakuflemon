execute if score @s sakuflemon.ile_visiter matches ..-1 run scoreboard players set @s sakuflemon.ile_visiter 0
execute if score @s sakuflemon.ile_visiter matches 0 if entity @s[tag=sakuflemon.visiteur] run return run function sakuflemon_iles:visite/fin
execute if score @s sakuflemon.ile_visiter matches 0 run return 0
execute if entity @s[tag=sakuflemon.visiteur] run function sakuflemon_iles:visite/fin
execute store result storage sakuflemon:iles q.n int 1 run scoreboard players get @s sakuflemon.ile_visiter
scoreboard players set @s sakuflemon.ile_visiter 0
function sakuflemon_iles:visite/debut with storage sakuflemon:iles q
