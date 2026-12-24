# Game infrastructure v2 (2026-12-24, plan; nothing deployed)

Rules of play: `GAME_LOGIC.md` (4 v 4, one user = one hero, bots fill empty places, no cup yet). The stadium and city stay on Render; the game is separate.

## 1. Whole picture
```mermaid
flowchart TB
  subgraph PHONE[Player's phone]
    UI[Menus EN + RU] --> VIEW[3D view: Three.js]
    VIEW --> CORE1[Match core + bots]
  end
  subgraph CF[Cloudflare]
    WEB[Game files: page, models, sound]
    API[API Worker: sign-in, profile, finding a match]
    ROOM[Match room: Durable Object<br>same match core + bots]
  end
  DB[(Neon Postgres)]
  TG[Telegram] -->|opens the game| WEB
  WEB --> PHONE
  PHONE -->|sign in, find match| API
  PHONE <-->|stick and buttons / positions| ROOM
  API --> ROOM
  API --> DB
  ROOM -->|result| DB
```

## 2. The key idea: one match core, two homes
The core is plain code with no graphics: movement, ball, tackles, powers, bots. 30 steps per second.

| | Solo | With people |
|---|---|---|
| Core runs | On the phone | In a match room on the server |
| Internet | Not needed | Needed |
| Who decides the score | Phone, then checked by replay | The room |

- **With people:** phones send only the stick and buttons, 20 times a second. The room decides everything and sends positions back 20 times a second. Your own hero moves at once on your screen and is corrected gently.
- **Solo:** the phone records your inputs. When online, the server replays them before giving unlocks.
- For exact replays: fixed step, no `Math.random` or clock (bots use a seeded number list), no `Math.sin/cos/atan2` (own tables), version number on every match.

## 3. Finding a match
1. You press Play or enter a friend's room code.
2. The API puts you in an open room; friends stay in the same team.
3. After 10 s at most, bots fill the empty places and the match starts.
4. Someone leaves: a bot takes over the hero at once; they can return.
5. The room saves the result and closes.

Few players at the start is no problem: every match is full from day one.

## 4. Parts
| Part | Tool |
|---|---|
| Match core and bots | TypeScript |
| View | Three.js; draws what the core says, decides nothing |
| Menus | HTML/CSS, `en.json`, `ru.json` |
| Files | Cloudflare static assets, max 25 MiB per file |
| API | Cloudflare Worker |
| Match rooms | Durable Objects + WebSocket |
| Database | Neon Postgres through Hyperdrive, own project |
| Phone apps | Capacitor, later |

## 5. Database
| Table | Holds |
|---|---|
| `players` | id, nickname, shirt number, language |
| `logins` | player, provider (guest, telegram, google, apple), provider id |
| `heroes` | player, hero, unlocked, look |
| `matches` | id, mode, core version, score, time |
| `match_players` | match, player or bot, team, hero, goals, assists, saves |
| `solo_inputs` | match, inputs; deleted after 7 days |
| `reports` | bad nicknames, suspected cheating |

## 6. API
| Call | Does |
|---|---|
| `POST /auth/guest`, `/auth/telegram` | Sign in |
| `GET /me`, `PUT /me`, `DELETE /me` | Profile, change, delete account |
| `POST /play` | Find a match; returns the room |
| `POST /rooms` | Friend room with a code |
| `WS /rooms/:id` | The live match |
| `POST /solo/finish` | Send solo inputs, get checked result |

## 7. Models: must be solved first
`ice.glb` today: **41 MB, 890,930 triangles, 57 pieces, 36 materials**. Eight heroes like it are about 330 MB and 7 million triangles on screen. A phone cannot play that. Keep it as the master for cards and films and export a match version from it:

| Per hero | Master (Ice now) | Match version (target) |
|---|---|---|
| File | 41 MB | up to 1 MB |
| Triangles | 890,930 | up to 12,000 |
| Materials | 36 | 1–2 |
| Skeleton | 15 bones | same 15 bones |

**Stone is done first** (`web/beshlik/models/stone_match.glb`, 11,992 triangles, 0.98 MB, 19 joints: he needs 4 helpers); see `MATCH_MODELS.md` there. **Eight heroes are now baked from the Blender versions** in `web/beshlik/models/match/` (under 12,000 triangles and 0.9 MB each, 17 joints); Ice and Fire remain.

First download up to 15 MB; 30+ FPS on a cheap Android with eight heroes. Shared moves are made once for all.

## 8. Main risk: internet delay
Live play is the hardest part. Measure delay from phones in Uzbekistan to a test room **before** building online. Target: under 120 ms there and back. If it is worse, place the rooms elsewhere or use another host; the core stays the same.

## 9. Safety
- The room decides scores; phones cannot send a score. Rate limits on every call. Keys only in Cloudflare secrets.
- This does not stop a program that plays for someone.
- Many players are probably children: no birth date, phone, contacts or location; no open chat; nickname filter; friend rooms by code only.

## 10. Folders and work flow
```
web/beshlik/
  core/     rules, bots, tests
  client/   3D view, menus, languages
  server/   API, match rooms, database changes
  models/   masters (exists)
  assets/   match versions, sound
```
Local → test address → live, with separate databases. Each push runs: core tests, "same inputs give the same score", bots against bots for balance, model size check, a room with 8 fake users.

## 11. Cost (Cloudflare prices checked 2026-12-24; match numbers are estimates)
One full online match (8 users, 20 messages a second, 100 s of play, room open 2 min) uses about 800 billed requests and 15 GB-s.

| | Cost |
|---|---|
| Solo | Almost nothing: runs on the phone |
| Free plan | about 125 full online matches a day |
| Paid plan, $5 a month | about 1,250 full matches a month included, then roughly $0.30 per 1,000 more |
| Database | Neon; check plan limits before launch |
| Stores (not re-checked) | Google Play about $25 once, Apple about $99 a year |

Matches with fewer users send fewer messages and cost less.

## 12. Build order
| Step | Build | Done when |
|---|---|---|
| 1 | Core + bots, simple shapes, solo 4 v 4 | You want to play again without any graphics |
| 2 | Match version of Ice, then the other nine | Eight heroes at 30+ FPS on a cheap Android |
| 3 | Full solo game on the web: view, menus, sound, Ice, Fire, Stone | One user can enjoy it alone |
| 4 | Accounts, friend rooms, online with bots filling | 8 phones finish a match; a leaver is replaced |
| 5 | Google Play, App Store | Approved |

Steps 1 and 2 can run together. Delay test (section 8) before step 4. Cup: later.
