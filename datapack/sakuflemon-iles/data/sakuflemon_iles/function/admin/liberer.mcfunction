# /function sakuflemon_iles:admin/liberer {n:5} : rend l'emplacement 5 disponible (les blocs restent : il sera re-verifie)
$scoreboard players reset #s$(n) sakuflemon.iles
$tellraw @s {"text":"Emplacement $(n) libéré.","color":"yellow"}
