# NovaMediaCenter 1.0.0 auf Fire TV installieren

## 1. Offizielles Kodi installieren

Verwende Kodi **21.x Omega** aus der offiziellen Android-Quelle. Fire-TV-Modelle unterstützen je nach Fire OS unterschiedliche Android-ABIs. Bei ADB liefert `adb shell getprop ro.product.cpu.abilist` die verfügbaren ABIs. Wähle die passende offizielle APK für ARMv7A oder ARMv8A. [Kodi Android-Downloads](https://kodi.tv/download/android/) · [Kodi Fire-TV-Anleitung](https://kodi.wiki/view/HOW-TO:Install_Kodi_on_Fire_TV)

1. Auf dem Fire TV **Einstellungen → Mein Fire TV → Entwickleroptionen** öffnen. Fehlt der Eintrag, unter **Info** den Geräte-Eintrag siebenmal auswählen.
2. Für Downloader dessen Berechtigung unter **Unbekannte Apps installieren** erteilen. Alternativ ADB-Debugging für die Übertragung aktivieren, die Adresse des Fire TV ermitteln und die Verbindungsanfrage am Fernseher bestätigen.
3. Das offizielle APK installieren. Mit ADB im eigenen Netz geht dies beispielsweise so.

   ```text
   adb connect FIRE_TV_IP:5555
   adb shell getprop ro.product.cpu.abilist
   adb install -r kodi-21.x-android.apk
   ```

4. Kodi einmal starten. Erteile bei Bedarf Zugriff auf den verwendeten lokalen Medien- oder Downloadordner. Die Kodi-Menüs heißen vor dem Sprachwechsel möglicherweise **Settings**, **System** und **Add-ons**.

## 2. Repository und Installer installieren

1. Lade das Repository-ZIP von der [Nova-Downloadseite](https://c00perfc-hash.github.io/NovaMediaCenter/) oder aus den [Release-Dateien im Quellcode](https://github.com/c00perFC-hash/NovaMediaCenter/tree/main/builds/1.0.0) herunter. Lass es als ZIP-Datei bestehen.
2. Kopiere die Datei in den lokalen Download-Ordner des Fire TV. Bei ADB lautet der Befehl `adb push repository.novamedia-1.0.0.zip /sdcard/Download/`. Alternativ kann Kodi das ZIP von einer bestehenden SMB-Quelle lesen.
3. In Kodi **Einstellungen → System → Add-ons → Unbekannte Quellen** aktivieren. Dann unter **Add-ons → Aus ZIP-Datei installieren** die Datei aus **Externer Speicher → Download** oder der SMB-Quelle wählen.
4. Über **Add-ons → Aus Repository installieren → NovaMediaCenter Repository → Programm-Add-ons → NovaMediaCenter → Installieren** fortfahren. Wird das Repository noch geladen, im Add-on-Browser die Repository-Aktualisierung auslösen und erneut öffnen.
5. Wenn Pages noch nicht erreichbar ist, installiere das separat heruntergeladene `script.novamedia.installer-1.0.0.zip` über denselben ZIP-Dialog. Für spätere Updates das Nova-Repository aktiviert lassen. **Unbekannte Quellen** nach der ZIP-Installation wieder deaktivieren. Bei ADB-Nutzung Debugging nach der Übertragung ausschalten.

Vorher kannst du die heruntergeladene Datei auf dem Rechner mit der veröffentlichten SHA-256-Liste vergleichen. Unter PowerShell steht dafür `Get-FileHash .\repository.novamedia-1.0.0.zip -Algorithm SHA256` bereit. [Prüfsummen](https://c00perfc-hash.github.io/NovaMediaCenter/SHA256SUMS.txt)

## 3. Einrichten und bedienen

1. Unter **Add-ons → Programm-Add-ons → NovaMediaCenter** öffnen. Bei der ersten Abfrage den Installer starten. **Komplettinstallation** richtet das deutsche Sprachpaket sowie ARD, ZDF, Radio und Global Search ein. Kodi zeigt die Paketbestätigungen nacheinander an.
2. Falls der Installer offene Einträge meldet, kannst du sie im **Kodi Add-on repository** installieren und **Installation reparieren** ausführen. Das ist auch der Weg, wenn weitere Dritt-Repositories aktiv sind. Deutsch lässt sich alternativ über **Einstellungen → Benutzeroberfläche → Regional → Sprache** auswählen.
3. Verwende Estuary unter **Einstellungen → Benutzeroberfläche → Skin**. Halte auf dem Nova-Add-on die OK-Taste gedrückt und wähle **Zu Favoriten hinzufügen**. Danach ist der Start über Kodis Favoriten erreichbar. Im Nova-Menü navigierst du mit dem Steuerkreuz. OK öffnet den Eintrag. Zurück führt aus Kodi-Unterfenstern zur vorherigen Kodi-Ansicht. Das Nova-Menü lässt sich über den Favoriten erneut öffnen.
4. **Meine Medien / NAS** öffnet die Kodi-Videoquellen. Füge dort deinen SMB- oder NFS-Pfad hinzu. **Filme**, **Serien** und **Suche** benötigen eine befüllte Bibliothek. Für **Live-TV** IPTV Simple auswählen und anschließend eine eigene autorisierte M3U-Quelle sowie bei Bedarf EPG konfigurieren. **Mediatheken** und **Musik und Radio** zeigen die aktiven Katalog-Add-ons.

## Wartung

- **Backup erstellen** sichert die Nova-Auswahl und Kodis aktuelle Oberflächensprache. Die Dateien stehen im Ordner `backups` unter `special://profile/addon_data/script.novamedia.installer/`. Kopiere wichtige Sicherungen auf ein zweites Gerät. Für Datenbanken, Quellen und weitere Kodi-Einstellungen steht das separate Add-on **Backup** im Kodi-Repository zur Verfügung.
- **Backup wiederherstellen** zeigt lokale Sicherungen an. Über die zusätzliche Dateiauswahl kannst du eine auf den Fire TV zurückkopierte JSON-Sicherung öffnen. Eine Wiederherstellung legt zuerst eine Sicherung des aktuellen Zustands an. Add-on-Installationen werden separat verwaltet.
- **Build aktualisieren** stößt Kodis Repository-Abgleich an und öffnet das Nova-Repository. Ist ein Update verfügbar, wähle dort den Installer und **Aktualisieren**. Beim nächsten Start fragt Nova, ob die gespeicherte Auswahl auf die neue Version angewendet werden soll.
- **Installation reparieren** wendet die letzte Auswahl erneut an und versucht fehlende Einträge zu installieren. Für beschädigte Programmdateien im Add-on-Browser das Original-ZIP erneut installieren. **Cache bereinigen** löscht heruntergeladene Kodi-Paket-ZIPs, die älter als 14 Tage sind.
- Der Installer schreibt `installer.log` mit begrenzter Größe und zwei älteren Kopien in denselben Profilordner. Kodi behält seine eigenen Wiedergabe- und Hardwarebeschleunigungseinstellungen.

Die Fernbedienung, Sprachumschaltung, Android-Dateiauswahl und Wiedergabe sind Teil der [Fire-TV-Geräteabnahme](docs/FIRE_TV_TEST.md).
