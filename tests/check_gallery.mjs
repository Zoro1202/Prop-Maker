// Optional gallery checks. Run with Node.js 22.7+ from any working directory.
import assert from "node:assert/strict";
import {readFileSync, readdirSync} from "node:fs";
import {strings} from "../docs/translations.js";

const read = path => readFileSync(new URL("../" + path, import.meta.url), "utf8");
const files = dir => readdirSync(new URL("../docs/" + dir, import.meta.url));
const html = read("docs/index.html");
const keys = Object.keys(strings.en).sort();
const ids = Object.keys(strings.en.models).sort();

assert.deepEqual(Object.keys(strings).sort(), ["en", "es", "ja", "ko", "zh-CN"]);
for (const [,key] of html.matchAll(/data-(?:text|label)="([^"]+)"/g)) {
  assert(keys.includes(key), "Unknown interface string " + key);
}
for (const [locale, text] of Object.entries(strings)) {
  assert(html.includes('value="' + locale + '"'));
  assert.deepEqual(Object.keys(text).sort(), keys, locale);
  assert.deepEqual(Object.keys(text.models).sort(), ids, locale);
  const readme = read(locale === "en" ? "README.md" : "README." + locale + ".md");
  for (const id of ids) {
    const {name, short, prompt} = text.models[id];
    assert(name && short && prompt, locale + " / " + id);
    if (id === "BoxerSix" || id === "TypeCart") assert(readme.includes(prompt), locale + " / " + id);
  }
}
assert.deepEqual(files("meshes").sort(), ids.map(id => id + ".json"));
for (const dir of ["renders", "thumbs"]) {
  assert.deepEqual(files(dir).sort(), ids.map(id => id + ".webp"));
}
console.log(ids.length + " models and " + Object.keys(strings).length + " gallery languages verified.");
