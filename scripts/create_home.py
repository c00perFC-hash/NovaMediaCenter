"""Render the native Home.xml from Nova's menu definitions."""
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIN = ROOT / "skins/skin.novamedia"


def rect(x, y, w, h):
    return f"<left>{x}</left><top>{y}</top><width>{w}</width><height>{h}</height>"


def image(x, y, w, h, texture, color="FFFFFFFF"):
    return f'<control type="image">{rect(x,y,w,h)}<texture colordiffuse="{color}">{texture}</texture></control>'


def label(x, y, w, h, value, font="font32_title", color="FFF1F6FB"):
    return (f'<control type="label">{rect(x,y,w,h)}<aligny>center</aligny><font>{font}</font>'
            f'<textcolor>{color}</textcolor><label>{escape(value)}</label></control>')


def items(values, side=False):
    lines = []
    for i, (name, action) in enumerate(values):
        extra = f'<property name="panel">{i}</property>' if side else ""
        lines.append(f"<item><label>{escape(name)}</label>{extra}<onclick>{escape(action)}</onclick></item>")
    return "\n".join(lines)


def rows(control, x, y, w, h, step, content, nav):
    def layout(focus):
        element = "focusedlayout" if focus else "itemlayout"
        color = "FF195779" if focus else "DF172634"
        strip = image(0, 3, 5, step - 6, "nova/pixel.png", "FF71D9FF") if focus else ""
        return (f'<{element} width="{w}" height="{step}">'
                + image(0, 2, w-5, step-5, "nova/pixel.png", color) + strip
                + label(20, 0, w-46, step, "$INFO[ListItem.Label]", "font27") + f"</{element}>")

    return (f'<control type="list" id="{control}">{rect(x,y,w,h)}<orientation>vertical</orientation>'
            + nav + layout(False) + layout(True) + f"<content>{content}</content></control>")


def posters(control, x, path, visible):
    def poster_layout(focus):
        element = "focusedlayout" if focus else "itemlayout"
        color = "FF65D7FF" if focus else "FF263C51"
        return (f'<{element} width="137" height="230">'
                + image(0, 0, 131, 208, "nova/pixel.png", color)
                + f'<control type="image">{rect(4,4,123,200)}<aspectratio>scale</aspectratio>'
                + '<texture fallback="DefaultVideo.png" background="true">$INFO[ListItem.Art(poster)]</texture></control>'
                + label(4, 209, 127, 20, "$INFO[ListItem.Label]", "font10") + f"</{element}>")

    left = 9000 if control in (9201, 9211) else control - 1
    right = control + 1 if control not in (9203, 9212) else 9000
    return (f'<control type="list" id="{control}">{rect(x,697,410,230)}<orientation>horizontal</orientation>'
            f'<visible>{visible}</visible><onup>9100</onup><onleft>{left}</onleft><onright>{right}</onright>'
            + poster_layout(False) + poster_layout(True)
            + f'<content target="videos" limit="6">{escape(path)}</content></control>')


def home_widgets():
    premium = "Skin.HasSetting(nova_premium) + System.AddonIsEnabled(plugin.video.themoviedb.helper)"
    movies = f"Library.HasContent(movies) + ![{premium}]"
    series = f"Library.HasContent(tvshows) + ![{premium}]"
    empty = f"!Library.HasContent(movies) + !Library.HasContent(tvshows) + ![{premium}]"
    widgets = [label(512, 584, 1300, 52, "Aus deiner Bibliothek", "font37")]
    widgets.append(f'<control type="group"><visible>{empty}</visible>'
                   + label(512, 665, 1300, 48, "Deine Bibliothek ist noch leer.", "font37")
                   + label(512, 725, 1300, 50, "Füge unter Meine Medien eine Quelle hinzu oder öffne eine Mediathek.", "font27")
                   + "</control>")
    premium_widgets = []
    for index, (caption, path, visible) in enumerate([
        ("Neue Filme", "videodb://recentlyaddedmovies/", movies),
        ("Neue Serien", "videodb://recentlyaddedepisodes/", series),
        ("Weiterschauen", "special://skin/playlists/nova-progress.xsp", movies),
        ("Beliebte Filme", "$VAR[NovaPopularMovies]", premium),
        ("Beliebte Serien", "$VAR[NovaPopularSeries]", premium),
    ]):
        x = 512 + (index % 3 if index < 3 else index - 3) * 430
        destination = widgets if index < 3 else premium_widgets
        destination.append(f'<control type="group"><visible>{visible}</visible>'
                           + label(x, 642, 410, 48, caption) + "</control>")
        destination.append(posters(9201 + index if index < 3 else 9208 + index, x, path, visible))
    widgets.append(f'<include condition="{premium}">NovaPremiumPosters</include>')
    return "\n".join(widgets), "\n".join(premium_widgets)


