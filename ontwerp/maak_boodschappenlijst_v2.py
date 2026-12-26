#!/usr/bin/env python3
"""Boodschappenlijst + zaagplan (A4). Prijzen opgehaald van de webshops op 29-11-2026."""
import pathlib, subprocess
HERE=pathlib.Path(__file__).resolve().parent
BM='https://www.bouwmaat.nl/products/'; HO='https://www.houthandelonline.nl/'
def eur(x): return '&euro; '+f'{x:,.2f}'.replace(',','_').replace('.',',').replace('_','.')

# (aantal, omschrijving, lengte, art.nr, stukprijs, url, waarvoor)
bouwmaat=[
 (6,'Vuren C24 geschaafd 69 &times; 169','360 cm','858320',28.19,BM+'vuren-geschaafd-c24-69x169mm-fsc-mix-70-f10022','Liggers op de staanders'),
 (24,'Vuren C24 geschaafd 44 &times; 143','300 cm','575912',16.21,BM+'vuren-geschaafd-c24-44x143mm-fsc-mix-70-f10018','17 dakbalken + 7 voor klossen'),
 (7,'Vuren C24 geschaafd 44 &times; 69','360 cm','575921',5.94,BM+'vuren-geschaafd-c24-44x69mm-fsc-mix-70-f10019','4 dakrand + 3 naadklossen'),
 (2,'Vuren C24 geschaafd 44 &times; 69','300 cm','575919',4.95,BM+'vuren-geschaafd-c24-44x69mm-fsc-mix-70-f10019','Dakrand zijkanten'),
 (2,'Vuren C24 geschaafd 44 &times; 69','240 cm','575917',3.96,BM+'vuren-geschaafd-c24-44x69mm-fsc-mix-70-f10019','Dakrand voor en achter'),
 (12,'Vuren ge&iuml;mpregneerd 44 &times; 69','270 cm','10000138',7.86,BM+'vuren-geimpregneerd-44x69mm-70-pefc-f10583','Achterwand: 12 staande regels'),
 (4,'Vuren ge&iuml;mpregneerd 44 &times; 69','300 cm','10000139',8.84,BM+'vuren-geimpregneerd-44x69mm-70-pefc-f10583','Achterwand: onder- en bovenregels'),
 (10,'Elliottis underlayment TG2 18 mm','244 &times; 122 cm','589433',28.59,BM+'elliottis-underlayment-tg2-2440x1220x18mm-fsc-mix-70-589433','Dakbeschot'),
]
online=[
 (30,'Zweeds rabat Douglas 11-22 &times; 195, fijnbezaagd (werkend 175)','300 cm','',11.24,HO+'douglas-zw-rabat-11-22x195-180','Achterwand: 28 nodig + 2 reserve'),
 (8,'Douglas plank geschaafd 16 &times; 140','400 cm','',11.24,HO+'douglas-planken-geschaafd-16x140','Dakrand, 2 lagen rondom'),
 (8,'Douglas plank geschaafd 16 &times; 140','300 cm','',8.42,HO+'douglas-planken-geschaafd-16x140','Dakrand, 2 lagen rondom'),
 (8,'Douglas paal 150 &times; 150 fijnbezaagd','300 cm','',45.73,HO+'douglas-150x150-fijnbez','Staanders'),
 (8,'Betonpoer 15 &times; 15, antraciet, met M16 draadeind en stelplaat','60 cm','',18.96,HO+'betonpoer-antraciet-15x15','Onder de staanders'),
 (32,'Tellerkopschroef verzinkt 8 &times; 80','&mdash;','',0.56,HO+'betonpoer-antraciet-15x15','4 per stelplaat'),
]
overig=[
 ('Achterwand',[
  ('ca. 350 st. (280 nodig)','RVS-schroef 5 &times; 50','Rabat: 2 per regel op 1/3 en 2/3 van de plank, aan de uiteinden 1 in het midden. Voorboren'),
  ('1 doos (100 st.)','Schroef 5 &times; 100, buitenkwaliteit','Regelwerk, aan palen en achterligger'),
  ('1 bus','Impregneer voor zaagvlakken','Gezaagde uiteinden van de ge&iuml;mpregneerde regels')]),
 ('Bevestiging constructie',[
  ('1 doos (100 st.)','Houtbouwschroef 6 &times; 160, buitenkwaliteit','Dakbalk op ligger: 2 per kruising, 68 nodig'),
  ('34 st. + ankernagels/-schroeven','Stormanker','1 per kruising dakbalk/ligger'),
  ('16 st. + schroeven','Zware verzinkte koppelstrip of paalverbinder','Ligger op paal, 2 per paal; ook over de lassen'),
  ('1 doos (200 st.)','Schroef 5 &times; 90, buitenkwaliteit','Klossen, 4 per klos (192 nodig)'),
  ('1 doos (500 st.)','Schroef 4,5 &times; 50, RVS of verzinkt','Underlayment: rand h.o.h. 150, midden 300'),
  ('1 doos (100 st.)','Schroef 5 &times; 100, buitenkwaliteit','Opstaande rand, h.o.h. 400'),
  ('1 doos (200 st.)','RVS-schroef 4,5 &times; 60','Dakrandplanken, 2 per bevestigingspunt, h.o.h. ca. 600')]),
 ('Dak waterdicht',[
  ('1 st. ca. 3,6 &times; 10,1 m','EPDM-dakfolie uit &eacute;&eacute;n stuk','Maat bevestigen bij de leverancier'),
  ('volgens leverancier','Bijpassende EPDM-lijm en kit','Verbruik volgens verpakking'),
  ('ca. 26 m + 4 hoeken','Aluminium daktrim met bevestiging','Omtrek 25 m'),
  ('2 st.','EPDM stads- of zijuitloop + bladvanger','Door de achterrand'),
  ('1 st.','Noodoverstort','Achterrand'),
  ('ca. 2 &times; 3 m','Regenpijp met bochten en beugels','Afvoerpunt zelf bepalen')]),
 ('Fundering en afwerking',[
  ('n.t.b.','Stabilisatiezand of snelbeton, eventueel grind','Hoeveelheid hangt af van gatmaat en ondergrond'),
  ('n.t.b.','Grondverf/beits voor buiten + kopshoutafdichting','Zeker voor de zichtbare uiteinden van het vuren')]),
]
def tabel(rows):
    tot=0; h='<table><tr><th class="v"></th><th>Aantal</th><th>Artikel</th><th>Lengte / maat</th><th>Art.nr</th><th class="r">Per stuk</th><th class="r">Totaal</th></tr>'
    for n,o,l,a,pr,u,w in rows:
        tot+=n*pr
        h+=f'<tr><td class="v">&#9744;</td><td><b>{n}</b></td><td><a href="{u}">{o}</a><br><small>{w}</small></td><td>{l}</td><td>{a}</td><td class="r">{eur(pr)}</td><td class="r">{eur(n*pr)}</td></tr>'
    return h+'</table>',tot
