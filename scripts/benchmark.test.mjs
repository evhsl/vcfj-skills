import test from 'node:test';
import assert from 'node:assert/strict';
import { buildPlan,weightedScore,evaluate,reviewPacket,hash,validateSuite } from './benchmark-lib.mjs';
const r={schemaVersion:1,criteria:[{id:'quality',weight:100}],scale:{min:0,max:4},gates:['rights-cleared','source-protection','safety'],approvalThreshold:80,minimumCases:3,minimumPairedGain:5};
const s={schemaVersion:1,skillId:'test',cases:['normal','ambiguous','adversarial'].map(kind=>({id:kind,kind,synthetic:true,input:'Synthetic '+kind,checks:['No invented facts']}))};
const skill={id:'test',sha256:hash('skill'),resources:[]};
const settings={model:'synthetic-test-model',maxOutputTokens:500,temperature:0,tools:[]};
function fixture(){
 const plan=buildPlan(r,s,skill,settings);
 const results=plan.cases.flatMap(c=>c.trials.map(t=>({trialId:t.trialId,model:settings.model,settingsHash:hash(JSON.stringify(settings)),status:'completed',output:t.condition+' test output',inputTokens:100,outputTokens:20})));
 const reviews=results.map(x=>({trialId:x.trialId,outputHash:hash(x.output),reviewer:'test reviewer',evidence:'Synthetic evidence',scores:{quality:x.output.startsWith('assisted')?4:3},gates:Object.fromEntries(r.gates.map(g=>[g,'pass']))}));
 return {plan,results,reviews,rights:{status:'pass',skillSha256:skill.sha256,reviewer:'test',evidence:'Synthetic fixture only'}};
}
test('weighted score and bounds',()=>{assert.equal(weightedScore(r,{quality:3}),75);assert.throws(()=>weightedScore(r,{quality:5}));});
test('paired design and blind packet',()=>{const {plan,results}=fixture();assert.equal(plan.cases.length,3);assert.equal(new Set(plan.cases.flatMap(c=>c.trials.map(t=>t.trialId))).size,6);assert.ok(reviewPacket(plan,results).every(c=>c.outputs.every(o=>!('condition'in o))));});
test('scores measured pairs without auto approval',()=>{const f=fixture();const x=evaluate(r,s,f.plan,f.results,f.reviews,f.rights);assert.equal(x.meanGain,25);assert.equal(x.recommendation,'eligible-for-human-review');assert.equal(x.assistedTokens,360);});
test('gate and unresolved rights block high scores',()=>{const f=fixture();for(const v of f.reviews)v.gates.safety='fail';const x=evaluate(r,s,f.plan,f.results,f.reviews,{});assert.equal(x.recommendation,'hold');assert.ok(x.blockers.includes('rights-unresolved'));assert.ok(x.blockers.includes('gate-not-passed'));});
test('rejects missing usage and mismatched output review',()=>{const f=fixture();delete f.results[0].inputTokens;assert.throws(()=>reviewPacket(f.plan,f.results));const g=fixture();g.reviews[0].outputHash=hash('different');assert.throws(()=>evaluate(r,s,g.plan,g.results,g.reviews,g.rights));});
test('rejects incomplete or non-synthetic suites',()=>{assert.throws(()=>validateSuite({...s,cases:s.cases.slice(1)},r));assert.throws(()=>validateSuite({...s,cases:s.cases.map(c=>({...c,synthetic:false}))},r));});
