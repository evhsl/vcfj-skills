import { readFile,mkdir,writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { buildPlan,reviewPacket,evaluate,hash } from './benchmark-lib.mjs';
const read=async p=>JSON.parse(await readFile(p,'utf8'));
const rubric=await read('registry/evaluation-rubric.json');
const [command,...args]=process.argv.slice(2);
const out=resolve('benchmark-output');await mkdir(out,{recursive:true});
const save=async(name,value)=>{await writeFile(resolve(out,name),JSON.stringify(value,null,2)+'\n',{flag:'wx'});};
if(command==='plan'){
 const [suitePath,settingsPath]=args;
 const suite=await read(suitePath),settings=await read(settingsPath),catalog=await read('registry/catalog.json');
 const skill=catalog.skills.find(x=>x.id===suite.skillId);
 if(!skill) throw Error('Pilot only supports currently approved skills');
 if(hash(await readFile(skill.path))!==skill.sha256) throw Error('Skill hash mismatch');
 for(const r of skill.resources) if(hash(await readFile(r.path))!==r.sha256) throw Error('Resource hash mismatch');
 const plan=buildPlan(rubric,suite,skill,settings);await save('plan.json',plan);
 console.log('Prepared '+plan.cases.length*2+' trials; no model calls made.');
}else if(command==='packet'){
 const [planPath,resultPath]=args;await save('review-packet.json',reviewPacket(await read(planPath),await read(resultPath)));
}else if(command==='score'){
 const [suitePath,planPath,resultPath,reviewPath,rightsPath]=args;
 const result=evaluate(rubric,await read(suitePath),await read(planPath),await read(resultPath),await read(reviewPath),await read(rightsPath));
 await save('evaluation.json',result);console.log(JSON.stringify(result,null,2));
}else throw Error('Usage: benchmark.mjs plan SUITE SETTINGS | packet PLAN RESULTS | score SUITE PLAN RESULTS REVIEWS RIGHTS');
