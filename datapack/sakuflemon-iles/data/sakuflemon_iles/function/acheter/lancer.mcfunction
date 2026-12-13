scoreboard players set #en_cours sakuflemon.iles 1
scoreboard players operation #achat_taille sakuflemon.iles = #taille sakuflemon.iles
scoreboard players operation #achat_prix sakuflemon.iles = #prix sakuflemon.iles
tag @s add sakuflemon.ile_acheteur
tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Les vents d'Incarnam façonnent ton île… (quelques secondes)","color":"gray"}]
playsound minecraft:block.beacon.activate master @s
function sakuflemon_iles:generer/charger
