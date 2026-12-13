$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run tellraw @s {"text":"Seul le propriétaire peut faire ça.","color":"red"}

execute unless data entity @s SelectedItem.components."minecraft:custom_name" run return run tellraw @s {"text":"Tiens en main un objet renommé à l'enclume (son nom deviendra celui de l'île).","color":"red"}
$data modify storage sakuflemon:iles noms.i$(n) set from entity @s SelectedItem.components."minecraft:custom_name"
advancement grant @s only sakuflemon_iles:quetes/bapteme
$tellraw @s ["",{"text":"✦ Ton île s'appelle maintenant ","color":"aqua"},{"nbt":"noms.i$(n)","storage":"sakuflemon:iles","interpret":true,"color":"gold"}]
