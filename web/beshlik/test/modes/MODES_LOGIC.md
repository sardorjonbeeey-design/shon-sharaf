# RIVAL BALL: logic of the new modes (2027-01-01)

Plan only: nothing is built except the Cup Run test. Numbers: `calc.mjs` (rules, model players) and `real_match.mjs` (Survival and King in the real match code). Model players: new / average / good react in 0.55 / 0.43 / 0.35 s and have a finger error of 22 / 14 / 8 cm. These are ASSUMPTIONS until real people are measured.

## 1. Penalty duel (about 70 seconds)

- You shoot, then you are Stone and dive. 5 kicks each.
- It stops early when one side cannot catch up any more.
- Equal after 5: one kick each, until one scores and the other does not.

| Rule | Value |
|---|---|
| Distance | 8 m, goal 3.6 x 2.1 m (our normal goal) |
| Shooting | Drag the aim point, hold SHOOT for power. The ball flies 0.36 to 0.43 s |
| Power | More power is faster but less exact: 6 cm error when soft, 30 cm at full power |
| Rival keeper | Guesses left 42%, right 42%, middle 16%. He reads your side: Easy 3%, Normal 14%, Hard 32% |
| He remembers | Same side 3 times in a row: he goes there in 35 more of 100 |
| Your dive | Left, right or stay. The shooter turns his hip 0.44 / 0.35 / 0.27 s before the kick. It is true in 78 / 72 / 66 of 100 |

**Duels won**

| Player | Easy | Normal | Hard |
|---|---|---|---|
| New | 80% | 57% | 34% |
| Average | 88% | 72% | 45% |
| Good | 94% | 87% | 72% |

Best aim is near the post and high, at 1.5 m: 78% goals. Always the middle gives 64%, always the same side only 46%. So you must think, not repeat.

## 4. Keeper hero (30 to 60 seconds)

- You are Stone. Shots come one after another, faster and faster.
- 3 lives. Every 15 saves give one life back.
- The game ends when the lives are gone. Your best number stays.

| Rule | Value |
|---|---|
| Controls | Left arrow, right arrow, or press nothing and stay in the middle |
| Time to choose | Shot 1: 0.66 s. Shot 10: 0.56 s. Shot 20: 0.49 s. Never under 0.42 s, because an average person needs about 0.43 s |
| Pause between shots | 2.0 s at the start, 1.1 s at the end |
| Fakes | From shot 9. At most 25 of 100: the hip turns back, and you can still correct |
| Who shoots | Every hero shoots with his own colour and speed. The order comes from the code of the game, so a friend gets the same shots |

**Saves (very good = one game of ten)**

| Player | Normal game | Very good game |
|---|---|---|
| New | 8 saves | 13 |
| Average | 19 saves | 25 |
| Good | 25 saves | 36 |

After about shot 30 the difficulty almost stops growing, so a very good player is never beaten by an impossible shot.

## 16. Survival (2 to 3 minutes)

- A normal 3v3 match, but the clock starts at 60 seconds.
- Your goal adds time. Their goal takes 5 seconds away.
- No break after a goal: only 1.5 seconds. At 0 it is over, your goals are your score.

| Rule | Value |
|---|---|
| Time for a goal | +15 s for the first, one second less each time, never under +8 s. The clock never goes over 60 s |
| Rivals | Every goal makes them stronger: goal 0 = Easy, goal 7 = Normal, goal 14 = Hard |
| Wave | A new rival team comes after every 3 goals, so you see other heroes and powers |
| Powers | Stay as they are. Your energy is not reset |

**Goals, played in our real match code**

| Player | Normal game | Very good game |
|---|---|---|
| New | 3 goals | 6 to 7 |
| Average | 6 goals | 8 |
| Good | 8 goals | 10 |

36 test games for each player. The change of teams after 3 goals was not in the test. Starting with 45 seconds was worse: some good games ended with 0 goals.

## 19. King of the street (3 to 5 minutes)

- Short matches: first to 2 goals, 60 seconds.
- Win and you stay king, the next rival comes. Lose once and it is over.
- Equal after 60 seconds: the next goal wins.

| Rule | Value |
|---|---|
| Rivals | Each one is stronger: rival 1 = Easy, rival 4 = Normal, rival 6 = Hard |
| Styles | Changes each time: normal, high press, defend and counter |
| Team | You may change one hero between two rivals |
| Stop | You can leave after a win and go on later, from the same rival |

**Rivals beaten, played in our real match code**

| Player | Normal game | Very good game |
|---|---|---|
| New | 3 rivals | 4 to 5 |
| Average | 4 rivals | 5 |
| Good | 5 rivals | 6 to 9 |

