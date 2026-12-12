$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run tellraw @s {"text":"Seul le propriétaire peut inviter.","color":"red"}
$tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Qui inviter sur l'île n°$(n) ? (clique sur un nom)","color":"aqua"}]
tag @s add sakuflemon.ile_hote
$execute as @a[tag=!sakuflemon.ile.$(n)] run function sakuflemon_iles:gestion/ligne_inviter
tag @s remove sakuflemon.ile_hote
