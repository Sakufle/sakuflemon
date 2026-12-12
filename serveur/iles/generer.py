"""Genere le datapack sakuflemon-iles (iles volantes a acheter autour d'Incarnam),
le menu SkiesGUIs iles.json et un plan des emplacements.
Usage : python3 generer.py <racine_repo> <plan.png>"""
import sys, os, json, math, random, gzip, struct, shutil
from PIL import Image, ImageDraw

REPO, PLAN = sys.argv[1], sys.argv[2]
DP = os.path.join(REPO, 'datapack/sakuflemon-iles')
NS = 'sakuflemon_iles'
DIM = 'sakuflemon:grand_incarnam'
TOP = 110                 # altitude de l'herbe au centre de chaque ile
CELL, ZONE = 112, 96      # pas de la grille / zone constructible du proprietaire
ZY0, ZY1 = 60, 170        # hauteur de la zone constructible
SKYLOFT = (-253, -196, 237, 258)   # emprise de Skyloft (x1,z1,x2,z2)
MARGE = 24
REF = (20000, 250, 20000) # zone de vide de reference (forceload) pour la verification
MAX_SLOTS = 64
TIERS = [  # (id, nom, rayon, prix, arbres)
    (1, 'petite', 9, 15000, 1),
    (2, 'moyenne', 16, 60000, 3),
    (3, 'grande', 26, 200000, 6),
]
VARIANTES = 3

# ---------------------------------------------------------------- NBT
def _s(s): b = s.encode(); return struct.pack('>H', len(b)) + b
def nbt(tag, v):
    if tag == 'int': return struct.pack('>i', v)
    if tag == 'str': return _s(v)
    if tag == 'list':
        t, items = v
        ids = {'int': 3, 'compound': 10, 'end': 0}
        return bytes([ids[t]]) + struct.pack('>i', len(items)) + b''.join(nbt(t, i) for i in items)
    if tag == 'compound':
        ids = {'int': 3, 'str': 8, 'list': 9, 'compound': 10}
        out = b''
        for k, (t, val) in v.items(): out += bytes([ids[t]]) + _s(k) + nbt(t, val)
        return out + b'\x00'
def ecrire_structure(path, size, blocs):
    pal, idx, bl = [], {}, []
    for (x, y, z), st in sorted(blocs.items()):
        if st not in idx:
            idx[st] = len(pal)
            nom, _, props = st.partition('[')
            c = {'Name': ('str', nom)}
            if props:
                c['Properties'] = ('compound', {k: ('str', w) for k, w in (p.split('=') for p in props.rstrip(']').split(','))})
            pal.append(c)
        bl.append({'pos': ('list', ('int', [x, y, z])), 'state': ('int', idx[st])})
    root = {'DataVersion': ('int', 3955), 'size': ('list', ('int', list(size))),
            'palette': ('list', ('compound', pal)), 'blocks': ('list', ('compound', bl)),
            'entities': ('list', ('end', []))}
    data = b'\x0a' + _s('') + nbt('compound', root)
    with open(path, 'wb') as f: f.write(gzip.compress(data))

# ---------------------------------------------------------------- iles
FLEURS = ['minecraft:poppy', 'minecraft:dandelion', 'minecraft:cornflower', 'minecraft:oxeye_daisy',
          'minecraft:azure_bluet', 'minecraft:allium']
