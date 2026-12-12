scoreboard players add #coin sakuflemon.iles 1
execute if score #coin sakuflemon.iles matches 5.. run return run function sakuflemon_iles:annexe/echec
scoreboard players set #occupe sakuflemon.iles 0
execute if score #coin sakuflemon.iles matches 1 run function sakuflemon_iles:annexe/verifier_m {dx:-55,dz:-55}
execute if score #coin sakuflemon.iles matches 2 run function sakuflemon_iles:annexe/verifier_m {dx:9,dz:-55}
execute if score #coin sakuflemon.iles matches 3 run function sakuflemon_iles:annexe/verifier_m {dx:-55,dz:9}
execute if score #coin sakuflemon.iles matches 4 run function sakuflemon_iles:annexe/verifier_m {dx:9,dz:9}
execute if score #occupe sakuflemon.iles matches 1 run return run function sakuflemon_iles:annexe/essayer
execute if score #coin sakuflemon.iles matches 1 run function sakuflemon_iles:annexe/poser_m {dx:-32,dz:-32}
execute if score #coin sakuflemon.iles matches 2 run function sakuflemon_iles:annexe/poser_m {dx:32,dz:-32}
execute if score #coin sakuflemon.iles matches 3 run function sakuflemon_iles:annexe/poser_m {dx:-32,dz:32}
execute if score #coin sakuflemon.iles matches 4 run function sakuflemon_iles:annexe/poser_m {dx:32,dz:32}
function sakuflemon_iles:annexe/fini
