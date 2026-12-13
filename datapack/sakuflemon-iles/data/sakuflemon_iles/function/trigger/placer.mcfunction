scoreboard players operation #pv sakuflemon.iles = @s sakuflemon.ile_placer
scoreboard players set @s sakuflemon.ile_placer 0
execute unless entity @s[tag=sakuflemon.placement] run return run tellraw @s {"text":"Tu n'es pas en train de placer une île.","color":"red"}
execute if score #pv sakuflemon.iles matches 2 run return run function sakuflemon_iles:placement/annuler {raison:"Placement annulé."}
function sakuflemon_iles:placement/slot
execute if score @s sakuflemon.ile_pslot matches 0 run return run tellraw @s {"text":"Survole d'abord un emplacement autour d'Incarnam.","color":"red"}
execute if score @s sakuflemon.ile_pocc matches 1 run return run tellraw @s {"text":"Cet emplacement est déjà pris, choisis-en un autre.","color":"red"}
execute if score #en_cours sakuflemon.iles matches 1 run return run tellraw @s {"text":"Une autre île est en train de naître, réessaie dans quelques secondes.","color":"red"}
scoreboard players operation #taille sakuflemon.iles = @s sakuflemon.ile_ptaille
scoreboard players operation #prix sakuflemon.iles = @s sakuflemon.ile_pprix
scoreboard players operation #choix sakuflemon.iles = @s sakuflemon.ile_pslot
tag @s remove sakuflemon.placement
function sakuflemon_iles:acheter/lancer
