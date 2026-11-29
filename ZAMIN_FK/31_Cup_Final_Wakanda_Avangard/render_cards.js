// node render_cards.js -> assets/lineup_<N>_<CLUB>.png (1080x1920 @2x, 4-3-3 pitch, final squads + guests)
const { chromium } = require("playwright"), fs = require("fs"), H = __dirname;
const T = JSON.parse(fs.readFileSync(H + "/final_teams.json", "utf8"));
const FN = { "PRIME AVANGARD": "lineup_1_PRIME_AVANGARD.png", "WAKANDA TEAM": "lineup_2_WAKANDA_TEAM.png" };
(async () => {
  const b = await chromium.launch({ args: ["--allow-file-access-from-files"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 2 });
  p.on("pageerror", e => console.log("[pageerror]", String(e).slice(0, 300)));
  for (const t of T) {
    const guests = t.guests.map(g => ({ n: g.n, pos: g.spot === "CMC" ? "CM" : g.spot.replace(/\d/, ""), u: g.u }));
    const d = encodeURIComponent(JSON.stringify({ club: t.club, capt: t.capt, xi: t.xi, subs: t.subs, guests }));
    await p.goto("file://" + H + "/final_card.html?d=" + d);
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250);
    await p.screenshot({ path: H + "/assets/" + FN[t.club] });
    console.log(FN[t.club]);
  }
  await b.close();
})();
