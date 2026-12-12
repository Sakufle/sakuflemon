$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run tellraw @s {"text":"Seul le propriétaire peut faire ça.","color":"red"}

$execute store result score #px$(n) sakuflemon.iles run data get entity @s Pos[0]
$execute store result score #py$(n) sakuflemon.iles run data get entity @s Pos[1]
$execute store result score #pz$(n) sakuflemon.iles run data get entity @s Pos[2]
$scoreboard players set #p$(n) sakuflemon.iles 1
tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Point d'arrivée de l'île enregistré ici.","color":"green"}]
