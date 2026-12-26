#!/usr/bin/env python3
"""Versie 21: schuur links, schuifpui voor het terras, dak met 80 mm PIR, twee schuifpuien met middenpaal (10 x A3). Maten in mm."""
import pathlib, subprocess, math, runpy
HERE = pathlib.Path(__file__).resolve().parent

WB, DB = 10000, 3182                     # buitenmaat incl. dakrandplanken (excl. daktrim)
W, D = WB-64, DB-64                     # balkwerk: 2 x 16 mm plank rondom
P, OH = 150, 118                        # paal, overstek voorzijde
PX = [0, 3000-P, (3000-P+W-P)//2, W-P]        # schuur 3000 breed; daarna 2 gelijke vakken achter              # linkerkant palen
PY = [0, D-OH-P]                        # achterrij, voorrij
BW, BH = 69, 169                        # achterligger
BWV, BHV = 69, 169                      # voorligger: weer 69 x 169, door de extra middenpaal
BWS, BHS = [BW,BWV], [BH,BHV]
ISO = 80                                # PIR dakisolatie op het beschot
JW, JH = 44, 143                        # dakbalk
# h.o.h. 610 vanaf de rand van het beschot (-16): plaatnaden (2440 / 1220) vallen op het hart van een balk
JC = [JW/2] + [610*i-16 for i in range(1,17)] + [W-JW/2]
JX = [c-JW/2 for c in JC]; N = len(JX)
HP_V, HP_A = 2275, 2229                 # paalhoogte voor / achter
BY = [P/2, PY[1]+P/2]                   # hart liggers
NOTCH, DECK, TRIM = 45, 18, 40
def zj(y): return HP_A+BH-NOTCH + (HP_V+BHV-HP_A-BH)*(y-BY[0])/(BY[1]-BY[0])   # onderkant dakbalk
def ztop(y): return zj(y)+JH+DECK+ISO+TRIM
PL, PH = 16, 195                        # Douglas boeiplank
OV = 2*PL                               # dakrand steekt 32 mm buiten het balkwerk
IN_T, IN_B = JH, JH-PH                 # binnenplank t.o.v. onderkant balk
def inner(y): return zj(y)+IN_B, zj(y)+IN_T
def outer(y): return ztop(y)-PH, ztop(y)
HMAX = ztop(D+OV)
assert HMAX <= 2850

WOOD, BEAM, JOIST, DK, EDGE = '#d4bf70', '#8a7a42', '#bb4a38', '#6d94c0', '#e4ecd8'
INK = '#1a1a1a'
RABAT, REGEL = '#c9925a', '#9aa873'
# --- linkerwand: Zweeds rabat tussen de linker palen, buitenkant vlak met de paalzijde, regelwerk binnen ---
RT, RH, RW = 22, 195, 175                  # rabat: dikte max, plankbreedte, werkend
SW, SD = 44, 69                            # regel: aanzicht x diepte
WZ0 = 100                                  # onderkant wand boven de bestrating
SY0, SY1 = P, PY[1]                        # wand tussen achter- en voorpaal
FROWS = 2+int((zj(PY[1])-WZ0-RH)//RW)                                 # bovenste rij schuin langs de dakbalk zagen
NSZ = 6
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
SX, SYB = 400, 400                         # been van de schoor: langsrichting / dwarsrichting
TW, TH = 69, 169                           # koppelbalk voor-achter
TZ1 = HP_A; TZ0 = TZ1-TH                   # boven- en onderkant koppelbalk
PXV = [PX[0], PX[1], (PX[1]+P+W+OV-1000-P-P)//2, W+OV-1000-P]              # voorpalen: rechter paal weg, die links ervan 1,5 m naar rechts
PXR = [PX, PXV]                              # per rij: achter, voor
TLIJN = []                            # paallijnen 2, 3 en 4 met koppelbalk (lijn 1 = linkerwand met windverband)
TXC = [PX[i]+P/2 for i in TLIJN]
# schoren voor- en achterrij: (paalzijde, richting) -- in alle 3 compartimenten
SCHOOR_V = []     # achterrij: geen schoren meer, de achterwand met windverband neemt dit over
RBAYS = [(PX[1]+P, PX[2]), (PX[2]+P, PX[3])]     # achterwand van het terras
SCHOOR_F = [(PXV[3]+P,1)]     # voorrij: alleen onder de uitkraging (in het puivak geen schoren)
# --- schuur in het linker compartiment (opzet uit versie 5) ---
ULX, DOORC = '#dcc99b', '#a8733f'
FA, FB = PXV[0]+P, PXV[1]
FY, RX, UT = PY[1]+P, PX[1]+P, 18
ROWS = 2+int((HP_A-WZ0-RH)//RW); RTOP = HP_A; WZ1 = HP_A
NST = 6
def studs(a,b): return [a+i*(b-a-SW)/(NST-1) for i in range(NST)]
FRTOP = HP_V-20; FRTOWS = 2+int((FRTOP-WZ0-RH)//RW)
LW, LGAP, LSIDE = 900, 4, 8
DW = 2*LW+LGAP+2*LSIDE
DX = FA+(FB-FA-DW)//2
DOP = (DX, DX+DW, 2100)
LEAVES = [(DX+LSIDE, DX+LSIDE+LW, 50, 2090), (DX+LSIDE+LW+LGAP, DX+LSIDE+2*LW+LGAP, 50, 2090)]
LEAF = LEAVES[0]
FST = [FA, DOP[0]-SW, DOP[1], FB-SW]
CRIP = [(round(DX+DW*i/3-SW/2), DOP[2]+SW, HP_V-SW) for i in (1,2)]
def frows():
    for r in range(FRTOWS):
        yield (WZ0 if r==0 else WZ0+RH+RW*(r-1)), min(WZ0+RH+RW*r, FRTOP)
assert DW < FB-FA-2*SW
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

LAT, SDI, WISO, ISOK = 10, 95, 80, '#f6d9a0'     # ventilatielat, diepe regel, wandisolatie
def achter_studs(a,b): return [a+i*(b-a-SW)/(NST-1) for i in range(NST)]
def plan_achter(v):
    for a,b in RBAYS:
        v.rect(a,0,b-a,RT,RABAT)
        v.rect(a,RT+LAT,b-a,WISO,ISOK)
        for x in achter_studs(a,b): v.rect(x,RT+LAT,SW,SDI,REGEL)
        v.rect(a,RT+LAT+SDI,b-a,UT,ULX)
def schoren_voor(v, h=HP_V, M=lambda x: x, op=1, lijst=SCHOOR_F):
    for c,d in lijst:
        v.poly([(M(a),Z(z)) for a,z in schoor(c,h,d,SX)],BEAM,op=op)

def rabat_aanzicht(v,a,b):
    for r in range(ROWS):
        z=WZ0+r*RW
        top = z+RW if r<ROWS-1 else RTOP
        v.rect(a,Z(top),b-a,top-z,RABAT)

def regelwerk(v,a,b):
    v.rect(a,Z(WZ0+SW),b-a,SW,REGEL); v.rect(a,Z(WZ1),b-a,SW,REGEL)
    for x in studs(a,b): v.rect(x,Z(WZ1-SW),SW,WZ1-WZ0-2*SW,REGEL)

def voorwand(v):
    for z0,z1 in frows(): v.rect(FA,Z(z1),FB-FA,z1-z0,RABAT)
    v.rect(DOP[0],Z(DOP[2]),DOP[1]-DOP[0],DOP[2]-LEAF[2],'#5b4025')
    for n,(x0,x1,z0,z1) in enumerate(LEAVES):
        v.rect(x0,Z(z1),x1-x0,z1-z0,DOORC)
        for i in range(1,12):
            z=z0+RH+RW*(i-1); v.rect(x0,Z(z),x1-x0,2,'#333')
        for z in (z0+200,(z0+z1)/2,z1-200):                      # gehengen aan de buitenkanten
            v.rect(x0 if n==0 else x1-330,Z(z+25),330,50,'#222')
        v.rect(x1-170 if n==0 else x0+40,Z(1075),130,50,'#222')  # grepen in het midden

def plan_schuur(v, achter=False):
    if achter:
        for x in PX[:2]:
            for y in PY: v.rect(x,y,P,P,WOOD)
        v.rect(FA,0,FB-FA,RT,RABAT)
        for x in studs(FA,FB): v.rect(x,RT,SW,SD,REGEL)
    # zijwanden
    v.rect(0,SY0,RT,SY1-SY0,RABAT); v.rect(RX-UT,SY0,UT,SY1-SY0,ULX); v.rect(RX-UT-WISO,SY0,WISO,SY1-SY0,ISOK); v.rect(RX-2*UT-SDI,SY0,UT,SY1-SY0,ULX)
    for y in SST:
        v.rect(RT,y,SD,SW,REGEL); v.rect(RX-UT-SDI,y,SDI,SW,REGEL)
    # voorwand: rabat links en rechts van de deuropening
    for a,b in [(FA,DOP[0]),(DOP[1],FB)]: v.rect(a,FY-RT,b-a,RT,RABAT)
    for x in FST: v.rect(x,FY-RT-SD,SW,SD,REGEL)
    # twee deuren, naar buiten draaiend, scharnieren aan de buitenkanten
    for n,(x0,x1,_,_) in enumerate(LEAVES):
        v.rect(x0,FY-RT-44,x1-x0,66,DOORC)
        hx = x0 if n==0 else x1; d = 1 if n==0 else -1
        arc=[(hx+d*LW*math.cos(math.radians(t)), FY+LW*math.sin(math.radians(t))) for t in range(0,91,6)]
        v.o.append('<polyline points="'+' '.join(f'{v.X(a):.2f},{v.Y(b):.2f}' for a,b in arc)+'" fill="none" stroke="#555" stroke-width=".2" stroke-dasharray="1.2 .8"/>')
        v.o.append(line(v.X(hx),v.Y(FY),v.X(hx),v.Y(FY+LW),.5,DOORC))

# ---- tweedehands schuifpui (5 ruiten) in het voorvak rechts van de schuur
PUIEN = [(PXV[1]+P, PXV[2]+P, 2300), (PXV[2]+P, PXV[3]+P, 2350)]   # (links, rechts, hoogte): 3 ruiten uit elke schuifwand
PUI_N, RUIT = 4, 940                      # ruitbreedte geschat op 470/5: navragen
PUI_Y = PY[1]-100                         # achter de palen, onder de dakbalken (raildiepte ca. 100 mm)
for x0,x1,h in PUIEN: assert x1-x0 <= PUI_N*RUIT and h+SW <= zj(PUI_Y)
GLAS, KOZ = '#cfe3ee', '#2b2b2b'
def pui_voor(v):
    for x0,x1,h in PUIEN:
        bw=(x1-x0)/PUI_N
        v.rect(x0,Z(HP_V),x1-x0,HP_V,'#e6eef2')
        v.rect(x0,Z(h),x1-x0,h,KOZ)
        for i in range(PUI_N): v.rect(x0+i*bw+25,Z(h-60),bw-50,h-120,GLAS)
def pui_plan(v):
    for x0,x1,h in PUIEN:
        step=(x1-x0-RUIT)/(PUI_N-1)
        for i in range(PUI_N): v.rect(x0+i*step,PUI_Y+i*25,RUIT,20,KOZ)

def blad_pui():
    T=lambda x,y,t: text(x,y,t,3.6,'start',700)
    a,b=PXV[1],PXV[3]+P
    v=View(30-a/25,30,25)
    pui_voor(v)
    for x in PXV[1:]: v.rect(x,Z(HP_V),P,HP_V,WOOD)
    v.rect(a-150,Z(HP_V+BHV),b-a+300,BHV,BEAM)
    v.o.append(line(v.X(a-250),v.Y(3000),v.X(b+250),v.Y(3000),.6))
    v.dimh(sorted({a,b}|{c for x0,x1,h in PUIEN for c in (x0,x1)}),3000,7)
    v.dimv([3000,Z(PUIEN[0][2])],a,-7)
    v.dimv([3000,Z(HP_V),Z(HP_V+BHV)],b,7)
    for n,(x0,x1,h) in enumerate(PUIEN):
        v.o.append(f'<rect x="{v.X((x0+x1)/2)-24:.2f}" y="{v.Y(Z(1150))-5:.2f}" width="48" height="7" fill="#fff"/>')
        v.o.append(text(v.X((x0+x1)/2),v.Y(Z(1150)),f'pui {n+1}: {PUI_N} ruiten, {h} hoog',3,weight=700))
    o=v.svg()
    p=View(30-a/25,190-PY[1]/25,25)
    for x in PXV[1:]: p.rect(x,PY[1],P,P,WOOD)
    pui_plan(p)
    p.dimh(sorted({c for x0,x1,h in PUIEN for c in (x0,x1)}),PY[1],-5)
    o+=p.svg()+T(16,19,'VOORAANZICHT PUIVAKKEN, vanuit de tuin (1:25)')+T(16,172,'BOVENAANZICHT (1:25), onder = tuinzijde')
    w=PUIEN[0][1]-PUIEN[0][0]
    w=PUIEN[0][1]-PUIEN[0][0]
    notes=[f'Twee schuifwanden achter de palen, elk met {PUI_N} van de 5 ruiten. Elk vak is {w} mm; de naad zit achter de middenpaal.',
           f'Bij ruiten van ca. {RUIT} mm overlappen ze elkaar ca. {round((PUI_N*RUIT-w)/(PUI_N-1))} mm. Is een ruit smaller dan {round(w/PUI_N)} mm, dan past het niet.',
           f'Rails inkorten en met {PUI_N} ruiten gebruiken: vraag de verkoper of dat kan. Je houdt 2 ruiten over.',
           f'De voorligger (onderkant {HP_V}) zit voor de bovenkant van het glas. De bovenrail hangt aan een regel onder de dakbalken.',
           f'Onderkant dakbalk bij de pui ca. {math.floor(zj(PUI_Y))} mm. De pui van 235 past hier precies met een regel van 44: eerst inmeten.',
           'Onderrails waterpas en met afwatering. Controleer voor het boren waar de laatste slang ligt.',
           'In deze vakken zitten geen schoren. De stabiliteit van de voorrij moet de constructeur beoordelen.',
           'Controleer bij het ophalen: gehard glas, rails, wielen, grepen en sluiting compleet.']
    return o+''.join(text(16,215+i*6,f'{i+1}. {t}',3.1,'start') for i,t in enumerate(notes))
def front():
    v = View(40, 26, 35)
    # achterpalen die niet achter een voorpaal staan zijn lichter getekend
    for x in PX:
        if x not in PXV: v.rect(x,Z(HP_A),P,HP_A,'#ece4c4')
    for a,b in RBAYS: rabat_aanzicht(v,a,b)
    voorwand(v); pui_voor(v)
    for x in PXV: v.rect(x,Z(HP_V),P,HP_V,WOOD)
    v.rect(0,Z(HP_V+BHV),W,BHV,BEAM)
    schoren_voor(v)
    b,t = inner(D+PL); v.rect(-PL,Z(t),W+2*PL,t-b,GREEN2)
    b,t = outer(D+OV); v.rect(-OV,Z(t),W+2*OV,PH,GREEN)
    v.rect(-OV-2,Z(t+3),W+2*OV+4,43,ALU)
    v.o.append(line(v.X(-300),v.Y(3000),v.X(W+300),v.Y(3000),.6))
    for i in range(len(PXV)-1):
        m=(PXV[i]+P+PXV[i+1])/2
        if i==0:
            mx=(FA+FB)/2
            v.o.append(f'<rect x="{v.X(mx)-12:.2f}" y="{v.Y(Z(2180))-5:.2f}" width="24" height="7" fill="#fff"/>')
            v.o.append(text(v.X(mx),v.Y(Z(2180)),'SCHUUR',4,weight=700)); continue
        v.o.append(f'<rect x="{v.X(m)-27:.2f}" y="{v.Y(1700)-6:.2f}" width="54" height="15" fill="#fff" fill-opacity=".92"/>')
        v.o.append(text(v.X(m),v.Y(1700),['','SCHUIFPUI','SCHUIFPUI'][i],4,weight=700))
        v.o.append(text(v.X(m),v.Y(1700)+6,f'vrije breedte ca. {PXV[i+1]-PXV[i]-P} mm',3))
    ch=[0]
    for x in PXV: ch += [x,x+P]
    v.dimh(sorted(set(ch+[W])),3000,7)
    v.dimh([x+P/2 for x in PXV]+[W],3000,13)
    v.dimh([0,W],3000,19)
    v.dimh([-OV,W+OV],3000,25)
    bk = inner(D+PL)[0]
    v.dimv([3000,Z(HP_V),Z(bk),Z(HMAX)],-OV,-8,[f'{HP_V}',f'{round(bk-HP_V)}',f'{round(HMAX-bk)}'])
    v.dimv([3000,Z(HMAX)],-OV,-17,[f'{round(HMAX)} (totale hoogte)'])
    return v.svg()

def side():
    v = View(60, 155, 35)
    v.poly([(SY0,Z(WZ0)),(SY1,Z(WZ0)),(SY1,Z(zj(SY1))),(SY0,Z(zj(SY0)))],ULX)
    for y,h in zip(PY,[HP_A,HP_V]):
        v.rect(y,Z(h),P,h,WOOD)
    for c,h,bw,bh in zip(BY,[HP_A,HP_V],BWS,BHS): v.rect(c-bw/2,Z(h+bh),bw,bh,BEAM)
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
    for yy,c,bw in zip(PY,BY,BWS): v.rect(0,c-bw/2,W,bw,'none',dash='1 1',c='#555')
    for y,xs in zip(PY,PXR):
        for x in xs: v.rect(x,y,P,P,WOOD)
    plan_schuur(v,achter=True); pui_plan(v); plan_achter(v)
    for xc in TXC:
        v.rect(xc-TW/2,SY0,TW,SY1-SY0,BEAM)
        v.o.append(text(v.X(xc)-3,v.Y(1900),'koppelbalk',2.6,rot=-90))
    v.o.append(text(v.X(RX/2),v.Y(1200),'SCHUUR',3.6,weight=700))
    v.o.append(text(v.X(RX/2),v.Y(1200)+5,f'ca. {RX} &#215; {FY} buitenwerks',2.8))
    v.o.append(text(v.X((RX+W)/2),v.Y(1200),'TERRAS',3.6,weight=700))
    v.o.append(text(v.X((RX+W)/2),v.Y(1200)+5,'met vloerverwarming, zie blad 9',2.8))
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
    for c,bw in zip(BY,BWS): v.rect(0,c-bw/2,W,bw,BEAM,op=.55)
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
            for wa,wb in [(FA,FB)]+RBAYS:
                for r in range(ROWS):
                    z=WZ0+r*RW; box(wa,wb,0,RT,k_(z),k_(z+RW if r<ROWS-1 else RTOP),RABAT)
            for wa,wb in RBAYS:
                box(wa,wb,RT,RT+SD,k_(WZ0),k_(WZ0+SW),REGEL)
                for x in achter_studs(wa,wb): box(x,x+SW,RT,RT+SD,k_(WZ0+SW),k_(WZ1-SW),REGEL)
                box(wa,wb,RT,RT+SD,k_(WZ1-SW),k_(WZ1),REGEL)
                box(wa,wb,RT+LAT+SDI,RT+LAT+SDI+UT,k_(WZ0),k_(WZ1),ULX)
            linkerwand_iso()
            quad([(RX,SY0,WZ0),(RX,SY1,WZ0),(RX,SY1,zj(SY1)),(RX,SY0,zj(SY0))],ULX)
            for zs in (1320,): quad([(RX,SY0,zs),(RX,SY1,zs),(RX,SY1,zs+3),(RX,SY0,zs+3)],'#6b5a38',.1)
            def vw(x0,x1,z0,z1,col): quad([(x0,FY,z0),(x1,FY,z0),(x1,FY,z1),(x0,FY,z1)],col)
            for z0,z1 in frows(): vw(FA,FB,z0,z1,RABAT)
            for n,(x0,x1,z0,z1) in enumerate(LEAVES):
                vw(x0,x1,z0,z1,DOORC)
                for i in range(1,12):
                    z=z0+RH+RW*(i-1); vw(x0,x1,z,z+4,'#333')
                for z in (250,1100,1950): vw(x0 if n==0 else x1-330,x0+330 if n==0 else x1,z,z+50,'#222')
                vw(x1-170 if n==0 else x0+40,x1-40 if n==0 else x0+170,1025,1075,'#222')
        if n_==1:
            for x0,x1,h in PUIEN:
                bw=(x1-x0)/PUI_N
                for i in range(PUI_N):
                    xa=x0+i*bw
                    quad([(xa,PUI_Y+50,0),(xa+bw,PUI_Y+50,0),(xa+bw,PUI_Y+50,h),(xa,PUI_Y+50,h)],KOZ)
                    quad([(xa+30,PUI_Y+50,60),(xa+bw-30,PUI_Y+50,60),(xa+bw-30,PUI_Y+50,h-60),(xa+30,PUI_Y+50,h-60)],GLAS)
        for x in PXR[n_]: box(x,x+P,y,y+P,k_(0),k_(h),WOOD)
        box(0,W,c-BWS[n_]/2,c+BWS[n_]/2,k_(h),k_(h+BHS[n_]),BEAM)
    for c_,d_ in SCHOOR_F:
        quad([(a,BY[1]+BWV/2,z) for a,z in schoor(c_,HP_V,d_,SX)],BEAM)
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
    v.oy = 62 + 87/2 + 12                      # v = -z, z=0 is bovenkant dakbalk
    def box(u0,u1,z0,z1,fill): v.rect(u0,-z1,u1-u0,z1-z0,fill)
    box(0,260,-JH,0,JOIST); box(-PL,260,0,DECK,DK)
    box(-PL,-PL+JW,DECK,DECK+ISO+TRIM,EDGE)
    box(-PL+JW,260,DECK,DECK+ISO,'#f2e6a0')
    box(-PL,0,-PH,0,GREEN2)
    top = DECK+ISO+TRIM
    box(-OV,-PL,top-PH,top,GREEN)
    def path(pts,w,c): v.o.append('<polyline points="'+' '.join(f'{v.X(u):.2f},{v.Y(-z):.2f}' for u,z in pts)+f'" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>')
    path([(260,DECK+ISO+1),(29,DECK+ISO+1),(29,top+1),(-OV-1,top+1),(-OV-1,top-30)],1.0,'#111')
    path([(5,top+3.5),(-OV-4,top+3.5),(-OV-4,top-40),(-OV-1,top-45)],1.1,'#8d9499')
    v.o.append(line(v.X(260),v.Y(-DECK)-5,v.X(260),v.Y(JH)+5,.2,'#666','3 1.5'))
    v.dimh([-OV,-PL,0],PH+3,6,['16','16'])
    v.dimh([-PL,-PL+JW],-top,-9,['44'])
    v.dimv([-(top-PH),-top],-OV,-9,['195'])
    v.dimv([PH,0],-OV,-20,['195'])
    v.dimv([PH,JH],-OV,-9,[f'{PH-JH}'])
    v.dimv([-DECK,-(DECK+ISO)],52,0,['80'])
    v.dimv([-(DECK+ISO),-top],52,0,['40'])
    v.dimv([0,-DECK],90,0,['18'])
    v.dimv([JH,0],232,0,['143'])
    # (aanwijspunt, tekst, hoogte van het label), gesorteerd van boven naar beneden
    notes=[((-12,top+5),'Aluminium daktrim (profiel schematisch)',62),
           ((20,66),'Opstaande rand 44 breed, 120 hoog (klos 80 + regel 40)',74),
           ((-24,120),'Buitenste plank 16 &#215; 195, bovenkant gelijk met opstaande rand',86),
           ((140,DECK+ISO+1),'EPDM verlijmd op de isolatie, tegen en over de rand',98),
           ((200,DECK+ISO/2),'PIR 80 mm (glasvlies) op dampremmende folie',105),
           ((160,DECK/2),'Underlayment 18 mm, 16 mm buiten de balk',112),
           ((160,-70),'Dakbalk 44 &#215; 143',140),
           ((-8,-120),'Binnenste plank 16 &#215; 195, tegen de balk',165)]
    for (u,z),t,ty in notes:
        v.o.append(line(v.X(u),v.Y(-z),272,ty-1,.2,'#444'))
        v.o.append(f'<circle cx="{v.X(u):.2f}" cy="{v.Y(-z):.2f}" r=".7" fill="#111"/>')
        v.o.append(text(274,ty,t,3.1,'start'))
    v.o.append(text(40,228,'Doorsnede aan de voorzijde; rondom dezelfde opbouw (aan de zijkanten tegen de buitenste dakbalk).',3.2,'start'))
    v.o.append(text(40,235,'Overlap van de twee planken: 57 mm. De binnenste plank sluit aan tegen de onderkant van het underlayment.',3.2,'start'))
    v.o.append(text(40,242,'Bevestigen met RVS-schroeven. Buitenmaat dakrand: 10000 &#215; 3182 mm (excl. daktrim).',3.2,'start'))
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
    for c,h,bw,bh in zip(BY,[HP_A,HP_V],BWS,BHS): v.rect(M(c)-bw/2,Z(h+bh),bw,bh,BEAM)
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
           f'Onderkant wand {WZ0} mm boven de bestrating. Het overstek voor de voorpaal ({D+OV-PY[1]-P} mm) blijft open.',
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
    v.rect(0,Z(HP_V+BHV),W,BHV,BEAM); schoren_voor(v); grond(v,-200,W+200)
    v.dimh([x+P/2 for x in PXV]+[W],3000,6)
    v.dimv([3000,Z(HP_V-SX),Z(HP_V)],W,7)
    o+=v.svg()
    # B achterwand over de volle breedte
    v=View(24,108,50)
    for a,b in [(FA,FB)]+RBAYS: regelwerk(v,a,b); kruis(v,a,b,WZ0,HP_A)
    for x in PX: v.rect(x,Z(HP_A),P,HP_A,WOOD)
    v.rect(0,Z(HP_A+BH),W,BH,BEAM); grond(v,-200,W+200)
    v.dimh([0]+[c for p in PX[1:3] for c in (p,p+P)]+[PX[3],W],3000,6)
    o+=v.svg()
    # C achterwand schuur, gezien van buiten (achter)
    v=View(255,26,35)
    regelwerk(v,FA,FB); kruis(v,FA,FB,WZ0,HP_A)
    for x in PX[:2]: v.rect(x,Z(HP_A),P,HP_A,WOOD)
    v.rect(0,Z(HP_A+BH),RX,BH,BEAM); grond(v,-200,RX+200)
    v.dimh([FA,FB],3000,6); v.dimv([3000,Z(WZ0),Z(HP_A)],0,-6)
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
    notes=[f'Schoren Douglas 50 &#215; 100: alleen nog {len(SCHOOR_F)} onder de uitkraging aan de voorzijde, been {SX} mm.',
           f'Vrije hoogte onder de schoorvoet: {HP_V-SX} mm. De achterrij heeft geen schoren meer.',
           'De stabiliteit komt van de achterwand (3 vakken) en de linkerwand, met gekruist windverbandband.',
           'De rechterwand (underlayment 18 mm) is de schijf in de diepterichting; ook op de palen vastschroeven.',
           'LET OP: de voorrij heeft in de lengterichting bijna geen schoren meer, en paallijn 3 en 4 hebben geen koppelbalk.',
           'Met de pui vangt het terras ook meer wind. Laat de hele stabiliteit door de constructeur beoordelen.',
           'LET OP: dit is een voorstel, niet berekend. Ook de verankering van de palen op de betonplaat moet beoordeeld worden.']
    return (o+T(16,18,'A. VOORRIJ: SCHOREN, vanuit de tuin (1:50)')+T(16,101,'B. ACHTERWAND: REGELWERK EN WINDVERBAND (1:50)')
        +T(236,18,'C. ACHTERWAND SCHUUR (1:35)')+T(236,138,'D. LINKERWAND, WINDVERBAND (1:40)')
        +T(328,138,'E. DETAIL SCHOOR (1:10)')
        +''.join(text(16,224+i*5.6,t,3,'start') for i,t in enumerate(notes)))

def dakrand_zij(v, links):
    M=(lambda y: D-y) if links else (lambda y: y)
    for a,b,fn,col in [(-PL,D+PL,inner,GREEN2),(-OV,D+OV,outer,GREEN)]:
        v.poly([(M(a),Z(fn(a)[1])),(M(b),Z(fn(b)[1])),(M(b),Z(fn(b)[0])),(M(a),Z(fn(a)[0]))],col,op=.45)

def zijwand_bekleed(v, links):
    M=(lambda y: D-y) if links else (lambda y: y)
    def band(z0,z1,col):
        v.poly([(M(SY0),Z(z0)),(M(SY1),Z(z0)),(M(SY1),Z(min(z1,zj(SY1)))),(M(SY0),Z(min(z1,zj(SY0))))],col)
    if links:
        for z0,z1 in side_rows(): band(z0,z1,RABAT)
    else:
        for z0,z1 in [(WZ0,1320),(1320,9999)]: band(z0,z1,ULX)
    for y,h in zip(PY,[HP_A,HP_V]): v.rect(min(M(y),M(y+P)),Z(h),P,h,WOOD)
    for c,h,bw,bh in zip(BY,[HP_A,HP_V],BWS,BHS): v.rect(M(c)-bw/2,Z(h+bh),bw,bh,BEAM)

def zijwand_regels(v, links):
    M=(lambda y: D-y) if links else (lambda y: y)
    for y,h in zip(PY,[HP_A,HP_V]): v.rect(min(M(y),M(y+P)),Z(h),P,h,WOOD)
    v.poly([(M(SY0),Z(WZ0)),(M(SY1),Z(WZ0)),(M(SY1),Z(WZ0+SW)),(M(SY0),Z(WZ0+SW))],REGEL)
    v.poly([(M(SY0),Z(zj(SY0))),(M(SY1),Z(zj(SY1))),(M(SY1),Z(zj(SY1)-SW)),(M(SY0),Z(zj(SY0)-SW))],REGEL)
    for y in SST:
        v.poly([(M(y),Z(WZ0+SW)),(M(y+SW),Z(WZ0+SW)),(M(y+SW),Z(zj(y+SW)-SW)),(M(y),Z(zj(y)-SW))],REGEL)
    if not links:
        for zs in (1320,):
            for a,b in zip(SST,SST[1:]): v.rect(M(a+SW),Z(zs+SW/2),b-a-SW,SW,'#cfd8b4')

def voorwand_kader(v, bekleed):
    for x in PXV[:2]: v.rect(x,Z(HP_V),P,HP_V,WOOD)
    v.rect(0,Z(HP_V+BHV),RX,BHV,BEAM)

def blad_schuur():
    o=''
    # rij 1: bekleding
    v=View(28,28,30); voorwand(v); voorwand_kader(v,True)
    v.o.append(line(v.X(-150),v.Y(3000),v.X(RX+150),v.Y(3000),.6))
    v.dimh([FA,DOP[0],DOP[1],FB],3000,6)
    v.dimh([0,FA,FB,RX],3000,12)
    v.dimv([3000,Z(DOP[2]),Z(HP_V)],0,-6)
    v.dimv([3000,Z(DOP[2])],RX,7)
    o+=v.svg()
    for ox,links in [(165,True),(293,False)]:
        v=View(ox,28,30); zijwand_bekleed(v,links); dakrand_zij(v,links)
        v.o.append(line(v.X(-150),v.Y(3000),v.X(D+150),v.Y(3000),.6))
        M=(lambda y: D-y) if links else (lambda y: y)
        v.dimh(sorted([M(0),M(SY0),M(SY1),M(FY)]),3000,6)
        v.dimv([3000,Z(WZ0),Z(zj(SY0 if not links else SY1))],min(M(0),M(FY)),-5)
        v.o.append(text(v.X(M(0)),v.Y(3000)+13,'achter',2.8,'end' if links else 'start',700))
        v.o.append(text(v.X(M(FY)),v.Y(3000)+13,'voor',2.8,'start' if links else 'end',700))
        o+=v.svg()
    # rij 2: regelwerk
    v=View(28,158,30); voorwand_kader(v,False)
    v.rect(FA,Z(HP_V),FB-FA,SW,REGEL)
    v.rect(FA,Z(WZ0+SW),DOP[0]-FA,SW,REGEL); v.rect(DOP[1],Z(WZ0+SW),FB-DOP[1],SW,REGEL)
    for x in FST: v.rect(x,Z(HP_V-SW),SW,HP_V-SW-WZ0-SW,REGEL)
    for x,z0,z1 in CRIP: v.rect(x,Z(z1),SW,z1-z0,REGEL)
    v.rect(DOP[0],Z(DOP[2]+SW),DOP[1]-DOP[0],SW,REGEL)
    v.o.append(text(v.X((DOP[0]+DOP[1])/2),v.Y(Z(1200)),'deuropening',2.7))
    v.o.append(text(v.X((DOP[0]+DOP[1])/2),v.Y(Z(1200))+4,f'{DW} breed',2.7))
    v.o.append(line(v.X(-150),v.Y(3000),v.X(RX+150),v.Y(3000),.6))
    v.dimh([FA,DOP[0],DOP[1],FB],3000,6)
    v.dimv([3000,Z(WZ0),Z(HP_V)],0,-6)
    o+=v.svg()
    for ox,links in [(165,True),(293,False)]:
        v=View(ox,158,30); zijwand_regels(v,links)
        M=(lambda y: D-y) if links else (lambda y: y)
        v.o.append(line(v.X(-150),v.Y(3000),v.X(D+150),v.Y(3000),.6))
        v.dimh(sorted(M(y+SW/2) for y in SST),3000,6)
        o+=v.svg()
    T=lambda x,y,t: text(x,y,t,3.5,'start',700)
    return (o + T(16,19,'VOORWAND (vanuit de tuin)') + T(158,19,'LINKERWAND (rabat)') + T(284,19,'RECHTERWAND (underlayment, vanuit het terras)')
      + T(16,148,'REGELWERK VOORWAND') + T(158,148,'REGELWERK LINKERWAND') + T(284,148,'REGELWERK RECHTERWAND'))

def deur(v, voorkant):
    # twee bladen naast elkaar; u=0 is de buitenkant van het linker blad in dit aanzicht
    h=LEAF[3]-LEAF[2]; w=LW
    for n in range(2):
        u=n*(LW+LGAP)
        if voorkant:
            for i in range(12):
                a=0 if i==0 else RH+RW*(i-1); b=min(RH+RW*i,h)
                v.rect(u,h-b,w,b-a,DOORC)
            for z in (150,1000,1850): v.rect(u if n==0 else u+w-330,h-z-50,330,50,'#222')
            v.rect(u+w-170 if n==0 else u+40,h-1025,130,50,'#222')
        else:
            for a in (0,w-69): v.rect(u+a,0,69,h,REGEL)
            for z in [0,(h-69)/2,h-69]: v.rect(u+69,z,w-138,69,REGEL)
            # schoren: van onder aan de scharnierzijde naar boven in het midden
            for top,bot in [(69,(h-69)/2),((h+69)/2,h-69)]:
                if n==0: pts=[(69,bot),(69,bot-85),(w-69,top),(w-69,top+85)]
                else:    pts=[(w-69,bot),(w-69,bot-85),(69,top),(69,top+85)]
                v.poly([(u+a,b) for a,b in pts],'#c9d29c')

def blad_schuurplan():
    v=View(35,45,25)
    plan_schuur(v,achter=True)
    v.dimh([0,RX],0,-9)
    v.dimh([RT+SD,RX-UT-SD],1400,0,[f'binnen {RX-UT-SD-RT-SD}'])
    v.dimv([0,FY],0,-9)
    v.dimv([RT+SD,FY-RT-SD],900,0,[f'binnen {FY-2*(RT+SD)}'])
    v.o.append(text(v.X(RX/2),v.Y(0)-3,'ACHTER',3,weight=700))
    v.o.append(text(v.X(700),v.Y(FY)+7,'VOOR (tuinzijde)',3,weight=700))
    o=v.svg()
    for ox,vk in [(213,True),(315,False)]:
        d=View(ox,45,20); deur(d,vk)
        tot=2*LW+LGAP; hh=LEAF[3]-LEAF[2]
        d.dimh([0,LW,LW+LGAP,tot],hh,7,[f'{LW}','',f'{LW}'])
        d.dimv([hh,0],0,-5)
        d.o.append(text(d.X(tot/2),d.Y(hh)+13,'buitenzijde: rabat' if vk else 'binnenzijde: frames 44 &#215; 69',3))
        o+=d.svg()
    T=lambda x,y,t: text(x,y,t,3.6,'start',700)
    notes=[f'Openslaande deuren: zelf te maken, 2 bladen van {LW} &#215; 2040 mm. Frames van 44 &#215; 69 plat, bekleed met rabat; draaien naar buiten.',
           f'Deuropening {DW} mm, in het midden van de voorwand. Naad zijkanten {LSIDE} mm, midden {LGAP} mm; in het werk passend afstellen.',
           'Scharnieren aan de buitenkanten. Standdeur vastzetten met schuiven boven en onder; loopdeur met slot. Naad afdekken met een naald.',
           'De schoren lopen vanaf de onderkant aan de scharnierzijde omhoog naar het midden.',
           'Open deuren steken ongeveer 750 mm buiten de dakrand en de betonplaat. Zet ze vast met stormhaken.',
           'Wanden staan tussen de palen; de buitenkant ligt gelijk met de paalzijde, zodat de palen zichtbaar blijven.',
           'Zijwanden lopen door tot onder de dakbalken. Bovenregel vastzetten aan 3 klossen per zijde tussen twee dakbalken.',
           'Onder de wanden blijft 100 mm vrij (niet bij de deuren); onder de voor- en achterligger 20 mm. Rond de paalkoppen blijven kleine kieren.']
    return (T(16,19,'PLATTEGROND SCHUURTJE (1:25)')+o+T(213,19,'OPENSLAANDE DEUREN (1:20)')
            +''.join(text(16,208+i*6,n,3.1,'start') for i,n in enumerate(notes)))
ROWH = 4.35
def table(x,y,cols,rows,widths):
    o=[]; yy=y
    for r,row in enumerate([cols]+rows):
        xx=x
        for cell,wd in zip(row,widths):
            o.append(text(xx+1.5,yy,cell,2.9,'start',700 if r==0 else 400)); xx+=wd
        o.append(line(x,yy+1.3,x+sum(widths),yy+1.3,.3 if r==0 else .1)); yy+=ROWH
    return ''.join(o)

# ---- vloer: betonplaat 10 x 3 m met vloerverwarming
HOH, DIAM, SLAB, ISO_D = 170, 16, 150, 80
ZY0, ZY1 = 380, 2590                       # buitenste slangen (vrij van de paalankers)
MAN = (RX-200, 1300)                       # verdeler in de schuur tegen de rechterwand
YS = list(range(ZY0, ZY1+1, HOH))
assert len(YS)%2==0
def meander(x0,x1):
    pts=[]
    for i,y in enumerate(YS):
        a,b=(x0,x1) if i%2==0 else (x1,x0)
        pts += [(a,y),(b,y)]
    return pts
M = MAN[1]
# groep 1: schuur (heen en terug aan de kant van de verdeler)
G1 = ([(MAN[0],M-50),(RX-360,M-50),(RX-360,ZY0)] + [(380+RX-460-x,y) for x,y in meander(380,RX-460)]
      + [(RX-360,YS[-1]),(RX-360,M+50),(MAN[0],M+50)])
# groep 2: terras links
G2 = [(MAN[0],M-100),(RX+68,M-100),(RX+68,ZY0)] + meander(RX+138,6260) + [(RX+48,YS[-1]),(RX+48,M+100),(MAN[0],M+100)]
# groep 3: terras rechts, aanvoer langs de achterzijde en retour langs de voorzijde
G3 = ([(MAN[0],M-150),(RX+28,M-150),(RX+28,320),(6410,320),(6410,ZY0)] + meander(6410,9840)[1:]
      + [(6410,2680),(RX+8,2680),(RX+8,M+150),(MAN[0],M+150)])
def lengte(p): return (sum(math.dist(a,b) for a,b in zip(p,p[1:]))+1000)/1000     # + 1 m stijgstukken
GROEPEN = [(G1,'#d6361f','schuur',1450),(G2,'#1f63c4','terras links',4650),(G3,'#1e8a3c','terras rechts',8100)]
LEN = [lengte(g) for g,*_ in GROEPEN]
assert max(LEN) < 90
def blad_vloer():
    T=lambda x,y,t: text(x,y,t,3.6,'start',700)
    v=View(22,34,40)
    v.rect(-OV,0,WB,3000,'#eceae4')
    plan_schuur(v,achter=True); pui_plan(v); plan_achter(v)
    for y,xs in zip(PY,PXR):
        for x in xs:
            v.rect(x,y,P,P,WOOD)
            v.rect(x-150,y-150,P+300,P+300,'none',c='#c00',dash='1 .7')
    for pts,col,_,_ in GROEPEN:
        v.o.append('<polyline points="'+' '.join(f'{v.X(a):.2f},{v.Y(b):.2f}' for a,b in pts)+f'" fill="none" stroke="{col}" stroke-width=".4" stroke-linejoin="round"/>')
    v.rect(MAN[0]-60,M-250,100,500,'#555')
    v.o.append(f'<rect x="{v.X(2200):.2f}" y="{v.Y(M+550):.2f}" width="19" height="5" fill="#fff" stroke="#555" stroke-width=".2"/>')
    v.o.append(text(v.X(2200)+9.5,v.Y(M+550)+3.7,'verdeler &#8594;',2.6,weight=700))
    for n,((_,col,naam,x),L) in enumerate(zip(GROEPEN,LEN),1):
        v.o.append(f'<rect x="{v.X(x)-25:.2f}" y="{v.Y(1200)-5:.2f}" width="50" height="11" fill="#fff" stroke="{col}" stroke-width=".3"/>')
        v.o.append(text(v.X(x),v.Y(1200),f'GROEP {n}: {naam}',3,weight=700,c=col))
        v.o.append(text(v.X(x),v.Y(1200)+4.5,f'ca. {round(L)} m',3,c=col))
    v.dimh([-OV,RX,W+OV],-OV,-6,[f'{RX+OV} schuur',f'{W+OV-RX} terras'])
    v.dimh([-OV,W+OV],-OV,-12,[f'{WB} betonplaat'])
    v.dimv([0,3000],-OV,-7,['3000'])
    v.o.append(text(v.X(RX+200),v.Y(D+OV)+6,'VOOR (tuinzijde). Rode stippellijn rond elke paal: 150 mm vrij van slangen, hier mag geboord worden voor de paalvoet.',3,'start'))
    # doorsnede 1:5
    d=View(30,142,5); br=640
    d.rect(0,SLAB+ISO_D,br,60,'#e6cf8f')
    d.rect(0,SLAB,br,ISO_D,'#f2e6a0')
    d.rect(0,0,br,SLAB,'#cfcfcb')
    d.o.append(line(d.X(0),d.Y(SLAB+ISO_D),d.X(br),d.Y(SLAB+ISO_D),.6,'#1f4f8f','3 1'))
    for i in range(4):
        cx,cy=d.X(40+i*HOH),d.Y(SLAB-DIAM/2)
        d.o.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{DIAM/2/5:.2f}" fill="#fff" stroke="#d6361f" stroke-width=".7"/>')
    ym=SLAB-50
    d.rect(0,ym-3,br,6,'#222')
    for i in range(4):
        d.o.append(f'<circle cx="{d.X(40+i*HOH):.2f}" cy="{d.Y(ym-6):.2f}" r=".7" fill="#222"/>')
    for x in (110,410): d.rect(x,ym+3,14,50-3,'#777')
    d.dimv([0,SLAB,SLAB+ISO_D],0,-6,[f'{SLAB} beton',f'{ISO_D} isolatie'])
    d.dimh([40,40+HOH],0,-4,[f'h.o.h. {HOH}'])
    for yy,t in ((12,'beton; bovenkant = peil voor de paallengtes'),(ym,'bouwstaalmat 6 mm, maas 150, op afstandhouders 50 mm'),
                 (SLAB-DIAM/2,'vloerslang 16 mm, vastgezet op de isolatie'),(SLAB+40,'drukvaste isolatie (XPS of PIR)'),(SLAB+ISO_D,'PE-folie'),(SLAB+ISO_D+35,'verdicht zand')):
        d.o.append(line(d.X(br-20),d.Y(yy),d.X(br)+8,d.Y(yy),.2,'#444'))
        d.o.append(text(d.X(br)+9,d.Y(yy)+1,t,3,'start'))
    mats=[('Vloerslang 16 mm (PE-RT/PEX)',f'{" + ".join(str(round(L)) for L in LEN)} m; bestel {int(sum(LEN)*1.1/10+1)*10} m'),
          ('Verdeler','3 groepen, in de schuur'),('Bouwstaalmat 6 mm 2,5 &#215; 2 m','10 stuks (8 met knippen)'),
          ('Afstandhouders 50 mm','ca. 120'),('Isolatie drukvast','30 m&#178;, 80 mm'),('PE-folie','ca. 35 m&#178;'),
          ('Randisolatie','ca. 28 m, rond beide verwarmde vlakken'),('Beton',f'{WB/1000*DB/1000*SLAB/1000:.1f}'.replace('.',',')+' m&#179; (excl. reserve)')]
    o=v.svg()+d.svg()+T(16,18,'PLATTEGROND VLOER MET VLOERVERWARMING (1:40)')+T(16,128,'DOORSNEDE VLOER (1:5)')
    o+=T(296,128,'MATERIAAL VLOER')+table(296,136,['Onderdeel','Hoeveelheid'],[list(m) for m in mats],[52,56])
    notes=['Slangen eerst op de isolatie vastzetten, daarna de wapening erboven op eigen afstandhouders. Mat niet op de slangen laten rusten.',
           'Voor het storten: slangen afpersen (ca. 6 bar) en tijdens het storten op druk houden. Maak foto&#8217;s van de ligging.',
           'Niet boren of zagen in het verwarmde vlak. Paalvoeten alleen binnen de rode kaders.',
           'Buiten en open: veel warmteverlies en vorstgevaar. Vullen met water + glycol (antivries) en niet zonder warmtebron laten staan.',
           'Warmtebron, aanvoerleiding naar de schuur, pomp en regeling door een installateur laten bepalen.',
           'Plaatdikte, wapening en paalverankering door de constructeur laten bepalen.']
    return o+''.join(text(16,228+i*5.8,f'{i+1}. {t}',3.1,'start') for i,t in enumerate(notes))

def blad_achter():
    T=lambda x,y,t: text(x,y,t,3.6,'start',700)
    o=''
    for oy,bekleed in ((18,True),(103,False)):
        v=View(30,oy,40)
        for a,b in [(FA,FB)]+RBAYS:
            if bekleed: rabat_aanzicht(v,a,b)
            else: regelwerk(v,a,b); kruis(v,a,b,WZ0,HP_A)
        for x in PX: v.rect(x,Z(HP_A),P,HP_A,WOOD)
        v.rect(0,Z(HP_A+BH),W,BH,BEAM)
        v.o.append(line(v.X(-200),v.Y(3000),v.X(W+200),v.Y(3000),.6))
        v.dimh([0]+[c for p in PX[1:3] for c in (p,p+P)]+[PX[3],W],3000,6)
        v.dimv([3000,Z(WZ0),Z(HP_A)],0,-6)
        if not bekleed:
            for a,b in RBAYS[:1]: v.dimh([x+SW/2 for x in achter_studs(a,b)],3000,12)
        o+=v.svg()
    notes=[f'Zweeds rabat Douglas 11-22 &#215; 195, horizontaal, werkend {RW} mm: {ROWS} rijen per vak, vakken van {PX[1]-P}, {PX[2]-PX[1]-P} en {PX[3]-PX[2]-P} mm; bovenste rij op maat zagen.',
           f'Terrasvakken: regelwerk 44 &#215; {SDI} ge&#239;mpregneerd met {WISO} mm isolatie. Schuurvak: 44 &#215; 69, niet ge&#239;soleerd. {NST} stijlen per vak.',
           'Buitenkant van het rabat ligt gelijk met de achterzijde van de palen. Van binnenuit blijven de palen zichtbaar.',
           'Gekruist windverbandband op de binnenkant van het regelwerk in alle vakken, uiteinden op de palen.',
           'Aan de achterzijde is de lage kant van het dak: de hemelwaterafvoer moet buiten de wand kunnen en bereikbaar blijven.',
           'Staat de wand op of bij de erfgrens, controleer dan vooraf de regels en hoe je de buitenkant kunt onderhouden.']
    d=View(300,45,3)
    d.rect(0,0,150,150,WOOD)
    d.rect(150,0,180,RT,RABAT)
    d.rect(150,RT+LAT,180,WISO,ISOK)
    for x in (150,): d.rect(x,RT+LAT,SW,SDI,REGEL)
    d.rect(150,RT+LAT+SDI,180,UT,ULX)
    for yy,c in ((RT,'#1f4f8f'),(RT+LAT+SDI,'#c00')): d.o.append(line(d.X(150),d.Y(yy),d.X(330),d.Y(yy),.5,c,'2 1'))
    o+=d.svg()+T(300,37,'WANDOPBOUW TERRAS, bovenaanzicht (1:3)')
    lagen=[('#c9925a','Zweeds rabat 22 mm (buiten)'),('#1f4f8f','waterkerende, dampopen folie'),('#ffffff',f'ventilatielat {LAT} mm'),
           (REGEL,f'regel 44 &#215; {SDI}'),(ISOK,f'isolatie {WISO} mm (minerale wol of PIR)'),('#c00','dampremmende folie'),(ULX,f'underlayment {UT} mm (binnen)')]
    for i,(c,t) in enumerate(lagen):
        o+=f'<rect x="300" y="{108+i*7}" width="7" height="4" fill="{c}" stroke="{INK}" stroke-width=".15"/>'+text(310,111.5+i*7,t,3,'start')
    o+=text(300,165,f'Totaal {RT+LAT+SDI+UT} mm, binnen de paalmaat van {P}.',3,'start')
    o+=text(300,171,'Wand schuur/terras: zelfde isolatie, aan beide',3,'start')+text(300,176,'zijden 18 mm underlayment.',3,'start')
    return (T(16,19,'ACHTERWAND, GEZIEN VANAF DE ACHTERZIJDE VAN HET TERRAS (1:40), rabat')+o+T(16,113,'REGELWERK EN WINDVERBAND (1:40)')
            +''.join(text(16,215+i*6.5,f'{i+1}. {t}',3.2,'start') for i,t in enumerate(notes)))

def blad_vergelijk():
    o=''
    punten={18:['Eettafel in het midden, met lange bank en 3 stoelen.','Aanrecht langs de schuurwand met gasstel in de hoek.',
                'Deur (80 cm) van het terras naar de schuur.','Loungebank 2,5 &#215; 2,5 m rechtsachter.'],
            19:['Eettafel links tegen de schuurwand.','Kookeiland 180 &#215; 100 cm met 3 barkrukken.',
                'Geen deur; pelletkachel in de voorhoek.','Loungebank 15 cm verder naar rechts.'],
            20:['Eettafel tegen het kookeiland aan.','Kookeiland 180 &#215; 80 cm, werkkant aan de bankzijde.',
                'Geen barkrukken.','Pelletkachel linksachter in de hoek.'],
            21:['Geen keukenblok.','Eettafel 80 cm dichter bij de loungebank.',
                'Pelletkachel linksachter, nu 90 cm vrij tot de tafel.','Geen deur naar de schuur.']}
    for i,v in enumerate((18,19,20,21)):
        delen=runpy.run_path(str(HERE/f'maak_interieur_v{v}.py'))['o']
        plan=''.join(e for e in delen if 'x="16.00"' not in e and 'y="279.00"' not in e and '>VOOR' not in e and '>ACHTER' not in e)     # zonder kop, voetteksten en zijaanduiding
        top=4+i*106
        o+=text(8,top+8,f'VERSIE {v}',5,'start',700)
        o+=''.join(text(8+(k%2)*104,top+99.5+(k//2)*4.5,f'&#8226; {t}',3.1,'start') for k,t in enumerate(punten[v]))
        o+=f'<g transform="translate({8-34*.57:.1f},{top+11-46*.57:.1f}) scale(.57)">{plan}</g>'
        if i: o+=line(8,top,212,top,.2,'#999')
    # eigen smal en hoog blad, zodat de plattegronden de volle breedte krijgen
    o+=(line(4,430,216,430,.5) + text(8,438,'Overkapping achtertuin &#8212; Heuvelhof 27 &#8212; versie 21',4.5,'start',700)
        + text(8,444,'Vergelijking inrichting 18 t/m 21  |  26-12-2026  |  indicatief',3,'start') + text(212,441,'Blad 13/13',4,'end',700))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 220 450">'
            f'<rect x="4" y="2" width="212" height="446" fill="none" stroke="{INK}" stroke-width=".5"/>{o}</svg>')

def sheet(nr, title, scale, body):
    frame = f'<rect x="8" y="8" width="404" height="281" fill="none" stroke="{INK}" stroke-width=".5"/>'
    tb = (line(8,271,412,271,.5)
      + text(12,279,'Overkapping achtertuin &#8212; Heuvelhof 27 &#8212; versie 21',4.5,'start',700)
      + text(12,285,'Voorlopig ontwerp, niet constructief getoetst. Maten in mm; in het werk controleren.',2.8,'start')
      + text(240,279,title,4,'start',700)
      + text(240,285,f'Schaal {scale} (A3, 100% afdrukken)  |  26-12-2026',2.8,'start')
      + text(408,282,f'Blad {nr}/13',4,'end',700))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">{frame}{body}{tb}</svg>'

s1 = (text(16,20,'3D-IMPRESSIE VERSIE 21 (schuur links, schuifpui en vloerverwarming rechts)',4,'start',700) + iso()
  + text(16,180,'MATERIAALSTAAT (indicatief, netto lengtes, excl. zaagverlies)',3.6,'start',700)
  + table(16,186,['Onderdeel','Doorsnede','Aantal','Lengte'],[
      ['Staander voor (zie punt 4)','150 &#215; 150','4',f'{HP_V} &#8722; voet'],
      ['Staander achter (zie punt 4)','150 &#215; 150','4',f'{HP_A} &#8722; voet'],
      ['Achterligger (las boven paal)','69 &#215; 169','3','zie palenplan'],
      ['Voorligger (las boven paal)','69 &#215; 169','3','zie palenplan'],
      ['Dakbalk','44 &#215; 143',f'{N}',f'{D}'],
      ['Underlayment TG2','2440 &#215; 1220 &#215; 18','12 pl.','&#8212;'],
      ['Opstaande dakrand','44 &#215; 69','&#8212;','25,8 m'],
      ['Dakrandplank Douglas, 2 lagen','16 &#215; 195','&#8212;','51,7 m'],
      ['Aluminium daktrim + 4 hoeken','&#8212;','&#8212;','ca. 27 m'],
      ['Isolatie 80 mm: dak (PIR) + terraswanden','&#8212;','&#8212;','31 + 19 m&#178;'],
      ['Dakbedekking, EPDM','&#8212;','1','ca. 3,8 &#215; 10,6 m'],
      ['Paalvoet op betonplaat','type n.t.b.','8','&#8212;'],
      ['Zweeds rabat schuur, deuren, achterwand','11-22 &#215; 195','&#8212;','blad 7, 8, 11'],
      ['Wandregels en deurframes','44 &#215; 69','&#8212;','blad 7, 8, 11'],
      ['Schoren, Douglas','50 &#215; 100',f'{len(SCHOOR_V)+len(SCHOOR_F)}',f'{len(SCHOOR_V)+len(SCHOOR_F)}x {round(SX*math.sqrt(2))}'],
      ['Underlayment rechterwand schuur','2440 &#215; 1220 &#215; 18','3 pl.','&#8212;'],
      ['Openslaande deuren (schuur)','900 &#215; 2040','2','&#8212;'],
      ['Schuifpui, tweedehands','2 x 4 ruiten','2','2300 / 2350 hoog']],[56,38,16,34])
  + text(182,192,'AANDACHTSPUNTEN VOOR UITVOERING',3.6,'start',700)
  + ''.join(text(182,200+i*5.6,s,2.9,'start') for i,s in enumerate([
      '1. Stabiliteit (blad 6) is een voorstel; door de constructeur laten beoordelen.',
      '2. Palen aan de rand van de betonplaat: ankers op 75 mm van de rand. Laten beoordelen of de plaat breder moet.',
      '3. Betonplaat 10 x 3 m: dikte, wapening en paalvoeten door de constructeur laten bepalen.',
      '4. Maten gelden vanaf bovenkant vloer. Top dakrand '+f'{round(HMAX)} mm: hoogte van de vloer boven maaiveld meetellen.',
      '5. Hemelwater: uitlopen door de dakrand aan de achterzijde (lage kant), plus noodoverstort.',
      '6. Vergunning en erfgrens: vooraf toetsen via de vergunningcheck in het Omgevingsloket.',
      '7. Houtafwerking (beits of olie, kopse kanten): nog te kiezen.',
      '8. Links een schuur; terras met dichte achterwand (blad 11), vloerverwarming en schuifpuien.'])))
s2 = (text(16,20,'VOORAANZICHT',4,'start',700) + front() + text(16,145,'ZIJAANZICHT (rechts: rechterwand van de schuur zichtbaar)',4,'start',700) + side()
  + text(215,175,'LEGENDA (dakopbouw: zie detail blad 4)',3.6,'start',700)
  + ''.join(f'<rect x="215" y="{181+i*8}" width="8" height="5" fill="{c}" stroke="{INK}" stroke-width=".15"/>'+text(227,185+i*8,s,3,'start') for i,(c,s) in enumerate([
      (ALU,'Aluminium daktrim over EPDM'),(GREEN,'Dakrand buitenste plank, Douglas 16 &#215; 195'),(GREEN2,'Dakrand binnenste plank, Douglas 16 &#215; 195'),
      (BEAM,'Liggers en schoren'),(RABAT,'Zweeds rabat schuurwanden'),(ULX,'Underlayment rechterwand schuur'),(GLAS,'Schuifpui'),(WVB,'Windverbandband (gestreept)'),(WOOD,'Staanders 150 &#215; 150 mm')])))
s3 = (text(16,17,'PLATTEGROND &#8212; PALENPLAN',4,'start',700) + plan_posts()
  + text(150,133,'PLATTEGROND &#8212; BALKENPLAN DAK',4,'start',700) + plan_roof()
  + text(40,241,'Boven = achterzijde, onder = voorzijde (tuinzijde, dakrand 150 mm voorbij de voorpaal). Maten palenplan zijn hart-op-hart tenzij anders aangegeven.',3,'start'))

pages=[sheet(1,'Overzicht en materiaal','n.v.t.',s1), sheet(2,'Aanzichten','1:35',s2), sheet(3,'Plattegronden','1:40',s3),
       sheet(4,'Detail dakrand','1:2',text(16,20,'DETAIL DAKRAND',4,'start',700)+detail()),
       sheet(5,'Linkerwand','1:25 / doorsnede 1:20 / detail 1:5',blad_linkerwand()),
       sheet(6,'Schoren en windverband','1:35 t/m 1:50 / detail 1:10',blad_schoren()),
       sheet(7,'Schuur: wanden','1:30',blad_schuur()),
       sheet(8,'Schuur: plattegrond en deuren','1:25 / deuren 1:20',blad_schuurplan()),
       sheet(9,'Vloer en vloerverwarming','1:40 / doorsnede 1:5',blad_vloer()),
       sheet(10,'Schuifpui','1:25',blad_pui()),
       sheet(11,'Achterwand','1:40',blad_achter()),
       # inrichting uit het losse script, zonder eigen voetregel
       sheet(12,'Inrichting (indicatief)','1:30',''.join(e for e in runpy.run_path(str(HERE/'maak_interieur_v21.py'))['o'] if 'y="279.00"' not in e)),
       blad_vergelijk()]
html=('<!doctype html><meta charset="utf-8"><style>@page{size:420mm 297mm;margin:0}html,body{margin:0;padding:0}'
      'svg{display:block;font-family:Helvetica,Arial,sans-serif;break-after:page}</style>'+''.join(pages))
(HERE/'overkapping_ontwerp_v21.html').write_text(html)
subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless','--disable-gpu','--no-pdf-header-footer',
  f'--print-to-pdf={HERE/"overkapping_ontwerp_v21.pdf"}',(HERE/'overkapping_ontwerp_v21.html').as_uri()],check=True,capture_output=True)
print('max hoogte',HMAX,'slang',[round(L) for L in LEN])