def ile(r, arbres, graine):
    rnd = random.Random(graine)
    ph = [rnd.uniform(0, 6.3) for _ in range(4)]
    R = lambda a: r * (1 + 0.14 * math.sin(3 * a + ph[0]) + 0.09 * math.sin(5 * a + ph[1]) + 0.05 * math.sin(7 * a + ph[2]))
    rmax = int(r * 1.3) + 4
    prof = int(r * 1.15) + 4
    haut = 9
    H = prof + 1 + haut
    W = 2 * rmax + 1
    ytop = prof            # y local de l'herbe
    b = {}
    tops = {}
    for x in range(-rmax, rmax + 1):
        for z in range(-rmax, rmax + 1):
            d = math.hypot(x, z); a = math.atan2(z, x); rr = R(a)
            if d > rr: continue
            t = d / rr
            bosse = 0 if d < 4 else int(round(1.6 * (1 - t) * (0.5 + 0.5 * math.sin(x * 0.35 + ph[3]) * math.cos(z * 0.3))))
            dep = max(1, int(prof * (1 - t ** 1.6) + rnd.uniform(-1.5, 1.5)))
            yt = ytop + bosse
            X, Z = x + rmax, z + rmax
            for y in range(yt - dep, yt + 1):
                if y == yt: st = 'minecraft:grass_block'
                elif y >= yt - 3: st = 'minecraft:dirt'
                else: st = rnd.choice(['minecraft:stone'] * 6 + ['minecraft:andesite', 'minecraft:cobblestone', 'minecraft:tuff'])
                b[(X, max(0, y), Z)] = st
            tops[(X, Z)] = yt
            # racines pendantes sous le bord
            if t > 0.75 and rnd.random() < 0.05 and yt - dep - 1 >= 0:
                b[(X, yt - dep - 1, Z)] = 'minecraft:hanging_roots'
    c = rmax
    # bassin pour les grandes iles
    if r >= 20:
        px, pz = c + int(r * 0.45), c - int(r * 0.2)
        for (X, Z), yt in tops.items():
            if math.hypot(X - px, Z - pz) <= 4.2 and yt == ytop:
                b[(X, yt, Z)] = 'minecraft:water'
                b[(X, yt - 1, Z)] = 'minecraft:clay'
                tops[(X, Z)] = None
    # arbres (jamais au centre : point d'arrivee)
    poses = 0; essais = 0; troncs = []
    while poses < arbres and essais < 200:
        essais += 1
        ang = rnd.uniform(0, 6.3); dist = rnd.uniform(4, r * 0.75)
        X, Z = c + int(dist * math.cos(ang)), c + int(dist * math.sin(ang))
        yt = tops.get((X, Z))
        if yt is None or any(math.hypot(X - p[0], Z - p[1]) < 6 for p in troncs): continue
        troncs.append((X, Z))
        bois = rnd.choice(['oak', 'oak', 'birch', 'cherry'])
        h = rnd.randint(4, 6)
        for y in range(yt + 1, yt + 1 + h): b[(X, y, Z)] = f'minecraft:{bois}_log[axis=y]'
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                for dy in range(-1, 2):
                    if abs(dx) + abs(dz) + abs(dy) > 3 or (dx == dz == 0 and dy < 1): continue
                    p = (X + dx, yt + h + dy, Z + dz)
                    if p not in b and 0 <= p[0] < W and 0 <= p[2] < W and p[1] < H:
                        b[p] = f'minecraft:{bois}_leaves[persistent=true]'
        poses += 1
    # herbe et fleurs
    for (X, Z), yt in list(tops.items()):
        if yt is None or abs(X - c) + abs(Z - c) < 2: continue
        if (X, yt + 1, Z) in b: continue
        q = rnd.random()
        if q < 0.18: b[(X, yt + 1, Z)] = 'minecraft:short_grass'
        elif q < 0.23: b[(X, yt + 1, Z)] = rnd.choice(FLEURS)
    return (W, H, W), b, ytop, rmax

# ---------------------------------------------------------------- emplacements
def slots():
    x1, z1, x2, z2 = SKYLOFT
    cx0, cz0 = (x1 + x2) / 2, (z1 + z2) / 2
    out = []
    for i in range(-8, 9):
        for j in range(-8, 9):
            cx, cz = i * CELL, j * CELL
            ax1, az1, ax2, az2 = cx - ZONE // 2, cz - ZONE // 2, cx + ZONE // 2 - 1, cz + ZONE // 2 - 1
            if ax2 >= x1 - MARGE and ax1 <= x2 + MARGE and az2 >= z1 - MARGE and az1 <= z2 + MARGE: continue
            dx = max(x1 - cx, 0, cx - x2); dz = max(z1 - cz, 0, cz - z2)
            out.append((math.hypot(dx, dz), math.atan2(cz - cz0, cx - cx0), cx, cz))
    out.sort()
    return [(cx, cz) for _, _, cx, cz in out[:MAX_SLOTS]]

