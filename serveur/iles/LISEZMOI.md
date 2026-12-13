# Îles volantes à acheter (Incarnam)

Généré par `python3 serveur/iles/generer.py . plan.png [apercu.png]` ; fonds des menus : `python3 serveur/iles/interface.py <sakuflemon-interface.zip d'origine> <sortie.zip> <dossier aperçus>`.

## Installation
- **Lost Sky Islands 1.0.4** (morriswmz, Modrinth, `lost-sky-islands-1.21.1-1.0.4.zip`, sha256 905a8fa3f9935fc0698664ef9bf3ab1971a04c4125b4ca93b64e7e4d76e1eb21) → `world/datapacks/` **tel quel** (licence ARR : ne pas modifier le zip). Les îles achetées sont ses îles (`iles.json`), posées avec `/place structure` (décors, coffres, ruines inclus, rotation au hasard). `sakuflemon-iles` vide ses pools de ponts vers d'autres îles et coupe sa génération naturelle (tag de biomes vide) : il doit être chargé APRÈS lui (ordre alphabétique OK).
- Datapack `downloads/sakuflemon-iles.zip` → `world/datapacks/` + dans `sakuflemon-incarnam.zip` DU SERVEUR (plus récent que le dépôt), ligne grand_incarnam de tick.mcfunction : ajouter `tag=!sakuflemon.sur_mon_ile` (fait le 2026-12-12).
- Menus `serveur/skiesguis/guis/iles.json` et `iles_gestion.json` → `config/skiesguis/guis/`, puis `/skiesguis reload`.
- Fonds des menus = glyphes `` / `` dans `sakuflemon-interface.zip` (pack 1.2.8).
- Bouton admin du menu visible avec la permission LuckPerms `sakuflemon.iles.admin`.

## Joueurs (`/iles`)
- Petite 15 000, moyenne 60 000, grande 200 000 CobbleDollars. Jusqu'à 5 îles par joueur, 8 membres par île.
- Mes îles (TP), Îles ouvertes (rejoindre), Gérer (sur son île : inviter, ouvrir/fermer, expulser, quitter, membres).
- Survie dans la zone 96×96 (y 60–170) d'une île dont on est membre, Aventure ailleurs dans Incarnam.

## Anti-chevauchement
64 emplacements (grille de 112) autour de Skyloft, jamais dessus. Avant de poser, toute la zone est comparée à du vide
(référence forceload en 20000 250 20000) : si quelque chose y est construit, l'emplacement est bloqué et on prend le suivant.

## Admin
`/function sakuflemon_iles:admin/panneau` : liste cliquable (TP, Membres, Supprimer, Libérer, Bloquer, Joueurs).
Avec `{n:N}` : `admin/voir`, `admin/bloquer`, `admin/liberer`, `admin/supprimer` (efface la zone et retire tous les membres, même hors ligne).
`/execute as <joueur> run function sakuflemon_iles:admin/retirer|ajouter|ceder {n:N}`.

## Fonctions en plus (menu Gérer → Bonus, slot Nommer)
- Agrandir : îlot annexe (petite île Lost Sky Islands) dans un coin libre de la zone (110×110), 3 max, 25 000.
- Générateur de minerai (marqueur sous une magnétite, un bloc toutes les 30 s, 3 max), 20 000 ; machine de soin, 8 000.
- Biome au choix (gratuit, fillbiome de la zone) ; biome prairie posé à la création (sinon the_void = pas de Pokémon).
- Point d'arrivée perso, nom de l'île (objet renommé tenu en main), titre à l'arrivée.
- Îles ouvertes : [Visiter] en spectateur (bloqué dans la zone), [Voter] 1 voix/semaine de jeu ; classement top 3 ;
  admin : `/function sakuflemon_iles:admin/cloturer_semaine` (clé rare aux membres en ligne de l'île gagnante, votes remis à 0).
- Les emplacements gardent leur numéro (ZONE_SLOTS = 96 pour la liste) ; zone constructible portée à 110.

## Quêtes, dirigeable, abandons
- Onglet de progrès « Îles célestes » (13 quêtes, récompense = clé de caisse via `crates key give @s …`).
- Dirigeable : toutes les 30 min, 1 chance sur 2 ; le dirigeable Lost Sky Islands flotte 3 min au-dessus d'une île au hasard (y 190, hors zone constructible) et lâche un tonneau (`sakuflemon_iles:colis` = `sakuflemon:coffres/rare` + plumes). Admin : `/function sakuflemon_iles:dirigeable/lancer`.
- Abandons : `/function sakuflemon_iles:admin/abandons` (jours = jours de fonctionnement du serveur, mesurés au gametime).
- Achat = mode placement : le joueur reçoit /fly (Essential Commands, `fly <joueur> true` en macro vol/fly_m, source serveur), survole l'emplacement libre voulu (colonne de particules au centre, barre d'action), clique [Poser ici] (trigger sakuflemon.ile_placer 1) ou [Annuler] (2, remboursé). Sortir d'Incarnam annule. Vol retiré ensuite + chute lente 10 s.
- Générateurs : niveau (score sakuflemon.gen_niv sur le marqueur, 1-5) = vitesse + table (pierres d'évolution Cobblemon niv 3+, via macro bonus/poser_m). Générateur d'arbre (marqueur tag sakuflemon.gen_arbre, terre racinée, place feature). Carte Améliorer 25k (sur le générateur).
