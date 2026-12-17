"""Generate the four-tile native Personal Edition home window."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIN = ROOT / "skins/skin.novamedia"
TILES = (
    (9001, "Filme", "Deine Filmquelle", "movies", 96, 215, 9002, 9003, "RunScript(script.novamedia.installer,personal_movies)"),
    (9002, "Serien", "Deine Serienquelle", "series", 972, 215, 9001, 9004, "RunScript(script.novamedia.installer,personal_series)"),
    (9003, "Favoriten", "Deine gespeicherten Titel", "favourites", 96, 590, 9004, 9001, "ActivateWindow(FavouritesBrowser)"),
    (9004, "System", "Quellen, Design und Einstellungen", "system", 972, 590, 9003, 9002, "RunScript(script.novamedia.installer,personal_system)"),
)


def area(x, y, w, h):
    return f"<left>{x}</left><top>{y}</top><width>{w}</width><height>{h}</height>"


def artwork(x, y, w, h, file, color="FFFFFFFF"):
    return f'<control type="image">{area(x,y,w,h)}<texture colordiffuse="{color}">nova/{file}</texture></control>'


def text(x, y, w, h, value, font, color="FFF5E7C3"):
    return (f'<control type="label">{area(x,y,w,h)}<aligny>center</aligny><font>{font}</font>'
            f'<textcolor>{color}</textcolor><label>{value}</label></control>')


def tile(data):
    cid, title, caption, motif, x, y, horizontal, vertical, action = data
    return f"""
    <control type="group">
      {area(x,y,852,346)}
      {artwork(0,0,852,346,"pixel.png","FF554624")}
      {artwork(4,4,844,338,motif+".png")}
      <control type="button" id="{cid}">
        {area(0,0,852,346)}<label>{title}</label><font>font52_title</font>
        <textoffsetx>38</textoffsetx><textoffsety>40</textoffsety><aligny>bottom</aligny>
        <textcolor>00FFFFFF</textcolor><focusedcolor>00FFFFFF</focusedcolor>
        <texturefocus>nova/focus.png</texturefocus><texturenofocus>-</texturenofocus>
        <animation effect="fade" start="85" end="100" time="115">Focus</animation>
        <onleft>{horizontal}</onleft><onright>{horizontal}</onright>
        <onup>{vertical}</onup><ondown>{vertical}</ondown><onclick>{action}</onclick>
      </control>
      {text(38,225,763,68,title,"font52_title")}
      {text(39,296,763,35,caption,"font13","FFE2C694")}
    </control>"""


def render():
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<window><defaultcontrol>9001</defaultcontrol><backgroundcolor>background</backgroundcolor><controls>\n'
            + artwork(0,0,1920,1080,"horizon.png") + "\n"
            + artwork(97,55,72,72,"mark.png") + "\n"
            + text(192,45,1580,80,"NovaMediaCenter","font60") + "\n"
            + artwork(99,160,1725,2,"pixel.png","FF9E783D") + "\n"
            + "\n".join(map(tile,TILES))
            + "\n</controls></window>\n")


if __name__ == "__main__":
    (SKIN / "xml/Home.xml").write_bytes(render().encode("utf-8"))
