"""
Foot Locker DE Restock-Bot -> Telegram
Puma Speedcat Ballet, Alpine Snow-Frosted Ivory (Art. 315217086602)

Nur Python-Standardbibliothek, keine Installation nötig.

  python speedcat_bot.py --setup   # Chat-ID herausfinden + in config.json speichern
  python speedcat_bot.py --once    # einmal prüfen und Status ausgeben (Test)
  python speedcat_bot.py           # Dauerbetrieb (lokal)
  python speedcat_bot.py --check   # ein Durchlauf mit state.json (für GitHub Actions)
"""

import json
import os
import random
import subprocess
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

try:  # Emojis in der Windows-Konsole
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = Path(__file__).resolve().parent
CONFIG_PATH = HERE / "config.json"
STATE_PATH = HERE / "state.json"

DEFAULTS = {
    "telegram_token": "",
    "chat_id": "",
    "sku": "315217086602",
    "sizes": ["36", "37"],
    "interval_seconds": 60,
}

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0 Safari/537.36"
)


def log(msg):
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {msg}", flush=True)


def load_config():
    cfg = dict(DEFAULTS)
    if CONFIG_PATH.exists():
        cfg.update(json.loads(CONFIG_PATH.read_text(encoding="utf-8")))
    # GitHub Actions: Zugangsdaten kommen aus Secrets (Umgebungsvariablen)
    cfg["telegram_token"] = os.environ.get("TELEGRAM_TOKEN") or cfg["telegram_token"]
    cfg["chat_id"] = os.environ.get("TELEGRAM_CHAT_ID") or cfg["chat_id"]
    if os.environ.get("WATCH_SIZES"):
        cfg["sizes"] = [s.strip() for s in os.environ["WATCH_SIZES"].split(",") if s.strip()]
    cfg["sizes"] = [str(s) for s in cfg["sizes"]]
    return cfg


def save_config(cfg):
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")


# ---------------------------------------------------------------- Foot Locker

def product_url(sku):
    return f"https://www.footlocker.de/de/product/~/{sku}.html"


