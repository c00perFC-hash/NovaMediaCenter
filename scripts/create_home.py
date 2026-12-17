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


def text(x, y, w, h, value, font, color="FFF5E7C3"):
    return (f'<control type="label">{area(x,y,w,h)}<aligny>center</aligny><font>{font}</font>'
            f'<textcolor>{color}</textcolor><label>{value}</label></control>')


def tile(data):
    cid, title, caption, motif, geometry, directions, action = data
    _, _, w, h = geometry
    large = bool(caption)
    image = f"{motif}-hero.jpg" if large else f"{motif}.png"
    frame = 'nova/frame-tall.png' if large else 'nova/frame-low.png'
    nav = "".join(f"<on{key}>{target}</on{key}>" for key,target in
                  zip(("left","right","up","down"),directions))
    return f"""
    <control type="group">
      {area(*geometry)}
      {artwork(0,0,w,h,"pixel.png","FF584627")}
      {artwork(3,3,w-6,h-6,image)}
{('      ' + artwork(3,h-140,w-6,137,"shade.png")) if large else ""}
      <control type="button" id="{cid}">
        {area(0,0,w,h)}<label>{title}</label><font>font52_title</font>
        <textcolor>00FFFFFF</textcolor><focusedcolor>00FFFFFF</focusedcolor>
        <texturefocus>{frame}</texturefocus><texturenofocus>-</texturenofocus>
        <animation effect="fade" start="76" end="100" time="115">Focus</animation>
        {nav}<onclick>{action}</onclick>
      </control>
      {text(35,h-118 if large else 0,w-100,72 if large else h,title,"font60" if large else "font37")}
{('      ' + text(39,h-44,w-80,34,caption,"font12","FFF2D29A")) if large else ""}
{('      ' + artwork(w-151,27,105,105,motif+"-emblem.png")) if large else ""}
    </control>"""


def render(version=None):
    if version is None:
        version = (ROOT / "VERSION.txt").read_text().strip()
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<window><defaultcontrol>9001</defaultcontrol><backgroundcolor>background</backgroundcolor><controls>\n'
            + artwork(0,0,1920,1080,"horizon-hero.jpg","CBFFFFFF") + "\n"
            + artwork(0,0,1920,1080,"pixel.png","AE08090A") + "\n"
            + artwork(84,46,89,89,"mark.png") + "\n"
            + text(202,47,1200,86,"NovaMediaCenter","font60","FFFFE6A6") + "\n"
            + text(1585,60,220,58,version,"font27","FFE4BD72") + "\n"
            + artwork(84,149,1752,2,"pixel.png","FFB88C43") + "\n"
            + "\n".join(map(tile,TILES))
            + "\n</controls></window>\n")


if __name__ == "__main__":
    (SKIN / "xml/Home.xml").write_bytes(render().encode("utf-8"))
