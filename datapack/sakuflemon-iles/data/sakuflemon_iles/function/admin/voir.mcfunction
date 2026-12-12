# /function sakuflemon_iles:admin/voir {n:5} : te teleporte au centre de l'emplacement 5
$scoreboard players set #i sakuflemon.iles $(n)
scoreboard players remove #i sakuflemon.iles 1
execute store result storage sakuflemon:iles a.i int 1 run scoreboard players get #i sakuflemon.iles
function sakuflemon_iles:aller_m with storage sakuflemon:iles a
function sakuflemon_iles:aller_tp with storage sakuflemon:iles t
