#!/usr/bin/env python3
"""Boodschappenlijst + zaagplan (A4). Versie 7 (palen, dak, linkerwand). Prijzen opgehaald van de webshops op 29 en 30-11-2026."""
import pathlib, subprocess
from collections import Counter
HERE=pathlib.Path(__file__).resolve().parent
BM='https://www.bouwmaat.nl/products/'; HO='https://www.houthandelonline.nl/'
def eur(x): return '&euro; '+f'{x:,.2f}'.replace(',','_').replace('.',',').replace('_','.')


# ---- hoeveelheden voor de linkerwand en schoren, berekend uit de maten van de tekening ----
G={'__file__':str(HERE/'maak_tekening_v7.py')}
exec((HERE/'maak_tekening_v7.py').read_text().split('def line(')[0],G)
KERF=4
def rabat_stukken():
    return [(G['SY1']-G['SY0'],'linkerwand')]*G['FROWS']
def regel_stukken():
    SW=G['SW']; st=[]
    st += [(G['SY1']-G['SY0'],'onder/boven')]*2
    st += [(int(G['zj'](y+SW)-SW-G['WZ0']-SW)+1,'stijl, schuin passend') for y in G['SST']]
    st += [(528,'klos dak')]*3
    return [(round(l),n) for l,n in st]
def verdeel(stukken,maxlen):
    bakken=[]
    for l,n in sorted(stukken,key=lambda t:-t[0]):
        for b in bakken:
            if sum(x+KERF for x,_ in b)+l<=maxlen: b.append((l,n)); break
        else:
            assert l<=maxlen,(l,n); bakken.append([(l,n)])
    return bakken
def kies(bak,lengtes):
    nodig=sum(x for x,_ in bak)+KERF*(len(bak)-1)
    return min(L for L in lengtes if L>=nodig)
RAB=rabat_stukken(); RB=verdeel(RAB,3000)
RESERVE=2
REG=regel_stukken(); GB=[(kies(b,[2700,3000,3600]),b) for b in verdeel(REG,3600)]
import math
SL=round(G['SX']*math.sqrt(2)); SK=round(G['SYB']*math.sqrt(2))
SCH=[(SL,'schoor voor/achter')]*len(G['SCHOOR_V'])*2+[(SK,'schoor koppelbalk')]*len(G['TXC'])*2
SLK=round((G['SX']-G['SOFF'])*math.sqrt(2)); SKK=round((G['SYB']-G['SOFF'])*math.sqrt(2))
# paarsgewijs om-en-om gezaagd: lange + korte zijde na elkaar; 400 cm-planken
_L=[(SL,'lange zijde'),(SLK,'korte zijde')]*2; _K=[(SK,'lange zijde'),(SKK,'korte zijde')]*3
SB=[(4000,_L)]*3+[(4000,_K)]
assert 2*(SL+SLK)+4*KERF<=4000 and 3*(SK+SKK)+6*KERF<=4000
assert sum(len(b) for b in RB)==len(RAB) and sum(len(b) for _,b in GB)==len(REG)
cnt=Counter(L for L,_ in GB)
PRIJS={2700:('10000138',7.86),3000:('10000139',8.84),3600:('10000140',10.55)}

