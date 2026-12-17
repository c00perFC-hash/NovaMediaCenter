# NovaMediaCenter 2.1.0 Personal Edition

Kodi-Skin für Filme und Serien mit vier großen Kacheln **Filme**, **Serien**, **Favoriten** und **System**. Die eigens erzeugten Burgen-, Berg- und Schildmotive verwenden Schwarz, Anthrazit und Gold. Film- und Serienquellen sind getrennt konfigurierbar.

Primäres Ziel ist der Fire TV Stick 4K mit Kodi 21 Omega. Das Universalpaket unterstützt auch Android ARMv7/ARM64 und Windows x64. Es enthält den nativen Nova-Skin und die bereits lizenzierten Originalpakete für die benutzerdefinierte Installation.

[Downloadseite](https://c00perfc-hash.github.io/NovaMediaCenter/) · [Installation](INSTALL.md) · [Add-on-Prüfung](ADDON_COMPATIBILITY.md) · [Abschlussbericht](codex-tasks/auftrag-abgeschlossen.txt)

```sh
python scripts/create_home.py
python scripts/nova_art.py
python scripts/build_release.py
python -m unittest discover -s tests -v
```

Der Paketgenerator benötigt Python 3.9 oder neuer. GitHub Actions veröffentlicht die Build-Ausgabe über Pages. Die Original-ZIPs sind im [Bundle-Lock](addons/bundle.lock.json) versioniert. Nova-Installer und Repository stehen unter [MIT](LICENSE). Der Skin enthält die [Lizenz- und Herkunftshinweise](skins/skin.novamedia/NOVA-ORIGIN.txt).
