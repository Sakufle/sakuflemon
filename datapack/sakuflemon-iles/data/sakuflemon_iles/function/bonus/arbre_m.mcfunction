$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run function sakuflemon_iles:acheter/refus {raison:"Seul le propriétaire peut acheter des bonus."}

$execute if score #arb$(n) sakuflemon.iles matches 3.. run return run function sakuflemon_iles:acheter/refus {raison:"3 générateurs d'arbres maximum par île."}
$scoreboard players add #arb$(n) sakuflemon.iles 1
summon minecraft:marker ~ ~-1 ~ {Tags:["sakuflemon.gen_arbre","sakuflemon.gen_neuf"]}
execute as @e[type=minecraft:marker,tag=sakuflemon.gen_neuf] at @s align xyz positioned ~.5 ~ ~.5 run tp @s ~ ~ ~
$scoreboard players set @e[type=minecraft:marker,tag=sakuflemon.gen_neuf] sakuflemon.ile_slot $(n)
scoreboard players set @e[type=minecraft:marker,tag=sakuflemon.gen_neuf] sakuflemon.gen_niv 1
tag @e[type=minecraft:marker,tag=sakuflemon.gen_neuf] remove sakuflemon.gen_neuf
setblock ~ ~-1 ~ minecraft:rooted_dirt
tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Générateur d'arbre posé (terre racinée sous toi, niveau 1) : un arbre pousse dessus toutes les 60 s quand la place est libre. Laisse de l'espace autour !","color":"green"}]
