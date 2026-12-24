> **Old version.** Current rules: `GAME_LOGIC.md` (4 v 4, bots, no cup for now).

# Oxirgi beshlik (Last Five Standing) — game design v1

Working name (no name check yet). Not built, not announced.

## In one line
You and 4 friends are a five; every Sunday 16 fives enter and one survives.

## Your player
- Carries your name. One role: keeper, defender, midfielder, striker.
- Grows from how you play (shoot often → faster shot; block often → stronger wall).
- Empty places are filled by bots, so you can play alone on day one.

## Match (90 seconds)
- You attack a rival five's saved defence; they need not be online.
- Your five run on their own. You drop trick cards using energy that fills over time.
- Cards at start: Speed, Wall, Ice. Unlocked by playing: Magnet, Portal, Goat.
- The pitch shrinks in the last 30 seconds; a goal then counts double.
- To defend: place your five and hide one trap.

## Week
| Days | What happens |
|---|---|
| Mon–Fri | Practice, grow your player, invite friends |
| Saturday | Set defence |
| Sunday | 16 → 8 → 4 → 2 → 1. Each friend makes one attack per round; most goals survives. Tie: fastest goals |
| Monday | Winners and best goal appear in a Reel |

## Coins
Earned by goals and saves. Spend now on a card upgrade or save for a better one. Never sold for money.

## Prize
One small prize for the winning five. Free entry, written rules, no betting.

## Why it should work (page data 25 Nov – 23 Dec)
Joining posts got far more response than watching results ("write your position": 416 comments, 215 shares).

## Build
1. Test Reel: 16 full fives (80 people) sign up in 3 days → build.
2. Prototype vs bot, on the web.
3. Accounts, friend teams, server-checked scores.
4. Sunday tournament.
5. Google Play and App Store (Capacitor).

## Risks
- Too few friends join: bots fill places, solo play works.
- Cheating: results calculated on the server.
- Too complex: launch with 3 cards only.

## Language (decided 2026-12-23)
Game UI: **English + Russian** only for now. Instagram content stays Uzbek. All UI text goes in language files, never inside images.

| # | EN | RU |
|---|---|---|
| 1 | Ice | Лёд |
| 2 | Fire | Огонь |
| 3 | Stone | Камень |
| 4 | Lightning | Молния |
| 5 | Water | Вода |
| 6 | Wind | Ветер |
| 7 | Sand | Песок |
| 8 | Shadow | Тень |
| 9 | Tree | Дерево |
| 10 | Iron | Железо |
