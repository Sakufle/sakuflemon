$execute unless score #o$(n) sakuflemon.iles matches 1 unless entity @s[tag=sakuflemon.builder] run return run tellraw @s {"text":"Cette île n'est pas ouverte aux visites.","color":"red"}
$execute unless score #s$(n) sakuflemon.iles matches 1 run return run tellraw @s {"text":"Cette île n'existe plus.","color":"red"}
tag @s add sakuflemon.visiteur
$scoreboard players set @s sakuflemon.ile_visite $(n)
scoreboard players add @s sakuflemon.ile_visites 1
execute if score @s sakuflemon.ile_visites matches 3.. run advancement grant @s only sakuflemon_iles:quetes/explorateur
gamemode spectator @s
$scoreboard players set #n sakuflemon.iles $(n)
function sakuflemon_iles:slots/lire
$execute store result storage sakuflemon:iles a.t int 1 run scoreboard players get #t$(n) sakuflemon.iles
$execute store result storage sakuflemon:iles a.v int 1 run scoreboard players get #v$(n) sakuflemon.iles
$scoreboard players operation #rot sakuflemon.iles = #r$(n) sakuflemon.iles
$execute if score #p$(n) sakuflemon.iles matches 1 run function sakuflemon_iles:arrivee_perso/aller {n:$(n)}
$execute unless score #p$(n) sakuflemon.iles matches 1 run function sakuflemon_iles:aller_m with storage sakuflemon:iles a
$execute unless score #p$(n) sakuflemon.iles matches 1 run function sakuflemon_iles:aller_f with storage sakuflemon:iles d
$tellraw @s ["",{"text":"✦ Visite de l'île n°$(n) ","color":"aqua"},{"nbt":"noms.i$(n)","storage":"sakuflemon:iles","interpret":true,"color":"gold"},{"text":" (spectateur) ","color":"gray"},{"text":"[Terminer la visite]","color":"red","clickEvent":{"action":"run_command","value":"/trigger sakuflemon.ile_visiter set -1"}}]
