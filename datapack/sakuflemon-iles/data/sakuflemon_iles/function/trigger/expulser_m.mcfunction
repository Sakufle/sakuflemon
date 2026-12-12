$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run tellraw @s {"text":"Tu n'es pas propriétaire de cette île.","color":"red"}
$execute as @a[tag=sakuflemon.ile.$(n),tag=!sakuflemon.proprio.$(n)] if score @s sakuflemon.id = #cible sakuflemon.iles run function sakuflemon_iles:joueur/quitter {n:$(n)}
$tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"C'est fait.","color":"gray"}]
