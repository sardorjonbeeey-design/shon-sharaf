# Rival Ball: why people love it, come back and tell friends
Research of 26 December 2026. Most sources were read as search extracts, not as full pages; check a number on its page before using it in public. Builds on "Arcade football game design.md".

## 1. Computer opponents: say so, or say nothing false
- **Skillz v. Papaya Gaming (USA, 2026).** Papaya filled cash tournaments with undisclosed bots. A jury awarded USD 420 million; the judge later ordered about USD 719 million instead. Papaya said it would appeal. Those were money games, ours is not, but the claim was false advertising. [Sheppard](https://www.sheppard.com/insights/blogs/undisclosed-use-of-bots-in-allegedly-skill-based-game-leads-to-420-million-damages-award-for-false-advertising-and-unfair-competition), [Skillz release](https://investors.skillz.com/news/news-details/2026/Federal-Court-Orders-Papaya-Gaming-to-Pay-719-Million-to-Skillz-Platform-Inc--a-FIRY-NYSE-FIRY-Company-Disgorging-Its-Unjust-Profits-From-False-Advertising/default.aspx)
- **Players notice.** Reviews of Mini Football complain about "people" with photos who play like bots and come back under the same name. Opinions, not proof. [App Store reviews](https://apps.apple.com/hu/app/1502383491?l=hu&see-all=reviews&platform=ipad)
- **Early computer matches are normal.** Several sites say Clash Royale gives them to new players. Supercell has not clearly confirmed it. [esports.net](https://www.esports.net/news/mobile-games/does-clash-royale-have-bots/)
- **Decision proposed:** never "Guest_4821" or a fake photo. Rivals are characters of our world: a team with a name, a captain, a style and a story. Nobody feels cheated by a boss.

## 2. The ladder of the first 10 matches
| Match | Rival | Feeling |
|---|---|---|
| Practice | none | I can do this |
| 1 | a weak street team | I won, and it was mine |
| 2-3 | a little stronger, one clear weakness | I found the trick |
| 4 | first captain, his own style and power | a real opponent |
| 5-6 | choose one of two rivals | my decision |
| 7 | the captain wants a rematch | personal |
| 8-10 | cup: quarter, semi, final | a trophy |
After a loss: the rival gets no secret help and no secret weakness. The player is offered "Rematch", "Practice" or "Another rival". Winning early lowers leaving in measured data (see the first report); hidden rigging would break trust when noticed.

## 3. Upgrades without pay-to-win
- Players mostly see looks as fair. Strength for money is the risk; opinions depend on whether everybody can earn it. [CHI PLAY 2022](https://guof.people.clemson.edu/papers/chiplay22.pdf)
- Proposal: mastery levels 1-5 per hero, earned only by playing. Against the computer a level gives a small bonus. Against real people and in shared challenges everybody plays on equal levels. Money buys looks only.

## 4. Goalkeeper = the team behind him
- Never controlled by the player.
- **Trust level = the LOWEST of the three outfield heroes' levels, plus a small part of the average.** So one strong hero is not enough, and people try more heroes.
- It changes what he does, not only a number: 1 parries, 2 throws faster, 3 comes out for one-on-ones, 4 holds more shots, 5 one "miracle save" per match.
- In the match: every clean tackle, interception and completed one-two fills his shield; a full shield makes the next save easier. Defending as a team is rewarded at once.
- Limit: at most about 8-10 percentage points on saves, measured with `match/shots.mjs`.

## 5. Why people share
- **Something to show, without spoiling or begging.** Wordle spread with a result picture people wanted to post, and everybody had the same puzzle that day. [The Hard Copy](https://thehardcopy.co/wordles-viral-success-is-based-on-design/)
- **Give the gift to the friend, not to the sender.** In field experiments rewards for the invited person brought more new customers than rewards for the inviter. People like to look generous. [WashU](https://source.washu.edu/2020/07/research-shows-how-businesses-can-win-more-customers-influence-your-friends/). A 2026 experiment with 160,000 users: a surprise reward for the sender raised invitations by about 21%, an uncertain reward for the friend lowered them by about 12%. [RSM](https://www.rsm.nl/discovery/2026/acceptable-social-referral-campaigns/)
- **Involved players invite.** In a 2014 study high involvement went together with the wish to invite friends. [PACIS 2014](https://aisel.aisnet.org/pacis2014/137/) So the match comes first.

### What to build
1. **Rival of the day.** Everybody in the world gets the same rival team and the same rule that day. One result card to post.
2. **Beat me.** After a win: a link with my team, my score and the same rival. The friend starts at once in the browser and gets a colour for his hero as my gift.
3. **Goal clip.** The replay as a short video with the logo.

## 6. Real people: when
Online play needs enough people at the same minute. With 30 testers there is nobody to meet. Order: challenge by link -> two friends by link -> open search for opponents only when enough people are online. If nobody is found: "No players right now. Play the captain of the day?"

## 7. Outside the game
- One question a week the followers decide (celebration, stadium, next captain).
- Team Fire or Team Ice: each win counts for the side, result every Sunday.
- 3-4 clips a week: goal, funny miss, power. No "please play".
- No paid advertising before about 30 of 100 strangers return the next day.

## Order of work
1. Fix the gameplay from the user's recording. 2. Ladder and captains. 3. Rival of the day, Beat me, result card. 4. Test with 20-30 people. 5. Mastery and the goalkeeper's trust. 6. Goal clip. 7. Friend against friend.
