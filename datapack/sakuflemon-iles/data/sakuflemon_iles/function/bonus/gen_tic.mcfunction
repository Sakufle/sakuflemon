scoreboard players add @s sakuflemon.gen_t 1
execute unless score @s sakuflemon.gen_niv matches 1.. run scoreboard players set @s sakuflemon.gen_niv 1
execute if score @s sakuflemon.gen_niv matches 1 if score @s sakuflemon.gen_t matches ..5 run return 0
execute if score @s sakuflemon.gen_niv matches 2 if score @s sakuflemon.gen_t matches ..3 run return 0
execute if score @s sakuflemon.gen_niv matches 3 if score @s sakuflemon.gen_t matches ..2 run return 0
execute if score @s sakuflemon.gen_niv matches 4 if score @s sakuflemon.gen_t matches ..1 run return 0
execute if score @s sakuflemon.gen_niv matches 5 if score @s sakuflemon.gen_t matches ..0 run return 0
scoreboard players set @s sakuflemon.gen_t 0
function sakuflemon_iles:bonus/generer_bloc
