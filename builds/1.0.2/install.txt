# NovaMediaCenter 1.0.2 installieren

## 1. Kodi 21 Omega installieren

**Windows:** Installiere die offizielle Windows-Version von Kodi 21 Omega und starte sie einmal. Fahre mit Schritt 2 im Kodi-Dateimanager fort. [Kodi für Windows](https://kodi.tv/download/windows/)

**Android / Fire OS:** Folge den nächsten Schritten für einen Fire TV Stick. Auf einem anderen Android-Gerät installiere Kodi 21 Omega für die Gerätearchitektur und fahre mit Schritt 2 fort.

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

## 2. Repository direkt über Kodis Dateimanager installieren

1. Öffne in Kodi **Einstellungen** (Zahnrad) → **Dateimanager** → **Quelle hinzufügen**.
2. Wähle **<Keine>** und gib die vollständige Adresse `https://c00perfc-hash.github.io/NovaMediaCenter/` ein. Vergib als Namen **NovaMediaCenter** und bestätige mit **OK**.
3. Aktiviere unter **Einstellungen → System → Add-ons** vorübergehend **Unbekannte Quellen**.
4. Öffne **Add-ons → Aus ZIP-Datei installieren → NovaMediaCenter** und wähle **repository.novamedia-1.0.2.zip**. Kodi lädt das ZIP von der eingetragenen HTTPS-Quelle.
5. Öffne **Add-ons → Aus Repository installieren → NovaMediaCenter Repository → Programm-Add-ons → NovaMediaCenter → Installieren**. Ist das Repository gerade hinzugefügt worden, warte auf Kodis Aktualisierung und öffne es erneut.
6. Deaktiviere **Unbekannte Quellen** nach der ZIP-Installation. Falls du ADB für die Kodi-APK verwendet hast, kannst du das Debugging am Fire TV wieder ausschalten.

Für einen bestehenden Nova-Installer genügt im Add-on-Browser die Aktualisierung aus dem Nova-Repository. Prüfe bei Bedarf den Fingerabdruck eines manuell heruntergeladenen ZIPs unter PowerShell mit `Get-FileHash .\repository.novamedia-1.0.2.zip -Algorithm SHA256`. [Repository-ZIP](https://c00perfc-hash.github.io/NovaMediaCenter/repository.novamedia-1.0.2.zip) · [Prüfsummen](https://c00perfc-hash.github.io/NovaMediaCenter/SHA256SUMS.txt)

## 3. Einrichten und bedienen

1. Unter **Add-ons → Programm-Add-ons → NovaMediaCenter** öffnen. Bei der ersten Abfrage den Installer starten. **Komplettinstallation** richtet das deutsche Sprachpaket sowie ARD, ZDF, Radio und Global Search ein. Kodi zeigt die Paketbestätigungen nacheinander an.
2. Falls der Installer offene Einträge meldet, kannst du sie im **Kodi Add-on repository** installieren und **Installation reparieren** ausführen. Das ist auch der Weg, wenn weitere Dritt-Repositories aktiv sind. Deutsch lässt sich alternativ über **Einstellungen → Benutzeroberfläche → Regional → Sprache** auswählen.
3. Verwende Estuary unter **Einstellungen → Benutzeroberfläche → Skin**. Halte auf dem Nova-Add-on die OK-Taste gedrückt und wähle **Zu Favoriten hinzufügen**. Danach ist der Start über Kodis Favoriten erreichbar. Im Nova-Menü navigierst du mit dem Steuerkreuz. OK öffnet den Eintrag. Zurück führt aus Kodi-Unterfenstern zur vorherigen Kodi-Ansicht. Das Nova-Menü lässt sich über den Favoriten erneut öffnen. Unter Windows kannst du dafür auch Pfeiltasten, Eingabe- und Zurücktaste verwenden.
4. **Meine Medien / NAS** öffnet die Kodi-Videoquellen. Füge dort deinen SMB- oder NFS-Pfad hinzu. **Filme** und **Serien** öffnen die jeweilige Titelübersicht und bieten bei leerer Bibliothek den Wechsel zu den Videoquellen an. **Suche** durchsucht deine Kodi-Bibliothek. **Video-Add-ons** öffnet Kodis Liste der aktivierten Video-Add-ons. **Entdecken** öffnet TMDb Helper, sobald es optional installiert wurde. Für **Live-TV** IPTV Simple auswählen und anschließend eine eigene autorisierte M3U-Quelle sowie bei Bedarf EPG konfigurieren. **Mediatheken** und **Musik und Radio** zeigen die aktiven Katalog-Add-ons.

## Wartung

- **Backup erstellen** sichert die Nova-Auswahl und Kodis aktuelle Oberflächensprache. Die Dateien stehen im Ordner `backups` unter `special://profile/addon_data/script.novamedia.installer/`. Kopiere wichtige Sicherungen auf ein zweites Gerät. Für Datenbanken, Quellen und weitere Kodi-Einstellungen steht das separate Add-on **Backup** im Kodi-Repository zur Verfügung.
- **Backup wiederherstellen** zeigt lokale Sicherungen an. Über die zusätzliche Dateiauswahl kannst du eine auf den Fire TV zurückkopierte JSON-Sicherung öffnen. Eine Wiederherstellung legt zuerst eine Sicherung des aktuellen Zustands an. Add-on-Installationen werden separat verwaltet.
- **Build aktualisieren** stößt Kodis Repository-Abgleich an und öffnet das Nova-Repository. Ist ein Update verfügbar, wähle dort den Installer und **Aktualisieren**. Beim nächsten Start fragt Nova, ob die gespeicherte Auswahl auf die neue Version angewendet werden soll.
- **Installation reparieren** wendet die letzte Auswahl erneut an und versucht fehlende Einträge zu installieren. Für beschädigte Programmdateien im Add-on-Browser das Original-ZIP erneut installieren. **Cache bereinigen** löscht heruntergeladene Kodi-Paket-ZIPs, die älter als 14 Tage sind.
- Der Installer schreibt `installer.log` mit begrenzter Größe und zwei älteren Kopien in denselben Profilordner. Kodi behält seine eigenen Wiedergabe- und Hardwarebeschleunigungseinstellungen.

Die Fernbedienung, Sprachumschaltung, HTTPS-Quellenauswahl und Wiedergabe sind Teil der [Fire-TV-Geräteabnahme](docs/FIRE_TV_TEST.md).
