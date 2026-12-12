# quelque chose est deja construit ici : emplacement bloque, on essaie le suivant
data modify storage sakuflemon:iles s.etat set value 2
function sakuflemon_iles:generer/marquer_m with storage sakuflemon:iles s
function sakuflemon_iles:generer/liberer_m with storage sakuflemon:iles s
function sakuflemon_iles:slots/choisir
execute if score #choix sakuflemon.iles matches 0 run return run function sakuflemon_iles:generer/echec
function sakuflemon_iles:generer/charger
