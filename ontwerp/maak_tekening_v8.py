#!/usr/bin/env python3
"""Versie 8: uitgekleed. Palen, dak, alleen de linkerzijde dicht met Zweeds rabat; schoren en windverband (6 x A3). Maten in mm."""
import pathlib, subprocess, math
HERE = pathlib.Path(__file__).resolve().parent

WB, DB = 10000, 3000                     # buitenmaat incl. dakrandplanken (excl. daktrim)
W, D = WB-64, DB-64                     # balkwerk: 2 x 16 mm plank rondom
P, OH = 150, 295                        # paal, overstek voorzijde
PX = [round(i*(W-P)/3) for i in range(4)]              # linkerkant palen
PY = [0, D-OH-P]                        # achterrij, voorrij
BW, BH = 69, 169                        # ligger
JW, JH = 44, 143                        # dakbalk
# h.o.h. 610 vanaf de rand van het beschot (-16): plaatnaden (2440 / 1220) vallen op het hart van een balk
JC = [JW/2] + [610*i-16 for i in range(1,17)] + [W-JW/2]
JX = [c-JW/2 for c in JC]; N = len(JX)
HP_V, HP_A = 2630, 2590                 # paalhoogte voor / achter
BY = [P/2, PY[1]+P/2]                   # hart liggers
NOTCH, DECK, TRIM = 45, 18, 69
def zj(y): return HP_A+BH-NOTCH + (HP_V-HP_A)*(y-BY[0])/(BY[1]-BY[0])   # onderkant dakbalk
def ztop(y): return zj(y)+JH+DECK+TRIM
PL, PH = 16, 140                        # Douglas boeiplank
OV = 2*PL                               # dakrand steekt 32 mm buiten het balkwerk
IN_T, IN_B = JH-17, -14                 # binnenplank t.o.v. onderkant balk
def inner(y): return zj(y)+IN_B, zj(y)+IN_T
def outer(y): return ztop(y)-PH, ztop(y)
HMAX = ztop(D+OV)
assert HMAX <= 3000

WOOD, BEAM, JOIST, DK, EDGE = '#d4bf70', '#8a7a42', '#bb4a38', '#6d94c0', '#e4ecd8'
INK = '#1a1a1a'
RABAT, REGEL = '#c9925a', '#9aa873'
# --- linkerwand: Zweeds rabat tussen de linker palen, buitenkant vlak met de paalzijde, regelwerk binnen ---
RT, RH, RW = 22, 195, 175                  # rabat: dikte max, plankbreedte, werkend
SW, SD = 44, 69                            # regel: aanzicht x diepte
WZ0 = 100                                  # onderkant wand boven de bestrating
SY0, SY1 = P, PY[1]                        # wand tussen achter- en voorpaal
FROWS = 16                                 # bovenste rij schuin langs de dakbalk zagen
NSZ = 5
SST = [SY0+i*(SY1-SY0-SW)/(NSZ-1) for i in range(NSZ)]
def side_rows():
    z0 = WZ0
    for r in range(FROWS):
        z1 = WZ0+RH+RW*r
        yield z0, z1
        z0 = z1
assert WZ0+RH+RW*(FROWS-1) >= zj(SY1)          # bovenste plank reikt tot onder de dakbalk

# --- stabiliteit ---
SB = 100                                   # schoor Douglas 50 x 100 (100 = hoogte in het vlak, 50 = dikte)
SOFF = round(SB*math.sqrt(2))              # maat van de schoor langs paal of balk
SX, SYB = 600, 500                         # been van de schoor: langsrichting / dwarsrichting
TW, TH = 69, 169                           # koppelbalk voor-achter
TZ1 = HP_A; TZ0 = TZ1-TH                   # boven- en onderkant koppelbalk
PXV = [PX[0], PX[1], PX[2]+1500]              # voorpalen: rechter paal weg, die links ervan 1,5 m naar rechts
PXR = [PX, PXV]                              # per rij: achter, voor
TLIJN = [1]                            # paallijnen 2, 3 en 4 met koppelbalk (lijn 1 = linkerwand met windverband)
TXC = [PX[i]+P/2 for i in TLIJN]
# schoren voor- en achterrij: (paalzijde, richting) -- in alle 3 compartimenten
SCHOOR_V = [(PX[i]+P,1) for i in range(3)] + [(PX[i],-1) for i in range(1,4)]
SCHOOR_F = [(PXV[0]+P,1), (PXV[1],-1), (PXV[1]+P,1), (PXV[2],-1), (PXV[2]+P,1)]   # voorrij, incl. schoor onder de uitkraging
SCHOOR_D = [(SY0,1),(SY1,-1)]              # per koppelbalk
def schoor(c,top,d,been):
    """hoekpunten (positie, hoogte); c = paalzijde, top = onderkant balk"""
    return [(c,top-been),(c+d*been,top),(c+d*(been-SOFF),top),(c,top-been+SOFF)]
WVB = '#4a5660'                            # windverbandband
GREEN, GREEN2, ALU, EPDM = '#8fe05a', '#6fbf45', '#c5c9cc', '#3d3f42'

def line(x1,y1,x2,y2,w=.18,c=INK,dash=''):
    return f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}"/>'
def text(x,y,s,size=2.8,anchor='middle',weight=400,rot=0,c=INK):
    t = f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot else ''
    return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{c}"{t}>{s}</text>'
