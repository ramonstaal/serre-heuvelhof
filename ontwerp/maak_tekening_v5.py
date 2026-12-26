#!/usr/bin/env python3
"""Versie 5: als versie 4, met schoren, koppelbalken en windverband (8 x A3). Maten in mm."""
import pathlib, subprocess, math
HERE = pathlib.Path(__file__).resolve().parent

WB, DB = 9500, 3000                     # buitenmaat incl. dakrandplanken (excl. daktrim)
W, D = WB-64, DB-64                     # balkwerk: 2 x 16 mm plank rondom
P, OH = 150, 295                        # paal, overstek voorzijde
PX = [round(i*(W-P)/3) for i in range(4)]              # linkerkant palen
PY = [0, D-OH-P]                        # achterrij, voorrij
BW, BH = 69, 169                        # ligger
JW, JH = 44, 143                        # dakbalk
# h.o.h. 610 vanaf de rand van het beschot (-16): plaatnaden (2440 / 1220) vallen op het hart van een balk
JC = [JW/2] + [610*i-16 for i in range(1,16)] + [W-JW/2]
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
# achterwand: rabat vlak met de achterkant van de palen, regelwerk erachter (binnenzijde)
BAYS = [(PX[0]+P, PX[1]), (PX[1]+P, PX[2]), (PX[2]+P, PX[3])]
RT, RH, RW, ROWS = 22, 195, 175, 14        # rabat: dikte max, plankbreedte, werkend, aantal
SW, SD = 44, 69                            # regel: aanzicht x diepte
WZ0, WZ1 = 100, HP_A                       # onderkant wand / onderkant achterligger
NST = 6
def studs(a,b): return [a+i*(b-a-SW)/(NST-1) for i in range(NST)]
RTOP = WZ0 + RH + RW*(ROWS-1)
assert RTOP <= WZ1
# --- schuurtje (compartiment 1): wanden tussen de palen, buitenkant vlak met de paalzijde ---
ULX = '#dcc99b'                            # underlayment wand
DOORC = '#a8733f'
FA, FB = BAYS[0]                           # voorwand tussen de voorpalen
FY = PY[1]+P                               # buitenzijde voorwand
RX = PX[1]+P                               # buitenzijde rechterwand (richting compartiment 2)
UT = 18
SY0, SY1 = P, PY[1]                        # zijwanden tussen achter- en voorpaal
FROWS = 15
FRTOP = HP_V-20                            # bovenste deel smaller zagen
LW, LGAP, LSIDE = 900, 4, 8                # deurbreedte, naad midden, naad zijkant
DW = 2*LW + LGAP + 2*LSIDE                 # deuropening
DX = FA + (FB-FA-DW)//2                    # deuren in het midden van de voorwand
DOP = (DX, DX+DW, 2160)                    # deuropening x0, x1, bovenkant
LEAVES = [(DX+LSIDE, DX+LSIDE+LW, 50, 2150), (DX+LSIDE+LW+LGAP, DX+LSIDE+2*LW+LGAP, 50, 2150)]
LEAF = LEAVES[0]
FST = [FA, DOP[0]-SW, DOP[1], FB-SW]       # doorgaande stijlen voorwand
CRIP = [(round(DX+DW*i/3-SW/2), DOP[2]+SW, HP_V-SW) for i in (1,2)]
NSZ = 5
SST = [SY0+i*(SY1-SY0-SW)/(NSZ-1) for i in range(NSZ)]
def frows():
    for r in range(FROWS):
        z0 = WZ0 if r==0 else WZ0+RH+RW*(r-1)
        yield z0, min(WZ0+RH+RW*r, FRTOP)
def side_rows():
    z0 = WZ0
    for r in range(FROWS):
        z1 = WZ0+RH+RW*r
        yield z0, z1
        z0 = z1

# --- stabiliteit ---
SB = 94                                    # schoor 69 x 94 (69 = dikte, gelijk aan de ligger)
SOFF = round(SB*math.sqrt(2))              # maat van de schoor langs paal of balk
SX, SYB = 600, 500                         # been van de schoor: langsrichting / dwarsrichting
TW, TH = 69, 169                           # koppelbalk voor-achter
TZ1 = HP_A; TZ0 = TZ1-TH                   # boven- en onderkant koppelbalk
TLIJN = [2,3]                              # paallijnen met koppelbalk
TXC = [PX[i]+P/2 for i in TLIJN]
# schoren voorrij: (paalzijde, richting)  -- alleen in de open compartimenten 2 en 3
SCHOOR_V = [(PX[1]+P,1),(PX[2],-1),(PX[2]+P,1),(PX[3],-1)]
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

