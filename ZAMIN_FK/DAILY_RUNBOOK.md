# ZAMIN FK — Kundalik video ishlab chiqarish tartibi

> Ishlab chiqaruvchi: Claude (foydalanuvchi topshirig‘i, 2026-11-06).
> Har kuni bitta episod. Holat (ledger, tasdiqlangan rasmlar, gerb) shu repoda saqlanadi — har bir yangi sessiya shu fayllardan davom etadi.

## Kunlik sikl (Playbook: Ask → Close → Show → Carry)

| # | Kim | Nima | Natija |
|---|---|---|---|
| 1 | **Foydalanuvchi** | Cutoff (24 soat) bo‘lganda Claudega yuboradi: g‘olib izoh matni + layklari, ikkala post havolasi, Instagram + TikTok obunachilar soni, episod layklari, (kurs kerak emas: 1 layk = 15 000 so‘m) | Xom ma’lumot |
| 2 | Claude | `LEDGER.md` ni yangilaydi: ochilish balansi + layklar (kurs bo‘yicha so‘m) − xarajat = yopilish balansi | Qulflangan raqamlar |
| 3 | Claude | Brief → Script (5 bit, o‘zbekcha, 45–48 s) | `02_Episode_NN/script.md` |
| 4 | Claude | Art: tasdiqlangan masterlar asosida sahna kadrlari (Poyo) | `02_Episode_NN/assets/` |
| 5 | Claude | Sound: prezident ovozi + effektlar (ElevenLabs), har bit alohida fayl | `02_Episode_NN/voice/`, `sfx/` |
| 6 | Claude | Edit: 1080×1920, 30 fps MP4 + subtitrlar + caption matni | `02_Episode_NN/exports/` |
| 7 | **Foydalanuvchi** | Telefonda ko‘radi → “tasdiq” yoki tuzatish | Tasdiqlangan MP4 |
| 8 | **Foydalanuvchi** | Instagram va TikTokga joylaydi, cutoff vaqtini yozadi | Yangi sikl |

Claude Instagram/TikTokga o‘zi joylay olmaydi va izohlarni o‘qiy olmaydi — 1- va 8-qadamlar foydalanuvchida.

## Har kuni tekshiriladi
- `00_ENGAGEMENT_PRINCIPLES.md` — tekshiruv ro‘yxati.
- Playbook 20-bet “Before the whistle”: STORY · VOTE · WORLD · NUMBERS · VIDEO · NEXT.
- Davomiylik: oldingi episodlarda o‘zgargan narsalar (ta’mir, yangi o‘yinchi, echki) saqlanadi.

## Kunlik hikoyalar (STORY) — 3–4 ta dizayn, har kuni (2026-12-24, foydalanuvchi topshirig‘i)
Video bilan bir qatorda har kuni **3–4 story dizayni** tayyorlanadi va joylanadi.
1. **Shablon:** oxirgi `NN_Stories_SetK/*.html` (masalan `63_Stories_Set5`) nusxalanadi → yangi `NN_Stories_SetK/`; `shoot.js` → `exports/*.jpg` (1080×1920).
2. **Tarkib (tartib):** (a) kunlik raqam/progress (mashq stadioni N / 3 000, Windsor keshi), (b) video/Reelga yo‘naltiruvchi yoki ovoz berish (1/2/3, DM orqali), (c) viktorina (A/B/C, DM), (d) ixtiyoriy: eng faol muxlislar / yangi e’lon.
3. **Taqiq:** o‘yin natijasi (kubok tugagan), yopiq loyiha ko‘rinishi/nomi, soxta o‘rin soni.
4. **Joylash:** Windsor `upload_image` → curl → `create_story` (akkaunt `17841480304279830`). Instagram API rejalashtirmaydi → `send_later` eslatmalar, 1 soat farq bilan, birinchisi video postdan keyin. Dublikatni oldini olish: vaqt tugasa 75 s kutib o‘sha so‘rovni 1 marta qayta yuborish.
5. Har story joylangach media id `CONTENT_INDEX.md` ga yoziladi.

## Qiziqish (curiosity) formati — 2026-12-28, foydalanuvchi namunasi (1–10 mln ko‘rgan videolar)
Nega ishlaydi: tomosha qiluvchi «bu nima? nima bo‘layapti? nima bo‘ladi?» deb qiziqadi. Qoida: (1) 0–3 s da tushunarsiz, jozibali harakat + «BU NIMA?» savol; (2) jarayon asta-sekin ochiladi (nuqtalar → stadion), voice sirni saqlaydi; (3) oxirida hal bo‘lmagan savol («3 000 bo‘lsa — nima bo‘ladi?») + CTA «MEN»; (4) namunani 1:1 nusxalamang — ZAMIN uslubi (kalm glass, crest) saqlansin, REC/jang HUD ishlatilmasin. Shablon: `72_Reel_Nuqtalar` (canvas simulyatsiya, har nuqta = 1 muxlis, 3 000 o‘rin, 262 qorong‘i). Haftada kamida 2–3 ta shu formatda: g‘oyalar — jamoa tarkibi yig‘ilishi, layk→so‘m oqimi, stadion qurilishi bosqichlari (ustalar nuqta-bosqich), kubok yo‘li.

> 2026-12-29 NATIJA: qiziqish (curiosity) formati EP58 trialda 1 053 reach oldi (<5 000) — zaif deb topildi; 2–3 marta/hafta qoidasi BEKOR. Ism + pozitsiya + almashtirish formatiga qayting.

## 3-liga epizod qoidasi (foydalanuvchi, 2027-01)
Har liga videosi: **25% o‘yin (hisob, gol muallifi, jadval) / 75% hikoya, fantastika, «vau» lahzasi, ijodiy o‘zgarish** (`77_League_3Liga/STORYLINES.md`: epizod shabloni va 8 ta vosita; har epizodda bitta vosita, takrorlanmasin). Liga 3 000 muxlisda stadion ochilgach boshlanadi; undan oldin — liga oldi hikoyalari (konvert, klub dosyelari, Rustam aka/echki) ham 25/75 (25% raqib/o‘yin-prognoz, 75% hikoya).
