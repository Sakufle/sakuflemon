function sakuflemon_iles:dirigeable/poser_m with storage sakuflemon:iles dg.s
# coffre au point d'arrivee de l'ile : un marqueur suit le meme TP qu'un joueur
execute store result score #n sakuflemon.iles run data get storage sakuflemon:iles dg.n
execute store result storage sakuflemon:iles a.n int 1 run scoreboard players get #n sakuflemon.iles
function sakuflemon_iles:dirigeable/marqueur_creer_m with storage sakuflemon:iles dg.s
execute as @e[type=minecraft:marker,tag=sakuflemon.colis,limit=1] run function sakuflemon_iles:dirigeable/marqueur_m with storage sakuflemon:iles a
execute as @e[type=minecraft:marker,tag=sakuflemon.colis,limit=1] at @s run function sakuflemon_iles:dirigeable/coffre
kill @e[type=minecraft:marker,tag=sakuflemon.colis]
schedule function sakuflemon_iles:dirigeable/repartir 3600t
