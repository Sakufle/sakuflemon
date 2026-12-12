execute if score @s sakuflemon.ile_voter matches ..-1 run scoreboard players set @s sakuflemon.ile_voter 0
execute if score @s sakuflemon.ile_voter matches 0 run return run function sakuflemon_iles:vote/classement
execute store result storage sakuflemon:iles q.n int 1 run scoreboard players get @s sakuflemon.ile_voter
scoreboard players set @s sakuflemon.ile_voter 0

execute store result score #semaine sakuflemon.iles run time query gametime
scoreboard players set #div sakuflemon.iles 12096000
scoreboard players operation #semaine sakuflemon.iles /= #div sakuflemon.iles
execute if score @s sakuflemon.ile_vote = #semaine sakuflemon.iles run return run tellraw @s {"text":"Tu as déjà voté cette semaine.","color":"red"}
function sakuflemon_iles:vote/voter_m with storage sakuflemon:iles q
