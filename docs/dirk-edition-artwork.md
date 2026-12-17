# Dirk Edition · Bild und Ton

Die neuen Motive unter `skins/skin.novamedia/media/nova/dirk-*` wurden für diese Edition erstellt. Die bereitgestellten Grafiken und Videos stehen unter [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Die Inhalte verwenden keine übernommenen Filmaufnahmen, Clubwappen, Songs oder Samples. Der Schriftzug im Video wurde beim Rendern gesetzt. Eine Schriftdatei ist im Video nicht enthalten.

## Bildmotive

Mit dem integrierten ImageGen-Werkzeug erstellt. Die Prompts beschrieben diese Motive und ihre Verwendung:

- Dunkle mittelalterliche Bergwelt mit Festung, gestaffeltem Nebel und antikgoldenem Sonnenlicht für den Hintergrund und den Intro-Auftakt.
- Gewaltige Fantasyfestung über einer Schlucht für Filme und gerüsteter Ritter im nebligen Kiefernwald für Serien.
- Schwarz-gelbe, anonymisierte Fußballtribüne mit Flutlicht für Favoriten. Flaggen nur mit geometrischen Mustern, ohne Logos und Schrift.
- Schwarze E-Gitarre ohne Markenkennzeichen auf Metall für System und mittelalterliches Tor mit Flammen für Beenden.
- Isoliertes schwarzes Stahlschild mit goldenem D, gekreuzten Schwertern und Goldornamenten für Startseite und Titelbild des Intros.
- Glühender Stahl auf einem Amboss in einer dunklen Schmiede und ein freigestellter Schmiedehammer für die animierte Szene.

## Animation und Ton

`scripts/render_dirk_intro.py` zeichnet virtuelle Kamerabewegungen, Nebel, Funken, Lichtreflexe und Titelfades. Das Skript synthetisiert Donnergrollen, Hammerschläge und einen kurzen verzerrten Gitarrenriff aus mathematischen Signalen. FFmpeg codiert daraus H.264 und AAC. Die stumme Variante enthält dieselbe Videospur ohne Audiospur. Der Renderer verwendet Pillow, NumPy und imageio-ffmpeg. Kodi benötigt diese Renderwerkzeuge zur Wiedergabe nicht.
