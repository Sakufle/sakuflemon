$execute if entity @s[tag=sakuflemon.ile.$(n)] run return run tellraw @s {"text":"Tu es déjà membre de cette île.","color":"red"}
$execute unless score #o$(n) sakuflemon.iles matches 1 run return run tellraw @s {"text":"Cette île n'est pas ouverte.","color":"red"}
$execute if score #m$(n) sakuflemon.iles matches 8.. run return run tellraw @s {"text":"Cette île est complète ({MAX_MEMBRES} membres).","color":"red"}
function sakuflemon_iles:joueur/rejoindre with storage sakuflemon:iles q