def poly(pts, fill='none', w=.18, c=INK, dash='', op=1):
    p = ' '.join(f'{x:.2f},{y:.2f}' for x,y in pts)
    return f'<polygon points="{p}" fill="{fill}" fill-opacity="{op}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}" stroke-linejoin="round"/>'

class View:
    def __init__(s, ox, oy, scale): s.ox, s.oy, s.k, s.o = ox, oy, 1/scale, []
    def X(s,u): return s.ox+u*s.k
    def Y(s,v): return s.oy+v*s.k      # v omlaag
    def rect(s,u,v,w,h,fill='none',**kw): s.poly([(u,v),(u+w,v),(u+w,v+h),(u,v+h)],fill,**kw)
    def poly(s,pts,fill='none',**kw): s.o.append(poly([(s.X(u),s.Y(v)) for u,v in pts],fill,**kw))
    def dimh(s,us,v,off,labels=None):
        """maatketting horizontaal; off = afstand in papier-mm t.o.v. v"""
        y = s.Y(v)+off
        s.o.append(line(s.X(us[0]),y,s.X(us[-1]),y))
        for u in us:
            x=s.X(u); s.o.append(line(x,s.Y(v)+(1.5 if off>0 else -1.5),x,y+(1.5 if off>0 else -1.5),.1,'#666'))
            s.o.append(line(x-1,y+1,x+1,y-1,.35))
        for i,(a,b) in enumerate(zip(us,us[1:])):
            s.o.append(text((s.X(a)+s.X(b))/2,y-1,labels[i] if labels else f'{round(b)-round(a)}'))
    def dimv(s,vs,u,off,labels=None):
        x = s.X(u)+off
        s.o.append(line(x,s.Y(vs[0]),x,s.Y(vs[-1])))
        for v in vs:
            y=s.Y(v); s.o.append(line(s.X(u)+(1.5 if off>0 else -1.5),y,x+(1.5 if off>0 else -1.5),y,.1,'#666'))
            s.o.append(line(x-1,y+1,x+1,y-1,.35))
        for i,(a,b) in enumerate(zip(vs,vs[1:])):
            ym=(s.Y(a)+s.Y(b))/2
            s.o.append(text(x-1,ym,labels[i] if labels else f'{abs(round(b)-round(a))}',rot=-90))
    def svg(s): return ''.join(s.o)

def Z(z): return 3000-z   # hoogte -> v

def kruis(v,a,b,z0,z1):
    for p0,p1 in [((a,z0),(b,z1)),((a,z1),(b,z0))]:
        v.o.append(line(v.X(p0[0]),v.Y(Z(p0[1])),v.X(p1[0]),v.Y(Z(p1[1])),.55,WVB,'2.4 .7'))

def schoren_voor(v, h=HP_V, M=lambda x: x, op=1, lijst=SCHOOR_F):
    for c,d in lijst:
        v.poly([(M(a),Z(z)) for a,z in schoor(c,h,d,SX)],BEAM,op=op)

def front():
    v = View(40, 26, 35)
    # achterpalen die niet achter een voorpaal staan zijn lichter getekend
    for x in PX:
        if x not in PXV: v.rect(x,Z(HP_A),P,HP_A,'#ece4c4')
    for x in PXV: v.rect(x,Z(HP_V),P,HP_V,WOOD)
    v.rect(0,Z(HP_V+BH),W,BH,BEAM)
    schoren_voor(v)
    b,t = inner(D+PL); v.rect(-PL,Z(t),W+2*PL,t-b,GREEN2)
    b,t = outer(D+OV); v.rect(-OV,Z(t),W+2*OV,PH,GREEN)
    v.rect(-OV-2,Z(t+3),W+2*OV+4,43,ALU)
    v.o.append(line(v.X(-300),v.Y(3000),v.X(W+300),v.Y(3000),.6))
    for i in range(len(PXV)-1):
        m=(PXV[i]+P+PXV[i+1])/2
        v.o.append(f'<rect x="{v.X(m)-27:.2f}" y="{v.Y(1700)-6:.2f}" width="54" height="15" fill="#fff" fill-opacity=".92"/>')
        v.o.append(text(v.X(m),v.Y(1700),f'COMPARTIMENT {i+1}',4,weight=700))
        v.o.append(text(v.X(m),v.Y(1700)+6,f'vrije breedte ca. {PXV[i+1]-PXV[i]-P} mm',3))
    ch=[0]
    for x in PXV: ch += [x,x+P]
    v.dimh(sorted(set(ch+[W])),3000,7)
    v.dimh([x+P/2 for x in PXV]+[W],3000,13)
    v.dimh([0,W],3000,19)
    v.dimh([-OV,W+OV],3000,25)
    bk = inner(D+PL)[0]
    v.dimv([3000,Z(HP_V),Z(bk),Z(HMAX)],-OV,-8,['2630',f'{round(bk-HP_V)}',f'{round(HMAX-bk)}'])
    v.dimv([3000,Z(HMAX)],-OV,-17,[f'{round(HMAX)} (max. 3000)'])
    return v.svg()

