const fs=require('fs'), assert=require('assert/strict');
const store={},downloads=[];
class Option{constructor(n,v){this.n=n;this.v=v}}
const document={getElementById(i){return store[i]??={value:({cab:'Marshall',mic:'SM7B',pos:'350'}[i]||''),options:[],add(opt){this.options.push(opt)},setAttribute(k,v){this[k]=v}}},createElement(){return {click(){downloads.push(this.download)},remove(){}}},body:{appendChild(){}}}
const setTimeout=(f)=>f()
const script=fs.readFileSync(require('path').join(__dirname,'..','Soundwoofer-IR-Lab.html'),'utf-8').split('<script>')[1].split('</script>')[0];
eval(script+`
assert.equal(el('budget').options.length,12);assert.equal(el('a').options.length,368);
let tested=0;
const saveURL=URL.createObjectURL,checks=[];
URL.createObjectURL=(b)=>{assert.equal(b.size,44+3*(values().y.length===25?8192:16384));const probe=values();if(process.argv[2])checks.push(b.arrayBuffer().then(buf=>({target:probe.y,pcm:Buffer.from(buf).toString('base64')})));return saveURL.call(URL,b)};
function test(){
 update();const z=values();assert(z.y.every(Number.isFinite));assert.equal(el('plot').innerHTML.split('<circle ').length,z.y.length+1);
 el('go').onclick();assert.equal(downloads.at(-1),z.tag+'.wav');assert(el('status').textContent.startsWith('Exported'))
 tested++
}
for(const plan of ['7','11'])for(const c of ['Marshall','Peavey'])for(const m of Object.keys(data.grid[c]))for(const p of [0,350,500,777,1000]){
 el('plan').value=plan;el('cab').value=c;el('mic').value=m;el('pos').value=String(p);test()
}
el('blend').onclick()
for(const m of Object.keys(data.models)){el('budget').value=m;el('pos').value='410';test()}
if(process.argv[2])Promise.all(checks).then(r=>fs.writeFileSync(process.argv[2],JSON.stringify(r),{flag:'wx'}));
console.log(tested,'exports, profile selectors, SVG graph, button logic checked using mocked DOM')
`)
