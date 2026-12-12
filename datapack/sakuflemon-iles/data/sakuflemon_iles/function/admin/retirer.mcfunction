# /execute as <joueur> run function sakuflemon_iles:admin/retirer {n:5}
$execute unless entity @s[tag=sakuflemon.ile.$(n)] run return 0
$scoreboard players remove #m$(n) sakuflemon.iles 1
$function sakuflemon_iles:joueur/perdre {n:$(n)}
