import { createHash } from 'node:crypto';
import { mkdir, writeFile } from 'node:fs/promises';
import { resolve, dirname } from 'node:path';
export const gitBlobHash = bytes => createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex');
export function safePath(path){
  if(typeof path!=='string'||!path||path.includes('\\')||path.includes(':')||/[\x00-\x1f]/.test(path)||path.split('/').some(p=>!p||p==='.'||p==='..'||p.toLowerCase()==='.git')) throw Error('Unsafe path');
  return path;
}
export function planImport(source, skill, approval){
  if(source.status!=='pending'||!['MIT','Unlicense'].includes(source.license)||!source.licenseHash) throw Error('License requires manual review');
  if(!/^[a-f0-9]{40}$/.test(source.commit)||! /^[\w.-]+\/[\w.-]+$/.test(source.repository)) throw Error('Invalid source');
  if(approval.repository!==source.repository||approval.commit!==source.commit||approval.path!==skill.path||approval.licenseHash!==source.licenseHash||approval.license!==source.license||approval.reviewed!==true) throw Error('Approval does not match pinned source');
  if(!/^[a-z0-9][a-z0-9-]*$/.test(approval.id)) throw Error('Invalid ID');
  for(const key of ['name','description','language','category','author','attribution','reviewer','licensePath']) if(typeof approval[key]!=='string'||!approval[key].trim()) throw Error('Missing '+key);
  if(!Array.isArray(approval.resources)||new Set(approval.resources).size!==approval.resources.length) throw Error('Invalid resource list');
  safePath(skill.path);
  const dir=skill.path.slice(0,skill.path.lastIndexOf('/')+1);
  const files=[{path:skill.path,blob:skill.blob,size:skill.size,local:'SKILL.md'}];
  for(const path of approval.resources){
    safePath(path);
    const f=skill.resources.find(r=>r.path===path);
    if(!f||!path.startsWith(dir)||!['100644','100755'].includes(f.mode)) throw Error('Unlisted resource');
    const local=safePath(path.slice(dir.length));
    if(!/\.(md|txt|json|csv|yaml|yml|py|sql)$/i.test(local)||['metadata.json','skill.md','license'].includes(local.toLowerCase())) throw Error('Resource type or name not allowed');
    const executable=/\.(py|sql)$/i.test(local);
    if(executable && (!Array.isArray(approval.reviewedCode)||!approval.reviewedCode.some(x=>x.path===path&&x.blob===f.sha))) throw Error('Code requires explicit blob-specific approval');
    files.push({...f,blob:f.sha,local,kind:executable?'code':'reference'});
  }
  const license=source.licenses.find(l=>l.path===approval.licensePath);
  if(!license) throw Error('License not inventoried');
  safePath(license.path);
  files.push({...license,local:'LICENSE'});
  if(new Set(files.map(f=>f.local.toLowerCase())).size!==files.length) throw Error('Duplicate output path');
  for(const f of files) if(!/^[a-f0-9]{40}$/.test(f.blob)) throw Error('Invalid blob');
  return files;
}
export async function materialize(source,skill,approval,output,fetchBlob){
  const files=planImport(source,skill,approval);
  const decoded=[];
  let total=0;
  for(const f of files){
    const bytes=await fetchBlob(source.repository,f.blob);
    if(!Buffer.isBuffer(bytes)||bytes.length>256000||gitBlobHash(bytes)!==f.blob) throw Error('Blob integrity or size failure');
    total+=bytes.length;
    if(total>2000000) throw Error('Import exceeds size limit');
    const text=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(bytes);
    if(text.includes('\0')||!text.trim()||text.startsWith('version https://git-lfs.github.com/spec/v1')) throw Error('Invalid text resource');
    if(f.local==='LICENSE'&&createHash('sha256').update(text).digest('hex')!==source.licenseHash) throw Error('License hash mismatch');
    decoded.push({local:f.local,text});
  }
  const target=resolve(output,approval.id);
  await mkdir(target,{recursive:false});
  for(const f of decoded){
    const path=resolve(target,f.local);
    await mkdir(dirname(path),{recursive:true});
    await writeFile(path,f.text,{flag:'wx'});
  }
  const {id,name,description,language,category,author,attribution,reviewer}=approval;
  const metadata={id,name,description,language,category,author,attribution,reviewer,origin:'imported',license:source.license,sourceUrl:'https://github.com/'+source.repository+'/blob/'+source.commit+'/'+skill.path.split('/').map(encodeURIComponent).join('/'),sourceCommit:source.commit,reviewStatus:'pending',resources:files.filter(f=>!['SKILL.md','LICENSE'].includes(f.local)).map(f=>({path:f.local,blob:f.blob,kind:f.kind,reviewed:true}))};
  await writeFile(resolve(target,'metadata.json'),JSON.stringify(metadata,null,2)+'\n',{flag:'wx'});
  return target;
}
