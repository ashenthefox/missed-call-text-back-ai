import {readFileSync,writeFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {buildFastRenderer} from "./fast_renderer_builder.mjs";
const args=process.argv.slice(2);if(args.length!==4)throw Error("Usage: node build_private.mjs BASE.html QA.js CONFIG.json OUTPUT.html");
const [basePath,qaPath,configPath,out]=args;const base=readFileSync(basePath),qa=readFileSync(qaPath);const digest=b=>createHash("sha256").update(b).digest("hex");
if(digest(base)!=="740c4e5e81b95d88f99700619d7d991b5f1ed30f14f05a5e2ec76632389e360f"||digest(qa)!=="a8d27ac8d0d3d371009cd6fe5e3abb6a982f556fcbcd6495a70f81240737db12")throw Error("Pinned verified source/QA bytes mismatch");
const html=buildFastRenderer(base.toString("utf8"),JSON.parse(readFileSync(configPath,"utf8")),qa.toString("utf8").trimEnd());new Function(html.match(/<script id="renderer-core">([\s\S]*?)<\/script>/)[1]);writeFileSync(out,html,{flag:"wx"});console.log(JSON.stringify({status:"STATIC_PRIVATE_TEMPLATE_GENERATED_NOT_RUNTIME_TESTED",sha256:digest(Buffer.from(html)),bytes:Buffer.byteLength(html)}));
