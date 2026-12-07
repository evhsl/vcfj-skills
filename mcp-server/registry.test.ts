import { test } from "node:test";
import assert from "node:assert/strict";
import { parseCatalog,searchSkills } from "./registry.js";
const skill={id:"test-skill",name:"Evidence review",description:"Review source evidence",language:"en",category:"investigation",origin:"original",license:"MIT",path:"skills/original/test-skill/SKILL.md",reviewStatus:"approved"};
test("empty catalog accepted",()=>assert.equal(parseCatalog({schemaVersion:1,skills:[]}).skills.length,0));
test("search filters",()=>{const {skills}=parseCatalog({schemaVersion:1,skills:[skill]});assert.equal(searchSkills(skills,"evidence","en").length,1);assert.equal(searchSkills(skills,"evidence","fr").length,0)});
test("duplicates rejected",()=>assert.throws(()=>parseCatalog({schemaVersion:1,skills:[skill,skill]})));
test("unreviewed or uncredited imports rejected",()=>{assert.throws(()=>parseCatalog({schemaVersion:1,skills:[{...skill,reviewStatus:"pending"}]}));assert.throws(()=>parseCatalog({schemaVersion:1,skills:[{...skill,origin:"imported"}]}))});
