execute if score #achat_taille sakuflemon.iles matches 1 store result storage sakuflemon:iles p.v int 1 run random value 0..11
execute if score #achat_taille sakuflemon.iles matches 1 run data modify storage sakuflemon:iles p.nom set value "petite"
execute if score #achat_taille sakuflemon.iles matches 2 store result storage sakuflemon:iles p.v int 1 run random value 0..11
execute if score #achat_taille sakuflemon.iles matches 2 run data modify storage sakuflemon:iles p.nom set value "moyenne"
execute if score #achat_taille sakuflemon.iles matches 3 store result storage sakuflemon:iles p.v int 1 run random value 0..8
execute if score #achat_taille sakuflemon.iles matches 3 run data modify storage sakuflemon:iles p.nom set value "grande"
execute store result score #achat_v sakuflemon.iles run data get storage sakuflemon:iles p.v
execute store result storage sakuflemon:iles p.t int 1 run scoreboard players get #achat_taille sakuflemon.iles
function sakuflemon_iles:generer/choisir_m with storage sakuflemon:iles p
function sakuflemon_iles:generer/poser_m with storage sakuflemon:iles p.c
function sakuflemon_iles:generer/arrivee_m with storage sakuflemon:iles p.c
function sakuflemon_iles:generer/nettoyer_m with storage sakuflemon:iles s
data modify storage sakuflemon:iles s.b set value "minecraft:meadow"
function sakuflemon_iles:biome/remplir_m with storage sakuflemon:iles s
data modify storage sakuflemon:iles s.etat set value 1
function sakuflemon_iles:generer/marquer_m with storage sakuflemon:iles s
function sakuflemon_iles:generer/donnees_m with storage sakuflemon:iles s
execute as @a[tag=sakuflemon.ile_acheteur] run function sakuflemon_iles:generer/donner with storage sakuflemon:iles s
function sakuflemon_iles:generer/liberer_m with storage sakuflemon:iles s
scoreboard players set #en_cours sakuflemon.iles 0
