import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { Script, runInNewContext } from "node:vm";

const data = JSON.parse(readFileSync(new URL("./examples.json", import.meta.url), "utf8"));
const page = readFileSync(new URL("./index.html", import.meta.url), "utf8");
const logic = page.split("<script>")[1].split("</script>")[0];
new Script(logic);
const compare = runInNewContext("(" + logic.slice(logic.indexOf("function question"), logic.indexOf("function update")) + ")");
const labels = ["question", "match", "extra", "extra", "skip"];
for (let a = 0; a < 5; a++) {
  for (let b = 0; b < 5; b++) {
    const [state, text] = compare("Строка", a, b);
    assert.equal(state, a === b ? labels[a] : a === 0 || b === 0 ? "question" : "diff");
    assert.equal(Boolean(text), state !== "match" && state !== "skip");
  }
}
assert.equal(data.length, 5);
for (const project of data) {
  const [minutes, seconds] = project.time.split(":").map(Number);
  assert(page.includes("/video/" + project.slug + "/?t=" + (60 * minutes + seconds)));
  assert.equal(new Set(project.items).size, 5);
}
assert.equal(page.match(/<select /g).length, 50);
console.log("Проверены 25 сочетаний, 5 видео и 50 полей двух смет.");
