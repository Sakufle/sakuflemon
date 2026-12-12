$execute if entity @s[tag=sakuflemon.proprio.$(n)] run return run tellraw @s {"text":"Tu es le propriétaire : demande à un admin de céder ou supprimer l'île.","color":"red"}
$function sakuflemon_iles:joueur/quitter {n:$(n)}
