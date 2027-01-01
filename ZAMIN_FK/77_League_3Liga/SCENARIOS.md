# 3-LIGA · 1-mavsum — ssenariylar (seed 20270101)

## Boshlanish sharti (va'da)
- Taklifnoma sharti: **mashq stadioni 3 000 muxlisda ochiladi** → 1-tur ochilgandan keyingi 7 kun ichida.
- **A (3 000 ga yetildi):** «Stadion ochildi» Reel → 1-tur e‘loni (qur‘a-shou: 12 klub, jadval) → har hafta 1 tur.
- **B (yetilmadi):** liga oldi kontenti: klublar tanishtiruvi (har Reel 1 klub + XI dagi real muxlislar), «1-tur sanasi = 3 000 kuni» hisoblagich.

## Mavsum yoyi (oldindan simulyatsiya; videoda faqat o‘sha kuni ochiladi)
1. **1–3 tur — sekin start:** ZAMIN FK 3 ta durrang (VOIDRAX 3–3, UZBEK LIONS 1–1, BURGUT 0–0), 8-o‘rin. Hikoya: «yangi klub, yangi tarkib, hali o‘ynalishmagan».
2. **4–7 tur — burilish:** GLADIATOR 1–4 (▲4-o‘rin), CLUB JUNIORS 1–3 (mag‘lubiyat), MAROQAND 0–4, UNITED KIDS 2–1 → 12 ochko, 4-o‘rin. Hikoya: almashtirishlar ishlayapti — faol muxlislar gol uradi.
3. **8–10 tur — pasayish:** BLACK STAR 2–2, XUJUM 0–3, LEGENDS 3–1. Hikoya: «eng kuchli raqiblar» + yangi almashtirish kerakmi.
4. **11-tur — yakun:** ZAMIN FK 4–1 INSTA FC (kubok egasi) → **5-o‘rin, 16 ochko**.
- **Chempion:** LEGENDS FC 25 (kubok finalisti). **Kumush:** UZBEK LIONS 24 (yetakchi 3–9 turda). **Bronza:** CLUB JUNIORS 21.
- **Pastda:** INSTA FC (kubok egasi!) oxirgi — 7 ochko; hikoya: «kubok ≠ liga».
- **Eng yaxshi to‘purar:** @13_.new (XUJUM FC) 14 gol; ZAMIN FK da @muhammad_sobir_x7 7 gol.
- **Derbi:** 5-tur LEGENDS FC 1–0 INSTA FC (kubok finali qayta o‘yini).

## Har tur = 1 Reel (format: 25% o‘yin / 75% loyiha kontenti)
| Blok | Kontent |
|---|---|
| Hook 0–5 s | Tur natijasidan bir jumla (masalan «Kubok egasi oxirgi o‘rinda!») — har safar boshqa hook |
| O‘yin 25% | ZAMIN FK o‘yini + gol muallifi (real muxlis, @username) |
| 75% | jadval (yetakchi + ZAMIN FK o‘rni ▲▼), keyingi tur e‘loni, asosiy/zaxira almashtirish, mashq stadioni/obuna, «1 layk = 15 000 so‘m» |
| CTA | izohga pozitsiya + obuna; keyingi o‘yinda kim o‘ynashini faollik hal qiladi |
Har kuni 3–4 story: jadval kartasi, tur e‘loni, pozitsiya/vote DM, viktorina.

## Qoidalar
- Natija o‘yin kunidan oldin oshkor qilinmaydi (jadval kartalarida faqat o‘tgan turlar).
- ZAMIN FK XI = o‘sha kundagi ASOSIY tarkib; almashtirish bo‘lsa, **faqat gol muallifi ismlari** yangilanadi (natija/seed o‘zgarmaydi): `league.js` dagi `ZAMIN.xi` ni yangilab, qayta ishga tushiring — ochilgan turlarni qo‘lda qulflang.
- Faollik raqamlari ko‘rsatilmaydi. Maxfiy o‘yin tilga olinmaydi (faqat «sir» ishorasi).
- Fayllar: `league.js` (generator), `data/fixtures.csv`, `data/tables.csv`, `data/season.json`, `LEAGUE.md` (barcha turlar/jadvallar).
