import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, mkdir, writeFile, rm, symlink } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { auditLibrary, similarity } from './audit-lib.mjs';
async function fixture(t){
 const root=await mkdtemp(join(tmpdir(),'vcfj-audit-'));t.after(()=>rm(root,{recursive:true,force:true}));
 await mkdir(join(root,'skills'));
 return root;
}
async function skill(root,id,extra={},content='# Skill\nUse verified facts.'){
 const dir=join(root,'skills',id);await mkdir(dir);
 await writeFile(join(dir,'metadata.json'),JSON.stringify({id,name:id,description:'Test skill',language:'en',category:'research',origin:'original',license:'MIT',reviewStatus:'pending',...extra}));
 await writeFile(join(dir,'SKILL.md'),content);return dir;
}
test('includes pending skills and does not approve them',async t=>{
 const root=await fixture(t);await skill(root,'one');
 const a=await auditLibrary(root);assert.equal(a.summary.skills,1);assert.equal(a.summary.status.pending,1);assert.equal(a.summary.errors,0);
 assert.deepEqual(a,await auditLibrary(root));
});
test('flags duplicate content and absent dependencies',async t=>{
 const root=await fixture(t);await skill(root,'one',{dependencies:['absent']});await skill(root,'two');
 const a=await auditLibrary(root);assert.ok(a.issues.some(x=>x.code==='exact-duplicate'));assert.ok(a.issues.some(x=>x.code==='missing-dependency'));
});
test('rejects invalid metadata and missing imported license',async t=>{
 const root=await fixture(t);await skill(root,'one',{origin:'imported'});
 const a=await auditLibrary(root);assert.ok(a.issues.some(x=>x.code==='metadata-policy'));assert.ok(a.issues.some(x=>x.code==='license-file'));
});
test('detects missing references and execution examples',async t=>{
 const root=await fixture(t);await skill(root,'one',{},'# Test\nSee [guide](references/guide.md)\n```bash\ntrue\n```');
 const a=await auditLibrary(root);assert.ok(a.issues.some(x=>x.code==='missing-reference'));assert.ok(a.issues.some(x=>x.code==='execution'));
});
test('rejects resource traversal and symlinks',async t=>{
 const root=await fixture(t);const dir=await skill(root,'one',{resources:[{path:'../private.txt',kind:'reference'}]});
 await symlink(join(dir,'SKILL.md'),join(dir,'link.md'));
 const a=await auditLibrary(root);assert.ok(a.issues.some(x=>x.code==='resource-integrity'));assert.ok(a.issues.some(x=>x.code==='symlink'));
});
test('similarity uses set intersection over union',()=>{assert.equal(similarity(new Set(['a','b']),new Set(['b','c'])),1/3);assert.equal(similarity(new Set(),new Set()),0);});
