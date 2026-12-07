import { readFile, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';
import { buildCatalog } from './catalog-lib.mjs';
const root=fileURLToPath(new URL('../',import.meta.url));
const {catalog,duplicates}=await buildCatalog(root);
if(duplicates.length) throw Error('Exact duplicate skills: '+JSON.stringify(duplicates));
const target=resolve(root,'registry/catalog.json');
const output=JSON.stringify(catalog,null,2)+'\n';
if(process.argv.includes('--check')){
  if(await readFile(target,'utf8')!==output) throw Error('Catalog stale: run npm run catalog');
}else await writeFile(target,output);
console.log(catalog.skills.length+' approved skills');
