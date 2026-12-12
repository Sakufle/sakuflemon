tag @a remove sakuflemon.sur_mon_ile
execute as @a[scores={sakuflemon.ile=1..}] at @s if dimension sakuflemon:grand_incarnam run function sakuflemon_iles:zone/tester
# sur sa propre ile : Survie (construire) ; ailleurs dans Incarnam le datapack incarnam remet Aventure
execute as @a[gamemode=adventure,tag=sakuflemon.sur_mon_ile] run gamemode survival @s
