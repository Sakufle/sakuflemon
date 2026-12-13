execute unless block ~ ~-1 ~ minecraft:air run tp @s ~ ~1 ~
execute at @s if block ~ ~-1 ~ minecraft:air run setblock ~ ~-1 ~ minecraft:barrel[facing=up]{LootTable:"sakuflemon_iles:colis"}
execute at @s unless block ~ ~-1 ~ minecraft:barrel run setblock ~ ~ ~ minecraft:barrel[facing=up]{LootTable:"sakuflemon_iles:colis"}
particle minecraft:cloud ~ ~2 ~ 1 2 1 0.05 60
playsound minecraft:entity.firework_rocket.large_blast master @a ~ ~ ~ 4
