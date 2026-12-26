# Game mechanics and game logic of arcade football and short-match hero games

**How to read these notes (researched 26 December 2026).** Several sites (ea.com, leagueoflegends.com, supercell.com, nintendolife.com, gamespot.com, arxiv.org and others) could not be opened in full from this session. Confidence tags:
- **[read]** = page or source code opened and read directly (Wikipedia pages; two GitHub repositories, read as code).
- **[excerpt]** = taken from search-engine excerpts of the linked page, not the full page. Re-check the link before quoting word for word.
- Findings are marked FACT (rule, code or number) or OPINION (review or player view) where it matters. Everything under "Inferences" is the researcher's own suggestion, not a sourced fact.

---

## 1. How do the reference games handle match length, team size, pitch, controls, tackling, stamina, special moves, goalkeepers, ties and comebacks?

### Takeaway
Successful short-form football games use 2-7 minute matches, 3-5 a side, no or few stoppages, and a decisive tie rule (next goal wins, open pitch, or shootout). A 90-second match has a direct precedent (Head Ball 2), but that game is 1v1. For 3v3 plus goalkeeper, 90 seconds is shorter than every comparable game with a confirmed length, so matches need instant kickoffs, a fast first chance and a guaranteed finish.

### Cited Findings

**Comparison table** ("not found" = no reliable source in this research)

| Game | Match length | Team size | Special move | Goalkeeper | Tie rule | Comeback tool |
|---|---|---|---|---|---|---|
| Mario Strikers: Battle League (2022) | 4 min called the "sweet spot" by a reviewer | 5v5 (4 + AI keeper) | Hyper Strike, worth 2 goals | AI; defender mashes a button to block special | not found | 2-goal special; items |
| Volta (FIFA 22) | not found for FIFA 22; FIFA 20 rules: 3-min halves | 3v3 to 5v5 variants | Signature Ability on cooldown | varies by mode (3v3 had none in FIFA 20) | "Next Goal Wins" in FIFA 20 rush | Skill Meter makes next goal worth more |
| EA FC Rush (FC 25+) | 7 min, no half-time (one FC 26 guide says 6) | 4 humans + AI keeper | none | AI | 2:20 extra time, then 1v1 shootout | Blue card (temporary sending-off) |
| Rocket League | 5 min | 1v1 to 4v4 | none; boost is the resource | none | sudden death, unlimited time | none built in |
| Brawl Ball (Brawl Stars) | first to 2; about 2 min + overtime | 3v3 | charged Super | none | overtime, walls removed | not found |
| Head Ball 2 | 90 s | 1v1 (background knowledge) | chosen powers, limited uses | none (player defends) | draw stands (2020 guide) | powers |
| Captain Tsubasa: RoNC (2020) | not found | 11v11 (background knowledge, no source read) | spirit-charged shots | Keeper has a spirit bar that shots wear down | not found | V-Zone team boost |
| Mini Football | not found | not found | not found | not found | draw is not treated as a loss | not found |

