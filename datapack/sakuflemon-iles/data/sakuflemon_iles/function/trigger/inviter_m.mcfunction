$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run tellraw @s {"text":"Tu n'es pas propriétaire de cette île.","color":"red"}
tag @s add sakuflemon.ile_hote
$execute as @a if score @s sakuflemon.id = #cible sakuflemon.iles run scoreboard players set @s sakuflemon.ile_invit $(n)
$execute as @a if score @s sakuflemon.id = #cible sakuflemon.iles run tellraw @s ["",{"text":"✦ ","color":"aqua"},{"selector":"@a[tag=sakuflemon.ile_hote]","color":"white"},{"text":" t'invite sur son île n°$(n). ","color":"gray"},{"text":"[Accepter]","color":"green","bold":true,"clickEvent":{"action":"run_command","value":"/trigger sakuflemon.ile_accepter"}}]
$execute as @a if score @s sakuflemon.id = #cible sakuflemon.iles run tellraw @a[tag=sakuflemon.ile_hote] ["",{"text":"✦ Invitation envoyée à ","color":"gray"},{"selector":"@s","color":"white"}]
tag @s remove sakuflemon.ile_hote
