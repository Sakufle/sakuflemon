$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run function sakuflemon_iles:acheter/refus {raison:"Seul le propriétaire peut acheter des bonus."}

give @s cobblemon:healing_machine 1
tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Machine de soin reçue : pose-la sur ton île pour soigner tes Pokémon.","color":"green"}]