def render(panels):
    widgets, _ = home_widgets()
    controls = [
        image(0, 0, 1920, 1080, "nova/horizon.png"),
        image(0, 0, 444, 1080, "nova/pixel.png", "F00B111B"),
        image(442, 0, 2, 1080, "nova/pixel.png", "FF263B50"),
        image(72, 73, 55, 55, "nova/mark.png"),
        label(144, 70, 275, 60, "N O V A", "font36_title"),
        label(75, 125, 320, 36, "M E D I A C E N T E R", "font12", "FF92B6CD"),
    ]
    panel_condition = "String.IsEqual(Container(9000).ListItem.Property(panel),{})"
    nav = "".join(f'<onright condition="{panel_condition.format(i)}">{9100+i}</onright>' for i in range(len(panels)))
    side = [(panel[0], f"SetFocus({9100+i})") for i, panel in enumerate(panels)]
    controls.append(rows(9000, 72, 194, 327, 722, 60, items(side, side=True), nav))
    for i, (_, heading, description, actions) in enumerate(panels):
        nav = "<onleft>9000</onleft>"
        if i == 0:
            nav += ('<ondown condition="Skin.HasSetting(nova_premium) + System.AddonIsEnabled(plugin.video.themoviedb.helper)">9211</ondown>'
                    '<ondown condition="Library.HasContent(movies)">9201</ondown>'
                    '<ondown condition="Library.HasContent(tvshows)">9202</ondown>')
        controls.extend([f'<control type="group"><visible>{panel_condition.format(i)}</visible>',
                         label(508, 112, 1290, 108, heading, "font_MainMenu"),
                         label(512, 225, 1290, 52, description, "font27", "FFAAC2D4"),
                         rows(9100+i, 512, 320, 775, len(actions)*62, 62, items(actions), nav),
                         widgets if i == 0 else "", "</control>"])
    controls.append(label(512, 985, 1300, 42, "$INFO[System.Date]  ·  $INFO[System.Time]", "font12", "FF92B6CD"))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<window><defaultcontrol>9000</defaultcontrol><backgroundcolor>background</backgroundcolor>\n'
            '<controls>\n' + "\n".join(controls) + "\n</controls></window>\n")


if __name__ == "__main__":
    panels = json.loads((ROOT / "configs/native-menu.json").read_bytes())
    (SKIN / "xml/Home.xml").write_bytes(render(panels).encode("utf-8"))
    _, premium = home_widgets()
    condition = "Skin.HasSetting(nova_premium) + System.AddonIsEnabled(plugin.video.themoviedb.helper)"
    variables = "".join(
        f'<variable name="{name}"><value condition="{condition}">'
        f'plugin://plugin.video.themoviedb.helper/?info=popular&amp;tmdb_type={kind}</value>'
        '<value>special://skin/playlists/nova-progress.xsp</value></variable>'
        for name, kind in (("NovaPopularMovies", "movie"), ("NovaPopularSeries", "tv"))
    )
    include = '<includes>' + variables + '<include name="NovaPremiumPosters">' + premium + '</include></includes>'
    (SKIN / "xml/Includes_Nova.xml").write_bytes(include.encode("utf-8"))