def side():
    v = View(60, 155, 35)
    for z0,z1 in side_rows():          # linkerwand, zichtbaar door de open zijde
        v.poly([(SY0,Z(z0)),(SY1,Z(z0)),(SY1,Z(min(z1,zj(SY1)))),(SY0,Z(min(z1,zj(SY0))))],RABAT,op=.75)
    for y,h in zip(PY,[HP_A,HP_V]):
        v.rect(y,Z(h),P,h,WOOD)
    for c,h in zip(BY,[HP_A,HP_V]): v.rect(c-BW/2,Z(h+BH),BW,BH,BEAM)
    v.rect(SY0,Z(TZ1),SY1-SY0,TH,BEAM)
    for c,d in SCHOOR_D: v.poly([(a,Z(z)) for a,z in schoor(c,TZ0,d,SYB)],BEAM)
    def band(y0,y1,fn,fill): v.poly([(y0,Z(fn(y0)[1])),(y1,Z(fn(y1)[1])),(y1,Z(fn(y1)[0])),(y0,Z(fn(y0)[0]))],fill)
    band(-PL,D+PL,inner,GREEN2); band(-OV,D+OV,outer,GREEN)
    band(-OV-2,D+OV+2,lambda y:(ztop(y)-40,ztop(y)+3),ALU)
    v.o.append(line(v.X(-300),v.Y(3000),v.X(D+300),v.Y(3000),.6))
    v.dimh([0,P,PY[1],PY[1]+P,D],3000,7)
    v.dimh([0,D],3000,14)
    v.dimh([-OV,D+OV],3000,20)
    v.dimv([3000,Z(HP_A)],-OV,-8)
    v.dimv([3000,Z(ztop(-OV))],-OV,-17)
    v.dimv([3000,Z(HP_V)],D+OV,9)
    v.dimv([3000,Z(HMAX)],D+OV,18)
    v.o.append(text(v.X(0),v.Y(3000)+26,'ACHTER',3,'start',700))
    v.o.append(text(v.X(D),v.Y(3000)+26,'VOOR (tuinzijde)',3,'end',700))
    v.o.append(text(v.X(D/2),v.Y(Z(ztop(D/2)))-3,'&#8592; afschot ca. 16 mm/m naar achter',3))
    return v.svg()

def plan_linkerwand(v):
    v.rect(0,SY0,RT,SY1-SY0,RABAT)
    for y in SST: v.rect(RT,y,SD,SW,REGEL)

def plan_posts():
    v = View(40, 40, 40)
    v.rect(-OV,-OV,W+2*OV,D+2*OV,'none')
    v.rect(0,0,W,D,'none',dash='2 1.2')
    for yy,c in zip(PY,BY): v.rect(0,c-BW/2,W,BW,'none',dash='1 1',c='#555')
    for y,xs in zip(PY,PXR):
        for x in xs: v.rect(x,y,P,P,WOOD)
    plan_linkerwand(v)
    v.o.append(text(v.X(RT+SD)+3,v.Y(1400),'rabat linkerwand',2.6,rot=-90))
    for xc in TXC:
        v.rect(xc-TW/2,SY0,TW,SY1-SY0,BEAM)
        v.o.append(text(v.X(xc)-3,v.Y(1900),'koppelbalk',2.6,rot=-90))
    for i in range(len(PXV)-1):
        m=(PXV[i]+P+PXV[i+1])/2
        v.o.append(text(v.X(m),v.Y(1400),f'COMPARTIMENT {i+1}',3.6,weight=700))
        v.o.append(text(v.X(m),v.Y(1400)+5,f'{PXV[i+1]-PXV[i]-P} mm vrij aan de voorzijde',2.8))
    v.dimh([x+P/2 for x in PX],0,-6)
    v.dimh([x+P/2 for x in PXV]+[W],D,9)
    v.dimh([0,W],0,-12)
    v.dimh([-OV,W+OV],0,-17)
    v.dimv([0,BY[0],BY[1],D],0,-8,['75',f'{round(BY[1]-BY[0])}',f'{round(D-BY[1])}'])
    v.dimv([0,D],0,-16)
    v.dimv([-OV,D+OV],0,-22)
    v.dimv([PY[1]+P,D],W,8,[f'{OH}'])
    return v.svg()

def plan_roof():
    v = View(40, 153, 40)
    v.rect(0,0,W,D,'#f6f3ea')
    for c in BY: v.rect(0,c-BW/2,W,BW,BEAM,op=.55)
    for x in JX: v.rect(x,0,JW,D,JOIST)
    for y,xs in zip(PY,PXR):
        for x in xs: v.rect(x,y,P,P,'none',dash='1 .8')
    for a,wd,c in [(PL,PL,GREEN2),(OV,PL,GREEN)]:
        v.rect(-a,-a,W+2*a,wd,c); v.rect(-a,D+a-wd,W+2*a,wd,c)
        v.rect(-a,-a+wd,wd,D+2*a-2*wd,c); v.rect(W+a-wd,-a+wd,wd,D+2*a-2*wd,c)
    v.dimh([JC[1],JC[2]],0,-6,['h.o.h. 610'])
    v.dimh([-OV,W+OV],0,-12,[f'{WB}'])
    v.dimv([-OV,D+OV],0,-8,[f'{DB}'])
    v.o.append(text(v.X(0),v.Y(D)+6,f'{N} dakbalken 44 &#215; 143, h.o.h. 610 mm (eerste vak 572, laatste 170), op 2 liggers 69 &#215; 169 (45 mm ingekeept)',3,'start'))
    return v.svg()

