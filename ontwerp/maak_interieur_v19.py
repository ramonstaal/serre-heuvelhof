#!/usr/bin/env python3
"""Inrichtingsplattegrond (bovenaanzicht) bij versie 19. Geen onderdeel van de bouwtekening. Maten in mm, 1:30 op A3."""
import pathlib, subprocess, math
HERE = pathlib.Path(__file__).resolve().parent
INK='#1a1a1a'
o=[]
S=30; OX, OY = 43, 62
X=lambda x: OX+x/S
Y=lambda y: OY+y/S                      # y=0 achterzijde (boven), y=3000 voorzijde
def rect(x,y,w,h,fill,sw=.2,c=INK,rx=0,dash=''):
    o.append(f'<rect x="{X(x):.2f}" y="{Y(y):.2f}" width="{w/S:.2f}" height="{h/S:.2f}" rx="{rx/S:.2f}" fill="{fill}" stroke="{c}" stroke-width="{sw}" stroke-dasharray="{dash}"/>')
def line(x1,y1,x2,y2,sw=.2,c=INK,dash=''):
    o.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{sw}" stroke-dasharray="{dash}"/>')
def text(x,y,s,size=3,anchor='middle',weight=400,rot=0):
    t=f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot else ''
    o.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{INK}"{t}>{s}</text>')
def arc(hx,hy,r,a0,a1):
    pts=[(hx+r*math.cos(math.radians(a0+(a1-a0)*i/15)), hy+r*math.sin(math.radians(a0+(a1-a0)*i/15))) for i in range(16)]
    o.append('<polyline points="'+' '.join(f'{X(a):.2f},{Y(b):.2f}' for a,b in pts)+'" fill="none" stroke="#666" stroke-width=".2" stroke-dasharray="1.2 .8"/>')
def dimh(a,b,y,label=None):             # y in mm op papier
    line(X(a),y,X(b),y,.15)
    for x in (a,b): line(X(x),y-1.5,X(x),y+1.5,.2)
    text((X(a)+X(b))/2,y-1,label or str(b-a),2.8)
def dimv(a,b,x,label=None):
    line(x,Y(a),x,Y(b),.15)
    for y in (a,b): line(x-1.5,Y(y),x+1.5,Y(y),.2)
    text(x-1,(Y(a)+Y(b))/2,label or str(b-a),2.8,rot=-90)

# vloer en dakrand
rect(-32,0,10000,3000,'#eceae4',.3)
rect(-32,-32,10000,3182,'none',.2,'#888',dash='2 1')
# schuur
rect(0,150,22,2700,'#c9925a'); rect(150,0,2700,22,'#c9925a')                    # linker- en achterwand
for a,b in ((150,590),(2410,2850)): rect(a,2978,b-a,22,'#c9925a')               # voorwand
for hx,d in ((598,1),(2402,-1)):                                                # dubbele deur naar de tuin
    line(X(hx),Y(3000),X(hx),Y(3900),.6,'#a8733f'); arc(hx,3000,900,90,0 if d==1 else 180)
# achterwand van het terras
for a,b in ((3000,6318),(6468,9786)):
    rect(a,0,b-a,22,'#c9925a')
    rect(a,32,b-a,80,'#f6d9a0',.1)
    for i in range(6): rect(a+i*(b-a-44)/5,32,44,95,'#9aa873',.1)
    rect(a,127,b-a,18,'#dcc99b',.1)
# wand tussen schuur en terras, zonder deur
RX = 3000                               # buitenmaat schuur
rect(RX-131,150,131,2700,'#dcc99b'); rect(RX-98,150,80,2700,'#f6d9a0',.1)
rect(RX-240,1050,100,500,'#555')
text(X(RX-300),Y(1330),'verdeler',2.6,'end')
# palen
for x,y in [(0,0),(2850,0),(6318,0),(9786,0),(0,2850),(2850,2850),(5834,2850),(8818,2850)]:
    rect(x,y,150,150,'#d4bf70')
