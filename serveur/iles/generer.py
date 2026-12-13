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
CELL, ZONE = 112, 110     # pas de la grille / zone constructible du proprietaire (110 : annexes comprises)
ZONE_SLOTS = 96           # NE PAS CHANGER : sert a calculer la liste (et donc les numeros) des emplacements
ZY0, ZY1 = 60, 170        # hauteur de la zone constructible
SKYLOFT = (-253, -196, 237, 258)   # emprise de Skyloft (x1,z1,x2,z2)
MARGE = 24
REF = (20000, 250, 20000) # zone de vide de reference (forceload) pour la verification
MAX_SLOTS = 64
TIERS = [  # (id, nom, rayon, prix, arbres)
    (1, 'petite', 8, 15000, 1),
    (2, 'moyenne', 15, 60000, 3),
    (3, 'grande', 18, 200000, 6),
]
VARIANTES = 3
MAX_ILES = 5       # iles possedees par joueur
MAX_MEMBRES = 8    # joueurs par ile (proprietaire compris)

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
            ax1, az1, ax2, az2 = cx - ZONE_SLOTS // 2, cz - ZONE_SLOTS // 2, cx + ZONE_SLOTS // 2 - 1, cz + ZONE_SLOTS // 2 - 1
            if ax2 >= x1 - MARGE and ax1 <= x2 + MARGE and az2 >= z1 - MARGE and az1 <= z2 + MARGE: continue
            dx = max(x1 - cx, 0, cx - x2); dz = max(z1 - cz, 0, cz - z2)
            out.append((math.hypot(dx, dz), math.atan2(cz - cz0, cx - cx0), cx, cz))
    out.sort()
    return [(cx, cz) for _, _, cx, cz in out[:MAX_SLOTS]]

# ---------------------------------------------------------------- ecriture
def w(rel, txt):
    p = os.path.join(DP, 'data', NS, 'function', rel + '.mcfunction')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    # une ligne macro ($) sans $(...) est refusee par Minecraft
    txt = '\n'.join(l[1:] if l.startswith('$') and '$(' not in l else l for l in txt.strip().split('\n'))
    with open(p, 'w', encoding='utf-8') as f: f.write(txt + '\n')
def wj(rel, obj):
    p = os.path.join(DP, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: json.dump(obj, f, ensure_ascii=False, indent=2)

shutil.rmtree(DP, ignore_errors=True)
wj('pack.mcmeta', {'pack': {'pack_format': 48, 'description': 'Sakuflemon : iles volantes a acheter'}})
wj('data/minecraft/tags/function/load.json', {'values': [f'{NS}:load']})
wj('data/minecraft/tags/function/tick.json', {'values': [f'{NS}:tick']})

# structures : iles de serveur/iles/iles.json, sinon iles generees
# Chaque variante = fonctions poser/<f>, arrivee/<f> (detecte la rotation -> #rot) et aller/<f>, avec un point
# d'ancrage (x,y,z) par emplacement.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schem
CONF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'iles.json')
conf = json.load(open(CONF, encoding='utf-8')) if os.path.exists(CONF) else {}
LSI = 'lostskyislands'
SB_ = 'sakuflemon.iles'
variantes = {}   # tid -> [(f, type, W, L, dy_ancre)] ; type 'lsi' : ancre = centre de l'emplacement, sinon coin
os.makedirs(os.path.join(DP, 'data', NS, 'structure'), exist_ok=True)
def rotations(ax, az):   # position du bloc local (ax, az) pour les 4 rotations autour de l'ancre
    return [(ax, az), (-az, ax), (-ax, -az), (az, -ax)]
for tid, nom, r, prix, arbres in TIERS:
    variantes[tid] = []
    sources = conf.get(nom) or [None] * VARIANTES
    for v, src in enumerate(sources, 1):
        f = f'{nom}_{v}'
        if src is not None and 'lsi' in src:
            # ile Lost Sky Islands posee comme structure jigsaw (decors, coffres, ruines generes) ; rotation aleatoire
            W, H, L = src['taille']; ax, ay, az = src['arrivee']
            ys = TOP - ay
            m = max(W, L)
            assert m <= ZONE // 2 and ys >= ZY0 and ys + H + 1 <= ZY1, (f, src)
            wj(f'data/{NS}/worldgen/template_pool/{f}.json', {'fallback': 'minecraft:empty', 'elements': [{'weight': 1, 'element': {
                'element_type': 'minecraft:single_pool_element', 'location': f'{LSI}:plain/island/{src["lsi"]}',
                'processors': 'minecraft:empty', 'projection': 'rigid'}}]})
            wj(f'data/{NS}/worldgen/structure/{f}.json', {'type': 'minecraft:jigsaw', 'biomes': 'minecraft:the_void',
                'step': 'surface_structures', 'spawn_overrides': {}, 'terrain_adaptation': 'none',
                'start_pool': f'{NS}:{f}', 'size': 3, 'start_height': {'absolute': ys}, 'max_distance_from_center': 80,
                'use_expansion_hack': False})
            w(f'poser/{f}', f'$execute in {DIM} positioned $(x) $(y) $(z) run place structure {NS}:{f} ~ ~ ~')
            cands = [(dx, ay, dz) for dx, dz in rotations(ax, az)]
            variantes[tid].append((f, 'lsi', W, L, ys))
        else:
            if src is None:
                size, blocs, ytop, rmax = ile(r, arbres, tid * 100 + v)
                arr = (rmax, ytop, rmax)
            else:
                blocs = schem.lire(os.path.join(os.path.dirname(CONF), src['fichier']))
                retirer = src.get('retirer', [])
                blocs = {k: b for k, b in blocs.items() if not any(b.startswith(x) for x in retirer)}
                blocs, size = schem.recadrer(blocs)
                arr = tuple(src['arrivee']) if 'arrivee' in src else schem.point_arrivee(blocs, size)
            W, H, L = size
            assert W <= ZONE and L <= ZONE and TOP - arr[1] >= ZY0 and TOP - arr[1] + H - 1 <= ZY1, (f, size, arr)
            ecrire_structure(os.path.join(DP, 'data', NS, 'structure', f'{f}.nbt'), size, blocs)
            w(f'poser/{f}', f'$execute in {DIM} positioned $(x) $(y) $(z) run place template {NS}:{f} ~ ~ ~')
            cands = [(arr[0], arr[1], arr[2])]
            variantes[tid].append((f, 'tpl', W, L, TOP - arr[1]))
        # arrivee : premiere rotation dont la colonne d'arrivee contient un bloc (tolerance +-1 en hauteur)
        lignes = [f'scoreboard players set #rot {SB_} 0']
        for i, (dx, dy, dz) in enumerate(cands):
            for e in (-1, 0, 1):
                lignes.append(f'$execute in {DIM} positioned $(x) $(y) $(z) unless block ~{dx} ~{dy + e} ~{dz} minecraft:air run return run scoreboard players set #rot {SB_} {i}')
        w(f'arrivee/{f}', '\n'.join(lignes))
        w(f'aller/{f}', '\n'.join(
            f'$execute if score #rot {SB_} matches {i} in {DIM} positioned $(x) $(y) $(z) run tp @s ~{dx + 0.5} ~{dy + 2} ~{dz + 0.5}'
            for i, (dx, dy, dz) in enumerate(cands)))

if any(isinstance(vs, list) and any('lsi' in (x or {}) for x in vs) for vs in conf.values()):
    # Lost Sky Islands installe tel quel a cote : on coupe ses ponts vers d'autres iles et sa generation naturelle
    for pool in ('plain/island_connector_small', 'plain/island_connector_medium_or_small'):
        wj(f'data/{LSI}/worldgen/template_pool/{pool}.json', {'fallback': 'minecraft:empty', 'elements': []})
    wj(f'data/{LSI}/tags/worldgen/biome/has_structure/sky_islands_plain.json', {'replace': True, 'values': []})

