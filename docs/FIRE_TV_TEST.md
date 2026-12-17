# Geräteabnahme für Kodi 21 Omega

Status der folgenden Tests bei Version 1.0.2: **offen**. Die automatisierten Prüfungen laufen ohne Kodi und ersetzen diese Abnahme nicht.

| Prüfung | Erwartung |
| --- | --- |
| Pages-Adresse als Kodi-Quelle hinzufügen und ZIP auswählen | Das Root-ZIP ist sichtbar, Kodi installiert es direkt über HTTPS und lädt den Feed. |
| Installer aus dem Repository und separat aus ZIP installieren | Beide Wege starten NovaMediaCenter in Kodi 21. |
| Komplettinstallation mit einem abgebrochenen optionalen Installationsdialog | Kodi fragt nacheinander; folgende Einträge werden weiter verarbeitet; der Abschluss zeigt offene Einträge. |
| D-Pad und Zurücktaste auf Estuary | Alle zwölf Ziele sind erreichbar; OK und Zurück funktionieren. Schrift und Fokus bleiben in 1080p und 4K sichtbar. |
| Video-Add-ons, Bibliothek und TMDb | Die native Liste zeigt aktivierte Video-Add-ons. Leere Film- oder Serienbibliotheken bieten die Videoquellen an. Entdecken öffnet den optionalen TMDb Helper. |
| Sprachwechsel und Profilwiederherstellung | Deutsch lässt sich anwenden; die vorherige Sprache und gespeicherte Auswahl lassen sich aus einem Snapshot wiederherstellen. |
| Add-on-Update aus dem Nova-Repository | Nach Bereitstellung einer höheren Testversion bietet Kodi die Aktualisierung an; Nova übernimmt die gespeicherte Auswahl. |
| Legale Medienwiedergabe und NAS | ARD/ZDF, Webradio und eigene lokale/SMB-Medien öffnen sich, sofern die Quelle verfügbar ist. |
| PVR und Videodecoder | IPTV Simple verwendet die Geräte-ABI und ein autorisiertes M3U. Lokaler 4K-Testclip spielt mit bestehender MediaCodec-Einstellung. |
| Navigation und Ressourcen | Startzeit, Wechsel zwischen Menüpunkten und Prozessspeicher aufzeichnen; Leerlauf ohne Nova-Hintergrundprozess. |

## Kurzprüfung mit Kodi 21 unter Windows

- Das Repository und den Installer über dieselbe HTTPS-Quelle installieren.
- **Kompatibilität prüfen** zeigt **Windows** und **Unterstützte Plattform**.
- Die Komplettinstallation öffnet die Kodi-Paketdialoge. Ein optionaler PVR-Client wird für die Windows-Architektur aufgelöst.
- Nova mit Tastatur öffnen, Sicherung erstellen und wiederherstellen und prüfen, ob das Profil im aktiven Kodi-Benutzerprofil liegt.
