# NovaMediaCenter 1.0.2

Deutsches Build für Kodi 21 Omega unter Windows, Android und Fire OS. Der Fire TV Stick 4K bleibt das primäre Zielgerät. Windows dient als Entwicklungs- und Testumgebung. Der Nova Installer kombiniert ein eigenes, dunkles Startmenü mit einer geführten Einrichtung und nativer Kodi-Navigation.

- [Repository-ZIP 1.0.2](builds/1.0.2/repository.novamedia-1.0.2.zip)
- [Installer-ZIP 1.0.2](builds/1.0.2/addons/script.novamedia.installer/script.novamedia.installer-1.0.2.zip)
- [Installation auf Fire TV und Windows](INSTALL.md)
- [Add-on-Kompatibilität und Quellen](ADDON_COMPATIBILITY.md)
- [Versionen und SHA-256](builds/1.0.2/SHA256SUMS.txt)
- [Vorgesehene Downloadseite](https://c00perfc-hash.github.io/NovaMediaCenter/)

Die Komplettinstallation richtet Deutsch und die empfohlene Auswahl aus dem offiziellen Kodi-Repository ein. Jede Installation kann in Kodis eigenem Bestätigungsdialog angenommen oder übersprungen werden. Bei der benutzerdefinierten Installation lassen sich Sprache und Add-ons auswählen. Das Menü läuft auf dem mit Kodi ausgelieferten Estuary und ist über das Programm-Add-on sowie über einen selbst gesetzten Kodi-Favoriten erreichbar. Das Repository-ZIP ist direkt über die Pages-Adresse im Kodi-Dateimanager auswählbar. **Video-Add-ons** öffnet Kodis Liste aktiver Video-Add-ons, **Entdecken** startet den optionalen TMDb Helper. Eine NAS-Freigabe, ein PVR-Anbieter und persönliche Konten werden in Kodi separat eingerichtet.

## Entwickler

| Pfad | Inhalt |
| --- | --- |
| `addons/` | Kuratierter Katalog mit Original-IDs |
| `installer/` | Kodi-Programm-Add-on und Backup-Logik |
| `repository/` | Repository-Add-on |
| `configs/` | Omega-Profil und Menüzuordnung |
| `skins/` | Eigenes Estuary-Fenster |
| `builds/` | Veröffentlichungsdateien und ZIPs |
| `scripts/`, `tests/` | Paketgenerator und technische Prüfungen |
| `docs/` | Downloadseite und Fire-TV-Abnahme |
| `.github/workflows/` | Erstellung und GitHub-Pages-Deployment |

```sh
python scripts/build_release.py
python -m unittest discover -s tests -v
```

Der Generator benötigt Python 3.9 oder neuer und verwendet die Standardbibliothek. Er validiert XML-Struktur, die XML- und Python-Syntax, die Menü-Zuordnung, die ZIP-Inhalte und die Downloadpfade. Der Workflow baut mit Python 3.11 und veröffentlicht nur von `main`. Aktiviere im GitHub-Repository **Settings → Pages → Build and deployment → Source → GitHub Actions**. [GitHub-Dokumentation](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

Der Repository-Feed enthält ausschließlich die beiden Nova-Pakete. Kodi verwendet `addons.xml.md5` zur Erkennung von Änderungen am Index. `SHA256SUMS.txt` und `version.json` enthalten separat überprüfbare SHA-256-Werte. Die Kodi-Option für Paketprüfsummen über HTTP-Header setzt einen vom Host bereitgestellten Header voraus. [Kodi-Repository-Spezifikation](https://kodi.wiki/view/Add-on_repositories)

Code und Gestaltung von NovaMediaCenter stehen unter [MIT](LICENSE).
