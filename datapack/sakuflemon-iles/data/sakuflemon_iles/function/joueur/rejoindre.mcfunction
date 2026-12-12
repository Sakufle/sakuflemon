$tag @s add sakuflemon.ile.$(n)
tag @s add sakuflemon.a_une_ile
$scoreboard players operation @s sakuflemon.ig_$(n) = #g sakuflemon.ig_$(n)
$scoreboard players add #m$(n) sakuflemon.iles 1
$tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Bienvenue sur l'île n°$(n) ! Tu peux y construire. /iles → Mes îles pour y aller.","color":"gray"}]
playsound minecraft:entity.player.levelup master @s
