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
assert.equal(page.match(/<td><select /g).length, 50);
assert.equal(page.match(/id="recipient"/g).length, 1);
const draft = runInNewContext("(" + logic.slice(logic.indexOf("function draft"), logic.indexOf("let current;")) + ")");
const items=data[0].items;
for(let n=0; n<5**5; n++) {
  const values=items.map((_,i)=>Math.floor(n/5**i)%5);
  const msg=draft(items,values);
  assert.equal(Boolean(msg),values.some(v=>![1,4].includes(v)));
  items.forEach((item,i)=>assert.equal(msg.includes(item),![1,4].includes(values[i])));
  assert(!msg.includes("undefined"));
}
assert(draft(items,[1,1,1,2,1]).includes("стоит отдельно"));
assert(draft(items,[1,1,1,3,1]).includes("Кто возьмёт"));
assert(!draft(items,[0,1,2,3,4]).includes("Не нужно"));
console.log("Проверены 25 сочетаний, 5 видео, 50 полей и 3125 вариантов сообщения.");
assert.equal((draft(items,[0,0,0,0,0]).match(/В каких строках/g)||[]).length,1);
assert.equal((draft(items,[0,0,0,0,0]).match(/\n• /g)||[]).length,5);
