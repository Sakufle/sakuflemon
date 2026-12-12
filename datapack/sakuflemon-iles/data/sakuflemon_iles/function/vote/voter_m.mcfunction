$execute unless score #o$(n) sakuflemon.iles matches 1 run return run tellraw @s {"text":"On ne peut voter que pour une île ouverte.","color":"red"}
$execute if entity @s[tag=sakuflemon.ile.$(n)] run return run tellraw @s {"text":"Pas de vote pour ta propre île !","color":"red"}
$scoreboard players add #votes$(n) sakuflemon.iles 1
advancement grant @s only sakuflemon_iles:quetes/juge
$execute if score #votes$(n) sakuflemon.iles matches 10.. as @a[tag=sakuflemon.ile.$(n)] run advancement grant @s only sakuflemon_iles:quetes/populaire
scoreboard players operation @s sakuflemon.ile_vote = #semaine sakuflemon.iles
$tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Merci ! Ta voix va à l'île n°$(n).","color":"light_purple"}]
