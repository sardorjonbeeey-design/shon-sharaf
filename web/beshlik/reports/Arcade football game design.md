# Fix Easy first, then find strangers

## One-page summary

**Make Easy truly easy before anything else.** Our own test shows the problem. A simulated beginner, who reacts late and steers imprecisely, won only **5 of 60 matches on Easy**. The average score was 0.7 goals for the player and 2.8 against. The same beginner won 1 of 60 on Normal and 1 of 60 on Hard. Our earlier test player was much faster than a person and won 28 of 40 on Easy. That result hid the problem. Difficulty is being retuned now, so this report gives targets and methods, not final settings.

The plan has four parts:

- **Mechanics:** few buttons, clear roles for teammates, tackles with a cost, and one simple power per hero.
- **Game logic:** only one opponent chases the ball on Easy. Opponents react slowly and show a warning before they tackle. The goalkeeper is beatable.
- **Psychology:** an early goal, fair losses, a fast rematch, and a "my hero" feeling. No tricks and no paid luck.
- **Marketing:** a free browser link plus short goal clips. Buy advertising only after strangers come back by themselves.

### Ranked action list (our suggestions)

| Rank | Do this | Why |
|---|---|---|
| 1 | Retune Easy and check it with the slow "beginner" test player | Beginners almost always lose today |
| 2 | Watch 5 new people play. Fix. Repeat 3 times | A test player cannot show confusion |
| 3 | Start new players on Easy, with a first goal in the first minute | Early success matters |
| 4 | Give AI teammates clear roles and make them pass to the human | Stops everyone running to the ball |
| 5 | Improve button response, aim help, sound and goal effects | Touch screens are hard to control |
| 6 | Give tackles a cost. Show the goalkeeper's tiredness | More skill and more goals |
| 7 | Make hero powers simple, with a warning and an answer | Fair and easy to understand |
| 8 | Record what players do, then test with 100-300 strangers in the browser | Friends give flattering results |
| 9 | Check the game's name and all rights | Cheaper before promotion than after |
| 10 | Run Google's closed test, then release in 1-3 countries | Finds problems at low cost |
| 11 | Pay for ads only if enough players return | Ads cannot fix a weak game |

### How to read this report

Most sources were read only as search extracts, not as full pages. Please treat numbers from them as "probably right".

- **[Measured]** = a study, an experiment or game data. Our own test is also measured.
- **[Fact]** = a published rule, price or piece of game code.
- **[Opinion]** = a view from a developer, reviewer or player.
- **[Our suggestion]** = our own reasoning. It is not proven.
- **[CHECK]** = check the official page before you spend money or fix a date.

## Easy feels hard because our tester was not human

