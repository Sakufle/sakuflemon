$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run function sakuflemon_iles:acheter/refus {raison:"Seul le propriétaire peut acheter des bonus."}

$execute if score #a$(n) sakuflemon.iles matches 3.. run return run function sakuflemon_iles:acheter/refus {raison:"3 îlots annexes maximum par île."}
execute if score #en_cours sakuflemon.iles matches 1 run return run function sakuflemon_iles:acheter/refus {raison:"Une île est en train de naître, réessaie dans quelques secondes."}
$scoreboard players set #n sakuflemon.iles $(n)
function sakuflemon_iles:slots/lire
scoreboard players set #en_cours sakuflemon.iles 1
scoreboard players operation #achat_prix sakuflemon.iles = #prix sakuflemon.iles
scoreboard players set #coin sakuflemon.iles 0
tag @s add sakuflemon.ile_acheteur
function sakuflemon_iles:annexe/charger_m with storage sakuflemon:iles s
tellraw @s ["",{"text":"✦ ","color":"aqua"},{"text":"Un îlot se détache des nuages… (quelques secondes)","color":"gray"}]
schedule function sakuflemon_iles:annexe/essayer 40t
