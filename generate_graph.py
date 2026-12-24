#!/usr/bin/env python3
"""由 owner_graph.db 生成互動關係圖 graph.html（圓圈＝節點，線＝邊）。
用法：python3 seed.py && python3 generate_graph.py
圓圈位置唔儲存，係開頁時用力導向佈局即時計出嚟；儲存嘅只有節點同邊資料。
"""
import json, os, sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
con = sqlite3.connect(os.path.join(HERE, "owner_graph.db"))
nodes = [dict(id=r[0], type=r[1], name=r[2]) for r in
         con.execute("SELECT id,type,name FROM nodes ORDER BY type,name")]
edges = [dict(s=r[0], d=r[1], rel=r[2], v=r[3]) for r in
         con.execute("SELECT src_id,dst_id,relation,verified FROM edges")]

TEMPLATE = """<!DOCTYPE html><html lang="zh-HK"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>馬主關係圖譜</title>
<style>body{font-family:system-ui,sans-serif;margin:16px;color:#212529}
button{padding:4px 10px;border:1px solid #ced4da;border-radius:999px;background:#fff;cursor:pointer}
button.on{background:#212529;color:#fff}
#cv{width:100%;height:70vh;border:1px solid #dee2e6;border-radius:12px;touch-action:none;background:#f8f9fa}
#info{font-size:14px;margin-top:8px;color:#495057}</style></head><body>
<h2>馬主關係圖譜</h2>
<div id="btns" style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px"></div>
<canvas id="cv"></canvas>
<div id="info">撳一個節點睇關係；可以拖動節點，滾輪縮放。● 陣營 ● 馬主 ● 團體 ● 馬匹，虛線＝未核實</div>
<script>
const NODES=__NODES__, EDGES=__EDGES__;
const COLORS={camp:'#e8590c',person:'#1971c2',syndicate:'#2f9e44',horse:'#868e96',trainer:'#7048e8'};
const R={camp:16,person:11,syndicate:11,horse:8,trainer:11};
const byId={}; NODES.forEach((n,i)=>{byId[n.id]=n;
  const a=i/NODES.length*Math.PI*2; n.x=Math.cos(a)*300; n.y=Math.sin(a)*300; n.vx=0; n.vy=0;});
let filter=null, sel=null, scale=1, ox=0, oy=0, drag=null;
const cv=document.getElementById('cv'), ctx=cv.getContext('2d');
function visible(){ if(!filter) return NODES;
  const ids=new Set([filter]);
  EDGES.forEach(e=>{ if(e.d==filter) ids.add(e.s); if(e.s==filter) ids.add(e.d); });
  EDGES.forEach(e=>{ if(ids.has(e.s)&&byId[e.d].type=='camp') ids.add(e.d); });
  return NODES.filter(n=>ids.has(n.id)); }
const btns=document.getElementById('btns');
function mkBtn(t,v){ const b=document.createElement('button'); b.textContent=t;
  b.onclick=()=>{ filter=v; [...btns.children].forEach(x=>x.classList.toggle('on',x==b)); };
  btns.appendChild(b); return b; }
mkBtn('全部',null).classList.add('on');
NODES.filter(n=>n.type=='camp').forEach(c=>mkBtn(c.name,c.id));
function step(){ const vs=visible(), set=new Set(vs.map(n=>n.id));
  for(const a of vs) for(const b of vs){ if(a===b) continue;
    let dx=a.x-b.x, dy=a.y-b.y, d2=dx*dx+dy*dy+1, f=2600/d2;
    a.vx+=dx/Math.sqrt(d2)*f; a.vy+=dy/Math.sqrt(d2)*f; }
  for(const e of EDGES){ if(!set.has(e.s)||!set.has(e.d)) continue;
    const a=byId[e.s], b=byId[e.d]; let dx=b.x-a.x, dy=b.y-a.y;
    const d=Math.hypot(dx,dy)||1, f=(d-90)*0.02;
    a.vx+=dx/d*f; a.vy+=dy/d*f; b.vx-=dx/d*f; b.vy-=dy/d*f; }
  for(const n of vs){ if(n===drag) continue;
    n.vx+=-n.x*0.002; n.vy+=-n.y*0.002; n.x+=n.vx*=0.82; n.y+=n.vy*=0.82; } }
function draw(){ const w=cv.width=cv.clientWidth*devicePixelRatio,
    h=cv.height=cv.clientHeight*devicePixelRatio;
  ctx.setTransform(devicePixelRatio,0,0,devicePixelRatio,0,0);
  ctx.clearRect(0,0,cv.clientWidth,cv.clientHeight);
  ctx.translate(cv.clientWidth/2+ox, cv.clientHeight/2+oy); ctx.scale(scale,scale);
  const vs=visible(), set=new Set(vs.map(n=>n.id));
  for(const e of EDGES){ if(!set.has(e.s)||!set.has(e.d)) continue;
    const a=byId[e.s], b=byId[e.d];
    ctx.beginPath(); ctx.setLineDash(e.v?[]:[4,4]);
    ctx.strokeStyle=sel&&(e.s==sel||e.d==sel)?'#e8590c':'#adb5bd';
    ctx.moveTo(a.x,a.y); ctx.lineTo(b.x,b.y); ctx.stroke(); }
  ctx.setLineDash([]);
  for(const n of vs){ ctx.beginPath(); ctx.arc(n.x,n.y,R[n.type]||8,0,7);
    ctx.fillStyle=COLORS[n.type]||'#868e96'; ctx.fill();
    if(n.id==sel){ ctx.lineWidth=3; ctx.strokeStyle='#212529'; ctx.stroke(); }
    ctx.fillStyle='#212529'; ctx.font='11px system-ui'; ctx.textAlign='center';
    ctx.fillText(n.name, n.x, n.y-(R[n.type]||8)-3); } }
(function loop(){ step(); draw(); requestAnimationFrame(loop); })();
function pos(ev){ const r=cv.getBoundingClientRect();
  return {x:(ev.clientX-r.left-cv.clientWidth/2-ox)/scale,
          y:(ev.clientY-r.top-cv.clientHeight/2-oy)/scale}; }
cv.addEventListener('pointerdown',ev=>{ const p=pos(ev);
  drag=visible().find(n=>Math.hypot(n.x-p.x,n.y-p.y)<(R[n.type]||8)+4)||null;
  if(drag){ sel=drag.id; cv.setPointerCapture(ev.pointerId);
    const rels=EDGES.filter(e=>e.s==sel||e.d==sel).map(e=>{
      const o=byId[e.s==sel?e.d:e.s];
      return o.name+'（'+e.rel+(e.v?'':'，未核實')+'）'; });
    document.getElementById('info').textContent=
      drag.name+'：'+(rels.join('、')||'冇關係紀錄'); } });
cv.addEventListener('pointermove',ev=>{ if(drag){ const p=pos(ev); drag.x=p.x; drag.y=p.y; } });
cv.addEventListener('pointerup',()=>drag=null);
cv.addEventListener('wheel',ev=>{ ev.preventDefault();
  scale=Math.min(3,Math.max(0.3,scale*(ev.deltaY<0?1.1:0.9))); },{passive:false});
</script></body></html>"""

html = TEMPLATE.replace("__NODES__", json.dumps(nodes, ensure_ascii=False)) \
               .replace("__EDGES__", json.dumps(edges, ensure_ascii=False))
out = os.path.join(HERE, "graph.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(html)
print(f"已生成 {out}：{len(nodes)} 個節點、{len(edges)} 條邊")
