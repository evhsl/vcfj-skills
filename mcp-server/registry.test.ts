import { test } from "node:test";
import assert from "node:assert/strict";
import { parseCatalog,searchSkills } from "./registry.js";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import { fileURLToPath } from "node:url";
import { readFile, readdir } from "node:fs/promises";
import { createHash } from "node:crypto";
const skill={id:"test-skill",name:"Evidence review",description:"Review source evidence",language:"en",category:"investigation",origin:"original",license:"MIT",path:"skills/original/test-skill/SKILL.md",reviewStatus:"approved"};
test("empty catalog accepted",()=>assert.equal(parseCatalog({schemaVersion:1,skills:[]}).skills.length,0));
test("search filters",()=>{const {skills}=parseCatalog({schemaVersion:1,skills:[skill]});assert.equal(searchSkills(skills,"evidence","en").length,1);assert.equal(searchSkills(skills,"evidence","fr").length,0)});
test("duplicates rejected",()=>assert.throws(()=>parseCatalog({schemaVersion:1,skills:[skill,skill]})));
test("unreviewed or uncredited imports rejected",()=>{assert.throws(()=>parseCatalog({schemaVersion:1,skills:[{...skill,reviewStatus:"pending"}]}));assert.throws(()=>parseCatalog({schemaVersion:1,skills:[{...skill,origin:"imported"}]}))});

test("stdio client serves every approved original and hides pending originals", {timeout: 15_000}, async () => {
  const client = new Client({name: "vcfj-integration-test", version: "1.0.0"});
  const transport = new StdioClientTransport({
    command: process.execPath,
    args: [fileURLToPath(new URL("./server.js", import.meta.url))],
  });
  const originals = new URL("../skills/original/", import.meta.url);
  const declarations = await Promise.all((await readdir(originals, {withFileTypes: true}))
    .filter(entry => entry.isDirectory())
    .map(async entry => {
      const directory = new URL(entry.name + "/", originals);
      const metadata = JSON.parse(await readFile(new URL("metadata.json", directory), "utf8")) as {
        id: string;
        reviewStatus: string;
        resources?: {path: string; kind: string}[];
      };
      return {directory, ...metadata};
    }));
  const approved = declarations.filter(entry => entry.reviewStatus === "approved");
  assert.ok(approved.length > 0);
  const sha256 = (content: Buffer) => createHash("sha256").update(content).digest("hex");

  async function lire(name: string, args: Record<string, string>) {
    const response = await client.callTool({name, arguments: args});
    assert.notEqual(response.isError, true);
    assert.ok(Array.isArray(response.content));
    assert.equal(response.content[0]?.type, "text");
    return JSON.parse(response.content[0].text);
  }

  try {
    await client.connect(transport);
    const catalog = await lire("list_skills", {});
    const originalIds = catalog.filter((entry: {origin: string}) => entry.origin === "original")
      .map((entry: {id: string}) => entry.id).sort();
    assert.deepEqual(originalIds, approved.map(entry => entry.id).sort());

    const results = await lire("search_skills", {query: "immobilier-dvf", language: "fr"});
    assert.ok(results.some((entry: {id: string}) => entry.id === "immobilier-dvf"));

    for (const {id, directory, resources = []} of approved) {
      const skill = await lire("get_skill", {id});
      const instructions = await readFile(new URL("SKILL.md", directory));
      assert.equal(skill.metadata.id, id);
      assert.equal(skill.metadata.sha256, sha256(instructions));
      assert.equal(skill.instructions, instructions.toString("utf8"));

      const listed = await lire("list_skill_resources", {id});
      assert.deepEqual(
        listed.map((entry: {id: string; kind: string}) => [entry.id, entry.kind]).sort(),
        resources.map(entry => [entry.path, entry.kind]).sort(),
        id,
      );
      for (const resource of resources) {
        const response = await lire("get_skill_resource", {id, resource_id: resource.path});
        const bytes = await readFile(new URL(resource.path, directory));
        assert.equal(response.content, bytes.toString("utf8"), resource.path);
        assert.equal(response.metadata.size, bytes.length, resource.path);
        assert.equal(response.metadata.sha256, sha256(bytes), resource.path);
        if (resource.kind === "code") assert.match(response.execution, /^not executed/);
      }
    }

    for (const {id, resources = []} of declarations.filter(entry => entry.reviewStatus !== "approved")) {
      for (const name of ["get_skill", "list_skill_resources"]) {
        const response = await client.callTool({name, arguments: {id}});
        assert.equal(response.isError, true, id);
      }
      for (const resource of resources) {
        const response = await client.callTool({
          name: "get_skill_resource",
          arguments: {id, resource_id: resource.path},
        });
        assert.equal(response.isError, true, resource.path);
      }
    }
  } finally {
    await client.close();
  }
});
