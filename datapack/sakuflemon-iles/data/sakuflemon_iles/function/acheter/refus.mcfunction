$tellraw @s {"text":"$(raison) Tu as été remboursé.","color":"red"}
execute store result storage sakuflemon:iles r.prix int 1 run scoreboard players get #prix sakuflemon.iles
function sakuflemon_iles:acheter/rembourser_m with storage sakuflemon:iles r
