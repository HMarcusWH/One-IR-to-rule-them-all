// From the public RE2 tree at 4dddfd116173ccdc715a0820f0dfdc2fdd284492.
// Usage: node check.mjs /path/to/RE2 1 368 outfile.json
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const [repo,first,last,out]=process.argv.slice(2);
const root=resolve(repo,'companions/proof-runtime');
const pins={
  "exact.mjs": "aa8e164f3341160b54a9d06cd8c4c3182031bcbd",
  "ldl-verifier.mjs": "e5bc79dea152a67f02d3aa1e829a463bbd7a3d7c",
  "domains/algebra.mjs": "0c27d3747f49117c8c05f29c462976c499084610",
  "domains/internal/solve-square.mjs": "94551ea1f3ac1a1bafa2277ee21657e7cd327dcc",
  "domains/linear-program.mjs": "2da78f04b1c4aa85f50b743beeb7978fc1ec0dc5",
  "domains/certificates.mjs": "89e498bf622a599ae7fc45ff5d68086b70ffc33b"
};
for (const [file,expected] of Object.entries(pins)) {
  const b=readFileSync(resolve(root,file));
  const blob=createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
  assert.equal(blob,expected,'Wrong RE2 Git blob: '+file);
}
const rule=f=>import(pathToFileURL(resolve(root,f)));
const {planLinearProgram}=await rule('domains/linear-program.mjs');
const {verifyConvexQuadraticMinimum:verifyQP,verifyLinearProgram:verifyLP}=await rule('domains/certificates.mjs');
const {MAX_LINEAR_DIMENSION,withDimensionLimit}=await rule('exact.mjs');
const load=f=>JSON.parse(readFileSync(new URL('../data/'+f,import.meta.url)));
const G=load('gram.json').map(row=>row.map(BigInt));
const hull=load('proposals.json');
const n=G.length;
assert.equal(n,368);
const D=G.map((r,i)=>r.map((v,j)=>G[i][i]+G[j][j]-2n*v));
const H=D.map(r=>r.map(v=>(v*2n).toString()));
function frac(a,b) {
  assert(b>0n);
  if(a===0n)return '0';
  if(a===b)return '1';
  let x=a,y=b;
  while(y){const z=x%y;x=y;y=z;}
  if(x<0n)x=-x;
  return b===x?String(a/x):String(a/x)+'/'+String(b/x);
}
// Objective ||i + x(j-i) - t||² = Dti + Dij x² - (Dti + Dij - Dtj) x.
const prob={hessian:[['1']],linear:['0'],equalities:[],equalityBounds:[],inequalities:[['-1'],['1']],inequalityBounds:['0','1']};
const wit={factor:{lower:[['1']],diagonal:['1']},point:['0'],equalityMultipliers:[],inequalityMultipliers:['0','0']};
function search(t) {
  const d=D[t];let a=-1,b=-1,u=-1,v=-1,one=-1,num,den=1n,eq,pairs=0,win;
  for(let i=0;i<n;++i)if(i!==t){
    if(one<0 || d[i]<d[one])one=i;
    for(let j=i+1;j<n;++j)if(j!==t){
      const h=2n*D[i][j],p=d[i]+D[i][j]-d[j];
      const e=2n*(d[i]+d[j])-D[i][j];
      if(eq===undefined||e<eq){u=i;v=j;eq=e;}
      const low=p<=0n,high=p>=h;
      const weight=low?'0':high?'1':frac(p,h);
      prob.hessian[0][0]=wit.factor.diagonal[0]=H[i][j];
      prob.linear[0]=String(-p); wit.point[0]=weight;
      wit.inequalityMultipliers[0]=low?String(-p):'0';
      wit.inequalityMultipliers[1]=high?String(p-h):'0';
      if(!verifyQP(prob,wit))throw Error('Rejected '+[t,i,j]);
      ++pairs;
      const bot=low||high?1n:2n*h;
      const top=low?d[i]:high?d[j]:d[i]*bot-p*p;
      if(num===undefined||top*den<num*bot){
        num=top; den=bot; a=i; b=j;
        win=structuredClone({problem:prob,witness:wit});
      }
    }
  }
  assert.equal(pairs,(n-1)*(n-2)/2);
  assert(num>0n && num<=den*d[one] && 4n*num<=den*eq);
  const bad=structuredClone(win.witness);bad.point=['2'];
  assert.equal(verifyQP(win.problem,bad),false);
  return {target:t+1,energy:String(G[t][t]),single:one+1,singleSSE:String(d[one]),
    equal:[u+1,v+1],equalSSE:frac(eq,4n),pair:[a+1,b+1],weightB:win.witness.point[0],
    pairSSE:frac(num,den),cert:win,checked:pairs};
}
function bound(t,rows=hull.rows[t],excluded=[t]){
  // Y = DEN*(candidate-target), s_j = <Y, X_j-X_t>.  Compute using the PCM Gram table.
  const weights=rows.map(([i,w])=>[i-1,BigInt(w)]);
  const den=BigInt(hull.den);
  assert(weights.every(([i,w])=>i>=0 && i<n && !excluded.includes(i) && w>0n));
  assert.equal(weights.reduce((a,[,w])=>a+w,0n),den);
  const r=G.map((row,j)=>weights.reduce((sum,[i,w])=>sum+row[i]*w,0n)-row[t]*den);
  const s=r.map(v=>v-r[t]);
  const norm=weights.reduce((sum,[i,w])=>sum+w*s[i],0n);
  const obj=s.filter((_,i)=>!excluded.includes(i)).map(String);
  // An exact linear program over every allowed source in the current test.
  const P={constraints:[Array(obj.length).fill('1')],rhs:['1'],objective:obj};
  const solved=planLinearProgram(P);
  assert.equal(solved.status,'verified'); const W=solved.witness;
  assert.equal(W.kind,'optimal');assert.equal(verifyLP(P,W),true);
  const m=BigInt(W.dual[0]); assert(m>0n && m*den<=norm);
  assert.equal(verifyLP(P,{...W,dual:[String(m+1n)]}),false);
  // Any convex mix must have squared distance >= m²/||Y||² by Cauchy-Schwarz.
  // Farkas check: a projection <= m-1 (one integer step below the supporting plane)
  // would require sum w=1, s.w + slack=m-1, w>=0 and slack>=0.
  const F={constraints:[[...P.constraints[0],'0'],[...obj,'1']],rhs:['1',String(m-1n)],objective:Array(obj.length+1).fill('0')};
  const fw={kind:'infeasible',dual:[String(-m),'1']};
  assert.equal(verifyLP(F,fw),true);
  assert.equal(verifyLP(F,{kind:'infeasible',dual:['0','0']}),false);
  return {normalNormSquared:String(norm),minProjection:String(m),projectionLP:W,farkas:fw,
    lowerSSE:frac(m*m,norm),upperSSE:frac(norm,den*den)};
}
const result=[];
if(first==='groups'){
  for(const item of load('exclusions.json')){
    const t=item.target-1;
    const mask=item.excluded.map(k=>k-1);
    assert(mask.includes(t) && mask.length===2);
    const h=withDimensionLimit(MAX_LINEAR_DIMENSION,()=>bound(t,item.weights,mask));
    result.push({...item,hull:h});
  }
} else for(let i=+first-1;i<+last;i++){
  const r=search(i);
  r.hull=withDimensionLimit(MAX_LINEAR_DIMENSION,()=>bound(i));
  result.push(r);
}
writeFileSync(out,JSON.stringify(result)+'\n');
