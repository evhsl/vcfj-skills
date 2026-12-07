import { readdir, readFile, lstat } from 'node:fs/promises';
import { resolve, dirname, relative, sep } from 'node:path';
import { createHash } from 'node:crypto';
import { validateMetadata } from './catalog-lib.mjs';
import { safePath, gitBlobHash } from './import-lib.mjs';

const digest = value => createHash('sha256').update(value).digest('hex');
const sort = (a,b) => a.localeCompare(b,'en');
const MAX = 256000;
const normal = s => s.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
const body = s => s.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n/,'');
const shingles = s => {
  const words=normal(body(s)).split(' ').filter(Boolean), result=new Set();
  for(let i=0;i+4<words.length;i++) result.add(words.slice(i,i+5).join(' '));
  return result;
};
export function similarity(a,b){
  if(!a.size||!b.size) return 0;
  let common=0;
  for(const item of a) if(b.has(item)) common++;
  return common/(a.size+b.size-common);
}
async function inspectFile(base, rel){
  const clean=safePath(rel);
  let current=base;
  const parts=clean.split('/');
  for(const [i,part] of parts.entries()){
    current=resolve(current,part);
    const st=await lstat(current);
    if(st.isSymbolicLink()) throw Error('symlink');
    if(i===parts.length-1){
      if(!st.isFile()||st.size===0||st.size>MAX) throw Error('invalid file type or size');
    }else if(!st.isDirectory()) throw Error('invalid parent');
  }
  const bytes=await readFile(current);
  const text=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(bytes);
  if(text.includes('\0')||text.startsWith('version https://git-lfs.github.com/spec/v1')) throw Error('invalid text content');
  return {bytes,text};
}
const patterns=[
  ['external-transfer','Review external uploads or publication',/\b(upload|send|publish|archive)\b.{0,60}\b(cloud|third.party|public|external|automatically)\b/i],
  ['secret-handling','Review handling of credentials',/\b(api[_ -]?key|password|access[_ -]?token|secret)\b/i],
  ['legal-claims','Review jurisdiction and currency of legal claims',/\b(statutor\w*|GDPR|FOIA|defamation|copyright|legal compliance)\b/i],
  ['execution','Review executable examples and side effects',/^```(?:bash|sh|shell|python|javascript|sql|powershell|js|ts)\b/im],
  ['overconfidence','Review claims of certainty or guarantees',/\b(guarantee[sd]?|100% accurate|zero.error|always correct|fully verified)\b/i]
];
export async function auditLibrary(root){
  const base=resolve(root,'skills'), issues=[], records=[], fingerprints=new Map();
  const add=(id,code,severity,detail)=>issues.push({id,code,severity,detail});
  const baseStat=await lstat(base);
  if(!baseStat.isDirectory()||baseStat.isSymbolicLink()) throw Error('Invalid skills root');
  async function walk(dir){
    const entries=(await readdir(dir,{withFileTypes:true})).sort((a,b)=>sort(a.name,b.name));
    const rel=relative(base,dir).split(sep).join('/');
    const hasMeta=entries.some(e=>e.name==='metadata.json');
    if(entries.some(e=>e.name==='SKILL.md')&&!hasMeta) add(rel,'missing-metadata','error','SKILL.md has no metadata.json');
    if(hasMeta){
      let m;
      try{m=JSON.parse((await inspectFile(dir,'metadata.json')).text)}catch(e){add(rel,'invalid-metadata','error',String(e.message));}
      if(m&&typeof m==='object'){
        const id=typeof m.id==='string'?m.id:rel;
        const record={id,path:'skills/'+rel,status:m.reviewStatus??'unknown',origin:m.origin??'unknown',license:m.license??'unknown',resources:0};
        records.push(record);
        try{validateMetadata({...m,reviewStatus:'approved'});}catch(e){add(id,'metadata-policy','error',e.message);}
        if(!['approved','pending','rejected'].includes(m.reviewStatus)) add(id,'unknown-status','error','Unexpected review status');
        if(m.origin!=='original'){
          try{
            const lic=await inspectFile(dir,'LICENSE');
            record.licenseSha256=digest(lic.bytes);
            if(m.license==='MIT'&&!/permission is hereby granted/i.test(lic.text)) add(id,'license-text','error','MIT permission notice missing');
            if(m.license==='Unlicense'&&!/public domain/i.test(lic.text)) add(id,'license-text','error','Unlicense public domain notice missing');
          }catch(e){add(id,'license-file','error',e.message);}
          add(id,'rights-review','review','Confirm exact upstream files, nested notices and creator credits; local text alone does not establish rights.');
        }
        try{
          const skill=await inspectFile(dir,'SKILL.md');
          record.sha256=digest(skill.bytes);
          fingerprints.set(record,{exact:record.sha256,normalized:digest(normal(body(skill.text))),grams:shingles(skill.text)});
          for(const [code,detail,regex] of patterns) if(regex.test(skill.text)) add(id,code,'review',detail);
          const refs=[...skill.text.matchAll(/\]\(((?:\.\/)?(?:references?|templates|assets|scripts)\/[a-zA-Z0-9_./-]+)\)/g),...skill.text.matchAll(/`((?:references?|templates|assets|scripts)\/[a-zA-Z0-9_./-]+\.[a-zA-Z0-9]+)`/g)].map(x=>x[1].replace(/^\.\//,''));
          for(const ref of [...new Set(refs)].sort(sort)){
            try{await inspectFile(dir,ref);}catch{add(id,'missing-reference','review',ref);}
          }
        }catch(e){add(id,'skill-file','error',e.message);}
        const seen=new Set();
        if(m.resources!==undefined&&!Array.isArray(m.resources)) add(id,'resources-format','error','Expected array');
        for(const entry of Array.isArray(m.resources)?m.resources:[]){
          try{
            const path=safePath(entry.path), key=path.toLowerCase();
            if(seen.has(key)||['skill.md','metadata.json','license'].includes(key)) throw Error('duplicate or reserved resource');
            seen.add(key);
            const resource=await inspectFile(dir,path);
            if(!/\.(md|txt|json|csv|yaml|yml|py|sql)$/i.test(path)) throw Error('unsupported extension');
            if(entry.kind!==(/\.(py|sql)$/i.test(path)?'code':'reference')) throw Error('incorrect resource kind');
            if(m.origin==='imported'&&gitBlobHash(resource.bytes)!==entry.blob) throw Error('upstream blob mismatch');
            if(entry.reviewed!==true) add(id,'resource-review','review',path);
            record.resources++;
          }catch(e){add(id,'resource-integrity','error',String(entry?.path??'unknown')+': '+e.message);}
        }
        record.dependencies=Array.isArray(m.dependencies)?m.dependencies:[];
      }
    }
    for(const entry of entries){
      if(entry.isSymbolicLink()) add(rel,'symlink','error',entry.name);
      else if(entry.isDirectory()) await walk(resolve(dir,entry.name));
    }
  }
  await walk(base);
  const ids=new Map();
  for(const rec of records){
    if(ids.has(rec.id)) add(rec.id,'duplicate-id','error',rec.path+' and '+ids.get(rec.id));
    else ids.set(rec.id,rec.path);
  }
  for(const rec of records) for(const dep of rec.dependencies){
    if(!ids.has(dep)) add(rec.id,'missing-dependency','review',String(dep));
    else if(records.find(r=>r.id===dep)?.status!=='approved') add(rec.id,'pending-dependency','review',String(dep));
  }
  const pairs=[...fingerprints.entries()];
  for(let i=0;i<pairs.length;i++) for(let j=i+1;j<pairs.length;j++){
    const [a,x]=pairs[i],[b,y]=pairs[j];
    if(x.exact===y.exact) add(a.id,'exact-duplicate','review',b.id);
    else if(x.normalized===y.normalized) add(a.id,'normalized-duplicate','review',b.id);
    else {const score=similarity(x.grams,y.grams);if(score>=0.65) add(a.id,'possible-duplicate','review',b.id+' ('+score.toFixed(3)+')');}
  }
  records.sort((a,b)=>sort(a.id,b.id)||sort(a.path,b.path));
  issues.sort((a,b)=>sort(a.id,b.id)||sort(a.code,b.code)||sort(a.detail,b.detail));
  const counts={};
  for(const r of records) counts[r.status]=(counts[r.status]??0)+1;
  return {schemaVersion:1,summary:{skills:records.length,status:counts,resources:records.reduce((n,r)=>n+r.resources,0),errors:issues.filter(i=>i.severity==='error').length,reviewFlags:issues.filter(i=>i.severity==='review').length},records,issues};
}
