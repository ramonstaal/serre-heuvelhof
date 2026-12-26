#!/usr/bin/env python3
"""Bundelt de tekening en bouwhandleiding (versie 7) tot een webpagina. Eerst de twee maak_*_v7.py draaien."""
import pathlib, re, json
HERE = pathlib.Path(__file__).resolve().parent

tek = (HERE/'overkapping_ontwerp_v7.html').read_text()
bladen = re.findall(r'<svg xmlns=.*?</svg>', tek, re.S)
assert len(bladen) == 6, len(bladen)
bladen = [re.sub(r'\swidth="420mm" height="297mm"', '', b, count=1) for b in bladen]

hand = (HERE/'bouwhandleiding_v7.html').read_text()
css = re.search(r'<style>(.*?)</style>', hand, re.S).group(1)
css = re.sub(r'@page\{[^}]*\}|html,body\{[^}]*\}|body\{[^}]*\}', '', css)
paginas = ['<div class="page">'+p for p in hand.split('</style>')[1].replace('</html>', '').split('<div class="page">')[1:]]
assert len(paginas) == 17, len(paginas)

namen_t = ['Overzicht en materiaal', 'Aanzichten', 'Plattegronden', 'Detail dakrand', 'Linkerwand', 'Schoren en windverband']
def titel(p):
    m = re.search(r'<div class="ttl"[^>]*>(.*?)</div>', p); n = re.search(r'<div class="nr">(\d+)</div>', p)
    return (f'Stap {n.group(1)}: ' if n else '') + m.group(1)
namen_h = [titel(p) for p in paginas]

vellen = ''.join(f'<section class="wb-vel wb-tek" data-set="tek">{b}</section>' for b in bladen)
vellen += ''.join(f'<section class="wb-vel wb-hand" data-set="hand">{p}</section>' for p in paginas)

html = f'''<!doctype html><html lang="nl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Overkapping Heuvelhof 27, versie 7</title><style>{css}
html,body{{margin:0;padding:0;height:100%}} body{{display:flex;flex-direction:column;background:#d9d7d2;font:14px Helvetica,Arial,sans-serif;color:#1a1a1a}}
header{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:8px 12px;background:#222;color:#fff}}
header button,header select{{font:inherit;padding:6px 12px;border:1px solid #666;border-radius:6px;background:#333;color:#fff;cursor:pointer}}
header button[aria-pressed=true]{{background:#fff;color:#111}} header .sp{{margin-left:auto}}
main{{flex:1;overflow:auto;padding:12px;cursor:zoom-in}} main.in{{cursor:zoom-out}}
.wb-vel{{display:none;margin:0 auto;background:#fff;box-shadow:0 2px 10px #0004;width:max-content}} .wb-vel.aan{{display:block}}
.wb-tek svg{{display:block;font-family:Helvetica,Arial,sans-serif}}
.wb-hand{{font:9pt Helvetica,Arial,sans-serif}}
</style>
<header><button data-kies="tek">Bouwtekening</button><button data-kies="hand">Werktekening</button>
<select id="blad" aria-label="Blad"></select><button id="vorige">&#8592;</button><button id="volgende">&#8594;</button>
<span class="sp">Klik op het blad om in te zoomen</span></header>
<main id="doek">{vellen}</main>
<script>
const namen={{tek:{json.dumps(namen_t)},hand:{json.dumps(namen_h)}}};
const doek=document.getElementById('doek'), keus=document.getElementById('blad');
const vellen={{tek:[...document.querySelectorAll('[data-set=tek]')],hand:[...document.querySelectorAll('[data-set=hand]')]}};
let set='tek', nr=0, zoom=false;
function passen(){{
  const v=vellen[set][nr], el=v.firstElementChild;
  const b=doek.clientWidth-24, h=doek.clientHeight-24;
  if(set==='tek'){{ let w=Math.min(b,h*420/297); if(zoom) w=Math.max(b,w)*2; el.style.width=w+'px'; el.style.height=w*297/420+'px'; }}
  else {{ el.style.zoom=1; const pw=el.offsetWidth, ph=el.offsetHeight; let s=Math.min(b/pw,h/ph); if(zoom) s=Math.max(b/pw,s)*2; el.style.zoom=s; }}
}}
function toon(s,n){{
  if(s!==set||!keus.length){{ keus.innerHTML=namen[s].map((t,i)=>`<option value="${{i}}">${{i+1}}. ${{t}}</option>`).join(''); }}
  set=s; nr=Math.max(0,Math.min(namen[s].length-1,n)); zoom=false; doek.classList.remove('in');
  document.querySelectorAll('.wb-vel').forEach(v=>v.classList.remove('aan')); vellen[set][nr].classList.add('aan');
  keus.value=nr; document.querySelectorAll('[data-kies]').forEach(k=>k.setAttribute('aria-pressed',k.dataset.kies===set));
  history.replaceState(null,'','#'+set+'-'+(nr+1)); passen(); doek.scrollTo(0,0);
}}
document.querySelectorAll('[data-kies]').forEach(k=>k.onclick=()=>toon(k.dataset.kies,0));
keus.onchange=()=>toon(set,+keus.value);
document.getElementById('vorige').onclick=()=>toon(set,nr-1);
document.getElementById('volgende').onclick=()=>toon(set,nr+1);
addEventListener('keydown',e=>{{ if(e.target===keus) return; if(e.key==='ArrowLeft') toon(set,nr-1); if(e.key==='ArrowRight') toon(set,nr+1); }});
doek.onclick=e=>{{
  const v=vellen[set][nr], r=v.getBoundingClientRect(), fx=(e.clientX-r.left)/r.width, fy=(e.clientY-r.top)/r.height;
  zoom=!zoom; doek.classList.toggle('in',zoom); passen();
  const n=v.getBoundingClientRect(); doek.scrollBy(n.left+fx*n.width-e.clientX, n.top+fy*n.height-e.clientY);
}};
addEventListener('resize',passen);
const m=location.hash.match(/^#(tek|hand)-(\\d+)$/); toon(m?m[1]:'tek', m?m[2]-1:0);
</script></html>'''
(HERE/'overkapping_v7_web.html').write_text(html)
print('klaar', len(html)//1024, 'kB')
