const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

test("会话字段作为纯文本显示", async () => {
  const page = fs.readFileSync("src/web/index.html", "utf8");
  const script = page.split("<script>")[1].split("</script>")[0];
  new vm.Script(script);
  const fields = {};
  const element = () => ({
    children: [],
    appendChild(child) { this.children.push(child); },
    set innerHTML(value) { assert.equal(value, ""); }
  });
  const $ = id => fields[id] ??= element();
  const text = '<b title="test">sample</b>';
  const sessions = [
    { host: text, port: 80, error: text, proto: text },
    { mode: "direct", note: text },
    { closed: true }
  ];
  const render = script.slice(script.indexOf("let capInflight"), script.indexOf("function parseUpstream"));
  await vm.runInNewContext(render + "\nrenderCapture()", {
    $, document: { createElement: element }, api: async () => ({ sessions })
  });
  const [closed, direct, error] = $("capList").children;
  assert.equal(closed.children[4].textContent, "完成");
  assert.equal(direct.children[4].title, text);
  assert.equal(error.children[1].textContent, text + ":80");
  assert.equal(error.children[2].textContent, text);
  assert.equal(error.children[4].textContent, text);
});
