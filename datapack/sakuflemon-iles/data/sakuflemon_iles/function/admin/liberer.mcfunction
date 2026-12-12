# /function sakuflemon_iles:admin/liberer {n:5} : rend un emplacement bloque disponible (il sera re-verifie vide avant usage)
$execute if score #s$(n) sakuflemon.iles matches 1 run return run tellraw @s {"text":"L'emplacement $(n) a une île : utilise Supprimer.","color":"red"}
$scoreboard players reset #s$(n) sakuflemon.iles
$tellraw @s {"text":"Emplacement $(n) libéré.","color":"yellow"}