S = slots()
P = lambda n: f'{NS}:{n}'
SB = 'sakuflemon.iles'
NOMS = {tid: nom for tid, nom, *_ in TIERS}
liste = []
for n, (cx, cz) in enumerate(S, 1):
    e = {'n': n, 'cx': cx, 'cz': cz, 'x1': cx - ZONE // 2, 'z1': cz - ZONE // 2, 'x2': cx + ZONE // 2 - 1, 'z2': cz + ZONE // 2 - 1,
         'tx': f'{cx}.5', 'tz': f'{cz}.5'}
    for tid, vs in variantes.items():
        e[f't{tid}'] = []
        for f, typ, W, L, y in vs:
            x0, z0 = (cx, cz) if typ == 'lsi' else (cx - W // 2, cz - L // 2)
            e[f't{tid}'].append({'x': x0, 'y': y, 'z': z0, 'f': f})
    liste.append(e)
NS_ = range(1, len(S) + 1)
def snbt(o):
    if isinstance(o, dict): return '{' + ','.join(f'{k}:{snbt(v)}' for k, v in o.items()) + '}'
    if isinstance(o, list): return '[' + ','.join(snbt(v) for v in o) + ']'
    if isinstance(o, str): return '"' + o + '"'
    return str(o)
def msg(t, c='gray'): return '["",{"text":"✦ ","color":"aqua"},{"text":"' + t + '","color":"' + c + '"}]'
def err(t): return '{"text":"' + t + '","color":"red"}'
TRIGGERS = ['aller', 'inviter', 'accepter', 'expulser', 'rejoindre', 'visiter', 'voter', 'biome', 'placer']

# Donnees par joueur : tags sakuflemon.ile.N (membre, proprietaire compris) et sakuflemon.proprio.N,
# score sakuflemon.ile_nb (iles possedees), sakuflemon.ile_ici (ile ou il se trouve), sakuflemon.ig_N (version de l'ile N).
# Donnees par ile N (faux joueurs de sakuflemon.iles) : #sN 1=occupee 2=bloquee, #tN taille, #mN membres, #oN ouverte.
w('load', f'''
scoreboard objectives add {SB} dummy
scoreboard objectives add sakuflemon.id dummy
scoreboard objectives add sakuflemon.ile_nb dummy
scoreboard objectives add sakuflemon.ile_ici dummy
scoreboard objectives add sakuflemon.ile_gere dummy
scoreboard objectives add sakuflemon.ile_invit dummy
scoreboard objectives add sakuflemon.ile_avant dummy
scoreboard objectives add sakuflemon.ile_visite dummy
scoreboard objectives add sakuflemon.ile_vote dummy
scoreboard objectives add sakuflemon.ile_slot dummy
scoreboard objectives add sakuflemon.gen_niv dummy
scoreboard objectives add sakuflemon.gen_t dummy
scoreboard objectives add sakuflemon.ile_visites dummy
scoreboard objectives add sakuflemon.ile_ptaille dummy
scoreboard objectives add sakuflemon.ile_pprix dummy
scoreboard objectives add sakuflemon.ile_pslot dummy
scoreboard objectives add sakuflemon.ile_pocc dummy
''' + '\n'.join(f'scoreboard objectives add sakuflemon.ile_{t} trigger' for t in TRIGGERS) + '\n'
  + '\n'.join(f'scoreboard objectives add sakuflemon.ig_{n} dummy\n'
              f'execute unless score #g sakuflemon.ig_{n} matches -2147483648.. run scoreboard players set #g sakuflemon.ig_{n} 0' for n in NS_) + f'''
# emplacements (centre = tx/tz, zone constructible x1..x2 z1..z2, y {ZY0}..{ZY1}, coin de chaque taille t1..t3)
data modify storage sakuflemon:iles slots set value {snbt(liste)}
# zone de vide de reference pour verifier qu'un emplacement est libre
execute in {DIM} run forceload add {REF[0]} {REF[2]} {REF[0]+31} {REF[2]+31}
scoreboard players set #en_cours {SB} 0
scoreboard players set #dg_en_cours {SB} 0
tag @a remove sakuflemon.ile_acheteur
function {P('abandon/jour')}
''' + '\n'.join(f'execute if score #s{n} {SB} matches 1 unless score #vu{n} {SB} matches 0.. run scoreboard players operation #vu{n} {SB} = #jour {SB}' for n in NS_) + '''
''')

# ================================================================ vol sur son ile (mod Essential Commands)
# appele depuis tick SANS 'as' : source = serveur (niveau 2), pas la permission LuckPerms du joueur
# macro : la commande du mod n'est lue qu'a l'execution (si le mod manque, le reste du datapack charge quand meme)
w('vol/fly_m', '$fly @a[tag=$(cible),limit=1] $(etat)')
w('vol/donner', '''function sakuflemon_iles:vol/fly_m {cible:"sakuflemon.vol_cible",etat:"true"}
tag @a[tag=sakuflemon.vol_cible] add sakuflemon.vol
tag @a remove sakuflemon.vol_cible''')
w('vol/retirer', '''function sakuflemon_iles:vol/fly_m {cible:"sakuflemon.vol_fin",etat:"false"}
effect give @a[tag=sakuflemon.vol_fin] minecraft:slow_falling 10 0 true
tag @a[tag=sakuflemon.vol_fin] remove sakuflemon.vol
tag @a remove sakuflemon.vol_fin''')

w('tick', f'''
execute as @a unless score @s sakuflemon.id matches 1.. run function {P('joueur/nouvel_id')}
''' + '\n'.join(f'scoreboard players enable @a sakuflemon.ile_{t}' for t in TRIGGERS) + '\n'
  + '\n'.join(f'execute as @a[scores={{sakuflemon.ile_{t}=1..}}] run function {P("trigger/"+t)}' for t in TRIGGERS) + f'''
# zone de l'ile ou se trouve le joueur (s'il en est membre) -> Survie
tag @a remove sakuflemon.sur_mon_ile
scoreboard players set @a sakuflemon.ile_ici 0
execute as @a[tag=sakuflemon.a_une_ile] at @s if dimension {DIM} run function {P('zone/tester')}
tag @a[scores={{sakuflemon.ile_ici=1..}}] add sakuflemon.sur_mon_ile
execute as @a[gamemode=adventure,tag=sakuflemon.sur_mon_ile] run gamemode survival @s
# mode placement d'une ile achetee : vol (Essential Commands /fly), annule hors d'Incarnam
execute as @a[tag=sakuflemon.placement] at @s unless dimension {DIM} run function {P('placement/annuler')} {{raison:"Placement annulé (tu as quitté Incarnam)."}}
execute as @a[tag=sakuflemon.placement] at @s run function {P('placement/afficher')}
execute if score #horloge {SB} matches 50 run tag @a[tag=sakuflemon.placement] remove sakuflemon.vol
tag @a[tag=sakuflemon.placement,tag=!sakuflemon.vol,limit=1] add sakuflemon.vol_cible
execute if entity @a[tag=sakuflemon.vol_cible] run function {P('vol/donner')}
tag @a[tag=sakuflemon.vol,tag=!sakuflemon.placement,limit=1] add sakuflemon.vol_fin
execute if entity @a[tag=sakuflemon.vol_fin] run function {P('vol/retirer')}
# titre a l'arrivee sur une ile (nom choisi par le proprietaire)
execute as @a[scores={{sakuflemon.ile_ici=1..}}] unless score @s sakuflemon.ile_ici = @s sakuflemon.ile_avant run function {P('nom/annonce')}
execute as @a run scoreboard players operation @s sakuflemon.ile_avant = @s sakuflemon.ile_ici
# visiteurs (spectateur) : restent dans la zone de l'ile visitee
execute as @a[tag=sakuflemon.visiteur] at @s run function {P('visite/garder')}
# generateurs (minerai / arbre) : horloge de 5 s, intervalle selon le niveau du generateur
scoreboard players add #gen {SB} 1
execute if score #gen {SB} matches 100.. as @e[type=minecraft:marker,tag=sakuflemon.generateur] at @s run function {P('bonus/gen_tic')}
execute if score #gen {SB} matches 100.. as @e[type=minecraft:marker,tag=sakuflemon.gen_arbre] at @s run function {P('bonus/arbre_tic')}
execute if score #gen {SB} matches 100.. run scoreboard players set #gen {SB} 0
# toutes les 5 s : retire les joueurs des iles supprimees par un admin
scoreboard players add #horloge {SB} 1
execute if score #horloge {SB} matches 100.. as @a[tag=sakuflemon.a_une_ile] run function {P('joueur/verifier')}
execute if score #horloge {SB} matches 100.. run function {P('abandon/jour')}
execute if score #horloge {SB} matches 100.. as @a[tag=sakuflemon.a_une_ile] run function {P('abandon/vu')}
# dirigeable : une chance sur deux toutes les 30 min
scoreboard players add #ciel {SB} 1
execute if score #ciel {SB} matches 36000.. run function {P('dirigeable/peut_etre')}
execute if score #horloge {SB} matches 100.. run scoreboard players set #horloge {SB} 0
''')
w('joueur/nouvel_id', f'''
scoreboard players add #id {SB} 1
scoreboard players operation @s sakuflemon.id = #id {SB}
''')
w('zone/tester', '\n'.join(
    f'execute if entity @s[tag=sakuflemon.ile.{e["n"]},x={e["x1"]},y={ZY0},z={e["z1"]},dx={ZONE-1},dy={ZY1-ZY0},dz={ZONE-1}] run return run scoreboard players set @s sakuflemon.ile_ici {e["n"]}'
    for e in liste))
w('joueur/verifier', f'tag @s remove sakuflemon.a_une_ile\n' + '\n'.join(
    f'execute if entity @s[tag=sakuflemon.ile.{n}] unless score @s sakuflemon.ig_{n} = #g sakuflemon.ig_{n} run function {P("joueur/perdre")} {{n:{n}}}\n'
    f'execute if entity @s[tag=sakuflemon.ile.{n}] run tag @s add sakuflemon.a_une_ile' for n in NS_))
# retirer le joueur (@s) de l'ile n
w('joueur/perdre', f'''
$execute if entity @s[tag=sakuflemon.proprio.$(n)] run scoreboard players remove @s sakuflemon.ile_nb 1
$tag @s remove sakuflemon.proprio.$(n)
$tag @s remove sakuflemon.ile.$(n)
$tellraw @s {err("Tu ne fais plus partie de l'île n°$(n).")}
''')
# ajouter le joueur (@s) a l'ile n
w('joueur/rejoindre', f'''
$tag @s add sakuflemon.ile.$(n)
tag @s add sakuflemon.a_une_ile
$scoreboard players operation @s sakuflemon.ig_$(n) = #g sakuflemon.ig_$(n)
$scoreboard players add #m$(n) {SB} 1
$tellraw @s {msg("Bienvenue sur l'île n°$(n) ! Tu peux y construire. /iles → Mes îles pour y aller.")}
$execute if score #m$(n) {SB} matches 2.. as @a[tag=sakuflemon.proprio.$(n)] run advancement grant @s only {NS}:quetes/accueil
$execute if score #m$(n) {SB} matches 3.. as @a[tag=sakuflemon.proprio.$(n)] run advancement grant @s only {NS}:quetes/tribu
playsound minecraft:entity.player.levelup master @s
''')
w('joueur/quitter', f'''
$scoreboard players remove #m$(n) {SB} 1
$function {P('joueur/perdre')} {{n:$(n)}}
''')

# ---- choix d'un emplacement libre
w('slots/choisir', f'scoreboard players set #choix {SB} 0\n' + '\n'.join(
    f'execute if score #choix {SB} matches 0 unless score #s{n} {SB} matches 1.. run scoreboard players set #choix {SB} {n}' for n in NS_))
# charge dans storage s l'emplacement #n
w('slots/lire', f'''
scoreboard players operation #i {SB} = #n {SB}
scoreboard players remove #i {SB} 1
execute store result storage sakuflemon:iles c.i int 1 run scoreboard players get #i {SB}
function {P('slots/lire_m')} with storage sakuflemon:iles c
''')
w('slots/lire_m', '$data modify storage sakuflemon:iles s set from storage sakuflemon:iles slots[$(i)]')

# ---- achat
for tid, nom, r, prix, arbres in TIERS:
    w(f'acheter/{nom}', f'''
# Appele par le menu /iles : execute as <joueur> run function {P('acheter/'+nom)} (apres paiement de {prix})
scoreboard players set #taille {SB} {tid}
scoreboard players set #prix {SB} {prix}
function {P('acheter/commun')}
''')
w('acheter/commun', f'''
execute if score @s sakuflemon.ile_nb matches {MAX_ILES}.. run return run function {P('acheter/refus')} {{raison:"Tu possèdes déjà {MAX_ILES} îles, c'est le maximum."}}
execute if entity @s[tag=sakuflemon.placement] run return run function {P('acheter/refus')} {{raison:"Tu es déjà en train de placer une île."}}
function {P('slots/choisir')}
execute if score #choix {SB} matches 0 run return run function {P('acheter/refus')} {{raison:"Plus aucun emplacement libre autour d'Incarnam, préviens un admin."}}
# mode placement : le joueur vole jusqu'a l'emplacement libre de son choix puis clique [Poser ici]
scoreboard players operation @s sakuflemon.ile_ptaille = #taille {SB}
scoreboard players operation @s sakuflemon.ile_pprix = #prix {SB}
tag @s add sakuflemon.placement
scoreboard players operation #n {SB} = #choix {SB}
function {P('slots/lire')}
function {P('placement/tp_m')} with storage sakuflemon:iles s
playsound minecraft:block.beacon.activate master @s
tellraw @s {msg("Mode placement : le vol est activé. Survole l'emplacement libre de ton choix autour d'Incarnam (colonne de lumière = centre de l'île), puis :","aqua")}
tellraw @s ["",{{"text":"   [✔ Poser ici]","color":"green","bold":true,"clickEvent":{{"action":"run_command","value":"/trigger sakuflemon.ile_placer set 1"}},"hoverEvent":{{"action":"show_text","contents":"Créer l'île sur l'emplacement survolé"}}}},{{"text":"   [✖ Annuler]","color":"red","clickEvent":{{"action":"run_command","value":"/trigger sakuflemon.ile_placer set 2"}},"hoverEvent":{{"action":"show_text","contents":"Annuler et être remboursé"}}}}]
''')
w('placement/tp_m', f'$execute in {DIM} run tp @s $(cx) {TOP + 15} $(cz)')
# emplacement survole (cellule de {CELL}) + libre/occupe, colonne de particules au centre
w('placement/slot', f'scoreboard players set @s sakuflemon.ile_pslot 0\nscoreboard players set @s sakuflemon.ile_pocc 0\n' + '\n'.join(
    f'execute if entity @s[x={cx - CELL // 2},y=-64,z={cz - CELL // 2},dx={CELL - 1},dy=400,dz={CELL - 1}] run scoreboard players set @s sakuflemon.ile_pslot {n}\n'
    f'execute if score @s sakuflemon.ile_pslot matches {n} if score #s{n} {SB} matches 1.. run scoreboard players set @s sakuflemon.ile_pocc 1\n'
    f'execute if score @s sakuflemon.ile_pslot matches {n} run particle minecraft:end_rod {cx} {TOP} {cz} 0 6 0 0 15 force @s'
    for n, (cx, cz) in zip(NS_, S)))
w('placement/afficher', f'''
function {P('placement/slot')}
execute if score @s sakuflemon.ile_pslot matches 0 run return run title @s actionbar {{"text":"✈ Survole un emplacement autour d'Incarnam","color":"yellow"}}
execute if score @s sakuflemon.ile_pocc matches 1 run return run title @s actionbar ["",{{"text":"✖ Emplacement n°","color":"red"}},{{"score":{{"name":"@s","objective":"sakuflemon.ile_pslot"}},"color":"red"}},{{"text":" déjà pris","color":"red"}}]
title @s actionbar ["",{{"text":"✔ Emplacement n°","color":"green"}},{{"score":{{"name":"@s","objective":"sakuflemon.ile_pslot"}},"color":"green"}},{{"text":" libre : clique [Poser ici] dans le chat","color":"green"}}]
''')
w('trigger/placer', f'''
scoreboard players operation #pv {SB} = @s sakuflemon.ile_placer
scoreboard players set @s sakuflemon.ile_placer 0
execute unless entity @s[tag=sakuflemon.placement] run return run tellraw @s {err("Tu n'es pas en train de placer une île.")}
execute if score #pv {SB} matches 2 run return run function {P('placement/annuler')} {{raison:"Placement annulé."}}
function {P('placement/slot')}
execute if score @s sakuflemon.ile_pslot matches 0 run return run tellraw @s {err("Survole d'abord un emplacement autour d'Incarnam.")}
execute if score @s sakuflemon.ile_pocc matches 1 run return run tellraw @s {err("Cet emplacement est déjà pris, choisis-en un autre.")}
execute if score #en_cours {SB} matches 1 run return run tellraw @s {err("Une autre île est en train de naître, réessaie dans quelques secondes.")}
scoreboard players operation #taille {SB} = @s sakuflemon.ile_ptaille
scoreboard players operation #prix {SB} = @s sakuflemon.ile_pprix
scoreboard players operation #choix {SB} = @s sakuflemon.ile_pslot
tag @s remove sakuflemon.placement
function {P('acheter/lancer')}
''')
w('placement/annuler', f'''
tag @s remove sakuflemon.placement
execute store result storage sakuflemon:iles r.prix int 1 run scoreboard players get @s sakuflemon.ile_pprix
function {P('acheter/rembourser_m')} with storage sakuflemon:iles r
$tellraw @s {err("$(raison) Tu as été remboursé.")}
''')
w('acheter/lancer', f'''
scoreboard players set #en_cours {SB} 1
scoreboard players operation #achat_taille {SB} = #taille {SB}
scoreboard players operation #achat_prix {SB} = #prix {SB}
tag @s add sakuflemon.ile_acheteur
tellraw @s {msg("Les vents d'Incarnam façonnent ton île… (quelques secondes)")}
playsound minecraft:block.beacon.activate master @s
function {P('generer/charger')}
''')
w('acheter/refus', f'''
$tellraw @s {err("$(raison) Tu as été remboursé.")}
execute store result storage sakuflemon:iles r.prix int 1 run scoreboard players get #prix {SB}
function {P('acheter/rembourser_m')} with storage sakuflemon:iles r
''')
w('acheter/rembourser_m', '$cobbledollars give @s $(prix)')

# ---- generation
w('generer/charger', f'''
scoreboard players operation #n {SB} = #choix {SB}
function {P('slots/lire')}
function {P('generer/forceload_m')} with storage sakuflemon:iles s
schedule function {P('generer/verifier')} 40t
''')
w('generer/forceload_m', f'$execute in {DIM} run forceload add $(x1) $(z1) $(x2) $(z2)')
w('generer/liberer_m', f'$execute in {DIM} run forceload remove $(x1) $(z1) $(x2) $(z2)')
w('generer/marquer_m', f'$scoreboard players set #s$(n) {SB} $(etat)')
blocs32 = [(ox, oy, oz, min(ox + 31, ZONE - 1), min(oy + 31, ZY1 - ZY0), min(oz + 31, ZONE - 1))
           for ox in range(0, ZONE, 32) for oy in range(0, ZY1 - ZY0 + 1, 32) for oz in range(0, ZONE, 32)]
w('generer/verifier_m', '\n'.join(
    f'$execute in {DIM} positioned $(x1) {ZY0} $(z1) unless blocks ~{a} ~{b} ~{c} ~{d} ~{e} ~{f} {REF[0]} {REF[1]} {REF[2]} all run scoreboard players set #occupe {SB} 1'
    for a, b, c, d, e, f in blocs32))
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
execute as @a[tag=sakuflemon.ile_acheteur] run function {P('acheter/refus')} {{raison:"Plus aucun emplacement libre autour d'Incarnam, préviens un admin."}}
tag @a remove sakuflemon.ile_acheteur
scoreboard players set #en_cours {SB} 0
''')
w('generer/poser', f'''
''' + '\n'.join(
    f'execute if score #achat_taille {SB} matches {tid} store result storage sakuflemon:iles p.v int 1 run random value 0..{len(variantes[tid]) - 1}\n'
    f'execute if score #achat_taille {SB} matches {tid} run data modify storage sakuflemon:iles p.nom set value "{nom}"'
    for tid, nom, *_ in TIERS) + f'''
execute store result score #achat_v {SB} run data get storage sakuflemon:iles p.v
execute store result storage sakuflemon:iles p.t int 1 run scoreboard players get #achat_taille {SB}
function {P('generer/choisir_m')} with storage sakuflemon:iles p
function {P('generer/poser_m')} with storage sakuflemon:iles p.c
function {P('generer/arrivee_m')} with storage sakuflemon:iles p.c
function {P('generer/nettoyer_m')} with storage sakuflemon:iles s
data modify storage sakuflemon:iles s.b set value "minecraft:meadow"
function {P('biome/remplir_m')} with storage sakuflemon:iles s
data modify storage sakuflemon:iles s.etat set value 1
function {P('generer/marquer_m')} with storage sakuflemon:iles s
function {P('generer/donnees_m')} with storage sakuflemon:iles s
execute as @a[tag=sakuflemon.ile_acheteur] run function {P('generer/donner')} with storage sakuflemon:iles s
function {P('generer/liberer_m')} with storage sakuflemon:iles s
scoreboard players set #en_cours {SB} 0
''')
w('generer/choisir_m', '''$data modify storage sakuflemon:iles p.c set from storage sakuflemon:iles s.t$(t)[$(v)]
$data modify storage sakuflemon:iles p.c.nom set value "$(nom)"''')
w('generer/poser_m', f'$function {NS}:poser/$(f) {{x:$(x),y:$(y),z:$(z)}}')
w('generer/arrivee_m', f'$function {NS}:arrivee/$(f) {{x:$(x),y:$(y),z:$(z)}}')
w('generer/donnees_m', f'''
$scoreboard players operation #t$(n) {SB} = #achat_taille {SB}
$scoreboard players operation #v$(n) {SB} = #achat_v {SB}
$scoreboard players operation #r$(n) {SB} = #rot {SB}
$scoreboard players set #m$(n) {SB} 0
$scoreboard players set #o$(n) {SB} 0
$scoreboard players operation #vu$(n) {SB} = #jour {SB}
''')
w('generer/donner', f'''
tag @s remove sakuflemon.ile_acheteur
$tag @s add sakuflemon.proprio.$(n)
scoreboard players add @s sakuflemon.ile_nb 1
function {P('joueur/rejoindre')} with storage sakuflemon:iles s
$function {P('aller')} {{n:$(n)}}
title @s title {{"text":"Ton île est née !","color":"aqua","bold":true}}
title @s subtitle {{"text":"Tu peux construire dans toute sa zone","color":"gray"}}
playsound minecraft:ui.toast.challenge_complete master @s
advancement grant @s only {NS}:quetes/proprietaire
execute if score #achat_taille {SB} matches 3 run advancement grant @s only {NS}:quetes/magnat
''')

# ---- teleportation
w('aller', f'''
$execute unless entity @s[tag=sakuflemon.ile.$(n)] run return run tellraw @s {err("Tu n'es pas membre de l'île n°$(n).")}
$scoreboard players set #n {SB} $(n)
function {P('slots/lire')}
$execute store result storage sakuflemon:iles a.t int 1 run scoreboard players get #t$(n) {SB}
$execute store result storage sakuflemon:iles a.v int 1 run scoreboard players get #v$(n) {SB}
$scoreboard players operation #rot {SB} = #r$(n) {SB}
$execute if score #p$(n) {SB} matches 1 run return run function {P('arrivee_perso/aller')} {{n:$(n)}}
function {P('aller_m')} with storage sakuflemon:iles a
function {P('aller_f')} with storage sakuflemon:iles d
''')
w('aller_f', f'$function {NS}:aller/$(f) {{x:$(x),y:$(y),z:$(z)}}')
w('aller_m', '$data modify storage sakuflemon:iles d set from storage sakuflemon:iles s.t$(t)[$(v)]')
w('aller_tp', f'$execute in {DIM} run tp @s $(tx) {TOP+1} $(tz)')
w('menu/mes_iles', f'''
execute unless entity @s[tag=sakuflemon.a_une_ile] run return run tellraw @s {err("Tu n'as pas encore d'île. Achète-en une dans /iles !")}
tellraw @s {msg("Tes îles (clique pour y aller) :","aqua")}
''' + '\n'.join(
    f'execute if entity @s[tag=sakuflemon.ile.{n}] run tellraw @s ["",{{"text":" ▶ Île n°{n}","color":"yellow","clickEvent":{{"action":"run_command","value":"/trigger sakuflemon.ile_aller set {n}"}},"hoverEvent":{{"action":"show_text","contents":"Y aller"}}}},{{"text":" (","color":"dark_gray"}},{{"score":{{"name":"#m{n}","objective":"{SB}"}},"color":"gray"}},{{"text":" membres) ","color":"dark_gray"}},{{"nbt":"noms.i{n}","storage":"sakuflemon:iles","interpret":true}}]\n'
    f'execute if entity @s[tag=sakuflemon.proprio.{n}] run tellraw @s {{"text":"   ★ tu en es le propriétaire","color":"gold"}}'
    for n in NS_))
w('menu/ouvertes', f'''
tellraw @s {msg("Îles ouvertes à tous (clique pour rejoindre) :","aqua")}
scoreboard players set #vu {SB} 0
''' + '\n'.join(
    f'execute if score #o{n} {SB} matches 1 if score #s{n} {SB} matches 1 store success score #vu {SB} run tellraw @s ["",{{"text":" ▶ Île n°{n}","color":"green","clickEvent":{{"action":"run_command","value":"/trigger sakuflemon.ile_rejoindre set {n}"}},"hoverEvent":{{"action":"show_text","contents":"Rejoindre cette île"}}}},{{"text":" (","color":"dark_gray"}},{{"score":{{"name":"#m{n}","objective":"{SB}"}},"color":"gray"}},{{"text":"/{MAX_MEMBRES} membres) ","color":"dark_gray"}},{{"nbt":"noms.i{n}","storage":"sakuflemon:iles","interpret":true}},{{"text":" [Visiter]","color":"aqua","clickEvent":{{"action":"run_command","value":"/trigger sakuflemon.ile_visiter set {n}"}}}},{{"text":" [Voter ♥]","color":"light_purple","clickEvent":{{"action":"run_command","value":"/trigger sakuflemon.ile_voter set {n}"}}}}]'
    for n in NS_) + f'''
tellraw @s ["",{{"text":" ★ Classement de la semaine","color":"gold","clickEvent":{{"action":"run_command","value":"/trigger sakuflemon.ile_voter set -1"}}}}]
execute if score #vu {SB} matches 0 run tellraw @s {{"text":" Aucune île ouverte pour le moment.","color":"gray"}}
''')

# ---- triggers (clics dans le chat)
def lire_trigger(t):
    return (f'execute store result storage sakuflemon:iles q.n int 1 run scoreboard players get @s sakuflemon.ile_{t}\n'
            f'scoreboard players set @s sakuflemon.ile_{t} 0\n')
w('trigger/aller', lire_trigger('aller') + f'function {P("aller")} with storage sakuflemon:iles q')
w('trigger/rejoindre', lire_trigger('rejoindre') + f'function {P("trigger/rejoindre_m")} with storage sakuflemon:iles q')
w('trigger/rejoindre_m', f'''
$execute if entity @s[tag=sakuflemon.ile.$(n)] run return run tellraw @s {err("Tu es déjà membre de cette île.")}
$execute unless score #o$(n) {SB} matches 1 run return run tellraw @s {err("Cette île n'est pas ouverte.")}
$execute if score #m$(n) {SB} matches {MAX_MEMBRES}.. run return run tellraw @s {err("Cette île est complète ({MAX_MEMBRES} membres).")}
function {P('joueur/rejoindre')} with storage sakuflemon:iles q
''')
w('trigger/accepter', f'''
scoreboard players set @s sakuflemon.ile_accepter 0
execute unless score @s sakuflemon.ile_invit matches 1.. run return run tellraw @s {err("Tu n'as pas d'invitation en attente.")}
execute store result storage sakuflemon:iles q.n int 1 run scoreboard players get @s sakuflemon.ile_invit
scoreboard players reset @s sakuflemon.ile_invit
function {P('trigger/accepter_m')} with storage sakuflemon:iles q
''')
w('trigger/accepter_m', f'''
$execute if entity @s[tag=sakuflemon.ile.$(n)] run return run tellraw @s {err("Tu es déjà membre de cette île.")}
$execute unless score #s$(n) {SB} matches 1 run return run tellraw @s {err("Cette île n'existe plus.")}
$execute if score #m$(n) {SB} matches {MAX_MEMBRES}.. run return run tellraw @s {err("Cette île est complète ({MAX_MEMBRES} membres).")}
function {P('joueur/rejoindre')} with storage sakuflemon:iles q
''')
# inviter / expulser : le proprietaire a choisi un joueur (par son id) dans la liste
w('trigger/inviter', f'''
scoreboard players operation #cible {SB} = @s sakuflemon.ile_inviter
scoreboard players set @s sakuflemon.ile_inviter 0
execute store result storage sakuflemon:iles q.n int 1 run scoreboard players get @s sakuflemon.ile_gere
function {P('trigger/inviter_m')} with storage sakuflemon:iles q
''')
w('trigger/inviter_m', f'''
$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run tellraw @s {err("Tu n'es pas propriétaire de cette île.")}
tag @s add sakuflemon.ile_hote
$execute as @a if score @s sakuflemon.id = #cible {SB} run scoreboard players set @s sakuflemon.ile_invit $(n)
$execute as @a if score @s sakuflemon.id = #cible {SB} run tellraw @s ["",{{"text":"✦ ","color":"aqua"}},{{"selector":"@a[tag=sakuflemon.ile_hote]","color":"white"}},{{"text":" t'invite sur son île n°$(n). ","color":"gray"}},{{"text":"[Accepter]","color":"green","bold":true,"clickEvent":{{"action":"run_command","value":"/trigger sakuflemon.ile_accepter"}}}}]
$execute as @a if score @s sakuflemon.id = #cible {SB} run tellraw @a[tag=sakuflemon.ile_hote] ["",{{"text":"✦ Invitation envoyée à ","color":"gray"}},{{"selector":"@s","color":"white"}}]
tag @s remove sakuflemon.ile_hote
''')
w('trigger/expulser', f'''
scoreboard players operation #cible {SB} = @s sakuflemon.ile_expulser
scoreboard players set @s sakuflemon.ile_expulser 0
execute store result storage sakuflemon:iles q.n int 1 run scoreboard players get @s sakuflemon.ile_gere
function {P('trigger/expulser_m')} with storage sakuflemon:iles q
''')
w('trigger/expulser_m', f'''
$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run tellraw @s {err("Tu n'es pas propriétaire de cette île.")}
$execute as @a[tag=sakuflemon.ile.$(n),tag=!sakuflemon.proprio.$(n)] if score @s sakuflemon.id = #cible {SB} run function {P('joueur/quitter')} {{n:$(n)}}
$tellraw @s {msg("C'est fait.")}
''')

# ---- gestion (menu /iles -> Gerer) : agit sur l'ile ou le joueur se trouve
w('gestion/verifier', f'''
# @s doit etre sur une ile dont il est proprietaire ; met son numero dans q.n et ile_gere
execute unless score @s sakuflemon.ile_ici matches 1.. run tellraw @s {err("Place-toi sur ton île pour la gérer.")}
execute unless score @s sakuflemon.ile_ici matches 1.. run return fail
scoreboard players operation @s sakuflemon.ile_gere = @s sakuflemon.ile_ici
execute store result storage sakuflemon:iles q.n int 1 run scoreboard players get @s sakuflemon.ile_ici
return 1
''')
w('gestion/inviter', f'''
execute unless function {P('gestion/verifier')} run return 0
function {P('gestion/inviter_m')} with storage sakuflemon:iles q
''')
w('gestion/inviter_m', f'''
$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run tellraw @s {err("Seul le propriétaire peut inviter.")}
$tellraw @s {msg("Qui inviter sur l'île n°$(n) ? (clique sur un nom)","aqua")}
tag @s add sakuflemon.ile_hote
$execute as @a[tag=!sakuflemon.ile.$(n)] run function {P('gestion/ligne_inviter')}
tag @s remove sakuflemon.ile_hote
''')
w('gestion/ligne_inviter', f'''
execute store result storage sakuflemon:iles l.id int 1 run scoreboard players get @s sakuflemon.id
function {P('gestion/ligne_inviter_m')} with storage sakuflemon:iles l
''')
w('gestion/ligne_inviter_m', '$tellraw @a[tag=sakuflemon.ile_hote] ["",{"text":" ▶ ","color":"green"},{"selector":"@s","color":"white","clickEvent":{"action":"run_command","value":"/trigger sakuflemon.ile_inviter set $(id)"},"hoverEvent":{"action":"show_text","contents":"Inviter"}}]')
w('gestion/expulser', f'''
execute unless function {P('gestion/verifier')} run return 0
function {P('gestion/expulser_m')} with storage sakuflemon:iles q
''')
w('gestion/expulser_m', f'''
$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run tellraw @s {err("Seul le propriétaire peut expulser.")}
$tellraw @s {msg("Membres en ligne de l'île n°$(n) (clique pour expulser) :","aqua")}
tag @s add sakuflemon.ile_hote
$execute as @a[tag=sakuflemon.ile.$(n),tag=!sakuflemon.proprio.$(n)] run function {P('gestion/ligne_expulser')}
tag @s remove sakuflemon.ile_hote
tellraw @s {{"text":" (un membre hors ligne : demande à un admin)","color":"dark_gray"}}
''')
w('gestion/ligne_expulser', f'''
execute store result storage sakuflemon:iles l.id int 1 run scoreboard players get @s sakuflemon.id
function {P('gestion/ligne_expulser_m')} with storage sakuflemon:iles l
''')
w('gestion/ligne_expulser_m', '$tellraw @a[tag=sakuflemon.ile_hote] ["",{"text":" ✖ ","color":"red"},{"selector":"@s","color":"white","clickEvent":{"action":"run_command","value":"/trigger sakuflemon.ile_expulser set $(id)"},"hoverEvent":{"action":"show_text","contents":"Expulser"}}]')
w('gestion/ouvrir', f'''
execute unless function {P('gestion/verifier')} run return 0
function {P('gestion/ouvrir_m')} with storage sakuflemon:iles q
''')
w('gestion/ouvrir_m', f'''
$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run tellraw @s {err("Seul le propriétaire peut ouvrir ou fermer l'île.")}
$execute if score #o$(n) {SB} matches 1 run return run function {P('gestion/fermer_m')} {{n:$(n)}}
$scoreboard players set #o$(n) {SB} 1
$tellraw @s {msg("Île n°$(n) OUVERTE : n'importe qui peut la rejoindre depuis /iles → Îles ouvertes.","green")}
''')
w('gestion/fermer_m', f'''
$scoreboard players set #o$(n) {SB} 0
$tellraw @s {msg("Île n°$(n) FERMÉE : on ne la rejoint plus que sur invitation.","gold")}
''')
w('gestion/quitter', f'''
execute unless function {P('gestion/verifier')} run return 0
function {P('gestion/quitter_m')} with storage sakuflemon:iles q
''')
w('gestion/quitter_m', f'''
$execute if entity @s[tag=sakuflemon.proprio.$(n)] run return run tellraw @s {err("Tu es le propriétaire : demande à un admin de céder ou supprimer l'île.")}
$function {P('joueur/quitter')} {{n:$(n)}}
''')
w('gestion/membres', f'''
execute unless function {P('gestion/verifier')} run return 0
function {P('gestion/membres_m')} with storage sakuflemon:iles q
''')
w('gestion/membres_m', f'''
$tellraw @s ["",{{"text":"✦ Île n°$(n) : ","color":"aqua"}},{{"score":{{"name":"#m$(n)","objective":"{SB}"}},"color":"white"}},{{"text":"/{MAX_MEMBRES} membres. En ligne : ","color":"gray"}},{{"selector":"@a[tag=sakuflemon.ile.$(n)]","color":"white"}}]
''')

# ---- admin
w('admin/panneau', f'''
# /function {P('admin/panneau')} : liste des iles avec actions cliquables
tellraw @s {{"text":"══════ Îles d'Incarnam (admin) ══════","color":"aqua","bold":true}}
''' + '\n'.join(
    f'execute if score #s{n} {SB} matches 1 run tellraw @s ["",{{"text":" n°{n} ","color":"yellow"}},'
    + f'{{"score":{{"name":"#m{n}","objective":"{SB}"}},"color":"white"}},{{"text":" memb. ","color":"gray"}},'
    f'{{"text":"[TP]","color":"aqua","clickEvent":{{"action":"run_command","value":"/function {P("admin/voir")} {{n:{n}}}"}}}},{{"text":" "}},'
    f'{{"text":"[Membres]","color":"green","clickEvent":{{"action":"run_command","value":"/function {P("admin/membres")} {{n:{n}}}"}}}},{{"text":" "}},'
    f'{{"text":"[Supprimer]","color":"red","clickEvent":{{"action":"suggest_command","value":"/function {P("admin/supprimer")} {{n:{n}}}"}},"hoverEvent":{{"action":"show_text","contents":"Efface l\'île et retire tous ses membres (Entrée pour confirmer)"}}}}]\n'
    f'execute if score #s{n} {SB} matches 2 run tellraw @s ["",{{"text":" n°{n} ","color":"dark_gray"}},{{"text":"bloqué ","color":"gray"}},'
    f'{{"text":"[TP]","color":"aqua","clickEvent":{{"action":"run_command","value":"/function {P("admin/voir")} {{n:{n}}}"}}}},{{"text":" "}},'
    f'{{"text":"[Libérer]","color":"gold","clickEvent":{{"action":"suggest_command","value":"/function {P("admin/liberer")} {{n:{n}}}"}}}}]'
    for n in NS_) + f'''
scoreboard players set #libres {SB} 0
''' + '\n'.join(f'execute unless score #s{n} {SB} matches 1.. run scoreboard players add #libres {SB} 1' for n in NS_) + f'''
tellraw @s ["",{{"text":"Emplacements libres : ","color":"gray"}},{{"score":{{"name":"#libres","objective":"{SB}"}},"color":"white"}},{{"text":"/{len(S)}  ","color":"gray"}},{{"text":"[Bloquer un emplacement]","color":"gold","clickEvent":{{"action":"suggest_command","value":"/function {P("admin/bloquer")} {{n:}}"}}}},{{"text":" "}},{{"text":"[Joueurs]","color":"green","clickEvent":{{"action":"run_command","value":"/function {P("admin/joueurs")}"}}}},{{"text":" "}},{{"text":"[Clôturer la semaine de votes]","color":"light_purple","clickEvent":{{"action":"suggest_command","value":"/function {P("admin/cloturer_semaine")}"}}}},{{"text":" "}},{{"text":"[Abandonnées]","color":"gold","clickEvent":{{"action":"run_command","value":"/function {P("admin/abandons")}"}}}},{{"text":" "}},{{"text":"[Dirigeable]","color":"aqua","clickEvent":{{"action":"suggest_command","value":"/function {P("dirigeable/lancer")}"}}}}]
''')
w('admin/membres', f'''
$tellraw @s ["",{{"text":"Île n°$(n) — membres en ligne : ","color":"aqua"}},{{"selector":"@a[tag=sakuflemon.ile.$(n)]","color":"white"}},{{"text":" | propriétaire : ","color":"gray"}},{{"selector":"@a[tag=sakuflemon.proprio.$(n)]","color":"gold"}}]
$tellraw @s ["",{{"text":"Retirer : ","color":"gray"}},{{"text":"/execute as <joueur> run function {P('admin/retirer')} {{n:$(n)}}","color":"red","clickEvent":{{"action":"suggest_command","value":"/execute as  run function {P('admin/retirer')} {{n:$(n)}}"}}}}]
$tellraw @s ["",{{"text":"Céder : ","color":"gray"}},{{"text":"/execute as <joueur> run function {P('admin/ceder')} {{n:$(n)}}","color":"gold","clickEvent":{{"action":"suggest_command","value":"/execute as  run function {P('admin/ceder')} {{n:$(n)}}"}}}}]
$tellraw @s ["",{{"text":"Ajouter : ","color":"gray"}},{{"text":"/execute as <joueur> run function {P('admin/ajouter')} {{n:$(n)}}","color":"green","clickEvent":{{"action":"suggest_command","value":"/execute as  run function {P('admin/ajouter')} {{n:$(n)}}"}}}}]
''')
w('admin/joueurs', f'''
tellraw @s {{"text":"Joueurs en ligne et leurs îles :","color":"aqua"}}
tag @s add sakuflemon.ile_hote
execute as @a run function {P('admin/ligne_joueur')}
tag @s remove sakuflemon.ile_hote
''')
w('admin/ligne_joueur', f'tellraw @a[tag=sakuflemon.ile_hote] ["",{{"text":" • ","color":"gray"}},{{"selector":"@s","color":"white"}},{{"text":" : ","color":"gray"}},{{"score":{{"name":"@s","objective":"sakuflemon.ile_nb"}},"color":"gold"}},{{"text":" île(s) possédée(s), sur l\'île n°","color":"gray"}},{{"score":{{"name":"@s","objective":"sakuflemon.ile_ici"}},"color":"white"}}]')
w('admin/voir', f'''
# /function {P('admin/voir')} {{n:5}} : te teleporte au centre de l'emplacement 5
$scoreboard players set #n {SB} $(n)
function {P('slots/lire')}
function {P('aller_tp')} with storage sakuflemon:iles s
''')
w('admin/bloquer', f'''
# /function {P('admin/bloquer')} {{n:5}} : reserve l'emplacement 5 (pour une construction a toi)
$execute if score #s$(n) {SB} matches 1 run return run tellraw @s {err("L'emplacement $(n) a déjà une île : supprime-la d'abord.")}
$scoreboard players set #s$(n) {SB} 2
$tellraw @s {{"text":"Emplacement $(n) bloqué.","color":"yellow"}}
''')
w('admin/liberer', f'''
# /function {P('admin/liberer')} {{n:5}} : rend un emplacement bloque disponible (il sera re-verifie vide avant usage)
$execute if score #s$(n) {SB} matches 1 run return run tellraw @s {err("L'emplacement $(n) a une île : utilise Supprimer.")}
$scoreboard players reset #s$(n) {SB}
$tellraw @s {{"text":"Emplacement $(n) libéré.","color":"yellow"}}
''')
w('admin/retirer', f'''
# /execute as <joueur> run function {P('admin/retirer')} {{n:5}}
$execute unless entity @s[tag=sakuflemon.ile.$(n)] run return 0
$scoreboard players remove #m$(n) {SB} 1
$function {P('joueur/perdre')} {{n:$(n)}}
''')
w('admin/ajouter', f'''
# /execute as <joueur> run function {P('admin/ajouter')} {{n:5}}
$execute if entity @s[tag=sakuflemon.ile.$(n)] run return 0
$execute unless score #s$(n) {SB} matches 1 run return 0
$function {P('joueur/rejoindre')} {{n:$(n)}}
''')
w('admin/ceder', f'''
# /execute as <joueur> run function {P('admin/ceder')} {{n:5}} : le joueur devient proprietaire (l'ancien reste membre s'il est en ligne)
$execute unless score #s$(n) {SB} matches 1 run return 0
$execute as @a[tag=sakuflemon.proprio.$(n)] run scoreboard players remove @s sakuflemon.ile_nb 1
$tag @a remove sakuflemon.proprio.$(n)
$execute unless entity @s[tag=sakuflemon.ile.$(n)] run function {P('joueur/rejoindre')} {{n:$(n)}}
$tag @s add sakuflemon.proprio.$(n)
scoreboard players add @s sakuflemon.ile_nb 1
$tellraw @s {msg("Tu es maintenant propriétaire de l'île n°$(n).","gold")}
''')
w('admin/supprimer', f'''
# /function {P('admin/supprimer')} {{n:5}} : efface l'ile (zone entiere), retire tous ses membres (meme hors ligne), libere l'emplacement
execute if score #en_cours {SB} matches 1 run return run tellraw @s {err("Une île est en cours de création, réessaie dans quelques secondes.")}
$execute unless score #s$(n) {SB} matches 1 run return run tellraw @s {err("Pas d'île sur l'emplacement $(n).")}
scoreboard players set #en_cours {SB} 1
$scoreboard players set #n {SB} $(n)
function {P('slots/lire')}
function {P('generer/forceload_m')} with storage sakuflemon:iles s
$tellraw @s {{"text":"Suppression de l'île $(n)…","color":"yellow"}}
schedule function {P('admin/supprimer_suite')} 40t
''')
w('admin/supprimer_suite', f'''
scoreboard players set #charge {SB} 1
function {P('generer/charge_m')} with storage sakuflemon:iles s
execute if score #charge {SB} matches 0 run return run schedule function {P('admin/supprimer_suite')} 20t
function {P('admin/effacer_m')} with storage sakuflemon:iles s
function {P('admin/reinit_m')} with storage sakuflemon:iles s
function {P('generer/liberer_m')} with storage sakuflemon:iles s
scoreboard players set #en_cours {SB} 0
tellraw @a[tag=sakuflemon.builder] {{"text":"Île supprimée, emplacement libéré.","color":"yellow"}}
''')
w('generer/nettoyer_m', '\n'.join(
    f'$execute in {DIM} positioned $(x1) {ZY0} $(z1) run fill ~{a} ~{b} ~{c} ~{d} ~{e} ~{f} minecraft:air replace minecraft:jigsaw'
    for a, b, c, d, e, f in blocs32))
w('admin/effacer_m', '\n'.join(
    f'$execute in {DIM} positioned $(x1) {ZY0} $(z1) run fill ~{a} ~{b} ~{c} ~{d} ~{e} ~{f} minecraft:air'
    for a, b, c, d, e, f in blocs32))
w('admin/reinit_m', f'''
$scoreboard players add #g sakuflemon.ig_$(n) 1
$scoreboard players reset #s$(n) {SB}
$scoreboard players reset #m$(n) {SB}
$scoreboard players reset #o$(n) {SB}
$scoreboard players reset #t$(n) {SB}
$scoreboard players reset #p$(n) {SB}
$scoreboard players reset #a$(n) {SB}
$scoreboard players reset #gen$(n) {SB}
$scoreboard players reset #arb$(n) {SB}
$execute as @e[type=minecraft:marker,tag=sakuflemon.gen_arbre] if score @s sakuflemon.ile_slot matches $(n) run kill @s
$scoreboard players reset #votes$(n) {SB}
$data remove storage sakuflemon:iles noms.i$(n)
$execute as @e[type=minecraft:marker,tag=sakuflemon.generateur] if score @s sakuflemon.ile_slot matches $(n) run kill @s
''')


# ================================================================ fonctions en plus
def proprio_ici(action, suite):
    """@s doit etre proprietaire de l'ile ou il se trouve ; puis appelle suite (macro n)"""
    w(action, f"""
execute unless function {P('gestion/verifier')} run return 0
function {P(action + '_m')} with storage sakuflemon:iles q
""")
    w(action + '_m', f"""
$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run tellraw @s {err("Seul le propriétaire peut faire ça.")}
""" + suite)

# ---- point d'arrivee perso
proprio_ici('arrivee_perso/definir', f"""
$execute store result score #px$(n) {SB} run data get entity @s Pos[0]
$execute store result score #py$(n) {SB} run data get entity @s Pos[1]
$execute store result score #pz$(n) {SB} run data get entity @s Pos[2]
$scoreboard players set #p$(n) {SB} 1
tellraw @s {msg("Point d'arrivée de l'île enregistré ici.","green")}
""")
w('arrivee_perso/aller', f"""
$execute store result storage sakuflemon:iles ap.x int 1 run scoreboard players get #px$(n) {SB}
$execute store result storage sakuflemon:iles ap.y int 1 run scoreboard players get #py$(n) {SB}
$execute store result storage sakuflemon:iles ap.z int 1 run scoreboard players get #pz$(n) {SB}
function {P('arrivee_perso/tp')} with storage sakuflemon:iles ap
""")
w('arrivee_perso/tp', f'$execute in {DIM} run tp @s $(x).5 $(y) $(z).5')

# ---- nom de l'ile (objet renomme a l'enclume tenu en main)
proprio_ici('nom/nommer', f"""
execute unless data entity @s SelectedItem.components."minecraft:custom_name" run return run tellraw @s {err("Tiens en main un objet renommé à l'enclume (son nom deviendra celui de l'île).")}
$data modify storage sakuflemon:iles noms.i$(n) set from entity @s SelectedItem.components."minecraft:custom_name"
advancement grant @s only {NS}:quetes/bapteme
$tellraw @s ["",{{"text":"✦ Ton île s'appelle maintenant ","color":"aqua"}},{{"nbt":"noms.i$(n)","storage":"sakuflemon:iles","interpret":true,"color":"gold"}}]
""")
w('nom/annonce', f"""
execute store result storage sakuflemon:iles an.n int 1 run scoreboard players get @s sakuflemon.ile_ici
function {P('nom/annonce_m')} with storage sakuflemon:iles an
""")
w('nom/annonce_m', f"""
$execute if data storage sakuflemon:iles noms.i$(n) run return run title @s actionbar ["",{{"text":"✦ ","color":"aqua"}},{{"nbt":"noms.i$(n)","storage":"sakuflemon:iles","interpret":true,"color":"gold"}},{{"text":" ✦","color":"aqua"}}]
$title @s actionbar {{"text":"✦ Île n°$(n) ✦","color":"aqua"}}
""")

# ---- visite en spectateur (iles ouvertes)
w('trigger/visiter', lire_trigger('visiter') + f'function {P("visite/debut")} with storage sakuflemon:iles q')
w('visite/debut', f"""
$execute unless score #o$(n) {SB} matches 1 unless entity @s[tag=sakuflemon.builder] run return run tellraw @s {err("Cette île n'est pas ouverte aux visites.")}
$execute unless score #s$(n) {SB} matches 1 run return run tellraw @s {err("Cette île n'existe plus.")}
tag @s add sakuflemon.visiteur
$scoreboard players set @s sakuflemon.ile_visite $(n)
scoreboard players add @s sakuflemon.ile_visites 1
execute if score @s sakuflemon.ile_visites matches 3.. run advancement grant @s only {NS}:quetes/explorateur
gamemode spectator @s
$scoreboard players set #n {SB} $(n)
function {P('slots/lire')}
$execute store result storage sakuflemon:iles a.t int 1 run scoreboard players get #t$(n) {SB}
$execute store result storage sakuflemon:iles a.v int 1 run scoreboard players get #v$(n) {SB}
$scoreboard players operation #rot {SB} = #r$(n) {SB}
$execute if score #p$(n) {SB} matches 1 run function {P('arrivee_perso/aller')} {{n:$(n)}}
$execute unless score #p$(n) {SB} matches 1 run function {P('aller_m')} with storage sakuflemon:iles a
$execute unless score #p$(n) {SB} matches 1 run function {P('aller_f')} with storage sakuflemon:iles d
$tellraw @s ["",{{"text":"✦ Visite de l'île n°$(n) ","color":"aqua"}},{{"nbt":"noms.i$(n)","storage":"sakuflemon:iles","interpret":true,"color":"gold"}},{{"text":" (spectateur) ","color":"gray"}},{{"text":"[Terminer la visite]","color":"red","clickEvent":{{"action":"run_command","value":"/trigger sakuflemon.ile_visiter set -1"}}}}]
""")
w('trigger/visiter', f"""
execute if score @s sakuflemon.ile_visiter matches ..-1 run scoreboard players set @s sakuflemon.ile_visiter 0
execute if score @s sakuflemon.ile_visiter matches 0 if entity @s[tag=sakuflemon.visiteur] run return run function {P('visite/fin')}
execute if score @s sakuflemon.ile_visiter matches 0 run return 0
execute if entity @s[tag=sakuflemon.visiteur] run function {P('visite/fin')}
""" + lire_trigger('visiter') + f'function {P("visite/debut")} with storage sakuflemon:iles q')
w('visite/fin', f"""
tag @s remove sakuflemon.visiteur
scoreboard players reset @s sakuflemon.ile_visite
gamemode adventure @s
function sakuflemon:aller/grand_incarnam
tellraw @s {msg("Visite terminée.")}
""")
w('visite/garder', f"""
# hors de la zone de l'ile visitee (ou hors dimension) -> retour au centre de l'ile
execute unless dimension {DIM} run return run function {P('visite/fin')}
""" + '\n'.join(
    f'execute if score @s sakuflemon.ile_visite matches {e["n"]} unless entity @s[x={e["x1"]},y={ZY0 - 10},z={e["z1"]},dx={ZONE - 1},dy={ZY1 - ZY0 + 20},dz={ZONE - 1}] in {DIM} run tp @s {e["tx"]} {TOP + 3} {e["tz"]}'
    for e in liste))

# ---- biome au choix (gratuit, proprietaire)
BIOMES = [('Prairie', 'minecraft:meadow', 'green'), ('Cerisiers', 'minecraft:cherry_grove', 'light_purple'),
          ('Neige', 'minecraft:snowy_plains', 'white'), ('Désert', 'minecraft:desert', 'yellow'),
          ('Jungle', 'minecraft:jungle', 'dark_green'), ('Forêt', 'minecraft:forest', 'dark_green'),
          ('Savane', 'minecraft:savanna', 'gold'), ('Marais', 'minecraft:swamp', 'dark_aqua')]
proprio_ici('biome/menu', f"""
tellraw @s {msg("Choisis le biome de ton île (couleurs + Pokémon qui y apparaissent) :","aqua")}
tellraw @s ["",""" + ','.join(
    f'{{"text":" [{nom}]","color":"{c}","clickEvent":{{"action":"run_command","value":"/trigger sakuflemon.ile_biome set {i}"}}}}'
    for i, (nom, _, c) in enumerate(BIOMES, 1)) + """]
""")
w('trigger/biome', f"""
scoreboard players operation #b {SB} = @s sakuflemon.ile_biome
scoreboard players set @s sakuflemon.ile_biome 0
execute unless function {P('gestion/verifier')} run return 0
function {P('trigger/biome_m')} with storage sakuflemon:iles q
""")
w('trigger/biome_m', f"""
$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run tellraw @s {err("Seul le propriétaire peut changer le biome.")}
$scoreboard players set #n {SB} $(n)
function {P('slots/lire')}
""" + '\n'.join(f'execute if score #b {SB} matches {i} run data modify storage sakuflemon:iles s.b set value "{b}"' for i, (_, b, _) in enumerate(BIOMES, 1)) + f"""
execute unless data storage sakuflemon:iles s.b run return 0
function {P('biome/remplir_m')} with storage sakuflemon:iles s
advancement grant @s only {NS}:quetes/jardinier
tellraw @s {msg("Biome changé ! Reconnecte-toi ou éloigne-toi pour voir les nouvelles couleurs.","green")}
""")
w('biome/remplir_m', '\n'.join(
    f'$execute in {DIM} positioned $(x1) {ZY0} $(z1) run fillbiome ~{a} ~{b} ~{c} ~{d} ~{e} ~{f} $(b)'
    for a, b, c, d, e, f in blocs32))

# ---- bonus payes dans le menu (rembourses si conditions non remplies)
def bonus(nom, prix, suite):
    w(f'bonus/{nom}', f"""
scoreboard players set #prix {SB} {prix}
execute unless score @s sakuflemon.ile_ici matches 1.. run return run function {P('acheter/refus')} {{raison:"Place-toi sur ton île."}}
execute store result storage sakuflemon:iles q.n int 1 run scoreboard players get @s sakuflemon.ile_ici
scoreboard players operation @s sakuflemon.ile_gere = @s sakuflemon.ile_ici
function {P(f'bonus/{nom}_m')} with storage sakuflemon:iles q
""")
    w(f'bonus/{nom}_m', f"""
$execute unless entity @s[tag=sakuflemon.proprio.$(n)] run return run function {P('acheter/refus')} {{raison:"Seul le propriétaire peut acheter des bonus."}}
""" + suite)

# generateur de minerai : marqueur sous les pieds, un bloc apparait au-dessus quand la place est libre
bonus('generateur', 20000, f"""
$execute if score #gen$(n) {SB} matches 3.. run return run function {P('acheter/refus')} {{raison:"3 générateurs maximum par île."}}
$scoreboard players add #gen$(n) {SB} 1
summon minecraft:marker ~ ~-1 ~ {{Tags:["sakuflemon.generateur","sakuflemon.gen_neuf"]}}
execute as @e[type=minecraft:marker,tag=sakuflemon.gen_neuf] at @s align xyz positioned ~.5 ~ ~.5 run tp @s ~ ~ ~
$scoreboard players set @e[type=minecraft:marker,tag=sakuflemon.gen_neuf] sakuflemon.ile_slot $(n)
scoreboard players set @e[type=minecraft:marker,tag=sakuflemon.gen_neuf] sakuflemon.gen_niv 1
tag @e[type=minecraft:marker,tag=sakuflemon.gen_neuf] remove sakuflemon.gen_neuf
setblock ~ ~-1 ~ minecraft:lodestone
advancement grant @s only {NS}:quetes/prospecteur
tellraw @s {msg("Générateur posé (magnétite sous toi, niveau 1) : un minerai apparaît dessus toutes les 30 s si la place est libre. Améliore-le dans Bonus d'île. Casser la magnétite ne l'arrête pas : demande à un admin.","green")}
""")
# niveau -> (intervalle en pas de 5 s, table de minerais) ; 'evo' = minerai de pierre d'evolution Cobblemon
GEN_PAS = {1: 6, 2: 4, 3: 3, 4: 2, 5: 1}           # 30 s, 20 s, 15 s, 10 s, 5 s
ARBRE_PAS = {1: 12, 2: 9, 3: 6, 4: 4, 5: 3}        # 60 s, 45 s, 30 s, 20 s, 15 s
MINERAIS = {
    1: [(40, 'stone'), (15, 'coal_ore'), (12, 'iron_ore'), (10, 'copper_ore'), (7, 'gold_ore'), (6, 'redstone_ore'), (5, 'lapis_ore'), (3, 'emerald_ore'), (2, 'diamond_ore')],
    2: [(30, 'stone'), (15, 'coal_ore'), (15, 'iron_ore'), (10, 'copper_ore'), (9, 'gold_ore'), (7, 'redstone_ore'), (6, 'lapis_ore'), (4, 'emerald_ore'), (4, 'diamond_ore')],
    3: [(20, 'stone'), (14, 'coal_ore'), (16, 'iron_ore'), (9, 'copper_ore'), (11, 'gold_ore'), (8, 'redstone_ore'), (7, 'lapis_ore'), (5, 'emerald_ore'), (6, 'diamond_ore'), (4, 'evo')],
    4: [(10, 'stone'), (12, 'coal_ore'), (16, 'iron_ore'), (8, 'copper_ore'), (12, 'gold_ore'), (8, 'redstone_ore'), (8, 'lapis_ore'), (7, 'emerald_ore'), (9, 'diamond_ore'), (8, 'evo'), (2, 'ancient_debris')],
    5: [(5, 'stone'), (10, 'coal_ore'), (14, 'iron_ore'), (6, 'copper_ore'), (12, 'gold_ore'), (8, 'redstone_ore'), (8, 'lapis_ore'), (9, 'emerald_ore'), (12, 'diamond_ore'), (12, 'evo'), (4, 'ancient_debris')]}
EVO = ['fire', 'water', 'thunder', 'leaf', 'ice', 'moon', 'sun', 'dawn', 'dusk', 'shiny']
ARBRES = ['oak', 'birch', 'spruce', 'cherry', 'acacia', 'fancy_oak', 'jungle_tree_no_vine', 'dark_oak']
def tic(nom, pas, suite):
    return '\n'.join([f'scoreboard players add @s sakuflemon.gen_t 1',
                      'execute unless score @s sakuflemon.gen_niv matches 1.. run scoreboard players set @s sakuflemon.gen_niv 1'] +
                     [f'execute if score @s sakuflemon.gen_niv matches {n} if score @s sakuflemon.gen_t matches ..{p - 1} run return 0' for n, p in pas.items()] +
                     ['scoreboard players set @s sakuflemon.gen_t 0', f'function {P(suite)}'])
w('bonus/gen_tic', tic('minerai', GEN_PAS, 'bonus/generer_bloc'))
lignes = ['execute unless block ~ ~1 ~ minecraft:air run return 0']
for n, table in MINERAIS.items():
    tot = sum(pd for pd, _ in table)
    lignes.append(f'execute if score @s sakuflemon.gen_niv matches {n} store result score #alea {SB} run random value 1..{tot}')
    acc = 0
    for pd, b in table:
        cmdb = f'function {P("bonus/evo")}' if b == 'evo' else f'setblock ~ ~1 ~ minecraft:{b}'
        lignes.append(f'execute if score @s sakuflemon.gen_niv matches {n} if score #alea {SB} matches {acc + 1}..{acc + pd} run {cmdb}')
        acc += pd
lignes.append('particle minecraft:happy_villager ~ ~1.5 ~ 0.3 0.3 0.3 0 6')
w('bonus/generer_bloc', '\n'.join(lignes))
# minerai de pierre d'evolution Cobblemon (macro : id verifie seulement a l'execution)
w('bonus/evo', f'execute store result score #e {SB} run random value 1..{len(EVO)}\n' + '\n'.join(
    f'execute if score #e {SB} matches {k} run function {P("bonus/poser_m")} {{b:"cobblemon:{e}_stone_ore"}}' for k, e in enumerate(EVO, 1)))
w('bonus/poser_m', '$setblock ~ ~1 ~ $(b)')
# generateur d'arbre : terre racinee sous les pieds, un arbre pousse dessus quand la place est libre
bonus('arbre', 20000, f"""
$execute if score #arb$(n) {SB} matches 3.. run return run function {P('acheter/refus')} {{raison:"3 générateurs d'arbres maximum par île."}}
$scoreboard players add #arb$(n) {SB} 1
summon minecraft:marker ~ ~-1 ~ {{Tags:["sakuflemon.gen_arbre","sakuflemon.gen_neuf"]}}
execute as @e[type=minecraft:marker,tag=sakuflemon.gen_neuf] at @s align xyz positioned ~.5 ~ ~.5 run tp @s ~ ~ ~
$scoreboard players set @e[type=minecraft:marker,tag=sakuflemon.gen_neuf] sakuflemon.ile_slot $(n)
scoreboard players set @e[type=minecraft:marker,tag=sakuflemon.gen_neuf] sakuflemon.gen_niv 1
tag @e[type=minecraft:marker,tag=sakuflemon.gen_neuf] remove sakuflemon.gen_neuf
setblock ~ ~-1 ~ minecraft:rooted_dirt
tellraw @s {msg("Générateur d'arbre posé (terre racinée sous toi, niveau 1) : un arbre pousse dessus toutes les 60 s quand la place est libre. Laisse de l'espace autour !","green")}
""")
w('bonus/arbre_tic', tic('arbre', ARBRE_PAS, 'bonus/pousser'))
w('bonus/pousser', '\n'.join(
    ['execute unless block ~ ~1 ~ minecraft:air run return 0', 'execute unless block ~ ~2 ~ minecraft:air run return 0',
     'setblock ~ ~ ~ minecraft:grass_block', f'execute store result score #alea {SB} run random value 1..{len(ARBRES)}'] +
    [f'execute if score #alea {SB} matches {k} positioned ~ ~1 ~ run place feature minecraft:{a}' for k, a in enumerate(ARBRES, 1)] +
    ['setblock ~ ~ ~ minecraft:rooted_dirt', 'particle minecraft:happy_villager ~ ~1.5 ~ 0.5 0.5 0.5 0 10']))
# amelioration : sur un generateur (minerai ou arbre) de son ile, niveau +1 (max 5)
bonus('ameliorer', 25000, f"""
tag @e[type=minecraft:marker,tag=sakuflemon.gen_cible] remove sakuflemon.gen_cible
$execute as @e[type=minecraft:marker,distance=..2.5,sort=nearest,limit=1,scores={{sakuflemon.ile_slot=$(n)}}] if entity @s[tag=sakuflemon.generateur] run tag @s add sakuflemon.gen_cible
$execute as @e[type=minecraft:marker,distance=..2.5,sort=nearest,limit=1,scores={{sakuflemon.ile_slot=$(n)}}] if entity @s[tag=sakuflemon.gen_arbre] run tag @s add sakuflemon.gen_cible
execute unless entity @e[type=minecraft:marker,tag=sakuflemon.gen_cible] run return run function {P('acheter/refus')} {{raison:"Monte sur le générateur (magnétite ou terre racinée) à améliorer."}}
execute as @e[type=minecraft:marker,tag=sakuflemon.gen_cible] unless score @s sakuflemon.gen_niv matches 1.. run scoreboard players set @s sakuflemon.gen_niv 1
execute if entity @e[type=minecraft:marker,tag=sakuflemon.gen_cible,scores={{sakuflemon.gen_niv=5..}}] run tag @e[type=minecraft:marker,tag=sakuflemon.gen_cible] remove sakuflemon.gen_cible
execute unless entity @e[type=minecraft:marker,tag=sakuflemon.gen_cible] run return run function {P('acheter/refus')} {{raison:"Ce générateur est déjà au niveau maximum (5)."}}
scoreboard players add @e[type=minecraft:marker,tag=sakuflemon.gen_cible] sakuflemon.gen_niv 1
tellraw @s ["",{{"text":"✦ ","color":"aqua"}},{{"text":"Générateur amélioré au niveau ","color":"green"}},{{"score":{{"name":"@e[type=minecraft:marker,tag=sakuflemon.gen_cible,limit=1]","objective":"sakuflemon.gen_niv"}},"color":"gold","bold":true}},{{"text":" / 5 : plus rapide","color":"green"}},{{"text":" et minerais plus rares (pierres d'évolution dès le niveau 3).","color":"green"}}]
execute at @e[type=minecraft:marker,tag=sakuflemon.gen_cible] run particle minecraft:totem_of_undying ~ ~1.5 ~ 0.4 0.6 0.4 0.2 40
playsound minecraft:block.anvil.use master @s
tag @e[type=minecraft:marker,tag=sakuflemon.gen_cible] remove sakuflemon.gen_cible
""")
bonus('soins', 8000, f"""
give @s cobblemon:healing_machine 1
tellraw @s {msg("Machine de soin reçue : pose-la sur ton île pour soigner tes Pokémon.","green")}
""")

# agrandir : ilot annexe (petite ile au hasard) dans un coin libre de la zone, 3 maximum
ANNEXE_R = 23
coins = [(-32, -32), (32, -32), (-32, 32), (32, 32)]
blocs_annexe = [(ox, oy, oz, min(ox + 31, 2 * ANNEXE_R - 1), min(oy + 31, 39), min(oz + 31, 2 * ANNEXE_R - 1))
                for ox in range(0, 2 * ANNEXE_R, 32) for oy in range(0, 40, 32) for oz in range(0, 2 * ANNEXE_R, 32)]
bonus('annexe', 25000, f"""
$execute if score #a$(n) {SB} matches 3.. run return run function {P('acheter/refus')} {{raison:"3 îlots annexes maximum par île."}}
execute if score #en_cours {SB} matches 1 run return run function {P('acheter/refus')} {{raison:"Une île est en train de naître, réessaie dans quelques secondes."}}
$scoreboard players set #n {SB} $(n)
function {P('slots/lire')}
scoreboard players set #en_cours {SB} 1
scoreboard players operation #achat_prix {SB} = #prix {SB}
scoreboard players set #coin {SB} 0
tag @s add sakuflemon.ile_acheteur
function {P('annexe/charger_m')} with storage sakuflemon:iles s
tellraw @s {msg("Un îlot se détache des nuages… (quelques secondes)")}
schedule function {P('annexe/essayer')} 40t
""")
w('annexe/charger_m', f'$execute in {DIM} run forceload add $(x1) $(z1) $(x2) $(z2)')
w('annexe/essayer', f"""
scoreboard players add #coin {SB} 1
execute if score #coin {SB} matches 5.. run return run function {P('annexe/echec')}
scoreboard players set #occupe {SB} 0
""" + '\n'.join(f'execute if score #coin {SB} matches {i} run function {P("annexe/verifier_m")} {{dx:{dx - ANNEXE_R},dz:{dz - ANNEXE_R}}}'
                for i, (dx, dz) in enumerate(coins, 1)) + f"""
execute if score #occupe {SB} matches 1 run return run function {P('annexe/essayer')}
""" + '\n'.join(f'execute if score #coin {SB} matches {i} run function {P("annexe/poser_m")} {{dx:{dx},dz:{dz}}}'
                for i, (dx, dz) in enumerate(coins, 1)) + f"""
function {P('annexe/fini')}
""")
w('annexe/verifier_m', f'data modify storage sakuflemon:iles av set from storage sakuflemon:iles s\n'
  + f'$data modify storage sakuflemon:iles av.dx set value $(dx)\n$data modify storage sakuflemon:iles av.dz set value $(dz)\n'
  + f'function {P("annexe/verifier_m2")} with storage sakuflemon:iles av')
w('annexe/verifier_m2', '\n'.join(
    f'$execute in {DIM} positioned $(cx) {TOP - 25} $(cz) positioned ~$(dx) ~ ~$(dz) unless blocks ~{a} ~{b} ~{c} ~{d} ~{e} ~{f} {REF[0]} {REF[1]} {REF[2]} all run scoreboard players set #occupe {SB} 1'
    for a, b, c, d, e, f in blocs_annexe))
w('annexe/poser_m', f"""
execute store result score #v {SB} run random value 1..{len(variantes[1])}
data modify storage sakuflemon:iles av set from storage sakuflemon:iles s
$data modify storage sakuflemon:iles av.dx set value $(dx)
$data modify storage sakuflemon:iles av.dz set value $(dz)
""" + '\n'.join(f'execute if score #v {SB} matches {k} run data modify storage sakuflemon:iles av.f set value "{f}"'
                for k, (f, *_r) in enumerate(variantes[1], 1)) + f"""
function {P('annexe/poser_m2')} with storage sakuflemon:iles av
""")
w('annexe/poser_m2', f'$execute in {DIM} positioned $(cx) {TOP} $(cz) positioned ~$(dx) ~ ~$(dz) run place structure {NS}:$(f) ~ ~ ~')
w('annexe/fini', f"""
function {P('generer/nettoyer_m')} with storage sakuflemon:iles s
data modify storage sakuflemon:iles s.b set value "minecraft:meadow"
function {P('annexe/marquer_m')} with storage sakuflemon:iles s
function {P('generer/liberer_m')} with storage sakuflemon:iles s
execute as @a[tag=sakuflemon.ile_acheteur] run advancement grant @s only {NS}:quetes/archipel
execute as @a[tag=sakuflemon.ile_acheteur] run tellraw @s {msg("Ton îlot annexe est apparu dans un coin de ta zone !","green")}
tag @a remove sakuflemon.ile_acheteur
scoreboard players set #en_cours {SB} 0
""")
w('annexe/marquer_m', f'$scoreboard players add #a$(n) {SB} 1')
w('annexe/echec', f"""
scoreboard players operation #prix {SB} = #achat_prix {SB}
execute as @a[tag=sakuflemon.ile_acheteur] run function {P('acheter/refus')} {{raison:"Aucun coin libre dans ta zone pour un îlot."}}
tag @a remove sakuflemon.ile_acheteur
function {P('generer/liberer_m')} with storage sakuflemon:iles s
scoreboard players set #en_cours {SB} 0
""")

# ---- votes et classement (une voix par joueur et par semaine de jeu du serveur)
SEMAINE = 7 * 24 * 3600 * 20
w('trigger/voter', f"""
execute if score @s sakuflemon.ile_voter matches ..-1 run scoreboard players set @s sakuflemon.ile_voter 0
execute if score @s sakuflemon.ile_voter matches 0 run return run function {P('vote/classement')}
""" + lire_trigger('voter') + f"""
execute store result score #semaine {SB} run time query gametime
scoreboard players set #div {SB} {SEMAINE}
scoreboard players operation #semaine {SB} /= #div {SB}
execute if score @s sakuflemon.ile_vote = #semaine {SB} run return run tellraw @s {err("Tu as déjà voté cette semaine.")}
function {P('vote/voter_m')} with storage sakuflemon:iles q
""")
w('vote/voter_m', f"""
$execute unless score #o$(n) {SB} matches 1 run return run tellraw @s {err("On ne peut voter que pour une île ouverte.")}
$execute if entity @s[tag=sakuflemon.ile.$(n)] run return run tellraw @s {err("Pas de vote pour ta propre île !")}
$scoreboard players add #votes$(n) {SB} 1
advancement grant @s only {NS}:quetes/juge
$execute if score #votes$(n) {SB} matches 10.. as @a[tag=sakuflemon.ile.$(n)] run advancement grant @s only {NS}:quetes/populaire
scoreboard players operation @s sakuflemon.ile_vote = #semaine {SB}
$tellraw @s {msg("Merci ! Ta voix va à l'île n°$(n).","light_purple")}
""")
# classement : les 3 meilleures iles (recherche du maximum 3 fois)
w('vote/classement', f"""
tellraw @s {msg("Classement des îles (votes de la semaine) :","gold")}
scoreboard players set #exclu1 {SB} 0
scoreboard players set #exclu2 {SB} 0
scoreboard players set #rang {SB} 1
function {P('vote/rang')}
scoreboard players set #rang {SB} 2
function {P('vote/rang')}
scoreboard players set #rang {SB} 3
function {P('vote/rang')}
""")
w('vote/rang', f"""
scoreboard players set #max {SB} 0
scoreboard players set #gagnant {SB} 0
""" + '\n'.join(
    f'execute unless score #exclu1 {SB} matches {n} unless score #exclu2 {SB} matches {n} if score #votes{n} {SB} > #max {SB} run scoreboard players set #gagnant {SB} {n}\n'
    f'execute if score #gagnant {SB} matches {n} run scoreboard players operation #max {SB} = #votes{n} {SB}' for n in NS_) + f"""
execute if score #gagnant {SB} matches 0 run return 0
execute if score #rang {SB} matches 1 run scoreboard players operation #exclu1 {SB} = #gagnant {SB}
execute if score #rang {SB} matches 2 run scoreboard players operation #exclu2 {SB} = #gagnant {SB}
execute store result storage sakuflemon:iles cl.n int 1 run scoreboard players get #gagnant {SB}
execute store result storage sakuflemon:iles cl.r int 1 run scoreboard players get #rang {SB}
function {P('vote/ligne_m')} with storage sakuflemon:iles cl
""")
w('vote/ligne_m', f"""
$tellraw @s ["",{{"text":" $(r). Île n°$(n) ","color":"yellow"}},{{"nbt":"noms.i$(n)","storage":"sakuflemon:iles","interpret":true,"color":"gold"}},{{"text":" — ","color":"gray"}},{{"score":{{"name":"#votes$(n)","objective":"{SB}"}},"color":"light_purple"}},{{"text":" ♥ ","color":"light_purple"}},{{"text":"[Visiter]","color":"aqua","clickEvent":{{"action":"run_command","value":"/trigger sakuflemon.ile_visiter set $(n)"}}}}]
""")
w('admin/cloturer_semaine', f"""
# /function {P('admin/cloturer_semaine')} : annonce l'ile gagnante, donne une cle rare a ses membres en ligne, remet les votes a 0
scoreboard players set #exclu1 {SB} 0
scoreboard players set #exclu2 {SB} 0
scoreboard players set #rang {SB} 1
function {P('vote/rang_admin')}
""" + '\n'.join(f'scoreboard players reset #votes{n} {SB}' for n in NS_))
w('vote/rang_admin', f"""
scoreboard players set #max {SB} 0
scoreboard players set #gagnant {SB} 0
""" + '\n'.join(
    f'execute if score #votes{n} {SB} > #max {SB} run scoreboard players set #gagnant {SB} {n}\n'
    f'execute if score #gagnant {SB} matches {n} run scoreboard players operation #max {SB} = #votes{n} {SB}' for n in NS_) + f"""
execute if score #gagnant {SB} matches 0 run return run tellraw @s {err("Aucun vote cette semaine.")}
execute store result storage sakuflemon:iles cl.n int 1 run scoreboard players get #gagnant {SB}
function {P('vote/gagnant_m')} with storage sakuflemon:iles cl
""")
w('vote/gagnant_m', f"""
$tellraw @a ["",{{"text":"✦ Île de la semaine : n°$(n) ","color":"gold","bold":true}},{{"nbt":"noms.i$(n)","storage":"sakuflemon:iles","interpret":true}},{{"text":" ! Ses membres reçoivent une clé rare.","color":"yellow"}}]
$execute as @a[tag=sakuflemon.ile.$(n)] run crates key give @s cle_rare 1
""")


# ================================================================ quetes d'ile (progres, onglet « Îles célestes »)
QUETES = [  # id, titre, description, icone, parent, cle, defi
    ('proprietaire', 'Un bout de ciel', 'Acheter sa première île', 'minecraft:oak_sapling', None, 'cle_commune', False),
    ('bapteme', 'Baptême', 'Donner un nom à son île', 'minecraft:name_tag', 'proprietaire', 'cle_commune', False),
    ('jardinier', 'Jardinier céleste', 'Changer le biome de son île', 'minecraft:cherry_sapling', 'proprietaire', 'cle_commune', False),
    ('accueil', 'Porte ouverte', 'Accueillir un premier membre', 'minecraft:oak_door', 'proprietaire', 'cle_commune', False),
    ('tribu', 'La tribu', 'Avoir 3 membres sur une île', 'minecraft:player_head', 'accueil', 'cle_rare', False),
    ('prospecteur', 'Prospecteur', 'Poser un générateur de minerai', 'minecraft:lodestone', 'proprietaire', 'cle_commune', False),
    ('archipel', 'Archipel', 'Agrandir son île avec un îlot annexe', 'minecraft:moss_block', 'proprietaire', 'cle_rare', False),
    ('magnat', 'Magnat des nuages', 'Acheter une grande île', 'minecraft:gold_block', 'proprietaire', 'cle_rare', True),
    ('explorateur', 'Touriste du ciel', 'Visiter 3 îles ouvertes', 'minecraft:spyglass', None, 'cle_commune', False),
    ('juge', 'Juré', 'Voter pour une île', 'minecraft:pink_tulip', 'explorateur', 'cle_commune', False),
    ('populaire', 'Île populaire', 'Recevoir 10 votes sur une de ses îles', 'minecraft:nether_star', 'proprietaire', 'cle_legendaire', True),
]
TRESOR = ('tresor', 'Cadeau du ciel', 'Ouvrir un tonneau lâché par le dirigeable', 'minecraft:barrel', None, 'cle_commune', False)
wj(f'data/{NS}/advancement/quetes/racine.json', {
    'display': {'icon': {'id': 'minecraft:feather'}, 'title': {'text': 'Îles célestes', 'color': 'aqua'},
                'description': {'text': 'Quêtes des îles volantes d\'Incarnam'}, 'background': 'minecraft:block/light_blue_concrete',
                'show_toast': False, 'announce_to_chat': False},
    'criteria': {'tick': {'trigger': 'minecraft:tick'}}})
for qid, titre, desc, icone, parent, cle, defi in QUETES:
    wj(f'data/{NS}/advancement/quetes/{qid}.json', {
        'parent': f'{NS}:quetes/{parent or "racine"}',
        'display': {'icon': {'id': icone}, 'title': {'text': titre}, 'description': {'text': desc + f' (récompense : {cle.replace("cle_", "clé ")})'},
                    'frame': 'challenge' if defi else 'task', 'show_toast': True, 'announce_to_chat': True},
        'criteria': {'fait': {'trigger': 'minecraft:impossible'}},
        'rewards': {'function': f'{NS}:quetes/recompense_{cle}'}})
wj(f'data/{NS}/advancement/quetes/tresor.json', {
    'parent': f'{NS}:quetes/racine',
    'display': {'icon': {'id': 'minecraft:barrel'}, 'title': {'text': TRESOR[1]}, 'description': {'text': TRESOR[2] + ' (récompense : clé commune)'},
                'frame': 'task', 'show_toast': True, 'announce_to_chat': True},
    'criteria': {'fait': {'trigger': 'minecraft:player_generates_container_loot', 'conditions': {'loot_table': f'{NS}:colis'}}},
    'rewards': {'function': f'{NS}:quetes/recompense_cle_commune'}})
# colis du dirigeable : gros butin Cobblemon (IDs verifies dans sakuflemon-loot)
def _it(nom, mini=1, maxi=1, poids=1):
    e = {'type': 'minecraft:item', 'name': f'cobblemon:{nom}', 'weight': poids}
    if maxi > 1:
        e['functions'] = [{'function': 'minecraft:set_count', 'count': {'type': 'minecraft:uniform', 'min': mini, 'max': maxi}}]
    return e
wj(f'data/{NS}/loot_table/colis.json', {'type': 'minecraft:chest', 'pools': [
    # toujours : des balls
    {'rolls': 1, 'entries': [_it('ultra_ball', 4, 8, 3), _it('quick_ball', 3, 6, 2), _it('dusk_ball', 3, 6, 2), _it('timer_ball', 3, 6, 1), _it('luxury_ball', 2, 4, 1)]},
    # toujours : bonbons / XP
    {'rolls': 1, 'entries': [_it('rare_candy', 2, 4, 3), _it('exp_candy_l', 2, 4, 3), _it('exp_candy_xl', 1, 2, 1)]},
    # toujours : soins
    {'rolls': 1, 'entries': [_it('max_potion', 2, 4, 2), _it('full_restore', 1, 3, 2), _it('max_revive', 1, 2, 1), _it('max_elixir', 1, 2, 1)]},
    # 2 objets du coffre rare du serveur (pierres, menthes, vitamines, fossiles, objets tenus...)
    {'rolls': 2, 'entries': [{'type': 'minecraft:loot_table', 'value': 'sakuflemon:coffres/rare'}]},
    # 2 vitamines / PP
    {'rolls': 2, 'entries': [_it(v, 1, 2) for v in ('hp_up', 'protein', 'iron', 'calcium', 'zinc', 'carbos', 'pp_up')]},
    # 40 % : objet de combat haut niveau
    {'rolls': 1, 'entries': [_it(o) for o in ('choice_band', 'choice_scarf', 'choice_specs', 'life_orb', 'focus_sash', 'assault_vest', 'leftovers', 'eviolite', 'weakness_policy', 'ability_capsule')],
     'conditions': [{'condition': 'minecraft:random_chance', 'chance': 0.4}]},
    # 25 % : un objet du coffre legendaire (peut contenir une Master Ball)
    {'rolls': 1, 'entries': [{'type': 'minecraft:loot_table', 'value': 'sakuflemon:coffres/legendaire'}],
     'conditions': [{'condition': 'minecraft:random_chance', 'chance': 0.25}]}]})
for cle in {q[5] for q in QUETES} | {'cle_commune'}:
    w(f'quetes/recompense_{cle}', f'crates key give @s {cle} 1\nplaysound minecraft:entity.player.levelup master @s')

# ================================================================ dirigeable (coffre lache sur une ile au hasard)
w('dirigeable/peut_etre', f"""
scoreboard players set #ciel {SB} 0
execute store result score #alea {SB} run random value 1..2
execute if score #alea {SB} matches 1 run function {P('dirigeable/lancer')}
""")
w('dirigeable/lancer', f"""
# /function {P('dirigeable/lancer')} : declenche le dirigeable tout de suite (admin)
execute if score #dg_en_cours {SB} matches 1 run return 0
scoreboard players set #essai {SB} 0
function {P('dirigeable/choisir')}
""")
w('dirigeable/choisir', f"""
scoreboard players add #essai {SB} 1
execute if score #essai {SB} matches 30.. run return 0
execute store result storage sakuflemon:iles dg.n int 1 run random value 1..{len(S)}
function {P('dirigeable/choisir_m')} with storage sakuflemon:iles dg
""")
w('dirigeable/choisir_m', f"""
$execute unless score #s$(n) {SB} matches 1 run return run function {P('dirigeable/choisir')}
$scoreboard players set #n {SB} $(n)
function {P('slots/lire')}
data modify storage sakuflemon:iles dg.s set from storage sakuflemon:iles s
scoreboard players set #dg_en_cours {SB} 1
function {P('generer/forceload_m')} with storage sakuflemon:iles dg.s
$tellraw @a ["",{{"text":"✦ Un dirigeable traverse le ciel d'Incarnam… il survole l'île n°$(n) ","color":"aqua"}},{{"nbt":"noms.i$(n)","storage":"sakuflemon:iles","interpret":true,"color":"gold"}}]
schedule function {P('dirigeable/arriver')} 60t
""")
w('dirigeable/arriver', f"""
function {P('dirigeable/poser_m')} with storage sakuflemon:iles dg.s
# coffre au point d'arrivee de l'ile : un marqueur suit le meme TP qu'un joueur
execute store result score #n {SB} run data get storage sakuflemon:iles dg.n
execute store result storage sakuflemon:iles a.n int 1 run scoreboard players get #n {SB}
function {P('dirigeable/marqueur_creer_m')} with storage sakuflemon:iles dg.s
execute as @e[type=minecraft:marker,tag=sakuflemon.colis,limit=1] run function {P('dirigeable/marqueur_m')} with storage sakuflemon:iles a
execute as @e[type=minecraft:marker,tag=sakuflemon.colis,limit=1] at @s run function {P('dirigeable/coffre')}
kill @e[type=minecraft:marker,tag=sakuflemon.colis]
schedule function {P('dirigeable/repartir')} 3600t
""")
w('dirigeable/marqueur_creer_m', f'$execute in {DIM} run summon minecraft:marker $(cx) 200 $(cz) {{Tags:["sakuflemon.colis"]}}')
w('dirigeable/marqueur_m', f"""
$scoreboard players set #n {SB} $(n)
function {P('slots/lire')}
$execute store result storage sakuflemon:iles a.t int 1 run scoreboard players get #t$(n) {SB}
$execute store result storage sakuflemon:iles a.v int 1 run scoreboard players get #v$(n) {SB}
$scoreboard players operation #rot {SB} = #r$(n) {SB}
$execute if score #p$(n) {SB} matches 1 run return run function {P('arrivee_perso/aller')} {{n:$(n)}}
function {P('aller_m')} with storage sakuflemon:iles a
function {P('aller_f')} with storage sakuflemon:iles d
""")
w('dirigeable/coffre', f"""
execute unless block ~ ~-1 ~ minecraft:air run tp @s ~ ~1 ~
execute at @s if block ~ ~-1 ~ minecraft:air run setblock ~ ~-1 ~ minecraft:barrel[facing=up]{{LootTable:"sakuflemon_iles:colis"}}
execute at @s unless block ~ ~-1 ~ minecraft:barrel run setblock ~ ~ ~ minecraft:barrel[facing=up]{{LootTable:"sakuflemon_iles:colis"}}
particle minecraft:cloud ~ ~2 ~ 1 2 1 0.05 60
playsound minecraft:entity.firework_rocket.large_blast master @a ~ ~ ~ 4
""")
# le dirigeable (Lost Sky Islands, pose tel quel) flotte AU-DESSUS de la zone constructible, puis repart
DG_Y = ZY1 + 20
DG = 'lostskyislands:common/aircraft/small_airship_1'
w('dirigeable/poser_m', f'$execute in {DIM} run place template {DG} $(cx) {DG_Y} $(cz)')
w('dirigeable/repartir', f"""
function {P('dirigeable/effacer_m')} with storage sakuflemon:iles dg.s
function {P('generer/liberer_m')} with storage sakuflemon:iles dg.s
scoreboard players set #dg_en_cours {SB} 0
""")
w('dirigeable/effacer_m', '\n'.join(
    f'$execute in {DIM} positioned $(cx) {DG_Y - 2} $(cz) run fill ~{a - 16} ~{b} ~{c - 16} ~{a - 16 + 31} ~{b + 31} ~{c - 16 + 31} minecraft:air'
    for a in (0, 32) for b in (0,) for c in (0, 32)))

# ================================================================ iles abandonnees (30 jours sans le proprietaire)
JOUR = 24 * 3600 * 20
w('abandon/jour', f"""
execute store result score #jour {SB} run time query gametime
scoreboard players set #div {SB} {JOUR}
scoreboard players operation #jour {SB} /= #div {SB}
""")
w('abandon/vu', '\n'.join(f'execute if entity @s[tag=sakuflemon.proprio.{n}] run scoreboard players operation #vu{n} {SB} = #jour {SB}' for n in NS_))
w('admin/abandons', f"""
# /function {P('admin/abandons')} : iles dont le proprietaire n'est pas venu depuis 30 jours (de fonctionnement du serveur)
function {P('abandon/jour')}
tellraw @s {{"text":"Îles abandonnées (propriétaire absent depuis 30 jours ou plus) :","color":"gold"}}
scoreboard players set #vu {SB} 0
""" + '\n'.join(
    f'scoreboard players operation #age {SB} = #jour {SB}\nscoreboard players operation #age {SB} -= #vu{n} {SB}\n'
    f'execute if score #s{n} {SB} matches 1 if score #age {SB} matches 30.. store success score #vu {SB} run tellraw @s ["",{{"text":" n°{n} ","color":"yellow"}},{{"score":{{"name":"#age","objective":"{SB}"}},"color":"red"}},{{"text":" jours ","color":"gray"}},{{"text":"[TP]","color":"aqua","clickEvent":{{"action":"run_command","value":"/function {P("admin/voir")} {{n:{n}}}"}}}},{{"text":" [Supprimer]","color":"red","clickEvent":{{"action":"suggest_command","value":"/function {P("admin/supprimer")} {{n:{n}}}"}}}}]'
    for n in NS_) + f"""
execute if score #vu {SB} matches 0 run tellraw @s {{"text":" Aucune.","color":"gray"}}
""")
w('abandon/annonce_admins', f"""
execute as @a[tag=sakuflemon.builder] run function {P('admin/abandons')}
""")

# ---------------------------------------------------------------- menus SkiesGUIs
def carte(cle, icone, slots_icone, slots_zone, nom, lore, actions, req=None):
    base = {'name': nom, 'lore': lore, 'click_actions': actions}
    if req: base['click_requirements'] = req
    return {cle: dict(item=icone, slots=slots_icone, **base),
            cle + '_zone': dict(item='minecraft:structure_void', custom_model_data=7020, slots=slots_zone, **base)}
def cmd(f, fermer=True):
    a = {'run': {'type': 'COMMAND_CONSOLE', 'commands': [f'execute as %player% at @s run function {NS}:{f}']}}
    return ({'fermer': {'type': 'CLOSE_GUI'}} | a) if fermer else a
POS = [([0], [1, 2, 3, 9, 10, 11, 12]), ([5], [6, 7, 8, 14, 15, 16, 17]),
       ([18], [19, 20, 21, 27, 28, 29, 30]), ([23], [24, 25, 26, 32, 33, 34, 35])]
SONS = {'open_actions': {'son': {'type': 'PLAYSOUND', 'sound': 'cobblemon:pc.on'}},
        'close_actions': {'son': {'type': 'PLAYSOUND', 'sound': 'cobblemon:pc.off'}}}
items = {}
icones = {1: 'minecraft:oak_sapling', 2: 'minecraft:grass_block', 3: 'minecraft:flowering_azalea'}
couleurs = {1: 'aqua', 2: 'green', 3: 'gold'}
ordre = {1: 0, 2: 1, 3: 2}
for tid, nom, r, prix, _ in TIERS:
    fr = f'{prix:,}'.replace(',', ' ')
    req = {'requirements': {'argent': {'type': 'CURRENCY', 'currency': '', 'amount': prix, 'comparison': '>='}},
           'deny_actions': {'msg': {'type': 'MESSAGE', 'message': [f'<red>Il te faut {fr} CobbleDollars.']},
                            'son': {'type': 'PLAYSOUND', 'sound': 'minecraft:block.note_block.bass'}}}
    act = {'payer': {'type': 'CURRENCY_WITHDRAW', 'currency': '', 'amount': prix}} | cmd('acheter/' + nom)
    lore = [f'<gray>Une île flottante de <white>~{2*r} blocs</white> de large', "<gray>autour d'Incarnam, choisie au hasard :",
            '<white>' + {1: "îlot, bassin, colline ou filon", 2: "ferme, plantation, cascade ou ruine", 3: "grand bâtiment, sanctuaire ou cascade"}[tid],
            '<gray>Tu y es en <green>Survie</green> : construis librement', '<gray>dans toute sa zone (96×96).', '',
            f'<gray>Jusqu\'à {MAX_ILES} îles par joueur,', f'<gray>{MAX_MEMBRES} membres par île.',
            f'<gray>Prix : <gold>{fr} CobbleDollars', '<yellow>▶ Clic pour acheter']
    items.update(carte(nom, icones[tid], *POS[ordre[tid]], f'<{couleurs[tid]}><b>{nom.capitalize()} île', lore, act, req))
items.update(carte('mes_iles', 'minecraft:ender_pearl', *POS[3], '<blue><b>Mes îles',
                   ['<gray>Liste de tes îles (et celles où tu', '<gray>es membre) : clique pour y aller.'], cmd('menu/mes_iles')))
items.update(carte('menu', 'minecraft:compass', [36], [37, 38], '<white><b>Menu', ['<gray>Retour au menu principal.'],
                   {'ouvrir': {'type': 'OPEN_GUI', 'id': 'menu'}}))
items['ouvertes'] = {'item': 'minecraft:oak_door', 'slots': [41], 'name': '<green><b>Îles ouvertes',
                     'lore': ['<gray>Les îles que leur propriétaire', '<gray>a ouvertes à tous : rejoins-en une !'],
                     'click_actions': cmd('menu/ouvertes')}
items['info'] = {'item': 'minecraft:book', 'slots': [42], 'name': '<yellow><b>Comment ça marche ?',
                 'lore': ["<gray>Chaque île apparaît sur un emplacement", "<gray>libre autour d'Incarnam, sans jamais",
                          '<gray>toucher Skyloft ni une autre île.', '', '<gray>Sur une île dont tu es membre : <green>Survie</green>.',
                          "<gray>Ailleurs à Incarnam : Aventure.", '<gray>Partage ton île : <white>Gérer</white> → Inviter,',
                          '<gray>ou ouvre-la à tous.']}
items['gerer'] = {'item': 'minecraft:writable_book', 'slots': [43], 'name': '<aqua><b>Gérer mon île',
                  'lore': ['<gray>Inviter, expulser, ouvrir ou quitter.', '<gray>Agit sur l\'île où tu te trouves.'],
                  'click_actions': {'ouvrir': {'type': 'OPEN_GUI', 'id': 'iles_gestion'}}}
items['admin'] = {'item': 'minecraft:command_block', 'slots': [44], 'name': '<red><b>Admin : gestion des îles',
                  'lore': ['<gray>Liste, TP, membres, céder,', '<gray>bloquer, libérer, supprimer.'],
                  'view_requirements': {'requirements': {'perm': {'type': 'PERMISSION', 'permission': 'sakuflemon.iles.admin'}}},
                  'click_actions': {'fermer': {'type': 'CLOSE_GUI'},
                                    'run': {'type': 'COMMAND_CONSOLE', 'commands': [f'execute as %player% run function {NS}:admin/panneau']}}}
gui = {'title': '<white><font:sakuflemon:gui></font>', 'size': 5, 'alias_commands': ['iles', 'ile'], **SONS, 'items': items}

g = {}
g.update(carte('inviter', 'minecraft:paper', *POS[0], '<aqua><b>Inviter un ami',
               ['<gray>Choisis un joueur en ligne dans le chat :', '<gray>il reçoit un bouton [Accepter].'], cmd('gestion/inviter')))
g.update(carte('ouvrir', 'minecraft:oak_door', *POS[1], '<green><b>Ouvrir / fermer',
               ['<gray>Ouverte : tout le monde peut la rejoindre', '<gray>depuis /iles → Îles ouvertes.'], cmd('gestion/ouvrir')))
g.update(carte('expulser', 'minecraft:iron_door', *POS[2], '<gold><b>Expulser un membre',
               ['<gray>Choisis un membre en ligne dans le chat.'], cmd('gestion/expulser')))
g.update(carte('quitter', 'minecraft:feather', *POS[3], '<blue><b>Quitter cette île',
               ["<gray>Tu n'en seras plus membre.", '<gray>(pas possible pour le propriétaire)'], cmd('gestion/quitter')))
g.update(carte('retour', 'minecraft:arrow', [36], [37, 38], '<white><b>Retour', ['<gray>Retour aux îles.'],
               {'ouvrir': {'type': 'OPEN_GUI', 'id': 'iles'}}))
g['bonus'] = {'item': 'minecraft:nether_star', 'slots': [41], 'name': '<light_purple><b>Bonus d\'île',
              'lore': ['<gray>Îlot annexe, générateur de minerai,', '<gray>machine de soin, biome.'],
              'click_actions': {'ouvrir': {'type': 'OPEN_GUI', 'id': 'iles_bonus'}}}
g['nommer'] = {'item': 'minecraft:name_tag', 'slots': [43], 'name': '<gold><b>Nommer l\'île',
               'lore': ['<gray>Renomme un objet à l\'enclume, tiens-le', '<gray>en main et clique : son nom devient', '<gray>celui de l\'île où tu te trouves.'],
               'click_actions': cmd('nom/nommer')}
g['membres'] = {'item': 'minecraft:player_head', 'slots': [42], 'name': '<yellow><b>Membres',
                'lore': ["<gray>Qui fait partie de l'île où tu es."], 'click_actions': cmd('gestion/membres')}
gestion = {'title': '<white><font:sakuflemon:gui></font>', 'size': 5, **SONS, 'items': g}
def bonus_carte(cle, icone, pos, titre, prix, lore, f):
    fr = f'{prix:,}'.replace(',', ' ')
    req = {'requirements': {'argent': {'type': 'CURRENCY', 'currency': '', 'amount': prix, 'comparison': '>='}},
           'deny_actions': {'msg': {'type': 'MESSAGE', 'message': [f'<red>Il te faut {fr} CobbleDollars.']},
                            'son': {'type': 'PLAYSOUND', 'sound': 'minecraft:block.note_block.bass'}}}
    act = {'payer': {'type': 'CURRENCY_WITHDRAW', 'currency': '', 'amount': prix}} | cmd(f)
    return carte(cle, icone, *POS[pos], titre, lore + ['', f'<gray>Prix : <gold>{fr} CobbleDollars', '<gray>(remboursé si impossible)', '<yellow>▶ Clic pour acheter'], act, req)
bo = {}
bo.update(bonus_carte('annexe', 'minecraft:moss_block', 0, '<aqua><b>Agrandir : îlot annexe', 25000,
                      ['<gray>Ajoute une petite île dans un coin', '<gray>libre de ta zone (3 max).', '<gray>Sur ton île, en propriétaire.'], 'bonus/annexe'))
bo.update(bonus_carte('generateur', 'minecraft:lodestone', 1, '<green><b>Générateur de minerai', 20000,
                      ['<gray>Pose une magnétite sous tes pieds :', '<gray>un minerai apparaît dessus toutes', '<gray>les 30 s (pierre → diamant). 3 max.'], 'bonus/generateur'))
bo.update(bonus_carte('soins', 'minecraft:red_bed', 2, '<gold><b>Machine de soin', 8000,
                      ['<gray>Une machine de soin Cobblemon', '<gray>à poser sur ton île.'], 'bonus/soins'))
bo.update(carte('biome', 'minecraft:cherry_sapling', *POS[3], '<blue><b>Biome de l\'île',
                ['<gray>Prairie, cerisiers, neige, désert,', '<gray>jungle, forêt, savane, marais.', '<gray>Change les couleurs et les Pokémon.', '<green>Gratuit'], cmd('biome/menu')))
bo.update(carte('retour', 'minecraft:arrow', [36], [37, 38], '<white><b>Retour', ['<gray>Retour à la gestion.'],
                {'ouvrir': {'type': 'OPEN_GUI', 'id': 'iles_gestion'}}))
bo['arrivee'] = {'item': 'minecraft:recovery_compass', 'slots': [41], 'name': '<aqua><b>Point d\'arrivée ici',
                 'lore': ['<gray>Le TP « Mes îles » t\'amènera', '<gray>exactement à cet endroit.'], 'click_actions': cmd('arrivee_perso/definir')}
bo['classement'] = {'item': 'minecraft:gold_ingot', 'slots': [43], 'name': '<gold><b>Classement des îles',
                    'lore': ['<gray>Les 3 îles les plus votées', '<gray>de la semaine.'], 'click_actions': cmd('vote/classement')}
def bonus_item(cle, icone, slot, titre, prix, lore, f):
    c = bonus_carte(cle, icone, 0, titre, prix, lore, f)[cle]
    c['slots'] = [slot]
    return {cle: c}
bo.update(bonus_item('arbre', 'minecraft:oak_sapling', 39, "<dark_green><b>Générateur d'arbre", 20000,
                     ['<gray>Pose une terre racinée sous tes pieds :', '<gray>un arbre au hasard y pousse toutes', '<gray>les 60 s si la place est libre. 3 max.'], 'bonus/arbre'))
bo.update(bonus_item('ameliorer', 'minecraft:experience_bottle', 40, '<gold><b>Améliorer un générateur', 25000,
                     ['<gray>Monte sur un générateur (minerai', "<gray>ou arbre) : niveau +1, max 5.", '<gray>Minerai : 30 s → 5 s, minerais rares,', "<gray>pierres d'évolution dès le niv. 3.", '<gray>Arbre : 60 s → 15 s.'], 'bonus/ameliorer'))
bonus_gui = {'title': '<white><font:sakuflemon:gui>\uf801\ue10b\uf802</font>', 'size': 5, **SONS, 'items': bo}
for nom, obj in (('iles', gui), ('iles_gestion', gestion), ('iles_bonus', bonus_gui)):
    with open(os.path.join(REPO, f'serveur/skiesguis/guis/{nom}.json'), 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)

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
print(len(liste), 'emplacements ; variantes', {t: len(vs) for t, vs in variantes.items()})
