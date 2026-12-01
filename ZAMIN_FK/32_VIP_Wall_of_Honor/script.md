# VIP / WALL OF HONOR — launch Reel (final structure built as master draft, 2026-11-29)

Format: Reel 1080×1920, 24 fps, 30.9 s, Uzbek Latin (apostrophes `o‘ g‘ ’`). Narrator: Poyo `elevenlabs-v4-tts`, voice `rwtcHtZgYU6HN2zLNBlf`, `language_code: uz`, tempo ×1.06 (ffmpeg `atempo`), lines in `reel/voice/`.
Offer: VIP · WALL OF HONOR · 100 founders (001–100) · 19 000 so‘m one-time (paid membership, not a donation) · permanent name on the Wall, in the club and on the Instagram page · private Telegram community · VIP members decide the next video or game together (non-binding wording kept as «birga hal qilamiz») · playing stays free.
Payment details, verification («men tekshiraman») and conditions are NOT in the Reel; they are sent by AutoDM after the comment «VIP» (see `VIP_OFFER.md`).

| # | Voice (uz) | On-screen |
|---|---|---|
| 1 Hook | Zamin FK tarixiga ismingiz yozilsa-chi? | stand plate, «Zamin FK tarixiga / ISMINGIZ / yozilsa-chi?» |
| 2 VIP | Bu — VIP. Wall of Honor. Faqat yuzta asoschi. Birinchi raqamdan yuzinchi raqamgacha. | giant gold VIP, WALL OF HONOR, 001–100 grid filling with a live count |
| 3 Club + Instagram | Ismingiz klubda ham, Instagram sahifamizda ham doimiy qoladi. | plate «001 \| SIZNING ISMINGIZ» typed with sparks, tags KLUBDA / INSTAGRAMDA |
| 4 You decide | Keyingi video yoki o‘yin qanday bo‘lishini — yopiq Telegram jamoada birga hal qilamiz. | «BIRGA HAL QILAMIZ», cards KEYINGI VIDEO / KEYINGI O‘YIN / SIZNING G‘OYANGIZ, Telegram chip |
| 5 Price | Bir martalik to‘lov — o‘n to‘qqiz ming so‘m. Bu pullik a’zolik. O‘yin esa bepul. | «19 000 SO‘M · BIR MARTALIK», «PULLIK A’ZOLIK», «O‘YIN BEPUL» |
| 6 CTA | Asoschi bo‘lmoqchimisiz? Izohga VIP deb yozing. | goat «…birinchi kim bo‘ladi?», «IZOHGA: «VIP»», «Obuna bo‘ling» |

Rules: no payment details/refund terms in the Reel; no squad position, XP advantage or guaranteed video appearance; any counter shown must be real (the grid is empty plates, not buyers); keep the virtual-project disclaimer; do not name the secret Telegram Mini App.

## Rebuild
`reel/src/film.html` (canvas, `renderAt(t)`), `render.js` (Playwright → ffmpeg, silent.mp4), `timing6.json` + `mix6.txt` (voice placement), sound effects were synthesized in Python (boom/tick/pop/whoosh), music `06_Episode_06/sfx/music.mp3` (0.20), crowd bed `03_Episode_03/sfx/crowd_bed.wav` (0.10), loudnorm −14 LUFS. The MP4 master is not in git (videos are git-ignored); regenerate or ask the owner for the file. Cover: `reel/cover.png` (`reel/src/cover.html`).
