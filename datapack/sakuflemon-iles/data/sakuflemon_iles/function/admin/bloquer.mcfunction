# /function sakuflemon_iles:admin/bloquer {n:5} : reserve l'emplacement 5 (construction a toi)
$scoreboard players set #s$(n) sakuflemon.iles 2
$tellraw @s {"text":"Emplacement $(n) bloqué.","color":"yellow"}
