# /execute as <joueur> run function sakuflemon_iles:admin/ajouter {n:5}
$execute if entity @s[tag=sakuflemon.ile.$(n)] run return 0
$execute unless score #s$(n) sakuflemon.iles matches 1 run return 0
$function sakuflemon_iles:joueur/rejoindre {n:$(n)}
