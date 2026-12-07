import { test } from "node:test";
import assert from "node:assert/strict";
import { parseCatalog,searchSkills } from "./registry.js";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import { fileURLToPath } from "node:url";
const skill={id:"test-skill",name:"Evidence review",description:"Review source evidence",language:"en",category:"investigation",origin:"original",license:"MIT",path:"skills/original/test-skill/SKILL.md",reviewStatus:"approved"};
test("empty catalog accepted",()=>assert.equal(parseCatalog({schemaVersion:1,skills:[]}).skills.length,0));
test("search filters",()=>{const {skills}=parseCatalog({schemaVersion:1,skills:[skill]});assert.equal(searchSkills(skills,"evidence","en").length,1);assert.equal(searchSkills(skills,"evidence","fr").length,0)});
test("duplicates rejected",()=>assert.throws(()=>parseCatalog({schemaVersion:1,skills:[skill,skill]})));
test("unreviewed or uncredited imports rejected",()=>{assert.throws(()=>parseCatalog({schemaVersion:1,skills:[{...skill,reviewStatus:"pending"}]}));assert.throws(()=>parseCatalog({schemaVersion:1,skills:[{...skill,origin:"imported"}]}))});

test("stdio client reads a reviewed skill and its supporting resources", {timeout: 15_000}, async () => {
  const client = new Client({name: "vcfj-integration-test", version: "1.0.0"});
  const transport = new StdioClientTransport({
    command: process.execPath,
    args: [fileURLToPath(new URL("./server.js", import.meta.url))],
  });
  const id = "immobilier-dvf";
  const code = "scripts/agreger_dvf.py";
  const example = "examples/meudon-2025.md";

  async function lire(name: string, args: Record<string, string>) {
    const response = await client.callTool({name, arguments: args});
    assert.notEqual(response.isError, true);
    assert.ok(Array.isArray(response.content));
    assert.equal(response.content[0]?.type, "text");
    return JSON.parse(response.content[0].text);
  }

  try {
    await client.connect(transport);
    const results = await lire("search_skills", {query: id, language: "fr"});
    assert.ok(results.some((entry: {id: string}) => entry.id === id));
    const skill = await lire("get_skill", {id});
    assert.equal(skill.metadata.id, id);
    assert.match(skill.instructions, /^---\nname: immobilier-dvf\n/);

    const files = await lire("list_skill_resources", {id});
    assert.ok(files.some((entry: {id: string, kind: string}) => entry.id === code && entry.kind === "code"));
    const script = await lire("get_skill_resource", {id, resource_id: code});
    assert.match(script.content, /def agreger\(/);
    assert.match(script.execution, /^not executed/);

    const reference = await lire("get_skill_resource", {id, resource_id: example});
    assert.match(reference.content, /^# Meudon en 2025/);
    const missing = await client.callTool({
      name: "get_skill_resource",
      arguments: {id, resource_id: "resource-absente.md"},
    });
    assert.equal(missing.isError, true);
  } finally {
    await client.close();
  }
});
