import {test} from 'node:test';
import assert from 'node:assert/strict';
import {safePath,gitBlobHash,planImport} from './import-lib.mjs';
test('reject path traversal',()=>{for(const p of ['../foo','a/../../b','/etc/passwd','a\\b','a/.git/config']) assert.throws(()=>safePath(p))});
test('git blob hash',()=>assert.equal(gitBlobHash(Buffer.from('hello\n')),'ce013625030ba8dba906f756967f9e9ca394464a'));
test('reject unreviewed sources',()=>assert.throws(()=>planImport({status:'pending',license:'NOASSERTION'}, {}, {})));
test('reject approval mismatch',()=>assert.throws(()=>planImport({status:'pending',license:'MIT',licenseHash:'x',repository:'owner/repo',commit:'a'.repeat(40)}, {path:'SKILL.md'}, {})));
