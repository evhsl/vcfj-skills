import { readFile, realpath } from "node:fs/promises";
import { resolve, relative, isAbsolute, sep } from "node:path";
import { createHash } from "node:crypto";
import { dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { z } from "zod";

export const root = fileURLToPath(new URL("../", import.meta.url));
const resourceSchema=z.object({id:z.string().min(1),path:z.string(),kind:z.enum(["code","reference"]),sha256:z.string().regex(/^[a-f0-9]{64}$/),size:z.number().int().positive().max(256000)});
const skillSchema = z.object({
  id: z.string().regex(/^[a-z0-9][a-z0-9-]*$/),
  name: z.string(), description: z.string(), language: z.string(),
  category: z.string(), origin: z.enum(["original","imported","adapted"]),
  license: z.string().min(1), path: z.string(),
  reviewStatus: z.literal("approved"),
  sourceUrl: z.string().url().optional(), author: z.string().optional(),
  sourceCommit: z.string().regex(/^[a-f0-9]{40}$/).optional(),
  attribution: z.string().optional(),
  modificationNotes:z.string().optional(),
  sha256: z.string().regex(/^[a-f0-9]{64}$/).optional(),
  resources:z.array(resourceSchema).default([])
}).superRefine((s, ctx) => {
  if(s.origin !== "original" && (!s.sourceUrl || !s.author || !s.sourceCommit || !s.attribution))
    ctx.addIssue({code:"custom",message:"External skills require complete provenance"});
});
export type Skill = z.infer<typeof skillSchema>;
const catalogSchema = z.object({schemaVersion:z.literal(1),skills:z.array(skillSchema)});
export function parseCatalog(raw: unknown) {
  const catalog=catalogSchema.parse(raw);
  if(new Set(catalog.skills.map(s=>s.id)).size!==catalog.skills.length) throw Error("Duplicate skill IDs");
  return catalog;
}
export async function loadCatalog(){
  return parseCatalog(JSON.parse(await readFile(resolve(root,"registry/catalog.json"),"utf8")));
}
export function searchSkills(skills:Skill[],query="",language?:string,category?:string){
  const words=query.toLowerCase().trim().split(/\s+/).filter(Boolean);
  return skills.filter(s=>(!language||s.language===language)&&(!category||s.category===category)&&words.every(w=>[s.id,s.name,s.description,s.category].join(" ").toLowerCase().includes(w)));
}
export async function readSkill(skill:Skill){
  const base=await realpath(resolve(root,"skills"));
  const file=await realpath(resolve(root,skill.path));
  const rel=relative(base,file);
  if(!rel||isAbsolute(rel)||rel===".."||rel.startsWith(".."+sep)||!rel.endsWith(sep+"SKILL.md")) throw Error("Invalid skill path");
  const bytes=await readFile(file);
  if(bytes.length>256000 || (skill.sha256 && createHash("sha256").update(bytes).digest("hex")!==skill.sha256)) throw Error("Skill integrity failure");
  return new TextDecoder("utf-8",{fatal:true}).decode(bytes);
}

export async function readResource(skill:Skill,id:string){
  const entry=skill.resources.find(r=>r.id===id);
  if(!entry) throw Error("Resource not found");
  await readSkill(skill);
  const base=dirname(await realpath(resolve(root,skill.path)));
  const file=await realpath(resolve(root,entry.path));
  const rel=relative(base,file);
  if(!rel||isAbsolute(rel)||rel===".."||rel.startsWith(".."+sep)||rel.split(sep).join("/")!==entry.id) throw Error("Invalid resource path");
  const bytes=await readFile(file);
  if(bytes.length!==entry.size||bytes.length>256000||createHash("sha256").update(bytes).digest("hex")!==entry.sha256) throw Error("Resource integrity failure");
  return {metadata:entry,provenance:{author:skill.author,license:skill.license,sourceUrl:skill.sourceUrl,sourceCommit:skill.sourceCommit,attribution:skill.attribution,modificationNotes:skill.modificationNotes},content:new TextDecoder("utf-8",{fatal:true}).decode(bytes),execution:"not executed; code requires local review and authorization"};
}
