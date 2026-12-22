# EP51 — «ECHKI KLUB PULINI O‘G‘IRLADI» (≈36 s, 9:16) — 3-liga tayyorgarligi + pul + echki
Faktlar: oxirgi 5 reel = 177 layk (Windsor, 2026-12-22) × 15 000 so‘m = **2 655 000 so‘m** («ikki million olti yuz ellik besh ming»); 1 layk = 15 000 so‘m (LEDGER qoidasi); obunachilar 2 681 (kesh) → yana 319.
Echki spritelari: `01_Art_Direction/Sprites/goat_side.png`, `goat_chew.png`, `24_Cup_V1_Elon/assets/goat_talk.png`. Stadion: `web/stadium` (3D harness). Byudjetning joriy raqami LEDGER’da yo‘q — video uni KO‘RSATMAYDI.

| # | Vaqt | Ekran | Ovoz (UZ) |
|---|---|---|---|
| 1 HOOK | 0–3.5 | 0.0 s: stadion qorong‘i, qizil sirena yoritgichlari urib turadi, kadr titraydi. Echki xaltani ko‘tarib darvoza tomon yuguradi (siluet). Ulkan qizil: **KLUB PULI O‘G‘IRLANDI**. 1.5 s da xalta ustiga raqam «urib» chiqadi: **2 655 000** | Sirena + «DIQQAT! Klub puli o‘g‘irlandi! Ikki million olti yuz ellik besh ming so‘m!» |
| 2 | 3.5–9 | «KAZYOL» tergov taxtasi: 3 gumondor (echki, 2 tasi — muxlis nomlari yo‘q, faqat «?» siluet), qizil ip. Soat 00:00 | «Pul — sizning laykingizdan yig‘ilgan. Yetti kunda yuz yetmish yetti layk. Har biri — o‘n besh ming so‘m.» |
| 3 | 9–16 | Hisob ekrani: 177 × 15 000 = 2 655 000 (raqamlar bittadan to‘ladi). So‘ng kadr: echki chiqish eshigida, og‘zida xalta, «3-LIGA» yozuvi ortida | «Bu pul — uchinchi liga uchun. Mashq stadioni, yangi o‘yinchilar. Va echki hammasini olib qochdi!» |
| 4 TWIST | 16–24 | Qidiruv: kamera stadion bo‘ylab uchadi, 319 bo‘sh o‘rin yonib turadi (raqamsiz o‘rinlar!). Echki eng yuqori tribunada, xalta yonida. Pul tushmoqda | «Lekin echki bitta narsadan qo‘rqadi — to‘lib-toshgan stadiondan! Mashq stadioni uchun yana uch yuz o‘n to‘qqiz muxlis kerak.» |
| 5 | 24–30 | Pul qaytish hisobi: ekranda «LAYK = +15 000 SO‘M» hisoblagich; echki xaltani sekin qo‘yadi | «Siz layk bossangiz — pul qaytadi. Har bir layk — o‘n besh ming so‘m.» |
| 6 CTA | 30–36 | Katta uch qatorli: **1 LAYK = PUL QAYTADI** · **2 OBUNA = ECHKI QO‘RQADI** · **3 IZOHGA «ECHKI»**. Echki tomoshabinga yuzlanadi, 36.0 da kadr 1-kadrga qaytadi (loop) | «Layk bosing. Obuna bo‘ling. Izohga echki deb yozing — echkini birga tutamiz!» |

**Nega kuchli:**
- Hook 0.0 s da boshlanadi: sirena + qizil + katta raqam (jimlik yo‘q). Oldingi hooklar (gol, sanoq, izoh) dan farqli — «jinoyat».
- Raqam haqiqiy va o‘z qoidamizdan (layk × 15 000), shuning uchun tergov o‘ynoqi, lekin yolg‘on emas.
- Oxir 1-kadrga qaytadi (qayta ko‘rish), CTA — 3 ta bitta harakat: layk (+pul), obuna (+muxlis), «echki» izoh (AutoDM kalit so‘zi sifatida ishlatsa bo‘ladi).
Eslatma: «kazyol» = xabarchi/ikki yuzlamachi (canon). Qaror: tergovda muxlis ismlari yo‘q (xavfsiz). Build: EP50 papkasidan nusxa, `prep_voice.py` → `render.js` → `make.py`.
