import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const root=resolve(import.meta.dirname,"../RE2/companions/proof-runtime");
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
const {verifyLinearProgram}=await rule('domains/certificates.mjs');
const {MAX_LINEAR_DIMENSION,withDimensionLimit}=await rule('exact.mjs');
const {verifyLdl}=await rule('ldl-verifier.mjs');
const data=JSON.parse(readFileSync(0,'utf-8'));
let cnt=0
withDimensionLimit(MAX_LINEAR_DIMENSION,()=>{
  for (const [coeff,m] of data.lp) {
    const P={constraints:[Array(coeff.length).fill('1')],rhs:['1'],objective:coeff};
    const R=planLinearProgram(P);
    assert.equal(R.status,'verified');
    assert.equal(R.witness.kind,'optimal');
    assert(verifyLinearProgram(P,R.witness));
    assert.equal(R.witness.dual[0],m);
    assert(!verifyLinearProgram(P,{...R.witness,dual:[String(BigInt(m)+1n)]}));
    cnt++;
  }
});
for(const [S,W] of data.ldl){
  verifyLdl(S.map(row=>row.map(v=>[BigInt(v),1n])),W);
  assert.throws(()=>verifyLdl(S.map(row=>row.map(v=>[BigInt(v),1n])),{...W,diagonal:W.diagonal.map((v,i)=>i?v:'-1')}));
}
console.log('RE2 accepted',cnt,'LPs and',data.ldl.length,'positive definite matrices. Corrupted witnesses rejected.');
const {verifyConvexQuadraticMinimum:Q}=await rule('domains/certificates.mjs');
for (const {h,g,x,factor} of data.fits){
 const P={hessian:h.map(row=>row.map(String)),linear:g.map(v=>String(-v)),equalities:[],equalityBounds:[],inequalities:[],inequalityBounds:[]}
 const W={factor,point:x,equalityMultipliers:[],inequalityMultipliers:[]}
 assert(Q(P,W))
 assert(!Q(P,{...W,point:x.map((q,i)=>i?q:'987654321')}))
}
console.log('RE2 accepted',data.fits.length,'least-squares fits. Incorrect alternatives rejected.')
