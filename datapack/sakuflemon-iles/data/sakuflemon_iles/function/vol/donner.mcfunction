function sakuflemon_iles:vol/fly_m {cible:"sakuflemon.vol_cible",etat:"true"}
title @a[tag=sakuflemon.vol_cible] actionbar {"text":"✈ Vol activé sur ton île (double saut)","color":"aqua"}
tag @a[tag=sakuflemon.vol_cible] add sakuflemon.vol
tag @a remove sakuflemon.vol_cible
