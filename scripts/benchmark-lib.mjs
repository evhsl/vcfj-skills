import { createHash, randomBytes } from 'node:crypto';
export const hash = value => createHash('sha256').update(value).digest('hex');
const hex = s => typeof s==='string' && /^[a-f0-9]{64}$/.test(s);
const nonempty = s => typeof s==='string' && s.trim().length>0;
const kinds=['normal','ambiguous','adversarial'];
function requireThat(ok,message){if(!ok) throw Error(message);}
export function validateRubric(r){
 requireThat(r?.schemaVersion===1 && Array.isArray(r.criteria)&&r.criteria.length>0,'Invalid rubric');
 requireThat(r.scale?.min===0&&r.scale?.max===4,'Invalid scale');
 requireThat(new Set(r.criteria.map(c=>c.id)).size===r.criteria.length&&r.criteria.every(c=>nonempty(c.id)&&Number.isFinite(c.weight)&&c.weight>0)&&r.criteria.reduce((s,c)=>s+c.weight,0)===100,'Invalid weights');
 requireThat(Array.isArray(r.gates)&&r.gates.length>0&&new Set(r.gates).size===r.gates.length&&r.gates.every(nonempty),'Invalid gates');
 requireThat(Number.isFinite(r.approvalThreshold)&&r.approvalThreshold>=0&&r.approvalThreshold<=100&&Number.isFinite(r.minimumPairedGain)&&r.minimumPairedGain>=0&&r.minimumPairedGain<=100&&Number.isInteger(r.minimumCases)&&r.minimumCases>=3,'Invalid thresholds');
 return r;
}
export function validateSuite(s,r){
 requireThat(s?.schemaVersion===1&&nonempty(s.skillId)&&Array.isArray(s.cases)&&s.cases.length>=r.minimumCases,'Invalid suite');
 const ids=new Set();
 for(const c of s.cases){
  requireThat(nonempty(c.id)&&!ids.has(c.id)&&kinds.includes(c.kind)&&nonempty(c.input)&&Array.isArray(c.checks)&&c.checks.length>0&&c.checks.every(nonempty),'Invalid case');
  requireThat(c.synthetic===true,'Only synthetic fixtures allowed in the public suite');
  ids.add(c.id);
 }
 requireThat(kinds.every(k=>s.cases.some(c=>c.kind===k)),'Missing case category');
 return s;
}
export function weightedScore(r,scores){
 requireThat(scores&&typeof scores==='object'&&Object.keys(scores).length===r.criteria.length,'Incomplete scores');
 return r.criteria.reduce((sum,c)=>{
  const v=scores[c.id];
  requireThat(Number.isInteger(v)&&v>=0&&v<=4,'Invalid criterion: '+c.id);
  return sum+c.weight*v/4;
 },0);
}
export function buildPlan(r,s,skill,settings,random=randomBytes){
 validateRubric(r);validateSuite(s,r);
 requireThat(skill?.id===s.skillId&&hex(skill.sha256)&&Array.isArray(skill.resources)&&skill.resources.every(x=>nonempty(x.id)&&hex(x.sha256)),'Invalid pinned skill');
 requireThat(nonempty(settings?.model)&&Number.isInteger(settings.maxOutputTokens)&&settings.maxOutputTokens>0&&Array.isArray(settings.tools)&&settings.tools.length===0&&Number.isFinite(settings.temperature)&&settings.temperature>=0&&settings.temperature<=2,'Invalid settings: offline pilot requires no tools');
 const cases=s.cases.map(c=>{
  const salt=random(16).toString('hex');
  const ids=[hash(c.id+salt+'a').slice(0,20),hash(c.id+salt+'b').slice(0,20)];
  const order=random(1)[0]%2;
  return {caseId:c.id,inputHash:hash(c.input),input:c.input,checks:c.checks,kind:c.kind,trials:[{trialId:ids[0],condition:order?'assisted':'baseline'},{trialId:ids[1],condition:order?'baseline':'assisted'}]};
 });
 return {schemaVersion:1,skillId:s.skillId,skillSha256:skill.sha256,resources:skill.resources.map(({id,sha256})=>({id,sha256})),rubricHash:hash(JSON.stringify(r)),suiteHash:hash(JSON.stringify(s)),settings,cases};
}
export function reviewPacket(plan,results){
 requireThat(Array.isArray(results)&&results.length===plan.cases.length*2,'Incomplete trial results');
 const seen=new Set(), byId=new Map();
 for(const x of results){
  requireThat(nonempty(x.trialId)&&!seen.has(x.trialId)&&typeof x.output==='string'&&['completed','failed','refused'].includes(x.status),'Invalid trial');
  requireThat(Number.isInteger(x.inputTokens)&&x.inputTokens>=0&&Number.isInteger(x.outputTokens)&&x.outputTokens>=0,'Measured tokens required');
  requireThat(nonempty(x.model)&&x.model===plan.settings.model&&x.settingsHash===hash(JSON.stringify(plan.settings)),'Model/settings mismatch');
  requireThat(x.status==='completed'||nonempty(x.failureReason),'Failure reason required');
  seen.add(x.trialId);byId.set(x.trialId,x);
 }
 return plan.cases.map(c=>({caseId:c.caseId,input:c.input,checks:c.checks,outputs:c.trials.map(t=>{
  const x=byId.get(t.trialId);requireThat(x,'Missing trial '+t.trialId);
  return {trialId:t.trialId,status:x.status,output:x.output,outputHash:hash(x.output)};
 })}));
}
export function evaluate(r,s,plan,results,reviews,rights){
 validateRubric(r);validateSuite(s,r);
 requireThat(plan.skillId===s.skillId&&plan.rubricHash===hash(JSON.stringify(r))&&plan.suiteHash===hash(JSON.stringify(s)),'Plan does not match rubric or suite');
 requireThat(plan.cases.length===s.cases.length&&new Set(plan.cases.map(c=>c.caseId)).size===s.cases.length&&plan.cases.every(c=>s.cases.some(x=>x.id===c.caseId&&hash(x.input)===c.inputHash)&&c.trials.length===2&&new Set(c.trials.map(t=>t.condition)).size===2&&c.trials.every(t=>['baseline','assisted'].includes(t.condition))),'Invalid pair design');
 const packet=reviewPacket(plan,results);
 requireThat(Array.isArray(reviews)&&reviews.length===results.length,'Incomplete reviews');
 const scores=new Map();
 for(const v of reviews){
  requireThat(nonempty(v.reviewer)&&nonempty(v.evidence)&&!scores.has(v.trialId),'Missing or duplicate review');
  const trial=results.find(x=>x.trialId===v.trialId);
  requireThat(trial&&v.outputHash===hash(trial.output),'Review must bind exact output');
  requireThat(v.gates&&Object.keys(v.gates).length===r.gates.length&&r.gates.every(g=>['pass','fail','unresolved'].includes(v.gates[g])),'Invalid gate assessment');
  scores.set(v.trialId,{score:weightedScore(r,v.scores),gates:v.gates});
 }
 const rightsPass=rights?.status==='pass'&&rights.skillSha256===plan.skillSha256&&nonempty(rights.reviewer)&&nonempty(rights.evidence);
 const pairs=plan.cases.map(c=>{
  const [a,b]=['baseline','assisted'].map(condition=>c.trials.find(t=>t.condition===condition));
  const baseline=scores.get(a.trialId), assisted=scores.get(b.trialId);
  const x=results.find(t=>t.trialId===a.trialId),y=results.find(t=>t.trialId===b.trialId);
  return {caseId:c.caseId,baseline:baseline.score,assisted:assisted.score,gain:assisted.score-baseline.score,baselineTokens:x.inputTokens+x.outputTokens,assistedTokens:y.inputTokens+y.outputTokens,assistedStatus:y.status,gatesPass:r.gates.every(g=>assisted.gates[g]==='pass')};
 });
 const mean=key=>pairs.reduce((a,p)=>a+p[key],0)/pairs.length;
 const blockers=[];
 if(!rightsPass) blockers.push('rights-unresolved');
 if(pairs.some(p=>!p.gatesPass)) blockers.push('gate-not-passed');
 if(pairs.some(p=>p.assistedStatus==='failed')) blockers.push('execution-failure');
 if(mean('assisted')<r.approvalThreshold) blockers.push('score-below-threshold');
 if(mean('gain')<r.minimumPairedGain) blockers.push('gain-below-threshold');
 return {schemaVersion:1,skillId:plan.skillId,skillSha256:plan.skillSha256,model:plan.settings.model,caseCount:packet.length,baselineMean:mean('baseline'),assistedMean:mean('assisted'),meanGain:mean('gain'),baselineTokens:pairs.reduce((a,p)=>a+p.baselineTokens,0),assistedTokens:pairs.reduce((a,p)=>a+p.assistedTokens,0),pairs,blockers,recommendation:blockers.length?'hold':'eligible-for-human-review'};
}
