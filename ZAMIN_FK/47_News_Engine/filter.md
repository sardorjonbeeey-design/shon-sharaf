# News filter v1 (ZAMIN FK -> football analysis page)
Focus: (A) Uzbek football incl. Uzbek players/clubs/national team in international tournaments (AFC CL Elite, World Cup qualifiers) AND Uzbek players in ANY foreign league (Europe, Russia, Turkey, Gulf, Asia, MLS...): Shomurodov, Khusanov, Fayzullaev, Urunov, Masharipov, Abdixoliqov, Zaynutdinov etc. (watchlist auto-extended from news); (B) main clubs: Real Madrid, Barcelona, Man City, Liverpool, Arsenal, Man United, Chelsea, Bayern, PSG + Messi/Ronaldo.
## Hard drops (except Uzbek players abroad)
Non-football sports (chess included), youth/women/lower leagues, betting/odds, ticket/travel ads, items older than 36 h, items with a single source.
## Score 0-10
+4 Uzbek angle (incl. Uzbek player abroad, any league/club size; lower-league rule waived for them) | +3 main club or Messi/Ronaldo/Mbappe | +2 debatable (claim possible) | +1 <12 h | +1 >=3 sources. Need >=2 sources. Take top 1-2 per day (tie: Uzbek first).
## Reel structure (30-45 s)
5 s news hook -> 1 bold take + 2-3 sourced facts -> "Kim haq?" question. Weekly: prediction round + top-5 fans.
## Daily run (scheduled session)
firecrawl_search (news, tbs=qdr:d): "Uzbekistan football", "O'zbekiston terma jamoasi", "Shomurodov / Fayzullaev / Khusanov / Masharipov", club names; rank by score; verify 2 sources; write script; render; send reel+caption.
## Test run 2026-12-11
1. Real Madrid 4-x Arsenal, 5 English clubs winless in CL week (3+ sources, 2 h) -> score 8 -> TAKE: Premier League vs La Liga.
2. Cannavaro extends Uzbekistan contract (qalampir.uz only, 6 h; Uzbek angle +4, needs 2nd source) -> 6, pending.
3. Lokomotiv win Uzbekistan Cup (kursiv.media, 3 h; Uzbek) -> 6, pending 2nd source.
4. Real Madrid/Barca/Chelsea race for Ruben Dias if Man City relegated (goal.com, transfermarkt) -> 7.
Dropped: Sindarov chess title (not football), Cuper leaving (unclear), ACL Neftchi (3 days old), UEFA Youth League, ticket packages.
## Photo policy (v1)
Real photos only from openly licensed sources (Wikimedia Commons: CC0 / CC BY / CC BY-SA). Always credit on the slide: "Foto: <author>, <licence>, Wikimedia Commons". CC BY-SA: credit + link + same licence; no editing that implies endorsement. Agency/press photos (Getty, Reuters, club media) are NOT usable even with credit. Fallback: club-neutral designed cards.
Candidates found: File:Khusanov ASSE RCL 2425.jpg (CC0), File:Abdukodir Khusanov.jpg (CC BY 4.0, olympic.uz), File:Erling Haaland 2023.jpg (CC BY-SA 4.0, Jacek Stanislawek). Fetch blocked: Wikimedia rate-limits the shared proxy IP (HTTP 429 / error page).
