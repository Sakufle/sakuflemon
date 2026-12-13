function sakuflemon_iles:generer/nettoyer_m with storage sakuflemon:iles s
data modify storage sakuflemon:iles s.b set value "minecraft:meadow"
function sakuflemon_iles:annexe/marquer_m with storage sakuflemon:iles s
function sakuflemon_iles:generer/liberer_m with storage sakuflemon:iles s
execute as @a[tag=sakuflemon.ile_acheteur] run advancement grant @s only sakuflemon_iles:quetes/archipel
execute as @a[tag=sakuflemon.ile_acheteur] run tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Ton îlot annexe est apparu dans un coin de ta zone !","color":"green"}]
tag @a remove sakuflemon.ile_acheteur
scoreboard players set #en_cours sakuflemon.iles 0
