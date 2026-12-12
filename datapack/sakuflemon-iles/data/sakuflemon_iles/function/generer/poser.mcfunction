execute store result storage sakuflemon:iles p.v int 1 run random value 1..3
execute if score #achat_taille sakuflemon.iles matches 1 run data modify storage sakuflemon:iles p.c set from storage sakuflemon:iles s.t1
execute if score #achat_taille sakuflemon.iles matches 1 run data modify storage sakuflemon:iles p.c.nom set value "petite"
execute if score #achat_taille sakuflemon.iles matches 2 run data modify storage sakuflemon:iles p.c set from storage sakuflemon:iles s.t2
execute if score #achat_taille sakuflemon.iles matches 2 run data modify storage sakuflemon:iles p.c.nom set value "moyenne"
execute if score #achat_taille sakuflemon.iles matches 3 run data modify storage sakuflemon:iles p.c set from storage sakuflemon:iles s.t3
execute if score #achat_taille sakuflemon.iles matches 3 run data modify storage sakuflemon:iles p.c.nom set value "grande"
data modify storage sakuflemon:iles p.c.v set from storage sakuflemon:iles p.v
function sakuflemon_iles:generer/poser_m with storage sakuflemon:iles p.c
data modify storage sakuflemon:iles s.etat set value 1
function sakuflemon_iles:generer/marquer_m with storage sakuflemon:iles s
function sakuflemon_iles:generer/donnees_m with storage sakuflemon:iles s
execute as @a[tag=sakuflemon.ile_acheteur] run function sakuflemon_iles:generer/donner with storage sakuflemon:iles s
function sakuflemon_iles:generer/liberer_m with storage sakuflemon:iles s
scoreboard players set #en_cours sakuflemon.iles 0