def iso():
    a,b = math.radians(24), math.radians(24)
    k = 1/45
    def pr(x,y,z):   # camera rechtsvoor, boven
        sx = x*math.cos(a) - y*math.sin(a)
        sy = x*math.sin(a)*math.sin(b) + y*math.cos(a)*math.sin(b) - z*math.cos(b)
        return (75+(sx+1250)*k, 112+sy*k)
    o=[]
    def box(x0,x1,y0,y1,zb,zt,col):  # zb, zt: functies van y
        c=lambda x,y,t: pr(x,y,(zt if t else zb)(y))
        o.append(poly([c(x0,y1,0),c(x1,y1,0),c(x1,y1,1),c(x0,y1,1)],col,.15))
        o.append(poly([c(x1,y0,0),c(x1,y1,0),c(x1,y1,1),c(x1,y0,1)],col,.15))
        o.append(poly([c(x1,y0,0),c(x1,y1,0),c(x1,y1,1),c(x1,y0,1)],'#000',0,op=.22))
        o.append(poly([c(x0,y0,1),c(x1,y0,1),c(x1,y1,1),c(x0,y1,1)],col,.15))
        o.append(poly([c(x0,y0,1),c(x1,y0,1),c(x1,y1,1),c(x0,y1,1)],'#fff',0,op=.25))
    o.append(poly([pr(-350,-250,0),pr(W+350,-250,0),pr(W+350,D+350,0),pr(-350,D+350,0)],'#e9e7e2',.1))
    k_=lambda h: (lambda y: h)
    def quad(pts,col,w=.15): o.append(poly([pr(*q) for q in pts],col,w))
    def linkerwand_iso():
        for z0,z1 in side_rows():
            box(0,RT,SY0,SY1,k_(z0),lambda y,z1=z1: min(z1,zj(y)),RABAT)
        box(RT,RT+SD,SY0,SY1,k_(WZ0),k_(WZ0+SW),REGEL)
        for y in SST: box(RT,RT+SD,y,y+SW,k_(WZ0+SW),lambda y_: zj(y_)-SW,REGEL)
        box(RT,RT+SD,SY0,SY1,lambda y: zj(y)-SW,zj,REGEL)
    for n_,(y,h,c) in enumerate(zip(PY,[HP_A,HP_V],BY)):
        if n_==1:
            for c_,d_ in SCHOOR_V: quad([(a,BY[0]+BW/2,z) for a,z in schoor(c_,HP_A,d_,SX)],BEAM)
            linkerwand_iso()
            for xc in TXC:
                box(xc-TW/2,xc+TW/2,SY0,SY1,k_(TZ0),k_(TZ1),BEAM)
                for c_,d_ in SCHOOR_D: quad([(xc+TW/2,a,z) for a,z in schoor(c_,TZ0,d_,SYB)],BEAM)
        for x in PXR[n_]: box(x,x+P,y,y+P,k_(0),k_(h),WOOD)
        box(0,W,c-BW/2,c+BW/2,k_(h),k_(h+BH),BEAM)
    for c_,d_ in SCHOOR_F:
        quad([(a,BY[1]+BW/2,z) for a,z in schoor(c_,HP_V,d_,SX)],BEAM)
    lo=lambda y: inner(y)[0]; hi=lambda y: inner(y)[1]
    ob=lambda y: outer(y)[0]; ot=lambda y: outer(y)[1]
    deck=lambda y: zj(y)+JH+DECK
    o.append(poly([pr(x,y,deck(y)) for x,y in [(-PL,-PL),(W+PL,-PL),(W+PL,D+PL),(-PL,D+PL)]],EPDM,.15))
    box(-OV,W+OV,-OV,-PL,ob,ot,GREEN)           # achter
    box(-OV,-PL,-PL,D+PL,ob,ot,GREEN)           # links
    box(W,W+PL,-PL,D+PL,lo,hi,GREEN2)
    box(-PL,W+PL,D,D+PL,lo,hi,GREEN2)
    box(W+PL,W+OV,-PL,D+PL,ob,ot,GREEN)
    box(-OV,W+OV,D+PL,D+OV,ob,ot,GREEN)
    ring=[(-OV,-OV),(W+OV,-OV),(W+OV,D+OV),(-OV,D+OV)]
    o.append(poly([pr(x,y,ztop(y)+3) for x,y in ring],'none',1.0,ALU))
    return ''.join(o)

