// node render_cards.js post.json outPrefix -> exports/<prefix>_1.jpg ... (1080x1350 carousel)
const { chromium } = require("playwright"), path = require("path"), fs = require("fs");
(async () => {
  const D = JSON.parse(fs.readFileSync(process.argv[2])), pre = process.argv[3];
  const b = await chromium.launch({ args: ["--allow-file-access-from-files"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  for (let i = 0; i < D.slides.length; i++) {
    await p.addInitScript(d => { window.POST = d; }, D);
    await p.goto("file://" + path.join(__dirname, "card.html") + "?i=" + i);
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
    await p.screenshot({ path: path.join(__dirname, "exports", `${pre}_${i + 1}.jpg`), type: "jpeg", quality: 90 });
  }
  await b.close(); console.log("OK");
})();
