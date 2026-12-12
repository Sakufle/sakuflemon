$execute unless entity @s[tag=sakuflemon.ile.$(n)] run return run tellraw @s {"text":"Tu n'es pas membre de l'île n°$(n).","color":"red"}
$scoreboard players set #n sakuflemon.iles $(n)
function sakuflemon_iles:slots/lire
$execute store result storage sakuflemon:iles a.t int 1 run scoreboard players get #t$(n) sakuflemon.iles
$execute store result storage sakuflemon:iles a.v int 1 run scoreboard players get #v$(n) sakuflemon.iles
$scoreboard players operation #rot sakuflemon.iles = #r$(n) sakuflemon.iles
$execute if score #p$(n) sakuflemon.iles matches 1 run return run function sakuflemon_iles:arrivee_perso/aller {n:$(n)}
function sakuflemon_iles:aller_m with storage sakuflemon:iles a
function sakuflemon_iles:aller_f with storage sakuflemon:iles d