def detail():
    v = View(130, 0, 2)
    v.oy = 62 + 87/2                      # v = -z, z=0 is bovenkant dakbalk
    def box(u0,u1,z0,z1,fill): v.rect(u0,-z1,u1-u0,z1-z0,fill)
    box(0,260,-JH,0,JOIST); box(-PL,260,0,DECK,DK)
    box(-PL,-PL+JW,DECK,DECK+TRIM,EDGE)
    box(-PL,0,-17-PH,-17,GREEN2)
    top = DECK+TRIM
    box(-OV,-PL,top-PH,top,GREEN)
    def path(pts,w,c): v.o.append('<polyline points="'+' '.join(f'{v.X(u):.2f},{v.Y(-z):.2f}' for u,z in pts)+f'" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>')
    path([(260,DECK+1),(29,DECK+1),(29,top+1),(-OV-1,top+1),(-OV-1,top-30)],1.0,'#111')
    path([(5,top+3.5),(-OV-4,top+3.5),(-OV-4,top-40),(-OV-1,top-45)],1.1,'#8d9499')
    v.o.append(line(v.X(260),v.Y(-DECK)-5,v.X(260),v.Y(JH)+5,.2,'#666','3 1.5'))
    v.dimh([-OV,-PL,0],JH+14+3,8,['16','16'])
    v.dimh([-PL,-PL+JW],-top,-9,['44'])
    v.dimv([-(top-PH),-top],-OV,-9,['140'])
    v.dimv([17+PH,17],-OV,-20,['140'])
    v.dimv([17,0],-OV,-9,['17'])
    v.dimv([17+PH,JH],-OV,-9,['14'])
    v.dimv([-DECK,-top],52,0,['69'])
    v.dimv([0,-DECK],90,0,['18'])
    v.dimv([JH,0],232,0,['143'])
    # (aanwijspunt, tekst, hoogte van het label), gesorteerd van boven naar beneden
    notes=[((-12,top+5),'Aluminium daktrim (profiel schematisch)',62),
           ((20,66),'Opstaande rand 44 &#215; 69 (vuren)',74),
           ((-24,48),'Buitenste plank 16 &#215; 140, bovenkant gelijk met opstaande rand',86),
           ((140,DECK+1),'EPDM: over beschot, tegen en over de rand',98),
           ((160,DECK/2),'Underlayment 18 mm, 16 mm buiten de balk',112),
           ((160,-70),'Dakbalk 44 &#215; 143',140),
           ((-8,-120),'Binnenste plank 16 &#215; 140, tegen de balk',165)]
    for (u,z),t,ty in notes:
        v.o.append(line(v.X(u),v.Y(-z),272,ty-1,.2,'#444'))
        v.o.append(f'<circle cx="{v.X(u):.2f}" cy="{v.Y(-z):.2f}" r=".7" fill="#111"/>')
        v.o.append(text(274,ty,t,3.1,'start'))
    v.o.append(text(40,228,'Doorsnede aan de voorzijde; rondom dezelfde opbouw (aan de zijkanten tegen de buitenste dakbalk).',3.2,'start'))
    v.o.append(text(40,235,'Overlap van de twee planken: 36 mm. Boven de binnenste plank blijft 17 mm open, afgedekt door de buitenste plank.',3.2,'start'))
    v.o.append(text(40,242,'Bevestigen met RVS-schroeven. Buitenmaat dakrand: 10000 &#215; 3000 mm (excl. daktrim).',3.2,'start'))
    return v.svg()

def linkeraanzicht(v, bekleed, lab=19):
    """linkerwand gezien van buiten (links): voorzijde links in beeld"""
    M=lambda y: D-y
    if bekleed:
        for z0,z1 in side_rows():
            v.poly([(M(SY0),Z(z0)),(M(SY1),Z(z0)),(M(SY1),Z(min(z1,zj(SY1)))),(M(SY0),Z(min(z1,zj(SY0))))],RABAT)
    else:
        v.poly([(M(SY0),Z(WZ0)),(M(SY1),Z(WZ0)),(M(SY1),Z(WZ0+SW)),(M(SY0),Z(WZ0+SW))],REGEL)
        v.poly([(M(SY0),Z(zj(SY0))),(M(SY1),Z(zj(SY1))),(M(SY1),Z(zj(SY1)-SW)),(M(SY0),Z(zj(SY0)-SW))],REGEL)
        for y in SST:
            v.poly([(M(y),Z(WZ0+SW)),(M(y+SW),Z(WZ0+SW)),(M(y+SW),Z(zj(y+SW)-SW)),(M(y),Z(zj(y)-SW))],REGEL)
        kruis(v,M(SY1),M(SY0),WZ0,HP_A)
    for y,h in zip(PY,[HP_A,HP_V]): v.rect(M(y+P),Z(h),P,h,WOOD)
    for c,h in zip(BY,[HP_A,HP_V]): v.rect(M(c)-BW/2,Z(h+BH),BW,BH,BEAM)
    for a,b,fn,col in [(-PL,D+PL,inner,GREEN2),(-OV,D+OV,outer,GREEN)]:
        v.poly([(M(a),Z(fn(a)[1])),(M(b),Z(fn(b)[1])),(M(b),Z(fn(b)[0])),(M(a),Z(fn(a)[0]))],col,op=1 if col==GREEN else .45)
    v.o.append(line(v.X(-200),v.Y(3000),v.X(D+200),v.Y(3000),.6))
    v.o.append(text(v.X(M(D)),v.Y(3000)+lab,'voor',2.8,'start',700))
    v.o.append(text(v.X(M(0)),v.Y(3000)+lab,'achter',2.8,'end',700))

def linkerwand_doorsnede():
    """verticale doorsnede halverwege de wand, gezien van voren; links = buiten"""
    v=View(372,26,20)
    y=D/2; zb=zj(y)
    v.rect(0,Z(HP_A),P,HP_A,'none',dash='1.5 1')                 # paal erachter
    for z0,z1 in side_rows():
        if z0>=zb: break
        t=min(z0+RH,zb)
        v.poly([(-RT,Z(z0)),(-11,Z(z0)),(-11,Z(z0+20)),(0,Z(z0+20)),(0,Z(t)),(-RT,Z(t))],RABAT,w=.12)
    v.rect(0,Z(WZ0+SW),SD,SW,REGEL); v.rect(0,Z(zb),SD,SW,REGEL)
    v.rect(0,Z(zb-SW),SD,zb-SW-WZ0-SW,'#e3e8d6')
    v.rect(0,Z(zb+JH),JW,JH,JOIST); v.rect(JW,Z(zb+JH),260,JH,JOIST,op=.25)
    v.rect(-PL,Z(zb+JH+DECK),JW+260+PL,DECK,DK)
    b,t=inner(y); v.rect(-PL,Z(t),PL,t-b,GREEN2)
    b,t=outer(y); v.rect(-OV,Z(t),PL,PH,GREEN)
    v.o.append(line(v.X(-250),v.Y(3000),v.X(320),v.Y(3000),.6))
    v.dimv([3000,Z(WZ0),Z(zb)],-RT,-9,[f'{WZ0}',f'ca. {round(zb-WZ0)}'])
    v.o.append(text(v.X(-RT)-11,v.Y(Z(1100)),'buiten',2.6,'end'))
    v.o.append(text(v.X(P)+2,v.Y(Z(700)),'binnen',2.6,'start'))
    return v.svg()

