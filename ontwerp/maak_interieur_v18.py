#!/usr/bin/env python3
"""Inrichtingsplattegrond (bovenaanzicht) bij versie 18. Geen onderdeel van de bouwtekening. Maten in mm, 1:30 op A3."""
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
# rechterwand met nieuwe deur naar het terras
DY0, DY1 = 1880, 2730                   # kozijn 850, deurblad 800
RX = 3000                               # buitenmaat schuur
for y0,h in ((150,DY0-150),(DY1,2850-DY1)):
    rect(RX-131,y0,131,h,'#dcc99b'); rect(RX-98,y0,80,h,'#f6d9a0',.1)
line(X(RX-131),Y(DY1),X(RX-131-800),Y(DY1),.9,'#a8733f')                            # deurblad, draait de schuur in
arc(RX-131,DY1,800,180,270)
rect(RX-240,1050,100,500,'#555')
text(X(RX-300),Y(1330),'verdeler',2.6,'end')
# palen
for x,y in [(0,0),(2850,0),(6318,0),(9786,0),(0,2850),(2850,2850),(5834,2850),(8818,2850)]:
    rect(x,y,150,150,'#d4bf70')
# schuifpuien achter de palen
for x0 in (3000,5984):
    for i in range(4): rect(x0+i*(2984-940)/3,2750+i*23,940,22,'#2b2b2b',.05)
# tafel 2 x 1 m met 6 stoelen
TX, TY = 4300, 565
def stoel(cx,cy,kant):
    rect(cx-230,cy-230,460,460,'#b9a68c',rx=70)
    r={'b':(cx-230,cy-290,460,90),'o':(cx-230,cy+200,460,90),'l':(cx-290,cy-230,90,460),'r':(cx+200,cy-230,90,460)}[kant]
    rect(*r,'#8d7a60',rx=40)
rect(TX,145,2000,500,'#b9a68c',rx=40); rect(TX,145,2000,90,'#8d7a60',rx=40)          # lange bank langs de achterzijde
for cx in (TX+340,TX+1000,TX+1660): stoel(cx,TY+1130,'o')
# keukenblok over de volle lengte: van de achterwand tot aan het deurkozijn; gasstel in de hoek
KY0, KY1 = 145, DY0
rect(RX,KY0,600,KY1-KY0,'#d9d9d6',.3)
for y in (KY0,KY0+600,KY0+1200): rect(RX,y,600,min(600,KY1-y),'none',.15,dash='1 .6')
rect(RX+30,KY0+30,540,540,'#4a4a4a',.2,rx=30)                                    # gasstel 60 cm
for gx,gy,r in ((170,170,95),(430,170,70),(170,430,70),(430,430,95)):
    o.append(f'<circle cx="{X(RX+gx):.2f}" cy="{Y(KY0+gy):.2f}" r="{r/S:.2f}" fill="none" stroke="#fff" stroke-width=".35"/>')
rect(RX+90,KY0+690,420,420,'#f4f6f7',.2,rx=60)                                   # spoelbak
o.append(f'<circle cx="{X(RX+300):.2f}" cy="{Y(KY0+900):.2f}" r="1.1" fill="#555"/>')     # afvoer
line(X(RX+300),Y(KY0+900),X(RX+300),Y(-32),.5,'#8a4b12','2 1')                      # afvoerleiding onder de vloer
text(X(RX+470),Y(KY0+1220),'aanrechtblad',2.8,rot=90,anchor='start')
text(X(RX+380),Y(-90),'afvoer',2.6,'start')
rect(TX,TY,2000,1000,'#c8a06a',.3,rx=40)
text(X(TX+1000),Y(TY+480),'eettafel',3.4,weight=700); text(X(TX+1000),Y(TY+720),'2000 &#215; 1000',2.8)
# loungehoekbank 2,5 x 2,5 m, rechtsachter
BX1, BY0, L, RUG, ZIT = 9786, 145, 2500, 200, 700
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
dimv(DY0,DY1,X(RX)+5,'deur 800')
dimv(145,745,X(RX+600)+4,'gas 600'); dimv(145,DY0,X(RX+600)+10,f'blad {DY0-145}')
text(X(1500),Y(1500),'SCHUUR',5,weight=700)
text(X(4800),Y(3000)+9,'schuifpui',3); text(X(7600),Y(3000)+9,'schuifpui',3)
text(X(5000),Y(3000)+28,'VOOR (tuinzijde)',3.6,weight=700); text(X(5000),Y(0)-22,'ACHTER',3.6,weight=700)

kop=text
kop(16,22,'INRICHTING, bovenaanzicht (1:30)',5,'start',700)
for i,t in enumerate(['Alleen ter indicatie van de indeling; geen onderdeel van de constructie.',
    'Deur van de schuur naar het terras: in de rechterwand, aan de voorzijde, deurblad 800 mm, draait de schuur in.',
    'Bank 2000 &#215; 500 mm aan de achterzijde en 3 stoelen aan de voorzijde. Aanrecht: gasstel 600 in de hoek, kast 600 met spoelbak, kast 535.',
    'Bank 2500 &#215; 2500 mm: zitvlak 700 mm plus 200 mm rugleuning, dus 900 mm diep.']):
    text(16,225+i*6.5,t,3.4,'start')
text(16,279,'Overkapping achtertuin &#8212; Heuvelhof 27 &#8212; inrichting bij versie 18',4.5,'start',700)
text(408,279,'A3, 100% afdrukken  |  26-12-2026',3,'end')
svg=('<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">'
     '<rect x="8" y="8" width="404" height="281" fill="none" stroke="#1a1a1a" stroke-width=".5"/>'+''.join(o)+'</svg>')
(HERE/'inrichting_v18.html').write_text('<!doctype html><meta charset="utf-8"><title>Inrichting versie 18</title><style>@page{size:420mm 297mm;margin:0}body{margin:0}svg{display:block;font-family:Helvetica,Arial,sans-serif}@media screen{svg{width:100%;height:auto}}</style>'+svg)
subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless','--disable-gpu','--no-pdf-header-footer',
  f'--print-to-pdf={HERE/"inrichting_v18.pdf"}',(HERE/'inrichting_v18.html').as_uri()],check=True,capture_output=True)
