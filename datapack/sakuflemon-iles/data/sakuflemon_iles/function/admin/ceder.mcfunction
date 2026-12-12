# /execute as <joueur> run function sakuflemon_iles:admin/ceder {n:5} : le joueur devient proprietaire (l'ancien reste membre s'il est en ligne)
$execute unless score #s$(n) sakuflemon.iles matches 1 run return 0
$execute as @a[tag=sakuflemon.proprio.$(n)] run scoreboard players remove @s sakuflemon.ile_nb 1
$tag @a remove sakuflemon.proprio.$(n)
$execute unless entity @s[tag=sakuflemon.ile.$(n)] run function sakuflemon_iles:joueur/rejoindre {n:$(n)}
$tag @s add sakuflemon.proprio.$(n)
scoreboard players add @s sakuflemon.ile_nb 1
$tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Tu es maintenant propriétaire de l'île n°$(n).","color":"gold"}]
