function sakuflemon_iles:vol/fly_m {cible:"sakuflemon.vol_fin",etat:"false"}
effect give @a[tag=sakuflemon.vol_fin] minecraft:slow_falling 10 0 true
tag @a[tag=sakuflemon.vol_fin] remove sakuflemon.vol
tag @a remove sakuflemon.vol_fin
