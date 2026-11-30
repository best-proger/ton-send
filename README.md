# ton-send

TON kripto-valyutasini yuboradigan kichik CLI skript. Wallet v4r2 (Tonkeeper,
MyTonWallet bilan mos) ishlatiladi.

Ikki fayl bor, backendga qarab birini tanlaysiz:

- `ton_toncenter.py` — toncenter.com API, kalit shart emas
- `ton_tonapi.py` — tonapi.io API, `TONAPI_KEY` talab qiladi

## O'rnatish

```
git clone <repo-url>
cd ton-send

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

## Sozlash

```
cp .env.example .env
```

`.env` faylini to'ldirasiz:

```
MNEMONIC=sizning 24 so'zli seed iborasi
TONAPI_KEY=
```

- `MNEMONIC` — har ikkala skript uchun kerak (24 so'z)
- `TONAPI_KEY` — faqat `ton_tonapi.py` uchun, tonconsole.com dan olinadi
- `TONCENTER_KEY` — ixtiyoriy, toncenter.com kaliti (limit oshiradi)

## Ishlatish

Kalitsiz:

```
python ton_toncenter.py
```

Kalit bilan:

```
python ton_tonapi.py
```

Skript adres, miqdor va commentni so'raydi, keyin tasdiqlashni kutadi:

```
Backend: toncenter (kalitsiz)
Sizning wallet: UQxxxxxxxxxxxxxxxxxxxxxxxxxxxx
Balans: 0.1059 TON

1) Qabul qiluvchi adresi: UQyyyyyyyyyyyyyyyyyyyyyyyy
2) Miqdor (TON): 0.1
3) Comment (ixtiyoriy):

0.1 TON -> UQyyyyyyyyyyyyyyyyyyyyyyyy
Comment: -
Tasdiqlaysizmi? (y/n): y
Yuborildi, tasdiqlanishi kutilmoqda...
Tasdiqlandi!
```

## Eslatma

- `.env` faylini GitHubga yuklamang, mnemonic ochilib qoladi. `.gitignore` bunga qarshi sozlangan.
- Yuborilgan TON qaytarilmaydi, adresni tekshirib yuboring.
- Katta mablag' uchun alohida wallet ishlatsh tavsiya etiladi.

## Tuzilishi

```
ton-send/
  ton_toncenter.py
  ton_tonapi.py
  .env.example
  requirements.txt
  README.md
  LICENSE
  .gitignore
```

## Litsenziya

MIT