# Add-on-Katalog für NovaMediaCenter 2.0.0

Stand: 17. Dezember 2026. **Gebündelt** bedeutet, dass das Original-ZIP im Universalpaket liegt. **Originalrepository** bezeichnet ein kompatibles Angebot, auf das Nova bei Bedarf über Kodi zugreift. Der [geprüfte Katalog](addons/catalog-reviewed.json) enthält Omega-Versionen, Plattformangaben und Abhängigkeiten. Der [Bundle-Lock](addons/bundle.lock.json) enthält die tatsächlich ausgelieferten Versionen, Original-URLs, Lizenzen und SHA-256-Werte. Stände beziehen sich auf Kodi 21 und können von neueren Releases für andere Kodi-Versionen abweichen. Die Lizenzen erlauben die Weitergabe der Software unter ihren jeweiligen Bedingungen. Sie gewähren keinen Zugriff auf fremde Medien.

## P0 – xStream und xShip

| | xStream | xShip |
| --- | --- | --- |
| Original | xStream/StreamxStream-Projektportal mit eigener Repository-Version 1.2.4. | Michaz, Originalprojekt `michaz1988.github.io`. |
| Versionsnachweis | Die öffentliche Weitergabe von 4.3.0.5 ist sekundär dokumentiert. Im aktuellen Originalportal sind weder ein entsprechend datiertes Stable-Release noch ein aktiver Quelltag überprüfbar. Die Repository-Version 1.2.4 ist nicht die Add-on-Version. | Das Originalprojekt belegt das Basispaket 2026.01.18 im Issue vom 23. Februar 2026. Das dort angebotene ZIP ist ein externer Patch. 2026.03.01 findet sich in einem Fremdmanifest; der aktuelle Originalfeed führt `plugin.video.xship` nicht. |
| Kodi und Abhängigkeiten | Das Portal nennt Python 3 ab Kodi 19. Der konkrete Omega-Build und dessen vollständige Deps sind ohne nachvollziehbaren Originalstand nicht verifiziert. | Die auffindbare Python-3-Variante verwendet unter anderem ResolveURL, requests, six, kodi-six und weitere Module. Der Fremdstand deklariert einen Startdienst. Der Originalstand ist nicht auf Kodi 21 abgenommen. |
| Lizenz und Quellcode | Für den beanspruchten aktuellen Paketstand fehlen belastbare Lizenz- und Source-Provenance-Nachweise. Die Einbindung externer Webseiten macht die Streamherkunft variabel. | Keine belastbare Paketlizenz oder Integritätskette für ein aktuelles Stable-Original bestätigt. Resolver, Fremdpatches und Startdienst erhöhen die Vertrauensanforderungen. |
| Medien und Entscheidung | Suche über fremde Stream-Websites; keine belastbare Beschränkung auf vom Rechteinhaber freigegebene Quellen. Ausgeschlossen. | Drittanbieter-Scraper und Hoster; Autorisierung der Quellen nicht belastbar. Ausgeschlossen. |

