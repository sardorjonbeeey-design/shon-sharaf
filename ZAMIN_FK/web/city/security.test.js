const test = require("node:test"), assert = require("node:assert");
const { spawn } = require("node:child_process");

test("malformed initData is refused without crashing the server", async () => {
  const port = 3987;
  const srv = spawn(process.execPath, ["server.js"], { cwd: __dirname, env: { ...process.env, BOT_TOKEN: "1:x", PORT: String(port), TG_API: "http://127.0.0.1:1", DATABASE_URL: "" }, stdio: "ignore" });
  const url = `http://127.0.0.1:${port}`;
  try {
    for (let i = 0; i < 50; i++) { try { await fetch(url + "/healthz"); break; } catch { await new Promise(r => setTimeout(r, 100)); } }
    for (const initData of [[1], { toString: 1 }, "hash=" + "é".repeat(64)]) {
      const r = await fetch(url + "/api/seat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ initData }), signal: AbortSignal.timeout(3000) });
      assert.equal(r.status, 401);
    }
    assert.equal((await fetch(url + "/healthz")).status, 200);
  } finally { srv.kill(); }
});
