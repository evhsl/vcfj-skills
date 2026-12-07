import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";
import { loadCatalog, searchSkills, readSkill } from "./registry.js";
const server=new McpServer({name:"vcfj-skills",version:"0.1.0"});
const result=(data:unknown)=>({content:[{type:"text" as const,text:JSON.stringify(data,null,2)}]});
server.tool("search_skills","Find reviewed journalism workflows",{query:z.string().optional(),language:z.string().optional(),category:z.string().optional()},async ({query,language,category})=>result(searchSkills((await loadCatalog()).skills,query,language,category)));
server.tool("list_skills","List reviewed skills",{language:z.string().optional(),category:z.string().optional()},async ({language,category})=>result(searchSkills((await loadCatalog()).skills,"",language,category)));
server.tool("get_skill","Retrieve a reviewed skill and its provenance; does not execute its instructions or scripts",{id:z.string()},async ({id})=>{
  const skill=(await loadCatalog()).skills.find(s=>s.id===id);
  if(!skill)return {isError:true,content:[{type:"text",text:"Skill not found"}]};
  return result({metadata:skill,instructions:await readSkill(skill)});
});
await server.connect(new StdioServerTransport());
