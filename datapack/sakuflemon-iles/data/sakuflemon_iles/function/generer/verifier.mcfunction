# zone pas encore chargee : on reessaie un peu plus tard (sinon la comparaison echouerait en silence)
scoreboard players set #charge sakuflemon.iles 1
function sakuflemon_iles:generer/charge_m with storage sakuflemon:iles s
execute in sakuflemon:grand_incarnam unless loaded 20000 250 20000 run scoreboard players set #charge sakuflemon.iles 0
execute if score #charge sakuflemon.iles matches 0 run return run schedule function sakuflemon_iles:generer/verifier 20t
scoreboard players set #occupe sakuflemon.iles 0
function sakuflemon_iles:generer/verifier_m with storage sakuflemon:iles s
execute if score #occupe sakuflemon.iles matches 1 run return run function sakuflemon_iles:generer/slot_pris
function sakuflemon_iles:generer/poser
