execute store result score #v sakuflemon.iles run random value 1..12
data modify storage sakuflemon:iles av set from storage sakuflemon:iles s
$data modify storage sakuflemon:iles av.dx set value $(dx)
$data modify storage sakuflemon:iles av.dz set value $(dz)
execute if score #v sakuflemon.iles matches 1 run data modify storage sakuflemon:iles av.f set value "petite_1"
execute if score #v sakuflemon.iles matches 2 run data modify storage sakuflemon:iles av.f set value "petite_2"
execute if score #v sakuflemon.iles matches 3 run data modify storage sakuflemon:iles av.f set value "petite_3"
execute if score #v sakuflemon.iles matches 4 run data modify storage sakuflemon:iles av.f set value "petite_4"
execute if score #v sakuflemon.iles matches 5 run data modify storage sakuflemon:iles av.f set value "petite_5"
execute if score #v sakuflemon.iles matches 6 run data modify storage sakuflemon:iles av.f set value "petite_6"
execute if score #v sakuflemon.iles matches 7 run data modify storage sakuflemon:iles av.f set value "petite_7"
execute if score #v sakuflemon.iles matches 8 run data modify storage sakuflemon:iles av.f set value "petite_8"
execute if score #v sakuflemon.iles matches 9 run data modify storage sakuflemon:iles av.f set value "petite_9"
execute if score #v sakuflemon.iles matches 10 run data modify storage sakuflemon:iles av.f set value "petite_10"
execute if score #v sakuflemon.iles matches 11 run data modify storage sakuflemon:iles av.f set value "petite_11"
execute if score #v sakuflemon.iles matches 12 run data modify storage sakuflemon:iles av.f set value "petite_12"
function sakuflemon_iles:annexe/poser_m2 with storage sakuflemon:iles av