# ---------------------------------------------------------------- ecriture
def w(rel, txt):
    p = os.path.join(DP, 'data', NS, 'function', rel + '.mcfunction')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: f.write(txt.strip() + '\n')
def wj(rel, obj):
    p = os.path.join(DP, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: json.dump(obj, f, ensure_ascii=False, indent=2)

shutil.rmtree(DP, ignore_errors=True)
wj('pack.mcmeta', {'pack': {'pack_format': 48, 'description': 'Sakuflemon : iles volantes a acheter'}})
wj('data/minecraft/tags/function/load.json', {'values': [f'{NS}:load']})
wj('data/minecraft/tags/function/tick.json', {'values': [f'{NS}:tick']})

# structures
dims = {}
os.makedirs(os.path.join(DP, 'data', NS, 'structure'), exist_ok=True)
for tid, nom, r, prix, arbres in TIERS:
    for v in range(1, VARIANTES + 1):
        size, blocs, ytop, rmax = ile(r, arbres, tid * 100 + v)
        ecrire_structure(os.path.join(DP, 'data', NS, 'structure', f'{nom}_{v}.nbt'), size, blocs)
    dims[tid] = (rmax, ytop)

S = slots()
P = lambda n: f'{NS}:{n}'
SB = 'sakuflemon.iles'
liste = []
for n, (cx, cz) in enumerate(S, 1):
    e = {'n': n, 'x1': cx - ZONE // 2, 'z1': cz - ZONE // 2, 'x2': cx + ZONE // 2 - 1, 'z2': cz + ZONE // 2 - 1,
         'tx': f'{cx}.5', 'tz': f'{cz}.5'}
    for tid, (rmax, ytop) in dims.items():
        e[f't{tid}'] = {'x': cx - rmax, 'y': TOP - ytop, 'z': cz - rmax}
    liste.append(e)
def snbt(o):
    if isinstance(o, dict): return '{' + ','.join(f'{k}:{snbt(v)}' for k, v in o.items()) + '}'
    if isinstance(o, list): return '[' + ','.join(snbt(v) for v in o) + ']'
    if isinstance(o, str): return '"' + o + '"'
    return str(o)

w('load', f'''
scoreboard objectives add sakuflemon.ile dummy
scoreboard objectives add sakuflemon.ile_taille dummy
scoreboard objectives add {SB} dummy
# emplacements (centre de chaque ile = tx/tz, zone constructible x1..x2 z1..z2, y {ZY0}..{ZY1})
data modify storage sakuflemon:iles slots set value {snbt(liste)}
# zone de vide de reference pour verifier qu'un emplacement est libre
execute in {DIM} run forceload add {REF[0]} {REF[2]} {REF[0]+31} {REF[2]+31}
scoreboard players set #en_cours {SB} 0
tag @a remove sakuflemon.ile_acheteur
''')

w('tick', f'''
tag @a remove sakuflemon.sur_mon_ile
execute as @a[scores={{sakuflemon.ile=1..}}] at @s if dimension {DIM} run function {P('zone/tester')}
# sur sa propre ile : Survie (construire) ; ailleurs dans Incarnam le datapack incarnam remet Aventure
execute as @a[gamemode=adventure,tag=sakuflemon.sur_mon_ile] run gamemode survival @s
''')
w('zone/tester', '\n'.join(
    f'execute if score @s sakuflemon.ile matches {e["n"]} if entity @s[x={e["x1"]},y={ZY0},z={e["z1"]},dx={ZONE-1},dy={ZY1-ZY0},dz={ZONE-1}] run return run tag @s add sakuflemon.sur_mon_ile'
    for e in liste))

w('slots/choisir', f'scoreboard players set #choix {SB} 0\n' + '\n'.join(
    f'execute if score #choix {SB} matches 0 unless score #s{n} {SB} matches 1.. run scoreboard players set #choix {SB} {n}'
    for n in range(1, len(S) + 1)))

for tid, nom, r, prix, arbres in TIERS:
    w(f'acheter/{nom}', f'''
# Appele par le menu /iles : execute as <joueur> run function {P('acheter/'+nom)} (apres paiement de {prix})
scoreboard players set #taille {SB} {tid}
scoreboard players set #prix {SB} {prix}
function {P('acheter/commun')}
''')
w('acheter/commun', f'''
execute if score @s sakuflemon.ile matches 1.. run return run function {P('acheter/deja')}
execute if score #en_cours {SB} matches 1 run return run function {P('acheter/occupe')}
function {P('slots/choisir')}
execute if score #choix {SB} matches 0 run return run function {P('acheter/complet')}
scoreboard players set #en_cours {SB} 1
scoreboard players operation #achat_taille {SB} = #taille {SB}
scoreboard players operation #achat_prix {SB} = #prix {SB}
tag @s add sakuflemon.ile_acheteur
tellraw @s ["",{{"text":"✦ ","color":"aqua"}},{{"text":"Les vents d'Incarnam façonnent ton île… (quelques secondes)","color":"gray"}}]
playsound minecraft:block.beacon.activate master @s
function {P('generer/charger')}
''')
w('acheter/deja', f'''
tellraw @s {{"text":"Tu possèdes déjà une île ! Tu as été remboursé.","color":"red"}}
function {P('acheter/rembourser')}
''')
w('acheter/occupe', f'''
tellraw @s {{"text":"Une autre île est en train de naître, réessaie dans quelques secondes. Tu as été remboursé.","color":"red"}}
function {P('acheter/rembourser')}
''')
w('acheter/complet', f'''
tellraw @s {{"text":"Plus aucun emplacement libre autour d'Incarnam. Préviens un admin. Tu as été remboursé.","color":"red"}}
function {P('acheter/rembourser')}
''')
w('acheter/rembourser', f'''
execute store result storage sakuflemon:iles r.prix int 1 run scoreboard players get #prix {SB}
function {P('acheter/rembourser_m')} with storage sakuflemon:iles r
''')
w('acheter/rembourser_m', '$cobbledollars give @s $(prix)')

w('generer/charger', f'''
scoreboard players operation #i {SB} = #choix {SB}
scoreboard players remove #i {SB} 1
execute store result storage sakuflemon:iles c.i int 1 run scoreboard players get #i {SB}
function {P('generer/charger_m')} with storage sakuflemon:iles c
function {P('generer/forceload_m')} with storage sakuflemon:iles s
schedule function {P('generer/verifier')} 40t
''')
w('generer/charger_m', '$data modify storage sakuflemon:iles s set from storage sakuflemon:iles slots[$(i)]')
w('generer/forceload_m', f'$execute in {DIM} run forceload add $(x1) $(z1) $(x2) $(z2)')
w('generer/liberer_m', f'$execute in {DIM} run forceload remove $(x1) $(z1) $(x2) $(z2)')
w('generer/marquer_m', f'$scoreboard players set #s$(n) {SB} $(etat)')

# verification : toute la zone constructible doit etre du vide (comparaison par blocs de 32)
lignes = []
for ox in range(0, ZONE, 32):
    for oy in range(0, ZY1 - ZY0 + 1, 32):
        for oz in range(0, ZONE, 32):
            ex, ey, ez = min(ox + 31, ZONE - 1), min(oy + 31, ZY1 - ZY0), min(oz + 31, ZONE - 1)
            lignes.append(f'$execute in {DIM} positioned $(x1) {ZY0} $(z1) unless blocks ~{ox} ~{oy} ~{oz} ~{ex} ~{ey} ~{ez} {REF[0]} {REF[1]} {REF[2]} all run scoreboard players set #occupe {SB} 1')
w('generer/verifier_m', '\n'.join(lignes))
w('generer/charge_m', '\n'.join(f'$execute in {DIM} unless loaded $({a}) {ZY0} $({b}) run scoreboard players set #charge {SB} 0'
                                 for a in ('x1', 'x2') for b in ('z1', 'z2')))
w('generer/verifier', f'''
# zone pas encore chargee : on reessaie un peu plus tard (sinon la comparaison echouerait en silence)
scoreboard players set #charge {SB} 1
function {P('generer/charge_m')} with storage sakuflemon:iles s
execute in {DIM} unless loaded {REF[0]} {REF[1]} {REF[2]} run scoreboard players set #charge {SB} 0
execute if score #charge {SB} matches 0 run return run schedule function {P('generer/verifier')} 20t
scoreboard players set #occupe {SB} 0
function {P('generer/verifier_m')} with storage sakuflemon:iles s
execute if score #occupe {SB} matches 1 run return run function {P('generer/slot_pris')}
function {P('generer/poser')}
''')
w('generer/slot_pris', f'''
# quelque chose est deja construit ici : emplacement bloque, on essaie le suivant
data modify storage sakuflemon:iles s.etat set value 2
function {P('generer/marquer_m')} with storage sakuflemon:iles s
function {P('generer/liberer_m')} with storage sakuflemon:iles s
function {P('slots/choisir')}
execute if score #choix {SB} matches 0 run return run function {P('generer/echec')}
function {P('generer/charger')}
''')
w('generer/echec', f'''
scoreboard players operation #prix {SB} = #achat_prix {SB}
execute as @a[tag=sakuflemon.ile_acheteur] run function {P('acheter/complet')}
tag @a remove sakuflemon.ile_acheteur
scoreboard players set #en_cours {SB} 0
''')
w('generer/poser', f'''
execute store result storage sakuflemon:iles p.v int 1 run random value 1..{VARIANTES}
''' + '\n'.join(
    f'execute if score #achat_taille {SB} matches {tid} run data modify storage sakuflemon:iles p.c set from storage sakuflemon:iles s.t{tid}\n'
    f'execute if score #achat_taille {SB} matches {tid} run data modify storage sakuflemon:iles p.c.nom set value "{nom}"'
    for tid, nom, *_ in TIERS) + f'''
data modify storage sakuflemon:iles p.c.v set from storage sakuflemon:iles p.v
function {P('generer/poser_m')} with storage sakuflemon:iles p.c
data modify storage sakuflemon:iles s.etat set value 1
function {P('generer/marquer_m')} with storage sakuflemon:iles s
execute as @a[tag=sakuflemon.ile_acheteur] run function {P('generer/donner')}
function {P('generer/liberer_m')} with storage sakuflemon:iles s
scoreboard players set #en_cours {SB} 0
''')
w('generer/poser_m', f'$execute in {DIM} run place template {NS}:$(nom)_$(v) $(x) $(y) $(z)')
w('generer/donner', f'''
scoreboard players operation @s sakuflemon.ile = #choix {SB}
scoreboard players operation @s sakuflemon.ile_taille = #achat_taille {SB}
tag @s remove sakuflemon.ile_acheteur
function {P('aller')}
title @s title {{"text":"Ton île est née !","color":"aqua","bold":true}}
title @s subtitle {{"text":"Tu peux construire dans toute sa zone","color":"gray"}}
playsound minecraft:ui.toast.challenge_complete master @s
tellraw @s ["",{{"text":"✦ ","color":"aqua"}},{{"text":"Ton île n°","color":"gray"}},{{"score":{{"name":"@s","objective":"sakuflemon.ile"}},"color":"white"}},{{"text":" t'attend. Reviens-y avec ","color":"gray"}},{{"text":"/iles","color":"yellow"}},{{"text":" → Mon île.","color":"gray"}}]
''')

w('aller', f'''
execute unless score @s sakuflemon.ile matches 1.. run return run tellraw @s {{"text":"Tu n'as pas encore d'île. Achète-en une dans /iles !","color":"red"}}
scoreboard players operation #i {SB} = @s sakuflemon.ile
scoreboard players remove #i {SB} 1
execute store result storage sakuflemon:iles a.i int 1 run scoreboard players get #i {SB}
function {P('aller_m')} with storage sakuflemon:iles a
function {P('aller_tp')} with storage sakuflemon:iles t
''')
w('aller_m', '$data modify storage sakuflemon:iles t set from storage sakuflemon:iles slots[$(i)]')
w('aller_tp', f'$execute in {DIM} run tp @s $(tx) {TOP+1} $(tz)')

# admin
w('admin/bloquer', f'''
# /function {P('admin/bloquer')} {{n:5}} : reserve l'emplacement 5 (construction a toi)
$scoreboard players set #s$(n) {SB} 2
$tellraw @s {{"text":"Emplacement $(n) bloqué.","color":"yellow"}}
''')
w('admin/liberer', f'''
# /function {P('admin/liberer')} {{n:5}} : rend l'emplacement 5 disponible (les blocs restent : il sera re-verifie)
$scoreboard players reset #s$(n) {SB}
$tellraw @s {{"text":"Emplacement $(n) libéré.","color":"yellow"}}
''')
w('admin/retirer', f'''
# /execute as <joueur> run function {P('admin/retirer')} : le joueur perd son ile (l'emplacement reste occupe)
scoreboard players reset @s sakuflemon.ile
scoreboard players reset @s sakuflemon.ile_taille
tellraw @s {{"text":"Ton île t'a été retirée par un admin.","color":"red"}}
''')
w('admin/voir', f'''
# /function {P('admin/voir')} {{n:5}} : te teleporte au centre de l'emplacement 5
$scoreboard players set #i {SB} $(n)
scoreboard players remove #i {SB} 1
execute store result storage sakuflemon:iles a.i int 1 run scoreboard players get #i {SB}
function {P('aller_m')} with storage sakuflemon:iles a
function {P('aller_tp')} with storage sakuflemon:iles t
''')

# ---------------------------------------------------------------- menu SkiesGUIs
def carte(cle, icone, slots_icone, slots_zone, nom, lore, actions, req=None):
    base = {'name': nom, 'lore': lore, 'click_actions': actions}
    if req: base['click_requirements'] = req
    return {cle: dict(item=icone, slots=slots_icone, **base),
            cle + '_zone': dict(item='minecraft:structure_void', custom_model_data=7020, slots=slots_zone, **base)}
def achat(tid, nom, r, prix):
    fr = f'{prix:,}'.replace(',', ' ')
    req = {'requirements': {'argent': {'type': 'CURRENCY', 'currency': '', 'amount': prix, 'comparison': '>='}},
           'deny_actions': {'msg': {'type': 'MESSAGE', 'message': [f'<red>Il te faut {fr} CobbleDollars.']},
                            'son': {'type': 'PLAYSOUND', 'sound': 'minecraft:block.note_block.bass'}}}
    act = {'payer': {'type': 'CURRENCY_WITHDRAW', 'currency': '', 'amount': prix},
           'fermer': {'type': 'CLOSE_GUI'},
           'creer': {'type': 'COMMAND_CONSOLE', 'commands': [f'execute as %player% run function {NS}:acheter/{nom}']}}
    lore = [f'<gray>Une île flottante de <white>~{2*r} blocs</white> de large', '<gray>autour d\'Incarnam, rien qu\'à toi.',
            '<gray>Tu y es en <green>Survie</green> : construis librement', '<gray>dans toute sa zone (96×96).', '',
            '<gray>Une seule île par joueur.', f'<gray>Prix : <gold>{fr} CobbleDollars', '<yellow>▶ Clic pour acheter']
    return lore, act, req
items = {}
pos = {1: ([0], [1, 2, 3, 9, 10, 11, 12]), 2: ([5], [6, 7, 8, 14, 15, 16, 17]), 3: ([18], [19, 20, 21, 27, 28, 29, 30])}
icones = {1: 'minecraft:oak_sapling', 2: 'minecraft:grass_block', 3: 'minecraft:flowering_azalea'}
couleurs = {1: 'aqua', 2: 'green', 3: 'gold'}
for tid, nom, r, prix, _ in TIERS:
    lore, act, req = achat(tid, nom, r, prix)
    items.update(carte(nom, icones[tid], *pos[tid], f'<{couleurs[tid]}><b>{nom.capitalize()} île', lore, act, req))
items.update(carte('mon_ile', 'minecraft:ender_pearl', [23], [24, 25, 26, 32, 33, 34, 35], '<blue><b>Mon île',
                   ['<gray>Te téléporte au centre de ton île.'],
                   {'fermer': {'type': 'CLOSE_GUI'},
                    'tp': {'type': 'COMMAND_CONSOLE', 'commands': [f'execute as %player% run function {NS}:aller']}}))
items.update(carte('menu', 'minecraft:compass', [36], [37, 38], '<white><b>Menu', ['<gray>Retour au menu principal.'],
                   {'ouvrir': {'type': 'OPEN_GUI', 'id': 'menu'}}))
items['info'] = {'item': 'minecraft:book', 'slots': [42], 'name': '<yellow><b>Comment ça marche ?',
                 'lore': ['<gray>Chaque île apparaît sur un emplacement', '<gray>libre autour d\'Incarnam, sans jamais',
                          '<gray>toucher Skyloft ni une autre île.', '', '<gray>Sur ta zone : <green>Survie</green>.',
                          '<gray>Ailleurs à Incarnam : Aventure.', '<gray>Si tu tombes, retour sur la place.']}
gui = {'title': '<white><font:sakuflemon:gui></font>', 'size': 5, 'alias_commands': ['iles', 'ile'],
       'open_actions': {'son': {'type': 'PLAYSOUND', 'sound': 'cobblemon:pc.on'}},
       'close_actions': {'son': {'type': 'PLAYSOUND', 'sound': 'cobblemon:pc.off'}}, 'items': items}
with open(os.path.join(REPO, 'serveur/skiesguis/guis/iles.json'), 'w', encoding='utf-8') as f:
    json.dump(gui, f, ensure_ascii=False, indent=2)

# ---------------------------------------------------------------- plan
sc = 0.5; minx = min(e['x1'] for e in liste) - 40; minz = min(e['z1'] for e in liste) - 40
maxx = max(e['x2'] for e in liste) + 40; maxz = max(e['z2'] for e in liste) + 40
img = Image.new('RGB', (int((maxx - minx) * sc), int((maxz - minz) * sc)), (14, 22, 44))
d = ImageDraw.Draw(img)
T = lambda x, z: ((x - minx) * sc, (z - minz) * sc)
x1, z1, x2, z2 = SKYLOFT
d.rectangle([*T(x1, z1), *T(x2, z2)], fill=(60, 130, 90)); d.text(T(-40, 20), 'SKYLOFT', fill='white')
for e in liste:
    d.rectangle([*T(e['x1'], e['z1']), *T(e['x2'], e['z2'])], outline=(90, 200, 245))
    d.text(T(e['x1'] + 6, e['z1'] + 6), str(e['n']), fill=(255, 220, 110))
img.save(PLAN)
if len(sys.argv) > 3:   # apercu isometrique des 3 tailles
    COL = {'grass_block': (95, 160, 60), 'dirt': (120, 85, 55), 'water': (60, 110, 220), 'clay': (150, 155, 170),
           'hanging_roots': (140, 100, 70), 'short_grass': (110, 180, 70)}
    vues = []
    for tid, nom, r, prix, arbres in TIERS:
        (W, H, _), bl, ytop, rmax = ile(r, arbres, tid * 100 + 1)
        k = 3; im = Image.new('RGB', ((2 * W + 4) * k, (W + H + 4) * k), (14, 22, 44)); dr = ImageDraw.Draw(im)
        for (x, y, z), st in sorted(bl.items(), key=lambda t: (t[0][0] + t[0][2], t[0][1])):
            n = st.split(':')[1].split('[')[0]
            c = COL.get(n, (130, 130, 135) if 'stone' in n or n in ('andesite', 'tuff', 'cobblestone') else
                        (70, 140, 60) if 'leaves' in n else (110, 80, 50) if 'log' in n else (230, 200, 90))
            if 'cherry_leaves' in st: c = (240, 170, 200)
            px = (x - z + W) * k; py = ((x + z) / 2 + (H - y)) * k
            dr.rectangle([px, py, px + 2 * k - 1, py + k * 1.5], fill=c)
        vues.append(im)
    tot = Image.new('RGB', (sum(v.width for v in vues), max(v.height for v in vues)), (14, 22, 44)); x = 0
    for v in vues: tot.paste(v, (x, tot.height - v.height)); x += v.width
    tot.save(sys.argv[3])
print(len(liste), 'emplacements ; tailles', {t: (2 * dims[t][0] + 1) for t in dims})
