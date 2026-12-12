$tag @s add sakuflemon.ile.$(n)
tag @s add sakuflemon.a_une_ile
$scoreboard players operation @s sakuflemon.ig_$(n) = #g sakuflemon.ig_$(n)
$scoreboard players add #m$(n) sakuflemon.iles 1
$tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Bienvenue sur l'île n°$(n) ! Tu peux y construire. /iles → Mes îles pour y aller.","color":"gray"}]
$execute if score #m$(n) sakuflemon.iles matches 2.. as @a[tag=sakuflemon.proprio.$(n)] run advancement grant @s only sakuflemon_iles:quetes/accueil
$execute if score #m$(n) sakuflemon.iles matches 3.. as @a[tag=sakuflemon.proprio.$(n)] run advancement grant @s only sakuflemon_iles:quetes/tribu
playsound minecraft:entity.player.levelup master @s
