execute if score @s sakuflemon.ile matches 1.. run return run function sakuflemon_iles:acheter/deja
execute if score #en_cours sakuflemon.iles matches 1 run return run function sakuflemon_iles:acheter/occupe
function sakuflemon_iles:slots/choisir
execute if score #choix sakuflemon.iles matches 0 run return run function sakuflemon_iles:acheter/complet
scoreboard players set #en_cours sakuflemon.iles 1
scoreboard players operation #achat_taille sakuflemon.iles = #taille sakuflemon.iles
scoreboard players operation #achat_prix sakuflemon.iles = #prix sakuflemon.iles
tag @s add sakuflemon.ile_acheteur
tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Les vents d'Incarnam façonnent ton île… (quelques secondes)","color":"gray"}]
playsound minecraft:block.beacon.activate master @s
function sakuflemon_iles:generer/charger
