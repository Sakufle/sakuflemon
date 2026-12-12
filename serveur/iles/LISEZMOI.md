# Îles volantes à acheter (Incarnam)

Généré par `python3 serveur/iles/generer.py . plan.png [apercu.png]` (+ `interface.py` pour le fond du menu).

- Datapack `datapack/sakuflemon-iles` (zip : `downloads/sakuflemon-iles.zip`) → `world/datapacks/`.
- Menu `serveur/skiesguis/guis/iles.json` → `config/skiesguis/guis/` puis `/skiesguis reload` (commande `/iles`).
- Le datapack `sakuflemon-incarnam` doit être mis à jour en même temps (tag `sakuflemon.sur_mon_ile` dans tick).
- Fond du menu = glyphe `` dans `sakuflemon-interface.zip` (pack 1.2.8).

Fonctionnement : 64 emplacements de 112 blocs autour de Skyloft (jamais dessus). À l'achat, la zone 96×96 (y 60–170)
est comparée à du vide ; si quelque chose y est déjà construit, l'emplacement est bloqué et on passe au suivant.
Le propriétaire est en Survie dans sa zone, en Aventure ailleurs dans Incarnam. Une île par joueur.

Admin : `/function sakuflemon_iles:admin/bloquer {n:5}`, `admin/liberer {n:5}`, `admin/voir {n:5}`,
`/execute as <joueur> run function sakuflemon_iles:admin/retirer`.
