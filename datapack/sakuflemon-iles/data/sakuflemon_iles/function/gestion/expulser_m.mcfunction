$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run tellraw @s {"text":"Seul le propriétaire peut expulser.","color":"red"}
$tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Membres en ligne de l'île n°$(n) (clique pour expulser) :","color":"aqua"}]
tag @s add sakuflemon.ile_hote
$execute as @a[tag=sakuflemon.ile.$(n),tag=!sakuflemon.proprio.$(n)] run function sakuflemon_iles:gestion/ligne_expulser
tag @s remove sakuflemon.ile_hote
tellraw @s {"text":" (un membre hors ligne : demande à un admin)","color":"dark_gray"}