def linkerwand_detail():
    """bovenaanzicht bij de achterpaal, 1:5"""
    v=View(40,196,5); L=110
    v.rect(0,0,P,P,WOOD)
    v.rect(0,P,RT,L,RABAT)
    v.rect(RT,P,SD,SW,REGEL);     v.dimh([0,RT,RT+SD,P],P+L,6)
    v.dimv([P,P+SW],P,7)
    v.o.append(text(v.X(-4),v.Y(P+L/2),'BUITEN',2.6,rot=-90,weight=700))
    v.o.append(text(v.X(P/2),v.Y(0)-3,'achterpaal',2.6))
    v.o.append(text(v.X(RT+SD)+2,v.Y(P+L-10),f'volgende stijl op {round(SST[1]-SST[0])} h.o.h.',2.4,'start'))
    return v.svg()

def blad_linkerwand():
    T=lambda x,y,t: text(x,y,t,3.6,'start',700)
    a=View(32,28,25); linkeraanzicht(a,True)
    a.dimh([D-SY1,D-SY0],3000,7)
    a.dimh([0,D],3000,13)
    a.dimv([3000,Z(WZ0),Z(zj(SY1))],-OV,-6)
    a.dimv([3000,Z(zj(SY0))],D+OV,6)
    b=View(186,28,25); linkeraanzicht(b,False)
    b.dimh(sorted(D-(y+SW/2) for y in SST),3000,7)
    notes=[f'Zweeds rabat Douglas 11-22 &#215; 195, horizontaal, werkend {RW} mm: {FROWS} rijen van {SY1-SY0} mm tussen de achter- en voorpaal.',
           'Buitenkant van het rabat ligt gelijk met de buitenzijde van de palen; de palen blijven aan de voorkant zichtbaar.',
           f'Regelwerk 44 &#215; 69 ge&#239;mpregneerd, 69 mm in de diepte: onderregel, {NSZ} stijlen (h.o.h. ca. {round(SST[1]-SST[0])}) en een schuine bovenregel.',
           'De bovenregel volgt het afschot en komt tegen de buitenste dakbalk. Vastzetten aan 3 klossen tussen de eerste twee dakbalken.',
           'De bovenste rij rabat schuin zagen langs de dakbalk (ca. 40 mm verloop over de wandlengte).',
           f'Onderkant wand {WZ0} mm boven de bestrating. Het overstek voor de voorpaal ({OH} mm) blijft open.',
           'Windverband: gekruist band op de binnenkant van het regelwerk, uiteinden op de palen. Zie ook blad 6.']
    return (T(16,19,'LINKERWAND, GEZIEN VAN BUITEN (1:25)')+a.svg()
           +T(170,19,'REGELWERK EN WINDVERBAND, VAN BUITEN, RABAT WEGGELATEN (1:25)')+b.svg()
           +T(340,19,'DOORSNEDE (1:20)')+linkerwand_doorsnede()
           +T(16,183,'DETAIL BIJ ACHTERPAAL, BOVENAANZICHT (1:5)')+linkerwand_detail()
           +''.join(text(150,196+i*6.2,t,3.1,'start') for i,t in enumerate(notes)))