def rabat_aanzicht(v,a,b):
    for r in range(ROWS):
        z=WZ0+r*RW
        top = z+RW if r<ROWS-1 else RTOP
        v.rect(a,Z(top),b-a,top-z,RABAT)

def regelwerk(v,a,b):
    v.rect(a,Z(WZ0+SW),b-a,SW,REGEL); v.rect(a,Z(WZ1),b-a,SW,REGEL)
    for x in studs(a,b): v.rect(x,Z(WZ1-SW),SW,WZ1-WZ0-2*SW,REGEL)

def voorwand(v, maatlos=True):
    for z0,z1 in frows(): v.rect(FA,Z(z1),FB-FA,z1-z0,RABAT)
    v.rect(DOP[0],Z(DOP[2]),DOP[1]-DOP[0],DOP[2]-LEAF[2],'#5b4025')
    for n,(x0,x1,z0,z1) in enumerate(LEAVES):
        v.rect(x0,Z(z1),x1-x0,z1-z0,DOORC)
        for i in range(1,12):
            z=z0+RH+RW*(i-1); v.rect(x0,Z(z),x1-x0,2,'#333')
        for z in (z0+200,(z0+z1)/2,z1-200):                      # gehengen aan de buitenkanten
            v.rect(x0 if n==0 else x1-330,Z(z+25),330,50,'#222')
        v.rect(x1-170 if n==0 else x0+40,Z(1075),130,50,'#222')  # grepen in het midden

def kruis(v,a,b,z0,z1):
    for p0,p1 in [((a,z0),(b,z1)),((a,z1),(b,z0))]:
        v.o.append(line(v.X(p0[0]),v.Y(Z(p0[1])),v.X(p1[0]),v.Y(Z(p1[1])),.55,WVB,'2.4 .7'))

def schoren_voor(v):
    for c,d in SCHOOR_V:
        v.poly([(a,Z(z)) for a,z in schoor(c,HP_V,d,SX)],BEAM)

def front():
    v = View(40, 26, 35)
    for a,b in BAYS[1:]: rabat_aanzicht(v,a,b); regelwerk(v,a,b); kruis(v,a,b,WZ0,HP_A)
    voorwand(v)
    # achterpalen liggen exact achter de voorpalen
    for i,x in enumerate(PX): v.rect(x,Z(HP_V),P,HP_V,WOOD)
    v.rect(0,Z(HP_V+BH),W,BH,BEAM)
    schoren_voor(v)
    b,t = inner(D+PL); v.rect(-PL,Z(t),W+2*PL,t-b,GREEN2)
    b,t = outer(D+OV); v.rect(-OV,Z(t),W+2*OV,PH,GREEN)
    v.rect(-OV-2,Z(t+3),W+2*OV+4,43,ALU)
    v.o.append(line(v.X(-300),v.Y(3000),v.X(W+300),v.Y(3000),.6))
    for i in range(3):
        m=(PX[i]+P+PX[i+1])/2
        if i==0:
            mx=(FA+FB)/2
            v.o.append(f'<rect x="{v.X(mx)-17:.2f}" y="{v.Y(Z(2385))-4:.2f}" width="34" height="7" fill="#fff"/>')
            v.o.append(text(v.X(mx),v.Y(Z(2385))+1,'SCHUURTJE',4,weight=700))
            continue
        v.o.append(f'<rect x="{v.X(m)-27:.2f}" y="{v.Y(1700)-6:.2f}" width="54" height="15" fill="#fff" fill-opacity=".92"/>')
        v.o.append(text(v.X(m),v.Y(1700),f'COMPARTIMENT {i+1}',4,weight=700))
        v.o.append(text(v.X(m),v.Y(1700)+6,f'vrije breedte ca. {PX[i+1]-PX[i]-P} mm',3))
    ch=[0]
    for i,x in enumerate(PX): ch += [x,x+P]
    v.dimh(sorted(set(ch+[W])),3000,7)
    v.dimh([PX[0]+P/2]+[x+P/2 for x in PX[1:]],3000,13)
    v.dimh([0,W],3000,19)
    v.dimh([-OV,W+OV],3000,25)
    bk = inner(D+PL)[0]
    v.dimv([3000,Z(HP_V),Z(bk),Z(HMAX)],-OV,-8,['2630',f'{round(bk-HP_V)}',f'{round(HMAX-bk)}'])
    v.dimv([3000,Z(HMAX)],-OV,-17,[f'{round(HMAX)} (max. 3000)'])
    return v.svg()

