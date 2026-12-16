# TaskbarBattery

[English](README.md) · [Español](README.es.md) · [Français](README.fr.md) · **Deutsch** · [Italiano](README.it.md) · [Português](README.pt.md)

**Der Akkustand deiner Peripheriegeräte in der Windows-Taskleiste.**

Erstellt von **juanmaboca** mit **Claude**.

## Demo

![TaskbarBattery](docs/demo.gif)

## Funktionen
- Zeigt den Akkustand deiner Peripheriegeräte in der Taskleiste
- Akkustand in Prozent und ein Ladesymbol beim Laden
- Ein rotes X, wenn keine Daten vorliegen
- Das Symbol verschwindet, wenn du das Gerät oder seinen Empfänger abziehst
- Erkennt neue Geräte automatisch; bei Bedarf gibt es auch eine Aktualisieren-Schaltfläche
- Name und Akkustand beim Überfahren mit der Maus
- Auswahl der angezeigten Geräte

## Installation
1. Lade `TaskbarBattery-Setup.exe` unter **Releases** herunter.
2. Starte die Datei und wähle Sprache, Ordner, Desktopsymbol und Start mit Windows.
3. Das Installationsprogramm ist nicht signiert: Erscheint „Der Computer wurde durch Windows geschützt“,
   klicke auf **Weitere Informationen → Trotzdem ausführen**, nur wenn du es aus diesem Repository geladen hast.

Python muss nicht installiert werden.

## Bedienung
| Aktion | Ergebnis |
|---|---|
| Mauszeiger über ein Symbol | Name und Akkustand |
| Rechtsklick → Anpassen | Geräte und Prozentanzeige wählen, aktualisieren |
| Rechtsklick → Einstellungen | Sprache und Start mit Windows |
| Rechtsklick → Beenden | App schließen |

## Kompatibilität
Jeder Hersteller meldet den Akkustand anders, und diese App wurde nicht mit vielen Marken getestet. Wenn der Akkustand einer bestimmten Marke nicht angezeigt wird, hinterlasse gern einen Kommentar oder ein Issue.

| Gerät | Status |
|---|---|
| Headset HyperX Cloud III S Wireless | Getestet: Akku und Laden |
| Maus Razer DeathAdder V3 HyperSpeed | Getestet: Akku und Laden |
| Maus MCHOSE K7 Ultra | Getestet: Akku und Laden |
| Andere Geräte und Marken | Ungetestet |

Zwei Geräte genau desselben Modells erscheinen als eines.

## Datenschutz
Die einzige Internetverbindung besteht zu GitHub, um Updates zu suchen und herunterzuladen. Es speichert deine Optionen in der Windows-Registrierung unter
`HKEY_CURRENT_USER\Software\TaskbarBattery`.

## Dein Gerät hinzufügen
Erstelle ein Issue mit Marke, Modell und den VID- und PID-Codes
(Geräte-Manager → Eigenschaften → Details → Hardware-IDs).

## Aus dem Quellcode starten
Windows und Python 3.12:

    pip install -r requirements.txt
    python taskbar_battery.py

## Installationsprogramm erstellen
1. Installiere [NSIS](https://nsis.sourceforge.io).
2. Lege einen Ordner `runtime/` mit Python 3.12 für Windows, Tk und den
   Abhängigkeiten aus `requirements.txt` an (Tcl/Tk in `runtime/Library/`).
3. Führe `makensis -INPUTCHARSET UTF8 setup.nsi` aus.

## Haftungsausschluss
Diese App wird ohne Gewährleistung bereitgestellt. Die Nutzung erfolgt auf eigene Gefahr.
Der Autor haftet nicht für Fehler, falsche Akkuwerte oder Schäden aus der Nutzung,
soweit gesetzlich zulässig.

## Lizenz
[MIT](LICENSE) © 2026 juanmaboca. Python und die im Installationsprogramm enthaltenen Bibliotheken haben eigene Lizenzen: siehe
[THIRD_PARTY_LICENSES.txt](THIRD_PARTY_LICENSES.txt).

## Danksagung
- [MchoseBatteryTray](https://github.com/HifumiDaisuki01/MchoseBatteryTray) (MIT): MCHOSE
- [OpenRazer](https://github.com/openrazer/openrazer): Akkuprotokoll der Mäuse
- [HeadsetControl](https://github.com/Sapd/HeadsetControl) und dessen
  [Issue #486](https://github.com/Sapd/HeadsetControl/issues/486): Protokoll des Headsets

Marken gehören ihren Inhabern. Unabhängiges Projekt ohne Verbindung zu ihnen und ohne Gewähr.
