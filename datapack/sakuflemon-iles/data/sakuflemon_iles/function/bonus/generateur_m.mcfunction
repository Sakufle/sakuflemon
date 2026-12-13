$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run function sakuflemon_iles:acheter/refus {raison:"Seul le propriétaire peut acheter des bonus."}

$execute if score #gen$(n) sakuflemon.iles matches 3.. run return run function sakuflemon_iles:acheter/refus {raison:"3 générateurs maximum par île."}
$scoreboard players add #gen$(n) sakuflemon.iles 1
summon minecraft:marker ~ ~-1 ~ {Tags:["sakuflemon.generateur","sakuflemon.gen_neuf"]}
execute as @e[type=minecraft:marker,tag=sakuflemon.gen_neuf] at @s align xyz positioned ~.5 ~ ~.5 run tp @s ~ ~ ~
$scoreboard players set @e[type=minecraft:marker,tag=sakuflemon.gen_neuf] sakuflemon.ile_slot $(n)
scoreboard players set @e[type=minecraft:marker,tag=sakuflemon.gen_neuf] sakuflemon.gen_niv 1
tag @e[type=minecraft:marker,tag=sakuflemon.gen_neuf] remove sakuflemon.gen_neuf
setblock ~ ~-1 ~ minecraft:lodestone
advancement grant @s only sakuflemon_iles:quetes/prospecteur
tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Générateur posé (magnétite sous toi, niveau 1) : un minerai apparaît dessus toutes les 30 s si la place est libre. Améliore-le dans Bonus d'île. Casser la magnétite ne l'arrête pas : demande à un admin.","color":"green"}]
