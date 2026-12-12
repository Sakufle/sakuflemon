$execute if entity @s[tag=sakuflemon.proprio.$(n)] run scoreboard players remove @s sakuflemon.ile_nb 1
$tag @s remove sakuflemon.proprio.$(n)
$tag @s remove sakuflemon.ile.$(n)
$tellraw @s {"text":"Tu ne fais plus partie de l'île n°$(n).","color":"red"}