36 test games for each player. With slower growing rivals one game took 6 to 8 minutes. That is too long for a phone, so they grow faster now.

## 3. Target shots (60 seconds)

- Targets hang in the goal, no keeper. 60 seconds, as many points as you can.
- A hit target breaks and comes back at another place after 1 second.
- Hits in a row: from 4 points count x2, from 8 x3. A miss starts again at x1.

| Rule | Value |
|---|---|
| Distance | 11 m |
| Targets | 10 points: 90 cm wide. 25: 50 cm. 40: 31 cm. 60: 19 cm |
| Movement | After 20 seconds the 40 and the 60 move, after 40 seconds all of them |
| Tempo | A new ball 0.8 s after the shot. That is 20 to 30 shots in one game |

**Points**

| Player | Normal game | Very good game | Best target |
|---|---|---|---|
| New | 260 | 390 | 25 and 40 |
| Average | 570 | 830 | 40 and 60 |
| Good | 1,110 | 1,600 | 60 |

My first points (50 and 100) were wrong: 100 was best even for beginners. Now each player has another best target. Moving targets are not in this calculation, real scores will be a little lower.

## 2. Free kicks (about 50 seconds)

- 5 kicks from 5 places, each harder than the last.
- 1 point for a goal, 2 points for a goal in the top corner. Maximum 10.
- All 5 in: bonus kick from 18 m for 3 points more.

| Rule | Value |
|---|---|
| Places | 12, 13, 14, 15 and 16 m, from the middle and from both sides |
| Wall | 5 m away. 2 Iron heroes up to 14 m (1.7 m wide), 3 from 15 m (2.5 m wide) |
| Round the wall | Drag sideways while you hold SHOOT. The ball bends up to 1.25 m. Possible with 2 men (0.9 to 1.0 m needed), not with 3 |
| Over the wall | Needs a soft ball: under 15 m/s from 12 m, under 17.5 m/s from 16 m. Harder balls hit the wall |
| The free side | The side without the wall is open, but the keeper stands there |

**What is possible**

| Kick | Way to score |
|---|---|
| 1 to 3 | Round or over the wall |
| 4 and 5 | Only over the wall, or beat the keeper |
| Bonus, 18 m | Over the wall, under 18.5 m/s |

My first idea, 4 men and bending round them, was impossible: it needs 1.75 m of bend. How many goals people score must be measured in the test.

## 6. 1v1 duel (about 75 seconds)

- One hero against one. Small court, 60 seconds, first to 3 goals.
- No keeper. So a goal counts only if you shoot from the rival half.
- Equal: the next goal wins.

| Rule | Value |
|---|---|
| Court | 20 x 13 m, goal 2.0 x 1.2 m. End to end takes 2.9 s with sprint |
| Ball | After a goal the other player starts |
| Power | Filled at the start, after that it fills twice as fast: one hero must do everything alone |
| Buttons | PASS becomes SPRINT, because nobody is there to pass to |
| Rival | Always a hero with another speed or strength than yours, so the duel is not a mirror |

**Aim, NOT calculated yet**

| Goal | Value |
|---|---|
| New player wins | 60% |
| Average player wins | 55% |
| Goals in a game | 3 to 5 |

I cannot calculate this one honestly: our match code always plays with 4 per team. These are aims for the test version.

## 7. 2v2 street (about 2 minutes)

- Two heroes each, no keeper, small goals. 90 seconds, first to 5.
- A goal from your own half does not count.
- The ball never goes out: the wooden boards bring it back.

| Rule | Value |
|---|---|
| Court | 22 x 14 m, goal 2.0 x 1.2 m |
| Partner | Plays himself: he runs free when you have the ball and covers the goal when you lose it |
| SWITCH | The hero near the ball is yours, as in the match |
| Powers | Normal, both heroes have one |
| Place | Street court at night. It needs a new stadium, the biggest work in this mode |

**Aim, NOT calculated yet**

| Goal | Value |
|---|---|
| New player wins | 60% |
| Average player wins | 55% |
| Goals in a game | 6 to 8 |

The danger is a partner who stands in the wrong place. He must be tested alone before the mode is opened.

## 17. Boss match (60 to 90 seconds)

- Your 3 heroes against one giant. He has 100 life, you have 3 hearts and 100 seconds.
- He attacks, then he is tired for 2.6 seconds and the goal is open. That is your chance.
- Under 40 life he gets angry and is 15% faster.

