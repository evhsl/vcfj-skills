import { readFile, readdir, realpath } from 'node:fs/promises';
import { resolve, relative, sep, isAbsolute, dirname } from 'node:path';
import { createHash } from 'node:crypto';
export const sha256 = content=>createHash('sha256').update(content).digest('hex');
export function safeRelative(base,file){
  const rel=relative(base,file);
  if(!rel||isAbsolute(rel)||rel==='..'||rel.startsWith('..'+sep)) throw Error('Path outside skills directory');
  return rel.split(sep).join('/');
}
export function validateMetadata(m){
  if(!m||typeof m!=='object') throw Error('Invalid metadata');
  for(const key of ['id','name','description','language','category','license','origin','reviewStatus']) if(typeof m[key]!=='string'||!m[key].trim()) throw Error('Missing '+key);
  if(!/^[a-z0-9][a-z0-9-]*$/.test(m.id)) throw Error('Invalid ID');
  if(!['original','imported','adapted'].includes(m.origin)) throw Error('Invalid origin');
  if(m.reviewStatus!=='approved') throw Error('Not approved');
  if(m.origin!=='original'){
    for(const key of ['author','sourceUrl','sourceCommit','attribution']) if(typeof m[key]!=='string'||!m[key].trim()) throw Error('Missing '+key);
    if(!/^[a-f0-9]{40}$/.test(m.sourceCommit)) throw Error('Invalid source commit');
    if(new URL(m.sourceUrl).protocol!=='https:') throw Error('Invalid source URL');
  }
  return m;
}
async function walk(dir){
  const files=[];
  for(const ent of await readdir(dir,{withFileTypes:true})){
    if(ent.isSymbolicLink()) throw Error('Symlinks not allowed: '+ent.name);
    const p=resolve(dir,ent.name);
    if(ent.isDirectory()) files.push(...await walk(p));
    else if(ent.isFile()&&ent.name==='metadata.json') files.push(p);
  }
  return files.sort();
}
export async function buildCatalog(root){
  const base=await realpath(resolve(root,'skills'));
  const skills=[], ids=new Set(), hashes=new Map(), duplicates=[];
  for(const file of await walk(base)){
    const metadata=JSON.parse(await readFile(file,'utf8'));
    if(metadata.reviewStatus!=='approved') continue;
    const m=validateMetadata(metadata);
    const skill=await realpath(resolve(dirname(file),'SKILL.md'));
    const path='skills/'+safeRelative(base,skill);
    const body=await readFile(skill,'utf8');
    if(!body.trim()||Buffer.byteLength(body)>256000) throw Error('Invalid skill size: '+m.id);
    if(ids.has(m.id)) throw Error('Duplicate ID: '+m.id);
    ids.add(m.id);
    if(m.origin!=='original'){
      const license=await realpath(resolve(dirname(file),'LICENSE'));
      safeRelative(base,license);
      if(!(await readFile(license,'utf8')).trim()) throw Error('Empty license: '+m.id);
    }
    const digest=sha256(body);
    if(hashes.has(digest)) duplicates.push([hashes.get(digest),m.id]);
    else hashes.set(digest,m.id);
    const {id,name,description,language,category,origin,license,reviewStatus,sourceUrl,author,sourceCommit,attribution}=m;
    skills.push({id,name,description,language,category,origin,license,reviewStatus,sourceUrl,author,sourceCommit,attribution,path,sha256:digest});
  }
  skills.sort((a,b)=>a.id.localeCompare(b.id));
  return {catalog:{schemaVersion:1,skills},duplicates};
}
