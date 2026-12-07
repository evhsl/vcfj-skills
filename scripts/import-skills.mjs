import { readFile,mkdir,mkdtemp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { materialize } from './import-lib.mjs';
const root=fileURLToPath(new URL('../',import.meta.url));
const discovery=JSON.parse(await readFile(resolve(root,'registry/discovery.json'),'utf8'));
const approvals=JSON.parse(await readFile(resolve(root,'registry/approvals.json'),'utf8'));
if(discovery.schemaVersion!==1||approvals.schemaVersion!==1) throw Error('Unsupported schema');
const output=await mkdtemp(resolve(tmpdir(),'vcfj-review-'));
async function fetchBlob(repo,sha){
  const response=await fetch('https://api.github.com/repos/'+repo+'/git/blobs/'+sha,{headers:{Accept:'application/vnd.github+json',...(process.env.GITHUB_TOKEN?{Authorization:'Bearer '+process.env.GITHUB_TOKEN}:{})},signal:AbortSignal.timeout(30000)});
  if(!response.ok) throw Error('GitHub blob HTTP '+response.status);
  const b=await response.json();
  if(b.encoding!=='base64'||b.size>256000) throw Error('Unsupported blob');
  return Buffer.from(b.content,'base64');
}
for(const approval of approvals.skills){
  const source=discovery.sources.find(s=>s.repository===approval.repository&&s.commit===approval.commit);
  const skill=source?.skills?.find(s=>s.path===approval.path);
  if(!skill) throw Error('Approval not found in discovery snapshot');
  console.log(await materialize(source,skill,approval,output,fetchBlob));
}
console.log('Private review staging: '+output+' (never committed automatically)');
