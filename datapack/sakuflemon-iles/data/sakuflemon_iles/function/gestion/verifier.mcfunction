# @s doit etre sur une ile dont il est proprietaire ; met son numero dans q.n et ile_gere
execute unless score @s sakuflemon.ile_ici matches 1.. run tellraw @s {"text":"Place-toi sur ton île pour la gérer.","color":"red"}
execute unless score @s sakuflemon.ile_ici matches 1.. run return fail
scoreboard players operation @s sakuflemon.ile_gere = @s sakuflemon.ile_ici
execute store result storage sakuflemon:iles q.n int 1 run scoreboard players get @s sakuflemon.ile_ici
return 1
