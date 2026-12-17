# NovaMediaCenter 2.1.0 Personal Edition installieren

1. Starte offizielles **Kodi 21 Omega** auf dem Fire TV Stick 4K (Android ARMv7/ARM64) oder unter Windows x64.
2. Öffne **Einstellungen → Dateimanager → Quelle hinzufügen → <Keine>**. Trage `https://c00perfc-hash.github.io/NovaMediaCenter/` ein und nenne die Quelle **NovaMediaCenter**.
3. Aktiviere **Unbekannte Quellen** vorübergehend unter **Einstellungen → System → Add-ons**. Wähle **Add-ons → Aus ZIP-Datei installieren → NovaMediaCenter → repository.novamedia-2.1.0.zip**.
4. Öffne **Aus Repository installieren → NovaMediaCenter Repository → Programm-Add-ons → NovaMediaCenter**. Alternativ lässt sich **NovaMediaCenter-Build-2.1.0-Universal.zip** direkt aus derselben ZIP-Quelle installieren.
5. Starte NovaMediaCenter unter **Programm-Add-ons** und wähle **Komplettinstallation**. Bestätige relevante Kodi-Dialoge und den Wechsel zum Nova-Skin. Bei einem bereits aktiven älteren Nova-Skin kann Kodi zuerst den temporären Wechsel zu Estuary und anschließend den Wechsel zu Nova bestätigen lassen. Die Installationsroutine prüft den aktiven Skin und setzt ihn bei Fehlern zurück.
6. Deaktiviere **Unbekannte Quellen** nach der ZIP-Installation wieder.

Bei einer vorhandenen Nova-Installation aktualisiere das Programm-Add-on im Nova-Repository und starte die Komplettinstallation erneut. Kodi aktualisiert den Skin und behält Bibliothek, persönliche Add-ons und gewählte Quellen bei.

## Filme, Serien und System

**Filme** und **Serien** öffnen standardmäßig direkt die entsprechende Kodi-Bibliothek mit Posteransicht. Sie ist leer, bis du eigene Medien eingelesen hast. Unter **System → Kodi-Einstellungen → Medien** lassen sich Quellen sowie die Sprache des verwendeten Film- oder Serienscrapers einstellen.

Du kannst unter **System → Filmquelle konfigurieren** und **Serienquelle konfigurieren** getrennt zwischen der eigenen Bibliothek und dem installierten **TMDb Helper** wählen. TMDb zeigt Metadaten und setzt für Wiedergabe eine separat autorisierte Quelle voraus. Ist ein gewähltes Add-on nicht mehr aktiv, zeigt Nova einen kurzen Hinweis und öffnet die eigene Kodi-Bibliothek. Favoriten öffnet die nativen Kodi-Favoriten.

Unter **System** findest du außerdem Updates, Add-on-Verwaltung, Kodi-Design, Backup, Wiederherstellung, Einstellungen, Systeminformationen und Beenden. Backups bleiben im Kodi-Profil unter `special://profile/addon_data/script.novamedia.installer/backups/`. Das Universalpaket enthält die gelockten Zusatzpakete für die benutzerdefinierte Installation. Standardmäßig wird für die Film- und Serienbibliothek kein zusätzliches Video-Add-on aktiviert.

[Downloadseite](https://c00perfc-hash.github.io/NovaMediaCenter/) · [SHA-256](https://c00perfc-hash.github.io/NovaMediaCenter/SHA256SUMS.txt) · [Kompatibilität](ADDON_COMPATIBILITY.md)
