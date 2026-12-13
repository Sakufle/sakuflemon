execute unless block ~ ~1 ~ minecraft:air run return 0
execute store result score #alea sakuflemon.iles run random value 1..100
execute if score #alea sakuflemon.iles matches 1..40 run setblock ~ ~1 ~ minecraft:stone
execute if score #alea sakuflemon.iles matches 41..55 run setblock ~ ~1 ~ minecraft:coal_ore
execute if score #alea sakuflemon.iles matches 56..67 run setblock ~ ~1 ~ minecraft:iron_ore
execute if score #alea sakuflemon.iles matches 68..77 run setblock ~ ~1 ~ minecraft:copper_ore
execute if score #alea sakuflemon.iles matches 78..84 run setblock ~ ~1 ~ minecraft:gold_ore
execute if score #alea sakuflemon.iles matches 85..90 run setblock ~ ~1 ~ minecraft:redstone_ore
execute if score #alea sakuflemon.iles matches 91..95 run setblock ~ ~1 ~ minecraft:lapis_ore
execute if score #alea sakuflemon.iles matches 96..98 run setblock ~ ~1 ~ minecraft:emerald_ore
execute if score #alea sakuflemon.iles matches 99..100 run setblock ~ ~1 ~ minecraft:diamond_ore
particle minecraft:happy_villager ~ ~1.5 ~ 0.3 0.3 0.3 0 6
