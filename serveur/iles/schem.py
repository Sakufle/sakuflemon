"""Lecture de schematics (.schematic MCEdit legacy ou .schem Sponge v2/v3) -> {(x,y,z): 'minecraft:bloc[props]'}"""
import gzip, struct, json, os

def lire_nbt(data):
    i = 0
    def u(f, n):
        nonlocal i; v = struct.unpack(f, data[i:i + n])[0]; i += n; return v
    def s():
        nonlocal i; n = u('>H', 2); v = data[i:i + n].decode('utf-8', 'replace'); i += n; return v
    def p(t):
        nonlocal i
        if t == 1: return u('>b', 1)
        if t == 2: return u('>h', 2)
        if t == 3: return u('>i', 4)
        if t == 4: return u('>q', 8)
        if t == 5: return u('>f', 4)
        if t == 6: return u('>d', 8)
        if t == 7: n = u('>i', 4); v = data[i:i + n]; i += n; return v
        if t == 8: return s()
        if t == 9: et = u('>b', 1); n = u('>i', 4); return [p(et) for _ in range(n)]
        if t == 10:
            o = {}
            while True:
                tt = u('>b', 1)
                if tt == 0: return o
                k = s(); o[k] = p(tt)
        if t == 11: n = u('>i', 4); return [u('>i', 4) for _ in range(n)]
        if t == 12: n = u('>i', 4); return [u('>q', 8) for _ in range(n)]
        raise ValueError(t)
    t = u('>b', 1); s(); return p(t)

RENOMMES = {'minecraft:grass': 'minecraft:short_grass', 'minecraft:grass_path': 'minecraft:dirt_path'}
_LEG = None
def legacy():
    global _LEG
    if _LEG is None:
        _LEG = json.load(open(os.path.join(os.path.dirname(__file__), 'legacy.json')))['blocks']
    return _LEG

def varints(b):
    out, v, sh = [], 0, 0
    for x in b:
        v |= (x & 0x7f) << sh
        if x & 0x80: sh += 7
        else: out.append(v); v, sh = 0, 0
    return out

def lire(path):
    raw = open(path, 'rb').read()
    root = lire_nbt(gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw)
    if 'Schematic' in root: root = root['Schematic']          # Sponge v3
    W, H, L = root['Width'], root['Height'], root['Length']
    blocs = {}
    if 'Blocks' in root and isinstance(root['Blocks'], (bytes, bytearray)):   # MCEdit legacy
        ids, data = root['Blocks'], root['Data']
        add = root.get('AddBlocks')
        leg = legacy()
        for idx in range(W * H * L):
            bid = ids[idx]
            if add: bid |= ((add[idx >> 1] >> (0 if idx & 1 else 4)) & 0xF) << 8
            if bid == 0: continue
            st = leg.get(f'{bid}:{data[idx] & 0xF}') or leg.get(f'{bid}:0')
            if not st or st == 'minecraft:air': continue
            nom, _, pr = st.partition('[')
            nom = RENOMMES.get(nom, nom)
            y, r = divmod(idx, W * L); z, x = divmod(r, W)
            blocs[(x, y, z)] = nom + ('[' + pr if pr else '')
    else:                                                       # Sponge
        b = root['Blocks'] if 'Blocks' in root and isinstance(root['Blocks'], dict) else root
        pal = b['Palette']; inv = {v: k for k, v in pal.items()}
        vals = varints(b.get('BlockData') or b.get('Data'))
        for idx, v in enumerate(vals):
            st = inv[v]
            if st in ('minecraft:air', 'minecraft:structure_void', 'minecraft:cave_air'): continue
            y, r = divmod(idx, W * L); z, x = divmod(r, W)
            blocs[(x, y, z)] = st
    return blocs

def recadrer(blocs):
    xs = [p[0] for p in blocs]; ys = [p[1] for p in blocs]; zs = [p[2] for p in blocs]
    mx, my, mz = min(xs), min(ys), min(zs)
    b = {(x - mx, y - my, z - mz): s for (x, y, z), s in blocs.items()}
    return b, (max(xs) - mx + 1, max(ys) - my + 1, max(zs) - mz + 1)

NON_SOL = ('leaves', 'log', 'water', 'lava', 'grass', 'flower', 'poppy', 'dandelion', 'torch', 'sapling', 'vine', 'fern')
def point_arrivee(blocs, size):
    """colonne pleine la plus proche du centre : (x, y_sol, z) local, y_sol = bloc sur lequel on se tient"""
    W, H, L = size; cx, cz = W // 2, L // 2
    hauts = {}
    for (x, y, z), s in blocs.items():
        if any(k in s for k in NON_SOL): continue
        if y > hauts.get((x, z), -1): hauts[(x, z)] = y
    best = None
    for (x, z), y in hauts.items():
        if (x, y + 1, z) in blocs or (x, y + 2, z) in blocs: continue
        d = (x - cx) ** 2 + (z - cz) ** 2
        if best is None or d < best[0]: best = (d, x, y, z)
    return best[1:]

def lire_structure(path):
    """structure vanilla .nbt -> (blocs, size)"""
    raw = open(path, 'rb').read()
    root = lire_nbt(gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw)
    pal = root['palette'] if 'palette' in root else root['palettes'][0]
    noms = []
    for c in pal:
        pr = c.get('Properties')
        noms.append(c['Name'] + ('[' + ','.join(f'{k}={v}' for k, v in pr.items()) + ']' if pr else ''))
    blocs = {}
    global JIGSAW
    JIGSAW = sum(1 for b in root['blocks'] if noms[b['state']].startswith('minecraft:jigsaw'))
    for b in root['blocks']:
        n = noms[b['state']]
        if n in ('minecraft:air', 'minecraft:structure_void') or n.startswith('minecraft:jigsaw'): continue
        blocs[tuple(b['pos'])] = n
    return blocs, tuple(root['size'])

if __name__ == '__main__':
    # python schem.py <fichiers .nbt/.schem/.schematic> -> taille et point d'arrivee (JSON)
    import sys
    out = {}
    for f in sys.argv[1:]:
        if f.endswith('.nbt'): b, size = lire_structure(f)
        else: b, size = recadrer(lire(f))
        try: arr = point_arrivee(b, size)
        except Exception: arr = None
        out[os.path.basename(f)] = {'taille': list(size), 'arrivee': list(arr) if arr else None,
                                    'jigsaw': JIGSAW if f.endswith('.nbt') else 0,
                                    'autres': sorted({x.split('[')[0] for x in b.values() if not x.startswith('minecraft:')})}
    print(json.dumps(out, separators=(',', ':')).replace('},', '},\n'))
