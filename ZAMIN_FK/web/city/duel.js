// ZAMIN FK penalty duels. Server-authoritative: the client only sends the swipe (aim, power, curve);
// accuracy noise, the keeper's dive and the result are decided here. Duels are asynchronous:
//   - friend duel: A invites an online user B. Each shoots 5 penalties whenever they open it; B sees A's results as they play.
//   - bot duel: instant opponent, same rules, smaller XP, a few per day.
// Each round: you shoot, then you keep goal against the opponent's shot. A result appears for whoever acts second.
// XP comes only from here and from referrals: win 30, draw 20, loss 10 (bot: 10/6/3). Capped per day.
const KICKS = 5;
const ONLINE_SEC = 75;                    // seen in the last 75 s = online
const XP = { friend: { win: 30, draw: 20, loss: 10 }, bot: { win: 10, draw: 6, loss: 3 } };
const DAY_XP_CAP = 200, PAIR_DAY_MAX = 3, BOT_DAY_MAX = 5, OPEN_MAX = 6;

const rnd = (a, b) => a + Math.random() * (b - a), clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const gauss = () => (Math.random() + Math.random() + Math.random() - 1.5) / 0.75;
const num = (v, d) => (Number.isFinite(Number(v)) ? Number(v) : d);

// One penalty is two halves. rollKick: the shooter's swipe (aim u,v across the whole goal, power, curve) + accuracy noise
// (harder = less accurate). judge: the defender picked a zone (L/C/R) BEFORE seeing the ball; same zone = save.
function rollKick(inp) {
  const power = clamp(num(inp.power, 0.5), 0, 1), curve = clamp(num(inp.curve, 0), -1, 1);
  const sigma = 0.012 + 0.07 * power * power;
  const u = clamp(num(inp.u, 0.5), -0.5, 1.5) + gauss() * sigma;
  const v = clamp(num(inp.v, 0.3), 0, 1.3) + gauss() * sigma * 0.8;                 // free aim: the whole goal is reachable
  return { u: +u.toFixed(4), v: +v.toFixed(4), power: +power.toFixed(3), curve: +curve.toFixed(3) };
}
function judge(k, zone) {
  const { u, v, power } = k;
  const inX = u >= 0 && u <= 1, inY = v >= 0 && v <= 1;
  const nearPost = ((Math.abs(u) < 0.03 || Math.abs(u - 1) < 0.03) && v < 1.02) || (Math.abs(v - 1) < 0.045 && u > -0.02 && u < 1.02);
  if (nearPost) return "post"; if (!inX || !inY) return "wide";
  const reg = u < 0.35 ? "L" : u > 0.65 ? "R" : "C", topBin = v > 0.74 && (u < 0.22 || u > 0.78);
  return zone === reg && !(topBin && power > 0.55) ? "save" : "goal";               // top corners hit hard cannot be saved
}
const pickZone = () => { const r = Math.random(); return r < 0.4 ? "L" : r < 0.6 ? "C" : "R"; };
const botShot = () => rollKick(Math.random() < 0.12 ? { u: rnd(-0.2, 1.2), v: rnd(0.1, 0.9), power: rnd(0.5, 0.95) } : { u: rnd(0.05, 0.95), v: rnd(0.08, 0.9), power: rnd(0.35, 0.95) });
const goals = arr => (arr || []).filter(k => k.outcome === "goal").length;
const botPlan = () => Array.from({ length: KICKS }, () => ({ zone: pickZone() }));    // the bot keeper's dive per round; its own shot is rolled when you dive

