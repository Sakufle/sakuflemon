scoreboard players operation #prix sakuflemon.iles = #achat_prix sakuflemon.iles
execute as @a[tag=sakuflemon.ile_acheteur] run function sakuflemon_iles:acheter/refus {raison:"Aucun coin libre dans ta zone pour un îlot."}
tag @a remove sakuflemon.ile_acheteur
function sakuflemon_iles:generer/liberer_m with storage sakuflemon:iles s
scoreboard players set #en_cours sakuflemon.iles 0
