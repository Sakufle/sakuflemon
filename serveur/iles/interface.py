"""Fond du menu /iles (style Noir et Blanc) a partir de teleportation.png."""
import sys, zipfile, io, json
from collections import Counter
from PIL import Image

FONT = {
'A':["01110","10001","11111","10001","10001"],'B':["11110","10001","11110","10001","11110"],
'C':["01111","10000","10000","10000","01111"],'D':["11110","10001","10001","10001","11110"],
'E':["11111","10000","11110","10000","11111"],'F':["11111","10000","11110","10000","10000"],
'G':["01111","10000","10011","10001","01111"],'H':["10001","10001","11111","10001","10001"],
'I':["11111","00100","00100","00100","11111"],'L':["10000","10000","10000","10000","11111"],
'M':["10001","11011","10101","10001","10001"],'N':["10001","11001","10101","10011","10001"],
'O':["01110","10001","10001","10001","01110"],'P':["11110","10001","11110","10000","10000"],
'R':["11110","10001","11110","10010","10001"],'S':["01111","10000","01110","00001","11110"],
'T':["11111","00100","00100","00100","00100"],'U':["10001","10001","10001","10001","01110"],
'Y':["10001","01010","00100","00100","00100"],'V':["10001","10001","10001","01010","00100"],
'0':["01110","10011","10101","11001","01110"],'1':["00100","01100","00100","00100","01110"],
'2':["11110","00001","01110","10000","11111"],'3':["11110","00001","01110","00001","11110"],
'5':["11111","10000","11110","00001","11110"],'6':["01110","10000","11110","10001","01110"],
'7':["11111","00001","00010","00100","00100"],'8':["01110","10001","01110","10001","01110"],
'9':["01110","10001","01111","00001","01110"],'4':["10010","10010","11111","00010","00010"],
'Q':["01110","10001","10101","10010","01101"],'X':["10001","01010","00100","01010","10001"],
'K':["10001","10010","11100","10010","10001"],'W':["10001","10001","10101","11011","10001"],
' ':["00000"]*5,
}
WHITE=(245,245,250,255); YELLOW=(255,220,110,255); SHADOW=(8,12,26,255)

def text(im, x, y, s, col, shadow=True):
    for ch in s:
        g = FONT[ch]
        for dy,row in enumerate(g):
            for dx,b in enumerate(row):
                if b=='1':
                    if shadow: im.putpixel((x+dx+1,y+dy+1),SHADOW)
        for dy,row in enumerate(g):
            for dx,b in enumerate(row):
                if b=='1': im.putpixel((x+dx,y+dy),col)
        x += 6

def clean(im, x0,y0,x1,y1):
    """remplace texte/ombre par la couleur majoritaire de chaque ligne"""
    for y in range(y0,y1):
        row=[im.getpixel((x,y)) for x in range(x0,x1)]
        bg=Counter(p for p in row if p not in (WHITE,YELLOW,SHADOW)).most_common(1)[0][0]
        for x in range(x0,x1):
            if im.getpixel((x,y)) in (WHITE,YELLOW,SHADOW): im.putpixel((x,y),bg)

IMAGES = {
    'iles': ('\ue109', "ILES CELESTES", {(7,17):("PETITE","15000"),(97,17):("MOYENNE","60000"),
              (7,53):("GRANDE","200000"),(97,53):("MES ILES","Y ALLER")}, "MENU"),
    'iles_gestion': ('\ue10a', "GERER MON ILE", {(7,17):("INVITER","UN AMI"),(97,17):("OUVRIR","OU FERMER"),
              (7,53):("EXPULSER","UN MEMBRE"),(97,53):("QUITTER","CETTE ILE")}, "RETOUR"),
    'iles_bonus': ('\ue10b', "BONUS D ILE", {(7,17):("AGRANDIR","25000"),(97,17):("MINERAI","20000"),
              (7,53):("SOINS","8000"),(97,53):("BIOME","GRATUIT")}, "RETOUR"),
}

def build(src, titre, cards, pill):
    im=Image.open(src).convert('RGBA')
    # echange carte orange (haut droite) et verte (bas gauche)
    a=im.crop((97,17,171,53)); b=im.crop((7,53,81,89))
    im.paste(b,(97,17)); im.paste(a,(7,53))
    bar=im.getpixel((20,4)); dark=im.getpixel((9,6))
    for y in range(5,12):
        for x in range(4,100): im.putpixel((x,y),bar)
    text(im,9,6,titre,dark,shadow=False)
    for (cx,cy),(t,b) in cards.items():
        clean(im,cx+18,cy+5,cx+72,cy+14)
        clean(im,cx+2,cy+23,cx+72,cy+32)
        text(im,cx+21,cy+7,t,WHITE)
        text(im,cx+4,cy+25,b,YELLOW)
    clean(im,26,94,62,103)
    text(im,28,96,pill,WHITE)
    return im

if __name__=='__main__':
    rpzip, out_zip, apercu_dir = sys.argv[1:4]
    zin=zipfile.ZipFile(rpzip)
    src=zin.read('assets/sakuflemon/textures/font/gui/teleportation.png')
    font=json.loads(zin.read('assets/sakuflemon/font/gui.json'))
    nouveaux={}
    for nom,(ch,titre,cards,pill) in IMAGES.items():
        im=build(io.BytesIO(src),titre,cards,pill)
        im.resize((im.width*4,im.height*4),Image.NEAREST).save(f'{apercu_dir}/menu-{nom}.png')
        buf=io.BytesIO(); im.save(buf,'PNG'); nouveaux[f'assets/sakuflemon/textures/font/gui/{nom}.png']=buf.getvalue()
        font['providers']=[p for p in font['providers'] if p.get('chars')!=[ch]]
        font['providers'].append({"type":"bitmap","file":f"sakuflemon:font/gui/{nom}.png","ascent":13,"height":204,"chars":[ch]})
    zout=zipfile.ZipFile(out_zip,'w',zipfile.ZIP_DEFLATED)
    for it in zin.infolist():
        if it.filename=='assets/sakuflemon/font/gui.json' or it.filename in nouveaux: continue
        zout.writestr(it, zin.read(it.filename))
    zout.writestr('assets/sakuflemon/font/gui.json', json.dumps(font, ensure_ascii=True))
    for k,v in nouveaux.items(): zout.writestr(k,v)
    zout.close()
