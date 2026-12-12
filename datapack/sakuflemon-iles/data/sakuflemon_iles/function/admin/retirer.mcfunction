# /execute as <joueur> run function sakuflemon_iles:admin/retirer : le joueur perd son ile (l'emplacement reste occupe)
scoreboard players reset @s sakuflemon.ile
scoreboard players reset @s sakuflemon.ile_taille
tellraw @s {"text":"Ton île t'a été retirée par un admin.","color":"red"}