function init({ app, db, auth, bot, club, nickOf }) {
  if (!db || !club || !club.tx) { app.use("/api/duel", (req, res) => res.status(503).json({ error: "duel needs database" })); return {}; }
  const { tx, one, award, tierOf } = club;
  const esc = bot.esc;
  const webapp = () => (bot.WEBAPP_URL || "").replace(/\/$/, "");
  const fail = (status, message, extra) => Object.assign(new Error(message), { status, extra });
  const route = (path, fn) => app.post("/api/duel/" + path, async (req, res) => {
    const user = auth(req, res); if (!user) return;
    try { await club.ready; res.json(await fn(user, req.body || {})); }
    catch (e) { if (e.status) return res.status(e.status).json({ error: e.message, ...(e.extra || {}) }); console.error("duel", e); res.status(500).json({ error: "server" }); }
  });
  const notify = (chat, text, id) => bot.api("sendMessage", { chat_id: String(chat), parse_mode: "HTML", text,
    ...(id && webapp().startsWith("https://") ? { reply_markup: { inline_keyboard: [[{ text: "⚔️ Duelni ochish", web_app: { url: webapp() + "/?duel=" + id } }]] } } : {}) })
    .catch(e => console.error("duel notify", e.message));

  const sideOf = (d, uid) => String(d.a_id) === String(uid) ? "a" : (d.b_id != null && String(d.b_id) === String(uid) ? "b" : null);
  async function dayXp(c, id) {
    return (await one(c, "select coalesce(sum(xp),0)::int as v from xp_log where tg_id = $1 and reason like 'duel%' and at >= (date_trunc('day', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent')", [id])).v;
  }
  function view(d, uid) {
    const me = sideOf(d, uid), opp = me === "a" ? "b" : "a";
    const mine = d[me + "_kicks"], myD = d[me + "_dives"], theirs = d.mode === "bot" ? (d.bot_plan || []) : d[opp + "_kicks"];
    const done = d.status === "done", oc = k => (k && k.outcome) || null;
    return { id: String(d.id), mode: d.mode, status: d.status, me, opp: me === "a" ? (d.mode === "bot" ? "Bot" : d.b_nick) : d.a_nick, oppId: me === "a" ? d.b_id && String(d.b_id) : String(d.a_id),
      meNick: me === "a" ? d.a_nick : d.b_nick, kicks: KICKS, shots: mine.length, dives: myD.length, done: myD.length, myOutcomes: mine.map(oc),   // null = waiting for the defender
      oppOutcomes: theirs.slice(0, done ? KICKS : myD.length).map(oc),                                        // you only see their shots you have defended
      oppDone: d.mode === "bot" ? KICKS : Math.min(d[opp + "_kicks"].length, d[opp + "_dives"].length),
      result: done ? { winner: d.winner === "draw" ? "draw" : (d.winner === me ? "me" : "opp"), me: goals(mine), opp: goals(theirs), xp: me === "a" ? d.a_xp : d.b_xp } : null };
  }
  const complete = d => d.a_kicks.length >= KICKS && d.a_dives.length >= KICKS && (d.mode === "bot" || (d.b_kicks.length >= KICKS && d.b_dives.length >= KICKS));

  async function settle(c, d) {
    const a = goals(d.a_kicks), b = d.mode === "bot" ? goals(d.bot_plan) : goals(d.b_kicks);
    const winner = a > b ? "a" : b > a ? "b" : "draw", tab = XP[d.mode];
    const gain = side => {
      const k = winner === "draw" ? "draw" : winner === side ? "win" : "loss"; return tab[k];
    };
    let ax = gain("a"), bx = d.mode === "bot" ? 0 : gain("b");
    if (d.mode === "friend") {                                    // anti-farming: same pair at most 3 rewarded duels a day
      const pair = (await one(c, `select count(*)::int as n from duels where status = 'done' and mode = 'friend' and done_at >= now() - interval '1 day'
        and ((a_id = $1 and b_id = $2) or (a_id = $2 and b_id = $1)) and (a_xp > 0 or b_xp > 0)`, [d.a_id, d.b_id])).n;
      if (pair >= PAIR_DAY_MAX) { ax = 0; bx = 0; }
    } else {
      const bots = (await one(c, "select count(*)::int as n from duels where mode = 'bot' and status = 'done' and a_id = $1 and done_at >= now() - interval '1 day' and a_xp > 0", [d.a_id])).n;
      if (bots >= BOT_DAY_MAX) ax = 0;
    }
    const cap = async (id, x) => x ? Math.max(0, Math.min(x, DAY_XP_CAP - await dayXp(c, id))) : 0;
    ax = await cap(d.a_id, ax); if (d.b_id) bx = await cap(d.b_id, bx);
    await c.query("update duels set status = 'done', winner = $2, a_xp = $3, b_xp = $4, done_at = now() where id = $1", [d.id, winner, ax, bx]);
    if (ax) await award(c, String(d.a_id), ax, 0, "duel:" + d.id);
    if (bx) await award(c, String(d.b_id), bx, 0, "duel:" + d.id);
    for (const id of [d.a_id, d.b_id]) if (id != null) await club.qualifyReferral(c, String(id));   // a friend's first duel pays the referrer
    return { winner, a, b, ax, bx };
  }

  // ---- presence + inbox (called every ~25 s while the app is open) ----
  route("ping", async (user) => {
    const id = String(user.id); await club.ensureMember(user);
    await db.query("insert into duel_presence (tg_id, last_seen) values ($1, now()) on conflict (tg_id) do update set last_seen = now()", [id]);
    const online = (await db.query(`select m.tg_id::text as id, m.nick, m.xp from duel_presence p join members m on m.tg_id = p.tg_id
      where p.last_seen > now() - ($2 || ' seconds')::interval and p.tg_id <> $1 order by p.last_seen desc limit 40`, [id, String(ONLINE_SEC)])).rows
      .map(r => ({ ...r, tier: tierOf(r.xp).emoji }));
    const open = (await db.query(`select * from duels where status in ('pending','active') and (a_id = $1 or b_id = $1) and mode = 'friend'
      and created_at > now() - interval '24 hours' order by id desc limit 20`, [id])).rows;
    const me = (await db.query("select xp from members where tg_id = $1", [id])).rows[0] || { xp: 0 };
    return { xp: me.xp, tier: tierOf(me.xp), online, inbox: open.map(d => {
      const v = view(d, id); return { ...v, incoming: v.me === "b" && d.status === "pending", yourTurn: v.dives < KICKS };
    }) };
  });

  route("invite", async (user, body) => {
    const to = String(body.to || "");
    if (!/^\d{3,15}$/.test(to) || to === String(user.id)) throw fail(400, "bad target");
    return tx(async c => {
      const id = String(user.id), me = await club.ensureMember(user);
      const them = await one(c, "select tg_id, nick from members where tg_id = $1", [to]); if (!them) throw fail(404, "no such player");
      const live = await one(c, "select 1 as x from duel_presence where tg_id = $1 and last_seen > now() - ($2 || ' seconds')::interval", [to, String(ONLINE_SEC)]);
      if (!live) throw fail(409, "offline");
      const dup = await one(c, `select id from duels where mode = 'friend' and status in ('pending','active') and ((a_id = $1 and b_id = $2) or (a_id = $2 and b_id = $1))`, [id, to]);
      if (dup) return { id: String(dup.id), existing: true };
      const n = (await one(c, "select count(*)::int as n from duels where status in ('pending','active') and mode = 'friend' and a_id = $1", [id])).n;
      if (n >= OPEN_MAX) throw fail(429, "too many open duels");
      const d = await one(c, "insert into duels (a_id, b_id, a_nick, b_nick, mode) values ($1,$2,$3,$4,'friend') returning id", [id, to, me.nick, them.nick]);
      c.after = c.after || [];
      c.after.push(() => notify(to, `⚔️ <b>${esc(me.nick)}</b> sizni penalti duelga chaqirdi!\n5 ta penalti — kim ko‘p gol uradi? G‘alaba: +30 XP.`, d.id));
      return { id: String(d.id) };
    });
  });

  route("bot", async (user) => tx(async c => {
    const id = String(user.id), me = await club.ensureMember(user);
    const open = await one(c, "select * from duels where mode = 'bot' and status = 'active' and a_id = $1 order by id desc limit 1", [id]);
    if (open) return view(open, id);
    const d = await one(c, "insert into duels (a_id, a_nick, b_nick, mode, status, bot_plan) values ($1,$2,'Bot','bot','active',$3) returning *", [id, me.nick, JSON.stringify(botPlan())]);
    return view(d, id);
  }));

  route("get", async (user, body) => {
    const d = (await db.query("select * from duels where id = $1", [Number(body.id) || 0])).rows[0];
    if (!d || !sideOf(d, user.id)) throw fail(404, "not found");
    if (d.status === "declined" || d.status === "expired") throw fail(410, d.status);
    return view(d, String(user.id));
  });

  route("decline", async (user, body) => tx(async c => {
    const d = await one(c, "select * from duels where id = $1 for update", [Number(body.id) || 0]);
    if (!d || sideOf(d, user.id) !== "b" || d.status !== "pending") throw fail(404, "not found");
    await c.query("update duels set status = 'declined' where id = $1", [d.id]);
    return { ok: true };
  }));

  const lock = async (c, body, user) => {
    const d = await one(c, "select * from duels where id = $1 for update", [Number(body.id) || 0]);
    if (!d) throw fail(404, "not found");
    const me = sideOf(d, String(user.id)); if (!me) throw fail(404, "not found");
    if (["done", "declined", "expired"].includes(d.status)) throw fail(409, "finished");
    return { d, me, opp: me === "a" ? "b" : "a" };
  };
  const finish = async (c, d, me, out) => {
    if (!complete(d)) return;
    const r = await settle(c, d), opp = me === "a" ? "b" : "a";
    out.result = { winner: r.winner === "draw" ? "draw" : (r.winner === me ? "me" : "opp"), me: me === "a" ? r.a : r.b, opp: me === "a" ? r.b : r.a, xp: me === "a" ? r.ax : r.bx };
    if (d.mode === "friend") {                                        // tell the other player the duel is over
      const other = me === "a" ? d.b_id : d.a_id, win = r.winner === "draw" ? "draw" : (r.winner === opp ? "win" : "loss");
      const ox = me === "a" ? r.bx : r.ax, nick = me === "a" ? d.a_nick : d.b_nick, sc = (me === "a" ? r.b + " : " + r.a : r.a + " : " + r.b);
      c.after = c.after || [];
      c.after.push(() => notify(other, `⚔️ Duel tugadi — <b>${esc(nick)}</b>\n${win === "win" ? "🏆 Siz yutdingiz!" : win === "draw" ? "🤝 Durang" : "😔 Siz yutqazdingiz"} (${sc})${ox ? "\n⭐ +" + ox + " XP" : ""}`));
    }
  };

  // my shot: aim + power from the swipe. Result needs the defender's dive; if the opponent has not dived yet it stays null.
  route("kick", async (user, body) => tx(async c => {
    const { d, me, opp } = await lock(c, body, user);
    const mine = d[me + "_kicks"]; if (mine.length >= KICKS || mine.length > d[me + "_dives"].length) throw fail(409, "defend first");
    const idx = mine.length, k = rollKick(body);
    const zone = d.mode === "bot" ? d.bot_plan[idx].zone : (d[opp + "_dives"][idx] || null);
    k.outcome = zone ? judge(k, zone) : null;
    const next = [...mine, k];
    await c.query(`update duels set ${me}_kicks = $2, status = 'active' where id = $1`, [d.id, JSON.stringify(next)]);
    d[me + "_kicks"] = next; d.status = "active";
    const out = { kick: idx + 1, ...k, zone, done: d[me + "_dives"].length, shots: next.length };
    await finish(c, d, me, out);
    return out;
  }));

  // my defence of the opponent's shot number idx: pick L/C/R without seeing the ball; then the shot is judged against it
  route("dive", async (user, body) => tx(async c => {
    const { d, me, opp } = await lock(c, body, user);
    const zone = String(body.zone || ""); if (!["L", "C", "R"].includes(zone)) throw fail(400, "bad zone");
    const myD = d[me + "_dives"]; if (myD.length >= KICKS || d[me + "_kicks"].length <= myD.length) throw fail(409, "shoot first");
    const idx = myD.length, next = [...myD, zone];
    let shot = null;
    if (d.mode === "bot") { shot = { ...botShot() }; shot.outcome = judge(shot, zone); d.bot_plan[idx] = { ...d.bot_plan[idx], ...shot }; await c.query("update duels set bot_plan = $2 where id = $1", [d.id, JSON.stringify(d.bot_plan)]); }
    else if (d[opp + "_kicks"][idx]) { shot = d[opp + "_kicks"][idx]; shot.outcome = judge(shot, zone); await c.query(`update duels set ${opp}_kicks = $2 where id = $1`, [d.id, JSON.stringify(d[opp + "_kicks"])]); }
    await c.query(`update duels set ${me}_dives = $2, status = 'active' where id = $1`, [d.id, JSON.stringify(next)]);
    d[me + "_dives"] = next; d.status = "active";
    const out = { dive: idx + 1, zone, kick: shot ? { u: shot.u, v: shot.v, power: shot.power, curve: shot.curve } : null, outcome: shot ? shot.outcome : null, done: next.length };
    await finish(c, d, me, out);
    return out;
  }));

  // leaderboard: most XP, with duel wins
  let topCache = null, topAt = 0;
  route("top", async (user) => {
    if (!topCache || Date.now() - topAt > 20000) {
      const rows = (await db.query(`select m.tg_id::text as id, m.nick, m.xp,
          (select count(*)::int from duels d where d.status = 'done' and ((d.a_id = m.tg_id and d.winner = 'a') or (d.b_id = m.tg_id and d.winner = 'b'))) as wins
        from members m order by m.xp desc, m.member_no asc limit 30`)).rows.map(r => ({ ...r, tier: tierOf(r.xp).emoji }));
      topCache = rows; topAt = Date.now();
    }
    const id = String(user.id), mine = (await db.query("select xp from members where tg_id = $1", [id])).rows[0];
    const rank = mine ? (await db.query("select count(*)::int + 1 as r from members where xp > $1", [mine.xp])).rows[0].r : null;
    return { top: topCache, me: { id, xp: mine ? mine.xp : 0, rank } };
  });

  // housekeeping: stale invites expire after 24 h
  setInterval(() => db.query("update duels set status = 'expired' where status in ('pending','active') and created_at < now() - interval '24 hours'").catch(() => {}), 3600e3).unref();
  return { rollKick, judge };
}

module.exports = { init, rollKick, judge, KICKS, XP };
