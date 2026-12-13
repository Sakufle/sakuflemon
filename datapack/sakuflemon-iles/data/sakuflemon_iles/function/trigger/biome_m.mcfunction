$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run tellraw @s {"text":"Seul le propriétaire peut changer le biome.","color":"red"}
$scoreboard players set #n sakuflemon.iles $(n)
function sakuflemon_iles:slots/lire
execute if score #b sakuflemon.iles matches 1 run data modify storage sakuflemon:iles s.b set value "minecraft:meadow"
execute if score #b sakuflemon.iles matches 2 run data modify storage sakuflemon:iles s.b set value "minecraft:cherry_grove"
execute if score #b sakuflemon.iles matches 3 run data modify storage sakuflemon:iles s.b set value "minecraft:snowy_plains"
execute if score #b sakuflemon.iles matches 4 run data modify storage sakuflemon:iles s.b set value "minecraft:desert"
execute if score #b sakuflemon.iles matches 5 run data modify storage sakuflemon:iles s.b set value "minecraft:jungle"
execute if score #b sakuflemon.iles matches 6 run data modify storage sakuflemon:iles s.b set value "minecraft:forest"
execute if score #b sakuflemon.iles matches 7 run data modify storage sakuflemon:iles s.b set value "minecraft:savanna"
execute if score #b sakuflemon.iles matches 8 run data modify storage sakuflemon:iles s.b set value "minecraft:swamp"
execute unless data storage sakuflemon:iles s.b run return 0
function sakuflemon_iles:biome/remplir_m with storage sakuflemon:iles s
advancement grant @s only sakuflemon_iles:quetes/jardinier
tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Biome changé ! Reconnecte-toi ou éloigne-toi pour voir les nouvelles couleurs.","color":"green"}]
