# Pauli & Co Federwiege – Home Assistant (Beta 0.2.0b1)

Inoffizielle Custom Integration für den Motor **Pauli & CO pure** (Bluetooth LE).
Die Integration liest alle Werte und kann den Motor **starten/stoppen** und die **Stufe** einstellen.
Geschrieben wird nur auf „Motor läuft“ (`1`/`0`) und „Stufe“ (begrenzt auf 1–12).

## Installation über den Marketplace (HACS)

1. **Marketplace → ⋮ → Benutzerdefinierte Repositories**
2. Repository `https://github.com/reyedwn/ha-pauli-federwiege`, Typ **Integration**
3. „Pauli & Co Federwiege“ installieren, Home Assistant neu starten.

## Manuelle Installation

1. Den Ordner `custom_components/pauli_federwiege` nach `/config/custom_components/` auf
   deinen Home-Assistant-Server kopieren (z. B. per Samba-, SSH- oder File-Editor-App).
2. Home Assistant neu starten.
3. Pauli-App auf dem Handy schließen (der Motor erlaubt nur **eine** Verbindung).
4. Die Wiege sollte unter **Einstellungen → Geräte & Dienste** als „Entdeckt“ auftauchen.
   Sonst: **Integration hinzufügen → Pauli & Co Federwiege**.

Home Assistant erreicht den Motor über einen lokalen Bluetooth-Adapter oder einen
ESPHome-Bluetooth-Proxy. Der Proxy muss Verbindungen erlauben
(`bluetooth_proxy: active: true`) und in Reichweite der Wiege stehen.

## Optionen (Zahnrad an der Integration)

| Option | Standard | Wirkung |
|---|---|---|
| Verbindung dauerhaft halten | an | Live-Werte per Notification. Die Pauli-App kommt dann nicht an den Motor. |
| Abfrageintervall | 60 s | Wie oft alle Werte neu gelesen werden. Ist die Verbindung nicht dauerhaft, verbindet sich HA nur kurz und trennt danach wieder. |

Wenn du die App weiter nutzen willst: dauerhafte Verbindung aus und Intervall z. B. 300 s.

## Bedienung

| Entität | Wirkung |
|---|---|
| Schalter **Schwingen** | an = Start (`1`), aus = Stopp (`0`) |
| Regler **Stufe einstellen** | Stufe 1–12 setzen (12 ist der höchste bisher gesehene Wert) |
| Knopf **Start wiederholen** | schickt den Startbefehl noch einmal |

Wie in der App startet die Wiege manchmal nicht beim ersten Anlauf, sondern macht nur eine
Auf-und-ab-Bewegung, obwohl der Motor „läuft“ meldet. Dann **Start wiederholen** drücken.

## Entitäten

| Entität | Characteristic | Wert / Einheit | Status |
|---|---|---|---|
| Akku (%) | `b2ecc691…` | 100 | bestätigt |
| Stufe | `600441c1…` | 10 → 11 → 12 | bestätigt |
| Timer Restzeit | `04eb84ff…` | Sekunden | bestätigt |
| Timer Dauer | `ca1b497a…` | 7200 s = 2 h | bestätigt |
| Motor läuft | `b206b37f…` | 1 = an | bestätigt |
| Sicherheitsstopp | `dd4254fd…` | 0 | vermutet |
| Status c804 (roh) | `c804b020…` | 1 | unbekannt |
| Einstellung 24f7 (roh) | `24f76ad3…` | 1,5,11 | unbekannt |
| Wert 5244 (roh) | `5244aab8…` | 100 | unbekannt |
| Wert a4fe (roh) | `a4feaf2d…` | 75 | unbekannt |

Jede Entität hat die Attribute `raw` (Rohwert) und `uuid`. So lässt sich im Verlauf
nachvollziehen, welcher Wert sich bei welcher Aktion ändert.

## Debug-Log

```yaml
logger:
  logs:
    custom_components.pauli_federwiege: debug
```

Oder in der UI: Integration → ⋮ → **Debug-Protokollierung aktivieren**.

## Hilfsskripte (macOS)

- `ble_scan.py` – BLE-Geräte in der Nähe auflisten
- `ble_gatt.py` – Services/Characteristics des Motors auslesen (nur lesend)
- `gatt_result.txt` – erster Dump (Firmware 2.5, Hardware 1.7)
