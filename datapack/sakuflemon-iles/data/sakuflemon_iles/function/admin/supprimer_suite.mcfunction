scoreboard players set #charge sakuflemon.iles 1
function sakuflemon_iles:generer/charge_m with storage sakuflemon:iles s
execute if score #charge sakuflemon.iles matches 0 run return run schedule function sakuflemon_iles:admin/supprimer_suite 20t
function sakuflemon_iles:admin/effacer_m with storage sakuflemon:iles s
function sakuflemon_iles:admin/reinit_m with storage sakuflemon:iles s
function sakuflemon_iles:generer/liberer_m with storage sakuflemon:iles s
scoreboard players set #en_cours sakuflemon.iles 0
tellraw @a[tag=sakuflemon.builder] {"text":"Île supprimée, emplacement libéré.","color":"yellow"}