[xStream Originalportal](https://streamxstream.github.io/xStreamRepoWeb/) · [Sekundärer Versionshinweis](https://www.digital-eliteboard.com/threads/xstream-letzte-oeffentliche-version-installieren.540464/page-3?amp=1) · [xShip Originalprojekt](https://github.com/michaz1988/michaz1988.github.io) · [Original-Issue zum Basispaket](https://github.com/michaz1988/michaz1988.github.io/issues/61)

## Gebündelt und offiziell verfügbar

| Bereich | Gebündelt | Offizielle Erweiterungen oder Status |
| --- | --- | --- |
| Mediatheken | ARD Mediathek, ZDF Mediathek Lite, 3sat, WDR Maus, ZDFtivi | ARTE Mediathek, ARTE +7, ARD Aktuell, Sportschau, Phoenix, ORF ON und SRF Play TV über Kodi. KiKA plus ist ein Kodinerds-Paket außerhalb des Bundles; ZDFtivi und WDR Maus decken einen Teil des Kinderangebots ab. Kein eindeutiger Deutsche-Welle-Client im geprüften Omega-Index; nutzbar über offizielle Senderangebote und die installierten Video-Add-ons. |
| Filme und Serien | media.ccc.de als Originalzugriff auf öffentlich angebotene Veranstaltungsaufzeichnungen | TMDb Helper liefert Metadaten; Trakt wird optional nach autorisierter Anmeldung aktiv. filmfriend.de setzt ein teilnehmendes Bibliothekskonto voraus. YouTube-Trailer verwenden den offiziellen Kodi-Client mit seinen üblichen Kontoeinstellungen. Keine aus nicht überprüfbaren Quellen importierten TMDb-Player. |
| Eigene Server | Native SMB-/NFS-/Dateiverwaltung von Kodi | Plex und PM4K aus dem Kodi-Repository; Jellyfin/JellyCon und Emby aus den Originalprojekten. Nova zeigt die im Profil aktivierten Video-Add-ons. [Jellyfin](https://jellyfin.org/docs/general/clients/kodi/) · [Emby](https://emby.media/emby-for-kodi.html) |
| Live-TV | Native Kodi-TV- und Programmführer-Ziele, Konfigurations-Einstieg | IPTV Simple und Pluto TV PVR als ABI-spezifische Originalpakete. M3U und XMLTV kommen vom Nutzer. Keine allgemeine Senderliste mit ungeklärten Weiterverteilungsrechten. Öffentliche Nachrichtensender und Sportangebote sind über die jeweiligen Mediatheken erreichbar. |
| Radio und Musik | Native Kodi-Bibliothek und NAS-Einstieg | Radio Browser, radio.de, ORF Radiothek und Podcasts aus dem Kodi-Repository. |
| System | Global Search, Nova-Skin und zehn gelockte Python-Abhängigkeiten | Deutsch, Backup, InputStream Adaptive, OpenSubtitles.com und die jeweils nötigen Kodi-Module über das Originalrepository. Kodinerds kann separat aus seinem Originalindex hinzugefügt und im Nova Installer geöffnet werden. [Kodinerds](https://repo.kodinerds.net/) |

[Offizieller Kodi-Omega-Katalog](https://kodi.tv/addons/omega/) · [Offizieller Kodi-Paketindex](https://mirrors.kodi.tv/addons/omega/) · [Filmfriend](https://kodi.tv/addons/omega/plugin.video.filmfriend/)

## Weitere Ausschlüsse und Grenzen

- **xVAULT:** GPL-3.0-only laut Original. Die Softwarelizenz deckt keine externen Streamangebote ab. Der Kodi- und Fire-TV-Support im Projekt ersetzt keinen Rechtsnachweis für die eingebundenen Scraper. [Original](https://github.com/mojomedia1812/xVAULT)
- **MovieScout:** Das Originalprojekt beschreibt eine als legal bezeichnete Variante. Die veränderbaren Scraper und das im selben Repository geführte Freischalt-Modul verhindern eine belastbare Abgrenzung anhand des öffentlich bereitgestellten Pakets. [Original](https://github.com/mr-evil1/kodi-media-repo)
- **Joyn:** Der Community-Client von Maven/knaerzche ist als GPL-2.0 ausgewiesen. Für sein Kodi-Paket ist der vom Anbieter autorisierte Konto-/DRM-Pfad auf Fire OS nicht bestätigt. Die Joyn-App bleibt der Anbieterweg. [Original](https://github.com/Maven85/plugin.video.joyn)
- **RTL+:** Der Kodinerds-Client nutzt Bedrock. Autorisierung und regulärer Konto-/DRM-Pfad sind für diesen Kodi-Client nicht verifiziert. Die RTL+-App bleibt der Anbieterweg. [Community-Original](https://github.com/mr-evil1/kodi-media-repo/tree/main/plugin.video.rtlplus)
- **Filmarchive:** Die Erreichbarkeit eines Archivstreams beweist keine Rechtefreigabe. Nova enthält keinen allgemeinen Scraper für gemischte Filmarchive. Die eingebundene CCC-Bibliothek folgt dem offiziellen Veranstaltungsarchiv und den dortigen Lizenzangaben.

Die gebündelten ZIPs bleiben bytegleich mit den geprüften Kodi-Spiegelpaketen. Sie enthalten ihren Python- bzw. Skriptquellcode und Original-Lizenzdateien. Der Bundle-Lock nennt die Quellprojekte. Nova prüft Hash, Paketgrenzen, Metadaten, Pfade und native Binärfreiheit; eine Quellcode-Vollprüfung sämtlicher Fremdpakete ist kein zugesagter Lieferumfang.
