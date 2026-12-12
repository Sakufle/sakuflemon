$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run tellraw @s {"text":"Seul le propriétaire peut ouvrir ou fermer l'île.","color":"red"}
$execute if score #o$(n) sakuflemon.iles matches 1 run return run function sakuflemon_iles:gestion/fermer_m {n:$(n)}
$scoreboard players set #o$(n) sakuflemon.iles 1
$tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Île n°$(n) OUVERTE : n'importe qui peut la rejoindre depuis /iles → Îles ouvertes.","color":"green"}]
