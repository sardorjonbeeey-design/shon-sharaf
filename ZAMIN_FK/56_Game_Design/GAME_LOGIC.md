# Game logic v2 (2026-12-24)

**Decided by the user:** 4 v 4; people or bots; one user can play alone with bots; no cup for now.
**Our reading:** each user controls **one hero**. Everything else is a draft; numbers are starting values, to be tuned in play. Replaces the match rules in `OXIRGI_BESHLIK.md` and the effects and counters in `POWERS.md`.

## Core idea
**You are one hero in a team of four.** Friends, other players or bots fill the other seven places. 90 seconds.

## 1. Ways to play
| Mode | You | The others |
|---|---|---|
| Solo | 1 user | 7 bots. Works without internet |
| With friends | 2–4 users in one team, by room code | Bots fill the rest |
| Online | 1–8 users | We look for players for up to 10 s, then bots fill the empty places |

- Bots carry a small BOT mark. We never pretend a bot is a person.
- If a user leaves or loses connection, a bot takes over the hero at once. They can come back during the match.
- Bots play by the same rules, stats and power charge. Three levels: easy, normal, hard. New users start on easy.

## 2. Match
- 4 v 4: 1 keeper and 3 outfield heroes. Pitch 40 x 26 m, goal 8 m wide.
- Each hero only once per team. The rival may have the same one.
- Boards around the pitch: no throw-ins, corners, offside or fouls.
- Most goals after 90 s wins. After a goal the other team kicks off. Last 30 s: powers charge twice as fast.
- **Draw:** next goal wins. After 20 s both keepers leave. After 20 s more it stays a draw.

## 3. Controls: two thumbs
| Control | With the ball | Without the ball |
|---|---|---|
| Left stick | Run | Run |
| **Pass** button | Pass to the teammate you face | Ask for the ball (bots listen) |
| **Shoot** button | Drag to aim, release: low shot. Hold 0.5 s first: chip, 30% slower | Slide tackle |
| **Power** button | His power | His power |

Keeper: the Shoot button dives to the side you drag. Solo, a bot is the keeper unless you choose Stone or Tree.

## 4. No dice
The same action always gives the same result.
- **Shot:** goes exactly where you aim. A bot keeper waits 0.25 s, moves at 6 m/s and reaches 1.2 m. A corner shot at Shot 3 beats him from about 17 m or closer if he stands in the centre.
- **Pressure:** with a rival within 2 m, the aim line swings. Release at the right moment.
- **Standing tackle:** a rival within 1.5 m fills a ring around the ball carrier; when full, he loses the ball. 1.2 s at Tackle 3, 0.15 s faster or slower per point.
- **Slide tackle:** 3 m forward. Touches the ball: it is won. Misses: 0.8 s on the ground.
- **Pass:** a rival on the pass line takes the ball.

## 5. Heroes
Four stats, 1–5, always 12 in total. Only Stone and Tree may be keeper; the others play outfield.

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

## 6. Power charge
- Each hero has his own ring; it starts empty and fills by itself in 50, 60 or 70 s (table below), twice as fast in the last 30 s.
- A goal, assist, save, or ball won adds 10%.
- Result: about **2–3 powers per hero per match**. Only one power per team at a time.

## 7. Powers
Wind-up 0.4 s (rivals can read it) → effect → 0.5 s open. A tackle during wind-up cancels it and returns half the charge.

| Hero | Charge | When | Effect | How to beat it |
|---|---|---|---|---|
| Ice – Glass Pitch | 60 s | Any time | 5 m circle, 3 s: rivals inside cannot turn or tackle | Go around, or pass out |
| Fire – Comet Shot | 70 s | Has the ball | Aimed shot at 40 m/s; burning line blocks rivals 2 s | Tackle in wind-up; block the line early |
| Stone – Mountain | 60 s | In own goal area | Wall closes the goal 2 s against low shots | Chip |
| Tree – Living Net | 60 s | Own half | Net 3 s: catches chips and passes, throws to a teammate | Low shot |
| Lightning – Three Places | 50 s | Has the ball | Two copies run beside him 2.5 s | Only the real one has a shadow |
| Water – Tidal Ride | 60 s | Has the ball | Rides 10 m straight, cannot be tackled, pushes rivals aside | Wait where he lands |
| Wind – Paper Ball | 60 s | Right after his shot | Bend the ball once with a swipe | Any touch ends it; stand close |
| Sand – Quicksand | 60 s | Any time | 4 m funnel 3 s: pulls rivals and loose ball in | Pass before it opens |
| Shadow – Swap | 50 s | Any time | Swaps places with the rival he faces, up to 12 m (not the keeper) | Pass at once |
| Iron – Polarity | 70 s | Ball within 8 m | Pulls the ball to him, then pushes rivals back 4 m | A shot already in flight is not pulled |

**Key duel:** Stone stops low shots, Tree stops chips.

## 8. The user
- Nickname and shirt number appear on his hero: "Goal! Ice · Sardor".
- Start with Ice, Fire and Stone. Unlock the other seven by playing. Bots may use all ten.
- Levels unlock looks and celebrations only, **never stronger stats**. Nothing that wins matches is sold.
- No open chat: ready-made phrases only ("Pass!", "Good save!").

## 9. What the characters need
- **Everyone:** stand, run, pass, shot, chip, slide tackle, lose ball, get up, celebrate, sad.
- **Stone and Tree also:** dive left, dive right, catch, throw.
- **Each hero:** one power move with a clear 0.4 s wind-up pose.
- **Must be readable from the match camera:** outline and colour tell the hero; a ring on the ground tells the team; your own hero has an arrow above him.
- Lightning's copies need a no-shadow version. Stone's rocks and Iron's magnet must be separate pieces.

## 10. Later, not now
Cup, friend clubs, ranking.
