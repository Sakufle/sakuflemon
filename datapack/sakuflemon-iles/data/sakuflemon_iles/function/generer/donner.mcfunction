scoreboard players operation @s sakuflemon.ile = #choix sakuflemon.iles
scoreboard players operation @s sakuflemon.ile_taille = #achat_taille sakuflemon.iles
tag @s remove sakuflemon.ile_acheteur
function sakuflemon_iles:aller
title @s title {"text":"Ton île est née !","color":"aqua","bold":true}
title @s subtitle {"text":"Tu peux construire dans toute sa zone","color":"gray"}
playsound minecraft:ui.toast.challenge_complete master @s
tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Ton île n°","color":"gray"},{"score":{"name":"@s","objective":"sakuflemon.ile"},"color":"white"},{"text":" t'attend. Reviens-y avec ","color":"gray"},{"text":"/iles","color":"yellow"},{"text":" → Mon île.","color":"gray"}]
