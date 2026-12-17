# Add-on-Kompatibilität für Kodi 21 Omega

Quellenstand: 17. Dezember 2026. **Standard** bezeichnet die vorausgewählten Add-ons, **optional** die übrigen Auswahleinträge. Die Prüfung umfasst Herkunft, deklarierte Kodi-Version bzw. Android-Pakete, Lizenzangaben und den vorgesehenen Zugriff. Eine Quellprüfung kann die Sicherheit künftiger Updates oder die Funktion eines Streaming-Backends auf Fire OS nicht garantieren. Die Softwarelizenz eines Add-ons und die Zugriffsrechte auf Medien sind getrennt zu beurteilen.

Nova bezieht Add-ons bei der Einrichtung über Kodis Installationsdialog. Sind neben dem offiziellen Kodi- und dem Nova-Repository weitere Repositories aktiv oder fehlt das Kodi-Repository, überlässt Nova die Auswahl der konkreten Quelle dem Nutzer im Kodi-Browser. Nova veröffentlicht ausschließlich eigene Pakete. [Offizielles Kodi-Repository](https://kodi.wiki/view/Official_repository) · [Omega-Paketindex](https://mirrors.kodi.tv/addons/omega/)

## Im Nova Installer verfügbar

| Add-on | Auswahl und Softwarelizenz | Einsatz und Grenzen |
| --- | --- | --- |
| [ARD Mediathek](https://kodi.tv/addons/omega/plugin.video.ardmediathek_de/) | Standard · GPL-2.0-only | Öffentlich bereitgestellte ARD-Inhalte; Titel und Regionen nach ARD-Angebot. |
| [ZDF Mediathek Lite](https://kodi.tv/addons/omega/plugin.video.zdf_de_lite/) | Standard · GPL-2.0-only | Öffentlich bereitgestellte ZDF-Inhalte; ZDF-Beschränkungen gelten. |
| [Radio Browser](https://kodi.tv/addons/omega/plugin.audio.radiobrowser/) | Standard · GPL-3.0-or-later | DACH-Sender über die Länderauswahl; Verzeichnis mit externen Stream-URLs. Öffentlich freigegebene Sender wählen. |
| [Global Search](https://kodi.tv/addons/omega/script.globalsearch/) | Standard · GPL-2.0-only | Lokale Kodi-Bibliothek durchsuchen. |
| [Radio (radio.de)](https://github.com/XBMC-Addons/plugin.audio.radio_de) | Optional · GPL-2.0 laut Projekt | Spiegel enthält das Omega-Paket; Dienstverfügbarkeit am Gerät prüfen. |
| [Pluto TV PVR](https://kodi.tv/addons/omega/pvr.plutotv/) | Optional · GPL-2.0-or-later | Offizielles Kodi-Verzeichnis führt Android armv7/aarch64. Regionale Pluto-Live-Kanäle im Kodi-TV-Menü; tatsächliches Angebot am Gerät prüfen. |
| [YouTube](https://kodi.tv/addons/omega/plugin.video.youtube/) | Optional · GPL-2.0-only | Öffentlich zugängliche Videos und autorisierte Kontonutzung nach YouTube-Regeln. API-Schlüssel oder Anmeldung können nötig sein; mögliche Service-Komponente des Add-ons. |
| [Plex](https://kodi.tv/addons/omega/script.plex/) | Optional · GPL-2.0-only | Originalentwickler Plex; ältere Omega-Veröffentlichung, Vermittlung und Login offen. Eigener oder freigegebener Plex-Server. |
| [PM4K for Plex](https://kodi.tv/addons/omega/script.plexmod/) | Optional · GPL-2.0-only | Im offiziellen Kodi-Verzeichnis gelistete Plex-Alternative mit eigenem Upstream und optionalen Dienstfunktionen. |
| [IPTV Simple Client](https://kodi.tv/addons/omega/pvr.iptvsimple/) | Optional · GPL-2.0-or-later | Android armv7/aarch64. Erfordert eine eigene zulässige M3U-Quelle, EPG optional; Nova enthält keine Liste. |
| [Trakt](https://kodi.tv/addons/omega/script.trakt/) | Optional · GPL-2.0-only | Hintergrunddienst. Bei Kopplung werden Wiedergabedaten und gewählte Bibliotheksdaten mit Trakt synchronisiert. |
| [Backup](https://kodi.tv/addons/omega/script.xbmcbackup/) | Optional · MIT | Kodi-Profil sichern; Zielordner und Schutz des Backups selbst konfigurieren. |
| [ARTE Mediathek](https://kodi.tv/addons/omega/plugin.video.artemediathek/) und [ARTE +7](https://kodi.tv/addons/omega/plugin.video.arteplussept/) | Optional · jeweils GPL-2.0-only | Deutsch-französisches öffentliches Angebot; ARTE +7 hat aktuellere Veröffentlichungen. |
| [ARD Aktuell](https://kodi.tv/addons/omega/plugin.video.ardaktuell/) | Optional · MIT | Aktuell gepflegte Nachrichten-Ergänzung für das deutschsprachige Angebot. |
| [3sat Mediathek](https://kodi.tv/addons/omega/plugin.video.3satmediathek/) | Optional · GPL-2.0-only | Deutschsprachige Kultur und Dokumentation; älterer Omega-Stand, Backend am Gerät prüfen. |

Der Mediatheken- und Radiozugriff im Nova-Menü listet die bereits aktiven Einträge dieser Tabelle. Plex, YouTube, Trakt und andere Programme bzw. Dienste lassen sich zusätzlich über Kodis Add-on-Browser öffnen und konfigurieren.

## Außerhalb des Nova-Katalogs

| Add-on | Recherche und Entscheidung |
| --- | --- |
| xStream | Originalprojekt beschreibt ein Python-3-Add-on für Kodi ab 19. Seine externe Streamsuche lässt sich auf Basis des Projekts nicht auf nachweislich freigegebene Angebote begrenzen. Ausgeschlossen, Laufzeit und Paketlizenz des konkreten Releases nicht abgenommen. [Originalprojekt](https://streamxstream.github.io/xStreamRepoWeb/) |
| xShip | Python-3-Variante im Umfeld des Michaz-Repositories auffindbar. Zugriff auf Drittanbieter-Streams sowie Resolver- und Dienstabhängigkeiten; Originalpaket-Lizenz, Quellenrechte und Betrieb auf Omega nicht belastbar verifiziert. Ausgeschlossen. [Projekt-Issue](https://github.com/michaz1988/michaz1988.github.io/issues/61) |
| xVAULT | Originalquellcode vorhanden, GPL-3.0-only, Python 3; Python-Mindestversion allein belegt keine Laufzeitkompatibilität. Die Dokumentation nennt externe Quellen, deren Rechte und Betrieb Nova nicht verifizieren konnte. Ausgeschlossen. [Originalprojekt](https://github.com/mojomedia1812/xVAULT) |
| MovieScout | Keine belastbare Originalquelle mit prüfbarer Lizenz, Updatekette, Omega-Freigabe und Quellenrechten identifiziert. Ausgeschlossen. |
| Joyn | Kodinerds führt ein Community-Add-on für Matrix und höher. Freigabe des konkreten Clients, Lizenztext des angezeigten Pakets und Wiedergabe mit regulärem DRM auf Fire OS nicht ausreichend verifiziert. Verwende für dein Angebot die offizielle Joyn-App. [Kodinerds-Katalog](https://repo.kodinerds.net/repo/) · [Joyn](https://www.joyn.de/) |
| RTL+ | Community-Projekt für TV NOW dokumentiert einen eigenen Account; aktuelles RTL+-Backend, Paketlizenz und autorisierter DRM-/Login-Pfad auf Fire OS bleiben ungeprüft. Verwende die offizielle RTL+-App. [Community-Projekt](https://kdc-community.github.io/kdc_git_repo/plugin.video.rtlnow/) · [RTL+](https://plus.rtl.de/) |
| TMDb Helper | Original von jurialmunkey, GPL-3.0 laut Repository. Der Entwickler verwendet ein eigenes Repository und empfiehlt dafür eine erweiterte Kodi-Updatequellen-Einstellung. Separat beurteilen; Metadaten gewähren keine Wiedergaberechte. Nova enthält keine externen Playerdefinitionen. [Originalprojekt](https://github.com/jurialmunkey/plugin.video.themoviedb.helper) |
| Kodinerds Repository | Originalindex verfügbar und führt Omega-Pakete. Zusätzliche Updatequelle mit paketweise unterschiedlichen Lizenzen und Vertrauensanforderungen. Option für Nutzer, die einzelne Pakete und die Herkunft selbst prüfen. [Originalindex](https://repo.kodinerds.net/) |
| ARDundZDF (rols1) | Kombiniertes Community-Add-on mit Radio und Podcasts. Quelle und Veröffentlichungen nachvollziehbar; Nova verwendet die beiden Pakete des offiziellen Kodi-Repositorys. [Originalprojekt](https://github.com/rols1/Kodi-Addon-ARDundZDF) |

## Skin-Auswahl

| Skin | Bewertung |
| --- | --- |
| Estuary | Mit Kodi 21 geliefert; dient als Basis für das Nova-Startfenster. Das eigene Layout verwendet einen Farb-Hintergrund, zwei Spalten, lokale Schriften und eine sichtbare Fokusmarkierung. Es gibt keine zusätzlichen Widgets und keinen Nova-Dienst. [Kodi-Dokumentation](https://kodi.wiki/view/Add-on:Estuary) |
| Estuary MOD V2 | Originalzweig **Omega** vorhanden. Kodinerds meldet rund 94 MB für das Omega-Paket; der Autor nennt zusätzliche Abhängigkeiten. Nova setzt für die erste Fire-TV-Version auf Estuary. [Originalzweig](https://github.com/b-jesch/skin.estuary.modv2/tree/Omega) · [Omega-Katalog](https://repo.kodinerds.net/index.php?action=list&scope=all&version=omega/) |
| Amber / Confluence | Beide im offiziellen Omega-Verzeichnis. Amber bietet eine moderne Bibliotheksansicht; Confluence eine kompakte klassische Oberfläche. Menü, Schrift und Fokus wurden für Estuary ausgelegt. [Amber](https://kodi.tv/addons/omega/skin.amber/) · [Confluence](https://kodi.tv/addons/omega/skin.confluence/) |