def blad_schoren():
    T=lambda x,y,t: text(x,y,t,3.6,'start',700)
    grond=lambda v,a,b: v.o.append(line(v.X(a),v.Y(3000),v.X(b),v.Y(3000),.5))
    o=''
    # A voorrij
    v=View(24,24,50)
    for x in PXV: v.rect(x,Z(HP_V),P,HP_V,WOOD)
    v.rect(0,Z(HP_V+BH),W,BH,BEAM); schoren_voor(v); grond(v,-200,W+200)
    v.dimh([x+P/2 for x in PXV]+[W],3000,6)
    v.dimv([3000,Z(HP_V-SX),Z(HP_V)],W,7)
    o+=v.svg()
    # B achterrij, gezien vanuit de tuin
    v=View(24,108,50)
    for x in PX: v.rect(x,Z(HP_A),P,HP_A,WOOD)
    v.rect(0,Z(HP_A+BH),W,BH,BEAM); schoren_voor(v,HP_A,lijst=SCHOOR_V); grond(v,-200,W+200)
    v.dimh([PX[0]+P,PX[0]+P+SX,PX[1]-SX,PX[1]],3000,6)
    v.dimv([3000,Z(HP_A-SX),Z(HP_A)],W,7)
    o+=v.svg()
    # C dwarsdoorsnede paallijn 3 en 4
    v=View(255,24,35)
    for y,h in zip(PY,[HP_A,HP_V]): v.rect(y,Z(h),P,h,WOOD)
    for c,h in zip(BY,[HP_A,HP_V]): v.rect(c-BW/2,Z(h+BH),BW,BH,BEAM)
    v.rect(SY0,Z(TZ1),SY1-SY0,TH,BEAM)
    for c,d in SCHOOR_D: v.poly([(a,Z(z)) for a,z in schoor(c,TZ0,d,SYB)],BEAM)
    v.poly([(0,Z(zj(0))),(D,Z(zj(D))),(D,Z(zj(D)+JH)),(0,Z(zj(0)+JH))],JOIST,op=.35)
    grond(v,-200,D+200)
    v.dimh([SY0,SY0+SYB,SY1-SYB,SY1],3000,6)
    v.dimv([3000,Z(TZ0-SYB),Z(TZ0),Z(TZ1)],0,-6)
    v.o.append(text(v.X(0),v.Y(3000)+12,'achter',2.8,'start',700)); v.o.append(text(v.X(D),v.Y(3000)+12,'voor',2.8,'end',700))
    o+=v.svg()
    # D linkerwand, gezien van buiten
    v=View(252,145,40)
    linkeraanzicht(v,False,lab=5)
    o+=v.svg()
    # E detail schoor 1:10
    v=View(335,162,10)
    v.rect(0,0,150,900,WOOD); v.rect(0,-BH,750,BH,BEAM)
    pts=[(150,SX),(150+SX,0),(150+SX-SOFF,0),(150,SX-SOFF)]
    v.poly(pts,'#c9b66a')
    v.dimh([150,150+SX],-BH,-4); v.dimv([SX,0],0,-5)
    v.o.append(text(v.X(520),v.Y(430),f'lange zijde {round(SX*math.sqrt(2))}',2.8))
    v.o.append(text(v.X(520),v.Y(430)+4,f'korte zijde {round((SX-SOFF)*math.sqrt(2))}',2.8))
    v.o.append(text(v.X(520),v.Y(430)+8,'beide einden 45&#176;',2.8))
    o+=v.svg()
    notes=[f'Schoren Douglas 50 &#215; 100: achterrij 6, voorrij 5 (waarvan 1 onder de uitkraging), been {SX} mm, in het vlak van de ligger.',
           f'Vrije hoogte onder de schoorvoet: voor {HP_V-SX} mm, achter {HP_A-SX} mm. Midden in een compartiment de volle hoogte.',
           f'Alleen paallijn 2 (voor-achter): koppelbalk 69 &#215; 169 tussen de palen, bovenkant {TZ1} mm, met 2 schoren (been {SYB} mm).',
           f'Onder de koppelbalk is de hoogte {TZ0} mm; bij de paal onder de schoor {TZ0-SYB} mm.',
           'Paallijn 1 (linkerwand): gekruist windverbandband op de binnenkant van het regelwerk, uiteinden op de palen, strak gespannen.',
           'Het dakbeschot, vastgeschroefd volgens het schroefpatroon, en de stormankers brengen de windkracht naar deze lijnen.',
           'LET OP: dit is een voorstel, niet berekend. Laat schoren, verbindingen en vooral de paalvoeten (stelplaat op draadeind) beoordelen.']
    return (o+T(16,18,'A. VOORRIJ: SCHOREN, vanuit de tuin (1:50)')+T(16,101,'B. ACHTERRIJ: SCHOREN, vanuit de tuin (1:50)')
        +T(236,18,'C. PAALLIJN 2: KOPPELBALK + SCHOREN (1:35)')+T(236,138,'D. LINKERWAND, WINDVERBAND (1:40)')
        +T(328,138,'E. DETAIL SCHOOR (1:10)')
        +''.join(text(16,224+i*5.6,t,3,'start') for i,t in enumerate(notes)))

ROWH = 4.35
def table(x,y,cols,rows,widths):
    o=[]; yy=y
    for r,row in enumerate([cols]+rows):
        xx=x
        for cell,wd in zip(row,widths):
            o.append(text(xx+1.5,yy,cell,2.9,'start',700 if r==0 else 400)); xx+=wd
        o.append(line(x,yy+1.3,x+sum(widths),yy+1.3,.3 if r==0 else .1)); yy+=ROWH
    return ''.join(o)

def sheet(nr, title, scale, body):
    frame = f'<rect x="8" y="8" width="404" height="281" fill="none" stroke="{INK}" stroke-width=".5"/>'
    tb = (line(8,271,412,271,.5)
      + text(12,279,'Overkapping achtertuin &#8212; Heuvelhof 27 &#8212; versie 8',4.5,'start',700)
      + text(12,285,'Voorlopig ontwerp, niet constructief getoetst. Maten in mm; in het werk controleren.',2.8,'start')
      + text(240,279,title,4,'start',700)
      + text(240,285,f'Schaal {scale} (A3, 100% afdrukken)  |  19-12-2026',2.8,'start')
      + text(408,282,f'Blad {nr}/6',4,'end',700))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">{frame}{body}{tb}</svg>'

