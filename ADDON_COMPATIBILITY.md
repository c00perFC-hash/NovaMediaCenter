# Add-on-Kompatibilität für Kodi 21 Omega

Quellenstand: 17. Dezember 2026. **Standard** bezeichnet die vorausgewählten Add-ons, **optional** die übrigen Auswahleinträge. Die Prüfung umfasst Herkunft, deklarierte Kodi-Version bzw. Android-Pakete, Lizenzangaben und den vorgesehenen Zugriff. Eine Quellprüfung kann die Sicherheit künftiger Updates oder die Funktion eines Streaming-Backends auf Fire OS nicht garantieren. Die Softwarelizenz eines Add-ons und die Zugriffsrechte auf Medien sind getrennt zu beurteilen.

Nova bezieht Add-ons bei der Einrichtung über Kodis Installationsdialog. Sind neben dem offiziellen Kodi- und dem Nova-Repository weitere Repositories aktiv oder fehlt das Kodi-Repository, überlässt Nova die Auswahl der konkreten Quelle dem Nutzer im Kodi-Browser. Nova veröffentlicht ausschließlich eigene Pakete. [Offizielles Kodi-Repository](https://kodi.wiki/view/Official_repository) · [Omega-Paketindex](https://mirrors.kodi.tv/addons/omega/)

Kodi 21 unter Windows verwendet denselben Katalog wie Android und Fire OS. Kodi
löst binäre Add-ons und Abhängigkeiten anhand des Betriebssystems und der
Architektur auf. Die automatisierte Windows-Prüfung deckt die Installer-Freigabe
ab; Wiedergabe und externe Dienste gehören zur Geräteabnahme.

## Im Nova Installer verfügbar

| Add-on | Auswahl und Softwarelizenz | Einsatz und Grenzen |
| --- | --- | --- |
| [ARD Mediathek](https://kodi.tv/addons/omega/plugin.video.ardmediathek_de/) | Standard · GPL-2.0-only | Öffentlich bereitgestellte ARD-Inhalte; Titel und Regionen nach ARD-Angebot. |
| [ZDF Mediathek Lite](https://kodi.tv/addons/omega/plugin.video.zdf_de_lite/) | Standard · GPL-2.0-only | Öffentlich bereitgestellte ZDF-Inhalte; ZDF-Beschränkungen gelten. |
| [Radio Browser](https://kodi.tv/addons/omega/plugin.audio.radiobrowser/) | Standard · GPL-3.0-or-later | DACH-Sender über die Länderauswahl; Verzeichnis mit externen Stream-URLs. Öffentlich freigegebene Sender wählen. |
| [Global Search](https://kodi.tv/addons/omega/script.globalsearch/) | Standard · GPL-2.0-only | Lokale Kodi-Bibliothek durchsuchen. |
| [Radio (radio.de)](https://github.com/XBMC-Addons/plugin.audio.radio_de) | Optional · GPL-2.0 laut Projekt | Spiegel enthält das Omega-Paket; Dienstverfügbarkeit am Gerät prüfen. |
| [Pluto TV PVR](https://kodi.tv/addons/omega/pvr.plutotv/) | Optional · GPL-2.0-or-later | Offizielles Kodi-Verzeichnis führt Windows und Android (armv7/aarch64). Regionale Pluto-Live-Kanäle im Kodi-TV-Menü; tatsächliches Angebot am Gerät prüfen. |
| [YouTube](https://kodi.tv/addons/omega/plugin.video.youtube/) | Optional · GPL-2.0-only | Öffentlich zugängliche Videos und autorisierte Kontonutzung nach YouTube-Regeln. API-Schlüssel oder Anmeldung können nötig sein; mögliche Service-Komponente des Add-ons. |
| [Plex](https://kodi.tv/addons/omega/script.plex/) | Optional · GPL-2.0-only | Originalentwickler Plex; ältere Omega-Veröffentlichung, Vermittlung und Login offen. Eigener oder freigegebener Plex-Server. |
| [PM4K for Plex](https://kodi.tv/addons/omega/script.plexmod/) | Optional · GPL-2.0-only | Im offiziellen Kodi-Verzeichnis gelistete Plex-Alternative mit eigenem Upstream und optionalen Dienstfunktionen. |
| [IPTV Simple Client](https://kodi.tv/addons/omega/pvr.iptvsimple/) | Optional · GPL-2.0-or-later | Windows und Android armv7/aarch64. Erfordert eine eigene zulässige M3U-Quelle, EPG optional; Nova enthält keine Liste. |
| [Trakt](https://kodi.tv/addons/omega/script.trakt/) | Optional · GPL-2.0-only | Hintergrunddienst. Bei Kopplung werden Wiedergabedaten und gewählte Bibliotheksdaten mit Trakt synchronisiert. |
| [Backup](https://kodi.tv/addons/omega/script.xbmcbackup/) | Optional · MIT | Kodi-Profil sichern; Zielordner und Schutz des Backups selbst konfigurieren. |
| [ARTE Mediathek](https://kodi.tv/addons/omega/plugin.video.artemediathek/) und [ARTE +7](https://kodi.tv/addons/omega/plugin.video.arteplussept/) | Optional · jeweils GPL-2.0-only | Deutsch-französisches öffentliches Angebot; ARTE +7 hat aktuellere Veröffentlichungen. |
| [ARD Aktuell](https://kodi.tv/addons/omega/plugin.video.ardaktuell/) | Optional · MIT | Aktuell gepflegte Nachrichten-Ergänzung für das deutschsprachige Angebot. |
| [TMDb Helper](https://kodi.tv/addons/omega/plugin.video.themoviedb.helper/) | Optional · GPL-3.0-or-later laut Kodi-Paket | jurialmunkeys im Omega-Katalog gelistetes Paket. **Entdecken** öffnet die Metadaten-Oberfläche. Optionale Dienstfunktionen sind ein Grund für die freie Auswahl. Nova liefert keine Player-Definitionen oder API-Schlüssel. |
| [Sportschau](https://kodi.tv/addons/omega/plugin.video.sportschau/) | Optional · GPL-2.0-only | Frei bereitgestellte ARD-Sportvideos und Livestreams; Rechtefenster des Senders gelten. |
| [ORF ON](https://kodi.tv/addons/omega/plugin.video.orftvthek/) | Optional · GPL-2.0-only | Öffentlich bereitgestelltes Programm des ORF; geografische und zeitliche Verfügbarkeit des Dienstes gilt. |
| [SRF Play TV](https://kodi.tv/addons/omega/plugin.video.srfplaytv/) | Optional · GPL-3.0-or-later | SRF-Mediathek; Titel sind je nach Region und Rechtefenster verfügbar. |
| [ORF Radiothek](https://kodi.tv/addons/omega/plugin.audio.radiothek/) | Optional · GPL-2.0-only | Öffentliche Radiostreams und Podcasts aus Österreich. Älteres offizielles Omega-Paket; Backend am Gerät prüfen. |
| [3sat Mediathek](https://kodi.tv/addons/omega/plugin.video.3satmediathek/) | Optional · GPL-2.0-only | Deutschsprachige Kultur und Dokumentation; älterer Omega-Stand, Backend am Gerät prüfen. |

Mediatheken und Radio zeigen die aktiven Einträge des jeweiligen Katalogbereichs. **Video-Add-ons** öffnet direkt Kodis Liste der aktivierten Video-Add-ons. **Entdecken** öffnet TMDb Helper nach der Installation aus dem offiziellen Kodi-Repository; das separate jurialmunkey-Repository ist dafür entbehrlich.

## Außerhalb des Nova-Katalogs

| Add-on | Recherche und Entscheidung |
| --- | --- |
| xStream | Das Originalportal veröffentlicht ein Python-3-Add-on für Kodi ab 19. Es durchsucht mehrere fremde Streaming-Websites. Verfügbare Provider lassen sich anhand der Originaldokumentation nicht auf nachweislich freigegebene Angebote begrenzen. Ausgeschlossen. [Originalportal](https://streamxstream.github.io/xStreamRepoWeb/) |
| xShip | Originalprojekt von Michaz auffindbar. Die Kodi-Python-3-Pakete ziehen Resolver-Abhängigkeiten für Drittanbieter-Streams nach. Eine überprüfbare Freigabe der erreichbaren Quellen und die Fire-OS-Laufzeitfreigabe fehlen. Ausgeschlossen. [Originalprojekt](https://github.com/michaz1988/michaz1988.github.io) |
| xVAULT | Originalquellcode vorhanden, GPL-3.0-only, Python 3, mit vom Entwickler beschriebenen Omega-/Fire-OS-Builds. Quellenverwaltung enthält externe Scraper, deren Medienfreigabe nicht belastbar belegt ist. Ausgeschlossen. [Originalprojekt](https://github.com/mojomedia1812/xVAULT) |
| MovieScout | Originalrepository und die als „MovieScout Legal“ beschriebene Variante gefunden. Das Projekt führt einen aktualisierbaren Scraper-Manager und im gleichen Repository ein separates Freischalt-Modul. Die Herstellerbeschreibung allein belegt keine dauerhaft begrenzte Quellenliste oder eine Freigabe der Inhalte. Ausgeschlossen. [Originalrepository](https://github.com/mr-evil1/kodi-media-repo) |
| Joyn | Original des Community-Clients bei Maven/knaerzche gefunden, GPL-2.0 laut Projekt. Kodinerds führt ein Python-3-Paket. Die Kodi-Plattformkompatibilität allein bestätigt weder einen vom Anbieter autorisierten Client noch die reguläre DRM-Wiedergabe auf Fire OS. Für gebundene Inhalte bleibt die Joyn-App der verifizierbare Anbieterweg. [Originalprojekt](https://github.com/Maven85/plugin.video.joyn) · [Kodinerds-Katalog](https://repo.kodinerds.net/repo/) · [Joyn](https://www.joyn.de/) |
| RTL+ | Aktuelles Community-Add-on `plugin.video.rtlplus` von mr-evil1 gefunden. Es verwendet die Bedrock-API; der Kodinerds-Katalog führt das Python-3-Paket. Berechtigung für diesen Client und regulärer Konto-/DRM-Pfad auf Fire OS sind ungeprüft. Ausgeschlossen; für Abos steht die RTL+-App bereit. [Originalprojekt](https://github.com/mr-evil1/kodi-media-repo/tree/main/plugin.video.rtlplus) · [Kodinerds-Katalog](https://repo.kodinerds.net/) · [RTL+](https://plus.rtl.de/) |
| Kodinerds Repository | Originalindex mit Omega-Zweig verifiziert. Über **Download Repo Addon** im Originalindex separat installierbar. Wenn es in Kodi aktiv ist, öffnet **Nova → Einstellungen → Kodinerds-Repository öffnen** seinen Katalog. Auswahl, Lizenz, Herkunft und Freigabe müssen je Paket geprüft werden. Der Nova-Workflow spiegelt keine Kodinerds-Pakete und Nova ändert keine Kodi-Updatequellen-Einstellung. [Originalindex](https://repo.kodinerds.net/) |
| ARDundZDF (rols1) | Kombiniertes Community-Add-on mit Radio und Podcasts. Quelle und Veröffentlichungen nachvollziehbar; Nova verwendet die beiden Pakete des offiziellen Kodi-Repositorys. [Originalprojekt](https://github.com/rols1/Kodi-Addon-ARDundZDF) |

## Skin-Auswahl

| Skin | Bewertung |
| --- | --- |
| Estuary | Mit Kodi 21 geliefert; dient als Basis für das Nova-Startfenster. Das eigene Layout verwendet einen Farb-Hintergrund, zwei Spalten, lokale Schriften und eine sichtbare Fokusmarkierung. Es gibt keine zusätzlichen Widgets und keinen Nova-Dienst. [Kodi-Dokumentation](https://kodi.wiki/view/Add-on:Estuary) |
| Estuary MOD V2 | Originalzweig **Omega** vorhanden. Kodinerds meldet rund 94 MB für das Omega-Paket; der Autor nennt zusätzliche Abhängigkeiten. Nova setzt für die erste Fire-TV-Version auf Estuary. [Originalzweig](https://github.com/b-jesch/skin.estuary.modv2/tree/Omega) · [Omega-Katalog](https://repo.kodinerds.net/index.php?action=list&scope=all&version=omega/) |
| Amber / Confluence | Beide im offiziellen Omega-Verzeichnis. Amber bietet eine moderne Bibliotheksansicht; Confluence eine kompakte klassische Oberfläche. Menü, Schrift und Fokus wurden für Estuary ausgelegt. [Amber](https://kodi.tv/addons/omega/skin.amber/) · [Confluence](https://kodi.tv/addons/omega/skin.confluence/) |
