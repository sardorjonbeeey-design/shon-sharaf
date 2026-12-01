# 16 JAMOA — tarkiblar videosi (≈ 52 s, 9:16)

Bugungi maqsad: faqat jamoalarni tanishtirish + g‘olibni qanday aniqlashni ovozga qo‘yish (1/2/3). O‘yinlar keyingi kunlarda.

Raqamlar: 7 489 izoh → 2 624 noyob izohchi → 1 067 obunachi → 272 tanlandi (16 jamoa × 11 + 6 zaxira). Natijani render oldidan Windsor bilan qayta tekshirish.

| # | Sek | Dav. | Ekranda | Ovoz (uz) |
|---|-----|------|---------|-----------|
| 1 | 0.0–2.5 | 2.5 | Bo‘sh maydon, hisoblagich 0 → **7 489 IZOH**, tepadan yuzlar yomg‘iri | «Yetti ming to‘rt yuz sakson to‘qqiz izoh.» |
| 2 | 2.5–5.0 | 2.5 | Olomon kichrayadi → **2 624 ODAM** (1 odam = 1 izoh) | «Ikki ming olti yuz yigirma to‘rt odam.» |
| 3 | 5.0–7.5 | 2.5 | Yana kichrayadi → **1 067 OBUNACHI**, qolganlari so‘nadi | «Obuna bo‘lganlari — bir ming oltmish yetti.» |
| 4 | 7.5–10.0 | 2.5 | **272 TANLANDI**, 16 gerb 4×4 setkada joyiga tushadi | «Tanlanganlar — ikki yuz yetmish ikki. O‘n olti jamoa.» |
| 5 | 10.0–14.0 | 4.0 | Echki kameraga yaqin, ahmoq jilmayish; pastda «КАК ТАНЛАДИК?» | **Echki:** «Qiyin bo‘ldi… shuning uchun ChatGPT tanladi. Layk soniga qarab!» **Diktor (yassi):** «Hahh, kazyol… sirni ochding.» |
| 6 | 14.0–17.0 | 3.0 | **Ekran 1/8** — JAMOA 1 va 2 (11 ta asosiy + 6 zaxira, 3 s) | «Black Star. Maroqand Fc.» |
| 7 | 17.0–20.0 | 3.0 | Ekran 2/8 — 3 va 4 | «Club Juniors. Xujum Fc.» |
| 8 | 20.0–23.0 | 3.0 | Ekran 3/8 — 5 va 6 | «Ijtimoyat Fc. Gladiator Fc.» |
| 9 | 23.0–26.0 | 3.0 | Ekran 4/8 — 7 va 8 | «Insta Fc. Fc Nurafshon.» |
| 10 | 26.0–29.0 | 3.0 | Ekran 5/8 — 9 va 10 | «Voidrax. Burgut Team.» |
| 11 | 29.0–32.0 | 3.0 | Ekran 6/8 — 11 va 12 | «Uzbek Lions. United Kids.» |
| 12 | 32.0–35.0 | 3.0 | Ekran 7/8 — 13 va 14 | «Daler Fc. Legends Fc.» |
| 13 | 35.0–38.0 | 3.0 | Ekran 8/8 — 15 va 16 | «Lost Boys. Tashkent Fc.» |
| 14 | 38.0–40.0 | 2.0 | Zaxira lavhasi: «TANLANMADINGIZMI? ZAXIRA — HAR KUNI ALMASHUV» | «Tanlanmadingizmi? Zaxira har kuni almashadi.» |
| 15 | 40.0–49.0 | 9.0 | **CTA — butun ekran, sarlavha «G‘OLIBNI QANDAY ANIQLAYMIZ?» + 3 qator:** `1 IZOH = GOL` (har 50 izoh — 1 gol) · `2 O‘YIN` (har kuni 2 o‘yin) · `3 PENALTI` · pastda `IZOHGA 1, 2 YOKI 3 · 24 SOAT · OBUNA SHART` | «G‘olibni qanday aniqlaymiz? Izohga bir, ikki yoki uch deb yozing. Bir — izoh gol. Ikki — o‘yin. Uch — penalti. Yigirma to‘rt soat, obuna shart.» |
| 16 | 49.0–52.0 | 3.0 | End card: gerb + «MUXLISLAR KUBOGI» + `seed` | — (yakuniy akkord) |

## Ovoz satrlari (prep_voice formati: raqam|boshlanish|matn)
```
01|Yetti ming to‘rt yuz sakson to‘qqiz izoh.
02|Ikki ming olti yuz yigirma to‘rt odam.
03|Obuna bo‘lganlari — bir ming oltmish yetti.
04|Tanlanganlar — ikki yuz yetmish ikki. O‘n olti jamoa.
05|Qiyin bo‘ldi… shuning uchun ChatGPT tanladi. Layk soniga qarab!
06|Hahh, kazyol… sirni ochding.
07|Black Star. Maroqand Fc.
08|Club Juniors. Xujum Fc.
09|Ijtimoyat Fc. Gladiator Fc.
10|Insta Fc. Fc Nurafshon.
11|Voidrax. Burgut Team.
12|Uzbek Lions. United Kids.
13|Daler Fc. Legends Fc.
14|Lost Boys. Tashkent Fc.
15|Tanlanmadingizmi? Zaxira har kuni almashadi.
16|G‘olibni qanday aniqlaymiz? Izohga bir, ikki yoki uch deb yozing. Bir — izoh gol. Ikki — o‘yin. Uch — penalti. Yigirma to‘rt soat, obuna shart.
```

## Ochiq savollar render oldidan
1. Jamoa nomlarini 16 ta tarkibga biriktirish (1–4 nomi eski klublar, ularning tarkibi alohida).
2. 7 489 raqamini Windsor/Instagramdan qayta tekshirish.

## O‘zgarish (v2)
- 4 eski klub (Prime Avangard, Prime Fc, Wakanda Team, Qayrat Fc) olib tashlandi: 16 ta yangi nom izohlardan, 16 ta yangi tarkib (`data/16_teams_linked.*`).
- Hook 4 xil fon/harakat: 7 489 (izoh chiplari yomg‘iri, ko‘k) → 2 624 (yashil maydon, nuqtalar filtri) → 1 067 (oltin halqa 41 %) → 272 (projektor + konfetti + 16 jamoa).