def side():
    v = View(60, 155, 35)
    v.poly([(SY0,Z(WZ0)),(SY1,Z(WZ0)),(SY1,Z(zj(SY1))),(SY0,Z(zj(SY0)))],ULX)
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

def plan_schuur(v, achter=False):
    if achter:
        for x in PX[:2]:
            for y in PY: v.rect(x,y,P,P,WOOD)
        v.rect(FA,0,FB-FA,RT,RABAT)
        for x in studs(FA,FB): v.rect(x,RT,SW,SD,REGEL)
    # zijwanden
    v.rect(0,SY0,RT,SY1-SY0,RABAT); v.rect(RX-UT,SY0,UT,SY1-SY0,ULX)
    for y in SST:
        v.rect(RT,y,SD,SW,REGEL); v.rect(RX-UT-SD,y,SD,SW,REGEL)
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

def plan_posts():
    v = View(40, 40, 40)
    v.rect(-OV,-OV,W+2*OV,D+2*OV,'none')
    v.rect(0,0,W,D,'none',dash='2 1.2')
    for yy,c in zip(PY,BY): v.rect(0,c-BW/2,W,BW,'none',dash='1 1',c='#555')
    for x in PX:
        for y in PY: v.rect(x,y,P,P,WOOD)
    for a,b in BAYS:
        v.rect(a,0,b-a,RT,RABAT)
        for x in studs(a,b): v.rect(x,RT,SW,SD,REGEL)
    plan_schuur(v)
    for xc in TXC:
        v.rect(xc-TW/2,SY0,TW,SY1-SY0,BEAM)
        v.o.append(text(v.X(xc)-3,v.Y(1900),'koppelbalk',2.6,rot=-90))
    for i in range(3):
        m=(PX[i]+P+PX[i+1])/2
        if i==0:
            v.o.append(text(v.X(m),v.Y(1400),'SCHUURTJE',3.6,weight=700))
            v.o.append(text(v.X(m),v.Y(1400)+5,f'buitenmaat {RX} &#215; {FY} mm',2.8))
            continue
        v.o.append(text(v.X(m),v.Y(1400),f'COMPARTIMENT {i+1}',3.6,weight=700))
        v.o.append(text(v.X(m),v.Y(1400)+5,f'{PX[i+1]-PX[i]-P} &#215; {PY[1]-P} mm vrij tussen palen',2.8))
    v.dimh([x+P/2 for x in PX],0,-6)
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
    for x in PX:
        for y in PY: v.rect(x,y,P,P,'none',dash='1 .8')
    for a,wd,c in [(PL,PL,GREEN2),(OV,PL,GREEN)]:
        v.rect(-a,-a,W+2*a,wd,c); v.rect(-a,D+a-wd,W+2*a,wd,c)
        v.rect(-a,-a+wd,wd,D+2*a-2*wd,c); v.rect(W+a-wd,-a+wd,wd,D+2*a-2*wd,c)
    v.dimh([JC[1],JC[2]],0,-6,['h.o.h. 610'])
    v.dimh([-OV,W+OV],0,-12,[f'{WB}'])
    v.dimv([-OV,D+OV],0,-8,[f'{DB}'])
    v.o.append(text(v.X(0),v.Y(D)+6,f'{N} dakbalken 44 &#215; 143, h.o.h. 610 mm (eerste vak 572, laatste 280), op 2 liggers 69 &#215; 169 (45 mm ingekeept)',3,'start'))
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
    for wa,wb in BAYS:
        for r in range(ROWS):
            z=WZ0+r*RW; top=z+RW if r<ROWS-1 else RTOP
            box(wa,wb,0,RT,k_(z),k_(top),RABAT)
        box(wa,wb,RT,RT+SD,k_(WZ0),k_(WZ0+SW),REGEL)
        for x in studs(wa,wb): box(x,x+SW,RT,RT+SD,k_(WZ0+SW),k_(WZ1-SW),REGEL)
        box(wa,wb,RT,RT+SD,k_(WZ1-SW),k_(WZ1),REGEL)
    def quad(pts,col,w=.15): o.append(poly([pr(*q) for q in pts],col,w))
    def schuur_iso():
        quad([(RX,SY0,WZ0),(RX,SY1,WZ0),(RX,SY1,zj(SY1)),(RX,SY0,zj(SY0))],ULX)
        for zs in (1320,2540): quad([(RX,SY0,zs),(RX,SY1,zs),(RX,SY1,zs+3),(RX,SY0,zs+3)],'#6b5a38',.1)
        def vw(x0,x1,z0,z1,col,dy=0): quad([(x0,FY+dy,z0),(x1,FY+dy,z0),(x1,FY+dy,z1),(x0,FY+dy,z1)],col)
        for z0,z1 in frows(): vw(FA,FB,z0,z1,RABAT)
        for n,(x0,x1,z0,z1) in enumerate(LEAVES):
            vw(x0,x1,z0,z1,DOORC)
            for i in range(1,12):
                z=z0+RH+RW*(i-1); vw(x0,x1,z,z+4,'#333')
            for z in (250,1100,1950): vw(x0 if n==0 else x1-330,x0+330 if n==0 else x1,z,z+50,'#222')
            vw(x1-170 if n==0 else x0+40,x1-40 if n==0 else x0+170,1025,1075,'#222')
    for y,h,c in zip(PY,[HP_A,HP_V],BY):
        if y==PY[1]:
            schuur_iso()
            for xc in TXC:
                box(xc-TW/2,xc+TW/2,SY0,SY1,k_(TZ0),k_(TZ1),BEAM)
                for c_,d_ in SCHOOR_D: quad([(xc+TW/2,a,z) for a,z in schoor(c_,TZ0,d_,SYB)],BEAM)
        for x in PX: box(x,x+P,y,y+P,k_(0),k_(h),WOOD)
        box(0,W,c-BW/2,c+BW/2,k_(h),k_(h+BH),BEAM)
    for c_,d_ in SCHOOR_V:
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
    v.o.append(text(40,242,'Bevestigen met RVS-schroeven. Buitenmaat dakrand: 9500 &#215; 3000 mm (excl. daktrim).',3.2,'start'))
    return v.svg()

