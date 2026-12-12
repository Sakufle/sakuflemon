execute if score @s sakuflemon.ile_nb matches 5.. run return run function sakuflemon_iles:acheter/refus {raison:"Tu possèdes déjà 5 îles, c'est le maximum."}
execute if score #en_cours sakuflemon.iles matches 1 run return run function sakuflemon_iles:acheter/refus {raison:"Une autre île est en train de naître, réessaie dans quelques secondes."}
function sakuflemon_iles:slots/choisir
execute if score #choix sakuflemon.iles matches 0 run return run function sakuflemon_iles:acheter/refus {raison:"Plus aucun emplacement libre autour d'Incarnam, préviens un admin."}
scoreboard players set #en_cours sakuflemon.iles 1
scoreboard players operation #achat_taille sakuflemon.iles = #taille sakuflemon.iles
scoreboard players operation #achat_prix sakuflemon.iles = #prix sakuflemon.iles
tag @s add sakuflemon.ile_acheteur
tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Les vents d'Incarnam façonnent ton île… (quelques secondes)","color":"gray"}]
playsound minecraft:block.beacon.activate master @s
function sakuflemon_iles:generer/charger
