$scoreboard players add #g sakuflemon.ig_$(n) 1
$scoreboard players reset #s$(n) sakuflemon.iles
$scoreboard players reset #m$(n) sakuflemon.iles
$scoreboard players reset #o$(n) sakuflemon.iles
$scoreboard players reset #t$(n) sakuflemon.iles
$scoreboard players reset #p$(n) sakuflemon.iles
$scoreboard players reset #a$(n) sakuflemon.iles
$scoreboard players reset #gen$(n) sakuflemon.iles
$scoreboard players reset #arb$(n) sakuflemon.iles
$execute as @e[type=minecraft:marker,tag=sakuflemon.gen_arbre] if score @s sakuflemon.ile_slot matches $(n) run kill @s
$scoreboard players reset #votes$(n) sakuflemon.iles
$data remove storage sakuflemon:iles noms.i$(n)
$execute as @e[type=minecraft:marker,tag=sakuflemon.generateur] if score @s sakuflemon.ile_slot matches $(n) run kill @s