# schuifpuien achter de palen
for x0 in (3000,5984):
    for i in range(4): rect(x0+i*(2984-940)/3,2750+i*23,940,22,'#2b2b2b',.05)
# tafel 2 x 1 m met 6 stoelen
TX, TY = 3000, 565
def stoel(cx,cy,kant):
    rect(cx-230,cy-230,460,460,'#b9a68c',rx=70)
    r={'b':(cx-230,cy-290,460,90),'o':(cx-230,cy+200,460,90),'l':(cx-290,cy-230,90,460),'r':(cx+200,cy-230,90,460)}[kant]
    rect(*r,'#8d7a60',rx=40)
rect(TX,145,2000,500,'#b9a68c',rx=40); rect(TX,145,2000,90,'#8d7a60',rx=40)          # lange bank langs de achterzijde
for cx in (TX+340,TX+1000,TX+1660): stoel(cx,TY+1130,'o')
# kookeiland: met de korte kant tegen de achterwand, 1800 lang, blad 1000 (kast 600 + overstek 400)
EX, EY, EL, EB = 5800, 145, 1800, 1000
rect(EX,EY,EB,EL,'#d9d9d6',.35,rx=30)
for y in (EY,EY+600,EY+1200): rect(EX,y,600,600,'none',.15,dash='1 .6')            # 3 kasten aan de tafelzijde
rect(EX+90,EY+90,420,420,'#f4f6f7',.2,rx=60)                                        # spoelbak
o.append(f'<circle cx="{X(EX+300):.2f}" cy="{Y(EY+300):.2f}" r="1.1" fill="#555"/>')
line(X(EX+300),Y(EY+300),X(EX+300),Y(-32),.5,'#8a4b12','2 1')                       # afvoer onder de vloer
rect(EX+30,EY+630,540,540,'#4a4a4a',.2,rx=30)                                       # gasstel 600
for gx,gy,r in ((170,170,95),(430,170,70),(170,430,70),(430,430,95)):
    o.append(f'<circle cx="{X(EX+gx):.2f}" cy="{Y(EY+600+gy):.2f}" r="{r/S:.2f}" fill="none" stroke="#fff" stroke-width=".35"/>')
for cy in (EY+300,EY+900,EY+1500):                                                  # barkrukken onder het overstek
    o.append(f'<circle cx="{X(EX+EB+50):.2f}" cy="{Y(cy):.2f}" r="{175/S:.2f}" fill="#b9a68c" stroke="{INK}" stroke-width=".25"/>')
text(X(EX+800),Y(EY+900),'kookeiland',3,weight=700,rot=90)
dimh(EX,EX+EB,Y(EY+EL)+5,'1000'); dimv(EY,EY+EL,X(EX)-3,'1800')
text(X(EX+300),Y(-90),'afvoer',2.6)
# pelletkachel 600 x 600 in de voorhoek, 100 mm vrij van de wand en de pui
PX0, PY0 = RX+100, 2050
rect(RX,PY0-100,800,800,'none',.2,'#c00',dash='1 .7')                              # onbrandbare vloerplaat / vrije zone
rect(PX0,PY0,600,600,'#3a3a3a',.3,rx=60)
o.append(f'<circle cx="{X(PX0+300):.2f}" cy="{Y(PY0+300):.2f}" r="{90/S:.2f}" fill="#999" stroke="#111" stroke-width=".25"/>')   # rookkanaal
text(X(RX+850),Y(PY0+330),'pelletkachel 600 &#215; 600',2.8,'start')
rect(TX,TY,2000,1000,'#c8a06a',.3,rx=40)
text(X(TX+1000),Y(TY+480),'eettafel',3.4,weight=700); text(X(TX+1000),Y(TY+720),'2000 &#215; 1000',2.8)
# loungehoekbank 2,5 x 2,5 m, rechtsachter
BX1, BY0, L, RUG, ZIT = 9936, 150, 2500, 200, 700
BX0, BY1 = BX1-L, BY0+L
def vorm(pts,fill):
    o.append('<polygon points="'+' '.join(f'{X(a):.2f},{Y(b):.2f}' for a,b in pts)+f'" fill="{fill}" stroke="{INK}" stroke-width=".25"/>')
