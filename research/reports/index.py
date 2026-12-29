from summary import *
from pathlib import Path
curves=get('spectra_db')
labels=[r['filename'][:-4] for r in m]
out=[]
for i,r in enumerate(rows):
 g=curves[i*25:i*25+25]
 assert all(int(x['id'])==i+1 for x in g)
 h={k:[round(float(x[k]),5) for x in g] for k in ('target','wave_export','tone_export')}
 rec={k:(r[k] if k.endswith('_file') else float(r[k])) for k in r if k in ['wave_A','wave_B','wave_A_pct','tone_A','tone_B','tone_A_pct','wave_file','tone_file','single','single_nrmse','wave_export_nrmse','tone_export_nrmse','hull_upper_nrmse','tone_single','tone_single_db25','tone_export_db25','wave_export_db25','tone_export_db100','wave_export_db100','tone_single_db100','tone_equal_db25','equal_nrmse']}
 out.append(dict(h,**rec))
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Soundwoofer · Early Access Pack | RE2 results</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#122d39;background:#f4f4ef;font:15px/1.45 system-ui,sans-serif}
header{background:#102e39;color:#fff;padding:22px max(calc((100vw - 1200px)/2),20px);display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
small,.cap{font:700 12px/1.4 ui-monospace,monospace;text-transform:uppercase;letter-spacing:1.2px}header b{font-size:21px;letter-spacing:-.7px}header a{color:#a1e2cf}a{color:#006452;text-underline-offset:3px}
main{max-width:1240px;display:grid;grid-template-columns:300px minmax(0,1fr);gap:30px;margin:26px auto;padding:0 20px}
input{width:100%;padding:12px;background:white;border:1px solid #91a6a6;border-radius:6px;color:inherit;font:inherit}
#list{max-height:73vh;overflow:auto;padding-right:4px}button{display:block;width:100%;text-align:left;background:none;border:0;border-bottom:1px solid #cdd7d3;color:inherit;cursor:pointer;padding:12px 6px;font:inherit;font-size:13px}
button b{font:600 12px monospace;color:#517276;margin-right:6px}
button:hover{background:#e2ece4}button[aria-current=true]{background:#11333e;color:white;border-radius:5px}button[aria-current=true] b{color:#7ed9c1}
h1{font-size:clamp(22px,2.4vw,32px);line-height:1.14;letter-spacing:-.9px;margin:8px 0 15px}
p{margin:6px 0 12px} .muted{color:#48636a;font-size:13px}
#chart,article{background:white;border-radius:9px;border:1px solid #d5dedb;padding:15px}
svg{display:block;width:100%;overflow:visible}
.legend{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;font-size:13px;color:#425960}
.legend strong{margin-right:12px}.cards{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:14px 0}
article{display:flex;flex-direction:column;border-top:4px solid var(--ink)}article h2{color:var(--ink);font-size:19px;margin:0 0 4px}article p{font-size:13px}
table{width:100%;border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums;margin:10px 0}td{padding:5px 0;border-top:1px solid #e6e9e9}td+td{text-align:right;font-weight:650}
.piece{display:grid;grid-template-columns:65px 1fr;font-size:13px;gap:4px;padding-top:5px}.piece b{color:var(--ink)}
.down{margin-top:auto;display:block;background:var(--ink);color:white;padding:10px;border-radius:5px;text-align:center;text-decoration:none;font-weight:600;font-size:13px}
aside p{padding:8px 0} #count{margin:8px 0}
@media(max-width:820px){main{grid-template-columns:1fr;margin:12px auto;gap:16px}#list{max-height:145px}aside p{display:none}.cards{grid-template-columns:1fr}#chart{padding:9px}}
</style>
<header><b>Soundwoofer &nbsp; / &nbsp; Early Access Pack</b><span><a href="Soundwoofer-RE2-results.pdf">Report</a> &nbsp;·&nbsp; <a href="data/matches.csv">Results CSV</a> &nbsp;·&nbsp; <a href="README.txt">Replay notes</a></span></header>
<main><aside>
<input type="search" id="search" placeholder="Find an IR by name or ID" aria-label="Filter target captures"><div id="count" class="muted"></div><div id="list"></div>
<p class="muted">Try 033 for bass, 167 for guitar or 241 for a case where the two goals diverge. IDs follow the source ZIP order.</p>
</aside><section><div class="cap" id="tag"></div><h1 id="name"></h1>
<div id="chart"><div class="legend"><span>Response relative to each curve's average · dB</span><span><strong style="color:#142d3b">Target</strong><strong style="color:#a14213">Wave</strong><strong style="color:#007361">Tone</strong></span></div><div id="plot"></div></div>
<div class="cards" id="cards"></div>
<p class="muted" id="note"></p>
<p class="muted">Both WAVs are cabinet impulse responses for a convolution loader. Compare at matched output levels on the same dry performance. The source target is excluded from both searches. The controls below each recipe use the original file levels.</p>
</section></main>
<script>
const names=@@labels@@, R=@@rows@@, el=s=>document.getElementById(s),id=n=>String(n).padStart(3,'0'),f=(x,d=2)=>Number(x).toFixed(d),pc=x=>f(100*x,2)+'%',db=x=>f(x)+' dB';
let selected=32;
function results(){
 const q=el('search').value.toLowerCase().trim().split(/\\s+/);
 const which=names.map((n,i)=>i).filter(i=>q.every(t=>(id(i+1)+' '+names[i]).toLowerCase().includes(t)));
 el('count').textContent=which.length+' of 368 targets';
 el('list').replaceChildren(...which.map(i=>{let b=document.createElement('button');b.innerHTML='<b>'+id(i+1)+'</b>'+names[i];b.onclick=()=>show(i);b.dataset.id=i;b.setAttribute('aria-current',selected===i);return b}));
}
function chart(r){
 const x=i=>48+27.4*i;
 const hi=Math.ceil(Math.max(...r.target,...r.wave_export,...r.tone_export)/10)*10;
 const lo=Math.floor(Math.min(...r.target,...r.wave_export,...r.tone_export)/10)*10;
 const y=a=>16+(hi-a)*188/(hi-lo);
 let svg='<svg viewBox="0 0 730 239" role="img" aria-label="Relative frequency response in 25 bands from 31.25 hertz to 8 kilohertz">';
 for(let d=lo;d<=hi;d+=10)svg+='<path d="M48 '+y(d)+'H706" stroke="'+(d?'#e1e9e8':'#a4b9b9')+'"/><text x="39" y="'+(y(d)+4)+'" text-anchor="end" fill="#435a61" font-size="12">'+d+'</text>';
 ['31','62','125','250','500','1k','2k','4k','8k Hz'].forEach((a,i)=>svg+='<text x="'+x(i*3)+'" y="226" text-anchor="middle" fill="#435a61" font-size="12">'+a+'</text>');
 [['target','#142d3b'],['wave_export','#a14213'],['tone_export','#007361']].forEach(([key,col])=>{
 svg+='<polyline stroke="'+col+'" fill="none" stroke-width="'+(key=='target'?3:2)+'" stroke-linejoin="round" stroke-dasharray="'+(key=='wave_export'?'6 3':'none')+'" points="'+r[key].map((v,i)=>x(i)+','+y(v)).join(' ')+'"/>';
 r[key].forEach((v,i)=>svg+='<circle cx="'+x(i)+'" cy="'+y(v)+'" r="2.7" fill="'+col+'"><title>'+key.split('_')[0]+' · '+f(31.25*Math.pow(2,i/3),1)+' Hz · '+db(v)+'</title></circle>')});
 el('plot').innerHTML=svg+'</svg>';
}
function panel(r,key){
 const wave=key=='wave',title=wave?'Wave':'Tone',a=r[key+'_A'],b=r[key+'_B'],w=r[key+'_A_pct'];
 const piece=(v,n)=>'<div class="piece"><b>'+f(v,2)+'%</b><span>'+id(n)+' · '+names[n-1]+'</span></div>';
 const vals=[['Waveform error',pc(r[key+'_export_nrmse'])],['25-band error',db(r[key+'_export_db25'])],['100-band check',db(r[key+'_export_db100'])],['Best single · '+id(wave?r.single:r.tone_single),wave?pc(r.single_nrmse):db(r.tone_single_db25)],['Best 50/50',wave?pc(r.equal_nrmse):db(r.tone_equal_db25)]];
 return '<article style="--ink:'+(wave?'#a14213':'#007361')+'"><h2>'+title+'</h2><p>'+(wave?'Closest waveform · RE2 checked the continuous fit':'Closest 25-band shape · numerical 5% grid')+'</p>'+piece(w,a)+piece(100-w,b)+'<table>'+vals.map(v=>'<tr><td>'+v[0]+'</td><td>'+v[1]+'</td></tr>').join('')+'</table><a class="down" download href="IRs/'+r[key+'_file']+'">Save '+title+' IR &nbsp; · &nbsp; 24-bit / 44.1 kHz</a></article>';
}
function show(i){
 selected=i;
 document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-current',+b.dataset.id===i));
 let r=R[i];el('tag').textContent='Held-out IR '+id(i+1)+' / 368';el('name').textContent=names[i];chart(r);
 el('cards').innerHTML=panel(r,'wave')+panel(r,'tone');
 el('note').textContent='Allowing any number of the other IRs, the lowest waveform error is approximately '+pc(r.hull_upper_nrmse)+'. Smaller numbers are better within each metric. The single and 50/50 comparisons are selected separately for each goal. Scores for the two exports use the rounded WAV samples.';
}
el('search').oninput=results;results();show(selected);
document.querySelector('[aria-current=true]').scrollIntoView({block:'nearest'});
</script></html>"""
html=html.replace('The controls below each recipe use the original file levels.','The gain percentages use the original sample levels. Disable per-source normalization if rebuilding a recipe.').replace('@@labels@@',json.dumps(labels)).replace('@@rows@@',json.dumps(out,separators=(',',':')))
Path('output/index.html').write_text(html,encoding='utf-8')
