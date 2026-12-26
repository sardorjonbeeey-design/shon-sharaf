# Difficulty, AI opponents and onboarding for a mobile arcade football game

**Method caveat for the report writer.** Direct page fetching was blocked in this session, so findings come from search-tool extracts and abstracts of the linked pages, not from reading full papers. Check any figure against the source before quoting it publicly. Labels: **[E]** = measured evidence (study, experiment, telemetry). **[P]** = practitioner statement, official documentation or developer account. **[W]** = weak (guide site, forum, vendor blog, secondhand). Everything under "Inferences" is my own reasoning, including all proposed tuning values: they are starting points to test, not published standards.

## 1. Human reaction times on touch screens, input delay, and AI reaction times

### Takeaway
Adults need about 0.23 s for the simplest reaction and about 0.55 s when they must choose between responses; a phone adds roughly 0.035-0.14 s or more. A bot that reads game state perfectly 5 times per second reacts in 0-0.2 s with no input delay, so it is several times faster than a beginner. Its 70% win rate says little about human win rate.

### Cited Findings
- [E] Simple visual reaction time: mean about 231 ms in 1,469 adults aged 18-65, about 213 ms after subtracting the ~18 ms the test hardware added (2015) — [secondary summary](https://myreactiontimetest.com/average-reaction-time/); original: [Woods et al. 2015](https://www.semanticscholar.org/paper/Factors-influencing-the-latency-of-simple-reaction-Woods-Wyma/54fad4cfb072981d4f500be8c0d41ce920d9607b)
- [E, via W] Choice reaction time in the companion study: mean 550 ms (SD 72 ms) in 1,466 adults — [BlinkBench summary](https://www.blinkbench.com/guides/choice-vs-simple-reaction-time). The paper cites a related study with a 556 ms mean, which is consistent — [Woods et al. 2015, Frontiers](https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2015.00193/full)
- [E] Choice reaction time slows with age by about 2.8 ms per year — [Woods et al. 2015](https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2015.00193/full)
- [E] In a first-person capture-the-flag game, humans took 559 ms to tag a newly appeared opponent and agents 258 ms; tagging accuracy was 48% for humans and 80% for agents (2018-19) — [arXiv 1807.01281](https://arxiv.org/pdf/1807.01281); [secondary article with accuracy figures](https://medium.com/data-science/deepminds-playing-capture-the-flag-with-deep-reinforcement-learning-a9f71256442e)
- [E] Slowing an AI does not by itself make it beatable: agents with a built-in 267 ms delay still beat people, and strong humans won only 21% of games. Accuracy and reaction time were "only one factor" — [Google DeepMind](https://deepmind.google/blog/capture-the-flag-the-emergence-of-complex-cooperative-agents/)
- [E] A fighting-game AI team added an average 230 ms delay so the AI would have no unfair advantage over professionals. That is a level for experts, not for Easy — [arXiv 1904.03821](https://arxiv.org/pdf/1904.03821)
- [P] An Electronic Arts-linked paper notes that an opponent with an unreasonably fast reaction time is judged unfair rather than challenging — [Winning Isn't Everything, arXiv 1903.10545](https://arxiv.org/pdf/1903.10545)
- [E] Touchscreen device latency is commonly reported as 50-200 ms, against simple reaction times of 200-300 ms — [device-latency paper, PMC9918597](https://pmc.ncbi.nlm.nih.gov/articles/PMC9918597)
- [E, via W] A 2023 study of 26 smartphones is quoted as finding 35-140 ms — [secondary summary](https://canyouclickit.com/mobile/average-reaction-time-mobile); study: [PubMed 35953659](https://pubmed.ncbi.nlm.nih.gov/35953659/)
- [E] A NASA high-speed-video test found 80 ± 20 ms between finger contact and software detection (2016) — [NASA NTRS](https://ntrs.nasa.gov/citations/20160000581)
- [E, vendor, 2019 devices, 3 taps per test] PUBG Mobile on an iPhone XS Max: 82-88 ms touch latency in game; a visually heavier variant took about 12-15 ms longer — [GameBench](https://blog.gamebench.net/touch-latency-benchmarks-iphone-xs-max-galaxy-note-10)
- [E] Selecting a moving target gets worse roughly linearly between 50 and 300 ms of delay, with performance falling about 4-fold over that range (mouse study, 2019) — [Claypool, Cockburn, Gutwin](https://www.researchgate.net/publication/333860637_Game_input_with_delay_moving_target_selection_parameters)
- [E, secondhand] Fast targets are affected by delays as low as 50 ms; slow targets tolerate about 150 ms — [WPI thesis citing Long & Gutwin](https://digital.wpi.edu/downloads/0v838386j)

### Inferences
- **Reaction budget.** Human: ~0.55 s choice + ~0.05-0.14 s phone delay ≈ **0.6-0.7 s** from event to effect, for an attentive adult. Moving a thumb to another button, looking for it, and not knowing the rules add more. Test bot: 0-0.2 s (mean 0.1 s). The bot is roughly 6 times faster on average, and also has perfect state reading, no missed taps, no wrong button and full rules knowledge.
- **Proposed AI reaction delay** (from event to start of response; vary by ±25-30%, re-roll per event):

| Behaviour | Easy | Medium | Hard |
|---|---|---|---|
| Defender reacts to a turn, pass or loose ball | 0.70-0.90 s | 0.45-0.60 s | 0.28-0.40 s |
| Time an opponent waits near the ball carrier before a tackle | 0.9-1.2 s | 0.5-0.7 s | 0.25-0.4 s |
| Goalkeeper reaction to an ordinary shot | 0.45-0.60 s | 0.30-0.40 s | 0.20-0.28 s |

- Do not go below about 0.20-0.25 s at any level; that is where AI starts beating human physiology.
- Reaction delay alone is not enough. Also reduce speed, tackle success, number of pressing opponents and shot accuracy.
- Slower ball and opponents help twice: they give more time and reduce the damage from phone delay.
- Every defensive threat the player must answer needs a visible warning of at least ~0.6-0.7 s on Easy. A shorter warning cannot be answered by a typical beginner.
- Remove avoidable input delay: act on touch-down, not touch-up; no click delay; keep the frame rate steady.

### Gaps
- No clean study was found of simple versus choice reaction on current smartphones during a game.
- No reaction-time data was found for children or for first-time players of touch football games.
- The 550 ms figure is a specific lab task. Two-option choices are faster and richer game scenes slower.

## 2. Win rate in the first matches, and easy bots

### Takeaway
No credible public benchmark gives the "right" first-match win rate. The best evidence (large experiments) says easier is better for motivation early on, and many competitive mobile games quietly give newcomers bot matches they are likely to win. A target of 80-90% wins in the first three matches is a sensible design choice, not a proven number.

### Cited Findings
- [E] Randomly assigning 20,000+ learners to versions of an educational maths game: in almost all cases raising difficulty reduced motivation; novelty and suspense raised it (2017) — [Is Difficulty Overrated?](https://www.researchgate.net/publication/313477156_Is_Difficulty_Overrated_The_Effects_of_Choice_Novelty_and_Suspense_on_Intrinsic_Motivation_in_Educational_Games)
- [E] When difficulty was unlabelled or assigned at random, the easiest games motivated most. When players chose a labelled difficulty themselves, moderate was most motivating — [Lomas, large-scale experiments](https://www.researchgate.net/publication/282251834_Optimizing_Motivation_and_Learning_with_Large-Scale_Game_Design_Experiments); [later summary of the pattern](https://www.researchgate.net/publication/331350307_Difficulty_and_self-efficacy_An_exploratory_study)
- [E] A separate educational-game study found easier problems gave more engagement but less learning — [Papoušek & Pelánek](https://www.fi.muni.cz/~xpelanek/publications/its-target-difficulty.pdf)
- [E] In a mobile puzzle game, players were more likely to churn on levels with a low pass rate — [Roohi et al. 2020](https://arxiv.org/pdf/2008.12937)
- [E] Median mobile game keeps about 22% of new players on day 1, just under 4% on day 7 and under 1% on day 30 (GameAnalytics 2026 report, 16,000+ games) — [summary with source](https://futigo.io/insights/mobile-game-retention-benchmarks-2026)
- The same review states it found **no** published 2025 or 2026 benchmark for tutorial completion or first-level failure rate — [Futigo](https://futigo.io/insights/mobile-game-retention-benchmarks-2026)
- [W] Early bot matches are common: Call of Duty: Mobile reportedly mostly bots until around level 10 — [Android Central](https://www.androidcentral.com/does-call-duty-mobile-have-bots); PUBG Mobile only bots in the first couple of matches (2018) — [GameSpot](https://www.gamespot.com/articles/pubg-mobile-heres-why-you-keep-winning-maybe/1100-6457532/)
- [P/W] Marvel Snap uses bots to teach, to speed matchmaking and to hand out rank currency; guides disagree on whether guaranteed bots end near rank 20 or 30 (~2022-23) — [Gameranx](https://gameranx.com/features/id/402036/article/marvel-snap-how-to-know-if-youre-playing-against-a-bot/); [Attack of the Fanboy](https://attackofthefanboy.com/guides/marvel-snap-bots-list-and-how-to-recognize-them/)
- [W] Matchmaking analysts say players who win more than they lose are more often retained, and suggest bots for newcomers. This is correlation — [Naavik](https://naavik.co/digest/guide-to-matchmaking/)
- [W] Counter-example: some Naraka: Bladepoint players were put off on learning their first match was bot-only — [GamesRadar](https://www.gamesradar.com/naraka-bladepoint-bot-matches-coming-as-a-surprise-to-confused-fans)
- [W] Protected early matches can mislead players about their level and cause a drop when protection ends; judge by day-14 and day-30 retention, not week-one wins — [Bruin, vendor guide](https://getbruin.com/use-cases/mobile-gaming/negative-social-proof-in-matchmaking/)
- [E, limited transfer] The "85% rule": learning was fastest at about 85% success for gradient-descent learners on simple yes/no tasks (2019). It is not a win-rate rule for games — [Wilson et al., Nature Communications](https://www.nature.com/articles/s41467-019-12552-4)

### Inferences
- **Proposed human targets** (match result, real first-time players):

| Situation | Win | Lose | Other target |
|---|---|---|---|
| Match 1 (guided or protected) | ≥ 90% | ≤ 5% | First goal within ~20-25 s; ≥ 95% score at least once |
| Matches 2-3 on Easy | 80-90% | ≤ 10% | ≥ 2 goals per match |
| Easy after 5+ matches | 85%+ | | |
| Medium after ~10 matches | 55-65% | | |
| Hard | 30-45% for practised players | | |

- **Goals needed to reach those rates** (my calculation; assumes goals arrive independently, Poisson):

| Player goals : opponent goals per match | Win | Draw | Lose | Player scores 0 |
|---|---|---|---|---|
| 1.5 : 1.0 | 49% | 26% | 25% | 22% |
| 2.0 : 1.0 | 61% | 21% | 18% | 14% |
| 2.5 : 0.7 | 77% | 15% | 8% | 8% |
| 3.0 : 0.7 | 83% | 11% | 6% | 5% |
| 3.0 : 0.5 | 87% | 10% | 4% | 5% |

- So Easy should be tuned towards about **3 player goals and 0.5-0.7 opponent goals per 90 s for real beginners**. In a short match, low scoring creates many draws, and a beginner may feel a draw as failure.
- Start new players on Easy automatically. Because labels change expectations, avoid humiliating names; losing on something called "Easy" is worse than losing on "Street" or "Friendly".
- Offline AI opponents presented honestly as AI avoid the "fake human" backlash.

### Gaps
- No randomised public study of first-match win rate in sports games was found. The strong experiments come from educational and puzzle games.

## 3. Dynamic difficulty adjustment (DDA)

### Takeaway
Evidence for helping struggling players is good, including a very large field experiment, though effects on enjoyment are mixed. Hidden help is common; disclosure often does no harm. The real risk is players believing that a competitive match is rigged.

### Cited Findings
**For**
- [E] Randomised field experiment, 300,000+ players, 12 weeks, free-to-play puzzle game: easier play for players at risk of leaving raised engagement and retention. Immediate purchases fell, but the retention gain outweighed this over time (IJRM 2025) — [paper](https://www.evaascarza.com/Ascarza_Netzer_Runge_IJRM25.pdf); [Columbia brief](https://business.columbia.edu/research-brief/digital-future/easier-games-more-revenue)
- [E] The help was small and graded by activity: 20+ rounds in the last 7 days = no change; 15-19 rounds = one step easier, a 10% higher chance of a favourable board — [web appendix](https://www.evaascarza.com/Ascarza_Netzer_Runge_IJRM25_Web_Appendix.pdf)
- [E] The authors found nobody harmed in their high-risk sample, but expect that oversimplifying could backfire with challenge-seekers — [paper](https://www.evaascarza.com/Ascarza_Netzer_Runge_IJRM25.pdf)
- [E] Meta-analysis on flow: DDA effect size 0.78; personalised difficulty 1.19 — [Flow in video games](https://hal.science/hal-04169163)

**Mixed or against**
- [E] Review of adaptive game AI: 13 of 17 studies favoured the adaptive agent and 4 were mixed; for enjoyment specifically only 7 of 13 favoured it. A balanced score does not guarantee a better experience (2025) — [IEEE review](https://ieeexplore.ieee.org/document/11810616/)
- [E, secondhand] In one racing study traditional rubber banding gave less suitable challenge than no balancing — [handicapping review](https://dl.acm.org/doi/full/10.1145/3785476?af=R)

**Hidden versus visible**
- [E] Shooter study of expert-novice pairs (reported as 42 pairs): awareness of assistance did not harm the experience; the benefit of a more even game mattered more (2016) — [Depping et al.](https://dl.acm.org/doi/10.1145/2858036.2858156)
- [E] Conflicting result, dance exergame between two people: explicit balancing lowered self-esteem and relatedness; hidden balancing raised self-esteem and narrowed scores without changing who won (2014) — [CHI 2014](https://dl.acm.org/doi/10.1145/2556288.2556963)
- [E] Merely telling players the game adapts can change their experience even when it does not adapt; disclosure did not appear to interfere with it (2019) — [Denisova & Cairns](https://www-users.york.ac.uk/~pc530/pubs/Denisova_EntCom19.pdf)
- [E] Racing: balancing help was preferred by novices and experts, made novices feel more competitive and did not reduce experts' experience (2014) — [Cechanowicz et al.](https://www.researchgate.net/publication/301429247_Improving_player_balancing_in_racing_games). Several small aids together reportedly worked best and were less noticeable for their effect (secondhand, same work).

**Risk when players suspect it**
- [P] November 2020 class action alleged EA used patented DDA in FIFA, Madden and NHL to sell packs; players call it "scripting" or "momentum" — [Slate](https://slate.com/technology/2020/12/electronic-arts-fifa-madden-nhl-lawsuit-dynamic-difficulty-adjustment.html)
- [P] EA said the technology was never in those games and never will be — [PCGamesN](https://www.pcgamesn.com/fifa-21/scripting). The suit was dropped after EA gave plaintiffs technical information and access to engineers — [VGC](https://www.videogameschronicle.com/news/ea-loot-box-lawsuit-dropped-after-company-convinces-lawyers-it-doesnt-adjust-difficulty/). The belief therefore caused damage without being proven.

### Inferences
- **Recommended form:** one-directional help on Easy (and optionally Medium), changed mostly **between** matches, in small steps, never touching Hard or any ranked/leaderboard mode.
  - After 1 loss, or a match with 0 goals: one step easier. After 2 losses in a row: two steps. After 2 wins by 3+ goals: one step back, never above the base level.
  - One step ≈ AI reaction +10%, AI speed -3%, tackle success -10% (relative), keeper reach -5%. Maximum 3 steps.
  - In-match mercy on Easy: if the player trails by 2, reduce AI pressing by one attacker and AI shot accuracy; if there is no player goal by 45 s, make the keeper weaker.
- Help by changing opponents' **decisions** (hesitate, press less, choose a worse shot) rather than ball physics. A ball that visibly bends or a keeper that freezes is what players call scripting.
- Avoid symmetrical rubber banding that punishes a winning beginner. It removes the feeling of skill.
- Tell the truth in simple terms if asked, for example a settings line "Adaptive help: On/Off".
- Do not link help to purchases or ads.

### Gaps
- Exact percentage lifts from the 300,000-player experiment were not visible in extracts; they are in the paper.
- No study of DDA in short mobile football matches was found.

## 4. Concrete assists in sports and action games

### Takeaway
Commercial games stack many small, mostly invisible aids. For 3v3 football, limiting simultaneous pressers, assisted passing and shooting, automatic player switching, a beatable keeper and input buffering look most valuable.

### Cited Findings
**EA SPORTS FC**
- [W] FC 27 has seven CPU levels from Beginner to Ultimate. Higher levels improve decisions, reactions, positioning, passing, defending and chance creation — [FIFPlay](https://www.fifplay.com/fc-27-difficulty-levels/). Seven levels means several exist below the ordinary one.
- [P] Control schemes in FC 26: Classic, Alternate, Two Button and One Button. The last two automate some actions; Simplified Skill Moves can be switched on — [EA accessibility page, FC 26](https://www.ea.com/able/resources/ea-sports-fc/fc-26)
- [P] FC 24 lists assistance for ground pass, shot, cross, lob and save, and auto-switching choices from Manual to Automatic, including "On Air Balls and Loose Balls" — [EA accessibility page, FC 24](https://careers.ea.com/able/resources/ea-sports-fc/fc-24)
- [P] Sliders let players tune error separately for user and CPU, plus tackle assistance that makes tackles more forgiving — [EA pitch notes, FC 26](https://www.ea.com/en/games/ea-sports-fc/fc-26/news/pitch-notes-fc26-gameplay-deep-dive)
- [W] Beginner guides suggest assisted shooting and passing with timed finishing off — [EpicCarry, FC 25](https://epiccarry.com/blogs/ea-fc-25-meta-controller-settings/)

**Public complaints about difficulty (forum posts, not data)**
- [W] The most repeated complaint is an abrupt jump between neighbouring levels, not absolute hardness: "Professional too easy, World Class too hard" — [EA Forums thread A](https://forums.ea.com/discussions/fc-26-feedback-en/ai-difficulty-needs-to-be-rebalanced---pro-too-easy-wc-too-hard-/13064386); [thread B](https://forums.ea.com/discussions/fc-26-feedback-en/world-class-and-professional-difficulties-gap/13441823)
- [W] Others say the top levels are too easy — [EA Forums](https://forums.ea.com/discussions/fc-26-feedback-en/ultimate-and-legendary-difficulty-are-way-too-easy-in-fc-26/12699956)
- [W] FC Mobile complaints name bad first touch, unresponsive teammates and delay when the button changes from pass to switch — [thread](https://forums.ea.com/discussions/fc-mobile-general-discussion-en/fc-mobile-controls/12979372); [first-touch thread](https://forums.ea.com/discussions/fc-mobile-general-discussion-en/first-touch%F0%9F%98%A5/12985063)

**Limited simultaneous attackers**
- [P] Kingdoms of Amalur: Reckoning used a grid around the player with attack slots and a capacity (an example uses 4), and rotated which enemies held slots — [Beyond the Kung-Fu Circle](https://doczz.net/doc/8501282/beyond-the-kung-fu-circle)
- [W] Token systems: an enemy must claim a token before attacking and release it afterwards; reported for DOOM (2016) secondhand — [StraySpark](https://www.strayspark.studio/blog/attack-token-system-ue5-group-combat-that-feels-fair). The maximum number of simultaneous attackers is described as critical for balance — [Tuts+ battle circle](https://code.tutsplus.com/battle-circle-ai-let-your-player-feel-like-theyre-fighting-lots-of-enemies--gamedev-13535t)

**Hidden kindness**
- [P] BioShock: enemies' first shots at the player always missed; at the last point of health the player was invulnerable for a second or two, to create a close call (2017 thread) — [Game Developer](https://www.gamedeveloper.com/design/tricks-of-the-trade-devs-reveal-how-their-games-fool-players); [TheGamer](https://www.thegamer.com/video-games-hidden-secret-gameplay-mechanics/)
- [P, code constant] Celeste coyote time: 0.1 s (6 frames at 60 fps) — [FeelFrames](https://feelframes.dev/g/celeste-coyote-time). Its input buffer is community-measured at 4-5 frames (67-83 ms) — [FeelFrames](https://feelframes.dev/g/celeste-input-buffer)
- [W] General advice for jump buffers: 100-150 ms — [mygamedesign.com](https://www.mygamedesign.com/what-makes-jump-mechanics-feel-responsive-and-satisfying/)

**Does assistance stop learning?**
- [E] No sign of it in one shooter study: over 14 sessions across five days, aiming assistance did not hinder skill development (2016) — [Does Helping Hurt?](https://dl.acm.org/doi/abs/10.1145/2967934.2968101)

**Goalkeeper**
- [W, hobby project values, unvalidated] One open-source soccer game uses keeper/AI delays of 420, 280 and 160 ms for easy, medium and hard with a per-level base save chance; others scale AI speed, tackle success and shot placement — [example repositories found in search](https://github.com/StarsN/best-soccer-game-20261207); [biesepuluh repo](https://github.com/biesepuluh/soccer-game-makefun). The extract did not make clear which repository holds the 420/280/160 table.
- [W] Tutorial advice: give the keeper a reaction time, a top speed and a guess that can be wrong — [Paprika3D](https://paprika3d.com/docs/guides/make-a-soccer-game)

### Inferences
**Starting values for 3v3 + keeper** (mine; tune by playtest):

| Parameter | Easy | Medium | Hard |
|---|---|---|---|
| Opponents allowed to press the ball carrier | 1 | 1, second joins after ~1.5 s | 2 |
| AI outfield speed vs player's | 80-85% | 92-95% | 100% |
| AI speed with the ball vs player's sprint | 75-80% | 88-92% | 95% |
| AI tackle success on a reachable attempt | 25-35% | 50% | 65-70% |
| Protection after the player receives the ball | 0.8-1.0 s | 0.4 s | 0.15 s |
| Minimum gap between AI tackle attempts | 1.5-2.0 s | 1.0 s | 0.6 s |
| Pass assist cone (each side of stick) | 40-45° | 25-30° | 12-15° |
| Shots pulled on target, away from keeper | strong; ≥ 85% on target | moderate; ~70% | light |
| Keeper save rate, decent shots inside the area | 35-45% | 55-65% | 70-75% |
| AI shots on target | 35-45% | 55-60% | 70% |
| AI minimum time in possession before shooting | 3 s | 1.5 s | none |
| Input buffer (pass/shoot pressed early) | 200-250 ms | 150 ms | 120 ms |
| Late grace after losing the ball (pass/shot still counts) | 120-150 ms | 100 ms | 60-80 ms |
| Auto-switch to nearest useful defender | always | loose balls + on pass | optional |

- **Pressing tokens:** 1 token on Easy. Holder approaches, waits at ~1.5-2 m, shows a clear wind-up of ≥ 0.6 s, attempts, releases. Non-holders mark or drift at a visible distance.
- After an automatic switch, keep the old stick direction for ~200-300 ms and lock further switches for ~0.5 s, so the player does not run the wrong way.
- When possession changes, buttons change meaning. Ignore or re-map presses for ~200-250 ms so an intended "shoot" does not become a "slide tackle".
- Copy the first-shot rule: on Easy the AI's first shot misses or is saved, and the player's first on-target shot in match 1 gets a strongly reduced keeper.
- Teammates should cover defence by themselves on Easy; beginners rarely defend deliberately.
- Keep even steps between levels: change all parameters a little, not one a lot. Aim for a 20-25 point win-rate drop per level.
- A keeper that is beaten looks better if he dives and just misses than if he stands still.

### Gaps
- EA does not publish numeric per-level AI values; none were found.
- No controlled study was found that isolates pass assist or auto-switching in football games.
- The Amalur source is a third-party copy of slides, and the DOOM claim is secondhand.

## 5. Teaching controls, first session, and number of buttons

### Takeaway
Teach by doing, one action at a time, in the real game, with very few words. Touch controls are measurably harder than physical ones, so a beginner should start with a joystick plus one or two large buttons.

### Cited Findings
- [E] 45,000+ players, 8 tutorial designs, 3 games: tutorials raised play time by up to 29% and progress by up to 75% in the most complex game (Foldit), but had no significant effect in two simpler games (2012) — [Andersen et al., CHI 2012](https://grail.cs.washington.edu/projects/game-abtesting/chi2012/)
- [E] Help shown in context raised play time 16% and progress 40% in the complex game only — [same paper](https://grail.cs.washington.edu/projects/game-abtesting/chi2012/chi2012.pdf)
- [E, small sample: 40 recruited, 30 analysed in one version] In a simple mobile game a tutorial improved flow and intention to continue for non-experts and did nothing for experts (2020) — [Passalacqua et al.](https://www.mdpi.com/2414-4088/4/3/41)
- [P] Plants vs. Zombies (GDC 2012): blend the tutorial into the game and make it not feel like a tutorial — [Game Developer](https://www.gamedeveloper.com/design/gdc-2012-10-tutorial-tips-from-i-plants-vs-zombies-i-creator-george-fan)
- [P, secondhand] Same talk: better to have the player do than read; spread teaching over many levels; at most about eight words on screen — [WN Hub](https://wnhub.io/news/other/item-5168)
- [E] Virtual versus physical buttons in the same commercial game: 150% more character deaths on the touch phone (2010, small study) — [Carleton](https://www.csit.carleton.ca/~rteather/pdfs/fp2010.pdf)
- [E] Virtual controls lack tactile feedback, so fingers miss buttons and slide off virtual joysticks, and thumbs hide part of the screen (2017) — [Carleton/York](https://www.csit.carleton.ca/~rteather/pdfs/ec2017.pdf)
- [E, student thesis] In simple tasks touch matched a physical controller, but rapid repeated actions produced more errors — [Aalborg](https://projekter.aau.dk/projekter/files/77248516/rapport.pdf)
- [E] Thumb targets should be at least 9.2 mm for single taps and 9.6 mm for repeated tasks; gains levelled off above 11.5 mm (2006) — [Parhi et al.](https://www.microsoft.com/en-us/research/wp-content/uploads/2006/01/parhi-mobileHCI06.pdf). Those were still targets, seated users; play is harder.
- [P] Super Mario Run deliberately limited itself to one-finger tapping (2016) — [TechCrunch](https://techcrunch.com/2016/12/07/super-mario-run/)
- [P] EA offers One Button and Two Button schemes in FC 26, evidence that a major football game sees full controls as too much for some players — [EA](https://www.ea.com/able/resources/ea-sports-fc/fc-26)

### Inferences
- **How many buttons?** No hard published limit was found. Recommendation: joystick + **2 context buttons** on Easy (attack: Pass, Shoot; defence: Switch, Tackle), a third (sprint or skill) unlocked after 2-3 matches, and at most 4 visible. Sprint can be automatic on Easy when the stick is fully pushed.
- Main button 14-18 mm, secondary ≥ 11.5 mm, with ≥ 3 mm gap and a touch area larger than the picture. A floating joystick that appears under the thumb with a small dead zone (~10-15%) prevents "lost stick" errors.
- **First-session script (under 60 s to first goal):**
  1. No menu, straight onto the pitch. "Drag to run" — player collects the ball, no opponents (~5 s).
  2. "Tap to shoot" — near an open or very weak goal, success guaranteed (~10 s). Full goal celebration.
  3. "Tap to pass" — one slow opponent blocks, teammate free, then finish (~15 s).
  4. Straight into the protected first 90 s match. Defence is mostly automatic; Tackle is prompted the first time the opponent has the ball close by.
  5. Skill moves, sprint and timing only from match 2-4, one per match.
- Each prompt: ≤ 8 words, icon or moving hand, disappears after one successful use, returns only if unused for ~8-10 s or misused twice. Always allow skipping.
- Consider slowing time to 40-60% for the first shot and first tackle prompt.
- Make early success feel earned: strong sound, haptics, replay, and praise naming the action ("Great pass!"). Do not display that help was given.

### Gaps
- No public first-session completion data from comparable football games was found.
- No controlled study on the number of on-screen buttons in action games was found.

## 6. Modelling a beginner with a bot, and testing with real people

### Takeaway
A bot can compare builds and catch regressions, but its win rate only means something after calibration against real players. Build a deliberately bad, slow, inconsistent bot, then run small observed tests (about 5 people per round, fixing in between) and check rates with much larger telemetry samples.

### Cited Findings
- [E] King trained agents on human play so they act like people; this predicted average level difficulty better than their earlier method, at a fraction of the computing time (2018) — [Gudmundsson et al.](https://www.gwern.net/doc/reinforcement-learning/imitation-learning/2018-gudmundsson.pdf)
- [E] AI-agent simulations predicted pass and churn rates in a commercial mobile game better when a *population* of players with differing skill and persistence was simulated — [Roohi et al. 2020](https://arxiv.org/pdf/2008.12937)
- [E] The agent's best-case runs can correlate more strongly with human data than its average runs; the hardest levels remained the worst predicted, and the authors said their agents were not yet human-like enough (2020-21) — [Roohi et al. 2021](https://arxiv.org/pdf/2107.12061)
- [E] Recent human-like agent work draws reaction delays from a skewed distribution, limits action frequency (refractory period ~120-150 ms) and limits perception, rather than using one fixed delay — [arXiv 2610.31726](https://arxiv.org/pdf/2610.31726)
- [E] Resampling a 60-person usability test: random groups of 5 found 85% of problems on average, but the worst group only 55%. Groups of 10 averaged 95%, minimum 82% (2003) — [Faulkner](https://pubmed.ncbi.nlm.nih.gov/14587545/)
- [P] RITE method: fix a problem as soon as it is seen, then test the fix with the next participants. Created at Microsoft Games Studios around Age of Empires II (2002) — [Wikipedia](https://en.wikipedia.org/wiki/RITE_Method)
- [W] Industry advice for first-time-experience tests varies: 10-15 players per profile, or 5-8 per segment; numeric surveys 60 to 150-250 — [PlayRuo](https://playruo.com/blog/remote-game-playtesting-definitive-guide); [MY.GAMES](https://medium.com/my-games-company/studying-players-ux-research-methods-and-practices-df02e3a944ed). Small samples cannot tell how widespread a problem is — [Antidote](https://antidote.gg/making-your-playtest-data-count/)

### Inferences
**Why 70% bot wins can coexist with "far too hard".** The bot measures how winnable the match is for someone who already knows everything and reacts in ~0.1 s. Beginners differ in at least five ways: slower, inaccurate, unaware of rules, distracted, and unable to use two thumbs independently.

**Proposed bot profiles** (run ≥ 1,000 matches each):

| Property | Beginner | Average | Skilled (≈ today's bot) |
|---|---|---|---|
| Delay event → action (skewed) | median 0.8 s, sometimes 1.5 s+ | median 0.5 s | median 0.25 s |
| Decisions per second | 1-1.5 | 2-2.5 | 4-5 |
| Direction error (SD) | 25-30° | 12-15° | 5° |
| Wrong or missed button | 20-25% | 8-10% | 2% |
| Does nothing for 1-2 s | about every 8-10 s | every 25 s | never |
| Sees | ball + own player only | + nearest teammate/opponent | everything |
| Passing | 15-20% of good chances | 50% | optimal |
| Defending | chases ball, mistimes 60% of tackles | mistimes 35% | optimal |
| Shoots | too early / from anywhere | in range | best moment |
| Buffered/assisted input | uses the same input path as a human, with +80-100 ms simulated phone delay | same | same |

- Acceptance gates to start with: Beginner bot ≥ 80% on Easy, with ≤ 10% losses and ≥ 95% of matches with a goal. Average bot ≥ 95% on Easy, 55-65% on Medium. Skilled bot 45-60% on Hard. On this logic the present fast bot should win about 95%+ on Easy; **70% indicates Easy is really a medium-to-hard level.**
- Also run a "do-nothing" bot and a "run straight and shoot" bot. The straight-line bot should win over half of Easy matches; the idle bot should lose only by 1-2 goals.
- **Calibrate:** log real beginners (reaction gaps, tap rate, stick error, passes, goals), then adjust the Beginner bot until its goals for/against match theirs. Repeat after major control changes.

**Playtest plan**
1. *Observed tests:* 5 true first-timers per round, 3 rounds, fixes between rounds (15 people). Mix casual and non-gamers, different phone sizes, at least one low-end phone. Say only "please play"; no help. Record screen and thumbs. Each person tests once, because a first time cannot be repeated.
2. *Telemetry beta:* 200+ new players for rates.
3. *What sample size buys* (95% Wilson interval if 80% win is observed; my calculation):

| First matches observed | Plausible true win rate |
|---|---|
| 10 | 49-94% |
| 20 | 58-92% |
| 50 | 67-89% |
| 200 | 74-85% |
| 1,000 | 77-82% |

   Five friends can prove something is confusing or too hard; they cannot prove the win rate is 80%. Repeated matches by one person are not independent, so count people.
4. *Measure:* time to first touch, first shot and first goal; win/draw/loss for matches 1-5; goals for/against; share with zero goals; ball-loss time after receiving; tackles suffered per minute; successful passes; presses that did nothing; wrong-context presses; matches started after a loss versus after a win; voluntary quits mid-match; where the thumb misses buttons.
5. *Ask afterwards (1-5):* "I felt skilled", "I understood why I lost the ball", "The opponents were fair", "I want another match". Then: "What was the hardest moment?"
6. *Red flags:* no goal in match 1; average ball possession < 1.5 s; more than one unexplained ball loss per 10 s; any tester asking which button to press after the second match.

### Gaps
- No published "beginner bot" parameter set for football games was found; the table is an informed starting point.
- Correlation values from the King paper and exact RITE participant counts were not visible in extracts.

## 7. Priority order for the current problem (synthesis)

### Takeaway
Easy is too hard mainly because it was validated by a player who is much faster than people. Fix pressure and keeper first, then controls, then measurement.

### Cited Findings
- The supporting evidence is cited in sections 1-6. The key links are choice reaction ~0.55 s ([Woods et al.](https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2015.00193/full)), easier versions motivating more ([Lomas et al.](https://www.researchgate.net/publication/313477156_Is_Difficulty_Overrated_The_Effects_of_Choice_Novelty_and_Suspense_on_Intrinsic_Motivation_in_Educational_Games)), and AI strength not depending on reaction alone ([DeepMind](https://deepmind.google/blog/capture-the-flag-the-emergence-of-complex-cooperative-agents/)).

### Inferences
1. One presser at a time on Easy, slower opponents (80-85%), and 0.8-1.0 s of protection after receiving the ball.
2. AI reaction 0.7-0.9 s with random variation, and a visible tackle wind-up.
3. Weak Easy keeper and strong shot assist; aim for ~3 player goals and ≤ 0.7 conceded per match.
4. Two context buttons, automatic switching and sprint, input buffering, safe button change at turnovers.
5. Playable 30-second introduction ending in a certain goal, then a protected first match.
6. Rebuild the test bot with Beginner/Average/Skilled profiles; gate Easy on the Beginner bot.
7. Test with 5 new people, fix, repeat three times; then measure 200+ players.
8. Add small between-match help after losses. Do this last, since it can hide a badly tuned base level.

### Gaps
- These priorities are reasoning, not a tested recipe. The current tuning values in the game's code were not inspected as part of this research.
