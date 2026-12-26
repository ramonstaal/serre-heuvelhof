#!/usr/bin/env python3
"""Bouwhandleiding versie 7 (A4 liggend), stap voor stap, als bouwpakket. Maten komen uit maak_tekening_v7.py."""
import pathlib, subprocess, math
HERE = pathlib.Path(__file__).resolve().parent
G = {'__file__': str(HERE/'maak_tekening_v7.py')}
exec((HERE/'maak_tekening_v7.py').read_text().split('s1 = (')[0], G)
globals().update({k: v for k, v in G.items() if not k.startswith('__') and k not in ('html','pages')})

DAK = '#d9c9a0'; BETON = '#a9a9a6'; ROOD = '#d8321f'
def mix(c, t, to=(238, 238, 236)):
    r, g, b = [int(c[i:i+2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(round(a+(bb-a)*t) for a, bb in zip((r, g, b), to))

# ---------------------------------------------------------------- isometrie per bouwstap
STAP = dict(poer=1, palen=2, ligger=3, schoor=4, koppel=5, dakbalk=6, beschot=7, rand=8, epdm=9, regel=10, rabat=11)

def iso_stage(stage, k=1/52, calls=()):
    a = b = math.radians(24)
    def raw(x, y, z):
        return (x*math.cos(a) - y*math.sin(a),
                x*math.sin(a)*math.sin(b) + y*math.cos(a)*math.sin(b) - z*math.cos(b))
    pts = [raw(x, y, z) for x in (-350, W+350) for y in (-250, D+350) for z in (-380, 3000)]
    x0 = min(p[0] for p in pts); y0 = min(p[1] for p in pts)
    x1 = max(p[0] for p in pts); y1 = max(p[1] for p in pts)
    wmm, hmm = (x1-x0)*k+10, (y1-y0)*k+10
    def pr(x, y, z):
        sx, sy = raw(x, y, z); return (5+(sx-x0)*k, 5+(sy-y0)*k)
    vis = lambda p: STAP[p] <= stage or stage >= 12
    new = lambda p: STAP[p] == stage or stage == 12
    col = lambda p, c: c if new(p) else mix(c, .6)
    o = []
    def box(xa, xb, ya, yb, zb, zt, c, part):
        if not vis(part): return
        c = col(part, c)
        q = lambda x, y, t: pr(x, y, (zt if t else zb)(y))
        o.append(poly([q(xa, yb, 0), q(xb, yb, 0), q(xb, yb, 1), q(xa, yb, 1)], c, .12))
        o.append(poly([q(xb, ya, 0), q(xb, yb, 0), q(xb, yb, 1), q(xb, ya, 1)], c, .12))
        o.append(poly([q(xb, ya, 0), q(xb, yb, 0), q(xb, yb, 1), q(xb, ya, 1)], '#000', 0, op=.2))
        o.append(poly([q(xa, ya, 1), q(xb, ya, 1), q(xb, yb, 1), q(xa, yb, 1)], c, .12))
        o.append(poly([q(xa, ya, 1), q(xb, ya, 1), q(xb, yb, 1), q(xa, yb, 1)], '#fff', 0, op=.25))
    def quad(pts3, c, part, w=.12):
        if vis(part): o.append(poly([pr(*q) for q in pts3], col(part, c), w))
    kk = lambda h: (lambda y: h)
    o.append(poly([pr(-350, -250, 0), pr(W+350, -250, 0), pr(W+350, D+350, 0), pr(-350, D+350, 0)], '#f0eee9', .1))
    def wand():
        for z0, z1 in side_rows():
            box(0, RT, SY0, SY1, kk(z0), lambda y, z1=z1: min(z1, zj(y)), RABAT, 'rabat')
        box(RT, RT+SD, SY0, SY1, kk(WZ0), kk(WZ0+SW), REGEL, 'regel')
        for y in SST: box(RT, RT+SD, y, y+SW, kk(WZ0+SW), lambda y_: zj(y_)-SW, REGEL, 'regel')
        box(RT, RT+SD, SY0, SY1, lambda y: zj(y)-SW, zj, REGEL, 'regel')
        xi = RT+SD
        for ya, yb in ((SY0, SY1), (SY1, SY0)):
            za, zb_ = WZ0, HP_A
            dy = 28
            quad([(xi, ya, za), (xi, ya+(dy if ya < yb else -dy), za),
                  (xi, yb, zb_), (xi, yb+(-dy if ya < yb else dy), zb_)][:2] +
                 [(xi, yb+(-dy if ya < yb else dy), zb_), (xi, yb, zb_)], WVB, 'regel', .1)
    for n_, (y, h, c) in enumerate(zip(PY, [HP_A, HP_V], BY)):
        if n_ == 1:
            for c_, d_ in SCHOOR_V:
                quad([(a_, BY[0]+BW/2, z) for a_, z in schoor(c_, HP_A, d_, SX)], BEAM, 'schoor')
            wand()
            for xc in TXC:
                box(xc-TW/2, xc+TW/2, SY0, SY1, kk(TZ0), kk(TZ1), BEAM, 'koppel')
                for c_, d_ in SCHOOR_D:
                    quad([(xc+TW/2, a_, z) for a_, z in schoor(c_, TZ0, d_, SYB)], BEAM, 'koppel')
        for x in PX:
            box(x, x+P, y, y+P, kk(-330), kk(0), BETON, 'poer')
            box(x, x+P, y, y+P, kk(0), kk(h), WOOD, 'palen')
        box(0, W, c-BW/2, c+BW/2, kk(h), kk(h+BH), BEAM, 'ligger')
    for c_, d_ in SCHOOR_V:
        quad([(a_, BY[1]+BW/2, z) for a_, z in schoor(c_, HP_V, d_, SX)], BEAM, 'schoor')
    for x in JX:
        box(x, x+JW, 0, D, zj, lambda y: zj(y)+JH, JOIST, 'dakbalk')
    deck = lambda y: zj(y)+JH+DECK
    if vis('beschot') and not vis('epdm'):
        corner = [(-PL, -PL), (W+PL, -PL), (W+PL, D+PL), (-PL, D+PL)]
        o.append(poly([pr(x, y, deck(y)) for x, y in corner], col('beschot', DAK), .12))
        for yy in (1220-16, 2440-16):
            o.append(line(*pr(-PL, yy, deck(yy)), *pr(W+PL, yy, deck(yy)), .12, '#7a6a3c'))
        for i in range(1, 5):
            xx = 2440*i-16
            for ya, yb in ((-PL, 1220-16), (1220-16, 2440-16), (2440-16, D+PL)):
                o.append(line(*pr(xx, ya, deck(ya)), *pr(xx, yb, deck(yb)), .12, '#7a6a3c'))
    if vis('epdm'):
        corner = [(-PL, -PL), (W+PL, -PL), (W+PL, D+PL), (-PL, D+PL)]
        o.append(poly([pr(x, y, deck(y)) for x, y in corner], col('epdm', EPDM), .12))
    lo = lambda y: inner(y)[0]; hi = lambda y: inner(y)[1]
    ob = lambda y: outer(y)[0]; ot = lambda y: outer(y)[1]
    box(-OV, W+OV, -OV, -PL, ob, ot, GREEN, 'rand')
    box(-OV, -PL, -PL, D+PL, ob, ot, GREEN, 'rand')
    box(W, W+PL, -PL, D+PL, lo, hi, GREEN2, 'rand')
    box(-PL, W+PL, D, D+PL, lo, hi, GREEN2, 'rand')
    box(W+PL, W+OV, -PL, D+PL, ob, ot, GREEN, 'rand')
    box(-OV, W+OV, D+PL, D+OV, ob, ot, GREEN, 'rand')
    if stage >= 9:
        ring = [(-OV, -OV), (W+OV, -OV), (W+OV, D+OV), (-OV, D+OV)]
        o.append(poly([pr(x, y, ztop(y)+3) for x, y in ring], 'none', .8 if stage in (9, 12) else .5, ALU if stage in (9, 12) else mix(ALU, .5)))
    for letter, p3, dx, dy in calls:
        px, py = pr(*p3); qx, qy = px+dx, py+dy
        o.append(line(px, py, qx, qy, .25, ROOD))
        o.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r=".9" fill="{ROOD}"/>')
        o.append(f'<circle cx="{qx:.2f}" cy="{qy:.2f}" r="3.4" fill="#fff" stroke="{ROOD}" stroke-width=".45"/>')
        o.append(text(qx, qy+1.3, letter, 3.6, weight=700, c=ROOD))
    return f'<svg viewBox="0 0 {wmm:.1f} {hmm:.1f}" style="width:{wmm:.1f}mm" font-family="Helvetica,Arial,sans-serif">'+''.join(o)+'</svg>'

FIGH = [72]
def fig(body, w, h, x=0, y=0, scale=1):
    scale = min(1, FIGH[0]/h, 176/w)
    return f'<svg viewBox="{x} {y} {w} {h}" style="width:{w*scale:.1f}mm" font-family="Helvetica,Arial,sans-serif">{body}</svg>'
def cap(t): return f'<div class="cap">{t}</div>'

# ---------------------------------------------------------------- detailfiguren (2D)
def d_plan(poer=True, diag=True):
    v = View(14, 12, 58)
    for x in PX:
        for y in PY:
            v.rect(x, y, P, P, BETON if poer else WOOD)
            v.o.append(f'<circle cx="{v.X(x+P/2):.2f}" cy="{v.Y(y+P/2):.2f}" r=".8" fill="#222"/>')
    if diag:
        for (xa, ya, xb, yb) in ((PX[0]+P/2, PY[0]+P/2, PX[3]+P/2, PY[1]+P/2), (PX[0]+P/2, PY[1]+P/2, PX[3]+P/2, PY[0]+P/2)):
            v.o.append(line(v.X(xa), v.Y(ya), v.X(xb), v.Y(yb), .22, ROOD, '2 1'))
        dd = round(math.hypot(PX[3]-PX[0], PY[1]-PY[0]))
        v.o.append(f'<rect x="{v.X(W/2)-42:.1f}" y="{v.Y(D/2)-5:.1f}" width="84" height="6" fill="#fff"/>')
        v.o.append(text(v.X(W/2), v.Y(D/2)-1, f'beide diagonalen {dd} mm (verschil maximaal 3 mm)', 2.8, c=ROOD))
    v.dimh([x+P/2 for x in PX], 0, -5, [f'{PX[i+1]-PX[i]}' for i in range(3)])
    v.dimv([PY[0]+P/2, PY[1]+P/2], 0, -5, [f'{PY[1]-PY[0]}'])
    v.o.append(text(v.X(0)-2, v.Y(PY[0])+1.5, 'ACHTER', 2.4, 'end', 700)); v.o.append(text(v.X(0)-2, v.Y(PY[1])+1.5, 'VOOR', 2.4, 'end', 700))
    return fig(v.svg(), 190, 62)

def d_paal():
    o = []; k = 50
    def Y(z): return 8+(3000-z)/k
    for xm, h, nm, kl in ((14, HP_A, 'ACHTERPAAL', 'C'), (46, HP_V, 'VOORPAAL', 'B')):
        o.append(poly([(xm, Y(0)), (xm+P/k, Y(0)), (xm+P/k, Y(h)), (xm, Y(h))], WOOD, .2))
        o.append(poly([(xm-2, Y(0)), (xm+P/k+2, Y(0)), (xm+P/k+2, Y(0)+2.2), (xm-2, Y(0)+2.2)], BETON, .2))
        o.append(f'<rect x="{xm-.6:.2f}" y="{Y(0)-1.2:.2f}" width="{P/k+1.2:.2f}" height="1.2" fill="#555"/>')
        o.append(text(xm+P/2/k, Y(h)-2.5, nm, 2.8, weight=700))
        o.append(text(xm+P/2/k, Y(h/2), kl, 4, weight=700, c=ROOD))
        o.append(line(xm+P/k+4, Y(0), xm+P/k+4, Y(h), .2)); o.append(text(xm+P/k+6, Y(h/2)+2, f'{h} &#8722; h', 2.8, 'start'))
    o.append(line(4, Y(0), 80, Y(0), .5))
    for i, t in enumerate(['h = hoogte bovenkant stelplaat boven bestrating.', 'Eerst meten, dan zagen.', 'Verschil voor/achter is altijd 40 mm: dat geeft het afschot.']):
        o.append(text(95, 30+i*5, t, 2.8, 'start'))
    return fig(''.join(o), 170, 68)

def d_ligger():
    v = View(14, 8, 58)
    for x in PX: v.rect(x, Z(HP_V), P, HP_V, WOOD)
    segs = [0, PX[1]+P/2, PX[2]+P/2, W]
    for i in range(3):
        v.rect(segs[i], Z(HP_V+BH), segs[i+1]-segs[i], BH, BEAM if i != 1 else mix(BEAM, .15, (255, 220, 120)))
    v.o.append(line(v.X(-200), v.Y(3000), v.X(W+200), v.Y(3000), .5))
    v.dimh([round(s) for s in segs], 3000, 6, [f'{PX[1]+75}', f'{PX[2]-PX[1]}', f'{W-PX[2]-75}'])
    v.dimh([0, W], 3000, 12)
    for s in segs[1:3]:
        v.o.append(line(v.X(s), v.Y(Z(HP_V+BH))-2, v.X(s), v.Y(Z(HP_V))+4, .3, ROOD, '1.5 1'))
    v.o.append(text(v.X(segs[1])+2, v.Y(Z(HP_V+BH))-3, 'las op hart paal', 2.4, 'start', c=ROOD))
    v.o.append(text(v.X(segs[2])+2, v.Y(Z(HP_V+BH))-3, 'las op hart paal', 2.4, 'start', c=ROOD))
    return fig(v.svg(), 190, 76)

def d_schoor():
    v = View(8, 20, 12)
    v.rect(0, 0, 150, 560, WOOD); v.rect(0, -BH, 650, BH, BEAM)
    pts = [(150, SX), (150+SX, 0), (150+SX-SOFF, 0), (150, SX-SOFF)]
    v.poly(pts, '#c9b66a', w=.3, c=ROOD)
    v.dimh([150, 150+SX], -BH, -4); v.dimv([SX, 0], 0, -5)
    v.o.append(text(v.X(430), v.Y(330), f'lange zijde {SL}', 2.8, 'start'))
    v.o.append(text(v.X(430), v.Y(330)+4, 'beide einden 45&#176;', 2.8, 'start'))
    v.o.append(text(v.X(430), v.Y(330)+8, 'zaag om-en-om uit 50 &#215; 100', 2.8, 'start'))
    
    for (px, py) in ((150+200, 0-0), (150+SX-120, 0)):
        pass
    for (px, py) in ((150, SX-SOFF/2), (150+SX-SOFF/2, 0)):
        v.o.append(f'<circle cx="{v.X(px+ (14 if px>150 else 0)):.2f}" cy="{v.Y(py):.2f}" r="1" fill="none" stroke="{ROOD}" stroke-width=".3"/>')
    return fig(v.svg(), 90, 72, -2, 0)

SL = round(SX*math.sqrt(2)); SK = round(SYB*math.sqrt(2))

def d_koppel():
    v = View(8, 6, 46)
    for y, h in zip(PY, [HP_A, HP_V]): v.rect(y, Z(h), P, h, WOOD)
    for c, h in zip(BY, [HP_A, HP_V]): v.rect(c-BW/2, Z(h+BH), BW, BH, mix(BEAM, .5))
    v.rect(SY0, Z(TZ1), SY1-SY0, TH, BEAM)
    for c, d in SCHOOR_D: v.poly([(a, Z(z)) for a, z in schoor(c, TZ0, d, SYB)], BEAM, w=.3, c=ROOD)
    v.o.append(line(v.X(-200), v.Y(3000), v.X(D+200), v.Y(3000), .5))
    v.dimh([SY0, SY0+SYB, SY1-SYB, SY1], 3000, 6)
    v.dimv([3000, Z(TZ0-SYB), Z(TZ0), Z(TZ1)], 0, -6, [f'{TZ0-SYB}', f'{SYB}', f'{TH}'])
    v.o.append(text(v.X(0), v.Y(3000)+12, 'ACHTER', 2.8, 'start', 700)); v.o.append(text(v.X(D), v.Y(3000)+12, 'VOOR', 2.8, 'end', 700))
    v.o.append(text(v.X(D/2), v.Y(Z(TZ1+TH/2))+1, 'koppelbalk 69 &#215; 169', 2.8))
    return fig(v.svg(), 90, 82, 0, 0)

def d_balken():
    v = View(6, 6, 96)
    v.rect(0, 0, W, D, '#f6f3ea')
    for c in BY: v.rect(0, c-BW/2, W, BW, BEAM, op=.6)
    for x in JX: v.rect(x, 0, JW, D, JOIST)
    v.dimh([JC[0]]+[JC[i] for i in (1, 2)], 0, -2.5, ['572', '610'])
    v.dimh([-16, W+16], D, 6, [f'{WB-32} (balkwerk {W})'])
    v.o.append(text(v.X(W/2), v.Y(BY[0])-2, 'ligger achter', 2.4, c='#fff'))
    v.o.append(text(v.X(W/2), v.Y(BY[1])-2, 'ligger voor', 2.4, c='#fff'))
    return fig(v.svg(), 112, 46)

def d_inkeping():
    v = View(6, 4, 4)
    v.rect(0, 0, 200, JH, JOIST); v.rect(60, JH-NOTCH, 69, NOTCH, '#fff')
    v.rect(60, JH-NOTCH, 69, BH, BEAM, op=.0)
    v.rect(60, JH-NOTCH, 69, NOTCH, BEAM)
    v.dimv([0, JH-NOTCH, JH], 0, -4, [f'{JH-NOTCH}', f'{NOTCH}']); v.dimh([60, 129], JH, 4, ['69'])
    v.o.append(text(v.X(100), v.Y(JH/2), 'dakbalk 44 &#215; 143, zijaanzicht', 2.8))
    return fig(v.svg(), 62, 50)

def d_platen():
    k = 170/9968; o = ['<g transform="translate(2,2)">']
    rows = [(0, 1220, [(0, 2440, 'A'), (2440, 2440, 'B'), (4880, 2440, 'C'), (7320, 2440, 'D'), (9760, 208, 'S')]),
            (1220, 1220, [(0, 2440, 'E'), (2440, 2440, 'F'), (4880, 2440, 'G'), (7320, 2440, 'H'), (9760, 208, 'S')]),
            (2440, 528, [(0, 2440, 'I'), (2440, 2440, 'I'), (4880, 2440, 'J'), (7320, 2440, 'J'), (9760, 208, 'S')])]
    for y, h, ps in rows:
        for x, w, n in ps:
            o.append(f'<rect x="{x*k:.2f}" y="{y*k:.2f}" width="{w*k:.2f}" height="{h*k:.2f}" fill="#e8dcc0" stroke="#222" stroke-width=".3"/>')
            o.append(text((x+w/2)*k, (y+h/2)*k+1, 'S' if w < 300 else f'{w} &#215; {h}', 2.4))
    o.append(f'<line x1="0" y1="{2440*k:.2f}" x2="170" y2="{2440*k:.2f}" stroke="{ROOD}" stroke-width=".6" stroke-dasharray="2 1"/>')
    o.append(text(172, 2440*k+1, '', 2))
    o.append(text(2, 2968*k+5, 'Boven = achter. Rode lijn: naad op 2440 mm met klossen K. S = stroken van 208 mm uit de 11e plaat.', 2.6, 'start'))
    o.append('</g>')
    return fig(''.join(o), 176, 58)

def d_rand():
    s = G['detail']()
    return fig(s, 235, 135, 105, 45)

def d_wand(bekleed):
    v = View(8, 6, 40)
    linkeraanzicht(v, bekleed, lab=5)
    v.dimh([D-SY1, D-SY0], 3000, 8)
    if not bekleed:
        v.dimh(sorted(D-(y+SW/2) for y in SST), 3000, 13)
    return fig(v.svg(), 90, 82, -8, 0)

def d_wanddetail():
    s = G['linkerwand_detail']()
    return fig(s, 85, 62, 25, 188)

def d_wanddoorsnede():
    s = G['linkerwand_doorsnede']()
    return fig(s, 50, 150, 348, 14)

# ---------------------------------------------------------------- onderdelen en stappen
PARTS = [  # code, aantal, naam, maat, hout, kleur
 ('A', 8, 'Betonpoer met M16 draadeind + stelplaat', '150 &#215; 150 &#215; 600', 'beton / staal', BETON),
 ('B', 4, 'Paal voor', f'150 &#215; 150, lengte {HP_V} &#8722; h', 'Douglas, fijnbezaagd', WOOD),
 ('C', 4, 'Paal achter', f'150 &#215; 150, lengte {HP_A} &#8722; h', 'Douglas, fijnbezaagd', WOOD),
 ('D', 6, 'Liggerdeel', f'69 &#215; 169: 4 &#215; {PX[1]+75} en 2 &#215; {PX[2]-PX[1]}', 'Vuren C24, geschaafd', BEAM),
 ('E', 12, 'Schoor lang', f'50 &#215; 100, {SL} mm, 45&#176; beide einden', 'Douglas, fijnbezaagd', BEAM),
 ('F', 6, 'Schoor kort', f'50 &#215; 100, {SK} mm, 45&#176; beide einden', 'Douglas, fijnbezaagd', BEAM),
 ('G', 3, 'Koppelbalk', f'69 &#215; 169, {SY1-SY0} mm', 'Vuren C24, geschaafd', BEAM),
 ('H', N, 'Dakbalk', f'44 &#215; 143, {D} mm', 'Vuren C24, geschaafd', JOIST),
 ('J', 34, 'Klos tussen de dakbalken', '44 &#215; 143, hoogte gezaagd op 98', 'Vuren C24, geschaafd', JOIST),
 ('K', 17, 'Klos onder de plaatnaad', '44 &#215; 69, lengtes zie zaagplan', 'Vuren C24, geschaafd', JOIST),
 ('L', 11, 'Dakplaat underlayment TG2', '2440 &#215; 1220 &#215; 18', 'Plaatmateriaal, messing/groef', DAK),
 ('M', 1, 'Opstaande dakrand', '44 &#215; 69, rondom (25,8 m)', 'Vuren C24, geschaafd', EDGE),
 ('N', 1, 'Dakrandplank binnen', '16 &#215; 140, rondom', 'Douglas, geschaafd', GREEN2),
 ('O', 1, 'Dakrandplank buiten', '16 &#215; 140, rondom', 'Douglas, geschaafd', GREEN),
 ('P', 1, 'EPDM dakfolie', 'ca. 3,6 &#215; 10,6 m', 'rubber', EPDM),
 ('Q', 1, 'Aluminium daktrim + 4 hoeken', 'ca. 27 m', 'aluminium', ALU),
 ('R', 1, 'Regelwerk linkerwand', f'44 &#215; 69: 2 &#215; {SY1-SY0} + {NSZ} stijlen + 3 klossen', 'Vuren, ge&iuml;mpregneerd', REGEL),
 ('S', FROWS, 'Zweeds rabat', f'11-22 &#215; 195, lengte {SY1-SY0} (2 reserve)', 'Douglas, fijnbezaagd', RABAT),
 ('T', 1, 'Windverbandband + 2 spanners', '1 rol, kruis in de linkerwand', 'verzinkt staal', WVB),
]
PN = {p[0]: p for p in PARTS}

STEPS = [
 dict(t='Poeren plaatsen', mens=2, uur='1 dag', delen=['A'], tools=['rolmaat 10 m', 'waterpas + lange rei', 'haakse / 3-4-5 methode', 'spade of grondboor', 'stabilisatiezand of snelbeton', 'stelplaatsleutel'],
  tekst=[
   f'Zet de 8 poeren in 2 rijen van 4. Hart op hart: <b>{PX[1]-PX[0]} / {PX[2]-PX[1]} / {PX[3]-PX[2]} mm</b> in de lengte, <b>{PY[1]-PY[0]} mm</b> tussen achter- en voorrij.',
   'Zet eerst touwen of een profiel uit. Leg de buitenste twee hoeken haaks vast (3-4-5) en spoor daarna alle poeren in.',
   f'Meet de diagonalen van de buitenste vier poeren: beide <b>{round(math.hypot(PX[3]-PX[0], PY[1]-PY[0]))} mm</b>. Verschil meer dan 3 mm: corrigeren.',
   'Zet de stelplaten op een gelijke hoogte met een waterpas en een lange rei. De palen krijgen straks verschillende lengtes (voor 40 mm hoger dan achter), de poeren dus allemaal op dezelfde hoogte.',
   'Vul en verdicht de gaten en laat het geheel stabiliseren. Pas als alles vast staat verder.'],
  let='Controleer de afmeting van de poeren en de ondergrond met je constructeur. Zie ook het advies over paalvoeten in de tekening (blad 6).',
  calls=[('A', (PX[3]+P/2, PY[1]+P/2, -150), 14, 16)], det=lambda: d_plan(True)+cap('Plattegrond: maten hart-op-hart in mm, 1:58')),
 dict(t='Palen op de poeren', mens=2, uur='halve dag', delen=['B', 'C'], tools=['kopschroeven Torx T40 (4 per paal)', 'waterpas of schietlood', 'tijdelijke schoren (latten)', 'handzaag of afkortzaag'],
  tekst=[f'Meet per poer de hoogte <b>h</b> van de bovenkant stelplaat boven de bestrating. Zaag daarna de palen op maat: voorpaal {HP_V} &#8722; h, achterpaal {HP_A} &#8722; h.',
   'Zet de palen op de stelplaten, met een van de zijden naar buiten gericht. Schroef elke paal met 4 tellerkopschroeven 8 &#215; 80 aan de stelplaat.',
   'Stel de palen loodrecht af in beide richtingen en zet ze tijdelijk vast met latten.',
   'Controleer na het stellen opnieuw de afstanden uit stap 1 aan de bovenzijde van de palen.',
   'Behandel de zaagvlakken met kopshoutafdichting, zeker de onderkant van de palen.'],
  let='Zaag de palen pas na het meten van h. De lengtes op de lijst zijn richtmaten: de stelplaat kan per poer verschillen.',
  calls=[('B', (PX[3]+P/2, PY[1]+P, 1300), 14, 12), ('C', (PX[2]+P/2, PY[0], 1700), -4, -17)], det=d_paal),
 dict(t='Liggers op de palen', mens=3, uur='halve dag', delen=['D'], tools=['hoogwerker of steiger', 'houtbouwschroeven', 'zware koppelstrip / paalverbinder (16 stuks)', 'waterpas'],
  tekst=[f'Leg de liggers (69 &#215; 169) bovenop de palen, in de lengte van de overkapping. Elke ligger bestaat uit 3 delen: <b>{PX[1]+75} + {PX[2]-PX[1]} + {W-PX[2]-75} mm</b>.',
   'De lassen vallen exact boven het hart van de 2e en 3e paal. Zo steunt elk deel op een paal.',
   'Zet de ligger in het midden op de paalkop (69 mm op 150 mm) en bevestig met de paalverbinders, 2 per paal; verbind ook de lassen met een koppelstrip.',
   'Controleer dat beide liggers parallel lopen en dat de hoogte voor 40 mm hoger is dan achter.'],
  let='Zwaar tilwerk: met minimaal 3 personen of met een hulpmiddel. Maak de liggers pas vast als ze waterpas liggen.',
  calls=[('D', (W/2, PY[1]+P/2, HP_V+BH), 0, -17)], det=lambda: d_ligger()+cap('Voorzijde, vanuit de tuin: lassen op het hart van de 2e en 3e paal (1:58)')),
 dict(t='Schoren voor- en achterzijde', mens=2, uur='halve dag', delen=['E'], tools=['zaag met verstek (45&#176;)', 'accuschroevendraaier', 'voorboor 5 mm', 'houtbouwschroef 8 &#215; 160 (72 stuks)'],
  tekst=[f'Zaag 12 schoren Douglas 50 &#215; 100 op <b>{SL} mm</b> (lange zijde) met 45&#176; aan beide einden, om-en-om uit de balk (zie zaagplan).',
   f'Elke schoor loopt van de zijkant van een paal naar de onderkant van de ligger: been <b>{SX} mm</b> langs paal en ligger.',
   'Plaats in elk van de 3 compartimenten 2 schoren per rij, in een V: beide kanten van het compartiment. Totaal 6 aan de voorzijde en 6 aan de achterzijde.',
   'De schoor is 50 mm dik, de ligger 69 mm. Zet alle schoren aan dezelfde kant van de ligger en de paal (19 mm verspringing). Boor voor, en schroef elk schooreinde met 2 houtbouwschroeven vast.',
   f'Controleer de vrije hoogte: onder de schoor voor {HP_V-SX} mm, achter {HP_A-SX} mm.'],
  let='De schoren zijn stabiliteit, niet decoratie. Laat schoor en verbinding beoordelen, en sla ze niet over.',
  calls=[('E', (PX[0]+P+SX/2, PY[1]+P/2+BW/2, HP_V-SX/2), 16, 20), ('E', (PX[3]-SX/2, PY[0]+BW/2+P/2, HP_A-SX/2), -16, 18)], det=lambda: d_schoor()+cap('Schoor aan paal en ligger (1:9)')),
 dict(t='Koppelbalken met schoren', mens=3, uur='halve dag', delen=['G', 'F'], tools=['balkdrager voor 69 &#215; 169 (6 stuks)', 'ankernagels of -schroeven', 'zaag met verstek (45&#176;)', 'waterpas'],
  tekst=[f'Zet een koppelbalk (69 &#215; 169, {SY1-SY0} mm) tussen achter- en voorpaal in paallijn 2, 3 en 4. Paallijn 1 (links) blijft vrij: daar komt de wand.',
   f'De bovenkant van de koppelbalk ligt op <b>{TZ1} mm</b>, gelijk met de onderkant van de achterligger. Gebruik per uiteinde een zware balkdrager aan de paal.',
   f'Zaag 6 schoren Douglas 50 &#215; 100 op <b>{SK} mm</b> (45&#176;), been {SYB} mm. Plaats er 2 per koppelbalk: 1 bij de voor- en 1 bij de achterpaal, in een V onder de balk.',
   f'Controleer de vrije hoogte: onder de koppelbalk {TZ0} mm, onder de schoor tegen de paal {TZ0-SYB} mm.'],
  let='Gebruik balkdragers met de juiste maat voor 69 mm brede balken; type en schroeven met de constructeur afstemmen.',
  calls=[('G', (TXC[1], (SY0+SY1)/2, TZ0+TH/2), 8, 18), ('F', (TXC[2]+TW/2, SY0+SYB/2, TZ0-SYB/2), 14, 14)], det=lambda: d_koppel()+cap('Doorsnede in paallijn 2, 3 of 4 (1:38)')),
 dict(t='Dakbalken leggen', mens=2, uur='halve dag', delen=['H'], tools=['zaag', 'stemijzer of decoupeerzaag voor de inkepingen', 'stormanker + houtbouwschroef 6 &#215; 160', 'waterpas'],
  tekst=[f'Leg {N} dakbalken 44 &#215; 143 van achter naar voor over de 2 liggers. Lengte {D} mm. Eerste balk aan de buitenkant, h.o.h. daarna 610 mm; de laatste balk komt op 170 mm van de voorlaatste (zie balkenplan).',
   f'Maak in elke balk op beide liggers een inkeping van 69 mm breed en <b>{NOTCH} mm diep</b> (aftekenen op de ligger zelf; de liggers staan niet gelijk hoog).',
   'Leg de balken in de inkepingen. Het dak loopt af naar de achterzijde, ca. 16 mm per meter. Dat geeft de hoogteverschil tussen de liggers automatisch.',
   'Zet elke balk vast met 1 stormanker op elke kruising en 2 houtbouwschroeven (6 &#215; 160): 36 kruisingen.',
   'Meet de h.o.h.-maten na met een lat voordat alles vast zit.'],
  let='De h.o.h.-maat 610 vanaf de rand van het beschot zorgt dat de plaatnaden op een balk vallen. Rekenen vanaf de verkeerde rand geeft naden in de lucht.',
  calls=[('H', (JX[8]+JW/2, D*.6, zj(D*.6)+JH), 6, -18)], det=lambda: '<div class="row">'+d_balken()+d_inkeping()+'</div>'+cap('Links: balkenplan van boven (1:96). Rechts: zijaanzicht van de inkeping in een dakbalk (1:4), 45 mm diep.')),
 dict(t='Klossen en dakbeschot', mens=3, uur='1 dag', delen=['J', 'K', 'L'], tools=['schroeven 5 &#215; 90 (204 stuks)', 'schroeven 4,5 &#215; 50 (500 stuks)', 'cirkelzaag', 'lijn of krijtlijn'],
  tekst=['Zaag de 34 klossen J (44 &#215; 143) eerst op <b>98 mm hoogte</b> (143 minus 45 inkeping). Plaats ze tussen de dakbalken, direct boven beide liggers: 17 per ligger, 4 schroeven per klos.',
   f'Plaats de 17 klossen K (44 &#215; 69) tussen de dakbalken onder de plaatnaad op <b>2424 mm</b> vanaf de achterkant van het balkwerk.',
   'Leg de platen L met de lange zijde haaks op de dakbalken, beginnend achter-links. Naden verspringen volgens de plaatindeling. Messing en groef in elkaar, niet aanslaan.',
   'Schroef met 4,5 &#215; 50: langs de rand h.o.h. 150 mm, in het veld h.o.h. 300 mm.',
   'Zaag de platen in de laatste rij op 528 mm. De laatste kolom (S, 208 mm) zaag je uit de 11e plaat. Op de naad op 2440 mm de messing/groef recht afzagen en op de klossen K laten steunen.'],
  let='Het beschot is niet waterdicht: leg de EPDM zo snel mogelijk, of dek het af met zeil.',
  calls=[('L', (W*.45, D*.25, deck(D*.25)), 0, -14)] if False else [('L', (W*.45, D*.25, zj(D*.25)+JH+DECK), 0, -16)], det=lambda: d_platen()+cap('Plaatindeling dakbeschot (1:58). In totaal 11 platen.')),
 dict(t='Dakrand', mens=2, uur='1 dag', delen=['M', 'N', 'O'], tools=['RVS-schroeven 4,5 &#215; 60 en 5 &#215; 100', 'cirkelzaag / afkortzaag', 'waterpas', 'kopshoutafdichting'],
  tekst=[f'Schroef de opstaande rand M (44 &#215; 69) rondom op het beschot, aan de buitenste dakbalk, 16 mm achter de rand van het beschot. Schroeven 5 &#215; 100 h.o.h. 400 mm.',
   'Monteer de <b>binnenste plank N</b> (16 &#215; 140) tegen de buitenkant van de dakbalken. Boven de plank blijft 17 mm open.',
   'Monteer daarna de <b>buitenste plank O</b> (16 &#215; 140): bovenkant gelijk met de opstaande rand, de plank sluit 17 mm over de binnenste plank (overlap 36 mm).',
   'Lassen alleen midden op een dakbalk en versprongen: de lassen van N en O vallen nooit boven elkaar. Zie zaagplan blz. 5 van de boodschappenlijst.',
   'Schroef in kleine stappen h.o.h. ca. 600 mm, 2 schroeven per punt. Behandel alle zaagvlakken.'],
  let=f'De buitenmaat wordt {WB} &#215; {DB} mm (excl. daktrim). De bovenkant van de dakrand is het hoogste punt van de overkapping: {round(HMAX)} mm.',
  k=1/85, dh=84, calls=[('N', (-PL, D*.5, outer(D*.5)[0]-40), -14, 6), ('O', (-OV, D*.5, outer(D*.5)[1]-70), -14, -12)], det=lambda: d_rand()+cap('Doorsnede dakrand aan de voorzijde (1:2)')),
 dict(t='EPDM, daktrim en afvoer', mens=2, uur='1 dag', delen=['P', 'Q'], tools=['EPDM-lijm en kit', 'roller', 'mes', 'aluminium trim met bevestiging', 'uitloop + noodoverstort'],
  tekst=['Maak het beschot stofvrij en droog. Rol de EPDM in &eacute;&eacute;n stuk uit en laat 30 minuten ontspannen.',
   'Lijm de folie op het beschot volgens de voorschriften van de leverancier, werk vanuit het midden naar de randen. Geen plooien in de vlakke delen.',
   'Zet de folie tegen en over de opstaande rand, hoeken netjes vouwen.',
   'Monteer de aluminium daktrim over de rand, met de 4 hoekstukken. Eindig met kit op de naden.',
   'Maak 2 uitlopen in de achterrand en 1 noodoverstort. Sluit aan op regenpijp (ca. 2 &#215; 3 m); het afvoerpunt kies je zelf.'],
  let='Werk bij droog weer en boven 5 &deg;C. Controleer met een emmer water of het water naar de achterzijde loopt en niet blijft staan.',
  k=1/85, dh=84, calls=[('P', (W*.5, D*.5, zj(D*.5)+JH+DECK), 0, -16), ('Q', (W+OV, D*.3, ztop(D*.3)+3), 10, -10)], det=lambda: d_rand()+cap('Doorsnede zoals stap 8, nu met EPDM (zwart) en aluminium trim')),
 dict(t='Regelwerk linkerwand', mens=2, uur='halve dag', delen=['R'], tools=['schroeven 5 &#215; 100 buitenkwaliteit', 'waterpas', 'kopshoutafdichting / impregneer', 'meetlat'],
  tekst=[f'Wand zit tussen de achter- en voorpaal in paallijn 1: <b>{SY1-SY0} mm</b> vrije maat. Meet deze na voor het zagen.',
   f'Leg de <b>onderregel</b> met de onderkant {WZ0} mm boven de bestrating, tussen de palen. Regels zijn 44 mm breed en 69 mm diep; het rabat komt aan de buitenkant.',
   f'Zet de <b>bovenregel</b> direct onder de eerste dakbalk, evenwijdig aan het afschot; vastzetten aan de dakbalk en aan de 3 klossen tussen dakbalk 1 en 2.',
   f'Plaats {NSZ} <b>stijlen</b> tussen onder- en bovenregel, h.o.h. ca. {round(SST[1]-SST[0])} mm. Elke stijl past schuin: meet, zaag, pas. De lengtes lopen van {2528} tot {2565} mm.',
   'Behandel alle zaagvlakken met impregneer. Schroef met 5 &#215; 100, schuin (tenen) door de regels in de palen en door de stijlen in de onder- en bovenregel.'],
  let='Regelwerk zit binnenin de wand en kan nat worden: gebruik ge&iuml;mpregneerd hout en behandel alle gezaagde einden.',
  dh=62, calls=[('R', (RT+SD, (SY0+SY1)/2, WZ0+SW/2), 14, 18)], det=lambda: '<div class="row">'+d_wand(False)+'<div class="cap" style="align-self:center">Linkerwand van buiten, rabat weggelaten (1:40). Het gestippelde windverbandband komt pas in stap 11.</div></div>'),
 dict(t='Windverband en rabat', mens=2, uur='1 dag', delen=['T', 'S'], tools=['bandspanner', 'ankernagels voor het band', 'RVS-schroeven 5 &#215; 50 (160 stuks)', 'voorboor 3 mm', 'kopshoutafdichting'],
  tekst=['<b>Windverband</b>: leg het geperforeerde band kruislings (X) over de binnenzijde van het regelwerk, van de benedenhoek van de ene paal naar de bovenhoek van de andere. Uiteinden over de palen heen slaan.',
   'Zet het band aan beide einden vast met ankernagels, span met de bandspanner tot het strak staat, en nagel overal waar het een regel kruist.',
   f'<b>Rabat</b>: begin onderaan en werk naar boven. {FROWS} rijen van {SY1-SY0} mm, horizontaal, werkend {RW} mm per plank. Buitenkant gelijk met de buitenzijde van de palen.',
   'Boor voor en schroef elke plank op elke stijl en op de onder- en bovenregel met RVS-schroeven 5 &#215; 50.',
   'Zaag de bovenste rij schuin langs de dakbalk: het verloop is ca. 40 mm over de wandlengte.'],
  let=f'Onderkant van de wand {WZ0} mm boven de bestrating. Het overstek voor de voorpaal ({OH} mm) blijft open. Rabat niet te strak tegen de palen schroeven: het hout werkt.',
  dh=62, calls=[('S', (0, (SY0+SY1)/2, 1200), -16, -4), ('T', (RT+SD, (SY0+SY1)/2, 1400), 16, -4)], det=lambda: '<div class="row">'+d_wand(True)+d_wanddetail()+'</div>'+cap('Links: wand van buiten (1:35). Rechts: bovenaanzicht bij de achterpaal (1:5).')),
 dict(t='Afwerking en controle', mens=2, uur='1-2 dagen', delen=[], tools=['kwast of spuit', 'beits of olie voor buiten', 'kopshoutafdichting'],
  tekst=['Zet alle kopse kanten (zaagvlakken) en alle bevestigingsgaten in de impregneer of beits.',
   'Beits of olie Douglas en vuren. Gebruik hiervoor een product voor buiten en volg de tussentijden van de fabrikant.',
   'Controleer alle schroefverbindingen, balkdragers en stormankers. Draai los gekomen schroeven na.',
   'Controleer de waterafvoer met een emmer water en de noodoverstort.',
   'Meet na de eerste storm en na een jaar de strakheid van het windverbandband en span zo nodig bij.'],
  let='Dit is een voorstel en geen constructieve berekening. Laat schoren, verbindingen, paalvoeten en eventuele sedum of zonnepanelen vooraf beoordelen.',
  calls=[], det=lambda: ''),
]

# ---------------------------------------------------------------- pagina's
def part_row(code, n=None):
    p = PN[code]
    return (f'<tr><td><span class="code" style="background:{p[5]}">{code}</span></td><td><b>{p[1] if n is None else n}&times;</b></td>'
            f'<td>{p[2]}<br><small>{p[3]}</small></td></tr>')
CSS = '''@page{size:A4 landscape;margin:0}html,body{margin:0;padding:0}body{font:9pt Helvetica,Arial,sans-serif;color:#1a1a1a}
.page{width:297mm;height:210mm;box-sizing:border-box;padding:11mm 12mm 9mm;break-after:page;position:relative;overflow:hidden}
.page:last-child{break-after:auto}
h1{font-size:22pt;margin:0 0 2mm}h2{font-size:12pt;margin:3mm 0 1.5mm}h3{font-size:10pt;margin:0 0 1mm}
.top{display:flex;align-items:flex-end;gap:5mm;border-bottom:.5mm solid #222;padding-bottom:2mm;margin-bottom:3mm}
.nr{font-size:38pt;font-weight:700;line-height:.9}.ttl{font-size:17pt;font-weight:700;padding-bottom:1mm}
.meta{margin-left:auto;font-size:8.5pt;text-align:right;color:#444}
.grid{display:grid;grid-template-columns:182mm 1fr;gap:6mm}
.l svg{display:block;max-width:100%;height:auto}.cap{font-size:7.5pt;color:#555;margin:.5mm 0 1.5mm}
.row{display:flex;gap:4mm}
table{border-collapse:collapse;width:100%}td,th{padding:.9mm 1.2mm;vertical-align:top;border-bottom:.2mm solid #ccc;text-align:left}
.code{display:inline-block;min-width:6mm;text-align:center;font-weight:700;border:.3mm solid #222;border-radius:50%;padding:.4mm 1.2mm;color:#111}
ol{margin:0;padding-left:5mm}ol li{margin-bottom:1.6mm;line-height:1.28}
.box{border:.3mm solid #222;padding:1.8mm 2.2mm;margin-bottom:2.5mm}.warn{border-color:#d8321f;background:#fdf1ef}
.foot{position:absolute;left:12mm;right:12mm;bottom:5mm;font-size:7.5pt;color:#666;display:flex;justify-content:space-between}
small{color:#555}.x{font-size:8pt}.tools{font-size:8pt;margin-top:1mm}
.sw{display:inline-block;width:3.4mm;height:3.4mm;border:.2mm solid #222;vertical-align:-.5mm;margin-right:1.4mm}
'''
def page(body, nr, tot=17):
    return f'<div class="page">{body}<div class="foot"><span>Overkapping Heuvelhof 27 &middot; bouwhandleiding versie 7 &middot; indicatief, geen constructieberekening</span><span>blad {nr}/{tot}</span></div></div>'

pages = []
# ---- 1 voorblad
cov = iso_stage(12, 1/36)
pages.append(page(f'''<div class="top"><div class="ttl" style="font-size:24pt">Bouwhandleiding overkapping</div><div class="meta">Heuvelhof 27 &middot; versie 7<br>palen, dak en linkerzijde dicht</div></div>
<div class="grid" style="grid-template-columns:1fr 100mm"><div class="l">{cov}</div><div>
<h2>Wat je bouwt</h2><p>Een open overkapping van <b>{WB} &times; {DB} mm</b> (buitenmaat), <b>{round(HMAX)} mm</b> hoog op het hoogste punt, verdeeld in <b>3 compartimenten</b>.
8 Douglas palen op betonpoeren dragen 2 liggers, daarop een plat dak met 18 dakbalken, 18 mm dakplaat, EPDM en een Douglas dakrand. Alleen de <b>linkerzijde</b> is dicht met Zweeds rabat; voor, achter en rechts blijven open.</p>
<h2>Zo gebruik je deze handleiding</h2>
<ol><li>Lees blad 2 (houtsoorten), 3 (gereedschap en voorbereiding) en 4 (volgorde).</li><li>Werk de 12 stappen in volgorde af. Elke stap noemt de onderdelen (letters in een cirkel), het gereedschap en wat je moet controleren.</li><li>De zaagmaten staan in de boodschappenlijst; de tekeningen in het ontwerp (6 bladen A3).</li></ol>
<div class="box"><b>Mensen en tijd</b><br>2 personen, voor zware delen (liggers, dak) 3. Inschatting: 5 tot 7 werkdagen, exclusief drogen van beton en afwerklagen.</div>
<div class="box warn"><b>Laat vooraf beoordelen</b><br>Dit ontwerp is een voorstel. Schoren, verbindingen, paalvoeten, en de vraag of een vergunning nodig is, moeten door een constructeur en het Omgevingsloket worden getoetst voor je begint.</div>
</div></div>''', 1))

# ---- 2 houtsoorten
def hout_rows():
    soorten = [
     ('Douglas, fijnbezaagd of geschaafd (buitenkant, weer en wind)', WOOD, ['B', 'C', 'E', 'F', 'S', 'N', 'O'],
      'Van nature redelijk duurzaam. Gebruik je voor alles wat nat wordt en zichtbaar is: palen, rabat, dakrand en de schoren (open, onder het dak maar in de weer). Kopshout en onderkant van de palen extra afwerken.'),
     ('Vuren C24, geschaafd (constructie onder het dak)', BEAM, ['D', 'G', 'H', 'J', 'K', 'M'],
      'Sterkteklasse C24. Zit onder of onder de randen van het dak, dus droog maar wel buiten: beits of verf voor buiten aanbevolen, kopshout afwerken.'),
     ('Vuren, geïmpregneerd (binnenin de wand)', REGEL, ['R'],
      'Regelwerk van de linkerwand: zit achter het rabat waar vocht in kan komen. Gezaagde uiteinden na het zagen bijwerken met impregneer.'),
     ('Plaat, folie, metaal en beton', DAK, ['L', 'P', 'Q', 'T', 'A'],
      'Underlayment TG2 (messing/groef) is geen weerbestendig materiaal: afdekken met EPDM, in de tussentijd met zeil. Staal en aluminium zijn al verzinkt of gecoat.')]
    h = ''
    for naam, kl, codes, uitleg in soorten:
        h += f'<tr><td colspan="5" style="background:{mix(kl,.65)};border-top:.4mm solid #222"><b>{naam}</b><br><small>{uitleg}</small></td></tr>'
        for c in codes:
            p = PN[c]
            aant = {'M': '25,8 m', 'N': '51,7 m (2 lagen samen)', 'O': '51,7 m (2 lagen samen)', 'P': '1', 'Q': '27 m', 'T': '1 rol'}.get(c, str(p[1]))
            h += f'<tr><td style="width:8mm"><span class="code" style="background:{p[5]}">{c}</span></td><td>{p[2]}</td><td>{p[3]}</td><td>{p[4]}</td><td style="text-align:right">{aant}</td></tr>'
    return h
pages.append(page(f'''<div class="top"><div class="ttl">Houtsoorten en onderdelen</div><div class="meta">Welk hout waar, met onderdeelcode</div></div>
<table style="font-size:8.2pt"><tr><th></th><th>Onderdeel</th><th>Maat</th><th>Materiaal</th><th style="text-align:right">Aantal</th></tr>{hout_rows()}</table>''', 2))

# ---- 3 gereedschap en voorbereiding
pages.append(page(f'''<div class="top"><div class="ttl">Gereedschap en voorbereiding</div><div class="meta">voor je begint</div></div>
<div class="grid" style="grid-template-columns:1fr 1fr 1fr;gap:8mm">
<div><h2>Gereedschap</h2><ul style="margin:0;padding-left:5mm;line-height:1.5"><li>Rolmaat 10 m, rei van 3 m, waterpas, schietlood of laser</li><li>Haakse (of 3-4-5 methode met touw)</li><li>Afkortzaag of cirkelzaag, verstekzaag 45&deg;</li><li>Accuschroevendraaier, bits Torx T40 en T25, voorboor 3 / 5 mm</li><li>Stemijzer of decoupeerzaag</li><li>Bandspanner, kniptang, EPDM-roller, mes</li><li>Trap of steiger, hijsband</li><li>Spade of grondboor, stampers</li><li>Kwast, emmer, kit en lijmpistool</li></ul></div>
<div><h2>Voorbereiding</h2><ol><li>Controleer het ontwerp op de erfgrens en vergunningsplicht (Omgevingsloket).</li><li>Laat paalvoeten en schoren beoordelen voor je poeren stort.</li><li>Leg het hout plat, droog en waterpas, en laat het acclimatiseren.</li><li>Zaag alleen na het meten op locatie, vooral de palen, de bovenste rabatrij en de stijlen.</li><li>Leg de zaagplannen uit de boodschappenlijst op de bouwplaats.</li><li>Plan droge dagen voor stap 7 tot en met 9.</li></ol></div>
<div><h2>Veiligheid</h2><ol><li>Draag werkhandschoenen, bril en bij zagen gehoorbescherming.</li><li>Zet palen altijd tijdelijk vast voordat je loslaat.</li><li>Liggers en dakbalken: nooit alleen tillen.</li><li>Werk met een stabiele steiger of trap.</li><li>Haal los gekomen schroeven direct weg.</li><li>Laat tijdens werk op hoogte geen gereedschap op het dak liggen.</li></ol></div>
</div>
<div class="box warn" style="margin-top:6mm"><b>Let op:</b> de maten (hoogte van de stelplaten, plaatsing van de palen) bepaal je op de bouwplaats. Meet na, meet nogmaals.</div>''', 3))

# ---- 4 overzicht volgorde
vol = ''.join(f'<div style="display:inline-block;width:62mm;margin:0 3mm 2mm 0;vertical-align:top"><div style="font-weight:700;margin-bottom:.5mm">{i+1}. {s["t"]}</div>{iso_stage(i+1, 1/155)}</div>' for i, s in enumerate(STEPS))
pages.append(page(f'''<div class="top"><div class="ttl">Overzicht: de 12 stappen</div><div class="meta">nieuw onderdeel = kleur, bestaand = grijs</div></div>{vol}''', 4))

# ---- 5..16 stappen
for i, s in enumerate(STEPS):
    n = i+1
    delen = ''.join(part_row(c) for c in s['delen'])
    FIGH[0] = s.get('dh', 58)
    iso = iso_stage(n, s.get('k', 1/60), s['calls'])
    det = s['det']()
    blok = f'''<div class="top"><div class="nr">{n}</div><div class="ttl">{s['t']}</div><div class="meta">{s['mens']} personen &middot; ca. {s['uur']}</div></div>
<div class="grid"><div class="l">{iso}{det}</div>
<div>{('<div class="box"><h3>Onderdelen</h3><table>'+delen+'</table></div>') if delen else ''}
<div class="box"><h3>Gereedschap en bevestiging</h3><div class="tools">{' &middot; '.join(s['tools'])}</div></div>
<ol>{''.join(f'<li>{t}</li>' for t in s['tekst'])}</ol>
<div class="box warn" style="margin-top:2mm"><b>Let op:</b> {s['let']}</div></div></div>'''
    pages.append(page(blok, 4+n))

# ---- 17 controle
chk = ['8 poeren op gelijke hoogte, diagonalen gelijk (&le; 3 mm)', 'Palen loodrecht en parallel, alle schroeven in de stelplaat', 'Liggers waterpas, lassen op hart paal, verbinders vast',
       '12 schoren voor/achter + 6 schoren onder de koppelbalken vast met 2 schroeven per einde', '3 koppelbalken op 2590 mm, in balkdragers', '18 dakbalken, h.o.h. 610, stormankers op 36 kruisingen',
       'Klossen J en K op hun plaats, plaatnaden op balken of klossen', 'Dakrand: lassen versprongen, bovenkant gelijk met opstaande rand', 'EPDM zonder plooien, trim en kit dicht',
       'Water loopt naar de achterkant, noodoverstort aanwezig', 'Windverband strak, kruis van onder- naar bovenhoek', 'Rabat horizontaal, bovenste rij schuin gezaagd', 'Alle zaagvlakken en kopshout behandeld']
pages.append(page(f'''<div class="top"><div class="ttl">Controlelijst</div><div class="meta">afvinken voor oplevering</div></div>
<div class="grid" style="grid-template-columns:1fr 1fr;gap:10mm"><div><ul style="list-style:none;padding:0;margin:0;line-height:1.9;font-size:9.5pt">{''.join(f'<li>&#9744; {c}</li>' for c in chk)}</ul></div>
<div><h2>Onderhoud</h2><ul style="line-height:1.6"><li>Na de eerste storm en na een jaar: windverband nasteken en schroeven controleren.</li><li>Elk jaar: dakafvoer, bladvanger en noodoverstort schoonmaken.</li><li>Elke 2 tot 4 jaar: beits of olie vernieuwen (afhankelijk van het product).</li><li>Na zware sneeuw: dak vegen (geen scherp gereedschap op de EPDM).</li></ul>
<div class="box warn"><b>Niet in dit pakket</b><br>Constructieberekening van schoren en verbindingen, en vergunning- of buurmanscheck. Boodschappenlijst, zaagplannen en tekeningen: zie de aparte PDF&rsquo;s van versie 7.</div></div></div>''', 17))

html = f'<!doctype html><html lang="nl"><meta charset="utf-8"><title>Bouwhandleiding overkapping v7</title><style>{CSS}</style>'+''.join(pages)+'</html>'
(HERE/'bouwhandleiding_v7.html').write_text(html)
subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless', '--disable-gpu', '--no-pdf-header-footer',
                f'--print-to-pdf={HERE/"bouwhandleiding_v7.pdf"}', (HERE/'bouwhandleiding_v7.html').as_uri()], check=True, capture_output=True)
print('klaar', len(pages))