# (aantal, omschrijving, lengte, art.nr, stukprijs, url, waarvoor)
bouwmaat=[
 (6,'Vuren C24 geschaafd 69 &times; 169','360 cm','858320',28.19,BM+'vuren-geschaafd-c24-69x169mm-fsc-mix-70-f10022','Liggers op de staanders'),
 (25,'Vuren C24 geschaafd 44 &times; 143','300 cm','575912',16.21,BM+'vuren-geschaafd-c24-44x143mm-fsc-mix-70-f10018','18 dakbalken + 7 voor klossen'),
 (7,'Vuren C24 geschaafd 44 &times; 69','360 cm','575921',5.94,BM+'vuren-geschaafd-c24-44x69mm-fsc-mix-70-f10019','4 dakrand + 3 naadklossen'),
 (4,'Vuren C24 geschaafd 44 &times; 69','300 cm','575919',4.95,BM+'vuren-geschaafd-c24-44x69mm-fsc-mix-70-f10019','Dakrand: 2 zijkanten + 2 voor/achter (restlengte)'),
 (1,'Vuren C24 geschaafd 69 &times; 169','480 cm','858321',37.59,BM+'vuren-geschaafd-c24-69x169mm-fsc-mix-70-f10022','2 koppelbalken voor-achter'),
 (1,'Vuren C24 geschaafd 69 &times; 169','360 cm','858320',28.19,BM+'vuren-geschaafd-c24-69x169mm-fsc-mix-70-f10022','3e koppelbalk'),
 (11,'Elliottis underlayment TG2 18 mm','244 &times; 122 cm','589433',28.59,BM+'elliottis-underlayment-tg2-2440x1220x18mm-fsc-mix-70-589433','Dakbeschot'),
]
for L in sorted(cnt):
    bouwmaat.append((cnt[L],'Vuren ge&iuml;mpregneerd 44 &times; 69',f'{L//10} cm',PRIJS[L][0],PRIJS[L][1],BM+'vuren-geimpregneerd-44x69mm-70-pefc-f10583','Regelwerk linkerwand'))
