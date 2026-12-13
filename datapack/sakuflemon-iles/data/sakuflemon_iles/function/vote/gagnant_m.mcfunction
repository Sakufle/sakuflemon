$tellraw @a ["",{"text":"✦ Île de la semaine : n°$(n) ","color":"gold","bold":true},{"nbt":"noms.i$(n)","storage":"sakuflemon:iles","interpret":true},{"text":" ! Ses membres reçoivent une clé rare.","color":"yellow"}]
$execute as @a[tag=sakuflemon.ile.$(n)] run crates key give @s cle_rare 1
