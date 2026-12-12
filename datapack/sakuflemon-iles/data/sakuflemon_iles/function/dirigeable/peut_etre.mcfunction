scoreboard players set #ciel sakuflemon.iles 0
execute store result score #alea sakuflemon.iles run random value 1..2
execute if score #alea sakuflemon.iles matches 1 run function sakuflemon_iles:dirigeable/lancer
