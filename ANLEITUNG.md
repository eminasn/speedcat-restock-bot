# Speedcat Restock-Bot

Überwacht **Foot Locker DE**: Puma Speedcat Ballet, Alpine Snow-Frosted Ivory (Art. 315217086602).
Schickt **sofort eine Telegram-Nachricht**, wenn Größe **36 oder 37** wieder online bestellbar ist.

Läuft **24/7 auf GitHub Actions** (alle ~5 Min, kostenlos, PC kann aus sein).

## Einrichtung (einmalig, ~5 Min)

1. **Telegram-Bot anlegen:** In Telegram **@BotFather** öffnen und `/newbot` schicken. Namen und Benutzernamen vergeben (muss auf `bot` enden). Den **Token** kopieren.
2. **Token bei GitHub hinterlegen (geht auch vom Handy):**
   https://github.com/eminasn/speedcat-restock-bot/settings/secrets/actions/new
   Name: `TELEGRAM_TOKEN`, Secret: den Token einfügen, dann *Add secret*.
   Danach in Telegram deinen Bot öffnen, **START** drücken und „hi“ schreiben.
   Spätestens nach ein paar Minuten kommt: „🤖 Bot läuft jetzt 24/7 auf GitHub“.

   *Alternative am PC* (PowerShell):
   ```
   cd $HOME\Desktop
   gh repo clone eminasn/speedcat-restock-bot SpeedcatBot
   cd SpeedcatBot
   python speedcat_bot.py --setup
   ```
   Token einfügen, dann in Telegram deinen Bot öffnen, **START** drücken und irgendwas schreiben.
   Das Skript speichert Token und Chat-ID als **geheime GitHub-Secrets** und startet den ersten Lauf.
3. Fertig. Ab jetzt prüft GitHub alle ~5 Min.

## Nachrichten
| Ereignis | Nachricht |
|---|---|
| Gr. 36/37 wieder da | 🚨 3× „WIEDER DA: Größe 36!“ + Kauf-Link |
| Wieder ausverkauft | ❌ kurze Info |
| Foot Locker blockt (~30 Min am Stück) | ⚠️ Warnung |

## Sonstiges
- Größen ändern: in `.github/workflows/check.yml` die Zeile `WATCH_SIZES: "36,37"` anpassen
- Bot stoppen: GitHub → Repo → Actions → „Speedcat Restock-Check“ → ⋯ → *Disable workflow*
- Lokal statt GitHub: `start.bat` (läuft nur, solange der PC an ist)
- Test ohne Telegram: `python speedcat_bot.py --once`
