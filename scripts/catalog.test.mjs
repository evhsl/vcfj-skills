import { test } from 'node:test';
import assert from 'node:assert/strict';
import { validateMetadata,safeRelative,sha256 } from './catalog-lib.mjs';
const valid={id:'test',name:'Test',description:'Workflow',language:'en',category:'data',origin:'original',license:'MIT',reviewStatus:'approved'};
test('approved metadata',()=>assert.equal(validateMetadata(valid).id,'test'));
test('pending cannot enter catalog',()=>assert.throws(()=>validateMetadata({...valid,reviewStatus:'pending'})));
test('external provenance required',()=>assert.throws(()=>validateMetadata({...valid,origin:'imported'})));
test('path escape denied',()=>assert.throws(()=>safeRelative('/skills','/private/secret')));
test('hash deterministic',()=>assert.equal(sha256('abc'),'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'));
