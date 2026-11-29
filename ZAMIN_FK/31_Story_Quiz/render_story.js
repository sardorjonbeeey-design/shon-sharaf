const { chromium } = require("playwright"), path = require("path");
(async () => {
  const b = await chromium.launch({ args: ["--allow-file-access-from-files"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  for (let i = 0; i < 5; i++) {
    await p.goto("file://" + path.join(__dirname, "story.html") + "?i=" + i);
    await p.waitForFunction(() => document.title === "ready");
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250);
    await p.screenshot({ path: path.join(__dirname, "exports", `quiz_${i + 1}.png`) });
  }
  await b.close(); console.log("OK");
})();
