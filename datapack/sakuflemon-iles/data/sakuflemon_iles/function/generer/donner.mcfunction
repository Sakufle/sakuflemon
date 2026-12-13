tag @s remove sakuflemon.ile_acheteur
$tag @s add sakuflemon.proprio.$(n)
scoreboard players add @s sakuflemon.ile_nb 1
function sakuflemon_iles:joueur/rejoindre with storage sakuflemon:iles s
$function sakuflemon_iles:aller {n:$(n)}
title @s title {"text":"Ton île est née !","color":"aqua","bold":true}
title @s subtitle {"text":"Tu peux construire dans toute sa zone","color":"gray"}
playsound minecraft:ui.toast.challenge_complete master @s
advancement grant @s only sakuflemon_iles:quetes/proprietaire
execute if score #achat_taille sakuflemon.iles matches 3 run advancement grant @s only sakuflemon_iles:quetes/magnat
