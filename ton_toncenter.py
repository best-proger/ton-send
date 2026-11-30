#!/usr/bin/env python3
import os
import sys
import time

import requests
from dotenv import load_dotenv
from tonsdk.contract.wallet import Wallets, WalletVersionEnum
from tonsdk.utils import Address, bytes_to_b64str, to_nano

load_dotenv()

API_URL = os.getenv("TONCENTER_URL", "https://toncenter.com/api/v2").rstrip("/")
API_KEY = os.getenv("TONCENTER_KEY", "").strip()
FEE_RESERVE = 0.005


def headers():
    h = {"Content-Type": "application/json"}
    if API_KEY:
        h["X-API-Key"] = API_KEY
    return h


def get_json(url):
    for attempt in range(5):
        r = requests.get(url, headers=headers(), timeout=20)
        if r.status_code == 429:
            time.sleep(2.0 * (attempt + 1))
            continue
        r.raise_for_status()
        return r.json()
    r.raise_for_status()


def get_seqno(addr):
    try:
        r = requests.post(
            API_URL + "/runGetMethod",
            headers=headers(),
            json={"address": addr, "method": "seqno", "stack": []},
            timeout=20,
        )
        data = r.json()
        if not data.get("ok", True):
            return 0
        stack = data.get("result", {}).get("stack") or []
        if stack and stack[0][0] in ("num", "int"):
            return int(stack[0][1], 16)
        return 0
    except Exception:
        return 0


def get_balance(addr):
    data = get_json(API_URL + "/getAddressBalance?address=" + addr)
    return int(data.get("result", 0)) / 1e9


def send_boc(boc):
    data = None
    for attempt in range(10):
        r = requests.post(
            API_URL + "/sendBoc", headers=headers(), json={"boc": boc}, timeout=20
        )
        try:
            data = r.json()
        except Exception:
            data = {"ok": False, "raw": r.text}
        if r.status_code == 429 or "ratelimit" in str(data).lower():
            wait = 5.0 * (attempt + 1)
            print("  Ratelimit, %ds kutamiz... (%d/10)" % (wait, attempt + 1), flush=True)
            time.sleep(wait)
            continue
        break
    if r.status_code != 200 or not (isinstance(data, dict) and data.get("ok", False)):
        msg = data.get("error", data) if isinstance(data, dict) else data
        sys.exit("XATO: tarmoq qabul qilmadi: %s %s" % (r.status_code, msg))


def load_wallet():
    mnemonic = os.getenv("MNEMONIC", "").split()
    if len(mnemonic) != 24:
        sys.exit("XATO: .env faylda MNEMONIC (24 ta so'z) topilmadi.")
    _, _, _, wallet = Wallets.from_mnemonics(mnemonic, WalletVersionEnum.v4r2, 0)
    return wallet


def send_ton(wallet, to_addr, amount, comment):
    my_addr = wallet.address.to_string(True, True, False)
    seqno = get_seqno(my_addr)
    query = wallet.create_transfer_message(
        to_addr=to_addr,
        amount=to_nano(amount, "ton"),
        seqno=seqno,
        payload=comment or None,
        send_mode=3,
    )
    boc = bytes_to_b64str(query["message"].to_boc(False))
    send_boc(boc)
    print("Yuborildi, tasdiqlanishi kutilmoqda...", end="", flush=True)
    for _ in range(30):
        time.sleep(2)
        print(".", end="", flush=True)
        try:
            if get_seqno(my_addr) > seqno:
                print("\nTasdiqlandi!")
                return True
        except requests.RequestException:
            pass
    print("\nOgohlantirish: 60 soniyada tasdiqlanmadi. Tonviewer'dan tekshiring.")
    return False


def main():
    wallet = load_wallet()
    my_addr = wallet.address.to_string(True, True, False)
    balance = get_balance(my_addr)
    print("Backend: toncenter (kalitsiz)")
    print("Sizning wallet: %s" % my_addr)
    print("Balans: %.4f TON\n" % balance)

    to_addr = input("1) Qabul qiluvchi adresi: ").strip()
    try:
        Address(to_addr)
    except Exception:
        sys.exit("XATO: adres noto'g'ri.")

    try:
        amount = float(input("2) Miqdor (TON): ").replace(",", "."))
    except ValueError:
        sys.exit("XATO: miqdor son bo'lishi kerak.")
    if amount <= 0:
        sys.exit("XATO: miqdor 0 dan katta bo'lishi kerak.")
    if amount + FEE_RESERVE > balance:
        sys.exit("XATO: balans yetarli emas (%.4f TON)." % balance)

    comment = input("3) Comment (ixtiyoriy): ").strip()
    print("\n%s TON -> %s\nComment: %s" % (amount, to_addr, comment or "-"))
    if input("Tasdiqlaysizmi? (y/n): ").strip().lower() != "y":
        sys.exit("Bekor qilindi.")
    send_ton(wallet, to_addr, amount, comment)


if __name__ == "__main__":
    main()