# Geräteabnahme für Kodi 21 Omega

Status der folgenden Tests bei Version 1.0.0: **offen**. Die automatisierten Prüfungen laufen ohne Kodi und ersetzen diese Abnahme nicht.

| Prüfung | Erwartung |
| --- | --- |
| Repository-ZIP über lokalen Downloadordner öffnen | NovaMediaCenter Repository erscheint; nach Pages-Deployment lädt der Feed. |
| Installer aus dem Repository und separat aus ZIP installieren | Beide Wege starten NovaMediaCenter in Kodi 21. |
| Komplettinstallation mit einem abgebrochenen optionalen Installationsdialog | Kodi fragt nacheinander; folgende Einträge werden weiter verarbeitet; der Abschluss zeigt offene Einträge. |
| D-Pad und Zurücktaste auf Estuary | Alle zehn Ziele sind erreichbar; OK und Zurück funktionieren. Schrift und Fokus bleiben in 1080p und 4K sichtbar. |
| Sprachwechsel und Profilwiederherstellung | Deutsch lässt sich anwenden; die vorherige Sprache und gespeicherte Auswahl lassen sich aus einem Snapshot wiederherstellen. |
| Add-on-Update aus dem Nova-Repository | Nach Bereitstellung einer höheren Testversion bietet Kodi die Aktualisierung an; Nova übernimmt die gespeicherte Auswahl. |
| Legale Medienwiedergabe und NAS | ARD/ZDF, Webradio und eigene lokale/SMB-Medien öffnen sich, sofern die Quelle verfügbar ist. |
| PVR und Videodecoder | IPTV Simple verwendet die Geräte-ABI und ein autorisiertes M3U. Lokaler 4K-Testclip spielt mit bestehender MediaCodec-Einstellung. |
| Navigation und Ressourcen | Startzeit, Wechsel zwischen Menüpunkten und Prozessspeicher aufzeichnen; Leerlauf ohne Nova-Hintergrundprozess. |