| Rule | Value |
|---|---|
| Damage | A goal takes 20, a shot on his body 5. Five goals win |
| Attack 1, stomp | A ring on the grass shows the danger: 4.5 m. Run out of it |
| Attack 2, magnet | Pulls the ball to him from 6 m. Pass early or hold SPRINT away from him |
| Attack 3, arm | Sweeps one half of his front. Go to the other side |
| Warning | Easy 1.0 s, Normal 0.72 s, Hard 0.55 s |
| Tempo | One attack every 9 s. About 11 chances in a game |
| Who | A new boss every week: Iron, Stone, Tree, later the others with their own attacks |

**Fights won**

| Player | Easy | Normal | Hard |
|---|---|---|---|
| New | 24% | 3% | 0% |
| Average | 78% | 56% | 7% |
| Good | 99% | 98% | 70% |

My first version was far too easy: 98 of 100 average players won. New players start on Easy, and every lost fight gives 4% more damage until they win.

## 18. Cup Run (8 to 12 minutes, in parts)

- 5 rivals, each with one rule. After every win choose 1 of 3 cards.
- One second chance. The next defeat ends the run.
- You can stop after each match and go on later.

| Rule | Value |
|---|---|
| State | Built, in your private test |
| Problem | You won 8:2 and 6:0. Too easy |
| Change 1 | Rivals start one step higher when you won the last run or won by 3 or more |
| Change 2 | Off the board counts 3 instead of 2, because it almost never happened |

**Simulated, before the two changes**

| Player | Wins the cup |
|---|---|
| Normal reactions | 27 to 38 of 100 |
| Very fast | 62 to 77 of 100 |
| My aim for both | 25 to 40 of 100 |

The aim is one cup in about three tries: hard enough to be proud, easy enough to try again.

## 20. Beat my score (one button)

- After Penalty duel, Keeper hero, Target shots, Free kicks, Survival or King: SEND CHALLENGE.
- Your friend opens the link and plays at once. No login, no menu.
- He sees your score during his game. After it: WON or LOST, and one button sends it back to you.

| Rule | Value |
|---|---|
| Fair | Same order of shots, targets or rivals, because the link carries the code of your game |
| Same heroes | Both play with the same strength, so upgrades do not decide |
| Tries | 3 per challenge. The best one counts |
| In the link | Mode, code of the game, score, hero. About 12 letters. No name, no personal data |
| Cheating | A score over the possible maximum is not accepted. More is not needed between friends |

**What we measure**

| Number | Today | Goal |
|---|---|---|
| Players who share | 0 of 87 | 10 of 100 |
| New players from links | 0 | 1 of 5 |

Nobody has used the share button so far. A challenge with your own score is a real reason to send something, "share the game" is not.

## Opening the modes

- At once: Match, Penalty duel
- After 1 finished game: Keeper hero
- After 2: Survival
- After 3: Target shots
- After 4: Cup Run
- After 6: Boss match (Easy)
- After 9: Free kicks
- After 12: King of the street
- After 16: 1v1 duel
- After 20: 2v2 street

Of our 87 players 56% finished one game, 36% two, 23% three, 17% four and 14% five. So the best modes must open in the first 4 games. Later ones only reach people who already like the game.

## The day of a player

- Each day: One mode is the "mode of the day": same code for everybody, one best list among friends
- Each week: A new boss
- Each game: After it only two buttons: AGAIN and NEXT. Again must start in under 2 seconds
- Main screen: Big cards: the mode you played last, the mode of the day, and the next one that opens

We measure three things: games in the first visit, people who come back the next day (5 of 87 on any other day so far), and how often AGAIN is pressed in each mode. A mode with few AGAINs is changed or removed.

## Coins, so that no mode is a trick

- Match today: about 5.5 coins a minute
- Penalty duel: win 8, defeat 3
- Keeper hero: 1 for every 4 saves, at most 10
- Target shots: 1 for every 100 points, at most 12
- Free kicks: 1 for every 2 points, all 5 in: 3 more
- Survival: 2 for every goal, at most 24
- King of the street: 5 for every rival, at most 50
- 1v1 and 2v2: win 7 and 12, defeat 3 and 4
- Boss match: win 8 / 12 / 16, defeat 3
- Beat my score: 0 coins, only honour

Every mode pays 4 to 6 coins a minute for an average player (free kicks, 1v1 and 2v2 are estimates). After 15 paid minutes a day every mode pays a third. Counting games, as today, would be unfair: a duel is half as long as a match.

## Order of building

- A: Penalty duel + Keeper hero
- B: Survival + King of the street + Beat my score
- C: Target shots + Free kicks
- D: Boss match
- E: 1v1 duel + 2v2 street