def achteraanzicht():
    v=View(30,28,40)
    M=lambda x: W-x                      # gezien van achteren: gespiegeld
    for x in PX: v.rect(M(x+P),Z(HP_A),P,HP_A,WOOD)
    v.rect(0,Z(HP_A+BH),W,BH,BEAM)
    for a,b in BAYS: rabat_aanzicht(v,M(b),M(a))
    b,t=inner(-PL); v.rect(-PL,Z(t),W+2*PL,t-b,GREEN2)
    b,t=outer(-OV); v.rect(-OV,Z(t),W+2*OV,PH,GREEN)
    v.rect(-OV-2,Z(t+3),W+2*OV+4,43,ALU)
    v.o.append(line(v.X(-300),v.Y(3000),v.X(W+300),v.Y(3000),.6))
    for i,lab in [(2,'COMP. 3'),(1,'COMP. 2'),(0,'SCHUUR')]:
        m=M((PX[i]+P+PX[i+1])/2)
        v.o.append(f'<rect x="{v.X(m)-18:.2f}" y="{v.Y(1500)-4.5:.2f}" width="36" height="6.5" fill="#fff"/>')
        v.o.append(text(v.X(m),v.Y(1500),lab,3.2,weight=700))
    v.dimh([-OV,W+OV],3000,7,[f'{WB}'])
    v.dimv([3000,Z(WZ0),Z(RTOP),Z(WZ1)],-OV,-7,[f'{WZ0}',f'{RTOP-WZ0}',''])
    return v.svg()

def regelaanzicht():
    v=View(30,133,40)
    for x in PX: v.rect(x,Z(HP_A),P,HP_A,WOOD)
    v.rect(0,Z(HP_A+BH),W,BH,BEAM)
    for a,b in BAYS: regelwerk(v,a,b)
    v.o.append(line(v.X(-300),v.Y(3000),v.X(W+300),v.Y(3000),.6))
    for a,b in BAYS:
        c=[x+SW/2 for x in studs(a,b)]
        v.dimh(c,3000,7)
        v.dimh([a,b],3000,14)
    v.dimv([3000,Z(WZ0),Z(WZ1)],0,-7)
    a,b=BAYS[0]
    return v.svg()

