# /function sakuflemon_iles:admin/bloquer {n:5} : reserve l'emplacement 5 (pour une construction a toi)
$execute if score #s$(n) sakuflemon.iles matches 1 run return run tellraw @s {"text":"L'emplacement $(n) a déjà une île : supprime-la d'abord.","color":"red"}
$scoreboard players set #s$(n) sakuflemon.iles 2
$tellraw @s {"text":"Emplacement $(n) bloqué.","color":"yellow"}
