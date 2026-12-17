"""Generate the five-button native Nova home window."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIN = ROOT / "skins/skin.novamedia"
TILES = (
    (9001, "Filme", "Deine Filmquelle", "movies", (84, 187, 854, 546), (9002,9002,9003,9003), "RunScript(script.novamedia.installer,personal_movies)"),
    (9002, "Serien", "Deine Serienquelle", "series", (982, 187, 854, 546), (9001,9001,9005,9005), "RunScript(script.novamedia.installer,personal_series)"),
    (9003, "Favoriten", "", "favourites", (84, 790, 558, 181), (9005,9004,9001,9001), "ActivateWindow(FavouritesBrowser)"),
    (9004, "System", "", "system", (681, 790, 558, 181), (9003,9005,9001,9001), "RunScript(script.novamedia.installer,personal_system)"),
    (9005, "Beenden", "", "power", (1278, 790, 558, 181), (9004,9003,9002,9002), "Quit()"),
)


def area(x, y, w, h):
    return f"<left>{x}</left><top>{y}</top><width>{w}</width><height>{h}</height>"


def artwork(x, y, w, h, file, color="FFFFFFFF"):
    return f'<control type="image">{area(x,y,w,h)}<texture colordiffuse="{color}">nova/{file}</texture></control>'


def text(x, y, w, h, value, font, color="FFD8D2C5", visible=""):
    condition = f"<visible>{visible}</visible>" if visible else ""
    return (f'<control type="label">{area(x,y,w,h)}<aligny>center</aligny><font>{font}</font>'
            f'<textcolor>{color}</textcolor><label>{value}</label>{condition}</control>')


def tile(data):
    cid, title, caption, motif, geometry, directions, action = data
    _, _, w, h = geometry
    large = bool(caption)
    image = f"dirk-{motif}.jpg"
    frame = 'nova/dirk-focus.png'
    nav = "".join(f"<on{key}>{target}</on{key}>" for key,target in
                  zip(("left","right","up","down"),directions))
    return f"""
    <control type="group">
      {area(*geometry)}
      {artwork(0,0,w,h,"pixel.png","FFB89546")}
      {artwork(3,3,w-6,h-6,image)}
      {artwork(3,3,w-6,h-6,"dirk-shade.png")}
      <control type="button" id="{cid}">
        {area(0,0,w,h)}<label>{title}</label><font>font52_title</font>
        <textcolor>00FFFFFF</textcolor><focusedcolor>00FFFFFF</focusedcolor>
        <texturefocus border="8">{frame}</texturefocus><texturenofocus>-</texturenofocus>
        <animation effect="fade" start="76" end="100" time="115">Focus</animation>
        {nav}<onclick>{action}</onclick>
      </control>
      {text(35,h-118 if large else 0,w-100,72 if large else h,title,"font60" if large else "font37")}
{('      ' + text(39,h-44,w-80,34,caption,"font12","FFF2D29A")) if large else ""}
    </control>"""


def render(version=None):
    if version is None:
        version = (ROOT / "VERSION.txt").read_text().strip()
    greetings = (
        ("Guten Morgen", "05:00,11:00"),
        ("Guten Tag", "11:00,18:00"),
        ("Guten Abend", "18:00,23:00"),
        ("Gute Nacht", "23:00,05:00"),
    )
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<window><defaultcontrol>9001</defaultcontrol><backgroundcolor>background</backgroundcolor>\n'
            '<animation effect="fade" start="0" end="100" time="240" condition="Window.Previous(FullscreenVideo)">WindowOpen</animation><controls>\n'
            + artwork(0,0,1920,1080,"dirk-landscape.jpg") + "\n"
            + artwork(0,0,1920,1080,"pixel.png","97090909") + "\n"
            + artwork(84,19,123,123,"dirk-crest.png") + "\n"
            + text(232,31,970,63,"NOVA MEDIACENTER","font52_title","FFD8D2C5") + "\n"
            + text(236,93,540,40,"D I R K   E D I T I O N","font27","FFB89546") + "\n"
            + "\n".join(text(1270,53,520,58,f"{greeting}, Dirk!","font37","FFFFDD00",
                             f"!Skin.HasSetting(NovaHideGreeting) + System.Time({hours})")
                        for greeting, hours in greetings) + "\n"
            + text(1746,95,90,35,version,"font27","FFB89546") + "\n"
            + artwork(84,149,1752,2,"pixel.png","FFB89546") + "\n"
            + "\n".join(map(tile,TILES))
            + "\n</controls></window>\n")


if __name__ == "__main__":
    (SKIN / "xml/Home.xml").write_bytes(render().encode("utf-8"))
