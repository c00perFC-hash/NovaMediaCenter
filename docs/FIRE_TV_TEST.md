# Geräteabnahme

Primärgerät: Fire TV Stick 4K mit Kodi 21 Omega. Die Windows-spezifische Prüfung läuft mit Kodi 21.3 in einem separaten portablen Profil. Einzelheiten des tatsächlich durchgeführten Laufs stehen im Abschlussbericht.

| Umfang | Erwartetes Ergebnis für die Fire-TV-Abnahme |
| --- | --- |
| HTTPS-Quelle und Universal-ZIP | Kodi lädt das Repository, Feed und Universalpaket. |
| ARMv7 bzw. ARM64 | Diagnose zeigt die Bitness des Kodi-Prozesses. Kodi installiert PVR und InputStream in passender ABI. |
| D-Pad und Zurück | Die zwölf Menüs und die Aktionen der aktiven Rubrik sind erreichbar. Startseite lädt als Kodi-Home. |
| Bibliothek und Premium | Lokale Poster erscheinen mit Medien; leere Bibliothek bietet einen sichtbaren Hinweis. Premium lädt bei aktivem TMDb Helper die zwei TMDb-Reihen. |
| Sprache und Wiedergabe | Deutsch wird über das offizielle Sprachpaket aktiv; Kodi nutzt seine eigenen MediaCodec-, HDR- und Audioeinstellungen. |
| Add-ons und PVR | Aktive Video-Add-ons erscheinen auch nach späterer Installation. Eigene M3U/XMLTV-Daten lassen sich in IPTV Simple konfigurieren. |
| Backup und Rücksetzung | Vorhandenes Profil, Skin und Sprache bleiben rücksetzbar; das Add-on-Protokoll zeigt offene Komponenten. |

Fire-TV-Hardware, D-Pad, Streamingdienste und praktisch gemessene Startzeit, RAM- und CPU-Last bleiben offen, sofern sie im Abschlussbericht nicht gesondert bestätigt sind.
