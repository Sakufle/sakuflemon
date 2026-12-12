tag @s remove sakuflemon.visiteur
scoreboard players reset @s sakuflemon.ile_visite
gamemode adventure @s
function sakuflemon:aller/grand_incarnam
tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Visite terminée.","color":"gray"}]
