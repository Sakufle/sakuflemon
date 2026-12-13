function sakuflemon_iles:placement/slot
execute if score @s sakuflemon.ile_pslot matches 0 run return run title @s actionbar {"text":"✈ Survole un emplacement autour d'Incarnam","color":"yellow"}
execute if score @s sakuflemon.ile_pocc matches 1 run return run title @s actionbar ["",{"text":"✖ Emplacement n°","color":"red"},{"score":{"name":"@s","objective":"sakuflemon.ile_pslot"},"color":"red"},{"text":" déjà pris","color":"red"}]
title @s actionbar ["",{"text":"✔ Emplacement n°","color":"green"},{"score":{"name":"@s","objective":"sakuflemon.ile_pslot"},"color":"green"},{"text":" libre : clique [Poser ici] dans le chat","color":"green"}]
