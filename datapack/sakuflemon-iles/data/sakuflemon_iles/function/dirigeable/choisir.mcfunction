scoreboard players add #essai sakuflemon.iles 1
execute if score #essai sakuflemon.iles matches 30.. run return 0
execute store result storage sakuflemon:iles dg.n int 1 run random value 1..64
function sakuflemon_iles:dirigeable/choisir_m with storage sakuflemon:iles dg
