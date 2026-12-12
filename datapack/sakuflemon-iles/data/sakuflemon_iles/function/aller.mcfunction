$execute unless entity @s[tag=sakuflemon.ile.$(n)] run return run tellraw @s {"text":"Tu n'es pas membre de l'île n°$(n).","color":"red"}
$scoreboard players set #n sakuflemon.iles $(n)
function sakuflemon_iles:slots/lire
function sakuflemon_iles:aller_tp with storage sakuflemon:iles s
