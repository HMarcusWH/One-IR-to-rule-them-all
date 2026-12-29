// Run from the RE2 checkout root with Node 24. No packages required.
// Tested against 4dddfd116173ccdc715a0820f0dfdc2fdd284492
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
const domain = file => import(pathToFileURL(resolve('companions/proof-runtime/domains', file)));
const {planLinearProgram} = await domain('linear-program.mjs');
const {verifyLinearProgram} = await domain('certificates.mjs');

// Synthetic in-phase linear responses. Variables [gain A, gain B, low surplus, mid surplus] >= 0.
// A = (1, 1/2), B = (1/2, 1). Maximize mid surplus by minimizing its negative.
for (const [floor, expected] of [['4/5','infeasible'],['0','optimal']]) {
  const problem = {
    constraints: [['1','1','0','0'],['1','1/2','-1','0'],['1/2','1','0','-1']],
    rhs: ['1','9/10',floor], objective: ['0','0','0','-1']
  };
  const result = planLinearProgram(problem);
  assert.equal(result.status,'verified');
  const w = result.witness;
  assert.equal(w.kind,expected);
  assert.equal(verifyLinearProgram(problem,w),true);
  if (expected === 'optimal') assert.deepEqual(w.primal,['4/5','1/5','0','3/5']);
  const bad = structuredClone(w);
  bad.dual = ['0','0','0'];
  assert.equal(verifyLinearProgram(problem,bad),false);
  console.log({midFloor:floor,verified:w,invalidDualRejected:true});
}
