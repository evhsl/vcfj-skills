import { readFile, readdir, realpath } from 'node:fs/promises';
import { resolve, relative, sep, isAbsolute, dirname } from 'node:path';
import { safePath,gitBlobHash } from './import-lib.mjs';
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
    if(!['MIT','Unlicense'].includes(m.license)) throw Error('License not enabled for redistribution');
    if(m.origin==='adapted' && (typeof m.modificationNotes!=='string'||!m.modificationNotes.trim())) throw Error('Adaptation requires modification notes');
    for(const key of ['author','sourceUrl','sourceCommit','attribution']) if(typeof m[key]!=='string'||!m[key].trim()) throw Error('Missing '+key);
    if(!/^[a-f0-9]{40}$/.test(m.sourceCommit)) throw Error('Invalid source commit');
    const url=new URL(m.sourceUrl);
    if(url.protocol!=='https:'||url.hostname!=='github.com'||!url.pathname.includes('/blob/'+m.sourceCommit+'/')) throw Error('Source URL must identify pinned GitHub file');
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
    if(m.origin==='imported' && m.sourceBlob!==undefined && (!/^[a-f0-9]{40}$/.test(m.sourceBlob)||gitBlobHash(await readFile(skill))!==m.sourceBlob)) throw Error('Upstream skill blob mismatch: '+m.id);
    if(path.startsWith('skills/imported/')&&m.origin!=='imported') throw Error('Imported directory requires unchanged upstream origin: '+m.id);
    if(path.startsWith('skills/adapted/')&&(m.origin!=='adapted'||typeof m.adaptedFrom!=='string'||!m.adaptedFrom.trim()||m.adaptedFrom===m.id)) throw Error('Adaptation requires separate upstream ID: '+m.id);
    if(!body.trim()||Buffer.byteLength(body)>256000) throw Error('Invalid skill size: '+m.id);
    if(ids.has(m.id)) throw Error('Duplicate ID: '+m.id);
    ids.add(m.id);
    if(m.origin!=='original'){
      const license=await realpath(resolve(dirname(file),'LICENSE'));
      safeRelative(base,license);
      if(!(await readFile(license,'utf8')).trim()) throw Error('Empty license: '+m.id);
    }
    const resources=[];
    const seen=new Set();
    if(m.resources!==undefined&&!Array.isArray(m.resources)) throw Error('Invalid resources');
    for(const entry of m.resources??[]){
      const rel=safePath(entry.path);
      if(!/\.(md|txt|json|csv|yaml|yml|py|sql)$/i.test(rel)||['metadata.json','skill.md','license'].includes(rel.toLowerCase())) throw Error('Invalid resource path');
      if(seen.has(rel.toLowerCase())||entry.reviewed!==true) throw Error('Duplicate or unreviewed resource');
      seen.add(rel.toLowerCase());
      const kind=/\.(py|sql)$/i.test(rel)?'code':'reference';
      if(entry.kind!==kind) throw Error('Invalid resource kind');
      const resource=await realpath(resolve(dirname(file),rel));
      safeRelative(dirname(file),resource);
      const bytes=await readFile(resource);
      if(!bytes.length||bytes.length>256000) throw Error('Invalid resource size');
      const decoded=new TextDecoder('utf-8',{fatal:true}).decode(bytes);
      if(decoded.includes('\0')||decoded.startsWith('version https://git-lfs.github.com/spec/v1')) throw Error('Invalid resource content');
      if(m.origin==='imported'&&gitBlobHash(bytes)!==entry.blob) throw Error('Resource blob mismatch');
      resources.push({id:rel,path:'skills/'+safeRelative(base,resource),kind,sha256:sha256(bytes),size:bytes.length});
    }
    resources.sort((a,b)=>a.id.localeCompare(b.id));
    const digest=sha256(body);
    if(hashes.has(digest)) duplicates.push([hashes.get(digest),m.id]);
    else hashes.set(digest,m.id);
    const {id,name,description,language,category,origin,license,reviewStatus,sourceUrl,author,sourceCommit,attribution}=m;
    skills.push({id,name,description,language,category,origin,license,reviewStatus,sourceUrl,author,sourceCommit,attribution,path,sha256:digest,resources,...(m.modificationNotes?{modificationNotes:m.modificationNotes}:{})});
  }
  skills.sort((a,b)=>a.id.localeCompare(b.id));
  return {catalog:{schemaVersion:1,skills},duplicates};
}
