scoreboard players operation #prix sakuflemon.iles = #achat_prix sakuflemon.iles
execute as @a[tag=sakuflemon.ile_acheteur] run function sakuflemon_iles:acheter/complet
tag @a remove sakuflemon.ile_acheteur
scoreboard players set #en_cours sakuflemon.iles 0
