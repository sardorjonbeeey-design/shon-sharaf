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
