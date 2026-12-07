import { test } from 'node:test';
import assert from 'node:assert/strict';
import { validateMetadata,safeRelative,sha256 } from './catalog-lib.mjs';
const valid={id:'test',name:'Test',description:'Workflow',language:'en',category:'data',origin:'original',license:'MIT',reviewStatus:'approved'};
test('approved metadata',()=>assert.equal(validateMetadata(valid).id,'test'));
test('pending cannot enter catalog',()=>assert.throws(()=>validateMetadata({...valid,reviewStatus:'pending'})));
test('external provenance required',()=>assert.throws(()=>validateMetadata({...valid,origin:'imported'})));
test('path escape denied',()=>assert.throws(()=>safeRelative('/skills','/private/secret')));
test('hash deterministic',()=>assert.equal(sha256('abc'),'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'));

const external={...valid,origin:'imported',author:'Original creator',attribution:'Copyright Original creator',sourceCommit:'a'.repeat(40),sourceUrl:'https://github.com/owner/repo/blob/'+'a'.repeat(40)+'/SKILL.md'};
test('MIT pinned import accepted',()=>assert.equal(validateMetadata(external).author,'Original creator'));
test('unknown or restricted license denied',()=>assert.throws(()=>validateMetadata({...external,license:'CC-BY-NC-4.0'})));
test('unpinned attribution link denied',()=>assert.throws(()=>validateMetadata({...external,sourceUrl:'https://github.com/owner/repo/blob/main/SKILL.md'})));
test('adaptations require change notes',()=>assert.throws(()=>validateMetadata({...external,origin:'adapted'})));
