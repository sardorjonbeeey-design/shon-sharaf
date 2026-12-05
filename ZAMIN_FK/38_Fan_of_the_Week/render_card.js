const { chromium } = require("playwright"), path = require("path");
(async () => {
  const b = await chromium.launch({ args: ["--allow-file-access-from-files"] });
  for (const [q, w, h, out] of [["", 1080, 1350, "card_post.png"], ["?story", 1080, 1920, "card_story.png"]]) {
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    await p.goto("file://" + path.join(__dirname, "card.html") + q);
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
    await p.screenshot({ path: path.join(__dirname, "exports", out) }); await p.close();
  }
  await b.close(); console.log("OK cards");
})();