s1 = (text(16,20,'3D-IMPRESSIE VERSIE 8 (palen, dak en linkerwand)',4,'start',700) + iso()
  + text(16,188,'MATERIAALSTAAT (indicatief, netto lengtes, excl. zaagverlies)',3.6,'start',700)
  + table(16,195,['Onderdeel','Doorsnede','Aantal','Lengte'],[
      ['Staander voor (zie punt 4)','150 &#215; 150','3','2630 &#8722; poer'],
      ['Staander achter (zie punt 4)','150 &#215; 150','4','2590 &#8722; poer'],
      ['Liggerdeel (las boven paal)','69 &#215; 169','5','zie palenplan'],
      ['Dakbalk','44 &#215; 143',f'{N}',f'{D}'],
      ['Underlayment TG2','2440 &#215; 1220 &#215; 18','11 pl.','&#8212;'],
      ['Opstaande dakrand','44 &#215; 69','&#8212;','25,8 m'],
      ['Dakrandplank Douglas, 2 lagen','16 &#215; 140','&#8212;','51,7 m'],
      ['Aluminium daktrim + 4 hoeken','&#8212;','&#8212;','ca. 27 m'],
      ['Dakbedekking, bv. EPDM','&#8212;','1','ca. 3,6 &#215; 10,6 m'],
      ['Betonpoer','150 &#215; 150','7','600'],
      ['Zweeds rabat linkerwand','11-22 &#215; 195',f'{FROWS}',f'{SY1-SY0}'],
      ['Wandregels linkerwand','44 &#215; 69','&#8212;','zie lijst'],
      ['Schoren, Douglas','50 &#215; 100','13','11x 849 / 2x 707'],
      ['Koppelbalk voor-achter','69 &#215; 169','1',f'{SY1-SY0}']],[56,38,16,34])
  + text(182,192,'AANDACHTSPUNTEN VOOR UITVOERING',3.6,'start',700)
  + ''.join(text(182,200+i*5.6,s,2.9,'start') for i,s in enumerate([
      '1. Stabiliteit: schoren, koppelbalken en windverband volgens blad 6 (voorstel, laten beoordelen).',
      f'2. LET OP: voorligger overspant {PXV[2]-PXV[1]} mm en kraagt {W-PXV[2]-P} mm uit. 69 x 169 is hiervoor NIET voldoende.',
      '3. Fundering (poeren) en paalvoeten bepalen op basis van de ondergrond; stabiel funderen.',
      '4. Paallengte = maat in staat min hoogte bovenkant stelplaat boven bestrating. Top dakrand: '+f'{round(HMAX)} mm.',
      '5. Hemelwater: uitlopen door de dakrand aan de achterzijde (lage kant), plus noodoverstort.',
      '6. Vergunning en erfgrens: vooraf toetsen via de vergunningcheck in het Omgevingsloket.',
      '7. Houtafwerking (beits of olie, kopse kanten): nog te kiezen.',
      '8. Alleen de linkerzijde is dicht; voor, achter en rechts blijven open.'])))
s2 = (text(16,20,'VOORAANZICHT',4,'start',700) + front() + text(16,145,'ZIJAANZICHT (rechts, linkerwand zichtbaar door de open zijde)',4,'start',700) + side()
  + text(215,175,'LEGENDA (dakopbouw: zie detail blad 4)',3.6,'start',700)
  + ''.join(f'<rect x="215" y="{181+i*8}" width="8" height="5" fill="{c}" stroke="{INK}" stroke-width=".15"/>'+text(227,185+i*8,s,3,'start') for i,(c,s) in enumerate([
      (ALU,'Aluminium daktrim over EPDM'),(GREEN,'Dakrand buitenste plank, Douglas 16 &#215; 140'),(GREEN2,'Dakrand binnenste plank, Douglas 16 &#215; 140'),
      (BEAM,'Liggers, koppelbalken en schoren'),(RABAT,'Zweeds rabat linkerwand'),(WVB,'Windverbandband (gestreept)'),(WOOD,'Staanders 150 &#215; 150 mm')])))
s3 = (text(16,17,'PLATTEGROND &#8212; PALENPLAN',4,'start',700) + plan_posts()
  + text(16,133,'PLATTEGROND &#8212; BALKENPLAN DAK',4,'start',700) + plan_roof()
  + text(40,241,'Boven = achterzijde, onder = voorzijde (tuinzijde, met 295 mm overstek). Maten palenplan zijn hart-op-hart tenzij anders aangegeven.',3,'start'))

pages=[sheet(1,'Overzicht en materiaal','n.v.t.',s1), sheet(2,'Aanzichten','1:35',s2), sheet(3,'Plattegronden','1:40',s3),
       sheet(4,'Detail dakrand','1:2',text(16,20,'DETAIL DAKRAND',4,'start',700)+detail()),
       sheet(5,'Linkerwand','1:25 / doorsnede 1:20 / detail 1:5',blad_linkerwand()),
       sheet(6,'Schoren en windverband','1:35 t/m 1:50 / detail 1:10',blad_schoren())]
html=('<!doctype html><meta charset="utf-8"><style>@page{size:420mm 297mm;margin:0}html,body{margin:0;padding:0}'
      'svg{display:block;font-family:Helvetica,Arial,sans-serif;break-after:page}</style>'+''.join(pages))
(HERE/'overkapping_ontwerp_v8.html').write_text(html)
subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless','--disable-gpu','--no-pdf-header-footer',
  f'--print-to-pdf={HERE/"overkapping_ontwerp_v8.pdf"}',(HERE/'overkapping_ontwerp_v8.html').as_uri()],check=True,capture_output=True)
print('max hoogte',HMAX)
