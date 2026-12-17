# NovaMediaCenter 2.0.0 Complete Edition installieren

## Kodi 21 Omega

Installiere offizielles Kodi 21 Omega. Unterstützt sind Windows 10/11 mit Kodi x64 und Android bzw. Fire OS mit Kodi ARMv7 oder ARM64. Auf dem Fire TV ist die ABI der **Kodi-App** entscheidend. Mit ADB ist sie über `adb shell getprop ro.product.cpu.abilist` vor der Wahl der APK sichtbar. [Kodi für Windows](https://kodi.tv/download/windows/) · [Kodi für Android](https://kodi.tv/download/android/) · [Fire-TV-Anleitung](https://kodi.wiki/view/HOW-TO:Install_Kodi_on_Fire_TV)

## Direkt über den Kodi-Dateimanager

1. **Einstellungen → Dateimanager → Quelle hinzufügen → <Keine>** wählen. Die Adresse `https://c00perfc-hash.github.io/NovaMediaCenter/` eintragen und die Quelle **NovaMediaCenter** nennen.
2. Unter **Einstellungen → System → Add-ons** vorübergehend **Unbekannte Quellen** aktivieren. Dann unter **Add-ons → Aus ZIP-Datei installieren → NovaMediaCenter** die Datei **repository.novamedia-2.0.0.zip** wählen.
3. **Aus Repository installieren → NovaMediaCenter Repository → Programm-Add-ons → NovaMediaCenter** wählen und installieren. Alternativ lässt sich **NovaMediaCenter-Build-2.0.0-Universal.zip** direkt über dieselbe ZIP-Quelle installieren. Das Universal-ZIP ist das installierbare, vollständige Nova-Programm-Add-on mit eingebettetem Skin und Add-ons.
4. NovaMediaCenter unter **Programm-Add-ons** öffnen. **Komplettinstallation** (oder die benutzerdefinierte Variante) wählen. Kodi kann für das deutsche Sprachpaket, gewählte optionale Pakete und den Skin-Wechsel Bestätigungen anzeigen. Den Skin **Nova** bestätigen. Kodi lädt seine native Startseite neu. Die nächste Kodi-Sitzung startet mit diesem Skin.
5. Die Option **Unbekannte Quellen** nach der ZIP-Installation wieder deaktivieren.

Die Installationsdatei enthält den Nova-Skin und die im Lock aufgeführten Python- und Medien-Add-ons. Weitere Pakete lädt Kodi nur bei gewählter Verwendung oder für Deutsch aus seiner offiziellen Quelle. Achte beim ersten Setup auf die Meldung über offene optionale Einträge. [Universal-ZIP](https://c00perfc-hash.github.io/NovaMediaCenter/NovaMediaCenter-Build-2.0.0-Universal.zip) · [SHA-256](https://c00perfc-hash.github.io/NovaMediaCenter/SHA256SUMS.txt)

## Medien und Profile

- **Meine Medien → Dateien / SMB / NAS:** eigene Videoquellen einrichten und den Inhaltstyp Filme oder Serien auswählen. In Kodi lässt sich die Metadatensprache beim Scraper auf Deutsch setzen. Poster und Wiedergabestatus erscheinen anschließend in Nova. Plex, Jellyfin und Emby verwenden eigene Konten oder Server. Für Jellyfin und Emby verwende deren eigene Repositories. [Jellyfin](https://jellyfin.org/docs/general/clients/kodi/) · [Emby](https://emby.media/emby-for-kodi.html)
- **Live-TV → Eigene M3U- und XMLTV-Quellen:** IPTV Simple öffnen; unter **Konfigurieren → Add-on-Konfiguration hinzufügen** deine autorisierte M3U und bei Bedarf XMLTV eintragen. Der PVR-Client nutzt das passende Kodi-Binärpaket. Nova liefert keine Providerlisten. [IPTV Simple Original](https://github.com/kodi-pvr/pvr.iptvsimple)
- **Filme**, **Serien** und **Entdecken** verwenden die lokale Bibliothek und optional TMDb Helper. Eine Metadatenliste ist keine Wiedergabeberechtigung. Verfügbare Video-Add-ons verwalten ihre eigenen Anmeldungen.
- **System → Performance / Premium umschalten:** Performance ist Standard und verwendet lokale Widgets. Premium zeigt auf der Startseite Film- und Serienposter aus TMDb Helper, wenn das Add-on aktiv ist. Ohne Bibliothek oder optionalen TMDb-Katalog zeigt Nova die Einrichtungshinweise.
- **Video-Add-ons** ist Kodis native Liste und nimmt neue aktivierte Add-ons automatisch auf.

## Updates und Wiederherstellung

**System → Nova Installer → Build aktualisieren** prüft die veröffentlichte Version. Findet Nova ein Update, prüft es vor dem Öffnen des nativen Kodi-Updatewegs die Paketgröße und SHA-256. Installiere das Update im Nova-Repository und starte den Installer danach erneut. **Add-ons aktualisieren** öffnet Kodis Updateansicht. Bereits installierte Benutzer-Add-ons bleiben erhalten.

Nova legt vor Änderungen eine lokale Sicherung in `special://profile/addon_data/script.novamedia.installer/backups/` an. JSON enthält den früheren Skin, die Sprache und das Nova-Profil. Der zugehörige Ordner `.files` sichert vorhandene Kodi-Einstellungen, Favoriten, Quellen sowie ausgewählte Add-on- und Skin-Einstellungen. Diese Dateien können Zugangsdaten enthalten und gehören auf das eigene Gerät. **Backup wiederherstellen** stellt die von Nova verwalteten Einstellungen wieder her. Für die Vollwiederherstellung einzelner gesicherter XML-Dateien Kodi schließen, den aktiven Profilpfad prüfen und die benötigten Dateien aus `.files` zurückkopieren. **Build zurücksetzen** bringt Skin und Sprache der Ausgangssicherung zurück. **Skin und Menü wiederherstellen** installiert die Nova-Skin-Dateien erneut.

[Abnahme](docs/FIRE_TV_TEST.md) · [Projekt- und Add-on-Dokumentation](ADDON_COMPATIBILITY.md)