def wanddetail_plattegrond():
    v=View(318,40,5)
    x0=PX[2]
    def r(u,y,w,h,f): v.rect(u-x0,y,w,h,f)
    r(x0,0,P,P,WOOD)
    for u,w in [(x0-190,190),(x0+P,190)]: r(u,0,w,RT,RABAT)
    r(x0-SW,RT,SW,SD,REGEL); r(x0+P,RT,SW,SD,REGEL)
    v.dimv([0,RT,RT+SD,P],P+190,6)
    v.dimh([-SW,0,P,P+SW],P,7)
    v.o.append(text(v.X(P/2),v.Y(0)-3,'ACHTERZIJDE',2.8,weight=700))
    v.o.append(text(v.X(P/2),v.Y(P)+13,'binnenzijde (tuin)',2.8))
    return v.svg()

def wanddoorsnede():
    v=View(340,95,18)
    h=HP_A
    # (diepte y, hoogte z) -> aanzicht
    v.rect(0,Z(h),P,h-WZ0,'none',dash='1.5 1')
    for r_ in range(ROWS):
        z=WZ0+r_*RW
        v.poly([(0,Z(z)),(11,Z(z)),(11,Z(z+20)),(RT,Z(z+20)),(RT,Z(z+RH)),(11,Z(z+RH))],RABAT,w=.12)
    v.rect(RT,Z(WZ0+SW),SD,SW,REGEL); v.rect(RT,Z(WZ1),SD,SW,REGEL)
    v.rect(RT,Z(WZ1-SW),SD,WZ1-WZ0-2*SW,'#e3e8d6')
    v.rect(BY[0]-BW/2,Z(h+BH),BW,BH,BEAM)
    v.o.append(line(v.X(-150),v.Y(3000),v.X(350),v.Y(3000),.6))
    v.dimv([3000,Z(WZ0),Z(RTOP),Z(WZ1)],0,-6,[f'{WZ0}',f'{RTOP-WZ0}',''])
    v.dimv([3000,Z(WZ1)],P,14)
    v.o.append(text(v.X(P)+3,v.Y(Z(RTOP))+8,f'{WZ1-RTOP} mm open',2.6,'start'))
    return v.svg()

def blad_wand():
    return (text(16,18,'ACHTERAANZICHT (gezien van achteren)',4,'start',700)+achteraanzicht()
      +text(16,122,'REGELWERK 44 &#215; 69 (gezien vanuit de tuin, rabat weggelaten)',4,'start',700)+regelaanzicht()
      +text(292,18,'DETAIL BIJ PAAL (bovenaanzicht, 1:5)',3.6,'start',700)+wanddetail_plattegrond()
      +text(292,90,'DOORSNEDE WAND (1:18)',3.6,'start',700)+wanddoorsnede()
      +''.join(text(16,230+i*5.6,t,3,'start') for i,t in enumerate([
        f'Zweeds rabat horizontaal: per compartiment (ook achter de schuur) {ROWS} delen van 2945 mm, werkend {RW} mm. Controleer de werkende maat bij levering.',
        'Buitenzijde rabat vlak met de achterkant van de palen; regels met de 69 mm in de diepte. De buitenmaat blijft gelijk.',
        f'Per compartiment {NST} staande regels van {WZ1-WZ0-2*SW} mm, h.o.h. ca. 580, tussen een onder- en bovenregel. Bovenregel aan de ligger schroeven.',
        f'Onderkant wand {WZ0} mm boven de bestrating; boven blijft {WZ1-RTOP} mm open onder de ligger. Boven de ligger vullen de dakklossen de vakken tussen de balken.',
        'Het rabat wordt van achteren gemonteerd. Is daar geen werkruimte (schutting of erfgrens), maak dan eerst losse panelen en plaats die.',
        'De wand vangt veel wind. Windverband: zie blad 8. Laat stabiliteit en fundering met wand beoordelen.'])))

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
        for z0,z1 in [(WZ0,1320),(1320,2540),(2540,9999)]: band(z0,z1,ULX)
    for y,h in zip(PY,[HP_A,HP_V]): v.rect(min(M(y),M(y+P)),Z(h),P,h,WOOD)
    for c,h in zip(BY,[HP_A,HP_V]): v.rect(M(c)-BW/2,Z(h+BH),BW,BH,BEAM)

