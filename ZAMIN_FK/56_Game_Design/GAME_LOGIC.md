# Game logic v1 (2026-12-24, from zero)

Replaces the match rules in `OXIRGI_BESHLIK.md` and the effects and counters in `POWERS.md`. Draft: numbers are starting values, to be tuned in play. The old prototype in `web/beshlik/play` is not a base.

## Core idea
Five heroes run by themselves. **You decide three things: who gets the ball, where the shot goes, when a power is used.** One thumb, 90 seconds.

## 1. Match
- 5 v 5: 1 keeper, 1 defender, 2 midfielders, 1 striker. Pitch 44 x 30 m, goal 8 m wide.
- Boards around the pitch: no throw-ins, corners, offside or fouls. The ball is always live.
- Most goals after 90 s wins. After a goal, the other team kicks off.
- Last 30 s: energy fills twice as fast.
- **Draw = Last Standing:** next goal wins. Every 10 s each team loses one hero, keeper last but one, until it is 1 v 1 with empty goals.

## 2. Controls
| You do | Result |
|---|---|
| Tap a teammate | Pass |
| Drag from the ball and release | Low shot along the line |
| Drag, hold 0.5 s, release | Chip: goes over walls, 30% slower |
| Tap a hero portrait | His power |
| Tap a rival when defending | Your nearest hero presses him |

## 3. No dice
The same action always gives the same result.
- **Shot:** the keeper waits 0.25 s, then moves at 6 m/s and reaches 1.2 m. If he gets to the ball he saves it. A corner shot at Shot 3 beats a centred keeper from about 17 m or closer. Moving the ball sideways first pulls him off centre.
- **Pressure:** with a rival within 2 m, the aim line swings left and right. Release at the right moment.
- **Tackle:** a rival within 1.5 m fills a ring around the ball carrier; when full, he loses the ball. Passing away empties it. Time: 1.2 s at Tackle 3, 0.15 s faster or slower per point.
- **Pass:** a rival standing on the pass line takes the ball.

## 4. Heroes
Four stats, 1–5, always 12 in total. Nobody is simply better. Only keepers may play in goal; the others may play anywhere.

| Hero | Best role | Speed | Shot | Pass | Tackle |
|---|---|---|---|---|---|
| Stone | Keeper | 1 | 3 | 3 | 5 |
| Tree | Keeper | 1 | 2 | 5 | 4 |
| Iron | Defender | 2 | 3 | 2 | 5 |
| Sand | Defender | 3 | 2 | 3 | 4 |
| Ice | Midfielder | 3 | 3 | 4 | 2 |
| Water | Midfielder | 4 | 2 | 3 | 3 |
| Shadow | Midfielder | 4 | 2 | 4 | 2 |
| Fire | Striker | 3 | 5 | 2 | 2 |
| Lightning | Striker | 5 | 3 | 2 | 2 |
| Wind | Striker | 3 | 4 | 4 | 1 |

Speed: 5 m/s + 0.4 per point. Shot: 20 m/s + 2 per point. Pass: 14 m/s + 2 per point.

## 5. Energy
- One bar per team, 0–10, starts at 3. +1 every 7 s (every 3.5 s in the last 30 s).
- +1 for a tackle or save. +1 for three passes in a row.
- Powers cost 4–6: about **5 per team per match**, so each one matters.
- One active power per team. The same hero waits 15 s before using his again.

## 6. Powers
Order: wind-up 0.4 s (rival can read it) → effect → 0.5 s open. A tackle during wind-up cancels it and returns half the energy.

| Hero | Cost | When | Effect | How to beat it |
|---|---|---|---|---|
| Ice – Glass Pitch | 5 | Any time | 5 m circle, 3 s: rivals inside cannot turn or tackle | Pass around the circle |
| Fire – Comet Shot | 6 | Has the ball | Aimed shot at 40 m/s; burning line blocks rivals 2 s | Tackle in wind-up; block the line early |
| Stone – Mountain | 5 | In own goal area | Wall closes the goal 2 s against low shots | Chip |
| Tree – Living Net | 5 | Own half | Net 3 s: catches chips and passes, throws to a teammate | Low shot |
| Lightning – Three Places | 4 | Has the ball | Two copies run beside him 2.5 s | Only the real one has a shadow |
| Water – Tidal Ride | 5 | Has the ball | Rides 10 m straight, cannot be tackled, pushes rivals aside | Wait where he lands |
| Wind – Paper Ball | 5 | Right after his shot | Bend the ball once with a swipe | Any touch ends it; stand close |
| Sand – Quicksand | 5 | Any time | 4 m funnel 3 s: pulls rivals and loose ball in | Pass before it opens |
| Shadow – Swap | 4 | Any time | Swaps places with a chosen rival (not the keeper) | Pass at once; his old place is now yours |
| Iron – Polarity | 6 | Ball within 8 m | Pulls the ball to him, then pushes rivals back 4 m | A shot already in flight is not pulled |

**Key duel:** Stone stops low shots, Tree stops chips. You see the rival keeper before the match, so you choose your attack.

## 7. Before and after the match
- Start with Stone, Iron, Ice, Water, Fire: a full team. Win the other five by playing.
- Levels unlock looks and celebrations only, **never stronger stats**. Nothing that wins matches is sold.
- First version: against bots that follow the same rules and energy. Real rivals and the Sunday cup come later.

## 8. What the characters need
- **Everyone:** stand, run, pass, shot, chip, tackle, lose ball, celebrate, sad.
- **Stone and Tree also:** dive left, dive right, catch, throw.
- **Each hero:** one power move with a clear 0.4 s wind-up pose.
- **Must be readable from the match camera:** outline and colour tell the hero; a ring on the ground tells the team.
- Lightning's copies need a no-shadow version. Stone's rocks and Iron's magnet must be separate pieces.