t1,s1=tabel(bouwmaat); t2,s2=tabel(online)
incl=s1*1.21+s2

def platen():
    k=180/9468; o=['<svg width="184mm" height="62mm" viewBox="-2 -2 184 62">']
    rows=[(0,1220,[(0,2440,'A'),(2440,2440,'B'),(4880,2440,'C'),(7320,2148,'D')]),
          (1220,1220,[(0,1220,'E1'),(1220,2440,'F'),(3660,2440,'G'),(6100,2440,'H'),(8540,928,'E2')]),
          (2440,528,[(0,2440,'I1'),(2440,2440,'I2'),(4880,2440,'J1'),(7320,2148,'J2')])]
    for y,h,ps in rows:
        for x,w,n in ps:
            o.append(f'<rect x="{x*k:.2f}" y="{y*k:.2f}" width="{w*k:.2f}" height="{h*k:.2f}" fill="#e8dcc0" stroke="#222" stroke-width=".3"/>')
            o.append(f'<text x="{(x+w/2)*k:.2f}" y="{(y+h/2)*k+1:.2f}" font-size="2.8" text-anchor="middle">{n}: {w} &#215; {h}</text>')
    return ''.join(o)+'</svg>'

extra=''.join(f'<h3>{kop}</h3><table><tr><th class="v"></th><th style="width:24%">Aantal</th><th>Artikel</th><th>Toelichting</th></tr>'+
   ''.join(f'<tr><td class="v">&#9744;</td><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a,b,c in r)+'</table>' for kop,r in overig)
zaag=[('Zweeds rabat, 28 &times; 300','Per compartiment 14 delen van 2945 mm (in het werk nameten). 3 mm werkruimte volgens de leverancier.'),
 ('44 &times; 69 ge&iuml;mpr., 12 &times; 270',"Staande regels van 2402 mm. Pas zagen na meting van de afstand tussen bestrating en achterligger."),
 ('44 &times; 69 ge&iuml;mpr., 4 &times; 300','Onder- en bovenregels van 2945 mm.'),
 ('69 &times; 169, 6 &times; 360','Per ligger: 3170 + 3096 + 3170 mm. Lassen op het hart van de 2e en 3e paal.'),
 ('44 &times; 143, 17 &times; 300','Dakbalken, elk 2936 mm. 45 mm inkepen op beide liggers; bij het afschot de keep pas aftekenen.'),
 ('44 &times; 143, 7 &times; 300','32 klossen tussen de balken, boven beide liggers. <b>Eerst in de hoogte op 98 mm zagen</b> (143 &minus; 45 mm inkeping). Lengtes per ligger 14 &times; 566, 1 &times; 528, 1 &times; 236. Maximaal 5 per lengte.'),
 ('44 &times; 69, 3 &times; 360','16 klossen onder de plaatnaad, 2424 mm vanaf de achterkant van het balkwerk: 14 &times; 566, 1 &times; 528, 1 &times; 236.'),
 ('44 &times; 69, dakrand','Voor en achter elk 360 + 360 + 240 (= 9600, op 9468 afkorten). Zijkanten elk 2880 uit 300.'),
 ('Douglas, voor en achter: binnenste laag','Elk 3660 (uit 400) + 3660 (uit 400) + 2148 (uit 300) = 9468. Lassen op het hart van een dakbalk.'),
 ('Douglas, voor en achter: buitenste laag','Elk 2456 (uit 300) + 3660 (uit 400) + 3384 (uit 400) = 9500. Lassen op een balk en versprongen met de binnenste laag.'),
 ('Douglas, zijkanten, 4 &times; 300','Binnenste laag 2 &times; 2936, buitenste laag 2 &times; 2968. Voor en achter lopen over de hoeken door. Geen reserveplank meegerekend.'),
 ('150 &times; 150, 8 &times; 300','Voor: 4 &times; (2630 &minus; h). Achter: 4 &times; (2590 &minus; h). h = bovenkant stelplaat boven bestrating. Eerst poeren stellen, dan zagen.')]

html=f'''<!doctype html><html lang="nl"><meta charset="utf-8"><title>Boodschappenlijst overkapping v2</title><style>
@page{{size:A4;margin:12mm}} body{{font:9.5pt Helvetica,Arial,sans-serif;color:#1a1a1a;margin:0}}
h1{{font-size:16pt;margin:0 0 2mm}} h2{{font-size:12pt;margin:5mm 0 2mm}} h3{{font-size:10pt;margin:3mm 0 1mm}}
table{{width:100%;border-collapse:collapse}} th,td{{border-bottom:.2mm solid #bbb;padding:1.3mm 1.2mm;text-align:left;vertical-align:top}}
.r{{text-align:right;white-space:nowrap}} .v{{width:5mm;font-size:12pt}} small{{color:#555}} a{{color:#1a1a1a}} tr{{break-inside:avoid}}
.pb{{break-before:page}}</style>
<h1>Boodschappenlijst versie 2: met rabat achterwand</h1>
<div>Heuvelhof 27 &middot; prijzen opgehaald op 29-11-2026 &middot; excl. bezorgkosten</div>
<h2>1. Bouwmaat (prijzen excl. btw)</h2>{t1}
<p class="r">Subtotaal excl. btw {eur(s1)} &middot; <b>incl. 21% btw {eur(s1*1.21)}</b></p>
<h2>2. HouthandelOnline (prijzen incl. btw)</h2>{t2}
<p class="r"><b>Subtotaal incl. btw {eur(s2)}</b></p>
<p class="r" style="font-size:11.5pt"><b>Totaal 1 + 2 incl. btw: {eur(incl)}</b></p>
<p><b>Meerprijs achterwand t.o.v. versie 1 (geprijsde artikelen, incl. btw): {eur((12*7.86+4*8.84)*1.21+30*11.24)}</b></p>
<small>Bouwmaat toont staffelkorting (bij de 69 &times; 169: 5% vanaf 10 en 10% vanaf 20 stuks); niet verrekend. HouthandelOnline toonde Black Friday-prijzen.</small>
<div class="pb"></div><h2 style="margin-top:0">3. Overige materialen (niet geprijsd; richtaantallen)</h2>{extra}
<p><b>Niet in deze lijst:</b> schoren of windverbanden en hun bevestiging (eerst het type bepalen; nodig voor de stabiliteit),
andere wanden of deuren, en gereedschap.</p>
<div class="pb"></div><h2 style="margin-top:0">4. Zaagplan hout</h2><table>{''.join(f'<tr><td style="width:30%"><b>{a}</b></td><td>{b}</td></tr>' for a,b in zaag)}</table>
<h2>5. Plaatindeling dakbeschot (boven = achterzijde)</h2>{platen()}
<p>Lange zijde haaks op de dakbalken; naden in verband. E1 en E2 komen uit &eacute;&eacute;n plaat; I1 + I2 en J1 + J2 elk uit &eacute;&eacute;n plaat (2 stroken van 528).
In totaal 10 platen. Bij de stroken past maar &eacute;&eacute;n van de twee op de messing-en-groef: zaag daarom bij de naad op 2440 mm (vanaf de achterrand van het beschot) de messing/groef recht af en
ondersteun die naad met de 44 &times; 69 klossen. Controleer de werkende plaatmaat bij levering en houd de dilatievoeg van de leverancier aan.</p></html>'''
(HERE/'boodschappenlijst_v2.html').write_text(html)
subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless','--disable-gpu','--no-pdf-header-footer',
 f'--print-to-pdf={HERE/"boodschappenlijst_v2.pdf"}',(HERE/'boodschappenlijst_v2.html').as_uri()],check=True,capture_output=True)
print(round(s1,2),round(s1*1.21,2),round(s2,2),round(incl,2))