**A real beginner is slow.** [Measured] In a laboratory test, adults needed about **0.55 seconds** to choose between answers ([summary](https://www.blinkbench.com/guides/choice-vs-simple-reaction-time), [similar study](https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2015.00193/full)). Phones add their own delay. One group of 26 phones reportedly added 0.035 to 0.14 seconds ([summary](https://canyouclickit.com/mobile/average-reaction-time-mobile)).

Together, a beginner needs about 0.6 to 0.7 seconds to answer an event. Our old test player checked the game about five times a second, saw everything and never pressed a wrong button. It measured whether an expert could win, not a beginner.

**Slower reactions alone will not fix Easy.** [Measured] In a capture-the-flag game, AI players with a delay of about a quarter of a second still beat people. Strong humans won only 21% of games ([DeepMind](https://deepmind.google/blog/capture-the-flag-the-emergence-of-complex-cooperative-agents/)). Speed, accuracy and the number of attackers also matter.

**The evidence supports an easy start, but it is not from football.** [Measured] In a maths game with over 20,000 learners, more difficulty lowered motivation in almost all cases ([study](https://www.researchgate.net/publication/313477156_Is_Difficulty_Overrated_The_Effects_of_Choice_Novelty_and_Suspense_on_Intrinsic_Motivation_in_Educational_Games)). In a mobile puzzle game, players left more often on levels that few people passed ([study](https://arxiv.org/pdf/2008.12937)). We found no public study of the best first-match win rate for a football game.

### What to change on Easy

[Our suggestion] Change these together, in small steps:

1. **Allow one chaser.** Only one opponent may attack the player with the ball. The others stay back.
2. **Give time after a pass.** Protect the player for a short moment after they receive the ball.
3. **Show the tackle.** The opponent makes a clear movement first. The warning should last at least as long as a beginner's 0.6 to 0.7 second reaction.
4. **Slow the opponents' decisions.** Our research notes disagree on the best delay. One suggests 0.3 to 0.4 seconds for Easy, another 0.7 to 0.9. We would start with the slower range, because beginners are losing so badly. Then test.
5. **Weaken the goalkeeper and help the player's shots.**
6. **Make AI teammates defend.** Beginners rarely defend on purpose.

A 3v3 arcade game called Steel Circus used similar ideas. [Opinion, from its developer] Its bots waited a random time before tackling, so that people could see the warning. Its designer also stopped all bots from running at the ball owner ([developer blog](https://philippseifried.com/blog/?p=27)).

### How to know that it works

[Our suggestion] These are **targets for testing, not results**:

| Player | Level | Target |
|---|---|---|
| Real new player, first match | Easy | Wins about 9 of 10 and almost always scores |
| Real new player, matches 2-3 | Easy | Wins 8-9 of 10 |
| Player after about 10 matches | Normal | Wins 55-65% |
| Practised player | Hard | Wins 30-45% |

For 80-90% wins, Easy needs a typical score near **3 goals for and 0.5 to 0.7 against**. This is our calculation, based on goals arriving at random.

Normal and Hard also need work. One win in 60 on both means the test cannot show any difference between them. [Opinion] In EA's football games, players often complain about a sudden jump between two levels ([EA forum](https://forums.ea.com/discussions/fc-26-feedback-en/ai-difficulty-needs-to-be-rebalanced---pro-too-easy-wc-too-hard-/13064386)). Keep each step small and even.

Use three test players: beginner, average and skilled. Run many matches after every change. Then compare the beginner with real people. **Five friends can show what is confusing. They cannot prove a win rate.** If 8 of 10 new people win, the true rate could still be anywhere from 49% to 94%.

**Extra help after losses should come last.** Some games become easier when a player struggles. [Measured] A 12-week experiment with over 300,000 puzzle players found that easier play for people likely to leave brought more of them back ([paper](https://www.evaascarza.com/Ascarza_Netzer_Runge_IJRM25.pdf)). But hidden help can damage trust. EA faced a lawsuit over this idea. It denied using such a system, and the case was dropped ([VGC](https://www.videogameschronicle.com/news/ea-loot-box-lawsuit-dropped-after-company-convinces-lawyers-it-doesnt-adjust-difficulty/)).

[Our suggestion] Show an "Adaptive help: On/Off" setting. Use it only on Easy, and change it only between matches. Never use it in ranked games, and never connect it to purchases.

## Depth comes from timing and passing, not more buttons

**Short football games need no waiting.** [Fact] Useful examples:

| Game | Length | What we can learn |
|---|---|---|
| [EA FC Rush](https://help.ea.com/help/ea-sports-fc/rush) | 7 minutes in FC 25 | Four people plus an AI goalkeeper |
| [Brawl Ball](https://en.wikipedia.org/wiki/Brawl_Stars) | First to 2 goals, about 2 minutes plus overtime | 3v3 works on phones |
| [Head Ball 2](https://www.levelwinner.com/head-ball-2-guide-2020-update-14-tips-tricks-strategies-to-win-more-matches/) | 90 seconds (2020 guide) | Very short matches exist, but this one is 1v1 |

Ninety seconds is short for 3v3. [Our suggestion] Use walls instead of throw-ins. Have no offside. Keep goal celebrations under three seconds. After a draw, play "next goal wins" for up to 30 seconds.

**Start with two action buttons.** [Measured] In a small 2010 study, players died 150% more often with on-screen buttons than with real ones ([study](https://www.csit.carleton.ca/~rteather/pdfs/fp2010.pdf)). No study tells us the best number of buttons.

[Our suggestion] Use a joystick plus Pass and Shoot. Without the ball, these become Switch Player and Tackle. Sprint starts automatically when the joystick is pushed fully. Add the Power button after a few matches. Later, allow four buttons at most.

Depth can come from the same buttons. Tap for a short pass and hold for a long one. Release the shot at the perfect moment for a better strike. Mario Strikers: Battle League already uses this [shot timing](https://twinfinite.net/2022/06/how-to-perfect-shot-in-mario-strikers-battle-league/).

**AI teammates need jobs, not advanced AI.** [Fact] We read open football game code. It sends one main player to the ball, moves others to good passing places, and checks if an opponent can reach a pass ([Simple Soccer code](https://github.com/luiskarlos/soccer), [Google Research Football code](https://github.com/google-research/football)).

[Our suggestion] With the ball, use a carrier, a safe passing option and a runner. Without it, use a chaser, a pass blocker and a cover player. AI teammates should prefer passing to the human.

**Each hero needs one power that fits in one sentence.** [Opinion] Riot Games, maker of League of Legends, says that stronger powers need stronger answers, usable by everyone ([Riot](https://www.leagueoflegends.com/en-us/news/dev/quick-gameplay-thoughts-may-14/)).

Rocket League's team tried power-ups and removed them because they were distracting ([Wikipedia](https://en.wikipedia.org/wiki/Rocket_League)). So our powers must support football, not replace it.

[Our suggestion] Rules for all ten heroes:

- The power fills slowly with time, and faster with passes, saves and won tackles.
- It starts empty, so each match begins with normal football.
- Every power has the same warning colour and sound each time.
- Any hero can answer it by tackling, blocking or moving away.
- No power is an automatic goal. No element is an automatic win over another.
- Give elements simple tags, such as "wet" or "burning". Then make 4-6 clear reactions. Ten heroes make 45 pairs, which is too many to build by hand.

**Good feel is cheap.** [Our suggestion] Freeze the picture for a tiny moment on a strong hit. Add a net sound and a crowd. Accept a button pressed slightly too early; programmers call this "input buffering". Show a goalkeeper bar that drops with each save, as in [Captain Tsubasa](https://nintendolife.com/reviews/nintendo-switch/captain_tsubasa_rise_of_new_champions).

## Players return for fair progress, not for tricks

**The last match matters.** [Measured] In one player-versus-player game, about 4.6-5.1% of players stopped for a week when their latest match was a loss. After a win it was 2.6-3.7% ([paper](https://arxiv.org/pdf/1702.06820)). This compares selected groups of three matches. It is a link, not proof of cause.

[Our suggestion] Keep the loss screen short and put "Rematch" one tap away. After two losses, offer clear choices: practice, a calmer opponent or another hero.

**Teach by playing.** [Measured] In a test with over 45,000 players, tutorials (lessons inside a game) helped in a complex game but not in two simpler ones ([study](https://grail.cs.washington.edu/projects/game-abtesting/chi2012/)).

[Our suggestion] Open directly on the pitch. Teach "Drag to run", then "Tap to shoot" with a sure goal, then "Tap to pass". Use eight words or fewer each time, and allow skipping.

**Heroes work best when players make them their own.** [Measured] In studies, changing a character's look increased the feeling "this is me", playing time and wish to play again ([study](https://arxiv.org/pdf/2202.05315)). [Our suggestion] Give three free heroes at the start and let people try all ten in practice. Reward play with colours, trails and celebrations, not extra strength. Add friend matches by link and goal clips that players can share.

**Do not punish absence.** [Measured] Seven studies found that keeping a "streak" (days in a row) motivates people, but breaking it discourages them ([study](https://udspace.udel.edu/items/42ce576b-8e1f-429a-8541-e29e48dbcfbb)). [Our suggestion] Count days played each week instead. Let players choose one of three quests and finish it later.

**Do not promise that psychology will create loyalty.** [Measured] A planned test did not support the popular idea that perfectly balanced difficulty creates enjoyment ([study](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9890114/)). Evidence for quests and cups is also thin, so we must test them.

**Avoid paid luck completely.** Children will probably like this game. [Fact, CHECK] Brazil bans paid random boxes in games that children are likely to use ([Baker McKenzie](https://www.bakermckenzie.com/en/insights/brazil-digital-eca-sets-new-protections)). Under the European PEGI age ratings, paid random items now mean age 16 by default. Daily quests mean 7. Punishing absence or time-limited offers mean 12 ([PEGI](https://pegi.info/news/pegi-expands-age-rating-criteria-interactive-risk-categories)).

## The browser link is the cheapest marketing tool

**The app store will not bring players alone.** [Measured, but from a company that sells testing] In a study of about 3 million Google Play listings, the middle app had only 305 downloads in its life ([Testers Community](https://www.testerscommunity.com/research/average-app-installs)). [Opinion] Short clips can help. One solo developer reported about 1.1 million views from 132 YouTube Shorts ([Gamepressure](https://www.gamepressure.com/newsroom/how-much-can-you-earn-as-an-indie-dev-tiny-terraces-creator-share/zb889b)). This is not a normal result.

[Our suggestion] Work in this order:

1. Put the browser game link in the Instagram bio and mention it in every clip.
2. Post 3-4 clips a week on Instagram, TikTok and YouTube Shorts. Show a goal or a funny mistake in the first seconds. Count link clicks and game starts, not only views.
3. Invite testers from people who already played.
4. Try CrazyGames, a website with free browser games. It has an open trial and shares advertising income after a full launch ([CrazyGames](https://docs.crazygames.com/requirements/intro/)) **[CHECK]**.
5. Wait before signing with Poki. It pays well, but its standard deal reportedly means five years of web exclusivity ([Poki](https://sdk.poki.com/deals)) **[CHECK]**. "Exclusivity" means the web game may not appear on other websites.

About 2,700 followers can give us testers, but not a full launch audience. If 1-3% act on a post, that is only 27-81 people. (The percentage is our guess.)

### Store costs and rules

| Item | Fact | Status |
|---|---|---|
| Google account | [USD 25 once](https://support.google.com/googleplay/android-developer/answer/6112435) | [CHECK] |
| New personal Google account | [12 testers for 14 days without a break](https://support.google.com/googleplay/android-developer/answer/14151465) | [CHECK] |
| Receiving money | [Not every country can receive payments](https://support.google.com/googleplay/android-developer/answer/9306917). Kazakhstan and Uzbekistan are listed; Kyrgyzstan and Tajikistan reportedly cannot sell | [CHECK] |
| New Android games | [Must support Android 16](https://developer.android.com/google/play/requirements/target-sdk) | Official page read |
| Apple account | [USD 99 each year](https://developer.apple.com/programs/whats-included/) | Official page read |
| Apple quality rule | [Must be more than a "repackaged website"](https://developer.apple.com/app-store/review/guidelines/) | Official page read |

Invite 20-25 testers, because some will leave. Leave Apple for later. Before opening the game in the United States, check the new age laws, especially in Texas ([law firm note](https://www.wiley.law/alert-Key-Developments-With-State-App-Store-Accountability-Acts-as-Texas-Act-Takes-Effect)) **[CHECK]**.

### When to pay for ads

"Day 1" means the share of new players who return the next day. "Day 7" means the same after one week. [Measured] The middle mobile game keeps about **22% on day 1** and just under **4% on day 7**. The best quarter keeps about 30% and 6-7% ([GameAnalytics data, second-hand](https://gamedevreports.substack.com/p/gameanalytics-mobile-and-pc-game)).

[Our suggestion]

- **Go:** day 1 is at least 30% and day 7 at least 7%, with 500-1,000 strangers. Then test USD 50-100 per country.
- **Stop:** day 1 stays under about 20-22% after two rounds of fixes. Change the core game first.
- Count followers and strangers separately. Followers make the numbers look better.

**Local ad income will probably be small.** We found no reliable prices for Central Asia. With an old Eastern European average of USD 1.49 per 1,000 ads ([Business of Apps](https://www.businessofapps.com/?p=60784)), 1,000 daily players watching three ads each would bring about USD 4.50 a day. Also, Google's ad service does not show Google ads to users in Russia ([Google](https://support.google.com/publisherpolicies/answer/15766875)) **[CHECK]**.

[Our suggestion] Begin with optional reward ads and simple cosmetic items at clear prices. Show no ads in the first matches. Ask three local businesses about sponsoring a pitch or a tournament.

### Rights and budget

Game rules are generally free to use, but another game's special look is not ([US court case](https://en.wikipedia.org/wiki/Tetris_Holding,_LLC_v._Xio_Interactive,_Inc.)). Use invented players, clubs and kits. Pictures made only by AI may be hard to protect in the US ([law firm summary](https://www.skadden.com/insights/publications/2025/02/copyright-office-publishes-report)). So redraw or clearly edit the logo, icon and heroes. Keep a list of every sound, font and picture with its licence. Ask a lawyer about the name before paid promotion.

[Our suggestion] A careful Android release could cost about **USD 150-400 over 10-14 weeks**. This is an estimate. It excludes phones, servers, taxes and legal advice.

## Conclusion

The most useful lesson is about measurement. The game looked fair because we asked the wrong player. Followers and friends can cause the same mistake in marketing. So every important decision needs two checks, one with a slow beginner and one with a stranger.

Three questions stay open: how often real beginners win after the retune, whether strangers return the next day, and what a player costs in our region. Only our own small tests can answer these.
