# /function sakuflemon_iles:dirigeable/lancer : declenche le dirigeable tout de suite (admin)
execute if score #dg_en_cours sakuflemon.iles matches 1 run return 0
scoreboard players set #essai sakuflemon.iles 0
function sakuflemon_iles:dirigeable/choisir
