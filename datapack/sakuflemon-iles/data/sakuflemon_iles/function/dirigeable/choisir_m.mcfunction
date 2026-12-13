$execute unless score #s$(n) sakuflemon.iles matches 1 run return run function sakuflemon_iles:dirigeable/choisir
$scoreboard players set #n sakuflemon.iles $(n)
function sakuflemon_iles:slots/lire
data modify storage sakuflemon:iles dg.s set from storage sakuflemon:iles s
scoreboard players set #dg_en_cours sakuflemon.iles 1
function sakuflemon_iles:generer/forceload_m with storage sakuflemon:iles dg.s
$tellraw @a ["",{"text":"✦ Un dirigeable traverse le ciel d'Incarnam… il survole l'île n°$(n) ","color":"aqua"},{"nbt":"noms.i$(n)","storage":"sakuflemon:iles","interpret":true,"color":"gold"}]
schedule function sakuflemon_iles:dirigeable/arriver 60t
