import { readFile, mkdir, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';
const root = fileURLToPath(new URL('../', import.meta.url));
const sources = JSON.parse(await readFile(resolve(root,'registry/sources.json'),'utf8'));
const headers = {Accept:'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28',...(process.env.GITHUB_TOKEN ? {Authorization:'Bearer '+process.env.GITHUB_TOKEN}:{})};
async function api(path) {
  const r = await fetch('https://api.github.com/'+path,{headers,signal:AbortSignal.timeout(30000)});
  if(!r.ok) throw Error(path+': HTTP '+r.status);
  return r.json();
}
const hash = text=>createHash('sha256').update(text).digest('hex');
const results=[];
for(const source of sources) {
  const repository=source.repository;
  try {
    if(!/^[a-zA-Z0-9_.-]+\/[a-zA-Z0-9_.-]+$/.test(repository)) throw Error('Invalid repository');
    const info=await api('repos/'+repository);
    const commit=await api('repos/'+repository+'/commits/'+encodeURIComponent(info.default_branch));
    const tree=await api('repos/'+repository+'/git/trees/'+commit.commit.tree.sha+'?recursive=1');
    if(tree.truncated) throw Error('Truncated tree: manual review required');
    const files=tree.tree.filter(x=>x.type==='blob');
    const licenses=files.filter(x=>/(^|\/)(LICENSE|LICENCE|COPYING|NOTICE)(\.[^/]+)?$/i.test(x.path));
    const skills=files.filter(x=>/(^|\/)SKILL\.md$/.test(x.path)&&x.mode!=='120000').map(x=>{
      const dir=x.path.includes('/')?x.path.slice(0,x.path.lastIndexOf('/')+1):'';
      const resources=files.filter(f=>f.path!==x.path&&f.path.startsWith(dir)).map(f=>({path:f.path,sha:f.sha,size:f.size,mode:f.mode}));
      return {path:x.path,blob:x.sha,size:x.size,resources,reviewStatus:'pending'};
    });
    let licenseText=null;
    try {
      const license=await api('repos/'+repository+'/license?ref='+commit.sha);
      if(license.encoding==='base64') licenseText=Buffer.from(license.content,'base64').toString('utf8');
    }catch(e){if(!String(e).includes('HTTP 404')) throw e;}
    results.push({repository,commit:commit.sha,license:info.license?.spdx_id??null,licenseHash:licenseText===null?null:hash(licenseText),licenses:licenses.map(x=>({path:x.path,blob:x.sha})),skills,status:'pending'});
    console.log(repository+': '+skills.length+' candidates');
  }catch(e){results.push({repository,status:'error',error:String(e)});console.error(repository+': '+e.message);}
}
await mkdir(resolve(root,'registry'),{recursive:true});
await writeFile(resolve(root,'registry/discovery.json'),JSON.stringify({schemaVersion:1,sources:results},null,2)+'\n');
if(results.some(x=>x.status==='error')) process.exitCode=1;
