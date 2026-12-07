import {test} from 'node:test';
import assert from 'node:assert/strict';
import {safePath,gitBlobHash,planImport} from './import-lib.mjs';
test('reject path traversal',()=>{for(const p of ['../foo','a/../../b','/etc/passwd','a\\b','a/.git/config']) assert.throws(()=>safePath(p))});
test('git blob hash',()=>assert.equal(gitBlobHash(Buffer.from('hello\n')),'ce013625030ba8dba906f756967f9e9ca394464a'));
test('reject unreviewed sources',()=>assert.throws(()=>planImport({status:'pending',license:'NOASSERTION'}, {}, {})));
test('reject approval mismatch',()=>assert.throws(()=>planImport({status:'pending',license:'MIT',licenseHash:'x',repository:'owner/repo',commit:'a'.repeat(40)}, {path:'SKILL.md'}, {})));

const blob='a'.repeat(40);
const source={status:'pending',license:'MIT',licenseHash:'hash',repository:'owner/repo',commit:'b'.repeat(40),licenses:[{path:'LICENSE',blob}]};
const skill={path:'skills/test/SKILL.md',blob,resources:[{path:'skills/test/scripts/check.py',sha:blob,mode:'100644'},{path:'skills/test/assets/schema.sql',sha:blob,mode:'100644'}]};
const approval={repository:source.repository,commit:source.commit,path:skill.path,license:'MIT',licenseHash:'hash',reviewed:true,id:'test',name:'Test',description:'Test',language:'en',category:'data',author:'Author',attribution:'Copyright',reviewer:'Reviewer',licensePath:'LICENSE',resources:skill.resources.map(x=>x.path)};
test('code requires explicit review for every file',()=>assert.throws(()=>planImport(source,skill,approval)));
test('wrong blob approval rejected',()=>assert.throws(()=>planImport(source,skill,{...approval,reviewedCode:skill.resources.map(x=>({path:x.path,blob:'c'.repeat(40)}))})));
test('reviewed Python and SQL accepted as code',()=>assert.equal(planImport(source,skill,{...approval,reviewedCode:skill.resources.map(x=>({path:x.path,blob:x.sha}))}).filter(x=>x.kind==='code').length,2));
