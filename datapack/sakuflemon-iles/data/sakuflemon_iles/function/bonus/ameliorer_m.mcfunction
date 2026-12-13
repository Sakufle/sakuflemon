$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run function sakuflemon_iles:acheter/refus {raison:"Seul le propriétaire peut acheter des bonus."}

tag @e[type=minecraft:marker,tag=sakuflemon.gen_cible] remove sakuflemon.gen_cible
$execute as @e[type=minecraft:marker,distance=..2.5,sort=nearest,limit=1,scores={sakuflemon.ile_slot=$(n)}] if entity @s[tag=sakuflemon.generateur] run tag @s add sakuflemon.gen_cible
$execute as @e[type=minecraft:marker,distance=..2.5,sort=nearest,limit=1,scores={sakuflemon.ile_slot=$(n)}] if entity @s[tag=sakuflemon.gen_arbre] run tag @s add sakuflemon.gen_cible
execute unless entity @e[type=minecraft:marker,tag=sakuflemon.gen_cible] run return run function sakuflemon_iles:acheter/refus {raison:"Monte sur le générateur (magnétite ou terre racinée) à améliorer."}
execute as @e[type=minecraft:marker,tag=sakuflemon.gen_cible] unless score @s sakuflemon.gen_niv matches 1.. run scoreboard players set @s sakuflemon.gen_niv 1
execute if entity @e[type=minecraft:marker,tag=sakuflemon.gen_cible,scores={sakuflemon.gen_niv=5..}] run tag @e[type=minecraft:marker,tag=sakuflemon.gen_cible] remove sakuflemon.gen_cible
execute unless entity @e[type=minecraft:marker,tag=sakuflemon.gen_cible] run return run function sakuflemon_iles:acheter/refus {raison:"Ce générateur est déjà au niveau maximum (5)."}
scoreboard players add @e[type=minecraft:marker,tag=sakuflemon.gen_cible] sakuflemon.gen_niv 1
tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Générateur amélioré au niveau ","color":"green"},{"score":{"name":"@e[type=minecraft:marker,tag=sakuflemon.gen_cible,limit=1]","objective":"sakuflemon.gen_niv"},"color":"gold","bold":true},{"text":" / 5 : plus rapide","color":"green"},{"text":" et minerais plus rares (pierres d'évolution dès le niveau 3).","color":"green"}]
execute at @e[type=minecraft:marker,tag=sakuflemon.gen_cible] run particle minecraft:totem_of_undying ~ ~1.5 ~ 0.4 0.6 0.4 0.2 40
playsound minecraft:block.anvil.use master @s
tag @e[type=minecraft:marker,tag=sakuflemon.gen_cible] remove sakuflemon.gen_cible
