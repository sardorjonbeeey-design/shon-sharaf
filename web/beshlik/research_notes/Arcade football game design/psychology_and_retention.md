# Player psychology, retention and ethical limits (mobile arcade football)

**Read this first: how far these notes can be trusted**
- Research date: 26 December 2026.
- **No source page was opened in full.** This session's network settings refused direct page fetches, so every finding comes from search-result extracts and summaries of the linked page. Links go to the source the extract came from. Check any number against its page before publishing it or basing law/compliance decisions on it.
- Tags: **[Primary]** = the extract is from the paper, regulator or platform itself. **[Secondary]** = press, law firm or blog reporting it. **[Weak]** = vendor claim, unclear method, or conflicting reports.
- "Inferences" are design opinion based on the findings, not evidence.

## What do self-determination theory and flow research really support?

### Takeaway
Feeling competent, free to choose and connected to others is linked to enjoyment and wanting to play again, but most of that evidence is self-reported and correlational. "Perfectly balanced difficulty creates flow and enjoyment" is much weaker than designers usually claim: a pre-registered test did not support it.

### Cited Findings
- [Primary] Ryan, Rigby & Przybylski (2006), a multi-study paper: autonomy, competence and relatedness independently predicted enjoyment and future game play — [Motivation and Emotion](https://link.springer.com/content/pdf/10.1007%2Fs11031-006-9051-8.pdf)
- [Primary] Study combining surveys with logged play from two commercial games (2021): need satisfaction and motivations did not interact with play time; they related to well-being independently. So "met needs" is not the same thing as "more hours" — [Royal Society Open Science](https://royalsocietypublishing.org/doi/10.1098/rsos.202049)
- [Primary] Tyack & Mekler (2024): games research often uses the theory superficially, with inconsistent, underspecified or unfounded claims — [arXiv](https://arxiv.org/html/2405.12639v1)
- [Primary] Pre-registered study (2023) with AI-controlled difficulty: difficulty-skill balance did not affect engagement and enjoyment as flow theory predicts. It cites an earlier meta-analysis that found the measures "too heterogeneous to meaningfully aggregate" — [PMC9890114](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9890114/)
- [Primary] A conceptual review says flow research has been held back by inconsistent definitions and measurement — [PMC7033418](https://pmc.ncbi.nlm.nih.gov/articles/PMC7033418)
- [Primary] Counter-evidence: a first-person-shooter experiment argues that being "enjoyably challenged" is key to a good experience — [PMC5954478](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5954478/)

### Inferences
- **Competence:** instant, readable feedback on each pass, shot and save; one short, true piece of praise after a match ("3 clean tackles, your best yet"); practice mode; visible personal bests.
- **Autonomy:** a free choice among several starting heroes, several valid play styles, optional quests with a choice between them, skippable tutorial and cutscenes.
- **Relatedness:** friend challenge by link, rematch button, 2-player modes, team identity.
- Do not spend scarce development time on hidden "flow-tuning". Offer visible difficulty options and fair matching.

### Gaps
- No games-specific meta-analysis with pooled effect sizes was found.
- One dataset paper mentions a link between in-game need satisfaction and later play, but the extract was cut off, so it is not used as a finding ([Open Play](https://digital-wellbeing.github.io/open-play/)).

## How do losing streaks, near misses, unfair losses and wins affect quitting?

### Takeaway
Losing and being outmatched raise the risk of leaving, in large behavioural datasets. The effects per match look modest, and streak effects differ by skill level. Close matching helps most players, but the best players may prefer looser matching. Near misses do increase the urge to continue, but through frustration, so they should never be faked.

### Cited Findings
- [Primary] Matchmaking paper using a real player-versus-player game (2017), share of players who stop for 7 days, by last three results — [EOMM, arXiv](https://arxiv.org/pdf/1702.06820):

| Last three results | Stopped within 7 days |
|---|---|
| Loss-loss-loss | 5.1% (highest) |
| Win-win-loss | 4.9% |
| Draw-loss-loss, loss-win-loss, loss-draw-loss | 4.6-4.7% |
| Win-win-win | 3.7% |
| Loss-loss-win, draw-loss-win, loss-draw-win, draw-draw-draw | 2.6-2.7% |

- [Primary] Casual competitive game, about 42 days of server logs (Kang, Suh & Kim, 2024): stronger opponents and large skill gaps raised churn; **weaker opponents reduced churn more than equal matches**; more frequent and consecutive wins reduced churn; consecutive losses affected players differently by level — [Korea University](https://pure.korea.ac.kr/en/publications/match-experiences-affect-interest-impacts-of-matchmaking-and-perf/). A separate machine-made summary states the opposite about consecutive wins ([JoVE](https://visualize.jove.com/38318006)); the abstract-based version is preferred here.
- [Secondary] Large publisher experiment in a shooter (early 2024, 50% of North American players): loosening skill matching reduced returning players for 90% of players and raised quits for 80%; only the top 10% quit less — [Game Developer](https://gamedeveloper.com/design/deprioritizing-skill-based-matchmaking-turned-call-of-duty-into-the-bad-place), [PC Gamer](https://pcgamer.com/games/activision-secretly-experimented-on-50-of-call-of-duty-players-by-decreasing-skill-based-matchmaking-and-determined-players-like-sbmm-even-if-they-don-t-know-it). The publisher has an interest in this result, and a commenter put the retention change at only about 0.5% over a month — [80.lv](https://80.lv/articles/activision-s-call-of-duty-experiment-shows-how-skill-difference-makes-players-quit)
- [Primary] Over 850,000 players of a casual game (2017): sessions tended to end after an unusually big improvement, with the peak score in the last game. People also stop when satisfied — [ICWSM/arXiv](https://arxiv.org/abs/1703.04696)
- [Primary] Near misses in a mobile puzzle game (2017): more arousing than ordinary losses, rated the most frustrating outcome, and gave the strongest urge to continue. This measured urge, not long-term retention — [Journal of Gambling Studies](https://link.springer.com/article/10.1007/s10899-016-9633-7)
- [Secondary] Disguised bots are a legal and trust risk: claims over bots in games sold as "fair" and "skill-based" were sent to trial in the US (2025). Those cases involve real-money contests — [Tushnet's 43(B)log](https://tushnet.com/2025/10/30/claims-about-game-providers-bot-use-in-fair-and-skill-based-games-must-go-to-trial/)

### Inferences
- In the table, what stands out is whether the **latest** match was lost (roughly 4.6-5.1%) versus won (2.6-3.7%). A losing streak adds only a little on top. The matches after a first loss deserve care, not just long streaks.
- After two losses: openly offer choices ("Practice", "Play a calmer opponent", "Rematch", "Try another hero"). Do not secretly rig the match.
- New players: start with clearly labelled computer opponents at a gentle level. Winning early is supported by the evidence, and labelling keeps it honest.
- Unfairness controls: no paid stat advantage; show why a goal happened (short replay); tolerate connection drops; bring in sudden death rather than a random decider; no element match-up that cannot be won.
- Ninety-second matches lower the cost of a loss. Keep loss screens short and rematch to one tap.
- Real close finishes are fine. Never fake a near miss or sell a "continue" at that moment.
- Give satisfied players a clean stopping point; a session that ends on a high is not a failure.

### Gaps
- No direct study was found of streaks or near misses in arcade football or 90-second matches.
- No rigorous study was found that isolates *perceived* unfairness as a cause of leaving.

## What are the current retention benchmarks, and what happens in the first minutes?

### Takeaway
Across all mobile games, the typical title keeps about 22% of players on day 1, just under 4% on day 7 and under 1% on day 30. The figures quoted for sports games disagree a lot, mainly because some describe the median and others only top games.

### Cited Findings
All mobile games — GameAnalytics 2026 report, based on 2025 data from about 16,000 mobile games ([report page](https://www.gameanalytics.com/reports/2026-mobile-pc-gaming-benchmarks); figures via [GameDev Reports](https://gamedevreports.substack.com/p/gameanalytics-mobile-and-pc-game) and [Galaxy4Games](https://galaxy4games.com/en/knowledgebase/blog/mobile-game-retention-benchmarks-2026-d1-d7-d30-data-for-publishers)) [Secondary]:

| Group | Day 1 | Day 7 | Day 30 |
|---|---|---|---|
| Median game | ~22% | just under 4% | ~0.68-0.79% |
| Top 25% | just above 30% | 6-7% | 1.6-1.8% |
| Top 10% | ~40% | not found | not found |
| Top 1% | 64-68% | not found | 13-15% |

- [Secondary] A later reading (October 2026) gave medians of 20.76% / 3.79% / 0.80% — [PlaySuper](https://playsuper.ai/resources/guides/player-retention)
- [Secondary] One source says the GameAnalytics 2026 report does **not** publish genre benchmarks, because genre labels are being reworked. "2026 genre" tables elsewhere may use older data — found via [Segwise](https://segwise.ai/blog/mobile-gaming-app-user-retention-strategies) and similar pages; exact page not confirmed.

Sports and action figures, all [Weak]:

| Source | Group | Day 1 | Day 7 | Day 30 |
|---|---|---|---|---|
| [Quo Vadis gaming report, Jan 2026](https://investgame.net/wp-content/uploads/2026/01/2026-01-27-Quo_Vadis_Gaming_2026__Gaming_report_2023-2025.pdf) | Sports, **top US games**; column order inferred | ~37% | ~14% | ~6% |
| [Spreadcast 2026](https://spreadcast.app/resources/app-retention-benchmarks), table A | Sports, dataset unclear | 25.6% | 14.6% | 6.0% |
| Same page, table B | Sports, seems to be a median | 19.17% | 3.68% | 0.88% |
| Benchmark blog, source page not pinned down (see gaps) | Action and arcade, "good" range | 24-30% | 5-8% | 1-2.5% |

- [Secondary] Market context, first half of 2026: sports mobile revenue rose 7% year on year while the market fell 2%; sports downloads fell 8% against 12% for the market — [Sensor Tower via GameDev Reports](https://gamedevreports.substack.com/p/sensor-tower-the-gaming-market-in)
- [Primary] First-time experience: a test with over 45,000 players (2012, three non-mobile games) found tutorials raised play time by up to 29% in the most complex game but gave no significant gain in two simpler ones — [Andersen et al.](https://www.researchgate.net/publication/254005149_The_Impact_of_Tutorials_on_Games_of_Varying_Complexity)
- [Primary] By contrast, a mobile study (2020) found that having a tutorial improved flow and intention to continue for **non-expert** players — [MDPI](https://www.mdpi.com/2414-4088/4/3/41)

### Inferences
- Reasonable internal targets for a small team (our judgement, not a benchmark): day 1 of 22% = typical, 30% = good, 40% = excellent; day 7 of 4% / 7%+; day 30 of 1% / 2%+.
- Get to a playable match almost at once. Teach move, pass/shoot and one hero power inside that match. Save account creation, shop, notification permission and extra menus for later.
- Give a skip option for experts and contextual hints for new players; that fits both tutorial studies.
- Measure these steps: app opened, first touch, first goal, first match finished, second match started, second hero tried, day-1 return.

### Gaps
- No trustworthy minute-by-minute drop-off data for mobile games was found.
- No clean, public, sports-only median from Sensor Tower, AppsFlyer or Adjust was found; it is probably in paid tools.
- The action/arcade range came from a search summary that did not say which page it was on. Do not publish it.

## Which progression systems help retention, and which harm trust?

### Takeaway
Achievement-style progress is linked to staying, especially early on. Direct experimental proof for login rewards, quests, battle passes and cups is thin, and most impressive numbers come from vendors. Streaks motivate while intact and discourage when broken, so they need forgiveness built in.

### Cited Findings
- [Primary] Logs of 51,104 players of an online multiplayer game (2017): achievement features matter from the early to advanced phases; at the maximum level social features predict staying best. Correlational — [arXiv](https://arxiv.org/abs/1702.08005v1)
- [Primary] Streaks, seven studies (Journal of Consumer Research, 2023): intact logged streaks raise later engagement compared with broken ones; the harm is weaker when the streak can be repaired — [University of Delaware](https://udspace.udel.edu/items/42ce576b-8e1f-429a-8541-e29e48dbcfbb). In one exercise-app study about 66% continued with an intact streak versus about 58% after a break — [Psychology Today](https://www.psychologytoday.com/us/blog/ulterior-motives/202306/how-broken-streaks-sap-motivation)
- [Primary] Daily login rewards appeared in 95% of Korean mobile games sampled (2025). This shows they are common, not that they work — [arXiv](https://arxiv.org/pdf/2504.10714)
- [Weak] Published battle-pass lifts (for example "+95.8% day-30 retention") give no method; do not use them — [VoxBooster](https://voxbooster.com/blog/battle-pass-statistics-2026/)
- [Secondary] Well-known public A/B test on a mobile puzzle game: moving a progress gate from level 30 to 40 changed day-7 retention from about 19.0% to 18.2%. Small structural changes can matter, and removing friction is not always better — [DataCamp project](https://datacamp.com/projects/184), [analysis](https://towardsdatascience.com/ab-testing-explained-three-methods-one-082-point-retention-drop/)
- [Primary] Interviews with players and industry professionals (2022): players described exploitative monetisation and burnout, and some limited their play because of it; loot boxes were seen as among the darkest patterns — [CHI extended abstract](https://dl.acm.org/doi/fullHtml/10.1145/3491101.3519837)
- [Primary] Survey of 30 players (2025, small): pay walls and loot boxes were rated most harmful — [SciTePress](https://www.scitepress.org/Papers/2025/133658/133658.pdf)
- [Primary] Review-based analysis of 1,496 mobile games (2024): only about 10% had no reported dark patterns. The authors suggest trust is damaged; they did not measure it directly — [arXiv](https://arxiv.org/pdf/2412.05039)

### Inferences

| System | Suggested ethical version | Evidence strength |
|---|---|---|
| Hero unlocks | 3 heroes from the start; the other 7 earned by play on a visible, predictable path; let players try any hero in practice | Moderate for achievement generally; none for this design |
| Hero mastery | Cosmetic levels per hero (trail, celebration, title); no stat power | Moderate, indirect |
| Quests | Choose 1 of 3; bank for several days; finished by normal play; no loss for absence | Weak |
| Cups | Short bracket of about 3-5 matches with save and resume | Opinion |
| Collection | Fixed goals with a clear finish; duplicates impossible | Weak |
| Streaks | Count days played per week or total days, not unbroken days; free automatic repair | Good for "broken streaks hurt" |
| Avoid | Paid random packs, paid streak repair, pay-to-win levels, energy timers, fake countdowns, guilt-style notifications | Trust and legal risk |

### Gaps
- No controlled field study was found isolating quests, cups, collections or mastery in mobile sports games. The team should A/B test its own.

## How important are characters, identity, social play and friends?

### Takeaway
Players who customise an avatar tend to identify with it more, enjoy playing more and play longer, with experimental support. Friends are strongly associated with staying, but much of that may be that committed players make more friends.

### Cited Findings
- [Primary] Birk's doctoral work (2018, four studies including an endless-runner game): customising an avatar increases identification, which increases motivation and then engagement — [University of Saskatchewan thesis](https://core.ac.uk/download/226136841.pdf), [summary](https://www.cs.usask.ca/news/2019/alumnus-receives-award-in-hci.php)
- [Primary] A later study (2022): visual customisation led to more time playing and, through identification and autonomy, to higher motivation for future play and likelihood of recommending the game — [arXiv](https://arxiv.org/pdf/2202.05315)
- [Primary] Number of friends is a good indicator of staying and matters most at the highest level — [arXiv](https://arxiv.org/abs/1702.08005v1)
- [Primary] Counter-example: a churn study of a mobile social game dropped guild participation as a predictor, because its high-spending players all behaved alike socially. The authors say this is specific to that game — [arXiv](https://arxiv.org/pdf/1710.02264)
- [Weak] Vendor claims such as guild members having "3-5x" the retention, or social players staying "3x longer", have no published method and do not agree with each other — for example [Kumo](https://kumo.ai/pyg/use-cases/player-churn/)

### Inferences
- Ten distinct heroes are a real asset if each has a clear look, voice, celebration and play style, and players can personalise them (colours, trail, goal celebration, captain choice).
- The evidence is about *customising* and *identifying*, not simply owning many characters. Early choice of "my hero" matters more than a big roster.
- Cheapest social features first: friend match by link or code, same-device play, rematch, shareable goal clip. Guilds and open chat cost far more and raise child-safety duties; use preset phrases and emotes instead.

### Gaps
- No causal field study of friend features was found, and nothing on collectible heroes in arcade sports.

## What are the ethical and legal limits as of December 2026?

### Takeaway
Paid random rewards now carry a clear cost: Brazil bans them in games likely to be used by children, and PEGI gives new games with them a 16 rating by default. Even daily quests and time-limited offers now affect the European rating. The safest design has no paid random items, no penalty for absence, no limited-time offers and no open chat. *This is research, not legal advice.*

### Cited Findings

**Age ratings (PEGI, new submissions from June 2026)** — [PEGI announcement](https://pegi.info/news/pegi-expands-age-rating-criteria-interactive-risk-categories), [PEGI briefing PDF](https://better-internet-for-kids.europa.eu/sites/default/files/2026-06/PEGI%20briefing%2025-06.pdf) [Primary]

| Feature | Rating effect |
|---|---|
| Reasons to return, such as daily quests | PEGI 7 |
| Punishing absence (losing content or progress) | PEGI 12 |
| Time-limited or quantity-limited offers | PEGI 12; can fall to 7 if spending is off by default |
| Paid random items | PEGI 16 by default, sometimes 18 |
| NFT or blockchain features | PEGI 18 |

- [Secondary] Existing digital-only games with paid random items are also being re-rated to 16 — [report](https://factotumcom.substack.com/p/pegi-re-rates-existing-digital-games)

**Brazil (in force)**
- [Primary] The children's digital statute (Law 15.211/2025) has applied since 17 March 2026, enforced by the data protection authority — [ANPD](https://www.gov.br/anpd/pt-br/assuntos/eca-digital/eca-digital-english)
- [Secondary] It bans loot boxes in games aimed at, or likely to be accessed by, children and adolescents; fines are capped at BRL 50 million per violation — [Baker McKenzie](https://www.bakermckenzie.com/en/insights/brazil-digital-eca-sets-new-protections)

**European Union (proposals, not yet law)**
- [Secondary] The Commission published the Digital Fairness Act proposal on 11 November 2026. It includes a blacklist of ten dark-pattern practices and tools to switch off addictive features — [Legal 500](https://www.legal500.com/intelligence/european-union/consumer-protection/european-commission-publishes-digital-fairness-act-proposal), [Lexology](https://www.lexology.com/library/detail.aspx?g=b4ee3e44-bac1-4700-8b66-ca0994d76a1a)
- [Secondary] For minors it would bar paid loot boxes and switch paid virtual currency off by default; industry groups oppose it — [Hitmarker](https://hitmarker.net/news/eu-proposes-loot-box-restrictions-for-minors-as-games-industry-groups-push-back-5584406). Reports add "pay-to-win" and "pay-to-progress" for minors, and for adults odds disclosure plus an off switch — [Lexology, games analysis](https://www.lexology.com/library/detail.aspx?g=54d6abcb-7d87-4115-ae11-ef2bb7b743f8)
- [Secondary, disputed] A separate EU KIDS Act proposal would cover game providers with no small-company exemption — [Lee & Thompson](https://www.leeandthompson.com/news/the-eu-kids-act-what-you-need-to-know-for-now/). Sources disagree on whether it bans loot boxes in games: [one says no](https://passas.io/en/blog/eu-kids-act-online-games-non-eu-studios), [another says yes](https://servola.de/journal/loot-boxes-for-minors-are-now-illegal-in-the-eus-own-draft-law/)

**United States**
- [Primary] The amended children's privacy rule (COPPA) was published 22 April 2025 — [Federal Register](https://www.federalregister.gov/documents/2025/04/22/2025-05904/childrens-online-privacy-protection-rule). Full compliance was due 22 April 2026 — [Finnegan](https://www.finnegan.com/en/insights/articles/coppas-amended-rule-is-now-in-full-effect-what-operators-need-to-know.html). It requires separate parental consent before sharing children's data with third parties for targeted advertising — [Davis Polk](https://www.davispolk.com/insights/client-update/ftc-prioritizes-coppa-enforcement-new-compliance-obligations-take-effect)
- [Secondary] In January 2025 a large gacha-game company agreed to pay USD 20 million, not to sell loot boxes to under-16s without parental consent, and to allow direct cash purchase. The regulator objected to misleading odds and confusing virtual currency. The company did not admit wrongdoing, and court approval was not confirmed here — [FTC business guidance](https://ftc.gov/business-guidance/blog/2025/01/level-tips-businesses-ftcs-settlement-genshin-impact-developer-hoyoverse), [PC Gamer](https://www.pcgamer.com/games/rpg/ftc-says-genshin-impact-deceived-children-and-orders-its-publisher-to-pay-a-usd20-million-fine-and-stop-selling-loot-boxes-to-kids)

**United Kingdom**
- [Primary] The advertising regulator said it would monitor app-store listings from 26 May 2026. Loot boxes must be clearly disclosed; the itemised purchase list alone is not enough — [ASA enforcement notice](https://www.asa.org.uk/static/49fcb813-4d44-44ed-9bdb37d63ae40863/eeaa3db7-45d4-4641-9afecc48b2aae02a/Enforcement-Notice-Disclosure-of-loot-boxes-in-app-stores.pdf)
- [Secondary] The children's code guidance for games: no nudging children to give up privacy; assess appeal to under-18s; offer checkpoints, autosave and natural breaks; be careful with time-limited offers — [ESRB summary](https://www.esrb.org/privacy-certified-blog/the-icos-age-appropriate-design-code-uses-detrimental-to-children/), [DLA Piper](https://mse.dlapiper.com/post/102i83a/new-ico-guidance-on-childrens-code-for-games-companies-identify-under-18s-and-p)

**Stores**
- [Primary] Apple: odds for each type of paid random item must be shown before purchase — [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)
- [Secondary, 2019] Google Play introduced the same rule in May 2019; current wording not checked — [Fenwick](https://fenwick.com/insights/publications/google-play-now-requires-disclosure-of-loot-box-odds)

### Inferences
- Football plus colourful heroes is likely to appeal to children. Plan as if under-18s will play, even if the store listing targets older players.
- Launch rules worth adopting: direct purchase of cosmetics only, prices in real money, no paid currency, no random paid items, no time-limited sales, purchases off or gated for minors, minimal data, no targeted ads to children, preset chat only, notifications off until the player opts in, built-in break points.
- Under PEGI's criteria, quests alone point to 7. Taking progress away for absence, or time-limited offers, points to 12.

### Gaps
- PEGI's exact rating for unrestricted chat was not confirmed.
- Apple's and Google's special rules for children's categories and their latest age-rating questions were not confirmed.
- EU final text and adoption dates are unknown. Other markets (for example China, South Korea, Japan, Australia, Belgium, the Netherlands, Central Asia) were not researched.

## What do sports game players in particular want?

### Takeaway
Sports game players are mostly real sports fans who also play other genres, and many of their memorable moments are social. Dedicated data on arcade football players is missing; the best survey is from 2011 and almost entirely male.

### Cited Findings
- [Primary/Secondary] Survey of 1,718 adult sports-game players (collected 2011, published 2013): 93.3% call themselves sports fans; 98.4% male; average age 26 — [ScienceDaily](https://www.sciencedaily.com/releases/2012/12/121213132708.htm), [paper](https://core.ac.uk/download/pdf/211516357.pdf)
- [Secondary] Same study by a summary page: 74.6% play sports, 76.4% support a specific team, 68.3% also like shooters, 59.4% action games. It also reports 41% of meaningful experiences as social, which was not confirmed in the paper — [Academia.edu](https://www.academia.edu/20516381/Who_are_sports_gamers_A_large_scale_study_of_sports_video_game_players)
- [Secondary] A poll cited in a study: 34% of players of a leading football game became football fans after playing, and 50% gained at least some interest — [ResearchGate](https://www.researchgate.net/publication/334068425_eSports_Evolution_in_Football_Game_Series)
- [Primary] Study of 1,144 players of a football game's card-pack mode: players did not want to give up "control" over the game. This concerns motives for buying packs — [ResearchGate](https://www.researchgate.net/publication/359224921_The_Moderating_Effect_of_Knowledge_on_the_Virtual_Market_in_FIFA_Ultimate_Team) (source page matched from search results; confirm before quoting)
- [Primary] Quantic Foundry's general model has 12 motivations in three groups: Action-Social, Mastery-Achievement and Immersion-Creativity — [model reference](https://quanticfoundry.com/wp-content/uploads/2019/04/Gamer-Motivation-Model-Reference.pdf)
- [Secondary] In that general data (about 2016-2019, all genres), men lean to competition and women to completion and fantasy — [Game Developer](https://gamedeveloper.com/game-platforms/survey-men-play-games-to-compete-women-play-to-complete). Competition falls from 1st to 9th place among players aged 36+ — [Quantic Foundry GDC slides](https://quanticfoundry.com/wp-content/uploads/2019/03/Quantic-Foundry-GDC-2019-Talk.pdf) (slide deck matched from search results; confirm)
- [Secondary] Sports games skew male in the US (2026) — [Sensor Tower State of Gaming 2026](https://investgame.net/wp-content/uploads/2026/02/2026-02-26-sensor_tower__state_of_gaming_2026__en_wp.pdf)

### Inferences
- Serve two groups. **Competitors:** quick ranked or friend matches, clean stats, fair rules. **Collectors/fantasy players:** hero mastery, collection, cosmetics, short solo cups. The second group may bring in people outside the classic sports audience.
- Keep football logic recognisable (real goals, passing, saves) so fans trust it, and use elements for surprise. Player control matters: avoid random power effects that decide matches.

### Gaps
- No Quantic Foundry report specific to sports or football players was found, and no recent representative survey of mobile arcade football players.

## Shortlist: turning the evidence into features (all inference)

### Takeaway
Ten feature decisions follow from the notes above; each should be tested with the team's own players.

### Cited Findings
- None new; sources are in the sections above.

### Inferences
1. Playable match almost immediately; skippable, in-match teaching.
2. Three free starting heroes; free trial of all ten in practice.
3. Labelled computer opponents first, then skill-based matching.
4. A choice screen after two losses; never hidden rigging.
5. One-tap rematch and short loss screens.
6. Cosmetic-only hero mastery on a visible path.
7. Choose-one-of-three quests that can wait; weekly play count instead of a fragile streak.
8. Friend match by link and shareable goal clips; preset chat only.
9. Direct cosmetic purchases in real money; no paid random items.
10. Track finished first match, second match started, leaving after a loss by skill group, and day 1/7/30. Pair these with one question: "Did that match feel fair?"

### Gaps
- None of these has been tested on this type of game in the sources found.
