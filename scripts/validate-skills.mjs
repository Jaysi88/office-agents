#!/usr/bin/env node
/**
 * Validates skills/<name>/SKILL.md frontmatter and the headings this pack uses.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const skillsDir = path.join(root, "skills");
const headings = [
  "## Free and paid",
  "## When to use",
  "## Inputs",
  "## Outputs",
  "## Steps",
  "## Edge cases",
  "## Example prompt",
  "## Sample files",
  "## Stop rule",
  "## Check your work",
  "## Install",
];

function parseFrontmatter(text) {
  if (!text.startsWith("---\n") && !text.startsWith("---\r\n")) {
    return null;
  }
  const end = text.indexOf("\n---", 3);
  if (end === -1) return null;
  const block = text.slice(4, end).replace(/\r/g, "");
  const out = {};
  let key = null;
  let buf = [];
  for (const line of block.split("\n")) {
    const match = line.match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
    if (match) {
      if (key) out[key] = buf.join("\n").trim().replace(/^['"]|['"]$/g, "");
      key = match[1];
      const rest = match[2];
      buf = rest === ">" || rest === ">-" ? [] : [rest];
    } else if (key) {
      buf.push(line.replace(/^\s+/, ""));
    }
  }
  if (key) {
    let value = buf.join("\n").trim();
    if (value.startsWith(">-")) value = value.slice(2).trim();
    if (value.startsWith(">")) value = value.slice(1).trim();
    out[key] = value.replace(/^['"]|['"]$/g, "");
  }
  return out;
}

const names = fs
  .readdirSync(skillsDir, { withFileTypes: true })
  .filter((entry) => entry.isDirectory())
  .map((entry) => entry.name)
  .sort();

if (names.length === 0) {
  console.error("No skills found under skills/");
  process.exit(1);
}

let failed = 0;
for (const name of names) {
  const skillPath = path.join(skillsDir, name, "SKILL.md");
  if (!fs.existsSync(skillPath)) {
    console.error(`FAIL ${name}: missing SKILL.md`);
    failed++;
    continue;
  }
  const text = fs.readFileSync(skillPath, "utf8");
  const frontmatter = parseFrontmatter(text);
  if (!frontmatter) {
    console.error(`FAIL ${name}: missing YAML frontmatter`);
    failed++;
    continue;
  }
  if (frontmatter.name !== name || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(frontmatter.name || "")) {
    console.error(`FAIL ${name}: name "${frontmatter.name}" does not match the folder`);
    failed++;
    continue;
  }
  if (!frontmatter.description || frontmatter.description.length < 20 || frontmatter.description.length > 1024) {
    console.error(`FAIL ${name}: description missing or outside 20–1024 characters`);
    failed++;
    continue;
  }
  const missing = headings.filter((heading) => !text.includes(heading));
  if (missing.length) {
    console.error(`FAIL ${name}: missing headings: ${missing.join(", ")}`);
    failed++;
    continue;
  }
  console.log(`OK   ${name}`);
}

if (failed) {
  console.error(`\n${failed} skill(s) failed`);
  process.exit(1);
}

console.log(`\n${names.length} skill(s) valid`);
