tag @s remove sakuflemon.placement
execute store result storage sakuflemon:iles r.prix int 1 run scoreboard players get @s sakuflemon.ile_pprix
function sakuflemon_iles:acheter/rembourser_m with storage sakuflemon:iles r
$tellraw @s {"text":"$(raison) Tu as été remboursé.","color":"red"}
