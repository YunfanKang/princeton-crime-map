#!/usr/bin/env python3
"""Princeton University campus crime map (SpotCrime daily-archive data), same framework as the Champaign map."""
import json, collections, datetime

SRC='princeton_crime_data.json'; OUT='princeton_crime_map.html'
BASE=datetime.datetime(2026,1,1)
COLORS={'Theft':'#3b82f6','Assault':'#ef4444','Arrest':'#a855f7','Other':'#9ca3af','Vandalism':'#f59e0b',
        'Burglary':'#22c55e','Robbery':'#ec4899','Arson':'#fb923c'}

raw=json.load(open(SRC))
groups=[]
def gi(t):
    if t not in groups: groups.append(t)
    return groups.index(t)
rows=[]; mins_all=[]
for c in raw:
    try: la=round(float(c['lat']),5); lo=round(float(c['lon']),5)
    except: continue
    dt=datetime.datetime.strptime(c['date'],'%m/%d/%Y %I:%M %p')
    m=int((dt-BASE).total_seconds()//60); mins_all.append(m)
    rows.append([gi(c['type']), m, la, lo, c.get('address','')])
# order groups by frequency
cnt=collections.Counter(r[0] for r in rows)
order=sorted(range(len(groups)), key=lambda i:-cnt[i])
remap={o:n for n,o in enumerate(order)}; groups=[groups[i] for i in order]
for r in rows: r[0]=remap[r[0]]
firstMin,lastMin=min(mins_all),max(mins_all)
payload={'groups':groups,'colors':[COLORS.get(g,'#9ca3af') for g in groups],'rows':rows,
         'firstMin':firstMin,'lastMin':lastMin,'meta':{'n':len(rows)}}
data_js=json.dumps(payload,separators=(',',':'))
json.dump(payload,open('princeton_crime.json','w'),separators=(',',':'))

TEMPLATE=r"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Princeton University Crime Map (SpotCrime)</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css">
<link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css">
<style>
 :root{--bg:#0f172a;--panel:#1e293b;--ink:#e2e8f0;--muted:#94a3b8;--line:#334155;--accent:#2563eb;}
 *{box-sizing:border-box;} html,body{margin:0;height:100%;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;}
 #app{display:flex;height:100vh;overflow:hidden;} #map{flex:1;height:100%;background:#aadaff;}
 #side{width:344px;background:var(--bg);color:var(--ink);overflow-y:auto;padding:14px 14px 50px;}
 #side h1{font-size:16px;margin:0 0 2px;} .sub{color:var(--muted);font-size:11.5px;margin-bottom:12px;line-height:1.5;}
 .card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:11px;margin-bottom:11px;}
 .card h2{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:0 0 9px;}
 .kpi{display:flex;gap:8px;} .kpi .box{flex:1;text-align:center;background:#0b1220;border-radius:8px;padding:7px 2px;}
 .kpi .num{font-size:18px;font-weight:700;} .kpi .lab{font-size:9px;color:var(--muted);text-transform:uppercase;}
 input,select,button{font:inherit;}
 .srch{display:flex;gap:6px;} .srch input{flex:1;background:#0b1220;border:1px solid var(--line);color:var(--ink);border-radius:8px;padding:8px;font-size:13px;}
 .srch button{background:var(--accent);color:#fff;border:none;border-radius:8px;padding:0 12px;cursor:pointer;}
 .rowflex{display:flex;gap:8px;align-items:center;margin-top:8px;font-size:12px;color:var(--muted);flex-wrap:wrap;}
 .rowflex select{background:#0b1220;border:1px solid var(--line);color:var(--ink);border-radius:6px;padding:5px;}
 #searchInfo,#routeInfo{font-size:12px;margin-top:8px;line-height:1.5;} #searchInfo b,#routeInfo b{color:#fff;}
 .dates{display:flex;gap:8px;} .dates label{flex:1;font-size:10px;color:var(--muted);}
 .dates input{width:100%;background:#0b1220;border:1px solid var(--line);color:var(--ink);border-radius:7px;padding:6px;font-size:12px;margin-top:3px;}
 .chips{display:flex;flex-wrap:wrap;gap:5px;margin-top:9px;} .chips button{background:#0b1220;border:1px solid var(--line);color:var(--ink);border-radius:13px;padding:4px 9px;font-size:11px;cursor:pointer;}
 .hourwrap{padding:2px 4px 0;} .hourlab{font-size:12px;color:var(--ink);margin-bottom:6px;text-align:center;}
 .dual{position:relative;height:30px;}
 .dual input[type=range]{position:absolute;width:100%;margin:0;background:none;pointer-events:none;-webkit-appearance:none;top:9px;height:0;}
 .dual input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;pointer-events:auto;height:16px;width:16px;border-radius:50%;background:var(--accent);border:2px solid #fff;cursor:pointer;}
 .dual .track{position:absolute;top:13px;left:0;right:0;height:4px;background:#0b1220;border-radius:3px;} .dual .fill{position:absolute;top:13px;height:4px;background:var(--accent);border-radius:3px;}
 .toggle{display:flex;gap:6px;} .toggle button{flex:1;background:var(--panel);color:var(--ink);border:1px solid var(--line);padding:7px;border-radius:8px;font-size:12px;cursor:pointer;}
 .toggle button.active{background:var(--accent);border-color:var(--accent);color:#fff;}
 .drawbtn{background:#0b1220;border:1px solid var(--line);color:var(--ink);border-radius:8px;padding:5px 9px;font-size:12px;cursor:pointer;} .drawbtn.on{background:var(--accent);border-color:var(--accent);color:#fff;}
 .sbadge{display:inline-block;font-weight:800;padding:2px 9px;border-radius:12px;font-size:12px;color:#06121f;} #safetyHelp{margin-left:auto;cursor:help;text-decoration:underline dotted;}
 .trow{display:flex;align-items:center;gap:8px;font-size:12.5px;padding:3px 2px;cursor:pointer;border-radius:6px;user-select:none;} .trow:hover{background:#0b1220;} .trow.off{opacity:.34;}
 .sw{width:12px;height:12px;border-radius:3px;flex:0 0 auto;} .trow .nm{flex:1;} .trow .ct{color:var(--muted);font-variant-numeric:tabular-nums;}
 .bar{height:6px;background:#0b1220;border-radius:4px;overflow:hidden;margin-top:2px;} .bar>i{display:block;height:100%;}
 .addr{font-size:11.5px;padding:2px 0;color:#cbd5e1;display:flex;justify-content:space-between;gap:8px;} .addr b{color:#fff;}
 #chart{width:100%;height:64px;display:block;} .small{font-size:10.5px;color:var(--muted);}
 .leaflet-popup-content{font-size:13px;line-height:1.45;} .pin{border-radius:50%;border:1.5px solid rgba(255,255,255,.85);box-shadow:0 0 2px rgba(0,0,0,.5);}
</style></head>
<body><div id="app">
 <div id="side">
  <h1>Princeton University Crime Map</h1>
  <div class="sub">SpotCrime daily archive &middot; <span id="hdrCount"></span><br><span id="hdrRange"></span></div>

  <div class="card"><h2>Search a location</h2>
   <div class="srch"><input id="q" placeholder="address or place, e.g. Frist Campus Center"><button id="go">Go</button></div>
   <div class="rowflex">Radius <select id="radius"><option value="150">150 m</option><option value="300" selected>300 m</option><option value="600">600 m</option></select>
     <button id="clearSearch" style="margin-left:auto;background:none;border:1px solid var(--line);color:var(--muted);border-radius:6px;padding:4px 8px;cursor:pointer;">clear</button></div>
   <div id="searchInfo" class="small">Type a place to center the map and count nearby incidents (within the current filters).</div>
  </div>

  <div class="card"><h2>Plan a route &amp; safety score</h2>
   <div class="srch" style="margin-bottom:6px"><input id="rStart" placeholder="start, e.g. Frist Campus Center"></div>
   <div class="srch" style="margin-bottom:6px"><input id="rEnd" placeholder="end, e.g. Princeton Stadium"><button id="rGo">Route</button></div>
   <div class="rowflex"><button id="rDraw" class="drawbtn">&#9998; Draw on map</button><span class="small">click 2+ points</span>
     <button id="rClear" style="margin-left:auto;background:none;border:1px solid var(--line);color:var(--muted);border-radius:6px;padding:4px 8px;cursor:pointer;">clear</button></div>
   <div class="rowflex">Mode <select id="rProfile"><option value="foot" selected>Walk</option><option value="bike">Bike</option><option value="driving">Drive</option></select>
     Corridor <select id="corridor"><option value="100">100 m</option><option value="150" selected>150 m</option><option value="250">250 m</option></select>
     <span class="small" id="safetyHelp" title="Safety = 100*exp(-risk/30); risk = violent + 0.2*property per km*YEAR in the corridor, exposure-normalized (length x date-span x hour-fraction) and shrunk toward the route all-time rate for thin samples. Higher = safer.">&#9432;</span></div>
   <div id="routeInfo" class="small">Enter a start &amp; end, or click &#9998; Draw on map, to route and score its safety.</div>
  </div>

  <div class="card"><h2>Display</h2><div class="toggle"><button id="btnPins">Clustered pins</button><button id="btnHeat" class="active">Heatmap</button></div></div>

  <div class="card"><h2>Time window</h2>
   <div class="dates"><label>From<input type="date" id="from"></label><label>To<input type="date" id="to"></label></div>
   <div class="chips" id="chips"></div>
  </div>
  <div class="card"><h2>Hour of day</h2>
   <div class="hourwrap"><div class="hourlab" id="hourLab">12 AM &ndash; 12 AM (all hours)</div>
     <div class="dual"><div class="track"></div><div class="fill" id="hourFill"></div>
       <input type="range" id="h0" min="0" max="24" value="0"><input type="range" id="h1" min="0" max="24" value="24"></div></div>
  </div>

  <div class="card"><h2>KPIs (current filter)</h2>
   <div class="kpi"><div class="box"><div class="num" id="kTotal">0</div><div class="lab">incidents</div></div>
     <div class="box"><div class="num" id="kViol">0</div><div class="lab">violent</div></div>
     <div class="box"><div class="num" id="kTheft">0</div><div class="lab">theft</div></div></div>
  </div>
  <div class="card"><h2>Incidents by type <span class="small">(click to toggle)</span></h2><div id="types"></div></div>
  <div class="card"><h2>Top locations</h2><div id="addrs"></div></div>
  <div class="card"><h2>Daily timeline</h2><canvas id="chart"></canvas><div class="small" id="chartlab"></div></div>
  <div class="small">Source: SpotCrime "Princeton University" daily archive (campus &amp; affiliated sites). 8 SpotCrime categories; geocoding/routing via OSM. Coverage is a recent rolling window, not since 2025.</div>
 </div>
 <div id="map"></div>
</div>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script src="https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js"></script>
<script src="https://unpkg.com/leaflet.heat@0.2.0/dist/leaflet-heat.js"></script>
<script>
const DATA=/*__DATA__*/;
const G=DATA.groups, COL=DATA.colors, ROWS=DATA.rows;
const BASE=Date.UTC(2026,0,1);
const TOTAL_DAYS=Math.round((DATA.lastMin-DATA.firstMin)/1440)+1;
const VIOLENT=new Set(['Assault','Robbery']);
function rowDate(min){return new Date(BASE+min*60000);}
function mins(y,m,d){return Math.round((Date.UTC(y,m,d)-BASE)/60000);}
function fmt(min){const d=rowDate(min);let h=d.getUTCHours();const ap=h<12?'AM':'PM';let hh=h%12;if(hh===0)hh=12;
 return (d.getUTCMonth()+1)+'/'+d.getUTCDate()+'/'+d.getUTCFullYear()+' '+hh+':'+String(d.getUTCMinutes()).padStart(2,'0')+' '+ap;}
function dstr(d){return d.getUTCFullYear()+'-'+String(d.getUTCMonth()+1).padStart(2,'0')+'-'+String(d.getUTCDate()).padStart(2,'0');}

const map=L.map('map',{preferCanvas:true}).setView([40.345,-74.655],14); window._map=map;
L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png',{attribution:'&copy; OpenStreetMap &copy; CARTO',subdomains:'abcd',maxZoom:19}).addTo(map);
const ICONS=COL.map(c=>L.divIcon({className:'',html:'<div class="pin" style="width:10px;height:10px;background:'+c+'"></div>',iconSize:[10,10],iconAnchor:[5,5]}));
let minLat=90,maxLat=-90,minLon=180,maxLon=-180; const HOUR=new Array(ROWS.length), MK=new Array(ROWS.length);
for(let i=0;i<ROWS.length;i++){const r=ROWS[i];HOUR[i]=rowDate(r[1]).getUTCHours();
 const m=L.marker([r[2],r[3]],{icon:ICONS[r[0]]});
 m.bindPopup('<b style="color:'+COL[r[0]]+'">'+G[r[0]]+'</b><br>'+fmt(r[1])+'<br><span style="color:#555">'+(r[4]||'')+'</span>');
 MK[i]=m; if(r[2]<minLat)minLat=r[2];if(r[2]>maxLat)maxLat=r[2];if(r[3]<minLon)minLon=r[3];if(r[3]>maxLon)maxLon=r[3];}
const BOUNDS=[[minLat,minLon],[maxLat,maxLon]];
const cluster=L.markerClusterGroup({chunkedLoading:true,maxClusterRadius:45,
 iconCreateFunction:c=>{const n=c.getChildCount();const s=n<10?30:38;
  return L.divIcon({html:'<div style="width:'+s+'px;height:'+s+'px;line-height:'+s+'px;border-radius:50%;background:rgba(37,99,235,.85);color:#fff;text-align:center;font-weight:700;font-size:12px;border:3px solid rgba(255,255,255,.7)">'+n+'</div>',className:'',iconSize:[s,s]});}});
let heat=null, mode='heat';
let active=new Array(G.length).fill(true);
let dMin=Math.floor(DATA.firstMin/1440)*1440, dMax=Math.floor(DATA.lastMin/1440)*1440+1440, hMin=0,hMax=24;
let searchPt=null,searchCircle=null,searchMarker=null;
let routeLine=null,routeLayers=[],corridorM=150,drawMode=false,clickPts=[],clickMk=[];

function passes(i){const r=ROWS[i];if(!active[r[0]])return false;if(r[1]<dMin||r[1]>=dMax)return false;const h=HOUR[i];if(h<hMin||h>=hMax)return false;return true;}
function currentIdx(){const o=[];for(let i=0;i<ROWS.length;i++)if(passes(i))o.push(i);return o;}
function render(idx){
 if(mode==='pins'){if(heat){map.removeLayer(heat);heat=null;}cluster.clearLayers();cluster.addLayers(idx.map(i=>MK[i]));if(!map.hasLayer(cluster))map.addLayer(cluster);}
 else{if(map.hasLayer(cluster))map.removeLayer(cluster);if(heat)map.removeLayer(heat);
  heat=L.heatLayer(idx.map(i=>[ROWS[i][2],ROWS[i][3],0.7]),{radius:25,blur:18,maxZoom:17,gradient:{0.2:'#1d4ed8',0.4:'#22c55e',0.6:'#eab308',0.8:'#f97316',1:'#dc2626'}});map.addLayer(heat);}}
function updateStats(idx){
 document.getElementById('kTotal').textContent=idx.length;
 let viol=0,theft=0;for(const i of idx){const g=G[ROWS[i][0]];if(VIOLENT.has(g))viol++;if(g==='Theft')theft++;}
 document.getElementById('kViol').textContent=viol; document.getElementById('kTheft').textContent=theft;
 const gc=new Array(G.length).fill(0);
 for(let i=0;i<ROWS.length;i++){const r=ROWS[i];if(r[1]<dMin||r[1]>=dMax)continue;const h=HOUR[i];if(h<hMin||h>=hMax)continue;gc[r[0]]++;}
 const mx=Math.max(1,...gc);
 document.querySelectorAll('.trow').forEach(row=>{const g=+row.dataset.g;row.querySelector('.ct').textContent=gc[g];row.querySelector('.bar>i').style.width=(100*gc[g]/mx)+'%';});
 // top locations
 const ac={};for(const i of idx){const a=ROWS[i][4]||'(unknown)';ac[a]=(ac[a]||0)+1;}
 const topA=Object.entries(ac).sort((a,b)=>b[1]-a[1]).slice(0,8);
 document.getElementById('addrs').innerHTML=topA.map(([a,c])=>'<div class="addr"><span>'+a+'</span><b>'+c+'</b></div>').join('')||'<span class="small">none</span>';
 drawChart(idx);
 if(searchPt)updateSearchInfo(idx); if(routeLine)routeStats();}
function drawChart(idx){const cv=document.getElementById('chart');const w=cv.width=cv.clientWidth*2,h=cv.height=128;const x=cv.getContext('2d');x.clearRect(0,0,w,h);
 const d0=Math.floor(dMin/1440),d1=Math.floor((dMax-1)/1440),nd=Math.max(1,d1-d0+1);const bins=new Array(nd).fill(0);
 for(const i of idx){const d=Math.floor(ROWS[i][1]/1440)-d0;if(d>=0&&d<nd)bins[d]++;}
 const mx=Math.max(1,...bins),bw=w/nd;
 for(let i=0;i<nd;i++){const bh=(bins[i]/mx)*(h-6);x.fillStyle='#3b82f6';x.fillRect(i*bw,h-bh,Math.max(1,bw-1),bh);}
 document.getElementById('chartlab').textContent=dstr(rowDate(dMin))+' → '+dstr(rowDate(Math.max(dMin,dMax-1)))+' · peak '+mx+'/day';}
let tmr=null; function apply(){if(tmr)clearTimeout(tmr);tmr=setTimeout(()=>{const idx=currentIdx();render(idx);updateStats(idx);},30);}

// legend
const tEl=document.getElementById('types');const gtot=new Array(G.length).fill(0);ROWS.forEach(r=>gtot[r[0]]++);
for(let g=0;g<G.length;g++){const row=document.createElement('div');row.className='trow';row.dataset.g=g;
 row.innerHTML='<span class="sw" style="background:'+COL[g]+'"></span><span class="nm">'+G[g]+'<div class="bar"><i style="width:100%;background:'+COL[g]+'"></i></div></span><span class="ct">'+gtot[g]+'</span>';
 row.onclick=()=>{active[g]=!active[g];row.classList.toggle('off',!active[g]);apply();};tEl.appendChild(row);}
// display toggle
document.getElementById('btnPins').onclick=function(){mode='pins';this.classList.add('active');document.getElementById('btnHeat').classList.remove('active');apply();};
document.getElementById('btnHeat').onclick=function(){mode='heat';this.classList.add('active');document.getElementById('btnPins').classList.remove('active');apply();};
// dates + month chips
const fromI=document.getElementById('from'),toI=document.getElementById('to');
const MIN_D=rowDate(dMin),MAX_D=rowDate(dMax-1);
fromI.min=toI.min=dstr(MIN_D);fromI.max=toI.max=dstr(MAX_D);
function setInputs(){fromI.value=dstr(rowDate(dMin));toI.value=dstr(rowDate(Math.min(dMax-1,DATA.lastMin)));}
setInputs();
function syncDates(){const p=s=>{const a=s.split('-');return Math.round((Date.UTC(+a[0],+a[1]-1,+a[2])-BASE)/60000);};dMin=p(fromI.value);dMax=p(toI.value)+1440;apply();}
fromI.onchange=syncDates;toI.onchange=syncDates;
(function(){const c=document.getElementById('chips');
 const months=[['All',dMin,dMax]];const fy=MIN_D.getUTCFullYear();
 for(let m=MIN_D.getUTCMonth();m<=MAX_D.getUTCMonth();m++){const lab=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][m];months.push([lab,mins(fy,m,1),mins(fy,m+1,1)]);}
 const A=dMin,B=dMax;
 months.forEach(([lab,a,b])=>{const btn=document.createElement('button');btn.textContent=lab;
  btn.onclick=()=>{dMin=Math.max(A,a);dMax=Math.min(B,b);fromI.value=dstr(rowDate(dMin));toI.value=dstr(rowDate(Math.min(dMax-1,DATA.lastMin)));apply();};c.appendChild(btn);});})();
// hour
const h0=document.getElementById('h0'),h1=document.getElementById('h1'),fill=document.getElementById('hourFill'),hlab=document.getElementById('hourLab');
function htxt(h){const ap=h<12?'AM':'PM';let hh=h%12;if(hh===0)hh=12;return h===24?'12 AM':hh+' '+ap;}
function syncHour(){let a=+h0.value,b=+h1.value;if(a>b){const t=a;a=b;b=t;}hMin=a;hMax=(b===a)?a+1:b;
 fill.style.left=(a/24*100)+'%';fill.style.width=((b-a)/24*100)+'%';hlab.textContent=(a===0&&b===24)?'12 AM – 12 AM (all hours)':(htxt(a)+' – '+htxt(b));apply();}
h0.oninput=syncHour;h1.oninput=syncHour;

// ---- search ----
const qI=document.getElementById('q'),info=document.getElementById('searchInfo');
function haversine(la1,lo1,la2,lo2){const R=6371000,p=Math.PI/180;const dla=(la2-la1)*p,dlo=(lo2-lo1)*p;const x=Math.sin(dla/2)**2+Math.cos(la1*p)*Math.cos(la2*p)*Math.sin(dlo/2)**2;return 2*R*Math.asin(Math.sqrt(x));}
function updateSearchInfo(idx){if(!searchPt)return;const rad=+document.getElementById('radius').value;let near=0;const gc={};
 for(const i of idx){const r=ROWS[i];if(haversine(searchPt[0],searchPt[1],r[2],r[3])<=rad){near++;gc[G[r[0]]]=(gc[G[r[0]]]||0)+1;}}
 const top=Object.entries(gc).sort((a,b)=>b[1]-a[1]).slice(0,4).map(e=>e[0]+' '+e[1]).join(', ');
 info.innerHTML='<b>'+near+'</b> incidents within '+rad+' m of <b>'+searchPt[2]+'</b> (current filter).'+(top?'<br><span class="small">'+top+'</span>':'');}
async function geocode2(q){const vb='-74.80,40.55,-74.45,40.20';
 const url='https://nominatim.openstreetmap.org/search?format=json&limit=1&viewbox='+vb+'&bounded=1&q='+encodeURIComponent(q+', Princeton, NJ');
 const j=await (await fetch(url,{headers:{'Accept':'application/json'}})).json();
 return j.length?{lat:+j[0].lat,lon:+j[0].lon,label:(j[0].display_name||q).split(',').slice(0,2).join(',')}:null;}
async function doSearch(){const q=qI.value.trim();if(!q)return;info.textContent='Searching…';
 const g=await geocode2(q);if(!g){info.textContent='No match for "'+q+'".';return;}
 searchPt=[g.lat,g.lon,g.label];if(searchMarker)map.removeLayer(searchMarker);if(searchCircle)map.removeLayer(searchCircle);
 const rad=+document.getElementById('radius').value;
 searchMarker=L.marker([g.lat,g.lon],{icon:L.divIcon({className:'',html:'<div style="font-size:26px;line-height:26px;transform:translate(-50%,-100%)">📍</div>',iconSize:[0,0]})}).addTo(map);
 searchCircle=L.circle([g.lat,g.lon],{radius:rad,color:'#2563eb',weight:2,fillColor:'#2563eb',fillOpacity:.08}).addTo(map);
 map.setView([g.lat,g.lon],16,{animate:false});updateSearchInfo(currentIdx());}
document.getElementById('go').onclick=doSearch;qI.addEventListener('keydown',e=>{if(e.key==='Enter')doSearch();});
document.getElementById('radius').onchange=()=>{if(searchPt){if(searchCircle)searchCircle.setRadius(+document.getElementById('radius').value);updateSearchInfo(currentIdx());}};
document.getElementById('clearSearch').onclick=()=>{searchPt=null;if(searchMarker){map.removeLayer(searchMarker);searchMarker=null;}if(searchCircle){map.removeLayer(searchCircle);searchCircle=null;}info.innerHTML='Type a place to center the map and count nearby incidents.';};

// ---- route + safety ----
const MLAT=111320, MLON=111320*Math.cos(40.34*Math.PI/180);
function locxy(la,lo){return [(lo+74.65)*MLON,(la-40.34)*MLAT];}
function segDistM(px,py,a,b){const dx=b[0]-a[0],dy=b[1]-a[1],L2=dx*dx+dy*dy;const t=L2?Math.max(0,Math.min(1,((px-a[0])*dx+(py-a[1])*dy)/L2)):0;return Math.hypot(px-(a[0]+t*dx),py-(a[1]+t*dy));}
const rInfo=document.getElementById('routeInfo');
function clearRoute(){routeLayers.forEach(l=>map.removeLayer(l));routeLayers=[];routeLine=null;clickMk.forEach(m=>map.removeLayer(m));clickMk=[];clickPts=[];
 drawMode=false;const db=document.getElementById('rDraw');if(db)db.classList.remove('on');document.getElementById('map').style.cursor='';
 rInfo.innerHTML='Enter a start &amp; end, or click &#9998; Draw on map, to route and score its safety.';}
function scoreFromRisk(risk){let level,color;if(risk<10){level='Low risk';color='#22c55e';}else if(risk<25){level='Moderate';color='#eab308';}else if(risk<45){level='Elevated';color='#f97316';}else{level='High risk';color='#dc2626';}
 return {level,color,score:Math.max(0,Math.min(100,Math.round(100*Math.exp(-risk/30))))};}
function routeURL(coordStr){const p=document.getElementById('rProfile').value;
 if(p==='driving')return 'https://router.project-osrm.org/route/v1/driving/'+coordStr+'?overview=full&geometries=geojson';
 const host=p==='bike'?'routed-bike':'routed-foot',prof=p==='bike'?'bike':'foot';
 return 'https://routing.openstreetmap.de/'+host+'/route/v1/'+prof+'/'+coordStr+'?overview=full&geometries=geojson';}
function routeStats(){if(!routeLine)return;
 let lenKm=0;for(let i=0;i<routeLine.length-1;i++)lenKm+=haversine(routeLine[i][0],routeLine[i][1],routeLine[i+1][0],routeLine[i+1][1]);lenKm/=1000;
 let mnLa=90,mxLa=-90,mnLo=180,mxLo=-180;for(const p of routeLine){if(p[0]<mnLa)mnLa=p[0];if(p[0]>mxLa)mxLa=p[0];if(p[1]<mnLo)mnLo=p[1];if(p[1]>mxLo)mxLo=p[1];}
 const padLa=corridorM/111320+0.001,padLo=corridorM/MLON+0.001;const RX=routeLine.map(p=>locxy(p[0],p[1]));
 const PRP=new Set(['Theft','Burglary','Vandalism','Arson']);let near=0,V=0,P=0,vnight=0,V0=0,P0=0;const gc={};
 for(let i=0;i<ROWS.length;i++){const r=ROWS[i];if(!active[r[0]])continue;const la=r[2],lo=r[3];
  if(la<mnLa-padLa||la>mxLa+padLa||lo<mnLo-padLo||lo>mxLo+padLo)continue;
  const xy=locxy(la,lo);let dm=1e9;for(let s=0;s<RX.length-1;s++){const dd=segDistM(xy[0],xy[1],RX[s],RX[s+1]);if(dd<dm){dm=dd;if(dm<=corridorM)break;}}
  if(dm>corridorM)continue;const g=G[r[0]],isV=VIOLENT.has(g),isP=PRP.has(g);if(isV)V0++;else if(isP)P0++;
  const h=(r[1]%1440)/60|0;if(r[1]>=dMin&&r[1]<dMax&&h>=hMin&&h<hMax){near++;gc[g]=(gc[g]||0)+1;if(isV){V++;if(h>=22||h<6)vnight++;}else if(isP)P++;}}
 const L=Math.max(0.25,lenKm),dateYrs=(dMax-dMin)/1440/365,hourFrac=Math.max(1/24,(hMax-hMin)/24);
 const E=Math.max(0.02,L*dateYrs*hourFrac),E0=Math.max(0.02,L*(TOTAL_DAYS/365)),K=0.5;
 const vDens=(V+K*V0/E0)/(E+K),pDens=(P+K*P0/E0)/(E+K),risk=vDens+0.2*pDens;
 const s=scoreFromRisk(risk),nightPct=V?Math.round(100*vnight/V):0,lowConf=E<K;
 const top=Object.entries(gc).sort((a,b)=>b[1]-a[1]).slice(0,5).map(e=>e[0]+' '+e[1]).join(', ');
 rInfo.innerHTML='<div style="display:flex;align-items:center;gap:8px;margin-bottom:4px"><span class="sbadge" style="background:'+s.color+'">'+s.level+'</span><b style="font-size:13px">Safety '+s.score+'/100</b><span class="small">'+lenKm.toFixed(1)+' km</span></div>'
  +'<b>'+near+'</b> in corridor &middot; <b>'+V+'</b> violent <span class="small">(this window)</span>'
  +'<br><span class="small">density: '+vDens.toFixed(1)+' violent &amp; '+pDens.toFixed(0)+' property / km&middot;yr'+((nightPct>=40&&V>=5)?' &middot; &#9888; '+nightPct+'% after dark':'')+'</span>'
  +(lowConf?'<br><span class="small">&#9432; thin sample &mdash; score blended toward the route overall rate</span>':'')+(top?'<br><span class="small">'+top+'</span>':'');}
async function planRoute(){const a=document.getElementById('rStart').value.trim(),b=document.getElementById('rEnd').value.trim();
 if(!a||!b){rInfo.textContent='Enter both a start and an end.';return;}
 rInfo.textContent='Geocoding start…';const ga=await geocode2(a);if(!ga){rInfo.textContent='No match for start: '+a;return;}
 rInfo.textContent='Geocoding end…';await new Promise(r=>setTimeout(r,1100));const gb=await geocode2(b);if(!gb){rInfo.textContent='No match for end: '+b;return;}
 rInfo.textContent='Routing…';let coords=null;
 try{const jr=await (await fetch(routeURL(ga.lon+','+ga.lat+';'+gb.lon+','+gb.lat))).json();if(jr.routes&&jr.routes.length)coords=jr.routes[0].geometry.coordinates.map(c=>[c[1],c[0]]);}catch(e){}
 let approx=false;if(!coords||coords.length<2){coords=[[ga.lat,ga.lon],[gb.lat,gb.lon]];approx=true;}
 clearRoute();routeLine=coords;corridorM=+document.getElementById('corridor').value;
 routeLayers.push(L.polyline(coords,{color:'#0b1220',weight:8,opacity:.55}).addTo(map));
 routeLayers.push(L.polyline(coords,{color:'#22d3ee',weight:4,opacity:.95,dashArray:approx?'6,8':null}).addTo(map));
 const mk=(la,lo,t,c)=>L.marker([la,lo],{icon:L.divIcon({className:'',html:'<div style=\"background:'+c+';color:#fff;width:22px;height:22px;line-height:22px;border-radius:50%;text-align:center;font-weight:700;border:2px solid #fff;box-shadow:0 0 3px #000\">'+t+'</div>',iconSize:[22,22],iconAnchor:[11,11]})}).addTo(map);
 routeLayers.push(mk(ga.lat,ga.lon,'A','#16a34a'));routeLayers.push(mk(gb.lat,gb.lon,'B','#dc2626'));
 map.fitBounds(routeLayers[0].getBounds(),{padding:[45,45],animate:false});routeStats();}
document.getElementById('rGo').onclick=planRoute;
document.getElementById('rEnd').addEventListener('keydown',e=>{if(e.key==='Enter')planRoute();});
document.getElementById('corridor').onchange=()=>{corridorM=+document.getElementById('corridor').value;if(routeLine)routeStats();};
document.getElementById('rProfile').onchange=()=>{const a=document.getElementById('rStart').value.trim(),b=document.getElementById('rEnd').value.trim();if(a&&b)planRoute();else if(clickPts.length>=2)buildClickRoute();};
document.getElementById('rClear').onclick=clearRoute;
const drawBtn=document.getElementById('rDraw');
function numIcon(n){return L.divIcon({className:'',html:'<div title="click to remove" style="background:#2563eb;color:#fff;width:20px;height:20px;line-height:20px;border-radius:50%;text-align:center;font-weight:700;font-size:11px;border:2px solid #fff;cursor:pointer">'+n+'</div>',iconSize:[20,20],iconAnchor:[10,10]});}
function redrawWaypoints(){clickMk.forEach(m=>map.removeLayer(m));clickMk=[];
 clickPts.forEach((p,i)=>{const m=L.marker(p,{icon:numIcon(i+1)}).addTo(map);m.on('click',ev=>{L.DomEvent.stop(ev);clickPts.splice(i,1);afterEdit();});clickMk.push(m);});}
function afterEdit(){redrawWaypoints();if(clickPts.length>=2)buildClickRoute();
 else{routeLayers.forEach(l=>map.removeLayer(l));routeLayers=[];routeLine=null;rInfo.innerHTML=clickPts.length?'1 point set &mdash; click another (click a point to remove it).':'&#9998; Draw mode &mdash; click points to build a route.';}}
drawBtn.onclick=()=>{if(!drawMode){clearRoute();drawMode=true;drawBtn.classList.add('on');document.getElementById('map').style.cursor='crosshair';rInfo.innerHTML='&#9998; <b>Draw mode on</b> &mdash; click points to connect a route; click a point to remove it.';}else{drawMode=false;drawBtn.classList.remove('on');document.getElementById('map').style.cursor='';}};
map.on('click',e=>{if(!drawMode)return;clickPts.push([e.latlng.lat,e.latlng.lng]);afterEdit();});
async function buildClickRoute(){rInfo.textContent='Routing '+clickPts.length+' points…';let coords=null;
 try{const jr=await (await fetch(routeURL(clickPts.map(p=>p[1]+','+p[0]).join(';')))).json();if(jr.routes&&jr.routes.length)coords=jr.routes[0].geometry.coordinates.map(c=>[c[1],c[0]]);}catch(e){}
 let approx=false;if(!coords||coords.length<2){coords=clickPts.slice();approx=true;}
 routeLayers.forEach(l=>map.removeLayer(l));routeLayers=[];routeLine=coords;corridorM=+document.getElementById('corridor').value;
 routeLayers.push(L.polyline(coords,{color:'#0b1220',weight:8,opacity:.55}).addTo(map));
 routeLayers.push(L.polyline(coords,{color:'#22d3ee',weight:4,opacity:.95,dashArray:approx?'6,8':null}).addTo(map));routeStats();}

// init
document.getElementById('hdrCount').textContent=DATA.meta.n+' incidents';
document.getElementById('hdrRange').textContent=dstr(rowDate(DATA.firstMin))+' – '+dstr(rowDate(DATA.lastMin));
syncHour();
let userMoved=false;function fitAll(){if(userMoved)return;map.invalidateSize();map.fitBounds(BOUNDS,{padding:[40,40],animate:false});}
[0,250,700,1300].forEach(t=>setTimeout(fitAll,t));
setTimeout(()=>{userMoved=true;},1400);map.on('zoomstart dragstart',()=>{userMoved=true;});
window.addEventListener('resize',()=>{map.invalidateSize();});
</script></body></html>
"""
html=TEMPLATE.replace('/*__DATA__*/', data_js)
open(OUT,'w',encoding='utf-8').write(html)
print('Wrote %s (%d KB)'%(OUT,len(html)//1024))
print('Incidents:',len(rows),'| types:',groups,'| range:', (BASE+datetime.timedelta(minutes=firstMin)).date(),'->',(BASE+datetime.timedelta(minutes=lastMin)).date())