def zijwand_regels(v, links):
    M=(lambda y: D-y) if links else (lambda y: y)
    for y,h in zip(PY,[HP_A,HP_V]): v.rect(min(M(y),M(y+P)),Z(h),P,h,WOOD)
    v.poly([(M(SY0),Z(WZ0)),(M(SY1),Z(WZ0)),(M(SY1),Z(WZ0+SW)),(M(SY0),Z(WZ0+SW))],REGEL)
    v.poly([(M(SY0),Z(zj(SY0))),(M(SY1),Z(zj(SY1))),(M(SY1),Z(zj(SY1)-SW)),(M(SY0),Z(zj(SY0)-SW))],REGEL)
    for y in SST:
        v.poly([(M(y),Z(WZ0+SW)),(M(y+SW),Z(WZ0+SW)),(M(y+SW),Z(zj(y+SW)-SW)),(M(y),Z(zj(y)-SW))],REGEL)
    if not links:
        for zs in (1320,2540):
            for a,b in zip(SST,SST[1:]): v.rect(M(a+SW),Z(zs+SW/2),b-a-SW,SW,'#cfd8b4')

def voorwand_kader(v, bekleed):
    for x in PX[:2]: v.rect(x,Z(HP_V),P,HP_V,WOOD)
    v.rect(0,Z(HP_V+BH),RX,BH,BEAM)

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
    return (o + T(16,19,'VOORWAND (vanuit de tuin)') + T(158,19,'LINKERWAND (rabat)') + T(284,19,'RECHTERWAND (underlayment, vanuit comp. 2)')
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
    notes=[f'Openslaande deuren: zelf te maken, 2 bladen van {LW} &#215; 2100 mm. Frames van 44 &#215; 69 plat, bekleed met rabat; draaien naar buiten.',
           f'Deuropening {DW} mm, in het midden van de voorwand. Naad zijkanten {LSIDE} mm, midden {LGAP} mm; in het werk passend afstellen.',
           'Scharnieren aan de buitenkanten. Standdeur vastzetten met schuiven boven en onder; loopdeur met slot. Naad afdekken met een naald.',
           'De schoren lopen vanaf de onderkant aan de scharnierzijde omhoog naar het midden.',
           'Open deuren steken ongeveer 540 mm buiten de dakrand. Zet ze vast met stormhaken.',
           'Wanden staan tussen de palen; de buitenkant ligt gelijk met de paalzijde, zodat de palen zichtbaar blijven.',
           'Zijwanden lopen door tot onder de dakbalken. Bovenregel vastzetten aan 3 klossen per zijde tussen twee dakbalken.',
           'Onder de wanden blijft 100 mm vrij (niet bij de deuren); onder de voor- en achterligger 20 mm. Rond de paalkoppen blijven kleine kieren.']
    return (T(16,19,'PLATTEGROND SCHUURTJE (1:25)')+o+T(213,19,'OPENSLAANDE DEUREN (1:20)')
            +''.join(text(16,208+i*6,n,3.1,'start') for i,n in enumerate(notes)))

def blad_schoren():
    T=lambda x,y,t: text(x,y,t,3.6,'start',700)
    grond=lambda v,a,b: v.o.append(line(v.X(a),v.Y(3000),v.X(b),v.Y(3000),.5))
    o=''
    # A voorrij
    v=View(24,24,50)
    voorwand(v)
    for x in PX: v.rect(x,Z(HP_V),P,HP_V,WOOD)
    v.rect(0,Z(HP_V+BH),W,BH,BEAM); schoren_voor(v); grond(v,-200,W+200)
    v.dimh([PX[1]+P,PX[1]+P+SX,PX[2]-SX,PX[2]],3000,6)
    v.dimv([3000,Z(HP_V-SX),Z(HP_V)],W,7)
    o+=v.svg()
    # B achterrij, gezien vanuit de tuin
    v=View(24,108,50)
    for a,b in BAYS: regelwerk(v,a,b)
    for x in PX: v.rect(x,Z(HP_A),P,HP_A,WOOD)
    v.rect(0,Z(HP_A+BH),W,BH,BEAM)
    for a,b in BAYS: kruis(v,a,b,WZ0,HP_A)
    grond(v,-200,W+200); v.dimh([-0]+[e for a,b in BAYS for e in (a,b)]+[W],3000,6)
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
    # D linkerwand schuur, gezien van buiten
    v=View(252,145,40)
    zijwand_regels(v,True)
    kruis(v,D-SY1,D-SY0,WZ0,min(HP_A,HP_V))
    grond(v,0,D)
    v.o.append(text(v.X(D-SY1),v.Y(3000)+5,'voor',2.8,'start',700)); v.o.append(text(v.X(D-SY0),v.Y(3000)+5,'achter',2.8,'end',700))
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
    notes=[f'Voorrij, comp. 2 en 3: 4 schoren 69 &#215; 94, been {SX} mm, in het vlak van de ligger. Vrije hoogte onder de schoorvoet: {HP_V-SX} mm.',
           f'Paallijn 3 en 4 (voor-achter): koppelbalk 69 &#215; 169 tussen de palen, bovenkant {TZ1} mm, met 2 schoren (been {SYB} mm).',
           f'Onder deze koppelbalk is de hoogte {TZ0} mm; bij de paal onder de schoor {TZ0-SYB} mm.',
           'Achterwand (3 vakken) en linkerwand schuur: gekruist windverbandband op de binnenkant van het regelwerk, strak gespannen.',
           'Uiteinden van het band op de palen vastzetten (niet alleen op de wandregels). Rechterwand schuur: underlayment ook op de palen schroeven.',
           'Het dakbeschot, vastgeschroefd volgens het schroefpatroon, en de stormankers brengen de windkracht naar deze lijnen.',
           'LET OP: dit is een voorstel, niet berekend. Laat schoren, verbindingen en vooral de paalvoeten (stelplaat op draadeind) beoordelen.']
    return (o+T(16,18,'A. VOORRIJ: SCHOREN (1:50)')+T(16,101,'B. ACHTERRIJ: WINDVERBAND, gezien vanuit de tuin (1:50)')
        +T(236,18,'C. PAALLIJN 3 EN 4: KOPPELBALK + SCHOREN (1:35)')+T(236,138,'D. LINKERWAND SCHUUR (1:40)')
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
      + text(12,279,'Overkapping achtertuin &#8212; Heuvelhof 27 &#8212; versie 5',4.5,'start',700)
      + text(12,285,'Voorlopig ontwerp, niet constructief getoetst. Maten in mm; in het werk controleren.',2.8,'start')
      + text(240,279,title,4,'start',700)
      + text(240,285,f'Schaal {scale} (A3, 100% afdrukken)  |  30-11-2026',2.8,'start')
      + text(408,282,f'Blad {nr}/8',4,'end',700))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">{frame}{body}{tb}</svg>'

s1 = (text(16,20,'3D-IMPRESSIE VERSIE 5 (met schoren en koppelbalken)',4,'start',700) + iso()
  + text(16,188,'MATERIAALSTAAT (indicatief, netto lengtes, excl. zaagverlies)',3.6,'start',700)
  + table(16,195,['Onderdeel','Doorsnede','Aantal','Lengte'],[
      ['Staander voor (zie punt 4)','150 &#215; 150','4','2630 &#8722; poer'],
      ['Staander achter (zie punt 4)','150 &#215; 150','4','2590 &#8722; poer'],
      ['Liggerdeel (las boven paal)','69 &#215; 169','6','3170 / 3096 / 3170'],
      ['Dakbalk','44 &#215; 143',f'{N}',f'{D}'],
      ['Underlayment TG2','2440 &#215; 1220 &#215; 18','10 pl.','&#8212;'],
      ['Opstaande dakrand','44 &#215; 69','&#8212;','24,7 m'],
      ['Dakrandplank Douglas, 2 lagen','16 &#215; 140','&#8212;','49,7 m'],
      ['Aluminium daktrim + 4 hoeken','&#8212;','&#8212;','ca. 26 m'],
      ['Dakbedekking, bv. EPDM','&#8212;','1','ca. 3,6 &#215; 10,1 m'],
      ['Betonpoer','150 &#215; 150','8','600'],
      ['Zweeds rabat (wanden en deuren)','11-22 &#215; 195','&#8212;','zie lijst'],
      ['Wandregels (incl. deurframe)','44 &#215; 69','&#8212;','zie lijst'],
      ['Underlayment rechterwand schuur','2440 &#215; 1220 &#215; 18','3 pl.','&#8212;'],
      ['Openslaande deuren, zelf te maken','900 &#215; 2100','2','&#8212;'],
      ['Schoren','69 &#215; 94','8','4x 849 / 4x 707'],
      ['Koppelbalk voor-achter','69 &#215; 169','2',f'{SY1-SY0}']],[56,38,16,34])
  + text(182,192,'AANDACHTSPUNTEN VOOR UITVOERING',3.6,'start',700)
  + ''.join(text(182,200+i*5.6,s,2.9,'start') for i,s in enumerate([
      '1. Stabiliteit: schoren, koppelbalken en windverband volgens blad 8 (voorstel, laten beoordelen).',
      '2. Houtmaten en overspanningen laten controleren, zeker bij een sedumdak of zonnepanelen.',
      '3. Fundering (poeren) en paalvoeten bepalen op basis van de ondergrond; stabiel funderen.',
      '4. Paallengte = maat in staat min hoogte bovenkant stelplaat boven bestrating. Top dakrand: '+f'{round(HMAX)} mm.',
      '5. Hemelwater: uitlopen door de dakrand aan de achterzijde (lage kant), plus noodoverstort.',
      '6. Vergunning en erfgrens: vooraf toetsen via de vergunningcheck in het Omgevingsloket.',
      '7. Houtafwerking (beits of olie, kopse kanten): nog te kiezen.',
      '8. Schuurtje: vloer en elektra zijn niet uitgewerkt.'])))
s2 = (text(16,20,'VOORAANZICHT',4,'start',700) + front() + text(16,145,'ZIJAANZICHT (rechts)',4,'start',700) + side()
  + text(215,175,'LEGENDA (dakopbouw: zie detail blad 4)',3.6,'start',700)
  + ''.join(f'<rect x="215" y="{181+i*8}" width="8" height="5" fill="{c}" stroke="{INK}" stroke-width=".15"/>'+text(227,185+i*8,s,3,'start') for i,(c,s) in enumerate([
      (ALU,'Aluminium daktrim over EPDM'),(GREEN,'Dakrand buitenste plank, Douglas 16 &#215; 140'),(GREEN2,'Dakrand binnenste plank, Douglas 16 &#215; 140'),
      (BEAM,'Liggers 69 &#215; 169 mm'),(ULX,'Underlayment rechterwand schuur'),(WVB,'Windverbandband (gestreept)'),(WOOD,'Staanders 150 &#215; 150 mm')])))
s3 = (text(16,17,'PLATTEGROND &#8212; PALENPLAN',4,'start',700) + plan_posts()
  + text(16,133,'PLATTEGROND &#8212; BALKENPLAN DAK',4,'start',700) + plan_roof()
  + text(40,241,'Boven = achterzijde, onder = voorzijde (tuinzijde, met 295 mm overstek). Maten palenplan zijn hart-op-hart tenzij anders aangegeven.',3,'start'))

pages=[sheet(1,'Overzicht en materiaal','n.v.t.',s1), sheet(2,'Aanzichten','1:35',s2), sheet(3,'Plattegronden','1:40',s3),
       sheet(4,'Detail dakrand','1:2',text(16,20,'DETAIL DAKRAND',4,'start',700)+detail()),
       sheet(5,'Achterwand','1:40 / detail 1:5 en 1:18',blad_wand()),
       sheet(6,'Schuurtje: wanden','1:30',blad_schuur()),
       sheet(7,'Schuurtje: plattegrond en deuren','1:25 / deuren 1:20',blad_schuurplan()),
       sheet(8,'Schoren en windverband','1:35 t/m 1:50 / detail 1:10',blad_schoren())]
html=('<!doctype html><meta charset="utf-8"><style>@page{size:420mm 297mm;margin:0}html,body{margin:0;padding:0}'
      'svg{display:block;font-family:Helvetica,Arial,sans-serif;break-after:page}</style>'+''.join(pages))
(HERE/'overkapping_ontwerp_v5.html').write_text(html)
subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless','--disable-gpu','--no-pdf-header-footer',
  f'--print-to-pdf={HERE/"overkapping_ontwerp_v5.pdf"}',(HERE/'overkapping_ontwerp_v5.html').as_uri()],check=True,capture_output=True)
print('max hoogte',HMAX)
