execute as @a unless score @s sakuflemon.id matches 1.. run function sakuflemon_iles:joueur/nouvel_id
scoreboard players enable @a sakuflemon.ile_aller
scoreboard players enable @a sakuflemon.ile_inviter
scoreboard players enable @a sakuflemon.ile_accepter
scoreboard players enable @a sakuflemon.ile_expulser
scoreboard players enable @a sakuflemon.ile_rejoindre
execute as @a[scores={sakuflemon.ile_aller=1..}] run function sakuflemon_iles:trigger/aller
execute as @a[scores={sakuflemon.ile_inviter=1..}] run function sakuflemon_iles:trigger/inviter
execute as @a[scores={sakuflemon.ile_accepter=1..}] run function sakuflemon_iles:trigger/accepter
execute as @a[scores={sakuflemon.ile_expulser=1..}] run function sakuflemon_iles:trigger/expulser
execute as @a[scores={sakuflemon.ile_rejoindre=1..}] run function sakuflemon_iles:trigger/rejoindre
# zone de l'ile ou se trouve le joueur (s'il en est membre) -> Survie
tag @a remove sakuflemon.sur_mon_ile
scoreboard players set @a sakuflemon.ile_ici 0
execute as @a[tag=sakuflemon.a_une_ile] at @s if dimension sakuflemon:grand_incarnam run function sakuflemon_iles:zone/tester
tag @a[scores={sakuflemon.ile_ici=1..}] add sakuflemon.sur_mon_ile
execute as @a[gamemode=adventure,tag=sakuflemon.sur_mon_ile] run gamemode survival @s
# toutes les 5 s : retire les joueurs des iles supprimees par un admin
scoreboard players add #horloge sakuflemon.iles 1
execute if score #horloge sakuflemon.iles matches 100.. as @a[tag=sakuflemon.a_une_ile] run function sakuflemon_iles:joueur/verifier
execute if score #horloge sakuflemon.iles matches 100.. run scoreboard players set #horloge sakuflemon.iles 0
