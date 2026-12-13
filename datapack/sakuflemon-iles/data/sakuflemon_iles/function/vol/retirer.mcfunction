function sakuflemon_iles:vol/fly_m {cible:"sakuflemon.vol_fin",etat:"false"}
effect give @a[tag=sakuflemon.vol_fin] minecraft:slow_falling 15 0 true
title @a[tag=sakuflemon.vol_fin] actionbar {"text":"Vol désactivé hors de ton île","color":"gray"}
tag @a[tag=sakuflemon.vol_fin] remove sakuflemon.vol
tag @a remove sakuflemon.vol_fin
