import { auditLibrary } from './audit-lib.mjs';
import { mkdir, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
const report=await auditLibrary(process.cwd());
const output=resolve('audit-output');
await mkdir(output,{recursive:true});
await writeFile(resolve(output,'report.json'),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify(report.summary,null,2));
if(process.argv.includes('--strict')&&report.summary.errors) process.exitCode=1;
