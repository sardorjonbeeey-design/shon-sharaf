const { chromium } = require("playwright"), fs = require("fs");
(async () => {
  const b = await chromium.launch({ args: ["--allow-file-access-from-files"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.addInitScript(([w]) => { window.W = JSON.parse(w); }, [fs.readFileSync(__dirname + "/build/words.json", "utf8")]);
  await p.goto("file://" + __dirname + "/film.html"); await p.evaluate(() => window.ready());
  await p.evaluate(() => { window.renderAt(20.2); ["ph", "sub", "q"].forEach(i => document.getElementById(i).style.display = "none"); });
  await p.screenshot({ path: __dirname + "/assets/cover_bg.jpg", type: "jpeg", quality: 92 }); await b.close();
})();