**Mario Strikers series**
- FACT [read]: Battle League is five a side, has no out-of-bounds, an electric fence that stuns, and Mario Kart style items. An orb appears on the field; a charged Hyper Strike that is not interrupted scores 2 points — [Wikipedia](https://en.wikipedia.org/wiki/Mario_Strikers:_Battle_League)
- FACT [excerpt]: The first Strike Orb always spawns 1 minute after kickoff; later gaps vary and get shorter as the match goes on. The team then has 20 seconds to use it — [game8](https://game8.co/games/Mario-Strikers-Battle-League/archives/378444), [Pro Game Guides](https://progameguides.com/mario-strikers/what-are-strike-orbs-in-mario-strikers-battle-league) (search result set did not make clear which page held each number)
- FACT [excerpt]: Hyper Strike is a timing meter. Both sides in the small zone = guaranteed goal; worse timing = weaker shot. A tackle or item hit during the charge cancels it. The defending side mashes a button to fill a gauge for the keeper — [Pro Game Guides](https://progameguides.com/mario-strikers/what-are-hyper-strikes-in-mario-strikers-battle-league/), [eXputer](https://exputer.com/guides/mario-strikers-battle-league-hyper-strike/)
- FACT [excerpt]: Skill layer on basic actions: a perfectly timed pass cannot be intercepted; a shot released exactly when the meter fills is a perfect shot; a successful dodge gives a short speed boost; you can tackle a teammate to launch them — [Sportskeeda](https://sportskeeda.com/esports/how-complete-perfect-pass-mario-strikers-battle-league), [Twinfinite](https://twinfinite.net/2022/06/how-to-perfect-shot-in-mario-strikers-battle-league/), [Digital Trends](https://digitaltrends.com/gaming/mario-strikers-battle-league-beginners-guide-tips-tricks)
- FACT [read]: In Mario Strikers Charged, hitting an opponent who does not have the ball gives that opponent's team an item. The captain's Mega Strike could be worth 3 to 6 points — [Wikipedia](https://en.wikipedia.org/wiki/Mario_Strikers_Charged)
- FACT [read]: In Super Mario Strikers a charged, timed Super Strike by the captain is worth 2 — [Wikipedia](https://en.wikipedia.org/wiki/Super_Mario_Strikers)

**FIFA Street / Volta / Rush**
- FACT [read]: FIFA Street (2005) was 4-on-4 — [Wikipedia](https://en.wikipedia.org/wiki/FIFA_Street_(2005_video_game)); FIFA Street (2012) used five or six a side, plus panna (nutmeg) and futsal modes — [Wikipedia](https://en.wikipedia.org/wiki/FIFA_Street_(2012_video_game))
- FACT [excerpt]: FIFA 20 Volta 3v3 rush had no goalkeepers and small goals; a draw went to "Next Goal Wins" with unlimited time — [EA pitch notes FIFA 20](https://www.ea.com/news/pitch-notes-fifa-20-volta-football)
- FACT [excerpt]: FIFA 22 Volta has three Signature Abilities (Power Strike, Pure Pace, Aggressive Tackle). The player picks one; it starts the match on cooldown, runs briefly, then recharges — [EA pitch notes FIFA 22 Volta](https://ea.com/games/fifa/fifa-22/news/pitch-notes-fifa-22-volta-football-deep-dive), [Dexerto FR](https://www.dexerto.fr/fifa/volta-football-fifa-22-gameplay-capacite-signature-volta-arcade-1457507/)
- FACT [excerpt]: The FIFA 22 Skill Meter raises the value of the team's next goal. Reported points: fancy pass 100, wall pass 200, skill-move win 300, nutmeg 800, dispossession 100; EA says three sections of 1,000 points, another guide says four — [EA](https://ea.com/games/fifa/fifa-22/news/pitch-notes-fifa-22-volta-football-deep-dive), [Goal](https://www.goal.com/en/news/fifa-22-volta-skill-meter-drop-in-matches-arcade-games-new/p1g3td4ea7bk18wxx5ynh61gv)
- FACT [excerpt]: FC 25 Rush: four user-controlled outfield players and one AI goalkeeper; seven minutes; no half-time — [EA Help](https://help.ea.com/help/ea-sports-fc/rush), [EA Rush deep dive](https://www.ea.com/games/ea-sports-fc/fc-25/news/pitch-notes-fc-25-rush-deep-dive). A FC 26 guide says six minutes — [Red Bull](https://www.redbull.com/in-en/fc-26-rush-mode-guide-tips-tricks) (conflict or later change; not resolved)
- FACT [excerpt]: The Rush pitch is about 63.7 x 46.6 m, about 41.5% of an 11v11 pitch, with full-size goals. Offside applies only in the attacking third. Kickoff is a "Race to Ball". Blue cards replace red cards as a temporary punishment — [EA Rush deep dive](https://www.ea.com/games/ea-sports-fc/fc-25/news/pitch-notes-fc-25-rush-deep-dive)
- FACT [excerpt]: Rush tie: 2:20 of extra time, then 1-on-1 shootouts — [EA Help](https://help.ea.com/help/ea-sports-fc/rush)

**Rocket League**
- FACT [read]: Usually five minutes, 1v1 to 4v4, sudden-death overtime if tied. Psyonix tried power-ups but found them too distracting and cut back to the core — [Wikipedia](https://en.wikipedia.org/wiki/Rocket_League)
- FACT [excerpt]: Design director Corey Davis's GDC 2016 talk describes a long process of feature cuts and failed prototypes that led to a "simple, but deep" game — [GDC Vault](https://gdcvault.com/play/1023197/Rocket-League-The-Road-From)

**Brawl Ball**
- FACT [read]: Two teams of three (a 5v5 version also exists). A match ends at two goals, or if one team leads by one after two minutes, or in overtime — [Wikipedia: Brawl Stars](https://en.wikipedia.org/wiki/Brawl_Stars)
- FACT [excerpt]: In overtime the walls and grass disappear and the next goal wins. One guide says overtime lasts 1 minute and can still end in a draw — [GameWith](https://gamewith.net/brawlstars/article/show/2225), [Samurai Gamers](https://samurai-gamers.com/brawl-stars/brawl-ball-guide), [Pocket Gamer](https://www.pocketgamer.com/brawl-stars/brawl-stars-cheats-and-tips-everything-you-need-to-know-about-brawl-ball)
- FACT [excerpt]: Kicking costs an attack charge; using the Super kicks the ball much farther; Supers with knockback knock the ball loose from a carrier — [GameWith](https://gamewith.net/brawlstars/article/show/2225), [Gamezebo](https://www.gamezebo.com/walkthroughs/brawl-stars-guide-brawl-ball-tips-cheats-and-strategies/)

**Mobile football**
- FACT [excerpt, 2020]: All Head Ball 2 matches last 90 seconds with no overtime after a draw — [LevelWinner](https://www.levelwinner.com/head-ball-2-guide-2020-update-14-tips-tricks-strategies-to-win-more-matches/). Players choose powers before the match and can add cards to use a power twice — [Masomo support](https://support.masomo.com/hc/en-gb/articles/29608187289361-How-to-Progress-Quickly)
- FACT [excerpt, 2021 version]: Dream League Soccer uses a virtual joystick on the left and three buttons on the right for passing, shooting, pressing and tackling — [App Store](https://apps.apple.com/app/1462911602) (search summary attributes this to the 2021 listing; the exact page is uncertain)
- FACT [excerpt]: Mini Football uses a virtual stick on the left with simple pass, shoot and slide-tackle actions — [Pocket Tactics](https://www.pockettactics.com/mini-football/miniclip), [LevelWinner](https://www.levelwinner.com/mini-football-miniclip-guide-tips-cheats-tricks-for-consistently-winning-matches/)
- FACT [excerpt]: Score! Match describes itself as an arcade PvP football game, "not a simulation" — [First Touch Games support](https://support.ftgames.com/hc/en-us/articles/360000139025-What-is-Score-Match)

**Captain Tsubasa: Rise of New Champions (2020)**
- FACT [excerpt]: Every action drains a "spirit" bar that refills over time and is needed for special moves, so sprinting, dribbling and special shots share one budget — [PlayStation Blog](https://blog.playstation.com/2020/08/28/beginners-guide-to-captain-tsubasa-rise-of-new-champions-out-today/), [Gamereactor](https://www.gamereactor.eu/captain-tsubasa-rise-of-new-champions-review/)
- FACT [excerpt]: The goalkeeper has a bar too. Each save lowers it; when it is empty the next shot is likely to go in. It refills at half-time and after a goal is conceded, per one source — [Nintendo Life](https://nintendolife.com/reviews/nintendo-switch/captain_tsubasa_rise_of_new_champions), [Bandai Namco](https://en.bandainamcoent.eu/captain-tsubasa/news/captain-tsubasa-rise-of-new-champions-new-goalkeeper-info-and-big-surprise)
- FACT [excerpt]: A full V-Zone bar gives the whole team more speed, faster spirit refill and faster shot charging — [Twinfinite](https://twinfinite.net/guides/captain-tsubasa-rise-of-champions-v-gauge/)
- FACT [excerpt]: Two tackles: a shoulder barge and a slide — [GameSpew](https://www.gamespew.com/2020/09/captain-tsubasa-rise-of-new-champions-review/)

### Inferences
- **Compress everything for 90 seconds.** The first Strike Orb arrives at 60 s of a 4-minute match, i.e. 25% in. The same share of 90 s is about 22 s. A hero power that fills in roughly 20-25 s of active play would give 2-3 uses per match. (Starting value to test.)
- **Pitch size start point.** Rush gives about 371 m² per outfield player (63.7 x 46.6 / 8). The same density for 6 outfielders is about 2,200 m² (e.g. 56 x 40 m). For 90-second matches a smaller pitch, about 40 x 26 m, is a sensible first test because the ball must reach a goal in a few seconds.
- **No dead time.** Use walls instead of throw-ins, no offside, short goal celebrations (about 2-3 s), and stop the clock during goals.
- **Tie rule.** Recommended: "next goal wins" for up to 30 s with a changing pitch (goal gets wider or keepers get tired), modelled on Brawl Ball overtime. If still level, use a one-kick shootout or accept a draw.
- **Comeback without unfairness.** Prefer more chances (losing team gets kickoff, power fills a little faster for the losing team) to hidden help. A 2-point goal is a strong comeback tool in 4 minutes but may decide too much in 90 s.
- **Keeper fatigue is the best fit for short matches.** A visible keeper bar that drops with every save turns "many saves" into progress and rewards pressure.

### Gaps
- No reliable source for Score! Match rules, Mini Football match length and team size, Dream League Soccer match length, current Head Ball 2 draw rule, or Rocket League overtime details from Psyonix.
- Brawl Ball timing varies between sources (2:00 vs. possibly 2:30); no official Supercell page was confirmed.
- FIFA Street "Gamebreaker" rules were not confirmed.

---

## 2. What do reviews and players praise and hate?

### Takeaway
Praise goes to fast, readable, skill-based matches with friends. Hate goes to thin content, spammable hits, unfair or inconsistent AI, pay-to-win stats, and teammates (human or AI) who do not pass.

### Cited Findings

**Praise (OPINION)**
- Battle League was called possibly the "most mechanically dense" Mario sports game — [GameSpot](https://gamespot.com/reviews/mario-strikers-battle-league-review/1900-6417891/) [excerpt]; "a masterclass in competitive game design" — Nintendo Life, via [Wikipedia](https://en.wikipedia.org/wiki/Mario_Strikers:_Battle_League) [read]
- Item use "never feels excessive" — [TechRadar](https://www.techradar.com/reviews/mario-strikers-battle-league) [excerpt]
- Rush was described as chaotic and hard to put down — [GamesRadar](https://gamesradar.com/games/ea-sports-fc/ea-sports-fc-25-review) [excerpt]; one review headline called it the best new feature in more than 15 years, with little else new — [Tom's Guide](https://www.tomsguide.com/gaming/ea-sports-fc-25) [excerpt]
- Volta: smaller teams and pitches make the game faster and keep you on your toes — [FIFA 23 reviews, e.g. TechRadar](https://www.techradar.com/reviews/fifa-23) [excerpt; exact outlet uncertain]
- Brawl Stars is easy to pick up even for weaker players — Eurogamer, via [Wikipedia](https://en.wikipedia.org/wiki/Brawl_Stars) [read]

**Complaints (OPINION)**
- **Overpowered hitting:** GameSpot said the Big Hit tackles and constant dashing in Super Mario Strikers were overpowered; Eurogamer said character attributes were hard to read — via [Wikipedia](https://en.wikipedia.org/wiki/Super_Mario_Strikers) [read]
- **Repetition:** Captain Tsubasa's tackles become tiresome through repetition — [GameSpew](https://www.gamespew.com/2020/09/captain-tsubasa-rise-of-new-champions-review/); the dribbling is "a bit of a lottery" — [Push Square](https://www.pushsquare.com/reviews/ps4/captain_tsubasa_rise_of_new_champions) [excerpts]. Metacritic: PC 75, Switch 71, PS4 69 — [Wikipedia](https://en.wikipedia.org/wiki/Captain_Tsubasa:_Rise_of_New_Champions) [read]
- **Thin content:** Battle League scored 73 on Metacritic and only 49% of critics recommend it on OpenCritic. Critics named the small roster and limited solo play — [Wikipedia](https://en.wikipedia.org/wiki/Mario_Strikers:_Battle_League) [read]
- **Bad AI:** Game Informer called the AI on harder levels inconsistent and frustrating — via [Wikipedia](https://en.wikipedia.org/wiki/Mario_Strikers:_Battle_League) [read]
- **Selfish teammates:** a news headline says Rush is "being ruined by 'selfish' players" — [Dexerto](https://dexerto.com/ea-sports-fc/ea-fc-25s-best-new-mode-is-being-ruined-by-selfish-players-2910701) [excerpt, body not read]
- **Pay to win:** user reviews complain of this in Head Ball 2 — [App Store](https://apps.apple.com/app/1193933380), [Common Sense Media](https://www.commonsensemedia.org/app-reviews/head-ball-2) — and in Mini Football, where some also say bots feel unfair and opponents get stronger as you do — [App Store](https://apps.apple.com/gb/app/id1502383491?l=en-gb) [excerpts, anecdotal]
- **Removing moves:** a Dream League Soccer 2026 user complained that bicycle kicks and skill moves were removed — [Sikayetvar](https://www.sikayetvar.com/en/dream-league-soccer-us/dls-2026-removed-bicycle-kicks-and-skill-moves) [excerpt, one user]
- **Slow ball:** one Rocket League critic said it can feel "like chasing a balloon around a children's party" — via [Wikipedia](https://en.wikipedia.org/wiki/Rocket_League) [read]
- **Loose touch controls:** 148Apps called Brawl Stars' launch controls "oddly loose and muddy" — via [Wikipedia](https://en.wikipedia.org/wiki/Brawl_Stars) [read]

### Inferences
- A tackle must have a cost: missed tackle = short recovery, and fouling a player without the ball gives the other side something (power charge), like the Strikers item rule.
- Show hero stats as 3 or 4 simple bars; do not hide them.
- Keep hero levels cosmetic or tiny in PvP; pay-to-win is the most repeated mobile complaint found.
- Because one human will share a side with AI teammates, AI passing back to the human is critical (see section 3).

### Gaps
- Full review texts could not be opened, so complaint coverage is partial. No large-sample review analysis was found; frequency of complaints is not measured here.

---

## 3. How is teammate and opponent AI built in football games?

### Takeaway
A small team does not need machine learning. The proven recipe is: a team state (attack / defend), one assigned chaser, scored support spots, man-marking by danger, a "ball time vs. opponent time" pass check, and deliberate human-like errors (reaction delay, aim noise). All of this is available in readable open code.

### Cited Findings

**Mat Buckland's Simple Soccer** (book *Programming Game AI by Example*, chapter 4). Read here through a Java port, so constants may differ from the book [read: code]
- The repository describes itself as a port of the Buckland Chapter 4 example — [luiskarlos/soccer](https://github.com/luiskarlos/soccer). A university course page also teaches the same game and tells students that isPassSafe, canShoot and findPass strongly change behaviour — [Middlesex University](https://cwa.mdx.ac.uk/cmt3325/lect8Approx/soccerAI.html) [excerpt]
- **Structure:** team states (Attacking, Defending, PrepareForKickOff); player states (ChaseBall, Dribble, KickBall, ReceiveBall, SupportAttacker, ReturnToHomeRegion, Wait); keeper states (TendGoal, InterceptBall, PutBallBackInPlay, ReturnHome) — [repo](https://github.com/luiskarlos/soccer)
- **One chaser:** a player chases only if he is the assigned receiver, or no receiver exists and he is the closest teammate to the ball, and no keeper holds it — `ChaseBall.java`, [repo](https://github.com/luiskarlos/soccer)
- **Support spots:** a grid of points (13 x 6 setting) in the attacking half is scored once per second. Every spot starts at 1.0. Add 2.0 if a pass there is safe, 1.0 if a goal can be scored from there, and up to 2.0 for being near an ideal distance (200 units) from the ball carrier. The best spot becomes the supporter's target — `SupportSpotCalculator.java`, `TeamParams.java`, [repo](https://github.com/luiskarlos/soccer)
- **Pass safety:** for each opponent: if he is behind the passer, safe. If he is beyond the target, safe only if the receiver is closer to it. Otherwise compute the time the ball needs to reach the point nearest to him; unsafe if (his top speed x that time + ball radius + body radius) is more than his sideways distance — `Team.java`, [repo](https://github.com/luiskarlos/soccer)
- **Pass targets:** three candidates per receiver (his position and two points to the sides he can run to). The chosen pass is the safe one closest to the opponent's goal line — `Team.java`, [repo](https://github.com/luiskarlos/soccer)
- **Decision order with the ball:** shoot if a shot is open, or anyway with a small random chance (0.2 in this port); else pass if threatened; else dribble. Direction noise is added to kicks so players are not "too accurate" — `KickBall.java`, `PlayerParams.java`, [repo](https://github.com/luiskarlos/soccer)
- **Calling for the ball:** the supporter asks for a pass when he has a shot, or when he stands on the spot unmarked — `SupportAttacker.java`, [repo](https://github.com/luiskarlos/soccer)
- **Keeper:** stands between the ball and a point on the goal line; leaves to intercept if the ball enters his range and his team is not in control — `TendGoal.java`, [repo](https://github.com/luiskarlos/soccer)

**Google Research Football** (open 3D engine; repository last commit June 2025) [read: code]
- **Force field for support positions.** Each off-ball player is pulled and pushed by points: attracted to his formation spot (weight 0.7), pushed away from the 3 nearest opponents, with the push point set 2 m *behind* the opponent as seen from the ball so the passing lane opens (0.3), pushed from teammates (0.4), pushed from the ball's predicted path (1.0), and attracted to the ball carrier but not too close (0.45) — `elizacontroller.cpp`, [repo](https://github.com/google-research/football)
- **One forward support player** is always chosen near the ball carrier and moved ahead of play; re-chosen every 1.5 s — `teamAIcontroller.cpp`, [repo](https://github.com/google-research/football)
- **Runs.** Every 0.5 s the team tests one runner. Rating = distance score x how few defenders are in the space 10 m ahead. If it is at least 0.5, that one player runs for 4 s — `teamAIcontroller.cpp`, [repo](https://github.com/google-research/football)
- **Marking.** Opponents are sorted by danger (near the goal; the carrier gets a small bonus). The top three each get the best available marker, most dangerous first — `teamAIcontroller.cpp`, [repo](https://github.com/google-research/football)
- **Pressing.** A press command assigns exactly one player (closest, goal side) for 0.5 s at a time. Separately, only the two players closest to the carrier may "hunt" him — `teamAIcontroller.cpp`, `elizacontroller.cpp`, [repo](https://github.com/google-research/football)
- **Passing odds are a value from 0 to 1**, not yes/no: opponent time to the lane is compared with ball time, and danger from all opponents is added up — `elizacontroller.cpp`, [repo](https://github.com/google-research/football)
- **Difficulty is honest.** The AI sees a delayed picture of the game. Delay = 80 ms minus up to 40 ms by reaction stat, plus (1 - difficulty) x 100 ms. Lower difficulty also shrinks the distance at which defenders start hunting (x 0.3 to 1.0) — `icontroller.cpp`, `playercontroller.cpp`, `elizacontroller.cpp`, [repo](https://github.com/google-research/football). The "easy" scenario uses difficulty 0.05 and the "hard" one 0.95 — [scenarios folder](https://github.com/google-research/football/tree/master/gfootball/scenarios)
- **Keeper.** Stands on the line that cuts the goal into two equal angles from the ball. Comes out only when no teammate can reach the attacker's shooting point first — `goalie_default.cpp`, [repo](https://github.com/google-research/football)
- **Dribble vs. sprint trade-off:** sprint is faster but worse ball control; dribble is slower but harder to tackle — [observation.md](https://github.com/google-research/football/blob/master/gfootball/doc/observation.md)
- The paper's "checkpoint" reward (small bonuses for moving the ball toward goal) helps learning agents because goals are rare — [Kurach et al., arXiv 1907.11180](https://arxiv.org/pdf/1907.11180) [excerpt]

**Steel Circus (2019), a 3v3 arcade sports game with hero skills: closest match to this project** [excerpts of the developer's blog]
- Bots make the same inputs as people: joystick direction and button states. The state machine is "really basic" — [Philipp Seifried, part 1](https://philippseifried.com/blog/2019/12/ai-in-steel-circus-part-1/), [The State Machine](https://philippseifried.com/blog/?p=25)
- He wanted to avoid all bots jumping on the ball owner, because it is bad strategy and not fun for beginners. Positions near the owner are heavily penalised if a teammate is already close — [Philipp Seifried](https://philippseifried.com/blog/?p=27)
- Tackles have a random delay (min/max) once in range, and the bot holds the button for a random time so the human sees the warning. Aim uses a slightly old position of the target. These values are the main difficulty control — [Philipp Seifried](https://philippseifried.com/blog/?p=27)
- Bots strongly prefer passing to shooting, and prefer to pass to human teammates on most difficulty levels — [Philipp Seifried](https://philippseifried.com/blog/?p=29)

**Commercial football games** [excerpts]
- FC 27 (deep dive July 2026) lowers the influence of AI defenders in competitive play and cuts AI interception reach, so that the human must defend. AI teammates contain from slightly farther away — [EA FC 27 deep dive](https://www.ea.com/games/ea-sports-fc/fc-27/news/pitch-notes-fc27-gameplay-deep-dive)
- FC 27 attackers look for free space and make curved runs — [same page](https://www.ea.com/games/ea-sports-fc/fc-27/news/pitch-notes-fc27-gameplay-deep-dive)
- FIFA 17 changed runs so AI players look for ways to open a passing lane when space is closed (drift away or come short) — [EA FIFA 17](https://ea.com/games/fifa/news/fifa-17-active-intelligence-system)
- Football Manager 21 defenders actively block passing lanes instead of following the ball — [Football Manager](https://footballmanager.com/node/404)

### Inferences

**Simple AI plan for 3 outfielders + keeper**
1. **Roles, re-assigned every 0.25-0.5 s.** With the ball: Carrier, Outlet (short safe pass), Runner (deep or far post). Without the ball: Chaser (exactly one), Lane-blocker (between ball and most dangerous opponent), Cover (goal side). Keep the current role unless a new player is clearly better (e.g. 15% closer) to stop flicker.
2. **Outlet / Runner position:** 30-40 grid points; score = pass safety x 2 + shot chance x 1 + ideal distance x 2 - near a teammate - near an opponent.
3. **Runner trigger:** use the 0.5 s test with one runner at a time.
4. **Pass choice:** pass safety (0-1) x gain toward goal x bonus if the receiver is human.
5. **Mistakes:** reaction delay (easy 300-400 ms, hard 100-150 ms), aim noise, random tackle hold, and 10-20% second-best choices. Do not cheat with speed or hidden stats. (Numbers are suggestions to test.)
6. **Styles by changing weights only** (cheap variety for ten heroes or for team personalities):

| Style | Change |
|---|---|
| Press | chaser starts from farther away; lane-blocker steps up; tires faster |
| Counter | all three behind the ball; runner triggers at once on a win |
| Possession | pass safety weight doubled; shoot only from good positions |
| Direct | gain-toward-goal weight doubled; more long shots |
| Guardian | cover player stays; chaser contains instead of tackling |

7. **Defending teammate should contain, not steal.** This follows EA's 2026 direction: the human should win the ball.

### Gaps
- No GDC talk dedicated to football teammate AI was found. EA's exact algorithms are not public.
- The book itself was not opened; constants come from a port.
- In the Google code the automatic team-press trigger is commented out; the press function itself is present.

---

## 4. How should hero powers be designed: charging, counterplay, clarity, combos, balance?

### Takeaway
Riot and Supercell agree on the basics: the stronger the effect, the clearer the warning and the easier the answer. Every opponent must have an answer with basic controls. Aim for "every hero feels strong" rather than perfect balance.

### Cited Findings

**Charging models in use (FACT)**
- Charge by hitting: Brawl Stars Supers charge mainly by damaging opponents — [Wikipedia](https://en.wikipedia.org/wiki/Brawl_Stars) [read]
- Cooldown: Volta Signature Abilities start on cooldown and refill over time — [EA](https://ea.com/games/fifa/fifa-22/news/pitch-notes-fifa-22-volta-football-deep-dive) [excerpt]
- Contested pickup: Strike Orb, available to both teams, 20 s to use, tackle cancels the charge — [game8](https://game8.co/games/Mario-Strikers-Battle-League/archives/378444) [excerpt]
- Shared energy: Tsubasa spirit bar pays for all actions and specials — [PlayStation Blog](https://blog.playstation.com/2020/08/28/beginners-guide-to-captain-tsubasa-rise-of-new-champions-out-today/) [excerpt]
- Limited uses: Head Ball 2 powers are chosen before the match, with a set number of uses — [Masomo](https://support.masomo.com/hc/en-gb/articles/29608187289361-How-to-Progress-Quickly) [excerpt]

**Counterplay: Riot's published rules** [excerpts, [Quick Gameplay Thoughts: May 14](https://www.leagueoflegends.com/en-us/news/dev/quick-gameplay-thoughts-may-14/)]
- Counterplay is an "action, choice, or strategy a player can use to mitigate or overcome an enemy threat"
- "Impact and counterplay should often be proportional": stronger effects need more counterplay
- It should be usable by everyone, not only by one hero with the right skill
- Not every ability needs it; too much makes a kit "clunky or overly unreliable"
- Two kinds: tactical (dodge or block now) and strategic (plan around it)

**Clarity: Riot's published rules** [excerpts]
- The attention an ability grabs should match its importance; skins must be at least as clear as the base look — [Clarity in League](https://www.leagueoflegends.com/en-us/news/dev/clarity-in-league/)
- Visual effects that do not match the real hit area quickly frustrate players — [Clarity in League](https://www.leagueoflegends.com/en-us/news/dev/clarity-in-league/)
- "Gameplay readability will always prevail over thematic resonance" — [Behind the scenes of VFX updates](https://www.leagueoflegends.com/en-us/news/dev/dev-behind-the-scenes-of-vfx-updates/)

**Fun vs. frustration**
- "Anti-fun" list by Riot designer Zileas: a power is a problem when the frustration for the victim is greater than the fun for the user. Mana burn is the bad example; a skill shot that both sides feel tension about is the good one — [Law of Game Design (2014 repost)](https://lawofgamedesign.com/2014/02/20/zileas-list-of-game-design-anti-fun-patterns/) [excerpt]

**Sound and readability: Blizzard** [excerpts]
- Overwatch was designed so people could "play by sound"; enemy footsteps are louder than allied ones — [Game Developer](https://gamedeveloper.com/audio/video-how-i-overwatch-i-was-designed-so-people-could-play-by-sound-), [PCGamesN](https://pcgamesn.com/overwatch/overwatch-devs-on-creating-a-game-you-can-play-by-sound-and-announcing-dolby-atmos-support)
- Each major threat has a distinct audio cue — [Tom's Guide](https://www.tomsguide.com/us/overwatch-sound,news-22801.html)
- Readability was the base of hero design — [Cook and Becker](https://www.cookandbecker.com/en/article/378/designing-overwatch.html)

**Balance: Supercell** [excerpts]
- Clash Royale's Stefan Engblom (GDC 2017): decisions use player feedback and data but mostly designer intuition; buffs are better than nerfs because nerfs hit what most people use; make everything feel overpowered — [Game Developer](https://www.gamedeveloper.com/design/-i-clash-royale-i-s-card-balancing-guru-leans-less-on-metrics-more-on-design-intuition)
- He calls counters a "safety net" for balance — [Game Developer video page](https://gamedeveloper.com/design/video-how-supercell-balances-cards-in-i-clash-royale-i-)
- Brawl Stars lead Frank Keienburg: with 70+ characters perfect balance is unrealistic, so fun comes first — [Pocket Gamer](https://www.pocketgamer.com/brawl-stars/frank-keineburg-interview-hypercharge-update)
- Counter-example: Rocket League tried power-ups and removed them as too distracting — [Wikipedia](https://en.wikipedia.org/wiki/Rocket_League) [read]

### Inferences

**Ten rules for hero powers in a 90-second match**
1. One power, one sentence, one icon. If it needs two sentences, cut it.
2. Charge from football actions plus a slow timer: e.g. timer fills it in about 30 s; a completed pass, tackle won, shot on target or save speeds this up. Passing should pay well, so the meter teaches teamwork.
3. Do not start full. The first 15-20 s should be plain football.
4. Warning before effect: about 0.3-0.5 s for small powers, 0.6-0.9 s for shots that can score. Same colour and sound every time.
5. Universal answers: tackle during the wind-up, block the line, move out of the area, or pass early. No power should need a specific counter-hero.
6. No power is an automatic goal. A power shot beats a badly placed keeper or drains his stamina.
7. Never take control from a player for more than about 1 second, and give short immunity after a stun.
8. Combos from pairs, not special cases: give powers simple tags (wet, burning, wind, slow, wall) with 4-6 clear reactions, instead of 45 hand-made pairs. (Ten heroes make 45 pairs.)
9. Spread the jobs: about 3 shot powers, 3 movement or dribble, 2 control, 2 defence or keeper support. AI must be able to use each one with one simple rule.
10. Check pick rate and win rate per hero weekly; buff weak heroes first; change numbers in a remote config.

### Gaps
- Riot pages were read only as excerpts; full wording should be checked. The full Zileas list was not confirmed.
- No source gives a tested ideal warning time or number of uses for mobile football; times above are the researcher's suggestions.

---

## 5. What makes shots, tackles and goals feel good?

### Takeaway
Freeze both players for a few frames at contact, scale the effect with importance, shake the victim more than the camera, make ball flight slightly "better than real", and accept early button presses.

### Cited Findings

**Hit stop**
- Masahiro Sakurai (Super Smash Bros.), in a column summary: both sides freeze for the same time; in general more damage = longer stop; each attack can also have its own value; characters on the ground shake side to side, in the air up and down — [Source Gaming](https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/) [excerpt]
- He later published a video on eight hit-stop techniques, including shaking the character who was hit more and keeping the hit area in place — [GoNintendo](https://www.gonintendo.com/contents/13581-sakurai-s-latest-game-dev-video-features-8-hit-stop-techniques), [Nintendo Wire](https://nintendowire.com/news/2022/12/12/this-week-in-sakurai-12-5-12-11-fine-tuning-hit-stop-and-cheating-the-system/) [excerpts]
- Fan-documented Smash Ultimate formula: about damage x 0.65 + 6 frames, times modifiers — [SmashWiki](https://www.ssbwiki.com/Hitlag) [excerpt; the text was partly unclear]
- An academic review says hit stop is used to underline events that matter for play — [arXiv 2011.09201](https://arxiv.org/pdf/2011.09201) [excerpt]

**Many small effects**
- "The Art of Screenshake" (Jan Willem Nijman, Vlambeer) shows a plain shooter improved by about 30 small changes; "Juice it or lose it" (Jonasson and Purho, 2012) does the same with Breakout — [Kenney](https://kenney.nl/learn/must-see-videos-for-indie-developers), [Game Feel lecture, Univ. Bayreuth](https://medienwissenschaft.uni-bayreuth.de/wp-content/uploads/GxD-10-Game-Feel.pdf) [excerpts]

**Ball physics that serve the player**
- FACT from a community analysis: Rocket League adds a second, more predictable push to the ball on every car hit, on top of normal physics, without pushing the car back — [Samuel Mish](https://samuelpmish.github.io/rocket_league/ball_simulation_3) [excerpt]

**Input buffering**
- An early press is stored for a short time and fires at contact. Tutorials suggest about 6 frames for buffers and 50-100 ms for hit stop — [Kinda Technical](https://kindatechnical.com/game-development/input-buffering-coyote-time-and-game-feel.html) and similar tutorials [excerpts]. These are tutorial values, not developer standards.

**Timing skill on the basic button**
- Battle League rewards releasing the shot exactly at a full meter, and one-touch shots as the ball arrives — [Twinfinite](https://twinfinite.net/2022/06/how-to-perfect-shot-in-mario-strikers-battle-league/) [excerpt]

### Inferences

**Starting recipe (test and tune; all numbers are suggestions)**

| Moment | Freeze | Camera | Sound / vibration | Other |
|---|---|---|---|---|
| Pass | none | none | soft tap | trail in team colour |
| Normal shot | 30-50 ms | tiny kick in shot direction | sharp thump | ball stretch, dust |
| Perfect shot | 80 ms | small zoom | extra "ping" | coloured trail |
| Tackle won | 60-80 ms, victim shakes | small | crunch, short vibration | ball pops loose toward winner |
| Save | 60 ms | small shake | glove slap, crowd "ooh" | keeper bar drops visibly |
| Power shot | 100-120 ms | stronger, once | unique element sound | background dims |
| Goal | 200-300 ms slow motion | push-in to scorer | crowd roar, net sound | under 3 s in total, skippable |

- **Buffer** pass and shoot for 120-150 ms before the ball arrives, so one-touch play works on touch screens. Touch has no physical click, so a larger window than on a controller is reasonable.
- **Aim help:** pull passes toward the best teammate in a cone (about 30 degrees) and shots toward the open corner, but keep the direction the player chose.
- **Never freeze the input:** keep reading the stick during hit stop. In online play, do hit stop as a visual effect only.
- Offer a "reduce shake" option.

### Gaps
- No developer source found that gives hit-stop or camera values for a football game specifically. No measured effect of game feel on retention was found.

---

## 6. How many action buttons do successful mobile action games use?

### Takeaway
Football games on phones work with a joystick and about three context buttons whose meaning changes between attack and defence. Brawl Stars uses an attack stick, a Super stick and a gadget button. Joystick + Pass, Shoot, Sprint and one Power button (four in total) is in line with the market; more is a risk.

### Cited Findings
- Dream League Soccer (2021 version): joystick plus three buttons covering pass, shoot, press and tackle — [App Store](https://apps.apple.com/app/1462911602) [excerpt; exact page uncertain]
- FC Mobile (2023-24 era guides): Pass, Shoot, Sprint & Skill in attack; Sprint & Tackle, Slide, Switch in defence. Holding, tapping and swiping the same button give different actions — [EA button controls](https://www.ea.com/news/gameplay-guide-button-controls), [FIFPlay](https://fifplay.com/fc-mobile-controls) [excerpts]
- Brawl Stars: movement stick, Attack stick (tap = auto-aim, drag = manual aim, drag back to centre = cancel), Super stick when charged, Gadget button that cannot be aimed — [Brawl Stars Wiki](https://brawlstars.fandom.com/wiki/Mega_Box) and [Pocket Gamer beginner guide](https://www.pocketgamer.com/brawl-stars/brawl-stars-tips-and-tricks-a-guide-for-the-beginner-brawler/) [excerpts]
- Brawl Stars began in portrait with tap-to-move, then changed to landscape with joysticks during a 522-day soft launch — [Wikipedia](https://en.wikipedia.org/wiki/Brawl_Stars) [read]. Its GDC 2019 talk says much prototyping went into making controls simple for touch; the team was choosing between two schemes and ended with a third — [Game Developer](https://gamedeveloper.com/design/video-designing-the-control-and-progression-schemes-of-i-brawl-stars-i-), [GDC Vault](https://gdcvault.com/browse/gdc-19/play/1025751) [excerpts]
- Research: touch controls perform worse than physical ones, probably because there is no tactile feedback; on-screen controls also cover the picture — [MacKenzie et al., York University](https://www.yorku.ca/mack/ec2017.html), [HCII 2022 study](https://www.yorku.ca/mack/hcii2022a.html) [excerpts; which paper holds which claim should be checked]

### Inferences
- **Suggested layout (landscape):** left thumb: floating joystick (appears where the thumb lands). Right thumb: big Shoot, medium Pass, small Sprint, and Power as a separate ring button that is grey until charged.
- **Context change without the ball:** Shoot becomes Tackle, Pass becomes Switch player, Sprint stays. Change icon and colour clearly.
- **Tap vs. hold:** tap Pass = short, hold = through ball; tap Shoot = quick shot, hold = charged shot with a perfect-release zone. This adds depth without new buttons.
- **Power:** tap = automatic best target; drag = aim; drag back = cancel (Brawl Stars pattern).
- Consider auto-sprint when the stick is at full tilt; this frees one button for beginners. Test it, because sprint is also the stamina decision.

### Gaps
- No study was found that measures the best number of action buttons for mobile games. No complete current button count for FC Mobile or DLS 2026 was confirmed.

---

## 7. Priority list for a small team (research-based suggestions)

### Takeaway
Fix the core match first (AI roles, passing, tackle cost, feel). Powers and modes come after. Rocket League's history of cutting features supports this order.

### Cited Findings
- Rocket League's team removed power-ups, mini-games and an open world and kept the core — [Wikipedia](https://en.wikipedia.org/wiki/Rocket_League) [read]
- Thin content was the main complaint against Battle League even though its core was praised — [Wikipedia](https://en.wikipedia.org/wiki/Mario_Strikers:_Battle_League) [read], so the core alone is not enough for long-term play.

### Inferences

| # | Mechanic | Why | Effort (estimate) |
|---|---|---|---|
| 1 | One chaser + outlet + runner roles | stops "bee swarm", makes passing possible | medium |
| 2 | Pass safety check + AI passes to human | biggest fix for teammate frustration | low |
| 3 | Input buffer + aim help | touch controls feel responsive | low |
| 4 | Tackle with cost and visible warning | stops spam | low |
| 5 | Hit stop, sound, net and crowd on goals | cheap, very visible | low |
| 6 | Visible keeper stamina | rewards pressure, reduces 0-0 | low |
| 7 | Perfect-release shot | skill depth on an existing button | low |
| 8 | Power meter filled by football actions | links heroes to play | medium |
| 9 | "Next goal wins" with a changing pitch | dramatic finish | low |
| 10 | AI styles by weights | variety from one code base | low |
| 11 | Element tag reactions | combos without 45 special cases | medium |

**Metrics to log per match:** time to first shot, shots, goals, passes completed, share of matches level at 90 s, power uses, share of goals from powers, tackles tried vs. won, longest time without a touch for the human. Reasonable first targets to test: first shot within 10 s, human touch at least every 6-8 s, fewer than half of goals from powers.

### Gaps
- The targets above are not from published data; no public benchmark for 90-second 3v3 matches was found.
