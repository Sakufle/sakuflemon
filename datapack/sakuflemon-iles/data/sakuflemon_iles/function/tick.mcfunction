execute as @a unless score @s sakuflemon.id matches 1.. run function sakuflemon_iles:joueur/nouvel_id
scoreboard players enable @a sakuflemon.ile_aller
scoreboard players enable @a sakuflemon.ile_inviter
scoreboard players enable @a sakuflemon.ile_accepter
scoreboard players enable @a sakuflemon.ile_expulser
scoreboard players enable @a sakuflemon.ile_rejoindre
scoreboard players enable @a sakuflemon.ile_visiter
scoreboard players enable @a sakuflemon.ile_voter
scoreboard players enable @a sakuflemon.ile_biome
scoreboard players enable @a sakuflemon.ile_placer
execute as @a[scores={sakuflemon.ile_aller=1..}] run function sakuflemon_iles:trigger/aller
execute as @a[scores={sakuflemon.ile_inviter=1..}] run function sakuflemon_iles:trigger/inviter
execute as @a[scores={sakuflemon.ile_accepter=1..}] run function sakuflemon_iles:trigger/accepter
execute as @a[scores={sakuflemon.ile_expulser=1..}] run function sakuflemon_iles:trigger/expulser
execute as @a[scores={sakuflemon.ile_rejoindre=1..}] run function sakuflemon_iles:trigger/rejoindre
execute as @a[scores={sakuflemon.ile_visiter=1..}] run function sakuflemon_iles:trigger/visiter
execute as @a[scores={sakuflemon.ile_voter=1..}] run function sakuflemon_iles:trigger/voter
execute as @a[scores={sakuflemon.ile_biome=1..}] run function sakuflemon_iles:trigger/biome
execute as @a[scores={sakuflemon.ile_placer=1..}] run function sakuflemon_iles:trigger/placer
# zone de l'ile ou se trouve le joueur (s'il en est membre) -> Survie
tag @a remove sakuflemon.sur_mon_ile
scoreboard players set @a sakuflemon.ile_ici 0
execute as @a[tag=sakuflemon.a_une_ile] at @s if dimension sakuflemon:grand_incarnam run function sakuflemon_iles:zone/tester
tag @a[scores={sakuflemon.ile_ici=1..}] add sakuflemon.sur_mon_ile
execute as @a[gamemode=adventure,tag=sakuflemon.sur_mon_ile] run gamemode survival @s
# mode placement d'une ile achetee : vol (Essential Commands /fly), annule hors d'Incarnam
execute as @a[tag=sakuflemon.placement] at @s unless dimension sakuflemon:grand_incarnam run function sakuflemon_iles:placement/annuler {raison:"Placement annulé (tu as quitté Incarnam)."}
execute as @a[tag=sakuflemon.placement] at @s run function sakuflemon_iles:placement/afficher
execute if score #horloge sakuflemon.iles matches 50 run tag @a[tag=sakuflemon.placement] remove sakuflemon.vol
tag @a[tag=sakuflemon.placement,tag=!sakuflemon.vol,limit=1] add sakuflemon.vol_cible
execute if entity @a[tag=sakuflemon.vol_cible] run function sakuflemon_iles:vol/donner
tag @a[tag=sakuflemon.vol,tag=!sakuflemon.placement,limit=1] add sakuflemon.vol_fin
execute if entity @a[tag=sakuflemon.vol_fin] run function sakuflemon_iles:vol/retirer
# titre a l'arrivee sur une ile (nom choisi par le proprietaire)
execute as @a[scores={sakuflemon.ile_ici=1..}] unless score @s sakuflemon.ile_ici = @s sakuflemon.ile_avant run function sakuflemon_iles:nom/annonce
execute as @a run scoreboard players operation @s sakuflemon.ile_avant = @s sakuflemon.ile_ici
# visiteurs (spectateur) : restent dans la zone de l'ile visitee
execute as @a[tag=sakuflemon.visiteur] at @s run function sakuflemon_iles:visite/garder
# generateurs (minerai / arbre) : horloge de 5 s, intervalle selon le niveau du generateur
scoreboard players add #gen sakuflemon.iles 1
execute if score #gen sakuflemon.iles matches 100.. as @e[type=minecraft:marker,tag=sakuflemon.generateur] at @s run function sakuflemon_iles:bonus/gen_tic
execute if score #gen sakuflemon.iles matches 100.. as @e[type=minecraft:marker,tag=sakuflemon.gen_arbre] at @s run function sakuflemon_iles:bonus/arbre_tic
execute if score #gen sakuflemon.iles matches 100.. run scoreboard players set #gen sakuflemon.iles 0
# toutes les 5 s : retire les joueurs des iles supprimees par un admin
scoreboard players add #horloge sakuflemon.iles 1
execute if score #horloge sakuflemon.iles matches 100.. as @a[tag=sakuflemon.a_une_ile] run function sakuflemon_iles:joueur/verifier
execute if score #horloge sakuflemon.iles matches 100.. run function sakuflemon_iles:abandon/jour
execute if score #horloge sakuflemon.iles matches 100.. as @a[tag=sakuflemon.a_une_ile] run function sakuflemon_iles:abandon/vu
# dirigeable : une chance sur deux toutes les 30 min
scoreboard players add #ciel sakuflemon.iles 1
execute if score #ciel sakuflemon.iles matches 36000.. run function sakuflemon_iles:dirigeable/peut_etre
execute if score #horloge sakuflemon.iles matches 100.. run scoreboard players set #horloge sakuflemon.iles 0
