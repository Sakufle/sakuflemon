scoreboard players operation #b sakuflemon.iles = @s sakuflemon.ile_biome
scoreboard players set @s sakuflemon.ile_biome 0
execute unless function sakuflemon_iles:gestion/verifier run return 0
function sakuflemon_iles:trigger/biome_m with storage sakuflemon:iles q
