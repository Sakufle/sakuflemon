scoreboard players set @s sakuflemon.ile_accepter 0
execute unless score @s sakuflemon.ile_invit matches 1.. run return run tellraw @s {"text":"Tu n'as pas d'invitation en attente.","color":"red"}
execute store result storage sakuflemon:iles q.n int 1 run scoreboard players get @s sakuflemon.ile_invit
scoreboard players reset @s sakuflemon.ile_invit
function sakuflemon_iles:trigger/accepter_m with storage sakuflemon:iles q
