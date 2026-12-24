# Game infrastructure v1 (2026-12-24, plan; nothing deployed)

Rules of play: `GAME_LOGIC.md`. The stadium and city stay on Render as they are; the game is separate.

## 1. Whole picture
```mermaid
flowchart TB
  subgraph PHONE[Player's phone]
    UI[Menus EN + RU] --> VIEW[3D view: Three.js]
    VIEW --> CORE1[Match core]
  end
  subgraph CF[Cloudflare]
    WEB[Game files: page, models, sound]
    API[API Worker]
    CORE2[Same match core]
    ROOM[Live rooms: Durable Objects, step 5]
    CRON[Sunday cup timer]
  end
  DB[(Neon Postgres)]
  TG[Telegram]
  WEB --> PHONE
  PHONE -->|sign in, match inputs| API
  API --> CORE2
  API --> DB
  CRON --> API
  PHONE <-.->|live match| ROOM
  ROOM -.-> API
  TG -->|opens the game| WEB
```

## 2. The key idea: one match core, used twice
- The core is plain code with **no graphics**: positions, ball, tackles, energy, powers. It runs 30 steps per second.
- The phone plays the match and records only your inputs (tap, aim, power, step number).
- The server replays those inputs with the same core and **calculates the score itself**. A changed score is worthless.
- This works because the game has no dice. Requirements: fixed step, no `Math.random`, no clock, no `Math.sin/cos/atan2` (phones may differ; use our own tables), a version number on every match.
- Bots, replays, Reel clips and balance tests use the same core.

Limit: this stops fake scores, not a program that plays well for someone. Before a prize is paid, the winning replays are watched.

## 3. Parts
| Part | Tool | Job |
|---|---|---|
| Match core | TypeScript | All rules |
| View | Three.js | Draws what the core says; decides nothing |
| Menus | HTML/CSS, `en.json`, `ru.json` | Team, heroes, cup, settings |
| Files | Cloudflare static assets | Page, models, sound; max 25 MiB per file |
| API | Cloudflare Worker | Sign-in, teams, matches, cup |
| Database | Neon Postgres through Hyperdrive | Permanent data; own project, not the city's |
| Live rooms | Durable Objects | One room per live match (step 5) |
| Phone apps | Capacitor | Same game for Google Play and App Store (step 6) |

## 4. Match, start to finish
1. Phone asks for a match. Server returns match id, core version and the rival's saved team.
2. Phone plays 90 s without needing the network.
3. Phone sends the inputs.
4. Server checks: own match, not used before, not older than 10 minutes, possible timing.
5. Server replays, saves the score, gives rewards.
6. No connection: phone keeps the inputs and retries within the 10 minutes.

## 5. Database
| Table | Holds |
|---|---|
| `players` | id, nickname, language, created |
| `logins` | player, provider (guest, telegram, google, apple), provider id |
| `heroes` | player, hero, unlocked, look |
| `teams` | player, five heroes with places, automatic trap |
| `matches` | id, player, rival team copy, core version, inputs, score, status |
| `squads`, `squad_members` | friend teams |
| `cups`, `cup_entries`, `cup_games` | Sunday cup, rounds, results |
| `reports` | bad nicknames, suspected cheating |

Hero stats live in the core, not in the database, so the phone and server always agree.

## 6. API
| Call | Does |
|---|---|
| `POST /auth/guest`, `/auth/telegram` | Sign in |
| `GET /me` | Profile, heroes, team |
| `PUT /team` | Save five and trap |
| `POST /matches` | Start |
| `POST /matches/:id/finish` | Send inputs, get checked score |
| `GET /matches/:id/replay` | Watch again |
| `POST /squads`, `/squads/join` | Friend team |
| `GET /cups/current`, `POST /cups/:id/enter` | Sunday cup |
| `DELETE /me` | Delete account |

## 7. Models: must be solved first
`ice.glb` today: **41 MB, 890,930 triangles, 57 pieces, 36 materials**. Ten like it are about 410 MB and 9 million triangles on screen. A phone cannot play that.

Keep it as the master for cards and films, and export a second version from it:

| Per hero | Master (Ice now) | Match version (target) |
|---|---|---|
| File | 41 MB | up to 1 MB |
| Triangles | 890,930 | up to 12,000 |
| Materials | 36 | 1–2 |
| Skeleton | 15 bones | same 15 bones |

- First download: up to 15 MB. Target 30+ FPS on a cheap Android with ten heroes.
- Same skeleton for all, so shared moves are made once; each hero adds only his power.
- Fine detail (scratches, seams, small crystals) goes into the texture, not the shape.

## 8. Safety
- Server decides scores, unlocks and cup results. Input limits and rate limits on every call.
- Telegram sign-in is checked with the bot's signature. Keys only in Cloudflare secrets, never in the repo.
- Many players are probably children: collect no birth date, phone, contacts or location; no open chat, only ready-made phrases; nickname filter.

## 9. Folders
```
web/beshlik/
  core/     rules, bots, tests
  client/   3D view, menus, languages
  server/   API, cup, database changes
  models/   masters (exists)
  assets/   match versions, sound
```

## 10. Work flow
- Three places: local → test address → live. Test and live have separate databases.
- Each push runs: core tests, "same inputs give the same score" test, bot v bot balance test, model size check.
- Old core versions stay on the server until their open matches end.
- Watch: errors, load time, FPS, matches started and finished, rejected scores. Nightly check that yesterday's backup can be restored.

## 11. Cost (Cloudflare prices checked 2026-12-24)
| Item | Cost |
|---|---|
| Building and testing | $0: 100,000 requests a day, static files free and unlimited |
| Launch with replay checks | from **$5/month**: 10 million requests and 30 million CPU-ms included. The free plan allows only 10 ms CPU per request, probably too little for a replay |
| Database | Neon, already used for the city; check plan limits before launch |
| Stores (not re-checked) | Google Play about $25 once, Apple about $99 a year |

## 12. Build order
| Step | Build | Done when |
|---|---|---|
| 1 | Match core, simple shapes, 5 v 5 bots | You want to play again without any graphics |
| 2 | Match version of Ice, then the other nine | Ten heroes at 30+ FPS on a cheap Android |
| 3 | View, menus, sound, 5 starting heroes | Full match on the web |
| 4 | API, accounts, replay checks, saved teams | A changed score is rejected |
| 5 | Friend teams, Sunday cup; live 1 v 1 only if players ask | One full test cup |
| 6 | Google Play, App Store | Approved |

Steps 1 and 2 can run at the same time.
