execute if score @s sakuflemon.ile_nb matches 5.. run return run function sakuflemon_iles:acheter/refus {raison:"Tu possèdes déjà 5 îles, c'est le maximum."}
execute if entity @s[tag=sakuflemon.placement] run return run function sakuflemon_iles:acheter/refus {raison:"Tu es déjà en train de placer une île."}
function sakuflemon_iles:slots/choisir
execute if score #choix sakuflemon.iles matches 0 run return run function sakuflemon_iles:acheter/refus {raison:"Plus aucun emplacement libre autour d'Incarnam, préviens un admin."}
# mode placement : le joueur vole jusqu'a l'emplacement libre de son choix puis clique [Poser ici]
scoreboard players operation @s sakuflemon.ile_ptaille = #taille sakuflemon.iles
scoreboard players operation @s sakuflemon.ile_pprix = #prix sakuflemon.iles
tag @s add sakuflemon.placement
scoreboard players operation #n sakuflemon.iles = #choix sakuflemon.iles
function sakuflemon_iles:slots/lire
function sakuflemon_iles:placement/tp_m with storage sakuflemon:iles s
playsound minecraft:block.beacon.activate master @s
tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Mode placement : le vol est activé. Survole l'emplacement libre de ton choix autour d'Incarnam (colonne de lumière = centre de l'île), puis :","color":"aqua"}]
tellraw @s ["",{"text":"   [✔ Poser ici]","color":"green","bold":true,"clickEvent":{"action":"run_command","value":"/trigger sakuflemon.ile_placer set 1"},"hoverEvent":{"action":"show_text","contents":"Créer l'île sur l'emplacement survolé"}},{"text":"   [✖ Annuler]","color":"red","clickEvent":{"action":"run_command","value":"/trigger sakuflemon.ile_placer set 2"},"hoverEvent":{"action":"show_text","contents":"Annuler et être remboursé"}}]