vorm([(BX0,BY0),(BX1,BY0),(BX1,BY1),(BX1-RUG-ZIT,BY1),(BX1-RUG-ZIT,BY0+RUG+ZIT),(BX0,BY0+RUG+ZIT)],'#8796a3')
vorm([(BX0,BY0+RUG),(BX1-RUG,BY0+RUG),(BX1-RUG,BY1),(BX1-RUG-ZIT,BY1),(BX1-RUG-ZIT,BY0+RUG+ZIT),(BX0,BY0+RUG+ZIT)],'#b7c3cd')
for x in (BX0+800,BX1-RUG-ZIT): line(X(x),Y(BY0+RUG),X(x),Y(BY0+RUG+ZIT),.2)
for y in (BY0+RUG+ZIT,BY0+1700): line(X(BX1-RUG-ZIT),Y(y),X(BX1-RUG),Y(y),.2)
text(X(BX0+900),Y(BY0+600),'loungehoekbank',3.2,weight=700)
# maatlijnen bank
dimh(BX0,BX1,Y(0)-6,'2500'); dimv(BY0,BY1,X(9968)+8,'2500')
dimv(BY0+RUG,BY0+RUG+ZIT,X(BX0)-3,'zit 700')
# maten ruimte
dimh(-32,RX,Y(0)-13,'schuur 3032'); dimh(RX,9968,Y(0)-13,'terras 6968'); dimv(0,3000,X(-32)-8,'3000')
text(X(1500),Y(1500),'SCHUUR',5,weight=700)
text(X(4800),Y(3000)+9,'schuifpui',3); text(X(7600),Y(3000)+9,'schuifpui',3)
text(X(5000),Y(3000)+28,'VOOR (tuinzijde)',3.6,weight=700); text(X(5000),Y(0)-22,'ACHTER',3.6,weight=700)

kop=text
kop(16,22,'INRICHTING, bovenaanzicht (1:30)',5,'start',700)
for i,t in enumerate(['Alleen ter indicatie van de indeling; geen onderdeel van de constructie.',
    'Pelletkachel 600 &#215; 600 in de voorhoek bij de schuurwand, met rookkanaal door het dak. Geen deur tussen schuur en terras.',
    'Bank 2000 &#215; 500 mm aan de achterzijde en 3 stoelen aan de voorzijde. Kookeiland 1800 &#215; 1000: kasten aan de tafelzijde, overstek 400 met 3 barkrukken aan de bankzijde.',
    'Bank 2500 &#215; 2500 mm: zitvlak 700 mm plus 200 mm rugleuning, dus 900 mm diep.']):
    text(16,225+i*6.5,t,3.4,'start')
text(16,279,'Overkapping achtertuin &#8212; Heuvelhof 27 &#8212; inrichting bij versie 19',4.5,'start',700)
text(408,279,'A3, 100% afdrukken  |  26-12-2026',3,'end')
svg=('<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">'
     '<rect x="8" y="8" width="404" height="281" fill="none" stroke="#1a1a1a" stroke-width=".5"/>'+''.join(o)+'</svg>')
(HERE/'inrichting_v19.html').write_text('<!doctype html><meta charset="utf-8"><title>Inrichting versie 19</title><style>@page{size:420mm 297mm;margin:0}body{margin:0}svg{display:block;font-family:Helvetica,Arial,sans-serif}@media screen{svg{width:100%;height:auto}}</style>'+svg)
subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless','--disable-gpu','--no-pdf-header-footer',
  f'--print-to-pdf={HERE/"inrichting_v19.pdf"}',(HERE/'inrichting_v19.html').as_uri()],check=True,capture_output=True)
