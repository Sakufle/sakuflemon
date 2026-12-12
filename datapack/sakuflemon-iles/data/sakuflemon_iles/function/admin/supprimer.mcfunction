# /function sakuflemon_iles:admin/supprimer {n:5} : efface l'ile (zone entiere), retire tous ses membres (meme hors ligne), libere l'emplacement
execute if score #en_cours sakuflemon.iles matches 1 run return run tellraw @s {"text":"Une île est en cours de création, réessaie dans quelques secondes.","color":"red"}
$execute unless score #s$(n) sakuflemon.iles matches 1 run return run tellraw @s {"text":"Pas d'île sur l'emplacement $(n).","color":"red"}
scoreboard players set #en_cours sakuflemon.iles 1
$scoreboard players set #n sakuflemon.iles $(n)
function sakuflemon_iles:slots/lire
function sakuflemon_iles:generer/forceload_m with storage sakuflemon:iles s
$tellraw @s {"text":"Suppression de l'île $(n)…","color":"yellow"}
schedule function sakuflemon_iles:admin/supprimer_suite 40t
