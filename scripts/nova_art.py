"""Generate original fantasy textures and emblems for Personal Edition."""
import math
from pathlib import Path
import random
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "skins/skin.novamedia/media/nova"


def png(w, h, samples, alpha=False):
    stride = w * (4 if alpha else 3)
    data = b"".join(b"\x00" + samples[y:y+stride] for y in range(0, len(samples), stride))

    def chunk(name, body):
        payload = name + body
        return struct.pack(">I", len(body)) + payload + struct.pack(">I", zlib.crc32(payload))

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6 if alpha else 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(data, 9)) + chunk(b"IEND", b""))


class Canvas:
    def __init__(self, width, height, seed):
        self.w, self.h = width, height
        self.random = random.Random(seed)
        self.data = bytearray(width * height * 3)

    def pix(self, x, y, color, opacity=1):
        if 0 <= x < self.w and 0 <= y < self.h:
            offset = (y * self.w + x) * 3
            self.data[offset:offset+3] = bytes(round(a*opacity + b*(1-opacity)) for a,b in
                                                zip(color,self.data[offset:offset+3]))

    def polygon(self, point, color, opacity=1):
        pts = [(round(x*self.w),round(y*self.h)) for x,y in point]
        pairs = list(zip(pts, pts[1:] + pts[:1]))
        for y in range(max(0,min(y for _,y in pts)), min(self.h,max(y for _,y in pts))):
            cross = sorted(round(x1+(y-y1)*(x2-x1)/(y2-y1))
                           for (x1,y1),(x2,y2) in pairs if min(y1,y2)<=y<max(y1,y2))
            for a,b in zip(cross[::2],cross[1::2]):
                for x in range(max(0,a),min(self.w,b)):
                    self.pix(x,y,color,opacity)

    def rect(self,x,y,w,h,color,opacity=1):
        self.polygon([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],color,opacity)

    def scene(self, variant):
        lamp = (.76,.72,.74,.72,.81)[variant]
        for y in range(self.h):
            v = y/self.h
            for x in range(self.w):
                u=x/self.w
                halo=math.exp(-((u-lamp)**2*16+(v-.38)**2*6))
                mist=max(0,math.sin(u*8+v*13)+math.sin(v*27-u*4))*4*max(0,1-v)
                grain=self.random.randrange(6)
                shade=(1-.64*v*v)*(.50+.50*u)
                self.pix(x,y,tuple(round((base+scale*halo+mist+grain)*shade)
                                   for base,scale in ((18,103),(20,69),(21,30))))
        for layer,color in enumerate(((77,67,51),(56,51,43),(37,38,36),(23,25,25))):
            pts=[]
            for j in range(22):
                x=j/21
                height=.48+layer*.095+(.04+.014*layer)*math.sin(x*11+layer)+self.random.uniform(-.085,.06)
                pts.append((x,height))
            for j in range(1,len(pts)-1,3):
                x,y=pts[j]
                self.polygon([(x,y),(pts[j+1][0],pts[j+1][1]),(x+.035,y+.10)],(183,153,102),.16)
            self.polygon(pts+[(1,1),(0,1)],color,.92)
        for _ in range(75):
            x=self.random.random()
            y=self.random.uniform(.71,1.04)
            h=self.random.uniform(.025,.16)
            self.polygon([(x-.014,y),(x,y-h),(x+.012,y)],(11,14,14),.69)
        for y in range(self.h):
            for x in range(self.w):
                u,v=x/self.w,y/self.h
                opacity=.43*max(0,1-u*1.6)+.52*max(0,(v-.63)/.37)
                if opacity>.01:self.pix(x,y,(7,8,9),opacity)

    def fortress(self,x,y,scale):
        stone=(27,25,22); rim=(117,87,46)
        self.rect(x,y,scale*.93,scale*.54,stone)
        for i in range(4):
            a=x+i*scale*.26
            b=y-scale*(.13 if i in (0,3) else .30)
            self.rect(a,b,scale*.17,scale*.55,stone)
            for k in range(3):
                self.rect(a+k*scale*.056,b-scale*.073,scale*.036,scale*.082,stone)
            self.rect(a+scale*.016,b+scale*.05,scale*.018,scale*.46,rim,.42)
            self.rect(a+scale*.095,b+scale*.19,scale*.026,scale*.045,(210,158,66),.8)
        self.rect(x,y+scale*.23,scale*.93,scale*.015,rim,.35)

    def emblem(self, variant):
        x,y=.75,.37
        gold=(226,184,99); dark=(24,26,27); pale=(255,224,153)
        # Shared hammered-metal heraldic shield.
        shield=[(x-.104,y-.168),(x+.104,y-.168),(x+.094,y+.06),(x+.053,y+.147),
                (x,y+.206),(x-.053,y+.147),(x-.094,y+.06)]
        self.polygon(shield,gold,.90)
        self.polygon([(x+(a-x)*.91,y+(b-y)*.91) for a,b in shield],dark,.98)
        if variant==0:
            self.polygon([(x,y-.122),(x+.014,y-.068),(x+.009,y+.111),(x-.009,y+.111),(x-.014,y-.068)],pale)
            self.rect(x-.061,y+.061,.122,.021,gold)
            self.rect(x-.011,y+.092,.022,.054,gold)
        elif variant==1:
            for i in range(3):
                o=x-.056+i*.041
                self.rect(o,y-.066,.028,.138,gold)
                self.polygon([(o,y-.066),(o+.014,y-.104),(o+.028,y-.066)],pale)
            self.rect(x-.063,y+.05,.132,.029,gold)
        elif variant==2:
            self.polygon([(x,y-.113),(x+.019,y-.029),(x+.070,y-.022),(x+.031,y+.025),
                          (x+.046,y+.11),(x,y+.062),(x-.046,y+.11),(x-.031,y+.025),
                          (x-.070,y-.022),(x-.019,y-.029)],pale)
        else:
            for i in range(8):
                t=i*math.pi/4
                a,b=x+math.cos(t)*.057,y+math.sin(t)*.097
                self.rect(a-.011,b-.015,.022,.03,gold)
            self.polygon([(x+math.cos(i*math.pi/8)*.055,y+math.sin(i*math.pi/8)*.091)
                          for i in range(16)],gold)
            self.polygon([(x+math.cos(i*math.pi/8)*.025,y+math.sin(i*math.pi/8)*.045)
                          for i in range(16)],dark)

    def save(self,name):
        (MEDIA/name).write_bytes(png(self.w,self.h,self.data))


