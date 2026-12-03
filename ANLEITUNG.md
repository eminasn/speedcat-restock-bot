# Speedcat Restock-Bot – Einrichtung (5 Minuten)

Überwacht **Foot Locker DE** (Puma Speedcat Ballet, Alpine Snow-Frosted Ivory, Art. 315217086602)
jede Minute und schickt dir **sofort eine Telegram-Nachricht**, wenn Größe **36 oder 37** wieder online bestellbar ist.

## 1. Telegram-Bot anlegen
1. In Telegram **@BotFather** öffnen → `/newbot`
2. Namen vergeben (z. B. `Speedcat Alarm`) und Benutzernamen (muss auf `bot` enden, z. B. `speedcat_alarm_xyz_bot`)
3. BotFather schickt dir einen **Token** (sieht aus wie `123456789:AAH...`). Den kopieren.

## 2. Bot verbinden
Im Ordner mit dem Bot ein Terminal öffnen und ausführen:

```
python speedcat_bot.py --setup
```

- Token einfügen → Enter
- Dann in Telegram deinen neuen Bot öffnen, **START** drücken und irgendwas schreiben
- Es kommt „✅ Verbunden!“, Token und Chat-ID stehen jetzt in `config.json`

> Soll die Nachricht an jemand anderen (die Person mit Gr. 36) gehen? Dann schreibt **diese Person** dem Bot beim Setup.
> Für eine Gruppe: Bot in die Gruppe einladen und beim Setup dort etwas schreiben, dann bekommen alle die Nachricht.

## 3. Starten
Doppelklick auf **`start.bat`**. Das Fenster offen lassen, der Bot meldet sich in Telegram mit „🤖 Bot läuft“.

**Automatisch beim PC-Start:** `Win + R` → `shell:startup` → eine Verknüpfung zu `start.bat` dort hineinlegen.

## Was du bekommst
| Ereignis | Nachricht |
|---|---|
| Gr. 36/37 wieder da | 🚨 3× „WIEDER DA: Größe 36!“ + Kauf-Link |
| Wieder ausverkauft | ❌ kurze Info |
| Foot Locker blockt/Seite kaputt (10× in Folge) | ⚠️ Warnung |

## Anpassen (`config.json`)
- `"sizes": ["36", "37"]`: Größen ändern
- `"interval_seconds": 60`: Prüfintervall (nicht unter 30 gehen, sonst droht eine Sperre)
- `"sku"`: anderer Foot-Locker-Artikel (Nummer aus der Produkt-URL)

Test ohne Telegram: `python speedcat_bot.py --once`

**Wichtig:** Der Bot läuft nur, solange der PC an ist und nicht im Ruhezustand.
