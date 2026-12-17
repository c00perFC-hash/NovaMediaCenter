# NovaMediaCenter 2.0.0 Complete Edition

Deutschsprachiges Kodi-Build mit nativem Nova-Skin, vorkonfigurierten Film-, Serien-, Live-TV- und Mediathekbereichen sowie ressourcenschonenden Startseiten-Widgets. Primär für Fire TV Stick 4K mit Kodi 21 Omega, zusätzlich für Android ARMv7/ARM64 und Windows 10/11 mit Kodi x64.

- [Downloadseite und Kodi-Dateimanager-Quelle](https://c00perfc-hash.github.io/NovaMediaCenter/)
- [Installationsanleitung](INSTALL.md)
- [Add-on-Katalog und Entscheidungen](ADDON_COMPATIBILITY.md)
- [Versionen mit SHA-256 für gebündelte Add-ons](addons/bundle.lock.json)
- [Geprüfte Originalquellen und Versionen](addons/catalog-reviewed.json)
- [Abschlussbericht](codex-tasks/auftrag-abgeschlossen.txt)

Das Universal-ZIP ist das installierbare Nova-Programm-Add-on. Nach dem Start des Installers aktiviert die Komplettinstallation den nativen Skin. Bibliothek, PVR, Favoriten, Video-Add-ons und Einstellungen verwenden die Kodi-eigenen Fenster.

## Entwicklung

```sh
python scripts/create_home.py
python scripts/nova_art.py
python scripts/build_release.py
python -m unittest discover -s tests -v
```

Der Paketgenerator benötigt Python 3.9 oder neuer. GitHub Actions veröffentlicht die Build-Ausgabe aus dem vorhandenen Pages-Workflow. Das Verzeichnis `builds/2.0.0/` ist lokale Ausgabe. Die Original-ZIPs unter `addons/vendor/` und deren Lizenztexte sind fest an den Lock gebunden. Nova-Installer und Repository stehen unter [MIT](LICENSE). Für den Skin gelten die [Skin-Lizenzhinweise](skins/skin.novamedia/NOVA-ORIGIN.txt).