def transparent(name,w,h,pixel):
    raw=bytearray()
    for y in range(h):
        for x in range(w):
            raw.extend(pixel(x,y))
    (MEDIA/name).write_bytes(png(w,h,raw,alpha=True))


if __name__=="__main__":
    MEDIA.mkdir(parents=True,exist_ok=True)
    for i,name in enumerate(("movies.png","series.png","favourites.png","system.png","horizon.png")):
        canvas=Canvas(480,195,302+i) if i<4 else Canvas(768,432,41)
        canvas.scene(i)
        canvas.fortress((.51,.59,.56,.55,.72)[i],.60,.31 if i<4 else .18)
        if i<4:
            canvas.emblem(i)
            for j in range(12):
                x=.038+j*.015
                canvas.polygon([(x,.10),(x+.008,.08),(x+.015,.10),(x+.008,.12)],(198,151,73),.52)
        canvas.save(name)
    poster=Canvas(228,342,132)
    poster.scene(2)
    poster.fortress(.14,.66,.72)
    poster.emblem(0)
    poster.save("poster.png")
    transparent("focus.png",426,173,lambda x,y:(255,205,101,255 if min(x,y,425-x,172-y)<3 else
                  (95 if min(x,y,425-x,172-y)<5 else 0)))
    transparent("mark.png",96,96,lambda x,y:(244,195,101,255 if
                abs(abs(x-48)+abs(y-48)-37)<3 or (44<x<52 and 17<y<76) or
                (32<x<64 and 59<y<65) else 0))
    (MEDIA/"pixel.png").write_bytes(png(1,1,b"\xff\xff\xff"))

    for name,w,h in (("frame-tall.png",426,273),("frame-low.png",279,91)):
        transparent(name,w,h,lambda x,y:(255,208,105,255 if min(x,y,w-1-x,h-1-y)<3 else 0))
    transparent("shade.png",4,96,lambda x,y:(10,10,9,round(244*(y/95)**.65)))
    for index,name in enumerate(("movies-emblem.png","series-emblem.png","power.png")):
        if index < 2:
            transparent(name,128,128,lambda x,y: (248,201,112,255 if
                abs(abs(x-64)+abs(y-61)-51)<3 or
                (index==0 and ((60<=x<=68 and 32<=y<=96) or (47<=x<=81 and 76<=y<=81))) or
                (index==1 and 44<=y<=80 and any(a<=x<=a+9 for a in (43,59,75))) else 0))
        else:
            c=Canvas(480,195,77)
            c.scene(4)
            cx,cy=.78,.49
            for y in range(c.h):
                for x in range(c.w):
                    u=(x/c.w-cx)*2.46; v=y/c.h-cy
                    if (.15<math.hypot(u,v)<.19 and not (abs(u)<.06 and v<-.1)) or (abs(u)<.022 and -.22<v<-.025):
                        c.pix(x,y,(250,200,103))
            c.save(name)