def fetch_sizes(sku):
    """Gibt {größe: verfügbar(bool)} für den Artikel zurück."""
    req = urllib.request.Request(
        product_url(sku) + f"?_={int(time.time())}",
        headers={
            "User-Agent": UA,
            "Accept": "text/html,application/xhtml+xml",
            "Accept-Language": "de-DE,de;q=0.9",
            "Cache-Control": "no-cache",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        html = r.read().decode("utf-8", errors="replace")

    sizes = {}
    pattern = (
        r'"sku":"' + re.escape(sku) + r'"(?:(?!"sku":).)*?"size":"([\d.]+)"'
        r'(?:(?!"sku":).)*?"inventoryAvailable":(true|false)'
    )
    for m in re.finditer(pattern, html, re.S):
        sizes.setdefault(m.group(1), m.group(2) == "true")
    if not sizes:
        raise RuntimeError("Keine Größen-Daten gefunden (Seite geändert oder blockiert)")
    return sizes


# ------------------------------------------------------------------ Telegram

def tg(token, method, **params):
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/{method}", data=data)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def send(cfg, text):
    try:
        tg(cfg["telegram_token"], "sendMessage", chat_id=cfg["chat_id"], text=text,
           disable_web_page_preview="false")
    except Exception as e:
        log(f"Telegram-Fehler: {e}")


# --------------------------------------------------------------------- Modi

def setup(cfg):
    if not cfg["telegram_token"]:
        cfg["telegram_token"] = input("Bot-Token von @BotFather einfügen: ").strip()
        save_config(cfg)
    me = tg(cfg["telegram_token"], "getMe")["result"]
    print(f"\nBot gefunden: @{me['username']}")
    print(f"Öffne jetzt Telegram, suche @{me['username']}, drück START und schick irgendeine Nachricht.")
    print("Warte auf Nachricht ...")
    while True:
        upd = tg(cfg["telegram_token"], "getUpdates", timeout=30).get("result", [])
        for u in upd:
            chat = (u.get("message") or {}).get("chat")
            if chat:
                cfg["chat_id"] = str(chat["id"])
                save_config(cfg)
                send(cfg, "✅ Verbunden! Ich melde mich, sobald Größe "
                          + "/".join(cfg["sizes"]) + " wieder verfügbar ist.")
                print(f"Chat-ID {cfg['chat_id']} gespeichert.")
                push_github_secrets(cfg)
                return


def push_github_secrets(cfg):
    """Token + Chat-ID als GitHub-Secrets ins Repo dieses Ordners schreiben (via gh)."""
    if not (HERE / ".git").exists():
        print("Kein GitHub-Repo in diesem Ordner – lokal mit start.bat starten.")
        return
    for name, value in (("TELEGRAM_TOKEN", cfg["telegram_token"]),
                        ("TELEGRAM_CHAT_ID", cfg["chat_id"])):
        r = subprocess.run(["gh", "secret", "set", name], input=value, text=True,
                           cwd=HERE, capture_output=True)
        if r.returncode != 0:
            print(f"Konnte {name} nicht bei GitHub setzen: {r.stderr.strip()}")
            return
    print("✅ Secrets bei GitHub gesetzt. Der Bot läuft ab jetzt 24/7 auf GitHub.")
    subprocess.run(["gh", "workflow", "run", "check.yml"], cwd=HERE)


# ------------------------------------------------- GitHub Actions: 1 Durchlauf

def check(cfg):
    """Einmal prüfen, mit letztem Stand aus state.json vergleichen, ggf. melden."""
    state = json.loads(STATE_PATH.read_text(encoding="utf-8")) if STATE_PATH.exists() else {}

    # Nur Token gesetzt? Chat-ID aus der ersten Nachricht an den Bot holen und merken.
    if cfg["telegram_token"] and not cfg["chat_id"]:
        cfg["chat_id"] = state.get("chat_id", "")
        if not cfg["chat_id"]:
            try:
                for u in tg(cfg["telegram_token"], "getUpdates").get("result", []):
                    chat = (u.get("message") or {}).get("chat")
                    if chat:
                        cfg["chat_id"] = state["chat_id"] = str(chat["id"])
                        break
            except Exception as e:
                log(f"Telegram getUpdates fehlgeschlagen: {e}")

    if not (cfg["telegram_token"] and cfg["chat_id"]):
        sizes = fetch_sizes(cfg["sku"])  # Abruf trotzdem testen
        log("Abruf OK: " + " ".join(k for k, v in sizes.items() if v))
        log("Telegram noch nicht verbunden: TELEGRAM_TOKEN-Secret setzen und dem Bot schreiben.")
        return
    last = state.get("sizes", {})
    url = product_url(cfg["sku"])
    watch = cfg["sizes"]

    try:
        sizes = fetch_sizes(cfg["sku"])
    except Exception as e:
        state["fails"] = state.get("fails", 0) + 1
        log(f"Fehler ({state['fails']}x in Folge): {e}")
        if state["fails"] == 6:  # ~30 min am Stück kaputt
            send(cfg, f"⚠️ Foot-Locker-Abruf schlägt seit {state['fails']} Läufen fehl: {e}\n"
                      "Ich versuche es weiter.")
        STATE_PATH.write_text(json.dumps(state, indent=2), encoding="utf-8")
        return

    if state.get("fails", 0) >= 6:
        send(cfg, "✅ Abruf funktioniert wieder.")
    state["fails"] = 0

    status = {s: sizes.get(s, False) for s in watch}
    log("Status: " + ", ".join(f"{s}={'✅' if v else '❌'}" for s, v in status.items())
        + " | alle: " + " ".join(k for k, v in sizes.items() if v))

    if not state.get("started"):
        send(cfg, f"🤖 Bot läuft jetzt 24/7 auf GitHub. Überwache Größe {', '.join(watch)}.\n"
                  f"Aktuell: " + ", ".join(f"{s} {'✅' if v else '❌'}" for s, v in status.items())
                  + f"\n{url}")
        state["started"] = True

    newly = [s for s in watch if status[s] and not last.get(s)]
    gone = [s for s in watch if not status[s] and last.get(s)]
    if newly:
        msg = (f"🚨 WIEDER DA: Größe {', '.join(newly)}!\n\n"
               f"Puma Speedcat Ballet – Alpine Snow-Frosted Ivory\nJETZT KAUFEN 👉 {url}")
        for _ in range(3):
            send(cfg, msg)
            time.sleep(1)
        log(f"BENACHRICHTIGT: {newly}")
    if gone:
        send(cfg, f"❌ Größe {', '.join(gone)} wieder ausverkauft.")

    state["sizes"] = status
    # ändert sich 1x pro Woche -> Commit -> GitHub deaktiviert den Zeitplan nicht (60-Tage-Regel)
    state["week"] = datetime.now().strftime("%G-W%V")
    STATE_PATH.write_text(json.dumps(state, indent=2), encoding="utf-8")


def run(cfg, once=False):
    if not (cfg["telegram_token"] and cfg["chat_id"]) and not once:
        sys.exit("config.json unvollständig – erst 'python speedcat_bot.py --setup' ausführen.")

    url = product_url(cfg["sku"])
    watch = cfg["sizes"]
    last = {s: None for s in watch}
    fails = 0
    fail_alerted = False

    if not once:
        send(cfg, f"🤖 Bot läuft. Überwache Größe {', '.join(watch)} "
                  f"alle ~{cfg['interval_seconds']}s.\n{url}")

    while True:
        try:
            sizes = fetch_sizes(cfg["sku"])
            status = {s: sizes.get(s, False) for s in watch}
            log("Status: " + ", ".join(f"{s}={'✅' if v else '❌'}" for s, v in status.items())
                + " | alle: " + " ".join(k for k, v in sizes.items() if v))
            if once:
                return

            if fail_alerted:
                send(cfg, "✅ Abruf funktioniert wieder.")
            fails, fail_alerted = 0, False

            newly = [s for s in watch if status[s] and last[s] is not True]
            gone = [s for s in watch if not status[s] and last[s] is True]
            if newly:
                msg = f"🚨 WIEDER DA: Größe {', '.join(newly)}!\n\nPuma Speedcat Ballet – Alpine Snow-Frosted Ivory\nJETZT KAUFEN 👉 {url}"
                for _ in range(3):  # 3x, damit's auffällt
                    send(cfg, msg)
                    time.sleep(1)
                log(f"BENACHRICHTIGT: {newly}")
            if gone:
                send(cfg, f"❌ Größe {', '.join(gone)} wieder ausverkauft.")
            last = status
        except Exception as e:
            fails += 1
            log(f"Fehler ({fails}x): {e}")
            if once:
                raise
            if fails >= 10 and not fail_alerted:
                send(cfg, f"⚠️ Abruf schlägt seit {fails} Versuchen fehl: {e}\n"
                          "Bot läuft weiter und versucht es erneut.")
                fail_alerted = True

        wait = cfg["interval_seconds"] + random.uniform(-10, 15)
        if fails:
            wait = min(600, wait * (1 + fails / 3))
        time.sleep(max(30, wait))


if __name__ == "__main__":
    cfg = load_config()
    if "--setup" in sys.argv:
        setup(cfg)
    elif "--check" in sys.argv:
        check(cfg)
    else:
        run(cfg, once="--once" in sys.argv)