online=[
 (len(RB)+RESERVE,'Zweeds rabat Douglas 11-22 &times; 195, fijnbezaagd (werkend 175)','300 cm','',11.24,HO+'douglas-zw-rabat-11-22x195-180',f'Linkerwand: {len(RB)} nodig + {RESERVE} reserve'),
 (8,'Douglas plank geschaafd 16 &times; 140','400 cm','',11.24,HO+'douglas-planken-geschaafd-16x140','Dakrand, 2 lagen rondom'),
 (8,'Douglas plank geschaafd 16 &times; 140','300 cm','',8.42,HO+'douglas-planken-geschaafd-16x140','Dakrand, 2 lagen rondom'),
 (len(SB),'Douglas regel 50 &times; 100 fijnbezaagd','400 cm','',16.12,HO+'douglas-50x100',f'{len(SCH)} schoren (50 dik, 100 in het vlak)'),
 (8,'Douglas paal 150 &times; 150 fijnbezaagd','300 cm','',45.73,HO+'douglas-150x150-fijnbez','Staanders'),
 (8,'Betonpoer 15 &times; 15, antraciet, met M16 draadeind en stelplaat','60 cm','',18.96,HO+'betonpoer-antraciet-15x15','Onder de staanders'),
 (32,'Tellerkopschroef verzinkt 8 &times; 80','&mdash;','',0.56,HO+'betonpoer-antraciet-15x15','4 per stelplaat'),
]
overig=[
 ('Schoren en windverband',[
  ('6 st. + ankernagels','Zware balkdrager voor balk 69 &times; 169','3 koppelbalken, aan beide einden; type met constructeur bepalen'),
  (f'{len(SCH)*4} st. (2 per schooreinde)','Houtbouwschroef of houtdraadbout, verzinkt, ca. 8 &times; 160','Schoren; type en lengte laten bevestigen, voorboren'),
  ('1 rol, minimaal 10 m','Geperforeerd windverbandband, verzinkt','1 kruis in de linkerwand: ca. 7 m netto, plus omslag op de palen'),
  ('2 st.','Bandspanner passend bij het windverbandband','1 per band'),
  ('1 doos','Ankernagels of -schroeven passend bij het band','Elke regelkruising en de uiteinden op de palen')]),
 ('Linkerwand',[
  ('1 doosje (200 st.)','RVS-schroef 5 &times; 50','Rabat op de regels, ca. 160 stuks; voorboren'),
  ('1 doos (100 st.)','Schroef 5 &times; 100, buitenkwaliteit','Regelwerk aan palen, liggers en klossen'),
  ('1 bus','Impregneer voor zaagvlakken','Gezaagde uiteinden van de ge&iuml;mpregneerde regels')]),
 ('Bevestiging constructie',[
  ('1 doos (100 st.)','Houtbouwschroef 6 &times; 160, buitenkwaliteit','Dakbalk op ligger: 2 per kruising, 72 nodig'),
  ('36 st. + ankernagels/-schroeven','Stormanker','1 per kruising dakbalk/ligger'),
  ('16 st. + schroeven','Zware verzinkte koppelstrip of paalverbinder','Ligger op paal, 2 per paal; ook over de lassen'),
  ('2 dozen (2 &times; 200 st.)','Schroef 5 &times; 90, buitenkwaliteit','Klossen, 4 per klos (204 nodig)'),
  ('1 doos (500 st.)','Schroef 4,5 &times; 50, RVS of verzinkt','Underlayment: rand h.o.h. 150, midden 300'),
  ('1 doos (100 st.)','Schroef 5 &times; 100, buitenkwaliteit','Opstaande rand, h.o.h. 400'),
  ('1 doos (200 st.)','RVS-schroef 4,5 &times; 60','Dakrandplanken, 2 per bevestigingspunt, h.o.h. ca. 600')]),
 ('Dak waterdicht',[
  ('1 st. ca. 3,6 &times; 10,6 m','EPDM-dakfolie uit &eacute;&eacute;n stuk','Maat bevestigen bij de leverancier'),
  ('volgens leverancier','Bijpassende EPDM-lijm en kit','Verbruik volgens verpakking'),
  ('ca. 27 m + 4 hoeken','Aluminium daktrim met bevestiging','Omtrek 26 m'),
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
    k=180/9968; o=['<svg width="184mm" height="62mm" viewBox="-2 -2 184 62">']
    rows=[(0,1220,[(0,2440,'A'),(2440,2440,'B'),(4880,2440,'C'),(7320,2440,'D'),(9760,208,'S')]),
          (1220,1220,[(0,2440,'E'),(2440,2440,'F'),(4880,2440,'G'),(7320,2440,'H'),(9760,208,'S')]),
          (2440,528,[(0,2440,'I'),(2440,2440,'I'),(4880,2440,'J'),(7320,2440,'J'),(9760,208,'S')])]
    for y,h,ps in rows:
        for x,w,n in ps:
            o.append(f'<rect x="{x*k:.2f}" y="{y*k:.2f}" width="{w*k:.2f}" height="{h*k:.2f}" fill="#e8dcc0" stroke="#222" stroke-width=".3"/>')
            o.append(f'<text x="{(x+w/2)*k:.2f}" y="{(y+h/2)*k+1:.2f}" font-size="2.8" text-anchor="middle">{n}: {w} &#215; {h}</text>')
    return ''.join(o)+'</svg>'

extra=''.join(f'<div style="break-inside:avoid"><h3>{kop}</h3><table><tr><th class="v"></th><th style="width:24%">Aantal</th><th>Artikel</th><th>Toelichting</th></tr>'+
   ''.join(f'<tr><td class="v">&#9744;</td><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a,b,c in r)+'</table></div>' for kop,r in overig)
zaag=[('69 &times; 169, 1 &times; 480 + 1 &times; 360','3 koppelbalken van 2341 mm (2 uit de 480, 1 uit de 360). Eerst de maat tussen de geplaatste palen meten.'),
 (f'Douglas 50 &times; 100, {len(SB)} &times; 400',f'{len(SCH)-len(G["TXC"])*2} schoren voor en achter: lange zijde {SL}, korte zijde {SLK}. {len(G["TXC"])*2} schoren onder de koppelbalken: lange zijde {SK}, korte zijde {SKK}. Beide einden 45&deg;, om-en-om uit de balk. Indeling: zie punt 8.'),
 ('69 &times; 169, 6 &times; 360',f'Per ligger: {G["PX"][1]+75} + {G["PX"][2]-G["PX"][1]} + {G["W"]-G["PX"][2]-75} mm. Lassen op het hart van de 2e en 3e paal.'),
 ('44 &times; 143, 18 &times; 300','Dakbalken, elk 2936 mm; de laatste balk komt op 170 mm van de voorlaatste. 45 mm inkepen op beide liggers; bij het afschot de keep pas aftekenen.'),
 ('44 &times; 143, 7 &times; 300','34 klossen tussen de balken, boven beide liggers. <b>Eerst in de hoogte op 98 mm zagen</b> (143 &minus; 45 mm inkeping). Lengtes per ligger 15 &times; 566, 1 &times; 528, 1 &times; 126. Indeling: 2 lengtes met 5 &times; 566 + 126, 2 lengtes met 528 + 4 &times; 566, 3 lengtes met 4 &times; 566.'),
 ('44 &times; 69, 3 &times; 360','17 klossen onder de plaatnaad, 2424 mm vanaf de achterkant van het balkwerk: 15 &times; 566, 1 &times; 528, 1 &times; 126. Indeling: 2 planken met 6 &times; 566, 1 plank met 3 &times; 566 + 528 + 126.'),
 ('44 &times; 69, dakrand','Voor en achter elk 360 + 360 + 2768 (uit een plank 300) = 9968. Zijkanten elk 2880 uit 300.'),
 ('Douglas, voor en achter: binnenste laag','Elk 3660 (uit 400) + 3660 (uit 400) + 2648 (uit 300) = 9968. Lassen op het hart van een dakbalk.'),
 ('Douglas, voor en achter: buitenste laag','Elk 2956 (uit 300) + 3660 (uit 400) + 3384 (uit 400) = 10000. Lassen op een balk en versprongen met de binnenste laag.'),
 ('Douglas, zijkanten, 4 &times; 300','Binnenste laag 2 &times; 2936, buitenste laag 2 &times; 2968. Voor en achter lopen over de hoeken door. Geen reserveplank meegerekend.'),
 ('150 &times; 150, 8 &times; 300','Voor: 4 &times; (2630 &minus; h). Achter: 4 &times; (2590 &minus; h). h = bovenkant stelplaat boven bestrating. Eerst poeren stellen, dan zagen.')]


def patroon(bakken):
    c=Counter((L,tuple(sorted(((l,n) for l,n in b),reverse=True))) for L,b in bakken)
    h='<table><tr><th>Planken</th><th>Lengte</th><th>Zaag uit elke plank (mm)</th></tr>'
    for (L,stuks),n in sorted(c.items(),key=lambda t:(-t[0][0],-t[1])):
        delen=' + '.join(f'<b>{l}</b> <small>({naam})</small>' for l,naam in stuks)
        h+=f'<tr><td>{n}&times;</td><td>{L//10} cm</td><td>{delen}</td></tr>'
    return h+'</table>'
wandzaag=('<div class="pb"></div><h2 style="margin-top:0">6. Zaagverdeling Zweeds rabat</h2>'
  '<p>Meet de maat tussen de palen eerst na. De bovenste rij schuin langs de dakbalk zagen.</p>'+patroon([(3000,b) for b in RB])+
  '<h2>7. Zaagverdeling 44 &times; 69 ge&iuml;mpregneerd</h2><p>Schuine stijlen pas na meting zagen. Zaagsnede 4 mm meegerekend.</p>'+patroon(GB)+
  '<h2>8. Zaagverdeling schoren Douglas 50 &times; 100</h2><p>Zaag om-en-om: een lange zijde, dan een korte zijde, zodat de schuine einden in elkaar passen. Zaagsnede 4 mm meegerekend.</p>'+patroon(SB)+
  '')

html=f'''<!doctype html><html lang="nl"><meta charset="utf-8"><title>Boodschappenlijst overkapping v7</title><style>
@page{{size:A4;margin:12mm}} body{{font:9.5pt Helvetica,Arial,sans-serif;color:#1a1a1a;margin:0}}
h1{{font-size:16pt;margin:0 0 2mm}} h2{{font-size:12pt;margin:5mm 0 2mm}} h3{{font-size:10pt;margin:3mm 0 1mm}}
table{{width:100%;border-collapse:collapse}} th,td{{border-bottom:.2mm solid #bbb;padding:1.3mm 1.2mm;text-align:left;vertical-align:top}}
.r{{text-align:right;white-space:nowrap}} .v{{width:5mm;font-size:12pt}} small{{color:#555}} a{{color:#1a1a1a}} tr{{break-inside:avoid}}
.pb{{break-before:page}}</style>
<h1>Boodschappenlijst versie 7: palen, dak en linkerwand</h1>
<div>Heuvelhof 27 &middot; prijzen opgehaald op 29 en 30-11-2026 &middot; excl. bezorgkosten</div>
<div style="border:.3mm solid #222;padding:2mm;margin:3mm 0"><b>Wijziging t.o.v. versie 6 (10 m i.p.v. 9,5 m breed)</b>. Heb je lijst v6 al besteld? Bestel dan bij:
<ul style="margin:1mm 0 0;padding-left:5mm"><li>Bouwmaat: <b>+1</b> &times; vuren C24 44 &times; 143, 300 cm (575912); <b>+2</b> &times; vuren C24 44 &times; 69, 300 cm (575919); <b>+1</b> &times; Elliottis underlayment TG2 (589433).</li>
<li>De 2 &times; 44 &times; 69 van 240 cm (575917) uit v6 heb je dan over (bruikbaar als reserve voor klossen).</li>
<li>Los: 2 dozen schroef 5 &times; 90 (i.p.v. 1), ca. 36 stormankers, 27 m daktrim, EPDM 3,6 &times; 10,6 m.</li>
<li>HouthandelOnline: <b>niets extra</b>; de Douglas dakrand en schoren blijven hetzelfde.</li></ul></div><h2>1. Bouwmaat (prijzen excl. btw)</h2>{t1}
<p class="r">Subtotaal excl. btw {eur(s1)} &middot; <b>incl. 21% btw {eur(s1*1.21)}</b></p>
<h2>2. HouthandelOnline (prijzen incl. btw)</h2>{t2}
<p class="r"><b>Subtotaal incl. btw {eur(s2)}</b></p>
<p class="r" style="font-size:11.5pt"><b>Totaal 1 + 2 incl. btw: {eur(incl)}</b></p>
<small>Bouwmaat toont staffelkorting (bij de 69 &times; 169: 5% vanaf 10 en 10% vanaf 20 stuks); niet verrekend. HouthandelOnline toonde Black Friday-prijzen.</small>
<div class="pb"></div><h2 style="margin-top:0">3. Overige materialen (niet geprijsd; richtaantallen)</h2>{extra}
<p><b>Niet in deze lijst:</b> een constructieberekening van schoren en verbindingen,
en gereedschap.</p>
<div class="pb"></div><h2 style="margin-top:0">4. Zaagplan hout</h2><table>{''.join(f'<tr><td style="width:30%"><b>{a}</b></td><td>{b}</td></tr>' for a,b in zaag)}</table>
<h2>5. Plaatindeling dakbeschot (boven = achterzijde)</h2>{platen()}
<p>Lange zijde haaks op de dakbalken; naden in verband. I (2 stroken) en J (2 stroken) komen elk uit &eacute;&eacute;n plaat (2 stroken van 528). De 3 stroken S (208 mm breed) komen uit de <b>11e plaat</b>: zaag er 2 stroken van 208 &times; 2440 uit; uit de ene 2 stukken van 1218 mm (bij de naad 2 mm tussenruimte), uit de andere 1 stuk van 528 mm. In totaal 11 platen. Bij de stroken past maar &eacute;&eacute;n van de twee op de messing-en-groef: zaag daarom bij de naad op 2440 mm (vanaf de achterrand van het beschot) de messing/groef recht af en
ondersteun die naad met de 44 &times; 69 klossen. Controleer de werkende plaatmaat bij levering en houd de dilatievoeg van de leverancier aan.</p>{wandzaag}</html>'''
(HERE/'boodschappenlijst_v7.html').write_text(html)
subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless','--disable-gpu','--no-pdf-header-footer',
 f'--print-to-pdf={HERE/"boodschappenlijst_v7.pdf"}',(HERE/'boodschappenlijst_v7.html').as_uri()],check=True,capture_output=True)
print(round(s1,2),round(s1*1.21,2),round(s2,2),round(incl,2))

print('rabat nodig',len(RB),'stukken',len(RAB),'| regels',dict(cnt),'stukken',len(REG))
