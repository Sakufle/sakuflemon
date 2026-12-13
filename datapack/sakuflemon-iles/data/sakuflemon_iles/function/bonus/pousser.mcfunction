execute unless block ~ ~1 ~ minecraft:air run return 0
execute unless block ~ ~2 ~ minecraft:air run return 0
setblock ~ ~ ~ minecraft:grass_block
execute store result score #alea sakuflemon.iles run random value 1..8
execute if score #alea sakuflemon.iles matches 1 positioned ~ ~1 ~ run place feature minecraft:oak
execute if score #alea sakuflemon.iles matches 2 positioned ~ ~1 ~ run place feature minecraft:birch
execute if score #alea sakuflemon.iles matches 3 positioned ~ ~1 ~ run place feature minecraft:spruce
execute if score #alea sakuflemon.iles matches 4 positioned ~ ~1 ~ run place feature minecraft:cherry
execute if score #alea sakuflemon.iles matches 5 positioned ~ ~1 ~ run place feature minecraft:acacia
execute if score #alea sakuflemon.iles matches 6 positioned ~ ~1 ~ run place feature minecraft:fancy_oak
execute if score #alea sakuflemon.iles matches 7 positioned ~ ~1 ~ run place feature minecraft:jungle_tree_no_vine
execute if score #alea sakuflemon.iles matches 8 positioned ~ ~1 ~ run place feature minecraft:dark_oak
setblock ~ ~ ~ minecraft:rooted_dirt
particle minecraft:happy_villager ~ ~1.5 ~ 0.5 0.5 0.5 0 10
