tellraw @s {"text":"Joueurs en ligne et leurs îles :","color":"aqua"}
tag @s add sakuflemon.ile_hote
execute as @a run function sakuflemon_iles:admin/ligne_joueur
tag @s remove sakuflemon.ile_hote
